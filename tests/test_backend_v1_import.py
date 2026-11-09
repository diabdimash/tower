# tests/test_backend_v1_import.py
"""Import from a v1 folder (ADR 0004): what comes across, the session-wins rule, repeat safety, v1 untouched."""

import hashlib
import json
import sqlite3

import numpy as np
import pandas as pd
import pytest

from backend.domain.v1_import import v2_id
from backend.jobs.runner import JobRunner
from backend.store.v1_folder import NotAV1DataFolder
from backend.wiring import build_backend

BATCH_INPUTS = {'pipe_type': 'Main Tube', 'nominal_wall_in': 1.0, 's_mm': 9.5, 'years_service': 9,
                'config_display': 'MR-6', 'c_mm': 26.2, 'mode': 'global'}
SESSION_INPUTS = {**BATCH_INPUTS, 'years_service': 12, 'surprise_key': 3}
EDITED_IN_SESSION = {**BATCH_INPUTS, 'years_service': 20, 'config_display': 'MR-6 - Main Tube [Modified]'}
BAD_INPUTS = {**BATCH_INPUTS, 'nominal_wall_in': 0}


# v1's fatigue tables, with the columns the import reads (tests/test_backend_v1_fatigue_import.py fills them)
V1_FATIGUE_TABLES = """
    CREATE TABLE fatigue_sessions (id TEXT PRIMARY KEY, name TEXT, created_at TIMESTAMP, updated_at TIMESTAMP,
        batch_id TEXT, batch_sort_order INTEGER, last_analysis_id TEXT, histogram_dataset_id TEXT,
        water_depth_ft REAL, zone TEXT, environment TEXT, cathodic_protection TEXT, primary_membrane_mpa REAL,
        primary_bending_mpa REAL, km_misalignment REAL, weld_type TEXT, crack_location TEXT, initial_a_mm REAL,
        initial_2c_mm REAL, embedment_p_mm REAL, max_years INTEGER, n_increments INTEGER,
        applied_preset_id TEXT);
    CREATE TABLE fatigue_batch_sessions (id TEXT PRIMARY KEY, name TEXT, description TEXT,
        default_config_json TEXT, created_at TIMESTAMP);
    CREATE TABLE fatigue_presets (id TEXT PRIMARY KEY, name TEXT, description TEXT, preset_type TEXT,
        config_json TEXT, is_default INTEGER, created_at TIMESTAMP);
    CREATE TABLE fatigue_analyses (id TEXT PRIMARY KEY, session_id TEXT, inputs_json TEXT, inputs_hash TEXT,
        remaining_life_years REAL, failure_mode TEXT, final_a_mm REAL, final_2c_mm REAL, final_lr REAL,
        final_kr REAL, cycles_to_failure INTEGER, histogram_loops INTEGER, a_over_B REAL, a_over_2c REAL,
        kmat_mpa_sqrt_m REAL, history_json TEXT, calculated_at TIMESTAMP, calculation_time_seconds REAL,
        stable_a_mm REAL, stable_2c_mm REAL);
"""


def readings(seed, rows=6, cols=4):
    return np.round(np.random.default_rng(seed).uniform(20, 25, (rows, cols)), 2)


