"""Global mode analysis functions (VBA GlobalExternalPressure, GlobalInternalPressure, etc.)."""

import logging
from typing import Dict, List, Optional
from math import sin, cos, sqrt, pi
from .constants import PSI_TO_PA, PA_TO_PSI, MM_PER_IN
from .data_structures import InternalPressureParams, ExternalPressureParams, CircFlawParams, InternalPressureWindowResult, IPSubsectionResult, IPYearSummary, ExternalPressureWindowResult,CircFlawWindowResult
from .debug_utils import debug_print

logger = logging.getLogger(__name__)


def _poly_mti(lam: float) -> float:
    """VBA Mti polynomial calculation."""
    l = lam
    l2 = l * l
    result = (
        1.001 - 0.014195*l + 0.2909*l2 - 0.09642*l2*l + 0.02089*l2*l2
        - 0.003054*l2*l2*l + 2.957e-4*l2*l2*l2 - 1.8462e-5*l2*l2*l2*l
        + 7.1553e-7*l2*l2*l2*l2 - 1.5631e-8*l2*l2*l2*l2*l
        + 1.4656e-10*l2*l2*l2*l2*l2
    )
    return result

# global_analysis.py - Update to return detailed subsection data


def global_internal_pressure_analysis_detailed(params: InternalPressureParams,
                                              thickness_profile_mm: List[float],
                                              tmm_override_mm: Optional[float] = None,
                                              estimated_corr_rate: float = 0.0) -> InternalPressureWindowResult:
    """
    Enhanced version that returns complete window results with subsection details.
    Fully compatible with VBA GlobalInternalPressure() implementation.
    """
    from .data_structures import IPSubsectionResult, IPYearSummary
    from math import sqrt
    
    N = len(thickness_profile_mm)
    if N < 3:
        return InternalPressureWindowResult(
            window_num=0, position_mm=0, remaining_life=0,
            rsf_min=0, mawp_psi=0, rsfa_limit=0, lambda_max=0,
            tr=0, loss=0, estimated_corr_rate=0
        )
    
    p = params
    tmm = tmm_override_mm if tmm_override_mm is not None else min(thickness_profile_mm)
    
    # Calculate average LML WT for fallback
    valid_vals = [t for t in thickness_profile_mm if t > 0]
    avg_lml_wt = sum(valid_vals) / len(valid_vals) if valid_vals else p.t_nom_mm
    
    trd = p.t_nom_mm - p.lost_mm
    
    year_summaries = []
    subsection_results = []
    critical_year_subsections = []
    
    # Convert to PSI for VBA compatibility
    design_psi_input = p.inter_design_pressure_pa * PA_TO_PSI
    
    # Initialize tracking variables
    final_year = 0
    final_rsfmin = 2.0
    final_mawp_psi = 0.0
    final_rsfa_limit = 0.0
    final_lambda_max = 0.0
    final_rsf_span = (0.0, 0.0)
    
    # Initialize rsfa_limit ONCE - this persists across years
    rsfa_limit = 0.0
    
    for year in range(0, 31):  # VBA: For year_i = 0 To 30
        fca = p.corrosion_rate_mm_per_yr * year
        fca_ml = p.corrosion_rate_ml_mm_per_yr * year
        tc = trd - fca
        
        if tc <= 0:
            break
        
        di = p.dnom_int_mm + 2.0 * (p.lost_mm + fca)
        
        # Calculate MAWP for this year
        mawp_psi = 0.8 * p.sy_pa * 2.0 * tc / (di * PSI_TO_PA)
        
        rt = (tmm - fca_ml) / tc if tc > 0 else 0
        lim_flaw_check = (tmm - fca_ml) / p.t_min_req_mm if p.t_min_req_mm > 0 else 0
        flag = "OK" if lim_flaw_check >= 1 else "Not OK"
        
        rsfmin = 2.0
        rsf_span = (0.0, 0.0)   # where along the window this year's lowest RSF sits (ssi, sei)
        lamda_max = 0.0
        wall_red = p.corrosion_rate_mm_per_yr * year
        
        current_year_subsections = []
        
        # VBA: For k = 2 To Num_Points - 1
        for k in range(2, N):  # Python: 2 to N-1
            num_subsec = min(k - 1, N - k)
            
            # VBA: For I = 1 To Num_subsection
            for I in range(1, num_subsec + 1):
                si = I * p.s_long_grid_mm
                
                # Get thickness at point I-1 (VBA uses 1-based indexing)
                ti = thickness_profile_mm[I - 1] - wall_red if (I - 1) < len(thickness_profile_mm) else avg_lml_wt - wall_red
                
                # Calculate positions correctly
                position_k = k * p.s_long_grid_mm
                ssi = position_k - si - p.s_long_grid_mm
                sei = position_k + si - p.s_long_grid_mm
                
                lam = 1.285 * 2.0 * si / sqrt(max(di * tc, 1e-12))
                
                if lam > lamda_max:
                    lamda_max = lam
                
                # Area calculations
                area_j = 0.0
                area_0 = 0.0
                
                # VBA: For j = Reference_point_num - I To Reference_point_num + I - 1
                for j in range(k - I, k + I):  # This gives k-I to k+I-1
                    if 0 <= j < N - 1 and (j + 1) < N:
                        # Get thicknesses at j and j+1
                        t1 = thickness_profile_mm[j] if j < len(thickness_profile_mm) else 0
                        t2 = thickness_profile_mm[j + 1] if (j + 1) < len(thickness_profile_mm) else 0
                        
                        # Apply wall reduction
                        t1 = t1 - wall_red
                        t2 = t2 - wall_red
                        
                        # Handle zero/negative values (use average as fallback)
                        if t1 <= 0:
                            t1 = avg_lml_wt - wall_red
                        if t2 <= 0:
                            t2 = avg_lml_wt - wall_red
                        
                        # Ensure minimum positive value
                        t1 = max(0.001, t1)
                        t2 = max(0.001, t2)
                        
                        area_j += (t1 + t2) * p.s_long_grid_mm * 0.5
                        area_0 += p.s_long_grid_mm * p.t_nom_mm
                
                area_i = area_0 - area_j
                
                # Calculate Mti using polynomial
                mti = _poly_mti(lam)
                
                # Calculate RSFi
                denom = 1.0 - (area_i / max(mti * area_0, 1e-16))
                rsfi = 0.0 if denom <= 0 else (1.0 - area_i / max(area_0, 1e-16)) / denom
                
                if rsfi < rsfmin:
                    rsfmin = rsfi
                    rsf_span = (ssi, sei)
                
                # Calculate MAWPi (should be same as mawp_psi for this year)
                mawpi = 0.8 * p.sy_pa * 2.0 * tc / (di * PSI_TO_PA)
                
                # Calculate RSFr
                rsfr = (design_psi_input * p.rsfa / mawpi) if mawpi > 0 else p.rsfa
                
                # Update RSFa_limit ONLY when condition is met - and it persists!
                # VBA: If Inter_Design_Pressure / 6894.76 < MAWPi Then RSFa_limit = RSFr
                if design_psi_input < mawpi:
                    rsfa_limit = rsfr
                
                # Store subsection result for current year
                current_year_subsections.append(IPSubsectionResult(
                    i=I,
                    ssi=ssi,
                    sei=sei,
                    si_2=2 * si,
                    lamda_i=lam,
                    ref_point_start=k - I,
                    ref_point_end=k + I,
                    area_j=area_j,
                    area_0=area_0,
                    area_i=area_i,
                    di=di,
                    mti=mti,
                    rsfi=rsfi,
                    ti=ti,
                    mawpi=mawpi,
                    reference_point_num=k,
                    year=year,
                    fca=fca,
                    fca_ml=fca_ml,
                    rt=rt,
                    flag=flag,
                    lim_flaw_check=lim_flaw_check,
                    tc=tc,
                    rsfr=rsfr
                ))
        
        # Store year summary
        year_summaries.append(IPYearSummary(
            year=year,
            rsf_min=rsfmin,
            lambda_max=lamda_max,
            rsf_rsfa_ratio=rsfmin / p.rsfa if p.rsfa > 0 else 0,
            rsf_rsfa_limit_ratio=rsfmin / rsfa_limit if rsfa_limit > 0 else 0,
            rsfa_limit=rsfa_limit,
            mawp=mawp_psi
        ))
        
        # Update final values
        final_year = year
        final_rsfmin = rsfmin
        final_mawp_psi = mawp_psi
        final_rsfa_limit = rsfa_limit
        final_lambda_max = lamda_max
        final_rsf_span = rsf_span
        
        # Check exit condition (VBA: If RSFmin <= RSFa_limit Then Exit For)
        if rsfmin <= rsfa_limit:
            subsection_results = current_year_subsections[:100]
            break
        
        # Keep subsections from last valid year
        critical_year_subsections = current_year_subsections[:100]
    
    # If we finished without failure, use the last year's subsections
    if not subsection_results and critical_year_subsections:
        subsection_results = critical_year_subsections
    
    # Calculate remaining life exactly as VBA does
    if final_rsfmin <= final_rsfa_limit:
        remaining_life = max(0, final_year - 1)
    else:
        remaining_life = final_year  # If no failure, use last year tested
    
    return InternalPressureWindowResult(
        window_num=0,
        position_mm=0,
        remaining_life=remaining_life,
        rsf_min=final_rsfmin,
        mawp_psi=final_mawp_psi,
        rsfa_limit=final_rsfa_limit,
        lambda_max=final_lambda_max,
        tr=0,
        loss=p.lost_mm,
        estimated_corr_rate=estimated_corr_rate,  # Pass through the provided value
        rsf_min_from_mm=final_rsf_span[0],
        rsf_min_to_mm=final_rsf_span[1],
        year_summaries=year_summaries,
        subsection_results=subsection_results,
        axial_profile=thickness_profile_mm,
        circum_profile=[]
    )

