"""Migration 019: Fix Von Mises top pressure field name.

The preset system stored Von Mises top pressure as 'top_internal_pressure_psi'
(a hydrostatic field) instead of 'von_mises_top_pressure_psi'. This caused
preset values to land in the wrong calc screen field.

Renames the key in all JSON inputs across presets, batch_items, and sessions.
"""

import json
import sqlite3
import logging

logger = logging.getLogger(__name__)


def migration_019_fix_pressure_field(conn: sqlite3.Connection):
    """Rename top_internal_pressure_psi to von_mises_top_pressure_psi in JSON inputs."""
    
    tables = [
        ('presets', 'id', 'inputs'),
        ('batch_items', 'id', 'inputs'),
        ('sessions', 'id', 'current_inputs'),
    ]
    
    total_fixed = 0
    
    for table, pk, column in tables:
        rows = conn.execute(
            f"SELECT {pk}, {column} FROM {table} WHERE {column} IS NOT NULL"
        ).fetchall()
        
        count = 0
        for row in rows:
            inputs = json.loads(row[column]) if row[column] else {}
            
            if 'top_internal_pressure_psi' in inputs and 'von_mises_top_pressure_psi' not in inputs:
                inputs['von_mises_top_pressure_psi'] = inputs.pop('top_internal_pressure_psi')
                conn.execute(
                    f"UPDATE {table} SET {column} = ? WHERE {pk} = ?",
                    (json.dumps(inputs), row[pk])
                )
                count += 1
        
        if count:
            logger.info(f"  Fixed {count} rows in {table}")
            total_fixed += count
    
    logger.info(f"Migration 019: renamed pressure field in {total_fixed} total rows")