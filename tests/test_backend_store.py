# tests/test_backend_store.py
"""v2's store: numbered migrations, and scans kept raw with a readings fingerprint."""

import math

import numpy as np
import pytest

from backend.domain.scan import ScanGrid
from backend.store.database import Database
from backend.store.migrations import LATEST_VERSION, MIGRATIONS, NewerDatabase, current_version, migrate
from backend.store.scans import ScanNotFound
from backend.wiring import build_backend

ROWS = ('6.0 mm', '12.0 mm')
COLS = ('0.0mm', '6.0mm', '12.0mm')
READINGS = [[24.9, 25.9, 25.6], [25.1, float('nan'), 429496623.0]]   # garbage stays: cleaning is per assessment


def grid(readings=READINGS):
    return ScanGrid.build(ROWS, COLS, readings)


# ---------------------------------------------------------------- migrations
def test_migrations_are_numbered_from_one():
    assert [m.version for m in MIGRATIONS] == list(range(1, len(MIGRATIONS) + 1))


def test_migrate_a_fresh_database_then_again(tmp_path):
    db = Database(tmp_path / 'tower2.db')
    assert current_version(db) == 0
    assert migrate(db) == LATEST_VERSION
    assert migrate(db) == LATEST_VERSION   # running again changes nothing
    with db.read() as conn:
        assert conn.execute('SELECT COUNT(*) FROM schema_version').fetchone()[0] == LATEST_VERSION


def test_a_newer_database_is_refused_untouched(tmp_path):
    db = Database(tmp_path / 'tower2.db')
    migrate(db)
    with db.transaction() as conn:
        conn.execute("INSERT INTO schema_version VALUES (?, 'from the future', 'x')", (LATEST_VERSION + 1,))
    with pytest.raises(NewerDatabase):
        migrate(db)


def test_a_failed_transaction_leaves_nothing(tmp_path):
    db = Database(tmp_path / 'tower2.db')
    migrate(db)
    with pytest.raises(RuntimeError):
        with db.transaction() as conn:
            conn.execute("INSERT INTO scans (id, name, n_rows, n_cols, fingerprint, created_at) "
                         "VALUES ('a', 'n', 1, 1, 'f', 'now')")
            raise RuntimeError
    with db.read() as conn:
        assert conn.execute('SELECT COUNT(*) FROM scans').fetchone()[0] == 0


def test_saved_inputs_get_the_internal_diameter_worked_out(tmp_path):
    # a choke/kill scan saved with wall 0.5 but v1's ID 4.5 becomes 5.5; one that agrees isn't touched
    from backend.domain.assessment import AssessmentInputs
    db = Database(tmp_path / 'tower2.db')
    migrate(db)
    off = AssessmentInputs(external_diameter_in=6.5, internal_diameter_in=4.5, nominal_wall_in=0.5).model_dump_json()
    agrees = AssessmentInputs().model_dump_json()
    with db.transaction() as conn:
        for id_, inputs in (('off', off), ('ok', agrees)):
            conn.execute("INSERT INTO scans (id, name, n_rows, n_cols, fingerprint, created_at, inputs_json) "
                         "VALUES (?, 'n', 1, 1, 'f', 'now', ?)", (id_, inputs))
        conn.execute("INSERT INTO scans (id, name, n_rows, n_cols, fingerprint, created_at) VALUES ('none', 'n', 1, 1, 'f', 'now')")
        for statement in next(m for m in MIGRATIONS if m.name == 'internal_diameter_derived').statements:
            conn.execute(statement)
    with db.read() as conn:
        saved = {r['id']: r['inputs_json'] for r in conn.execute('SELECT id, inputs_json FROM scans')}
    assert AssessmentInputs.model_validate_json(saved['off']).internal_diameter_in == 5.5
    assert saved['ok'] == agrees and saved['none'] is None


