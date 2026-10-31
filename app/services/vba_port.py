
# from __future__ import annotations
# from dataclasses import dataclass
# from typing import List, Optional, Dict, Tuple, Sequence
# from math import sin, cos, pi, sqrt, isfinite
# import time

# # ---------- Units / constants ----------
# PSI_TO_PA = 6894.76
# PA_TO_PSI = 1.0 / PSI_TO_PA
# MM_PER_IN = 25.4
# PSI_PER_FT_WATER = 0.445          # <<< seawater (0.052*8.55); matches Excel
# PSI_PER_FT_MUD_PER_PPG = 0.052

# # ---------- Helpers ----------
# # ---------- Helpers ----------
# def _vba_parity_profiles_and_tr(
#     grid_mm: Matrix, s_mm: float, c_mm: float, t_nom_mm: float
# ) -> Tuple[List[float], List[float], float, float, float, float, float, float]:
#     # 1) normalize orientation + spacings
#     grid_norm, s_norm, c_norm = _normalize_rows_axial(grid_mm, s_mm, c_mm)
#     nR = len(grid_norm); nC = len(grid_norm[0]) if nR else 0
#     if not nR or not nC:
#         axial_profile = [t_nom_mm]*3
#         circum_profile = [t_nom_mm]*3
#         return axial_profile, circum_profile, t_nom_mm, t_nom_mm, t_nom_mm, t_nom_mm, s_norm, c_norm

    

#     # 2) global min & 3×3 neighborhood
#     min_val = float("inf"); min_pos = (0, 0)
#     for i in range(nR):
#         for j in range(nC):
#             v = grid_norm[i][j]
#             if _finite(v) and v < min_val:
#                 min_val = v; min_pos = (i, j)
#     i0, j0 = min_pos
#     i_lo = max(0, i0 - 1); i_hi = min(nR - 1, i0 + 1)
#     j_lo = max(0, j0 - 1); j_hi = min(nC - 1, j0 + 1)
#     neigh = []
#     for i in range(i_lo, i_hi + 1):
#         for j in range(j_lo, j_hi + 1):
#             v = grid_norm[i][j]
#             if _finite(v):
#                 neigh.append(v)
#     avg_lml_3x3 = (sum(neigh) / len(neigh)) if neigh else (min_val if _finite(min_val) else t_nom_mm)

#     # 3) minima with Excel "blanking" (0 or >2*Nominal are ignored here)
#     hi = 2.0 * t_nom_mm

#     def _row_mins_include_zero(g, hi):
#         out = []
#         for r in g:
#             vals = [x for x in r if _finite(x) and (0.0 <= x <= hi)]
#             out.append(min(vals) if vals else float("nan"))
#         return out

#     def _col_mins_include_zero(g, hi):
#         out = []
#         m = len(g[0])
#         for j in range(m):
#             col = [g[i][j] for i in range(len(g)) if _finite(g[i][j]) and (0.0 <= g[i][j] <= hi)]
#             out.append(min(col) if col else float("nan"))
#         return out

#     def _vba_replace_zeros(seq: List[float], fallback: float) -> List[float]:
#         n = len(seq); out = [float(x) for x in seq]
#         for i in range(n):
#             v = out[i]
#             bad = (not _finite(v)) or (v <= 0.0)  # treat <=0 as blank per VBA
#             if bad:
#                 if i == 0:       out[i] = fallback
#                 elif i == 1:     out[i] = out[i - 1]
#                 elif i == n - 1: out[i] = out[i - 1]
#                 else:            out[i] = min(out[i - 1], out[i - 2])
#         return out

#     axial_raw   = _row_mins_include_zero(grid_norm, hi)
#     circum_raw  = _col_mins_include_zero(grid_norm, hi)

#     axial_profile   = _vba_replace_zeros(axial_raw,  avg_lml_3x3)
#     circum_profile  = _vba_replace_zeros(circum_raw, avg_lml_3x3)

#     # 4) averages & tr
#     def _mean_pos(xs):
#         vals = [x for x in xs if _finite(x)]
#         return sum(vals)/len(vals) if vals else float("nan")

#     avg_cols = _mean_pos(axial_profile)
#     avg_rows = _mean_pos(circum_profile)
#     candidates = [x for x in (avg_cols, avg_rows) if _finite(x)]
#     tr_mm = min(candidates) if candidates else t_nom_mm

#     return axial_profile, circum_profile, tr_mm, avg_rows, avg_cols, avg_lml_3x3, s_norm, c_norm




# # --- Orientation: make sure rows=axial, cols=circ ----------------------
# def _normalize_rows_axial(
#     grid: List[List[Optional[float]]],
#     s_mm: float,
#     c_mm: float,
# ) -> tuple[List[List[Optional[float]]], float, float]:
#     """If grid looks like the Excel layout (≈64 rows=circ, many cols=axial),
#     transpose to rows=axial and swap s,c so the engine stays consistent."""
#     rows = len(grid)
#     cols = len(grid[0]) if rows else 0
#     if rows and cols and rows <= 70 and cols > rows:
#         grid_T = [list(col) for col in zip(*grid)]
#         return grid_T, c_mm, s_mm  # swap spacings when we transpose
#     return grid, s_mm, c_mm


# # --- Cleaning: impossible values -> None (don’t skew minima) -----------
# def _clean_grid_values(grid: Matrix, t_nom_mm: float) -> Matrix:
#     hi = 2.0 * max(t_nom_mm, 0.0)
#     return [[None if (v is None or v <= 0 or v > hi) else float(v) for v in row] for row in grid]


# # --- Spacing inference (your proposal, with tiny polish) ----------------
# def infer_spacing(
#     provided: Optional[float],
#     positions_mm: Optional[List[float]] = None,
#     alt_angles_deg: Optional[List[float]] = None,
#     inner_diameter_in: Optional[float] = None,
#     n_cols: Optional[int] = None,
# ) -> Optional[float]:
#     """Return a best-guess spacing (mm). Prefers an explicit value, then
#     derives from positions, then from angle bins, then (as a last resort)
#     assumes uniform 360° coverage around the ID with n_cols bins."""
#     if provided is not None and provided > 0:
#         return float(provided)

#     # From positions: mean step (robust to minor jitter)
#     if positions_mm and len(positions_mm) > 1:
#         diffs = [b - a for a, b in zip(positions_mm, positions_mm[1:]) if _finite(a) and _finite(b)]
#         if diffs:
#             return sum(diffs) / len(diffs)

#     # From angles: mean Δθ converted to arc length on the inner diameter
#     if alt_angles_deg and inner_diameter_in:
#         import math
#         R = inner_diameter_in * MM_PER_IN / 2.0
#         dtheta = [b - a for a, b in zip(alt_angles_deg, alt_angles_deg[1:]) if _finite(a) and _finite(b)]
#         if dtheta:
#             mean_rad = (sum(dtheta) / len(dtheta)) * math.pi / 180.0
#             return mean_rad * 2.0 * R  # arc length = Δθ(rad) * radius * 2

#     # Fallback (VBA-parity): uniform bins around full circumference
#     if inner_diameter_in and n_cols:
#         import math
#         return math.pi * inner_diameter_in * MM_PER_IN / max(1, int(n_cols))

#     return None


# def _poly_mti(lam: float) -> float:
#     l = lam; l2 = l*l
#     return (
#         1.001 - 0.014195*l + 0.2909*l2 - 0.09642*l2*l + 0.02089*l2*l2
#         - 0.003054*l2*l2*l + 2.957e-4*l2*l2*l2 - 1.8462e-5*l2*l2*l2*l
#         + 7.1553e-7*l2*l2*l2*l2 - 1.5631e-8*l2*l2*l2*l2*l
#         + 1.4656e-10*l2*l2*l2*l2*l2
#     )

# def _deg_sin(d: float) -> float: return sin(d * pi / 180.0)
# def _deg_cos(d: float) -> float: return cos(d * pi / 180.0)

# def _finite(x: Optional[float]) -> bool:
#     return x is not None and isfinite(x)

# Matrix = List[List[Optional[float]]]

# def _row_minima(grid_mm: Matrix) -> List[float]:
#     out: List[float] = []
#     for row in grid_mm:
#         vals = [v for v in row if _finite(v)]
#         out.append(min(vals) if vals else float("nan"))
#     return out

# def _col_minima(grid_mm: Matrix) -> List[float]:
#     if not grid_mm:
#         return []
#     m = len(grid_mm[0])
#     out: List[float] = []
#     for j in range(m):
#         col = [grid_mm[i][j] for i in range(len(grid_mm)) if _finite(grid_mm[i][j])]
#         out.append(min(col) if col else float("nan"))
#     return out

# def _avg(xs: Sequence[float]) -> float:
#     vals = [x for x in xs if _finite(x)]
#     return sum(vals)/len(vals) if vals else float("nan")

# def build_profiles_from_grid(grid_mm: Matrix, s_mm: float, c_mm: float) -> Dict[str, List[float]]:
#     n_rows = len(grid_mm)
#     n_cols = len(grid_mm[0]) if n_rows else 0
#     return {
#         "axial_positions_mm":  [i * s_mm for i in range(n_rows)],
#         "axial_min_wt_mm":     _row_minima(grid_mm),
#         "circum_positions_mm": [j * c_mm for j in range(n_cols)],
#         "circum_min_wt_mm":    _col_minima(grid_mm),
#     }

# # =====================================================================
# # A) Internal pressure (Global Burst)  - VBA: InternalPressure / GlobalInternalPressure
# # =====================================================================

# @dataclass
# class InternalPressureParams:
#     dnom_int_mm: float
#     t_nom_mm: float
#     lost_mm: float
#     rsfa: float
#     s_long_grid_mm: float
#     t_min_req_mm: float
#     sy_pa: float                     # NOTE: we map this from ALLOWABLE stress (parity with Excel)
#     inter_design_pressure_pa: float
#     corrosion_rate_mm_per_yr: float
#     corrosion_rate_ml_mm_per_yr: float
#     years_max: int = 30

# def internal_pressure_analysis(
#     params: InternalPressureParams,
#     thickness_profile_mm: List[float],
#     tmm_override_mm: Optional[float] = None,
# ) -> Dict[str, float]:
#     N = len(thickness_profile_mm)
#     if N < 3:
#         raise ValueError("thickness_profile_mm must have at least 3 points")

#     p = params
#     tmm = tmm_override_mm if tmm_override_mm is not None else min(thickness_profile_mm)

#     trd = p.t_nom_mm - p.lost_mm
#     if trd <= 0:
#         return {"remaining_life_years": 0.0, "lamda_max": 0.0, "rsf_min": 0.0,
#                 "rsfa_limit": p.rsfa, "mawp_psi": 0.0, "tc_mm": 0.0}

#     rsfmin_result = None; lamda_max_result = 0.0
#     rsfa_limit_result = None; mawp_psi_result = None; tc_last = None

#     for year in range(0, max(0, int(p.years_max)) + 1):
#         fca = p.corrosion_rate_mm_per_yr * year
#         fca_ml = p.corrosion_rate_ml_mm_per_yr * year

#         tc = trd - fca
#         if tc <= 0:
#             rsfmin_result = 0.0; rsfa_limit_result = 0.0; tc_last = tc
#             break

#         di = p.dnom_int_mm + 2.0 * (p.lost_mm + fca)
#         _rt = (tmm - fca_ml) / tc
#         _lim = (tmm - fca_ml) / max(p.t_min_req_mm, 1e-12)

#         rsfmin = 2.0
#         lamda_max = 0.0

#         # MAWP uses ALLOWABLE stress (Excel parity)
#         mawp_psi = 0.8 * p.sy_pa * 2.0 * tc / max(di * PSI_TO_PA, 1e-12)
#         design_psi = p.inter_design_pressure_pa * PA_TO_PSI
#         rsfa_limit = (design_psi * p.rsfa / mawp_psi) if (design_psi < mawp_psi and mawp_psi > 0) else p.rsfa

#         for k in range(1, N-1):
#             num_subsec = min(k, (N-1)-k)
#             for I in range(1, num_subsec + 1):
#                 Si = I * p.s_long_grid_mm
#                 lam = 1.285 * 2.0 * Si / sqrt(max(di * tc, 1e-12))
#                 if lam > lamda_max: lamda_max = lam

#                 area_j = 0.0; area_0 = 0.0
#                 wall_red = p.corrosion_rate_mm_per_yr * year
#                 for j in range(k - I, k + I):
#                     t1 = thickness_profile_mm[j] - wall_red
#                     t2 = thickness_profile_mm[j + 1] - wall_red
#                     area_j += (t1 + t2) * p.s_long_grid_mm * 0.5
#                     area_0 += p.s_long_grid_mm * p.t_nom_mm

#                 area_i = area_0 - area_j
#                 mti = _poly_mti(lam)
#                 denom = 1.0 - (area_i / max(mti * area_0, 1e-16))
#                 rsfi = 0.0 if denom <= 0 else (1.0 - area_i / max(area_0, 1e-16)) / denom
#                 if rsfi < rsfmin:
#                     rsfmin = rsfi

#         if rsfmin <= (rsfa_limit or p.rsfa):
#             rsfmin_result = rsfmin; lamda_max_result = lamda_max
#             rsfa_limit_result = rsfa_limit or p.rsfa
#             mawp_psi_result = mawp_psi; tc_last = tc
#             remaining_life = max(0, year - 1)
#             return {
#                 "remaining_life_years": float(remaining_life),
#                 "lamda_max": float(lamda_max_result),
#                 "rsf_min": float(rsfmin_result),
#                 "rsfa_limit": float(rsfa_limit_result),
#                 "mawp_psi": float(mawp_psi_result),
#                 "tc_mm": float(tc_last),
#             }

#         rsfmin_result = rsfmin; lamda_max_result = lamda_max
#         rsfa_limit_result = rsfa_limit; mawp_psi_result = mawp_psi; tc_last = tc

#     remaining_life = max(0, params.years_max - 1)
#     return {
#         "remaining_life_years": float(remaining_life),
#         "lamda_max": float(lamda_max_result),
#         "rsf_min": float(rsfmin_result or 0.0),
#         "rsfa_limit": float(rsfa_limit_result or params.rsfa),
#         "mawp_psi": float(mawp_psi_result or 0.0),
#         "tc_mm": float(tc_last if tc_last is not None else trd),
#     }

# # =====================================================================
# # B) External pressure (Global Collapse) - VBA: ExternalPressure
# # =====================================================================

# @dataclass
# class ExternalPressureParams:
#     dnom_ext_in: float
#     t_nom_in: float
#     lost_in: float
#     s_long_grid_in: float
#     total_length_in: float
#     sy_psi: float
#     design_collapse_psi: float
#     axial_tension_kips: float
#     corrosion_rate_in_per_yr: float
#     corrosion_rate_ml_in_per_yr: float
#     years_max: int = 21

# def external_pressure_analysis(
#     params: ExternalPressureParams,
#     thickness_profile_mm: List[float],
# ) -> Dict[str, float]:
#     N = len(thickness_profile_mm)
#     if N < 2:
#         raise ValueError("thickness_profile_mm must have at least 2 points")

#     p = params
#     T_in = [max(0.0, (t or 0.0) / MM_PER_IN) for t in thickness_profile_mm]

#     def _yscp(a: float, b: float, C: float, Yap: float) -> float:
#         # Yap is clamped positive to avoid complex roots
#         Yap = max(Yap, 1e-6)
#         inside = (a - 2.0)**2 + 8.0*(b + C / Yap)
#         inside = max(inside, 0.0)
#         return (sqrt(inside) + (a - 2.0)) / (2.0*b + 2.0*C / Yap)

#     def _tcp(a: float, b: float) -> float:
#         ba = b / max(a, 1e-12)
#         return (2.0 + ba) / (3.0 * ba)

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

#                 xs_area = pi / 4.0 * (p.dnom_ext_in**2 - Di**2)
#                 axial_stress = (p.axial_tension_kips * 1000.0) / max(xs_area, 1e-12)  # psi

#                 Sy = max(p.sy_psi, 1e-6)
#                 r = axial_stress / Sy
#                 term = max(0.0, 1.0 - 0.75*(r**2))
#                 Yap = (sqrt(term) - 0.5*r) * Sy
#                 Yap = max(Yap, 1e-6)  # <<< clamp; avoids complex in regime limits

#                 a = 2.8762 + 0.1067e-5*Yap + 0.21301e-10*(Yap**2) - 0.53132e-16*(Yap**3)
#                 b = 0.026233 + 0.50609e-6*Yap
#                 C = -465.93 + 0.030867*Yap - 0.10483e-7*(Yap**2) + 0.36989e-13*(Yap**3)

#                 ba = b / max(a, 1e-12)
#                 num = 46.95e6 * (3.0*ba / (2.0 + ba))**3
#                 den = max(1e-12, Yap * (3.0*ba/(2.0 + ba) - ba) * (1.0 - 3.0*ba/(2.0 + ba))**2)
#                 f = num / den
#                 G = f * b / max(a, 1e-12)

#                 yscp = _yscp(a, b, C, Yap)
#                 pcp  = Yap * (a - f) / (C + Yap * (b - G))  # same as VBA expression
#                 tcp  = _tcp(a, b)

#                 if D_over_t <= yscp:
#                     allowable = 2.0 * Yap * (D_over_t - 1.0) / (D_over_t**2)
#                 elif yscp <= D_over_t <= pcp:
#                     allowable = Yap * (a / D_over_t - b) - C
#                 elif pcp <= D_over_t <= tcp:
#                     allowable = Yap * (f / D_over_t - G)
#                 else:
#                     allowable = 46.95e6 / (D_over_t * (D_over_t - 1.0)**2)

#                 allowable = max(allowable, 1e-9)

#             ratio_sum += p.s_long_grid_in / allowable

#         mawpr_psi = p.total_length_in / max(ratio_sum, 1e-12)
#         safety_factor = mawpr_psi / max(p.design_collapse_psi, 1e-12)

#         if safety_factor <= 1.0:
#             remaining = max(0, year - 2)
#             return {"remaining_life_years": float(remaining),
#                     "mawpr_psi": float(mawpr_psi),
#                     "safety_factor": float(safety_factor)}

#     return {"remaining_life_years": float(max(0, p.years_max - 2)),
#             "mawpr_psi": float(mawpr_psi),
#             "safety_factor": float(safety_factor)}

# # =====================================================================
# # C) Circumferential flaw (von Mises) - VBA: CircunferentialFlaw / *Top
# # =====================================================================

# @dataclass
# class CircFlawParams:
#     dnom_ext_mm: float
#     t_nom_mm: float
#     lost_mm: float
#     allowable_stress_pa: float
#     rsfa: float
#     ec: float
#     design_pressure_pa: float
#     axial_tension_kips: float
#     bending_mx_ft_kips: float
#     bending_my_ft_kips: float
#     theta_deg: float
#     groove_depth_mm: float
#     corrosion_rate_mm_per_yr: float
#     corrosion_rate_ml_mm_per_yr: float
#     years_max: int = 60

# def circumferential_flaw_analysis(
#     params: CircFlawParams,
#     thickness_profile_mm: List[float],
#     tmm_override_mm: Optional[float] = None,
# ) -> Dict[str, float]:
#     if not thickness_profile_mm:
#         raise ValueError("thickness_profile_mm cannot be empty")

#     p = params
#     tmm = tmm_override_mm if tmm_override_mm is not None else min(thickness_profile_mm)

#     Dext = p.dnom_ext_mm
#     t_nom = p.t_nom_mm
#     tr = t_nom - p.lost_mm
#     if tr <= 0:
#         return {"remaining_life_years": 0.0, "safety_factor": 0.0,
#                 "maximum_stress_mpa": float("inf"), "sigma_circumferential_mpa": float("inf"),
#                 "lambda_c": 0.0, "mct": 1.0, "mcs": 0.0}

#     Dint = Dext - 2.0 * t_nom
#     F_N = p.axial_tension_kips * 4.4482216 * 1000.0
#     Mx = p.bending_mx_ft_kips * 1.35582e6
#     My = p.bending_my_ft_kips * 1.35582e6
#     RSFi = max(1e-12, p.rsfa)
#     Psl = p.design_pressure_pa

#     safety_factor = 2.0
#     chosen: Dict[str, float] = {}

#     for year in range(0, max(0, int(p.years_max)) + 1):
#         FCA = p.corrosion_rate_mm_per_yr * year
#         FCAml = p.corrosion_rate_ml_mm_per_yr * year

#         tc = tr - FCA
#         if tc <= 0:
#             chosen = {"year": year, "tc": tc, "lambda_c": 0.0, "mct": 1.0, "mcs": 0.0,
#                       "sigma_theta_mpa": float("inf"), "sigma_max_mpa": float("inf"),
#                       "safety_factor": 0.0}
#             break

#         Din_corr = Dint + 2.0 * (p.lost_mm + FCA)
#         Df = Dext - 2.0 * (tmm - FCAml)

#         c_len = (pi / 180.0) * p.theta_deg * Df / 2.0
#         _Rt = (tmm - FCAml) / max(tc, 1e-12)

#         lam = 1.285 * c_len / sqrt(max(Din_corr * tc, 1e-12))
#         lam = min(lam, 20.0)
#         mti = _poly_mti(lam)

#         if abs(p.theta_deg - 180.0) < 1e-9:
#             mct = 1.0
#         else:
#             l2 = lam * lam
#             mct = (1.0 + 0.1401*l2 + 0.002046*l2*l2) / (1.0 + 0.09556*l2 + 0.0005024*l2*l2)

#         d = p.groove_depth_mm + p.corrosion_rate_ml_mm_per_yr * year
#         denom = (1.0 - d / max(tc, 1e-12))
#         mcs = 0.0 if abs(denom) < 1e-12 else (1.0 - d / max(mct * tc, 1e-12)) / denom

#         aa = (pi / 4.0) * (Din_corr**2)
#         Af = (p.theta_deg / 2.0) * (pi / (180.0 * 4.0)) * (Df**2 - Din_corr**2)
#         Aw = aa + Af
#         Am = (pi / 4.0) * (Dext**2 - Din_corr**2)

#         y_ = (1.0 / 12.0) * _deg_sin(p.theta_deg / 2.0) * (Df**3 - Din_corr**3) / max((Am - Af), 1e-12)
#         yA = y_ + Dext / 2.0
#         yB = y_ + Dext * _deg_cos(p.theta_deg / 2.0) / 2.0

#         R = Df / 2.0
#         th2_rad = (p.theta_deg / 2.0) * pi / 180.0
#         y_LX = (2.0 * R * sin(th2_rad) / max(3.0 * th2_rad, 1e-12)) * (
#             1.0 - d / max(R, 1e-12) + 1.0 / max(2.0 - d / max(R, 1e-12), 1e-12)
#         )

#         b = (1.0 / 12.0) * _deg_sin(p.theta_deg / 2.0) * (Df**3 - Din_corr**3) / max((aa + Af), 1e-12)
#         xA = 0.0
#         xB = Dext * _deg_sin(p.theta_deg / 2.0) / 2.0

#         IX = (pi / 64.0) * (Dext**4 - Din_corr**4)
#         IY = IX

#         if R <= 0.0:
#             ILX = 0.0; ILY = 0.0
#         else:
#             rr = max(1e-12, R)
#             dR = d / rr
#             ILX = (rr**3) * d * (
#                 (1 - 3*dR/2 + (dR**2) - (d**3)/(4*rr**3))
#                 * (th2_rad + sin(th2_rad)*cos(th2_rad) - 2*(sin(th2_rad)**2)/max(th2_rad, 1e-12))
#                 + ((d**2)*(sin(th2_rad)**2) / (3*rr**2 * max(th2_rad, 1e-12) * max(2 - dR, 1e-12)))
#                 * (1 - dR + (d**2) / (6*rr**2))
#             )
#             ILY = (rr**3) * d * (1 - 3*dR/2 + (dR**2) - (d**3) / (4*rr**3)) * (
#                 (p.theta_deg / 2.0) * pi / 180.0 - sin(th2_rad) * cos(th2_rad)
#             )

