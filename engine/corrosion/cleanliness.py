"""
Pipe cleanliness calculation utilities.

Calculates data quality metrics for wall thickness grids.
Filters are applied at runtime - original data is never modified.

Filtering Layers:
    Layer 0: Original empty cells (None/NaN)
    Layer 1: Negative values (< 0) - always applied
    Layer 2: Above the Upper Reading Limit (> factor × nominal, default 1.2) - requires nominal
    Layer 3: Below minimum real value - user-defined filter

Usage:
    from engine.corrosion.cleanliness import calculate_cleanliness, apply_cleanliness_filter
    
    # Get statistics only
    stats = calculate_cleanliness(grid_data, nominal_mm=15.875, min_real_mm=5.0)
    
    # Get filtered grid + statistics
    filtered_grid, stats = apply_cleanliness_filter(grid_data, nominal_mm, min_real_mm)

    # Or take the limits from a calc-inputs / preset dict
    filtered_grid, stats = apply_cleanliness_filter(grid_data, **reading_limits(inputs))
"""

from dataclasses import dataclass, field
from typing import List, Optional, Tuple, Any
import math

import numpy as np


# Upper Reading Limit used when the inputs don't set one (the v1 fixed value)
DEFAULT_UPPER_READING_LIMIT = 1.2

# Warning threshold for low cleanliness
LOW_CLEANLINESS_WARNING_THRESHOLD = 50.0  # Warn if < 50%


@dataclass
class CleanlinessStats:
    """
    Statistics about grid data cleanliness.
    
    All counts are cell counts. All percentages are relative to total_cells.
    """
    
    # Grid dimensions
    total_rows: int = 0
    total_cols: int = 0
    total_cells: int = 0
    
    # Filter breakdown (counts)
    original_empty: int = 0       # None/NaN in original data
    negative_values: int = 0      # < 0
    above_threshold: int = 0      # > Upper Reading Limit × nominal (0 if nominal not set)
    below_min_real: int = 0       # < minimum_real_value_mm (0 if not set)
    
    # Computed totals
    auto_filtered: int = 0        # Layer 0 + 1 + 2 (auto filters)
    total_filtered: int = 0       # All layers
    valid_cells: int = 0          # Cells passing all filters
    
    original_empty_pct: float = 0.0
    negative_values_pct: float = 0.0
    above_threshold_pct: float = 0.0
    below_min_real_pct: float = 0.0
    
    # Cleanliness percentages (0-100)
    partial_cleanliness_pct: float = 0.0   # After Layer 0+1 only (no nominal needed)
    base_cleanliness_pct: float = 0.0      # After Layer 0+1+2 (with nominal)
    final_cleanliness_pct: float = 0.0     # After all layers (with min_real)
    
    # Metadata
    nominal_mm: Optional[float] = None
    min_real_mm: Optional[float] = None
    upper_threshold_mm: Optional[float] = None  # Upper Reading Limit × nominal
    upper_limit_factor: float = DEFAULT_UPPER_READING_LIMIT
    
    # Flags
    has_nominal: bool = False
    has_min_real: bool = False
    low_cleanliness_warning: bool = False
    
    # Value statistics for FINAL view (from valid cells only)
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    mean_value: Optional[float] = None
    
    # Value statistics for ORIGINAL view (all non-empty cells)
    original_min_value: Optional[float] = None
    original_max_value: Optional[float] = None
    original_mean_value: Optional[float] = None
    
    # Value statistics for AUTO view (after auto filters: Layer 0+1+2)
    auto_min_value: Optional[float] = None
    auto_max_value: Optional[float] = None
    auto_mean_value: Optional[float] = None
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            'total_rows': self.total_rows,
            'total_cols': self.total_cols,
            'total_cells': self.total_cells,
            'original_empty': self.original_empty,
            'negative_values': self.negative_values,
            'above_threshold': self.above_threshold,
            'below_min_real': self.below_min_real,
            'auto_filtered': self.auto_filtered,
            'total_filtered': self.total_filtered,
            'valid_cells': self.valid_cells,
            'original_empty_pct': self.original_empty_pct,
            'negative_values_pct': self.negative_values_pct,
            'above_threshold_pct': self.above_threshold_pct,
            'below_min_real_pct': self.below_min_real_pct,
            'partial_cleanliness_pct': self.partial_cleanliness_pct,
            'base_cleanliness_pct': self.base_cleanliness_pct,
            'final_cleanliness_pct': self.final_cleanliness_pct,
            'nominal_mm': self.nominal_mm,
            'min_real_mm': self.min_real_mm,
            'upper_threshold_mm': self.upper_threshold_mm,
            'has_nominal': self.has_nominal,
            'has_min_real': self.has_min_real,
            'low_cleanliness_warning': self.low_cleanliness_warning,
            'min_value': self.min_value,
            'max_value': self.max_value,
            'mean_value': self.mean_value,
            'original_min_value': self.original_min_value,
            'original_max_value': self.original_max_value,
            'original_mean_value': self.original_mean_value,
            'auto_min_value': self.auto_min_value,
            'auto_max_value': self.auto_max_value,
            'auto_mean_value': self.auto_mean_value,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'CleanlinessStats':
        """Create from dictionary."""
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


