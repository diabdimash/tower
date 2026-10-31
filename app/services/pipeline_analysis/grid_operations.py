# """Grid manipulation and profile computation operations."""

# from typing import List, Optional, Tuple
# from math import isfinite
# from .debug_utils import debug_print, debug_grid_shape, debug_profile

# Matrix = List[List[Optional[float]]]

# def normalize_grid_to_vba_orientation(input_grid: Matrix, input_s_mm: float, input_c_mm: float) -> Tuple[Matrix, float, float]:
#     """
#     CRITICAL FIX: Correctly transpose grid to match VBA orientation.
    
#     Input grid:
#     - Rows = Axial positions (along pipe length)
#     - Cols = Circumferential positions (around pipe)
    
#     VBA grid:
#     - Rows = Circumferential positions
#     - Cols = Axial positions
    
#     Therefore: Input[row][col] -> VBA[col][row]
#     """
#     debug_print("GRID_OPS", "Starting grid normalization")
#     debug_grid_shape(input_grid, "Input grid")
    
#     if not input_grid or not input_grid[0]:
#         debug_print("GRID_OPS", "Empty grid, returning as-is")
#         return input_grid, input_s_mm, input_c_mm
    
#     num_axial_positions = len(input_grid)  # Input rows
#     num_circum_positions = len(input_grid[0])  # Input columns (should be 164)
    
#     debug_print("GRID_OPS", "Input orientation", 
#                 f"axial={num_axial_positions}, circum={num_circum_positions}")
    
#     # Create VBA-oriented grid
#     vba_grid = []
    
#     # VBA rows = circumferential positions (input columns)
#     for circum_idx in range(num_circum_positions):
#         vba_row = []
#         # VBA columns = axial positions (input rows)
#         for axial_idx in range(num_axial_positions):
#             if circum_idx < len(input_grid[axial_idx]):
#                 vba_row.append(input_grid[axial_idx][circum_idx])
#             else:
#                 vba_row.append(None)
#         vba_grid.append(vba_row)
    
#     debug_grid_shape(vba_grid, "VBA-oriented grid")
#     debug_print("GRID_OPS", "VBA orientation", 
#                 f"rows(circum)={len(vba_grid)}, cols(axial)={len(vba_grid[0]) if vba_grid else 0}")
    
#     # In VBA orientation, s and c maintain their physical meaning:
#     # s_mm = step along axial direction (VBA columns)
#     # c_mm = step along circumferential direction (VBA rows)
#     return vba_grid, input_s_mm, input_c_mm

# def extract_window_vba_style(vba_grid: Matrix, start_col: int, num_cols: int) -> Matrix:
#     """
#     Extract a window from VBA-oriented grid.
#     Window moves along columns (axial direction).
#     """
#     debug_print("WINDOW", f"Extracting columns {start_col} to {start_col + num_cols - 1}")
    
#     if not vba_grid:
#         debug_print("WINDOW", "Empty grid")
#         return []
    
#     window = []
#     for row_idx, row in enumerate(vba_grid):
#         if start_col < len(row):
#             end_col = min(start_col + num_cols, len(row))
#             window_row = row[start_col:end_col]
#             # Pad if necessary
#             while len(window_row) < num_cols:
#                 window_row.append(None)
#             window.append(window_row)
#         else:
#             window.append([None] * num_cols)
    
#     debug_grid_shape(window, f"Extracted window")
#     return window

# # def compute_profiles_with_vba_zero_handling(window_grid: Matrix, t_nom_mm: float) -> Tuple[List[float], List[float], float]:
# #     """
# #     Compute axial and circumferential profiles with exact VBA zero-handling logic.
    
# #     Returns:
# #     - axial_profile: Min thickness along each axial position (VBA column)
# #     - circumferential_profile: Min thickness along each circumferential position (VBA row)
# #     - avg_lml_wt: Average of valid values for zero-handling
# #     """
# #     debug_print("PROFILES", "Computing profiles with VBA zero-handling")
    
# #     if not window_grid or not window_grid[0]:
# #         debug_print("PROFILES", "Empty window, using nominal thickness")
# #         return [t_nom_mm], [t_nom_mm], t_nom_mm
    
# #     num_circum_rows = len(window_grid)
# #     num_axial_cols = len(window_grid[0])
    
# #     debug_print("PROFILES", "Window dimensions", 
# #                 f"circum_rows={num_circum_rows}, axial_cols={num_axial_cols}")
    
# #     # Validity threshold
# #     hi = 2.0 * t_nom_mm
    
# #     def _valid(v: Optional[float]) -> bool:
# #         return v is not None and isfinite(v) and (0.0 < v <= hi)
    
# #     # Calculate average for zero-handling
# #     all_valid = []
# #     for row in window_grid:
# #         for val in row:
# #             if _valid(val):
# #                 all_valid.append(float(val))
    
# #     avg_lml_wt = sum(all_valid) / len(all_valid) if all_valid else t_nom_mm
# #     debug_print("PROFILES", "Average LML WT", f"{avg_lml_wt:.3f}")
    
# #     # Axial profile (min along each VBA column)
# #     axial_profile = []
# #     for col_idx in range(num_axial_cols):
# #         col_vals = []
# #         for row_idx in range(num_circum_rows):
# #             if col_idx < len(window_grid[row_idx]):
# #                 val = window_grid[row_idx][col_idx]
# #                 if _valid(val):
# #                     col_vals.append(float(val))
        
# #         raw_min = min(col_vals) if col_vals else 0.0
        
# #         # VBA zero-handling logic
# #         if raw_min == 0.0:
# #             if col_idx == 0:
# #                 final_val = avg_lml_wt
# #             elif col_idx == 1:
# #                 final_val = axial_profile[0]
# #             elif col_idx == num_axial_cols - 1:
# #                 final_val = axial_profile[-1]
# #             else:
# #                 # Use minimum of previous two values
# #                 final_val = min(axial_profile[col_idx-1], 
# #                               axial_profile[col_idx-2] if col_idx >= 2 else axial_profile[col_idx-1])
# #         else:
# #             final_val = raw_min
        