def make_v1(root):
    """A small v1 folder: two batches, a session opened from a batch item, a standalone session,
    an unused scan, a scan whose readings are gone, and a session without a scan."""
    (root / 'datasets').mkdir(parents=True)
    grids = {}
    for i, ds in enumerate(['d1', 'd2', 'd3', 'd4', 'd_unused', 'd_gone']):
        grids[ds] = readings(i)
        if ds == 'd_gone':
            continue
        frame = pd.DataFrame(grids[ds], columns=[f'{j * 6.8:.1f}mm' for j in range(4)])
        frame.insert(0, 'Position', [f'{r * 6.0:.1f} mm' for r in range(len(frame))])
        (root / 'datasets' / ds).mkdir()
        frame.to_parquet(root / 'datasets' / ds / 'data.parquet')

    db = sqlite3.connect(root / 'metadata.db')
    db.executescript("""
        CREATE TABLE datasets (id TEXT PRIMARY KEY, source_filename TEXT, row_count INTEGER, col_count INTEGER,
                               grid_hash TEXT);
        CREATE TABLE sessions (id TEXT PRIMARY KEY, name TEXT, dataset_id TEXT, source_batch_item_id TEXT,
                               current_inputs JSON, updated_at TIMESTAMP);
        CREATE TABLE batch_sessions (id TEXT PRIMARY KEY, name TEXT, description TEXT, created_at TIMESTAMP);
        CREATE TABLE batch_items (id TEXT PRIMARY KEY, batch_session_id TEXT, dataset_id TEXT, filename TEXT,
                                  display_order INTEGER, inputs JSON, last_analysis_id TEXT, is_compressed INTEGER,
                                  original_grid_size TEXT, compressed_grid_size TEXT, created_at TIMESTAMP);
        CREATE TABLE analyses (id TEXT PRIMARY KEY, session_id TEXT, batch_item_id TEXT, dataset_id TEXT,
                               inputs JSON, results JSON, summary JSON, grid_hash TEXT, status TEXT,
                               started_at TIMESTAMP, completed_at TIMESTAMP, created_at TIMESTAMP);
        CREATE TABLE presets (id TEXT PRIMARY KEY, name TEXT, description TEXT, category TEXT, manufacturer TEXT,
                              pipe_type TEXT, joint_type TEXT, inputs TEXT, created_at TIMESTAMP);
    """ + V1_FATIGUE_TABLES)
    for ds in grids:
        db.execute('INSERT INTO datasets VALUES (?, ?, 6, 4, ?)', (ds, f'{ds}.csv', f'hash-{ds}'))
    db.executemany('INSERT INTO batch_sessions VALUES (?, ?, ?, ?)', [
        ('b1', 'Riser A', 'first', '2026-01-01 10:00:00'), ('b2', 'Riser B', None, '2026-02-01 10:00:00')])
    db.executemany('INSERT INTO batch_items VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', [
        ('i1', 'b1', 'd1', 'joint-1.csv', 1, json.dumps(BATCH_INPUTS), 'a_s1', 0, None, None, '2026-01-01'),
        ('i2', 'b1', 'd2', 'joint-2.csv', 0, json.dumps(BAD_INPUTS), None, 1, '6x5', '6x4', '2026-01-01'),
        ('i3', 'b2', 'd3', 'joint-3.csv', 0, json.dumps(BATCH_INPUTS), 'a3', 0, None, None, '2026-02-01'),
        ('i_gone', 'b2', 'd_gone', 'joint-gone.csv', 1, json.dumps(BATCH_INPUTS), None, 0, None, None, '2026-02-01'),
    ])
    db.executemany('INSERT INTO sessions VALUES (?, ?, ?, ?, ?, ?)', [
        ('s1', 'joint-1 closer look', 'd1', 'i1', json.dumps(SESSION_INPUTS), '2026-03-01 09:00:00'),
        ('s3', 'joint-3 edited', 'd3', 'i3', json.dumps(EDITED_IN_SESSION), '2026-03-05 09:00:00'),
        ('s4', 'standalone', 'd4', None, json.dumps({**BATCH_INPUTS, 'config_display': 'Broken'}), '2026-03-02 09:00:00'),
        ('s_none', 'no scan', None, None, None, '2026-03-03 09:00:00'),
    ])
    results = {'min_rl_collapse_years': 8.0, 'min_rl_burst_years': 60, 'series_burst_years': [60, 60]}
    db.executemany('INSERT INTO analyses VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', [
        ('a0', None, 'i1', 'd1', json.dumps(BATCH_INPUTS), json.dumps(results),
         json.dumps({'min_remaining_life': 9.0}), 'hash-d1', 'complete', '2026-01-01', '2026-01-01', '2026-01-01'),
        ('a1', None, 'i1', 'd1', json.dumps(BATCH_INPUTS), json.dumps(results),
         json.dumps({'min_remaining_life': 8.0}), 'hash-d1', 'complete', '2026-01-02', '2026-01-02', '2026-01-02'),
        ('a_s1_old', 's1', 'i1', 'd1', json.dumps(SESSION_INPUTS), json.dumps(results),
         json.dumps({'min_remaining_life': 7.0}), 'hash-d1', 'complete', '2026-03-01', '2026-03-01', '2026-03-01'),
        ('a_s1', 's1', 'i1', 'd1', json.dumps(SESSION_INPUTS), json.dumps(results),
         json.dumps({'min_remaining_life': 6.0}), 'an-older-grid', 'complete', '2026-03-02', '2026-03-02', '2026-03-02'),
        ('a3', None, None, 'd3', json.dumps(BATCH_INPUTS), json.dumps(results),
         json.dumps({'min_remaining_life': 5.0}), 'hash-d3', 'complete', '2026-02-02', '2026-02-02', '2026-02-02'),
        ('a_s1_failed', 's1', None, 'd1', '{}', '{}', None, 'hash-d1', 'error', '2026-03-03', None, '2026-03-03'),
    ])
    db.executemany('INSERT INTO presets VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)', [
        ('p1', 'MR-6 - Main Tube', None, 'Manufacturer', 'MR-6', 'Main Tube', 'Slick',
         json.dumps({'nominal_wall_in': 1.0, 'years_service': 9}), '2026-02-06 20:36:47'),
        ('p_bad', 'Broken', None, 'Custom', None, None, None, json.dumps({'nominal_wall_in': -1}), None),
    ])
    db.commit()
    db.close()
    return grids


