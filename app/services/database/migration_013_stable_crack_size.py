# app/services/database/migration_013_stable_crack_size.py
"""
Migration 013: Add stable crack size columns to fatigue_analyses

Adds stable_a_mm and stable_2c_mm columns to track the last stable
crack size before failure (matches MATLAB Excel output).
"""

import sqlite3
import logging

logger = logging.getLogger(__name__)


def check_column_exists(conn: sqlite3.Connection, table_name: str, column_name: str) -> bool:
    """Check if a column exists in a table."""
    cursor = conn.execute(f"PRAGMA table_info({table_name})")
    columns = [row[1] for row in cursor.fetchall()]
    return column_name in columns


def migration_013_stable_crack_size(conn: sqlite3.Connection):
    """Add stable_a_mm and stable_2c_mm columns to fatigue_analyses."""
    
    if not check_column_exists(conn, 'fatigue_analyses', 'stable_a_mm'):
        conn.execute("""
            ALTER TABLE fatigue_analyses 
            ADD COLUMN stable_a_mm REAL DEFAULT 0
        """)
        logger.info("Added column: fatigue_analyses.stable_a_mm")
    
    if not check_column_exists(conn, 'fatigue_analyses', 'stable_2c_mm'):
        conn.execute("""
            ALTER TABLE fatigue_analyses 
            ADD COLUMN stable_2c_mm REAL DEFAULT 0
        """)
        logger.info("Added column: fatigue_analyses.stable_2c_mm")
    
    logger.info("Migration 013 complete: stable crack size columns added")