# services/parallel_analysis.py
from typing import Dict, List, Tuple, Any
from .global_analysis import (
    global_external_pressure_analysis_detailed,
    global_internal_pressure_analysis_detailed,
    global_circumferential_flaw_analysis_detailed
)
from .parameter_builders import (
    from_calc_inputs_external,
    from_calc_inputs_internal,
    from_calc_inputs_circ
)

def run_collapse_analysis(args: Tuple) -> Dict:
    """Run collapse analysis for a single window."""
    window_data, calc_inputs, input_s_mm = args
    
    axial_prof = window_data['axial_prof']
    loss_collapse = window_data['loss']
    
    # Create parameters
    ep_params = from_calc_inputs_external(
        calc_inputs,
        total_length_mm=len(axial_prof) * input_s_mm,
        design_collapse_psi=getattr(calc_inputs, "collapse_pressure_psi", 1996.0),
        loss_mm_override=loss_collapse,
        s_mm_override=input_s_mm
    )
    
    # Run heavy analysis
    ep_result = global_external_pressure_analysis_detailed(ep_params, axial_prof)
    
    # Return serializable dict
    return {
        'window_num': window_data['window_num'],
        'position_mm': window_data['position_mm'],
        'remaining_life': ep_result.remaining_life,
        'safety_factor': ep_result.safety_factor,
        'mawpr_psi': ep_result.mawpr_psi,
        'year_progression': [vars(yp) for yp in ep_result.year_progression],
        'point_results': [vars(pr) for pr in ep_result.point_results][:100],  # Limit size
        'tr': window_data['tr'],
        'loss': window_data['loss'],
        'estimated_corr_rate': window_data['est_corr_rate']
    }

def run_burst_analysis(args: Tuple) -> Dict:
    """Run burst analysis for a single window."""
    window_data, calc_inputs, input_s_mm = args
    
    axial_prof = window_data['axial_prof']
    loss_burst = window_data['loss']
    
    ip_params = from_calc_inputs_internal(
        calc_inputs,
        loss_mm_override=loss_burst,
        s_mm_override=input_s_mm
    )
    
    ip_prof = axial_prof if len(axial_prof) >= 3 else (axial_prof * 3)[:3]
    ip_result = global_internal_pressure_analysis_detailed(
        ip_params, ip_prof, min(ip_prof)
    )
    
    return {
        'window_num': window_data['window_num'],
        'position_mm': window_data['position_mm'],
        'remaining_life': ip_result.remaining_life,
        'rsf_min': ip_result.rsf_min,
        'mawp_psi': ip_result.mawp_psi,
        'rsfa_limit': ip_result.rsfa_limit,
        'lambda_max': ip_result.lambda_max,
        'year_summaries': [vars(ys) for ys in ip_result.year_summaries],
        'subsection_results': [vars(sr) for sr in ip_result.subsection_results][:100],
        'tr': window_data['tr'],
        'loss': window_data['loss'],
        'estimated_corr_rate': window_data['est_corr_rate']
    }

def run_cf_analysis(args: Tuple) -> Dict:
    """Run circumferential flaw analysis."""
    window_data, calc_inputs, analysis_type = args
    
    circum_prof = window_data['circum_prof']
    loss_cf = window_data['loss']
    groove_depth = window_data['groove_depth']
    theta = window_data['theta']
    
    # Get appropriate loads based on type
    if analysis_type == 'cf_bottom':
        P = float(getattr(calc_inputs, 'von_mises_bottom_pressure_psi', 0.0))
        T = float(getattr(calc_inputs, 'von_mises_bottom_tension_kips', 0.0))
        Mx = float(getattr(calc_inputs, 'von_mises_bottom_bending_ft_kips', 0.0))
        My = float(getattr(calc_inputs, 'bending_my_ft_kips', 0.0))
    else:  # cf_top
        P = float(getattr(calc_inputs, 'von_mises_top_pressure_psi', 0.0))
        T = float(getattr(calc_inputs, 'von_mises_top_tension_kips', 0.0))
        Mx = float(getattr(calc_inputs, 'von_mises_top_bending_ft_kips', 0.0))
        My = float(getattr(calc_inputs, 'bending_my_ft_kips', 0.0))
    
    cf_params = from_calc_inputs_circ(
        calc_inputs,
        loss_mm=loss_cf,
        groove_depth_mm=groove_depth,
        pressure_psi=P,
        tension_kips=T,
        bending_mx_ft_kips=Mx,
        bending_my_ft_kips=My,
        theta_deg_override=theta
    )
    
    cf_result = global_circumferential_flaw_analysis_detailed(cf_params, circum_prof)
    
    return {
        'window_num': window_data['window_num'],
        'position_mm': window_data['position_mm'],
        'remaining_life': cf_result.remaining_life,
        'safety_factor': cf_result.safety_factor,
        'max_stress_mpa': cf_result.max_stress_mpa,
        'sigma_circ_mpa': cf_result.sigma_circ_mpa,
        'year_results': [vars(yr) for yr in cf_result.year_results],
        'tr': window_data['tr'],
        'loss': window_data['loss'],
        'theta': theta,
        'groove_depth': groove_depth,
        'estimated_corr_rate': window_data['est_corr_rate']
    }