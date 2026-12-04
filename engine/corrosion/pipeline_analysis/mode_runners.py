"""Local and Global mode orchestrators."""
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from typing import List, Optional, Dict, Union
import numpy as np
from multiprocessing import Pool, cpu_count
from functools import partial
from .constants import PSI_PER_FT_WATER, PSI_PER_FT_MUD_PER_PPG, PSI_TO_PA, MM_PER_IN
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



CHECK_LABELS = {'collapse': 'Collapse', 'burst': 'Burst', 'cf_bottom': 'CF bottom', 'cf_top': 'CF top'}


def _window_reporter(progress, run_analyses, n_windows: int):
    """
    report(check, k) as window k of a check starts: progress(fraction, label),
    the checks that run sharing 0..0.9 equally (0.9 on is compiling results).
    Reporting never changes a result.
    """
    running = [c for c in CHECK_LABELS if run_analyses.get(c, True)]

    def report(check: str, k: int) -> None:
        if progress is None or n_windows <= 0:
            return
        share = 0.9 / len(running)
        progress(share * (running.index(check) + (k - 1) / n_windows),
                 f'{CHECK_LABELS[check]}: window {k} of {n_windows}')
    return report


def run_global(calc_inputs, input_grid_mm: Matrix, input_s_mm: float, input_c_mm: float, progress=None,run_analyses=None,
               only_window: Optional[int] = None):
    """
    GLOBAL MODE - Exact VBA LML_All_Global_option2 replication.
    Runs 4 separate passes: Collapse, Burst, Von Mises Bottom, Von Mises Top.

    only_window: compute just that window (1-based) in each pass, for
    recomputing one window's detail. Windows don't depend on each other, so
    it comes out exactly as in a full run.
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
    
    # Burst takes its pressure from the von Mises bottom case, as VBA GlobalInternalPressure reads
    # Input Data I10 (its read of C9, the internal design pressure, is commented out); see
    # from_calc_inputs_internal. internal_design_pressure_psi feeds no check.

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
    report_window = _window_reporter(
        progress if only_window is None else None, run_analyses,
        len(range(0, num_axial_cols - window_width + 1, step_size)))

    # ======================
    # PASS 1: COLLAPSE (VBA LMLCollapseGlobal)
    # ======================
    if run_analyses.get('collapse', True):
        
        window_count = 0
        for window_start in range(0, num_axial_cols - window_width + 1, step_size):
            window_count += 1
            report_window('collapse', window_count)
            if only_window is not None and window_count != only_window:
                continue
            window = extract_window_vba(vba_grid, window_start, window_width)
            axial_prof, circum_prof, avg_lml_wt = compute_vba_profiles(window, t_nom_mm)
            
            # VBA: tr = averageMinRows (which is circum_prof average in our naming)
            tr_collapse = sum(axial_prof) / len(axial_prof) 
            loss_collapse = t_nom_mm - tr_collapse
            
            min_axial = min(axial_prof) if axial_prof else tr_collapse
            est_corr_rate = (tr_collapse - min_axial) / years_service if years_service > 0 else 0.0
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
                "weakest_point_mm": ep_result.weakest_point_mm,
                "weakest_allowable_psi": ep_result.weakest_allowable_psi,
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
        
        window_count = 0
        for window_start in range(0, num_axial_cols - window_width + 1, step_size):
            window_count += 1
            report_window('burst', window_count)
            if only_window is not None and window_count != only_window:
                continue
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
                "rsf_min_from_mm": ip_result.rsf_min_from_mm,
                "rsf_min_to_mm": ip_result.rsf_min_to_mm,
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

       
        window_count = 0
        for window_start in range(0, num_axial_cols - window_width + 1, step_size):
            
            window_count += 1
            report_window('cf_bottom', window_count)
            if only_window is not None and window_count != only_window:
                continue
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

        window_count = 0
        for window_start in range(0, num_axial_cols - window_width + 1, step_size):
            window_count += 1
            report_window('cf_top', window_count)
            if only_window is not None and window_count != only_window:
                continue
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


def run_lml(calc_inputs, input_grid_mm: Matrix, input_s_mm: float, input_c_mm: float, progress=None):
    """DEPRECATED - Local mode not currently used."""
    raise NotImplementedError("run_lml is deprecated")
