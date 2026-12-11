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
                except (TypeError, ValueError, OverflowError):   # not a number: skipped, as VBA's MIN skips text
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
                except (TypeError, ValueError, OverflowError):   # not a number: skipped, as VBA's MIN skips text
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
                except (TypeError, ValueError, OverflowError):   # not a number: skipped, as VBA's MIN skips text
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
                except (TypeError, ValueError, OverflowError):   # not a number: skipped, as VBA's MIN skips text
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
        tr = avg_circum
    else:  # circumferential flaw modes ('circumferential', 'von_mises', 'cf', 'axial', 'top')
        tr = avg_axial
    
    debug_print("TR_CALC", f"TR for {failure_mode}: {tr:.3f}")
    return tr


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
    
    
    return theta_angle