#         IY_ = IY - ILY
#         IX_ = IX + Am*(y_**2) - ILX - Af*((y_LX + y_)**2)

#         x1A = mcs / max(p.ec, 1e-12)
#         x2A = (Aw / max(Am - Af, 1e-12)) * (Psl / 1.0e6)
#         x3A = F_N / max(Am - Af, 1e-12)
#         x4A = (yA / max(IX_, 1e-12)) * (F_N*y_ + (y_ + b) * (Psl/1.0e6) * Aw + Mx)
#         x5A = (xA / max(IY_, 1e-12)) * My / 1.0e6

#         sigma_A_lim_mpa = x1A * (x2A + x3A + x4A + x5A)

#         x4B = (yB / max(IX_, 1e-12)) * (F_N*y_ + (y_ + b) * (Psl/1.0e6) * Aw + Mx)
#         x5B = (xB / max(IY_, 1e-12)) * My / 1.0e6
#         sigma_B_lim_mpa = x1A * (x2A + x3A + x4B + x5B)

#         sigma_theta_mpa = (Psl / max(RSFi, 1e-12)) * (Din_corr / max(Dext - Din_corr, 1e-12)) / 1.0e6

#         def _eqv(s_theta: float, s_lim: float) -> float:
#             v = s_theta**2 - s_theta*s_lim + s_lim**2
#             return sqrt(v) if v > 0 else 0.0

#         sigma_A_eq = _eqv(sigma_theta_mpa, sigma_A_lim_mpa)
#         sigma_B_eq = _eqv(sigma_theta_mpa, sigma_B_lim_mpa)
#         sigma_max = max(sigma_A_eq, sigma_B_eq)

#         allowable_mpa = p.allowable_stress_pa / (max(p.rsfa, 1e-12) * 1.0e6)
#         safety_factor = allowable_mpa / max(sigma_max, 1e-12)

#         chosen = {"year": year, "tc": tc, "lambda_c": lam, "mct": mct, "mcs": mcs,
#                   "sigma_theta_mpa": sigma_theta_mpa, "sigma_max_mpa": sigma_max,
#                   "safety_factor": safety_factor}

#         if safety_factor <= 1.0:
#             break

#     remaining = max(0, int(chosen.get("year", 0)) - 2)
#     return {
#         "remaining_life_years": float(remaining),
#         "safety_factor": float(chosen.get("safety_factor", 0.0)),
#         "maximum_stress_mpa": float(chosen.get("sigma_max_mpa", 0.0)),
#         "sigma_circumferential_mpa": float(chosen.get("sigma_theta_mpa", 0.0)),
#         "lambda_c": float(chosen.get("lambda_c", 0.0)),
#         "mct": float(chosen.get("mct", 1.0)),
#         "mcs": float(chosen.get("mcs", 0.0)),
#     }

# # =====================================================================
# # Mappers from CalcInputs to the above param dataclasses
# # =====================================================================

# def from_calc_inputs_internal(calc_inputs) -> InternalPressureParams:
#     """MAWP parity: map sy_pa from ALLOWABLE stress, not yield."""
#     return InternalPressureParams(
#         dnom_int_mm = calc_inputs.internal_diameter_in * MM_PER_IN,
#         t_nom_mm    = calc_inputs.nominal_wall_in * MM_PER_IN,
#         lost_mm     = float(getattr(calc_inputs, "loss_mm", 0.0)),
#         rsfa        = float(getattr(calc_inputs, "rsfa", 2.0)),
#         s_long_grid_mm = float(getattr(calc_inputs, "s_mm", 25.0)),
#         t_min_req_mm   = float(getattr(calc_inputs, "min_required_wt_mm", 1.0)),
#         sy_pa = float(getattr(calc_inputs, "allowable_stress_psi", 35000.0)) * PSI_TO_PA,
#         inter_design_pressure_pa = float(getattr(calc_inputs, "internal_design_pressure_psi", 0.0)) * PSI_TO_PA,
#         corrosion_rate_mm_per_yr    = float(getattr(calc_inputs, "corrosion_rate_gml_mm_per_yr", 0.0)),
#         corrosion_rate_ml_mm_per_yr = float(getattr(calc_inputs, "corrosion_rate_lml_mm_per_yr", 0.0)),
#         years_max = int(getattr(calc_inputs, "years_service", 30)),
#     )

# def from_calc_inputs_external(calc_inputs, total_length_mm, design_collapse_psi=None):
#     if design_collapse_psi is None:
#         design_collapse_psi = float(getattr(calc_inputs, "collapse_pressure_psi", 0.0))

#     return ExternalPressureParams(
#         dnom_ext_in       = float(calc_inputs.external_diameter_in),
#         t_nom_in          = float(calc_inputs.nominal_wall_in),
#         lost_in           = float(getattr(calc_inputs, "loss_mm", 0.0)) / MM_PER_IN,
#         s_long_grid_in    = float(getattr(calc_inputs, "s_mm", 25.0)) / MM_PER_IN,
#         total_length_in   = max(1e-6, float(total_length_mm) / MM_PER_IN),
#         sy_psi            = float(getattr(calc_inputs, "yield_capacity_psi", 60000.0)),
#         design_collapse_psi = float(design_collapse_psi),
#         axial_tension_kips = float(getattr(calc_inputs, "axial_tension_kips", 0.0)),
#         corrosion_rate_in_per_yr    = float(getattr(calc_inputs, "corrosion_rate_gml_mm_per_yr", 0.0)) / MM_PER_IN,
#         corrosion_rate_ml_in_per_yr = float(getattr(calc_inputs, "corrosion_rate_lml_mm_per_yr", 0.0)) / MM_PER_IN,
#         years_max = int(getattr(calc_inputs, "years_service", 21)),
#     )

# def from_calc_inputs_circ(calc_inputs, *,
#                           loss_mm: float,
#                           groove_depth_mm: float,
#                           pressure_psi: float,
#                           tension_kips: float,
#                           bending_ft_kips: float) -> CircFlawParams:
#     """Build CircFlawParams for one load case (Top or Bottom)."""
#     return CircFlawParams(
#         dnom_ext_mm  = float(calc_inputs.external_diameter_in) * MM_PER_IN,
#         t_nom_mm     = float(calc_inputs.nominal_wall_in) * MM_PER_IN,
#         lost_mm      = float(loss_mm),
#         allowable_stress_pa = float(getattr(calc_inputs, "allowable_stress_psi", 35000.0)) * PSI_TO_PA,
#         rsfa         = float(getattr(calc_inputs, "rsfa", 2.0)),
#         ec           = float(getattr(calc_inputs, "weld_efficiency_ec", 1.0)),
#         design_pressure_pa = float(pressure_psi) * PSI_TO_PA,
#         axial_tension_kips = float(tension_kips),
#         bending_mx_ft_kips = float(bending_ft_kips),
#         bending_my_ft_kips = float(bending_ft_kips),
#         theta_deg    = float(getattr(calc_inputs, "groove_angle_deg", 180.0)),
#         groove_depth_mm = float(groove_depth_mm),
#         corrosion_rate_mm_per_yr    = float(getattr(calc_inputs, "corrosion_rate_gml_mm_per_yr", 0.0)),
#         corrosion_rate_ml_mm_per_yr = float(getattr(calc_inputs, "corrosion_rate_lml_mm_per_yr", 0.0)),
#         years_max = int(getattr(calc_inputs, "years_service", 60)),
#     )

# # =====================================================================
# # D) One-shot "global" adapter the UI/engine uses
# # =====================================================================

# from typing import Any  # put this near your other imports

# def _select_tr_losses(avg_rows_mm: float, avg_cols_mm: float, t_nom_mm: float):
#     """Excel-parity reference thicknesses and derived losses."""
#     tr_rows = float(avg_rows_mm)    # used by Burst/Collapse in GLOBAL
#     tr_cols = float(avg_cols_mm)    # used by Von Mises in GLOBAL
#     tr_min  = min(tr_rows, tr_cols) # used by LML
#     def _loss(tr): return max(0.0, t_nom_mm - tr)
#     return {
#         "tr_min_mm": tr_min, "tr_rows_mm": tr_rows, "tr_cols_mm": tr_cols,
#         "loss_min_mm":  _loss(tr_min),
#         "loss_rows_mm": _loss(tr_rows),
#         "loss_cols_mm": _loss(tr_cols),
#     }

# def sliding_windows_profile(xs: list[float], win_pts: int, step_pts: int):
#     """Yield axial windows like LML*Global does."""
#     n = len(xs)
#     if not xs or win_pts <= 0 or step_pts <= 0: return
#     i = 0
#     while i + win_pts <= n:
#         yield i, xs[i:i+win_pts]
#         i += step_pts
#     if i < n and n >= win_pts:
#         yield n - win_pts, xs[-win_pts:]  # last aligned window (Excel behavior)

# def run_lml(calc_inputs, grid_mm, s_mm, c_mm, progress=None):
#     # 1) Profiles + averages + normalized spacings
#     (axial_profile, circum_profile, tr_min_mm,
#      avg_rows_mm, avg_cols_mm, avg_lml_3x3_mm, s_norm, c_norm) = _vba_parity_profiles_and_tr(
#         grid_mm, s_mm, c_mm, calc_inputs.nominal_wall_in * MM_PER_IN
#     )
#     t_nom_mm = calc_inputs.nominal_wall_in * MM_PER_IN

#     # Reference losses: LML uses the MIN of row/col averages for all calcs
#     losses = _select_tr_losses(avg_rows_mm, avg_cols_mm, t_nom_mm)
#     loss_mm = losses["loss_min_mm"]

#     # 2) Loads (Top/Bottom) + groove depth
#     top_T = getattr(calc_inputs, 'von_mises_top_tension_kips',
#                     getattr(calc_inputs, 'axial_tension_kips', 0.0))
#     top_M = getattr(calc_inputs, 'von_mises_top_bending_ft_kips',
#                     getattr(calc_inputs, 'bending_mx_ft_kips', 0.0))
#     top_P = getattr(calc_inputs, 'von_mises_top_pressure_psi',
#                     getattr(calc_inputs, 'top_internal_pressure_psi', 0.0))

#     bot_T = getattr(calc_inputs, 'von_mises_bottom_tension_kips',
#                     getattr(calc_inputs, 'vertical_tension_kips', 0.0))
#     bot_M = getattr(calc_inputs, 'von_mises_bottom_bending_ft_kips',
#                     getattr(calc_inputs, 'bending_my_ft_kips', 0.0))
#     bot_P = getattr(calc_inputs, 'von_mises_bottom_pressure_psi',
#                     getattr(calc_inputs, 'internal_design_pressure_psi', 0.0))

#     groove_depth_mm = float(getattr(calc_inputs, "groove_depth_mm", 0.0))

#     # 3) Hydrostatics KPIs
#     top_internal_psi = float(getattr(calc_inputs, 'top_internal_pressure_psi', 0.0))
#     mud_ppg          = float(getattr(calc_inputs, 'internal_mud_ppg', 0.0))
#     water_depth_ft   = float(getattr(calc_inputs, 'water_depth_ft', 0.0))
#     bottom_internal  = top_internal_psi + mud_ppg * PSI_PER_FT_MUD_PER_PPG * water_depth_ft
#     bottom_external  = PSI_PER_FT_WATER * water_depth_ft
#     diff_pressure    = bottom_internal - bottom_external

#     # 4) Whole-scan (Excel “Lon. Flaw …”) results using axial series
#     ip = from_calc_inputs_internal(calc_inputs); ip.lost_mm = loss_mm
#     ip.inter_design_pressure_pa = float(bot_P) * PSI_TO_PA
#     ip_out = internal_pressure_analysis(ip, axial_profile if len(axial_profile) >= 3
#                                            else [axial_profile[0]]*3)

#     ep = from_calc_inputs_external(calc_inputs, total_length_mm=(max(1, len(axial_profile)-1))*s_norm)
#     ep.lost_in = loss_mm / MM_PER_IN
#     ep_out = external_pressure_analysis(ep, axial_profile if len(axial_profile) >= 2
#                                            else [axial_profile[0], axial_profile[0]])

#     cf_top = from_calc_inputs_circ(calc_inputs, loss_mm=loss_mm, groove_depth_mm=groove_depth_mm,
#                                    pressure_psi=top_P, tension_kips=top_T, bending_ft_kips=top_M)
#     cf_bot = from_calc_inputs_circ(calc_inputs, loss_mm=loss_mm, groove_depth_mm=groove_depth_mm,
#                                    pressure_psi=bot_P, tension_kips=bot_T, bending_ft_kips=bot_M)
#     cf_top_out = circumferential_flaw_analysis(cf_top, axial_profile)
#     cf_bot_out = circumferential_flaw_analysis(cf_bot, axial_profile)
#     cf_out = cf_top_out if cf_top_out["safety_factor"] <= cf_bot_out["safety_factor"] else cf_bot_out
#     cf_case = "top" if cf_out is cf_top_out else "bottom"

#     # 5) Series for chart (per-position RL using a sliding window)
#     xs = [i * s_norm for i in range(len(axial_profile))]
#     win_pts = int(getattr(calc_inputs, "series_window_points", 0) or len(axial_profile))
#     win_pts = max(1, min(win_pts, len(axial_profile)))
#     half = win_pts // 2

#     series_burst, series_collapse, series_cf_top, series_cf_bottom = [], [], [], []
#     for i in range(len(axial_profile)):
#         i0 = max(0, i - half)
#         i1 = min(len(axial_profile), i0 + win_pts)
#         if i1 - i0 < win_pts:
#             i0 = max(0, i1 - win_pts)
#         window = axial_profile[i0:i1]

#         # Burst
#         ip_i = from_calc_inputs_internal(calc_inputs); ip_i.lost_mm = loss_mm
#         ip_i.inter_design_pressure_pa = float(bot_P) * PSI_TO_PA
#         ip_out_i = internal_pressure_analysis(ip_i, window if len(window) >= 3 else (window+[window[0]])[:3])
#         series_burst.append(ip_out_i["remaining_life_years"])

#         # Collapse
#         ep_i = from_calc_inputs_external(calc_inputs, total_length_mm=(max(1, len(window)-1))*s_norm)
#         ep_i.lost_in = loss_mm / MM_PER_IN
#         ep_out_i = external_pressure_analysis(ep_i, window if len(window) >= 2 else (window+[window[0]])[:2])
#         series_collapse.append(ep_out_i["remaining_life_years"])

#         # CF Top/Bottom
#         cf_top_i = from_calc_inputs_circ(calc_inputs, loss_mm=loss_mm, groove_depth_mm=groove_depth_mm,
#                                          pressure_psi=top_P, tension_kips=top_T, bending_ft_kips=top_M)
#         cf_bot_i = from_calc_inputs_circ(calc_inputs, loss_mm=loss_mm, groove_depth_mm=groove_depth_mm,
#                                          pressure_psi=bot_P, tension_kips=bot_T, bending_ft_kips=bot_M)
#         series_cf_top.append(circumferential_flaw_analysis(cf_top_i, window)["remaining_life_years"])
#         series_cf_bottom.append(circumferential_flaw_analysis(cf_bot_i, window)["remaining_life_years"])

#     # 6) Minima for the LML table
#     def _min_with_pos(series, xs):
#         if not series: return None, None
#         m = min(series)
#         idx = series.index(m)
#         return m, xs[idx] if idx < len(xs) else None

#     min_burst_years,   min_burst_pos   = _min_with_pos(series_burst, xs)
#     min_collapse_years,min_collapse_pos= _min_with_pos(series_collapse, xs)
#     min_cf_top_years,  min_cf_top_pos  = _min_with_pos(series_cf_top, xs)
#     min_cf_bot_years,  min_cf_bot_pos  = _min_with_pos(series_cf_bottom, xs)

#     return {
#         "mode": "lml",
#         # reference thickness / losses
#         "reference_wall_thickness_mm": tr_min_mm,
#         "avg_min_rows_mm": avg_rows_mm,
#         "avg_min_cols_mm": avg_cols_mm,
#         "loss_mm": loss_mm,

#         # whole-scan scalar results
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

#         # hydrostatics KPIs
#         "bottom_internal_pressure_mud_psi": bottom_internal,
#         "bottom_external_pressure_water_psi": bottom_external,
#         "differential_pressure_psi": diff_pressure,

#         # chart series
#         "positions_mm": xs,
#         "series_burst_years": series_burst,
#         "series_collapse_years": series_collapse,
#         "series_cf_top_years": series_cf_top,
#         "series_cf_bottom_years": series_cf_bottom,

#         # minima for the LML table
#         "min_rl_burst_years": min_burst_years,
#         "min_rl_burst_pos_mm": min_burst_pos,
#         "min_rl_collapse_years": min_collapse_years,
#         "min_rl_collapse_pos_mm": min_collapse_pos,
#         "min_rl_cf_top_years": min_cf_top_years,
#         "min_rl_cf_top_pos_mm": min_cf_top_pos,
#         "min_rl_cf_bottom_years": min_cf_bot_years,
#         "min_rl_cf_bottom_pos_mm": min_cf_bot_pos,
#     }



# def run_global(calc_inputs, grid_mm, s_mm, c_mm, progress=None):
#     # 1) Base axial series, TR, normalized spacings (Excel parity helper)
#     (axial_all, circum_all, _tr_min,
#      avg_rows_mm, avg_cols_mm, _avg_lml_3x3,
#      s_norm, c_norm) = _vba_parity_profiles_and_tr(
#         grid_mm, s_mm, c_mm, calc_inputs.nominal_wall_in * MM_PER_IN
#     )
#     # downstream uses normalized spacings
#     setattr(calc_inputs, 's_mm', s_norm)
#     setattr(calc_inputs, 'c_factor', c_norm)

#     t_nom_mm = calc_inputs.nominal_wall_in * MM_PER_IN
#     losses   = _select_tr_losses(avg_rows_mm, avg_cols_mm, t_nom_mm)

#     # 2) Loads (top/bottom) & groove depth (same as workbook)
#     top_T = getattr(calc_inputs, 'von_mises_top_tension_kips',
#                     getattr(calc_inputs, 'axial_tension_kips', 0.0))
#     top_M = getattr(calc_inputs, 'von_mises_top_bending_ft_kips',
#                     getattr(calc_inputs, 'bending_mx_ft_kips', 0.0))
#     top_P = getattr(calc_inputs, 'von_mises_top_pressure_psi',
#                     getattr(calc_inputs, 'top_internal_pressure_psi', 0.0))

#     bot_T = getattr(calc_inputs, 'von_mises_bottom_tension_kips',
#                     getattr(calc_inputs, 'vertical_tension_kips', 0.0))
#     bot_M = getattr(calc_inputs, 'von_mises_bottom_bending_ft_kips',
#                     getattr(calc_inputs, 'bending_my_ft_kips', 0.0))
#     bot_P = getattr(calc_inputs, 'von_mises_bottom_pressure_psi',
#                     getattr(calc_inputs, 'internal_design_pressure_psi', 0.0))

#     groove_depth_mm = float(getattr(calc_inputs, "groove_depth_mm", 0.0))

#     # 3) Hydrostatics (VBA sheet uses bottom differential for IP)
#     top_internal_psi = float(getattr(calc_inputs, 'top_internal_pressure_psi', 0.0))
#     mud_ppg          = float(getattr(calc_inputs, 'internal_mud_ppg', 0.0))
#     water_depth_ft   = float(getattr(calc_inputs, 'water_depth_ft', 0.0))

#     bottom_internal  = top_internal_psi + mud_ppg * PSI_PER_FT_MUD_PER_PPG * water_depth_ft
#     bottom_external  = PSI_PER_FT_WATER * water_depth_ft
#     diff_pressure    = bottom_internal - bottom_external  # <- use for burst/IP

#     # 4) Global windowing (as in Excel Global sheet)
#     n = len(axial_all)
#     win_pts  = int(getattr(calc_inputs, "global_window_points", 0) or n)
#     win_pts  = max(1, min(win_pts, n))
#     no_ov    = bool(getattr(calc_inputs, "global_no_overlap", False))
#     auto_step = (win_pts if no_ov else max(1, win_pts // 2))
#     step_pts = int(getattr(calc_inputs, "global_window_step_points", auto_step) or auto_step)
#     step_pts = max(1, step_pts)

#     # 5) Per-position series (workbook charts): centered segment at each i
#     positions_mm = [i * s_norm for i in range(n)]

#     # "LML column size" (default 30 if not provided)
#     swin_user = int(getattr(calc_inputs, "series_window_points", 0) or 0)
#     swin      = swin_user if swin_user > 0 else 30
#     swin_ip   = max(3, swin)  # IP needs ≥3
#     swin_ep   = max(2, swin)  # EP needs ≥2
#     swin_cf   = max(3, swin)  # CF keep ≥3

#     def _seg(series, i, k):
#         j0  = max(0, i - (k // 2))
#         seg = series[j0:j0 + k]
#         # pad edges to expected length (Excel avoids degenerate fits)
#         if k == 3 and len(seg) < 3: seg = (seg + [seg[-1]])[:3]
#         if k == 2 and len(seg) < 2: seg = (seg + [seg[-1]])[:2]
#         return seg

#     # configs reused across i
#     ip_cfg = from_calc_inputs_internal(calc_inputs)
#     ip_cfg.lost_mm = losses["loss_rows_mm"]
#     ip_cfg.inter_design_pressure_pa = float(diff_pressure) * PSI_TO_PA  # <- bottom differential

#     ep_cfg = from_calc_inputs_external(calc_inputs, total_length_mm=(max(1, n - 1)) * s_norm)
#     ep_cfg.lost_in = losses["loss_rows_mm"] / MM_PER_IN

#     cf_top_cfg = from_calc_inputs_circ(
#         calc_inputs, loss_mm=losses["loss_cols_mm"], groove_depth_mm=groove_depth_mm,
#         pressure_psi=top_P, tension_kips=top_T, bending_ft_kips=top_M
#     )
#     cf_bot_cfg = from_calc_inputs_circ(
#         calc_inputs, loss_mm=losses["loss_cols_mm"], groove_depth_mm=groove_depth_mm,
#         pressure_psi=bot_P, tension_kips=bot_T, bending_ft_kips=bot_M
#     )

#     series_burst, series_collapse = [], []
#     series_cf_top, series_cf_bottom = [], []

#     if progress: progress(0.02, "Per-position series")
#     for i in range(n):
#         seg_ip = _seg(axial_all, i, swin_ip)
#         seg_ep = _seg(axial_all, i, swin_ep)
#         seg_cf = _seg(axial_all, i, swin_cf)

#         ip_out     = internal_pressure_analysis(ip_cfg,  seg_ip)
#         ep_out     = external_pressure_analysis(ep_cfg, seg_ep)
#         cf_top_out = circumferential_flaw_analysis(cf_top_cfg, seg_cf)
#         cf_bot_out = circumferential_flaw_analysis(cf_bot_cfg, seg_cf)

#         series_burst.append(ip_out.get("remaining_life_years"))
#         series_collapse.append(ep_out.get("remaining_life_years"))
#         series_cf_top.append(cf_top_out.get("remaining_life_years"))
#         series_cf_bottom.append(cf_bot_out.get("remaining_life_years"))

