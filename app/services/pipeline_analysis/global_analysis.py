# """Global mode analysis functions (VBA GlobalExternalPressure, GlobalInternalPressure, etc.)."""

# from typing import Dict, List, Optional
# from math import sin, cos, sqrt, pi
# from .constants import PSI_TO_PA, PA_TO_PSI, MM_PER_IN
# from .data_structures import InternalPressureParams, ExternalPressureParams, CircFlawParams
# from .debug_utils import debug_print

# def _poly_mti(lam: float) -> float:
#     """VBA Mti polynomial calculation."""
#     l = lam
#     l2 = l * l
#     result = (
#         1.001 - 0.014195*l + 0.2909*l2 - 0.09642*l2*l + 0.02089*l2*l2
#         - 0.003054*l2*l2*l + 2.957e-4*l2*l2*l2 - 1.8462e-5*l2*l2*l2*l
#         + 7.1553e-7*l2*l2*l2*l2 - 1.5631e-8*l2*l2*l2*l2*l
#         + 1.4656e-10*l2*l2*l2*l2*l2
#     )
#     return result

# def global_internal_pressure_analysis(params: InternalPressureParams,
#                                      thickness_profile_mm: List[float],
#                                      tmm_override_mm: Optional[float] = None) -> Dict:
#     """VBA GlobalInternalPressure equivalent - GLOBAL mode streamlined."""
    
#     debug_print("GLOBAL_IP", "Starting global internal pressure analysis")
#     debug_print("IP_CHECK", f"Using pressure: {params.inter_design_pressure_pa * PA_TO_PSI:.1f} psi")
#     debug_print("IP_CHECK", f"RSFa: {params.rsfa:.3f}, Years max: {params.years_max}")

#     N = len(thickness_profile_mm)
#     if N < 3:
#         debug_print("GLOBAL_IP", "Profile too short", N)
#         return {"remaining_life_years": 0.0, "rsf_min": 0.0, "mawp_psi": 0.0}
    
#     p = params
#     tmm = tmm_override_mm if tmm_override_mm is not None else min(thickness_profile_mm)
    
#     valid_vals = [t for t in thickness_profile_mm if t > 0 and t <= 2*p.t_nom_mm]
#     avg_lml_wt = sum(valid_vals) / len(valid_vals) if valid_vals else p.t_nom_mm
    
#     debug_print("GLOBAL_IP", f"tmm={tmm:.3f}, avg_lml_wt={avg_lml_wt:.3f}")
    
#     trd = p.t_nom_mm - p.lost_mm
#     if trd <= 0:
#         debug_print("GLOBAL_IP", "trd <= 0")
#         return {"remaining_life_years": 0.0, "rsf_min": 0.0, "mawp_psi": 0.0}
    
#     rsfa_limit_sticky = None
#     design_psi_input = p.inter_design_pressure_pa * PA_TO_PSI
    
#     # GLOBAL mode - streamlined without detailed storage
#     for year in range(0, max(0, int(p.years_max)) + 1):
#         fca = p.corrosion_rate_mm_per_yr * year
#         tc = trd - fca
#         if tc <= 0:
#             break
        
#         di = p.dnom_int_mm + 2.0 * (p.lost_mm + fca)
#         mawp_psi = 0.8 * p.sy_pa * 2.0 * tc / (di * PSI_TO_PA)
        
#         # if design_psi_input < mawp_psi and mawp_psi > 0:
#         #     rsfa_limit_sticky = (design_psi_input * p.rsfa / mawp_psi)
#         rsfa_limit_sticky = p.rsfa
        
#         rsfmin = 2.0
#         lamda_max = 0.0
#         wall_red = p.corrosion_rate_mm_per_yr * year
        
#         # Streamlined calculation
#         for k in range(1, N - 1):
#             num_subsec = min(k, (N - 1) - k)
#             for I in range(1, num_subsec + 1):
#                 Si = I * p.s_long_grid_mm
#                 lam = 1.285 * 2.0 * Si / sqrt(max(di * tc, 1e-12))
#                 if lam > lamda_max:
#                     lamda_max = lam
                
#                 area_j = 0.0
#                 area_0 = 0.0
#                 for j in range(k - I, k + I):
#                     t1 = thickness_profile_mm[j] - wall_red
#                     t2 = thickness_profile_mm[j + 1] - wall_red
                    
#                     if t1 <= 0:
#                         t1 = avg_lml_wt - wall_red
#                     if t2 <= 0:
#                         t2 = avg_lml_wt - wall_red
                    
#                     t1 = max(0.001, t1)
#                     t2 = max(0.001, t2)
                    
#                     area_j += (t1 + t2) * p.s_long_grid_mm * 0.5
#                     area_0 += p.s_long_grid_mm * p.t_nom_mm
                
#                 area_i = area_0 - area_j
#                 mti = _poly_mti(lam)
#                 denom = 1.0 - (area_i / max(mti * area_0, 1e-16))
#                 rsfi = 0.0 if denom <= 0 else (1.0 - area_i / max(area_0, 1e-16)) / denom
#                 if rsfi < rsfmin:
#                     rsfmin = rsfi
        
#         debug_print("GLOBAL_IP", f"Year {year}: rsfmin={rsfmin:.4f}, lamda_max={lamda_max:.3f}")
        
#         if (rsfa_limit_sticky is not None) and (rsfmin <= rsfa_limit_sticky):
#             return {
#                 "remaining_life_years": float(max(0, year - 1)),
#                 "rsf_min": float(rsfmin),
#                 "mawp_psi": float(mawp_psi),
#                 "lamda_max": float(lamda_max)
#             }
        
#         rsfmin_result = rsfmin
#         mawp_psi_result = mawp_psi
#         lamda_max_result = lamda_max
    
#     return {
#         "remaining_life_years": float(max(0, p.years_max - 1)),
#         "rsf_min": float(rsfmin_result or 0.0),
#         "mawp_psi": float(mawp_psi_result or 0.0),
#         "lamda_max": float(lamda_max_result)
#     }

# def global_external_pressure_analysis(params: ExternalPressureParams,
#                                      thickness_profile_mm: List[float]) -> Dict:
#     """VBA GlobalExternalPressure equivalent - GLOBAL mode streamlined."""
    
#     debug_print("GLOBAL_EP", "Starting global external pressure analysis")
    
#     N = len(thickness_profile_mm)
#     if N < 2:
#         return {"remaining_life_years": 0.0, "mawpr_psi": 0.0, "safety_factor": 0.0}
    
#     p = params
#     T_in = [max(0.0, (t or 0.0) / MM_PER_IN) for t in thickness_profile_mm]
    
#     def _calculate_allowable_pressure_fast(D_over_t: float, Yap: float) -> float:
#         """Streamlined calculation."""
#         if D_over_t <= 0.0:
#             return 1e-9
        
#         a = 2.8762 + 0.1067e-5 * Yap + 0.21301e-10 * (Yap ** 2) - 0.53132e-16 * (Yap ** 3)
#         b = 0.026233 + 0.50609e-6 * Yap
#         C = -465.93 + 0.030867 * Yap - 0.10483e-7 * (Yap ** 2) + 0.36989e-13 * (Yap ** 3)
        
#         ba = b / max(a, 1e-12)
        
#         numerator = 46.95e6 * (3.0 * ba / (2.0 + ba)) ** 3
#         denominator = max(1e-12, Yap * (3.0 * ba / (2.0 + ba) - ba) * 
#                          (1.0 - 3.0 * ba / (2.0 + ba)) ** 2)
#         f = numerator / denominator
#         G = f * b / max(a, 1e-12)
        
#         try:
#             discriminant = (a - 2.0) ** 2 + 8.0 * (b + C / max(Yap, 1e-6))
#             yscp = (sqrt(max(0, discriminant)) + (a - 2.0)) / (2.0 * b + 2.0 * C / max(Yap, 1e-6))
#         except:
#             yscp = a
        
#         try:
#             pcp = Yap * (a - f) / (C + Yap * (b - G))
#         except:
#             pcp = yscp * 2
        
#         tcp = (2.0 + ba) / (3.0 * ba)
        
#         yscp = max(yscp, 1.0)
#         pcp = max(pcp, yscp)
#         tcp = max(tcp, pcp)
        
#         if D_over_t <= yscp:
#             return 2.0 * Yap * (D_over_t - 1.0) / (D_over_t ** 2)
#         elif yscp < D_over_t <= pcp:
#             return Yap * (a / D_over_t - b) - C
#         elif pcp < D_over_t <= tcp:
#             return Yap * (f / D_over_t - G)
#         else:
#             return 46.95e6 / (D_over_t * (D_over_t - 1.0) ** 2)
    
#     for year in range(0, max(0, int(p.years_max)) + 1):
#         wall_red = p.corrosion_rate_in_per_yr * year
#         ratio_sum = 0.0
        
#         for k in range(0, N - 1):
#             ti = max(0.0, T_in[k] - wall_red)
#             ti_next = max(0.0, T_in[k + 1] - wall_red)
#             ti_sel = min(ti, ti_next)
            
#             if ti_sel <= 0.0:
#                 allowable = 1e-9
#             else:
#                 D_over_t = p.dnom_ext_in / max(ti_sel, 1e-12)
#                 Di = p.dnom_ext_in - 2.0 * ti_sel
                
#                 xs_area = pi / 4.0 * (p.dnom_ext_in ** 2 - Di ** 2)
#                 axial_stress = (p.axial_tension_kips * 1000.0) / max(xs_area, 1e-12)
                
#                 Sy = max(p.sy_psi, 1e-6)
#                 r = axial_stress / Sy
#                 term = max(0.0, 1.0 - 0.75 * (r ** 2))
#                 Yap = (sqrt(term) - 0.5 * r) * Sy
#                 Yap = max(Yap, 1e-6)
                
#                 allowable = _calculate_allowable_pressure_fast(D_over_t, Yap)
            
#             ratio_sum += p.s_long_grid_in / allowable
        
#         mawpr_psi = p.total_length_in / max(ratio_sum, 1e-12)
#         safety_factor = mawpr_psi / max(p.design_collapse_psi, 1e-12)
        
#         debug_print("GLOBAL_EP", f"Year {year}: SF={safety_factor:.3f}")
        
#         if safety_factor <= 1.0:
#             return {
#                 "remaining_life_years": float(max(0, year - 2)),
#                 "mawpr_psi": float(mawpr_psi),
#                 "safety_factor": float(safety_factor),
#             }
    
#     return {
#         # "remaining_life_years": float(max(0, p.years_max - 2)),
#         "remaining_life_years": float(p.years_max),
#         "mawpr_psi": float(mawpr_psi),
#         "safety_factor": float(safety_factor),
#     }

# VBA_PI6  = 3.1416               # used everywhere in the macro except ILX/ILY
# VBA_PI15 = 3.14159265358979

# # def global_circumferential_flaw_analysis(params: CircFlawParams,
# #                                         thickness_profile_mm: List[float],
# #                                         tmm_override_mm: Optional[float] = None) -> Dict:
# #     """VBA GlobalCircunferentialFlaw equivalent - GLOBAL mode streamlined."""
    
