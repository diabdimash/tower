# tests/test_cleanliness_vectorised.py
"""
The valid-reading rule a whole grid at a time (numpy) gives exactly what
v1's reading-by-reading loops give: every statistic and every reading of the
filtered grid, on made-up grids built to sit on each limit and on real scans
from v1's data folder when it is on this machine (read only).

    TOWER_V1_DATA   v1's data folder (default: ../Tower/data beside this repository)
"""

import dataclasses
import math
import os
import random
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import pytest

from engine.corrosion.cleanliness import (_apply_cleanliness_filter_cells, _calculate_cleanliness_cells,
                                          _numeric, apply_cleanliness_filter, calculate_cleanliness)

V1_DATA = Path(os.environ.get('TOWER_V1_DATA', Path(__file__).resolve().parents[2] / 'Tower' / 'data'))
LIMITS = [  # nominal mm, min real mm, upper reading limit
    (25.4, 10.8, None), (25.4, None, 1.2), (None, 10.8, None), (None, None, None), (25.4, 0, 0),
    (12.7, 11.0, 1.3), (25.4, -3.0, -1.0), (0, 5.0, 1.2),
]


def fields(stats):
    """The statistics, NaN made comparable (a mean over +inf and -inf is NaN both ways)."""
    return {k: 'nan' if isinstance(v, float) and math.isnan(v) else v for k, v in dataclasses.asdict(stats).items()}


def same(grid, nominal, min_real, factor):
    want_grid, want = _apply_cleanliness_filter_cells(grid, nominal, min_real, factor)
    got_grid, got = apply_cleanliness_filter(grid, nominal, min_real, factor)
    assert fields(got) == fields(want)
    assert fields(calculate_cleanliness(grid, nominal, min_real, factor)) == fields(
        _calculate_cleanliness_cells(grid, nominal, min_real, factor))
    assert got_grid == want_grid
    assert all(type(v) is float for row in got_grid for v in row if v is not None)
    return got


def made_up(rows, cols, seed):
    rng = random.Random(seed)
    edges = [math.nan, 0.0, -0.0, -1.5, 30.48, 30.480000001, 10.8, 10.799999, 25.4, 1e9, math.inf, -math.inf]
    return [[rng.choice(edges) if rng.random() < 0.2 else round(18 + rng.random() * 14, 2) for _ in range(cols)]
            for _ in range(rows)]


@pytest.mark.parametrize('nominal,min_real,factor', LIMITS)
def test_whole_grid_matches_the_loops_on_each_limit(nominal, min_real, factor):
    for seed in range(5):
        same(made_up(37, 53, seed), nominal, min_real, factor)


def test_ints_and_bools_are_numbers_as_the_loops_take_them():
    stats = same([[20, 0, -3, 40], [True, False, 25, 31]], 25.4, 10.8, 1.2)
    assert (stats.original_empty, stats.negative_values, stats.above_threshold, stats.below_min_real,
            stats.valid_cells) == (2, 1, 2, 1, 2)


def test_anything_but_plain_numbers_goes_through_the_loops():
    for grid in ([[20.0, None], [21.0, 22.0]], [['20.5', '21']], [[20.0, 21.0], [22.0]], [], [[]]):
        assert _numeric(grid) is None
        same(grid, 25.4, 10.8, None)


def real_scans():
    db = V1_DATA / 'metadata.db'
    if not db.exists():
        return []
    conn = sqlite3.connect(f'file:{db.as_posix()}?mode=ro&immutable=1', uri=True)
    try:
        found = []
        for width in (165, 61, 54, 56, 65, 46, 287):   # the widths in v1's data, with the label column
            rows = conn.execute('SELECT id FROM datasets WHERE col_count = ? ORDER BY row_count DESC LIMIT 1',
                                (width,)).fetchall()
            found += [V1_DATA / 'datasets' / r[0] / 'data.parquet' for r in rows]
        return [p for p in found if p.exists()]
    finally:
        conn.close()


@pytest.mark.skipif(not real_scans(), reason="v1's data folder isn't on this machine")
@pytest.mark.parametrize('path', real_scans() or [None])
def test_whole_grid_matches_the_loops_on_real_scans(path):
    frame = pq.read_table(path).to_pandas()
    readings = frame.iloc[:, 1:].apply(pd.to_numeric, errors='coerce').to_numpy(dtype=np.float64)
    valid = readings[(readings > 0) & ~np.isnan(readings)]
    nominal = float(np.median(valid)) if valid.size else 25.4
    for limits in [(nominal, nominal * 0.45, None), (nominal, None, 1.1), (None, None, None)]:
        same(readings.tolist(), *limits)
