"""
Migration 012: Remove FK constraint from histogram_dataset_id

The histogram_dataset_id field is used as a path/identifier, not a FK to datasets table.
SQLite doesn't support dropping FK constraints, so we recreate the table.
"""

import sqlite3
import logging

logger = logging.getLogger(__name__)


def check_table_exists(conn: sqlite3.Connection, table_name: str) -> bool:
    """Check if a table exists."""
    cursor = conn.execute("""
        SELECT name FROM sqlite_master 
        WHERE type='table' AND name=?
    """, (table_name,))
    return cursor.fetchone() is not None


def migration_012_remove_histogram_fk(conn: sqlite3.Connection):
    """
    Remove FOREIGN KEY constraint from histogram_dataset_id.
    
    SQLite doesn't support ALTER TABLE DROP CONSTRAINT, so we:
    1. Create new table without FK
    2. Copy data
    3. Drop old table
    4. Rename new table
    """
    
    if not check_table_exists(conn, 'fatigue_sessions'):
        logger.info("fatigue_sessions doesn't exist, skipping migration")
        return
    
    logger.info("Removing FK constraint from histogram_dataset_id...")
    
    # Step 1: Create new table without FK constraint
    conn.execute("""
        CREATE TABLE fatigue_sessions_new (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            
            -- Pipe Geometry (mm)
            outer_diameter_mm REAL,
            wall_thickness_mm REAL,
            
            -- Material Properties - Pipe-Pipe Weld
            pp_yield_mpa REAL DEFAULT 555,
            pp_ultimate_mpa REAL DEFAULT 625,
            pp_elastic_modulus_mpa REAL DEFAULT 207000,
            pp_poisson_ratio REAL DEFAULT 0.3,
            pp_ctod_mm REAL DEFAULT 0.254,
            
            -- Material Properties - Pipe-Flange Weld  
            pf_yield_mpa REAL DEFAULT 529,
            pf_ultimate_mpa REAL DEFAULT 691,
            pf_elastic_modulus_mpa REAL DEFAULT 207000,
            pf_poisson_ratio REAL DEFAULT 0.3,
            pf_ctod_mm REAL DEFAULT 0.254,
            
            -- Legacy common material (for backward compat)
            elastic_modulus_mpa REAL DEFAULT 207000,
            poisson_ratio REAL DEFAULT 0.3,
            ctod_mm REAL DEFAULT 0.254,
            
            -- SCF Values - Pipe-Pipe
            scf_pp_ktm REAL DEFAULT 1.1,
            scf_pp_ktb REAL DEFAULT 1.0,
            scf_pp_ksr REAL DEFAULT 1.1,
            
            -- SCF Values - Pipe-Flange
            scf_pf_ktm REAL DEFAULT 1.1,
            scf_pf_ktb REAL DEFAULT 1.0,
            scf_pf_ksr REAL DEFAULT 1.1,
            
            -- Weld Geometry
            weld_attachment_length_mm REAL DEFAULT 10.0,
            weld_hi_low_mm REAL DEFAULT 1.0,
            weld_wt_tolerance_percent REAL DEFAULT 0.0,
            
            -- Environment Settings
            environment TEXT DEFAULT 'MARINE',
            in_weld INTEGER DEFAULT 1,
            cathodic_protection TEXT DEFAULT '-850',
            
            -- Reference Loading
            ref_membrane_ratio REAL DEFAULT 0.8,
            ref_membrane_ratio_pp REAL DEFAULT 0.80,
            ref_membrane_ratio_pf REAL DEFAULT 0.67,
            ref_bending_ratio REAL DEFAULT 0.0,
            primary_membrane_mpa REAL DEFAULT 444,
            primary_bending_mpa REAL DEFAULT 0,
            
            -- Analysis Control
            n_blocks INTEGER DEFAULT 1,
            n_increments INTEGER DEFAULT 100,
            max_years INTEGER DEFAULT 60,
            bs7910_version INTEGER DEFAULT 2015,
            
            -- Histogram Reference (NO FK - just a path/identifier)
            water_depth_ft REAL DEFAULT 5000,
            histogram_dataset_id TEXT,
            histogram_snapshot_path TEXT,
            
            -- Joint fields (merged from fatigue_joints)
            weld_type TEXT DEFAULT 'B',
            initial_a_mm REAL DEFAULT 0.5,
            initial_2c_mm REAL DEFAULT 2.0,
            embedment_p_mm REAL DEFAULT 0,
            crack_location TEXT DEFAULT 'EXT',
            zone TEXT DEFAULT 'A',
            
            -- State tracking
            inputs_hash TEXT,
            last_analysis_id TEXT,
            
            -- Batch membership
            batch_id TEXT,
            batch_sort_order INTEGER,
            
            -- Statistics
            total_joints INTEGER DEFAULT 0,
            completed_joints INTEGER DEFAULT 0,
            
            -- Full configuration as JSON (for flexibility)
            config_json JSON
        )
    """)
    
    # Step 2: Copy all data from old table
    conn.execute("""
        INSERT INTO fatigue_sessions_new 
        SELECT 
            id, name, created_at, updated_at,
            outer_diameter_mm, wall_thickness_mm,
            pp_yield_mpa, pp_ultimate_mpa, 
            COALESCE(pp_elastic_modulus_mpa, elastic_modulus_mpa, 207000),
            COALESCE(pp_poisson_ratio, poisson_ratio, 0.3),
            COALESCE(pp_ctod_mm, ctod_mm, 0.254),
            pf_yield_mpa, pf_ultimate_mpa,
            COALESCE(pf_elastic_modulus_mpa, elastic_modulus_mpa, 207000),
            COALESCE(pf_poisson_ratio, poisson_ratio, 0.3),
            COALESCE(pf_ctod_mm, ctod_mm, 0.254),
            elastic_modulus_mpa, poisson_ratio, ctod_mm,
            scf_pp_ktm, scf_pp_ktb, scf_pp_ksr,
            scf_pf_ktm, scf_pf_ktb, scf_pf_ksr,
            weld_attachment_length_mm, weld_hi_low_mm, weld_wt_tolerance_percent,
            environment, in_weld, cathodic_protection,
            ref_membrane_ratio, 
            COALESCE(ref_membrane_ratio_pp, ref_membrane_ratio, 0.80),
            COALESCE(ref_membrane_ratio_pf, 0.67),
            ref_bending_ratio,
            primary_membrane_mpa, primary_bending_mpa,
            n_blocks, n_increments, max_years, bs7910_version,
            water_depth_ft, histogram_dataset_id, histogram_snapshot_path,
            weld_type, initial_a_mm, initial_2c_mm, embedment_p_mm,
            crack_location, zone,
            inputs_hash, last_analysis_id,
            batch_id, batch_sort_order,
            total_joints, completed_joints,
            config_json
        FROM fatigue_sessions
    """)
    
    # Step 3: Drop old table
    conn.execute("DROP TABLE fatigue_sessions")
    
    # Step 4: Rename new table
    conn.execute("ALTER TABLE fatigue_sessions_new RENAME TO fatigue_sessions")
    
    # Step 5: Recreate indexes
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_fatigue_sessions_batch 
        ON fatigue_sessions(batch_id)
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_fatigue_sessions_updated 
        ON fatigue_sessions(updated_at DESC)
    """)
    
    logger.info("Successfully removed FK constraint from histogram_dataset_id")