# #     debug_print("GLOBAL_CF", "Starting global circumferential flaw analysis")
# #     debug_print("CF_CHECK", f"Years max: {params.years_max}, Groove: {params.groove_depth_mm:.3f}mm")
# #     debug_print("CF_CHECK", f"Pressure: {params.design_pressure_pa * PA_TO_PSI:.1f} psi")
# #     debug_print("CF_CHECK", f"Theta: {params.theta_deg:.1f}°, RSFa: {params.rsfa:.3f}")
# #     if not thickness_profile_mm:
# #         return {"remaining_life_years": 0.0, "safety_factor": 0.0}
    
# #     p = params
# #     tmm = tmm_override_mm if tmm_override_mm is not None else min(thickness_profile_mm)
    
# #     Dext = p.dnom_ext_mm
# #     t_nom = p.t_nom_mm
# #     tr = t_nom - p.lost_mm
    
# #     if tr <= 0:
# #         return {"remaining_life_years": 0.0, "safety_factor": 0.0}
    
# #     Dint = Dext - 2.0 * t_nom
# #     F_N = p.axial_tension_kips * 4.4482216 * 1000.0
# #     Mx = p.bending_mx_ft_kips * 1.35582e6
# #     My = p.bending_my_ft_kips * 1.35582e6
# #     RSFi = max(1e-12, p.rsfa)
# #     Psl = p.design_pressure_pa
    
# #     for year in range(0, max(0, int(p.years_max)) + 1):
# #         FCA = p.corrosion_rate_mm_per_yr * year
# #         FCAml = p.corrosion_rate_ml_mm_per_yr * year
        
# #         tc = tr - FCA
# #         if tc <= 0:
# #             break
        
# #         Din_corr = Dint + 2.0 * (p.lost_mm + FCA)
# #         Df = Dext - 2.0 * (tmm - FCAml)
        
# #         c_len = (pi / 180.0) * p.theta_deg * Df / 2.0
# #         lam = 1.285 * c_len / sqrt(max(Din_corr * tc, 1e-12))
# #         lam = min(lam, 20.0)
        
# #         if abs(p.theta_deg - 180.0) < 1e-9:
# #             mct = 1.0
# #         else:
# #             l2 = lam * lam
# #             mct = (1.0 + 0.1401 * l2 + 0.002046 * l2 * l2) / \
# #                   (1.0 + 0.09556 * l2 + 0.0005024 * l2 * l2)
        
# #         d = p.groove_depth_mm + p.corrosion_rate_ml_mm_per_yr * year
# #         denom = (1.0 - d / max(tc, 1e-12))
# #         mcs = 0.0 if abs(denom) < 1e-12 else (1.0 - d / max(mct * tc, 1e-12)) / denom
        
# #         # Simplified calculations for GLOBAL mode
# #         aa = (pi / 4.0) * (Din_corr ** 2)
# #         Af = (p.theta_deg / 2.0) * (pi / (180.0 * 4.0)) * (Df ** 2 - Din_corr ** 2)
# #         Aw = aa + Af
# #         Am = (pi / 4.0) * (Dext ** 2 - Din_corr ** 2)
        
# #         sin_half = sin(p.theta_deg * pi / 360.0)
# #         cos_half = cos(p.theta_deg * pi / 360.0)
        
# #         y_ = (1.0 / 12.0) * sin_half * (Df ** 3 - Din_corr ** 3) / max((Am - Af), 1e-12)
# #         yA = y_ + Dext / 2.0
# #         yB = y_ + Dext * cos_half / 2.0
        
# #         R = Df / 2.0
# #         th2_rad = (p.theta_deg / 2.0) * pi / 180.0
        
# #         if R > 0:
# #             y_LX = (2.0 * R * sin(th2_rad) / max(3.0 * th2_rad, 1e-12)) * \
# #                    (1.0 - d / R + 1.0 / max(2.0 - d / R, 1e-12))
            
# #             rr = max(1e-12, R)
# #             dR = d / rr
            
# #             ILX = (rr ** 3) * d * (
# #                 (1 - 3 * dR / 2 + (dR ** 2) - (d ** 3) / (4 * rr ** 3)) *
# #                 (th2_rad + sin(th2_rad) * cos(th2_rad) - 
# #                  2 * (sin(th2_rad) ** 2) / max(th2_rad, 1e-12)) +
# #                 ((d ** 2) * (sin(th2_rad) ** 2) / 
# #                  (3 * rr ** 2 * max(th2_rad, 1e-12) * max(2 - dR, 1e-12))) *
# #                 (1 - dR + (d ** 2) / (6 * rr ** 2))
# #             )
            
# #             ILY = (rr ** 3) * d * (1 - 3 * dR / 2 + (dR ** 2) - (d ** 3) / (4 * rr ** 3)) * \
# #                   (th2_rad - sin(th2_rad) * cos(th2_rad))
# #         else:
# #             y_LX = ILX = ILY = 0.0
        
# #         b = (1.0 / 12.0) * sin_half * (Df ** 3 - Din_corr ** 3) / max((aa + Af), 1e-12)
# #         xA = 0.0
# #         xB = Dext * sin_half / 2.0
        
# #         IX = (pi / 64.0) * (Dext ** 4 - Din_corr ** 4)
# #         IY = IX
        
# #         IY_ = IY - ILY
# #         IX_ = IX + Am * (y_ ** 2) - ILX - Af * ((y_LX + y_) ** 2)
        
# #         # Stress calculations
# #         x1 = mcs / max(p.ec, 1e-12)
# #         x2 = (Aw / max(Am - Af, 1e-12)) * (Psl / 1.0e6)
# #         x3 = F_N / max(Am - Af, 1e-12)
        
# #         x4A = (yA / max(IX_, 1e-12)) * (F_N * y_ + (y_ + b) * Psl * Aw / 1.0e6 + Mx)
# #         x5A = (xA / max(IY_, 1e-12)) * My / 1.0e6
# #         sigma_A_lim = x1 * (x2 + x3 + x4A + x5A)
        
# #         x4B = (yB / max(IX_, 1e-12)) * (F_N * y_ + (y_ + b) * Psl * Aw / 1.0e6 + Mx)
# #         x5B = (xB / max(IY_, 1e-12)) * My / 1.0e6
# #         sigma_B_lim = x1 * (x2 + x3 + x4B + x5B)
        
# #         sigma_theta = (Psl / max(RSFi, 1e-12)) * (Din_corr / max(Dext - Din_corr, 1e-12)) / 1.0e6
        
# #         def _eqv(s_t: float, s_l: float) -> float:
# #             v = s_t ** 2 - s_t * s_l + s_l ** 2
# #             return sqrt(v) if v > 0 else 0.0
        
# #         sigma_A_eq = _eqv(sigma_theta, sigma_A_lim)
# #         sigma_B_eq = _eqv(sigma_theta, sigma_B_lim)
# #         sigma_max = max(sigma_A_eq, sigma_B_eq)
        
# #         allowable = p.allowable_stress_pa / (max(p.rsfa, 1e-12) * 1.0e6)
# #         safety_factor = allowable / max(sigma_max, 1e-12)
        
# #         debug_print("GLOBAL_CF", f"Year {year}: SF={safety_factor:.3f}")
        
# #         if safety_factor <= 1.0:
# #             return {
# #                 "remaining_life_years": float(max(0, year - 2)),
# #                 "safety_factor": float(safety_factor),
# #                 "maximum_stress_mpa": float(sigma_max),
# #                 "sigma_circumferential_mpa": float(sigma_theta),
# #             }
    
# #     return {
# #         "remaining_life_years": float(p.years_max),
# #         "safety_factor": float(safety_factor),
# #         "maximum_stress_mpa": float(sigma_max),
# #         "sigma_circumferential_mpa": float(sigma_theta),
# #     }



# def global_circumferential_flaw_analysis(params: CircFlawParams,
#                                          thickness_profile_mm: list[float],
#                                          tmm_override_mm: float | None = None,) -> dict:
#     """
#     COMPLETE VBA 'GlobalCircunferentialFlaw' parity with ALL corrections:
    
#     VBA Reference Function: GlobalCircunferentialFlaw()
#     Key VBA Lines:
#     - Do While SafetyFactor > 1
#     - [all calculations using current year_i]
#     - year_i = year_i + 1
#     - Loop
#     - Remaining_life = year_i - 2
#     """
    
#     # === VBA EXACT CONSTANTS ===
#     PI = 3.1416  # VBA uses this exact value throughout
#     EPS = 1e-12
    
#     if not thickness_profile_mm:
#         return {"remaining_life_years": 0.0, "safety_factor": 0.0, "maximum_stress_mpa": 0.0}

#     p = params

#     # === VBA INPUT SHEET VALUES (exact mapping) ===
#     Dnom_ext = p.dnom_ext_mm                           # VBA: Worksheets("Input Data").Cells(2, 3) * 25.4
#     t_nom = p.t_nom_mm                                 # VBA: Worksheets("Input Data").Cells(4, 3) * 25.4
#     Dint = Dnom_ext - 2.0 * t_nom                      # VBA: Dint = Dnom_ext - 2 * t_nom

#     Lost = p.lost_mm                                   # VBA: Worksheets("Input Data").Cells(6, 3)
#     print("Lost:", Lost)
#     tr = t_nom - Lost                                  # VBA: tr = t_nom - Lost

#     if tr <= 0:
#         return {"remaining_life_years": 0.0, "safety_factor": 0.0, "maximum_stress_mpa": 0.0}

#     # === VBA LOAD CONVERSIONS (exact formulas) ===
#     f = p.axial_tension_kips * 4.4482216 * 1000.0                    # VBA: f = Worksheets("Input Data").Cells(18, 3) * 4.4482216 * 1000 'N
#     M_x = p.bending_mx_ft_kips * 1.35582 * 1000.0 * 1000.0         # VBA: M_x = Worksheets("Input Data").Cells(19, 3) * 1.35582 * 1000 * 1000 'N-mm
#     M_y = p.bending_my_ft_kips * 1.35582 * 1000.0 * 1000.0         # VBA: M_y = Worksheets("Input Data").Cells(20, 3) * 1.35582 * 1000 * 1000 'N-mm
#     print("f, Mx, My:", p.axial_tension_kips, p.bending_mx_ft_kips, p.bending_my_ft_kips)
#     # === VBA MATERIAL PROPERTIES ===
#     Allowable_stress = p.allowable_stress_pa                        # VBA: Worksheets("Input Data").Cells(10, 3) * 6894.76 'Pa
#     RSFa = max(EPS, p.rsfa)                                        # VBA: Worksheets("Input Data").Cells(22, 3)
#     RSFi = RSFa                                                    # VBA: RSFi = RSFa 'It is
#     Ec = p.ec                                                      # VBA: Worksheets("Input Data").Cells(23, 3)
#     print("Allowable, RSFa, Ec:", p.allowable_stress_pa, RSFa, Ec)
#     # === VBA PRESSURE ===
#     # VBA: Psl = WorksheetFunction.Max(DesignPressure, DesignPressure) 'Pa
#     DesignPressure = p.design_pressure_pa                          # VBA: Worksheets("Input Data").Cells(9, 3) * 6894.76 'Pa
#     Psl = max(DesignPressure, DesignPressure)  # VBA does this redundant max()
#     print("DesignPressure, Psl:", DesignPressure, Psl)
#     # === VBA GEOMETRY ===
#     tetha = p.theta_deg                                            # VBA: Worksheets("Input Data").Cells(21, 3) ' it is actually 2 x tetha
#     Groove_depth = p.groove_depth_mm                               # VBA: Worksheets("Input Data").Cells(12, 3)
#     print("Theta, Groove_depth:", tetha, Groove_depth)
#     # === VBA CORROSION RATES ===
#     Corro_rate = p.corrosion_rate_mm_per_yr                        # VBA: Worksheets("Input Data").Cells(7, 3) 'mm/yr
#     Corro_rate_ml = p.corrosion_rate_ml_mm_per_yr                  # VBA: Worksheets("Input Data").Cells(8, 3) 'mm/yr