def folder_digest(root):
    return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(root.rglob('*')) if p.is_file()}


@pytest.fixture
def v1(tmp_path):
    root = tmp_path / 'v1'
    grids = make_v1(root)
    return root, grids


@pytest.fixture
def backend(tmp_path):
    return build_backend(tmp_path / 'v2')


def run_import(backend, v1_root):
    plan, job = backend.v1_import.start(v1_root)
    runner = JobRunner(backend, backend.jobs.store, max_workers=2)
    return plan, runner.run(job.id)


def test_the_plan_writes_nothing(backend, v1):
    root, _ = v1
    before = folder_digest(root)
    plan = backend.v1_import.plan(root)

    # batch order as v1's screen shows it (when added, then as inserted; v1 never sets display_order), then standalone
    assert plan.dataset_ids == ['d1', 'd2', 'd3', 'd4']
    assert (plan.in_batches, plan.standalone, plan.batches, plan.presets) == (3, 1, 2, 1)
    assert plan.missing_readings == ['d_gone.csv'] and plan.unused_skipped == 1
    assert plan.sessions_without_scan == ['no scan']
    assert plan.preset_notes and plan.preset_notes[0].startswith('Broken:')
    assert plan.fatigue_session_ids == [] and (plan.flaw_batches, plan.fatigue_presets) == (0, 0)
    assert backend.scans.list() == [] and backend.batches.list() == [] and backend.presets.list() == []
    assert folder_digest(root) == before


