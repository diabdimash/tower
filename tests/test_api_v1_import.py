# tests/test_api_v1_import.py
"""
Bringing in v1's work (M11 slice 2): what a v1 folder would bring across,
new and here already, without writing anything; starting it; following it;
and running it again, which brings nothing twice.
"""

import sqlite3

import pytest
from fastapi.testclient import TestClient

from api.app import create_app
from backend.domain.v1_import import v2_id
from backend.jobs.runner import JobRunner
from backend.wiring import V1_ROOT_ENV, build_backend
from test_backend_v1_import import folder_digest, make_v1


@pytest.fixture
def v1(tmp_path):
    root = tmp_path / 'v1'
    make_v1(root)
    return root


@pytest.fixture
def backend(tmp_path):
    return build_backend(tmp_path / 'v2')


@pytest.fixture
def launched():
    return []


@pytest.fixture
def client(backend, launched):
    app = create_app(backend)
    app.state.launch_job = launched.append   # held: the test runs it
    return TestClient(app)


def parts(offer):
    return {p['what']: (p['count'], p['here']) for p in offer['parts']}


def run_launched(backend, launched):
    for job_id in launched:
        JobRunner(backend, backend.jobs.store, max_workers=2).run(job_id)
    launched.clear()


def test_the_offer_says_what_comes_across_and_writes_nothing(client, backend, v1):
    before = folder_digest(v1)
    offer = client.get('/api/v1-import', params={'folder': str(v1)}).json()
    assert offer['found'] and not offer['usual'] and offer['folder'] == str(v1.resolve())
    assert parts(offer) == {'scans': (4, 0), 'batches': (2, 0), 'presets': (1, 0), 'flaws': (0, 0),
                            'flaw_batches': (0, 0), 'fatigue_presets': (0, 0)}
    assert offer['new'] == 7
    left_out = offer['left_out']
    assert 'd_gone.csv: its readings file is gone' in left_out and 'no scan: its scan is gone from v1' in left_out
    assert any(n.startswith('Broken: left out') for n in left_out) and '1 v1 scan no session or batch uses' in left_out
    assert folder_digest(v1) == before and backend.scans.list() == []


def test_v1s_own_folder_is_the_usual_one(client, v1, monkeypatch, tmp_path):
    monkeypatch.setenv(V1_ROOT_ENV, str(v1))
    offer = client.get('/api/v1-import').json()
    assert offer['found'] and offer['usual'] and offer['new'] == 7
    monkeypatch.setenv(V1_ROOT_ENV, str(tmp_path / 'no v1 here'))
    offer = client.get('/api/v1-import').json()
    assert offer['usual'] and not offer['found'] and offer['why_not'] == 'there is no such folder'


def test_a_folder_that_cant_be_brought_in_says_why(client, tmp_path):
    (tmp_path / 'other').mkdir()
    offer = client.get('/api/v1-import', params={'folder': str(tmp_path / 'other')}).json()
    assert not offer['found'] and 'metadata.db' in offer['why_not']
    offer = client.get('/api/v1-import', params={'folder': str(tmp_path / 'v2')}).json()
    assert not offer['found'] and 'this v2 data folder' in offer['why_not']
    r = client.post('/api/v1-import', json={'folder': str(tmp_path / 'other')})
    assert r.status_code == 422 and r.json()['error'] == 'V1FolderRefused'


def test_start_follow_and_run_again(client, backend, v1, launched):
    r = client.post('/api/v1-import', json={'folder': str(v1)})
    assert r.status_code == 202
    run = r.json()
    assert run['state'] == 'working' and run['total'] == 4 and launched == [run['job_id']]
    assert len(backend.batches.list()) == 2 and len(backend.presets.list()) == 1   # these come across at once
    # another import while this one is waiting to run is refused
    again = client.post('/api/v1-import', json={'folder': str(v1)})
    assert again.status_code == 409 and again.json()['error'] == 'V1ImportRunning'

    run_launched(backend, launched)
    run = client.get(f"/api/v1-import/{run['job_id']}").json()
    assert run['state'] == 'finished' and run['done'] == 4 and run['failures'] == [] and run['already_here'] == 0
    assert [(i['kind'], i['name']) for i in run['came_across']] == [
        ('scan', 'joint-1.csv'), ('scan', 'joint-2.csv'), ('scan', 'joint-3.csv'), ('scan', 'standalone')]
    assert run['came_across'][0]['id'] == v2_id('scan', 'd1')

    offer = client.get('/api/v1-import', params={'folder': str(v1)}).json()
    assert offer['new'] == 0 and parts(offer)['scans'] == (4, 4) and parts(offer)['batches'] == (2, 2)

    run = client.post('/api/v1-import', json={'folder': str(v1)}).json()
    run_launched(backend, launched)
    run = client.get(f"/api/v1-import/{run['job_id']}").json()
    assert run['came_across'] == [] and run['already_here'] == 4
    assert len(backend.scans.list()) == 4 and len(backend.batches.list()) == 2 and len(backend.presets.list()) == 1


def test_v1s_folder_stays_as_it_was_though_its_database_is_in_wal_mode(client, backend, v1, launched):
    db = sqlite3.connect(v1 / 'metadata.db')   # as v1's own: WAL, closed cleanly (no -wal or -shm left)
    db.execute('PRAGMA journal_mode=WAL')
    db.close()
    before = folder_digest(v1)
    assert client.get('/api/v1-import', params={'folder': str(v1)}).json()['new'] == 7
    client.post('/api/v1-import', json={'folder': str(v1)})
    run_launched(backend, launched)
    assert len(backend.scans.list()) == 4
    assert folder_digest(v1) == before   # no -wal or -shm made, nothing changed


def test_a_run_of_another_kind_is_not_found(client):
    assert client.get('/api/v1-import/nope').status_code == 404
