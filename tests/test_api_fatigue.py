# tests/test_api_fatigue.py
"""
The fatigue API (M8 slice 2): flaws and their inputs, presets and
histograms, assessing a flaw from its screen and reading its answers, flaw
batches, fatigue presets and histogram sources, through the routes the
fatigue screens call.
"""

from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient

from api.app import create_app
from backend.domain.fatigue_assessment import FlawInputs
from backend.domain.fatigue_preset import FatiguePreset
from backend.domain.v1_import import V1FatigueResult, V1Flaw, V1HistogramChoice
from backend.wiring import build_backend
from engine import ENGINE_VERSION
from fatigue_source_for_tests import make_source

CRACK = {'initial_a_mm': 1.6, 'initial_2c_mm': 4.0, 'max_years': 30, 'n_increments': 4}


@pytest.fixture
def backend(tmp_path):
    return build_backend(tmp_path / 'v2')


@pytest.fixture
def launched():
    return []


@pytest.fixture
def client(backend, launched):
    app = create_app(backend)
    app.state.launch_job = launched.append   # held, so the test runs it when it wants
    return TestClient(app)


@pytest.fixture
def source(client, tmp_path):
    folder = make_source(tmp_path / 'Brava')
    make_source(folder, zones=(1,), depth_ft=6000, seed=4)
    response = client.post('/api/histogram-sources', json={'name': 'Brava', 'folder': str(folder)})
    assert response.status_code == 201
    return {**response.json(), 'path': folder}


def ready_flaw(client, source, name='J-001'):
    flaw = client.post('/api/flaws', json={'name': name}).json()['flaw']
    client.patch(f"/api/flaws/{flaw['id']}/inputs", json={'values': CRACK})
    sheet = client.put(f"/api/flaws/{flaw['id']}/histogram",
                       json={'source_id': source['id'], 'water_depth_ft': 5000, 'zone': 'A'}).json()
    return sheet


def assess(client, backend, launched, sheet):
    order = {'inputs_fingerprint': sheet['inputs_fingerprint'],
             'histogram_fingerprint': sheet['flaw']['histogram']['fingerprint']}
    run = client.post(f"/api/flaws/{sheet['flaw']['id']}/fatigue-runs", json=order)
    assert run.status_code == 202, run.json()
    backend.jobs.run(launched.pop())
    done = client.get(f"/api/fatigue-runs/{run.json()['job_id']}").json()
    assert done['state'] == 'done', done
    return done


# ---------------------------------------------------------------- flaws

def test_a_new_flaw_is_not_ready_until_it_has_inputs_and_a_histogram(client, source):
    response = client.post('/api/flaws', json={'name': '  J-001 '})
    assert response.status_code == 201
    sheet = response.json()
    assert sheet['flaw']['name'] == 'J-001' and not sheet['is_set'] and sheet['inputs'] == FlawInputs().model_dump()
    assert sheet['preset'] is None and sheet['batch'] is None and sheet['flaw']['histogram'] is None
    assert sheet['fields']['pf_yield_mpa'] == {'applies': False, 'required': False,
                                               'why': 'A type B weld is pipe to pipe: its pipe-pipe values are used'}
    [row] = client.get('/api/flaws').json()
    assert row['state'] == 'not_ready' and row['why'] == ['no inputs yet', 'no stress histogram chosen']
    assert client.post('/api/flaws', json={'name': '  '}).status_code == 422

    renamed = client.put(f"/api/flaws/{sheet['flaw']['id']}/name", json={'name': 'J-002'}).json()
    assert renamed['flaw']['name'] == 'J-002'


def test_inputs_change_only_what_is_sent_and_refuse_what_makes_no_sense(client, source):
    sheet = ready_flaw(client, source)
    flaw_id = sheet['flaw']['id']
    assert sheet['is_set'] and sheet['inputs']['initial_a_mm'] == 1.6
    after = client.patch(f'/api/flaws/{flaw_id}/inputs', json={'values': {'crack_location': 'EMB',
                                                                          'embedment_p_mm': 8.0}}).json()
    assert after['inputs']['initial_2c_mm'] == 4.0 and after['fields']['embedment_p_mm']['applies']
    assert after['fields']['weld_attachment_length_mm']['applies'] is False

    for values, where in (({'initial_a_mm': 30.0}, 'initial_a_mm'),       # deeper than the 25.4 mm wall
                          ({'weld_type': 'D'}, 'weld_type'),
                          ({'embedment_p_mm': 0.0}, 'embedment_p_mm'),    # an embedded crack needs its p
                          ({'no_such_input': 1}, 'no_such_input')):
        refused = client.patch(f'/api/flaws/{flaw_id}/inputs', json={'values': values})
        assert refused.status_code == 422 and any(where in p['loc'] for p in refused.json()['problems']), values
    assert client.get(f'/api/flaws/{flaw_id}').json()['inputs'] == after['inputs']   # nothing saved


