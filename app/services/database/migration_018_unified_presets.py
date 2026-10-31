# app/services/database/migration_018_unified_presets.py
"""
Migration 018: Unified presets architecture.

- Create global `presets` table
- Seed manufacturer presets from riser_presets.py
- Add default_preset_id to batch_sessions
- Drop batch_presets table
"""

import json
import uuid
import logging

logger = logging.getLogger(__name__)

# Manufacturer preset data (from app/config/riser_presets.py)
MANUFACTURER_PRESETS = {
    'MR-6': {
        'Main Tube': {
            'Slick': {
                'external_diameter_in': 21.25,
                'internal_diameter_in': 19.25,
                'nominal_wall_in': 1.0,
                'years_service': 9,
                'corrosion_rate_lml_mm_per_yr': 0.231,
                's_mm': 9.5,
                'start_column': 10,
                'axial_tension_kips': 1465.0,
                'bending_my_ft_kips': 570.0,
                'collapse_pressure_psi': 1996.0,
                'von_mises_top_tension_kips': 2362.0,
                'von_mises_top_bending_ft_kips': 0.0,
                'top_internal_pressure_psi': 500.0,
                'von_mises_bottom_tension_kips': 683.0,
                'von_mises_bottom_bending_ft_kips': 570.0,
                'von_mises_bottom_pressure_psi': 3800.0,
            },
            'Buoyant': {
                'external_diameter_in': 21.25,
                'internal_diameter_in': 19.25,
                'nominal_wall_in': 1.0,
                'years_service': 9,
                'corrosion_rate_lml_mm_per_yr': 0.231,
                's_mm': 9.5,
                'start_column': 10,
                'axial_tension_kips': 1465.0,
                'bending_my_ft_kips': 570.0,
                'von_mises_top_tension_kips': 2362.0,
                'von_mises_top_bending_ft_kips': 0.0,
                'top_internal_pressure_psi': 500.0,
                'von_mises_bottom_tension_kips': 683.0,
                'von_mises_bottom_bending_ft_kips': 570.0,
                'von_mises_bottom_pressure_psi': 3800.0,
            }
        },
        'Choke/Kill Line': {
            'Standard': {
                'external_diameter_in': 6.5,
                'internal_diameter_in': 4.5,
                'nominal_wall_in': 1,
                'years_service': 9,
                'corrosion_rate_lml_mm_per_yr': 0.231,
                's_mm': 6,
                'start_column': 10,
                'axial_tension_kips': 270.0,
                'bending_my_ft_kips': 0.0,
                'von_mises_top_tension_kips': 492.0,
                'von_mises_top_bending_ft_kips': 0.0,
                'top_internal_pressure_psi': 10670.0,
                'von_mises_bottom_tension_kips': 125.0,
                'von_mises_bottom_bending_ft_kips': 15.0,
                'von_mises_bottom_pressure_psi': 15000.0,
            }
        },
        'Booster Line': {
            'Standard': {
                'external_diameter_in': 5,
                'internal_diameter_in': 4,
                'nominal_wall_in': 0.5,
                'years_service': 9,
                'corrosion_rate_lml_mm_per_yr': 0.285,
                's_mm': 6.0,
                'start_column': 10,
                'axial_tension_kips': 116.85,
                'bending_my_ft_kips': 0.0,
                'collapse_pressure_psi': 1996.0,
                'von_mises_top_tension_kips': 98.9,
                'von_mises_top_bending_ft_kips': 0.0,
                'top_internal_pressure_psi': 3170.0,
                'von_mises_bottom_tension_kips': 50.0,
                'von_mises_bottom_bending_ft_kips': 3.9,
                'von_mises_bottom_pressure_psi': 7500.0,
            }
        }
    },
    
    'HMF': {
        'Main Tube': {
            'Slick': {
                'external_diameter_in': 21.25,
                'internal_diameter_in': 19.25,
                'nominal_wall_in': 1.0,
                'years_service': 9,
                'corrosion_rate_lml_mm_per_yr': 0.231,
                's_mm': 9.5,
                'start_column': 10,
                'axial_tension_kips': 1465.0,
                'bending_my_ft_kips': 570.0,
                'collapse_pressure_psi': 1996.0,
                'von_mises_top_tension_kips': 2362.0,
                'von_mises_top_bending_ft_kips': 0.0,
                'top_internal_pressure_psi': 500.0,
                'von_mises_bottom_tension_kips': 683.0,
                'von_mises_bottom_bending_ft_kips': 570.0,
                'von_mises_bottom_pressure_psi': 3800.0,
            },
            'Buoyant': {
                'external_diameter_in': 21.25,
                'internal_diameter_in': 19.5,
                'nominal_wall_in': 0.875,
                'years_service': 9,
                'corrosion_rate_lml_mm_per_yr': 0.231,
                's_mm': 9.5,
                'start_column': 10,
                'axial_tension_kips': 1465.0,
                'bending_my_ft_kips': 570.0,
                'von_mises_top_tension_kips': 2362.0,
                'von_mises_top_bending_ft_kips': 0.0,
                'top_internal_pressure_psi': 500.0,
                'von_mises_bottom_tension_kips': 683.0,
                'von_mises_bottom_bending_ft_kips': 570.0,
                'von_mises_bottom_pressure_psi': 3800.0,
            }
        },
        'Choke/Kill Line': {
            'Standard': {
                'external_diameter_in': 6.5,
                'internal_diameter_in': 4.5,
                'nominal_wall_in': 1,
                'years_service': 9,
                'corrosion_rate_lml_mm_per_yr': 0.231,
                's_mm': 6,
                'start_column': 10,
                'axial_tension_kips': 270.0,
                'bending_my_ft_kips': 0.0,
                'von_mises_top_tension_kips': 492.0,
                'von_mises_top_bending_ft_kips': 0.0,
                'top_internal_pressure_psi': 10670.0,
                'von_mises_bottom_tension_kips': 125.0,
                'von_mises_bottom_bending_ft_kips': 15.0,
                'von_mises_bottom_pressure_psi': 15000.0,
            }
        },
        'Booster Line': {
            'Standard': {
                'external_diameter_in': 5,
                'internal_diameter_in': 4,
                'nominal_wall_in': 0.5,
                'years_service': 9,
                'corrosion_rate_lml_mm_per_yr': 0.285,
                's_mm': 6.0,
                'start_column': 10,
                'axial_tension_kips': 116.85,
                'bending_my_ft_kips': 0.0,
                'collapse_pressure_psi': 1996.0,
                'von_mises_top_tension_kips': 98.9,
                'von_mises_top_bending_ft_kips': 0.0,
                'top_internal_pressure_psi': 3170.0,
                'von_mises_bottom_tension_kips': 50.0,
                'von_mises_bottom_bending_ft_kips': 3.9,
                'von_mises_bottom_pressure_psi': 7500.0,
            }
        }
    },
    
    'FT-H': {
        'Main Tube': {
            'Slick': {
                'external_diameter_in': 21.25,
                'internal_diameter_in': 19.25,
                'nominal_wall_in': 1.0,
                'years_service': 9,
                'corrosion_rate_lml_mm_per_yr': 0.231,
                's_mm': 9.5,
                'start_column': 10,
                'axial_tension_kips': 1465.0,
                'bending_my_ft_kips': 570.0,
                'collapse_pressure_psi': 1996.0,
                'von_mises_top_tension_kips': 2362.0,
                'von_mises_top_bending_ft_kips': 0.0,
                'top_internal_pressure_psi': 500.0,
                'von_mises_bottom_tension_kips': 683.0,
                'von_mises_bottom_bending_ft_kips': 570.0,
                'von_mises_bottom_pressure_psi': 3800.0,
            },
            'Buoyant': {
                'external_diameter_in': 21.25,
                'internal_diameter_in': 19.25,
                'nominal_wall_in': 1.0,
                'years_service': 9,
                'corrosion_rate_lml_mm_per_yr': 0.231,
                's_mm': 9.5,
                'start_column': 10,
                'axial_tension_kips': 1465.0,
                'bending_my_ft_kips': 570.0,
                'von_mises_top_tension_kips': 2362.0,
                'von_mises_top_bending_ft_kips': 0.0,
                'top_internal_pressure_psi': 500.0,
                'von_mises_bottom_tension_kips': 683.0,
                'von_mises_bottom_bending_ft_kips': 570.0,
                'von_mises_bottom_pressure_psi': 3800.0,
            }
        },
        'Choke/Kill Line': {
            'Standard': {
                'external_diameter_in': 6.5,
                'internal_diameter_in': 4.5,
                'nominal_wall_in': 1,
                'years_service': 9,
                'corrosion_rate_lml_mm_per_yr': 0.231,
                's_mm': 6,
                'start_column': 10,
                'axial_tension_kips': 270.0,
                'bending_my_ft_kips': 0.0,
                'von_mises_top_tension_kips': 492.0,
                'von_mises_top_bending_ft_kips': 0.0,
                'top_internal_pressure_psi': 10670.0,
                'von_mises_bottom_tension_kips': 125.0,
                'von_mises_bottom_bending_ft_kips': 15.0,
                'von_mises_bottom_pressure_psi': 15000.0,
            }
        },
        'Booster Line': {
            'Standard': {
                'external_diameter_in': 5,
                'internal_diameter_in': 4,
                'nominal_wall_in': 0.5,
                'years_service': 9,
                'corrosion_rate_lml_mm_per_yr': 0.285,
                's_mm': 6.0,
                'start_column': 10,
                'axial_tension_kips': 116.85,
                'bending_my_ft_kips': 0.0,
                'collapse_pressure_psi': 1996.0,
                'von_mises_top_tension_kips': 98.9,
                'von_mises_top_bending_ft_kips': 0.0,
                'top_internal_pressure_psi': 3170.0,
                'von_mises_bottom_tension_kips': 50.0,
                'von_mises_bottom_bending_ft_kips': 3.9,
                'von_mises_bottom_pressure_psi': 7500.0,
            }
        }
    },
}


