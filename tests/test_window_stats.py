"""
Tests for per-window and per-file wall-thickness statistics.

The important property is parity: window N here must be the same slice of the
grid that window N of the global corrosion analysis walks, otherwise the
exported statistics quietly describe different data from the results beside
them. resolve_window_geometry mirrors mode_runners.run_global, so these tests
pin that behaviour down, including its edge cases.

Runnable either way:
    python -m pytest tests/test_window_stats.py
    python tests/test_window_stats.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.services.window_stats import (
    compute_window_stats,
    resolve_window_geometry,
    stats_from_inputs,
)


def grid(n_axial, n_circum, value=20.0):
    """Uniform grid, rows = axial positions, columns = circumferential."""
    return [[value for _ in range(n_circum)] for _ in range(n_axial)]


# ------------------------------------------------------------- geometry
def test_geometry_matches_the_analysis_defaults():
    offset, width, step, available = resolve_window_geometry(100, 30, 15, 10)
    assert (offset, width, step, available) == (10, 30, 15, 90)


def test_zero_width_means_whole_grid():
    _, width, _, _ = resolve_window_geometry(100, 0, 15, 0)
    assert width == 100


def test_zero_step_means_half_width():
    _, _, step, _ = resolve_window_geometry(100, 30, 0, 0)
    assert step == 15


def test_offset_beyond_grid_is_ignored():
    offset, _, _, available = resolve_window_geometry(50, 10, 5, 999)
    assert offset == 0 and available == 50


def test_width_is_clamped_before_the_offset_is_trimmed():
    """
    The analysis clamps the width against the untrimmed axial count, then
    trims. With width 0 (meaning 'whole grid') and a start offset, the width
    ends up larger than what remains, so no window fits and none are emitted.
    Reproduced deliberately - the export must agree with the analysis even
    where the analysis is surprising.
    """
    stats = compute_window_stats(grid(100, 8), window_points=0, step_points=15,
                                 start_col_points=10)
    assert stats.window_count == 0


# -------------------------------------------------------------- windows
def test_window_count_and_positions():
    stats = compute_window_stats(grid(100, 8), window_points=30, step_points=15,
                                 start_col_points=10, s_mm=6.0)
    # range(0, 90 - 30 + 1, 15) -> 0,15,30,45,60 -> 5 windows
    assert stats.window_count == 5
    assert [w.window_num for w in stats.windows] == [1, 2, 3, 4, 5]
    assert stats.windows[0].position_mm == 60.0        # (10 + 0) * 6
    assert stats.windows[1].position_mm == 150.0       # (10 + 15) * 6


def test_trailing_partial_window_is_not_emitted():
    stats = compute_window_stats(grid(100, 4), window_points=30, step_points=30,
                                 start_col_points=0)
    assert stats.window_count == 3                     # 0,30,60 - not the last 10
    assert stats.windows[-1].end_index == 90


def test_mean_and_min_per_window():
    g = grid(60, 4, value=20.0)
    g[35][2] = 12.0                                    # a thin spot in window 3 only
    stats = compute_window_stats(g, window_points=30, step_points=30, start_col_points=0)
    assert stats.windows[0].min_mm == 20.0
    assert stats.windows[1].min_mm == 12.0
    assert stats.windows[1].mean_mm < 20.0


def test_empty_cells_are_ignored_not_counted_as_zero():
    g = grid(30, 4, value=20.0)
    g[0][0] = None
    stats = compute_window_stats(g, window_points=30, step_points=30, start_col_points=0)
    w = stats.windows[0]
    assert w.mean_mm == 20.0                           # not dragged down by the gap
    assert w.valid_cells == 119 and w.total_cells == 120


def test_window_with_no_valid_cells_reports_none():
    g = [[None] * 4 for _ in range(30)]
    stats = compute_window_stats(g, window_points=30, step_points=30, start_col_points=0)
    assert stats.windows[0].mean_mm is None
    assert stats.windows[0].min_mm is None
    assert stats.windows[0].valid_cells == 0


# ----------------------------------------------------------- file level
def test_file_mean_counts_each_cell_once_despite_overlap():
    """
    With step < width the windows overlap, so averaging the window means
    weights the overlapped cells twice. The file mean must not.
    """
    g = grid(60, 4, value=20.0)
    for c in range(4):
        g[0][c] = 10.0                                 # only in the first window
    stats = compute_window_stats(g, window_points=30, step_points=15, start_col_points=0)
    assert stats.window_count == 3
    assert abs(stats.file_mean_mm - (20.0 - 10.0 * 4 / (60 * 4))) < 1e-9
    assert stats.mean_of_window_means != stats.file_mean_mm


def test_filters_are_applied_before_statistics():
    g = grid(30, 4, value=20.0)
    g[0][0] = -5.0                                     # negative, always filtered
    g[0][1] = 99.0                                     # above 1.2 x nominal
    g[0][2] = 1.0                                      # below minimum real value
    stats = compute_window_stats(g, window_points=30, step_points=30, start_col_points=0,
                                 nominal_mm=25.4, min_real_mm=10.0)
    assert stats.file_min_mm == 20.0                   # none of the three survive
    assert stats.file_mean_mm == 20.0
    assert stats.valid_cells == 30 * 4 - 3


def test_stats_from_inputs_reads_the_calc_screen_keys():
    inputs = {
        'global_window_points': 30,
        'global_window_step_points': 30,
        'global_start_col_points': 0,
        's_mm': 6.0,
        'nominal_wall_in': 1.0,
        'minimum_real_value_mm': 10.0,
    }
    stats = stats_from_inputs(grid(60, 4), inputs)
    assert stats.window_count == 2
    assert stats.window_points == 30 and stats.step_points == 30
    assert stats.s_mm == 6.0


def test_empty_grid_is_handled():
    stats = compute_window_stats([], window_points=30, step_points=15)
    assert stats.window_count == 0
    assert stats.file_mean_mm is None and stats.total_cells == 0


if __name__ == "__main__":
    failures = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print(f"PASS  {name}")
            except Exception as exc:
                failures += 1
                print(f"FAIL  {name}: {type(exc).__name__}: {exc}")
    print(f"\n{'ALL PASS' if not failures else str(failures) + ' FAILED'}")
    sys.exit(1 if failures else 0)
