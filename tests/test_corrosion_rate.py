# tests/test_corrosion_rate.py
"""Auto corrosion rate: (nominal - thinnest valid reading) / years, raised to the pipe type's floor."""

import pytest

from engine.corrosion.corrosion_rate import CorrosionRateUnavailable, auto_corrosion_rate

NOMINAL_IN = 1.0   # 25.4 mm


def inputs(**overrides):
    return {'nominal_wall_in': NOMINAL_IN, 'years_service': 10, 'pipe_type': 'Main Tube', **overrides}


def test_rate_from_thinnest_valid_reading():
    rate = auto_corrosion_rate([[25.4, 20.4], [22.0, None]], inputs())
    assert rate.t_min_mm == 20.4
    assert rate.calculated_rate == pytest.approx(0.5)
    assert rate.rate == 0.5 and not rate.floored
    assert rate.valid_readings == 3


def test_floor_by_pipe_type():
    rate = auto_corrosion_rate([[25.0]], inputs(pipe_type='Booster Line'))
    assert rate.calculated_rate == pytest.approx(0.04)
    assert (rate.rate, rate.floor_rate, rate.floored) == (0.285, 0.285, True)
    assert auto_corrosion_rate([[25.0]], inputs(pipe_type='Other')).rate == 0.04


def test_only_valid_readings_count():
    grid = [[-1.0, 0.0, 2.0, 40.0, 24.4]]   # negative, zero, below Min Real, above 1.2x nominal
    assert auto_corrosion_rate(grid, inputs(minimum_real_value_mm=5)).t_min_mm == 24.4
    assert auto_corrosion_rate(grid, inputs(minimum_real_value_mm=5, upper_reading_limit=1.6)).valid_readings == 2


@pytest.mark.parametrize('overrides, grid, reason', [
    ({'years_service': 0}, [[20.0]], 'Years in service'),
    ({'nominal_wall_in': None}, [[20.0]], 'Nominal wall'),
    ({}, [[None, -1.0]], 'No valid readings'),
    ({}, [[26.0]], 'above nominal'),
])
def test_no_rate(overrides, grid, reason):
    with pytest.raises(CorrosionRateUnavailable, match=reason):
        auto_corrosion_rate(grid, inputs(**overrides))