def global_external_pressure_analysis_detailed(params: ExternalPressureParams,
                                              thickness_profile_mm: List[float]) -> ExternalPressureWindowResult:
    """
    Enhanced version that returns complete window results with point-by-point details.
    Matches VBA GlobalExternalPressure output structure.
    """
    from .data_structures import EPPointResult, EPYearProgression, ExternalPressureWindowResult
    
    N = len(thickness_profile_mm)
    if N < 2:
        return ExternalPressureWindowResult(
            window_num=0, position_mm=0, remaining_life=0,
            safety_factor=0, mawpr_psi=0, tr=0, loss=0, estimated_corr_rate=0
        )
    
    p = params
    # Convert profile to inches
    T_in = [max(0.0, (t or 0.0) / MM_PER_IN) for t in thickness_profile_mm]
    
    year_progression = []
    point_results = []
    safety_factor = 2.0
    year_i = 0
    final_mawpr = 0.0
    
    def _calculate_allowable_pressure(D_over_t: float, Yap: float) -> float:
        """VBA collapse pressure calculation."""
        if D_over_t <= 0.0:
            return 1e-9
        
        a = 2.8762 + 0.1067e-5 * Yap + 0.21301e-10 * (Yap ** 2) - 0.53132e-16 * (Yap ** 3)
        b = 0.026233 + 0.50609e-6 * Yap
        C = -465.93 + 0.030867 * Yap - 0.10483e-7 * (Yap ** 2) + 0.36989e-13 * (Yap ** 3)
        
        ba = b / max(a, 1e-12)
        
        numerator = 46.95e6 * (3.0 * ba / (2.0 + ba)) ** 3
        denominator = max(1e-12, Yap * (3.0 * ba / (2.0 + ba) - ba) * 
                         (1.0 - 3.0 * ba / (2.0 + ba)) ** 2)
        f = numerator / denominator
        G = f * b / max(a, 1e-12)
        
        try:
            discriminant = (a - 2.0) ** 2 + 8.0 * (b + C / max(Yap, 1e-6))
            yscp = (sqrt(max(0, discriminant)) + (a - 2.0)) / (2.0 * b + 2.0 * C / max(Yap, 1e-6))
        except (ArithmeticError, ValueError):   # a zero denominator: VBA's fallback
            logger.debug('yscp fell back to a (a=%r, b=%r, C=%r, Yap=%r)', a, b, C, Yap)
            yscp = a
        
        try:
            pcp = Yap * (a - f) / (C + Yap * (b - G))
        except (ArithmeticError, ValueError):   # a zero denominator: VBA's fallback
            logger.debug('pcp fell back to 2 yscp (a=%r, b=%r, C=%r, Yap=%r)', a, b, C, Yap)
            pcp = yscp * 2
        
        tcp = (2.0 + ba) / (3.0 * ba)
        
        yscp = max(yscp, 1.0)
        pcp = max(pcp, yscp)
        tcp = max(tcp, pcp)
        
        if D_over_t <= yscp:
            return 2.0 * Yap * (D_over_t - 1.0) / (D_over_t ** 2)
        elif yscp < D_over_t <= pcp:
            return Yap * (a / D_over_t - b) - C
        elif pcp < D_over_t <= tcp:
            return Yap * (f / D_over_t - G)
        else:
            return 46.95e6 / (D_over_t * (D_over_t - 1.0) ** 2)
    
    # Main year loop
    while safety_factor > 1.0:
        wall_red = p.corrosion_rate_in_per_yr * year_i
        fca = p.corrosion_rate_in_per_yr * year_i
        fca_ml = p.corrosion_rate_ml_in_per_yr * year_i
        
        ratio_sum = 0.0
        
        # Store point-by-point calculations for this year
        year_point_results = []
        
        for k in range(0, N - 1):  # Python 0-based = VBA 1 to N-1
            ti = max(0.0, T_in[k] - wall_red)
            ti_next = max(0.0, T_in[k + 1] - wall_red)
            ti_selected = min(ti, ti_next)
            
            # Calculate position
            si = k * p.s_long_grid_in  # in inches
            si_mm = si * MM_PER_IN + p.s_long_grid_in * MM_PER_IN  # Convert to mm and add offset
            
            if ti_selected <= 0.0:
                allowable = 1e-9
            else:
                D_over_t = p.dnom_ext_in / max(ti_selected, 1e-12)
                Di = p.dnom_ext_in - 2.0 * ti_selected
                
                xs_area = pi / 4.0 * (p.dnom_ext_in ** 2 - Di ** 2)
                axial_stress = (p.axial_tension_kips * 1000.0) / max(xs_area, 1e-12)
                
                Sy = max(p.sy_psi, 1e-6)
                r = axial_stress / Sy
                term = max(0.0, 1.0 - 0.75 * (r ** 2))
                Yap = (sqrt(term) - 0.5 * r) * Sy
                Yap = max(Yap, 1e-6)
                
                allowable = _calculate_allowable_pressure(D_over_t, Yap)
            
            ratio_sum += p.s_long_grid_in / allowable
            
            # Store point result (matches VBA columns E-I)
            point_result = EPPointResult(
                k=k + 1,  # VBA uses 1-based indexing
                ti_selected_mm=ti_selected * MM_PER_IN,  # Convert to mm
                si_position_mm=si_mm,
                allowable_collapse_psi=allowable,
                year=year_i
            )
            year_point_results.append(point_result)
        
        # Calculate MAWPr and safety factor for this year
        mawpr_psi = p.total_length_in / max(ratio_sum, 1e-12)
        safety_factor = mawpr_psi / max(p.design_collapse_psi, 1e-12)
        
        # Store year progression (matches VBA columns P-R)
        year_prog = EPYearProgression(
            year=year_i,
            mawpr=mawpr_psi,
            safety_factor=safety_factor
        )
        year_progression.append(year_prog)
        
        # Store point results only for critical years or all if small dataset
        if year_i == 0 or safety_factor <= 1.0 or len(year_progression) <= 5:
            point_results.extend(year_point_results)
        
        final_mawpr = mawpr_psi
        weakest = min(year_point_results, key=lambda pr: pr.allowable_collapse_psi, default=None)
        
        if year_i > 21:
            break
        
        year_i = year_i + 1
    
    remaining_life = year_i - 2
    
    return ExternalPressureWindowResult(
        window_num=0,  # Will be set in mode_runners
        position_mm=0,  # Will be set in mode_runners
        remaining_life=float(max(0, remaining_life)),
        safety_factor=float(safety_factor),
        mawpr_psi=float(final_mawpr),
        weakest_point_mm=float(weakest.si_position_mm) if weakest else 0.0,
        weakest_allowable_psi=float(weakest.allowable_collapse_psi) if weakest else 0.0,
        tr=0,  # Will be set in mode_runners
        loss=p.lost_in * MM_PER_IN,  # Convert back to mm
        estimated_corr_rate=0,  # Will be calculated in mode_runners
        year_progression=year_progression,
        point_results=point_results,
        axial_profile=thickness_profile_mm,
        circum_profile=[]  # Will be set in mode_runners
    )


