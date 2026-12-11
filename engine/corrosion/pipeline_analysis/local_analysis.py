"""Local mode analysis functions (VBA ExternalPressure, InternalPressure, CircunferentialFlaw)."""

import logging
from typing import Dict, List, Optional
from math import sin, cos, sqrt, pi
from .constants import PSI_TO_PA, PA_TO_PSI, MM_PER_IN
from .data_structures import InternalPressureParams, ExternalPressureParams, CircFlawParams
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

def local_internal_pressure_analysis(params: InternalPressureParams, 
                                    thickness_profile_mm: List[float],
                                    tmm_override_mm: Optional[float] = None) -> Dict:
    """VBA InternalPressure equivalent - LOCAL mode with detailed calculations."""
    
    debug_print("LOCAL_IP", "Starting internal pressure analysis")
    debug_print("LOCAL_IP", f"Profile length={len(thickness_profile_mm)}, tmm_override={tmm_override_mm}")
    
    N = len(thickness_profile_mm)
    if N < 3:
        debug_print("LOCAL_IP", "ERROR: Profile too short", N)
        raise ValueError("thickness_profile_mm must have at least 3 points")
    
    p = params
    tmm = tmm_override_mm if tmm_override_mm is not None else min(thickness_profile_mm)
    debug_print("LOCAL_IP", f"tmm={tmm:.3f}mm")
    
    # Calculate average for zero-handling
    valid_vals = [t for t in thickness_profile_mm if t > 0 and t <= 2*p.t_nom_mm]
    avg_lml_wt = sum(valid_vals) / len(valid_vals) if valid_vals else p.t_nom_mm
    debug_print("LOCAL_IP", f"avg_lml_wt={avg_lml_wt:.3f}mm")
    
    trd = p.t_nom_mm - p.lost_mm
    debug_print("LOCAL_IP", f"trd={trd:.3f}mm (t_nom={p.t_nom_mm:.3f} - lost={p.lost_mm:.3f})")
    
    if trd <= 0:
        debug_print("LOCAL_IP", "trd <= 0, returning zero results")
        return {
            "remaining_life_years": 0.0,
            "lamda_max": 0.0,
            "rsf_min": 0.0,
            "rsfa_limit": float("nan"),
            "mawp_psi": 0.0,
            "tc_mm": 0.0,
            "intermediate_results": []
        }
    
    rsfa_limit_sticky = None
    design_psi_input = p.inter_design_pressure_pa * PA_TO_PSI
    intermediate_results = []
    
    debug_print("LOCAL_IP", f"Starting year loop, max={p.years_max}")
    
    for year in range(0, max(0, int(p.years_max)) + 1):
        debug_print("LOCAL_IP", f"=== Year {year} ===")
        
        fca = p.corrosion_rate_mm_per_yr * year
        fca_ml = p.corrosion_rate_ml_mm_per_yr * year
        
        tc = trd - fca
        debug_print("LOCAL_IP", f"tc={tc:.3f}mm, fca={fca:.3f}mm")
        
        if tc <= 0:
            debug_print("LOCAL_IP", "tc <= 0, breaking")
            break
        
        di = p.dnom_int_mm + 2.0 * (p.lost_mm + fca)
        mawp_psi = 0.8 * p.sy_pa * 2.0 * tc / (di * PSI_TO_PA)
        
        debug_print("LOCAL_IP", f"di={di:.3f}mm, mawp_psi={mawp_psi:.1f}")
        
        if design_psi_input < mawp_psi and mawp_psi > 0:
            rsfa_limit_sticky = (design_psi_input * p.rsfa / mawp_psi)
            debug_print("LOCAL_IP", f"Updated rsfa_limit_sticky={rsfa_limit_sticky:.3f}")
        
        rsfmin = 2.0
        lamda_max = 0.0
        wall_red = p.corrosion_rate_mm_per_yr * year
        
        year_calculations = []
        
        # VBA loop structure: k from 2 to N-1 (1-indexed), so 1 to N-2 (0-indexed)
        for k in range(1, N - 1):
            num_subsec = min(k, (N - 1) - k)
            
            for I in range(1, num_subsec + 1):
                Si = I * p.s_long_grid_mm
                lam = 1.285 * 2.0 * Si / sqrt(max(di * tc, 1e-12))
                
                if lam > lamda_max:
                    lamda_max = lam
                
                # Area calculations
                area_j = 0.0
                area_0 = 0.0
                
                # VBA: j from Reference_point_num - I to Reference_point_num + I - 1
                for j in range(k - I, k + I):
                    t1 = thickness_profile_mm[j] - wall_red
                    t2 = thickness_profile_mm[j + 1] - wall_red
                    
                    # VBA zero-handling
                    if t1 <= 0:
                        t1 = avg_lml_wt - wall_red
                    if t2 <= 0:
                        t2 = avg_lml_wt - wall_red
                    
                    t1 = max(0.001, t1)
                    t2 = max(0.001, t2)
                    
                    area_j += (t1 + t2) * p.s_long_grid_mm * 0.5
                    area_0 += p.s_long_grid_mm * p.t_nom_mm
                
                area_i = area_0 - area_j
                mti = _poly_mti(lam)
                
                denom = 1.0 - (area_i / max(mti * area_0, 1e-16))
                rsfi = 0.0 if denom <= 0 else (1.0 - area_i / max(area_0, 1e-16)) / denom
                
                if rsfi < rsfmin:
                    rsfmin = rsfi
                    debug_print("LOCAL_IP", f"New rsfmin={rsfmin:.4f} at k={k}, I={I}")
                
                # Store detailed calculations (LOCAL mode feature)
                year_calculations.append({
                    "k": k, "I": I, "Si": Si, "lambda": lam,
                    "area_j": area_j, "area_0": area_0, "area_i": area_i,
                    "mti": mti, "rsfi": rsfi
                })
        
        debug_print("LOCAL_IP", f"Year {year}: rsfmin={rsfmin:.4f}, lamda_max={lamda_max:.3f}")
        
        intermediate_results.append({
            "year": year, "tc": tc, "di": di, "mawp_psi": mawp_psi,
            "rsfmin": rsfmin, "lamda_max": lamda_max,
            "calculations": year_calculations
        })
        
        if (rsfa_limit_sticky is not None) and (rsfmin <= rsfa_limit_sticky):
            debug_print("LOCAL_IP", f"RSF limit reached at year {year}")
            return {
                "remaining_life_years": float(max(0, year - 1)),
                "lamda_max": float(lamda_max),
                "rsf_min": float(rsfmin),
                "rsfa_limit": float(rsfa_limit_sticky),
                "mawp_psi": float(mawp_psi),
                "tc_mm": float(tc),
                "intermediate_results": intermediate_results
            }
        
        rsfmin_result = rsfmin
        lamda_max_result = lamda_max
        mawp_psi_result = mawp_psi
        tc_last = tc
    
    debug_print("LOCAL_IP", f"Analysis complete, remaining_life={p.years_max - 1}")
    
    return {
        "remaining_life_years": float(max(0, p.years_max - 1)),
        "lamda_max": float(lamda_max_result),
        "rsf_min": float(rsfmin_result or 0.0),
        "rsfa_limit": float(rsfa_limit_sticky if rsfa_limit_sticky is not None else float("nan")),
        "mawp_psi": float(mawp_psi_result or 0.0),
        "tc_mm": float(tc_last if tc_last is not None else trd),
        "intermediate_results": intermediate_results
    }