#     # === VBA MINIMUM THICKNESS ===
#     # VBA: tmm = Application.WorksheetFunction.Small(Worksheets("Circ. Flaw").Range("B20:B500"), 1) 'mm
#     tmm = tmm_override_mm if tmm_override_mm is not None else min(thickness_profile_mm) #Should be minimum thickness out of minimum per row in window 
#     print("tmm:", tmm)
#     # === VBA LOOP INITIALIZATION ===
#     # VBA exact initialization:
#     # aux_row = 1
#     # SafetyFactor = 2
#     # year_i = 0
#     SafetyFactor = 2.0                                            # VBA: SafetyFactor = 2
#     year_i = 0                                                    # VBA: year_i = 0
    
#     years_cap = int(getattr(p, "years_max", 60))
#     if years_cap <= 0:
#         years_cap = 60

#     # Variables to track for output
#     last_sigma_max = 0.0
#     last_SF = SafetyFactor
#     last_sigma_circ = 0.0

#     # === VBA EXACT LOOP STRUCTURE ===
#     # VBA: Do While SafetyFactor > 1
#     while SafetyFactor > 1.0:
        
#         # Prevent infinite loops
#         if year_i > years_cap:
#             break
        
#         # === VBA CALCULATIONS IN EXACT ORDER ===
        
#         # VBA: FCAml = Corro_rate_ml * year_i
#         FCAml = Corro_rate_ml * year_i
        
#         # VBA: tc = tr - Corro_rate * year_i
#         tc = tr - Corro_rate * year_i
        
#         # VBA: early exit check
#         if tc <= 0:
#             break
        
#         # VBA: Din_corr = Dint + 2 * (Lost + Corro_rate * year_i)
#         Din_corr = Dint + 2.0 * (Lost + Corro_rate * year_i)
        
#         # VBA: Df = Dnom_ext - 2 * (tmm - FCAml)
#         Df = Dnom_ext - 2.0 * (tmm - FCAml)
        
#         # VBA: c_GrooveLength = 3.1416 / 180 * tetha * Df / (2)
#         c_GrooveLength = PI / 180.0 * tetha * Df / 2.0
        
#         # VBA: Rt = (tmm - FCAml) / tc
#         Rt = (tmm - FCAml) / tc
        
#         # VBA: DesignPressure = Worksheets("Input Data").Cells(9, 3) * 6894.76 'Pa
#         # (already set above)
        
#         # VBA: Ai = (tetha / 2) * 3.1416 / 180 * ((Df) ^ 2 - (Din_corr) ^ 2) / 4 'mm2
#         Ai = (tetha / 2.0) * PI / 180.0 * ((Df ** 2) - (Din_corr ** 2)) / 4.0
        
#         # VBA: Aio = 3.1416 / 4 * ((Dnom_ext) ^ 2 - (Din_corr) ^ 2)
#         Aio = PI / 4.0 * ((Dnom_ext ** 2) - (Din_corr ** 2))
        
#         # VBA: lamda_i = 1.285 * c_GrooveLength / (Din_corr * tc) ^ 0.5
#         lamda_i = 1.285 * c_GrooveLength / sqrt(max(Din_corr * tc, EPS))
        
#         # VBA: If lamda_i > 20 Then lamda_i = 20
#         if lamda_i > 20.0:
#             lamda_i = 20.0
        
#         # VBA: Mti = [polynomial]
#         l = lamda_i
#         l2 = l * l
#         Mti = (1.001 - 0.014195 * l + 0.2909 * l2 - 0.09642 * l2 * l + 0.02089 * l2 * l2 
#                - 0.003054 * l2 * l2 * l + 2.957e-4 * l2 * l2 * l2 - 1.8462e-5 * l2 * l2 * l2 * l
#                + 7.1553e-7 * l2 * l2 * l2 * l2 - 1.5631e-8 * l2 * l2 * l2 * l2 * l
#                + 1.4656e-10 * l2 * l2 * l2 * l2 * l2)
        
#         # VBA: RSFi = RSFa 'It is
#         # (already set above)
        
#         # VBA: Sigma_circunferential = Psl / RSFi * (Din_corr / (Dnom_ext - Din_corr)) / (10) ^ 6 'MPa This is based on Stress=P*r/t
#         Sigma_circunferential = (Psl / RSFi) * (Din_corr / max(Dnom_ext - Din_corr, EPS)) / (10.0 ** 6)
        
#         # VBA: If tetha = 180 Then Mct = 1 Else [formula]
#         if abs(tetha - 180.0) < 1e-9:
#             Mct = 1.0
#         else:
#             Mct = ((1.0 + 0.1401 * (lamda_i ** 2) + 0.002046 * (lamda_i ** 4)) / 
#                    (1.0 + 0.09556 * (lamda_i ** 2) + 0.0005024 * (lamda_i ** 4)))
        
#         # VBA: d = Groove_depth + Corro_rate_ml * year_i
#         d = Groove_depth + Corro_rate_ml * year_i
        
#         # VBA: Mcs = (1 - d / (Mct * tc)) / (1 - d / tc)
#         denom_mcs = (1.0 - d / max(tc, EPS))
#         numer_mcs = (1.0 - d / max(Mct * tc, EPS))
#         Mcs = numer_mcs / max(denom_mcs, EPS)
        
#         # VBA: aa = 3.1416 / 4 * (Din_corr) ^ 2
#         aa = PI / 4.0 * (Din_corr ** 2)
        
#         # VBA: Af = tetha / 2 * 3.1416 / (180 * 4) * ((Df) ^ 2 - (Din_corr) ^ 2)
#         Af = (tetha / 2.0) * PI / (180.0 * 4.0) * ((Df ** 2) - (Din_corr ** 2))
        
#         # VBA: Aw = aa + Af
#         Aw = aa + Af
        
#         # VBA: Am = 3.1416 / 4 * ((Dnom_ext) ^ 2 - (Din_corr) ^ 2)
#         Am = PI / 4.0 * ((Dnom_ext ** 2) - (Din_corr ** 2))
        
#         # VBA: y_ = 1 / 12 * Sin(tetha / 2 * 3.1416 / 180) * ((Df) ^ 3 - (Din_corr) ^ 3) / (Am - Af)
#         tetha_half_rad = (tetha / 2.0) * PI / 180.0
#         y_ = (1.0 / 12.0) * sin(tetha_half_rad) * ((Df ** 3) - (Din_corr ** 3)) / max((Am - Af), EPS)
        
#         # VBA: yA = y_ + Dnom_ext / 2
#         yA = y_ + Dnom_ext / 2.0
        
#         # VBA: yB = y_ + Dnom_ext * Cos(tetha / 2 * 3.1416 / 180) / 2
#         yB = y_ + Dnom_ext * cos(tetha_half_rad) / 2.0
        
#         # VBA: R = Df / 2
#         R = Df / 2.0
        
#         # VBA: y_LX = 2 * R * Sin(tetha / 2 * 3.1416 / 180) / (3 * tetha / 2 * 3.1416 / 180) * (1 - d / R + 1 / (2 - d / R))
#         if R > 0.0 and abs(tetha_half_rad) > EPS:
#             y_LX = (2.0 * R * sin(tetha_half_rad) / (3.0 * tetha_half_rad)) * (1.0 - d / R + 1.0 / max(2.0 - d / R, EPS))
#         else:
#             y_LX = 0.0
        
#         # VBA: b = 1 / 12 * Sin(tetha / 2 * 3.1416 / 180) * ((Df) ^ 3 - (Din_corr) ^ 3) / (aa + Af)
#         b = (1.0 / 12.0) * sin(tetha_half_rad) * ((Df ** 3) - (Din_corr ** 3)) / max((aa + Af), EPS)
        
#         # VBA: xA = 0, xB = Dnom_ext * Sin(tetha / 2 * 3.1416 / 180) / 2
#         xA = 0.0
#         xB = Dnom_ext * sin(tetha_half_rad) / 2.0
        
#         # VBA: IX = 3.1416 / 64 * ((Dnom_ext) ^ 4 - (Din_corr) ^ 4)
#         IX = PI / 64.0 * ((Dnom_ext ** 4) - (Din_corr ** 4))
        
#         # VBA: IY = IX
#         IY = IX
        
#         # VBA: ILX calculation (complex formula with exact constants)
#         if R > 0.0:
#             dR_ratio = d / R
#             term1 = (1.0 - 3.0 * dR_ratio / 2.0 + (dR_ratio ** 2) - (d ** 3) / (4.0 * (R ** 3)))
            
#             # VBA uses 3.14159265358979 specifically in this calculation
#             PI_LONG = 3.14159265358979
#             tetha_half_rad_long = (tetha / 2.0) * PI_LONG / 180.0
#             sin_th_long = sin(tetha_half_rad_long)
#             cos_th_long = cos(tetha_half_rad_long)
            
#             ILX = ((R ** 3) * d * (
#                 term1 * (tetha_half_rad_long + sin_th_long * cos_th_long - 2.0 * (sin_th_long ** 2) / max(tetha_half_rad_long, EPS)) +
#                 ((d ** 2) * (sin_th_long ** 2) / (3.0 * (R ** 2) * max(tetha_half_rad_long, EPS) * max(2.0 - dR_ratio, EPS))) *
#                 (1.0 - dR_ratio + (d ** 2) / (6.0 * (R ** 2)))
#             ))
            
#             # VBA: ILY = (R) ^ 3 * d * term1 * (tetha / 2 * 3.1416 / 180 - Sin(tetha / 2 * 3.1416 / 180) * Cos(tetha / 2 * 3.1416 / 180))
#             ILY = (R ** 3) * d * term1 * (tetha_half_rad - sin(tetha_half_rad) * cos(tetha_half_rad))
#         else:
#             ILX = 0.0
#             ILY = 0.0
        
#         # VBA: IY_ = IY - ILY
#         IY_ = IY - ILY
        
#         # VBA: IX_ = IX + Am * (y_) ^ 2 - ILX - Af * (y_LX + y_) ^ 2
#         IX_ = IX + Am * (y_ ** 2) - ILX - Af * ((y_LX + y_) ** 2)
        
#         # VBA: x1A = Mcs / (Ec)
#         x1A = Mcs / max(Ec, EPS)
        
#         # VBA: x2A = Aw / (Am - Af) * Psl / (10) ^ 6
#         x2A = (Aw / max(Am - Af, EPS)) * (Psl / (10.0 ** 6))
        
#         # VBA: x3A = f / (Am - Af)
#         x3A = f / max(Am - Af, EPS)
        
#         # VBA: x4A = yA / IX_ * (f * y_ + (y_ + b) * Psl * Aw / (10) ^ 6 + M_x)
#         x4A = (yA / max(IX_, EPS)) * (f * y_ + (y_ + b) * Psl * Aw / (10.0 ** 6) + M_x)
        
#         # VBA: x5A = xA / IY_ * M_y / (10) ^ 6
#         x5A = (xA / max(IY_, EPS)) * (M_y / (10.0 ** 6))
        
