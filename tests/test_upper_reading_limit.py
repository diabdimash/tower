# tests/test_upper_reading_limit.py
"""The Upper Reading Limit: readings above this multiple of nominal are not valid (default 1.2, as in v1)."""

from engine.corrosion.cleanliness import (
    DEFAULT_UPPER_READING_LIMIT, apply_cleanliness_filter, calculate_cleanliness, reading_limits,
)
from engine.corrosion.window_stats import stats_from_inputs

NOMINAL_MM = 10.0
ROW = [10.0, 12.0, 12.1, 14.0, 16.0]   # 1.0, 1.2, 1.21, 1.4, 1.6 x nominal


def test_default_is_the_v1_fixed_limit():
    filtered, stats = apply_cleanliness_filter([ROW], nominal_mm=NOMINAL_MM)
    assert DEFAULT_UPPER_READING_LIMIT == 1.2
    assert filtered == [[10.0, 12.0, None, None, None]]   # exactly 1.2 x nominal is still valid
    assert stats.above_threshold == 3
    assert stats.upper_threshold_mm == 12.0


def test_a_higher_limit_keeps_thicker_readings():
    filtered, stats = apply_cleanliness_filter([ROW], nominal_mm=NOMINAL_MM, upper_limit_factor=1.5)
    assert filtered == [[10.0, 12.0, 12.1, 14.0, None]]
    assert stats.above_threshold == 1
    assert stats.upper_limit_factor == 1.5


def test_unset_or_unusable_limit_falls_back_to_default():
    for value in (None, 0, -1, '', 'abc'):
        assert calculate_cleanliness([ROW], NOMINAL_MM, upper_limit_factor=value).above_threshold == 3


def test_reading_limits_from_inputs():
    assert reading_limits({'nominal_wall_in': 0.5, 'minimum_real_value_mm': 2}) == {
        'nominal_mm': 12.7, 'min_real_mm': 2.0, 'upper_limit_factor': 1.2,
    }
    assert reading_limits({'nominal_wall_in': 0.5, 'upper_reading_limit': 1.4})['upper_limit_factor'] == 1.4
    assert reading_limits(None) == {'nominal_mm': None, 'min_real_mm': None, 'upper_limit_factor': 1.2}


def test_window_stats_honour_the_limit_from_inputs():
    grid = [[10.0, 14.0]] * 30
    inputs = {'nominal_wall_in': NOMINAL_MM / 25.4, 'global_window_points': 30, 'global_window_step_points': 30,
              'global_start_col_points': 0}
    assert stats_from_inputs(grid, inputs).valid_cells == 30
    assert stats_from_inputs(grid, {**inputs, 'upper_reading_limit': 1.5}).valid_cells == 60



def test_zero_is_not_a_valid_reading():
    """Zero counts as a missing reading, so it never takes part in an assessment."""
    filtered, stats = apply_cleanliness_filter([[0.0, -1.0, 0.001, 10.0]], nominal_mm=NOMINAL_MM)
    assert filtered == [[None, None, 0.001, 10.0]]
    assert (stats.original_empty, stats.negative_values) == (1, 1)
