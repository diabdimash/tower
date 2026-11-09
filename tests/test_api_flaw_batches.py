# tests/test_api_flaw_batches.py
"""
A flaw batch's screen underneath (M8 slice 7): runs that assess the flaws
that need it, or those chosen, with what they had when asked; inputs for many
flaws at once, all or none, with a fatigue preset and its water depth; and
the flaws' histograms checked against their sources together.
"""

import pytest
from fastapi.testclient import TestClient

from api.app import create_app
from backend.wiring import build_backend
from fatigue_source_for_tests import make_source

CRACK = {'initial_a_mm': 1.6, 'initial_2c_mm': 4.0, 'max_years': 30, 'n_increments': 4}


class HeldLane:
    """A lane that takes jobs but runs none until told, so a test can act between the press and the run."""

    def __init__(self, runner):
        self.runner = runner
        self._waiting = []

    def submit(self, job_id):
        self._waiting.append(job_id)

    def waiting(self):
        return list(self._waiting)

    def current(self):
        return None

    def run_all(self):
        while self._waiting:
            self.runner.run(self._waiting.pop(0))


@pytest.fixture
def backend(tmp_path):
    return build_backend(tmp_path / 'v2')


@pytest.fixture
def lane(backend, monkeypatch):
    held = HeldLane(backend.jobs)
    monkeypatch.setattr(backend.flaw_batch_runs, 'lane', held)
    return held


@pytest.fixture
def client(backend):
    app = create_app(backend)
    app.state.launch_job = lambda job_id: None
    return TestClient(app)


@pytest.fixture
def source(client, tmp_path):
    folder = make_source(tmp_path / 'Brava')
    make_source(folder, zones=(1,), depth_ft=6000, seed=4)
    return {**client.post('/api/histogram-sources', json={'name': 'Brava', 'folder': str(folder)}).json(), 'path': folder}


def flaw_in(client, source, batch_id, name, ready=True):
    flaw_id = client.post('/api/flaws', json={'name': name, 'batch_id': batch_id}).json()['flaw']['id']
    if ready:
        client.patch(f'/api/flaws/{flaw_id}/inputs', json={'values': CRACK})
        client.put(f'/api/flaws/{flaw_id}/histogram', json={'source_id': source['id'], 'water_depth_ft': 5000, 'zone': 'A'})
    return flaw_id


@pytest.fixture
def batch(client, source):
    batch_id = client.post('/api/flaw-batches', json={'name': 'Riser A'}).json()['id']
    ids = [flaw_in(client, source, batch_id, n) for n in ('J-1', 'J-2')] + [flaw_in(client, source, batch_id, 'J-3', ready=False)]
    return {'id': batch_id, 'flaws': ids}


def states(client, batch_id):
    return {r['name']: r['state'] for r in client.get(f'/api/flaw-batches/{batch_id}/flaws').json()}


# ---------------------------------------------------------------- runs

def test_a_run_assesses_what_needs_it_and_lists_what_it_cannot(client, backend, lane, batch):
    start = client.post(f"/api/flaw-batches/{batch['id']}/runs", json={})
    assert start.status_code == 202
    run = start.json()['run']
    assert run['state'] == 'queued' and run['total'] == 2 and run['reasons'] == {'never': 2}
    assert run['left_out'] == {'not_ready': [batch['flaws'][2]]}
    again = client.post(f"/api/flaw-batches/{batch['id']}/runs", json={}).json()
    assert again['joined'] and again['run']['job_id'] == run['job_id']                   # joined, not doubled

    # A flaw still to do can't be assessed on its own, or deleted, meanwhile
    sheet = client.get(f"/api/flaws/{batch['flaws'][0]}").json()
    alone = client.post(f"/api/flaws/{batch['flaws'][0]}/fatigue-runs", json={
        'inputs_fingerprint': sheet['inputs_fingerprint'], 'histogram_fingerprint': sheet['flaw']['histogram']['fingerprint']})
    assert alone.status_code == 409 and alone.json()['error'] == 'AlreadyBeingAssessed'
    assert client.delete(f"/api/flaws/{batch['flaws'][0]}").status_code == 409

    # What it assesses was pinned when asked: a change made while it waits is stale afterwards
    client.patch(f"/api/flaws/{batch['flaws'][1]}/inputs", json={'values': {'max_years': 25}})
    lane.run_all()
    done = client.get(f"/api/flaw-batch-runs/{run['job_id']}").json()
    assert done['state'] == 'done' and done['done'] == 2 and done['failures'] == []
    assert states(client, batch['id']) == {'J-1': 'up_to_date', 'J-2': 'stale', 'J-3': 'not_ready'}
    assert client.get(f"/api/flaw-batches/{batch['id']}/runs/latest").json()['job_id'] == run['job_id']

    # Then only the stale one needs it; or exactly those chosen
    rerun = client.post(f"/api/flaw-batches/{batch['id']}/runs", json={}).json()['run']
    assert rerun['reasons'] == {'stale': 1} and rerun['total'] == 1
    assert client.post(f"/api/flaw-batch-runs/{rerun['job_id']}/cancel").json()['state'] == 'cancelled'
    chosen = client.post(f"/api/flaw-batches/{batch['id']}/runs", json={'flaw_ids': [batch['flaws'][0]]}).json()['run']
    assert chosen['chosen'] and chosen['reasons'] == {'chosen': 1}
    lane.run_all()
    assert states(client, batch['id'])['J-1'] == 'up_to_date'