def local_external_pressure_analysis(params: ExternalPressureParams,
                                    thickness_profile_mm: List[float]) -> Dict:
    """VBA ExternalPressure equivalent - LOCAL mode."""
    
    debug_print("LOCAL_EP", "Starting external pressure analysis")
    
    N = len(thickness_profile_mm)
    if N < 2:
        debug_print("LOCAL_EP", "Profile too short", N)
        return {"remaining_life_years": 0.0, "mawpr_psi": 0.0, "safety_factor": 0.0}
    
    p = params
    T_in = [max(0.0, (t or 0.0) / MM_PER_IN) for t in thickness_profile_mm]
    
    debug_print("LOCAL_EP", f"Profile converted to inches, N={N}")
    
    def _calculate_allowable_pressure(D_over_t: float, Yap: float) -> float:
        """Calculate allowable collapse pressure."""
        
        if D_over_t <= 0.0:
            return 1e-9
        
        # VBA formula coefficients
        a = 2.8762 + 0.1067e-5 * Yap + 0.21301e-10 * (Yap ** 2) - 0.53132e-16 * (Yap ** 3)
        b = 0.026233 + 0.50609e-6 * Yap
        C = -465.93 + 0.030867 * Yap - 0.10483e-7 * (Yap ** 2) + 0.36989e-13 * (Yap ** 3)
        
        ba = b / max(a, 1e-12)
        
        numerator = 46.95e6 * (3.0 * ba / (2.0 + ba)) ** 3
        denominator_term1 = 3.0 * ba / (2.0 + ba) - ba
        denominator_term2 = (1.0 - 3.0 * ba / (2.0 + ba)) ** 2
        denominator = max(1e-12, Yap * denominator_term1 * denominator_term2)
        f = numerator / denominator
        
        G = f * b / max(a, 1e-12)
        
        # Calculate transition points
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
        
        # Ensure ordering
        yscp = max(yscp, 1.0)
        pcp = max(pcp, yscp)
        tcp = max(tcp, pcp)
        
        # Select formula based on D/t ratio
        if D_over_t <= yscp:
            allowable = 2.0 * Yap * (D_over_t - 1.0) / (D_over_t ** 2)
        elif yscp < D_over_t <= pcp:
            allowable = Yap * (a / D_over_t - b) - C
        elif pcp < D_over_t <= tcp:
            allowable = Yap * (f / D_over_t - G)
        else:
            allowable = 46.95e6 / (D_over_t * (D_over_t - 1.0) ** 2)
        
        return max(allowable, 1e-9)
    
    for year in range(0, max(0, int(p.years_max)) + 1):
        debug_print("LOCAL_EP", f"=== Year {year} ===")
        
        wall_red = p.corrosion_rate_in_per_yr * year
        ratio_sum = 0.0
        
        # VBA loop: k from 1 to Num_Points - 1
        for k in range(0, N - 1):
            ti = max(0.0, T_in[k] - wall_red)
            ti_next = max(0.0, T_in[k + 1] - wall_red)
            ti_sel = min(ti, ti_next)
            
            if ti_sel <= 0.0:
                allowable = 1e-9
            else:
                D_over_t = p.dnom_ext_in / max(ti_sel, 1e-12)
                Di = p.dnom_ext_in - 2.0 * ti_sel
                
                xs_area = pi / 4.0 * (p.dnom_ext_in ** 2 - Di ** 2)
                axial_stress = (p.axial_tension_kips * 1000.0) / max(xs_area, 1e-12)
                
                Sy = max(p.sy_psi, 1e-6)
                r = axial_stress / Sy
                term = max(0.0, 1.0 - 0.75 * (r ** 2))
                Yap = (sqrt(term) - 0.5 * r) * Sy
                Yap = max(Yap, 1e-6)
                
                allowable = _calculate_allowable_pressure(D_over_t, Yap)
            
            ratio_sum += p.s_long_grid_in / allowable
        
        mawpr_psi = p.total_length_in / max(ratio_sum, 1e-12)
        safety_factor = mawpr_psi / max(p.design_collapse_psi, 1e-12)
        
        debug_print("LOCAL_EP", f"Year {year}: mawpr={mawpr_psi:.1f}, SF={safety_factor:.3f}")
        
        if safety_factor <= 1.0:
            debug_print("LOCAL_EP", f"Safety factor <= 1 at year {year}")
            return {
                "remaining_life_years": float(max(0, year - 2)),
                "mawpr_psi": float(mawpr_psi),
                "safety_factor": float(safety_factor),
            }
    
    debug_print("LOCAL_EP", f"Analysis complete, SF={safety_factor:.3f}")
    
    return {
        "remaining_life_years": float(max(0, p.years_max - 2)),
        "mawpr_psi": float(mawpr_psi),
        "safety_factor": float(safety_factor),
    }

