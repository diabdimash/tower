"""Database migration system."""

import sqlite3
from typing import Callable
import logging
from .migration_011_fatigue_restructure import migration_011_fatigue_restructure
from .migration_012_remove_histogram_fk import migration_012_remove_histogram_fk
from .migration_013_stable_crack_size import migration_013_stable_crack_size
from .migration_014_fatigue_presets import migration_014_fatigue_presets
from .migration_015_paris_law_editable import migration_015_paris_law_editable
from .migration_016_preset_tracking import migration_016_preset_tracking

from .migration_017_batch_item_inputs import migration_017_batch_item_inputs
from .migration_018_unified_presets import migration_018_unified_presets
from .migration_019_fix_pressure_field import migration_019_fix_pressure_field
logger = logging.getLogger(__name__)


def check_column_exists(conn: sqlite3.Connection, table_name: str, column_name: str) -> bool:
    """Check if a column exists in a table."""
    cursor = conn.execute(f"PRAGMA table_info({table_name})")
    columns = [row[1] for row in cursor.fetchall()]
    return column_name in columns

def check_table_exists(conn: sqlite3.Connection, table_name: str) -> bool:
    """Check if a table exists in the database."""
    cursor = conn.execute("""
        SELECT name FROM sqlite_master 
        WHERE type='table' AND name=?
    """, (table_name,))
    return cursor.fetchone() is not None

def get_db_version(conn: sqlite3.Connection) -> int:
    """Get current database schema version."""
    try:
        cursor = conn.execute("SELECT version FROM schema_version ORDER BY version DESC LIMIT 1")
        result = cursor.fetchone()
        return result[0] if result else 0
    except sqlite3.OperationalError:
        # Table doesn't exist yet
        return 0


def set_db_version(conn: sqlite3.Connection, version: int, description: str):
    """Set database schema version."""
    conn.execute("""
        INSERT INTO schema_version (version, description) 
        VALUES (?, ?)
    """, (version, description))


# Migration functions
def migration_001_compression_tracking(conn: sqlite3.Connection):
    """Add compression tracking columns to batch_items."""
    columns_to_add = [
        ('is_compressed', 'INTEGER DEFAULT 0'),
        ('compressed_at', 'TIMESTAMP'),
        ('original_grid_size', 'TEXT'),
        ('compressed_grid_size', 'TEXT'),
    ]
    
    for column_name, column_type in columns_to_add:
        if not check_column_exists(conn, 'batch_items', column_name):
            conn.execute(f"""
                ALTER TABLE batch_items 
                ADD COLUMN {column_name} {column_type}
            """)
            logger.info(f"Added column: batch_items.{column_name}")


def migration_002_last_calc_input_hash(conn: sqlite3.Connection):
    """Add last_calc_input_hash column to sessions."""
    if not check_column_exists(conn, 'sessions', 'last_calc_input_hash'):
        conn.execute("""
            ALTER TABLE sessions 
            ADD COLUMN last_calc_input_hash TEXT
        """)
        logger.info("Added column: sessions.last_calc_input_hash")


# ===========================================================================
# FATIGUE MODULE MIGRATIONS
# ===========================================================================

def migration_003_fatigue_sessions(conn: sqlite3.Connection):
    """Create fatigue_sessions table for global fatigue analysis configuration."""
    if check_table_exists(conn, 'fatigue_sessions'):
        logger.info("Table fatigue_sessions already exists, skipping")
        return
    
    conn.execute("""
        CREATE TABLE fatigue_sessions (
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
            
            -- Material Properties - Pipe-Flange Weld  
            pf_yield_mpa REAL DEFAULT 529,
            pf_ultimate_mpa REAL DEFAULT 691,
            
            -- Common Material Properties
            elastic_modulus_mpa REAL DEFAULT 207000,
            poisson_ratio REAL DEFAULT 0.3,
            ctod_mm REAL DEFAULT 0.254,
            
            -- SCF Values - Pipe-Pipe [ktm, ktb, ksr]
            scf_pp_ktm REAL DEFAULT 1.1,
            scf_pp_ktb REAL DEFAULT 1.0,
            scf_pp_ksr REAL DEFAULT 1.1,
            
            -- SCF Values - Pipe-Flange [ktm, ktb, ksr]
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
            ref_bending_ratio REAL DEFAULT 0.0,
            primary_membrane_mpa REAL DEFAULT 444,
            primary_bending_mpa REAL DEFAULT 0,
            
            -- Analysis Control
            n_blocks INTEGER DEFAULT 1,
            n_increments INTEGER DEFAULT 100,
            max_years INTEGER DEFAULT 60,
            bs7910_version INTEGER DEFAULT 2015,
            
            -- Histogram Reference
            water_depth_ft REAL DEFAULT 5000,
            histogram_dataset_id TEXT,
            
            -- Statistics
            total_joints INTEGER DEFAULT 0,
            completed_joints INTEGER DEFAULT 0,
            
            -- Full configuration as JSON (for flexibility)
            config_json JSON,
            
            FOREIGN KEY (histogram_dataset_id) REFERENCES datasets(id)
        )
    """)
    logger.info("Created table: fatigue_sessions")


