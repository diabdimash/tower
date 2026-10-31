# tests/test_assessment_entry.py
"""engine.corrosion.assessment: c from the scan's own geometry, and one entry point for an assessment."""

import math

import pytest

from engine.corrosion.assessment import assess, circumferential_spacing_mm

GEOMETRY = {'external_diameter_in': 21.25, 'internal_diameter_in': 19.25, 'nominal_wall_in': 1.0}


def grid(rows, cols, value=25.0):
    return [[value] * cols for _ in range(rows)]


def test_c_uses_the_scans_circumferential_readings():
    d_in_mm = 19.25 * 25.4
    assert circumferential_spacing_mm(GEOMETRY, grid(4400, 45)) == round(math.pi * d_in_mm / 45, 3)
    assert circumferential_spacing_mm(GEOMETRY, grid(45, 4400)) == round(math.pi * d_in_mm / 45, 3)   # smaller side


def test_c_falls_back_to_outer_diameter_minus_two_walls():
    no_internal = {**GEOMETRY, 'internal_diameter_in': 0}
    assert circumferential_spacing_mm(no_internal, grid(100, 60)) == round(math.pi * (21.25 - 2.0) * 25.4 / 60, 3)


@pytest.mark.parametrize('inputs, g', [({}, grid(10, 10)), (GEOMETRY, []), (GEOMETRY, [[]])])
def test_c_is_zero_without_geometry_or_grid(inputs, g):
    assert circumferential_spacing_mm(inputs, g) == 0.0


def test_assess_runs_only_the_selected_checks(capsys):
    inputs = {**GEOMETRY, 'run_burst': False, 'run_cf_bottom': False, 'run_cf_top': False,
              'global_start_col_points': 0}
    result = assess(grid(60, 45), inputs)
    assert result['min_rl_collapse_years'] is not None
    assert not result['series_burst_years']


def test_one_window_alone_equals_that_window_in_the_full_assessment():
    import random
    random.seed(3)
    scan = [[25.0 - random.random() * 3 for _ in range(45)] for _ in range(200)]
    inputs = {**GEOMETRY, 'global_window_points': 30, 'global_window_step_points': 15, 'global_start_col_points': 10}
    full = assess(scan, inputs)
    assert full['window_count'] > 3
    for k in (1, 3, full['window_count']):
        alone = assess(scan, inputs, only_window=k)
        for check in ('collapse', 'burst', 'cf_bottom', 'cf_top'):
            assert alone['windows'][check] == [full['windows'][check][k - 1]]