#         if progress and (i % 200 == 0 or i == n - 1):
#             progress(0.60 * (i + 1) / max(1, n), "Per-position series")

#     # 6) Global windows -> minima & block start positions (for the table)
#     windows = []
#     total_windows = 1 + max(0, (n - win_pts) // step_pts) + 1
#     done = 0
#     if progress: progress(0.62, "Global windows")

#     for start_idx, window in sliding_windows_profile(axial_all, win_pts, step_pts):
#         # IP (burst) with bottom differential
#         ip = from_calc_inputs_internal(calc_inputs)
#         ip.lost_mm = losses["loss_rows_mm"]
#         ip.inter_design_pressure_pa = float(diff_pressure) * PSI_TO_PA
#         ip_out = internal_pressure_analysis(ip, window if len(window) >= 3 else (window + [window[0]])[:3])

#         # EP (collapse)
#         ep = from_calc_inputs_external(calc_inputs, total_length_mm=(max(1, len(window) - 1)) * s_norm)
#         ep.lost_in = losses["loss_rows_mm"] / MM_PER_IN
#         ep_out = external_pressure_analysis(ep, window if len(window) >= 2 else (window + [window[0]])[:2])

#         # CF (top/bottom)
#         cf_top = from_calc_inputs_circ(calc_inputs, loss_mm=losses["loss_cols_mm"],
#                                        groove_depth_mm=groove_depth_mm,
#                                        pressure_psi=top_P, tension_kips=top_T, bending_ft_kips=top_M)
#         cf_bot = from_calc_inputs_circ(calc_inputs, loss_mm=losses["loss_cols_mm"],
#                                        groove_depth_mm=groove_depth_mm,
#                                        pressure_psi=bot_P, tension_kips=bot_T, bending_ft_kips=bot_M)
#         cf_top_out = circumferential_flaw_analysis(cf_top, window)
#         cf_bot_out = circumferential_flaw_analysis(cf_bot, window)

#         windows.append({
#             "start_index": start_idx,
#             "start_pos_mm": start_idx * s_norm,
#             "ip_years": ip_out["remaining_life_years"],
#             "ip_rsf_min": ip_out["rsf_min"],
#             "ip_mawp_psi": ip_out["mawp_psi"],
#             "ep_years": ep_out["remaining_life_years"],
#             "ep_sf": ep_out["safety_factor"],
#             "ep_mawpr_psi": ep_out["mawpr_psi"],
#             "cf_top_years": cf_top_out["remaining_life_years"],
#             "cf_bottom_years": cf_bot_out["remaining_life_years"],
#             "cf_sf_governing": min(cf_top_out["safety_factor"], cf_bot_out["safety_factor"]),
#         })

#         done += 1
#         if progress:
#             frac = 0.62 + 0.28 * done / max(1, total_windows)
#             progress(min(0.90, frac), "Global windows")

#     # 7) Whole-scan KPIs (fallbacks like the workbook summary cells)
#     ip_all = from_calc_inputs_internal(calc_inputs); ip_all.lost_mm = losses["loss_rows_mm"]
#     ip_all.inter_design_pressure_pa = float(diff_pressure) * PSI_TO_PA
#     ip_all_out = internal_pressure_analysis(ip_all, axial_all if len(axial_all) >= 3 else [axial_all[0]] * 3)

#     ep_all = from_calc_inputs_external(calc_inputs, total_length_mm=(max(1, len(axial_all) - 1)) * s_norm)
#     ep_all.lost_in = losses["loss_rows_mm"] / MM_PER_IN
#     ep_all_out = external_pressure_analysis(ep_all, axial_all if len(axial_all) >= 2 else [axial_all[0], axial_all[0]])

#     cf_top_all = from_calc_inputs_circ(calc_inputs, loss_mm=losses["loss_cols_mm"],
#                                        groove_depth_mm=groove_depth_mm,
#                                        pressure_psi=top_P, tension_kips=top_T, bending_ft_kips=top_M)
#     cf_bot_all = from_calc_inputs_circ(calc_inputs, loss_mm=losses["loss_cols_mm"],
#                                        groove_depth_mm=groove_depth_mm,
#                                        pressure_psi=bot_P, tension_kips=bot_T, bending_ft_kips=bot_M)
#     cf_top_all_out = circumferential_flaw_analysis(cf_top_all, axial_all)
#     cf_bot_all_out = circumferential_flaw_analysis(cf_bot_all, axial_all)

#     # minima reported at window starts (table semantics)
#     def _min_with_pos(series_key):
#         if not windows:
#             return None, None
#         m = None; pos = None
#         for w in windows:
#             v = w.get(series_key)
#             if v is None:
#                 continue
#             if (m is None) or (v < m):
#                 m = v; pos = w.get("start_pos_mm")
#         return m, pos

#     min_burst_years,    min_burst_pos    = _min_with_pos('ip_years')
#     min_collapse_years, min_collapse_pos = _min_with_pos('ep_years')
#     min_cf_top_years,   min_cf_top_pos   = _min_with_pos('cf_top_years')
#     min_cf_bot_years,   min_cf_bot_pos   = _min_with_pos('cf_bottom_years')

#     if progress: progress(1.0, "Done")

#     return {
#         "mode": "global",

#         # TR & losses (aliases used by UI)
#         "reference_wall_thickness_mm_min":  losses["tr_min_mm"],
#         "reference_wall_thickness_mm_rows": losses["tr_rows_mm"],
#         "reference_wall_thickness_mm_cols": losses["tr_cols_mm"],
#         "reference_wall_thickness_mm":      losses["tr_min_mm"],
#         "loss_mm_min":  losses["loss_min_mm"],
#         "loss_mm_rows": losses["loss_rows_mm"],
#         "loss_mm_cols": losses["loss_cols_mm"],
#         "loss_mm":      losses["loss_min_mm"],

#         # hydrostatic KPIs shown in Results
#         "bottom_internal_pressure_mud_psi": bottom_internal,
#         "bottom_external_pressure_water_psi": bottom_external,
#         "differential_pressure_psi": diff_pressure,

#         # whole-scan scalars (summary cells)
#         "ip_all_years":    ip_all_out["remaining_life_years"],
#         "ip_all_rsf_min":  ip_all_out["rsf_min"],
#         "ip_all_mawp_psi": ip_all_out["mawp_psi"],

#         "ep_all_years":     ep_all_out["remaining_life_years"],
#         "ep_all_sf":        ep_all_out["safety_factor"],
#         "ep_all_mawpr_psi": ep_all_out["mawpr_psi"],

#         "cf_all_sf_top":      cf_top_all_out["safety_factor"],
#         "cf_all_sf_bottom":   cf_bot_all_out["safety_factor"],
#         "cf_all_sf_governing": min(cf_top_all_out["safety_factor"], cf_bot_all_out["safety_factor"]),

#         # chart series (per-position, as in VBA)
#         "positions_mm": positions_mm,
#         "series_burst_years":    series_burst,
#         "series_collapse_years": series_collapse,
#         "series_cf_top_years":   series_cf_top,
#         "series_cf_bottom_years": series_cf_bottom,

#         # minima for the table (window semantics)
#         "min_rl_burst_years":    min_burst_years,
#         "min_rl_burst_pos_mm":   min_burst_pos,
#         "min_rl_collapse_years": min_collapse_years,
#         "min_rl_collapse_pos_mm": min_collapse_pos,
#         "min_rl_cf_top_years":   min_cf_top_years,
#         "min_rl_cf_top_pos_mm":  min_cf_top_pos,
#         "min_rl_cf_bottom_years": min_cf_bot_years,
#         "min_rl_cf_bottom_pos_mm": min_cf_bot_pos,

#         "windows": windows,
#     }





# def run(calc_inputs, grid_mm, s_mm, c_mm, progress=None):
#     mode = str(getattr(calc_inputs, "analysis_mode", "lml")).lower()
#     if mode == "global":
#         return run_global(calc_inputs, grid_mm, s_mm, c_mm, progress=progress)
#     return run_lml(calc_inputs, grid_mm, s_mm, c_mm, progress=progress)

# # keep engine compatibility (engine calls run_all)
# def run_all(calc_inputs, grid_mm, s_mm, c_mm, progress=None, mode=None):
#     """
#     Adapter so existing engine code keeps working.
#     - Prefers the explicit `mode` arg if provided.
#     - Otherwise uses calc_inputs.analysis_mode.
#     - Maps 'local' -> internal 'lml', 'global' -> 'global'.
#     """
#     am = (mode or getattr(calc_inputs, 'analysis_mode', 'local') or 'local').strip().lower()
#     if am.startswith('g'):
#         setattr(calc_inputs, 'analysis_mode', 'global')
#     else:
#         setattr(calc_inputs, 'analysis_mode', 'lml')  # your run() expects 'lml' for the local path
#     return run(calc_inputs, grid_mm, s_mm, c_mm, progress=progress)

































# from __future__ import annotations
# from dataclasses import dataclass
# from typing import List, Optional, Dict, Tuple, Sequence
# from math import sin, cos, pi, sqrt, isfinite
# import time

# # ---------- Units / constants ----------
# PSI_TO_PA = 6894.76
# PA_TO_PSI = 1.0 / PSI_TO_PA
# MM_PER_IN = 25.4
# PSI_PER_FT_WATER = 0.4446          # <<< seawater (0.052*8.55); matches Excel
# PSI_PER_FT_MUD_PER_PPG = 0.052


# @dataclass
# class InternalPressureParams:
#     dnom_int_mm: float
#     t_nom_mm: float
#     lost_mm: float
#     rsfa: float
#     s_long_grid_mm: float
#     t_min_req_mm: float
#     sy_pa: float
#     inter_design_pressure_pa: float
#     corrosion_rate_mm_per_yr: float
#     corrosion_rate_ml_mm_per_yr: float
#     years_max: int = 30

# @dataclass
# class ExternalPressureParams:
#     dnom_ext_in: float
#     t_nom_in: float
#     lost_in: float
#     s_long_grid_in: float
#     total_length_in: float
#     sy_psi: float
#     design_collapse_psi: float
#     axial_tension_kips: float
#     corrosion_rate_in_per_yr: float
#     corrosion_rate_ml_in_per_yr: float
#     years_max: int = 21

# @dataclass
# class CircFlawParams:
#     dnom_ext_mm: float
#     t_nom_mm: float
#     lost_mm: float
#     allowable_stress_pa: float
#     rsfa: float
#     ec: float
#     design_pressure_pa: float
#     axial_tension_kips: float
#     bending_mx_ft_kips: float
#     bending_my_ft_kips: float
#     theta_deg: float
#     groove_depth_mm: float
#     corrosion_rate_mm_per_yr: float
#     corrosion_rate_ml_mm_per_yr: float
#     years_max: int = 60

# Matrix = List[List[Optional[float]]]

# def _deg_sin(d: float) -> float:
#     return sin(d * pi / 180.0)

# def _deg_cos(d: float) -> float:
#     return cos(d * pi / 180.0)

# def from_calc_inputs_internal(calc_inputs) -> InternalPressureParams:
#     return InternalPressureParams(
#         dnom_int_mm = calc_inputs.internal_diameter_in * MM_PER_IN,
#         t_nom_mm    = calc_inputs.nominal_wall_in * MM_PER_IN,
#         lost_mm     = float(getattr(calc_inputs, "loss_mm", 0.0)),
#         rsfa        = float(getattr(calc_inputs, "rsfa", 2.0)),
#         s_long_grid_mm = float(getattr(calc_inputs, "s_mm", 25.0)),
#         t_min_req_mm   = float(getattr(calc_inputs, "min_required_wt_mm", 1.0)),
#         sy_pa = float(getattr(calc_inputs, "allowable_stress_psi", 35000.0)) * PSI_TO_PA,
#         inter_design_pressure_pa = float(getattr(calc_inputs, "internal_design_pressure_psi", 0.0)) * PSI_TO_PA,
#         corrosion_rate_mm_per_yr    = float(getattr(calc_inputs, "corrosion_rate_gml_mm_per_yr", 0.0)),
#         corrosion_rate_ml_mm_per_yr = float(getattr(calc_inputs, "corrosion_rate_lml_mm_per_yr", 0.0)),
#         # years_max = int(getattr(calc_inputs, "years_service", 30)),
#         years_max = 30
#     )

# def from_calc_inputs_external(calc_inputs, total_length_mm, design_collapse_psi=None):
#     if design_collapse_psi is None:
#         design_collapse_psi = float(getattr(calc_inputs, "collapse_pressure_psi", 0.0))
#     return ExternalPressureParams(
#         dnom_ext_in       = float(calc_inputs.external_diameter_in),
#         t_nom_in          = float(calc_inputs.nominal_wall_in),
#         lost_in           = float(getattr(calc_inputs, "loss_mm", 0.0)) / MM_PER_IN,
#         s_long_grid_in    = float(getattr(calc_inputs, "s_mm", 25.0)) / MM_PER_IN,
#         total_length_in   = max(1e-6, float(total_length_mm) / MM_PER_IN),
#         sy_psi            = float(getattr(calc_inputs, "yield_capacity_psi", 60000.0)),
#         design_collapse_psi = float(design_collapse_psi),
#         axial_tension_kips = float(getattr(calc_inputs, "axial_tension_kips", 0.0)),
#         corrosion_rate_in_per_yr    = float(getattr(calc_inputs, "corrosion_rate_gml_mm_per_yr", 0.0)) / MM_PER_IN,
#         corrosion_rate_ml_in_per_yr = float(getattr(calc_inputs, "corrosion_rate_lml_mm_per_yr", 0.0)) / MM_PER_IN,
#         # years_max = int(getattr(calc_inputs, "years_service", 21)),
#         years_max = 21
#     )


# def _finite(x: Optional[float]) -> bool:
#     from math import isfinite
#     return x is not None and isfinite(x)

# def _poly_mti(lam: float) -> float:
#     l = lam; l2 = l*l
#     return (
#         1.001 - 0.014195*l + 0.2909*l2 - 0.09642*l2*l + 0.02089*l2*l2
#         - 0.003054*l2*l2*l + 2.957e-4*l2*l2*l2 - 1.8462e-5*l2*l2*l2*l
#         + 7.1553e-7*l2*l2*l2*l2 - 1.5631e-8*l2*l2*l2*l2*l
#         + 1.4656e-10*l2*l2*l2*l2*l2
#     )

# def _normalize_rows_axial(grid: Matrix, s_mm: float, c_mm: float):
#     """
#     CORRECTED: VBA worksheet layout after analyzing Global functions
#     - Rows = Circumferential positions (around pipe)
#     - Columns = Axial positions (along pipe)  
#     - VBA Global steps through COLUMNS (axial), not rows
#     """
#     rows = len(grid)
#     cols = len(grid[0]) if rows else 0
    
#     # Your input data: transpose so that
#     # - Rows = Circumferential positions  
#     # - Columns = Axial positions (what VBA Global steps through)
#     if rows > 0 and cols > 0:
#         grid_T = []
#         for col_idx in range(cols):
#             new_row = []
#             for row_idx in range(rows):
#                 if col_idx < len(grid[row_idx]):
#                     new_row.append(grid[row_idx][col_idx])
#                 else:
#                     new_row.append(None)
#             grid_T.append(new_row)
        
#         # CRITICAL FIX: After transpose
#         # - s_mm = spacing between columns (AXIAL spacing)
#         # - c_mm = spacing between rows (CIRCUMFERENTIAL spacing)
#         return grid_T, c_mm, s_mm  # SWAPPED: c_mm with rows, s_mm with cols
    
#     return grid, s_mm, c_mm


# def _vba_parity_profiles_and_tr(
#     grid_mm: Matrix, s_mm: float, c_mm: float, t_nom_mm: float,
#     return_grid: bool = False
# ):
#     grid_norm, c_norm, s_norm = _normalize_rows_axial(grid_mm, s_mm, c_mm)  # Note order change
    
#     nR = len(grid_norm)      # Circumferential positions
#     nC = len(grid_norm[0]) if nR else 0  # Axial positions
    
#     # CORRECTED: 
#     # - axial_profile = column minimums (each column = one axial position)
#     # - circum_profile = row minimums (each row = one circumferential position)
#     hi = 2.0 * t_nom_mm
#     def _valid(v: Optional[float]) -> bool:
#          return v is not None and isfinite(v) and (0.0 < v <= hi)
#     # Axial profile: minimum along each COLUMN (axial position)
#     axial_profile = []
#     for j in range(nC):  # For each column (axial position)
#         col_vals = [grid_norm[i][j] for i in range(nR) if j < len(grid_norm[i])]
#         vals = [float(v) for v in col_vals if _valid(v)]
#         axial_profile.append(min(vals) if vals else t_nom_mm)

#     # Circumferential profile: minimum along each ROW (circumferential position)  
#     circum_profile = []
#     for i in range(nR):  # For each row (circumferential position)
#         row = grid_norm[i]
#         vals = [float(v) for v in row if _valid(v)]
#         circum_profile.append(min(vals) if vals else t_nom_mm)
    
#     # VBA averages
#     avg_axial_mins = sum(axial_profile) / len(axial_profile) if axial_profile else t_nom_mm
#     avg_circum_mins = sum(circum_profile) / len(circum_profile) if circum_profile else t_nom_mm
#     tr_mm = min(avg_axial_mins, avg_circum_mins)

#     if return_grid:
#         return axial_profile, circum_profile, tr_mm, avg_axial_mins, avg_circum_mins, t_nom_mm, s_norm, c_norm, grid_norm
#     return axial_profile, circum_profile, tr_mm, avg_axial_mins, avg_circum_mins, t_nom_mm, s_norm, c_norm

# def sliding_windows_profile(xs: list[float], win_pts: int, step_pts: int):
#     n = len(xs)
#     if not xs or win_pts <= 0 or step_pts <= 0: 
#         return
#     i = 0
#     while i + win_pts <= n:
#         yield i, xs[i:i+win_pts]
#         i += step_pts
#     if i < n and n >= win_pts:
#         yield n - win_pts, xs[-win_pts:]

# # ---------- NEW: θ from circumferential mins (VBA Circun_area logic) ----------
# def compute_theta_from_circum_profile(
#     circum_min_wt_mm: List[float],
#     c_mm: float,
#     t_nom_mm: float,
#     lost_mm: float,
# ) -> float:
#     """
#     Reproduces the VBA Circun_area / Circun_area_top behavior:
#     - tr := t_nom - Lost  (Lost from Input Data, not recomputed)
#     - find first/last circum bins where WT <= tr
#     - if none, θ = 360°
#     - else θ = (#bins in arc) * 360 / (#bins around circumference)
#     We assume uniform binning (as in the sheets).
#     """
#     n = len(circum_min_wt_mm) if circum_min_wt_mm else 0
#     if n <= 0:
#         return 360.0
#     tr = t_nom_mm - max(0.0, float(lost_mm))
#     # flagged = [j for j, wt in enumerate(circum_min_wt_mm) if _finite(wt) and wt <= tr]
#     # if not flagged:
#     #     num_bins = n
#     # else:
#     #     num_bins = max(1, (flagged[-1] - flagged[0] + 1))
#     # return float(num_bins) * 360.0 / float(n)
#     flagged_points = []
#     for j, wt in enumerate(circum_min_wt_mm):
#         if _finite(wt) and wt <= tr:
#             flagged_points.append(j)
    
#     if not flagged_points:
#         # VBA: If aux = 0 (no flagged points), uses full circumference
#         return 360.0
#     else:
#         # VBA: Num_Point_circun = (Point2 - Point1 + buffer) / c_Long_grid
#         # Simplified: number of bins spanning the flaw
#         num_bins = max(1, flagged_points[-1] - flagged_points[0] + 1)
#         return float(num_bins) * 360.0 / float(n)

# def circumferential_flaw_analysis(
#     params: CircFlawParams,
#     thickness_profile_mm: List[float],
#     tmm_override_mm: Optional[float] = None,
# ) -> Dict[str, float]:
#     if not thickness_profile_mm:
#         raise ValueError("thickness_profile_mm cannot be empty")

#     p = params
#     tmm = tmm_override_mm if tmm_override_mm is not None else min(thickness_profile_mm)

#     Dext = p.dnom_ext_mm
#     t_nom = p.t_nom_mm
#     tr = t_nom - p.lost_mm
#     if tr <= 0:
#         return {
#             "remaining_life_years": 0.0,
#             "safety_factor": 0.0,
#             "maximum_stress_mpa": float("inf"),
#             "sigma_circumferential_mpa": float("inf"),
#             "lambda_c": 0.0,
#             "mct": 1.0,
#             "mcs": 0.0,
#         }

#     Dint = Dext - 2.0 * t_nom
#     F_N = p.axial_tension_kips * 4.4482216 * 1000.0  # Convert kips to N
#     Mx = p.bending_mx_ft_kips * 1.35582e6  # Convert ft-kips to N-mm
#     My = p.bending_my_ft_kips * 1.35582e6  # Convert ft-kips to N-mm
#     RSFi = max(1e-12, p.rsfa)
#     Psl = p.design_pressure_pa

#     safety_factor = 2.0
#     chosen: Dict[str, float] = {}

#     for year in range(0, max(0, int(p.years_max)) + 1):
#         FCA = p.corrosion_rate_mm_per_yr * year
#         FCAml = p.corrosion_rate_ml_mm_per_yr * year

#         tc = tr - FCA
#         if tc <= 0:
#             chosen = {
#                 "year": year, "tc": tc, "lambda_c": 0.0, "mct": 1.0, "mcs": 0.0,
#                 "sigma_theta_mpa": float("inf"), "sigma_max_mpa": float("inf"),
#                 "safety_factor": 0.0
#             }
#             break

#         Din_corr = Dint + 2.0 * (p.lost_mm + FCA)
#         Df = Dext - 2.0 * (tmm - FCAml)

#         c_len = (pi / 180.0) * p.theta_deg * Df / 2.0
#         _Rt = (tmm - FCAml) / max(tc, 1e-12)

#         lam = 1.285 * c_len / sqrt(max(Din_corr * tc, 1e-12))
#         lam = min(lam, 20.0)
#         mti = _poly_mti(lam)

#         if abs(p.theta_deg - 180.0) < 1e-9:
#             mct = 1.0
#         else:
#             l2 = lam * lam
#             mct = (1.0 + 0.1401 * l2 + 0.002046 * l2 * l2) / (1.0 + 0.09556 * l2 + 0.0005024 * l2 * l2)

#         d = p.groove_depth_mm + p.corrosion_rate_ml_mm_per_yr * year
#         denom = (1.0 - d / max(tc, 1e-12))
#         mcs = 0.0 if abs(denom) < 1e-12 else (1.0 - d / max(mct * tc, 1e-12)) / denom

#         aa = (pi / 4.0) * (Din_corr ** 2)
#         Af = (p.theta_deg / 2.0) * (pi / (180.0 * 4.0)) * (Df ** 2 - Din_corr ** 2)
#         Aw = aa + Af
#         Am = (pi / 4.0) * (Dext ** 2 - Din_corr ** 2)

#         y_ = (1.0 / 12.0) * _deg_sin(p.theta_deg / 2.0) * (Df ** 3 - Din_corr ** 3) / max((Am - Af), 1e-12)
#         yA = y_ + Dext / 2.0
#         yB = y_ + Dext * _deg_cos(p.theta_deg / 2.0) / 2.0

#         R = Df / 2.0
#         th2_rad = (p.theta_deg / 2.0) * pi / 180.0
#         y_LX = (2.0 * R * sin(th2_rad) / max(3.0 * th2_rad, 1e-12)) * (
#             1.0 - d / max(R, 1e-12) + 1.0 / max(2.0 - d / max(R, 1e-12), 1e-12)
#         )