def global_circumferential_flaw_analysis_detailed(params: CircFlawParams,
                                                 thickness_profile_mm: List[float]) -> CircFlawWindowResult:
    """
    Enhanced version that returns complete window results with year-by-year details.
    Matches VBA GlobalCircunferentialFlaw output structure (columns K-W).
    """
    from .data_structures import CFYearResult, CircFlawWindowResult
    
    # VBA exact constants
    PI = 3.1416
    EPS = 1e-12
    
    if not thickness_profile_mm:
        return CircFlawWindowResult(
            window_num=0, position_mm=0, remaining_life=0,
            safety_factor=0, max_stress_mpa=0, sigma_circ_mpa=0,
            tr=0, loss=0, theta=0, groove_depth=0, estimated_corr_rate=0
        )
    
    p = params
    
    # VBA input values
    Dnom_ext = p.dnom_ext_mm
    t_nom = p.t_nom_mm
    Dint = Dnom_ext - 2.0 * t_nom
    Lost = p.lost_mm
    tr = t_nom - Lost
    
    if tr <= 0:
        return CircFlawWindowResult(
            window_num=0, position_mm=0, remaining_life=0,
            safety_factor=0, max_stress_mpa=0, sigma_circ_mpa=0,
            tr=tr, loss=Lost, theta=p.theta_deg, groove_depth=p.groove_depth_mm,
            estimated_corr_rate=0
        )
    
    # VBA load conversions
    f = p.axial_tension_kips * 4.4482216 * 1000.0  # N
    M_x = p.bending_mx_ft_kips * 1.35582 * 1000.0 * 1000.0  # N-mm
    M_y = p.bending_my_ft_kips * 1.35582 * 1000.0 * 1000.0  # N-mm
    
    Allowable_stress = p.allowable_stress_pa
    RSFa = max(EPS, p.rsfa)
    RSFi = RSFa
    Ec = p.ec
    
    DesignPressure = p.design_pressure_pa
    Psl = max(DesignPressure, DesignPressure)
    
    tetha = p.theta_deg
    Groove_depth = p.groove_depth_mm
    
    Corro_rate = p.corrosion_rate_mm_per_yr
    Corro_rate_ml = p.corrosion_rate_ml_mm_per_yr
    
    tmm = min(thickness_profile_mm)
    
    # Store year-by-year results
    year_results = []
    
    # VBA loop initialization
    SafetyFactor = 2.0
    year_i = 0
    
    years_cap = int(getattr(p, "years_max", 60))
    if years_cap <= 0:
        years_cap = 60
    
    last_sigma_max = 0.0
    last_SF = SafetyFactor
    last_sigma_circ = 0.0
    
    # VBA: Do While SafetyFactor > 1
    while SafetyFactor > 1.0:
        
        if year_i > years_cap:
            break
        
        # VBA calculations in exact order (matching columns L-W)
        FCAml = Corro_rate_ml * year_i  # Column L
        tc = tr - Corro_rate * year_i  # Column M
        

        if tc <= 0:
            print(f"CF Analysis: Wall completely corroded (tc={tc:.3f}mm) at year {year_i}")
            break
        
        Din_corr = Dint + 2.0 * (Lost + Corro_rate * year_i)  # Column N
        Df = Dnom_ext - 2.0 * (tmm - FCAml)  # Column O
        c_GrooveLength = PI / 180.0 * tetha * Df / 2.0  # Column P
        Rt = (tmm - FCAml) / tc  # Column Q
        
        Ai = (tetha / 2.0) * PI / 180.0 * ((Df ** 2) - (Din_corr ** 2)) / 4.0  # Column R
        Aio = PI / 4.0 * ((Dnom_ext ** 2) - (Din_corr ** 2))  # Column S
        
        lamda_i = 1.285 * c_GrooveLength / sqrt(Din_corr * tc)  # Column T
        
        if lamda_i > 20.0:
            lamda_i = 20.0
        
        # VBA Mti polynomial
        l = lamda_i
        l2 = l * l
        Mti = (1.001 - 0.014195 * l + 0.2909 * l2 - 0.09642 * l2 * l + 0.02089 * l2 * l2 
               - 0.003054 * l2 * l2 * l + 2.957e-4 * l2 * l2 * l2 - 1.8462e-5 * l2 * l2 * l2 * l
               + 7.1553e-7 * l2 * l2 * l2 * l2 - 1.5631e-8 * l2 * l2 * l2 * l2 * l
               + 1.4656e-10 * l2 * l2 * l2 * l2 * l2)
        
        Sigma_circunferential = (Psl / RSFi) * (Din_corr / (Dnom_ext - Din_corr)) / (10.0 ** 6)
        
        if abs(tetha - 180.0) < 1e-9:
            Mct = 1.0
        else:
            Mct = ((1.0 + 0.1401 * (lamda_i ** 2) + 0.002046 * (lamda_i ** 4)) / 
                   (1.0 + 0.09556 * (lamda_i ** 2) + 0.0005024 * (lamda_i ** 4)))
        
        d = Groove_depth + Corro_rate_ml * year_i  # Column W
        

        if d >= tc:
            print(f"CF Analysis: Flaw depth d={d:.3f}mm exceeded wall thickness tc={tc:.3f}mm at year {year_i}")
            break
        
        # ✅ Safety check: prevent division by zero in Mcs calculation
        if tc == 0 or (1 - d / tc) == 0:
            print(f"CF Analysis: Division by zero condition at year {year_i}")
            break

    
        Mcs = (1 - d / (Mct * tc)) / (1 - d / tc)
        
        aa = PI / 4.0 * (Din_corr ** 2)
        Af = (tetha / 2.0) * PI / (180.0 * 4.0) * ((Df ** 2) - (Din_corr ** 2))
        Aw = aa + Af
        Am = PI / 4.0 * ((Dnom_ext ** 2) - (Din_corr ** 2))
        
        tetha_half_rad = (tetha / 2.0) * PI / 180.0
        y_ = (1.0 / 12.0) * sin(tetha_half_rad) * ((Df ** 3) - (Din_corr ** 3)) / (Am - Af)
        yA = y_ + Dnom_ext / 2.0
        yB = y_ + Dnom_ext * cos(tetha_half_rad) / 2.0
        
        R = Df / 2.0
        y_LX = (2.0 * R * sin(tetha_half_rad) / (3.0 * tetha_half_rad)) * (1.0 - d / R + 1.0 / (2.0 - d / R))
        
        b = (1.0 / 12.0) * sin(tetha_half_rad) * ((Df ** 3) - (Din_corr ** 3)) / (aa + Af)
        
        xA = 0.0
        xB = Dnom_ext * sin(tetha_half_rad) / 2.0
        
        IX = PI / 64.0 * ((Dnom_ext ** 4) - (Din_corr ** 4))
        IY = IX
        
        # Complex ILX calculation from VBA
        ILX = (R) ** 3 * d * ((1 - 3 * d / (2 * R) + (d / R) ** 2 - (d) ** 3 / (4 * (R) ** 3)) * 
                              (tetha / 2 * 3.14159265358979 / 180 + sin(tetha / 2 * 3.14159265358979 / 180) * 
                               cos(tetha / 2 * 3.14159265358979 / 180) - 
                               2 * (sin(tetha / 2 * 3.14159265358979 / 180)) ** 2 / 
                               (tetha / 2 * 3.14159265358979 / 180)) + 
                              ((d) ** 2 * (sin(tetha / 2 * 3.14159265358979 / 180)) ** 2 / 
                               (3 * (R) ** 2 * (tetha / 2 * 3.14159265358979 / 180) * (2 - d / R))) * 
                              (1 - d / R + (d) ** 2 / (6 * (R) ** 2)))
        
        ILY = (R) ** 3 * d * (1 - 3 * d / (2 * R) + (d / R) ** 2 - (d) ** 3 / (4 * (R) ** 3)) * \
              (tetha / 2 * 3.1416 / 180 - sin(tetha / 2 * 3.1416 / 180) * cos(tetha / 2 * 3.1416 / 180))
        
        IY_ = IY - ILY
        IX_ = IX + Am * (y_) ** 2 - ILX - Af * (y_LX + y_) ** 2
        
        # Stress calculations for point A
        x1A = Mcs / (Ec)
        x2A = Aw / (Am - Af) * Psl / (10) ** 6
        x3A = f / (Am - Af)
        x4A = yA / IX_ * (f * y_ + (y_ + b) * Psl * Aw / (10) ** 6 + M_x)
        x5A = xA / IY_ * M_y / (10) ** 6
        
        Sigma_Alim = x1A * (x2A + x3A + x4A + x5A)
        Sigma_A_equivalent = ((Sigma_circunferential) ** 2 - (Sigma_circunferential * Sigma_Alim) + 
                             (Sigma_Alim) ** 2) ** 0.5
        
        # B point calculations
        x1B = x1A
        x2B = x2A
        x3B = x3A
        x4B = yB / IX_ * (f * y_ + (y_ + b) * Psl * Aw / (10) ** 6 + M_x)
        x5B = xB / IY_ * M_y / (10) ** 6
        
        Sigma_Blim = x1B * (x2B + x3B + x4B + x5B)
        Sigma_B_equivalent = ((Sigma_circunferential) ** 2 - (Sigma_circunferential * Sigma_Blim) + 
                             (Sigma_Blim) ** 2) ** 0.5
        
        Maximum_Stress = max(Sigma_A_equivalent, Sigma_B_equivalent)  # Column U
        AllowableStress_MPa = Allowable_stress / (RSFa * (10.0 ** 6))
        SafetyFactor = AllowableStress_MPa / Maximum_Stress  # Column V
        
        # Store year result (matches VBA columns K-W)
        year_result = CFYearResult(
            year=year_i,  # Column K
            fca_ml=FCAml,  # Column L
            tc=tc,  # Column M
            din_corr=Din_corr,  # Column N
            df=Df,  # Column O
            c_groove_length=c_GrooveLength,  # Column P
            rt=Rt,  # Column Q
            ai=Ai,  # Column R
            aio=Aio,  # Column S
            lamda_i=lamda_i,  # Column T
            maximum_stress=Maximum_Stress,  # Column U
            safety_factor=SafetyFactor,  # Column V
            d=d  # Column W
        )
        year_results.append(year_result)
        
        last_sigma_max = Maximum_Stress
        last_SF = SafetyFactor
        last_sigma_circ = Sigma_circunferential
        
        year_i += 1
    
    if year_i == 0:
        remaining_life = 0.0
        print("CF Analysis: No valid years (immediate failure)")
    elif SafetyFactor <= 1.0:
        # Normal VBA exit condition
        calculated_rl = year_i - 2
        if calculated_rl < 0:
            print(f"CF Analysis: Early failure detected (year {year_i}), clamping RL from {calculated_rl} to 0")
        remaining_life = float(max(0, calculated_rl))
    else:
        # Failure condition (wall penetration, etc.)
        calculated_rl = year_i - 1
        if calculated_rl < 0:
            print(f"CF Analysis: Immediate failure (year {year_i}), clamping RL from {calculated_rl} to 0")
        remaining_life = float(max(0, calculated_rl))
    
    return CircFlawWindowResult(
        window_num=0,  # Will be set in mode_runners
        position_mm=0,  # Will be set in mode_runners
        remaining_life=remaining_life,
        safety_factor=float(last_SF),
        max_stress_mpa=float(last_sigma_max),
        sigma_circ_mpa=float(last_sigma_circ),
        tr=tr,
        loss=Lost,
        theta=tetha,
        groove_depth=Groove_depth,
        estimated_corr_rate=0,  # Will be calculated in mode_runners
        year_results=year_results,
        axial_profile=thickness_profile_mm,
        circum_profile=[]  # Will be set in mode_runners
    )