# #         axial_profile.append(final_val)
    
# #     debug_profile(axial_profile, "Axial profile")
    
# #     # Circumferential profile (min along each VBA row)
# #     circumferential_profile = []
# #     for row_idx in range(num_circum_rows):
# #         row_vals = []
# #         for val in window_grid[row_idx]:
# #             if _valid(val):
# #                 row_vals.append(float(val))
        
# #         raw_min = min(row_vals) if row_vals else 0.0
        
# #         # VBA zero-handling logic
# #         if raw_min == 0.0:
# #             if row_idx == 0:
# #                 final_val = avg_lml_wt
# #             elif row_idx == 1:
# #                 final_val = circumferential_profile[0]
# #             elif row_idx == num_circum_rows - 1:
# #                 final_val = circumferential_profile[-1]
# #             else:
# #                 # Use minimum of previous two values
# #                 final_val = min(circumferential_profile[row_idx-1],
# #                               circumferential_profile[row_idx-2] if row_idx >= 2 else circumferential_profile[row_idx-1])
# #         else:
# #             final_val = raw_min
        
# #         circumferential_profile.append(final_val)
    
# #     debug_profile(circumferential_profile, "Circumferential profile")
    
# #     return axial_profile, circumferential_profile, avg_lml_wt
# # def compute_profiles_with_vba_zero_handling(window_grid: Matrix, t_nom_mm: float) -> Tuple[List[float], List[float], float]:
# #     """
# #     Excel/VBA parity:
# #       - Work area = window_grid (rows=circum, cols=axial)
# #       - Seed AverageLML_WT = average of a clamped 3x3 neighborhood around the FIRST (top-left) occurrence
# #         of the global minimum of the work area (zeros INCLUDED).
# #       - Row minima -> circumferential profile (C161:..)
# #       - Column minima -> axial profile (H156:..)
# #       - Zero-handling logic identical to the macro (1st/2nd/last special cases; else = min(prev two))
# #       - No 'hi=2*t_nom' screening - Excel MIN/AVERAGE don’t filter high values.
# #     """
# #     # Empty window -> fall back to nominal
# #     if not window_grid or not window_grid[0]:
# #         return [t_nom_mm], [t_nom_mm], t_nom_mm

# #     R = len(window_grid)      # circum rows
# #     C = len(window_grid[0])   # axial cols

# #     def _num(v) -> bool:
# #         return v is not None and isfinite(v)

# #     # -------------------------------
# #     # 1) Seed AverageLML_WT (Excel: find global min cell, then 3x3 avg around it)
# #     # -------------------------------
# #     # Find FIRST (top-left) occurrence of the global minimum in the work area
# #     min_val = None
# #     min_pos = (0, 0)
# #     for i in range(R):
# #         row = window_grid[i]
# #         for j in range(C):
# #             v = row[j]
# #             if _num(v):
# #                 if min_val is None or v < min_val or (v == min_val and (i < min_pos[0] or (i == min_pos[0] and j < min_pos[1]))):
# #                     min_val = float(v)
# #                     min_pos = (i, j)

# #     # If the work area had no numeric values at all, seed with nominal
# #     if min_val is None:
# #         avg_lml_wt = t_nom_mm
# #     else:
# #         i0, j0 = min_pos
# #         # 3x3 neighborhood clamped to the work area (Excel's intended behavior)
# #         i_lo = max(0, i0 - 1); i_hi = min(R - 1, i0 + 1)
# #         j_lo = max(0, j0 - 1); j_hi = min(C - 1, j0 + 1)
# #         acc = 0.0
# #         cnt = 0
# #         for ii in range(i_lo, i_hi + 1):
# #             for jj in range(j_lo, j_hi + 1):
# #                 v = window_grid[ii][jj]
# #                 if _num(v):
# #                     acc += float(v)   # Excel AVERAGE includes zeros; we include them as 0.0 naturally
# #                     cnt += 1
# #         avg_lml_wt = (acc / cnt) if cnt else t_nom_mm

# #     # -------------------------------
# #     # 2) Column minima (axial profile) with VBA zero-handling
# #     # -------------------------------
# #     axial_profile: List[float] = []
# #     for j in range(C):
# #         # MIN over the column (no filtering by 'hi')
# #         col_vals = [float(window_grid[i][j]) for i in range(R) if _num(window_grid[i][j])]
# #         raw_min = min(col_vals) if col_vals else 0.0

# #         if raw_min == 0.0:
# #             if j == 0:
# #                 val = avg_lml_wt
# #             elif j == 1:
# #                 val = axial_profile[0]
# #             elif j == C - 1:
# #                 val = axial_profile[-1]
# #             else:
# #                 val = min(axial_profile[j - 1], axial_profile[j - 2])
# #         else:
# #             val = raw_min

# #         axial_profile.append(val)

# #     # -------------------------------
# #     # 3) Row minima (circumferential profile) with VBA zero-handling
# #     # -------------------------------
# #     circum_profile: List[float] = []
# #     for i in range(R):
# #         row_vals = [float(v) for v in window_grid[i] if _num(v)]
# #         raw_min = min(row_vals) if row_vals else 0.0

# #         if raw_min == 0.0:
# #             if i == 0:
# #                 val = avg_lml_wt
# #             elif i == 1:
# #                 val = circum_profile[0]
# #             elif i == R - 1:
# #                 val = circum_profile[-1]
# #             else:
# #                 val = min(circum_profile[i - 1], circum_profile[i - 2])
# #         else:
# #             val = raw_min

# #         circum_profile.append(val)

# #     return axial_profile, circum_profile, avg_lml_wt