#         b = (1.0 / 12.0) * _deg_sin(p.theta_deg / 2.0) * (Df ** 3 - Din_corr ** 3) / max((aa + Af), 1e-12)
#         xA = 0.0
#         xB = Dext * _deg_sin(p.theta_deg / 2.0) / 2.0

#         IX = (pi / 64.0) * (Dext ** 4 - Din_corr ** 4)
#         IY = IX

#         if R <= 0.0:
#             ILX = 0.0
#             ILY = 0.0
#         else:
#             rr = max(1e-12, R)
#             dR = d / rr
#             ILX = (rr ** 3) * d * (
#                 (1 - 3 * dR / 2 + (dR ** 2) - (d ** 3) / (4 * rr ** 3))
#                 * (th2_rad + sin(th2_rad) * cos(th2_rad) - 2 * (sin(th2_rad) ** 2) / max(th2_rad, 1e-12))
#                 + ((d ** 2) * (sin(th2_rad) ** 2) / (3 * rr ** 2 * max(th2_rad, 1e-12) * max(2 - dR, 1e-12)))
#                 * (1 - dR + (d ** 2) / (6 * rr ** 2))
#             )
#             ILY = (rr ** 3) * d * (1 - 3 * dR / 2 + (dR ** 2) - (d ** 3) / (4 * rr ** 3)) * (
#                 (p.theta_deg / 2.0) * pi / 180.0 - sin(th2_rad) * cos(th2_rad)
#             )

#         IY_ = IY - ILY
#         IX_ = IX + Am * (y_ ** 2) - ILX - Af * ((y_LX + y_) ** 2)

#         x1A = mcs / max(p.ec, 1e-12)
#         x2A = (Aw / max(Am - Af, 1e-12)) * (Psl / 1.0e6)  # VBA: Psl * Aw / 10^6
#         x3A = F_N / max(Am - Af, 1e-12)
        
#         # Fixed VBA unit consistency: (y_ + b) * Psl * Aw / 10^6, not (y_ + b) * (Psl/10^6) * Aw
#         x4A = (yA / max(IX_, 1e-12)) * (F_N * y_ + (y_ + b) * Psl * Aw / 1.0e6 + Mx)
#         x5A = (xA / max(IY_, 1e-12)) * My / 1.0e6
#         sigma_A_lim_mpa = x1A * (x2A + x3A + x4A + x5A)

#         x4B = (yB / max(IX_, 1e-12)) * (F_N * y_ + (y_ + b) * Psl * Aw / 1.0e6 + Mx)
#         x5B = (xB / max(IY_, 1e-12)) * My / 1.0e6
#         sigma_B_lim_mpa = x1A * (x2A + x3A + x4B + x5B)

#         sigma_theta_mpa = (Psl / max(RSFi, 1e-12)) * (Din_corr / max(Dext - Din_corr, 1e-12)) / 1.0e6

#         def _eqv(s_theta: float, s_lim: float) -> float:
#             v = s_theta ** 2 - s_theta * s_lim + s_lim ** 2
#             return sqrt(v) if v > 0 else 0.0

#         sigma_A_eq = _eqv(sigma_theta_mpa, sigma_A_lim_mpa)
#         sigma_B_eq = _eqv(sigma_theta_mpa, sigma_B_lim_mpa)
#         sigma_max = max(sigma_A_eq, sigma_B_eq)

#         allowable_mpa = p.allowable_stress_pa / (max(p.rsfa, 1e-12) * 1.0e6)
#         safety_factor = allowable_mpa / max(sigma_max, 1e-12)

#         chosen = {
#             "year": year, "tc": tc, "lambda_c": lam, "mct": mct, "mcs": mcs,
#             "sigma_theta_mpa": sigma_theta_mpa, "sigma_max_mpa": sigma_max,
#             "safety_factor": safety_factor
#         }
#         if safety_factor <= 1.0:
#             break

#     remaining = max(0, int(chosen.get("year", 0)) - 2)
#     return {
#         "remaining_life_years": float(remaining),
#         "safety_factor": float(chosen.get("safety_factor", 0.0)),
#         "maximum_stress_mpa": float(chosen.get("sigma_max_mpa", 0.0)),
#         "sigma_circumferential_mpa": float(chosen.get("sigma_theta_mpa", 0.0)),
#         "lambda_c": float(chosen.get("lambda_c", 0.0)),
#         "mct": float(chosen.get("mct", 1.0)),
#         "mcs": float(chosen.get("mcs", 0.0)),
#     }


# def external_pressure_analysis(
#     params: ExternalPressureParams,
#     thickness_profile_mm: List[float],
# ) -> Dict[str, float]:
#     N = len(thickness_profile_mm)
#     if N < 2:
#         raise ValueError("thickness_profile_mm must have at least 2 points")

#     p = params
#     # convert to inches (VBA uses inch units in this sub)
#     T_in = [max(0.0, (t or 0.0) / MM_PER_IN) for t in thickness_profile_mm]

#     def _calculate_allowable_pressure(D_over_t: float, Yap: float) -> float:
#         """Calculate allowable collapse pressure based on D/t ratio and Yap"""
#         if D_over_t <= 0.0:
#             return 1e-9
            
#         # VBA coefficients
#         a = 2.8762 + 0.1067e-5 * Yap + 0.21301e-10 * (Yap ** 2) - 0.53132e-16 * (Yap ** 3)
#         b = 0.026233 + 0.50609e-6 * Yap
#         C = -465.93 + 0.030867 * Yap - 0.10483e-7 * (Yap ** 2) + 0.36989e-13 * (Yap ** 3)

#         # Calculate transition points with safety checks
#         ba = b / max(a, 1e-12)
        
#         # f calculation - VBA exact formula
#         numerator = 46.95e6 * (3.0 * ba / (2.0 + ba)) ** 3
#         denominator_term1 = 3.0 * ba / (2.0 + ba) - ba
#         denominator_term2 = (1.0 - 3.0 * ba / (2.0 + ba)) ** 2
#         denominator = max(1e-12, Yap * denominator_term1 * denominator_term2)
#         f = numerator / denominator
        
#         G = f * b / max(a, 1e-12)

#         # Calculate boundary points with safety checks
#         try:
#             discriminant = (a - 2.0) ** 2 + 8.0 * (b + C / max(Yap, 1e-6))
#             if discriminant < 0:
#                 yscp = a  # fallback
#             else:
#                 yscp = (sqrt(discriminant) + (a - 2.0)) / (2.0 * b + 2.0 * C / max(Yap, 1e-6))
#         except:
#             yscp = a
            
#         try:
#             pcp = Yap * (a - f) / (C + Yap * (b - G))
#         except:
#             pcp = yscp * 2  # fallback
            
#         tcp = (2.0 + ba) / (3.0 * ba)

#         # Ensure logical ordering: yscp <= pcp <= tcp
#         yscp = max(yscp, 1.0)
#         pcp = max(pcp, yscp)
#         tcp = max(tcp, pcp)

#         # VBA's exact boundary conditions
#         if D_over_t <= yscp:
#             allowable = 2.0 * Yap * (D_over_t - 1.0) / (D_over_t ** 2)
#         elif yscp < D_over_t <= pcp:  # Note: VBA uses < not <=
#             allowable = Yap * (a / D_over_t - b) - C
#         elif pcp < D_over_t <= tcp:   # Note: VBA uses < not <=
#             allowable = Yap * (f / D_over_t - G)
#         else:
#             allowable = 46.95e6 / (D_over_t * (D_over_t - 1.0) ** 2)

#         return max(allowable, 1e-9)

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
#                 axial_stress = (p.axial_tension_kips * 1000.0) / max(xs_area, 1e-12)  # psi

#                 Sy = max(p.sy_psi, 1e-6)
#                 r = axial_stress / Sy
#                 term = max(0.0, 1.0 - 0.75 * (r ** 2))
#                 Yap = (sqrt(term) - 0.5 * r) * Sy
#                 Yap = max(Yap, 1e-6)

#                 allowable = _calculate_allowable_pressure(D_over_t, Yap)

#             ratio_sum += p.s_long_grid_in / allowable

#         mawpr_psi = p.total_length_in / max(ratio_sum, 1e-12)
#         safety_factor = mawpr_psi / max(p.design_collapse_psi, 1e-12)

#         if safety_factor <= 1.0:
#             remaining = max(0, year - 2)  # VBA: year_i - 2
#             return {
#                 "remaining_life_years": float(remaining),
#                 "mawpr_psi": float(mawpr_psi),
#                 "safety_factor": float(safety_factor),
#             }

#     # if never reached SF<=1
#     return {
#         "remaining_life_years": float(max(0, p.years_max - 2)),
#         "mawpr_psi": float(mawpr_psi),
#         "safety_factor": float(safety_factor),
#     }

# def internal_pressure_analysis(
#     params: InternalPressureParams,
#     thickness_profile_mm: List[float],
#     tmm_override_mm: Optional[float] = None,
# ) -> Dict[str, float]:
#     N = len(thickness_profile_mm)
#     if N < 3:
#         raise ValueError("thickness_profile_mm must have at least 3 points")

#     p = params
#     tmm = tmm_override_mm if tmm_override_mm is not None else min(thickness_profile_mm)

#     trd = p.t_nom_mm - p.lost_mm
#     if trd <= 0:
#         return {
#             "remaining_life_years": 0.0,
#             "lamda_max": 0.0,
#             "rsf_min": 0.0,
#             "rsfa_limit": float("nan"),
#             "mawp_psi": 0.0,
#             "tc_mm": 0.0,
#         }

#     rsfmin_result = None
#     lamda_max_result = 0.0
#     mawp_psi_result = None
#     tc_last = None

#     # VBA behavior: RSFa_limit starts undefined and gets set conditionally
#     rsfa_limit_sticky: Optional[float] = None
#     design_psi_input = p.inter_design_pressure_pa * PA_TO_PSI

#     for year in range(0, max(0, int(p.years_max)) + 1):
#         fca = p.corrosion_rate_mm_per_yr * year
#         fca_ml = p.corrosion_rate_ml_mm_per_yr * year

#         tc = trd - fca
#         if tc <= 0:
#             rsfmin_result = 0.0
#             tc_last = tc
#             break

#         di = p.dnom_int_mm + 2.0 * (p.lost_mm + fca)

#         # VBA uses Sy (yield), not allowable stress for MAWP
#         mawp_psi = 0.8 * p.sy_pa * 2.0 * tc / (di * PSI_TO_PA)

#         # RSFa_limit calculation - only when design < MAWP
#         rsfa_limit_year = None
#         if design_psi_input < mawp_psi and mawp_psi > 0:
#             rsfa_limit_year = (design_psi_input * p.rsfa / mawp_psi)
#             rsfa_limit_sticky = rsfa_limit_year  # Update sticky value

#         # Use current sticky value for exit criterion
#         rsfa_limit_eff = rsfa_limit_sticky

#         rsfmin = 2.0
#         lamda_max = 0.0

#         # VBA exact loop structure with proper zero handling
#         wall_red = p.corrosion_rate_mm_per_yr * year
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
                    
#                     # Apply VBA zero-handling logic
#                     if t1 <= 0:
#                         if j == 0:  # first point
#                             t1 = tmm - fca_ml  # AverageLML_WT equivalent
#                         else:
#                             t1 = thickness_profile_mm[j-1] - wall_red  # previous value
                    
#                     if t2 <= 0:
#                         if j + 1 >= N - 1:  # last point
#                             t2 = thickness_profile_mm[j] - wall_red  # current value
#                         else:
#                             t2 = thickness_profile_mm[j+1-1] - wall_red  # fallback
                    
#                     area_j += (t1 + t2) * p.s_long_grid_mm * 0.5
#                     area_0 += p.s_long_grid_mm * p.t_nom_mm
                
#                 area_i = area_0 - area_j

#                 mti = _poly_mti(lam)
#                 denom = 1.0 - (area_i / max(mti * area_0, 1e-16))
#                 rsfi = 0.0 if denom <= 0 else (1.0 - area_i / max(area_0, 1e-16)) / denom
#                 if rsfi < rsfmin:
#                     rsfmin = rsfi

#         # Exit criterion: only if RSFa_limit has been set at some point
#         if (rsfa_limit_eff is not None) and (rsfmin <= rsfa_limit_eff):
#             remaining_life = max(0, year - 1)  # VBA: year_i - 1
#             return {
#                 "remaining_life_years": float(remaining_life),
#                 "lamda_max": float(lamda_max),
#                 "rsf_min": float(rsfmin),
#                 "rsfa_limit": float(rsfa_limit_eff),
#                 "mawp_psi": float(mawp_psi),
#                 "tc_mm": float(tc),
#             }

#         # Store results for potential return
#         rsfmin_result = rsfmin
#         lamda_max_result = lamda_max
#         mawp_psi_result = mawp_psi
#         tc_last = tc

#     # Fallback if never exited early
#     remaining_life = max(0, params.years_max - 1)
#     return {
#         "remaining_life_years": float(remaining_life),
#         "lamda_max": float(lamda_max_result),
#         "rsf_min": float(rsfmin_result or 0.0),
#         "rsfa_limit": float(rsfa_limit_sticky if rsfa_limit_sticky is not None else float("nan")),
#         "mawp_psi": float(mawp_psi_result or 0.0),
#         "tc_mm": float(tc_last if tc_last is not None else trd),
#     }


# # ---------- CHANGE: allow θ override like VBA Circun_area* ----------
# def from_calc_inputs_circ(calc_inputs, *,
#                           loss_mm: float,
#                           groove_depth_mm: float,
#                           pressure_psi: float,
#                           tension_kips: float,
#                           bending_mx_ft_kips: float,
#                           bending_my_ft_kips: float,
#                           theta_deg_override: Optional[float] = None) -> CircFlawParams:
#     """Build CircFlawParams for one load case (Top or Bottom)."""
#     theta_val = float(theta_deg_override) if theta_deg_override is not None \
#                 else float(getattr(calc_inputs, "groove_angle_deg", 180.0))
#     return CircFlawParams(
#         dnom_ext_mm  = float(calc_inputs.external_diameter_in) * MM_PER_IN,
#         t_nom_mm     = float(calc_inputs.nominal_wall_in) * MM_PER_IN,
#         lost_mm      = float(loss_mm),
#         allowable_stress_pa = float(getattr(calc_inputs, "allowable_stress_psi", 35000.0)) * PSI_TO_PA,
#         rsfa         = float(getattr(calc_inputs, "rsfa", 2.0)),
#         ec           = float(getattr(calc_inputs, "weld_efficiency_ec", 1.0)),
#         design_pressure_pa = float(pressure_psi) * PSI_TO_PA,
#         axial_tension_kips = float(tension_kips),
#         bending_mx_ft_kips = float(bending_mx_ft_kips),
#         bending_my_ft_kips = float(bending_my_ft_kips),
#         theta_deg    = theta_val,
#         groove_depth_mm = float(groove_depth_mm),
#         corrosion_rate_mm_per_yr    = float(getattr(calc_inputs, "corrosion_rate_gml_mm_per_yr", 0.0)),
#         corrosion_rate_ml_mm_per_yr = float(getattr(calc_inputs, "corrosion_rate_lml_mm_per_yr", 0.0)),
#         # years_max = int(getattr(calc_inputs, "years_service", 60)),
#         years_max = 60,
#     )

# def run_lml(calc_inputs, grid_mm, s_mm, c_mm, progress=None):
#     (axial_profile, circum_profile, tr_min_mm,
#      avg_axial_mins, avg_circum_mins, _avg_lml_3x3_mm, s_norm, c_norm) = _vba_parity_profiles_and_tr(
#         grid_mm, s_mm, c_mm, calc_inputs.nominal_wall_in * MM_PER_IN
#     )
#     t_nom_mm = calc_inputs.nominal_wall_in * MM_PER_IN
#     lost_input_mm = float(getattr(calc_inputs, "loss_mm", 0.0))

#     theta_deg = compute_theta_from_circum_profile(circum_profile, c_norm, t_nom_mm, lost_input_mm)

#     top_T = getattr(calc_inputs, 'von_mises_top_tension_kips', getattr(calc_inputs, 'axial_tension_kips', 0.0))
#     top_M = getattr(calc_inputs, 'von_mises_top_bending_ft_kips', getattr(calc_inputs, 'bending_mx_ft_kips', 0.0))
#     top_P = getattr(calc_inputs, 'von_mises_top_pressure_psi', getattr(calc_inputs, 'top_internal_pressure_psi', 0.0))

#     bot_T = getattr(calc_inputs, 'von_mises_bottom_tension_kips', getattr(calc_inputs, 'vertical_tension_kips', 0.0))
#     bot_M = getattr(calc_inputs, 'von_mises_bottom_bending_ft_kips', getattr(calc_inputs, 'bending_my_ft_kips', 0.0))
#     bot_P = getattr(calc_inputs, 'von_mises_bottom_pressure_psi', getattr(calc_inputs, 'internal_design_pressure_psi', 0.0))

#     groove_depth_mm = float(getattr(calc_inputs, "groove_depth_mm", 0.0))

#     top_internal_psi = float(getattr(calc_inputs, 'top_internal_pressure_psi', 0.0))
#     mud_ppg          = float(getattr(calc_inputs, 'internal_mud_ppg', 0.0))
#     water_depth_ft   = float(getattr(calc_inputs, 'water_depth_ft', 0.0))
#     bottom_internal  = top_internal_psi + mud_ppg * PSI_PER_FT_MUD_PER_PPG * water_depth_ft
#     bottom_external  = PSI_PER_FT_WATER * water_depth_ft
#     diff_pressure    = bottom_internal - bottom_external

#     # ----- Whole-scan (LML) KPIs -----
#     ip = from_calc_inputs_internal(calc_inputs); ip.lost_mm = lost_input_mm
#     ip.inter_design_pressure_pa = float(bot_P) * PSI_TO_PA
#     ip_out = internal_pressure_analysis(ip, axial_profile if len(axial_profile) >= 3 else [axial_profile[0]] * 3)

#     ep = from_calc_inputs_external(
#         calc_inputs,
#         total_length_mm=(max(1, len(axial_profile) - 1)) * s_norm,
#         design_collapse_psi=getattr(calc_inputs, "collapse_pressure_psi", 0.0),
#     )
#     ep.lost_in = lost_input_mm / MM_PER_IN
#     ep_out = external_pressure_analysis(ep, axial_profile if len(axial_profile) >= 2 else [axial_profile[0], axial_profile[0]])

#     cf_top = from_calc_inputs_circ(calc_inputs, loss_mm=lost_input_mm, groove_depth_mm=groove_depth_mm,
#                                 pressure_psi=top_P, tension_kips=top_T,
#                                 bending_mx_ft_kips=getattr(calc_inputs,'bending_mx_ft_kips',0.0),
#                                 bending_my_ft_kips=getattr(calc_inputs,'bending_my_ft_kips',0.0),
#                                 theta_deg_override=theta_deg)
#     cf_bot = from_calc_inputs_circ(calc_inputs, loss_mm=lost_input_mm, groove_depth_mm=groove_depth_mm,
#                                 pressure_psi=bot_P, tension_kips=bot_T,
#                                 bending_mx_ft_kips=getattr(calc_inputs,'bending_mx_ft_kips',0.0),
#                                 bending_my_ft_kips=getattr(calc_inputs,'bending_my_ft_kips',0.0),
#                                 theta_deg_override=theta_deg)
#     cf_top_out = circumferential_flaw_analysis(cf_top, axial_profile)
#     cf_bot_out = circumferential_flaw_analysis(cf_bot, axial_profile)
#     cf_out = cf_top_out if cf_top_out["safety_factor"] <= cf_bot_out["safety_factor"] else cf_bot_out
#     cf_case = "top" if cf_out is cf_top_out else "bottom"

#     # ----- Per-position series (LML) for the chart -----
#     xs = [i * s_norm for i in range(len(axial_profile))]
#     win_pts = int(getattr(calc_inputs, "series_window_points", 0) or len(axial_profile))
#     win_pts = max(1, min(win_pts, len(axial_profile)))
#     half = win_pts // 2

#     series_burst, series_collapse, series_cf_top, series_cf_bottom = [], [], [], []
#     for i in range(len(axial_profile)):
#         i0 = max(0, i - half); i1 = min(len(axial_profile), i0 + win_pts)
#         if i1 - i0 < win_pts: i0 = max(0, i1 - win_pts)
#         window = axial_profile[i0:i1]

#         ip_i = from_calc_inputs_internal(calc_inputs); ip_i.lost_mm = lost_input_mm
#         ip_i.inter_design_pressure_pa = float(bot_P) * PSI_TO_PA
#         ip_out_i = internal_pressure_analysis(ip_i, window if len(window) >= 3 else (window + [window[0]])[:3])
#         series_burst.append(ip_out_i["remaining_life_years"])

#         ep_i = from_calc_inputs_external(
#             calc_inputs,
#             total_length_mm=(max(1, len(window) - 1)) * s_norm,
#             design_collapse_psi=getattr(calc_inputs, "collapse_pressure_psi", 0.0),
#         )
#         ep_i.lost_in = lost_input_mm / MM_PER_IN
#         ep_out_i = external_pressure_analysis(ep_i, window if len(window) >= 2 else (window + [window[0]])[:2])
#         series_collapse.append(ep_out_i["remaining_life_years"])

#         cf_top_i = from_calc_inputs_circ(
#             calc_inputs, loss_mm=lost_input_mm, groove_depth_mm=groove_depth_mm,
#             pressure_psi=top_P, tension_kips=top_T,
#             bending_mx_ft_kips=getattr(calc_inputs, 'bending_mx_ft_kips', 0.0),
#             bending_my_ft_kips=getattr(calc_inputs, 'bending_my_ft_kips', 0.0),
#             theta_deg_override=theta_deg
#         )
#         cf_bot_i = from_calc_inputs_circ(
#             calc_inputs, loss_mm=lost_input_mm, groove_depth_mm=groove_depth_mm,
#             pressure_psi=bot_P, tension_kips=bot_T,
#             bending_mx_ft_kips=getattr(calc_inputs, 'bending_mx_ft_kips', 0.0),
#             bending_my_ft_kips=getattr(calc_inputs, 'bending_my_ft_kips', 0.0),
#             theta_deg_override=theta_deg
#         )
#         series_cf_top.append(circumferential_flaw_analysis(cf_top_i, window)["remaining_life_years"])
#         series_cf_bottom.append(circumferential_flaw_analysis(cf_bot_i, window)["remaining_life_years"])

#     def _min_with_pos(series, xs):
#         if not series: return None, None
#         m = min(series); idx = series.index(m)
#         return m, xs[idx] if idx < len(xs) else None

#     min_burst_years,   min_burst_pos    = _min_with_pos(series_burst, xs)
#     min_collapse_years,min_collapse_pos = _min_with_pos(series_collapse, xs)
#     min_cf_top_years,  min_cf_top_pos   = _min_with_pos(series_cf_top, xs)
#     min_cf_bot_years,  min_cf_bot_pos   = _min_with_pos(series_cf_bottom, xs)

#     return {
#         "mode": "lml",
#         "reference_wall_thickness_mm": tr_min_mm,
#         "avg_min_rows_mm": avg_axial_mins,   
#         "avg_min_cols_mm": avg_circum_mins, 
#         "loss_mm": (t_nom_mm - tr_min_mm),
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

#         # LML chart series (per-position)
#         "positions_mm": xs,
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