def _is_empty(value: Any) -> bool:
    """Check if a value is empty (None, NaN, or zero)."""
    if value is None:
        return True
    if isinstance(value, float) and math.isnan(value):
        return True
    # Zero is treated as empty/missing data (invalid sensor reading)
    if value == 0:
        return True
    return False


def _to_float(value: Any) -> Optional[float]:
    """Safely convert a value to float."""
    if _is_empty(value):
        return None
    try:
        return float(value)
    except (ValueError, TypeError):
        return None


def _limit_factor(value: Optional[float]) -> float:
    """The Upper Reading Limit to apply: the given factor, or the default when unset."""
    try:
        factor = float(value)
    except (TypeError, ValueError):
        return DEFAULT_UPPER_READING_LIMIT
    return factor if factor > 0 else DEFAULT_UPPER_READING_LIMIT


def reading_limits(inputs: Optional[dict]) -> dict:
    """
    The cleaning limits held in a calc-inputs / preset dict, as keyword
    arguments for calculate_cleanliness and apply_cleanliness_filter.
    """
    inputs = inputs or {}
    nominal_in = inputs.get('nominal_wall_in')
    min_real = inputs.get('minimum_real_value_mm')
    return {
        'nominal_mm': float(nominal_in) * 25.4 if nominal_in else None,
        'min_real_mm': float(min_real) if min_real else None,
        'upper_limit_factor': _limit_factor(inputs.get('upper_reading_limit')),
    }