def local_circumferential_flaw_analysis(params: CircFlawParams,
                                       thickness_profile_mm: List[float],
                                       tmm_override_mm: Optional[float] = None) -> Dict:
    """VBA CircunferentialFlaw equivalent - LOCAL mode."""
    
    debug_print("LOCAL_CF", "Starting circumferential flaw analysis")
    
    if not thickness_profile_mm:
        raise ValueError("thickness_profile_mm cannot be empty")
    
    p = params
    tmm = tmm_override_mm if tmm_override_mm is not None else min(thickness_profile_mm)
    
    debug_print("LOCAL_CF", f"tmm={tmm:.3f}mm, theta={p.theta_deg:.1f}deg")
    
    Dext = p.dnom_ext_mm
    t_nom = p.t_nom_mm
    tr = t_nom - p.lost_mm
    
    if tr <= 0:
        debug_print("LOCAL_CF", "tr <= 0, returning zero results")
        return {
            "remaining_life_years": 0.0,
            "safety_factor": 0.0,
            "maximum_stress_mpa": float("inf"),
            "sigma_circumferential_mpa": float("inf"),
            "lambda_c": 0.0,
            "mct": 1.0,
            "mcs": 0.0,
            "intermediate_results": []
        }
    
    Dint = Dext - 2.0 * t_nom
    F_N = p.axial_tension_kips * 4.4482216 * 1000.0  # Convert to N
    Mx = p.bending_mx_ft_kips * 1.35582e6  # Convert to N-mm
    My = p.bending_my_ft_kips * 1.35582e6  # Convert to N-mm
    RSFi = max(1e-12, p.rsfa)
    Psl = p.design_pressure_pa
    
    intermediate_results = []
    chosen = {}
    
    for year in range(0, max(0, int(p.years_max)) + 1):
        debug_print("LOCAL_CF", f"=== Year {year} ===")
        
        FCA = p.corrosion_rate_mm_per_yr * year
        FCAml = p.corrosion_rate_ml_mm_per_yr * year
        
        tc = tr - FCA
        if tc <= 0:
            debug_print("LOCAL_CF", "tc <= 0, breaking")
            chosen = {
                "year": year, "tc": tc, "lambda_c": 0.0, "mct": 1.0, "mcs": 0.0,
                "sigma_theta_mpa": float("inf"), "sigma_max_mpa": float("inf"),
                "safety_factor": 0.0
            }
            break
        
        Din_corr = Dint + 2.0 * (p.lost_mm + FCA)
        Df = Dext - 2.0 * (tmm - FCAml)
        
        c_len = (pi / 180.0) * p.theta_deg * Df / 2.0
        
        lam = 1.285 * c_len / sqrt(max(Din_corr * tc, 1e-12))
        lam = min(lam, 20.0)
        
        debug_print("LOCAL_CF", f"lambda={lam:.3f}")
        
        # Calculate Mct
        if abs(p.theta_deg - 180.0) < 1e-9:
            mct = 1.0
        else:
            l2 = lam * lam
            mct = (1.0 + 0.1401 * l2 + 0.002046 * l2 * l2) / \
                  (1.0 + 0.09556 * l2 + 0.0005024 * l2 * l2)
        
        # Calculate Mcs
        d = p.groove_depth_mm + p.corrosion_rate_ml_mm_per_yr * year
        denom = (1.0 - d / max(tc, 1e-12))
        mcs = 0.0 if abs(denom) < 1e-12 else (1.0 - d / max(mct * tc, 1e-12)) / denom
        
        # Area calculations
        aa = (pi / 4.0) * (Din_corr ** 2)
        Af = (p.theta_deg / 2.0) * (pi / (180.0 * 4.0)) * (Df ** 2 - Din_corr ** 2)
        Aw = aa + Af
        Am = (pi / 4.0) * (Dext ** 2 - Din_corr ** 2)
        
        # Geometric properties
        sin_half_theta = sin(p.theta_deg * pi / 360.0)
        cos_half_theta = cos(p.theta_deg * pi / 360.0)
        
        y_ = (1.0 / 12.0) * sin_half_theta * (Df ** 3 - Din_corr ** 3) / max((Am - Af), 1e-12)
        yA = y_ + Dext / 2.0
        yB = y_ + Dext * cos_half_theta / 2.0
        
        R = Df / 2.0
        th2_rad = (p.theta_deg / 2.0) * pi / 180.0
        
        if R > 0:
            y_LX = (2.0 * R * sin(th2_rad) / max(3.0 * th2_rad, 1e-12)) * \
                   (1.0 - d / R + 1.0 / max(2.0 - d / R, 1e-12))
        else:
            y_LX = 0.0
        
        b = (1.0 / 12.0) * sin_half_theta * (Df ** 3 - Din_corr ** 3) / max((aa + Af), 1e-12)
        xA = 0.0
        xB = Dext * sin_half_theta / 2.0
        
        # Moments of inertia
        IX = (pi / 64.0) * (Dext ** 4 - Din_corr ** 4)
        IY = IX
        
        # Calculate ILX and ILY
        if R > 0:
            rr = max(1e-12, R)
            dR = d / rr
            
            ILX = (rr ** 3) * d * (
                (1 - 3 * dR / 2 + (dR ** 2) - (d ** 3) / (4 * rr ** 3)) *
                (th2_rad + sin(th2_rad) * cos(th2_rad) - 
                 2 * (sin(th2_rad) ** 2) / max(th2_rad, 1e-12)) +
                ((d ** 2) * (sin(th2_rad) ** 2) / 
                 (3 * rr ** 2 * max(th2_rad, 1e-12) * max(2 - dR, 1e-12))) *
                (1 - dR + (d ** 2) / (6 * rr ** 2))
            )
            
            ILY = (rr ** 3) * d * (1 - 3 * dR / 2 + (dR ** 2) - (d ** 3) / (4 * rr ** 3)) * \
                  (th2_rad - sin(th2_rad) * cos(th2_rad))
        else:
            ILX = ILY = 0.0
        
        IY_ = IY - ILY
        IX_ = IX + Am * (y_ ** 2) - ILX - Af * ((y_LX + y_) ** 2)
        
        # Stress calculations
        x1A = mcs / max(p.ec, 1e-12)
        x2A = (Aw / max(Am - Af, 1e-12)) * (Psl / 1.0e6)
        x3A = F_N / max(Am - Af, 1e-12)
        x4A = (yA / max(IX_, 1e-12)) * (F_N * y_ + (y_ + b) * Psl * Aw / 1.0e6 + Mx)
        x5A = (xA / max(IY_, 1e-12)) * My / 1.0e6
        
        sigma_A_lim_mpa = x1A * (x2A + x3A + x4A + x5A)
        
        x4B = (yB / max(IX_, 1e-12)) * (F_N * y_ + (y_ + b) * Psl * Aw / 1.0e6 + Mx)
        x5B = (xB / max(IY_, 1e-12)) * My / 1.0e6
        
        sigma_B_lim_mpa = x1A * (x2A + x3A + x4B + x5B)
        
        sigma_theta_mpa = (Psl / max(RSFi, 1e-12)) * \
                         (Din_corr / max(Dext - Din_corr, 1e-12)) / 1.0e6
        
        # Equivalent stress calculation
        def _eqv(s_theta: float, s_lim: float) -> float:
            v = s_theta ** 2 - s_theta * s_lim + s_lim ** 2
            return sqrt(v) if v > 0 else 0.0
        
        sigma_A_eq = _eqv(sigma_theta_mpa, sigma_A_lim_mpa)
        sigma_B_eq = _eqv(sigma_theta_mpa, sigma_B_lim_mpa)
        sigma_max = max(sigma_A_eq, sigma_B_eq)
        
        allowable_mpa = p.allowable_stress_pa / (max(p.rsfa, 1e-12) * 1.0e6)
        safety_factor = allowable_mpa / max(sigma_max, 1e-12)
        
        debug_print("LOCAL_CF", f"Year {year}: SF={safety_factor:.3f}, sigma_max={sigma_max:.1f}")
        
        # Store detailed results (LOCAL mode feature)
        year_data = {
            "year": year, "tc": tc, "lambda_c": lam, "mct": mct, "mcs": mcs,
            "sigma_theta_mpa": sigma_theta_mpa, "sigma_max_mpa": sigma_max,
            "safety_factor": safety_factor, "Din_corr": Din_corr, "Df": Df,
            "c_len": c_len, "aa": aa, "Af": Af, "Aw": Aw, "Am": Am,
            "y_": y_, "yA": yA, "yB": yB, "IX": IX, "IY": IY, "IX_": IX_, "IY_": IY_,
            "sigma_A_lim_mpa": sigma_A_lim_mpa, "sigma_B_lim_mpa": sigma_B_lim_mpa
        }
        intermediate_results.append(year_data)
        chosen = year_data
        
        if safety_factor <= 1.0:
            debug_print("LOCAL_CF", f"Safety factor <= 1 at year {year}")
            break
    
    remaining = max(0, int(chosen.get("year", 0)) - 2)
    
    return {
        "remaining_life_years": float(remaining),
        "safety_factor": float(chosen.get("safety_factor", 0.0)),
        "maximum_stress_mpa": float(chosen.get("sigma_max_mpa", 0.0)),
        "sigma_circumferential_mpa": float(chosen.get("sigma_theta_mpa", 0.0)),
        "lambda_c": float(chosen.get("lambda_c", 0.0)),
        "mct": float(chosen.get("mct", 1.0)),
        "mcs": float(chosen.get("mcs", 0.0)),
        "intermediate_results": intermediate_results
    }