#         # VBA: Sigma_Alim = x1A * (x2A + x3A + x4A + x5A)
#         Sigma_Alim = x1A * (x2A + x3A + x4A + x5A)
        
#         # VBA: Sigma_A_equivalent = ((Sigma_circunferential) ^ 2 - (Sigma_circunferential * Sigma_Alim) + (Sigma_Alim) ^ 2) ^ 0.5
#         def von_mises_equiv(s1: float, s2: float) -> float:
#             val = s1 * s1 - s1 * s2 + s2 * s2
#             return sqrt(max(val, 0.0))
        
#         Sigma_A_equivalent = von_mises_equiv(Sigma_circunferential, Sigma_Alim)
        
#         # VBA: B point calculations (same pattern)
#         x1B = x1A
#         x2B = x2A  
#         x3B = x3A
#         x4B = (yB / max(IX_, EPS)) * (f * y_ + (y_ + b) * Psl * Aw / (10.0 ** 6) + M_x)
#         x5B = (xB / max(IY_, EPS)) * (M_y / (10.0 ** 6))
#         Sigma_Blim = x1B * (x2B + x3B + x4B + x5B)
#         Sigma_B_equivalent = von_mises_equiv(Sigma_circunferential, Sigma_Blim)
        
#         # VBA: Maximum_Stress = WorksheetFunction.Max(Sigma_A_equivalent, Sigma_B_equivalent)
#         Maximum_Stress = max(Sigma_A_equivalent, Sigma_B_equivalent)
        
#         # VBA: AllowableStress_MPa = Allowable_stress / (RSFa * (10) ^ 6)
#         AllowableStress_MPa = Allowable_stress / (RSFa * (10.0 ** 6))
        
#         # VBA: SafetyFactor = AllowableStress_MPa / Maximum_Stress
#         SafetyFactor = AllowableStress_MPa / max(Maximum_Stress, EPS)
        
#         # Store last calculated values
#         last_sigma_max = Maximum_Stress
#         last_SF = SafetyFactor
#         last_sigma_circ = Sigma_circunferential
        
#         # VBA: year_i = year_i + 1 (AFTER all calculations)
#         year_i += 1
        
#         # VBA: Loop (condition checked at start: Do While SafetyFactor > 1)
    
#     # VBA: Remaining_life = year_i - 2
#     remaining_life = float(year_i - 2)
    
#     return {
#         "remaining_life_years": remaining_life,
#         "safety_factor": float(last_SF),
#         "maximum_stress_mpa": float(last_sigma_max),
#         "sigma_circumferential_mpa": float(last_sigma_circ),
#         "final_year": float(year_i),
#         "final_tc": float(tc) if 'tc' in locals() else 0.0,
#     }


"""Global mode analysis functions (VBA GlobalExternalPressure, GlobalInternalPressure, etc.)."""

from typing import Dict, List, Optional
from math import sin, cos, sqrt, pi
from .constants import PSI_TO_PA, PA_TO_PSI, MM_PER_IN
from .data_structures import InternalPressureParams, ExternalPressureParams, CircFlawParams, InternalPressureWindowResult, IPSubsectionResult, IPYearSummary, ExternalPressureWindowResult,CircFlawWindowResult
from .debug_utils import debug_print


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

# def global_internal_pressure_analysis_detailed(params: InternalPressureParams,
#                                               thickness_profile_mm: List[float],
#                                               tmm_override_mm: Optional[float] = None) -> InternalPressureWindowResult:
#     """
#     Enhanced version that returns complete window results with subsection details.
#     """
#     from .data_structures import IPSubsectionResult, IPYearSummary
    
#     N = len(thickness_profile_mm)
#     if N < 3:
#         return InternalPressureWindowResult(
#             window_num=0, position_mm=0, remaining_life=0,
#             rsf_min=0, mawp_psi=0, rsfa_limit=0, lambda_max=0,
#             tr=0, loss=0, estimated_corr_rate=0
#         )
    
#     p = params
#     tmm = tmm_override_mm if tmm_override_mm is not None else min(thickness_profile_mm)
    
#     valid_vals = [t for t in thickness_profile_mm if t > 0 and t <= 2*p.t_nom_mm]
#     avg_lml_wt = sum(valid_vals) / len(valid_vals) if valid_vals else p.t_nom_mm
    
#     trd = p.t_nom_mm - p.lost_mm
    
#     year_summaries = []
#     subsection_results = []
    
#     design_psi_input = p.inter_design_pressure_pa * PA_TO_PSI
    
#     for year in range(0, max(0, int(p.years_max)) + 1):
#         fca = p.corrosion_rate_mm_per_yr * year
#         fca_ml = p.corrosion_rate_ml_mm_per_yr * year
#         tc = trd - fca
        
#         if tc <= 0:
#             break
        
#         di = p.dnom_int_mm + 2.0 * (p.lost_mm + fca)
#         mawp_psi = 0.8 * p.sy_pa * 2.0 * tc / (di * PSI_TO_PA)
        
#         if design_psi_input < mawp_psi and mawp_psi > 0:
#             rsfa_limit = design_psi_input * p.rsfa / mawp_psi
#         else:
#             rsfa_limit = p.rsfa
        
#         rt = (tmm - fca_ml) / tc if tc > 0 else 0
#         lim_flaw_check = (tmm - fca_ml) / p.t_min_req_mm if p.t_min_req_mm > 0 else 0
#         flag = "OK" if lim_flaw_check >= 1 else "Not OK"
        
#         rsfmin = 2.0
#         lamda_max = 0.0
#         wall_red = p.corrosion_rate_mm_per_yr * year
        
#         # Store subsection calculations
#         for k in range(2, N):  # VBA uses 2 to N-1
#             num_subsec = min(k - 1, N - k)
            
#             for I in range(1, num_subsec + 1):
#                 si = I * p.s_long_grid_mm
#                 ti = thickness_profile_mm[I - 1] - wall_red if I > 0 else avg_lml_wt - wall_red
                
#                 # Calculate positions
#                 ssi = thickness_profile_mm[k - 1] * p.s_long_grid_mm - si - p.s_long_grid_mm if k > 0 else 0
#                 sei = thickness_profile_mm[k - 1] * p.s_long_grid_mm + si - p.s_long_grid_mm if k > 0 else 0
                
#                 lam = 1.285 * 2.0 * si / sqrt(max(di * tc, 1e-12))
#                 if lam > lamda_max:
#                     lamda_max = lam
                
#                 # Area calculations
#                 area_j = 0.0
#                 area_0 = 0.0
#                 for j in range(k - I, k + I):
#                     if 0 <= j < N - 1 and j + 1 < N:
#                         t1 = thickness_profile_mm[j] - wall_red
#                         t2 = thickness_profile_mm[j + 1] - wall_red
                        
#                         if t1 <= 0:
#                             t1 = avg_lml_wt - wall_red
#                         if t2 <= 0:
#                             t2 = avg_lml_wt - wall_red
                        
#                         t1 = max(0.001, t1)
#                         t2 = max(0.001, t2)
                        
#                         area_j += (t1 + t2) * p.s_long_grid_mm * 0.5
#                         area_0 += p.s_long_grid_mm * p.t_nom_mm
                
#                 area_i = area_0 - area_j
#                 mti = _poly_mti(lam)
#                 denom = 1.0 - (area_i / max(mti * area_0, 1e-16))
#                 rsfi = 0.0 if denom <= 0 else (1.0 - area_i / max(area_0, 1e-16)) / denom
                
#                 if rsfi < rsfmin:
#                     rsfmin = rsfi
                
#                 mawpi = 0.8 * p.sy_pa * 2.0 * tc / (di * PSI_TO_PA)
#                 rsfr = (design_psi_input * p.rsfa / mawpi) if mawpi > 0 else p.rsfa
                
#                 # Store subsection result
#                 subsection_results.append(IPSubsectionResult(
#                     i=I,
#                     ssi=ssi,
#                     sei=sei,
#                     si_2=2 * si,
#                     lamda_i=lam,
#                     ref_point_start=k - I,
#                     ref_point_end=k + I,
#                     area_j=area_j,
#                     area_0=area_0,
#                     area_i=area_i,
#                     di=di,
#                     mti=mti,
#                     rsfi=rsfi,
#                     ti=ti,
#                     mawpi=mawpi,
#                     reference_point_num=k,
#                     year=year,
#                     fca=fca,
#                     fca_ml=fca_ml,
#                     rt=rt,
#                     flag=flag,
#                     lim_flaw_check=lim_flaw_check,
#                     tc=tc,
#                     rsfr=rsfr
#                 ))
        
#         # Store year summary
#         year_summaries.append(IPYearSummary(
#             year=year,
#             rsf_min=rsfmin,
#             lambda_max=lamda_max,
#             rsf_rsfa_ratio=rsfmin / p.rsfa if p.rsfa > 0 else 0,
#             rsf_rsfa_limit_ratio=rsfmin / rsfa_limit if rsfa_limit > 0 else 0,
#             rsfa_limit=rsfa_limit,
#             mawp=mawp_psi
#         ))
        
#         if rsfmin <= rsfa_limit:
#             break
    
#     remaining_life = max(0, year - 1) if year > 0 else 0
    
#     # Note: estimated_corr_rate will be calculated in mode_runners.py
#     return InternalPressureWindowResult(
#         window_num=0,  # Will be set in mode_runners
#         position_mm=0,  # Will be set in mode_runners
#         remaining_life=remaining_life,
#         rsf_min=rsfmin,
#         mawp_psi=mawp_psi,
#         rsfa_limit=rsfa_limit,
#         lambda_max=lamda_max,
#         tr=0,  # Will be set in mode_runners
#         loss=p.lost_mm,
#         estimated_corr_rate=0,  # Will be set in mode_runners
#         year_summaries=year_summaries,
#         subsection_results=subsection_results,
#         axial_profile=thickness_profile_mm,
#         circum_profile=[]  # Will be set in mode_runners
#     )


# def global_internal_pressure_analysis_detailed(params: InternalPressureParams,
#                                               thickness_profile_mm: List[float],
#                                               tmm_override_mm: Optional[float] = None) -> InternalPressureWindowResult:
#     """
#     Enhanced version that returns complete window results with subsection details.
#     """
#     from .data_structures import IPSubsectionResult, IPYearSummary
    
#     N = len(thickness_profile_mm)
#     if N < 3:
#         return InternalPressureWindowResult(
#             window_num=0, position_mm=0, remaining_life=0,
#             rsf_min=0, mawp_psi=0, rsfa_limit=0, lambda_max=0,
#             tr=0, loss=0, estimated_corr_rate=0
#         )
    
#     p = params
#     tmm = tmm_override_mm if tmm_override_mm is not None else min(thickness_profile_mm)
    
#     valid_vals = [t for t in thickness_profile_mm if t > 0 and t <= 2*p.t_nom_mm]
#     avg_lml_wt = sum(valid_vals) / len(valid_vals) if valid_vals else p.t_nom_mm
    
#     trd = p.t_nom_mm - p.lost_mm
    
#     year_summaries = []
#     subsection_results = []  # Store ONLY critical year's subsections
#     critical_year_subsections = []  # Temporary storage
    
#     design_psi_input = p.inter_design_pressure_pa * PA_TO_PSI
    