# def compute_profiles_with_vba_zero_handling(window_grid: Matrix, t_nom_mm: float
#     ) -> Tuple[List[float], List[float], float]:
#     """
#     VBA parity for WT Data work area (rows=circum, cols=axial):
#       • Filter: include only 0 < v <= 2*Nominal (Excel’s collate step blanks the rest).
#       • AverageLML_WT seed = average of ALL valid values in the window.
#       • MIN per column -> axial profile; MIN per row -> circum profile.
#       • Zero-handling: if raw MIN==0 (no numeric in that line), use Excel’s special cases:
#            first -> AverageLML_WT
#            second -> previous
#            last -> previous
#            else -> min(previous, previous-1)
#     """
#     if not window_grid or not window_grid[0]:
#         return [t_nom_mm], [t_nom_mm], t_nom_mm

#     R, C = len(window_grid), len(window_grid[0])
#     hi = 2.0 * max(0.0, t_nom_mm)

#     def _valid(v) -> bool:
#         try:
#             fv = float(v)
#             return isfinite(fv) and (0.0 < fv <= hi)
#         except Exception:
#             return False

#     # global average seed (Excel-like)
#     vals = [float(window_grid[i][j])
#             for i in range(R) for j in range(C)
#             if _valid(window_grid[i][j])]
#     avg_lml_wt = (sum(vals)/len(vals)) if vals else t_nom_mm

#     # axial (per column MIN)
#     axial: List[float] = []
#     for j in range(C):
#         col = [float(window_grid[i][j]) for i in range(R) if _valid(window_grid[i][j])]
#         raw_min = min(col) if col else 0.0
#         if raw_min == 0.0:
#             if j == 0:
#                 val = avg_lml_wt
#             elif j == 1:
#                 val = axial[0]
#             elif j == C - 1:
#                 val = axial[-1]
#             else:
#                 val = min(axial[j-1], axial[j-2])
#         else:
#             val = raw_min
#         axial.append(val)

#     # circum (per row MIN)
#     circum: List[float] = []
#     for i in range(R):
#         row = [float(v) for v in window_grid[i] if _valid(v)]
#         raw_min = min(row) if row else 0.0
#         if raw_min == 0.0:
#             if i == 0:
#                 val = avg_lml_wt
#             elif i == 1:
#                 val = circum[0]
#             elif i == R - 1:
#                 val = circum[-1]
#             else:
#                 val = min(circum[i-1], circum[i-2])
#         else:
#             val = raw_min
#         circum.append(val)

#     return axial, circum, avg_lml_wt


# def compute_tr_by_failure_mode(axial_profile: List[float], 
#                               circumferential_profile: List[float],
#                               t_nom_mm: float, 
#                               failure_mode: str) -> float:
#     """Compute reference thickness based on failure mode (VBA logic)."""
    
#     avg_axial = sum(axial_profile) / len(axial_profile) if axial_profile else t_nom_mm
#     avg_circum = sum(circumferential_profile) / len(circumferential_profile) if circumferential_profile else t_nom_mm
    
#     debug_print("TR_CALC", f"Average thicknesses for {failure_mode}", 
#                 f"axial={avg_axial:.3f}, circum={avg_circum:.3f}")
    
#     if failure_mode in ['collapse', 'burst']:
#         # VBA: tr = averageMinRows (which is actually axial in VBA orientation)
#         tr = avg_axial
#     else:  # circumferential flaw modes
#         # VBA: tr = WorksheetFunction.Min(averageMinRows, averageMinColumns)
#         tr = min(avg_axial, avg_circum)
    
#     debug_print("TR_CALC", f"TR for {failure_mode}", f"{tr:.3f}")
#     return tr

# # def compute_theta_from_circum_profile(circum_profile: List[float], 
# #                                      c_mm: float,
# #                                      t_nom_mm: float, 
# #                                      lost_mm: float) -> float:
# #     """Calculate theta angle from circumferential profile (VBA Circun_area logic)."""
    
# #     debug_print("THETA", "Computing theta from circumferential profile")
    
# #     if not circum_profile:
# #         debug_print("THETA", "Empty profile, returning 360°")
# #         return 360.0
    
# #     tr = t_nom_mm - max(0.0, float(lost_mm))
# #     total_points = len(circum_profile)
    
# #     debug_print("THETA", "Parameters", f"tr={tr:.3f}, total_points={total_points}")
    
# #     # Find indices where thickness <= tr
# #     flagged_indices = []
# #     for i, wt in enumerate(circum_profile):
# #         if wt is not None and isfinite(wt) and wt <= tr:
# #             flagged_indices.append(i)
    
# #     if not flagged_indices:
# #         debug_print("THETA", "No flagged points, returning 360°")
# #         return 360.0
    
# #     # Calculate angular extent
# #     num_flagged = len(flagged_indices)
# #     first_idx = flagged_indices[0]
# #     last_idx = flagged_indices[-1]
# #     span = last_idx - first_idx + 1
    
# #     theta = float(span) * 360.0 / float(total_points)
    
# #     debug_print("THETA", "Calculation", 
# #                 f"flagged={num_flagged}, span={span}, theta={theta:.1f}°")
    
# #     return theta

# # def compute_theta_from_circum_profile(circum_profile,c_mm, t_nom_mm, loss_mm):
# #     if not circum_profile: return 360.0
# #     tr = t_nom_mm - max(0.0, float(loss_mm))
# #     N = len(circum_profile)
# #     flagged = [i for i, wt in enumerate(circum_profile) if wt is not None and wt <= tr]
# #     if not flagged: return 360.0
# #     first, last = flagged[0], flagged[-1]
# #     # Excel uses neighbors Point1-1 and Point2+1, clamped to [0, N-1]
# #     start = max(0, first - 1)
# #     end   = min(N - 1, last + 1)
# #     count = end - start + 1
# #     return count * 360.0 / N

