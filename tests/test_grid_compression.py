# tests/test_grid_compression.py
"""
Compress in the engine is v1's (app/services/grid_compression.py), and
v2's way of giving it a scan's readings gives v1's answer: checked on
made-up grids of every width each pipe type takes, and on real scans from
v1's data folder when it is on this machine (read only; nothing is copied).

    TOWER_V1_DATA   v1's data folder (default: ../Tower/data beside this repository)
"""

import math
import os
import random
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import pytest

from app.services.grid_compression import compress_csv_grid as v1_compress
from backend.domain.scan import ScanGrid
from backend.services.compress import compress_grid
from engine.corrosion.grid_compression import compress_csv_grid, detect_pipe_type

V1_DATA = Path(os.environ.get('TOWER_V1_DATA', Path(__file__).resolve().parents[2] / 'Tower' / 'data'))
PER_WIDTH = 2   # real scans per width; each takes v1 about a second


def made_up(n_rows: int, n_cols: int, seed: int) -> ScanGrid:
    rng = random.Random(seed)
    readings = [[math.nan if rng.random() < 0.05 else (0.0 if rng.random() < 0.01 else 20 + rng.random() * 6)
                 for _ in range(n_cols)] for _ in range(n_rows)]
    readings[0] = [math.nan] * n_cols   # a row with no readings
    return ScanGrid.build([f'{i * 6.5:g}' for i in range(n_rows)], [str(j) for j in range(n_cols)], readings)


def v1_frame(grid: ScanGrid) -> pd.DataFrame:
    """The grid as v1's dataset held it: the position labels, then a column per reading round the pipe."""
    frame = pd.DataFrame(grid.readings, columns=[str(j) for j in range(1, grid.shape[1] + 1)])
    frame.insert(0, 'Position', list(grid.row_labels))
    return frame


def same_readings(ours: np.ndarray, theirs: np.ndarray) -> bool:
    return ours.shape == theirs.shape and bool(np.all((ours == theirs) | (np.isnan(ours) & np.isnan(theirs))))


def check_against_v1(grid: ScanGrid) -> None:
    expected, code = v1_compress(v1_frame(grid))
    want = expected.iloc[:, 1:].to_numpy(dtype=np.float64)
    engine, engine_code = compress_csv_grid(v1_frame(grid))
    assert engine_code == code and same_readings(engine.iloc[:, 1:].to_numpy(dtype=np.float64), want)
    ours, compression = compress_grid(grid)
    assert same_readings(ours.readings, want)
    assert ours.row_labels == grid.row_labels
    assert ours.column_labels == tuple(str(i) for i in range(1, want.shape[1] + 1))
    assert (compression.from_cols, compression.to_cols) == (grid.shape[1], want.shape[1])


@pytest.mark.parametrize('n_cols', [160, 163, 164, 58, 60, 69, 50, 53, 55, 57])
def test_v2_compresses_as_v1_on_every_width_a_pipe_type_takes(n_cols):
    check_against_v1(made_up(40, n_cols, seed=n_cols))


def test_the_pipe_type_is_v1s_reading_of_the_width():
    assert [detect_pipe_type(n) for n in (164, 999, 60, 64, 69, 53, 57, 50)] == ['MT', 'MT', 'CK', 'CK', 'CK', 'BR', 'BR', 'BR']
    for n in (49, 45, 70, 159):
        with pytest.raises(ValueError):
            detect_pipe_type(n)


def test_each_new_reading_is_the_thinnest_of_its_group():
    grid = ScanGrid.build(['0'], [str(j) for j in range(53)], [[30.0 + j for j in range(53)]])
    out, compression = compress_grid(grid)
    # booster: 0, then overlapping pairs (1,2), (2,3) ... each the smaller
    assert out.readings[0, :4].tolist() == [30.0, 31.0, 32.0, 33.0]
    assert (compression.pipe_type, compression.from_cols, compression.to_cols, compression.unread_cols) == (
        'Booster Line', 53, 45, 0)


def real_scans():
    """A few of v1's real scans of each width compress takes, with their parquet files, smallest first."""
    db = V1_DATA / 'metadata.db'
    if not db.exists():
        return []
    conn = sqlite3.connect(f'file:{db.as_posix()}?mode=ro&immutable=1', uri=True)
    try:
        found = []
        for width in (164, 60, 53, 55):
            rows = conn.execute('SELECT id FROM datasets WHERE col_count = ? AND row_count > 200 '
                                'ORDER BY row_count LIMIT ?', (width + 1, PER_WIDTH)).fetchall()
            found += [(width, V1_DATA / 'datasets' / r[0] / 'data.parquet') for r in rows]
        return [f for f in found if f[1].exists()]
    finally:
        conn.close()


@pytest.mark.skipif(not real_scans(), reason="v1's data folder isn't on this machine")
@pytest.mark.parametrize('width,path', real_scans() or [(0, None)])
def test_v2_compresses_as_v1_on_real_scans(width, path):
    frame = pq.read_table(path).to_pandas()
    readings = frame.iloc[:, 1:].apply(pd.to_numeric, errors='coerce').to_numpy(dtype=np.float64)
    grid = ScanGrid.build([str(v) for v in frame.iloc[:, 0]], [str(c) for c in frame.columns[1:]], readings)
    assert grid.shape[1] == width
    expected, code = v1_compress(frame)   # v1's own compress of v1's own dataset, as compress_dataset did
    want = expected.iloc[:, 1:].apply(pd.to_numeric, errors='coerce').to_numpy(dtype=np.float64)
    ours, compression = compress_grid(grid)
    assert same_readings(ours.readings, want)
    assert compression.to_cols == {'MT': 64, 'CK': 45, 'BR': 45}[code]