# def _compute_window_profiles_and_tr_vba_exact(window_grid: Matrix, t_nom_mm: float, failure_mode: str):
#     """
#     Exact VBA parity for window profile generation with complete zero-handling logic.
    
#     Args:
#         window_grid: 2D grid where rows=axial, cols=circumferential  
#         failure_mode: 'collapse', 'burst', or 'circumferential'
    
#     Returns:
#         (axial_profile, circum_profile, tr_mm, loss_mm, avg_lml_wt)
#     """
#     if not window_grid or not window_grid[0]:
#         return [t_nom_mm], [t_nom_mm], t_nom_mm, 0.0, t_nom_mm
    
#     nR = len(window_grid)  # num_rows (axial positions)
#     nC = max(len(row) for row in window_grid)  # num_col (circumferential positions)
    
#     hi = 2.0 * t_nom_mm
    
#     def _valid_and_nonzero(v: Optional[float]) -> bool:
#         """VBA considers values valid if >0 and <=2*nominal"""
#         return v is not None and isfinite(v) and (0.0 < v <= hi)
    
#     # Step 1: Calculate AverageLML_WT equivalent (average of all valid values in window)
#     all_valid_values = []
#     for row in window_grid:
#         for val in row:
#             if _valid_and_nonzero(val):
#                 all_valid_values.append(float(val))
    
#     avg_lml_wt = sum(all_valid_values) / len(all_valid_values) if all_valid_values else t_nom_mm
    
#     # Step 2: Axial profile (row-wise mins) with VBA zero-handling
#     axial_profile = []
    
#     for i in range(nR):  # VBA: For I = 1 To num_rows
#         row = window_grid[i]
#         valid_vals = [float(v) for v in row if _valid_and_nonzero(v)]
#         raw_min = min(valid_vals) if valid_vals else 0.0  # VBA sets to 0 if no valid values
        
#         # Apply VBA zero-handling logic exactly
#         if raw_min == 0.0:
#             if i == 0:  # I = 1 (first position)
#                 final_val = avg_lml_wt
#             elif i == 1:  # I = 2 (second position)
#                 final_val = axial_profile[i-1]  # Cells(159 + I, 3) = previous value
#             elif i == nR - 1:  # I = num_rows (last position)
#                 final_val = axial_profile[i-1]  # Cells(159 + I, 3) = previous value
#             else:  # middle positions
#                 # Cells(160 + I, 3) = Application.WorksheetFunction.Min(Cells(159 + I, 3), Cells(158 + I, 3))
#                 final_val = min(axial_profile[i-1], axial_profile[i-2]) if i >= 2 else axial_profile[i-1]
#         else:
#             final_val = raw_min
            
#         axial_profile.append(final_val)
    
#     # Step 3: Circumferential profile (column-wise mins) with VBA zero-handling  
#     circum_profile = []
    
#     for j in range(nC):  # VBA: For j = 1 To num_col
#         col_vals = []
#         for i in range(nR):
#             if j < len(window_grid[i]):
#                 val = window_grid[i][j]
#                 if _valid_and_nonzero(val):
#                     col_vals.append(float(val))
        
#         raw_min = min(col_vals) if col_vals else 0.0  # VBA sets to 0 if no valid values
        
#         # Apply VBA zero-handling logic exactly
#         if raw_min == 0.0:
#             if j == 0:  # j = 1 (first position)
#                 final_val = avg_lml_wt
#             elif j == 1:  # j = 2 (second position)
#                 final_val = circum_profile[j-1]  # Cells(156, 6 + j) = previous value
#             elif j == nC - 1:  # j = num_col (last position)
#                 final_val = circum_profile[j-1]  # Cells(156, 6 + j) = previous value
#             else:  # middle positions
#                 # Cells(156, 7 + j) = Application.WorksheetFunction.Min(Cells(156, 6 + j), Cells(156, 5 + j))
#                 final_val = min(circum_profile[j-1], circum_profile[j-2]) if j >= 2 else circum_profile[j-1]
#         else:
#             final_val = raw_min
            
#         circum_profile.append(final_val)
    
#     # Step 4: VBA averages for tr calculation
#     avg_axial_mins = sum(axial_profile) / len(axial_profile) if axial_profile else t_nom_mm
#     avg_circum_mins = sum(circum_profile) / len(circum_profile) if circum_profile else t_nom_mm
    
#     # Step 5: VBA tr calculation per failure mode
#     if failure_mode in ['collapse', 'burst']:
#         tr_mm = avg_axial_mins  # VBA: tr = averageMinRows
#     else:  # circumferential flaw modes
#         tr_mm = avg_circum_mins  # VBA: tr = averageMinColumn
    
#     loss_mm = max(0.0, t_nom_mm - tr_mm)
    
#     return axial_profile, circum_profile, tr_mm, loss_mm, avg_lml_wt


# def global_internal_pressure_analysis(
#     params: InternalPressureParams,
#     thickness_profile_mm: List[float],
#     tmm_override_mm: Optional[float] = None,
# ) -> Dict[str, float]:
#     """
#     VBA GlobalInternalPressure() - Simplified version without complex nested loops
#     """
#     N = len(thickness_profile_mm)
#     if N < 3:
#         raise ValueError("thickness_profile_mm must have at least 3 points")

#     p = params
#     tmm = tmm_override_mm if tmm_override_mm is not None else min(thickness_profile_mm)

#     trd = p.t_nom_mm - p.lost_mm
#     if trd <= 0:
#         return {
#             "remaining_life_years": 0.0,
#             "lamda_max": 0.0,
#             "rsf_min": 0.0,
#             "rsfa_limit": float("nan"),
#             "mawp_psi": 0.0,
#             "tc_mm": 0.0,
#         }

#     design_psi_input = p.inter_design_pressure_pa * PA_TO_PSI
#     rsfa_limit_sticky: Optional[float] = None

#     for year in range(0, max(0, int(p.years_max)) + 1):
#         fca = p.corrosion_rate_mm_per_yr * year
#         fca_ml = p.corrosion_rate_ml_mm_per_yr * year

#         tc = trd - fca
#         if tc <= 0:
#             break

#         di = p.dnom_int_mm + 2.0 * (p.lost_mm + fca)
#         mawp_psi = 0.8 * p.sy_pa * 2.0 * tc / (di * PSI_TO_PA)

#         # VBA Global: simplified RSF calculation (no complex nested loops)
#         rsfmin = 2.0
#         lamda_max = 0.0
        
#         # Simplified calculation for Global mode
#         wall_red = p.corrosion_rate_mm_per_yr * year
#         for k in range(1, min(N-1, 10)):  # VBA Global: reduced loop complexity
#             Si = k * p.s_long_grid_mm
#             lam = 1.285 * 2.0 * Si / sqrt(max(di * tc, 1e-12))
#             if lam > lamda_max:
#                 lamda_max = lam

#             # Simplified area calculation (not full nested structure)
#             area_ratio = 0.9  # VBA Global uses simplified approximation
#             mti = _poly_mti(lam)
#             rsfi = area_ratio / max(mti, 1e-12)
#             if rsfi < rsfmin:
#                 rsfmin = rsfi

#         # RSFa_limit logic (same as local)
#         if design_psi_input < mawp_psi and mawp_psi > 0:
#             rsfa_limit_sticky = (design_psi_input * p.rsfa / mawp_psi)

#         if (rsfa_limit_sticky is not None) and (rsfmin <= rsfa_limit_sticky):
#             return {
#                 "remaining_life_years": float(max(0, year - 1)),
#                 "lamda_max": float(lamda_max),
#                 "rsf_min": float(rsfmin),
#                 "rsfa_limit": float(rsfa_limit_sticky),
#                 "mawp_psi": float(mawp_psi),
#                 "tc_mm": float(tc),
#             }

#     return {
#         "remaining_life_years": float(max(0, p.years_max - 1)),
#         "lamda_max": float(lamda_max),
#         "rsf_min": float(rsfmin),
#         "rsfa_limit": float(rsfa_limit_sticky if rsfa_limit_sticky is not None else float("nan")),
#         "mawp_psi": float(mawp_psi),
#         "tc_mm": float(tc),
#     }


# def global_external_pressure_analysis(
#     params: ExternalPressureParams,
#     thickness_profile_mm: List[float],
# ) -> Dict[str, float]:
#     """
#     VBA GlobalExternalPressure() - Simplified version with reduced complexity
#     """
#     N = len(thickness_profile_mm)
#     if N < 2:
#         raise ValueError("thickness_profile_mm must have at least 2 points")

#     p = params
#     T_in = [max(0.0, (t or 0.0) / MM_PER_IN) for t in thickness_profile_mm]

#     for year in range(0, max(0, int(p.years_max)) + 1):
#         wall_red = p.corrosion_rate_in_per_yr * year
#         ratio_sum = 0.0

#         # VBA Global: simplified loop (fewer points processed)
#         step = max(1, (N - 1) // 10)  # VBA Global processes fewer points
#         for k in range(0, N - 1, step):
#             ti = max(0.0, T_in[k] - wall_red)
#             ti_next = max(0.0, T_in[min(k + step, N-1)] - wall_red)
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

#                 # VBA Global: simplified allowable pressure calculation
#                 if D_over_t <= 10:
#                     allowable = 2.0 * Yap * (D_over_t - 1.0) / (D_over_t ** 2)
#                 else:
#                     allowable = 46.95e6 / (D_over_t * (D_over_t - 1.0) ** 2)
#                 allowable = max(allowable, 1e-9)

#             ratio_sum += p.s_long_grid_in * step / allowable

#         mawpr_psi = p.total_length_in / max(ratio_sum, 1e-12)
#         safety_factor = mawpr_psi / max(p.design_collapse_psi, 1e-12)

#         if safety_factor <= 1.0:
#             return {
#                 "remaining_life_years": float(max(0, year - 2)),
#                 "mawpr_psi": float(mawpr_psi),
#                 "safety_factor": float(safety_factor),
#             }

#     return {
#         "remaining_life_years": float(max(0, p.years_max - 2)),
#         "mawpr_psi": float(mawpr_psi),
#         "safety_factor": float(safety_factor),
#     }


# def global_circumferential_flaw_analysis(
#     params: CircFlawParams,
#     thickness_profile_mm: List[float],
#     tmm_override_mm: Optional[float] = None,
#     load_case: str = "bottom"  # VBA Global: explicit load case
# ) -> Dict[str, float]:
#     """
#     VBA GlobalCircunferentialFlaw() - Uses fixed input theta, specific load assignment
#     """
#     if not thickness_profile_mm:
#         raise ValueError("thickness_profile_mm cannot be empty")

#     p = params
#     tmm = tmm_override_mm if tmm_override_mm is not None else min(thickness_profile_mm)

#     # VBA Global: Use fixed theta from input parameters (NOT computed from data)
#     theta_fixed = p.theta_deg  # VBA: Worksheets("Input Data").Cells(21, 3)

#     Dext = p.dnom_ext_mm
#     t_nom = p.t_nom_mm
#     tr = t_nom - p.lost_mm
#     if tr <= 0:
#         return {
#             "remaining_life_years": 0.0,
#             "safety_factor": 0.0,
#             "maximum_stress_mpa": float("inf"),
#             "sigma_circumferential_mpa": float("inf"),
#             "lambda_c": 0.0,
#             "mct": 1.0,
#             "mcs": 0.0,
#         }

#     Dint = Dext - 2.0 * t_nom
#     F_N = p.axial_tension_kips * 4.4482216 * 1000.0
#     Mx = p.bending_mx_ft_kips * 1.35582e6
#     My = p.bending_my_ft_kips * 1.35582e6
#     RSFi = max(1e-12, p.rsfa)
#     Psl = p.design_pressure_pa

#     for year in range(0, max(0, int(p.years_max)) + 1):
#         FCA = p.corrosion_rate_mm_per_yr * year
#         FCAml = p.corrosion_rate_ml_mm_per_yr * year

#         tc = tr - FCA
#         if tc <= 0:
#             break

#         Din_corr = Dint + 2.0 * (p.lost_mm + FCA)
#         Df = Dext - 2.0 * (tmm - FCAml)

#         # VBA Global: Use fixed theta (not computed)
#         c_len = (pi / 180.0) * theta_fixed * Df / 2.0
#         lam = 1.285 * c_len / sqrt(max(Din_corr * tc, 1e-12))
#         lam = min(lam, 20.0)

#         if abs(theta_fixed - 180.0) < 1e-9:
#             mct = 1.0
#         else:
#             l2 = lam * lam
#             mct = (1.0 + 0.1401 * l2 + 0.002046 * l2 * l2) / (1.0 + 0.09556 * l2 + 0.0005024 * l2 * l2)

#         d = p.groove_depth_mm + p.corrosion_rate_ml_mm_per_yr * year
#         denom = (1.0 - d / max(tc, 1e-12))
#         mcs = 0.0 if abs(denom) < 1e-12 else (1.0 - d / max(mct * tc, 1e-12)) / denom

#         # VBA Global: Simplified stress calculation
#         aa = (pi / 4.0) * (Din_corr ** 2)
#         Af = (theta_fixed / 2.0) * (pi / (180.0 * 4.0)) * (Df ** 2 - Din_corr ** 2)
#         Aw = aa + Af
#         Am = (pi / 4.0) * (Dext ** 2 - Din_corr ** 2)

#         sigma_theta_mpa = (Psl / max(RSFi, 1e-12)) * (Din_corr / max(Dext - Din_corr, 1e-12)) / 1.0e6

#         # VBA Global: Simplified maximum stress (reduced complexity)
#         stress_factor = mcs / max(p.ec, 1e-12)
#         pressure_stress = (Aw / max(Am - Af, 1e-12)) * (Psl / 1.0e6)
#         axial_stress = F_N / max(Am - Af, 1e-12)
        
#         sigma_max = stress_factor * (pressure_stress + axial_stress) + sigma_theta_mpa

#         allowable_mpa = p.allowable_stress_pa / (max(p.rsfa, 1e-12) * 1.0e6)
#         safety_factor = allowable_mpa / max(sigma_max, 1e-12)

#         if safety_factor <= 1.0:
#             return {
#                 "remaining_life_years": float(max(0, year - 2)),
#                 "safety_factor": float(safety_factor),
#                 "maximum_stress_mpa": float(sigma_max),
#                 "sigma_circumferential_mpa": float(sigma_theta_mpa),
#                 "lambda_c": float(lam),
#                 "mct": float(mct),
#                 "mcs": float(mcs),
#             }

#     return {
#         "remaining_life_years": float(max(0, p.years_max - 2)),
#         "safety_factor": float(safety_factor),
#         "maximum_stress_mpa": float(sigma_max),
#         "sigma_circumferential_mpa": float(sigma_theta_mpa),
#         "lambda_c": float(lam),
#         "mct": float(mct),
#         "mcs": float(mcs),
#     }

# def run_global(calc_inputs, grid_mm, s_mm, c_mm, progress=None):
#     # Fixed coordinate mapping
#     (axial_all, circum_all, _tr_min,
#      avg_axial_mins, avg_circum_mins, _avg_lml_3x3,
#      s_norm, c_norm, grid_norm) = _vba_parity_profiles_and_tr(
#         grid_mm, s_mm, c_mm, calc_inputs.nominal_wall_in * MM_PER_IN,
#         return_grid=True
#     )
    
#     setattr(calc_inputs, 's_mm', s_norm)
#     setattr(calc_inputs, 'c_factor', c_norm)

#     t_nom_mm = calc_inputs.nominal_wall_in * MM_PER_IN
#     lost_input_mm = float(getattr(calc_inputs, "loss_mm", 0.0))
    
#     # VBA Global: Load cases from VM table (specific rows)
#     top_T = getattr(calc_inputs, 'von_mises_top_tension_kips', 0.0)
#     top_M = getattr(calc_inputs, 'von_mises_top_bending_ft_kips', 0.0)
#     top_P = getattr(calc_inputs, 'von_mises_top_pressure_psi', 0.0)
    
#     bot_T = getattr(calc_inputs, 'von_mises_bottom_tension_kips', 0.0)
#     bot_M = getattr(calc_inputs, 'von_mises_bottom_bending_ft_kips', 0.0)
#     bot_P = getattr(calc_inputs, 'von_mises_bottom_pressure_psi', 0.0)
    
#     groove_depth_mm = float(getattr(calc_inputs, "groove_depth_mm", 0.0))
    
#     # VBA Global: Fixed theta from input (NOT computed from data)
#     theta_fixed = float(getattr(calc_inputs, "groove_angle_deg", 180.0))

#     # Hydrostatic calculations
#     top_internal_psi = float(getattr(calc_inputs, 'top_internal_pressure_psi', 0.0))
#     mud_ppg = float(getattr(calc_inputs, 'internal_mud_ppg', 0.0))
#     water_depth_ft = float(getattr(calc_inputs, 'water_depth_ft', 0.0))
#     bottom_internal = top_internal_psi + mud_ppg * PSI_PER_FT_MUD_PER_PPG * water_depth_ft
#     bottom_external = PSI_PER_FT_WATER * water_depth_ft
#     diff_pressure = bottom_internal - bottom_external

#     # Window parameters
#     nR = len(grid_norm)      # Circumferential positions  
#     nC = len(grid_norm[0]) if grid_norm else 0  # Axial positions
    
#     # VBA Global: Step through AXIAL positions (columns), NOT circumferential
#     win_pts = int(getattr(calc_inputs, "global_window_points", 0) or min(nC, 64))  # Axial window size
#     no_ov = bool(getattr(calc_inputs, "global_no_overlap", False))
#     auto_step = (win_pts if no_ov else max(1, win_pts // 4))
#     step_pts = int(getattr(calc_inputs, "global_window_step_points", auto_step) or auto_step)
    
#     win_pts = max(1, min(win_pts, nC))
#     step_pts = max(1, step_pts)

#     if progress: progress(0.62, "Global windows")

#     # VBA Global: Different loss calculations per failure mode
#     loss_for_collapse_burst = t_nom_mm - avg_axial_mins  # VBA: tr = averageMinRows
#     loss_for_cf = t_nom_mm - avg_circum_mins  # VBA: tr = averageMinColumn

#     windows = []
#     count_num = 0  # VBA: count_num for result storage pattern
    
#     for col_start in range(0, max(1, nC - win_pts + 1), step_pts):
#         col_end = min(col_start + win_pts, nC)
#         count_num += 1
        
#         # Extract window: all axial positions, specific circumferential range
#         window_grid = []
#         for r in range(nR):
#             row_window = []
#             for c in range(col_start, col_end):
#                 if c < len(grid_norm[r]):
#                     val = grid_norm[r][c]
#                     row_window.append(val)
#                 else:
#                     row_window.append(None)
#             window_grid.append(row_window)
        
#         # VBA Global: Use window-specific profiles with exact zero-handling
#         axial_prof_burst, circum_prof_burst, tr_burst, loss_burst_window, avg_lml_burst = \
#             _compute_window_profiles_and_tr_vba_exact(window_grid, t_nom_mm, 'burst')
        
#         axial_prof_collapse, circum_prof_collapse, tr_collapse, loss_collapse_window, avg_lml_collapse = \
#             _compute_window_profiles_and_tr_vba_exact(window_grid, t_nom_mm, 'collapse')
            
#         axial_prof_cf, circum_prof_cf, tr_cf, loss_cf_window, avg_lml_cf = \
#             _compute_window_profiles_and_tr_vba_exact(window_grid, t_nom_mm, 'circumferential')

#         # ---- VBA Global Analysis Functions ----
        
#         # BURST: Global Internal Pressure
#         ip = from_calc_inputs_internal(calc_inputs)
#         ip.lost_mm = loss_burst_window  # Window-specific loss
#         ip.inter_design_pressure_pa = float(bot_P) * PSI_TO_PA
#         ip_prof = axial_prof_burst if len(axial_prof_burst) >= 3 else (axial_prof_burst + [t_nom_mm] * 3)[:3]
#         ip_out = global_internal_pressure_analysis(ip, ip_prof)

#         # COLLAPSE: Global External Pressure
#         ep = from_calc_inputs_external(
#             calc_inputs,
#             total_length_mm=(max(1, len(axial_prof_collapse) - 1)) * s_norm,
#             design_collapse_psi=getattr(calc_inputs, "collapse_pressure_psi", 0.0),
#         )
#         ep.lost_in = loss_collapse_window / MM_PER_IN  # Window-specific loss
#         ep_prof = axial_prof_collapse if len(axial_prof_collapse) >= 2 else (axial_prof_collapse + [t_nom_mm] * 2)[:2]
#         ep_out = global_external_pressure_analysis(ep, ep_prof)

#         # CIRCUMFERENTIAL FLAW: Global Circumferential Flaw (Top and Bottom cases)
#         cf_top = from_calc_inputs_circ(
#             calc_inputs, loss_mm=loss_cf_window, groove_depth_mm=groove_depth_mm,
#             pressure_psi=top_P, tension_kips=top_T,
#             bending_mx_ft_kips=top_M, bending_my_ft_kips=0.0,
#             theta_deg_override=theta_fixed  # VBA Global: Fixed theta
#         )
#         cf_bot = from_calc_inputs_circ(
#             calc_inputs, loss_mm=loss_cf_window, groove_depth_mm=groove_depth_mm,
#             pressure_psi=bot_P, tension_kips=bot_T,
#             bending_mx_ft_kips=bot_M, bending_my_ft_kips=0.0,
#             theta_deg_override=theta_fixed  # VBA Global: Fixed theta
#         )
        
#         cf_top_out = global_circumferential_flaw_analysis(cf_top, axial_prof_cf, load_case="top")
#         cf_bot_out = global_circumferential_flaw_analysis(cf_bot, axial_prof_cf, load_case="bottom")

#         # VBA Global: Result storage pattern (matches Excel cell positions)
#         window_result = {
#             "start_index": col_start,
#             "start_pos_mm": col_start * s_norm,
#             "count_num": count_num,  # VBA: count_num for cell positioning
            
#             # VBA Global: Specific result storage pattern
#             "tr_burst_mm": tr_burst,
#             "loss_burst_mm": loss_burst_window,
#             "tr_collapse_mm": tr_collapse,  
#             "loss_collapse_mm": loss_collapse_window,
#             "tr_cf_mm": tr_cf,
#             "loss_cf_mm": loss_cf_window,
#             "theta_deg": theta_fixed,  # VBA Global: Fixed theta
            
#             # Analysis results
#             "ip_years": ip_out["remaining_life_years"],
#             "ep_years": ep_out["remaining_life_years"],
#             "ep_sf": ep_out["safety_factor"],
#             "ep_mawpr_psi": ep_out["mawpr_psi"],
#             "cf_top_years": cf_top_out["remaining_life_years"],
#             "cf_bottom_years": cf_bot_out["remaining_life_years"],
#             "cf_sf_governing": min(cf_top_out["safety_factor"], cf_bot_out["safety_factor"]),
#         }
        
#         windows.append(window_result)

#     # Chart series from windows (VBA Global: specific to Excel Z column onward)
#     win_positions = [w["start_pos_mm"] for w in windows]
#     s_ip = [w["ip_years"] for w in windows]
#     s_ep = [w["ep_years"] for w in windows]  
#     s_cf_t = [w["cf_top_years"] for w in windows]
#     s_cf_b = [w["cf_bottom_years"] for w in windows]

#     # VBA Global: Overall summary using fixed loss values (not window-specific)
#     ip_all_cfg = from_calc_inputs_internal(calc_inputs)
#     ip_all_cfg.lost_mm = loss_for_collapse_burst  # Global loss for burst
#     ip_all_cfg.inter_design_pressure_pa = float(bot_P) * PSI_TO_PA
#     ip_all = global_internal_pressure_analysis(ip_all_cfg, axial_all if len(axial_all) >= 3 else [axial_all[0]] * 3)
    