#     for year in range(0, max(0, int(p.years_max)) + 1):
#         fca = p.corrosion_rate_mm_per_yr * year
#         fca_ml = p.corrosion_rate_ml_mm_per_yr * year
#         tc = trd - fca
        
#         if tc <= 0:
#             break
        
#         di = p.dnom_int_mm + 2.0 * (p.lost_mm + fca)
#         mawp_psi = 0.8 * p.sy_pa * 2.0 * tc / (di * PSI_TO_PA)
        
#         if design_psi_input < mawp_psi and mawp_psi > 0:
#             rsfa_limit = design_psi_input * p.rsfa / mawp_psi
#         else:
#             rsfa_limit = p.rsfa
        
#         rt = (tmm - fca_ml) / tc if tc > 0 else 0
#         lim_flaw_check = (tmm - fca_ml) / p.t_min_req_mm if p.t_min_req_mm > 0 else 0
#         flag = "OK" if lim_flaw_check >= 1 else "Not OK"
        
#         rsfmin = 2.0
#         lamda_max = 0.0
#         wall_red = p.corrosion_rate_mm_per_yr * year
        
#         # Clear temporary storage for this year
#         current_year_subsections = []
        
#         # Store subsection calculations for THIS YEAR ONLY
#         for k in range(2, N):  # VBA uses 2 to N-1
#             num_subsec = min(k - 1, N - k)
            
#             for I in range(1, num_subsec + 1):
#                 si = I * p.s_long_grid_mm
#                 ti = thickness_profile_mm[I - 1] - wall_red if I > 0 else avg_lml_wt - wall_red
                
#                 # Calculate positions
#                 ssi = thickness_profile_mm[k - 1] * p.s_long_grid_mm - si - p.s_long_grid_mm if k > 0 else 0
#                 sei = thickness_profile_mm[k - 1] * p.s_long_grid_mm + si - p.s_long_grid_mm if k > 0 else 0
                
#                 lam = 1.285 * 2.0 * si / sqrt(max(di * tc, 1e-12))
#                 if lam > lamda_max:
#                     lamda_max = lam
                
#                 # Area calculations
#                 area_j = 0.0
#                 area_0 = 0.0
#                 for j in range(k - I, k + I):
#                     if 0 <= j < N - 1 and j + 1 < N:
#                         t1 = thickness_profile_mm[j] - wall_red
#                         t2 = thickness_profile_mm[j + 1] - wall_red
                        
#                         if t1 <= 0:
#                             t1 = avg_lml_wt - wall_red
#                         if t2 <= 0:
#                             t2 = avg_lml_wt - wall_red
                        
#                         t1 = max(0.001, t1)
#                         t2 = max(0.001, t2)
                        
#                         area_j += (t1 + t2) * p.s_long_grid_mm * 0.5
#                         area_0 += p.s_long_grid_mm * p.t_nom_mm
                
#                 area_i = area_0 - area_j
#                 mti = _poly_mti(lam)
#                 denom = 1.0 - (area_i / max(mti * area_0, 1e-16))
#                 rsfi = 0.0 if denom <= 0 else (1.0 - area_i / max(area_0, 1e-16)) / denom
                
#                 if rsfi < rsfmin:
#                     rsfmin = rsfi
                
#                 mawpi = 0.8 * p.sy_pa * 2.0 * tc / (di * PSI_TO_PA)
#                 rsfr = (design_psi_input * p.rsfa / mawpi) if mawpi > 0 else p.rsfa
                
#                 # Store subsection result for current year
#                 current_year_subsections.append(IPSubsectionResult(
#                     i=I,
#                     ssi=ssi,
#                     sei=sei,
#                     si_2=2 * si,
#                     lamda_i=lam,
#                     ref_point_start=k - I,
#                     ref_point_end=k + I,
#                     area_j=area_j,
#                     area_0=area_0,
#                     area_i=area_i,
#                     di=di,
#                     mti=mti,
#                     rsfi=rsfi,
#                     ti=ti,
#                     mawpi=mawpi,
#                     reference_point_num=k,
#                     year=year,
#                     fca=fca,
#                     fca_ml=fca_ml,
#                     rt=rt,
#                     flag=flag,
#                     lim_flaw_check=lim_flaw_check,
#                     tc=tc,
#                     rsfr=rsfr
#                 ))
        
#         # Store year summary
#         year_summaries.append(IPYearSummary(
#             year=year,
#             rsf_min=rsfmin,
#             lambda_max=lamda_max,
#             rsf_rsfa_ratio=rsfmin / p.rsfa if p.rsfa > 0 else 0,
#             rsf_rsfa_limit_ratio=rsfmin / rsfa_limit if rsfa_limit > 0 else 0,
#             rsfa_limit=rsfa_limit,
#             mawp=mawp_psi
#         ))
        
#         # If this is the critical year (failure), store its subsections
#         if rsfmin <= rsfa_limit:
#             subsection_results = current_year_subsections[:100]  # Limit to 100 rows max
#             break
        
#         # Keep subsections from last valid year
#         critical_year_subsections = current_year_subsections[:100]  # Limit to 100 rows
    
#     # If we finished without failure, use the last year's subsections
#     if not subsection_results and critical_year_subsections:
#         subsection_results = critical_year_subsections
    
#     remaining_life = max(0, year - 1) if year > 0 else 0
    
#     return InternalPressureWindowResult(
#         window_num=0,
#         position_mm=0,
#         remaining_life=remaining_life,
#         rsf_min=rsfmin,
#         mawp_psi=mawp_psi,
#         rsfa_limit=rsfa_limit,
#         lambda_max=lamda_max,
#         tr=0,
#         loss=p.lost_mm,
#         estimated_corr_rate=0,
#         year_summaries=year_summaries,
#         subsection_results=subsection_results,  # Only critical year, limited to 100 rows
#         axial_profile=thickness_profile_mm,
#         circum_profile=[]
#     )

# def global_internal_pressure_analysis_detailed(params: InternalPressureParams,
#                                               thickness_profile_mm: List[float],
#                                               tmm_override_mm: Optional[float] = None) -> InternalPressureWindowResult:
#     """
#     Enhanced version that returns complete window results with subsection details.
#     Fully compatible with VBA GlobalInternalPressure() implementation.
#     """
#     from .data_structures import IPSubsectionResult, IPYearSummary
#     from math import sqrt
    
#     N = len(thickness_profile_mm)
#     if N < 3:
#         return InternalPressureWindowResult(
#             window_num=0, position_mm=0, remaining_life=0,
#             rsf_min=0, mawp_psi=0, rsfa_limit=0, lambda_max=0,
#             tr=0, loss=0, estimated_corr_rate=0
#         )
    
#     p = params
#     tmm = tmm_override_mm if tmm_override_mm is not None else min(thickness_profile_mm)
    
#     # Calculate average LML WT for fallback
#     valid_vals = [t for t in thickness_profile_mm if t > 0]
#     avg_lml_wt = sum(valid_vals) / len(valid_vals) if valid_vals else p.t_nom_mm
    
#     trd = p.t_nom_mm - p.lost_mm
    
#     year_summaries = []
#     subsection_results = []
#     critical_year_subsections = []
    
#     # Convert to PSI for VBA compatibility
#     design_psi_input = p.inter_design_pressure_pa * PA_TO_PSI
    
#     # Initialize tracking variables
#     final_year = 0
#     final_rsfmin = 2.0
#     final_mawp_psi = 0.0
#     final_rsfa_limit = p.rsfa
#     final_lambda_max = 0.0
    
#     # Initialize rsfa_limit ONCE - this persists across years
#     rsfa_limit = p.rsfa
    
#     for year in range(0, 31):  # VBA: For year_i = 0 To 30
#         fca = p.corrosion_rate_mm_per_yr * year
#         fca_ml = p.corrosion_rate_ml_mm_per_yr * year
#         tc = trd - fca
        
#         if tc <= 0:
#             break
        
#         di = p.dnom_int_mm + 2.0 * (p.lost_mm + fca)
        
#         # Calculate MAWP for this year
#         mawp_psi = 0.8 * p.sy_pa * 2.0 * tc / (di * PSI_TO_PA)
        
#         # DON'T reset rsfa_limit here - it persists from previous years
        
#         rt = (tmm - fca_ml) / tc if tc > 0 else 0
#         lim_flaw_check = (tmm - fca_ml) / p.t_min_req_mm if p.t_min_req_mm > 0 else 0
#         flag = "OK" if lim_flaw_check >= 1 else "Not OK"
        
#         rsfmin = 2.0
#         lamda_max = 0.0
#         wall_red = p.corrosion_rate_mm_per_yr * year
        
#         current_year_subsections = []
        
#         # VBA: For k = 2 To Num_Points - 1
#         for k in range(2, N):  # Python: 2 to N-1
#             num_subsec = min(k - 1, N - k)
            
#             # VBA: For I = 1 To Num_subsection
#             for I in range(1, num_subsec + 1):
#                 si = I * p.s_long_grid_mm
                
#                 # Get thickness at point I-1 (VBA uses 1-based indexing)
#                 ti = thickness_profile_mm[I - 1] - wall_red if (I - 1) < len(thickness_profile_mm) else avg_lml_wt - wall_red
                
#                 # Calculate positions correctly
#                 position_k = k * p.s_long_grid_mm
#                 ssi = position_k - si - p.s_long_grid_mm
#                 sei = position_k + si - p.s_long_grid_mm
                
#                 lam = 1.285 * 2.0 * si / sqrt(max(di * tc, 1e-12))
                
#                 if lam > lamda_max:
#                     lamda_max = lam
                
#                 # Area calculations
#                 area_j = 0.0
#                 area_0 = 0.0
                
#                 # VBA: For j = Reference_point_num - I To Reference_point_num + I - 1
#                 for j in range(k - I, k + I):  # This gives k-I to k+I-1
#                     if 0 <= j < N - 1 and (j + 1) < N:
#                         # Get thicknesses at j and j+1
#                         t1 = thickness_profile_mm[j] if j < len(thickness_profile_mm) else 0
#                         t2 = thickness_profile_mm[j + 1] if (j + 1) < len(thickness_profile_mm) else 0
                        
#                         # Apply wall reduction
#                         t1 = t1 - wall_red
#                         t2 = t2 - wall_red
                        
#                         # Handle zero/negative values (use average as fallback)
#                         if t1 <= 0:
#                             t1 = avg_lml_wt - wall_red
#                         if t2 <= 0:
#                             t2 = avg_lml_wt - wall_red
                        
#                         # Ensure minimum positive value
#                         t1 = max(0.001, t1)
#                         t2 = max(0.001, t2)
                        
#                         area_j += (t1 + t2) * p.s_long_grid_mm * 0.5
#                         area_0 += p.s_long_grid_mm * p.t_nom_mm
                
#                 area_i = area_0 - area_j
                
#                 # Calculate Mti using polynomial
#                 mti = _poly_mti(lam)
                
#                 # Calculate RSFi
#                 denom = 1.0 - (area_i / max(mti * area_0, 1e-16))
#                 rsfi = 0.0 if denom <= 0 else (1.0 - area_i / max(area_0, 1e-16)) / denom
                
#                 if rsfi < rsfmin:
#                     rsfmin = rsfi
                
#                 # Calculate MAWPi (should be same as mawp_psi for this year)
#                 mawpi = 0.8 * p.sy_pa * 2.0 * tc / (di * PSI_TO_PA)
                
