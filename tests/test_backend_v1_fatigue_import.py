# tests/test_backend_v1_fatigue_import.py
"""Fatigue from a v1 folder: sessions become flaws as v1 ran them, batches, presets, v1's results, compared with v2."""

import json
import sqlite3

import pytest

from backend.domain.v1_import import convert_fatigue_inputs, v2_id
from backend.jobs.runner import JobRunner
from backend.services.v1_fatigue_comparison import HEADLINE
from backend.wiring import build_backend
from fatigue_source_for_tests import make_source
from test_backend_v1_import import folder_digest, make_v1

DROPDOWN_MARINE = "{'value': 1, 'label': 'Marine'}"   # how some v1 sessions stored a dropdown choice


def v1_inputs_json(session):
    """A v1 analysis's inputs_json for a session row, nested as v1 stored it (before Pm0 was part of it)."""
    return json.dumps({
        'environment': {'environment': session['environment'] or 'MARINE', 'in_weld': True,
                        'cathodic_protection': session['cathodic_protection'] or '-850'},
        'control': {'n_blocks': 1, 'n_increments': session['n_increments'], 'max_years': session['max_years'],
                    'bs7910_version': 2015},
        'histogram': {'dataset_id': session['histogram_dataset_id'], 'water_depth_ft': session['water_depth_ft'] or 5000},
        'crack': {k: session[k] for k in ('weld_type', 'initial_a_mm', 'initial_2c_mm', 'embedment_p_mm',
                                          'crack_location', 'zone')},
        'geometry': {'outer_diameter_mm': 323.85, 'wall_thickness_mm': 31.75},
    })


@pytest.fixture
def v1(tmp_path):
    root = tmp_path / 'v1'
    make_v1(root)
    source = str(make_source(tmp_path / 'Fracture'))
    sessions = [
        # The old Pm0 default, a dropdown stored as text and a typed 0 depth, all as v1 ran them
        dict(id='f1', name='J-003', created_at='2026-01-15 21:10:34', batch_id='fb1', batch_sort_order=0,
             last_analysis_id='fa1', histogram_dataset_id=source, water_depth_ft=0.0, zone='A',
             environment=DROPDOWN_MARINE, cathodic_protection='-850', primary_membrane_mpa=444.0,
             primary_bending_mpa=0.0, weld_type='B', crack_location='EMB', initial_a_mm=1.6, initial_2c_mm=4.0,
             embedment_p_mm=7.0, max_years=30, n_increments=10),
        dict(id='f2', name='Single', created_at='2026-10-15 13:51:17', batch_id=None, batch_sort_order=None,
             last_analysis_id='fa2', histogram_dataset_id=source, water_depth_ft=5000.0, zone='C',
             environment='MARINE', cathodic_protection='-850', primary_membrane_mpa=None, primary_bending_mpa=None,
             weld_type='A', crack_location='EXT', initial_a_mm=1.0, initial_2c_mm=5.0, embedment_p_mm=0.0,
             max_years=40, n_increments=10),
        dict(id='f3', name='No source', created_at='2026-10-16 09:00:00', batch_id=None, batch_sort_order=None,
             last_analysis_id=None, histogram_dataset_id=None, water_depth_ft=5000.0, zone='A',
             environment='MARINE', cathodic_protection='-850', primary_membrane_mpa=None, primary_bending_mpa=None,
             weld_type='B', crack_location='EXT', initial_a_mm=0.5, initial_2c_mm=2.0, embedment_p_mm=0.0,
             max_years=60, n_increments=1),
    ]
    db = sqlite3.connect(root / 'metadata.db')
    for s in sessions:
        db.execute(f"INSERT INTO fatigue_sessions ({', '.join(s)}) VALUES ({', '.join('?' * len(s))})", list(s.values()))
    db.execute('INSERT INTO fatigue_batch_sessions VALUES (?, ?, ?, ?, ?)',
               ('fb1', 'Test Batch', None, json.dumps({'water_depth_ft': 5000, 'n_increments': 100}), '2026-01-15'))
    db.executemany('INSERT INTO fatigue_presets VALUES (?, ?, ?, ?, ?, ?, ?)', [
        ('fp1', 'Air Environment', 'simple', 'simple', json.dumps(
            {'environment': 'AIR', 'cathodic_protection': 'FREE', 'max_years': 60, 'water_depth_ft': 0}), 0, None),
        ('fp2', 'Standard', None, 'detailed', json.dumps(
            {'primary_membrane_mpa': None, 'km_misalignment': 1.1, 'unknown_key': 3}), 0, '2026-01-01'),
    ])
    edited_since = {**sessions[0], 'initial_a_mm': 1.5}   # f1's crack was changed after its run
    for analysis_id, s, life in (('fa1', edited_since, 12.5), ('fa2', sessions[1], 30.0)):
        db.execute('INSERT INTO fatigue_analyses (id, session_id, inputs_json, remaining_life_years, failure_mode, '
                   'final_a_mm, calculated_at, history_json) VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
                   (analysis_id, s['id'], v1_inputs_json(s), life, 'FAD_EXCEEDED', 3.2, '2026-10-15 13:58:53', '{}'))
    db.commit()
    db.close()
    return root


