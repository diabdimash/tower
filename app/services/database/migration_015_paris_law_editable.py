# app/services/database/migration_015_paris_law_editable.py
"""
Migration 015: Add editable Paris law parameters and km_misalignment.

Adds columns to fatigue_sessions for:
1. Custom Paris law parameters (nullable - NULL means use standard from environment)
2. km_misalignment factor (nullable - NULL means use application default)

DESIGN: No database-level defaults - application code handles defaults.
NOTE: Pm0/Pb0 already exist as primary_membrane_mpa/primary_bending_mpa.
"""

import logging

logger = logging.getLogger(__name__)


def migration_015_paris_law_editable(conn):
    """Add Paris law columns and km_misalignment to fatigue_sessions."""
    
    # Check existing columns
    cursor = conn.execute("PRAGMA table_info(fatigue_sessions)")
    existing_columns = {row[1] for row in cursor.fetchall()}
    
    # New columns (all nullable, no defaults)
    new_columns = [
        ("paris_C1", "REAL"),           # Stage 1 coefficient
        ("paris_m1", "REAL"),           # Stage 1 exponent
        ("paris_C2", "REAL"),           # Stage 2 coefficient
        ("paris_m2", "REAL"),           # Stage 2 exponent
        ("paris_delta_K_th", "REAL"),   # Threshold ΔK (MPa√mm)
        ("paris_delta_K_trans", "REAL"), # Transition ΔK (MPa√mm)
        ("km_misalignment", "REAL"),    # Misalignment factor
    ]
    
    for col_name, col_type in new_columns:
        if col_name not in existing_columns:
            conn.execute(f"""
                ALTER TABLE fatigue_sessions 
                ADD COLUMN {col_name} {col_type}
            """)
            logger.info(f"Added column: fatigue_sessions.{col_name}")