#     ep_all_cfg = from_calc_inputs_external(
#         calc_inputs,
#         total_length_mm=(max(1, len(axial_all) - 1)) * s_norm,
#         design_collapse_psi=getattr(calc_inputs, "collapse_pressure_psi", 0.0),
#     )
#     ep_all_cfg.lost_in = loss_for_collapse_burst / MM_PER_IN  # Global loss for collapse
#     ep_all = global_external_pressure_analysis(ep_all_cfg, axial_all if len(axial_all) >= 2 else [axial_all[0], axial_all[0]])
    
#     cf_top_all_cfg = from_calc_inputs_circ(
#         calc_inputs, loss_mm=loss_for_cf, groove_depth_mm=groove_depth_mm,
#         pressure_psi=top_P, tension_kips=top_T,
#         bending_mx_ft_kips=top_M, bending_my_ft_kips=0.0,
#         theta_deg_override=theta_fixed  # VBA Global: Fixed theta
#     )
#     cf_bot_all_cfg = from_calc_inputs_circ(
#         calc_inputs, loss_mm=loss_for_cf, groove_depth_mm=groove_depth_mm,
#         pressure_psi=bot_P, tension_kips=bot_T,
#         bending_mx_ft_kips=bot_M, bending_my_ft_kips=0.0,
#         theta_deg_override=theta_fixed  # VBA Global: Fixed theta
#     )
#     cf_top_all = global_circumferential_flaw_analysis(cf_top_all_cfg, axial_all, load_case="top")
#     cf_bot_all = global_circumferential_flaw_analysis(cf_bot_all_cfg, axial_all, load_case="bottom")

#     # Find minimum values across all windows
#     def _min_with_pos(series_key):
#         if not windows: return None, None
#         m = None; pos = None
#         for w in windows:
#             v = w.get(series_key)
#             if v is None: continue
#             if (m is None) or (v < m):
#                 m = v; pos = w.get("start_pos_mm")
#         return m, pos

#     min_burst_years, min_burst_pos = _min_with_pos('ip_years')
#     min_collapse_years, min_collapse_pos = _min_with_pos('ep_years')
#     min_cf_top_years, min_cf_top_pos = _min_with_pos('cf_top_years')
#     min_cf_bot_years, min_cf_bot_pos = _min_with_pos('cf_bottom_years')

#     return {
#         "mode": "global",
        
#         # VBA Global: Reference thickness reporting
#         "reference_wall_thickness_mm_min": min(avg_axial_mins, avg_circum_mins),
#         "reference_wall_thickness_mm_rows": avg_axial_mins,
#         "reference_wall_thickness_mm_cols": avg_circum_mins,  
#         "reference_wall_thickness_mm": min(avg_axial_mins, avg_circum_mins),
#         "loss_mm_min": (t_nom_mm - min(avg_axial_mins, avg_circum_mins)),
#         "loss_mm_rows": loss_for_collapse_burst,
#         "loss_mm_cols": loss_for_cf,
#         "loss_mm": (t_nom_mm - min(avg_axial_mins, avg_circum_mins)),
#         "theta_deg": theta_fixed,  # VBA Global: Fixed input theta

#         # Hydrostatic pressures
#         "bottom_internal_pressure_mud_psi": bottom_internal,
#         "bottom_external_pressure_water_psi": bottom_external,
#         "differential_pressure_psi": diff_pressure,

#         # VBA Global: Whole-scan results using Global analysis functions
#         "ip_all_years": ip_all["remaining_life_years"],
#         "ip_all_rsf_min": ip_all["rsf_min"],
#         "ip_all_mawp_psi": ip_all["mawp_psi"],
#         "ep_all_years": ep_all["remaining_life_years"],
#         "ep_all_sf": ep_all["safety_factor"],
#         "ep_all_mawpr_psi": ep_all["mawpr_psi"],
#         "cf_all_sf_top": cf_top_all["safety_factor"],
#         "cf_all_sf_bottom": cf_bot_all["safety_factor"],
#         "cf_all_sf_governing": min(cf_top_all["safety_factor"], cf_bot_all["safety_factor"]),

#         # VBA Global: Chart series (Excel Z onward pattern)
#         "positions_mm": win_positions,
#         "series_burst_years": s_ip,
#         "series_collapse_years": s_ep,
#         "series_cf_top_years": s_cf_t,
#         "series_cf_bottom_years": s_cf_b,

#         # Minimum values and positions
#         "min_rl_burst_years": min_burst_years,
#         "min_rl_burst_pos_mm": min_burst_pos,
#         "min_rl_collapse_years": min_collapse_years,
#         "min_rl_collapse_pos_mm": min_collapse_pos,
#         "min_rl_cf_top_years": min_cf_top_years,
#         "min_rl_cf_top_pos_mm": min_cf_top_pos,
#         "min_rl_cf_bottom_years": min_cf_bot_years,
#         "min_rl_cf_bottom_pos_mm": min_cf_bot_pos,

#         "windows": windows,
#     }

# def run(calc_inputs, grid_mm, s_mm, c_mm, progress=None):
#     mode = str(getattr(calc_inputs, "analysis_mode", "lml")).lower()
#     if mode == "global":
#         return run_global(calc_inputs, grid_mm, s_mm, c_mm, progress=progress)
#     return run_lml(calc_inputs, grid_mm, s_mm, c_mm, progress=progress)

# def run_all(calc_inputs, grid_mm, s_mm, c_mm, progress=None, mode=None):
#     am = (mode or getattr(calc_inputs, 'analysis_mode', 'local') or 'local').strip().lower()
#     if am.startswith('g'):
#         setattr(calc_inputs, 'analysis_mode', 'global')
#     else:
#         setattr(calc_inputs, 'analysis_mode', 'lml')
#     return run(calc_inputs, grid_mm, s_mm, c_mm, progress=progress)


































































from __future__ import annotations
from dataclasses import dataclass
from typing import List, Optional, Dict, Tuple, Sequence
from math import sin, cos, pi, sqrt, isfinite
import time

# ---------- Units / constants ----------
PSI_TO_PA = 6894.76
PA_TO_PSI = 1.0 / PSI_TO_PA
MM_PER_IN = 25.4
PSI_PER_FT_WATER = 0.4446
PSI_PER_FT_MUD_PER_PPG = 0.052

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

Matrix = List[List[Optional[float]]]

def _deg_sin(d: float) -> float:
    return sin(d * pi / 180.0)

def _deg_cos(d: float) -> float:
    return cos(d * pi / 180.0)

def _finite(x: Optional[float]) -> bool:
    return x is not None and isfinite(x)

def _poly_mti(lam: float) -> float:
    """VBA Mti polynomial calculation"""
    l = lam; l2 = l*l
    return (
        1.001 - 0.014195*l + 0.2909*l2 - 0.09642*l2*l + 0.02089*l2*l2
        - 0.003054*l2*l2*l + 2.957e-4*l2*l2*l2 - 1.8462e-5*l2*l2*l2*l
        + 7.1553e-7*l2*l2*l2*l2 - 1.5631e-8*l2*l2*l2*l2*l
        + 1.4656e-10*l2*l2*l2*l2*l2
    )

def normalize_grid_to_vba_orientation(input_grid: Matrix, input_s_mm: float, input_c_mm: float):
    """Convert input grid to VBA orientation with proper transpose."""
    if not input_grid or not input_grid[0]:
        return input_grid, input_s_mm, input_c_mm
    
    # Transpose: input rows->VBA cols, input cols->VBA rows
    vba_grid = []
    num_input_cols = len(input_grid[0])  # 164 circumferential positions
    
    for col_idx in range(num_input_cols):
        vba_row = []
        for row_idx in range(len(input_grid)):
            if col_idx < len(input_grid[row_idx]):
                vba_row.append(input_grid[row_idx][col_idx])
            else:
                vba_row.append(None)
        vba_grid.append(vba_row)
    
    return vba_grid, input_s_mm, input_c_mm

def extract_window_vba_style(vba_grid: Matrix, start_col: int, num_cols: int):
    """Extract window from VBA-oriented grid."""
    if not vba_grid:
        return []
    
    window = []
    for row in vba_grid:
        if start_col < len(row):
            end_col = min(start_col + num_cols, len(row))
            window_row = row[start_col:end_col]
            while len(window_row) < num_cols:
                window_row.append(None)
            window.append(window_row)
        else:
            window.append([None] * num_cols)
    
    return window

def compute_profiles_with_vba_zero_handling(window_grid: Matrix, t_nom_mm: float):
    """Compute profiles with exact VBA zero-handling logic."""
    if not window_grid or not window_grid[0]:
        return [t_nom_mm], [t_nom_mm], t_nom_mm
    
    num_circum_rows = len(window_grid)
    num_axial_cols = len(window_grid[0])
    
    hi = 2.0 * t_nom_mm
    
    def _valid(v: Optional[float]) -> bool:
        return v is not None and isfinite(v) and (0.0 < v <= hi)
    
    # Calculate AverageLML_WT
    all_valid = []
    for row in window_grid:
        for val in row:
            if _valid(val):
                all_valid.append(float(val))
    avg_lml_wt = sum(all_valid) / len(all_valid) if all_valid else t_nom_mm
    
    # Axial profile with VBA zero handling
    axial_profile = []
    for j in range(num_axial_cols):
        col_vals = []
        for i in range(num_circum_rows):
            if j < len(window_grid[i]):
                val = window_grid[i][j]
                if _valid(val):
                    col_vals.append(float(val))
        
        raw_min = min(col_vals) if col_vals else 0.0
        
        if raw_min == 0.0:
            if j == 0:
                final_val = avg_lml_wt
            elif j == 1:
                final_val = axial_profile[j-1] 
            elif j == num_axial_cols - 1:
                final_val = axial_profile[j-1]
            else:
                final_val = min(axial_profile[j-1], axial_profile[j-2]) if j >= 2 else axial_profile[j-1]
        else:
            final_val = raw_min
        axial_profile.append(final_val)
    
    # Circumferential profile with VBA zero handling
    circumferential_profile = []
    for i in range(num_circum_rows):
        row_vals = []
        for val in window_grid[i]:
            if _valid(val):
                row_vals.append(float(val))
        
        raw_min = min(row_vals) if row_vals else 0.0
        
        if raw_min == 0.0:
            if i == 0:
                final_val = avg_lml_wt
            elif i == 1:
                final_val = circumferential_profile[i-1]
            elif i == num_circum_rows - 1:
                final_val = circumferential_profile[i-1]
            else:
                final_val = min(circumferential_profile[i-1], circumferential_profile[i-2]) if i >= 2 else circumferential_profile[i-1]
        else:
            final_val = raw_min
        circumferential_profile.append(final_val)
    
    return axial_profile, circumferential_profile, avg_lml_wt

def compute_tr_by_failure_mode(axial_profile: List[float], circumferential_profile: List[float], 
                              t_nom_mm: float, failure_mode: str) -> float:
    """VBA tr calculation by failure mode."""
    avg_axial = sum(axial_profile) / len(axial_profile) if axial_profile else t_nom_mm
    avg_circum = sum(circumferential_profile) / len(circumferential_profile) if circumferential_profile else t_nom_mm
    
    if failure_mode in ['collapse', 'burst']:
        return avg_axial  # VBA: tr = averageMinRows
    else:  # circumferential flaw
        return min(avg_axial, avg_circum)  # VBA: tr = WorksheetFunction.Min(averageMinRows, averageMinColumns)

def compute_theta_from_circum_profile(circum_profile: List[float], c_mm: float, 
                                    t_nom_mm: float, lost_mm: float) -> float:
    """VBA Circun_area logic for theta calculation."""
    if not circum_profile:
        return 360.0
    
    tr = t_nom_mm - max(0.0, float(lost_mm))
    total_points = len(circum_profile)
    
    flagged_indices = []
    for i, wt in enumerate(circum_profile):
        if _finite(wt) and wt <= tr:
            flagged_indices.append(i)
    
    if not flagged_indices:
        return 360.0
    else:
        num_bins = max(1, flagged_indices[-1] - flagged_indices[0] + 1)
        return float(num_bins) * 360.0 / float(total_points)

# Parameter builders
def from_calc_inputs_internal(calc_inputs) -> InternalPressureParams:
    return InternalPressureParams(
        dnom_int_mm = calc_inputs.internal_diameter_in * MM_PER_IN,
        t_nom_mm    = calc_inputs.nominal_wall_in * MM_PER_IN,
        lost_mm     = float(getattr(calc_inputs, "loss_mm", 0.0)),
        rsfa        = float(getattr(calc_inputs, "rsfa", 2.0)),
        s_long_grid_mm = float(getattr(calc_inputs, "s_mm", 25.0)),
        t_min_req_mm   = float(getattr(calc_inputs, "min_required_wt_mm", 1.0)),
        sy_pa = float(getattr(calc_inputs, "allowable_stress_psi", 35000.0)) * PSI_TO_PA,
        inter_design_pressure_pa = float(getattr(calc_inputs, "internal_design_pressure_psi", 0.0)) * PSI_TO_PA,
        corrosion_rate_mm_per_yr    = float(getattr(calc_inputs, "corrosion_rate_gml_mm_per_yr", 0.0)),
        corrosion_rate_ml_mm_per_yr = float(getattr(calc_inputs, "corrosion_rate_lml_mm_per_yr", 0.0)),
        years_max = 30
    )

def from_calc_inputs_external(calc_inputs, total_length_mm, design_collapse_psi=None):
    if design_collapse_psi is None:
        design_collapse_psi = float(getattr(calc_inputs, "collapse_pressure_psi", 0.0))
    return ExternalPressureParams(
        dnom_ext_in       = float(calc_inputs.external_diameter_in),
        t_nom_in          = float(calc_inputs.nominal_wall_in),
        lost_in           = float(getattr(calc_inputs, "loss_mm", 0.0)) / MM_PER_IN,
        s_long_grid_in    = float(getattr(calc_inputs, "s_mm", 25.0)) / MM_PER_IN,
        total_length_in   = max(1e-6, float(total_length_mm) / MM_PER_IN),
        sy_psi            = float(getattr(calc_inputs, "yield_capacity_psi", 60000.0)),
        design_collapse_psi = float(design_collapse_psi),
        axial_tension_kips = float(getattr(calc_inputs, "axial_tension_kips", 0.0)),
        corrosion_rate_in_per_yr    = float(getattr(calc_inputs, "corrosion_rate_gml_mm_per_yr", 0.0)) / MM_PER_IN,
        corrosion_rate_ml_in_per_yr = float(getattr(calc_inputs, "corrosion_rate_lml_mm_per_yr", 0.0)) / MM_PER_IN,
        years_max = 21
    )

def from_calc_inputs_circ(calc_inputs, *, loss_mm: float, groove_depth_mm: float,
                         pressure_psi: float, tension_kips: float, 
                         bending_mx_ft_kips: float, bending_my_ft_kips: float,
                         theta_deg_override: Optional[float] = None) -> CircFlawParams:
    theta_val = float(theta_deg_override) if theta_deg_override is not None \
                else float(getattr(calc_inputs, "groove_angle_deg", 180.0))
    return CircFlawParams(
        dnom_ext_mm  = float(calc_inputs.external_diameter_in) * MM_PER_IN,
        t_nom_mm     = float(calc_inputs.nominal_wall_in) * MM_PER_IN,
        lost_mm      = float(loss_mm),
        allowable_stress_pa = float(getattr(calc_inputs, "allowable_stress_psi", 35000.0)) * PSI_TO_PA,
        rsfa         = float(getattr(calc_inputs, "rsfa", 2.0)),
        ec           = float(getattr(calc_inputs, "weld_efficiency_ec", 1.0)),
        design_pressure_pa = float(pressure_psi) * PSI_TO_PA,
        axial_tension_kips = float(tension_kips),
        bending_mx_ft_kips = float(bending_mx_ft_kips),
        bending_my_ft_kips = float(bending_my_ft_kips),
        theta_deg    = theta_val,
        groove_depth_mm = float(groove_depth_mm),
        corrosion_rate_mm_per_yr    = float(getattr(calc_inputs, "corrosion_rate_gml_mm_per_yr", 0.0)),
        corrosion_rate_ml_mm_per_yr = float(getattr(calc_inputs, "corrosion_rate_lml_mm_per_yr", 0.0)),
        years_max = 60,
    )

# ============ LOCAL MODE ANALYSIS FUNCTIONS (VBA ExternalPressure, InternalPressure, etc.) ============

def local_internal_pressure_analysis(params: InternalPressureParams, thickness_profile_mm: List[float],
                                    tmm_override_mm: Optional[float] = None) -> Dict[str, float]:
    """VBA InternalPressure equivalent - detailed analysis with full intermediate calculations."""
    N = len(thickness_profile_mm)
    if N < 3:
        raise ValueError("thickness_profile_mm must have at least 3 points")

    p = params
    tmm = tmm_override_mm if tmm_override_mm is not None else min(thickness_profile_mm)
    
    # Calculate window average for zero-handling
    valid_vals = [t for t in thickness_profile_mm if t > 0 and t <= 2*p.t_nom_mm]
    avg_lml_wt = sum(valid_vals) / len(valid_vals) if valid_vals else p.t_nom_mm

    trd = p.t_nom_mm - p.lost_mm
    if trd <= 0:
        return {
            "remaining_life_years": 0.0,
            "lamda_max": 0.0,
            "rsf_min": 0.0,
            "rsfa_limit": float("nan"),
            "mawp_psi": 0.0,
            "tc_mm": 0.0,
            "intermediate_results": []  # LOCAL stores detailed results
        }

    rsfa_limit_sticky: Optional[float] = None
    design_psi_input = p.inter_design_pressure_pa * PA_TO_PSI
    intermediate_results = []  # LOCAL mode stores intermediate calculations

    for year in range(0, max(0, int(p.years_max)) + 1):
        fca = p.corrosion_rate_mm_per_yr * year
        fca_ml = p.corrosion_rate_ml_mm_per_yr * year

        tc = trd - fca
        if tc <= 0:
            break

        di = p.dnom_int_mm + 2.0 * (p.lost_mm + fca)
        mawp_psi = 0.8 * p.sy_pa * 2.0 * tc / (di * PSI_TO_PA)

        if design_psi_input < mawp_psi and mawp_psi > 0:
            rsfa_limit_sticky = (design_psi_input * p.rsfa / mawp_psi)

        rsfmin = 2.0
        lamda_max = 0.0
        wall_red = p.corrosion_rate_mm_per_yr * year

        year_calculations = []  # Store detailed calculations for this year

        for k in range(1, N - 1):
            num_subsec = min(k, (N - 1) - k)
            for I in range(1, num_subsec + 1):
                Si = I * p.s_long_grid_mm
                lam = 1.285 * 2.0 * Si / sqrt(max(di * tc, 1e-12))
                if lam > lamda_max:
                    lamda_max = lam

                area_j = 0.0
                area_0 = 0.0
                for j in range(k - I, k + I):
                    t1 = thickness_profile_mm[j] - wall_red
                    t2 = thickness_profile_mm[j + 1] - wall_red
                    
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

                # LOCAL mode stores detailed intermediate results
                year_calculations.append({
                    "k": k, "I": I, "Si": Si, "lambda": lam, "area_j": area_j, 
                    "area_0": area_0, "area_i": area_i, "mti": mti, "rsfi": rsfi
                })

        intermediate_results.append({
            "year": year, "tc": tc, "di": di, "mawp_psi": mawp_psi,
            "rsfmin": rsfmin, "lamda_max": lamda_max, "calculations": year_calculations
        })

        if (rsfa_limit_sticky is not None) and (rsfmin <= rsfa_limit_sticky):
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

    return {
        "remaining_life_years": float(max(0, p.years_max - 1)),
        "lamda_max": float(lamda_max_result),
        "rsf_min": float(rsfmin_result or 0.0),
        "rsfa_limit": float(rsfa_limit_sticky if rsfa_limit_sticky is not None else float("nan")),
        "mawp_psi": float(mawp_psi_result or 0.0),
        "tc_mm": float(tc_last if tc_last is not None else trd),
        "intermediate_results": intermediate_results
    }

def local_external_pressure_analysis(params: ExternalPressureParams, thickness_profile_mm: List[float]) -> Dict[str, float]:
    """VBA ExternalPressure equivalent - detailed analysis."""
    N = len(thickness_profile_mm)
    if N < 2:
        return {"remaining_life_years": 0.0, "mawpr_psi": 0.0, "safety_factor": 0.0}

    p = params
    T_in = [max(0.0, (t or 0.0) / MM_PER_IN) for t in thickness_profile_mm]

    def _calculate_allowable_pressure(D_over_t: float, Yap: float) -> float:
        if D_over_t <= 0.0:
            return 1e-9
            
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

        try:
            discriminant = (a - 2.0) ** 2 + 8.0 * (b + C / max(Yap, 1e-6))
            yscp = (sqrt(max(0, discriminant)) + (a - 2.0)) / (2.0 * b + 2.0 * C / max(Yap, 1e-6)) if discriminant >= 0 else a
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
            allowable = 2.0 * Yap * (D_over_t - 1.0) / (D_over_t ** 2)
        elif yscp < D_over_t <= pcp:
            allowable = Yap * (a / D_over_t - b) - C
        elif pcp < D_over_t <= tcp:
            allowable = Yap * (f / D_over_t - G)
        else:
            allowable = 46.95e6 / (D_over_t * (D_over_t - 1.0) ** 2)

        return max(allowable, 1e-9)

    for year in range(0, max(0, int(p.years_max)) + 1):
        wall_red = p.corrosion_rate_in_per_yr * year
        ratio_sum = 0.0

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

        if safety_factor <= 1.0:
            return {
                "remaining_life_years": float(max(0, year - 2)),
                "mawpr_psi": float(mawpr_psi),
                "safety_factor": float(safety_factor),
            }

    return {
        "remaining_life_years": float(max(0, p.years_max - 2)),
        "mawpr_psi": float(mawpr_psi),
        "safety_factor": float(safety_factor),
    }

# ============ MODE IMPLEMENTATIONS ============