# # def compute_theta_from_circum_profile(circum_profile, c_mm, t_nom_mm, loss_mm):
# #     if not circum_profile:
# #         return 360.0
# #     tr = t_nom_mm - max(0.0, float(loss_mm))
# #     N  = len(circum_profile)

# #     # Flag where WT <= tr (year=0 in VBA)
# #     flagged = [i for i, wt in enumerate(circum_profile) if wt is not None and wt <= tr]

# #     if not flagged:
# #         return 360.0

# #     first, last = flagged[0], flagged[-1]

# #     # VBA’s Point1/Point2 neighboring expansion (with the “Point1=2” guard baked in)
# #     start = max(0, (first if first != 0 else 1) - 1)   # Point1-1 (guard when first==0)
# #     end   = min(N - 1, last + 1)                       # Point2+1

# #     count = end - start + 1
# #     return count * 360.0 / N

# from math import isfinite

# def compute_theta_from_circum_profile(circum_profile, c_mm, t_nom_mm, loss_mm):
#     """
#     Excel/VBA Circun_area logic:
#       • Compare pairwise mins between adjacent circum nodes (segments 1..N-1).
#       • Flag segments with thickness <= tr (tr = t_nom - loss at year 0).
#       • If any, expand to nodes (Point1-1 .. Point2+1) with guard: if Point1==1 -> set Point1=2.
#       • theta = intervals * 360 / N, clamped to [360/N, 360].
#     """
#     if not circum_profile:
#         return 360.0

#     tr = t_nom_mm - max(0.0, float(loss_mm))
#     N  = len(circum_profile)
#     if N < 2:
#         return 360.0

#     # segments 1..N-1 (use 1-based indices like VBA when we reason about boundaries)
#     seg_min = []
#     for k in range(N - 1):
#         a = circum_profile[k]
#         b = circum_profile[k + 1]
#         if a is None or b is None:
#             continue
#         try:
#             v = float(min(a, b))
#             if isfinite(v):
#                 seg_min.append((k + 1, v))  # (segment_index_1based, value)
#         except Exception:
#             pass

#     flagged = [idx for (idx, v) in seg_min if v <= tr]
#     if not flagged:
#         return 360.0

#     first_seg = flagged[0]
#     last_seg  = flagged[-1]

#     # VBA guard: If Point1 = 1 Then Point1 = 2
#     if first_seg == 1:
#         first_seg = 2

#     # Expand segments back to nodes: (Point1−1) .. (Point2+1), 1-based nodes
#     start_node = max(1, first_seg - 1)
#     end_node   = min(N, last_seg + 1)

#     intervals = end_node - start_node
#     theta = intervals * 360.0 / N
#     return max(360.0 / N, min(360.0, theta))








"""Grid manipulation and profile computation operations."""

from typing import List, Optional, Tuple
from math import isfinite
from .debug_utils import debug_print

Matrix = List[List[Optional[float]]]

def transpose_to_vba_orientation(input_grid: Matrix) -> Matrix:
    """
    Transpose input grid to VBA orientation.
    Input: rows=axial, cols=circumferential(164)
    Output: rows=circumferential(164), cols=axial
    """
    if not input_grid or not input_grid[0]:
        return []
    
    num_axial = len(input_grid)
    num_circum = len(input_grid[0])
    
    # Create transposed grid
    vba_grid = []
    for c in range(num_circum):
        row = []
        for r in range(num_axial):
            if c < len(input_grid[r]):
                row.append(input_grid[r][c])
            else:
                row.append(None)
        vba_grid.append(row)
    
    debug_print("GRID_TRANSPOSE", f"Input {num_axial}x{num_circum} -> VBA {len(vba_grid)}x{len(vba_grid[0])}")
    return vba_grid

def extract_window_vba(vba_grid: Matrix, start_col: int, num_cols: int) -> Matrix:
    """
    Extract window from VBA grid: all rows, columns [start_col:start_col+num_cols]
    VBA: Range(star_col_j_letter & star_row_i & ":" & end_col_j_letter & end_row_i)
    """
    if not vba_grid:
        return []
    
    window = []
    for row in vba_grid:
        window_row = []
        for c in range(start_col, min(start_col + num_cols, len(row))):
            window_row.append(row[c])
        # Pad if needed
        while len(window_row) < num_cols:
            window_row.append(None)
        window.append(window_row)
    
    return window

# def compute_vba_profiles(window: Matrix, t_nom_mm: float) -> Tuple[List[float], List[float], float]:
#     """
#     VBA exact profile computation from WT Data work area (H161:xxx224).
    
#     VBA grid after window extraction:
#     - Rows = circumferential positions (164)
#     - Cols = axial positions (window_width)
    
#     VBA computes:
#     - MIN per row -> stored in C161:C224 (circumferential profile)
#     - MIN per column -> stored in H156:xxx156 (axial profile)
    
#     Returns:
#     - axial_profile: column minima (H156:xxx156)
#     - circum_profile: row minima (C161:C224)
#     - avg_lml_wt: average for zero-handling
#     """
#     if not window or not window[0]:
#         return [t_nom_mm], [t_nom_mm], t_nom_mm
    
#     num_rows = len(window)  # 164 circumferential
#     num_cols = len(window[0])  # window_width axial
#     hi = 2.0 * t_nom_mm
    
#     # VBA: Calculate average from all valid values for zero-handling
#     valid_vals = []
#     for r in range(num_rows):
#         for c in range(num_cols):
#             v = window[r][c]
#             if v is not None:
#                 try:
#                     fv = float(v)
#                     if 0.0 < fv <= hi:
#                         valid_vals.append(fv)
#                 except:
#                     pass
    
#     avg_lml_wt = sum(valid_vals) / len(valid_vals) if valid_vals else t_nom_mm
    
