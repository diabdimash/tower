"""
Migration 011: Restructure Fatigue Tables

Changes:
- Merge fatigue_joints into fatigue_sessions (joint fields added to session)
- Rename fatigue_results to fatigue_analyses
- Remove fatigue_batch_items (use direct batch_id FK in sessions)
- Create fatigue_batch_sessions table

This creates a clean 3-table architecture:
- fatigue_sessions: Complete analysis case (all inputs)
- fatigue_analyses: Calculation snapshots (inputs + results, max 3 per session)
- fatigue_batch_sessions: Batch container
"""

import sqlite3
import json
import logging
from typing import Optional

logger = logging.getLogger(__name__)


def check_table_exists(conn: sqlite3.Connection, table_name: str) -> bool:
    """Check if a table exists."""
    cursor = conn.execute("""
        SELECT name FROM sqlite_master 
        WHERE type='table' AND name=?
    """, (table_name,))
    return cursor.fetchone() is not None


def check_column_exists(conn: sqlite3.Connection, table_name: str, column_name: str) -> bool:
    """Check if a column exists in a table."""
    cursor = conn.execute(f"PRAGMA table_info({table_name})")
    columns = [row[1] for row in cursor.fetchall()]
    return column_name in columns


def migration_011_fatigue_restructure(conn: sqlite3.Connection):
    """
    Restructure fatigue tables into clean 3-table architecture.
    """
    logger.info("Starting fatigue table restructure...")
    
    # =======================================================================
    # STEP 1: Create fatigue_batch_sessions (if not exists)
    # =======================================================================
    
    if not check_table_exists(conn, 'fatigue_batch_sessions'):
        conn.execute("""
            CREATE TABLE fatigue_batch_sessions (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                description TEXT,
                
                -- Template config for imports
                default_config_json TEXT,
                
                -- Stats
                total_items INTEGER DEFAULT 0,
                completed_items INTEGER DEFAULT 0,
                failed_items INTEGER DEFAULT 0,
                
                -- Timestamps
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_run_at TIMESTAMP
            )
        """)
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_fatigue_batch_sessions_updated 
            ON fatigue_batch_sessions(updated_at DESC)
        """)
        logger.info("Created table: fatigue_batch_sessions")
    
    # =======================================================================
    # STEP 2: Create new fatigue_analyses table (renamed from fatigue_results)
    # =======================================================================
    
    if not check_table_exists(conn, 'fatigue_analyses'):
        conn.execute("""
            CREATE TABLE fatigue_analyses (
                id TEXT PRIMARY KEY,
                session_id TEXT NOT NULL,
                
                -- Input snapshot (frozen at calculation time)
                inputs_json TEXT NOT NULL,
                inputs_hash TEXT NOT NULL,
                
                -- Results
                remaining_life_years REAL,
                failure_mode TEXT,
                final_a_mm REAL,
                final_2c_mm REAL,
                final_lr REAL,
                final_kr REAL,
                cycles_to_failure INTEGER,
                histogram_loops INTEGER,
                a_over_B REAL,
                a_over_2c REAL,
                kmat_mpa_sqrt_m REAL,
                
                -- Chart data
                history_json TEXT,
                
                -- Timing
                calculated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                calculation_time_seconds REAL,
                
                FOREIGN KEY (session_id) REFERENCES fatigue_sessions(id) ON DELETE CASCADE
            )
        """)
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_fatigue_analyses_session 
            ON fatigue_analyses(session_id)
        """)
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_fatigue_analyses_calculated 
            ON fatigue_analyses(session_id, calculated_at DESC)
        """)
        logger.info("Created table: fatigue_analyses")
    
    # =======================================================================
    # STEP 3: Add new columns to fatigue_sessions
    # =======================================================================
    
    new_columns = [
        # Joint fields (from fatigue_joints)
        ('weld_type', "TEXT DEFAULT 'B'"),
        ('initial_a_mm', 'REAL DEFAULT 0.5'),
        ('initial_2c_mm', 'REAL DEFAULT 2.0'),
        ('embedment_p_mm', 'REAL DEFAULT 0'),
        ('crack_location', "TEXT DEFAULT 'EXT'"),
        ('zone', "TEXT DEFAULT 'A'"),
        
        # State tracking
        ('inputs_hash', 'TEXT'),
        ('last_analysis_id', 'TEXT'),
        
        # Batch membership (replaces batch_items)
        ('batch_id', 'TEXT'),
        ('batch_sort_order', 'INTEGER'),
        
        # Split material properties for PP and PF
        ('pp_elastic_modulus_mpa', 'REAL DEFAULT 207000'),
        ('pp_poisson_ratio', 'REAL DEFAULT 0.3'),
        ('pp_ctod_mm', 'REAL DEFAULT 0.254'),
        ('pf_elastic_modulus_mpa', 'REAL DEFAULT 207000'),
        ('pf_poisson_ratio', 'REAL DEFAULT 0.3'),
        ('pf_ctod_mm', 'REAL DEFAULT 0.254'),
        
        # Split ref_membrane_ratio for PP and PF
        ('ref_membrane_ratio_pp', 'REAL DEFAULT 0.80'),
        ('ref_membrane_ratio_pf', 'REAL DEFAULT 0.67'),
    ]
    
    if check_table_exists(conn, 'fatigue_sessions'):
        for col_name, col_type in new_columns:
            if not check_column_exists(conn, 'fatigue_sessions', col_name):
                conn.execute(f"""
                    ALTER TABLE fatigue_sessions 
                    ADD COLUMN {col_name} {col_type}
                """)
                logger.info(f"Added column: fatigue_sessions.{col_name}")
        
        # Create index for batch membership
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_fatigue_sessions_batch 
            ON fatigue_sessions(batch_id)
        """)
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_fatigue_sessions_updated 
            ON fatigue_sessions(updated_at DESC)
        """)
    
    # =======================================================================
    # STEP 4: Migrate data from old tables
    # =======================================================================
    
    # Migrate fatigue_joints -> fatigue_sessions
    if check_table_exists(conn, 'fatigue_joints'):
        cursor = conn.execute("""
            SELECT 
                j.session_id,
                j.joint_name,
                j.weld_type,
                j.initial_a_mm,
                j.initial_2c_mm,
                j.embedment_p_mm,
                j.crack_location,
                j.zone,
                j.last_analysis_id,
                j.inputs_hash
            FROM fatigue_joints j
        """)
        
        for row in cursor.fetchall():
            session_id = row[0]
            conn.execute("""
                UPDATE fatigue_sessions SET
                    name = COALESCE(name, ?),
                    weld_type = ?,
                    initial_a_mm = ?,
                    initial_2c_mm = ?,
                    embedment_p_mm = ?,
                    crack_location = ?,
                    zone = ?,
                    last_analysis_id = ?,
                    inputs_hash = ?
                WHERE id = ?
            """, (
                row[1],  # joint_name as name if not set
                row[2],  # weld_type
                row[3],  # initial_a_mm
                row[4],  # initial_2c_mm
                row[5],  # embedment_p_mm
                row[6],  # crack_location
                row[7],  # zone
                row[8],  # last_analysis_id
                row[9],  # inputs_hash
                session_id
            ))
        
        logger.info("Migrated data from fatigue_joints to fatigue_sessions")
    
    # Migrate fatigue_results -> fatigue_analyses
    if check_table_exists(conn, 'fatigue_results') and not _table_has_data(conn, 'fatigue_analyses'):
        conn.execute("""
            INSERT INTO fatigue_analyses (
                id, session_id, inputs_json, inputs_hash,
                remaining_life_years, failure_mode,
                final_a_mm, final_2c_mm, final_lr, final_kr,
                cycles_to_failure, histogram_loops,
                a_over_B, a_over_2c, kmat_mpa_sqrt_m,
                history_json, calculated_at, calculation_time_seconds
            )
            SELECT 
                r.id,
                r.session_id,
                COALESCE(r.inputs_json, '{}'),
                COALESCE(r.inputs_hash, ''),
                r.remaining_life_years,
                r.failure_mode,
                r.final_a_mm,
                r.final_2c_mm,
                r.final_lr,
                r.final_kr,
                r.cycles_to_failure,
                r.histogram_loops,
                r.a_over_B,
                r.a_over_2c,
                r.kmat_mpa_sqrt_m,
                r.history_json,
                r.completed_at,
                r.calculation_time_seconds
            FROM fatigue_results r
        """)
        logger.info("Migrated data from fatigue_results to fatigue_analyses")
    
    # Copy common material properties if split columns are empty
    if check_table_exists(conn, 'fatigue_sessions'):
        # Copy elastic_modulus_mpa to both pp and pf if they're NULL
        conn.execute("""
            UPDATE fatigue_sessions 
            SET pp_elastic_modulus_mpa = COALESCE(pp_elastic_modulus_mpa, elastic_modulus_mpa, 207000),
                pf_elastic_modulus_mpa = COALESCE(pf_elastic_modulus_mpa, elastic_modulus_mpa, 207000),
                pp_poisson_ratio = COALESCE(pp_poisson_ratio, poisson_ratio, 0.3),
                pf_poisson_ratio = COALESCE(pf_poisson_ratio, poisson_ratio, 0.3),
                pp_ctod_mm = COALESCE(pp_ctod_mm, ctod_mm, 0.254),
                pf_ctod_mm = COALESCE(pf_ctod_mm, ctod_mm, 0.254)
            WHERE pp_elastic_modulus_mpa IS NULL 
               OR pf_elastic_modulus_mpa IS NULL
        """)
        
        # Copy ref_membrane_ratio to pp if pf not set
        conn.execute("""
            UPDATE fatigue_sessions 
            SET ref_membrane_ratio_pp = COALESCE(ref_membrane_ratio_pp, ref_membrane_ratio, 0.80),
                ref_membrane_ratio_pf = COALESCE(ref_membrane_ratio_pf, 0.67)
            WHERE ref_membrane_ratio_pp IS NULL
        """)
        logger.info("Migrated common material properties to split columns")
    
    # =======================================================================
    # STEP 5: Update last_analysis_id references
    # =======================================================================
    
    # Update last_analysis_id in sessions to point to fatigue_analyses
    if check_table_exists(conn, 'fatigue_analyses'):
        conn.execute("""
            UPDATE fatigue_sessions 
            SET last_analysis_id = (
                SELECT a.id FROM fatigue_analyses a 
                WHERE a.session_id = fatigue_sessions.id 
                ORDER BY a.calculated_at DESC 
                LIMIT 1
            )
            WHERE last_analysis_id IS NULL
              AND EXISTS (
                SELECT 1 FROM fatigue_analyses a 
                WHERE a.session_id = fatigue_sessions.id
              )
        """)
        logger.info("Updated last_analysis_id references")
    
    logger.info("Fatigue table restructure complete!")


def _table_has_data(conn: sqlite3.Connection, table_name: str) -> bool:
    """Check if table has any data."""
    if not check_table_exists(conn, table_name):
        return False
    cursor = conn.execute(f"SELECT COUNT(*) FROM {table_name}")
    return cursor.fetchone()[0] > 0


# ===========================================================================
# Add to MIGRATIONS dict in migrations.py:
# 11: ("Restructure fatigue tables", migration_011_fatigue_restructure),
# ===========================================================================