def migration_004_fatigue_joints(conn: sqlite3.Connection):
    """Create fatigue_joints table for individual joint definitions."""
    if check_table_exists(conn, 'fatigue_joints'):
        logger.info("Table fatigue_joints already exists, skipping")
        return
    
    conn.execute("""
        CREATE TABLE fatigue_joints (
            id TEXT PRIMARY KEY,
            session_id TEXT NOT NULL,
            
            -- Joint Identification
            joint_name TEXT NOT NULL,
            
            -- Weld Type: 'A' (Box), 'B' (Pipe-Pipe), 'C' (Pin)
            weld_type TEXT NOT NULL CHECK (weld_type IN ('A', 'B', 'C')),
            
            -- Initial Crack Dimensions (mm)
            initial_a_mm REAL NOT NULL,
            initial_2c_mm REAL NOT NULL,
            embedment_p_mm REAL DEFAULT 0,
            
            -- Crack Location: 'EXT', 'INT', 'EMB', 'PLT', 'EPL'
            crack_location TEXT NOT NULL,
            
            -- Fatigue Zone: 'A', 'B', 'C', 'D', 'E'
            zone TEXT NOT NULL CHECK (zone IN ('A', 'B', 'C', 'D', 'E')),
            
            -- Optional Overrides (JSON)
            material_override_json JSON,
            scf_override_json JSON,
            loading_override_json JSON,
            
            -- Status
            status TEXT DEFAULT 'pending' CHECK (status IN ('pending', 'processing', 'complete', 'error')),
            error_message TEXT,
            
            -- Link to last analysis result
            last_analysis_id TEXT,
            
            -- Order in list
            sort_order INTEGER DEFAULT 0,
            
            -- Timestamps
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            
            FOREIGN KEY (session_id) REFERENCES fatigue_sessions(id) ON DELETE CASCADE
        )
    """)
    
    # Create index for faster lookups
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_fatigue_joints_session 
        ON fatigue_joints(session_id)
    """)
    
    logger.info("Created table: fatigue_joints")


def migration_005_fatigue_results(conn: sqlite3.Connection):
    """Create fatigue_results table for analysis results."""
    if check_table_exists(conn, 'fatigue_results'):
        logger.info("Table fatigue_results already exists, skipping")
        return
    
    conn.execute("""
        CREATE TABLE fatigue_results (
            id TEXT PRIMARY KEY,
            session_id TEXT NOT NULL,
            joint_id TEXT NOT NULL,
            
            -- Input snapshot (for reproducibility)
            inputs_json JSON NOT NULL,
            inputs_hash TEXT,
            
            -- Final Crack State
            final_a_mm REAL,
            final_2c_mm REAL,
            
            -- Life Results
            cycles_to_failure REAL,
            remaining_life_years REAL,
            histogram_loops INTEGER,
            
            -- Geometry Ratios at Failure
            a_over_B REAL,
            a_over_2c REAL,
            
            -- FAD State at Failure
            final_lr REAL,
            final_kr REAL,
            
            -- Failure Mode: 'STABLE', 'FAD_EXCEEDED', 'CRACK_THROUGH', 'GEOMETRY_LIMIT', 'MAX_YEARS'
            failure_mode TEXT,
            
            -- Material Parameters Used
            kmat_mpa_sqrt_m REAL,
            paris_law_json JSON,
            
            -- History File Reference (Parquet)
            history_file TEXT,
            
            -- Timing
            started_at TIMESTAMP,
            completed_at TIMESTAMP,
            calculation_time_seconds REAL,
            
            FOREIGN KEY (session_id) REFERENCES fatigue_sessions(id) ON DELETE CASCADE,
            FOREIGN KEY (joint_id) REFERENCES fatigue_joints(id) ON DELETE CASCADE
        )
    """)
    
    # Create indexes
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_fatigue_results_session 
        ON fatigue_results(session_id)
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_fatigue_results_joint 
        ON fatigue_results(joint_id)
    """)
    
    logger.info("Created table: fatigue_results")