def _calculate_cleanliness_cells(
    grid_data: List[List[Any]],
    nominal_mm: Optional[float] = None,
    min_real_mm: Optional[float] = None,
    upper_limit_factor: Optional[float] = None,
) -> CleanlinessStats:
    """
    Calculate grid cleanliness statistics.
    
    Applies filters in layers (conceptually, for counting):
    - Layer 0: Count original empty (None/NaN)
    - Layer 1: Count negative values (< 0)
    - Layer 2: Count above the Upper Reading Limit (> factor × nominal) - if nominal provided
    - Layer 3: Count below min_real - if min_real provided
    
    Note: Cells are counted in exactly ONE category (the first filter they fail).
    This means the counts are mutually exclusive for breakdown purposes.
    
    Args:
        grid_data: 2D list of wall thickness values (mm)
        nominal_mm: Nominal wall thickness in mm (optional)
        min_real_mm: User's minimum real value filter in mm (optional)
    
    Returns:
        CleanlinessStats with all metrics
    """
    
    if not grid_data or not grid_data[0]:
        return CleanlinessStats()
    
    # Grid dimensions
    total_rows = len(grid_data)
    total_cols = len(grid_data[0]) if grid_data else 0
    total_cells = total_rows * total_cols
    
    if total_cells == 0:
        return CleanlinessStats()
    
    # Threshold calculations
    has_nominal = nominal_mm is not None and nominal_mm > 0
    has_min_real = min_real_mm is not None and min_real_mm > 0
    upper_limit_factor = _limit_factor(upper_limit_factor)
    upper_threshold = nominal_mm * upper_limit_factor if has_nominal else None
    
    # Counters
    original_empty = 0
    negative_values = 0
    above_threshold = 0
    below_min_real = 0
    
    # Values for each view's statistics
    original_values = []  # All non-empty values (for ORIGINAL view)
    auto_values = []      # After Layer 0+1+2 (for AUTO view)
    valid_values = []     # After all layers (for FINAL view)
    
    # Process each cell
    for row in grid_data:
        for cell in row:
            float_val = _to_float(cell)
            
            # Layer 0: Check if empty
            if float_val is None:
                original_empty += 1
                continue
            
            # Value exists - add to original view
            original_values.append(float_val)
            
            # Layer 1: Check if negative
            if float_val < 0:
                negative_values += 1
                continue
            
            # Layer 2: Check if above threshold (only if nominal is set)
            if has_nominal and float_val > upper_threshold:
                above_threshold += 1
                continue
            
            # Passed auto filters - add to auto view
            auto_values.append(float_val)
            
            # Layer 3: Check if below min_real (only if min_real is set)
            if has_min_real and float_val < min_real_mm:
                below_min_real += 1
                continue
            
            # Cell passed all filters - add to final view
            valid_values.append(float_val)
    
    # Calculate totals
    valid_cells = len(valid_values)
    auto_filtered = original_empty + negative_values + above_threshold
    total_filtered = auto_filtered + below_min_real
    
    # Calculate percentages
    def pct(count: int) -> float:
        return (count / total_cells) * 100 if total_cells > 0 else 0.0
    
    original_empty_pct = pct(original_empty)
    negative_values_pct = pct(negative_values)
    above_threshold_pct = pct(above_threshold)
    below_min_real_pct = pct(below_min_real)
    
    # Cleanliness calculations
    # Partial: Only Layer 0 + 1 (no nominal needed)
    partial_filtered = original_empty + negative_values
    partial_cleanliness_pct = ((total_cells - partial_filtered) / total_cells) * 100
    
    # Base: Layer 0 + 1 + 2 (with nominal)
    if has_nominal:
        base_cleanliness_pct = ((total_cells - auto_filtered) / total_cells) * 100
    else:
        # Without nominal, base = partial
        base_cleanliness_pct = partial_cleanliness_pct
    
    # Final: All layers
    final_cleanliness_pct = (valid_cells / total_cells) * 100
    
    # Value statistics for FINAL view
    min_value = min(valid_values) if valid_values else None
    max_value = max(valid_values) if valid_values else None
    mean_value = sum(valid_values) / len(valid_values) if valid_values else None
    
    # Value statistics for ORIGINAL view (all non-empty)
    original_min_value = min(original_values) if original_values else None
    original_max_value = max(original_values) if original_values else None
    original_mean_value = sum(original_values) / len(original_values) if original_values else None
    
    # Value statistics for AUTO view
    auto_min_value = min(auto_values) if auto_values else None
    auto_max_value = max(auto_values) if auto_values else None
    auto_mean_value = sum(auto_values) / len(auto_values) if auto_values else None
    
    # Warning flag
    low_cleanliness_warning = final_cleanliness_pct < LOW_CLEANLINESS_WARNING_THRESHOLD
    
    return CleanlinessStats(
        total_rows=total_rows,
        total_cols=total_cols,
        total_cells=total_cells,
        original_empty=original_empty,
        negative_values=negative_values,
        above_threshold=above_threshold,
        below_min_real=below_min_real,
        auto_filtered=auto_filtered,
        total_filtered=total_filtered,
        valid_cells=valid_cells,
        original_empty_pct=round(original_empty_pct, 2),
        negative_values_pct=round(negative_values_pct, 2),
        above_threshold_pct=round(above_threshold_pct, 2),
        below_min_real_pct=round(below_min_real_pct, 2),
        partial_cleanliness_pct=round(partial_cleanliness_pct, 2),
        base_cleanliness_pct=round(base_cleanliness_pct, 2),
        final_cleanliness_pct=round(final_cleanliness_pct, 2),
        nominal_mm=nominal_mm,
        min_real_mm=min_real_mm,
        upper_threshold_mm=round(upper_threshold, 3) if upper_threshold else None,
        upper_limit_factor=upper_limit_factor,
        has_nominal=has_nominal,
        has_min_real=has_min_real,
        low_cleanliness_warning=low_cleanliness_warning,
        min_value=round(min_value, 3) if min_value is not None else None,
        max_value=round(max_value, 3) if max_value is not None else None,
        mean_value=round(mean_value, 3) if mean_value is not None else None,
        original_min_value=round(original_min_value, 3) if original_min_value is not None else None,
        original_max_value=round(original_max_value, 3) if original_max_value is not None else None,
        original_mean_value=round(original_mean_value, 3) if original_mean_value is not None else None,
        auto_min_value=round(auto_min_value, 3) if auto_min_value is not None else None,
        auto_max_value=round(auto_max_value, 3) if auto_max_value is not None else None,
        auto_mean_value=round(auto_mean_value, 3) if auto_mean_value is not None else None,
    )