#     # VBA: Row minima (C161:C224) - circumferential profile
#     circum_profile = []
#     for r in range(num_rows):
#         row_vals = []
#         for c in range(num_cols):
#             v = window[r][c]
#             if v is not None:
#                 try:
#                     fv = float(v)
#                     if 0.0 < fv <= hi:
#                         row_vals.append(fv)
#                 except:
#                     pass
        
#         raw_min = min(row_vals) if row_vals else 0.0
        
#         # VBA zero-handling for C column (rows)
#         if raw_min == 0.0:
#             if r == 0:
#                 val = avg_lml_wt
#             elif r == 1:
#                 val = circum_profile[0] if circum_profile else avg_lml_wt
#             elif r == num_rows - 1:
#                 val = circum_profile[-1] if circum_profile else avg_lml_wt
#             else:
#                 val = min(circum_profile[r-1], circum_profile[r-2] if r >= 2 else circum_profile[r-1])
#         else:
#             val = raw_min
        
#         circum_profile.append(val)
    
#     # VBA: Column minima (H156:xxx156) - axial profile
#     axial_profile = []
#     for c in range(num_cols):
#         col_vals = []
#         for r in range(num_rows):
#             v = window[r][c]
#             if v is not None:
#                 try:
#                     fv = float(v)
#                     if 0.0 < fv <= hi:
#                         col_vals.append(fv)
#                 except:
#                     pass
        
#         raw_min = min(col_vals) if col_vals else 0.0
        
#         # VBA zero-handling for row 156 (columns)
#         if raw_min == 0.0:
#             if c == 0:
#                 val = avg_lml_wt
#             elif c == 1:
#                 val = axial_profile[0] if axial_profile else avg_lml_wt
#             elif c == num_cols - 1:
#                 val = axial_profile[-1] if axial_profile else avg_lml_wt
#             else:
#                 val = min(axial_profile[c-1], axial_profile[c-2] if c >= 2 else axial_profile[c-1])
#         else:
#             val = raw_min
        
#         axial_profile.append(val)
    
#     debug_print("PROFILES", f"Axial profile len={len(axial_profile)}, Circum profile len={len(circum_profile)}")
#     return axial_profile, circum_profile, avg_lml_wt

def compute_vba_profiles(window: Matrix, t_nom_mm: float) -> Tuple[List[float], List[float], float]:
    """
    Exact VBA LMLvonMisesGlobal profile computation.
    """
    if not window or not window[0]:
        return [t_nom_mm], [t_nom_mm], t_nom_mm
    
    num_rows = len(window)  # 64 circumferential
    num_cols = len(window[0])  # 30 axial (window_width)
    hi = 2.0 * t_nom_mm
    
    # Step 1: Find global minimum in window
    min_val = None
    min_row = min_col = 0
    
    for r in range(num_rows):
        for c in range(num_cols):
            v = window[r][c]
            if v is not None:
                try:
                    fv = float(v)
                    if 0.0 < fv <= hi:
                        if min_val is None or fv < min_val:
                            min_val = fv
                            min_row = r
                            min_col = c
                except:
                    pass
    
    # Step 2: Calculate 3x3 average around minimum
    r_start = max(0, min_row - 1)
    r_end = min(num_rows - 1, min_row + 1) + 1
    c_start = max(0, min_col - 1) 
    c_end = min(num_cols - 1, min_col + 1) + 1
    
    subsample_vals = []
    for r in range(r_start, r_end):
        for c in range(c_start, c_end):
            v = window[r][c]
            if v is not None:
                try:
                    fv = float(v)
                    if 0.0 < fv <= hi:
                        subsample_vals.append(fv)
                except:
                    pass
    
    avg_lml_wt = sum(subsample_vals) / len(subsample_vals) if subsample_vals else t_nom_mm
    
    # Step 3: Calculate row minimums (circumferential profile)
    circum_profile = []
    for i in range(num_rows):
        # Get all valid values in this row
        row_vals = []
        for c in range(num_cols):
            v = window[i][c]
            if v is not None:
                try:
                    fv = float(v)
                    if 0.0 < fv <= hi:
                        row_vals.append(fv)
                except:
                    pass
        
        # Calculate minimum (VBA MIN ignores empty cells)
        if row_vals:
            min_val = min(row_vals)
        else:
            min_val = 0.0  # All empty -> 0
        
        # Apply VBA's exact zero replacement logic
        if min_val == 0.0:
            if i == 0:  # First row
                min_val = avg_lml_wt
            elif i == 1:  # Second row
                min_val = circum_profile[i-1]  # Use previous (already computed)
            elif i == num_rows - 1:  # Last row
                min_val = circum_profile[i-1]  # Use previous
            else:  # Middle rows
                # Min of two previous values
                min_val = min(circum_profile[i-1], circum_profile[i-2])
        
        circum_profile.append(min_val)
    
    # Step 4: Calculate column minimums (axial profile)
    axial_profile = []
    for j in range(num_cols):
        # Get all valid values in this column
        col_vals = []
        for r in range(num_rows):
            v = window[r][j]
            if v is not None:
                try:
                    fv = float(v)
                    if 0.0 < fv <= hi:
                        col_vals.append(fv)
                except:
                    pass
        
        # Calculate minimum (VBA MIN ignores empty cells)
        if col_vals:
            min_val = min(col_vals)
        else:
            min_val = 0.0  # All empty -> 0
        
        # Apply VBA's exact zero replacement logic
        if min_val == 0.0:
            if j == 0:  # First column
                min_val = avg_lml_wt
            elif j == 1:  # Second column
                min_val = axial_profile[j-1]  # Use previous (already computed)
            elif j == num_cols - 1:  # Last column
                min_val = axial_profile[j-1]  # Use previous
            else:  # Middle columns
                # Min of two previous values
                min_val = min(axial_profile[j-1], axial_profile[j-2])
        
        axial_profile.append(min_val)
    
    return axial_profile, circum_profile, avg_lml_wt