def test_an_import_brings_scans_batches_presets_and_v1_results(backend, v1):
    root, grids = v1
    before = folder_digest(root)
    plan, job = run_import(backend, root)
    assert (job.state, job.done, job.failed) == ('finished', 4, 0)
    assert folder_digest(root) == before   # v1 untouched

    # Readings exactly as v1 had them
    for ds in plan.dataset_ids:
        np.testing.assert_array_equal(backend.scans.grid(v2_id('scan', ds)).readings, grids[ds])

    # One scan for the batch item and the session opened from it. Their inputs differ, and the
    # session wasn't changed after the newest run: the batch item's copy is current
    d1 = v2_id('scan', 'd1')
    assert backend.scans.get(d1).name == 'joint-1.csv'
    assert backend.scans.inputs(d1).years_service == 9
    source = backend.v1_import.imports.source(d1)
    assert source.v1_session_ids == ['s1'] and source.v1_batch_items == ['i1']
    [conflict] = [n for n in source.notes if 'differ' in n]
    assert 'years_service: batch item 9.0, session 12.0' in conflict and "the batch item's are current" in conflict
    assert not any('config_display' in n or 'c_mm' in n for n in source.notes)   # known screen-only keys

    # A session changed after the newest run, to inputs that run didn't use: the session's copy is current
    d3 = v2_id('scan', 'd3')
    assert backend.scans.inputs(d3).years_service == 20
    assert any("the session's are current" in n for n in backend.v1_import.imports.source(d3).notes)
    # the preset v1 says the current inputs were filled from comes across with them
    assert backend.scans.inputs_preset_id(d3) == v2_id('preset', 'p1')
    d1 = v2_id('scan', 'd1')
    assert backend.scans.inputs_preset_id(d1) is None
    assert ('v1 says its inputs were filled from preset "MR-6", which v1 no longer has'
            in backend.v1_import.imports.source(d1).notes)
    d4 = v2_id('scan', 'd4')
    assert backend.scans.inputs_preset_id(d4) is None
    assert any('preset "Broken", which was left out of the import' in n for n in backend.v1_import.imports.source(d4).notes)

    # What v1 showed (the session's run, which also became the item's pointer) and the batch's own
    # latest run, each with the inputs it was made with; failed and superseded runs are not kept
    results = {r.id: r for r in backend.v1_import.imports.results(d1)}
    assert set(results) == {'a1', 'a_s1'}
    assert results['a_s1'].shown_by_v1 and not results['a1'].shown_by_v1
    assert results['a1'].kept_for == 'batch item' and results['a1'].inputs.years_service == 9
    assert results['a_s1'].kept_for == 'batch item' and results['a_s1'].inputs.years_service == 12   # the item's pointer
    assert any('surprise_key' in n for n in source.notes)   # an unknown key is named, not silently lost
    assert results['a_s1'].min_remaining_life_years == 6.0 and results['a_s1'].readings_changed
    assert not results['a1'].readings_changed
    assert 'series_burst_years' not in results['a1'].results and results['a1'].results['min_rl_burst_years'] == 60

    # Inputs v2 rejects: the scan still comes across, without current inputs, saying why
    d2 = v2_id('scan', 'd2')
    assert backend.scans.inputs(d2) is None
    notes = backend.v1_import.imports.source(d2).notes
    assert any('nominal_wall_in' in n and 'not valid' in n for n in notes)
    assert any('6x5 -> 6x4' in n for n in notes)

    # Batches in v1 order, scans in batch order; the missing scan is left out
    batches = {b.name: b for b in backend.batches.list()}
    assert batches['Riser A'].description == 'first'
    assert backend.batches.scan_ids(batches['Riser A'].id) == [d1, d2]   # added together: as inserted, as v1 shows them
    assert backend.batches.scan_ids(batches['Riser B'].id) == [v2_id('scan', 'd3')]
    assert [p.name for p in backend.presets.list()] == ['MR-6 - Main Tube']

    # An untagged batch run is found through the item's pointer
    [d3_result] = backend.v1_import.imports.results(v2_id('scan', 'd3'))
    assert d3_result.id == 'a3' and d3_result.shown_by_v1 and d3_result.min_remaining_life_years == 5.0


def test_importing_again_changes_nothing(backend, v1):
    root, _ = v1
    run_import(backend, root)
    edited = backend.scans.inputs(v2_id('scan', 'd1')).model_copy(update={'years_service': 30})
    backend.scans.set_inputs(v2_id('scan', 'd1'), edited)   # work done in v2 since

    plan, job = run_import(backend, root)
    assert plan.already_imported == 4 and job.done == 4
    assert len(backend.scans.list()) == 4 and len(backend.batches.list()) == 2 and len(backend.presets.list()) == 1
    assert backend.scans.inputs(v2_id('scan', 'd1')).years_service == 30


def test_an_interrupted_scan_import_completes_without_a_second_copy(backend, v1):
    root, _ = v1
    backend.v1_import.start(root)
    scan_id = v2_id('scan', 'd1')
    # A try that stopped after copying the readings, before recording the import
    from backend.store.v1_folder import V1Folder
    backend.scans.add('partial', V1Folder(root).grid('d1'), scan_id=scan_id)

    assert backend.v1_import.import_scan(root, 'd1') == scan_id
    assert len(backend.scans.list()) == 1 and backend.v1_import.imports.source(scan_id) is not None
    assert len(backend.v1_import.imports.results(scan_id)) == 2


def test_only_a_v1_folder_is_imported_from(backend, tmp_path):
    with pytest.raises(NotAV1DataFolder):
        backend.v1_import.plan(tmp_path / 'v2')


def test_v1s_mode_key_decides_the_analysis_mode_when_they_disagree():
    from backend.domain.v1_import import convert_inputs
    inputs, notes = convert_inputs({**BATCH_INPUTS, 'mode': 'Local', 'analysis_mode': 'global'})
    assert inputs.analysis_mode == 'local' and any('disagree' in n for n in notes)
    inputs, notes = convert_inputs({**BATCH_INPUTS, 'mode': 'Global', 'analysis_mode': 'global'})
    assert inputs.analysis_mode == 'global' and notes == []