def _apply_cleanliness_filter_cells(
    grid_data: List[List[Any]],
    nominal_mm: Optional[float] = None,
    min_real_mm: Optional[float] = None,
    upper_limit_factor: Optional[float] = None,
) -> Tuple[List[List[Optional[float]]], CleanlinessStats]:
    """
    Apply cleanliness filters and return filtered grid + stats.
    
    This is the function to use before calculations.
    Returns a NEW grid with filtered values set to None.
    Original grid is NOT modified.
    
    Filters applied:
    - Layer 1: Values < 0 -> None
    - Layer 2: Values > Upper Reading Limit × nominal -> None (if nominal provided)
    - Layer 3: Values < min_real_mm -> None (if min_real provided)
    
    Note: Layer 0 (original empty) cells remain as None.
    
    Args:
        grid_data: Original 2D grid
        nominal_mm: Nominal wall thickness (optional)
        min_real_mm: User's minimum filter (optional)
    
    Returns:
        Tuple of (filtered_grid, CleanlinessStats)
    """
    
    # Calculate stats first
    stats = _calculate_cleanliness_cells(grid_data, nominal_mm, min_real_mm, upper_limit_factor)
    
    if not grid_data or not grid_data[0]:
        return [], stats
    
    # Threshold
    has_nominal = nominal_mm is not None and nominal_mm > 0
    has_min_real = min_real_mm is not None and min_real_mm > 0
    upper_limit_factor = _limit_factor(upper_limit_factor)
    upper_threshold = nominal_mm * upper_limit_factor if has_nominal else None
    
    # Build filtered grid
    filtered_grid = []
    
    for row in grid_data:
        filtered_row = []
        for cell in row:
            float_val = _to_float(cell)
            
            # Keep as None if empty
            if float_val is None:
                filtered_row.append(None)
                continue
            
            # Layer 1: Filter negative
            if float_val < 0:
                filtered_row.append(None)
                continue
            
            # Layer 2: Filter above threshold
            if has_nominal and float_val > upper_threshold:
                filtered_row.append(None)
                continue
            
            # Layer 3: Filter below min_real
            if has_min_real and float_val < min_real_mm:
                filtered_row.append(None)
                continue
            
            # Keep valid value
            filtered_row.append(float_val)
        
        filtered_grid.append(filtered_row)
    
    return filtered_grid, stats


# ---- the same, a whole grid at a time ---------------------------------------
#
# The two functions above go reading by reading in Python, ~0.6 s for a
# 476,000-reading scan. A scan's readings are always numbers (NaN where there is
# no reading), so the functions below classify them with numpy instead, giving
# exactly what the loops give: the same counts, the same filtered grid, and
# means summed in the loops' order (Python's sum, left to right), so a mean
# rounded to 3 dp can't come out differently. Anything else - strings, None
# among the numbers, ragged rows - goes through the loops as before.
# tests/test_cleanliness_vectorised.py holds the two equal.

def _numeric(grid_data: List[List[Any]]) -> Optional[np.ndarray]:
    """The grid as float64, when every reading is a plain number (NaN allowed); else None."""
    if not grid_data or not grid_data[0]:
        return None
    try:
        arr = np.array(grid_data)
    except ValueError:            # ragged rows
        return None
    if arr.ndim != 2 or arr.dtype.kind not in 'fiub':
        return None
    return arr.astype(np.float64, copy=False)