@pytest.fixture
def backend(tmp_path):
    return build_backend(tmp_path / 'v2')


def run_import(backend, root):
    plan, job = backend.v1_import.start(root)
    return plan, JobRunner(backend, backend.jobs.store, max_workers=2).run(job.id)


def test_the_plan_counts_fatigue_and_writes_nothing(backend, v1):
    before = folder_digest(v1)
    plan = backend.v1_import.plan(v1)
    assert plan.fatigue_session_ids == ['f1', 'f2', 'f3']   # batch sessions first
    assert (plan.flaws_already_imported, plan.flaw_batches, plan.fatigue_presets) == (0, 1, 2)
    assert backend.flaws.list() == [] and folder_digest(v1) == before


def test_sessions_come_across_as_v1_ran_them(backend, v1):
    before = folder_digest(v1)
    plan, job = run_import(backend, v1)
    assert (job.state, job.failed) == ('finished', 0) and folder_digest(v1) == before

    f1 = v2_id('flaw', 'f1')
    inputs = backend.flaws.inputs(f1)
    assert inputs.environment == 'MARINE'
    assert inputs.design_yield_mpa is None and inputs.primary_bending_mpa is None   # Pm0 444, not 0.8 x 444
    flaw = backend.flaws.get(f1)
    assert (flaw.histogram.water_depth_ft, flaw.histogram.zone) == (5000, 'A')
    notes = ' | '.join(backend.v1_import.imports.flaw_source(f1).notes)
    assert 'water_depth_ft = 0.0 and ran it as 5000' in notes
    assert 'ran it as \'MARINE\'' in notes and 'Pm0 = 444' in notes

    f3 = v2_id('flaw', 'f3')
    assert backend.flaws.get(f3).histogram is None
    assert any('no stress histogram source' in n for n in backend.v1_import.imports.flaw_source(f3).notes)

    [batch] = backend.flaw_batches.list()
    assert batch.name == 'Test Batch' and backend.flaw_batches.flaw_ids(batch.id) == [f1]
    presets = {p.name: p for p in backend.fatigue_presets.list()}
    assert presets['Standard'].inputs == {'design_yield_mpa': None, 'km_misalignment': 1.1}
    assert presets['Standard'].water_depth_ft is None and presets['Air Environment'].water_depth_ft == 5000
    assert any('unknown_key' in n for n in plan.fatigue_preset_notes)

    # v1's result keeps the inputs it was made with
    [result] = backend.v1_import.imports.fatigue_results(f1)
    assert result.id == 'fa1' and result.results['remaining_life_years'] == 12.5
    assert result.inputs.design_yield_mpa is None and result.histogram.zone == 'A'
    assert 'history_json' not in result.results


