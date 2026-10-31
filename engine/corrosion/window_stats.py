# engine/corrosion/window_stats.py
"""
Per-window and per-file wall-thickness statistics.

A window is an axial slice of the scan: `window_points` axial positions wide,
advanced by `step_points`, starting `start_col_points` in from the top of the
grid. That is the same geometry the global corrosion analysis walks in
mode_runners.run_global, and the geometry here is resolved by the same rules so
that window N in this report is window N in the analysis results.

Orientation: grids arriving from DatasetStore.get_grid are rows = axial
positions, columns = circumferential positions. The analysis transposes to VBA
orientation (rows = circumferential) and slices columns; slicing rows here is
the same operation on the untransposed grid, without paying for a transpose.

Statistics ignore filtered and missing cells. Feeding this a grid that has been
through apply_cleanliness_filter - which is what compute_window_stats does by
default - means the numbers agree with the corrosion analysis rather than being
a second opinion computed over different data.
"""

from dataclasses import dataclass
from typing import Any, List, Optional, Sequence, Tuple

import numpy as np

from engine.corrosion.cleanliness import apply_cleanliness_filter, reading_limits

Grid = Sequence[Sequence[Any]]

DEFAULT_WINDOW_POINTS = 30
DEFAULT_STEP_POINTS = 15


@dataclass
class WindowStat:
    """Statistics for one axial window."""
    window_num: int                 # 1-based, matching the analysis
    position_mm: float              # axial position of the window's first point
    start_index: int                # first axial index, inclusive
    end_index: int                  # last axial index, exclusive
    mean_mm: Optional[float]        # None when the window has no valid cells
    min_mm: Optional[float]
    valid_cells: int
    total_cells: int


@dataclass
class FileWindowStats:
    """Per-window statistics plus whole-file figures for one scan."""
    windows: List[WindowStat]
    file_mean_mm: Optional[float]   # mean of every valid cell in the grid
    file_min_mm: Optional[float]
    valid_cells: int
    total_cells: int
    # Geometry actually used, after defaults and clamping were applied.
    window_points: int
    step_points: int
    start_col_points: int
    s_mm: float

    @property
    def window_count(self) -> int:
        return len(self.windows)

    @property
    def mean_of_window_means(self) -> Optional[float]:
        """
        Average of the per-window means.

        Not the same as file_mean_mm: windows overlap when step < width, so this
        weights the overlapped cells more heavily, and it ignores any cells
        outside the windowed region. Provided for comparison; file_mean_mm is
        the figure to quote as the scan's average wall thickness.
        """
        means = [w.mean_mm for w in self.windows if w.mean_mm is not None]
        return float(np.mean(means)) if means else None


def resolve_window_geometry(
    n_axial: int,
    window_points: Optional[int] = None,
    step_points: Optional[int] = None,
    start_col_points: Optional[int] = None,
) -> Tuple[int, int, int, int]:
    """
    Resolve window geometry exactly as mode_runners.run_global does.

    Returns (offset, width, step, available) where `available` is the number of
    axial positions left after the start offset is trimmed off.

    The order matters and is deliberately preserved: the width is clamped
    against the full axial count, and only afterwards is the start offset
    trimmed and the remaining count recomputed. Clamping against the trimmed
    count instead would silently produce different windows from the analysis.
    """
    width = int(window_points if window_points is not None else DEFAULT_WINDOW_POINTS)
    if width <= 0:
        width = n_axial
    width = min(width, n_axial)

    step = int(step_points if step_points is not None else DEFAULT_STEP_POINTS)
    if step <= 0:
        step = max(1, width // 2)

    offset = int(start_col_points or 0)
    if 0 < offset < n_axial:
        available = n_axial - offset
    else:
        offset = 0
        available = n_axial

    return offset, width, step, available


def _to_array(grid: Grid) -> np.ndarray:
    """Grid to a float array with None/non-numeric as NaN."""
    if grid is None or len(grid) == 0:
        return np.empty((0, 0), dtype=float)

    # Fast path: a rectangular grid of floats and Nones converts directly,
    # with None becoming NaN. Roughly 8x quicker than the element-wise fallback,
    # which matters because this runs once per file across a whole batch.
    try:
        fast = np.array(grid, dtype=float)
        if fast.ndim == 1:
            fast = fast.reshape(1, -1)
        return fast
    except (TypeError, ValueError):
        pass

    arr = np.array(grid, dtype=object)
    if arr.ndim == 1:                      # single row
        arr = arr.reshape(1, -1)
    out = np.full(arr.shape, np.nan, dtype=float)
    for i in range(arr.shape[0]):
        for j in range(arr.shape[1]):
            v = arr[i, j]
            if v is None:
                continue
            try:
                out[i, j] = float(v)
            except (TypeError, ValueError):
                continue
    return out


def _mean_min(block: np.ndarray) -> Tuple[Optional[float], Optional[float], int]:
    """Mean, minimum and valid-cell count of a block, ignoring NaN."""
    valid = int(np.count_nonzero(~np.isnan(block)))
    if valid == 0:
        return None, None, 0
    return float(np.nanmean(block)), float(np.nanmin(block)), valid


def compute_window_stats(
    grid: Grid,
    *,
    window_points: Optional[int] = None,
    step_points: Optional[int] = None,
    start_col_points: Optional[int] = None,
    s_mm: float = 1.0,
    nominal_mm: Optional[float] = None,
    min_real_mm: Optional[float] = None,
    upper_limit_factor: Optional[float] = None,
    already_filtered: bool = False,
) -> FileWindowStats:
    """
    Compute per-window and whole-file statistics for one scan.

    Set already_filtered when the caller has run apply_cleanliness_filter, to
    avoid filtering twice.
    """
    if not already_filtered:
        grid, _ = apply_cleanliness_filter(grid, nominal_mm=nominal_mm, min_real_mm=min_real_mm,
                                           upper_limit_factor=upper_limit_factor)

    values = _to_array(grid)
    n_axial = values.shape[0]

    offset, width, step, available = resolve_window_geometry(
        n_axial, window_points, step_points, start_col_points
    )

    windows: List[WindowStat] = []
    if n_axial and width:
        # A trailing partial window is not emitted, matching the analysis.
        for number, window_start in enumerate(range(0, available - width + 1, step), start=1):
            lo = offset + window_start
            hi = lo + width
            block = values[lo:hi]
            mean_mm, min_mm, valid = _mean_min(block)
            windows.append(WindowStat(
                window_num=number,
                position_mm=(offset + window_start) * float(s_mm),
                start_index=lo,
                end_index=hi,
                mean_mm=mean_mm,
                min_mm=min_mm,
                valid_cells=valid,
                total_cells=int(block.size),
            ))

    file_mean, file_min, file_valid = _mean_min(values)

    return FileWindowStats(
        windows=windows,
        file_mean_mm=file_mean,
        file_min_mm=file_min,
        valid_cells=file_valid,
        total_cells=int(values.size),
        window_points=width,
        step_points=step,
        start_col_points=offset,
        s_mm=float(s_mm),
    )


def stats_from_inputs(grid: Grid, inputs: dict) -> FileWindowStats:
    """
    Convenience wrapper that reads the geometry and filter thresholds out of a
    calc-inputs / preset dictionary, using the same keys as the calc screen.
    """
    inputs = inputs or {}
    return compute_window_stats(
        grid,
        window_points=inputs.get('global_window_points'),
        step_points=inputs.get('global_window_step_points'),
        start_col_points=inputs.get('global_start_col_points'),
        s_mm=inputs.get('s_mm') or 1.0,
        **reading_limits(inputs),
    )