def _masks(a: np.ndarray, nominal_mm, min_real_mm, upper_limit_factor):
    has_nominal = nominal_mm is not None and nominal_mm > 0
    has_min_real = min_real_mm is not None and min_real_mm > 0
    upper_limit_factor = _limit_factor(upper_limit_factor)
    upper_threshold = nominal_mm * upper_limit_factor if has_nominal else None
    present = ~(np.isnan(a) | (a == 0))                       # layer 0: None, NaN or 0 is no reading
    negative = present & (a < 0)                                # layer 1
    rest = present & ~negative
    above = rest & (a > upper_threshold) if has_nominal else np.zeros_like(present)   # layer 2
    auto = rest & ~above
    below = auto & (a < min_real_mm) if has_min_real else np.zeros_like(present)      # layer 3
    valid = auto & ~below
    return dict(has_nominal=has_nominal, has_min_real=has_min_real, upper_limit_factor=upper_limit_factor,
                upper_threshold=upper_threshold, present=present, negative=negative, above=above, auto=auto,
                below=below, valid=valid)


def _view(values: np.ndarray):
    """min, max and mean as the loops work them out (the mean summed left to right)."""
    if values.size == 0:
        return None, None, None
    return float(values.min()), float(values.max()), sum(values.tolist()) / values.size


def _stats(a: np.ndarray, m: dict, nominal_mm, min_real_mm) -> CleanlinessStats:
    total_rows, total_cols = a.shape
    total_cells = total_rows * total_cols
    count = lambda mask: int(np.count_nonzero(mask))
    original_empty = total_cells - count(m['present'])
    negative_values, above_threshold, below_min_real = count(m['negative']), count(m['above']), count(m['below'])
    valid_cells = count(m['valid'])
    auto_filtered = original_empty + negative_values + above_threshold
    pct = lambda n: (n / total_cells) * 100
    partial_cleanliness_pct = ((total_cells - (original_empty + negative_values)) / total_cells) * 100
    base_cleanliness_pct = (((total_cells - auto_filtered) / total_cells) * 100 if m['has_nominal']
                            else partial_cleanliness_pct)
    final_cleanliness_pct = (valid_cells / total_cells) * 100
    lo, hi, mean = _view(a[m['valid']])
    o_lo, o_hi, o_mean = _view(a[m['present']])
    a_lo, a_hi, a_mean = _view(a[m['auto']])
    r3 = lambda v: round(v, 3) if v is not None else None
    upper_threshold = m['upper_threshold']
    return CleanlinessStats(
        total_rows=total_rows, total_cols=total_cols, total_cells=total_cells,
        original_empty=original_empty, negative_values=negative_values, above_threshold=above_threshold,
        below_min_real=below_min_real, auto_filtered=auto_filtered, total_filtered=auto_filtered + below_min_real,
        valid_cells=valid_cells,
        original_empty_pct=round(pct(original_empty), 2), negative_values_pct=round(pct(negative_values), 2),
        above_threshold_pct=round(pct(above_threshold), 2), below_min_real_pct=round(pct(below_min_real), 2),
        partial_cleanliness_pct=round(partial_cleanliness_pct, 2), base_cleanliness_pct=round(base_cleanliness_pct, 2),
        final_cleanliness_pct=round(final_cleanliness_pct, 2),
        nominal_mm=nominal_mm, min_real_mm=min_real_mm,
        upper_threshold_mm=round(upper_threshold, 3) if upper_threshold else None,
        upper_limit_factor=m['upper_limit_factor'], has_nominal=m['has_nominal'], has_min_real=m['has_min_real'],
        low_cleanliness_warning=final_cleanliness_pct < LOW_CLEANLINESS_WARNING_THRESHOLD,
        min_value=r3(lo), max_value=r3(hi), mean_value=r3(mean),
        original_min_value=r3(o_lo), original_max_value=r3(o_hi), original_mean_value=r3(o_mean),
        auto_min_value=r3(a_lo), auto_max_value=r3(a_hi), auto_mean_value=r3(a_mean),
    )


def calculate_cleanliness(
    grid_data: List[List[Any]],
    nominal_mm: Optional[float] = None,
    min_real_mm: Optional[float] = None,
    upper_limit_factor: Optional[float] = None,
) -> CleanlinessStats:
    """
    Grid cleanliness statistics: each reading counted once, in the first
    layer it fails (no reading, negative, above the Upper Reading Limit x
    nominal when nominal is given, below min_real when given).
    """
    a = _numeric(grid_data)
    if a is None:
        return _calculate_cleanliness_cells(grid_data, nominal_mm, min_real_mm, upper_limit_factor)
    return _stats(a, _masks(a, nominal_mm, min_real_mm, upper_limit_factor), nominal_mm, min_real_mm)