def test_a_preset_fills_links_and_says_what_its_depth_could_not_do(client, backend, source):
    created = client.post('/api/fatigue-presets', json={'name': 'Brava 21in', 'inputs': {'outer_diameter_mm': 533.4},
                                                        'water_depth_ft': 6000})
    assert created.status_code == 201
    preset = created.json()
    assert client.post('/api/fatigue-presets', json={'name': 'Brava 21in', 'inputs': {'max_years': 1}}).status_code == 409
    assert client.post('/api/fatigue-presets', json={'name': 'Bad', 'inputs': {'weld_type': 'Z'}}).status_code == 422

    flaw_id = ready_flaw(client, source)['flaw']['id']
    sheet = client.post(f'/api/flaws/{flaw_id}/inputs/preset', json={'preset_id': preset['id']}).json()
    assert sheet['preset'] == {'id': preset['id'], 'name': 'Brava 21in'} and sheet['note'] is None
    assert sheet['inputs']['outer_diameter_mm'] == 533.4 and sheet['flaw']['histogram']['water_depth_ft'] == 6000
    sheet = client.patch(f'/api/flaws/{flaw_id}/inputs', json={'values': {'outer_diameter_mm': 546.1}}).json()
    assert sheet['changed_from_preset'] == ['outer_diameter_mm']

    other = client.post('/api/flaws', json={'name': 'J-009'}).json()['flaw']['id']   # no histogram yet
    sheet = client.post(f'/api/flaws/{other}/inputs/preset', json={'preset_id': preset['id']}).json()
    assert 'choose the histogram' in sheet['note'] and sheet['is_set']

    [use] = client.get('/api/fatigue-presets/overview').json()
    assert (use['flaws'], use['differ'], use['from_v1']) == (2, 1, False)
    updated = client.put(f"/api/fatigue-presets/{preset['id']}",
                         json={'name': 'Brava 21 in', 'inputs': {'outer_diameter_mm': 546.1}}).json()
    assert updated['water_depth_ft'] is None and updated['created_at'] == preset['created_at']
    deleted = client.delete(f"/api/fatigue-presets/{preset['id']}").json()
    assert deleted['flaws_left'] == 2 and client.get(f'/api/flaws/{flaw_id}').json()['preset'] is None


# ---------------------------------------------------------------- histograms

def test_sources_offer_their_depths_and_a_changed_one_is_reported(client, source, tmp_path):
    assert client.get(f"/api/histogram-sources/{source['id']}/depths").json() == [
        {'water_depth_ft': 5000.0, 'zones': ['A', 'C']}, {'water_depth_ft': 6000.0, 'zones': ['A']}]
    taken = client.post('/api/histogram-sources', json={'name': 'Other', 'folder': str(source['path'])})
    assert taken.status_code == 409 and taken.json()['error'] == 'HistogramSourceTaken'
    gone = client.post('/api/histogram-sources', json={'name': 'Gone', 'folder': str(tmp_path / 'nowhere')}).json()
    assert client.get(f"/api/histogram-sources/{gone['id']}/depths").status_code == 409

    sheet = ready_flaw(client, source)
    flaw_id, held = sheet['flaw']['id'], sheet['flaw']['histogram']
    assert held['source_name'] == 'Brava' and (held['water_depth_ft'], held['zone']) == (5000, 'A')
    bins = client.get(f"/api/histograms/{held['fingerprint']}").json()
    assert len(bins['stress_ranges_mpa']) == len(bins['cycle_counts']) == held['bins']
    assert client.get('/api/histograms/nope').status_code == 404
    assert client.get('/api/histograms/..%2F..%2Fx').status_code == 404
    assert client.put(f'/api/flaws/{flaw_id}/histogram', json={'source_id': source['id'], 'water_depth_ft': 6000,
                                                               'zone': 'C'}).status_code == 409   # no such files

    assert client.get(f'/api/flaws/{flaw_id}/source-check').json()['state'] == 'same'
    viv = source['path'] / 'D5' / 'Zone-1' / 'VIV' / 'VIV-Zone-1-Hist-5000ft.csv'
    viv.write_text(viv.read_text().replace('\n', '\n0.25,7\n', 1))
    check = client.get(f'/api/flaws/{flaw_id}/source-check').json()
    assert check['state'] == 'differs' and check['source_histogram']['fingerprint'] != held['fingerprint']
    taken = client.post(f'/api/flaws/{flaw_id}/histogram/from-source').json()
    assert taken['flaw']['histogram']['fingerprint'] == check['source_histogram']['fingerprint']

    renamed = client.put(f"/api/histogram-sources/{source['id']}", json={'name': 'Brava riser'}).json()
    assert renamed['name'] == 'Brava riser'
    assert client.delete(f"/api/histogram-sources/{source['id']}").status_code == 204
    assert client.get(f'/api/flaws/{flaw_id}').json()['flaw']['histogram']['source_name'] == 'Brava'