#                 # Calculate RSFr
#                 rsfr = (design_psi_input * p.rsfa / mawpi) if mawpi > 0 else p.rsfa
                
#                 # Update RSFa_limit ONLY when condition is met - and it persists!
#                 # VBA: If Inter_Design_Pressure / 6894.76 < MAWPi Then RSFa_limit = RSFr
#                 if design_psi_input < mawpi:
#                     rsfa_limit = rsfr
                
#                 # Store subsection result for current year
#                 current_year_subsections.append(IPSubsectionResult(
#                     i=I,
#                     ssi=ssi,
#                     sei=sei,
#                     si_2=2 * si,
#                     lamda_i=lam,
#                     ref_point_start=k - I,
#                     ref_point_end=k + I,
#                     area_j=area_j,
#                     area_0=area_0,
#                     area_i=area_i,
#                     di=di,
#                     mti=mti,
#                     rsfi=rsfi,
#                     ti=ti,
#                     mawpi=mawpi,
#                     reference_point_num=k,
#                     year=year,
#                     fca=fca,
#                     fca_ml=fca_ml,
#                     rt=rt,
#                     flag=flag,
#                     lim_flaw_check=lim_flaw_check,
#                     tc=tc,
#                     rsfr=rsfr
#                 ))
        
#         # Store year summary
#         year_summaries.append(IPYearSummary(
#             year=year,
#             rsf_min=rsfmin,
#             lambda_max=lamda_max,
#             rsf_rsfa_ratio=rsfmin / p.rsfa if p.rsfa > 0 else 0,
#             rsf_rsfa_limit_ratio=rsfmin / rsfa_limit if rsfa_limit > 0 else 0,
#             rsfa_limit=rsfa_limit,
#             mawp=mawp_psi
#         ))
        
#         # Update final values
#         final_year = year
#         final_rsfmin = rsfmin
#         final_mawp_psi = mawp_psi
#         final_rsfa_limit = rsfa_limit
#         final_lambda_max = lamda_max
        
#         # Check exit condition (VBA: If RSFmin <= RSFa_limit Then Exit For)
#         if rsfmin <= rsfa_limit:
#             subsection_results = current_year_subsections[:100]
#             break
        
#         # Keep subsections from last valid year
#         critical_year_subsections = current_year_subsections[:100]
    
#     # If we finished without failure, use the last year's subsections
#     if not subsection_results and critical_year_subsections:
#         subsection_results = critical_year_subsections
    
#     # Calculate remaining life (VBA: Remaining_life = year_i - 1)
#     # If the loop exited due to failure (rsfmin <= rsfa_limit), then year is the failing year
#     # Otherwise, if loop completed, final_year will be 30
#     if rsfmin <= rsfa_limit:
#         remaining_life = max(0, final_year - 1)
#     else:
#         remaining_life = final_year  # If no failure, return the last year tested (30)
    
#     return InternalPressureWindowResult(
#         window_num=0,
#         position_mm=0,
#         remaining_life=remaining_life,
#         rsf_min=final_rsfmin,
#         mawp_psi=final_mawp_psi,
#         rsfa_limit=final_rsfa_limit,
#         lambda_max=final_lambda_max,
#         tr=0,
#         loss=p.lost_mm,
#         estimated_corr_rate=0,
#         year_summaries=year_summaries,
#         subsection_results=subsection_results,
#         axial_profile=thickness_profile_mm,
#         circum_profile=[]
#     )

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
    # print(f"Design Pressure (Pa): {p.inter_design_pressure_pa}")
    design_psi_input = p.inter_design_pressure_pa * PA_TO_PSI
    
    # Initialize tracking variables
    final_year = 0
    final_rsfmin = 2.0
    final_mawp_psi = 0.0
    final_rsfa_limit = 0.0
    final_lambda_max = 0.0
    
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
    # VBA: Remaining_life = year_i - 1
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
        except:
            yscp = a
        
        try:
            pcp = Yap * (a - f) / (C + Yap * (b - G))
        except:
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
        
        # if tc <= 0:
        #     break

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
        
        # if tc <= 0:
        #     raise ValueError(f"Invalid corroded thickness tc={tc:.3f} mm (must be > 0)")
        
        # if d >= tc * 0.99:  # Allow small tolerance
        #     raise ValueError(
        #         f"Flaw depth d={d:.3f} mm is too close to wall thickness tc={tc:.3f} mm. "
        #         f"This indicates extreme corrosion beyond analysis limits."
        #     )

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
    
    # VBA: Remaining_life = year_i - 2
    # remaining_life = float(year_i - 2)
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

# def _poly_mti(lam: float) -> float:
#     """VBA Mti polynomial calculation."""
#     l = lam
#     l2 = l * l
#     result = (
#         1.001 - 0.014195*l + 0.2909*l2 - 0.09642*l2*l + 0.02089*l2*l2
#         - 0.003054*l2*l2*l + 2.957e-4*l2*l2*l2 - 1.8462e-5*l2*l2*l2*l
#         + 7.1553e-7*l2*l2*l2*l2 - 1.5631e-8*l2*l2*l2*l2*l
#         + 1.4656e-10*l2*l2*l2*l2*l2
#     )
#     return result

# def global_internal_pressure_analysis(params: InternalPressureParams,
#                                      thickness_profile_mm: List[float],
#                                      tmm_override_mm: Optional[float] = None) -> Dict:
#     """
#     VBA GlobalInternalPressure equivalent.
#     Receives AXIAL profile (column minima from window).
#     """
    
#     # debug_print("GLOBAL_IP", "Starting global internal pressure analysis")
#     # debug_print("IP_CHECK", f"Using pressure: {params.inter_design_pressure_pa * PA_TO_PSI:.1f} psi")
#     # debug_print("IP_CHECK", f"RSFa: {params.rsfa:.3f}, Years max: {params.years_max}")

#     N = len(thickness_profile_mm)
#     if N < 3:
#         debug_print("GLOBAL_IP", "Profile too short", N)
#         return {"remaining_life_years": 0.0, "rsf_min": 0.0, "mawp_psi": 0.0, "rsfa_limit": 0.0}
    
#     p = params
#     tmm = tmm_override_mm if tmm_override_mm is not None else min(thickness_profile_mm)
    
#     # VBA: Calculate average for zero-handling
#     valid_vals = [t for t in thickness_profile_mm if t > 0 and t <= 2*p.t_nom_mm]
#     avg_lml_wt = sum(valid_vals) / len(valid_vals) if valid_vals else p.t_nom_mm
    
#     # debug_print("GLOBAL_IP", f"tmm={tmm:.3f}, avg_lml_wt={avg_lml_wt:.3f}")
    
#     trd = p.t_nom_mm - p.lost_mm
#     if trd <= 0:
#         debug_print("GLOBAL_IP", "trd <= 0")
#         return {"remaining_life_years": 0.0, "rsf_min": 0.0, "mawp_psi": 0.0, "rsfa_limit": 0.0}
    
#     design_psi_input = p.inter_design_pressure_pa * PA_TO_PSI
    
#     # VBA yearly loop
#     for year in range(0, max(0, int(p.years_max)) + 1):
#         fca = p.corrosion_rate_mm_per_yr * year
#         tc = trd - fca
#         if tc <= 0:
#             break
        
#         di = p.dnom_int_mm + 2.0 * (p.lost_mm + fca)
#         mawp_psi = 0.8 * p.sy_pa * 2.0 * tc / (di * PSI_TO_PA)
        
#         # VBA RSFa limit calculation
#         if design_psi_input < mawp_psi and mawp_psi > 0:
#             rsfa_limit = design_psi_input * p.rsfa / mawp_psi
#         else:
#             rsfa_limit = p.rsfa
        
#         rsfmin = 2.0
#         lamda_max = 0.0
#         wall_red = p.corrosion_rate_mm_per_yr * year
        
#         # VBA calculation loop
#         for k in range(1, N - 1):
#             num_subsec = min(k, (N - 1) - k)
#             for I in range(1, num_subsec + 1):
#                 Si = I * p.s_long_grid_mm
#                 lam = 1.285 * 2.0 * Si / sqrt(max(di * tc, 1e-12))
#                 if lam > lamda_max:
#                     lamda_max = lam
                
#                 area_j = 0.0
#                 area_0 = 0.0
#                 for j in range(k - I, k + I):
#                     t1 = thickness_profile_mm[j] - wall_red
#                     t2 = thickness_profile_mm[j + 1] - wall_red
                    
#                     # VBA zero-handling
#                     if t1 <= 0:
#                         t1 = avg_lml_wt - wall_red
#                     if t2 <= 0:
#                         t2 = avg_lml_wt - wall_red
                    
#                     t1 = max(0.001, t1)
#                     t2 = max(0.001, t2)
                    
#                     area_j += (t1 + t2) * p.s_long_grid_mm * 0.5
#                     area_0 += p.s_long_grid_mm * p.t_nom_mm
                
#                 area_i = area_0 - area_j
#                 mti = _poly_mti(lam)
#                 denom = 1.0 - (area_i / max(mti * area_0, 1e-16))
#                 rsfi = 0.0 if denom <= 0 else (1.0 - area_i / max(area_0, 1e-16)) / denom
#                 if rsfi < rsfmin:
#                     rsfmin = rsfi
        
#         # debug_print("GLOBAL_IP", f"Year {year}: rsfmin={rsfmin:.4f}, rsfa_limit={rsfa_limit:.4f}, lamda_max={lamda_max:.3f}")
        
#         if rsfmin <= rsfa_limit:
#             return {
#                 "remaining_life_years": float(max(0, year - 1)),
#                 "rsf_min": float(rsfmin),
#                 "mawp_psi": float(mawp_psi),
#                 "lamda_max": float(lamda_max),
#                 "rsfa_limit": float(rsfa_limit)
#             }
    
#     # If we exit the loop without hitting the limit
#     return {
#         "remaining_life_years": float(max(0, p.years_max - 1)),
#         "rsf_min": float(rsfmin if 'rsfmin' in locals() else 0.0),
#         "mawp_psi": float(mawp_psi if 'mawp_psi' in locals() else 0.0),
#         "lamda_max": float(lamda_max if 'lamda_max' in locals() else 0.0),
#         "rsfa_limit": float(rsfa_limit if 'rsfa_limit' in locals() else p.rsfa)
#     }

# def global_external_pressure_analysis(params: ExternalPressureParams,
#                                      thickness_profile_mm: List[float]) -> Dict:
#     """VBA GlobalExternalPressure equivalent - exact replication."""
    
#     N = len(thickness_profile_mm)
#     if N < 2:
#         return {"remaining_life_years": 0.0, "mawpr_psi": 0.0, "safety_factor": 0.0}
    
#     p = params
#     # Convert profile to inches
#     T_in = [max(0.0, (t or 0.0) / MM_PER_IN) for t in thickness_profile_mm]
    
#     # VBA initializes these
#     safety_factor = 2.0  # Start > 1 to enter loop
#     year_i = 0
    
#     def _calculate_allowable_pressure(D_over_t: float, Yap: float) -> float:
#         """VBA collapse pressure calculation."""
#         if D_over_t <= 0.0:
#             return 1e-9
        
#         a = 2.8762 + 0.1067e-5 * Yap + 0.21301e-10 * (Yap ** 2) - 0.53132e-16 * (Yap ** 3)
#         b = 0.026233 + 0.50609e-6 * Yap
#         C = -465.93 + 0.030867 * Yap - 0.10483e-7 * (Yap ** 2) + 0.36989e-13 * (Yap ** 3)
        