def migration_018_unified_presets(conn):
    """Unified presets migration."""
    
    # ===============================================================
    # STEP 1: Create global presets table
    # ===============================================================
    
    conn.execute("""
        CREATE TABLE IF NOT EXISTS presets (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL UNIQUE,
            description TEXT,
            
            -- Classification
            category TEXT DEFAULT 'Custom',
            manufacturer TEXT,
            pipe_type TEXT,
            joint_type TEXT,
            
            -- Configuration values (partial - riser-specific fields)
            inputs TEXT NOT NULL,
            
            -- System preset tracking (for reset to default)
            is_system INTEGER DEFAULT 0,
            system_defaults TEXT,
            
            -- User preferences
            is_favorite INTEGER DEFAULT 0,
            use_count INTEGER DEFAULT 0,
            last_used_at TIMESTAMP,
            
            -- Timestamps
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    conn.execute("CREATE INDEX IF NOT EXISTS idx_presets_category ON presets(category)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_presets_manufacturer ON presets(manufacturer)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_presets_favorite ON presets(is_favorite DESC, use_count DESC)")
    
    logger.info("Created presets table")
    
    # ===============================================================
    # STEP 2: Seed manufacturer presets
    # ===============================================================
    
    seeded_count = 0
    
    for manufacturer, pipes in MANUFACTURER_PRESETS.items():
        for pipe_type, joints in pipes.items():
            for joint_type, values in joints.items():
                preset_id = str(uuid.uuid4())
                
                # Build name
                if pipe_type == 'Main Tube':
                    name = f"{manufacturer} - {pipe_type} ({joint_type})"
                else:
                    name = f"{manufacturer} - {pipe_type}"
                
                inputs_json = json.dumps(values)
                
                # Check if exists (idempotent)
                existing = conn.execute(
                    "SELECT id FROM presets WHERE name = ?", (name,)
                ).fetchone()
                
                if not existing:
                    conn.execute("""
                        INSERT INTO presets 
                        (id, name, category, manufacturer, pipe_type, joint_type,
                         inputs, is_system, system_defaults)
                        VALUES (?, ?, 'Manufacturer', ?, ?, ?, ?, 1, ?)
                    """, (
                        preset_id, name, manufacturer, pipe_type, 
                        joint_type if pipe_type == 'Main Tube' else None,
                        inputs_json, inputs_json
                    ))
                    seeded_count += 1
    
    logger.info(f"Seeded {seeded_count} manufacturer presets")
    
    # ===============================================================
    # STEP 3: Add default_preset_id to batch_sessions
    # ===============================================================
    
    columns = [row[1] for row in conn.execute("PRAGMA table_info(batch_sessions)").fetchall()]
    
    if 'default_preset_id' not in columns:
        conn.execute("ALTER TABLE batch_sessions ADD COLUMN default_preset_id TEXT")
        logger.info("Added default_preset_id to batch_sessions")
    
    # ===============================================================
    # STEP 4: Migrate custom presets from batch_presets (if any exist)
    # ===============================================================
    
    table_exists = conn.execute("""
        SELECT name FROM sqlite_master 
        WHERE type='table' AND name='batch_presets'
    """).fetchone()
    
    if table_exists:
        # Migrate non-default, non-temp presets
        old_presets = conn.execute("""
            SELECT DISTINCT name, inputs
            FROM batch_presets
            WHERE name != 'default'
            AND name NOT LIKE 'inline_%'
            AND name NOT LIKE 'bulk_%'
            AND name NOT LIKE 'calc_%'
            AND name NOT LIKE 'updated_%'
        """).fetchall()
        
        migrated = 0
        for old in old_presets:
            try:
                old_inputs = json.loads(old['inputs']) if old['inputs'] else {}
                if not old_inputs:
                    continue
                
                new_name = f"Migrated: {old['name']}"
                counter = 1
                while conn.execute("SELECT 1 FROM presets WHERE name = ?", (new_name,)).fetchone():
                    counter += 1
                    new_name = f"Migrated: {old['name']} ({counter})"
                
                conn.execute("""
                    INSERT INTO presets (id, name, category, inputs, is_system)
                    VALUES (?, ?, 'Migrated', ?, 0)
                """, (str(uuid.uuid4()), new_name, json.dumps(old_inputs)))
                migrated += 1
            except Exception as e:
                logger.warning(f"Failed to migrate preset {old['name']}: {e}")
        
        if migrated:
            logger.info(f"Migrated {migrated} custom presets from batch_presets")
        
        # ===============================================================
        # STEP 5: Drop batch_presets table
        # ===============================================================
        
        conn.execute("DROP TABLE IF EXISTS batch_presets")
        logger.info("Dropped batch_presets table")
    
    logger.info("Migration 018 complete: Unified presets architecture")