# ---------------------------------------------------------------- assessing and answers

def test_assess_from_the_screen_then_read_the_answer_and_its_growth(client, backend, launched, source):
    sheet = ready_flaw(client, source)
    flaw_id = sheet['flaw']['id']
    assert client.get(f'/api/flaws/{flaw_id}/fatigue-runs/latest').json() is None
    done = assess(client, backend, launched, sheet)
    assert done['assessment_id'] and done['seconds'] >= 0

    [row] = client.get('/api/flaws').json()
    assert row['state'] == 'up_to_date' and row['answer']['assessment_id'] == done['assessment_id']
    assert row['answer']['remaining_life_years'] is not None and row['weld_type'] == 'B'
    results = client.get(f"/api/fatigue-assessments/{done['assessment_id']}").json()
    assert results['up_to_date'] and results['changed'] is None
    assert results['assessment']['engine_version'] == ENGINE_VERSION and results['assessment']['origin'] is None
    growth = client.get(f"/api/fatigue-assessments/{done['assessment_id']}/growth").json()
    assert len(growth['years']) == len(growth['a_mm']) == len(growth['delta_K']) > 1
    assert growth['a_mm'][0] == pytest.approx(1.6) and len(growth['fad_curve_Lr']) == len(growth['fad_curve_Kr'])

    client.patch(f'/api/flaws/{flaw_id}/inputs', json={'values': {'max_years': 31}})
    [row] = client.get('/api/flaws').json()
    assert row['state'] == 'stale' and row['why'] == ['inputs changed: max_years']
    [results] = client.get(f'/api/flaws/{flaw_id}/fatigue-assessments').json()
    assert not results['up_to_date'] and results['changed'] == {'inputs': ['max_years'], 'histogram': False,
                                                                 'engine': False}


def test_a_run_assesses_what_was_shown_and_refuses_otherwise(client, backend, launched, source):
    sheet = ready_flaw(client, source)
    flaw_id = sheet['flaw']['id']
    shown = {'inputs_fingerprint': sheet['inputs_fingerprint'],
             'histogram_fingerprint': sheet['flaw']['histogram']['fingerprint']}
    run = client.post(f'/api/flaws/{flaw_id}/fatigue-runs', json=shown).json()
    again = client.post(f'/api/flaws/{flaw_id}/fatigue-runs', json=shown).json()
    assert again['job_id'] == run['job_id'] and len(launched) == 1             # joined, not doubled
    assert client.delete(f'/api/flaws/{flaw_id}').status_code == 409          # being assessed

    client.patch(f'/api/flaws/{flaw_id}/inputs', json={'values': {'max_years': 25}})   # changed while it waits
    backend.jobs.run(launched.pop())
    done = client.get(f"/api/fatigue-runs/{run['job_id']}").json()
    made = client.get(f"/api/fatigue-assessments/{done['assessment_id']}").json()
    assert made['assessment']['inputs']['max_years'] == 30 and not made['up_to_date']   # the inputs it was asked with

    refused = client.post(f'/api/flaws/{flaw_id}/fatigue-runs', json=shown)
    assert refused.status_code == 409 and refused.json()['error'] == 'ChangedSinceShown'
    bare = client.post('/api/flaws', json={'name': 'bare'}).json()
    refused = client.post(f"/api/flaws/{bare['flaw']['id']}/fatigue-runs",
                          json={'inputs_fingerprint': 'x', 'histogram_fingerprint': 'y'})
    assert refused.status_code == 409 and refused.json()['error'] == 'NoInputs'

    cancel = client.post(f'/api/flaws/{flaw_id}/fatigue-runs', json={
        'inputs_fingerprint': client.get(f'/api/flaws/{flaw_id}').json()['inputs_fingerprint'],
        'histogram_fingerprint': shown['histogram_fingerprint']}).json()
    assert client.post(f"/api/fatigue-runs/{cancel['job_id']}/cancel").json()['state'] == 'cancelled'
    assert client.delete(f'/api/flaws/{flaw_id}').status_code == 204
    assert client.get(f'/api/flaws/{flaw_id}').status_code == 404


