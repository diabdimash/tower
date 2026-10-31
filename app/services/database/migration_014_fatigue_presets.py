# app/services/database/migration_014_fatigue_presets.py
"""Migration to add fatigue_presets table for saved configurations."""

import sqlite3
import logging

logger = logging.getLogger(__name__)


def migration_014_fatigue_presets(conn: sqlite3.Connection):
    """Create fatigue_presets table for saved configurations."""
    
    # Check if table already exists
    cursor = conn.execute("""
        SELECT name FROM sqlite_master 
        WHERE type='table' AND name='fatigue_presets'
    """)
    if cursor.fetchone():
        logger.info("Table fatigue_presets already exists, skipping creation")
        return
    
    # Create table
    conn.execute("""
        CREATE TABLE fatigue_presets (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL UNIQUE,
            description TEXT,
            preset_type TEXT DEFAULT 'simple' CHECK (preset_type IN ('simple', 'detailed')),
            config_json TEXT NOT NULL,
            is_default BOOLEAN DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Create indexes
    conn.execute("CREATE INDEX IF NOT EXISTS idx_presets_type ON fatigue_presets(preset_type)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_presets_default ON fatigue_presets(is_default)")
    
    logger.info("Created table: fatigue_presets")
    
    # Insert default presets
    default_presets = [
        (
            'preset_marine_standard',
            'Marine Standard',
            'Standard marine environment with -850mV CP',
            'simple',
            '''{
                "outer_diameter_mm": 323.85,
                "wall_thickness_mm": 31.75,
                "environment": "MARINE",
                "cathodic_protection": "-850",
                "water_depth_ft": 5000,
                "max_years": 60
            }''',
            1
        ),
        (
            'preset_marine_aggressive',
            'Marine Aggressive',
            'Marine environment with -1100mV CP (more aggressive)',
            'simple',
            '''{
                "outer_diameter_mm": 323.85,
                "wall_thickness_mm": 31.75,
                "environment": "MARINE",
                "cathodic_protection": "-1100",
                "water_depth_ft": 5000,
                "max_years": 60
            }''',
            0
        ),
        (
            'preset_air',
            'Air Environment',
            'Atmospheric/air environment (no CP)',
            'simple',
            '''{
                "outer_diameter_mm": 323.85,
                "wall_thickness_mm": 31.75,
                "environment": "AIR",
                "cathodic_protection": "FREE",
                "water_depth_ft": 0,
                "max_years": 60
            }''',
            0
        ),
        (
            'preset_detailed_marine',
            'Marine Full Config',
            'Complete marine configuration with all material and SCF parameters',
            'detailed',
            '''{
                "outer_diameter_mm": 323.85,
                "wall_thickness_mm": 31.75,
                "pp_yield_mpa": 555,
                "pp_ultimate_mpa": 625,
                "pp_elastic_modulus_mpa": 207000,
                "pp_poisson_ratio": 0.3,
                "pp_ctod_mm": 0.254,
                "pf_yield_mpa": 529,
                "pf_ultimate_mpa": 691,
                "pf_elastic_modulus_mpa": 207000,
                "pf_poisson_ratio": 0.3,
                "pf_ctod_mm": 0.254,
                "scf_pp_ktm": 1.1,
                "scf_pp_ktb": 1.0,
                "scf_pp_ksr": 1.1,
                "scf_pf_ktm": 1.1,
                "scf_pf_ktb": 1.0,
                "scf_pf_ksr": 1.1,
                "weld_attachment_length_mm": 10.0,
                "weld_hi_low_mm": 1.0,
                "weld_wt_tolerance_percent": 0.0,
                "environment": "MARINE",
                "cathodic_protection": "-850",
                "in_weld": 1,
                "water_depth_ft": 5000,
                "n_blocks": 1,
                "n_increments": 100,
                "max_years": 60,
                "bs7910_version": 2015
            }''',
            0
        ),
    ]
    
    for preset in default_presets:
        try:
            conn.execute("""
                INSERT OR IGNORE INTO fatigue_presets 
                (id, name, description, preset_type, config_json, is_default)
                VALUES (?, ?, ?, ?, ?, ?)
            """, preset)
        except Exception as e:
            logger.warning(f"Failed to insert preset {preset[0]}: {e}")
    
    logger.info("Inserted default presets")