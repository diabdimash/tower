"""Parameter builders from calc_inputs."""

from .constants import PSI_TO_PA, MM_PER_IN
from .data_structures import InternalPressureParams, ExternalPressureParams, CircFlawParams
from .debug_utils import debug_print

def from_calc_inputs_internal(calc_inputs, *, loss_mm_override=None, s_mm_override=None) -> InternalPressureParams:
    """
    Build InternalPressureParams from calc_inputs with window-specific overrides.
    
    Args:
        calc_inputs: Base configuration
        loss_mm_override: Window-specific loss value (overrides calc_inputs.loss_mm)
        s_mm_override: Window-specific spacing (overrides calc_inputs.s_mm)
    """
    params = InternalPressureParams(
        dnom_int_mm=float(calc_inputs.internal_diameter_in) * MM_PER_IN,
        t_nom_mm=float(calc_inputs.nominal_wall_in) * MM_PER_IN,
        lost_mm=loss_mm_override if loss_mm_override is not None else float(getattr(calc_inputs, "loss_mm", 0.0)),
        rsfa=float(getattr(calc_inputs, "rsfa", 0.9)),
        s_long_grid_mm=s_mm_override if s_mm_override is not None else float(getattr(calc_inputs, "s_mm", 9.5)),
        t_min_req_mm=float(getattr(calc_inputs, "min_required_wt_mm", 19.5834)),
        # sy_pa=float(getattr(calc_inputs, "allowable_stress_psi", 64000.0)) * PSI_TO_PA,
        sy_pa=float(getattr(calc_inputs, "yield_capacity_psi", 80000.0)) * PSI_TO_PA,  # Use yield, not allowable!
        inter_design_pressure_pa=float(getattr(calc_inputs, "von_mises_bottom_pressure_psi", 500.0)) * PSI_TO_PA,
        corrosion_rate_mm_per_yr=float(getattr(calc_inputs, "corrosion_rate_gml_mm_per_yr", 0.201)),
        corrosion_rate_ml_mm_per_yr=float(getattr(calc_inputs, "corrosion_rate_lml_mm_per_yr", 0.201)),
        years_max=1000
    )
    # debug_print("PARAMS", f"Built InternalPressureParams with loss={params.lost_mm:.3f}mm")
    return params

def from_calc_inputs_external(calc_inputs, total_length_mm, design_collapse_psi=None, *, 
                             loss_mm_override=None, s_mm_override=None) -> ExternalPressureParams:
    """
    Build ExternalPressureParams from calc_inputs with window-specific overrides.
    
    Args:
        calc_inputs: Base configuration
        total_length_mm: Total length for this window/analysis
        design_collapse_psi: Design collapse pressure
        loss_mm_override: Window-specific loss value
        s_mm_override: Window-specific spacing
    """
    if design_collapse_psi is None:
        design_collapse_psi = float(getattr(calc_inputs, "collapse_pressure_psi", 0.0))
    
    # Use override values if provided, otherwise use calc_inputs values
    loss_mm = loss_mm_override if loss_mm_override is not None else float(getattr(calc_inputs, "loss_mm", 0.0))
    s_mm = s_mm_override if s_mm_override is not None else float(getattr(calc_inputs, "s_mm", 9.5))
    
    params = ExternalPressureParams(
        dnom_ext_in=float(calc_inputs.external_diameter_in),
        t_nom_in=float(calc_inputs.nominal_wall_in),
        lost_in=loss_mm / MM_PER_IN,  # Convert window-specific loss to inches
        s_long_grid_in=s_mm / MM_PER_IN,
        total_length_in=max(1e-6, float(total_length_mm) / MM_PER_IN),
        sy_psi=float(getattr(calc_inputs, "yield_capacity_psi", 80000.0)),
        design_collapse_psi=float(design_collapse_psi),
        axial_tension_kips=float(getattr(calc_inputs, "axial_tension_kips", 0.0)),
        corrosion_rate_in_per_yr=float(getattr(calc_inputs, "corrosion_rate_gml_mm_per_yr", 0.0)) / MM_PER_IN,
        corrosion_rate_ml_in_per_yr=float(getattr(calc_inputs, "corrosion_rate_lml_mm_per_yr", 0.0)) / MM_PER_IN,
        years_max=21
    )
    # debug_print("PARAMS", f"Built ExternalPressureParams with loss={loss_mm:.3f}mm")
    return params

def from_calc_inputs_circ(calc_inputs, *, loss_mm: float, groove_depth_mm: float,
                         pressure_psi: float, tension_kips: float,
                         bending_mx_ft_kips: float, bending_my_ft_kips: float,
                         theta_deg_override=None, s_mm_override=None,
                         c_mm_override=None) -> CircFlawParams:
    """
    Build CircFlawParams from calc_inputs with window-specific values.
    
    Args:
        calc_inputs: Base configuration
        loss_mm: Window-specific loss (REQUIRED - calculated per window)
        groove_depth_mm: Window-specific groove depth (REQUIRED - calculated per window)
        pressure_psi: Pressure for this analysis (von Mises top/bottom)
        tension_kips: Tension for this analysis
        bending_mx_ft_kips: Mx bending moment
        bending_my_ft_kips: My bending moment
        theta_deg_override: Window-specific theta (calculated per window)
        s_mm_override: Axial spacing override
        c_mm_override: Circumferential spacing override
    """
    # theta_val = float(theta_deg_override) if theta_deg_override is not None \
    #             else float(getattr(calc_inputs, "groove_angle_deg", 180.0))
    
    # For CF analysis, s and c might be used differently
    # VBA uses these for calculating groove length and other geometry
    
    params = CircFlawParams(
        dnom_ext_mm=float(calc_inputs.external_diameter_in) * MM_PER_IN,
        t_nom_mm=float(calc_inputs.nominal_wall_in) * MM_PER_IN,
        lost_mm=float(loss_mm),  # Window-specific, required
        allowable_stress_pa=float(getattr(calc_inputs, "allowable_stress_psi", 64000.0)) * PSI_TO_PA,
        rsfa=float(getattr(calc_inputs, "rsfa", 0.9)),
        ec=float(getattr(calc_inputs, "weld_efficiency_ec", 1.0)),
        design_pressure_pa=float(pressure_psi) * PSI_TO_PA,  # Von Mises pressure
        axial_tension_kips=float(tension_kips),
        bending_mx_ft_kips=float(bending_mx_ft_kips),
        bending_my_ft_kips=float(bending_my_ft_kips),
        theta_deg=theta_deg_override,  # Window-specific
        groove_depth_mm=float(groove_depth_mm),  # Window-specific, required
        corrosion_rate_mm_per_yr=float(getattr(calc_inputs, "corrosion_rate_gml_mm_per_yr", 0.201)),
        corrosion_rate_ml_mm_per_yr=float(getattr(calc_inputs, "corrosion_rate_lml_mm_per_yr", 0.201)),
        years_max=60,
    )
    # debug_print("PARAMS", f"Built CircFlawParams: loss={loss_mm:.3f}, groove={groove_depth_mm:.3f}, theta={theta_deg_override:.1f}")
    return params