def test_importing_again_changes_nothing(backend, v1):
    run_import(backend, v1)
    f2 = v2_id('flaw', 'f2')
    backend.flaws.set_inputs(f2, backend.flaws.inputs(f2).model_copy(update={'max_years': 99}))   # v2 work since
    plan, _ = run_import(backend, v1)
    assert plan.flaws_already_imported == 3 and len(backend.flaws.list()) == 3
    assert backend.flaws.inputs(f2).max_years == 99 and len(backend.fatigue_presets.list()) == 2


def test_v1_results_are_compared_on_their_own_inputs(backend, v1):
    run_import(backend, v1)
    report = backend.v1_fatigue_comparison.report()
    assert (report['v1_results'], report['compared'], report['differ']) == (2, 2, 2)   # the fixture's are made up
    by_flaw = {c.flaw_name: c for c in report['comparisons']}
    assert by_flaw['Single'].basis == 'current inputs' and by_flaw['Single'].assessment_id
    assert by_flaw['J-003'].basis == 'v1 inputs'   # its crack was changed after that run

    # With v1's values set to what v2 gives, nothing differs
    for c in report['comparisons']:
        flaw_id = c.flaw_id
        [v1_result] = backend.v1_import.imports.fatigue_results(flaw_id)
        flaw = backend.flaws.get(flaw_id)
        v2 = backend.fatigue.evaluate(v1_result.inputs, backend.flaws.histogram_data(flaw.histogram.fingerprint),
                                      v1_result.histogram.water_depth_ft, v1_result.histogram.zone)
        with sqlite3.connect(backend.db.path) as conn:
            conn.execute('UPDATE v1_fatigue_results SET results_json = ? WHERE id = ?',
                         (json.dumps({v1_key: v2[key] for key, v1_key in HEADLINE.items()}), v1_result.id))
    again = backend.v1_fatigue_comparison.report()
    assert (again['identical'], again['differ']) == (2, 0)
    assert len(backend.fatigue.for_flaw(v2_id('flaw', 'f2'))) == 1   # the up-to-date assessment is reused


def test_only_the_exact_old_default_pair_is_read_as_pm0():
    base = {'primary_bending_mpa': 0.0, 'histogram_dataset_id': 'x'}
    assert convert_fatigue_inputs({**base, 'primary_membrane_mpa': 444.0})[0].design_yield_mpa is None
    assert convert_fatigue_inputs({**base, 'primary_membrane_mpa': 520.0})[0].design_yield_mpa == 520.0
    kept, _, notes = convert_fatigue_inputs({**base, 'primary_membrane_mpa': 444.0}, current=False)
    assert kept.design_yield_mpa == 444.0 and not notes   # a v1 result keeps what v1 ran


def test_a_flaw_batch_keeps_v1_s_order(backend, v1):
    """v1 lists a batch by sort order, then when each session was made; it left every sort order empty (M8 review)."""
    db = sqlite3.connect(v1 / 'metadata.db')
    row = db.execute('SELECT * FROM fatigue_sessions WHERE id = ?', ('f1',)).fetchone()
    names = [d[0] for d in db.execute('SELECT * FROM fatigue_sessions LIMIT 0').description]
    db.execute('UPDATE fatigue_sessions SET batch_sort_order = NULL WHERE id = ?', ('f1',))
    for sid, made in (('zz-first', '2026-01-15 21:04:38'), ('aa-last', '2026-01-22 16:00:50')):   # ids that sort the other way
        copy = dict(zip(names, row), id=sid, name=sid, created_at=made, batch_sort_order=None, last_analysis_id=None)
        db.execute(f"INSERT INTO fatigue_sessions ({', '.join(copy)}) VALUES ({', '.join('?' * len(copy))})",
                   list(copy.values()))
    db.commit()
    db.close()
    run_import(backend, v1)
    [batch] = backend.flaw_batches.list()
    assert backend.flaw_batches.flaw_ids(batch.id) == [v2_id('flaw', s) for s in ('zz-first', 'f1', 'aa-last')]
