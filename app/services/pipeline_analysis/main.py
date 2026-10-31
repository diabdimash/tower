"""Main entry points for pipeline analysis."""

from typing import List, Optional, Dict, Any
from .mode_runners import run_lml, run_global
from .debug_utils import debug_print

Matrix = List[List[Optional[float]]]

# def run(calc_inputs, input_grid_mm: Matrix, input_s_mm: float, input_c_mm: float, progress=None):
#     """
#     Main entry point - chooses between local and global mode.
    
#     Args:
#         calc_inputs: Configuration object with analysis parameters
#         input_grid_mm: Grid with rows=axial, cols=circumferential (164)
#         input_s_mm: Axial step size in mm
#         input_c_mm: Circumferential step size in mm
#         progress: Optional progress callback function
    
#     Returns:
#         Dictionary with analysis results
#     """
#     debug_print("MAIN", "=== STARTING PIPELINE ANALYSIS ===")
#     debug_print("MAIN", f"Input grid shape: {len(input_grid_mm)}x{len(input_grid_mm[0]) if input_grid_mm else 0}")
#     debug_print("MAIN", f"Steps: s_mm={input_s_mm}, c_mm={input_c_mm}")
    
#     mode = str(getattr(calc_inputs, "analysis_mode", "lml")).lower()
#     debug_print("MAIN", f"Analysis mode: {mode}")
    
#     if mode == "global":
#         return run_global(calc_inputs, input_grid_mm, input_s_mm, input_c_mm, progress=progress)
#     else:
#         return run_lml(calc_inputs, input_grid_mm, input_s_mm, input_c_mm, progress=progress)

# def run_all(calc_inputs, grid_mm: Matrix, s_mm: float, c_mm: float, progress=None, mode=None,run_analyses: Optional[Dict[str, bool]] = None):
#     """
#     Compatibility wrapper for existing interface.
    
#     Args:
#         calc_inputs: Configuration object
#         grid_mm: Input grid (rows=axial, cols=circumferential)
#         s_mm: Axial step
#         c_mm: Circumferential step
#         progress: Progress callback
#         mode: Override mode ('local' or 'global')
    
#     Returns:
#         Analysis results dictionary
#     """
#     debug_print("MAIN", "run_all called")
    
#     am = (mode or getattr(calc_inputs, 'analysis_mode', 'local') or 'local').strip().lower()
    
#     if am.startswith('g'):
#         setattr(calc_inputs, 'analysis_mode', 'global')
#         debug_print("MAIN", "Set mode to GLOBAL")
#     else:
#         setattr(calc_inputs, 'analysis_mode', 'lml')
#         debug_print("MAIN", "Set mode to LOCAL (LML)")
    
#     return run(calc_inputs, grid_mm, s_mm, c_mm, progress=progress)

# if __name__ == "__main__":
#     # Test harness
#     print("Pipeline Analysis Module")
#     print("========================")
    
#     # Create a simple test grid
#     test_grid = [[10.0] * 164 for _ in range(100)]  # 100 axial x 164 circumferential
    
#     # Create mock calc_inputs
#     class MockCalcInputs:
#         def __init__(self):
#             self.analysis_mode = "lml"
#             self.external_diameter_in = 20.0
#             self.internal_diameter_in = 19.0
#             self.nominal_wall_in = 0.5
#             self.loss_mm = 0.0
#             self.rsfa = 2.0
#             self.s_mm = 25.0
#             self.min_required_wt_mm = 1.0
#             self.allowable_stress_psi = 35000.0
#             self.yield_capacity_psi = 60000.0
#             self.collapse_pressure_psi = 100.0
#             self.internal_design_pressure_psi = 100.0
#             self.axial_tension_kips = 0.0
#             self.corrosion_rate_gml_mm_per_yr = 0.1
#             self.corrosion_rate_lml_mm_per_yr = 0.1
#             self.von_mises_top_tension_kips = 0.0
#             self.von_mises_top_bending_ft_kips = 0.0
#             self.von_mises_top_pressure_psi = 100.0
#             self.von_mises_bottom_tension_kips = 0.0
#             self.von_mises_bottom_bending_ft_kips = 0.0
#             self.von_mises_bottom_pressure_psi = 100.0
#             self.groove_depth_mm = 0.0
#             self.groove_angle_deg = 180.0
#             self.weld_efficiency_ec = 1.0
#             self.top_internal_pressure_psi = 0.0
#             self.internal_mud_ppg = 0.0
#             self.water_depth_ft = 0.0
#             self.series_window_points = 10
#             self.global_window_points = 20
#             self.global_window_step_points = 5
#             self.global_no_overlap = False
    
#     calc_inputs = MockCalcInputs()
    
#     print("\nRunning LOCAL mode test...")
#     try:
#         result = run(calc_inputs, test_grid, 25.0, 10.0)
#         print(f"SUCCESS: Remaining life = {result['ip_remaining_life_years']:.1f} years")
#     except Exception as e:
#         print(f"ERROR: {e}")
    
#     print("\nRunning GLOBAL mode test...")
#     calc_inputs.analysis_mode = "global"
#     try:
#         result = run(calc_inputs, test_grid, 25.0, 10.0)
#         print(f"SUCCESS: Window count = {result.get('window_count', 0)}")
#     except Exception as e:
#         print(f"ERROR: {e}")


def run_all(
    calc_inputs, 
    grid_mm: Matrix, 
    s_mm: float, 
    c_mm: float, 
    progress=None, 
    mode=None,
    run_analyses: Optional[Dict[str, bool]] = None
) -> Dict[str, Any]:
    """
    Main entry point for pipeline analysis.
    
    Args:
        calc_inputs: Configuration object with analysis parameters
        grid_mm: Grid with rows=axial, cols=circumferential
        s_mm: Axial step size in mm
        c_mm: Circumferential step size in mm
        progress: Optional progress callback function
        mode: Override mode ('local' or 'global')
        run_analyses: Dict specifying which analyses to run
        
    Returns:
        Dictionary with analysis results
    """
    debug_print("MAIN", "=== STARTING PIPELINE ANALYSIS ===")
    debug_print("MAIN", f"Input grid shape: {len(grid_mm)}x{len(grid_mm[0]) if grid_mm else 0}")
    debug_print("MAIN", f"Steps: s_mm={s_mm}, c_mm={c_mm}")
    
    # Determine mode
    am = (mode or getattr(calc_inputs, 'analysis_mode', 'local') or 'local').strip().lower()
    
    if am.startswith('g'):
        debug_print("MAIN", "Running GLOBAL mode")
        return run_global(
            calc_inputs, 
            grid_mm, 
            s_mm, 
            c_mm, 
            progress=progress,
            run_analyses=run_analyses
        )
    else:
        debug_print("MAIN", "Running LOCAL (LML) mode")
        return run_lml(
            calc_inputs, 
            grid_mm, 
            s_mm, 
            c_mm, 
            progress=progress,
            run_analyses=run_analyses
        )

# Keep run as an alias for backward compatibility if needed
run = run_all