#         ba = b / max(a, 1e-12)
        
#         numerator = 46.95e6 * (3.0 * ba / (2.0 + ba)) ** 3
#         denominator = max(1e-12, Yap * (3.0 * ba / (2.0 + ba) - ba) * 
#                          (1.0 - 3.0 * ba / (2.0 + ba)) ** 2)
#         f = numerator / denominator
#         G = f * b / max(a, 1e-12)
        
#         try:
#             discriminant = (a - 2.0) ** 2 + 8.0 * (b + C / max(Yap, 1e-6))
#             yscp = (sqrt(max(0, discriminant)) + (a - 2.0)) / (2.0 * b + 2.0 * C / max(Yap, 1e-6))
#         except:
#             yscp = a
        
#         try:
#             pcp = Yap * (a - f) / (C + Yap * (b - G))
#         except:
#             pcp = yscp * 2
        
#         tcp = (2.0 + ba) / (3.0 * ba)
        
#         yscp = max(yscp, 1.0)
#         pcp = max(pcp, yscp)
#         tcp = max(tcp, pcp)
        
#         if D_over_t <= yscp:
#             return 2.0 * Yap * (D_over_t - 1.0) / (D_over_t ** 2)
#         elif yscp < D_over_t <= pcp:
#             return Yap * (a / D_over_t - b) - C
#         elif pcp < D_over_t <= tcp:
#             return Yap * (f / D_over_t - G)
#         else:
#             return 46.95e6 / (D_over_t * (D_over_t - 1.0) ** 2)
        
#     # VBA: Do While Safety_factor > 1
#     while safety_factor > 1.0:
        
#         # VBA: Wall_thick_reduction = Corro_rate * year_i
#         wall_red = p.corrosion_rate_in_per_yr * year_i
#         ratio_sum = 0.0
        
#         # VBA: For k = 1 To Num_Points - 1
#         for k in range(0, N - 1):  # Python 0-based = VBA 1 to N-1
#             ti = max(0.0, T_in[k] - wall_red)
#             ti_next = max(0.0, T_in[k + 1] - wall_red)
#             ti_sel = min(ti, ti_next)
            
#             if ti_sel <= 0.0:
#                 allowable = 1e-9
#             else:
#                 D_over_t = p.dnom_ext_in / max(ti_sel, 1e-12)
#                 Di = p.dnom_ext_in - 2.0 * ti_sel
                
#                 xs_area = pi / 4.0 * (p.dnom_ext_in ** 2 - Di ** 2)
#                 axial_stress = (p.axial_tension_kips * 1000.0) / max(xs_area, 1e-12)
                
#                 Sy = max(p.sy_psi, 1e-6)
#                 r = axial_stress / Sy
#                 term = max(0.0, 1.0 - 0.75 * (r ** 2))
#                 Yap = (sqrt(term) - 0.5 * r) * Sy
#                 Yap = max(Yap, 1e-6)
                
#                 allowable = _calculate_allowable_pressure(D_over_t, Yap)
            
#             ratio_sum += p.s_long_grid_in / allowable
        
#         # VBA: MAWPr = Total_Length / Ratio_Length_MACollapPressure
#         mawpr_psi = p.total_length_in / max(ratio_sum, 1e-12)
        
#         # VBA: Safety_factor = MAWPr / Actual_Collapse_pressure
#         safety_factor = mawpr_psi / max(p.design_collapse_psi, 1e-12)
        
#         # debug_print("GLOBAL_EP", f"Year {year_i}: SF={safety_factor:.3f}, MAWPr={mawpr_psi:.1f}")
        
#         # VBA: If year_i > 21 Then Exit Do
#         if year_i > 21:
#             break
            
#         # VBA: year_i = year_i + 1 (at end of loop)
#         year_i = year_i + 1
    
#     # VBA: Remaining_life = year_i - 2
#     remaining_life = year_i - 2
    
#     return {
#         "remaining_life_years": float(max(0, remaining_life)),
#         "mawpr_psi": float(mawpr_psi),
#         "safety_factor": float(safety_factor),
#     }




# def global_circumferential_flaw_analysis(params: CircFlawParams,
#                                          thickness_profile_mm: List[float]
#                                          ) -> Dict:
#     """
#     VBA GlobalCircumferentialFlaw equivalent.
#     """
    
#     # Static variable to track if we've initialized the debug file
#     if not hasattr(global_circumferential_flaw_analysis, 'debug_initialized'):
#         import os
#         from datetime import datetime
        
#         debug_dir = "debug_output"
#         if not os.path.exists(debug_dir):
#             os.makedirs(debug_dir)
        
#         timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
#         global_circumferential_flaw_analysis.debug_file = os.path.join(debug_dir, f"cf_detailed_{timestamp}.txt")
#         global_circumferential_flaw_analysis.window_count = 0
        
#         with open(global_circumferential_flaw_analysis.debug_file, 'w') as fh:
#             fh.write("DETAILED CF ANALYSIS DEBUG\n")
#             fh.write("=" * 80 + "\n\n")
        
#         global_circumferential_flaw_analysis.debug_initialized = True
    
#     global_circumferential_flaw_analysis.window_count += 1
#     window_num = global_circumferential_flaw_analysis.window_count
    
#     if window_num <= 10:
#         if not hasattr(global_circumferential_flaw_analysis, f'window_{window_num}_data'):
#             setattr(global_circumferential_flaw_analysis, f'window_{window_num}_data', [])
#         window_data = getattr(global_circumferential_flaw_analysis, f'window_{window_num}_data')
#         window_data.clear() 

#     # VBA exact constants
#     PI = 3.1416
#     EPS = 1e-12
    
#     if not thickness_profile_mm:
#         return {"remaining_life_years": 0.0, "safety_factor": 0.0, "maximum_stress_mpa": 0.0}

#     p = params
    
#     # Log detailed input for first 3 windows
#     if window_num <= 10:
#         with open(global_circumferential_flaw_analysis.debug_file, 'a') as fh:
#             fh.write(f"\n{'='*60}\n")
#             fh.write(f"WINDOW {window_num} DETAILED ANALYSIS\n")
#             fh.write(f"{'='*60}\n")
#             fh.write(f"INPUTS:\n")
#             fh.write(f"  Loss: {p.lost_mm:.3f} mm\n")
#             fh.write(f"  Groove depth: {p.groove_depth_mm:.3f} mm\n")
#             fh.write(f"  Theta: {p.theta_deg:.1f} deg\n")
#             fh.write(f"  Design pressure: {p.design_pressure_pa/1e6:.3f} MPa ({p.design_pressure_pa/6894.76:.1f} psi)\n")
#             fh.write(f"  Tension: {p.axial_tension_kips:.1f} kips\n")
#             fh.write(f"  Bending Mx: {p.bending_mx_ft_kips:.1f} ft-kips\n")
#             fh.write(f"  Bending My: {p.bending_my_ft_kips:.1f} ft-kips\n")
#             fh.write(f"  Allowable stress: {p.allowable_stress_pa/1e6:.1f} MPa ({p.allowable_stress_pa/6894.76:.1f} psi)\n")
#             fh.write(f"  RSFa: {p.rsfa:.3f}\n")
#             fh.write(f"  Ec: {p.ec:.3f}\n")
#             fh.write(f"  Corr rate GML: {p.corrosion_rate_mm_per_yr:.3f} mm/yr\n")
#             fh.write(f"  Corr rate LML: {p.corrosion_rate_ml_mm_per_yr:.3f} mm/yr\n")
#             fh.write(f"  Profile min: {min(thickness_profile_mm):.3f} mm\n")
#             fh.write(f"  Profile first 5: {[f'{t:.2f}' for t in thickness_profile_mm[:5]]}\n")
#             fh.write("\n")
    
#     # VBA input values
#     Dnom_ext = p.dnom_ext_mm
#     t_nom = p.t_nom_mm
#     Dint = Dnom_ext - 2.0 * t_nom
#     Lost = p.lost_mm
#     tr = t_nom - Lost

#     if tr <= 0:
#         return {"remaining_life_years": 0.0, "safety_factor": 0.0, "maximum_stress_mpa": 0.0}

#     # VBA load conversions
#     f = p.axial_tension_kips * 4.4482216 * 1000.0  # N
#     M_x = p.bending_mx_ft_kips * 1.35582 * 1000.0 * 1000.0  # N-mm
#     M_y = p.bending_my_ft_kips * 1.35582 * 1000.0 * 1000.0  # N-mm
    
#     Allowable_stress = p.allowable_stress_pa
#     RSFa = max(EPS, p.rsfa)
#     RSFi = RSFa
#     Ec = p.ec
    
#     DesignPressure = p.design_pressure_pa
#     Psl = max(DesignPressure, DesignPressure)
    
#     tetha = p.theta_deg
#     Groove_depth = p.groove_depth_mm
    
#     Corro_rate = p.corrosion_rate_mm_per_yr
#     Corro_rate_ml = p.corrosion_rate_ml_mm_per_yr

#     tmm = min(thickness_profile_mm)
    
#     if window_num <= 10:
#         with open(global_circumferential_flaw_analysis.debug_file, 'a') as fh:
#             fh.write(f"CALCULATED VALUES:\n")
#             fh.write(f"  Dnom_ext: {Dnom_ext:.3f} mm\n")
#             fh.write(f"  t_nom: {t_nom:.3f} mm\n")
#             fh.write(f"  Dint: {Dint:.3f} mm\n")
#             fh.write(f"  tr: {tr:.3f} mm\n")
#             fh.write(f"  tmm: {tmm:.3f} mm\n")
#             fh.write(f"  Force f: {f:.1f} N ({f/4448.22:.1f} lbf)\n")
#             fh.write(f"  Moment Mx: {M_x:.1f} N-mm\n")
#             fh.write(f"  Moment My: {M_y:.1f} N-mm\n")
#             fh.write(f"  Theta: {tetha:.3f} deg\n")
#             fh.write("\nYEAR-BY-YEAR ANALYSIS:\n")
#             fh.write("-" * 60 + "\n")
    
#     # VBA loop initialization
#     SafetyFactor = 2.0
#     year_i = 0
    
#     years_cap = int(getattr(p, "years_max", 60))
#     if years_cap <= 0:
#         years_cap = 60

#     last_sigma_max = 0.0
#     last_SF = SafetyFactor
#     last_sigma_circ = 0.0

#     # VBA: Do While SafetyFactor > 1
#     while SafetyFactor > 1.0:
        
#         if year_i > years_cap:
#             break
        
#         # VBA calculations in exact order
#         FCAml = Corro_rate_ml * year_i
#         tc = tr - Corro_rate * year_i
        
#         # if tc <= 0:
#         #     break
        
#         Din_corr = Dint + 2.0 * (Lost + Corro_rate * year_i)
#         Df = Dnom_ext - 2.0 * (tmm - FCAml)
#         c_GrooveLength = PI / 180.0 * tetha * Df / 2.0
#         Rt = (tmm - FCAml) / tc
        
#         Ai = (tetha / 2.0) * PI / 180.0 * ((Df ** 2) - (Din_corr ** 2)) / 4.0
#         Aio = PI / 4.0 * ((Dnom_ext ** 2) - (Din_corr ** 2))
        
#         lamda_i = 1.285 * c_GrooveLength / sqrt(Din_corr * tc)
        