def test_saved_presets_lose_rate_and_years_and_riser_ones_get_a_collapse_pressure(tmp_path):
    import json
    db = Database(tmp_path / 'tower2.db')
    migrate(db)
    with db.transaction() as conn:
        for id_, maker in (('v1', 'HMF'), ('mine', 'Merton')):
            conn.execute("INSERT INTO presets (id, name, category, manufacturer, pipe_type, inputs_json, created_at) "
                         "VALUES (?, ?, 'Manufacturer', ?, 'Choke/Kill Line', ?, 'now')",
                         (id_, id_, maker, json.dumps({'nominal_wall_in': 1, 'years_service': 9, 'start_column': 10,
                                                       'corrosion_rate_lml_mm_per_yr': 0.231, 'internal_diameter_in': 4.5})))
        for statement in next(m for m in MIGRATIONS if m.name == 'preset_inputs').statements:
            conn.execute(statement)
    with db.read() as conn:
        saved = {r['id']: json.loads(r['inputs_json']) for r in conn.execute('SELECT id, inputs_json FROM presets')}
    assert saved['v1'] == {'nominal_wall_in': 1, 'pipe_type': 'Choke/Kill Line', 'collapse_pressure_psi': 1996.0}
    assert saved['mine'] == {'nominal_wall_in': 1, 'pipe_type': 'Choke/Kill Line'}   # not a v1 riser model


# ---------------------------------------------------------------- scan grid
def test_grid_is_read_only_and_checked():
    g = grid()
    with pytest.raises(ValueError):
        g.readings[0, 0] = 1.0
    with pytest.raises(ValueError, match='labels'):
        ScanGrid.build(ROWS, COLS[:2], READINGS)


def test_fingerprint_is_about_readings_only():
    assert grid().fingerprint == ScanGrid.build(('a', 'b'), ('x', 'y', 'z'), READINGS).fingerprint
    assert grid().fingerprint == grid([[24.9, 25.9, 25.6], [25.1, -float('nan'), 429496623.0]]).fingerprint
    assert grid([[-0.0] * 3, [1.0] * 3]).fingerprint == grid([[0.0] * 3, [1.0] * 3]).fingerprint
    assert grid().fingerprint != grid([[24.9, 25.9, 25.6], [25.1, 25.0, 429496623.0]]).fingerprint
    assert ScanGrid.build(('a',), ('x', 'y'), [[1.0, 2.0]]).fingerprint != \
        ScanGrid.build(('a', 'b'), ('x',), [[1.0], [2.0]]).fingerprint   # same values, different shape


# ---------------------------------------------------------------- scan store
def test_scan_round_trip(tmp_path):
    backend = build_backend(tmp_path)
    scan = backend.scans.add('BVS-002', grid(), source_filename='BVS-002-CK.CSV')
    assert (scan.n_rows, scan.n_cols) == (2, 3)
    assert backend.scans.get(scan.id) == scan
    assert backend.scans.list() == [scan]

    back = backend.scans.grid(scan.id)
    assert back.row_labels == ROWS and back.column_labels == COLS
    assert back.fingerprint == scan.fingerprint
    assert np.array_equal(back.readings, grid().readings, equal_nan=True)
    engine_grid = back.as_engine_grid()
    assert engine_grid[1][2] == 429496623.0 and math.isnan(engine_grid[1][1])


def test_scans_survive_a_restart(tmp_path):
    scan = build_backend(tmp_path).scans.add('s', grid())
    assert build_backend(tmp_path).scans.get(scan.id) == scan


def test_delete(tmp_path):
    backend = build_backend(tmp_path)
    scan = backend.scans.add('s', grid())
    backend.scans.delete(scan.id)
    assert not (tmp_path / 'scans' / f'{scan.id}.parquet').exists()
    with pytest.raises(ScanNotFound):
        backend.scans.get(scan.id)
    with pytest.raises(ScanNotFound):
        backend.scans.grid(scan.id)
    with pytest.raises(ScanNotFound):
        backend.scans.delete(scan.id)
