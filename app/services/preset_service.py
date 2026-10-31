# app/services/preset_service.py
"""
Unified Preset Service - single source of truth for all presets.

Replaces:
- app/config/riser_presets.py (hardcoded manufacturer presets)
- batch_presets table (per-batch presets)

Used by:
- calc_screen.py (single mode dropdowns)
- batch_screen.py (apply presets to items)
- batch_service.py (default inputs when adding files)
"""

import json
import uuid
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)


class PresetService:
    """Unified preset management."""
    
    def __init__(self, db):
        self.db = db
    
    # ===============================================================
    # QUERIES
    # ===============================================================
    
    def list_presets(self, category: str = None, manufacturer: str = None,
                    favorites_only: bool = False) -> List[Dict]:
        """List presets with optional filters."""
        query = "SELECT * FROM presets WHERE 1=1"
        params = []
        
        if category:
            query += " AND category = ?"
            params.append(category)
        
        if manufacturer:
            query += " AND manufacturer = ?"
            params.append(manufacturer)
        
        if favorites_only:
            query += " AND is_favorite = 1"
        
        query += " ORDER BY is_favorite DESC, category, use_count DESC, name"
        
        with self.db.get_connection() as conn:
            rows = conn.execute(query, params).fetchall()
        
        return [self._row_to_dict(row) for row in rows]
    
    def get_preset(self, preset_id: str) -> Optional[Dict]:
        """Get preset by ID."""
        with self.db.get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM presets WHERE id = ?", (preset_id,)
            ).fetchone()
        return self._row_to_dict(row) if row else None
    
    def get_preset_by_name(self, name: str) -> Optional[Dict]:
        """Get preset by name."""
        with self.db.get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM presets WHERE name = ?", (name,)
            ).fetchone()
        return self._row_to_dict(row) if row else None
    
    def get_preset_inputs(self, preset_id: str) -> Optional[Dict]:
        """Get just the inputs dict for a preset."""
        preset = self.get_preset(preset_id)
        return preset['inputs'] if preset else None
    
    def search_presets(self, query: str) -> List[Dict]:
        """Search by name, manufacturer, or pipe type."""
        search = f"%{query}%"
        with self.db.get_connection() as conn:
            rows = conn.execute("""
                SELECT * FROM presets 
                WHERE name LIKE ? OR manufacturer LIKE ? OR pipe_type LIKE ?
                ORDER BY is_favorite DESC, use_count DESC, name
            """, (search, search, search)).fetchall()
        return [self._row_to_dict(row) for row in rows]
    
    # ===============================================================
    # DROPDOWN HELPERS (replaces riser_presets.py functions)
    # ===============================================================
    def get_dropdown_options(self) -> Dict[str, str]:
        """Get riser model dropdown options: ONLY favorite manufacturers."""
        options = {}
        
        for mfr in self.get_favorite_manufacturers():
            options[f"mfr:{mfr}"] = mfr  # No need for ★ since ALL are favorites
        
        return options

    def get_manufacturers(self) -> List[str]:
        """Get unique manufacturers for dropdown."""
        with self.db.get_connection() as conn:
            rows = conn.execute("""
                SELECT DISTINCT manufacturer FROM presets 
                WHERE manufacturer IS NOT NULL 
                ORDER BY manufacturer
            """).fetchall()
        return [r['manufacturer'] for r in rows]
    
    def get_pipe_types(self, manufacturer: str = None) -> List[str]:
        """Get pipe types, optionally for a manufacturer."""
        with self.db.get_connection() as conn:
            if manufacturer:
                rows = conn.execute("""
                    SELECT DISTINCT pipe_type FROM presets 
                    WHERE manufacturer = ? AND pipe_type IS NOT NULL
                    ORDER BY pipe_type
                """, (manufacturer,)).fetchall()
            else:
                rows = conn.execute("""
                    SELECT DISTINCT pipe_type FROM presets 
                    WHERE pipe_type IS NOT NULL 
                    ORDER BY pipe_type
                """).fetchall()
        
        result = [r['pipe_type'] for r in rows]
        
        # Return default list if no presets found
        if not result:
            return ['Main Tube', 'Choke/Kill Line', 'Booster Line']
        
        return result
    
    def get_joint_types(self, manufacturer: str = None, pipe_type: str = None) -> List[str]:
        """Get joint types with optional filters."""
        query = "SELECT DISTINCT joint_type FROM presets WHERE joint_type IS NOT NULL"
        params = []
        
        if manufacturer:
            query += " AND manufacturer = ?"
            params.append(manufacturer)
        if pipe_type:
            query += " AND pipe_type = ?"
            params.append(pipe_type)
        
        query += " ORDER BY joint_type"
        
        with self.db.get_connection() as conn:
            rows = conn.execute(query, params).fetchall()
        
        result = [r['joint_type'] for r in rows]
        
        # Return default list if no presets found
        if not result and pipe_type == 'Main Tube':
            return ['Slick', 'Buoyant']
        
        return result
    
    def get_preset_by_config(self, manufacturer: str, pipe_type: str, 
                            joint_type: str = None) -> Optional[Dict]:
        """
        Get preset by manufacturer/pipe/joint configuration.
        This replaces get_preset() from riser_presets.py
        """
        with self.db.get_connection() as conn:
            if pipe_type == 'Main Tube' and joint_type:
                row = conn.execute("""
                    SELECT * FROM presets 
                    WHERE manufacturer = ? AND pipe_type = ? AND joint_type = ?
                """, (manufacturer, pipe_type, joint_type)).fetchone()
            else:
                # For non-Main Tube pipes, joint_type is stored as NULL or 'Standard'
                row = conn.execute("""
                    SELECT * FROM presets 
                    WHERE manufacturer = ? AND pipe_type = ? 
                    AND (joint_type IS NULL OR joint_type = 'Standard')
                """, (manufacturer, pipe_type)).fetchone()
        
        return self._row_to_dict(row) if row else None
    
    def requires_joint_selection(self, pipe_type: str) -> bool:
        """Check if pipe type requires joint selection. Replaces riser_presets version."""
        return pipe_type == 'Main Tube'
    
    def has_presets(self, manufacturer: str) -> bool:
        """Check if manufacturer has any presets. Replaces riser_presets version."""
        with self.db.get_connection() as conn:
            row = conn.execute(
                "SELECT 1 FROM presets WHERE manufacturer = ? LIMIT 1",
                (manufacturer,)
            ).fetchone()
        return row is not None
    
    # ===============================================================
    # CREATE / UPDATE / DELETE
    # ===============================================================
    
    def create_preset(self, name: str, inputs: Dict,
                     description: str = None,
                     category: str = 'Custom',
                     manufacturer: str = None,
                     pipe_type: str = None,
                     joint_type: str = None) -> str:
        """Create a new preset."""
        preset_id = str(uuid.uuid4())
        
        with self.db.get_connection() as conn:
            conn.execute("""
                INSERT INTO presets 
                (id, name, description, category, manufacturer, pipe_type, joint_type,
                 inputs, is_system, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
            """, (
                preset_id, name, description, category,
                manufacturer, pipe_type, joint_type,
                json.dumps(self._sanitize(inputs))
            ))
            conn.commit()
        
        logger.info(f"Created preset: {name} ({preset_id})")
        return preset_id
    
    def update_preset(self, preset_id: str, updates: Dict) -> bool:
        """Update a preset (all presets are editable)."""
        allowed = {'name', 'description', 'category', 'manufacturer', 
                  'pipe_type', 'joint_type', 'inputs', 'is_favorite'}
        
        filtered = {k: v for k, v in updates.items() if k in allowed}
        if not filtered:
            return False
        
        if 'inputs' in filtered and isinstance(filtered['inputs'], dict):
            filtered['inputs'] = json.dumps(self._sanitize(filtered['inputs']))
        
        set_clause = ', '.join(f"{k} = ?" for k in filtered.keys())
        values = list(filtered.values()) + [preset_id]
        
        with self.db.get_connection() as conn:
            conn.execute(f"""
                UPDATE presets SET {set_clause}, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, values)
            conn.commit()
        
        return True
    
    def delete_preset(self, preset_id: str) -> bool:
        """Delete a preset."""
        with self.db.get_connection() as conn:
            result = conn.execute("DELETE FROM presets WHERE id = ?", (preset_id,))
            conn.commit()
        return result.rowcount > 0
    
    def duplicate_preset(self, preset_id: str, new_name: str = None) -> str:
        """Duplicate a preset."""
        original = self.get_preset(preset_id)
        if not original:
            raise ValueError(f"Preset not found: {preset_id}")
        
        name = new_name or f"{original['name']} (Copy)"
        
        # Ensure unique name
        base, counter = name, 1
        while self.get_preset_by_name(name):
            counter += 1
            name = f"{base} {counter}"
        
        return self.create_preset(
            name=name,
            inputs=original['inputs'],
            description=original.get('description'),
            category='Custom',
            manufacturer=original.get('manufacturer'),
            pipe_type=original.get('pipe_type'),
            joint_type=original.get('joint_type'),
        )
    
    def reset_to_default(self, preset_id: str) -> bool:
        """Reset a system preset to its original values."""
        with self.db.get_connection() as conn:
            preset = conn.execute(
                "SELECT is_system, system_defaults FROM presets WHERE id = ?",
                (preset_id,)
            ).fetchone()
            
            if not preset or not preset['is_system'] or not preset['system_defaults']:
                return False
            
            conn.execute("""
                UPDATE presets SET inputs = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (preset['system_defaults'], preset_id))
            conn.commit()
        
        return True
    
    # ===============================================================
    # USAGE TRACKING
    # ===============================================================
    
    def record_usage(self, preset_id: str) -> None:
        """Record that a preset was used."""
        with self.db.get_connection() as conn:
            conn.execute("""
                UPDATE presets 
                SET use_count = use_count + 1, last_used_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (preset_id,))
            conn.commit()
    
    def toggle_favorite(self, preset_id: str) -> bool:
        """Toggle favorite status."""
        with self.db.get_connection() as conn:
            conn.execute("""
                UPDATE presets 
                SET is_favorite = NOT is_favorite, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (preset_id,))
            conn.commit()
        return True
    
    # ===============================================================
    # CATEGORIES
    # ===============================================================
    
    def get_categories(self) -> List[str]:
        """Get preset categories in display order."""
        with self.db.get_connection() as conn:
            rows = conn.execute("""
                SELECT DISTINCT category FROM presets WHERE category IS NOT NULL
                ORDER BY CASE category 
                    WHEN 'Manufacturer' THEN 1 
                    WHEN 'Custom' THEN 2 
                    WHEN 'Migrated' THEN 3
                    ELSE 4 
                END, category
            """).fetchall()
        return [r['category'] for r in rows]
    
    # ===============================================================
    # HELPERS
    # ===============================================================
    def toggle_manufacturer_favorite(self, manufacturer: str) -> bool:
        """Toggle favorite for all presets of a manufacturer."""
        with self.db.get_connection() as conn:
            row = conn.execute("""
                SELECT COUNT(*) as cnt FROM presets 
                WHERE manufacturer = ? AND is_favorite = 1
            """, (manufacturer,)).fetchone()
            
            new_state = 0 if row['cnt'] > 0 else 1
            
            conn.execute("""
                UPDATE presets SET is_favorite = ? WHERE manufacturer = ?
            """, (new_state, manufacturer))
            conn.commit()
        return new_state == 1

    def is_manufacturer_favorite(self, manufacturer: str) -> bool:
        """Check if manufacturer is favorited."""
        with self.db.get_connection() as conn:
            row = conn.execute("""
                SELECT 1 FROM presets 
                WHERE manufacturer = ? AND is_favorite = 1 LIMIT 1
            """, (manufacturer,)).fetchone()
        return row is not None

    def get_favorite_manufacturers(self) -> List[str]:
        """Get favorited manufacturers."""
        with self.db.get_connection() as conn:
            rows = conn.execute("""
                SELECT DISTINCT manufacturer FROM presets 
                WHERE manufacturer IS NOT NULL AND is_favorite = 1
                ORDER BY manufacturer
            """).fetchall()
        return [r['manufacturer'] for r in rows]

    def _row_to_dict(self, row) -> Optional[Dict]:
        """Convert database row to dict with parsed JSON."""
        if not row:
            return None
        d = dict(row)
        d['inputs'] = json.loads(d['inputs']) if d.get('inputs') else {}
        if d.get('system_defaults'):
            d['system_defaults'] = json.loads(d['system_defaults'])
        return d
    
    def _sanitize(self, inputs: Dict) -> Dict:
        """Remove invalid values from inputs."""
        return {k: v for k, v in inputs.items() 
                if v is not None and v != '' and v != '-' and v != '-'}
    
    def get_default_inputs(self) -> Dict:
        """Get default calculation inputs (from CalcInputs)."""
        from engine.corrosion.calc_engine import CalcInputs
        return CalcInputs().__dict__