def test_a_run_refuses_flaws_of_another_batch_and_says_when_nothing_needs_it(client, lane, batch, source):
    other = client.post('/api/flaw-batches', json={'name': 'Riser B'}).json()['id']
    stranger = flaw_in(client, source, other, 'K-1')
    refused = client.post(f"/api/flaw-batches/{batch['id']}/runs", json={'flaw_ids': [stranger]})
    assert refused.status_code == 422
    client.post(f"/api/flaw-batches/{batch['id']}/runs", json={})
    lane.run_all()
    nothing = client.post(f"/api/flaw-batches/{batch['id']}/runs", json={})
    assert nothing.status_code == 409 and nothing.json()['error'] == 'NothingToAssess'
    assert '1 without inputs or a histogram' in nothing.json()['detail']


# ---------------------------------------------------------------- many flaws' inputs

def test_inputs_for_many_flaws_all_or_none(client, batch):
    ids = batch['flaws']
    sheet = client.post('/api/flaw-inputs/sheet', json={'flaw_ids': ids}).json()
    assert sheet['flaws'] == 3 and sheet['without_inputs'] == [ids[2]] and sheet['presets'] == {'': 3}
    assert sheet['mixed']['initial_a_mm'] == 2 and sheet['agreed']['wall_thickness_mm'] == 25.4

    preview = client.post('/api/flaw-inputs/preview', json={'flaw_ids': ids, 'values': {'max_years': 40}}).json()
    assert preview['changed'] == ids and preview['now_stale'] == []
    assert client.post('/api/flaw-inputs/sheet', json={'flaw_ids': ids}).json()['mixed']['max_years'] == 2   # nothing saved

    # A crack deeper than one flaw's wall is refused, naming the flaw, and nothing is saved
    refused = client.post('/api/flaw-inputs', json={'flaw_ids': ids, 'values': {'initial_a_mm': 26}})
    assert refused.status_code == 422
    [problem] = refused.json()['problems']
    assert problem['loc'][-1] == 'initial_a_mm' and 'J-1, J-2, J-3' in problem['msg']
    done = client.post('/api/flaw-inputs', json={'flaw_ids': ids, 'values': {'max_years': 40}}).json()
    assert done['changed'] == ids
    assert client.post('/api/flaw-inputs/sheet', json={'flaw_ids': ids}).json()['agreed']['max_years'] == 40


def test_a_preset_for_many_flaws_with_its_water_depth(client, batch):
    ids = batch['flaws']
    preset = client.post('/api/fatigue-presets', json={'name': 'Deep', 'inputs': {'max_years': 35}, 'water_depth_ft': 6000}).json()
    preview = client.post('/api/flaw-inputs/preview', json={'flaw_ids': ids, 'preset_id': preset['id']}).json()
    assert preview['depth_moves'] == ids[:2] and preview['notes'] == ['J-3 has no histogram yet, so none was chosen at 6000 ft']
    assert client.get(f'/api/flaws/{ids[0]}').json()['flaw']['histogram']['water_depth_ft'] == 5000   # nothing moved

    done = client.post('/api/flaw-inputs', json={'flaw_ids': ids, 'preset_id': preset['id']}).json()
    assert done['preset']['name'] == 'Deep' and done['depth_moves'] == ids[:2]
    sheet = client.get(f'/api/flaws/{ids[0]}').json()
    assert sheet['preset']['name'] == 'Deep' and sheet['flaw']['histogram']['water_depth_ft'] == 6000


# ---------------------------------------------------------------- sources

def test_sources_are_checked_together_and_taken_on_request(client, batch, source):
    ids = batch['flaws']
    checks = client.post('/api/flaw-inputs/source-checks', json={'flaw_ids': ids}).json()
    assert [c['check']['state'] for c in checks] == ['same', 'same', 'no_histogram']

    make_source(source['path'], zones=(1,), depth_ft=5000, seed=9)   # the source's files change
    checks = client.post('/api/flaw-inputs/source-checks', json={'flaw_ids': ids}).json()
    assert [c['check']['state'] for c in checks] == ['differs', 'differs', 'no_histogram']
    held = client.get(f'/api/flaws/{ids[0]}').json()['flaw']['histogram']['fingerprint']
    assert checks[0]['check']['source_histogram']['fingerprint'] != held               # reported, not applied

    assert client.post('/api/flaw-inputs/histograms/from-source', json={'flaw_ids': ids}).json() == ids[:2]
    checks = client.post('/api/flaw-inputs/source-checks', json={'flaw_ids': ids}).json()
    assert [c['check']['state'] for c in checks] == ['same', 'same', 'no_histogram']
