# app/services/database/migration_016_preset_tracking.py
"""
Migration 016: Add preset tracking to fatigue sessions.

Adds applied_preset_id column to track which preset was applied to each session.
This enables "Modified" detection and "Reset to Preset" functionality in batch mode.

No foreign key constraint intentionally - handles deleted presets gracefully.
When a preset is deleted, sessions keep the orphaned reference which UI shows as "(deleted)".
"""

import sqlite3
import logging

logger = logging.getLogger(__name__)


def check_column_exists(conn: sqlite3.Connection, table_name: str, column_name: str) -> bool:
    """Check if a column exists in a table."""
    cursor = conn.execute(f"PRAGMA table_info({table_name})")
    columns = [row[1] for row in cursor.fetchall()]
    return column_name in columns


def check_index_exists(conn: sqlite3.Connection, index_name: str) -> bool:
    """Check if an index exists in the database."""
    cursor = conn.execute("""
        SELECT name FROM sqlite_master 
        WHERE type='index' AND name=?
    """, (index_name,))
    return cursor.fetchone() is not None


def migration_016_preset_tracking(conn: sqlite3.Connection):
    """
    Add preset tracking column to fatigue_sessions.
    
    Adds:
    - applied_preset_id: TEXT (nullable) - references fatigue_presets.id
    - Index on applied_preset_id for fast lookups
    
    No foreign key constraint to handle deleted presets gracefully.
    """
    
    # Add applied_preset_id column
    if not check_column_exists(conn, 'fatigue_sessions', 'applied_preset_id'):
        conn.execute("""
            ALTER TABLE fatigue_sessions 
            ADD COLUMN applied_preset_id TEXT
        """)
        logger.info("Added column: fatigue_sessions.applied_preset_id")
    else:
        logger.info("Column fatigue_sessions.applied_preset_id already exists, skipping")
    
    # Add index for fast lookups (finding sessions using a preset)
    if not check_index_exists(conn, 'idx_fatigue_sessions_applied_preset'):
        conn.execute("""
            CREATE INDEX idx_fatigue_sessions_applied_preset 
            ON fatigue_sessions(applied_preset_id)
        """)
        logger.info("Created index: idx_fatigue_sessions_applied_preset")
    else:
        logger.info("Index idx_fatigue_sessions_applied_preset already exists, skipping")