def compute_tr_by_failure_mode(axial_profile: List[float], 
                              circumferential_profile: List[float],
                              t_nom_mm: float, 
                              failure_mode: str) -> float:
    """
    VBA tr calculation based on failure mode.
    
    VBA formulas:
    - averageMinRows = Average(Range("C161:C224")) -> average of circum_profile
    - averageMinColumn = Average(Range("H156:xxx156")) -> average of axial_profile
    
    VBA usage:
    - LMLCollapseGlobal: tr = averageMinRows
    - LMLBurstGlobal: tr = averageMinRows
    - LMLvonMisesGlobal: tr = averageMinColumn
    - LMLTopAxialGlobal: tr = averageMinColumn
    """
    
    # VBA averages
    avg_axial = sum(axial_profile) / len(axial_profile) if axial_profile else t_nom_mm
    avg_circum = sum(circumferential_profile) / len(circumferential_profile) if circumferential_profile else t_nom_mm
    
    debug_print("TR_CALC", f"avg_axial={avg_axial:.3f}, avg_circum={avg_circum:.3f}")
    
    if failure_mode in ['collapse', 'burst']:
        # VBA: tr = averageMinRows
        tr = avg_circum
    else:  # circumferential flaw modes ('circumferential', 'von_mises', 'cf', 'axial', 'top')
        # VBA: tr = averageMinColumn
        tr = avg_axial
    
    debug_print("TR_CALC", f"TR for {failure_mode}: {tr:.3f}")
    return tr

# def compute_theta_vba(circum_profile: List[float], tr: float) -> float:
#     """
#     VBA Circun_area theta calculation.
#     Finds segments where min(ti, ti+1) <= tr.
#     """
#     N = len(circum_profile)
#     if N < 2:
#         return 180.0
    
#     # VBA: Find segments where min(ti, ti+1) <= tr
#     segments = []
#     for k in range(N - 1):
#         ti = circum_profile[k]
#         ti_next = circum_profile[k + 1]
#         min_val = min(ti, ti_next)
#         if min_val <= tr:
#             segments.append(k + 1)  # 1-based index in VBA
    
#     if not segments:
#         return 180.0
    
#     point1 = segments[0]
#     point2 = segments[-1]
    
#     # VBA: If Point1 = 1 Then Point1 = 2
#     if point1 == 1:
#         point1 = 2
    
#     # Calculate theta
#     start_node = max(1, point1 - 1)
#     end_node = min(N, point2 + 1)
#     num_intervals = end_node - start_node
    
#     theta = num_intervals * 360.0 / N
#     return min(180.0, max(360.0 / N, theta))

# def compute_theta_vba(circum_profile: List[float], tr: float) -> float:
#     """Calculate theta angle per VBA logic."""
    
#     points_below = []
#     for i, ti in enumerate(circum_profile):
#         if ti <= tr:
#             points_below.append(i)
    
#     if not points_below:
#         # No points below tr - use 180 as default
#         # This makes Mct = 1 in the stress calculations
#         return 180.0
    
#     # Find span from first to last point below tr
#     first_point = points_below[0]
#     last_point = points_below[-1]
#     num_points_in_span = last_point - first_point + 1
    
#     # Calculate theta based on span
#     theta = (num_points_in_span / len(circum_profile)) * 360.0
    
#     return theta

# def compute_theta_vba(circum_profile: List[float], tr: float, c_grid_mm: float = 24.31) -> float:
#     """Calculate theta angle per VBA logic using positions."""
#     c_grid_mm= 24.31
#     points_below = []
#     for i, ti in enumerate(circum_profile):
#         if ti <= tr:
#             points_below.append(i)
    
#     if not points_below:
#         return 180.0
    
#     first_point_idx = points_below[0]
#     last_point_idx = points_below[-1]
    
#     # VBA calculates from position before first to position after last
#     pos_before = (first_point_idx - 1) * c_grid_mm if first_point_idx > 0 else 0
#     pos_after = (last_point_idx + 1) * c_grid_mm
    
#     # Number of grid points in span
#     num_points_circum = (pos_after - pos_before) / c_grid_mm
    
#     # Convert to angle
#     theta = (num_points_circum * 360.0) / len(circum_profile)
    
#     return theta

# def compute_theta_vba(circum_profile: List[float], tr: float, c_grid_mm: float) -> float:
#     """
#     Calculate theta angle exactly as VBA's Circun_area subroutine does.
#     VBA loops from k=1 to Num_Points-1, missing the last point entirely.
#     """
#     # c_grid_mm = 24.313
#     # VBA: aux = 0 (counter for points below tr)
#     aux = 0
    
#     # VBA: Arrays to store indices where ti <= tr
#     # VBA uses 1-based indexing, we'll convert as needed
#     points_below_vba = []  # VBA's Points() array
    
#     # VBA: For k = 1 To Num_Points - 1
#     # This means VBA checks indices 1-63 (skips index 64)
#     # In Python 0-based: check indices 0-62 (skip index 63)
#     for i in range(len(circum_profile) - 1):  # CRITICAL: Stop at second-to-last
        
#         # VBA: ti = Cells(row_value + k - 1, column_value + 1)
#         # This reads the thickness at position k
#         ti = circum_profile[i]
        
#         # VBA: If ti <= tr Then
#         if ti <= tr:
#             # VBA: aux = aux + 1
#             aux += 1
#             # VBA: Points(aux) = k
#             # Store VBA's 1-based index (i+1)
#             points_below_vba.append(i + 1)
            
#             # VBA tracks tmin here, but we don't need it for theta
    
#     # VBA: If no points found below tr
#     if aux == 0:
#         # VBA: Num_Point_circun = Num_Points
#         # This gives full circumference
#         return 360.0  # Full circle when no flaw found
    
