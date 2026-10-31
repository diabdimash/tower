# app/services/core/input_service.py
import json
import uuid
from typing import Dict, List, Optional

class InputService:
    """Manages calculation inputs and presets."""
    
    def __init__(self, db):
        self.db = db
    
    def create_preset(self, name: str, inputs: Dict) -> str:
        """Create a reusable input preset."""
        preset_id = str(uuid.uuid4())
        
        with self.db.get_connection() as conn:
            conn.execute("""
                INSERT INTO input_presets (id, name, inputs)
                VALUES (?, ?, ?)
            """, (preset_id, name, json.dumps(inputs)))
        
        return preset_id
    
    def get_preset(self, preset_id: str) -> Optional[Dict]:
        """Get preset by ID."""
        with self.db.get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM input_presets WHERE id = ?",
                (preset_id,)
            ).fetchone()
        
        if row:
            return {
                'id': row['id'],
                'name': row['name'],
                'inputs': json.loads(row['inputs'])
            }
        return None
    
    def list_presets(self) -> List[Dict]:
        """List all available presets."""
        with self.db.get_connection() as conn:
            rows = conn.execute(
                "SELECT id, name, description FROM input_presets ORDER BY name"
            ).fetchall()
        
        return [dict(row) for row in rows]
    
    def get_inputs_for_file(self, session_id: str, file_id: str) -> Dict:
        """
        Get inputs for a specific file with proper hierarchy:
        1. File-specific override
        2. File's assigned preset
        3. Session default inputs
        4. System defaults
        """
        with self.db.get_connection() as conn:
            # Get file and session info
            file_info = conn.execute("""
                SELECT bi.input_override, bi.input_preset_id, s.default_inputs
                FROM batch_items bi
                JOIN sessions s ON bi.session_id = s.id
                WHERE bi.id = ? AND s.id = ?
            """, (file_id, session_id)).fetchone()
        
        # Start with system defaults
        inputs = self.get_default_inputs()
        
        if file_info:
            # Apply session defaults
            if file_info['default_inputs']:
                session_inputs = json.loads(file_info['default_inputs'])
                inputs.update(session_inputs)
            
            # Apply preset if assigned
            if file_info['input_preset_id']:
                preset = self.get_preset(file_info['input_preset_id'])
                if preset:
                    inputs.update(preset['inputs'])
            
            # Apply file overrides
            if file_info['input_override']:
                overrides = json.loads(file_info['input_override'])
                inputs.update(overrides)
        
        return inputs
    
    def set_session_defaults(self, session_id: str, inputs: Dict):
        """Set default inputs for entire session."""
        with self.db.get_connection() as conn:
            conn.execute("""
                UPDATE sessions SET default_inputs = ?
                WHERE id = ?
            """, (json.dumps(inputs), session_id))
    
    def set_file_override(self, file_id: str, inputs: Dict):
        """Set input override for specific file."""
        with self.db.get_connection() as conn:
            conn.execute("""
                UPDATE batch_items SET input_override = ?
                WHERE id = ?
            """, (json.dumps(inputs), file_id))
    
    def assign_preset_to_files(self, file_ids: List[str], preset_id: str):
        """Assign a preset to multiple files."""
        with self.db.get_connection() as conn:
            for file_id in file_ids:
                conn.execute("""
                    UPDATE batch_items SET input_preset_id = ?
                    WHERE id = ?
                """, (preset_id, file_id))
    
    @staticmethod
    def get_default_inputs() -> Dict:
        """Get system default inputs."""
        return {
            'external_diameter_in': 21.25,
            'internal_diameter_in': 19.25,
            'nominal_wall_in': 1.0,
            'yield_capacity_psi': 80000,
            'allowable_stress_psi': 53333,
            'weld_efficiency_ec': 1.0,
            'corrosion_rate_lml_mm_per_yr': 0.25,
            'years_service': 10.0,
            's_mm': 9.5,
            'collapse_pressure_psi': 750,
            'axial_tension_kips': 900,
            'bending_my_ft_kips': 0,
            'rsfa': 2.0,
            'von_mises_top_tension_kips': 900,
            'von_mises_top_bending_ft_kips': 0,
            'von_mises_top_pressure_psi': 2265,
            'von_mises_bottom_tension_kips': 900,
            'von_mises_bottom_bending_ft_kips': 2750,
            'von_mises_bottom_pressure_psi': 2265,
            'top_internal_pressure_psi': 2265,
            'internal_mud_ppg': 11.5,
            'water_depth_ft': 2000,
            'analysis_mode': 'global',
            'run_cf_sensitivity': False,
            'global_window_points': 30,
            'global_window_step_points': 15,
            'global_start_col_points': 10,
            'axial_lml_col_size': 30,
            'collapse_lml_col_size': 30,
            'von_mises_lml_col_size': 30,
            'burst_lml_col_size': 30,
        }