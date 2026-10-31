"""Migration 017: Add per-item inputs to batch_items.

Each batch item gets its own inputs JSON column, eliminating
shared preset mutation bugs. The batch_presets table remains
as reusable templates.
"""
import sqlite3
import logging

logger = logging.getLogger(__name__)


def check_column_exists(conn: sqlite3.Connection, table_name: str, column_name: str) -> bool:
    cursor = conn.execute(f"PRAGMA table_info({table_name})")
    columns = [row[1] for row in cursor.fetchall()]
    return column_name in columns


def migration_017_batch_item_inputs(conn: sqlite3.Connection):
    """Add per-item inputs column to batch_items and backfill from presets."""
    
    # 1. Add the column
    if not check_column_exists(conn, 'batch_items', 'inputs'):
        conn.execute("ALTER TABLE batch_items ADD COLUMN inputs JSON")
        logger.info("Added column: batch_items.inputs")
    
    # 2. Backfill existing items from their current preset
    updated = conn.execute("""
        UPDATE batch_items 
        SET inputs = (
            SELECT bp.inputs 
            FROM batch_presets bp 
            WHERE bp.batch_session_id = batch_items.batch_session_id 
            AND bp.name = batch_items.preset_name
        )
        WHERE inputs IS NULL
    """).rowcount
    
    logger.info(f"Backfilled {updated} batch items with preset inputs")