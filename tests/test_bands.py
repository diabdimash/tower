# tests/test_bands.py
"""Reading classes: validity exactly as the assessment's cleaning, and one set of thickness bands."""

import numpy as np
import pytest

from engine.corrosion import bands
from engine.corrosion.cleanliness import apply_cleanliness_filter, calculate_cleanliness

NOMINAL = 25.4


def edge_grid(seed=0):
    """Random readings plus every boundary: 0, negatives, NaN, the limit, min real and each band edge."""
    rng = np.random.default_rng(seed)
    values = rng.uniform(-3, 35, 600)
    edges = [0.0, -0.0, np.nan, -1.0, NOMINAL * 1.2, NOMINAL * 1.2 + 1e-9, 5.0, 5.0 - 1e-9, NOMINAL * 2.0,
             NOMINAL * 2.0 + 1e-9] + [b.low * NOMINAL for b in bands.BANDS] + [b.high * NOMINAL for b in bands.BANDS]
    values[:len(edges)] = edges
    return values.reshape(20, 30)


@pytest.mark.parametrize('limits', [
    dict(nominal_mm=NOMINAL, min_real_mm=5.0, upper_limit_factor=1.2),
    dict(nominal_mm=NOMINAL, min_real_mm=None, upper_limit_factor=2.5),
    dict(nominal_mm=None, min_real_mm=5.0, upper_limit_factor=None),
    dict(nominal_mm=None, min_real_mm=None, upper_limit_factor=None),
])
def test_validity_is_the_assessments(limits):
    grid = edge_grid()
    classes = bands.classify(grid, **limits)
    filtered, _ = apply_cleanliness_filter(grid.tolist(), **limits)
    kept = np.array([[v is not None for v in row] for row in filtered])
    np.testing.assert_array_equal(classes.codes >= bands.VALID_UNBANDED, kept)

    stats = calculate_cleanliness(grid.tolist(), **limits)
    assert classes.counts.get(bands.NO_READING, 0) == stats.original_empty
    assert classes.counts.get(bands.NEGATIVE, 0) == stats.negative_values
    assert classes.counts.get(bands.ABOVE_LIMIT, 0) == stats.above_threshold
    assert classes.counts.get(bands.BELOW_MIN_REAL, 0) == stats.below_min_real
    assert classes.valid == stats.valid_cells
    if stats.min_value is not None:
        assert round(classes.valid_min_mm, 3) == stats.min_value and round(classes.valid_max_mm, 3) == stats.max_value


def test_each_valid_reading_is_in_exactly_its_band():
    grid = edge_grid()
    codes = bands.classify(grid, nominal_mm=NOMINAL, upper_limit_factor=2.5).codes
    for value, code in zip(grid.ravel(), codes.ravel()):
        if code < bands.VALID_UNBANDED:
            continue
        share = value / NOMINAL
        expected = [i for i, b in enumerate(bands.BANDS)
                    if b.low <= share and (share <= b.high if i == len(bands.BANDS) - 1 else share < b.high)]
        assert code == (bands.FIRST_BAND + expected[0] if expected else bands.VALID_UNBANDED), value


def test_band_edges():
    def code(share):
        return int(bands.classify(np.array([[share * NOMINAL]]), nominal_mm=NOMINAL, upper_limit_factor=3).codes[0, 0])
    assert code(0.5999) == bands.FIRST_BAND and code(0.60) == bands.FIRST_BAND + 1
    assert code(0.995) == bands.FIRST_BAND + 5 and code(1.05) == bands.FIRST_BAND + 6
    assert code(2.0) == bands.FIRST_BAND + 6 and code(2.01) == bands.VALID_UNBANDED   # top band includes 200%


def test_without_a_nominal_valid_readings_are_unbanded_and_ranges_unknown():
    classes = bands.classify(np.array([[24.0, 0.0]]))
    assert classes.counts == {bands.NO_READING: 1, bands.VALID_UNBANDED: 1}
    assert bands.band_ranges_mm(None) == [(None, None)] * len(bands.BANDS)
    assert bands.band_ranges_mm(10.0)[0] == (0.0, 6.0)
