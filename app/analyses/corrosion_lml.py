# app/analyses/corrosion_lml.py
from app.services.core.analysis_registry import AnalysisEngine
from engine.corrosion.calc_engine import CalcEngine, CalcInputs
from typing import Dict, Any

class CorrosionLMLEngine(AnalysisEngine):
    """Corrosion LML analysis engine."""
    
    def __init__(self):
        self.calc_engine = CalcEngine()
    
    @property
    def analysis_type(self) -> str:
        return 'corrosion_lml'
    

    def run(self, dataset_id: str, inputs: dict, grid_data: list, 
            progress_callback=None, run_analyses=None):
        """Run the corrosion LML analysis."""
        from engine.corrosion.calc_engine import CalcEngine, CalcInputs
        
        engine = CalcEngine()
        calc_inputs = CalcInputs.from_dict(inputs)
        
        # Calculate c_factor here since it's part of the calculation
        c_auto = inputs.get('c_mm', 0.0)
        
        return engine.compute(
            calc_inputs, 
            grid_data, 
            calc_inputs.s_mm, 
            c_auto,
            progress_callback,
            run_analyses or {'collapse': True, 'burst': True, 'cf_bottom': True, 'cf_top': True}
        )
    
    def get_summary(self, results: dict) -> dict:
        """Extract summary from results."""
        values = []
        
        # Only add values that exist (not None)
        if results.get('ep_remaining_life_years') is not None:
            values.append(results['ep_remaining_life_years'])
        if results.get('ip_remaining_life_years') is not None:
            values.append(results['ip_remaining_life_years'])
        if results.get('min_rl_cf_bottom_years') is not None:
            values.append(results['min_rl_cf_bottom_years'])
        if results.get('min_rl_cf_top_years') is not None:
            values.append(results['min_rl_cf_top_years'])
        
        return {
            'min_remaining_life': min(values) if values else None,
            'mode': results.get('analysis_mode', 'unknown'),
            'analyses_run': {
                'collapse': results.get('ep_remaining_life_years') is not None,
                'burst': results.get('ip_remaining_life_years') is not None,
                'cf_bottom': results.get('min_rl_cf_bottom_years') is not None,
                'cf_top': results.get('min_rl_cf_top_years') is not None
            }
        }