#     # VBA: Point1 = Points(1)
#     point1 = points_below_vba[0]  # First point below tr (1-based index)
    
#     # VBA: If Point1 = 1 Then Point1 = 2
#     if point1 == 1:
#         point1 = 2
    
#     # VBA: Point2 = Points(aux)
#     point2 = points_below_vba[-1]  # Last point below tr (1-based index)
    
#     # VBA: PointsLength(k) = Cells(20 + k - 1, column_value + 2)
#     # This reads position from column C
#     # For uniform grid: PointsLength(k) = (k-1) * c_grid_mm
#     # So PointsLength(1) = 0, PointsLength(2) = c_grid_mm, etc.
    
#     # VBA: Cells(7, 2) = PointsLength(Point1 - 1)
#     # Position before first point below tr
#     # PointsLength(Point1 - 1) = ((Point1 - 1) - 1) * c_grid_mm
#     pos_before = (point1 - 1 - 1) * c_grid_mm
    
#     # VBA: Cells(10, 2) = PointsLength(Point2 + 1)  
#     # Position after last point below tr
#     # PointsLength(Point2 + 1) = ((Point2 + 1) - 1) * c_grid_mm
#     pos_after = (point2 + 1 - 1) * c_grid_mm
    
#     # VBA: Num_Point_circun = (Cells(10, 2) - Cells(7, 2)) / c_Long_grid
#     num_point_circun = (pos_after - pos_before) / c_grid_mm
    
#     # VBA: tetha_angle = Num_Point_circun * 360 / lastRow
#     # lastRow is the total number of circumferential points (64)
#     theta_angle = num_point_circun * 360.0 / len(circum_profile)
    
#     return theta_angle


# def compute_theta_vba(circum_profile: List[float], tr: float, c_grid_mm: float) -> float:
#     """
#     Calculate theta angle for any number of circumferential points.
#     Handles both 64 and 164 point grids correctly.
#     """
    
#     aux = 0
#     points_below_vba = []
    
#     # Check all points except the last one (VBA: For k = 1 To Num_Points - 1)
#     for i in range(len(circum_profile) - 1):
#         ti = circum_profile[i]
#         if ti <= tr:
#             aux += 1
#             points_below_vba.append(i + 1)  # Convert to 1-based
    
#     if aux == 0:
#         # No flaw found
#         return 0.0  # Or 180.0 depending on your convention
    
#     point1 = points_below_vba[0]
#     point2 = points_below_vba[-1]
    
#     # VBA adjustment
#     if point1 == 1:
#         point1 = 2
    
#     # Calculate the angular span directly
#     # The number of grid intervals in the flaw region
#     grid_intervals_in_flaw = (point2 + 1) - (point1 - 1)
    
#     # Each point represents an angular segment
#     degrees_per_point = 360.0 / len(circum_profile)
    
#     # Total angular extent
#     theta_angle = grid_intervals_in_flaw * degrees_per_point
    
#     return theta_angle



# def compute_theta_vba(circum_profile: List[float], tr: float, c_grid_mm: float, window_num: int = 0) -> float:
#     """
#     Calculate theta angle exactly as VBA does, with detailed debug output.
#     """
#     import os
#     from datetime import datetime
    
#     # Create debug file for theta calculations
#     debug_dir = "debug_output"
#     if not os.path.exists(debug_dir):
#         os.makedirs(debug_dir)
    
#     # Separate file for each grid size
#     num_points = len(circum_profile)
#     debug_file = os.path.join(debug_dir, f"theta_debug_{num_points}pts.txt")
    
#     # Write header on first window
#     if window_num == 1:
#         with open(debug_file, 'w') as f:
#             f.write(f"THETA CALCULATION DEBUG - {num_points} CIRCUMFERENTIAL POINTS\n")
#             f.write("=" * 80 + "\n\n")
    
#     aux = 0
#     points_below_vba = []
#     points_below_values = []
    
#     # Check all points except the last one
#     for i in range(len(circum_profile) - 1):
#         ti = circum_profile[i]
#         if ti <= tr:
#             aux += 1
#             points_below_vba.append(i + 1)  # 1-based index
#             points_below_values.append(ti)
    
#     # Write debug info for each window
#     with open(debug_file, 'a') as f:
#         f.write(f"\nWINDOW {window_num}\n")
#         f.write("-" * 40 + "\n")
#         f.write(f"Input parameters:\n")
#         f.write(f"  Number of circum points: {num_points}\n")
#         f.write(f"  c_grid_mm: {c_grid_mm:.6f} mm\n")
#         f.write(f"  tr (reference thickness): {tr:.6f} mm\n")
#         f.write(f"  Profile length: {len(circum_profile)}\n")
#         f.write(f"  Profile min: {min(circum_profile):.6f} mm\n")
#         f.write(f"  Profile max: {max(circum_profile):.6f} mm\n")
#         f.write(f"\nPoints below tr:\n")
#         f.write(f"  Count (aux): {aux}\n")
#         f.write(f"  VBA indices (1-based): {points_below_vba[:10]}{'...' if len(points_below_vba) > 10 else ''}\n")
#         f.write(f"  Values: {[f'{v:.3f}' for v in points_below_values[:10]]}{'...' if len(points_below_values) > 10 else ''}\n")
    
#     if aux == 0:
#         with open(debug_file, 'a') as f:
#             f.write(f"  No points below tr - returning default\n")
#             f.write(f"  Theta: 180.0 degrees\n")
#         return 180.0
    
#     point1 = points_below_vba[0]
#     point2 = points_below_vba[-1]
#     point1_original = point1
    
#     if point1 == 1:
#         point1 = 2
    
#     # Calculate positions
#     pos_before = (point1 - 1 - 1) * c_grid_mm
#     pos_after = (point2 + 1 - 1) * c_grid_mm
    
#     # Number of grid points in span
#     num_point_circun = (pos_after - pos_before) / c_grid_mm
    
