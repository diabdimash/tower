"""Local and Global mode orchestrators."""
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from typing import List, Optional, Dict, Union
import numpy as np
from multiprocessing import Pool, cpu_count
from functools import partial
from .constants import PSI_PER_FT_WATER, PSI_PER_FT_MUD_PER_PPG, PSI_TO_PA, MM_PER_IN
# from .grid_operations import (
#     normalize_grid_to_vba_orientation,
#     extract_window_vba_style,
#     compute_profiles_with_vba_zero_handling,
#     compute_tr_by_failure_mode,
#     compute_theta_from_circum_profile
# )
from .grid_operations import transpose_to_vba_orientation, extract_window_vba, compute_vba_profiles, compute_theta_vba
from .parameter_builders import (
    from_calc_inputs_internal,
    from_calc_inputs_external,
    from_calc_inputs_circ
)
from .local_analysis import (
    local_internal_pressure_analysis,
    local_external_pressure_analysis,
    local_circumferential_flaw_analysis
)
# from .global_analysis import (
#     global_internal_pressure_analysis,
#     global_external_pressure_analysis,
#     global_circumferential_flaw_analysis
# )
from .data_structures import (
    InternalPressureWindowResult,
    ExternalPressureWindowResult, 
    CircFlawWindowResult,
    CFSensitivityResult 
)
from .global_analysis import (
    global_internal_pressure_analysis_detailed,
    global_external_pressure_analysis_detailed,
    global_circumferential_flaw_analysis_detailed
)
from .debug_utils import debug_print

Matrix = List[List[Optional[float]]]
NpMatrix = np.ndarray


# # mode_runners.py
# from .parallel_analysis import run_collapse_analysis, run_burst_analysis, run_cf_analysis
# import time

# def run_global(calc_inputs, input_grid_mm: Matrix, input_s_mm: float, input_c_mm: float, 
#                progress=None, run_analyses=None, use_parallel=True):
#     """GLOBAL MODE with parallel analysis (not extraction)."""
    
#     vba_grid = transpose_to_vba_orientation(input_grid_mm)
#     if not vba_grid or not vba_grid[0]:
#         return {"mode": "global", "error": "Empty grid"}

#     num_circum_rows = len(vba_grid)  # Should be 164
#     num_axial_cols = len(vba_grid[0])
    
#     debug_print("GLOBAL", f"VBA grid: {num_circum_rows} circumferential x {num_axial_cols} axial")
    
#     # Basic parameters
#     t_nom_mm = calc_inputs.nominal_wall_in * MM_PER_IN
#     lost_input_mm = float(getattr(calc_inputs, "loss_mm", 0.0))
    
#     # Window parameters
#     window_width = int(getattr(calc_inputs, "global_window_points", 30))
#     if window_width <= 0:
#         window_width = num_axial_cols
#     window_width = min(window_width, num_axial_cols)
    
#     step_size = int(getattr(calc_inputs, "global_window_step_points", 15))
#     if step_size <= 0:
#         step_size = max(1, window_width // 2)
    


#     start_col_offset = int(getattr(calc_inputs, "global_start_col_points", 0))
        
#     if start_col_offset > 0 and start_col_offset < num_axial_cols:
#         vba_grid = [row[start_col_offset:] for row in vba_grid]
#         num_axial_cols = len(vba_grid[0]) if vba_grid else 0  
#     else:
#         start_col_offset = 0       
    
#     debug_print("GLOBAL", f"Window: width={window_width}, step={step_size}, start_offset={start_col_offset}")
 
#     # Load cases from calc_inputs
#     top_T = float(getattr(calc_inputs, 'von_mises_top_tension_kips', 0.0))
#     top_Mx = float(getattr(calc_inputs, 'von_mises_top_bending_ft_kips', 0.0))
#     top_My = float(getattr(calc_inputs, 'bending_my_ft_kips', 0.0))
#     top_P = float(getattr(calc_inputs, 'von_mises_top_pressure_psi', 0.0))
    
#     bot_T = float(getattr(calc_inputs, 'von_mises_bottom_tension_kips', 0.0))
#     bot_Mx = float(getattr(calc_inputs, 'von_mises_bottom_bending_ft_kips', 0.0))
#     bot_My = float(getattr(calc_inputs, 'bending_my_ft_kips', 0.0))
#     bot_P = float(getattr(calc_inputs, 'von_mises_bottom_pressure_psi', 0.0))
    
#     # Design pressure for burst (NOT von Mises pressure)
#     design_pressure_psi = float(getattr(calc_inputs, 'internal_design_pressure_psi', 500.0))
    
#     # Hydrostatic calculations
#     top_internal_psi = float(getattr(calc_inputs, 'top_internal_pressure_psi', 0.0))
#     mud_ppg = float(getattr(calc_inputs, 'internal_mud_ppg', 0.0))
#     water_depth_ft = float(getattr(calc_inputs, 'water_depth_ft', 0.0))

#     years_service = float(getattr(calc_inputs, 'years_service', 0.0))
    
#     # Storage for typed window results
#     collapse_windows: List[ExternalPressureWindowResult] = []
#     burst_windows: List[InternalPressureWindowResult] = []
#     cf_bottom_windows: List[CircFlawWindowResult] = []
#     cf_top_windows: List[CircFlawWindowResult] = []

#     # Initialize result storage (4 separate lists like VBA sheets)
#     collapse_results = []
#     burst_results = []
#     cf_bottom_results = []
#     cf_top_results = []
    
#     if run_analyses is None:
#         run_analyses = {
#             'collapse': True,
#             'burst': True,
#             'cf_bottom': True,
#             'cf_top': True
#         }


#     # ... (your existing setup code) ...
    
#     # STEP 1: Extract all windows SEQUENTIALLY (this is fast!)
#     if progress:
#         progress(0.05, "Extracting windows...")
    
#     t_extract_start = time.time()
    
#     all_window_data = []
#     window_positions = list(range(0, num_axial_cols - window_width + 1, step_size))
    
#     for idx, window_start in enumerate(window_positions):
#         # Fast extraction
#         window = extract_window_vba(vba_grid, window_start, window_width)
#         axial_prof, circum_prof, avg_lml_wt = compute_vba_profiles(window, t_nom_mm)
        
#         # Pre-calculate common values
#         tr_axial = sum(axial_prof) / len(axial_prof) if axial_prof else t_nom_mm
#         tr_circum = sum(circum_prof) / len(circum_prof) if circum_prof else t_nom_mm
        
#         # For CF analyses
#         points_below = [t for t in circum_prof if t <= tr_axial]
#         tmin = min(points_below) if points_below else tr_axial
#         groove_depth = t_nom_mm - tmin - (t_nom_mm - tr_axial)
#         theta = compute_theta_vba(circum_prof, tr_axial, input_c_mm)
        
#         window_data = {
#             'window_num': idx + 1,
#             'window_start': window_start,
#             'position_mm': (start_col_offset + window_start) * input_s_mm,
#             'axial_prof': axial_prof,
#             'circum_prof': circum_prof,
#             'window': window,
#             'tr_axial': tr_axial,
#             'tr_circum': tr_circum,
#             'groove_depth': groove_depth,
#             'theta': theta
#         }
#         all_window_data.append(window_data)
    
#     t_extract_end = time.time()
#     print(f"Window extraction: {t_extract_end - t_extract_start:.2f}s for {len(all_window_data)} windows")
    
#     # Determine optimal number of processes
#     n_processes = 1
#     if use_parallel and len(all_window_data) > 5:  # Only parallelize if worth it
#         n_processes = min(cpu_count() - 1, 4, len(all_window_data))
#         n_processes = max(1, n_processes)
    
#     print(f"Using {n_processes} process(es) for analysis")
    
#     # Storage for results
#     collapse_results = []
#     burst_results = []
#     cf_bottom_results = []
#     cf_top_results = []
    
#     # ======================
#     # COLLAPSE ANALYSIS
#     # ======================
#     if run_analyses.get('collapse', True):
#         if progress:
#             progress(0.1, "Running collapse analysis...")
        
#         t_start = time.time()
        
#         # Prepare data for collapse
#         collapse_window_data = []
#         for wd in all_window_data:
#             collapse_data = {
#                 'window_num': wd['window_num'],
#                 'position_mm': wd['position_mm'],
#                 'axial_prof': wd['axial_prof'],
#                 'circum_prof': wd['circum_prof'],
#                 'window': wd['window'],
#                 'tr': wd['tr_axial'],
#                 'loss': t_nom_mm - wd['tr_axial'],
#                 'est_corr_rate': (wd['tr_axial'] - min(wd['axial_prof'])) / years_service if years_service > 0 else 0
#             }
#             collapse_window_data.append(collapse_data)
        
#         # Run analysis in parallel or sequential
#         if n_processes > 1:
#             args_list = [(wd, calc_inputs, input_s_mm) for wd in collapse_window_data]
            
#             with Pool(n_processes) as pool:
#                 collapse_results = pool.map(run_collapse_analysis, args_list)
#         else:
#             collapse_results = []
#             for wd in collapse_window_data:
#                 result = run_collapse_analysis((wd, calc_inputs, input_s_mm))
#                 collapse_results.append(result)
        
#         # Add back full window data
#         for i, result in enumerate(collapse_results):
#             result['axial_profile'] = collapse_window_data[i]['axial_prof']
#             result['circum_profile'] = collapse_window_data[i]['circum_prof']
#             result['window_grid'] = collapse_window_data[i]['window']
#             result['allowable_collapse_psi'] = result['mawpr_psi'] * result['safety_factor'] if result['safety_factor'] > 0 else 0
        
#         t_end = time.time()
#         print(f"Collapse analysis: {t_end - t_start:.2f}s")
    
#     # ======================
#     # BURST ANALYSIS
#     # ======================
#     if run_analyses.get('burst', True):
#         if progress:
#             progress(0.3, "Running burst analysis...")
        
#         t_start = time.time()
        
#         # Prepare data for burst
#         burst_window_data = []
#         for wd in all_window_data:
#             burst_data = {
#                 'window_num': wd['window_num'],
#                 'position_mm': wd['position_mm'],
#                 'axial_prof': wd['axial_prof'],
#                 'circum_prof': wd['circum_prof'],
#                 'window': wd['window'],
#                 'tr': wd['tr_circum'],
#                 'loss': t_nom_mm - wd['tr_circum'],
#                 'est_corr_rate': (wd['tr_circum'] - min(wd['circum_prof'])) / years_service if years_service > 0 else 0
#             }
#             burst_window_data.append(burst_data)
        
#         if n_processes > 1:
#             args_list = [(wd, calc_inputs, input_s_mm) for wd in burst_window_data]
            
#             with Pool(n_processes) as pool:
#                 burst_results = pool.map(run_burst_analysis, args_list)
#         else:
#             burst_results = []
#             for wd in burst_window_data:
#                 result = run_burst_analysis((wd, calc_inputs, input_s_mm))
#                 burst_results.append(result)
        
#         # Add back full data
#         for i, result in enumerate(burst_results):
#             result['lambda'] = result['lambda_max']
#             result['axial_profile'] = burst_window_data[i]['axial_prof']
#             result['circum_profile'] = burst_window_data[i]['circum_prof']
#             result['window_grid'] = burst_window_data[i]['window']
        
#         t_end = time.time()
#         print(f"Burst analysis: {t_end - t_start:.2f}s")
    
#     # ======================
#     # CF BOTTOM & TOP
#     # ======================
#     for cf_type in ['cf_bottom', 'cf_top']:
#         if run_analyses.get(cf_type, True):
#             if progress:
#                 progress(0.5 if cf_type == 'cf_bottom' else 0.7, f"Running {cf_type} analysis...")
            
#             t_start = time.time()
            
#             # Prepare CF data
#             cf_window_data = []
#             for wd in all_window_data:
#                 cf_data = {
#                     'window_num': wd['window_num'],
#                     'position_mm': wd['position_mm'],
#                     'axial_prof': wd['axial_prof'],
#                     'circum_prof': wd['circum_prof'],
#                     'window': wd['window'],
#                     'tr': wd['tr_axial'],
#                     'loss': t_nom_mm - wd['tr_axial'],
#                     'groove_depth': wd['groove_depth'],
#                     'theta': wd['theta'],
#                     'est_corr_rate': (wd['tr_axial'] - min(wd['axial_prof'])) / years_service if years_service > 0 else 0
#                 }
#                 cf_window_data.append(cf_data)
            
#             if n_processes > 1:
#                 args_list = [(wd, calc_inputs, cf_type) for wd in cf_window_data]
                
#                 with Pool(n_processes) as pool:
#                     cf_results = pool.map(run_cf_analysis, args_list)
#             else:
#                 cf_results = []
#                 for wd in cf_window_data:
#                     result = run_cf_analysis((wd, calc_inputs, cf_type))
#                     cf_results.append(result)
            
#             # Add back full data and calculate utilization factor
#             for i, result in enumerate(cf_results):
#                 result['axial_profile'] = cf_window_data[i]['axial_prof']
#                 result['circum_profile'] = cf_window_data[i]['circum_prof']
#                 result['window_grid'] = cf_window_data[i]['window']
                
#                 # Calculate utilization factor
#                 rsfa = getattr(calc_inputs, 'rsfa', 1.2)
#                 allowable = getattr(calc_inputs, 'allowable_stress_psi', 35000) * 6894.76  # to Pa
#                 result['utilization_factor'] = result['max_stress_mpa'] / (allowable / rsfa / 1e6) if rsfa > 0 else 0
            
#             if cf_type == 'cf_bottom':
#                 cf_bottom_results = cf_results
#             else:
#                 cf_top_results = cf_results
            
#             t_end = time.time()
#             print(f"{cf_type} analysis: {t_end - t_start:.2f}s")
    
#     # Rest of your existing code for compiling results...
#     return compile_final_results(
#         collapse_results, 
#         burst_results, 
#         cf_bottom_results, 
#         cf_top_results, 
#         all_window_data,  # Pass the window data, not window_positions
#         calc_inputs
#     )

# def compile_final_results(collapse_results, burst_results, cf_bottom_results, cf_top_results, 
#                           all_window_data, calc_inputs):
#     """Compile all analysis results into final output format."""
    
#     # Extract positions from any non-empty result set
#     all_results = []
#     if collapse_results:
#         all_results = collapse_results
#     elif burst_results:
#         all_results = burst_results
#     elif cf_bottom_results:
#         all_results = cf_bottom_results
#     elif cf_top_results:
#         all_results = cf_top_results
    
#     positions_mm = [r["position_mm"] for r in all_results] if all_results else []
    
#     # Create series for charts
#     series_collapse = [r["remaining_life"] for r in collapse_results] if collapse_results else []
#     series_burst = [r["remaining_life"] for r in burst_results] if burst_results else []
#     series_cf_bottom = [r["remaining_life"] for r in cf_bottom_results] if cf_bottom_results else []
#     series_cf_top = [r["remaining_life"] for r in cf_top_results] if cf_top_results else []
    
#     # Find minimum values and positions
#     def find_min_with_pos(results, key="remaining_life"):
#         if not results:
#             return None, None
#         min_item = min(results, key=lambda x: x[key])
#         return min_item[key], min_item["position_mm"]
    
#     min_collapse_years, min_collapse_pos = find_min_with_pos(collapse_results)
#     min_burst_years, min_burst_pos = find_min_with_pos(burst_results)
#     min_cf_bottom_years, min_cf_bottom_pos = find_min_with_pos(cf_bottom_results)
#     min_cf_top_years, min_cf_top_pos = find_min_with_pos(cf_top_results)
    
#     # Get worst case results for summary
#     worst_collapse = min(collapse_results, key=lambda x: x["remaining_life"]) if collapse_results else {}
#     worst_burst = min(burst_results, key=lambda x: x["remaining_life"]) if burst_results else {}
#     worst_cf = (min(cf_bottom_results, key=lambda x: x["remaining_life"]) 
#                 if cf_bottom_results and (not cf_top_results or 
#                    min(cf_bottom_results, key=lambda x: x["remaining_life"])["remaining_life"] <= 
#                    min(cf_top_results, key=lambda x: x["remaining_life"])["remaining_life"])
#                 else min(cf_top_results, key=lambda x: x["remaining_life"]) if cf_top_results else {})
    
#     # Get window count
#     window_count = len(all_window_data) if all_window_data else 0
    
#     # Get window parameters from calc_inputs
#     window_width = int(getattr(calc_inputs, "global_window_points", 30))
#     window_step = int(getattr(calc_inputs, "global_window_step_points", 15))
    
#     return {
#         "mode": "global",
        
#         # Summary values (from worst windows)
#         "ip_remaining_life_years": worst_burst.get("remaining_life", 0.0),
#         "ip_rsf_min": worst_burst.get("rsf_min", 0.0),
#         "ip_rsfa_limit": worst_burst.get("rsfa_limit", 0.0),
#         "ip_mawp_psi": worst_burst.get("mawp_psi", 0.0),
        
#         "ep_remaining_life_years": worst_collapse.get("remaining_life", 0.0),
#         "ep_safety_factor": worst_collapse.get("safety_factor", 0.0),
#         "ep_mawpr_psi": worst_collapse.get("mawpr_psi", 0.0),
        
#         "cf_remaining_life_years": worst_cf.get("remaining_life", 0.0),
#         "cf_safety_factor": worst_cf.get("safety_factor", 0.0),
#         "cf_maximum_stress_mpa": worst_cf.get("max_stress_mpa", 0.0),
#         "cf_sigma_circumferential_mpa": worst_cf.get("sigma_circ_mpa", 0.0),
        
#         # Chart data
#         "positions_mm": positions_mm,
#         "series_collapse_years": series_collapse,
#         "series_burst_years": series_burst,
#         "series_cf_bottom_years": series_cf_bottom,
#         "series_cf_top_years": series_cf_top,
        
#         # Minimum values with positions
#         "min_rl_collapse_years": min_collapse_years,
#         "min_rl_collapse_pos_mm": min_collapse_pos,
#         "min_rl_burst_years": min_burst_years,
#         "min_rl_burst_pos_mm": min_burst_pos,
#         "min_rl_cf_bottom_years": min_cf_bottom_years,
#         "min_rl_cf_bottom_pos_mm": min_cf_bottom_pos,
#         "min_rl_cf_top_years": min_cf_top_years,
#         "min_rl_cf_top_pos_mm": min_cf_top_pos,
        
#         # Window details
#         "window_count": window_count,
#         "window_width": window_width,
#         "window_step": window_step,
        
#         # Store full results for detailed views
#         "windows": {
#             "collapse": collapse_results,
#             "burst": burst_results,
#             "cf_bottom": cf_bottom_results,
#             "cf_top": cf_top_results
#         }
#     }