#         if lamda_i > 20.0:
#             lamda_i = 20.0
        
#         # VBA Mti polynomial
#         l = lamda_i
#         l2 = l * l
#         Mti = (1.001 - 0.014195 * l + 0.2909 * l2 - 0.09642 * l2 * l + 0.02089 * l2 * l2 
#                - 0.003054 * l2 * l2 * l + 2.957e-4 * l2 * l2 * l2 - 1.8462e-5 * l2 * l2 * l2 * l
#                + 7.1553e-7 * l2 * l2 * l2 * l2 - 1.5631e-8 * l2 * l2 * l2 * l2 * l
#                + 1.4656e-10 * l2 * l2 * l2 * l2 * l2)
        
#         Sigma_circunferential = (Psl / RSFi) * (Din_corr / (Dnom_ext - Din_corr)) / (10.0 ** 6)
        
#         if abs(tetha - 180.0) < 1e-9:
#             Mct = 1.0
#         else:
#             Mct = ((1.0 + 0.1401 * (lamda_i ** 2) + 0.002046 * (lamda_i ** 4)) / 
#                    (1.0 + 0.09556 * (lamda_i ** 2) + 0.0005024 * (lamda_i ** 4)))
        
#         d = Groove_depth + Corro_rate_ml * year_i
        
#         # denom_mcs = (1.0 - d / max(tc, EPS))
#         # numer_mcs = (1.0 - d / max(Mct * tc, EPS))
#         # Mcs = numer_mcs / max(denom_mcs, EPS)
        
#         Mcs = (1 - d / (Mct * tc)) / (1 - d / tc)

#         aa = PI / 4.0 * (Din_corr ** 2)
#         Af = (tetha / 2.0) * PI / (180.0 * 4.0) * ((Df ** 2) - (Din_corr ** 2))
#         Aw = aa + Af
#         Am = PI / 4.0 * ((Dnom_ext ** 2) - (Din_corr ** 2))
        
#         tetha_half_rad = (tetha / 2.0) * PI / 180.0
#         y_ = (1.0 / 12.0) * sin(tetha_half_rad) * ((Df ** 3) - (Din_corr ** 3)) / (Am - Af)
#         yA = y_ + Dnom_ext / 2.0
#         yB = y_ + Dnom_ext * cos(tetha_half_rad) / 2.0
        
#         R = Df / 2.0
        
#         # if R > 0.0 and abs(tetha_half_rad) > EPS:
#         #     y_LX = (2.0 * R * sin(tetha_half_rad) / (3.0 * tetha_half_rad)) * (1.0 - d / R + 1.0 / max(2.0 - d / R, EPS))
#         # else:
#         #     y_LX = 0.0
#         y_LX = (2.0 * R * sin(tetha_half_rad) / (3.0 * tetha_half_rad)) * (1.0 - d / R + 1.0 / (2.0 - d / R))
        
#         b = (1.0 / 12.0) * sin(tetha_half_rad) * ((Df ** 3) - (Din_corr ** 3)) / (aa + Af)
        
#         xA = 0.0
#         xB = Dnom_ext * sin(tetha_half_rad) / 2.0
        
#         IX = PI / 64.0 * ((Dnom_ext ** 4) - (Din_corr ** 4))
#         IY = IX
        
#         ILX = (R) ** 3 * d * ((1 - 3 * d / (2 * R) + (d / R) ** 2 - (d) ** 3 / (4 * (R) ** 3)) * (tetha / 2 * 3.14159265358979 / 180 + sin(tetha / 2 * 3.14159265358979 / 180) * cos(tetha / 2 * 3.14159265358979 / 180) - 2 * (sin(tetha / 2 * 3.14159265358979 / 180)) ** 2 / (tetha / 2 * 3.14159265358979 / 180)) + ((d) ** 2 * (sin(tetha / 2 * 3.14159265358979 / 180)) ** 2 / (3 * (R) ** 2 * (tetha / 2 * 3.14159265358979 / 180) * (2 - d / R))) * (1 - d / R + (d) ** 2 / (6 * (R) ** 2)))


#         ILY = (R) ** 3 * d * (1 - 3 * d / (2 * R) + (d / R) ** 2 - (d) ** 3 / (4 * (R) ** 3)) * (tetha / 2 * 3.1416 / 180 - sin(tetha / 2 * 3.1416 / 180) * cos(tetha / 2 * 3.1416 / 180))


#         IY_ = IY - ILY

#         IX_ = IX + Am * (y_) ** 2 - ILX - Af * (y_LX + y_) ** 2
        
#         x1A = Mcs / (Ec)
#         x2A = Aw / (Am - Af) * Psl / (10) ** 6
#         x3A = f / (Am - Af)

#         x4A = yA / IX_ * (f * y_ + (y_ + b) * Psl * Aw / (10) ** 6 + M_x)

#         x5A = xA / IY_ * M_y / (10) ** 6
        
#         Sigma_Alim = x1A * (x2A + x3A + x4A + x5A)
        
#         def von_mises_equiv(s1: float, s2: float) -> float:
#             val = s1 * s1 - s1 * s2 + s2 * s2
#             return sqrt(max(val, 0.0))
        
#         # Sigma_A_equivalent = von_mises_equiv(Sigma_circunferential, Sigma_Alim)
#         Sigma_A_equivalent = ((Sigma_circunferential) ** 2 - (Sigma_circunferential * Sigma_Alim) + (Sigma_Alim) ** 2) ** 0.5
        
#         # B point calculations
#         x1B = x1A
#         x2B = x2A  
#         x3B = x3A
#         x4B = yB / IX_ * (f * y_ + (y_ + b) * Psl * Aw / (10) ** 6 + M_x)

#         x5B = xB / IY_ * M_y / (10) ** 6
#         Sigma_Blim = x1B * (x2B + x3B + x4B + x5B)
#         # Sigma_B_equivalent = von_mises_equiv(Sigma_circunferential, Sigma_Blim)
#         Sigma_B_equivalent = ((Sigma_circunferential) ** 2 - (Sigma_circunferential * Sigma_Blim) + (Sigma_Blim) ** 2) ** 0.5
        
#         Maximum_Stress = max(Sigma_A_equivalent, Sigma_B_equivalent)
#         AllowableStress_MPa = Allowable_stress / (RSFa * (10.0 ** 6))
#         SafetyFactor = AllowableStress_MPa / Maximum_Stress
        
#         # Detailed logging for first 3 windows, first 5 years
#         if window_num <= 3 and year_i < 5:
#             with open(global_circumferential_flaw_analysis.debug_file, 'a') as fh:
#                 fh.write(f"\nYear {year_i}:\n")
#                 fh.write(f"  tc: {tc:.3f} mm\n")
#                 fh.write(f"  Din_corr: {Din_corr:.3f} mm\n")
#                 fh.write(f"  Df: {Df:.3f} mm\n")
#                 fh.write(f"  lamda_i: {lamda_i:.3f}\n")
#                 fh.write(f"  Mti: {Mti:.4f}\n")
#                 fh.write(f"  Mct: {Mct:.4f}\n")
#                 fh.write(f"  Mcs: {Mcs:.4f}\n")
#                 fh.write(f"  d: {d:.3f} mm\n")
#                 fh.write(f"  Sigma_circ: {Sigma_circunferential:.3f} MPa\n")
#                 fh.write(f"  Components of Sigma_A:\n")
#                 fh.write(f"    x1A (Mcs/Ec): {x1A:.4f}\n")
#                 fh.write(f"    x2A (pressure): {x2A:.4f}\n")
#                 fh.write(f"    x3A (tension): {x3A:.4f}\n")
#                 fh.write(f"    x4A (bending): {x4A:.4f}\n")
#                 fh.write(f"    x5A (My bend): {x5A:.4f}\n")
#                 fh.write(f"  Sigma_Alim: {Sigma_Alim:.3f} MPa\n")
#                 fh.write(f"  Sigma_Blim: {Sigma_Blim:.3f} MPa\n")
#                 fh.write(f"  Sigma_A_equiv: {Sigma_A_equivalent:.3f} MPa\n")
#                 fh.write(f"  Sigma_B_equiv: {Sigma_B_equivalent:.3f} MPa\n")
#                 fh.write(f"  Maximum_Stress: {Maximum_Stress:.3f} MPa\n")
#                 fh.write(f"  AllowableStress: {AllowableStress_MPa:.3f} MPa\n")
#                 fh.write(f"  SafetyFactor: {SafetyFactor:.4f}\n")
        
#         last_sigma_max = Maximum_Stress
#         last_SF = SafetyFactor
#         last_sigma_circ = Sigma_circunferential
        
#         if window_num <= 10:
#             window_data = getattr(global_circumferential_flaw_analysis, f'window_{window_num}_data')
#             window_data.append([
#                 year_i, FCAml, tc, Din_corr, Df, c_GrooveLength,
#                 Rt, Ai, Aio, lamda_i, Maximum_Stress, SafetyFactor, d
#             ])

#         year_i += 1

#     # VBA: Remaining_life = year_i - 2
#     remaining_life = float(year_i - 2)
#     if window_num <= 10:
#         window_data = getattr(global_circumferential_flaw_analysis, f'window_{window_num}_data')
#         with open(global_circumferential_flaw_analysis.debug_file, 'a') as fh:
#             fh.write(f"\n=== WINDOW {window_num} VBA-FORMAT TABLE ===\n")
#             fh.write(f"{'Year':<6} {'FCA':<10} {'tc':<14} {'Din_corr':<14} {'Df':<12} ")
#             fh.write(f"{'c_Length':<14} {'Rt':<12} {'Ai':<14} {'Aio':<14} ")
#             fh.write(f"{'lambda':<12} {'Max_Stress':<14} {'SF':<12} {'d':<12}\n")
#             fh.write("-" * 170 + "\n")
            
#             for row_data in window_data:
#                 fh.write(f"{row_data[0]:<6} ")
#                 fh.write(f"{row_data[1]:<10.3f} ")
#                 fh.write(f"{row_data[2]:<14.8f} ")
#                 fh.write(f"{row_data[3]:<14.8f} ")
#                 fh.write(f"{row_data[4]:<12.3f} ")
#                 fh.write(f"{row_data[5]:<14.6f} ")
#                 fh.write(f"{row_data[6]:<12.8f} ")
#                 fh.write(f"{row_data[7]:<14.6f} ")
#                 fh.write(f"{row_data[8]:<14.5f} ")
#                 fh.write(f"{row_data[9]:<12.8f} ")
#                 fh.write(f"{row_data[10]:<14.7f} ")
#                 fh.write(f"{row_data[11]:<12.8f} ")
#                 fh.write(f"{row_data[12]:<12.6f}\n")
            
#             fh.write("-" * 170 + "\n")
                
    
#     if window_num <= 10:
#         with open(global_circumferential_flaw_analysis.debug_file, 'a') as fh:
#             fh.write(f"\nFINAL RESULT:\n")
#             fh.write(f"  Stopped at year: {year_i}\n")
#             fh.write(f"  Final SF: {last_SF:.4f}\n")
#             fh.write(f"  Remaining life: {remaining_life} years\n")
    

#     return {
#         "remaining_life_years": remaining_life,
#         "safety_factor": float(last_SF),
#         "maximum_stress_mpa": float(last_sigma_max),
#         "sigma_circumferential_mpa": float(last_sigma_circ),
#     }