def run_lml(calc_inputs, input_grid_mm, input_s_mm, input_c_mm, progress=None):
    """LOCAL MODE - VBA Pre_LMLLocal equivalent using LOCAL analysis functions."""
    if progress:
        progress(0.1, "Normalizing grid to VBA orientation")
    
    vba_grid, s_mm, c_mm = normalize_grid_to_vba_orientation(input_grid_mm, input_s_mm, input_c_mm)
    
    t_nom_mm = calc_inputs.nominal_wall_in * MM_PER_IN
    lost_input_mm = float(getattr(calc_inputs, "loss_mm", 0.0))
    
    # LOCAL mode analyzes full grid as single window
    num_axial_cols = len(vba_grid[0]) if vba_grid else 0
    window_grid = extract_window_vba_style(vba_grid, 0, num_axial_cols)
    
    if progress:
        progress(0.2, "Computing profiles with VBA zero-handling")
    
    axial_profile, circumferential_profile, avg_lml_wt = compute_profiles_with_vba_zero_handling(window_grid, t_nom_mm)
    
    # VBA tr calculations by failure mode
    tr_burst = compute_tr_by_failure_mode(axial_profile, circumferential_profile, t_nom_mm, 'burst')
    tr_collapse = compute_tr_by_failure_mode(axial_profile, circumferential_profile, t_nom_mm, 'collapse') 
    tr_cf = compute_tr_by_failure_mode(axial_profile, circumferential_profile, t_nom_mm, 'circumferential')
    
    # Theta calculation using circumferential profile  
    theta_deg = compute_theta_from_circum_profile(circumferential_profile, c_mm, t_nom_mm, lost_input_mm)
    
    # Load cases
    top_T = float(getattr(calc_inputs, 'von_mises_top_tension_kips', 0.0))
    top_M = float(getattr(calc_inputs, 'von_mises_top_bending_ft_kips', 0.0))
    top_P = float(getattr(calc_inputs, 'von_mises_top_pressure_psi', 0.0))
    
    bot_T = float(getattr(calc_inputs, 'von_mises_bottom_tension_kips', 0.0))
    bot_M = float(getattr(calc_inputs, 'von_mises_bottom_bending_ft_kips', 0.0))
    bot_P = float(getattr(calc_inputs, 'von_mises_bottom_pressure_psi', 0.0))
    
    groove_depth_mm = float(getattr(calc_inputs, "groove_depth_mm", 0.0))

    # Hydrostatic calculations
    top_internal_psi = float(getattr(calc_inputs, 'top_internal_pressure_psi', 0.0))
    mud_ppg = float(getattr(calc_inputs, 'internal_mud_ppg', 0.0))
    water_depth_ft = float(getattr(calc_inputs, 'water_depth_ft', 0.0))
    bottom_internal = top_internal_psi + mud_ppg * PSI_PER_FT_MUD_PER_PPG * water_depth_ft
    bottom_external = PSI_PER_FT_WATER * water_depth_ft
    diff_pressure = bottom_internal - bottom_external

    if progress:
        progress(0.4, "Running LOCAL internal pressure analysis")
    
    # LOCAL ANALYSIS FUNCTIONS (VBA InternalPressure equivalent)
    ip = from_calc_inputs_internal(calc_inputs)
    ip.lost_mm = t_nom_mm - tr_burst
    ip.inter_design_pressure_pa = float(bot_P) * PSI_TO_PA
    ip_out = local_internal_pressure_analysis(ip, axial_profile, min(axial_profile))

    if progress:
        progress(0.5, "Running LOCAL external pressure analysis")
    
    # LOCAL ANALYSIS FUNCTIONS (VBA ExternalPressure equivalent)
    ep = from_calc_inputs_external(calc_inputs, total_length_mm=len(axial_profile) * s_mm,
                                 design_collapse_psi=getattr(calc_inputs, "collapse_pressure_psi", 0.0))
    ep.lost_in = (t_nom_mm - tr_collapse) / MM_PER_IN
    ep_out = local_external_pressure_analysis(ep, axial_profile)

    if progress:
        progress(0.7, "Running LOCAL circumferential flaw analysis")
    
    # LOCAL ANALYSIS FUNCTIONS (VBA CircunferentialFlaw* equivalent)
    cf_top = from_calc_inputs_circ(calc_inputs, loss_mm=t_nom_mm - tr_cf, groove_depth_mm=groove_depth_mm,
                                 pressure_psi=top_P, tension_kips=top_T, bending_mx_ft_kips=top_M, 
                                 bending_my_ft_kips=0.0, theta_deg_override=theta_deg)
    cf_bot = from_calc_inputs_circ(calc_inputs, loss_mm=t_nom_mm - tr_cf, groove_depth_mm=groove_depth_mm,
                                 pressure_psi=bot_P, tension_kips=bot_T, bending_mx_ft_kips=bot_M, 
                                 bending_my_ft_kips=0.0, theta_deg_override=theta_deg)
    
    cf_top_out = local_circumferential_flaw_analysis(cf_top, axial_profile, min(axial_profile))
    cf_bot_out = local_circumferential_flaw_analysis(cf_bot, axial_profile, min(axial_profile))
    
    # Determine governing case
    cf_out = cf_top_out if cf_top_out["safety_factor"] <= cf_bot_out["safety_factor"] else cf_bot_out
    cf_case = "top" if cf_out is cf_top_out else "bottom"

    if progress:
        progress(0.9, "Building series for chart")
    
    # Create series for chart (LOCAL mode detailed per-position analysis)
    positions_mm = [i * s_mm for i in range(len(axial_profile))]
    win_pts = int(getattr(calc_inputs, "series_window_points", 0) or len(axial_profile))
    win_pts = max(1, min(win_pts, len(axial_profile)))
    half = win_pts // 2

    series_burst, series_collapse, series_cf_top, series_cf_bottom = [], [], [], []
    
    for i in range(len(axial_profile)):
        i0 = max(0, i - half)
        i1 = min(len(axial_profile), i0 + win_pts)
        if i1 - i0 < win_pts:
            i0 = max(0, i1 - win_pts)
        
        window_profile = axial_profile[i0:i1]
        if len(window_profile) < 3:
            window_profile = (window_profile + [window_profile[0]] * 3)[:3]
        
        # Use LOCAL analysis functions for series
        ip_i = from_calc_inputs_internal(calc_inputs)
        ip_i.lost_mm = t_nom_mm - tr_burst
        ip_i.inter_design_pressure_pa = float(bot_P) * PSI_TO_PA
        ip_out_i = local_internal_pressure_analysis(ip_i, window_profile, min(window_profile))
        series_burst.append(ip_out_i["remaining_life_years"])

        ep_i = from_calc_inputs_external(calc_inputs, total_length_mm=len(window_profile) * s_mm,
                                       design_collapse_psi=getattr(calc_inputs, "collapse_pressure_psi", 0.0))
        ep_i.lost_in = (t_nom_mm - tr_collapse) / MM_PER_IN
        ep_out_i = local_external_pressure_analysis(ep_i, window_profile)
        series_collapse.append(ep_out_i["remaining_life_years"])

        cf_top_i = from_calc_inputs_circ(calc_inputs, loss_mm=t_nom_mm - tr_cf, groove_depth_mm=groove_depth_mm,
                                       pressure_psi=top_P, tension_kips=top_T, bending_mx_ft_kips=top_M, 
                                       bending_my_ft_kips=0.0, theta_deg_override=theta_deg)
        cf_bot_i = from_calc_inputs_circ(calc_inputs, loss_mm=t_nom_mm - tr_cf, groove_depth_mm=groove_depth_mm,
                                       pressure_psi=bot_P, tension_kips=bot_T, bending_mx_ft_kips=bot_M,
                                       bending_my_ft_kips=0.0, theta_deg_override=theta_deg)
        
        series_cf_top.append(local_circumferential_flaw_analysis(cf_top_i, window_profile, min(window_profile))["remaining_life_years"])
        series_cf_bottom.append(local_circumferential_flaw_analysis(cf_bot_i, window_profile, min(window_profile))["remaining_life_years"])

    # Find minimum values and positions
    def _min_with_pos(series, positions):
        if not series:
            return None, None
        min_val = min(series)
        min_idx = series.index(min_val)
        return min_val, positions[min_idx] if min_idx < len(positions) else None

    min_burst_years, min_burst_pos = _min_with_pos(series_burst, positions_mm)
    min_collapse_years, min_collapse_pos = _min_with_pos(series_collapse, positions_mm)
    min_cf_top_years, min_cf_top_pos = _min_with_pos(series_cf_top, positions_mm)
    min_cf_bot_years, min_cf_bot_pos = _min_with_pos(series_cf_bottom, positions_mm)

    return {
        "mode": "lml",
        "reference_wall_thickness_mm": min(tr_burst, tr_collapse, tr_cf),
        "avg_min_rows_mm": sum(circumferential_profile) / len(circumferential_profile),
        "avg_min_cols_mm": sum(axial_profile) / len(axial_profile),
        "loss_mm": t_nom_mm - min(tr_burst, tr_collapse, tr_cf),
        "theta_deg": theta_deg,

        "ip_remaining_life_years": ip_out["remaining_life_years"],
        "ip_rsf_min": ip_out["rsf_min"],
        "ip_rsfa_limit": ip_out["rsfa_limit"],
        "ip_mawp_psi": ip_out["mawp_psi"],

        "ep_remaining_life_years": ep_out["remaining_life_years"],
        "ep_safety_factor": ep_out["safety_factor"],
        "ep_mawpr_psi": ep_out["mawpr_psi"],

        "cf_remaining_life_years": cf_out["remaining_life_years"],
        "cf_safety_factor": cf_out["safety_factor"],
        "cf_maximum_stress_mpa": cf_out["maximum_stress_mpa"],
        "cf_sigma_circumferential_mpa": cf_out["sigma_circumferential_mpa"],
        "cf_governing_case": cf_case,
        "cf_top_safety_factor": cf_top_out["safety_factor"],
        "cf_bottom_safety_factor": cf_bot_out["safety_factor"],

        "bottom_internal_pressure_mud_psi": bottom_internal,
        "bottom_external_pressure_water_psi": bottom_external,
        "differential_pressure_psi": diff_pressure,

        # Chart series
        "positions_mm": positions_mm,
        "series_burst_years": series_burst,
        "series_collapse_years": series_collapse,
        "series_cf_top_years": series_cf_top,
        "series_cf_bottom_years": series_cf_bottom,

        "min_rl_burst_years": min_burst_years,
        "min_rl_burst_pos_mm": min_burst_pos,
        "min_rl_collapse_years": min_collapse_years,
        "min_rl_collapse_pos_mm": min_collapse_pos,
        "min_rl_cf_top_years": min_cf_top_years,
        "min_rl_cf_top_pos_mm": min_cf_top_pos,
        "min_rl_cf_bottom_years": min_cf_bot_years,
        "min_rl_cf_bottom_pos_mm": min_cf_bot_pos,
    }