#     # Convert to angle
#     theta_angle = num_point_circun * 360.0 / len(circum_profile)
    
#     # Write calculation details
#     with open(debug_file, 'a') as f:
#         f.write(f"\nCalculation steps:\n")
#         f.write(f"  Point1 (first below tr): {point1_original}")
#         if point1 != point1_original:
#             f.write(f" -> adjusted to {point1}")
#         f.write("\n")
#         f.write(f"  Point2 (last below tr): {point2}\n")
#         f.write(f"  Position calculations:\n")
#         f.write(f"    pos_before = (Point1-1-1) * c_grid = ({point1}-1-1) * {c_grid_mm:.6f} = {pos_before:.6f} mm\n")
#         f.write(f"    pos_after = (Point2+1-1) * c_grid = ({point2}+1-1) * {c_grid_mm:.6f} = {pos_after:.6f} mm\n")
#         f.write(f"  Span calculation:\n")
#         f.write(f"    span_mm = pos_after - pos_before = {pos_after:.6f} - {pos_before:.6f} = {pos_after - pos_before:.6f} mm\n")
#         f.write(f"    num_point_circun = span_mm / c_grid = {(pos_after - pos_before):.6f} / {c_grid_mm:.6f} = {num_point_circun:.6f}\n")
#         f.write(f"  Theta calculation:\n")
#         f.write(f"    theta = num_point_circun * 360 / num_points = {num_point_circun:.6f} * 360 / {num_points} = {theta_angle:.6f} degrees\n")
#         f.write(f"\n  FINAL THETA: {theta_angle:.6f} degrees\n")
    
#     return theta_angle


def compute_theta_vba(circum_profile: List[float], tr: float, c_grid_mm: float, 
                                    gap_tolerance_percent: float = 100.0, window_num: int = 0) -> float:
    """
    Calculate theta with gap tolerance based on percentage of circumference.
    
    Args:
        circum_profile: Circumferential wall thickness profile
        tr: Reference thickness
        c_grid_mm: Circumferential grid spacing
        gap_tolerance_percent: Maximum gap as percentage of circumference (default 10%)
        window_num: Window number for debugging
    
    Returns:
        Theta angle in degrees
    """
    # Find all points below tr (excluding last point per VBA logic)
    points_below = []
    for i in range(len(circum_profile) - 1):
        if circum_profile[i] <= tr:
            points_below.append(i + 1)  # Convert to 1-based
    
    # Handle VBA's edge cases
    if not points_below:
        # VBA returns 360 degrees when no points below tr
        return 360.0  # Not 180.0
    
    if len(points_below) == 1:
        # Single point case - VBA still calculates span from point-1 to point+1
        point1 = point2 = points_below[0]
        
        # Apply VBA's adjustment
        if point1 == 1:
            point1 = 2
            point2 = 2  # Both need to be adjusted
        
        # Calculate and return directly for single point
        pos_before = (point1 - 1 - 1) * c_grid_mm
        pos_after = (point2 + 1 - 1) * c_grid_mm
        num_point_circum = (pos_after - pos_before) / c_grid_mm
        theta_angle = num_point_circum * 360.0 / len(circum_profile)
        return theta_angle
    
    # Convert gap tolerance from percentage to number of points
    max_gap_points = int(gap_tolerance_percent / 100.0 * len(circum_profile))
    
    # Group points into segments based on gap tolerance
    segments = []
    current_segment_start = points_below[0]
    current_segment_end = points_below[0]
    
    for i in range(1, len(points_below)):
        if points_below[i] - current_segment_end <= max_gap_points:
            # Within tolerance, extend current segment
            current_segment_end = points_below[i]
        else:
            # Gap too large, save current segment and start new one
            segments.append((current_segment_start, current_segment_end))
            current_segment_start = points_below[i]
            current_segment_end = points_below[i]
    
    # Don't forget the last segment
    segments.append((current_segment_start, current_segment_end))
    
    # Find the segment with the largest angular extent
    max_span = 0
    best_segment = segments[0]
    
    for start, end in segments:
        span = end - start + 1
        if span > max_span:
            max_span = span
            best_segment = (start, end)
    
    point1, point2 = best_segment
    
    # Apply VBA's adjustment for first point
    if point1 == 1:
        point1 = 2
    
    # Calculate positions using VBA's formula
    pos_before = (point1 - 1 - 1) * c_grid_mm
    pos_after = (point2 + 1 - 1) * c_grid_mm
    
    # Number of grid points in span
    num_point_circum = (pos_after - pos_before) / c_grid_mm
    
    # Convert to angle
    theta_angle = num_point_circum * 360.0 / len(circum_profile)
    
    # Optional debug output
    # if window_num > 0 and window_num <= 5:
    #     import os
    #     debug_dir = "debug_output"
    #     if not os.path.exists(debug_dir):
    #         os.makedirs(debug_dir)
        
    #     debug_file = os.path.join(debug_dir, f"theta_gap_tolerance_{len(circum_profile)}pts.txt")
        
    #     mode = 'w' if window_num == 1 else 'a'
    #     with open(debug_file, mode) as f:
    #         if window_num == 1:
    #             f.write(f"THETA WITH {gap_tolerance_percent}% GAP TOLERANCE - {len(circum_profile)} POINTS\n")
    #             f.write("=" * 80 + "\n")
            
    #         f.write(f"\nWindow {window_num}:\n")
    #         f.write(f"  Points below tr: {len(points_below)}\n")
    #         f.write(f"  Gap tolerance: {max_gap_points} points ({gap_tolerance_percent}%)\n")
    #         f.write(f"  Segments found: {len(segments)}\n")
    #         f.write(f"  Selected segment: points {best_segment[0]} to {best_segment[1]}\n")
    #         f.write(f"  Theta: {theta_angle:.2f} degrees\n")
    
    return theta_angle






