def migration_006_fatigue_histograms(conn: sqlite3.Connection):
    """Create fatigue_histograms table for histogram dataset metadata."""
    if check_table_exists(conn, 'fatigue_histograms'):
        logger.info("Table fatigue_histograms already exists, skipping")
        return
    
    conn.execute("""
        CREATE TABLE fatigue_histograms (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            description TEXT,
            
            -- Source information
            source_path TEXT,
            source_type TEXT DEFAULT 'directory',
            
            -- Available depths (JSON array)
            available_depths_ft JSON,
            
            -- Available zones (JSON array)
            available_zones JSON,
            
            -- Data storage (Parquet file path or embedded JSON)
            data_file TEXT,
            data_json JSON,
            
            -- Metadata
            total_bins INTEGER,
            total_cycles_per_year REAL,
            
            -- Timestamps
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    logger.info("Created table: fatigue_histograms")


def migration_007_add_analysis_type_to_batch(conn: sqlite3.Connection):
    """Add analysis_type column to batch_sessions for multi-module support."""
    if not check_column_exists(conn, 'batch_sessions', 'analysis_type'):
        conn.execute("""
            ALTER TABLE batch_sessions 
            ADD COLUMN analysis_type TEXT DEFAULT 'corrosion_lml'
        """)
        logger.info("Added column: batch_sessions.analysis_type")

def migrate_008_add_history_json(conn: sqlite3.Connection):
    """Add history_json column to fatigue_results for chart data persistence."""
    
    # Check if column already exists
    cursor = conn.execute("PRAGMA table_info(fatigue_results)")
    columns = [row[1] for row in cursor.fetchall()]
    
    if 'history_json' not in columns:
        conn.execute("""
            ALTER TABLE fatigue_results 
            ADD COLUMN history_json TEXT
        """)
        print("Added history_json column to fatigue_results")
    
    conn.commit()

def migration_009_histogram_snapshot_path(conn: sqlite3.Connection):
    """Add histogram_snapshot_path column for managed histogram storage."""
    if not check_column_exists(conn, 'fatigue_sessions', 'histogram_snapshot_path'):
        conn.execute("""
            ALTER TABLE fatigue_sessions 
            ADD COLUMN histogram_snapshot_path TEXT
        """)
        logger.info("Added column: fatigue_sessions.histogram_snapshot_path")

def migration_010_joint_inputs_hash(conn: sqlite3.Connection):
    """Add inputs_hash column to fatigue_joints for change detection."""
    if not check_column_exists(conn, 'fatigue_joints', 'inputs_hash'):
        conn.execute("""
            ALTER TABLE fatigue_joints 
            ADD COLUMN inputs_hash TEXT
        """)
        logger.info("Added column: fatigue_joints.inputs_hash")

# Migration registry: version -> (description, function)
# MIGRATIONS = {
#     1: ("Add compression tracking to batch_items", migration_001_compression_tracking),
#     2: ("Add last_calc_input_hash to sessions", migration_002_last_calc_input_hash),
# }

MIGRATIONS = {
    1: ("Add compression tracking to batch_items", migration_001_compression_tracking),
    2: ("Add last_calc_input_hash to sessions", migration_002_last_calc_input_hash),
    3: ("Create fatigue_sessions table", migration_003_fatigue_sessions),
    4: ("Create fatigue_joints table", migration_004_fatigue_joints),
    5: ("Create fatigue_results table", migration_005_fatigue_results),
    6: ("Create fatigue_histograms table", migration_006_fatigue_histograms),
    7: ("Add analysis_type to batch_sessions", migration_007_add_analysis_type_to_batch),
    8: ("Add history_json to fatigue_results", migrate_008_add_history_json),
    9: ("Add histogram_snapshot_path", migration_009_histogram_snapshot_path), 
    10: ("Add inputs_hash to fatigue_joints", migration_010_joint_inputs_hash),
    11: ("Restructure fatigue tables", migration_011_fatigue_restructure),
    12: ("Remove FK from histogram_dataset_id", migration_012_remove_histogram_fk),
    13: ("Add stable crack size columns", migration_013_stable_crack_size),  
    14: ("Add fatigue_presets table", migration_014_fatigue_presets),
    15: ("Add Paris law and km_misalignment columns", migration_015_paris_law_editable), 
    16: ("Add preset tracking to fatigue sessions", migration_016_preset_tracking),
    17: ("Add per-item inputs to batch_items", migration_017_batch_item_inputs),
    18: ("Unified presets architecture", migration_018_unified_presets),
    19: ("Fix Von Mises top pressure field name", migration_019_fix_pressure_field),
}


def run_migrations(conn: sqlite3.Connection):
    """Run all pending migrations in order."""
    current_version = get_db_version(conn)
    
    # Get all pending migrations
    pending_migrations = [(v, desc, func) for v, (desc, func) in MIGRATIONS.items() 
                         if v > current_version]
    
    if not pending_migrations:
        logger.info(f"Database is up to date (version {current_version})")
        return
    
    logger.info(f"Running {len(pending_migrations)} pending migrations...")
    
    for version, description, migration_func in sorted(pending_migrations):
        logger.info(f"Running migration {version}: {description}")
        
        try:
            migration_func(conn)
            set_db_version(conn, version, description)
            logger.info(f"OK Migration {version} complete")
        except Exception as e:
            logger.error(f"X Migration {version} failed: {e}")
            raise
    
    logger.info(f"All migrations complete. Database version: {get_db_version(conn)}")