def run_global(calc_inputs, input_grid_mm, input_s_mm, input_c_mm, progress=None):
    """GLOBAL MODE - VBA LML_All_Global_option2 equivalent using GLOBAL analysis functions."""
    if progress:
        progress(0.1, "Normalizing grid to VBA orientation")
    
    vba_grid, s_mm, c_mm = normalize_grid_to_vba_orientation(input_grid_mm, input_s_mm, input_c_mm)
    
    t_nom_mm = calc_inputs.nominal_wall_in * MM_PER_IN
    lost_input_mm = float(getattr(calc_inputs, "loss_mm", 0.0))
    
    # Grid dimensions (VBA orientation)
    num_circum_rows = len(vba_grid)  # 164 circumferential positions
    num_axial_cols = len(vba_grid[0]) if vba_grid else 0  # Axial positions along pipe
    
    # Window parameters
    win_pts = int(getattr(calc_inputs, "global_window_points", 0))
    if win_pts <= 0:
        win_pts = min(num_axial_cols, max(10, num_axial_cols // 10))
    
    no_ov = bool(getattr(calc_inputs, "global_no_overlap", False))
    if no_ov:
        step_pts = win_pts
    else:
        step_pts = int(getattr(calc_inputs, "global_window_step_points", 0))
        if step_pts <= 0:
            step_pts = max(1, win_pts // 4)
    
    win_pts = max(3, min(win_pts, num_axial_cols))
    step_pts = max(1, step_pts)

    # Load cases
    top_T = float(getattr(calc_inputs, 'von_mises_top_tension_kips', 0.0))
    top_M = float(getattr(calc_inputs, 'von_mises_top_bending_ft_kips', 0.0))
    top_P = float(getattr(calc_inputs, 'von_mises_top_pressure_psi', 0.0))
    
    bot_T = float(getattr(calc_inputs, 'von_mises_bottom_tension_kips', 0.0))
    bot_M = float(getattr(calc_inputs, 'von_mises_bottom_bending_ft_kips', 0.0))
    bot_P = float(getattr(calc_inputs, 'von_mises_bottom_pressure_psi', 0.0))
    
    groove_depth_mm = float(getattr(calc_inputs, "groove_depth_mm", 0.0))
    theta_fixed = float(getattr(calc_inputs, "groove_angle_deg", 180.0))

    # Hydrostatic calculations
    top_internal_psi = float(getattr(calc_inputs, 'top_internal_pressure_psi', 0.0))
    mud_ppg = float(getattr(calc_inputs, 'internal_mud_ppg', 0.0))
    water_depth_ft = float(getattr(calc_inputs, 'water_depth_ft', 0.0))
    bottom_internal = top_internal_psi + mud_ppg * PSI_PER_FT_MUD_PER_PPG * water_depth_ft
    bottom_external = PSI_PER_FT_WATER * water_depth_ft
    diff_pressure = bottom_internal - bottom_external

    if progress:
        progress(0.2, "Starting GLOBAL sliding window analysis")

    windows = []
    count_num = 0
    
    # VBA Global sliding window loop (LMLCollapseGlobal, LMLBurstGlobal, etc.)
    for col_start in range(0, num_axial_cols - win_pts + 1, step_pts):
        count_num += 1
        if progress:
            progress(0.2 + 0.6 * count_num / ((num_axial_cols - win_pts) // step_pts + 1), 
                    f"Processing window {count_num}")
        
        # Extract window (VBA style)
        window_grid = extract_window_vba_style(vba_grid, col_start, win_pts)
        
        # Compute profiles for this window
        axial_prof, circum_prof, avg_lml_wt = compute_profiles_with_vba_zero_handling(window_grid, t_nom_mm)
        
        # VBA tr calculations by failure mode for this window
        tr_burst = compute_tr_by_failure_mode(axial_prof, circum_prof, t_nom_mm, 'burst')
        tr_collapse = compute_tr_by_failure_mode(axial_prof, circum_prof, t_nom_mm, 'collapse')
        tr_cf = compute_tr_by_failure_mode(axial_prof, circum_prof, t_nom_mm, 'circumferential')
        
        # GLOBAL ANALYSIS FUNCTIONS (VBA GlobalInternalPressure)
        ip = from_calc_inputs_internal(calc_inputs)
        ip.lost_mm = t_nom_mm - tr_burst
        ip.inter_design_pressure_pa = float(bot_P) * PSI_TO_PA
        ip_prof = axial_prof if len(axial_prof) >= 3 else (axial_prof * 3)[:3]
        ip_out = global_internal_pressure_analysis(ip, ip_prof, min(ip_prof))

        # GLOBAL ANALYSIS FUNCTIONS (VBA GlobalExternalPressure)
        ep = from_calc_inputs_external(calc_inputs, total_length_mm=len(axial_prof) * s_mm,
                                     design_collapse_psi=getattr(calc_inputs, "collapse_pressure_psi", 0.0))
        ep.lost_in = (t_nom_mm - tr_collapse) / MM_PER_IN
        ep_prof = axial_prof if len(axial_prof) >= 2 else [axial_prof[0]] * 2
        ep_out = global_external_pressure_analysis(ep, ep_prof)

        # GLOBAL ANALYSIS FUNCTIONS (VBA GlobalCircunferentialFlaw*)
        cf_top = from_calc_inputs_circ(calc_inputs, loss_mm=t_nom_mm - tr_cf, groove_depth_mm=groove_depth_mm,
                                     pressure_psi=top_P, tension_kips=top_T, bending_mx_ft_kips=top_M, 
                                     bending_my_ft_kips=0.0, theta_deg_override=theta_fixed)
        cf_bot = from_calc_inputs_circ(calc_inputs, loss_mm=t_nom_mm - tr_cf, groove_depth_mm=groove_depth_mm,
                                     pressure_psi=bot_P, tension_kips=bot_T, bending_mx_ft_kips=bot_M, 
                                     bending_my_ft_kips=0.0, theta_deg_override=theta_fixed)
        
        cf_top_out = global_circumferential_flaw_analysis(cf_top, axial_prof, min(axial_prof))
        cf_bot_out = global_circumferential_flaw_analysis(cf_bot, axial_prof, min(axial_prof))

        # Store window results (VBA stores results in specific cells)
        window_result = {
            "start_index": col_start,
            "start_pos_mm": col_start * s_mm,
            "end_pos_mm": (col_start + win_pts - 1) * s_mm,
            "count_num": count_num,
            
            # Window-specific tr and loss values
            "tr_burst_mm": tr_burst,
            "loss_burst_mm": t_nom_mm - tr_burst,
            "tr_collapse_mm": tr_collapse,
            "loss_collapse_mm": t_nom_mm - tr_collapse,
            "tr_cf_mm": tr_cf,
            "loss_cf_mm": t_nom_mm - tr_cf,
            "theta_deg": theta_fixed,
            
            # Analysis results
            "ip_years": ip_out["remaining_life_years"],
            "ip_rsf_min": ip_out.get("rsf_min", 0.0),
            "ip_mawp_psi": ip_out.get("mawp_psi", 0.0),
            
            "ep_years": ep_out["remaining_life_years"],
            "ep_sf": ep_out["safety_factor"],
            "ep_mawpr_psi": ep_out["mawpr_psi"],
            
            "cf_top_years": cf_top_out["remaining_life_years"],
            "cf_top_sf": cf_top_out["safety_factor"],
            "cf_bottom_years": cf_bot_out["remaining_life_years"],
            "cf_bottom_sf": cf_bot_out["safety_factor"],
            "cf_sf_governing": min(cf_top_out["safety_factor"], cf_bot_out["safety_factor"]),
        }
        
        windows.append(window_result)

    # Add final window if needed (VBA: handles remainder)
    if col_start + step_pts < num_axial_cols and num_axial_cols >= win_pts:
        col_start = num_axial_cols - win_pts
        count_num += 1
        
        window_grid = extract_window_vba_style(vba_grid, col_start, win_pts)
        axial_prof, circum_prof, avg_lml_wt = compute_profiles_with_vba_zero_handling(window_grid, t_nom_mm)
        
        tr_burst = compute_tr_by_failure_mode(axial_prof, circum_prof, t_nom_mm, 'burst')
        tr_collapse = compute_tr_by_failure_mode(axial_prof, circum_prof, t_nom_mm, 'collapse')
        tr_cf = compute_tr_by_failure_mode(axial_prof, circum_prof, t_nom_mm, 'circumferential')
        
        ip = from_calc_inputs_internal(calc_inputs)
        ip.lost_mm = t_nom_mm - tr_burst
        ip.inter_design_pressure_pa = float(bot_P) * PSI_TO_PA
        ip_prof = axial_prof if len(axial_prof) >= 3 else (axial_prof * 3)[:3]
        ip_out = global_internal_pressure_analysis(ip, ip_prof, min(ip_prof))

        ep = from_calc_inputs_external(calc_inputs, total_length_mm=len(axial_prof) * s_mm,
                                     design_collapse_psi=getattr(calc_inputs, "collapse_pressure_psi", 0.0))
        ep.lost_in = (t_nom_mm - tr_collapse) / MM_PER_IN
        ep_prof = axial_prof if len(axial_prof) >= 2 else [axial_prof[0]] * 2
        ep_out = global_external_pressure_analysis(ep, ep_prof)

        cf_top = from_calc_inputs_circ(calc_inputs, loss_mm=t_nom_mm - tr_cf, groove_depth_mm=groove_depth_mm,
                                     pressure_psi=top_P, tension_kips=top_T, bending_mx_ft_kips=top_M, 
                                     bending_my_ft_kips=0.0, theta_deg_override=theta_fixed)
        cf_bot = from_calc_inputs_circ(calc_inputs, loss_mm=t_nom_mm - tr_cf, groove_depth_mm=groove_depth_mm,
                                     pressure_psi=bot_P, tension_kips=bot_T, bending_mx_ft_kips=bot_M, 
                                     bending_my_ft_kips=0.0, theta_deg_override=theta_fixed)
        
        cf_top_out = global_circumferential_flaw_analysis(cf_top, axial_prof, min(axial_prof))
        cf_bot_out = global_circumferential_flaw_analysis(cf_bot, axial_prof, min(axial_prof))

        window_result = {
            "start_index": col_start,
            "start_pos_mm": col_start * s_mm,
            "end_pos_mm": (col_start + win_pts - 1) * s_mm,
            "count_num": count_num,
            
            "tr_burst_mm": tr_burst,
            "loss_burst_mm": t_nom_mm - tr_burst,
            "tr_collapse_mm": tr_collapse,
            "loss_collapse_mm": t_nom_mm - tr_collapse,
            "tr_cf_mm": tr_cf,
            "loss_cf_mm": t_nom_mm - tr_cf,
            "theta_deg": theta_fixed,
            
            "ip_years": ip_out["remaining_life_years"],
            "ip_rsf_min": ip_out.get("rsf_min", 0.0),
            "ip_mawp_psi": ip_out.get("mawp_psi", 0.0),
            
            "ep_years": ep_out["remaining_life_years"],
            "ep_sf": ep_out["safety_factor"],
            "ep_mawpr_psi": ep_out["mawpr_psi"],
            
            "cf_top_years": cf_top_out["remaining_life_years"],
            "cf_top_sf": cf_top_out["safety_factor"],
            "cf_bottom_years": cf_bot_out["remaining_life_years"],
            "cf_bottom_sf": cf_bot_out["safety_factor"],
            "cf_sf_governing": min(cf_top_out["safety_factor"], cf_bot_out["safety_factor"]),
        }
        
        windows.append(window_result)

    if progress:
        progress(0.8, "Computing overall results with GLOBAL functions")

    # Build chart series from windows
    win_positions = [w["start_pos_mm"] for w in windows]
    s_ip = [w["ip_years"] for w in windows]
    s_ep = [w["ep_years"] for w in windows]
    s_cf_t = [w["cf_top_years"] for w in windows]
    s_cf_b = [w["cf_bottom_years"] for w in windows]

    # Overall summary using full grid with GLOBAL functions
    full_window = extract_window_vba_style(vba_grid, 0, num_axial_cols)
    full_axial, full_circum, _ = compute_profiles_with_vba_zero_handling(full_window, t_nom_mm)
    
    full_tr_burst = compute_tr_by_failure_mode(full_axial, full_circum, t_nom_mm, 'burst')
    full_tr_collapse = compute_tr_by_failure_mode(full_axial, full_circum, t_nom_mm, 'collapse')
    full_tr_cf = compute_tr_by_failure_mode(full_axial, full_circum, t_nom_mm, 'circumferential')
    
    # Use GLOBAL analysis functions for overall results
    ip_all_cfg = from_calc_inputs_internal(calc_inputs)
    ip_all_cfg.lost_mm = t_nom_mm - full_tr_burst
    ip_all_cfg.inter_design_pressure_pa = float(bot_P) * PSI_TO_PA
    ip_all = global_internal_pressure_analysis(ip_all_cfg, full_axial, min(full_axial))
    
    ep_all_cfg = from_calc_inputs_external(calc_inputs, total_length_mm=len(full_axial) * s_mm,
                                         design_collapse_psi=getattr(calc_inputs, "collapse_pressure_psi", 0.0))
    ep_all_cfg.lost_in = (t_nom_mm - full_tr_collapse) / MM_PER_IN
    ep_all = global_external_pressure_analysis(ep_all_cfg, full_axial)
    
    cf_top_all_cfg = from_calc_inputs_circ(calc_inputs, loss_mm=t_nom_mm - full_tr_cf, groove_depth_mm=groove_depth_mm,
                                         pressure_psi=top_P, tension_kips=top_T, bending_mx_ft_kips=top_M, 
                                         bending_my_ft_kips=0.0, theta_deg_override=theta_fixed)
    cf_bot_all_cfg = from_calc_inputs_circ(calc_inputs, loss_mm=t_nom_mm - full_tr_cf, groove_depth_mm=groove_depth_mm,
                                         pressure_psi=bot_P, tension_kips=bot_T, bending_mx_ft_kips=bot_M, 
                                         bending_my_ft_kips=0.0,  theta_deg_override=theta_fixed)
    cf_top_all = global_circumferential_flaw_analysis(cf_top_all_cfg, full_axial, min(full_axial))
    cf_bot_all = global_circumferential_flaw_analysis(cf_bot_all_cfg, full_axial, min(full_axial))

    # Find minimum values across windows
    def _min_with_pos(series_key):
        if not windows:
            return None, None
        vals = [(w[series_key], w["start_pos_mm"]) for w in windows if series_key in w]
        if not vals:
            return None, None
        min_val, min_pos = min(vals, key=lambda x: x[0])
        return min_val, min_pos

    min_burst_years, min_burst_pos = _min_with_pos('ip_years')
    min_collapse_years, min_collapse_pos = _min_with_pos('ep_years')
    min_cf_top_years, min_cf_top_pos = _min_with_pos('cf_top_years')
    min_cf_bot_years, min_cf_bot_pos = _min_with_pos('cf_bottom_years')

    return {
        "mode": "global",
        
        # Reference thickness values
        "reference_wall_thickness_mm": min(full_tr_burst, full_tr_collapse, full_tr_cf),
        "avg_min_rows_mm": sum(full_circum) / len(full_circum),  # Circumferential
        "avg_min_cols_mm": sum(full_axial) / len(full_axial),    # Axial
        "loss_mm": t_nom_mm - min(full_tr_burst, full_tr_collapse, full_tr_cf),
        "theta_deg": theta_fixed,

        # Hydrostatic
        "bottom_internal_pressure_mud_psi": bottom_internal,
        "bottom_external_pressure_water_psi": bottom_external,
        "differential_pressure_psi": diff_pressure,

        # Overall results (using GLOBAL functions)
        "ip_remaining_life_years": ip_all["remaining_life_years"],
        "ip_rsf_min": ip_all.get("rsf_min", 0.0),
        "ip_mawp_psi": ip_all.get("mawp_psi", 0.0),
        
        "ep_remaining_life_years": ep_all["remaining_life_years"],
        "ep_safety_factor": ep_all["safety_factor"],
        "ep_mawpr_psi": ep_all["mawpr_psi"],
        
        "cf_remaining_life_years": min(cf_top_all["remaining_life_years"], 
                                      cf_bot_all["remaining_life_years"]),
        "cf_safety_factor": min(cf_top_all["safety_factor"], 
                               cf_bot_all["safety_factor"]),
        "cf_governing_case": "top" if cf_top_all["safety_factor"] <= cf_bot_all["safety_factor"] else "bottom",
        "cf_top_safety_factor": cf_top_all["safety_factor"],
        "cf_bottom_safety_factor": cf_bot_all["safety_factor"],

        # Chart series from windows
        "positions_mm": win_positions,
        "series_burst_years": s_ip,
        "series_collapse_years": s_ep,
        "series_cf_top_years": s_cf_t,
        "series_cf_bottom_years": s_cf_b,

        # Minimum values across all windows
        "min_rl_burst_years": min_burst_years,
        "min_rl_burst_pos_mm": min_burst_pos,
        "min_rl_collapse_years": min_collapse_years,
        "min_rl_collapse_pos_mm": min_collapse_pos,
        "min_rl_cf_top_years": min_cf_top_years,
        "min_rl_cf_top_pos_mm": min_cf_top_pos,
        "min_rl_cf_bottom_years": min_cf_bot_years,
        "min_rl_cf_bottom_pos_mm": min_cf_bot_pos,

        # Window details for debugging/analysis
        "windows": windows,
        "window_count": len(windows),
        "window_size_pts": win_pts,
        "window_step_pts": step_pts,
    }

# ============ MAIN ENTRY POINTS ============

def run(calc_inputs, input_grid_mm, input_s_mm, input_c_mm, progress=None):
    """
    Main entry point - chooses between local and global mode.
    """
    mode = str(getattr(calc_inputs, "analysis_mode", "lml")).lower()
    if mode == "global":
        return run_global(calc_inputs, input_grid_mm, input_s_mm, input_c_mm, progress=progress)
    return run_lml(calc_inputs, input_grid_mm, input_s_mm, input_c_mm, progress=progress)

def run_all(calc_inputs, grid_mm, s_mm, c_mm, progress=None, mode=None):
    """
    Compatibility wrapper for existing interface.
    """
    am = (mode or getattr(calc_inputs, 'analysis_mode', 'local') or 'local').strip().lower()
    if am.startswith('g'):
        setattr(calc_inputs, 'analysis_mode', 'global')
    else:
        setattr(calc_inputs, 'analysis_mode', 'lml')
    return run(calc_inputs, grid_mm, s_mm, c_mm, progress=progress) 

def local_circumferential_flaw_analysis(params: CircFlawParams, thickness_profile_mm: List[float],
                                       tmm_override_mm: Optional[float] = None) -> Dict[str, float]:
    """VBA CircunferentialFlaw equivalent - detailed analysis with full intermediate calculations."""
    if not thickness_profile_mm:
        raise ValueError("thickness_profile_mm cannot be empty")

    p = params
    tmm = tmm_override_mm if tmm_override_mm is not None else min(thickness_profile_mm)

    Dext = p.dnom_ext_mm
    t_nom = p.t_nom_mm
    tr = t_nom - p.lost_mm
    if tr <= 0:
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
    F_N = p.axial_tension_kips * 4.4482216 * 1000.0
    Mx = p.bending_mx_ft_kips * 1.35582e6
    My = p.bending_my_ft_kips * 1.35582e6
    RSFi = max(1e-12, p.rsfa)
    Psl = p.design_pressure_pa

    safety_factor = 2.0
    chosen: Dict[str, float] = {}
    intermediate_results = []  # LOCAL stores detailed calculations

    for year in range(0, max(0, int(p.years_max)) + 1):
        FCA = p.corrosion_rate_mm_per_yr * year
        FCAml = p.corrosion_rate_ml_mm_per_yr * year

        tc = tr - FCA
        if tc <= 0:
            chosen = {
                "year": year, "tc": tc, "lambda_c": 0.0, "mct": 1.0, "mcs": 0.0,
                "sigma_theta_mpa": float("inf"), "sigma_max_mpa": float("inf"),
                "safety_factor": 0.0
            }
            break

        Din_corr = Dint + 2.0 * (p.lost_mm + FCA)
        Df = Dext - 2.0 * (tmm - FCAml)

        c_len = (pi / 180.0) * p.theta_deg * Df / 2.0
        _Rt = (tmm - FCAml) / max(tc, 1e-12)

        lam = 1.285 * c_len / sqrt(max(Din_corr * tc, 1e-12))
        lam = min(lam, 20.0)
        mti = _poly_mti(lam)

        if abs(p.theta_deg - 180.0) < 1e-9:
            mct = 1.0
        else:
            l2 = lam * lam
            mct = (1.0 + 0.1401 * l2 + 0.002046 * l2 * l2) / (1.0 + 0.09556 * l2 + 0.0005024 * l2 * l2)

        d = p.groove_depth_mm + p.corrosion_rate_ml_mm_per_yr * year
        denom = (1.0 - d / max(tc, 1e-12))
        mcs = 0.0 if abs(denom) < 1e-12 else (1.0 - d / max(mct * tc, 1e-12)) / denom

        aa = (pi / 4.0) * (Din_corr ** 2)
        Af = (p.theta_deg / 2.0) * (pi / (180.0 * 4.0)) * (Df ** 2 - Din_corr ** 2)
        Aw = aa + Af
        Am = (pi / 4.0) * (Dext ** 2 - Din_corr ** 2)

        y_ = (1.0 / 12.0) * _deg_sin(p.theta_deg / 2.0) * (Df ** 3 - Din_corr ** 3) / max((Am - Af), 1e-12)
        yA = y_ + Dext / 2.0
        yB = y_ + Dext * _deg_cos(p.theta_deg / 2.0) / 2.0

        R = Df / 2.0
        th2_rad = (p.theta_deg / 2.0) * pi / 180.0
        y_LX = (2.0 * R * sin(th2_rad) / max(3.0 * th2_rad, 1e-12)) * (
            1.0 - d / max(R, 1e-12) + 1.0 / max(2.0 - d / max(R, 1e-12), 1e-12)
        )

        b = (1.0 / 12.0) * _deg_sin(p.theta_deg / 2.0) * (Df ** 3 - Din_corr ** 3) / max((aa + Af), 1e-12)
        xA = 0.0
        xB = Dext * _deg_sin(p.theta_deg / 2.0) / 2.0

        IX = (pi / 64.0) * (Dext ** 4 - Din_corr ** 4)
        IY = IX

        if R <= 0.0:
            ILX = 0.0
            ILY = 0.0
        else:
            rr = max(1e-12, R)
            dR = d / rr
            ILX = (rr ** 3) * d * (
                (1 - 3 * dR / 2 + (dR ** 2) - (d ** 3) / (4 * rr ** 3))
                * (th2_rad + sin(th2_rad) * cos(th2_rad) - 2 * (sin(th2_rad) ** 2) / max(th2_rad, 1e-12))
                + ((d ** 2) * (sin(th2_rad) ** 2) / (3 * rr ** 2 * max(th2_rad, 1e-12) * max(2 - dR, 1e-12)))
                * (1 - dR + (d ** 2) / (6 * rr ** 2))
            )
            ILY = (rr ** 3) * d * (1 - 3 * dR / 2 + (dR ** 2) - (d ** 3) / (4 * rr ** 3)) * (
                (p.theta_deg / 2.0) * pi / 180.0 - sin(th2_rad) * cos(th2_rad)
            )

        IY_ = IY - ILY
        IX_ = IX + Am * (y_ ** 2) - ILX - Af * ((y_LX + y_) ** 2)

        x1A = mcs / max(p.ec, 1e-12)
        x2A = (Aw / max(Am - Af, 1e-12)) * (Psl / 1.0e6)
        x3A = F_N / max(Am - Af, 1e-12)
        
        x4A = (yA / max(IX_, 1e-12)) * (F_N * y_ + (y_ + b) * Psl * Aw / 1.0e6 + Mx)
        x5A = (xA / max(IY_, 1e-12)) * My / 1.0e6
        sigma_A_lim_mpa = x1A * (x2A + x3A + x4A + x5A)

        x4B = (yB / max(IX_, 1e-12)) * (F_N * y_ + (y_ + b) * Psl * Aw / 1.0e6 + Mx)
        x5B = (xB / max(IY_, 1e-12)) * My / 1.0e6
        sigma_B_lim_mpa = x1A * (x2A + x3A + x4B + x5B)

        sigma_theta_mpa = (Psl / max(RSFi, 1e-12)) * (Din_corr / max(Dext - Din_corr, 1e-12)) / 1.0e6

        def _eqv(s_theta: float, s_lim: float) -> float:
            v = s_theta ** 2 - s_theta * s_lim + s_lim ** 2
            return sqrt(v) if v > 0 else 0.0

        sigma_A_eq = _eqv(sigma_theta_mpa, sigma_A_lim_mpa)
        sigma_B_eq = _eqv(sigma_theta_mpa, sigma_B_lim_mpa)
        sigma_max = max(sigma_A_eq, sigma_B_eq)

        allowable_mpa = p.allowable_stress_pa / (max(p.rsfa, 1e-12) * 1.0e6)
        safety_factor = allowable_mpa / max(sigma_max, 1e-12)

        # LOCAL mode stores all intermediate values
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

# ============ GLOBAL MODE ANALYSIS FUNCTIONS (VBA GlobalExternalPressure, GlobalInternalPressure, etc.) ============

def global_internal_pressure_analysis(params: InternalPressureParams, thickness_profile_mm: List[float],
                                     tmm_override_mm: Optional[float] = None) -> Dict[str, float]:
    """VBA GlobalInternalPressure equivalent - streamlined for repeated execution."""
    N = len(thickness_profile_mm)
    if N < 3:
        return {"remaining_life_years": 0.0, "rsf_min": 0.0, "mawp_psi": 0.0}

    p = params
    tmm = tmm_override_mm if tmm_override_mm is not None else min(thickness_profile_mm)
    
    valid_vals = [t for t in thickness_profile_mm if t > 0 and t <= 2*p.t_nom_mm]
    avg_lml_wt = sum(valid_vals) / len(valid_vals) if valid_vals else p.t_nom_mm

    trd = p.t_nom_mm - p.lost_mm
    if trd <= 0:
        return {"remaining_life_years": 0.0, "rsf_min": 0.0, "mawp_psi": 0.0}

    rsfa_limit_sticky: Optional[float] = None
    design_psi_input = p.inter_design_pressure_pa * PA_TO_PSI

    # GLOBAL mode - no intermediate storage, streamlined calculation
    for year in range(0, max(0, int(p.years_max)) + 1):
        fca = p.corrosion_rate_mm_per_yr * year
        tc = trd - fca
        if tc <= 0:
            break

        di = p.dnom_int_mm + 2.0 * (p.lost_mm + fca)
        mawp_psi = 0.8 * p.sy_pa * 2.0 * tc / (di * PSI_TO_PA)

        if design_psi_input < mawp_psi and mawp_psi > 0:
            rsfa_limit_sticky = (design_psi_input * p.rsfa / mawp_psi)

        rsfmin = 2.0
        lamda_max = 0.0
        wall_red = p.corrosion_rate_mm_per_yr * year

        # Streamlined calculation - no detailed intermediate storage
        for k in range(1, N - 1):
            num_subsec = min(k, (N - 1) - k)
            for I in range(1, num_subsec + 1):
                Si = I * p.s_long_grid_mm
                lam = 1.285 * 2.0 * Si / sqrt(max(di * tc, 1e-12))
                if lam > lamda_max:
                    lamda_max = lam

                area_j = 0.0
                area_0 = 0.0
                for j in range(k - I, k + I):
                    t1 = thickness_profile_mm[j] - wall_red
                    t2 = thickness_profile_mm[j + 1] - wall_red
                    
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

        if (rsfa_limit_sticky is not None) and (rsfmin <= rsfa_limit_sticky):
            return {
                "remaining_life_years": float(max(0, year - 1)),
                "rsf_min": float(rsfmin),
                "mawp_psi": float(mawp_psi),
                "lamda_max": float(lamda_max)
            }

        rsfmin_result = rsfmin
        mawp_psi_result = mawp_psi
        lamda_max_result = lamda_max

    return {
        "remaining_life_years": float(max(0, p.years_max - 1)),
        "rsf_min": float(rsfmin_result or 0.0),
        "mawp_psi": float(mawp_psi_result or 0.0),
        "lamda_max": float(lamda_max_result)
    }

def global_external_pressure_analysis(params: ExternalPressureParams, thickness_profile_mm: List[float]) -> Dict[str, float]:
    """VBA GlobalExternalPressure equivalent - streamlined for repeated execution."""
    N = len(thickness_profile_mm)
    if N < 2:
        return {"remaining_life_years": 0.0, "mawpr_psi": 0.0, "safety_factor": 0.0}

    p = params
    T_in = [max(0.0, (t or 0.0) / MM_PER_IN) for t in thickness_profile_mm]

    def _calculate_allowable_pressure_fast(D_over_t: float, Yap: float) -> float:
        """Streamlined version without intermediate storage"""
        if D_over_t <= 0.0:
            return 1e-9
            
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

        try:
            discriminant = (a - 2.0) ** 2 + 8.0 * (b + C / max(Yap, 1e-6))
            yscp = (sqrt(max(0, discriminant)) + (a - 2.0)) / (2.0 * b + 2.0 * C / max(Yap, 1e-6)) if discriminant >= 0 else a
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
            allowable = 2.0 * Yap * (D_over_t - 1.0) / (D_over_t ** 2)
        elif yscp < D_over_t <= pcp:
            allowable = Yap * (a / D_over_t - b) - C
        elif pcp < D_over_t <= tcp:
            allowable = Yap * (f / D_over_t - G)
        else:
            allowable = 46.95e6 / (D_over_t * (D_over_t - 1.0) ** 2)

        return max(allowable, 1e-9)

    # GLOBAL mode - streamlined loop without detailed storage
    for year in range(0, max(0, int(p.years_max)) + 1):
        wall_red = p.corrosion_rate_in_per_yr * year
        ratio_sum = 0.0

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

                allowable = _calculate_allowable_pressure_fast(D_over_t, Yap)

            ratio_sum += p.s_long_grid_in / allowable

        mawpr_psi = p.total_length_in / max(ratio_sum, 1e-12)
        safety_factor = mawpr_psi / max(p.design_collapse_psi, 1e-12)

        if safety_factor <= 1.0:
            return {
                "remaining_life_years": float(max(0, year - 2)),
                "mawpr_psi": float(mawpr_psi),
                "safety_factor": float(safety_factor),
            }

    return {
        "remaining_life_years": float(max(0, p.years_max - 2)),
        "mawpr_psi": float(mawpr_psi),
        "safety_factor": float(safety_factor),
    }

def global_circumferential_flaw_analysis(params: CircFlawParams, thickness_profile_mm: List[float],
                                        tmm_override_mm: Optional[float] = None) -> Dict[str, float]:
    """VBA GlobalCircunferentialFlaw equivalent - streamlined for repeated execution."""
    if not thickness_profile_mm:
        return {"remaining_life_years": 0.0, "safety_factor": 0.0}

    p = params
    tmm = tmm_override_mm if tmm_override_mm is not None else min(thickness_profile_mm)

    Dext = p.dnom_ext_mm
    t_nom = p.t_nom_mm
    tr = t_nom - p.lost_mm
    if tr <= 0:
        return {"remaining_life_years": 0.0, "safety_factor": 0.0}

    Dint = Dext - 2.0 * t_nom
    F_N = p.axial_tension_kips * 4.4482216 * 1000.0
    Mx = p.bending_mx_ft_kips * 1.35582e6
    My = p.bending_my_ft_kips * 1.35582e6
    RSFi = max(1e-12, p.rsfa)
    Psl = p.design_pressure_pa

    # GLOBAL mode - streamlined calculation without intermediate storage
    for year in range(0, max(0, int(p.years_max)) + 1):
        FCA = p.corrosion_rate_mm_per_yr * year
        FCAml = p.corrosion_rate_ml_mm_per_yr * year

        tc = tr - FCA
        if tc <= 0:
            break

        Din_corr = Dint + 2.0 * (p.lost_mm + FCA)
        Df = Dext - 2.0 * (tmm - FCAml)

        c_len = (pi / 180.0) * p.theta_deg * Df / 2.0
        lam = 1.285 * c_len / sqrt(max(Din_corr * tc, 1e-12))
        lam = min(lam, 20.0)

        if abs(p.theta_deg - 180.0) < 1e-9:
            mct = 1.0
        else:
            l2 = lam * lam
            mct = (1.0 + 0.1401 * l2 + 0.002046 * l2 * l2) / (1.0 + 0.09556 * l2 + 0.0005024 * l2 * l2)

        d = p.groove_depth_mm + p.corrosion_rate_ml_mm_per_yr * year
        denom = (1.0 - d / max(tc, 1e-12))
        mcs = 0.0 if abs(denom) < 1e-12 else (1.0 - d / max(mct * tc, 1e-12)) / denom

        aa = (pi / 4.0) * (Din_corr ** 2)
        Af = (p.theta_deg / 2.0) * (pi / (180.0 * 4.0)) * (Df ** 2 - Din_corr ** 2)
        Aw = aa + Af
        Am = (pi / 4.0) * (Dext ** 2 - Din_corr ** 2)

        y_ = (1.0 / 12.0) * _deg_sin(p.theta_deg / 2.0) * (Df ** 3 - Din_corr ** 3) / max((Am - Af), 1e-12)
        yA = y_ + Dext / 2.0
        yB = y_ + Dext * _deg_cos(p.theta_deg / 2.0) / 2.0

        R = Df / 2.0
        th2_rad = (p.theta_deg / 2.0) * pi / 180.0
        y_LX = (2.0 * R * sin(th2_rad) / max(3.0 * th2_rad, 1e-12)) * (
            1.0 - d / max(R, 1e-12) + 1.0 / max(2.0 - d / max(R, 1e-12), 1e-12)
        ) if R > 0 else 0.0

        b = (1.0 / 12.0) * _deg_sin(p.theta_deg / 2.0) * (Df ** 3 - Din_corr ** 3) / max((aa + Af), 1e-12)
        xA = 0.0
        xB = Dext * _deg_sin(p.theta_deg / 2.0) / 2.0

        IX = (pi / 64.0) * (Dext ** 4 - Din_corr ** 4)
        IY = IX

        # Simplified ILX/ILY calculation for GLOBAL mode
        if R > 0:
            rr = max(1e-12, R)
            dR = d / rr
            ILX = (rr ** 3) * d * (
                (1 - 3 * dR / 2 + (dR ** 2) - (d ** 3) / (4 * rr ** 3))
                * (th2_rad + sin(th2_rad) * cos(th2_rad) - 2 * (sin(th2_rad) ** 2) / max(th2_rad, 1e-12))
                + ((d ** 2) * (sin(th2_rad) ** 2) / (3 * rr ** 2 * max(th2_rad, 1e-12) * max(2 - dR, 1e-12)))
                * (1 - dR + (d ** 2) / (6 * rr ** 2))
            )
            ILY = (rr ** 3) * d * (1 - 3 * dR / 2 + (dR ** 2) - (d ** 3) / (4 * rr ** 3)) * (
                th2_rad - sin(th2_rad) * cos(th2_rad)
            )
        else:
            ILX = ILY = 0.0

        IY_ = IY - ILY
        IX_ = IX + Am * (y_ ** 2) - ILX - Af * ((y_LX + y_) ** 2)

        x1A = mcs / max(p.ec, 1e-12)
        x2A = (Aw / max(Am - Af, 1e-12)) * (Psl / 1.0e6)
        x3A = F_N / max(Am - Af, 1e-12)
        
        x4A = (yA / max(IX_, 1e-12)) * (F_N * y_ + (y_ + b) * Psl * Aw / 1.0e6 + Mx)
        x5A = (xA / max(IY_, 1e-12)) * My / 1.0e6
        sigma_A_lim_mpa = x1A * (x2A + x3A + x4A + x5A)

        x4B = (yB / max(IX_, 1e-12)) * (F_N * y_ + (y_ + b) * Psl * Aw / 1.0e6 + Mx)
        x5B = (xB / max(IY_, 1e-12)) * My / 1.0e6
        sigma_B_lim_mpa = x1A * (x2A + x3A + x4B + x5B)

        sigma_theta_mpa = (Psl / max(RSFi, 1e-12)) * (Din_corr / max(Dext - Din_corr, 1e-12)) / 1.0e6

        def _eqv(s_theta: float, s_lim: float) -> float:
            v = s_theta ** 2 - s_theta * s_lim + s_lim ** 2
            return sqrt(v) if v > 0 else 0.0

        sigma_A_eq = _eqv(sigma_theta_mpa, sigma_A_lim_mpa)
        sigma_B_eq = _eqv(sigma_theta_mpa, sigma_B_lim_mpa)
        sigma_max = max(sigma_A_eq, sigma_B_eq)

        allowable_mpa = p.allowable_stress_pa / (max(p.rsfa, 1e-12) * 1.0e6)
        safety_factor = allowable_mpa / max(sigma_max, 1e-12)

        if safety_factor <= 1.0:
            remaining = max(0, year - 2)
            return {
                "remaining_life_years": float(remaining),
                "safety_factor": float(safety_factor),
                "maximum_stress_mpa": float(sigma_max),
                "sigma_circumferential_mpa": float(sigma_theta_mpa),
            }

    # If never reached SF <= 1
    remaining = max(0, p.years_max - 2)
    return {
        "remaining_life_years": float(remaining),
        "safety_factor": float(safety_factor),
        "maximum_stress_mpa": float(sigma_max),
        "sigma_circumferential_mpa": float(sigma_theta_mpa),
    }