def apply_cleanliness_filter(
    grid_data: List[List[Any]],
    nominal_mm: Optional[float] = None,
    min_real_mm: Optional[float] = None,
    upper_limit_factor: Optional[float] = None,
) -> Tuple[List[List[Optional[float]]], CleanlinessStats]:
    """
    The grid with every reading that fails a layer (and every missing one) set
    to None, as a new grid, and its statistics. Use this before calculations.
    The original grid is not modified.
    """
    a = _numeric(grid_data)
    if a is None:
        return _apply_cleanliness_filter_cells(grid_data, nominal_mm, min_real_mm, upper_limit_factor)
    m = _masks(a, nominal_mm, min_real_mm, upper_limit_factor)
    filtered = a.astype(object)
    filtered[~m['valid']] = None
    return filtered.tolist(), _stats(a, m, nominal_mm, min_real_mm)


def apply_auto_filter_only(
    grid_data: List[List[Any]],
    nominal_mm: Optional[float] = None,
    upper_limit_factor: Optional[float] = None,
) -> Tuple[List[List[Optional[float]]], CleanlinessStats]:
    """
    Apply only the automatic filters (Layers 0-2), not the user's min_real filter.
    
    Useful for showing "Auto-Cleaned" view in UI.
    
    Args:
        grid_data: Original 2D grid
        nominal_mm: Nominal wall thickness (optional)
    
    Returns:
        Tuple of (filtered_grid, CleanlinessStats)
    """
    return apply_cleanliness_filter(grid_data, nominal_mm, min_real_mm=None, upper_limit_factor=upper_limit_factor)


def get_filter_view(
    grid_data: List[List[Any]],
    view_mode: str,
    nominal_mm: Optional[float] = None,
    min_real_mm: Optional[float] = None,
    upper_limit_factor: Optional[float] = None,
) -> Tuple[List[List[Optional[float]]], CleanlinessStats]:
    """
    Get filtered grid based on view mode.
    
    Args:
        grid_data: Original 2D grid
        view_mode: One of 'original', 'auto', 'final'
        nominal_mm: Nominal wall thickness (optional)
        min_real_mm: User's minimum filter (optional)
    
    Returns:
        Tuple of (filtered_grid, CleanlinessStats)
    
    View modes:
        'original': No filtering, show raw data
        'auto': Apply only auto filters (Layer 0+1+2)
        'final': Apply all filters (Layer 0+1+2+3)
    """
    
    # Always calculate full stats for reference
    full_stats = calculate_cleanliness(grid_data, nominal_mm, min_real_mm, upper_limit_factor)
    
    if view_mode == 'original':
        # Return original grid with full stats
        # Convert to consistent float format but no filtering
        original_grid = []
        for row in grid_data:
            original_row = [_to_float(cell) for cell in row]
            original_grid.append(original_row)
        return original_grid, full_stats
    
    elif view_mode == 'auto':
        # Apply only auto filters
        filtered_grid, _ = apply_auto_filter_only(grid_data, nominal_mm, upper_limit_factor)
        return filtered_grid, full_stats
    
    else:  # 'final' or default
        # Apply all filters
        filtered_grid, _ = apply_cleanliness_filter(grid_data, nominal_mm, min_real_mm, upper_limit_factor)
        return filtered_grid, full_stats


# Convenience functions for specific use cases

def get_cleanliness_summary(stats: CleanlinessStats) -> dict:
    """
    Get a simplified summary for display.
    
    Returns dict with:
        - grid_size: "164 × 48 = 7,872 cells"
        - cleanliness_pct: Final cleanliness percentage
        - valid_cells: Count of valid cells
        - filtered_cells: Count of filtered cells
        - status: 'good', 'warning', 'critical'
    """
    grid_size = f"{stats.total_rows} × {stats.total_cols} = {stats.total_cells:,} cells"
    
    if stats.final_cleanliness_pct >= 90:
        status = 'good'
    elif stats.final_cleanliness_pct >= 50:
        status = 'warning'
    else:
        status = 'critical'
    
    return {
        'grid_size': grid_size,
        'cleanliness_pct': stats.final_cleanliness_pct,
        'valid_cells': stats.valid_cells,
        'filtered_cells': stats.total_filtered,
        'status': status,
    }
