"""Data structures and parameter classes."""

from dataclasses import dataclass, field
from typing import List, Dict, Optional
from .debug_utils import debug_print

@dataclass
class InternalPressureParams:
    dnom_int_mm: float
    t_nom_mm: float
    lost_mm: float
    rsfa: float
    s_long_grid_mm: float
    t_min_req_mm: float
    sy_pa: float
    inter_design_pressure_pa: float
    corrosion_rate_mm_per_yr: float
    corrosion_rate_ml_mm_per_yr: float
    years_max: int = 30
    
    def __post_init__(self):
        debug_print("PARAMS", "InternalPressureParams created", 
                   f"t_nom={self.t_nom_mm:.2f}mm, lost={self.lost_mm:.2f}mm")

@dataclass
class ExternalPressureParams:
    dnom_ext_in: float
    t_nom_in: float
    lost_in: float
    s_long_grid_in: float
    total_length_in: float
    sy_psi: float
    design_collapse_psi: float
    axial_tension_kips: float
    corrosion_rate_in_per_yr: float
    corrosion_rate_ml_in_per_yr: float
    years_max: int = 21
    
    def __post_init__(self):
        debug_print("PARAMS", "ExternalPressureParams created",
                   f"D={self.dnom_ext_in:.2f}in, t={self.t_nom_in:.3f}in")

@dataclass
class CircFlawParams:
    dnom_ext_mm: float
    t_nom_mm: float
    lost_mm: float
    allowable_stress_pa: float
    rsfa: float
    ec: float
    design_pressure_pa: float
    axial_tension_kips: float
    bending_mx_ft_kips: float
    bending_my_ft_kips: float
    theta_deg: float
    groove_depth_mm: float
    corrosion_rate_mm_per_yr: float
    corrosion_rate_ml_mm_per_yr: float
    years_max: int = 60
    
    def __post_init__(self):
        debug_print("PARAMS", "CircFlawParams created",
                   f"theta={self.theta_deg:.1f} deg, groove={self.groove_depth_mm:.2f}mm")
        

@dataclass
class IPSubsectionResult:
    """Internal Pressure subsection calculation result."""
    i: int  # subsection number
    ssi: float  # start position
    sei: float  # end position
    si_2: float  # 2*Si subsection length
    lamda_i: float
    ref_point_start: int  # Reference_point_num - i
    ref_point_end: int  # Reference_point_num + i
    area_j: float
    area_0: float
    area_i: float
    di: float  # inner diameter
    mti: float
    rsfi: float
    ti: float  # thickness
    mawpi: float
    reference_point_num: int
    year: int
    fca: float
    fca_ml: float
    rt: float
    flag: str
    lim_flaw_check: float
    tc: float
    rsfr: float

@dataclass
class IPYearSummary:
    """Internal Pressure year summary."""
    year: int
    rsf_min: float
    lambda_max: float
    rsf_rsfa_ratio: float  # RSFmin/RSFa
    rsf_rsfa_limit_ratio: float  # RSFmin/RSFa_limit
    rsfa_limit: float
    mawp: float

@dataclass
class InternalPressureWindowResult:
    """Complete window result for Internal Pressure analysis."""
    window_num: int
    position_mm: float
    remaining_life: float
    rsf_min: float
    mawp_psi: float
    rsfa_limit: float
    lambda_max: float
    tr: float  # reference thickness
    loss: float
    estimated_corr_rate: float
    # Where the lowest RSF of the last year sits, from the window's start (the subsection's SSi and SEi)
    rsf_min_from_mm: float = 0.0
    rsf_min_to_mm: float = 0.0
    # Detailed data
    year_summaries: List[IPYearSummary] = field(default_factory=list)
    subsection_results: List[IPSubsectionResult] = field(default_factory=list)
    axial_profile: List[float] = field(default_factory=list)
    circum_profile: List[float] = field(default_factory=list)

@dataclass
class EPPointResult:
    """External Pressure point-by-point result."""
    k: int  # point number
    ti_selected_mm: float  # thickness in mm
    si_position_mm: float  # position
    allowable_collapse_psi: float
    year: int

@dataclass
class EPYearProgression:
    """External Pressure year progression."""
    year: int
    mawpr: float
    safety_factor: float

@dataclass
class ExternalPressureWindowResult:
    """Complete window result for External Pressure analysis."""
    window_num: int
    position_mm: float
    remaining_life: float
    safety_factor: float
    mawpr_psi: float
    tr: float
    loss: float
    estimated_corr_rate: float
    # The point with the lowest allowable collapse pressure in the last year (its si, as the points table gives it)
    weakest_point_mm: float = 0.0
    weakest_allowable_psi: float = 0.0
    # Detailed data
    year_progression: List[EPYearProgression] = field(default_factory=list)
    point_results: List[EPPointResult] = field(default_factory=list)
    axial_profile: List[float] = field(default_factory=list)
    circum_profile: List[float] = field(default_factory=list)

@dataclass
class CFYearResult:
    """Circumferential Flaw year-by-year result."""
    year: int
    fca_ml: float
    tc: float
    din_corr: float
    df: float
    c_groove_length: float
    rt: float
    ai: float
    aio: float
    lamda_i: float
    maximum_stress: float
    safety_factor: float
    d: float  # groove depth with corrosion

@dataclass
class CFSensitivityIteration:
    """Single sensitivity iteration result."""
    iteration: int
    loss_mm: float
    year: int
    fca_ml: float
    tc: float
    din_corr: float
    df: float
    c_groove_length: float
    rt: float
    ai: float
    aio: float
    lamda_i: float
    maximum_stress: float
    safety_factor: float
    d: float
    remaining_life: float

@dataclass
class CFSensitivityResult:
    """Complete sensitivity analysis result for a window."""
    window_num: int
    position_mm: float
    iterations: List[CFSensitivityIteration]
    critical_loss_mm: float  # Loss that gives max stress
    critical_remaining_life: float
    max_stress_found: float
    loss_values: List[float]  # For plotting
    remaining_life_values: List[float]  # For plotting
    
@dataclass
class CircFlawWindowResult:
    """Complete window result for Circumferential Flaw analysis."""
    window_num: int
    position_mm: float
    remaining_life: float
    safety_factor: float
    max_stress_mpa: float
    sigma_circ_mpa: float
    tr: float
    loss: float
    theta: float
    groove_depth: float
    estimated_corr_rate: float
    # Detailed data
    year_results: List[CFYearResult] = field(default_factory=list)
    axial_profile: List[float] = field(default_factory=list)
    circum_profile: List[float] = field(default_factory=list)
    sensitivity_result: Optional[CFSensitivityResult] = None