def test_imported_flaws_show_v1s_answer(client, backend, source):
    flaw_id = ready_flaw(client, source)['flaw']['id']
    backend.v1_import.imports.record_flaw(
        V1Flaw(flaw_id=flaw_id, v1_session_id='s1', imported_at=datetime(2026, 11, 8, tzinfo=timezone.utc), notes=[]),
        V1FatigueResult(id='a1', flaw_id=flaw_id, made_at=None, v1_inputs={}, inputs=None,
                        histogram=V1HistogramChoice(source=None, water_depth_ft=5000, zone='A'),
                        results={'remaining_life_years': 31.5, 'failure_mode': 'FAD_EXCEEDED'}), None)
    [row] = client.get('/api/flaws').json()
    assert row['v1'] == {'remaining_life_years': 31.5, 'failure_mode': 'FAD_EXCEEDED'} and row['state'] == 'never'
    shown = client.get(f'/api/flaws/{flaw_id}/v1-result').json()
    assert shown['remaining_life_years'] == 31.5 and shown['final_a_mm'] is None and shown['inputs'] is None
    assert shown['histogram'] == {'source': None, 'water_depth_ft': 5000, 'zone': 'A'}
    made_here = client.post('/api/flaws', json={'name': 'J-2'}).json()['flaw']['id']
    assert client.get(f'/api/flaws/{made_here}/v1-result').json() is None
    assert client.get('/api/flaws/nope/v1-result').status_code == 404


# ---------------------------------------------------------------- flaw batches

def test_flaw_batches_hold_flaws_in_order_one_batch_each(client, backend, launched, source):
    a = client.post('/api/flaw-batches', json={'name': 'Brava joints', 'description': 'first pass'}).json()
    b = client.post('/api/flaw-batches', json={'name': 'Other'}).json()
    one = ready_flaw(client, source, 'J-001')['flaw']['id']
    two = client.post('/api/flaws', json={'name': 'J-002', 'batch_id': a['id']}).json()
    assert two['batch'] == {'id': a['id'], 'name': 'Brava joints'}
    three = client.post('/api/flaws', json={'name': 'J-003'}).json()['flaw']['id']

    rows = client.post(f"/api/flaw-batches/{a['id']}/flaws", json={'flaw_ids': [one, three]}).json()
    assert [r['name'] for r in rows] == ['J-002', 'J-001', 'J-003']
    client.post(f"/api/flaw-batches/{b['id']}/flaws", json={'flaw_ids': [three]})        # moved, not copied
    assert [r['name'] for r in client.get(f"/api/flaw-batches/{a['id']}/flaws").json()] == ['J-002', 'J-001']
    rows = client.put(f"/api/flaw-batches/{a['id']}/flaws/order", json={'flaw_ids': [one, two['flaw']['id']]}).json()
    assert [r['name'] for r in rows] == ['J-001', 'J-002']
    assert client.put(f"/api/flaw-batches/{a['id']}/flaws/order", json={'flaw_ids': [one]}).status_code == 422
    assert client.post(f"/api/flaw-batches/{a['id']}/flaws/remove", json={'flaw_ids': [three]}).status_code == 422
    assert [r['batch']['name'] for r in client.get('/api/flaws').json()] == ['Brava joints', 'Brava joints', 'Other']

    assess(client, backend, launched, client.get(f'/api/flaws/{one}').json())
    assert client.get(f"/api/flaw-batches/{a['id']}/deletion").json() == {
        'batch_id': a['id'], 'name': 'Brava joints', 'flaws': 2, 'assessments': 1, 'flaws_deleted': False}
    kept = client.delete(f"/api/flaw-batches/{b['id']}").json()
    assert not kept['flaws_deleted'] and client.get(f'/api/flaws/{three}').json()['batch'] is None
    gone = client.delete(f"/api/flaw-batches/{a['id']}", params={'with_flaws': True}).json()
    assert gone['flaws_deleted'] and [r['name'] for r in client.get('/api/flaws').json()] == ['J-003']
    assert client.get(f"/api/flaw-batches/{a['id']}").status_code == 404


def test_the_v1_presets_are_marked(client, backend):
    backend.fatigue_presets.add(FatiguePreset(id='fp', name='Standard', inputs={'km_misalignment': 1.1},
                                              created_at=datetime(2026, 1, 1, tzinfo=timezone.utc)), v1_id='v1-fp')
    [use] = client.get('/api/fatigue-presets/overview').json()
    assert use['from_v1'] and use['flaws'] == 0