def run_global(calc_inputs, input_grid_mm: Matrix, input_s_mm: float, input_c_mm: float, progress=None,run_analyses=None):
    """
    GLOBAL MODE - Exact VBA LML_All_Global_option2 replication.
    Runs 4 separate passes: Collapse, Burst, Von Mises Bottom, Von Mises Top.
    """
    
    import os
    from datetime import datetime
    

    # Step 1: Transpose to VBA orientation
    vba_grid = transpose_to_vba_orientation(input_grid_mm)
    if not vba_grid or not vba_grid[0]:
        return {"mode": "global", "error": "Empty grid"}

    num_circum_rows = len(vba_grid)  # Should be 164
    num_axial_cols = len(vba_grid[0])
    
    debug_print("GLOBAL", f"VBA grid: {num_circum_rows} circumferential x {num_axial_cols} axial")
    
    # Basic parameters
    t_nom_mm = calc_inputs.nominal_wall_in * MM_PER_IN
    lost_input_mm = float(getattr(calc_inputs, "loss_mm", 0.0))
    
    # Window parameters
    window_width = int(getattr(calc_inputs, "global_window_points", 30))
    if window_width <= 0:
        window_width = num_axial_cols
    window_width = min(window_width, num_axial_cols)
    
    step_size = int(getattr(calc_inputs, "global_window_step_points", 15))
    if step_size <= 0:
        step_size = max(1, window_width // 2)
    


    start_col_offset = int(getattr(calc_inputs, "global_start_col_points", 0))
        
    if start_col_offset > 0 and start_col_offset < num_axial_cols:
        vba_grid = [row[start_col_offset:] for row in vba_grid]
        num_axial_cols = len(vba_grid[0]) if vba_grid else 0  
    else:
        start_col_offset = 0       
    
    debug_print("GLOBAL", f"Window: width={window_width}, step={step_size}, start_offset={start_col_offset}")
 
    # Load cases from calc_inputs
    top_T = float(getattr(calc_inputs, 'von_mises_top_tension_kips', 0.0))
    top_Mx = float(getattr(calc_inputs, 'von_mises_top_bending_ft_kips', 0.0))
    top_My = float(getattr(calc_inputs, 'bending_my_ft_kips', 0.0))
    top_P = float(getattr(calc_inputs, 'von_mises_top_pressure_psi', 0.0))
    
    bot_T = float(getattr(calc_inputs, 'von_mises_bottom_tension_kips', 0.0))
    bot_Mx = float(getattr(calc_inputs, 'von_mises_bottom_bending_ft_kips', 0.0))
    bot_My = float(getattr(calc_inputs, 'bending_my_ft_kips', 0.0))
    bot_P = float(getattr(calc_inputs, 'von_mises_bottom_pressure_psi', 0.0))
    
    # Design pressure for burst (NOT von Mises pressure)
    design_pressure_psi = float(getattr(calc_inputs, 'internal_design_pressure_psi', 500.0))
    
    # Hydrostatic calculations
    top_internal_psi = float(getattr(calc_inputs, 'top_internal_pressure_psi', 0.0))
    mud_ppg = float(getattr(calc_inputs, 'internal_mud_ppg', 0.0))
    water_depth_ft = float(getattr(calc_inputs, 'water_depth_ft', 0.0))

    years_service = float(getattr(calc_inputs, 'years_service', 0.0))
    
    # Storage for typed window results
    collapse_windows: List[ExternalPressureWindowResult] = []
    burst_windows: List[InternalPressureWindowResult] = []
    cf_bottom_windows: List[CircFlawWindowResult] = []
    cf_top_windows: List[CircFlawWindowResult] = []

    # Initialize result storage (4 separate lists like VBA sheets)
    collapse_results = []
    burst_results = []
    cf_bottom_results = []
    cf_top_results = []
    
    if run_analyses is None:
        run_analyses = {
            'collapse': True,
            'burst': True,
            'cf_bottom': True,
            'cf_top': True
        }

    # ======================
    # PASS 1: COLLAPSE (VBA LMLCollapseGlobal)
    # ======================
    if run_analyses.get('collapse', True):
        if progress:
            progress(0.1, "Running collapse analysis")
        
        window_count = 0
        for window_start in range(0, num_axial_cols - window_width + 1, step_size):
            window_count += 1
            window = extract_window_vba(vba_grid, window_start, window_width)
            axial_prof, circum_prof, avg_lml_wt = compute_vba_profiles(window, t_nom_mm)
            
            # VBA: tr = averageMinRows (which is circum_prof average in our naming)
            tr_collapse = sum(axial_prof) / len(axial_prof) 
            loss_collapse = t_nom_mm - tr_collapse
            
            min_axial = min(axial_prof) if axial_prof else tr_collapse
            est_corr_rate = (tr_collapse - min_axial) / years_service if years_service > 0 else 0.0
            # VBA: Worksheets("Input Data").Cells(6, 3) = loss
            # Run GlobalExternalPressure with collapse-specific parameters
            ep_params = from_calc_inputs_external(
                calc_inputs,
                total_length_mm=len(axial_prof) * input_s_mm,
                design_collapse_psi=getattr(calc_inputs, "collapse_pressure_psi", 1996.0),
                loss_mm_override=loss_collapse,  # Window-specific!
                s_mm_override=input_s_mm
            )
            
            # VBA passes axial profile to GlobalExternalPressure
            ep_result = global_external_pressure_analysis_detailed(ep_params, axial_prof)
            ep_result.window_num = window_count
            ep_result.position_mm = (start_col_offset + window_start) * input_s_mm
            ep_result.tr = tr_collapse
            ep_result.loss = loss_collapse
            ep_result.estimated_corr_rate = est_corr_rate
            ep_result.circum_profile = circum_prof
            
            collapse_windows.append(ep_result)

            collapse_results.append({
                "window_num": ep_result.window_num,
                "position_mm": ep_result.position_mm,
                "remaining_life": ep_result.remaining_life,
                "safety_factor": ep_result.safety_factor,
                "mawpr_psi": ep_result.mawpr_psi,
                "allowable_collapse_psi": ep_result.mawpr_psi * ep_result.safety_factor if ep_result.safety_factor > 0 else 0,  # Calculate from mawpr and SF
                "tr": ep_result.tr,
                "loss": ep_result.loss,
                "estimated_corr_rate": ep_result.estimated_corr_rate,
                "year_progression": [vars(yp) for yp in ep_result.year_progression],
                "point_details": [vars(pr) for pr in ep_result.point_results],  # Changed from point_results
                "axial_profile": axial_prof,
                "circum_profile": circum_prof,
                "window_grid": window 
            })
    
    # ======================
    # PASS 2: BURST (VBA LMLBurstGlobal)
    # ======================
    if run_analyses.get('burst', True):
        if progress:
            progress(0.3, "Running burst analysis")
        
        window_count = 0
        for window_start in range(0, num_axial_cols - window_width + 1, step_size):
            window_count += 1
            window = extract_window_vba(vba_grid, window_start, window_width)
            axial_prof, circum_prof, avg_lml_wt = compute_vba_profiles(window, t_nom_mm)
            
            # VBA updates Input!C6 with new loss
            tr_burst = sum(circum_prof) / len(circum_prof)  # averageMinRows
            loss_burst = t_nom_mm - tr_burst
            
            min_circum = min(circum_prof) if circum_prof else tr_burst
            est_corr_rate = (tr_burst - min_circum) / years_service if years_service > 0 else 0.0

            # Create params with WINDOW-SPECIFIC loss
            ip_params = from_calc_inputs_internal(
                calc_inputs,
                loss_mm_override=loss_burst,
                s_mm_override=input_s_mm
            )
            
            ip_prof = axial_prof if len(axial_prof) >= 3 else (axial_prof * 3)[:3]
            ip_result = global_internal_pressure_analysis_detailed(
                ip_params, ip_prof, min(ip_prof)
            )
            
            ip_result.window_num = window_count
            ip_result.position_mm = (start_col_offset + window_start) * input_s_mm
            ip_result.tr = tr_burst
            ip_result.loss = loss_burst
            ip_result.estimated_corr_rate = est_corr_rate
            ip_result.circum_profile = circum_prof
            
            burst_windows.append(ip_result)

            burst_results.append({
                "window_num": ip_result.window_num,
                "position_mm": ip_result.position_mm,
                "remaining_life": ip_result.remaining_life,
                "rsf_min": ip_result.rsf_min,
                "mawp_psi": ip_result.mawp_psi,
                "rsfa_limit": ip_result.rsfa_limit,
                "lambda": ip_result.lambda_max,  # Use lambda_max as window lambda
                "lambda_max": ip_result.lambda_max,
                "tr": ip_result.tr,
                "loss": ip_result.loss,
                "estimated_corr_rate": ip_result.estimated_corr_rate,
                "year_summaries": [vars(ys) for ys in ip_result.year_summaries],
                "subsection_details": [vars(sr) for sr in ip_result.subsection_results],  # Changed from subsection_results
                "axial_profile": axial_prof,
                "circum_profile": circum_prof,
                "window_grid": window 
            })
    
    # ======================
    # PASS 3: VON MISES BOTTOM (VBA LMLvonMisesGlobal)
    # ======================
    run_cf_sensitivity = getattr(calc_inputs, 'run_cf_sensitivity', False)

    if run_analyses.get('cf_bottom', True):
        if progress:
            progress(0.5, "Running von Mises bottom analysis")

       
        window_count = 0
        for window_start in range(0, num_axial_cols - window_width + 1, step_size):
            
            window_count += 1
            window = extract_window_vba(vba_grid, window_start, window_width)
            axial_prof, circum_prof, avg_lml_wt = compute_vba_profiles(window, t_nom_mm)
            

            tr_cf = sum(axial_prof) / len(axial_prof)
            loss_cf = t_nom_mm - tr_cf

            points_below = [t for t in circum_prof if t <= tr_cf]
            if points_below:
                tmin = min(points_below)
            else:
                tmin = tr_cf

            # Calculate groove depth
            groove_depth_mm_w =  t_nom_mm - tmin - loss_cf

            position_mm = (start_col_offset + window_start) * input_s_mm
            theta = compute_theta_vba(circum_prof, tr_cf, input_c_mm)
            
            min_val = min(circum_prof) if circum_prof else tr_cf
            est_corr_rate = (tr_cf - min_val) / years_service if years_service > 0 else 0.0

            cf_params = from_calc_inputs_circ(
                calc_inputs,
                loss_mm=loss_cf,
                groove_depth_mm=groove_depth_mm_w,
                pressure_psi=bot_P,
                tension_kips=bot_T,
                bending_mx_ft_kips=bot_Mx,
                bending_my_ft_kips=bot_My,
                theta_deg_override=theta
            )
            
            cf_result = global_circumferential_flaw_analysis_detailed(
                cf_params,
                circum_prof,
            )

            cf_result.window_num = window_count
            cf_result.position_mm = (start_col_offset + window_start) * input_s_mm
            cf_result.tr = tr_cf
            cf_result.loss = loss_cf
            cf_result.theta = theta
            cf_result.groove_depth = groove_depth_mm_w
            cf_result.estimated_corr_rate = est_corr_rate
            cf_result.axial_profile = axial_prof
            
            sensitivity_data = None
            if run_cf_sensitivity:
                try:
                    sensitivity_data = run_cf_sensitivity_analysis(
                        calc_inputs,
                        window,
                        loss_cf,
                        tr_cf,
                        theta,
                        bot_T,
                        bot_Mx,
                        bot_My,
                        bot_P,
                        tmin,
                        circum_prof,
                        input_c_mm
                    )
                except (ValueError, ZeroDivisionError) as e:
                    # Log but continue without sensitivity data
                    debug_print("GLOBAL", f"CF Bottom sensitivity failed for window {window_count}: {e}")
                    sensitivity_data = None

            cf_bottom_windows.append(cf_result)
    
            cf_bottom_results.append({
                "window_num": cf_result.window_num,
                "position_mm": cf_result.position_mm,
                "remaining_life": cf_result.remaining_life,
                "safety_factor": cf_result.safety_factor,
                "max_stress_mpa": cf_result.max_stress_mpa,
                "sigma_circ_mpa": cf_result.sigma_circ_mpa,
                "utilization_factor": cf_result.max_stress_mpa / (cf_params.allowable_stress_pa / cf_params.rsfa / 1e6) if cf_params.rsfa > 0 else 0,
                "tr": cf_result.tr,
                "loss": cf_result.loss,
                "theta": cf_result.theta,
                "groove_depth": cf_result.groove_depth,
                "estimated_corr_rate": cf_result.estimated_corr_rate,
                "year_results": [vars(yr) for yr in cf_result.year_results],
                "axial_profile": axial_prof,
                "circum_profile": circum_prof,
                "window_grid": window,
                "sensitivity": sensitivity_data
            })
            

        # ======================
        # PASS 4: VON MISES TOP (VBA LMLTopAxialGlobal)
        # ======================
    if run_analyses.get('cf_top', True):    
        if progress:
            progress(0.7, "Running von Mises top analysis")

        window_count = 0
        for window_start in range(0, num_axial_cols - window_width + 1, step_size):
            window_count += 1
            window = extract_window_vba(vba_grid, window_start, window_width)
            axial_prof, circum_prof, avg_lml_wt = compute_vba_profiles(window, t_nom_mm)
            
            tr_cf = sum(axial_prof) / len(axial_prof)
            loss_cf = t_nom_mm - tr_cf

            min_val = min(circum_prof) if circum_prof else tr_cf
            est_corr_rate = (tr_cf - min_val) / years_service if years_service > 0 else 0.0

            points_below = [t for t in circum_prof if t <= tr_cf]
            if points_below:
                tmin = min(points_below)
            else:
                tmin = tr_cf

            # Calculate groove depth
            groove_depth_mm_w =  t_nom_mm - tmin - loss_cf
            
            theta = compute_theta_vba(circum_prof, tr_cf, input_c_mm)

            cf_params = from_calc_inputs_circ(
                calc_inputs,
                loss_mm=loss_cf,
                groove_depth_mm=groove_depth_mm_w,
                pressure_psi=top_P,
                tension_kips=top_T,
                bending_mx_ft_kips=top_Mx,
                bending_my_ft_kips=top_My,  # VBA sets My=0 for top too
                theta_deg_override=theta
            )
            
            cf_result = global_circumferential_flaw_analysis_detailed(
                cf_params,
                circum_prof
            )
            
            cf_result.window_num = window_count
            cf_result.position_mm = (start_col_offset + window_start) * input_s_mm
            cf_result.tr = tr_cf
            cf_result.loss = loss_cf
            cf_result.theta = theta
            cf_result.groove_depth = groove_depth_mm_w
            cf_result.estimated_corr_rate = est_corr_rate
            cf_result.axial_profile = axial_prof
            
            sensitivity_data = None
            if run_cf_sensitivity:
                try:
                    sensitivity_data = run_cf_sensitivity_analysis(
                        calc_inputs,
                        window,
                        loss_cf,
                        tr_cf,
                        theta,
                        top_T,
                        top_Mx,
                        top_My,
                        top_P,
                        tmin,
                        circum_prof,
                        input_c_mm
                    )
                except (ValueError, ZeroDivisionError) as e:
                    # Log but continue without sensitivity data
                    debug_print("GLOBAL", f"CF Top sensitivity failed for window {window_count}: {e}")
                    sensitivity_data = None
                    
            cf_top_windows.append(cf_result)

            cf_top_results.append({
                "window_num": cf_result.window_num,
                "position_mm": cf_result.position_mm,
                "remaining_life": cf_result.remaining_life,
                "safety_factor": cf_result.safety_factor,
                "max_stress_mpa": cf_result.max_stress_mpa,
                "sigma_circ_mpa": cf_result.sigma_circ_mpa,
                "utilization_factor": cf_result.max_stress_mpa / (cf_params.allowable_stress_pa / cf_params.rsfa / 1e6) if cf_params.rsfa > 0 else 0,
                "tr": cf_result.tr,
                "loss": cf_result.loss,
                "theta": cf_result.theta,
                "groove_depth": cf_result.groove_depth,
                "estimated_corr_rate": cf_result.estimated_corr_rate,
                "year_results": [vars(yr) for yr in cf_result.year_results],
                "axial_profile": axial_prof,
                "circum_profile": circum_prof,
                "window_grid": window,
                "sensitivity": sensitivity_data
            })
            
    # ======================
    # BUILD OUTPUT
    # ======================
    if progress:
        progress(0.9, "Compiling results")
    
    # Extract series for charts (one point per window position)
    # positions_mm = [r["position_mm"] for r in collapse_results]
    # series_collapse = [r["remaining_life"] for r in collapse_results]
    # series_burst = [r["remaining_life"] for r in burst_results]
    # series_cf_bottom = [r["remaining_life"] for r in cf_bottom_results]
    # series_cf_top = [r["remaining_life"] for r in cf_top_results]
    all_results = []
    if collapse_results:
        all_results = collapse_results
    elif burst_results:
        all_results = burst_results
    elif cf_bottom_results:
        all_results = cf_bottom_results
    elif cf_top_results:
        all_results = cf_top_results
    
    positions_mm = [r["position_mm"] for r in all_results] if all_results else []
    
    # Create series, ensuring they match positions_mm length
    series_collapse = [r["remaining_life"] for r in collapse_results] if collapse_results else []
    series_burst = [r["remaining_life"] for r in burst_results] if burst_results else []
    series_cf_bottom = [r["remaining_life"] for r in cf_bottom_results] if cf_bottom_results else []
    series_cf_top = [r["remaining_life"] for r in cf_top_results] if cf_top_results else []
    
    # Find minimum values and positions
    def find_min_with_pos(results, key="remaining_life"):
        if not results:
            return None, None
        min_item = min(results, key=lambda x: x[key])
        return min_item[key], min_item["position_mm"]
    
    min_collapse_years, min_collapse_pos = find_min_with_pos(collapse_results)
    min_burst_years, min_burst_pos = find_min_with_pos(burst_results)
    min_cf_bottom_years, min_cf_bottom_pos = find_min_with_pos(cf_bottom_results)
    min_cf_top_years, min_cf_top_pos = find_min_with_pos(cf_top_results)
    
    # Get worst case results for summary
    worst_collapse = min(collapse_results, key=lambda x: x["remaining_life"]) if collapse_results else {}
    worst_burst = min(burst_results, key=lambda x: x["remaining_life"]) if burst_results else {}
    worst_cf = (min(cf_bottom_results, key=lambda x: x["remaining_life"]) 
                if cf_bottom_results and (not cf_top_results or 
                   min(cf_bottom_results, key=lambda x: x["remaining_life"])["remaining_life"] <= 
                   min(cf_top_results, key=lambda x: x["remaining_life"])["remaining_life"])
                else min(cf_top_results, key=lambda x: x["remaining_life"]) if cf_top_results else {})
    
    debug_print("GLOBAL", f"Analysis complete: {len(positions_mm)} windows processed")

    return {
        "mode": "global",
        
        # Summary values (from worst windows)
        "ip_remaining_life_years": worst_burst.get("remaining_life", 0.0),
        "ip_rsf_min": worst_burst.get("rsf_min", 0.0),
        "ip_rsfa_limit": worst_burst.get("rsfa_limit", 0.0),
        "ip_mawp_psi": worst_burst.get("mawp_psi", 0.0),
        
        "ep_remaining_life_years": worst_collapse.get("remaining_life", 0.0),
        "ep_safety_factor": worst_collapse.get("safety_factor", 0.0),
        "ep_mawpr_psi": worst_collapse.get("mawpr_psi", 0.0),
        
        "cf_remaining_life_years": worst_cf.get("remaining_life", 0.0),
        "cf_safety_factor": worst_cf.get("safety_factor", 0.0),
        "cf_maximum_stress_mpa": worst_cf.get("max_stress_mpa", 0.0),
        "cf_sigma_circumferential_mpa": worst_cf.get("sigma_circ_mpa", 0.0),
        
        # Hydrostatic
        # "bottom_internal_pressure_mud_psi": bottom_internal,
        # "bottom_external_pressure_water_psi": bottom_external,
        # "differential_pressure_psi": diff_pressure,
        
        # Chart data
        "positions_mm": positions_mm,
        "series_collapse_years": series_collapse,
        "series_burst_years": series_burst,
        "series_cf_bottom_years": series_cf_bottom,
        "series_cf_top_years": series_cf_top,
        
        # Minimum values with positions
        "min_rl_collapse_years": min_collapse_years,
        "min_rl_collapse_pos_mm": min_collapse_pos,
        "min_rl_burst_years": min_burst_years,
        "min_rl_burst_pos_mm": min_burst_pos,
        "min_rl_cf_bottom_years": min_cf_bottom_years,
        "min_rl_cf_bottom_pos_mm": min_cf_bottom_pos,
        "min_rl_cf_top_years": min_cf_top_years,
        "min_rl_cf_top_pos_mm": min_cf_top_pos,
        
        # Window details
        "window_count": window_count,
        "window_width": window_width,
        "window_step": step_size,
        
        # Store full results
        "windows": {
            "collapse": collapse_results,
            "burst": burst_results,
            "cf_bottom": cf_bottom_results,
            "cf_top": cf_top_results
        },
        "windows_typed": {
            "collapse": collapse_windows,
            "burst": burst_windows,
            "cf_bottom": cf_bottom_windows,
            "cf_top": cf_top_windows
        },
    }



def run_cf_sensitivity_analysis(
    calc_inputs,
    window: List[List[float]], 
    base_loss_mm: float,
    tr_mm: float,
    theta_deg: float,
    tension_kips: float,
    bending_mx: float,
    bending_my: float,
    pressure_psi: float,
    min_wt_mm: float,
    circum_prof: List[float],
    input_c_mm: float
) -> CFSensitivityResult:
    """
    Run sensitivity analysis on loss parameter for CF analysis.
    Matches VBA Sensitivity() behavior exactly.
    """
    from .data_structures import CFSensitivityIteration, CFSensitivityResult
    
    t_nom_mm = calc_inputs.nominal_wall_in * MM_PER_IN
    max_depth = t_nom_mm - min_wt_mm
    
    # VBA: varies loss from 1x to 2.5x
    min_value = base_loss_mm * 1.0
    max_value = base_loss_mm * 2.5
    num_divisions = 30
    delta = (max_value - min_value) / num_divisions
    
    # Initialize ALL lists at the beginning
    iterations = []  # <-- ADD THIS LINE
    all_iterations = []
    loss_values = []
    remaining_life_values = []
    
    # Run 31 iterations (j = 0 to 30, matching VBA j = 1 to 31)
    for j in range(num_divisions + 1):
        test_loss = min_value + delta * j
        
        if test_loss > max_depth:
            break
        
        test_tr = t_nom_mm - test_loss  
        test_theta = compute_theta_vba(circum_prof, test_tr, input_c_mm)

        groove_depth = t_nom_mm - min_wt_mm - test_loss
        
        cf_params = from_calc_inputs_circ(
            calc_inputs,
            loss_mm=test_loss,
            groove_depth_mm=groove_depth,
            pressure_psi=pressure_psi,
            tension_kips=tension_kips,
            bending_mx_ft_kips=bending_mx,
            bending_my_ft_kips=bending_my,
            theta_deg_override=test_theta
        )
        
        cf_result = global_circumferential_flaw_analysis_detailed(cf_params, circum_prof)
        
        # Store chronologically (important for VLOOKUP behavior)
        loss_values.append(test_loss)
        remaining_life_values.append(cf_result.remaining_life)
        
        # Store complete iteration data
        for year_idx, year_result in enumerate(cf_result.year_results):
            iterations.append(CFSensitivityIteration(
                iteration=j,
                loss_mm=test_loss,
                year=year_result.year,
                fca_ml=year_result.fca_ml,
                tc=year_result.tc,
                din_corr=year_result.din_corr,
                df=year_result.df,
                c_groove_length=year_result.c_groove_length,
                rt=year_result.rt,
                ai=year_result.ai,
                aio=year_result.aio,
                lamda_i=year_result.lamda_i,
                maximum_stress=year_result.maximum_stress,
                safety_factor=year_result.safety_factor,
                d=year_result.d,
                remaining_life=cf_result.remaining_life
            ))
    
    # Find the iteration with maximum remaining life
    max_remaining_life = max(remaining_life_values) if remaining_life_values else 0
    
    # Find FIRST iteration with this max remaining life (VLOOKUP behavior)
    selected_idx = 0
    selected_loss = base_loss_mm
    for idx, rl in enumerate(remaining_life_values):
        if rl == max_remaining_life:
            selected_idx = idx
            selected_loss = loss_values[idx]
            break
    
    # Get the max stress from the selected iteration
    selected_max_stress = 0
    for iteration in iterations:
        if iteration.loss_mm == selected_loss:
            selected_max_stress = max(selected_max_stress, iteration.maximum_stress)
    
    return CFSensitivityResult(
        window_num=0,  # Set by caller
        position_mm=0,  # Set by caller
        iterations=iterations,  # Limit stored iterations to avoid memory issues
        critical_loss_mm=selected_loss,
        critical_remaining_life=max_remaining_life,
        max_stress_found=selected_max_stress,
        loss_values=loss_values,
        remaining_life_values=remaining_life_values
    )



# def run_global(calc_inputs, input_grid_mm: Matrix, input_s_mm: float, input_c_mm: float, progress=None,run_analyses=None):
#     """
#     GLOBAL MODE - Exact VBA LML_All_Global_option2 replication.
#     Runs 4 separate passes: Collapse, Burst, Von Mises Bottom, Von Mises Top.
#     """
#     # Create debug output file
#     import os
#     from datetime import datetime
    
#     # debug_dir = "debug_output"
#     # if not os.path.exists(debug_dir):
#     #     os.makedirs(debug_dir)
    
#     # timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
#     # debug_file = os.path.join(debug_dir, f"global_analysis_{timestamp}.txt")
    
#     # # Initialize debug file
#     # with open(debug_file, 'w') as f:
#     #     f.write("GLOBAL MODE ANALYSIS DEBUG OUTPUT\n")
#     #     f.write("=" * 80 + "\n\n")

#     # debug_print("GLOBAL", "Starting GLOBAL mode analysis")
    
#     # with open(debug_file, 'a') as f:
#     #     f.write(f"Original input_grid_mm dimensions: {len(input_grid_mm)} rows x {len(input_grid_mm[0]) if input_grid_mm else 0} cols\n")
#     #     f.write(f"First row, first 10 values: {input_grid_mm[0][:10] if input_grid_mm else 'Empty'}\n")

#     # Step 1: Transpose to VBA orientation
#     vba_grid = transpose_to_vba_orientation(input_grid_mm)
#     if not vba_grid or not vba_grid[0]:
#         return {"mode": "global", "error": "Empty grid"}
    
#     # with open(debug_file, 'a') as f:
#     #     f.write(f"After transposition: {len(vba_grid)} rows x {len(vba_grid[0]) if vba_grid else 0} cols\n")
#     #     f.write(f"First row, first 10 values: {vba_grid[0][:10] if vba_grid else 'Empty'}\n")

#     num_circum_rows = len(vba_grid)  # Should be 164
#     num_axial_cols = len(vba_grid[0])
    
#     debug_print("GLOBAL", f"VBA grid: {num_circum_rows} circumferential x {num_axial_cols} axial")
    
#     # Basic parameters
#     t_nom_mm = calc_inputs.nominal_wall_in * MM_PER_IN
#     lost_input_mm = float(getattr(calc_inputs, "loss_mm", 0.0))
    
#     # Window parameters
#     window_width = int(getattr(calc_inputs, "global_window_points", 30))
#     if window_width <= 0:
#         window_width = num_axial_cols
#     window_width = min(window_width, num_axial_cols)
    
#     step_size = int(getattr(calc_inputs, "global_window_step_points", 15))
#     if step_size <= 0:
#         step_size = max(1, window_width // 2)
    

#     # with open(debug_file, 'a') as f:
#     #     f.write(f"\nBefore trimming, columns 0-12 of first 5 rows:\n")
#     #     for i in range(min(5, len(vba_grid))):
#     #         row_data = [f"{vba_grid[i][j]:.1f}" if j < len(vba_grid[i]) and vba_grid[i][j] else "None" for j in range(0, 13)]
#     #         f.write(f"  Row {i} cols 0-12: {row_data}\n")

#     start_col_offset = int(getattr(calc_inputs, "global_start_col_points", 0))
#     # with open(debug_file, 'a') as f:
#     #     f.write(f"start_col_offset from calc_inputs: {start_col_offset}\n")
#     #     f.write(f"Original grid columns: {num_axial_cols}\n")
        
#     if start_col_offset > 0 and start_col_offset < num_axial_cols:
#         vba_grid = [row[start_col_offset:] for row in vba_grid]
#         num_axial_cols = len(vba_grid[0]) if vba_grid else 0
#         # with open(debug_file, 'a') as f:
#         #     f.write(f"Grid trimmed: new column count: {num_axial_cols}\n")
#         #     f.write(f"\nAfter trimming, first 5x5 of vba_grid:\n")
#         #     for i in range(min(5, len(vba_grid))):
#         #         row_data = [f"{v:.1f}" if v else "None" for v in vba_grid[i][:5]]
#         #         f.write(f"  Row {i}: {row_data}\n")
#     else:
#         start_col_offset = 0
#         # with open(debug_file, 'a') as f:
#         #     f.write(f"Grid NOT trimmed, reset start_col_offset to 0\n")
    
#     debug_print("GLOBAL", f"Window: width={window_width}, step={step_size}, start_offset={start_col_offset}")

    
    
#     # Load cases from calc_inputs
#     top_T = float(getattr(calc_inputs, 'von_mises_top_tension_kips', 0.0))
#     top_Mx = float(getattr(calc_inputs, 'von_mises_top_bending_ft_kips', 0.0))
#     top_My = float(getattr(calc_inputs, 'bending_my_ft_kips', 0.0))
#     top_P = float(getattr(calc_inputs, 'von_mises_top_pressure_psi', 0.0))
    
#     bot_T = float(getattr(calc_inputs, 'von_mises_bottom_tension_kips', 0.0))
#     bot_Mx = float(getattr(calc_inputs, 'von_mises_bottom_bending_ft_kips', 0.0))
#     bot_My = float(getattr(calc_inputs, 'bending_my_ft_kips', 0.0))
#     bot_P = float(getattr(calc_inputs, 'von_mises_bottom_pressure_psi', 0.0))
    
#     # Design pressure for burst (NOT von Mises pressure)
#     design_pressure_psi = float(getattr(calc_inputs, 'internal_design_pressure_psi', 500.0))
    
#     # Hydrostatic calculations
#     top_internal_psi = float(getattr(calc_inputs, 'top_internal_pressure_psi', 0.0))
#     mud_ppg = float(getattr(calc_inputs, 'internal_mud_ppg', 0.0))
#     water_depth_ft = float(getattr(calc_inputs, 'water_depth_ft', 0.0))
    
#     # bottom_internal = top_internal_psi + mud_ppg * PSI_PER_FT_MUD_PER_PPG * water_depth_ft
#     # bottom_external = PSI_PER_FT_WATER * water_depth_ft
#     # diff_pressure = bottom_internal - bottom_external

#     years_service = float(getattr(calc_inputs, 'years_service', 0.0))
    
#     # Storage for typed window results
#     collapse_windows: List[ExternalPressureWindowResult] = []
#     burst_windows: List[InternalPressureWindowResult] = []
#     cf_bottom_windows: List[CircFlawWindowResult] = []
#     cf_top_windows: List[CircFlawWindowResult] = []

#     # Initialize result storage (4 separate lists like VBA sheets)
#     collapse_results = []
#     burst_results = []
#     cf_bottom_results = []
#     cf_top_results = []
    
#     if run_analyses is None:
#         run_analyses = {
#             'collapse': True,
#             'burst': True,
#             'cf_bottom': True,
#             'cf_top': True
#         }

#     # ======================
#     # PASS 1: COLLAPSE (VBA LMLCollapseGlobal)
#     # ======================
#     if run_analyses.get('collapse', True):
#         if progress:
#             progress(0.1, "Running collapse analysis")
        
#         window_count = 0
#         for window_start in range(0, num_axial_cols - window_width + 1, step_size):
#             window_count += 1
#             window = extract_window_vba(vba_grid, window_start, window_width)
#             axial_prof, circum_prof, avg_lml_wt = compute_vba_profiles(window, t_nom_mm)
            
#             # VBA: tr = averageMinRows (which is circum_prof average in our naming)
#             tr_collapse = sum(axial_prof) / len(axial_prof) 
#             loss_collapse = t_nom_mm - tr_collapse
            
#             min_axial = min(axial_prof) if axial_prof else tr_collapse
#             est_corr_rate = (tr_collapse - min_axial) / years_service if years_service > 0 else 0.0
#             # VBA: Worksheets("Input Data").Cells(6, 3) = loss
#             # Run GlobalExternalPressure with collapse-specific parameters
#             ep_params = from_calc_inputs_external(
#                 calc_inputs,
#                 total_length_mm=len(axial_prof) * input_s_mm,
#                 design_collapse_psi=getattr(calc_inputs, "collapse_pressure_psi", 1996.0),
#                 loss_mm_override=loss_collapse,  # Window-specific!
#                 s_mm_override=input_s_mm
#             )
            
#             # VBA passes axial profile to GlobalExternalPressure
#             ep_result = global_external_pressure_analysis_detailed(ep_params, axial_prof)
#             ep_result.window_num = window_count
#             ep_result.position_mm = (start_col_offset + window_start) * input_s_mm
#             ep_result.tr = tr_collapse
#             ep_result.loss = loss_collapse
#             ep_result.estimated_corr_rate = est_corr_rate
#             ep_result.circum_profile = circum_prof
            
#             collapse_windows.append(ep_result)

#             # collapse_results.append({
#             #     "window_num": ep_result.window_num,
#             #     "position_mm": ep_result.position_mm,
#             #     "remaining_life": ep_result.remaining_life,
#             #     "safety_factor": ep_result.safety_factor,
#             #     "mawpr_psi": ep_result.mawpr_psi,
#             #     "tr": ep_result.tr,
#             #     "loss": ep_result.loss,
#             #     "estimated_corr_rate": ep_result.estimated_corr_rate,
#             #     "year_progression": [vars(yp) for yp in ep_result.year_progression],
#             #     "point_results": [vars(pr) for pr in ep_result.point_results]
#             # })
#             collapse_results.append({
#                 "window_num": ep_result.window_num,
#                 "position_mm": ep_result.position_mm,
#                 "remaining_life": ep_result.remaining_life,
#                 "safety_factor": ep_result.safety_factor,
#                 "mawpr_psi": ep_result.mawpr_psi,
#                 "allowable_collapse_psi": ep_result.mawpr_psi * ep_result.safety_factor if ep_result.safety_factor > 0 else 0,  # Calculate from mawpr and SF
#                 "tr": ep_result.tr,
#                 "loss": ep_result.loss,
#                 "estimated_corr_rate": ep_result.estimated_corr_rate,
#                 "year_progression": [vars(yp) for yp in ep_result.year_progression],
#                 "point_details": [vars(pr) for pr in ep_result.point_results],  # Changed from point_results
#                 "axial_profile": axial_prof,
#                 "circum_profile": circum_prof,
#                 "window_grid": window 
#             })
    
#     # ======================
#     # PASS 2: BURST (VBA LMLBurstGlobal)
#     # ======================
#     if run_analyses.get('burst', True):
#         if progress:
#             progress(0.3, "Running burst analysis")
        
#         window_count = 0
#         for window_start in range(0, num_axial_cols - window_width + 1, step_size):
#             window_count += 1
#             window = extract_window_vba(vba_grid, window_start, window_width)
#             axial_prof, circum_prof, avg_lml_wt = compute_vba_profiles(window, t_nom_mm)
            
#             # VBA updates Input!C6 with new loss
#             tr_burst = sum(circum_prof) / len(circum_prof)  # averageMinRows
#             loss_burst = t_nom_mm - tr_burst
            
#             min_circum = min(circum_prof) if circum_prof else tr_burst
#             est_corr_rate = (tr_burst - min_circum) / years_service if years_service > 0 else 0.0

#             # Create params with WINDOW-SPECIFIC loss
#             ip_params = from_calc_inputs_internal(
#                 calc_inputs,
#                 loss_mm_override=loss_burst,
#                 s_mm_override=input_s_mm
#             )
            
#             ip_prof = axial_prof if len(axial_prof) >= 3 else (axial_prof * 3)[:3]
#             ip_result = global_internal_pressure_analysis_detailed(
#                 ip_params, ip_prof, min(ip_prof)
#             )
            
#             ip_result.window_num = window_count
#             ip_result.position_mm = (start_col_offset + window_start) * input_s_mm
#             ip_result.tr = tr_burst
#             ip_result.loss = loss_burst
#             ip_result.estimated_corr_rate = est_corr_rate
#             ip_result.circum_profile = circum_prof
            
#             burst_windows.append(ip_result)

#             # burst_results.append({
#             #     "window_num": ip_result.window_num,
#             #     "position_mm": ip_result.position_mm,
#             #     "remaining_life": ip_result.remaining_life,
#             #     "rsf_min": ip_result.rsf_min,
#             #     "mawp_psi": ip_result.mawp_psi,
#             #     "rsfa_limit": ip_result.rsfa_limit,
#             #     "lambda_max": ip_result.lambda_max,
#             #     "tr": ip_result.tr,
#             #     "loss": ip_result.loss,
#             #     "estimated_corr_rate": ip_result.estimated_corr_rate,
#             #     "year_summaries": [vars(ys) for ys in ip_result.year_summaries],
#             #     "subsection_results": [vars(sr) for sr in ip_result.subsection_results]
#             # })
#             burst_results.append({
#                 "window_num": ip_result.window_num,
#                 "position_mm": ip_result.position_mm,
#                 "remaining_life": ip_result.remaining_life,
#                 "rsf_min": ip_result.rsf_min,
#                 "mawp_psi": ip_result.mawp_psi,
#                 "rsfa_limit": ip_result.rsfa_limit,
#                 "lambda": ip_result.lambda_max,  # Use lambda_max as window lambda
#                 "lambda_max": ip_result.lambda_max,
#                 "tr": ip_result.tr,
#                 "loss": ip_result.loss,
#                 "estimated_corr_rate": ip_result.estimated_corr_rate,
#                 "year_summaries": [vars(ys) for ys in ip_result.year_summaries],
#                 "subsection_details": [vars(sr) for sr in ip_result.subsection_results],  # Changed from subsection_results
#                 "axial_profile": axial_prof,
#                 "circum_profile": circum_prof,
#                 "window_grid": window 
#             })
    
#     # ======================
#     # PASS 3: VON MISES BOTTOM (VBA LMLvonMisesGlobal)
#     # ======================
#     if run_analyses.get('cf_bottom', True):
#         if progress:
#             progress(0.5, "Running von Mises bottom analysis")

#         # import os
#         # from datetime import datetime
        
#         # debug_dir = "debug_output"
#         # if not os.path.exists(debug_dir):
#         #     os.makedirs(debug_dir)
        
#         # timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
#         # inputs_file = os.path.join(debug_dir, f"cf_inputs_{timestamp}.txt")

#         # with open(inputs_file, 'w') as fh:
#         #     fh.write("VON MISES BOTTOM INPUTS DEBUG\n")
#         #     fh.write("=" * 80 + "\n")
#         #     fh.write(f"From calc_inputs:\n")
#         #     fh.write(f"  von_mises_bottom_pressure_psi: {getattr(calc_inputs, 'von_mises_bottom_pressure_psi', 'NOT SET')}\n")
#         #     fh.write(f"  von_mises_bottom_tension_kips: {getattr(calc_inputs, 'von_mises_bottom_tension_kips', 'NOT SET')}\n")
#         #     fh.write(f"  von_mises_bottom_bending_ft_kips: {getattr(calc_inputs, 'von_mises_bottom_bending_ft_kips', 'NOT SET')}\n")
#         #     fh.write(f"  internal_design_pressure_psi: {getattr(calc_inputs, 'internal_design_pressure_psi', 'NOT SET')}\n")
#         #     fh.write(f"  corrosion_rate_gml_mm_per_yr: {getattr(calc_inputs, 'corrosion_rate_gml_mm_per_yr', 'NOT SET')}\n")
#         #     fh.write(f"  corrosion_rate_lml_mm_per_yr: {getattr(calc_inputs, 'corrosion_rate_lml_mm_per_yr', 'NOT SET')}\n")
#         #     fh.write(f"\nActual variables used:\n")
#         #     fh.write(f"  bot_P: {bot_P} psi\n")
#         #     fh.write(f"  bot_T: {bot_T} kips\n")
#         #     fh.write(f"  Mx: {bot_Mx} ft-kips\n")
#         #     fh.write(f"  My: {bot_My} ft-kips\n")
#         #     fh.write("=" * 80 + "\n")

#         # with open(debug_file, 'a') as f:
#         #     f.write("\nPASS 3: VON MISES BOTTOM (CF)\n")
#         #     f.write("-" * 80 + "\n")
#         #     f.write(f"{'Window':<8} {'Pos(mm)':<12} {'Loss':<10} {'Groove':<10} {'Theta':<10} {'RL':<10} {'SF':<10}\n")
#         #     f.write("-" * 80 + "\n")

#         window_count = 0
#         for window_start in range(0, num_axial_cols - window_width + 1, step_size):
#             # if window_count == 1:
#             #     with open(debug_file, 'a') as f:
#             #         f.write(f"\nWindow 1 raw data (first 5x5):\n")
#             #         for i in range(min(30, len(window))):
#             #             row_data = [f"{v:.1f}" if v else "None" for v in window[i][:30]]
#             #             f.write(f"  Row {i}: {row_data}\n")
#             window_count += 1
#             window = extract_window_vba(vba_grid, window_start, window_width)
#             axial_prof, circum_prof, avg_lml_wt = compute_vba_profiles(window, t_nom_mm)
            

#             tr_cf = sum(axial_prof) / len(axial_prof)
#             loss_cf = t_nom_mm - tr_cf

#             points_below = [t for t in circum_prof if t <= tr_cf]
#             if points_below:
#                 tmin = min(points_below)
#             else:
#                 tmin = tr_cf

#             # Calculate groove depth
#             groove_depth_mm_w =  t_nom_mm - tmin - loss_cf
#             # if window_count == 1:
#             #     with open(debug_file, 'a') as f:
#             #         f.write(f"\n=== WINDOW 1 PROFILE DEBUG ===\n")
#             #         f.write(f"Window 1 axial profile (first 10): {axial_prof[:64]}\n")
#             #         f.write(f"Window 1 circum profile (first 10): {circum_prof[:64]}\n")
#             #         f.write(f"tr_cf (axial avg): {tr_cf:.3f}\n")
#             #         f.write(f"Loss: {loss_cf:.3f}\n")
#             #         f.write(f"Window starts at column: {window_start}\n")
#             #         f.write(f"Position mm: {(start_col_offset + window_start) * input_s_mm:.1f}\n")
#             #         f.write(f"Groove Depth mm: {groove_depth_mm_w:.3f}\n")
#             #         f.write("=" * 40 + "\n\n")

#             position_mm = (start_col_offset + window_start) * input_s_mm
#             theta = compute_theta_vba(circum_prof, tr_cf, input_c_mm)
            
#             cf_params = from_calc_inputs_circ(
#                 calc_inputs,
#                 loss_mm=loss_cf,
#                 groove_depth_mm=groove_depth_mm_w,
#                 pressure_psi=bot_P,
#                 tension_kips=bot_T,
#                 bending_mx_ft_kips=bot_Mx,
#                 bending_my_ft_kips=bot_My,
#                 theta_deg_override=theta
#             )
            
#             cf_result = global_circumferential_flaw_analysis_detailed(
#                 cf_params,
#                 circum_prof,
#             )

#             cf_result.window_num = window_count
#             cf_result.position_mm = (start_col_offset + window_start) * input_s_mm
#             cf_result.tr = tr_cf
#             cf_result.loss = loss_cf
#             cf_result.theta = theta
#             cf_result.groove_depth = groove_depth_mm_w
#             cf_result.estimated_corr_rate = est_corr_rate
#             cf_result.axial_profile = axial_prof
            
#             cf_bottom_windows.append(cf_result)
#             # with open(debug_file, 'a') as f:
#             #     f.write(f"{window_count:<8} {position_mm:<12.1f} {loss_cf:<10.3f} "
#             #             f"{groove_depth_mm_w:<10.3f} {theta:<10.1f} "
#             #             f"{cf_result.get('remaining_life_years', 0.0):<10.1f} "
#             #             f"{cf_result.get('safety_factor', 0.0):<10.3f}\n")
                
#             #     # Add detailed profile info for first few windows
#             #     if window_count <= 10:
#             #         f.write(f"  Axial profile (first 10): {[f'{v:.2f}' for v in axial_prof[:10]]}\n")
#             #         f.write(f"  Circum profile (first 10): {[f'{v:.2f}' for v in circum_prof[:10]]}\n")
#             #         f.write(f"  tr_cf: {tr_cf:.3f}, min(circum): {min(circum_prof):.3f}\n")
#             #         f.write(f"Groove Depth mm: {groove_depth_mm_w:.3f}\n")
#             #         f.write(f"LOss mm: {loss_cf:.3f}\n\n")
            
    
#             cf_bottom_results.append({
#                 "window_num": cf_result.window_num,
#                 "position_mm": cf_result.position_mm,
#                 "remaining_life": cf_result.remaining_life,
#                 "safety_factor": cf_result.safety_factor,
#                 "max_stress_mpa": cf_result.max_stress_mpa,
#                 "sigma_circ_mpa": cf_result.sigma_circ_mpa,
#                 "utilization_factor": cf_result.max_stress_mpa / (cf_params.allowable_stress_pa / cf_params.rsfa / 1e6) if cf_params.rsfa > 0 else 0,
#                 "tr": cf_result.tr,
#                 "loss": cf_result.loss,
#                 "theta": cf_result.theta,
#                 "groove_depth": cf_result.groove_depth,
#                 "estimated_corr_rate": cf_result.estimated_corr_rate,
#                 "year_results": [vars(yr) for yr in cf_result.year_results],
#                 "axial_profile": axial_prof,
#                 "circum_profile": circum_prof,
#                 "window_grid": window 
#             })
            

#         # ======================
#         # PASS 4: VON MISES TOP (VBA LMLTopAxialGlobal)
#         # ======================
#     if run_analyses.get('cf_top', True):    
#         if progress:
#             progress(0.7, "Running von Mises top analysis")

#         window_count = 0
#         for window_start in range(0, num_axial_cols - window_width + 1, step_size):
#             window_count += 1
#             window = extract_window_vba(vba_grid, window_start, window_width)
#             axial_prof, circum_prof, avg_lml_wt = compute_vba_profiles(window, t_nom_mm)
            
#             tr_cf = sum(axial_prof) / len(axial_prof)
#             loss_cf = t_nom_mm - tr_cf

#             min_val = min(circum_prof) if circum_prof else tr_cf
#             est_corr_rate = (tr_cf - min_val) / years_service if years_service > 0 else 0.0

#             points_below = [t for t in circum_prof if t <= tr_cf]
#             if points_below:
#                 tmin = min(points_below)
#             else:
#                 tmin = tr_cf

#             # Calculate groove depth
#             groove_depth_mm_w =  t_nom_mm - tmin - loss_cf
            
#             theta = compute_theta_vba(circum_prof, tr_cf, input_c_mm)

#             cf_params = from_calc_inputs_circ(
#                 calc_inputs,
#                 loss_mm=loss_cf,
#                 groove_depth_mm=groove_depth_mm_w,
#                 pressure_psi=top_P,
#                 tension_kips=top_T,
#                 bending_mx_ft_kips=top_Mx,
#                 bending_my_ft_kips=top_My,  # VBA sets My=0 for top too
#                 theta_deg_override=theta
#             )
            
#             cf_result = global_circumferential_flaw_analysis_detailed(
#                 cf_params,
#                 circum_prof
#             )
            
#             cf_result.window_num = window_count
#             cf_result.position_mm = (start_col_offset + window_start) * input_s_mm
#             cf_result.tr = tr_cf
#             cf_result.loss = loss_cf
#             cf_result.theta = theta
#             cf_result.groove_depth = groove_depth_mm_w
#             cf_result.estimated_corr_rate = est_corr_rate
#             cf_result.axial_profile = axial_prof
            
#             cf_top_windows.append(cf_result)

#             cf_top_results.append({
#                 "window_num": cf_result.window_num,
#                 "position_mm": cf_result.position_mm,
#                 "remaining_life": cf_result.remaining_life,
#                 "safety_factor": cf_result.safety_factor,
#                 "max_stress_mpa": cf_result.max_stress_mpa,
#                 "sigma_circ_mpa": cf_result.sigma_circ_mpa,
#                 "utilization_factor": cf_result.max_stress_mpa / (cf_params.allowable_stress_pa / cf_params.rsfa / 1e6) if cf_params.rsfa > 0 else 0,
#                 "tr": cf_result.tr,
#                 "loss": cf_result.loss,
#                 "theta": cf_result.theta,
#                 "groove_depth": cf_result.groove_depth,
#                 "estimated_corr_rate": cf_result.estimated_corr_rate,
#                 "year_results": [vars(yr) for yr in cf_result.year_results],
#                 "axial_profile": axial_prof,
#                 "circum_profile": circum_prof,
#                 "window_grid": window 
#             })
            
#     # ======================
#     # BUILD OUTPUT
#     # ======================
#     if progress:
#         progress(0.9, "Compiling results")
    
#     # Extract series for charts (one point per window position)
#     # positions_mm = [r["position_mm"] for r in collapse_results]
#     # series_collapse = [r["remaining_life"] for r in collapse_results]
#     # series_burst = [r["remaining_life"] for r in burst_results]
#     # series_cf_bottom = [r["remaining_life"] for r in cf_bottom_results]
#     # series_cf_top = [r["remaining_life"] for r in cf_top_results]
#     all_results = []
#     if collapse_results:
#         all_results = collapse_results
#     elif burst_results:
#         all_results = burst_results
#     elif cf_bottom_results:
#         all_results = cf_bottom_results
#     elif cf_top_results:
#         all_results = cf_top_results
    
#     positions_mm = [r["position_mm"] for r in all_results] if all_results else []
    
#     # Create series, ensuring they match positions_mm length
#     series_collapse = [r["remaining_life"] for r in collapse_results] if collapse_results else []
#     series_burst = [r["remaining_life"] for r in burst_results] if burst_results else []
#     series_cf_bottom = [r["remaining_life"] for r in cf_bottom_results] if cf_bottom_results else []
#     series_cf_top = [r["remaining_life"] for r in cf_top_results] if cf_top_results else []
    
#     # Find minimum values and positions
#     def find_min_with_pos(results, key="remaining_life"):
#         if not results:
#             return None, None
#         min_item = min(results, key=lambda x: x[key])
#         return min_item[key], min_item["position_mm"]
    
#     min_collapse_years, min_collapse_pos = find_min_with_pos(collapse_results)
#     min_burst_years, min_burst_pos = find_min_with_pos(burst_results)
#     min_cf_bottom_years, min_cf_bottom_pos = find_min_with_pos(cf_bottom_results)
#     min_cf_top_years, min_cf_top_pos = find_min_with_pos(cf_top_results)
    
#     # Get worst case results for summary
#     worst_collapse = min(collapse_results, key=lambda x: x["remaining_life"]) if collapse_results else {}
#     worst_burst = min(burst_results, key=lambda x: x["remaining_life"]) if burst_results else {}
#     worst_cf = (min(cf_bottom_results, key=lambda x: x["remaining_life"]) 
#                 if cf_bottom_results and (not cf_top_results or 
#                    min(cf_bottom_results, key=lambda x: x["remaining_life"])["remaining_life"] <= 
#                    min(cf_top_results, key=lambda x: x["remaining_life"])["remaining_life"])
#                 else min(cf_top_results, key=lambda x: x["remaining_life"]) if cf_top_results else {})
    
#     debug_print("GLOBAL", f"Analysis complete: {len(positions_mm)} windows processed")

#     # with open(debug_file, 'a') as f:
#     #     f.write("\n" + "=" * 80 + "\n")
#     #     f.write("ANALYSIS COMPLETE\n")
#     #     f.write(f"Debug output saved to: {debug_file}\n")

#     return {
#         "mode": "global",
        
#         # Summary values (from worst windows)
#         "ip_remaining_life_years": worst_burst.get("remaining_life", 0.0),
#         "ip_rsf_min": worst_burst.get("rsf_min", 0.0),
#         "ip_rsfa_limit": worst_burst.get("rsfa_limit", 0.0),
#         "ip_mawp_psi": worst_burst.get("mawp_psi", 0.0),
        
#         "ep_remaining_life_years": worst_collapse.get("remaining_life", 0.0),
#         "ep_safety_factor": worst_collapse.get("safety_factor", 0.0),
#         "ep_mawpr_psi": worst_collapse.get("mawpr_psi", 0.0),
        
#         "cf_remaining_life_years": worst_cf.get("remaining_life", 0.0),
#         "cf_safety_factor": worst_cf.get("safety_factor", 0.0),
#         "cf_maximum_stress_mpa": worst_cf.get("max_stress_mpa", 0.0),
#         "cf_sigma_circumferential_mpa": worst_cf.get("sigma_circ_mpa", 0.0),
        
#         # Hydrostatic
#         # "bottom_internal_pressure_mud_psi": bottom_internal,
#         # "bottom_external_pressure_water_psi": bottom_external,
#         # "differential_pressure_psi": diff_pressure,
        
#         # Chart data
#         "positions_mm": positions_mm,
#         "series_collapse_years": series_collapse,
#         "series_burst_years": series_burst,
#         "series_cf_bottom_years": series_cf_bottom,
#         "series_cf_top_years": series_cf_top,
        
#         # Minimum values with positions
#         "min_rl_collapse_years": min_collapse_years,
#         "min_rl_collapse_pos_mm": min_collapse_pos,
#         "min_rl_burst_years": min_burst_years,
#         "min_rl_burst_pos_mm": min_burst_pos,
#         "min_rl_cf_bottom_years": min_cf_bottom_years,
#         "min_rl_cf_bottom_pos_mm": min_cf_bottom_pos,
#         "min_rl_cf_top_years": min_cf_top_years,
#         "min_rl_cf_top_pos_mm": min_cf_top_pos,
        
#         # Window details
#         "window_count": window_count,
#         "window_width": window_width,
#         "window_step": step_size,
        
#         # Store full results
#         "windows": {
#             "collapse": collapse_results,
#             "burst": burst_results,
#             "cf_bottom": cf_bottom_results,
#             "cf_top": cf_top_results
#         },
#         "windows_typed": {
#             "collapse": collapse_windows,
#             "burst": burst_windows,
#             "cf_bottom": cf_bottom_windows,
#             "cf_top": cf_top_windows
#         },
#     }




































































# def run_global(calc_inputs, input_grid_mm: Matrix, input_s_mm: float, input_c_mm: float, progress=None,run_analyses=None):
#     """
#     GLOBAL MODE - Exact VBA LML_All_Global_option2 replication.
#     Runs 4 separate passes: Collapse, Burst, Von Mises Bottom, Von Mises Top.
#     """
#     # Create debug output file
#     import os
#     from datetime import datetime
    
#     debug_dir = "debug_output"
#     if not os.path.exists(debug_dir):
#         os.makedirs(debug_dir)
    
#     timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
#     debug_file = os.path.join(debug_dir, f"global_analysis_{timestamp}.txt")
    
#     # Initialize debug file
#     with open(debug_file, 'w') as f:
#         f.write("GLOBAL MODE ANALYSIS DEBUG OUTPUT\n")
#         f.write("=" * 80 + "\n\n")

#     debug_print("GLOBAL", "Starting GLOBAL mode analysis")
    
#     with open(debug_file, 'a') as f:
#         f.write(f"Original input_grid_mm dimensions: {len(input_grid_mm)} rows x {len(input_grid_mm[0]) if input_grid_mm else 0} cols\n")
#         f.write(f"First row, first 10 values: {input_grid_mm[0][:10] if input_grid_mm else 'Empty'}\n")

#     # Step 1: Transpose to VBA orientation
#     vba_grid = transpose_to_vba_orientation(input_grid_mm)
#     if not vba_grid or not vba_grid[0]:
#         return {"mode": "global", "error": "Empty grid"}
    
#     with open(debug_file, 'a') as f:
#         f.write(f"After transposition: {len(vba_grid)} rows x {len(vba_grid[0]) if vba_grid else 0} cols\n")
#         f.write(f"First row, first 10 values: {vba_grid[0][:10] if vba_grid else 'Empty'}\n")

#     num_circum_rows = len(vba_grid)  # Should be 164
#     num_axial_cols = len(vba_grid[0])
    
#     debug_print("GLOBAL", f"VBA grid: {num_circum_rows} circumferential x {num_axial_cols} axial")
    
#     # Basic parameters
#     t_nom_mm = calc_inputs.nominal_wall_in * MM_PER_IN
#     lost_input_mm = float(getattr(calc_inputs, "loss_mm", 0.0))
    
#     # Window parameters
#     window_width = int(getattr(calc_inputs, "global_window_points", 30))
#     if window_width <= 0:
#         window_width = num_axial_cols
#     window_width = min(window_width, num_axial_cols)
    
#     step_size = int(getattr(calc_inputs, "global_window_step_points", 15))
#     if step_size <= 0:
#         step_size = max(1, window_width // 2)
    

#     with open(debug_file, 'a') as f:
#         f.write(f"\nBefore trimming, columns 0-12 of first 5 rows:\n")
#         for i in range(min(5, len(vba_grid))):
#             row_data = [f"{vba_grid[i][j]:.1f}" if j < len(vba_grid[i]) and vba_grid[i][j] else "None" for j in range(0, 13)]
#             f.write(f"  Row {i} cols 0-12: {row_data}\n")

#     start_col_offset = int(getattr(calc_inputs, "global_start_col_points", 0))
#     with open(debug_file, 'a') as f:
#         f.write(f"start_col_offset from calc_inputs: {start_col_offset}\n")
#         f.write(f"Original grid columns: {num_axial_cols}\n")
        
#     if start_col_offset > 0 and start_col_offset < num_axial_cols:
#         vba_grid = [row[start_col_offset:] for row in vba_grid]
#         num_axial_cols = len(vba_grid[0]) if vba_grid else 0
#         with open(debug_file, 'a') as f:
#             f.write(f"Grid trimmed: new column count: {num_axial_cols}\n")
#             f.write(f"\nAfter trimming, first 5x5 of vba_grid:\n")
#             for i in range(min(5, len(vba_grid))):
#                 row_data = [f"{v:.1f}" if v else "None" for v in vba_grid[i][:5]]
#                 f.write(f"  Row {i}: {row_data}\n")
#     else:
#         start_col_offset = 0
#         with open(debug_file, 'a') as f:
#             f.write(f"Grid NOT trimmed, reset start_col_offset to 0\n")
    
#     debug_print("GLOBAL", f"Window: width={window_width}, step={step_size}, start_offset={start_col_offset}")

    
    
#     # Load cases from calc_inputs
#     top_T = float(getattr(calc_inputs, 'von_mises_top_tension_kips', 0.0))
#     top_Mx = float(getattr(calc_inputs, 'von_mises_top_bending_ft_kips', 0.0))
#     top_My = float(getattr(calc_inputs, 'bending_my_ft_kips', 0.0))
#     top_P = float(getattr(calc_inputs, 'von_mises_top_pressure_psi', 0.0))
    
#     bot_T = float(getattr(calc_inputs, 'von_mises_bottom_tension_kips', 0.0))
#     bot_Mx = float(getattr(calc_inputs, 'von_mises_bottom_bending_ft_kips', 0.0))
#     bot_My = float(getattr(calc_inputs, 'bending_my_ft_kips', 0.0))
#     bot_P = float(getattr(calc_inputs, 'von_mises_bottom_pressure_psi', 0.0))
    
#     # Design pressure for burst (NOT von Mises pressure)
#     design_pressure_psi = float(getattr(calc_inputs, 'internal_design_pressure_psi', 500.0))
    
#     # Hydrostatic calculations
#     top_internal_psi = float(getattr(calc_inputs, 'top_internal_pressure_psi', 0.0))
#     mud_ppg = float(getattr(calc_inputs, 'internal_mud_ppg', 0.0))
#     water_depth_ft = float(getattr(calc_inputs, 'water_depth_ft', 0.0))
    
#     # bottom_internal = top_internal_psi + mud_ppg * PSI_PER_FT_MUD_PER_PPG * water_depth_ft
#     # bottom_external = PSI_PER_FT_WATER * water_depth_ft
#     # diff_pressure = bottom_internal - bottom_external

    
#     # Initialize result storage (4 separate lists like VBA sheets)
#     collapse_results = []
#     burst_results = []
#     cf_bottom_results = []
#     cf_top_results = []
    
#     if run_analyses is None:
#         run_analyses = {
#             'collapse': True,
#             'burst': True,
#             'cf_bottom': True,
#             'cf_top': True
#         }

#     # ======================
#     # PASS 1: COLLAPSE (VBA LMLCollapseGlobal)
#     # ======================
#     if run_analyses.get('collapse', True):
#         if progress:
#             progress(0.1, "Running collapse analysis")
        
#         window_count = 0
#         for window_start in range(0, num_axial_cols - window_width + 1, step_size):
#             window_count += 1
#             window = extract_window_vba(vba_grid, window_start, window_width)
#             axial_prof, circum_prof, avg_lml_wt = compute_vba_profiles(window, t_nom_mm)
            
#             # VBA: tr = averageMinRows (which is circum_prof average in our naming)
#             tr_collapse = sum(axial_prof) / len(axial_prof) 
#             loss_collapse = t_nom_mm - tr_collapse
            
#             # VBA: Worksheets("Input Data").Cells(6, 3) = loss
#             # Run GlobalExternalPressure with collapse-specific parameters
#             ep_params = from_calc_inputs_external(
#                 calc_inputs,
#                 total_length_mm=len(axial_prof) * input_s_mm,
#                 design_collapse_psi=getattr(calc_inputs, "collapse_pressure_psi", 1996.0),
#                 loss_mm_override=loss_collapse,  # Window-specific!
#                 s_mm_override=input_s_mm
#             )
            
#             # VBA passes axial profile to GlobalExternalPressure
#             ep_result = global_external_pressure_analysis(ep_params, axial_prof)
            
#             collapse_results.append({
#                 "window_num": window_count,
#                 "position_mm": (start_col_offset + window_start) * input_s_mm,
#                 "remaining_life": ep_result["remaining_life_years"],
#                 "safety_factor": ep_result["safety_factor"],
#                 "mawpr_psi": ep_result["mawpr_psi"],
#                 "tr": tr_collapse,
#                 "loss": loss_collapse
#             })
    
#     # ======================
#     # PASS 2: BURST (VBA LMLBurstGlobal)
#     # ======================
#     if run_analyses.get('burst', True):
#         if progress:
#             progress(0.3, "Running burst analysis")
        
#         window_count = 0
#         for window_start in range(0, num_axial_cols - window_width + 1, step_size):
#             window_count += 1
#             window = extract_window_vba(vba_grid, window_start, window_width)
#             axial_prof, circum_prof, avg_lml_wt = compute_vba_profiles(window, t_nom_mm)
            
#             # VBA updates Input!C6 with new loss
#             tr_burst = sum(circum_prof) / len(circum_prof)  # averageMinRows
#             loss_burst = t_nom_mm - tr_burst
            
#             # Create params with WINDOW-SPECIFIC loss
#             ip_params = from_calc_inputs_internal(
#                 calc_inputs,
#                 loss_mm_override=loss_burst,
#                 s_mm_override=input_s_mm
#             )
            
#             ip_prof = axial_prof if len(axial_prof) >= 3 else (axial_prof * 3)[:3]
#             ip_result = global_internal_pressure_analysis(ip_params, ip_prof, min(ip_prof))
            
#             burst_results.append({
#                 "window_num": window_count,
#                 "position_mm": (start_col_offset + window_start) * input_s_mm,
#                 "remaining_life": ip_result["remaining_life_years"],
#                 "rsf_min": ip_result.get("rsf_min", 0.0),
#                 "mawp_psi": ip_result.get("mawp_psi", 0.0),
#                 "rsfa_limit": ip_result.get("rsfa_limit", 0.0),
#                 "tr": tr_burst,
#                 "loss": loss_burst
#             })
    
#     # ======================
#     # PASS 3: VON MISES BOTTOM (VBA LMLvonMisesGlobal)
#     # ======================
#     if run_analyses.get('cf_bottom', True):
#         if progress:
#             progress(0.5, "Running von Mises bottom analysis")

#         # import os
#         # from datetime import datetime
        
#         # debug_dir = "debug_output"
#         # if not os.path.exists(debug_dir):
#         #     os.makedirs(debug_dir)
        
#         # timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
#         # inputs_file = os.path.join(debug_dir, f"cf_inputs_{timestamp}.txt")

#         # with open(inputs_file, 'w') as fh:
#         #     fh.write("VON MISES BOTTOM INPUTS DEBUG\n")
#         #     fh.write("=" * 80 + "\n")
#         #     fh.write(f"From calc_inputs:\n")
#         #     fh.write(f"  von_mises_bottom_pressure_psi: {getattr(calc_inputs, 'von_mises_bottom_pressure_psi', 'NOT SET')}\n")
#         #     fh.write(f"  von_mises_bottom_tension_kips: {getattr(calc_inputs, 'von_mises_bottom_tension_kips', 'NOT SET')}\n")
#         #     fh.write(f"  von_mises_bottom_bending_ft_kips: {getattr(calc_inputs, 'von_mises_bottom_bending_ft_kips', 'NOT SET')}\n")
#         #     fh.write(f"  internal_design_pressure_psi: {getattr(calc_inputs, 'internal_design_pressure_psi', 'NOT SET')}\n")
#         #     fh.write(f"  corrosion_rate_gml_mm_per_yr: {getattr(calc_inputs, 'corrosion_rate_gml_mm_per_yr', 'NOT SET')}\n")
#         #     fh.write(f"  corrosion_rate_lml_mm_per_yr: {getattr(calc_inputs, 'corrosion_rate_lml_mm_per_yr', 'NOT SET')}\n")
#         #     fh.write(f"\nActual variables used:\n")
#         #     fh.write(f"  bot_P: {bot_P} psi\n")
#         #     fh.write(f"  bot_T: {bot_T} kips\n")
#         #     fh.write(f"  Mx: {bot_Mx} ft-kips\n")
#         #     fh.write(f"  My: {bot_My} ft-kips\n")
#         #     fh.write("=" * 80 + "\n")

#         # with open(debug_file, 'a') as f:
#         #     f.write("\nPASS 3: VON MISES BOTTOM (CF)\n")
#         #     f.write("-" * 80 + "\n")
#         #     f.write(f"{'Window':<8} {'Pos(mm)':<12} {'Loss':<10} {'Groove':<10} {'Theta':<10} {'RL':<10} {'SF':<10}\n")
#         #     f.write("-" * 80 + "\n")

#         window_count = 0
#         for window_start in range(0, num_axial_cols - window_width + 1, step_size):
#             if window_count == 1:
#                 with open(debug_file, 'a') as f:
#                     f.write(f"\nWindow 1 raw data (first 5x5):\n")
#                     for i in range(min(30, len(window))):
#                         row_data = [f"{v:.1f}" if v else "None" for v in window[i][:30]]
#                         f.write(f"  Row {i}: {row_data}\n")
#             window_count += 1
#             window = extract_window_vba(vba_grid, window_start, window_width)
#             axial_prof, circum_prof, avg_lml_wt = compute_vba_profiles(window, t_nom_mm)
            

#             tr_cf = sum(axial_prof) / len(axial_prof)
#             loss_cf = t_nom_mm - tr_cf

#             points_below = [t for t in circum_prof if t <= tr_cf]
#             if points_below:
#                 tmin = min(points_below)
#             else:
#                 tmin = tr_cf

#             # Calculate groove depth
#             groove_depth_mm_w =  t_nom_mm - tmin - loss_cf
#             # if window_count == 1:
#             #     with open(debug_file, 'a') as f:
#             #         f.write(f"\n=== WINDOW 1 PROFILE DEBUG ===\n")
#             #         f.write(f"Window 1 axial profile (first 10): {axial_prof[:64]}\n")
#             #         f.write(f"Window 1 circum profile (first 10): {circum_prof[:64]}\n")
#             #         f.write(f"tr_cf (axial avg): {tr_cf:.3f}\n")
#             #         f.write(f"Loss: {loss_cf:.3f}\n")
#             #         f.write(f"Window starts at column: {window_start}\n")
#             #         f.write(f"Position mm: {(start_col_offset + window_start) * input_s_mm:.1f}\n")
#             #         f.write(f"Groove Depth mm: {groove_depth_mm_w:.3f}\n")
#             #         f.write("=" * 40 + "\n\n")

#             position_mm = (start_col_offset + window_start) * input_s_mm
#             theta = compute_theta_vba(circum_prof, tr_cf, input_c_mm)
            
#             cf_params = from_calc_inputs_circ(
#                 calc_inputs,
#                 loss_mm=loss_cf,
#                 groove_depth_mm=groove_depth_mm_w,
#                 pressure_psi=bot_P,
#                 tension_kips=bot_T,
#                 bending_mx_ft_kips=bot_Mx,
#                 bending_my_ft_kips=bot_My,
#                 theta_deg_override=theta
#             )
            
#             cf_result = global_circumferential_flaw_analysis(
#                 cf_params,
#                 circum_prof,
#             )
#             # with open(debug_file, 'a') as f:
#             #     f.write(f"{window_count:<8} {position_mm:<12.1f} {loss_cf:<10.3f} "
#             #             f"{groove_depth_mm_w:<10.3f} {theta:<10.1f} "
#             #             f"{cf_result.get('remaining_life_years', 0.0):<10.1f} "
#             #             f"{cf_result.get('safety_factor', 0.0):<10.3f}\n")
                
#             #     # Add detailed profile info for first few windows
#             #     if window_count <= 10:
#             #         f.write(f"  Axial profile (first 10): {[f'{v:.2f}' for v in axial_prof[:10]]}\n")
#             #         f.write(f"  Circum profile (first 10): {[f'{v:.2f}' for v in circum_prof[:10]]}\n")
#             #         f.write(f"  tr_cf: {tr_cf:.3f}, min(circum): {min(circum_prof):.3f}\n")
#             #         f.write(f"Groove Depth mm: {groove_depth_mm_w:.3f}\n")
#             #         f.write(f"LOss mm: {loss_cf:.3f}\n\n")
            
            
#             cf_bottom_results.append({
#                 "window_num": window_count,
#                 "position_mm": (start_col_offset + window_start) * input_s_mm,
#                 "remaining_life": cf_result.get("remaining_life_years", 0.0),
#                 "safety_factor": cf_result.get("safety_factor", 0.0),
#                 "max_stress_mpa": cf_result.get("maximum_stress_mpa", 0.0),
#                 "sigma_circ_mpa": cf_result.get("sigma_circumferential_mpa", 0.0),
#                 "tr": tr_cf,
#                 "loss": loss_cf,
#                 "theta": theta,
#                 "groove_depth": groove_depth_mm_w
#             })

#         # ======================
#         # PASS 4: VON MISES TOP (VBA LMLTopAxialGlobal)
#         # ======================
#     if run_analyses.get('cf_top', True):    
#         if progress:
#             progress(0.7, "Running von Mises top analysis")

#         window_count = 0
#         for window_start in range(0, num_axial_cols - window_width + 1, step_size):
#             window_count += 1
#             window = extract_window_vba(vba_grid, window_start, window_width)
#             axial_prof, circum_prof, avg_lml_wt = compute_vba_profiles(window, t_nom_mm)
            
#             tr_cf = sum(axial_prof) / len(axial_prof)
#             loss_cf = t_nom_mm - tr_cf

#             points_below = [t for t in circum_prof if t <= tr_cf]
#             if points_below:
#                 tmin = min(points_below)
#             else:
#                 tmin = tr_cf

#             # Calculate groove depth
#             groove_depth_mm_w =  t_nom_mm - tmin - loss_cf
            
#             theta = compute_theta_vba(circum_prof, tr_cf, input_c_mm)

#             cf_params = from_calc_inputs_circ(
#                 calc_inputs,
#                 loss_mm=loss_cf,
#                 groove_depth_mm=groove_depth_mm_w,
#                 pressure_psi=top_P,
#                 tension_kips=top_T,
#                 bending_mx_ft_kips=top_Mx,
#                 bending_my_ft_kips=top_My,  # VBA sets My=0 for top too
#                 theta_deg_override=theta
#             )
            
#             cf_result = global_circumferential_flaw_analysis(
#                 cf_params,
#                 circum_prof
#             )
            
#             cf_top_results.append({
#                 "window_num": window_count,
#                 "position_mm": (start_col_offset + window_start) * input_s_mm,
#                 "remaining_life": cf_result.get("remaining_life_years", 0.0),
#                 "safety_factor": cf_result.get("safety_factor", 0.0),
#                 "max_stress_mpa": cf_result.get("maximum_stress_mpa", 0.0),
#                 "sigma_circ_mpa": cf_result.get("sigma_circumferential_mpa", 0.0),
#                 "tr": tr_cf,
#                 "loss": loss_cf,
#                 "theta": theta,
#                 "groove_depth": groove_depth_mm_w
#             })
            
#     # ======================
#     # BUILD OUTPUT
#     # ======================
#     if progress:
#         progress(0.9, "Compiling results")
    
#     # Extract series for charts (one point per window position)
#     # positions_mm = [r["position_mm"] for r in collapse_results]
#     # series_collapse = [r["remaining_life"] for r in collapse_results]
#     # series_burst = [r["remaining_life"] for r in burst_results]
#     # series_cf_bottom = [r["remaining_life"] for r in cf_bottom_results]
#     # series_cf_top = [r["remaining_life"] for r in cf_top_results]
#     all_results = []
#     if collapse_results:
#         all_results = collapse_results
#     elif burst_results:
#         all_results = burst_results
#     elif cf_bottom_results:
#         all_results = cf_bottom_results
#     elif cf_top_results:
#         all_results = cf_top_results
    
#     positions_mm = [r["position_mm"] for r in all_results] if all_results else []
    
#     # Create series, ensuring they match positions_mm length
#     series_collapse = [r["remaining_life"] for r in collapse_results] if collapse_results else []
#     series_burst = [r["remaining_life"] for r in burst_results] if burst_results else []
#     series_cf_bottom = [r["remaining_life"] for r in cf_bottom_results] if cf_bottom_results else []
#     series_cf_top = [r["remaining_life"] for r in cf_top_results] if cf_top_results else []
    
#     # Find minimum values and positions
#     def find_min_with_pos(results, key="remaining_life"):
#         if not results:
#             return None, None
#         min_item = min(results, key=lambda x: x[key])
#         return min_item[key], min_item["position_mm"]
    
#     min_collapse_years, min_collapse_pos = find_min_with_pos(collapse_results)
#     min_burst_years, min_burst_pos = find_min_with_pos(burst_results)
#     min_cf_bottom_years, min_cf_bottom_pos = find_min_with_pos(cf_bottom_results)
#     min_cf_top_years, min_cf_top_pos = find_min_with_pos(cf_top_results)
    
#     # Get worst case results for summary
#     worst_collapse = min(collapse_results, key=lambda x: x["remaining_life"]) if collapse_results else {}
#     worst_burst = min(burst_results, key=lambda x: x["remaining_life"]) if burst_results else {}
#     worst_cf = (min(cf_bottom_results, key=lambda x: x["remaining_life"]) 
#                 if cf_bottom_results and (not cf_top_results or 
#                    min(cf_bottom_results, key=lambda x: x["remaining_life"])["remaining_life"] <= 
#                    min(cf_top_results, key=lambda x: x["remaining_life"])["remaining_life"])
#                 else min(cf_top_results, key=lambda x: x["remaining_life"]) if cf_top_results else {})
    
#     debug_print("GLOBAL", f"Analysis complete: {len(positions_mm)} windows processed")

#     with open(debug_file, 'a') as f:
#         f.write("\n" + "=" * 80 + "\n")
#         f.write("ANALYSIS COMPLETE\n")
#         f.write(f"Debug output saved to: {debug_file}\n")

#     return {
#         "mode": "global",
        
#         # Summary values (from worst windows)
#         "ip_remaining_life_years": worst_burst.get("remaining_life", 0.0),
#         "ip_rsf_min": worst_burst.get("rsf_min", 0.0),
#         "ip_rsfa_limit": worst_burst.get("rsfa_limit", 0.0),
#         "ip_mawp_psi": worst_burst.get("mawp_psi", 0.0),
        
#         "ep_remaining_life_years": worst_collapse.get("remaining_life", 0.0),
#         "ep_safety_factor": worst_collapse.get("safety_factor", 0.0),
#         "ep_mawpr_psi": worst_collapse.get("mawpr_psi", 0.0),
        
#         "cf_remaining_life_years": worst_cf.get("remaining_life", 0.0),
#         "cf_safety_factor": worst_cf.get("safety_factor", 0.0),
#         "cf_maximum_stress_mpa": worst_cf.get("max_stress_mpa", 0.0),
#         "cf_sigma_circumferential_mpa": worst_cf.get("sigma_circ_mpa", 0.0),
        
#         # Hydrostatic
#         # "bottom_internal_pressure_mud_psi": bottom_internal,
#         # "bottom_external_pressure_water_psi": bottom_external,
#         # "differential_pressure_psi": diff_pressure,
        
#         # Chart data
#         "positions_mm": positions_mm,
#         "series_collapse_years": series_collapse,
#         "series_burst_years": series_burst,
#         "series_cf_bottom_years": series_cf_bottom,
#         "series_cf_top_years": series_cf_top,
        
#         # Minimum values with positions
#         "min_rl_collapse_years": min_collapse_years,
#         "min_rl_collapse_pos_mm": min_collapse_pos,
#         "min_rl_burst_years": min_burst_years,
#         "min_rl_burst_pos_mm": min_burst_pos,
#         "min_rl_cf_bottom_years": min_cf_bottom_years,
#         "min_rl_cf_bottom_pos_mm": min_cf_bottom_pos,
#         "min_rl_cf_top_years": min_cf_top_years,
#         "min_rl_cf_top_pos_mm": min_cf_top_pos,
        
#         # Window details
#         "window_count": window_count,
#         "window_width": window_width,
#         "window_step": step_size,
        
#         # Store full results
#         "windows": {
#             "collapse": collapse_results,
#             "burst": burst_results,
#             "cf_bottom": cf_bottom_results,
#             "cf_top": cf_top_results
#         }
#     }









































def run_lml(calc_inputs, input_grid_mm: Matrix, input_s_mm: float, input_c_mm: float, progress=None):
    """DEPRECATED - Local mode not currently used."""
    raise NotImplementedError("run_lml is deprecated")
# # Local mode: single window, VBA Pre_LMLLocal equivalent ALIVEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEE
# def run_lml(calc_inputs, input_grid_mm: Matrix, input_s_mm: float, input_c_mm: float, progress=None):
#     """LOCAL MODE - VBA Pre_LMLLocal equivalent."""
    
#     debug_print("MODE", "Starting LOCAL mode analysis")
    
#     if progress:
#         progress(0.1, "Normalizing grid to VBA orientation")
    
#     # Step 1: Normalize grid orientation
#     vba_grid, s_mm, c_mm = normalize_grid_to_vba_orientation(input_grid_mm, input_s_mm, input_c_mm)
    
#     t_nom_mm = calc_inputs.nominal_wall_in * MM_PER_IN
#     lost_input_mm = float(getattr(calc_inputs, "loss_mm", 0.0))
    
#     # LOCAL mode: analyze full grid as single window
#     num_axial_cols = len(vba_grid[0]) if vba_grid else 0
#     debug_print("MODE", f"LOCAL mode: analyzing full grid with {num_axial_cols} axial positions")
    
#     window_grid = extract_window_vba_style(vba_grid, 0, num_axial_cols)
#     if progress:
#         progress(0.2, "Computing profiles with VBA zero-handling")
    
#     # Step 2: Compute profiles
#     axial_profile, circumferential_profile, avg_lml_wt = compute_profiles_with_vba_zero_handling(
#         window_grid, t_nom_mm
#     )
    
#     # Step 3: Calculate tr values for each failure mode
#     tr_burst = compute_tr_by_failure_mode(axial_profile, circumferential_profile, t_nom_mm, 'burst')
#     tr_collapse = compute_tr_by_failure_mode(axial_profile, circumferential_profile, t_nom_mm, 'collapse')
#     tr_cf = compute_tr_by_failure_mode(axial_profile, circumferential_profile, t_nom_mm, 'circumferential')
    
#     debug_print("MODE", f"TR values: burst={tr_burst:.3f}, collapse={tr_collapse:.3f}, cf={tr_cf:.3f}")
    
#     # Step 4: Calculate theta
#     theta_deg = compute_theta_from_circum_profile(circumferential_profile, c_mm, t_nom_mm, lost_input_mm)
    
#     # Step 5: Load cases
#     top_T = float(getattr(calc_inputs, 'von_mises_top_tension_kips', 0.0))
#     top_M = float(getattr(calc_inputs, 'von_mises_top_bending_ft_kips', 0.0))
#     top_P = float(getattr(calc_inputs, 'von_mises_top_pressure_psi', 0.0))
    
#     bot_T = float(getattr(calc_inputs, 'von_mises_bottom_tension_kips', 0.0))
#     bot_M = float(getattr(calc_inputs, 'von_mises_bottom_bending_ft_kips', 0.0))
#     bot_P = float(getattr(calc_inputs, 'von_mises_bottom_pressure_psi', 0.0))
    
#     groove_depth_mm = float(getattr(calc_inputs, "groove_depth_mm", 0.0))
    
#     debug_print("MODE", f"Load cases - Top: T={top_T}, M={top_M}, P={top_P}")
#     debug_print("MODE", f"Load cases - Bottom: T={bot_T}, M={bot_M}, P={bot_P}")
    
#     # Step 6: Hydrostatic calculations
#     top_internal_psi = float(getattr(calc_inputs, 'top_internal_pressure_psi', 0.0))
#     mud_ppg = float(getattr(calc_inputs, 'internal_mud_ppg', 0.0))
#     water_depth_ft = float(getattr(calc_inputs, 'water_depth_ft', 0.0))
    
#     bottom_internal = top_internal_psi + mud_ppg * PSI_PER_FT_MUD_PER_PPG * water_depth_ft
#     bottom_external = PSI_PER_FT_WATER * water_depth_ft
#     diff_pressure = bottom_internal - bottom_external
    
#     debug_print("MODE", f"Hydrostatic: internal={bottom_internal:.1f}, external={bottom_external:.1f}")
    
#     if progress:
#         progress(0.4, "Running LOCAL internal pressure analysis")
    
#     # Step 7: Run LOCAL analyses
#     # Internal Pressure (VBA InternalPressure)
#     ip = from_calc_inputs_internal(calc_inputs)
#     ip.lost_mm = t_nom_mm - tr_burst
#     ip.inter_design_pressure_pa = float(bot_P) * PSI_TO_PA
#     ip_out = local_internal_pressure_analysis(ip, axial_profile, min(axial_profile))
    
#     if progress:
#         progress(0.5, "Running LOCAL external pressure analysis")
    
#     # External Pressure (VBA ExternalPressure)
#     ep = from_calc_inputs_external(calc_inputs, 
#                                  total_length_mm=len(axial_profile) * s_mm,
#                                  design_collapse_psi=getattr(calc_inputs, "collapse_pressure_psi", 0.0))
#     ep.lost_in = (t_nom_mm - tr_collapse) / MM_PER_IN
#     ep_out = local_external_pressure_analysis(ep, axial_profile)
    
#     if progress:
#         progress(0.7, "Running LOCAL circumferential flaw analysis")
    
#     # Circumferential Flaw (VBA CircunferentialFlaw)
#     cf_top = from_calc_inputs_circ(calc_inputs, 
#                                   loss_mm=t_nom_mm - tr_cf,
#                                   groove_depth_mm=groove_depth_mm,
#                                   pressure_psi=top_P, 
#                                   tension_kips=top_T,
#                                   bending_mx_ft_kips=top_M,
#                                   bending_my_ft_kips=0.0,
#                                   theta_deg_override=theta_deg)
    
#     cf_bot = from_calc_inputs_circ(calc_inputs,
#                                   loss_mm=t_nom_mm - tr_cf,
#                                   groove_depth_mm=groove_depth_mm,
#                                   pressure_psi=bot_P,
#                                   tension_kips=bot_T,
#                                   bending_mx_ft_kips=bot_M,
#                                   bending_my_ft_kips=0.0,
#                                   theta_deg_override=theta_deg)
    
#     cf_top_out = local_circumferential_flaw_analysis(cf_top, axial_profile, min(axial_profile))
#     cf_bot_out = local_circumferential_flaw_analysis(cf_bot, axial_profile, min(axial_profile))
    
#     # Determine governing case
#     cf_out = cf_top_out if cf_top_out["safety_factor"] <= cf_bot_out["safety_factor"] else cf_bot_out
#     cf_case = "top" if cf_out is cf_top_out else "bottom"
    
#     debug_print("MODE", f"Governing CF case: {cf_case}")
    
#     if progress:
#         progress(0.9, "Building series for chart")
    
#     # Step 8: Create series for chart (LOCAL mode feature)
#     positions_mm = [i * s_mm for i in range(len(axial_profile))]
#     win_pts = int(getattr(calc_inputs, "series_window_points", 0) or len(axial_profile))
#     win_pts = max(1, min(win_pts, len(axial_profile)))
#     half = win_pts // 2
    
#     debug_print("MODE", f"Building series with window_points={win_pts}")
    
#     series_burst, series_collapse, series_cf_top, series_cf_bottom = [], [], [], []
    
#     for i in range(len(axial_profile)):
#         # Window extraction for series
#         i0 = max(0, i - half)
#         i1 = min(len(axial_profile), i0 + win_pts)
#         if i1 - i0 < win_pts:
#             i0 = max(0, i1 - win_pts)
        
#         window_profile = axial_profile[i0:i1]
#         if len(window_profile) < 3:
#             window_profile = (window_profile + [window_profile[0]] * 3)[:3]
        
#         # Run analyses for this window
#         ip_i = from_calc_inputs_internal(calc_inputs)
#         ip_i.lost_mm = t_nom_mm - tr_burst
#         ip_i.inter_design_pressure_pa = float(bot_P) * PSI_TO_PA
#         ip_out_i = local_internal_pressure_analysis(ip_i, window_profile, min(window_profile))
#         series_burst.append(ip_out_i["remaining_life_years"])
        
#         ep_i = from_calc_inputs_external(calc_inputs,
#                                         total_length_mm=len(window_profile) * s_mm,
#                                         design_collapse_psi=getattr(calc_inputs, "collapse_pressure_psi", 0.0))
#         ep_i.lost_in = (t_nom_mm - tr_collapse) / MM_PER_IN
#         ep_out_i = local_external_pressure_analysis(ep_i, window_profile)
#         series_collapse.append(ep_out_i["remaining_life_years"])
        
#         cf_top_i = from_calc_inputs_circ(calc_inputs,
#                                         loss_mm=t_nom_mm - tr_cf,
#                                         groove_depth_mm=groove_depth_mm,
#                                         pressure_psi=top_P,
#                                         tension_kips=top_T,
#                                         bending_mx_ft_kips=top_M,
#                                         bending_my_ft_kips=0.0,
#                                         theta_deg_override=theta_deg)
        
#         cf_bot_i = from_calc_inputs_circ(calc_inputs,
#                                         loss_mm=t_nom_mm - tr_cf,
#                                         groove_depth_mm=groove_depth_mm,
#                                         pressure_psi=bot_P,
#                                         tension_kips=bot_T,
#                                         bending_mx_ft_kips=bot_M,
#                                         bending_my_ft_kips=0.0,
#                                         theta_deg_override=theta_deg)
        
#         series_cf_top.append(local_circumferential_flaw_analysis(cf_top_i, window_profile, min(window_profile))["remaining_life_years"])
#         series_cf_bottom.append(local_circumferential_flaw_analysis(cf_bot_i, window_profile, min(window_profile))["remaining_life_years"])
    
#     # Find minimum values and positions
#     def _min_with_pos(series, positions):
#         if not series:
#             return None, None
#         min_val = min(series)
#         min_idx = series.index(min_val)
#         return min_val, positions[min_idx] if min_idx < len(positions) else None
    
#     min_burst_years, min_burst_pos = _min_with_pos(series_burst, positions_mm)
#     min_collapse_years, min_collapse_pos = _min_with_pos(series_collapse, positions_mm)
#     min_cf_top_years, min_cf_top_pos = _min_with_pos(series_cf_top, positions_mm)
#     min_cf_bot_years, min_cf_bot_pos = _min_with_pos(series_cf_bottom, positions_mm)
    
#     debug_print("MODE", "LOCAL mode analysis complete")
    
#     return {
#         "mode": "lml",
#         "reference_wall_thickness_mm": min(tr_burst, tr_collapse, tr_cf),
#         "avg_min_rows_mm": sum(circumferential_profile) / len(circumferential_profile),
#         "avg_min_cols_mm": sum(axial_profile) / len(axial_profile),
#         "loss_mm": t_nom_mm - min(tr_burst, tr_collapse, tr_cf),
#         "theta_deg": theta_deg,
        
#         "ip_remaining_life_years": ip_out["remaining_life_years"],
#         "ip_rsf_min": ip_out["rsf_min"],
#         "ip_rsfa_limit": ip_out["rsfa_limit"],
#         "ip_mawp_psi": ip_out["mawp_psi"],
        
#         "ep_remaining_life_years": ep_out["remaining_life_years"],
#         "ep_safety_factor": ep_out["safety_factor"],
#         "ep_mawpr_psi": ep_out["mawpr_psi"],
        
#         "cf_remaining_life_years": cf_out["remaining_life_years"],
#         "cf_safety_factor": cf_out["safety_factor"],
#         "cf_maximum_stress_mpa": cf_out["maximum_stress_mpa"],
#         "cf_sigma_circumferential_mpa": cf_out["sigma_circumferential_mpa"],
#         "cf_governing_case": cf_case,
#         "cf_top_safety_factor": cf_top_out["safety_factor"],
#         "cf_bottom_safety_factor": cf_bot_out["safety_factor"],
        
#         "bottom_internal_pressure_mud_psi": bottom_internal,
#         "bottom_external_pressure_water_psi": bottom_external,
#         "differential_pressure_psi": diff_pressure,
        
#         # Chart series
#         "positions_mm": positions_mm,
#         "series_burst_years": series_burst,
#         "series_collapse_years": series_collapse,
#         "series_cf_top_years": series_cf_top,
#         "series_cf_bottom_years": series_cf_bottom,
        
#         "min_rl_burst_years": min_burst_years,
#         "min_rl_burst_pos_mm": min_burst_pos,
#         "min_rl_collapse_years": min_collapse_years,
#         "min_rl_collapse_pos_mm": min_collapse_pos,
#         "min_rl_cf_top_years": min_cf_top_years,
#         "min_rl_cf_top_pos_mm": min_cf_top_pos,
#         "min_rl_cf_bottom_years": min_cf_bot_years,
#         "min_rl_cf_bottom_pos_mm": min_cf_bot_pos,
#     }
















































































# # def run_global(calc_inputs, input_grid_mm: Matrix, input_s_mm: float, input_c_mm: float, progress=None):
# #     """GLOBAL MODE - VBA LML_All_Global_option2 equivalent."""
    
# #     debug_print("MODE", "Starting GLOBAL mode analysis")
    
# #     if progress:
# #         progress(0.1, "Normalizing grid to VBA orientation")
    
# #     # Step 1: Normalize grid
# #     vba_grid, s_mm, c_mm = normalize_grid_to_vba_orientation(input_grid_mm, input_s_mm, input_c_mm)
    
# #     t_nom_mm = calc_inputs.nominal_wall_in * MM_PER_IN
# #     lost_input_mm = float(getattr(calc_inputs, "loss_mm", 0.0))
    
# #     # Grid dimensions (VBA orientation)
# #     num_circum_rows = len(vba_grid)  # Should be 164
# #     num_axial_cols = len(vba_grid[0]) if vba_grid else 0
    
# #     debug_print("MODE", f"GLOBAL grid: {num_circum_rows} circum x {num_axial_cols} axial")
    
# #     # Window parameters
# #     win_pts = int(getattr(calc_inputs, "global_window_points", 0))
# #     if win_pts <= 0:
# #         win_pts = min(num_axial_cols, max(10, num_axial_cols // 10))
    
# #     no_ov = bool(getattr(calc_inputs, "global_no_overlap", False))
# #     if no_ov:
# #         step_pts = win_pts
# #     else:
# #         step_pts = int(getattr(calc_inputs, "global_window_step_points", 0))
# #         if step_pts <= 0:
# #             step_pts = max(1, win_pts // 4)
    
# #     win_pts = max(3, min(win_pts, num_axial_cols))
# #     step_pts = max(1, step_pts)
    
# #     debug_print("MODE", f"Window params: size={win_pts}, step={step_pts}, no_overlap={no_ov}")
    
# #     # Load cases
# #     top_T = float(getattr(calc_inputs, 'von_mises_top_tension_kips', 0.0))
# #     top_M = float(getattr(calc_inputs, 'von_mises_top_bending_ft_kips', 0.0))
# #     top_P = float(getattr(calc_inputs, 'von_mises_top_pressure_psi', 0.0))
    
# #     bot_T = float(getattr(calc_inputs, 'von_mises_bottom_tension_kips', 0.0))
# #     bot_M = float(getattr(calc_inputs, 'von_mises_bottom_bending_ft_kips', 0.0))
# #     bot_P = float(getattr(calc_inputs, 'von_mises_bottom_pressure_psi', 0.0))
    
# #     groove_depth_mm = float(getattr(calc_inputs, "groove_depth_mm", 0.0))
# #     theta_fixed = float(getattr(calc_inputs, "groove_angle_deg", 180.0))
    
# #     # Hydrostatic
# #     top_internal_psi = float(getattr(calc_inputs, 'top_internal_pressure_psi', 0.0))
# #     mud_ppg = float(getattr(calc_inputs, 'internal_mud_ppg', 0.0))
# #     water_depth_ft = float(getattr(calc_inputs, 'water_depth_ft', 0.0))
    
# #     bottom_internal = top_internal_psi + mud_ppg * PSI_PER_FT_MUD_PER_PPG * water_depth_ft
# #     bottom_external = PSI_PER_FT_WATER * water_depth_ft
# #     diff_pressure = bottom_internal - bottom_external
    
# #     if progress:
# #         progress(0.2, "Starting GLOBAL sliding window analysis")
    
# #     windows = []
# #     count_num = 0
    
# #     # VBA Global sliding window loop
# #     for col_start in range(0, num_axial_cols - win_pts + 1, step_pts):
# #         count_num += 1
        
# #         if progress:
# #             prog = 0.2 + 0.6 * count_num / ((num_axial_cols - win_pts) // step_pts + 1)
# #             progress(prog, f"Processing window {count_num}")
        
# #         debug_print("WINDOW", f"=== Window {count_num}: col_start={col_start} ===")
        
# #         # Extract window
# #         window_grid = extract_window_vba_style(vba_grid, col_start, win_pts)
        
# #         # Compute profiles for this window
# #         axial_prof, circum_prof, avg_lml_wt = compute_profiles_with_vba_zero_handling(
# #             window_grid, t_nom_mm
# #         )
        
# #         # Compute tr values for this window
# #         tr_burst = compute_tr_by_failure_mode(axial_prof, circum_prof, t_nom_mm, 'burst')
# #         tr_collapse = compute_tr_by_failure_mode(axial_prof, circum_prof, t_nom_mm, 'collapse')
# #         tr_cf = compute_tr_by_failure_mode(axial_prof, circum_prof, t_nom_mm, 'circumferential')
        
# #         # GLOBAL analysis functions
# #         # Internal Pressure
# #         ip = from_calc_inputs_internal(calc_inputs)
# #         ip.lost_mm = t_nom_mm - tr_burst
# #         ip.inter_design_pressure_pa = float(bot_P) * PSI_TO_PA
# #         ip_prof = axial_prof if len(axial_prof) >= 3 else (axial_prof * 3)[:3]
# #         ip_out = global_internal_pressure_analysis(ip, ip_prof, min(ip_prof))
        
# #         # External Pressure
# #         ep = from_calc_inputs_external(calc_inputs,
# #                                       total_length_mm=len(axial_prof) * s_mm,
# #                                       design_collapse_psi=getattr(calc_inputs, "collapse_pressure_psi", 0.0))
# #         ep.lost_in = (t_nom_mm - tr_collapse) / MM_PER_IN
# #         ep_prof = axial_prof if len(axial_prof) >= 2 else [axial_prof[0]] * 2
# #         ep_out = global_external_pressure_analysis(ep, ep_prof)
        
# #         # Circumferential Flaw
# #         cf_top = from_calc_inputs_circ(calc_inputs,
# #                                       loss_mm=t_nom_mm - tr_cf,
# #                                       groove_depth_mm=groove_depth_mm,
# #                                       pressure_psi=top_P,
# #                                       tension_kips=top_T,
# #                                       bending_mx_ft_kips=top_M,
# #                                       bending_my_ft_kips=0.0,
# #                                       theta_deg_override=theta_fixed)
        
# #         cf_bot = from_calc_inputs_circ(calc_inputs,
# #                                       loss_mm=t_nom_mm - tr_cf,
# #                                       groove_depth_mm=groove_depth_mm,
# #                                       pressure_psi=bot_P,
# #                                       tension_kips=bot_T,
# #                                       bending_mx_ft_kips=bot_M,
# #                                       bending_my_ft_kips=0.0,
# #                                       theta_deg_override=theta_fixed)
        
# #         cf_top_out = global_circumferential_flaw_analysis(cf_top, axial_prof, min(axial_prof))
# #         cf_bot_out = global_circumferential_flaw_analysis(cf_bot, axial_prof, min(axial_prof))
        
# #         # Store window results
# #         window_result = {
# #             "start_index": col_start,
# #             "start_pos_mm": col_start * s_mm,
# #             "end_pos_mm": (col_start + win_pts - 1) * s_mm,
# #             "count_num": count_num,
            
# #             "tr_burst_mm": tr_burst,
# #             "loss_burst_mm": t_nom_mm - tr_burst,
# #             "tr_collapse_mm": tr_collapse,
# #             "loss_collapse_mm": t_nom_mm - tr_collapse,
# #             "tr_cf_mm": tr_cf,
# #             "loss_cf_mm": t_nom_mm - tr_cf,
# #             "theta_deg": theta_fixed,
            
# #             "ip_years": ip_out["remaining_life_years"],
# #             "ip_rsf_min": ip_out.get("rsf_min", 0.0),
# #             "ip_mawp_psi": ip_out.get("mawp_psi", 0.0),
            
# #             "ep_years": ep_out["remaining_life_years"],
# #             "ep_sf": ep_out["safety_factor"],
# #             "ep_mawpr_psi": ep_out["mawpr_psi"],
            
# #             "cf_top_years": cf_top_out["remaining_life_years"],
# #             "cf_top_sf": cf_top_out["safety_factor"],
# #             "cf_bottom_years": cf_bot_out["remaining_life_years"],
# #             "cf_bottom_sf": cf_bot_out["safety_factor"],
# #             "cf_sf_governing": min(cf_top_out["safety_factor"], cf_bot_out["safety_factor"]),
# #         }
        
# #         windows.append(window_result)
    
# #     # Handle final window if needed
# #     if col_start + step_pts < num_axial_cols and num_axial_cols >= win_pts:
# #         col_start = num_axial_cols - win_pts
# #         count_num += 1
        
# #         debug_print("WINDOW", f"=== Final window {count_num}: col_start={col_start} ===")
        
# #         window_grid = extract_window_vba_style(vba_grid, col_start, win_pts)
# #         axial_prof, circum_prof, avg_lml_wt = compute_profiles_with_vba_zero_handling(
# #             window_grid, t_nom_mm
# #         )
        
# #         # ... (repeat analysis for final window) ...
# #         # [Similar code as above for the final window]
    
# #     if progress:
# #         progress(0.8, "Computing overall results")
    
# #     # Overall summary using full grid
# #     full_window = extract_window_vba_style(vba_grid, 0, num_axial_cols)
# #     full_axial, full_circum, _ = compute_profiles_with_vba_zero_handling(full_window, t_nom_mm)
    
# #     full_tr_burst = compute_tr_by_failure_mode(full_axial, full_circum, t_nom_mm, 'burst')
# #     full_tr_collapse = compute_tr_by_failure_mode(full_axial, full_circum, t_nom_mm, 'collapse')
# #     full_tr_cf = compute_tr_by_failure_mode(full_axial, full_circum, t_nom_mm, 'circumferential')
    
# #     # Run GLOBAL analyses on full grid
# #     ip_all_cfg = from_calc_inputs_internal(calc_inputs)
# #     ip_all_cfg.lost_mm = t_nom_mm - full_tr_burst
# #     ip_all_cfg.inter_design_pressure_pa = float(bot_P) * PSI_TO_PA
# #     ip_all = global_internal_pressure_analysis(ip_all_cfg, full_axial, min(full_axial))
    
# #     ep_all_cfg = from_calc_inputs_external(calc_inputs,
# #                                           total_length_mm=len(full_axial) * s_mm,
# #                                           design_collapse_psi=getattr(calc_inputs, "collapse_pressure_psi", 0.0))
# #     ep_all_cfg.lost_in = (t_nom_mm - full_tr_collapse) / MM_PER_IN
# #     ep_all = global_external_pressure_analysis(ep_all_cfg, full_axial)
    
# #     cf_top_all_cfg = from_calc_inputs_circ(calc_inputs,
# #                                           loss_mm=t_nom_mm - full_tr_cf,
# #                                           groove_depth_mm=groove_depth_mm,
# #                                           pressure_psi=top_P,
# #                                           tension_kips=top_T,
# #                                           bending_mx_ft_kips=top_M,
# #                                           bending_my_ft_kips=0.0,
# #                                           theta_deg_override=theta_fixed)
    
# #     cf_bot_all_cfg = from_calc_inputs_circ(calc_inputs,
# #                                           loss_mm=t_nom_mm - full_tr_cf,
# #                                           groove_depth_mm=groove_depth_mm,
# #                                           pressure_psi=bot_P,
# #                                           tension_kips=bot_T,
# #                                           bending_mx_ft_kips=bot_M,
# #                                           bending_my_ft_kips=0.0,
# #                                           theta_deg_override=theta_fixed)
    
# #     cf_top_all = global_circumferential_flaw_analysis(cf_top_all_cfg, full_axial, min(full_axial))
# #     cf_bot_all = global_circumferential_flaw_analysis(cf_bot_all_cfg, full_axial, min(full_axial))
    
# #     # Build series from windows
# #     win_positions = [w["start_pos_mm"] for w in windows]
# #     s_ip = [w["ip_years"] for w in windows]
# #     s_ep = [w["ep_years"] for w in windows]
# #     s_cf_t = [w["cf_top_years"] for w in windows]
# #     s_cf_b = [w["cf_bottom_years"] for w in windows]
    
# #     # Find minimum values
# #     def _min_with_pos(series_key):
# #         if not windows:
# #             return None, None
# #         vals = [(w[series_key], w["start_pos_mm"]) for w in windows if series_key in w]
# #         if not vals:
# #             return None, None
# #         min_val, min_pos = min(vals, key=lambda x: x[0])
# #         return min_val, min_pos
    
# #     min_burst_years, min_burst_pos = _min_with_pos('ip_years')
# #     min_collapse_years, min_collapse_pos = _min_with_pos('ep_years')
# #     min_cf_top_years, min_cf_top_pos = _min_with_pos('cf_top_years')
# #     min_cf_bot_years, min_cf_bot_pos = _min_with_pos('cf_bottom_years')
    
# #     debug_print("MODE", "GLOBAL mode analysis complete")
    
# #     return {
# #         "mode": "global",
        
# #         "reference_wall_thickness_mm": min(full_tr_burst, full_tr_collapse, full_tr_cf),
# #         "avg_min_rows_mm": sum(full_circum) / len(full_circum),
# #         "avg_min_cols_mm": sum(full_axial) / len(full_axial),
# #         "loss_mm": t_nom_mm - min(full_tr_burst, full_tr_collapse, full_tr_cf),
# #         "theta_deg": theta_fixed,
        
# #         "bottom_internal_pressure_mud_psi": bottom_internal,
# #         "bottom_external_pressure_water_psi": bottom_external,
# #         "differential_pressure_psi": diff_pressure,
        
# #         "ip_remaining_life_years": ip_all["remaining_life_years"],
# #         "ip_rsf_min": ip_all.get("rsf_min", 0.0),
# #         "ip_mawp_psi": ip_all.get("mawp_psi", 0.0),
        
# #         "ep_remaining_life_years": ep_all["remaining_life_years"],
# #         "ep_safety_factor": ep_all["safety_factor"],
# #         "ep_mawpr_psi": ep_all["mawpr_psi"],
        
# #         "cf_remaining_life_years": min(cf_top_all["remaining_life_years"],
# #                                       cf_bot_all["remaining_life_years"]),
# #         "cf_safety_factor": min(cf_top_all["safety_factor"],
# #                                cf_bot_all["safety_factor"]),
# #         "cf_governing_case": "top" if cf_top_all["safety_factor"] <= cf_bot_all["safety_factor"] else "bottom",
# #         "cf_top_safety_factor": cf_top_all["safety_factor"],
# #         "cf_bottom_safety_factor": cf_bot_all["safety_factor"],
        
# #         "positions_mm": win_positions,
# #         "series_burst_years": s_ip,
# #         "series_collapse_years": s_ep,
# #         "series_cf_top_years": s_cf_t,
# #         "series_cf_bottom_years": s_cf_b,
        
# #         "min_rl_burst_years": min_burst_years,
# #         "min_rl_burst_pos_mm": min_burst_pos,
# #         "min_rl_collapse_years": min_collapse_years,
# #         "min_rl_collapse_pos_mm": min_collapse_pos,
# #         "min_rl_cf_top_years": min_cf_top_years,
# #         "min_rl_cf_top_pos_mm": min_cf_top_pos,
# #         "min_rl_cf_bottom_years": min_cf_bot_years,
# #         "min_rl_cf_bottom_pos_mm": min_cf_bot_pos,
        
# #         "windows": windows,
# #         "window_count": len(windows),
# #         "window_size_pts": win_pts,
# #         "window_step_pts": step_pts,
# #     }


# # def run_global(calc_inputs, input_grid_mm: Matrix, input_s_mm: float, input_c_mm: float, progress=None):
# #     """GLOBAL MODE - VBA LML_All_Global_option2 equivalent."""
    
# #     debug_print("MODE", "Starting GLOBAL mode analysis")
    
# #     if progress:
# #         progress(0.1, "Normalizing grid to VBA orientation")
    
# #     # Step 1: Normalize grid
# #     vba_grid, s_mm, c_mm = normalize_grid_to_vba_orientation(input_grid_mm, input_s_mm, input_c_mm)
    
# #     t_nom_mm = calc_inputs.nominal_wall_in * MM_PER_IN
# #     lost_input_mm = float(getattr(calc_inputs, "loss_mm", 0.0))
    
# #     # Grid dimensions (VBA orientation)
# #     num_circum_rows = len(vba_grid)  # Should be 164
# #     num_axial_cols = len(vba_grid[0]) if vba_grid else 0
    
# #     debug_print("MODE", f"GLOBAL grid: {num_circum_rows} circum x {num_axial_cols} axial")
    
# #     # Window parameters
# #     win_pts = int(getattr(calc_inputs, "global_window_points", 0))
# #     if win_pts <= 0:
# #         win_pts = min(num_axial_cols, max(10, num_axial_cols // 10))
    
# #     no_ov = bool(getattr(calc_inputs, "global_no_overlap", False))
# #     if no_ov:
# #         step_pts = win_pts
# #     else:
# #         step_pts = int(getattr(calc_inputs, "global_window_step_points", 0))
# #         if step_pts <= 0:
# #             step_pts = max(1, win_pts // 4)
    
# #     win_pts = max(3, min(win_pts, num_axial_cols))
# #     step_pts = max(1, step_pts)
    
# #     debug_print("MODE", f"Window params: size={win_pts}, step={step_pts}, no_overlap={no_ov}")
    
# #     # Load cases
# #     top_T = float(getattr(calc_inputs, 'von_mises_top_tension_kips', 0.0))
# #     top_M = float(getattr(calc_inputs, 'von_mises_top_bending_ft_kips', 0.0))
# #     top_P = float(getattr(calc_inputs, 'von_mises_top_pressure_psi', 0.0))
    
# #     bot_T = float(getattr(calc_inputs, 'von_mises_bottom_tension_kips', 0.0))
# #     bot_M = float(getattr(calc_inputs, 'von_mises_bottom_bending_ft_kips', 0.0))
# #     bot_P = float(getattr(calc_inputs, 'von_mises_bottom_pressure_psi', 0.0))
    
# #     groove_depth_mm = float(getattr(calc_inputs, "groove_depth_mm", 0.0))
# #     theta_fixed = float(getattr(calc_inputs, "groove_angle_deg", 180.0))
    
# #     # Hydrostatic
# #     top_internal_psi = float(getattr(calc_inputs, 'top_internal_pressure_psi', 0.0))
# #     mud_ppg = float(getattr(calc_inputs, 'internal_mud_ppg', 0.0))
# #     water_depth_ft = float(getattr(calc_inputs, 'water_depth_ft', 0.0))
    
# #     bottom_internal = top_internal_psi + mud_ppg * PSI_PER_FT_MUD_PER_PPG * water_depth_ft
# #     bottom_external = PSI_PER_FT_WATER * water_depth_ft
# #     diff_pressure = bottom_internal - bottom_external
    
# #     if progress:
# #         progress(0.2, "Starting GLOBAL sliding window analysis")
    
# #     windows = []
# #     count_num = 0
    
# #     # VBA Global sliding window loop
# #     for col_start in range(0, num_axial_cols - win_pts + 1, step_pts):
# #         count_num += 1
        
# #         if progress:
# #             prog = 0.2 + 0.6 * count_num / ((num_axial_cols - win_pts) // step_pts + 1)
# #             progress(prog, f"Processing window {count_num}")
        
# #         debug_print("WINDOW", f"=== Window {count_num}: col_start={col_start} ===")
        
# #         # Extract window
# #         window_grid = extract_window_vba_style(vba_grid, col_start, win_pts)
        
# #         # Compute profiles for this window
# #         axial_prof, circum_prof, avg_lml_wt = compute_profiles_with_vba_zero_handling(
# #             window_grid, t_nom_mm
# #         )
        
# #         # Compute tr values for this window
# #         tr_burst = compute_tr_by_failure_mode(axial_prof, circum_prof, t_nom_mm, 'burst')
# #         tr_collapse = compute_tr_by_failure_mode(axial_prof, circum_prof, t_nom_mm, 'collapse')
# #         tr_cf = compute_tr_by_failure_mode(axial_prof, circum_prof, t_nom_mm, 'circumferential')
        
# #         # GLOBAL analysis functions
# #         # Internal Pressure
# #         ip = from_calc_inputs_internal(calc_inputs)
# #         ip.lost_mm = t_nom_mm - tr_burst
# #         ip.inter_design_pressure_pa = float(bot_P) * PSI_TO_PA
# #         ip_prof = axial_prof if len(axial_prof) >= 3 else (axial_prof * 3)[:3]
# #         ip_out = global_internal_pressure_analysis(ip, ip_prof, min(ip_prof))
        
# #         # External Pressure
# #         ep = from_calc_inputs_external(calc_inputs,
# #                                       total_length_mm=len(axial_prof) * s_mm,
# #                                       design_collapse_psi=getattr(calc_inputs, "collapse_pressure_psi", 0.0))
# #         ep.lost_in = (t_nom_mm - tr_collapse) / MM_PER_IN
# #         ep_prof = axial_prof if len(axial_prof) >= 2 else [axial_prof[0]] * 2
# #         ep_out = global_external_pressure_analysis(ep, ep_prof)
        
# #         # Circumferential Flaw
# #         cf_top = from_calc_inputs_circ(calc_inputs,
# #                                       loss_mm=t_nom_mm - tr_cf,
# #                                       groove_depth_mm=groove_depth_mm,
# #                                       pressure_psi=top_P,
# #                                       tension_kips=top_T,
# #                                       bending_mx_ft_kips=top_M,
# #                                       bending_my_ft_kips=0.0,
# #                                       theta_deg_override=theta_fixed)
        
# #         cf_bot = from_calc_inputs_circ(calc_inputs,
# #                                       loss_mm=t_nom_mm - tr_cf,
# #                                       groove_depth_mm=groove_depth_mm,
# #                                       pressure_psi=bot_P,
# #                                       tension_kips=bot_T,
# #                                       bending_mx_ft_kips=bot_M,
# #                                       bending_my_ft_kips=0.0,
# #                                       theta_deg_override=theta_fixed)
        
# #         cf_top_out = global_circumferential_flaw_analysis(cf_top, axial_prof, min(axial_prof))
# #         cf_bot_out = global_circumferential_flaw_analysis(cf_bot, axial_prof, min(axial_prof))
        
# #         # Store window results
# #         window_result = {
# #             "start_index": col_start,
# #             "start_pos_mm": col_start * s_mm,
# #             "end_pos_mm": (col_start + win_pts - 1) * s_mm,
# #             "count_num": count_num,
            
# #             "tr_burst_mm": tr_burst,
# #             "loss_burst_mm": t_nom_mm - tr_burst,
# #             "tr_collapse_mm": tr_collapse,
# #             "loss_collapse_mm": t_nom_mm - tr_collapse,
# #             "tr_cf_mm": tr_cf,
# #             "loss_cf_mm": t_nom_mm - tr_cf,
# #             "theta_deg": theta_fixed,
            
# #             "ip_years": ip_out["remaining_life_years"],
# #             "ip_rsf_min": ip_out.get("rsf_min", 0.0),
# #             "ip_mawp_psi": ip_out.get("mawp_psi", 0.0),
            
# #             "ep_years": ep_out["remaining_life_years"],
# #             "ep_sf": ep_out["safety_factor"],
# #             "ep_mawpr_psi": ep_out["mawpr_psi"],
            
# #             "cf_top_years": cf_top_out["remaining_life_years"],
# #             "cf_top_sf": cf_top_out["safety_factor"],
# #             "cf_bottom_years": cf_bot_out["remaining_life_years"],
# #             "cf_bottom_sf": cf_bot_out["safety_factor"],
# #             "cf_sf_governing": min(cf_top_out["safety_factor"], cf_bot_out["safety_factor"]),
# #         }
        
# #         windows.append(window_result)
    
# #     # Handle final window if needed
# #     if col_start + step_pts < num_axial_cols and num_axial_cols >= win_pts:
# #         col_start = num_axial_cols - win_pts
# #         count_num += 1
        
# #         debug_print("WINDOW", f"=== Final window {count_num}: col_start={col_start} ===")
        
# #         window_grid = extract_window_vba_style(vba_grid, col_start, win_pts)
# #         axial_prof, circum_prof, avg_lml_wt = compute_profiles_with_vba_zero_handling(
# #             window_grid, t_nom_mm
# #         )
        
# #         # ... (repeat analysis for final window) ...
# #         # [Similar code as above for the final window]
    
# #     if progress:
# #         progress(0.8, "Computing overall results")
    
# #     if windows:
# #         # Find worst window for each analysis
# #         ip_worst = min(windows, key=lambda w: w["ip_years"])
# #         ep_worst = min(windows, key=lambda w: w["ep_years"])
# #         cf_worst = min(windows, key=lambda w: min(w["cf_top_years"], w["cf_bottom_years"]))
        
# #         # Use first window for reference values (they should be similar across windows)
# #         first_window = windows[0]
# #     # Build series from windows
# #     win_positions = [w["start_pos_mm"] for w in windows]
# #     s_ip = [w["ip_years"] for w in windows]
# #     s_ep = [w["ep_years"] for w in windows]
# #     s_cf_t = [w["cf_top_years"] for w in windows]
# #     s_cf_b = [w["cf_bottom_years"] for w in windows]
    
# #     # Find minimum values
# #     def _min_with_pos(series_key):
# #         if not windows:
# #             return None, None
# #         vals = [(w[series_key], w["start_pos_mm"]) for w in windows if series_key in w]
# #         if not vals:
# #             return None, None
# #         min_val, min_pos = min(vals, key=lambda x: x[0])
# #         return min_val, min_pos
    
# #     min_burst_years, min_burst_pos = _min_with_pos('ip_years')
# #     min_collapse_years, min_collapse_pos = _min_with_pos('ep_years')
# #     min_cf_top_years, min_cf_top_pos = _min_with_pos('cf_top_years')
# #     min_cf_bot_years, min_cf_bot_pos = _min_with_pos('cf_bottom_years')
    
# #     debug_print("MODE", "GLOBAL mode analysis complete")
    
# #     return {
# #         "mode": "global",
        
# #         "reference_wall_thickness_mm": min(full_tr_burst, full_tr_collapse, full_tr_cf),
# #         "avg_min_rows_mm": sum(full_circum) / len(full_circum),
# #         "avg_min_cols_mm": sum(full_axial) / len(full_axial),
# #         "loss_mm": t_nom_mm - min(full_tr_burst, full_tr_collapse, full_tr_cf),
# #         "theta_deg": theta_fixed,
        
# #         "bottom_internal_pressure_mud_psi": bottom_internal,
# #         "bottom_external_pressure_water_psi": bottom_external,
# #         "differential_pressure_psi": diff_pressure,
        
# #         "ip_remaining_life_years": ip_all["remaining_life_years"],
# #         "ip_rsf_min": ip_all.get("rsf_min", 0.0),
# #         "ip_mawp_psi": ip_all.get("mawp_psi", 0.0),
        
# #         "ep_remaining_life_years": ep_all["remaining_life_years"],
# #         "ep_safety_factor": ep_all["safety_factor"],
# #         "ep_mawpr_psi": ep_all["mawpr_psi"],
        
# #         "cf_remaining_life_years": min(cf_top_all["remaining_life_years"],
# #                                       cf_bot_all["remaining_life_years"]),
# #         "cf_safety_factor": min(cf_top_all["safety_factor"],
# #                                cf_bot_all["safety_factor"]),
# #         "cf_governing_case": "top" if cf_top_all["safety_factor"] <= cf_bot_all["safety_factor"] else "bottom",
# #         "cf_top_safety_factor": cf_top_all["safety_factor"],
# #         "cf_bottom_safety_factor": cf_bot_all["safety_factor"],
        
# #         "positions_mm": win_positions,
# #         "series_burst_years": s_ip,
# #         "series_collapse_years": s_ep,
# #         "series_cf_top_years": s_cf_t,
# #         "series_cf_bottom_years": s_cf_b,
        
# #         "min_rl_burst_years": min_burst_years,
# #         "min_rl_burst_pos_mm": min_burst_pos,
# #         "min_rl_collapse_years": min_collapse_years,
# #         "min_rl_collapse_pos_mm": min_collapse_pos,
# #         "min_rl_cf_top_years": min_cf_top_years,
# #         "min_rl_cf_top_pos_mm": min_cf_top_pos,
# #         "min_rl_cf_bottom_years": min_cf_bot_years,
# #         "min_rl_cf_bottom_pos_mm": min_cf_bot_pos,
        
# #         "windows": windows,
# #         "window_count": len(windows),
# #         "window_size_pts": win_pts,
# #         "window_step_pts": step_pts,
# #     }


# #HOOOOLDDD
# # def run_global(calc_inputs, input_grid_mm: Matrix, input_s_mm: float, input_c_mm: float, progress=None):
# #     """GLOBAL MODE - VBA LML_All_Global_option2 equivalent."""
    
# #     debug_print("MODE", "Starting GLOBAL mode analysis")
    
# #     if progress:
# #         progress(0.1, "Normalizing grid to VBA orientation")
    
# #     # Step 1: Normalize grid
# #     vba_grid, s_mm, c_mm = normalize_grid_to_vba_orientation(input_grid_mm, input_s_mm, input_c_mm)
    
# #     t_nom_mm = calc_inputs.nominal_wall_in * MM_PER_IN
# #     lost_input_mm = float(getattr(calc_inputs, "loss_mm", 0.0))
    
# #     # Grid dimensions (VBA orientation)
# #     num_circum_rows = len(vba_grid)  # Should be 164
# #     num_axial_cols = len(vba_grid[0]) if vba_grid else 0
    
# #     debug_print("MODE", f"GLOBAL grid: {num_circum_rows} circum x {num_axial_cols} axial")
    
# #     # Window parameters
# #     win_pts = int(getattr(calc_inputs, "global_window_points", 0))
# #     if win_pts <= 0:
# #         win_pts = min(num_axial_cols, max(10, num_axial_cols // 10))
    
# #     no_ov = bool(getattr(calc_inputs, "global_no_overlap", False))
# #     if no_ov:
# #         step_pts = win_pts
# #     else:
# #         step_pts = int(getattr(calc_inputs, "global_window_step_points", 0))
# #         if step_pts <= 0:
# #             step_pts = max(1, win_pts // 4)
    
# #     win_pts = max(3, min(win_pts, num_axial_cols))
# #     step_pts = max(1, step_pts)
    
# #     debug_print("MODE", f"Window params: size={win_pts}, step={step_pts}, no_overlap={no_ov}")
    
# #     # Load cases
# #     # top_T = float(getattr(calc_inputs, 'von_mises_top_tension_kips', 0.0))
# #     # top_M = float(getattr(calc_inputs, 'von_mises_top_bending_ft_kips', 0.0))
# #     # top_P = float(getattr(calc_inputs, 'von_mises_top_pressure_psi', 0.0))
    
# #     # bot_T = float(getattr(calc_inputs, 'von_mises_bottom_tension_kips', 0.0))
# #     # bot_M = float(getattr(calc_inputs, 'von_mises_bottom_bending_ft_kips', 0.0))
# #     # bot_P = float(getattr(calc_inputs, 'von_mises_bottom_pressure_psi', 0.0))
    
# #     top_T = float(getattr(calc_inputs, 'von_mises_top_tension_kips', 0.0))
# #     top_VM_M = float(getattr(calc_inputs, 'von_mises_top_bending_ft_kips', 0.0))
# #     top_P = float(getattr(calc_inputs, 'von_mises_top_pressure_psi', 0.0))

# #     bot_T = float(getattr(calc_inputs, 'von_mises_bottom_tension_kips', 0.0))
# #     bot_VM_M = float(getattr(calc_inputs, 'von_mises_bottom_bending_ft_kips', 0.0))
# #     bot_P = float(getattr(calc_inputs, 'von_mises_bottom_pressure_psi', 0.0))

# #     # Excel parity: Top -> Mx, Bottom -> My
# #     top_mx, top_my = top_VM_M, 0.0
# #     bot_mx, bot_my = bot_VM_M, 0.0

# #     groove_depth_mm = float(getattr(calc_inputs, "groove_depth_mm", 0.0))
# #     # theta_fixed = float(getattr(calc_inputs, "groove_angle_deg", 180.0))
# #     theta_fallback = float(getattr(calc_inputs, "groove_angle_deg", 180.0))
# #     # Hydrostatic
# #     top_internal_psi = float(getattr(calc_inputs, 'top_internal_pressure_psi', 0.0))
# #     mud_ppg = float(getattr(calc_inputs, 'internal_mud_ppg', 0.0))
# #     water_depth_ft = float(getattr(calc_inputs, 'water_depth_ft', 0.0))
    
# #     bottom_internal = top_internal_psi + mud_ppg * PSI_PER_FT_MUD_PER_PPG * water_depth_ft
# #     bottom_external = PSI_PER_FT_WATER * water_depth_ft
# #     diff_pressure = bottom_internal - bottom_external
    
# #     if progress:
# #         progress(0.2, "Starting GLOBAL sliding window analysis")
    
# #     windows = []
# #     count_num = 0
    
# #     # VBA Global sliding window loop
# #     for col_start in range(0, num_axial_cols - win_pts + 1, step_pts):
# #         count_num += 1
        
# #         if progress:
# #             prog = 0.2 + 0.6 * count_num / ((num_axial_cols - win_pts) // step_pts + 1)
# #             progress(prog, f"Processing window {count_num}")
        
# #         debug_print("WINDOW", f"=== Window {count_num}: col_start={col_start} ===")
        
# #         # Extract window
# #         window_grid = extract_window_vba_style(vba_grid, col_start, win_pts)
        
# #         # Compute profiles for this window
# #         axial_prof, circum_prof, avg_lml_wt = compute_profiles_with_vba_zero_handling(
# #             window_grid, t_nom_mm
# #         )
        
        
# #         # Compute tr values for this window
# #         tr_burst = compute_tr_by_failure_mode(axial_prof, circum_prof, t_nom_mm, 'burst')
# #         tr_collapse = compute_tr_by_failure_mode(axial_prof, circum_prof, t_nom_mm, 'collapse')
# #         #tr_cf = compute_tr_by_failure_mode(axial_prof, circum_prof, t_nom_mm, 'circumferential')
        
# #         # loss_cf_mm = t_nom_mm - tr_cf
# #         # theta_top = compute_theta_from_circum_profile(circum_prof, c_mm, t_nom_mm, loss_cf_mm)
# #         # theta_bottom = theta_top

# #         # A: CF tr must match VBA’s July 2023 rule: tr_cf = averageMinColumn
# #         avg_min_cols = sum(axial_prof) / len(axial_prof) if axial_prof else t_nom_mm
# #         tr_cf = avg_min_cols
# #         loss_cf_mm = t_nom_mm - tr_cf

# #         # B: θ per window (keep your old function if that gave best parity; shown here with the Excel-style +2 tweak)
# #         theta_top = compute_theta_from_circum_profile(circum_prof, c_mm, t_nom_mm, loss_cf_mm)  # or compute_theta_excel_style(...)
# #         theta_bottom = theta_top

# #         # C: use circumferential min for tmm in CF geometry
# #         tmm_cf = min(circum_prof) if circum_prof else t_nom_mm

# #         if not (0.0 < theta_top <= 360.0):
# #             # theta_top = theta_fallback
# #             # theta_bottom = theta_fallback
# #             print(f"WARNING: Computed invalid theta ({theta_top}°). !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")
# #         # GLOBAL analysis functions
# #         # Internal Pressure - FIX: Use internal_design_pressure_psi, not bot_P
# #         debug_print("RUNNER_CHECK", f"IP using design pressure: {calc_inputs.internal_design_pressure_psi} psi")

# #         ip = from_calc_inputs_internal(calc_inputs)
# #         ip.lost_mm = t_nom_mm - tr_burst
# #         ip.inter_design_pressure_pa = float(calc_inputs.internal_design_pressure_psi) * PSI_TO_PA  # FIXED
# #         ip_prof = axial_prof if len(axial_prof) >= 3 else (axial_prof * 3)[:3]
# #         ip_out = global_internal_pressure_analysis(ip, ip_prof, min(ip_prof))
        
# #         # External Pressure
# #         ep = from_calc_inputs_external(calc_inputs,
# #                                       total_length_mm=len(axial_prof) * s_mm,
# #                                       design_collapse_psi=getattr(calc_inputs, "collapse_pressure_psi", 0.0))
# #         ep.lost_in = (t_nom_mm - tr_collapse) / MM_PER_IN
# #         ep_prof = axial_prof if len(axial_prof) >= 2 else [axial_prof[0]] * 2
# #         ep_out = global_external_pressure_analysis(ep, ep_prof)
        
# #         # Circumferential Flaw
# #         # Before CF analysis:
# #         debug_print("RUNNER_CHECK", f"CF Top: P={top_P}, T={top_T}, Mx={top_mx}, My={top_my}, θ={theta_top}")
# #         debug_print("RUNNER_CHECK", f"CF Bot: P={bot_P}, T={bot_T}, Mx={bot_mx}, My={bot_my}, θ={theta_bottom}")
# #         debug_print("RUNNER_CHECK", f"Groove depth: {groove_depth_mm:.3f}mm, Theta: {theta_top}°")

# #         cf_top = from_calc_inputs_circ(calc_inputs,
# #                                       loss_mm=loss_cf_mm,
# #                                       groove_depth_mm=groove_depth_mm,
# #                                       pressure_psi=top_P,
# #                                       tension_kips=top_T,
# #                                       bending_mx_ft_kips=top_mx,
# #                                       bending_my_ft_kips=top_my,
# #                                       theta_deg_override=theta_top)
        
# #         cf_bot = from_calc_inputs_circ(calc_inputs,
# #                                       loss_mm=loss_cf_mm,
# #                                       groove_depth_mm=groove_depth_mm,
# #                                       pressure_psi=bot_P,
# #                                       tension_kips=bot_T,
# #                                       bending_mx_ft_kips=bot_mx,
# #                                       bending_my_ft_kips=bot_my,
# #                                       theta_deg_override=theta_bottom)
        
# #         # cf_top_out = global_circumferential_flaw_analysis(cf_top, axial_prof, min(axial_prof))
# #         # cf_bot_out = global_circumferential_flaw_analysis(cf_bot, axial_prof, min(axial_prof))
# #         cf_top_out = global_circumferential_flaw_analysis(cf_top, circum_prof, tmm_cf)
# #         cf_bot_out = global_circumferential_flaw_analysis(cf_bot, circum_prof, tmm_cf)
        
# #         # Store window results
# #         window_result = {
# #             "start_index": col_start,
# #             "start_pos_mm": col_start * s_mm,
# #             "end_pos_mm": (col_start + win_pts - 1) * s_mm,
# #             "count_num": count_num,
            
# #             "tr_burst_mm": tr_burst,
# #             "loss_burst_mm": t_nom_mm - tr_burst,
# #             "tr_collapse_mm": tr_collapse,
# #             "loss_collapse_mm": t_nom_mm - tr_collapse,
# #             "tr_cf_mm": tr_cf,
# #             "loss_cf_mm": t_nom_mm - tr_cf,
# #             "theta_deg": theta_top,
            
# #             "ip_years": ip_out["remaining_life_years"],
# #             "ip_rsf_min": ip_out.get("rsf_min", 0.0),
# #             "ip_mawp_psi": ip_out.get("mawp_psi", 0.0),
            
# #             "ep_years": ep_out["remaining_life_years"],
# #             "ep_sf": ep_out["safety_factor"],
# #             "ep_mawpr_psi": ep_out["mawpr_psi"],
            
# #             "cf_top_years": cf_top_out["remaining_life_years"],
# #             "cf_top_sf": cf_top_out["safety_factor"],
# #             "cf_bottom_years": cf_bot_out["remaining_life_years"],
# #             "cf_bottom_sf": cf_bot_out["safety_factor"],
# #             "cf_sf_governing": min(cf_top_out["safety_factor"], cf_bot_out["safety_factor"]),
# #         }
        
# #         windows.append(window_result)
    
# #     # Handle final window if needed
# #     if num_axial_cols >= win_pts and (not windows or windows[-1]["start_index"] + win_pts < num_axial_cols):
# #         col_start = num_axial_cols - win_pts
# #         count_num += 1
        
# #         debug_print("WINDOW", f"=== Final window {count_num}: col_start={col_start} ===")
        
# #         # Repeat analysis for final window (same code as above)
# #         window_grid = extract_window_vba_style(vba_grid, col_start, win_pts)
# #         axial_prof, circum_prof, avg_lml_wt = compute_profiles_with_vba_zero_handling(window_grid, t_nom_mm)
        
# #         tr_burst = compute_tr_by_failure_mode(axial_prof, circum_prof, t_nom_mm, 'burst')
# #         tr_collapse = compute_tr_by_failure_mode(axial_prof, circum_prof, t_nom_mm, 'collapse')
# #         tr_cf = compute_tr_by_failure_mode(axial_prof, circum_prof, t_nom_mm, 'circumferential')
        
# #         # Repeat all analyses with FIXED internal pressure
# #         ip = from_calc_inputs_internal(calc_inputs)
# #         ip.lost_mm = t_nom_mm - tr_burst
# #         ip.inter_design_pressure_pa = float(calc_inputs.internal_design_pressure_psi) * PSI_TO_PA  # FIXED
# #         ip_prof = axial_prof if len(axial_prof) >= 3 else (axial_prof * 3)[:3]
# #         ip_out = global_internal_pressure_analysis(ip, ip_prof, min(ip_prof))
        
# #         # ... (rest of analyses same as above)
# #         # Add to windows list
    
# #     if progress:
# #         progress(0.8, "Computing overall results")
    
# #     # NO FULL GRID ANALYSIS - just use window results
# #     if windows:
# #         # Find worst windows
# #         ip_worst = min(windows, key=lambda w: w["ip_years"])
# #         ep_worst = min(windows, key=lambda w: w["ep_years"])
# #         cf_worst = min(windows, key=lambda w: min(w["cf_top_years"], w["cf_bottom_years"]))
# #         idx_cf_worst = windows.index(cf_worst)  
# #         theta_governing = windows[idx_cf_worst]["theta_deg"]
# #         # Use first window for reference values
# #         first_window = windows[0]
        
# #         # Build series from windows
# #         win_positions = [w["start_pos_mm"] for w in windows]
# #         s_ip = [w["ip_years"] for w in windows]
# #         s_ep = [w["ep_years"] for w in windows]
# #         s_cf_t = [w["cf_top_years"] for w in windows]
# #         s_cf_b = [w["cf_bottom_years"] for w in windows]
        
# #         # Find minimum values with positions
# #         def _min_with_pos(series_key):
# #             if not windows:
# #                 return None, None
# #             vals = [(w[series_key], w["start_pos_mm"]) for w in windows if series_key in w]
# #             if not vals:
# #                 return None, None
# #             min_val, min_pos = min(vals, key=lambda x: x[0])
# #             return min_val, min_pos
        
# #         min_burst_years, min_burst_pos = _min_with_pos('ip_years')
# #         min_collapse_years, min_collapse_pos = _min_with_pos('ep_years')
# #         min_cf_top_years, min_cf_top_pos = _min_with_pos('cf_top_years')
# #         min_cf_bot_years, min_cf_bot_pos = _min_with_pos('cf_bottom_years')
        
# #         debug_print("MODE", "GLOBAL mode analysis complete")
        
# #         return {
# #             "mode": "global",
            
# #             # Use values from worst windows, not full grid
# #             "reference_wall_thickness_mm": min(first_window["tr_burst_mm"], 
# #                                               first_window["tr_collapse_mm"], 
# #                                               first_window["tr_cf_mm"]),
# #             "avg_min_rows_mm": 0.0,  # Not calculated in GLOBAL
# #             "avg_min_cols_mm": 0.0,  # Not calculated in GLOBAL
# #             "loss_mm": first_window["loss_burst_mm"],
# #             "theta_deg": theta_governing,
            
# #             "bottom_internal_pressure_mud_psi": bottom_internal,
# #             "bottom_external_pressure_water_psi": bottom_external,
# #             "differential_pressure_psi": diff_pressure,
            
# #             # Use worst window results
# #             "ip_remaining_life_years": ip_worst["ip_years"],
# #             "ip_rsf_min": ip_worst["ip_rsf_min"],
# #             "ip_mawp_psi": ip_worst["ip_mawp_psi"],
            
# #             "ep_remaining_life_years": ep_worst["ep_years"],
# #             "ep_safety_factor": ep_worst["ep_sf"],
# #             "ep_mawpr_psi": ep_worst["ep_mawpr_psi"],
            
# #             "cf_remaining_life_years": min(cf_worst["cf_top_years"], cf_worst["cf_bottom_years"]),
# #             "cf_safety_factor": cf_worst["cf_sf_governing"],
# #             "cf_governing_case": "top" if cf_worst["cf_top_sf"] <= cf_worst["cf_bottom_sf"] else "bottom",
# #             "cf_top_safety_factor": cf_worst["cf_top_sf"],
# #             "cf_bottom_safety_factor": cf_worst["cf_bottom_sf"],
            
# #             "positions_mm": win_positions,
# #             "series_burst_years": s_ip,
# #             "series_collapse_years": s_ep,
# #             "series_cf_top_years": s_cf_t,
# #             "series_cf_bottom_years": s_cf_b,
            
# #             "min_rl_burst_years": min_burst_years,
# #             "min_rl_burst_pos_mm": min_burst_pos,
# #             "min_rl_collapse_years": min_collapse_years,
# #             "min_rl_collapse_pos_mm": min_collapse_pos,
# #             "min_rl_cf_top_years": min_cf_top_years,
# #             "min_rl_cf_top_pos_mm": min_cf_top_pos,
# #             "min_rl_cf_bottom_years": min_cf_bot_years,
# #             "min_rl_cf_bottom_pos_mm": min_cf_bot_pos,
            
# #             "windows": windows,
# #             "window_count": len(windows),
# #             "window_size_pts": win_pts,
# #             "window_step_pts": step_pts,
# #         }
    
# #     # Fallback if no windows
# #     return {"mode": "global", "error": "No windows processed"}

# from math import isfinite
# # CURRENT
# def compute_tr_vba_exact_cf(window_grid, avg_lml_wt, t_nom_mm):
#     """
#     Compute TR for circumferential flaw like VBA LMLvonMisesGlobal:
#       1) raw column minima (no hi-filtering, zeros allowed, blanks ignored)
#       2) VBA zero-handling on the column minima
#       3) TR = average of the zero-handled column minima
#     Fallbacks mirror Excel behavior.
#     """
#     # Fallback to nominal if window is empty
#     if not window_grid or not window_grid[0]:
#         return float(t_nom_mm)

#     R = len(window_grid)
#     C = len(window_grid[0])

#     # 1) raw min per column (ignore non-numeric / non-finite; include zeros)
#     col_mins = []
#     for j in range(C):
#         col_vals = []
#         for i in range(R):
#             v = window_grid[i][j]
#             if v is not None:
#                 try:
#                     vf = float(v)
#                 except (TypeError, ValueError):
#                     continue
#                 if isfinite(vf):
#                     col_vals.append(vf)
#         raw_min = min(col_vals) if col_vals else 0.0
#         col_mins.append(raw_min)

#     # 2) VBA zero-handling over the column minima sequence
#     final_col_mins = []
#     for j in range(C):
#         if col_mins[j] == 0.0:
#             if j == 0:
#                 val = avg_lml_wt
#             elif j == 1:
#                 val = final_col_mins[0] if final_col_mins else avg_lml_wt
#             elif j == C - 1:
#                 val = final_col_mins[-1] if final_col_mins else avg_lml_wt
#             else:
#                 # min of previous two values
#                 val = min(final_col_mins[j-1],
#                           final_col_mins[j-2] if j >= 2 else final_col_mins[j-1])
#         else:
#             val = col_mins[j]
#         final_col_mins.append(val)

#     # 3) TR = average of final column minima (Excel: averageMinColumn)
#     return (sum(final_col_mins) / len(final_col_mins)) if final_col_mins else float(t_nom_mm)

# def run_global(calc_inputs, input_grid_mm: Matrix, input_s_mm: float, input_c_mm: float, progress=None):
#     """GLOBAL MODE - VBA LML_All_Global_option2 equivalent."""
#     debug_print("MODE", "Starting GLOBAL mode analysis")
    
#     if progress:
#         progress(0.1, "Normalizing grid to VBA orientation")
    
#     # Step 1: Normalize grid
#     vba_grid, s_mm, c_mm = normalize_grid_to_vba_orientation(input_grid_mm, input_s_mm, input_c_mm)
    
#     offset_mm = 0.0
#     start_pts = int(getattr(calc_inputs, "global_start_col_points",
#                             getattr(calc_inputs, "start_column", 0)) or 0)

#     if start_pts > 0:
#         # Grid dimensions (VBA orientation) BEFORE slicing
#         num_circum_rows = len(vba_grid)
#         num_axial_cols  = len(vba_grid[0]) if vba_grid else 0

#         if start_pts >= num_axial_cols:
#             debug_print("MODE", f"Start column {start_pts} ≥ grid cols {num_axial_cols} -> nothing to analyze")
#             return {"mode": "global", "error": "Start column beyond grid"}

#         # slice columns to the right
#         vba_grid = [row[start_pts:] for row in vba_grid]
#         offset_mm = start_pts * s_mm  # shift all reported positions

#     num_circum_rows = len(vba_grid)
#     num_axial_cols  = len(vba_grid[0]) if vba_grid else 0
#     debug_print("MODE", f"GLOBAL grid (post-start-slice): {num_circum_rows} circum x {num_axial_cols} axial")
                                                                                        
#     t_nom_mm = calc_inputs.nominal_wall_in * MM_PER_IN
#     lost_input_mm = float(getattr(calc_inputs, "loss_mm", 0.0))
    
#     # Grid dimensions (VBA orientation)
#     num_circum_rows = len(vba_grid)  # Should be 164
#     num_axial_cols = len(vba_grid[0]) if vba_grid else 0
    
#     debug_print("MODE", f"GLOBAL grid: {num_circum_rows} circum x {num_axial_cols} axial")
    
#     # Window parameters
#     win_pts = int(getattr(calc_inputs, "global_window_points", 0))
#     if win_pts <= 0:
#         win_pts = num_axial_cols  # 0 means "full block" like Excel convenience

#     no_ov = bool(getattr(calc_inputs, "global_no_overlap", False))
#     if no_ov:
#         step_pts = win_pts                # no-overlap ⇒ step = window
#     else:
#         step_pts = int(getattr(calc_inputs, "global_window_step_points", 0))
#         if step_pts <= 0:
#             step_pts = max(1, win_pts // 4)

#     # clamp window size to available columns (allow 1-N; you already replicate profiles where needed)
#     win_pts  = max(1, min(win_pts,  num_axial_cols))
#     step_pts = max(1, step_pts)

#     debug_print("MODE", f"Window params: size={win_pts}, step={step_pts}, no_overlap={no_ov}")
    
#     # Load cases
    
#     top_T = float(getattr(calc_inputs, 'von_mises_top_tension_kips', 0.0))
#     top_VM_M = float(getattr(calc_inputs, 'von_mises_top_bending_ft_kips', 0.0))
#     top_P = float(getattr(calc_inputs, 'von_mises_top_pressure_psi', 0.0))

#     bot_T = float(getattr(calc_inputs, 'von_mises_bottom_tension_kips', 0.0))
#     bot_VM_M = float(getattr(calc_inputs, 'von_mises_bottom_bending_ft_kips', 0.0))
#     bot_P = float(getattr(calc_inputs, 'von_mises_bottom_pressure_psi', 0.0))

#     # Excel parity: Top -> Mx, Bottom -> My
#     top_mx, top_my = top_VM_M, float(getattr(calc_inputs, 'bending_my_ft_kips', 0.0))
#     bot_mx, bot_my = bot_VM_M, float(getattr(calc_inputs, 'bending_my_ft_kips', 0.0))

#     groove_depth_mm = float(getattr(calc_inputs, "groove_depth_mm", 0.0))

#     # Hydrostatic
#     top_internal_psi = float(getattr(calc_inputs, 'top_internal_pressure_psi', 0.0))
#     mud_ppg = float(getattr(calc_inputs, 'internal_mud_ppg', 0.0))
#     water_depth_ft = float(getattr(calc_inputs, 'water_depth_ft', 0.0))
    
#     bottom_internal = top_internal_psi + mud_ppg * PSI_PER_FT_MUD_PER_PPG * water_depth_ft
#     bottom_external = PSI_PER_FT_WATER * water_depth_ft
#     diff_pressure = bottom_internal - bottom_external
    
#     if progress:
#         progress(0.2, "Starting GLOBAL sliding window analysis")
    
#     windows = []
#     count_num = 0
    
#     # VBA Global sliding window loop
#     for col_start in range(0, num_axial_cols - win_pts + 1, step_pts):
#         count_num += 1
        
#         if progress:
#             prog = 0.2 + 0.6 * count_num / ((num_axial_cols - win_pts) // step_pts + 1)
#             progress(prog, f"Processing window {count_num}")
        
#         debug_print("WINDOW", f"=== Window {count_num}: col_start={col_start} ===")
        
#         # Extract window
#         window_grid = extract_window_vba_style(vba_grid, col_start, win_pts)
        
#         for row_idx, row in enumerate(window_grid):
#             row_str = " ".join([f"{v:7.3f}" if v is not None else "   None" for v in row])

#         # Compute profiles for this window
#         axial_prof, circum_prof, avg_lml_wt = compute_profiles_with_vba_zero_handling(
#             window_grid, t_nom_mm
#         )
            
#         # Compute tr values for this window
#         tr_burst = compute_tr_by_failure_mode(axial_prof, circum_prof, t_nom_mm, 'burst')
#         tr_collapse = compute_tr_by_failure_mode(axial_prof, circum_prof, t_nom_mm, 'collapse')
#         #tr_cf = compute_tr_by_failure_mode(axial_prof, circum_prof, t_nom_mm, 'circumferential')
#         tr_cf = compute_tr_vba_exact_cf(window_grid, avg_lml_wt,t_nom_mm)
#         loss_cf_mm = t_nom_mm - tr_cf


#         def theta_from_excel_threshold(circum_prof, tr):
#             N = len(circum_prof)
#             if N < 2:
#                 return 360.0 if N else 360.0

#             # Pairwise minima (segments k = 1..N-1 in VBA; 0..N-2 here)
#             ti = [min(circum_prof[k], circum_prof[k+1]) for k in range(N-1)]

#             # Inclusive compare like VBA:
#             idxs_1based = [k+1 for k, v in enumerate(ti) if v <= tr]  # segments in 1..N-1
#             if not idxs_1based:
#                 return 360.0

#             first_seg = idxs_1based[0]
#             last_seg  = idxs_1based[-1]

#             # VBA: If Point1 = 1 Then Point1 = 2
#             if first_seg == 1:
#                 first_seg = 2

#             # Nodes (1-based) at the expanded ends: (Point1−1) .. (Point2+1)
#             start_node = max(1, first_seg - 1)
#             end_node   = min(N, last_seg + 1)

#             # Intervals, not points:
#             intervals = end_node - start_node
#             theta = intervals * 360.0 / N
#             return max(360.0 / N, min(360.0, theta))


#         tr_for_theta = tr_cf  # This is t_nom - loss_cf_mm
#         theta = theta_from_excel_threshold(circum_prof, tr_for_theta)

        
#         # GLOBAL analysis functions
#         # Internal Pressure - FIX: Use internal_design_pressure_psi, not bot_P
#         debug_print("RUNNER_CHECK", f"IP using design pressure: {calc_inputs.internal_design_pressure_psi} psi")

#         ip = from_calc_inputs_internal(calc_inputs)
#         ip.lost_mm = t_nom_mm - tr_burst
#         ip.inter_design_pressure_pa = float(calc_inputs.internal_design_pressure_psi) * PSI_TO_PA  # FIXED
#         ip_prof = axial_prof if len(axial_prof) >= 3 else (axial_prof * 3)[:3]
#         ip_out = global_internal_pressure_analysis(ip, ip_prof, min(ip_prof))
        
#         # External Pressure
#         ep = from_calc_inputs_external(calc_inputs,
#                                       total_length_mm=len(axial_prof) * s_mm,
#                                       design_collapse_psi=getattr(calc_inputs, "collapse_pressure_psi", 0.0))
#         ep.lost_in = (t_nom_mm - tr_collapse) / MM_PER_IN
#         ep_prof = axial_prof if len(axial_prof) >= 2 else [axial_prof[0]] * 2
#         ep_out = global_external_pressure_analysis(ep, ep_prof)
        


#         def _min_wall_excel_for_gd(window_grid, t_nom_mm):
#             hi = 2.0 * max(0.0, t_nom_mm)
#             m = None
#             for row in window_grid:
#                 for v in row:
#                     try:
#                         vv = float(v)
#                     except (TypeError, ValueError):
#                         continue
#                     if 0.0 < vv <= hi:
#                         m = vv if m is None or vv < m else m
#             return m if m is not None else t_nom_mm

#         # inside the window loop, before from_calc_inputs_circ(...)
#         wt_min_win = _min_wall_excel_for_gd(window_grid, t_nom_mm)
#         groove_depth_win = max(0.0, t_nom_mm - wt_min_win - lost_input_mm)

#         # Circumferential Flaw


#         cf_top = from_calc_inputs_circ(calc_inputs,
#                                       loss_mm=loss_cf_mm,
#                                       groove_depth_mm=groove_depth_win,
#                                       pressure_psi=top_P,
#                                       tension_kips=top_T,
#                                       bending_mx_ft_kips=top_mx,
#                                       bending_my_ft_kips=top_my,
#                                       theta_deg_override=theta)
        
#         cf_bot = from_calc_inputs_circ(calc_inputs,
#                                       loss_mm=loss_cf_mm,
#                                       groove_depth_mm=groove_depth_win,
#                                       pressure_psi=bot_P,
#                                       tension_kips=bot_T,
#                                       bending_mx_ft_kips=bot_mx,
#                                       bending_my_ft_kips=bot_my,
#                                       theta_deg_override=theta)
        
#         # cf_top_out = global_circumferential_flaw_analysis(cf_top, axial_prof, min(axial_prof))
#         # cf_bot_out = global_circumferential_flaw_analysis(cf_bot, axial_prof, min(axial_prof))
#         tmm_cf = min(circum_prof) if circum_prof else t_nom_mm
#         cf_top_out = global_circumferential_flaw_analysis(cf_top, circum_prof, tmm_cf)
#         cf_bot_out = global_circumferential_flaw_analysis(cf_bot, circum_prof, tmm_cf)
        
       
#         # Store window results
#         window_result = {
#             "start_index": col_start,
#             "start_pos_mm": offset_mm + col_start * s_mm,
#             "end_pos_mm": offset_mm + (col_start + win_pts - 1) * s_mm,
#             "count_num": count_num,
            
#             "tr_burst_mm": tr_burst,
#             "loss_burst_mm": t_nom_mm - tr_burst,
#             "tr_collapse_mm": tr_collapse,
#             "loss_collapse_mm": t_nom_mm - tr_collapse,
#             "tr_cf_mm": tr_cf,
#             "loss_cf_mm": t_nom_mm - tr_cf,
#             "theta_deg": theta,
            
#             "ip_years": ip_out["remaining_life_years"],
#             "ip_rsf_min": ip_out.get("rsf_min", 0.0),
#             "ip_mawp_psi": ip_out.get("mawp_psi", 0.0),
            
#             "ep_years": ep_out["remaining_life_years"],
#             "ep_sf": ep_out["safety_factor"],
#             "ep_mawpr_psi": ep_out["mawpr_psi"],
            
#             "cf_top_years": cf_top_out["remaining_life_years"],
#             "cf_top_sf": cf_top_out["safety_factor"],
#             "cf_bottom_years": cf_bot_out["remaining_life_years"],
#             "cf_bottom_sf": cf_bot_out["safety_factor"],
#             "cf_sf_governing": min(cf_top_out["safety_factor"], cf_bot_out["safety_factor"]),
#         }
        
#         windows.append(window_result)
    
    
#     # Handle final window if needed
#     # if num_axial_cols >= win_pts and (not windows or windows[-1]["start_index"] + win_pts < num_axial_cols):
#     #     col_start = num_axial_cols - win_pts
#     #     count_num += 1
        
#     #     debug_print("WINDOW", f"=== Final window {count_num}: col_start={col_start} ===")
        
#     #     # Repeat analysis for final window (same code as above)
#     #     window_grid = extract_window_vba_style(vba_grid, col_start, win_pts)
#     #     axial_prof, circum_prof, avg_lml_wt = compute_profiles_with_vba_zero_handling(window_grid, t_nom_mm)
        
#     #     tr_burst = compute_tr_by_failure_mode(axial_prof, circum_prof, t_nom_mm, 'burst')
#     #     tr_collapse = compute_tr_by_failure_mode(axial_prof, circum_prof, t_nom_mm, 'collapse')
#     #     tr_cf = compute_tr_by_failure_mode(axial_prof, circum_prof, t_nom_mm, 'circumferential')
        
#     #     # Repeat all analyses with FIXED internal pressure
#     #     ip = from_calc_inputs_internal(calc_inputs)
#     #     ip.lost_mm = t_nom_mm - tr_burst
#     #     ip.inter_design_pressure_pa = float(calc_inputs.internal_design_pressure_psi) * PSI_TO_PA  # FIXED
#     #     ip_prof = axial_prof if len(axial_prof) >= 3 else (axial_prof * 3)[:3]
#     #     ip_out = global_internal_pressure_analysis(ip, ip_prof, min(ip_prof))
        
#     #     # ... (rest of analyses same as above)
#     #     # Add to windows list
    
#     if progress:
#         progress(0.8, "Computing overall results")
    
#     # NO FULL GRID ANALYSIS - just use window results
#     if windows:
#         # Find worst windows
#         ip_worst = min(windows, key=lambda w: w["ip_years"])
#         ep_worst = min(windows, key=lambda w: w["ep_years"])
#         cf_worst = min(windows, key=lambda w: min(w["cf_top_years"], w["cf_bottom_years"]))
#         idx_cf_worst = windows.index(cf_worst)  
#         theta_governing = windows[idx_cf_worst]["theta_deg"]
#         # Use first window for reference values
#         first_window = windows[0]
        
#         # Build series from windows
#         win_positions = [w["start_pos_mm"] for w in windows]
#         s_ip = [w["ip_years"] for w in windows]
#         s_ep = [w["ep_years"] for w in windows]
#         s_cf_t = [w["cf_top_years"] for w in windows]
#         s_cf_b = [w["cf_bottom_years"] for w in windows]
        
#         # Find minimum values with positions
#         def _min_with_pos(series_key):
#             if not windows:
#                 return None, None
#             vals = [(w[series_key], w["start_pos_mm"]) for w in windows if series_key in w]
#             if not vals:
#                 return None, None
#             min_val, min_pos = min(vals, key=lambda x: x[0])
#             return min_val, min_pos
        
#         min_burst_years, min_burst_pos = _min_with_pos('ip_years')
#         min_collapse_years, min_collapse_pos = _min_with_pos('ep_years')
#         min_cf_top_years, min_cf_top_pos = _min_with_pos('cf_top_years')
#         min_cf_bot_years, min_cf_bot_pos = _min_with_pos('cf_bottom_years')
        
#         debug_print("MODE", "GLOBAL mode analysis complete")
        
#         return {
#             "mode": "global",
            
#             # Use values from worst windows, not full grid
#             "reference_wall_thickness_mm": min(first_window["tr_burst_mm"], 
#                                               first_window["tr_collapse_mm"], 
#                                               first_window["tr_cf_mm"]),
#             "avg_min_rows_mm": 0.0,  # Not calculated in GLOBAL
#             "avg_min_cols_mm": 0.0,  # Not calculated in GLOBAL
#             "loss_mm": first_window["loss_burst_mm"],
#             "theta_deg": theta_governing,
            
#             "bottom_internal_pressure_mud_psi": bottom_internal,
#             "bottom_external_pressure_water_psi": bottom_external,
#             "differential_pressure_psi": diff_pressure,
            
#             # Use worst window results
#             "ip_remaining_life_years": ip_worst["ip_years"],
#             "ip_rsf_min": ip_worst["ip_rsf_min"],
#             "ip_mawp_psi": ip_worst["ip_mawp_psi"],
            
#             "ep_remaining_life_years": ep_worst["ep_years"],
#             "ep_safety_factor": ep_worst["ep_sf"],
#             "ep_mawpr_psi": ep_worst["ep_mawpr_psi"],
            
#             "cf_remaining_life_years": min(cf_worst["cf_top_years"], cf_worst["cf_bottom_years"]),
#             "cf_safety_factor": cf_worst["cf_sf_governing"],
#             "cf_governing_case": "top" if cf_worst["cf_top_sf"] <= cf_worst["cf_bottom_sf"] else "bottom",
#             "cf_top_safety_factor": cf_worst["cf_top_sf"],
#             "cf_bottom_safety_factor": cf_worst["cf_bottom_sf"],
            
#             "positions_mm": win_positions,
#             "series_burst_years": s_ip,
#             "series_collapse_years": s_ep,
#             "series_cf_top_years": s_cf_t,
#             "series_cf_bottom_years": s_cf_b,
            
#             "min_rl_burst_years": min_burst_years,
#             "min_rl_burst_pos_mm": min_burst_pos,
#             "min_rl_collapse_years": min_collapse_years,
#             "min_rl_collapse_pos_mm": min_collapse_pos,
#             "min_rl_cf_top_years": min_cf_top_years,
#             "min_rl_cf_top_pos_mm": min_cf_top_pos,
#             "min_rl_cf_bottom_years": min_cf_bot_years,
#             "min_rl_cf_bottom_pos_mm": min_cf_bot_pos,
            
#             "windows": windows,
#             "window_count": len(windows),
#             "window_size_pts": win_pts,
#             "window_step_pts": step_pts,
#         }
    
#     # Fallback if no windows
#     return {"mode": "global", "error": "No windows processed"}



























# # VBA_PI6  = 3.1416               
# # VBA_PI15 = 3.14159265358979 

# # def vba_tr_cf_average_min_column(window_grid, t_nom_mm: float) -> float:
# #     """
# #     Excel (July 2023 rule): tr_cf = average of the per-column minima,
# #     with no rounding before the average.
# #     window_grid is [rows][cols] in VBA orientation (rows=circum, cols=axial).
# #     """
# #     cols = zip(*window_grid)
# #     hi = 2.0 * max(0.0, t_nom_mm)
# #     col_mins = []
# #     for col in cols:
# #         vs = [float(v) for v in col
# #               if v is not None and 0.0 < float(v) <= hi]
# #         col_mins.append(min(vs) if vs else t_nom_mm)
# #     return sum(col_mins) / len(col_mins)

# # def theta_from_excel_threshold(circum_prof, tr):
# #     N = len(circum_prof)
# #     if N < 2:
# #         return 360.0

# #     # Pairwise segment minima: segments k = 1..N-1 in VBA ⇔ 0..N-2 here
# #     seg_min = [min(circum_prof[k], circum_prof[k+1]) for k in range(N-1)]

# #     # Inclusive comparison like VBA (<= tr)
# #     seg_hits_1based = [k+1 for k, v in enumerate(seg_min) if v <= tr]
# #     if not seg_hits_1based:
# #         return 360.0

# #     first_seg = seg_hits_1based[0]
# #     last_seg  = seg_hits_1based[-1]

# #     # VBA: If Point1 = 1 Then Point1 = 2  (avoid touching the very first node)
# #     if first_seg == 1:
# #         first_seg = 2

# #     # Expand to nodes: (Point1−1) .. (Point2+1), 1-based inclusive
# #     start_node = max(1, first_seg - 1)
# #     end_node   = min(N, last_seg + 1)

# #     # Intervals, not points
# #     intervals = end_node - start_node
# #     theta = intervals * 360.0 / N

# #     # Snap to Excel’s grid and bounds
# #     return max(360.0 / N, min(360.0, theta))

# # def run_global(calc_inputs, input_grid_mm: Matrix, input_s_mm: float, input_c_mm: float, progress=None):
# #     cf_log: list[str] = []

# #     def _log_cf(msg: str):
# #         cf_log.append(msg)

# #     cf_bottom_log_path = f"cf_bottom_trace_{datetime.now():%Y%m%d_%H%M%S}.txt"

# #     if progress: progress(0.1, "Normalizing grid to VBA orientation")

# #     # 1) Same orientation as VBA: rows=circum, cols=axial
# #     vba_grid, s_mm, c_mm = normalize_grid_to_vba_orientation(input_grid_mm, input_s_mm, input_c_mm)

# #     offset_mm = 0.0
# #     start_pts = int(getattr(calc_inputs, "global_start_col_points",
# #                             getattr(calc_inputs, "start_column", 0)) or 0)
# #     if start_pts > 0:
# #         num_axial_cols = len(vba_grid[0]) if vba_grid else 0
# #         if start_pts >= num_axial_cols:
# #             return {"mode": "global", "error": "Start column beyond grid"}
# #         vba_grid = [row[start_pts:] for row in vba_grid]
# #         offset_mm = start_pts * s_mm

# #     num_circum_rows = len(vba_grid)
# #     num_axial_cols  = len(vba_grid[0]) if vba_grid else 0

# #     t_nom_mm = float(calc_inputs.nominal_wall_in) * MM_PER_IN

# #     # Window controls (VBA-style defaults)
# #     win_pts = int(getattr(calc_inputs, "global_window_points", 0))
# #     if win_pts <= 0:
# #         win_pts = num_axial_cols
# #     no_ov = bool(getattr(calc_inputs, "global_no_overlap", False))
# #     if no_ov:
# #         step_pts = win_pts
# #     else:
# #         step_pts = int(getattr(calc_inputs, "global_window_step_points", 0)) or max(1, win_pts // 4)

# #     win_pts  = max(1, min(win_pts, num_axial_cols))
# #     step_pts = max(1, step_pts)

# #     # Loads (match Excel mapping: use Mx only; My=0)
# #     top_T  = float(getattr(calc_inputs, 'von_mises_top_tension_kips', 0.0))
# #     top_P  = float(getattr(calc_inputs, 'von_mises_top_pressure_psi', 0.0))
# #     top_VM_M = float(getattr(calc_inputs, 'von_mises_top_bending_ft_kips', 0.0))

# #     bot_T  = float(getattr(calc_inputs, 'von_mises_bottom_tension_kips', 0.0))
# #     bot_P  = float(getattr(calc_inputs, 'von_mises_bottom_pressure_psi', 0.0))
# #     bot_VM_M = float(getattr(calc_inputs, 'von_mises_bottom_bending_ft_kips', 0.0))

# #     top_mx, top_my = top_VM_M, 0.0
# #     bot_mx, bot_my = 0.0,      bot_VM_M

# #     groove_depth_mm = float(getattr(calc_inputs, "groove_depth_mm", 0.0))

# #     _log_cf("# GLOBAL CF-BOTTOM TRACE")
# #     _log_cf(f"Grid: {num_circum_rows}x{num_axial_cols}, win={win_pts}, step={step_pts}, "
# #             f"no_overlap={int(no_ov)}, offset_mm={offset_mm:.3f}, start_pts={start_pts}")
# #     _log_cf(f"Nominal WT: {t_nom_mm:.3f} mm, groove_depth: {groove_depth_mm:.3f} mm, s={s_mm:.3f} mm, c={c_mm:.3f} mm")
# #     _log_cf(f"CF-bottom inputs: P={bot_P:.6f} psi, T={bot_T:.6f} kips, "
# #         f"Mx={bot_mx:.6f} ft-kips, My={bot_my:.6f} ft-kips")

# #     # Hydrostatic (unchanged)
# #     top_internal_psi = float(getattr(calc_inputs, 'top_internal_pressure_psi', 0.0))
# #     mud_ppg          = float(getattr(calc_inputs, 'internal_mud_ppg', 0.0))
# #     water_depth_ft   = float(getattr(calc_inputs, 'water_depth_ft', 0.0))
# #     bottom_internal  = top_internal_psi + mud_ppg * PSI_PER_FT_MUD_PER_PPG * water_depth_ft
# #     bottom_external  = PSI_PER_FT_WATER * water_depth_ft
# #     diff_pressure    = bottom_internal - bottom_external

# #     if progress: progress(0.2, "Starting GLOBAL sliding window analysis")

# #     windows = []
# #     count_num = 0

# #     for col_start in range(0, num_axial_cols - win_pts + 1, step_pts):
# #         count_num += 1

# #         # Extract window (VBA style)
# #         window_grid = extract_window_vba_style(vba_grid, col_start, win_pts)

# #         # Profiles with VBA zero-handling (unchanged)
# #         axial_prof, circum_prof, _ = compute_profiles_with_vba_zero_handling(window_grid, t_nom_mm)

# #         # tr by failure mode (unchanged for burst/collapse)
# #         tr_burst    = compute_tr_by_failure_mode(axial_prof, circum_prof, t_nom_mm, 'burst')
# #         tr_collapse = compute_tr_by_failure_mode(axial_prof, circum_prof, t_nom_mm, 'collapse')

# #         # ********** Excel parity for CF: **********
# #         # 1) tr_cf = average of per-column minima (NO rounding before the average)
# #         # tr_cf     = vba_tr_cf_average_min_column(window_grid, t_nom_mm)
# #         # tr_cf = sum(axial_prof) / len(axial_prof) if axial_prof else t_nom_mm
# #         tr_cf = vba_tr_cf_average_min_column(window_grid, t_nom_mm)
# #         loss_cf_mm = t_nom_mm - tr_cf

# #         # 2) theta: Excel threshold method
# #         tr_for_theta = tr_cf
# #         theta_top    = theta_from_excel_threshold(circum_prof, tr_for_theta)
# #         theta_bottom = theta_top

# #         # 3) tmm for CF geometry: circumferential min
# #         tmm_cf = min(circum_prof) if circum_prof else t_nom_mm
# #         # *******************************************

# #         # Internal pressure - use design pressure from inputs (unchanged)
# #         ip = from_calc_inputs_internal(calc_inputs)
# #         ip.lost_mm = t_nom_mm - tr_burst
# #         ip.inter_design_pressure_pa = float(calc_inputs.internal_design_pressure_psi) * PSI_TO_PA
# #         ip_prof = axial_prof if len(axial_prof) >= 3 else (axial_prof * 3)[:3]
# #         ip_out = global_internal_pressure_analysis(ip, ip_prof, min(ip_prof))

# #         # External pressure (unchanged)
# #         ep = from_calc_inputs_external(calc_inputs,
# #                                        total_length_mm=len(axial_prof) * s_mm,
# #                                        design_collapse_psi=getattr(calc_inputs, "collapse_pressure_psi", 0.0))
# #         ep.lost_in = (t_nom_mm - tr_collapse) / MM_PER_IN
# #         ep_prof = axial_prof if len(axial_prof) >= 2 else [axial_prof[0]] * 2
# #         ep_out = global_external_pressure_analysis(ep, ep_prof)

# #         # Circumferential flaw - EXACT mapping to Excel:
# #         #   - pressure: top_P / bot_P (psi)
# #         #   - tension: top_T / bot_T (kips)
# #         #   - bending: Mx = top_VM_M / bot_VM_M, My = 0
# #         #   - theta from the Excel threshold function
# #         cf_top = from_calc_inputs_circ(
# #             calc_inputs,
# #             loss_mm=loss_cf_mm,
# #             groove_depth_mm=groove_depth_mm,
# #             pressure_psi=top_P,
# #             tension_kips=top_T,
# #             bending_mx_ft_kips=top_mx,
# #             bending_my_ft_kips=top_my,
# #             theta_deg_override=theta_top,
# #         )
# #         cf_bot = from_calc_inputs_circ(
# #             calc_inputs,
# #             loss_mm=loss_cf_mm,
# #             groove_depth_mm=groove_depth_mm,
# #             pressure_psi=bot_P,
# #             tension_kips=bot_T,
# #             bending_mx_ft_kips=bot_mx,
# #             bending_my_ft_kips=bot_my,
# #             theta_deg_override=theta_bottom,
# #         )

# #         # Drive CF with circumferential profile and the circumferential tmm
# #         cf_top_out = global_circumferential_flaw_analysis(cf_top,   circum_prof, tmm_cf)
# #         cf_bot_out = global_circumferential_flaw_analysis(cf_bot,   circum_prof, tmm_cf)

# #         # Log (so the text file looks like Excel’s trace)
# #         w_start_mm = offset_mm + col_start * s_mm
# #         w_end_mm   = offset_mm + (col_start + win_pts - 1) * s_mm
# #         _log_cf("")
# #         _log_cf(f"-- Window {count_num} [{w_start_mm:.3f} .. {w_end_mm:.3f}] mm (col_start={col_start}, size={win_pts})")
# #         _log_cf(f"   theta={theta_bottom:.6f} deg, tmm_cf={tmm_cf:.6f} mm, tr_cf={tr_cf:.6f} mm, loss_cf={loss_cf_mm:.6f} mm")
# #         _log_cf(f"   CF-bottom OUT: years={cf_bot_out['remaining_life_years']:.9f}, SF={cf_bot_out['safety_factor']:.9f}")

# #         windows.append({
# #             "start_index": col_start,
# #             "start_pos_mm": w_start_mm,
# #             "end_pos_mm": w_end_mm,
# #             "count_num": count_num,

# #             "tr_burst_mm": tr_burst,
# #             "loss_burst_mm": t_nom_mm - tr_burst,
# #             "tr_collapse_mm": tr_collapse,
# #             "loss_collapse_mm": t_nom_mm - tr_collapse,
# #             "tr_cf_mm": tr_cf,
# #             "loss_cf_mm": loss_cf_mm,
# #             "theta_deg": theta_top,

# #             "ip_years": ip_out["remaining_life_years"],
# #             "ip_rsf_min": ip_out.get("rsf_min", 0.0),
# #             "ip_mawp_psi": ip_out.get("mawp_psi", 0.0),

# #             "ep_years": ep_out["remaining_life_years"],
# #             "ep_sf": ep_out["safety_factor"],
# #             "ep_mawpr_psi": ep_out["mawpr_psi"],

# #             "cf_top_years": cf_top_out["remaining_life_years"],
# #             "cf_top_sf": cf_top_out["safety_factor"],
# #             "cf_bottom_years": cf_bot_out["remaining_life_years"],
# #             "cf_bottom_sf": cf_bot_out["safety_factor"],
# #             "cf_sf_governing": min(cf_top_out["safety_factor"], cf_bot_out["safety_factor"]),
# #         })

# #     # Write the trace (optional)
# #     if cf_bottom_log_path:
# #         try:
# #             with open(cf_bottom_log_path, "w", encoding="utf-8") as f:
# #                 f.write("\n".join(cf_log) + "\n")
# #         except Exception:
# #             pass

# #     if progress: progress(0.8, "Computing overall results")

# #     if not windows:
# #         return {"mode": "global", "error": "No windows processed"}

# #     # Worst windows (Excel-equivalent behavior)
# #     ip_worst = min(windows, key=lambda w: w["ip_years"])
# #     ep_worst = min(windows, key=lambda w: w["ep_years"])
# #     cf_worst = min(windows, key=lambda w: min(w["cf_top_years"], w["cf_bottom_years"]))
# #     idx_cf_worst = windows.index(cf_worst)
# #     theta_governing = windows[idx_cf_worst]["theta_deg"]

# #     win_positions = [w["start_pos_mm"] for w in windows]
# #     s_ip  = [w["ip_years"] for w in windows]
# #     s_ep  = [w["ep_years"] for w in windows]
# #     s_cft = [w["cf_top_years"] for w in windows]
# #     s_cfb = [w["cf_bottom_years"] for w in windows]

# #     def _min_with_pos(series_key):
# #         vals = [(w[series_key], w["start_pos_mm"]) for w in windows if series_key in w]
# #         return min(vals, key=lambda x: x[0]) if vals else (None, None)

# #     min_burst_years,  min_burst_pos  = _min_with_pos('ip_years')
# #     min_collapse_years, min_collapse_pos = _min_with_pos('ep_years')
# #     min_cf_top_years,  min_cf_top_pos  = _min_with_pos('cf_top_years')
# #     min_cf_bot_years,  min_cf_bot_pos  = _min_with_pos('cf_bottom_years')

# #     first_window = windows[0]
# #     return {
# #         "mode": "global",
# #         "reference_wall_thickness_mm": min(first_window["tr_burst_mm"],
# #                                            first_window["tr_collapse_mm"],
# #                                            first_window["tr_cf_mm"]),
# #         "avg_min_rows_mm": 0.0,
# #         "avg_min_cols_mm": 0.0,
# #         "loss_mm": first_window["loss_burst_mm"],
# #         "theta_deg": theta_governing,

# #         "bottom_internal_pressure_mud_psi": bottom_internal,
# #         "bottom_external_pressure_water_psi": bottom_external,
# #         "differential_pressure_psi": diff_pressure,

# #         "ip_remaining_life_years": ip_worst["ip_years"],
# #         "ip_rsf_min": ip_worst["ip_rsf_min"],
# #         "ip_mawp_psi": ip_worst["ip_mawp_psi"],

# #         "ep_remaining_life_years": ep_worst["ep_years"],
# #         "ep_safety_factor": ep_worst["ep_sf"],
# #         "ep_mawpr_psi": ep_worst["ep_mawpr_psi"],

# #         "cf_remaining_life_years": min(cf_worst["cf_top_years"], cf_worst["cf_bottom_years"]),
# #         "cf_safety_factor": cf_worst["cf_sf_governing"],
# #         "cf_governing_case": "top" if cf_worst["cf_top_sf"] <= cf_worst["cf_bottom_sf"] else "bottom",
# #         "cf_top_safety_factor": cf_worst["cf_top_sf"],
# #         "cf_bottom_safety_factor": cf_worst["cf_bottom_sf"],

# #         "positions_mm": win_positions,
# #         "series_burst_years": s_ip,
# #         "series_collapse_years": s_ep,
# #         "series_cf_top_years": s_cft,
# #         "series_cf_bottom_years": s_cfb,

# #         "min_rl_burst_years": min_burst_years,
# #         "min_rl_burst_pos_mm": min_burst_pos,
# #         "min_rl_collapse_years": min_collapse_years,
# #         "min_rl_collapse_pos_mm": min_collapse_pos,
# #         "min_rl_cf_top_years": min_cf_top_years,
# #         "min_rl_cf_top_pos_mm": min_cf_top_pos,
# #         "min_rl_cf_bottom_years": min_cf_bot_years,
# #         "min_rl_cf_bottom_pos_mm": min_cf_bot_pos,

# #         "windows": windows,
# #         "window_count": len(windows),
# #         "window_size_pts": win_pts,
# #         "window_step_pts": step_pts,
# #     }
