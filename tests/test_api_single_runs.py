"""The single run routes: start (or join), follow, cancel, and the refusals."""

import pytest
from fastapi.testclient import TestClient

from api.app import create_app
from backend.wiring import build_backend
from test_backend_assessments import INPUTS, synthetic_grid


@pytest.fixture
def backend(tmp_path):
    return build_backend(tmp_path / 'v2')


@pytest.fixture
def launched():
    return []


@pytest.fixture
def client(backend, launched):
    app = create_app(backend)
    app.state.launch_job = launched.append   # held, so the test sees it before it runs
    return TestClient(app)


@pytest.fixture
def scan(backend):
    scan = backend.scans.add('joint.csv', synthetic_grid())
    backend.scans.set_inputs(scan.id, INPUTS)
    return backend.scans.get(scan.id)


def order(client, scan_id):
    sheet = client.get(f'/api/scans/{scan_id}/input-sheet').json()
    return {'readings_fingerprint': client.get(f'/api/scans/{scan_id}').json()['fingerprint'],
            'inputs_fingerprint': sheet['inputs_fingerprint']}


def test_start_join_follow_and_cancel(client, backend, scan, launched):
    assert client.get(f'/api/scans/{scan.id}/single-runs/latest').json() is None
    response = client.post(f'/api/scans/{scan.id}/single-runs', json=order(client, scan.id))
    assert response.status_code == 202
    run = response.json()
    assert run['state'] == 'starting' and run['readings_version'] == 1 and launched == [run['job_id']]

    again = client.post(f'/api/scans/{scan.id}/single-runs', json=order(client, scan.id)).json()
    assert again['job_id'] == run['job_id'] and launched == [run['job_id']]   # joined; not launched twice
    assert client.get(f'/api/single-runs/{run["job_id"]}').json()['state'] == 'starting'
    assert client.get(f'/api/scans/{scan.id}/single-runs/latest').json()['job_id'] == run['job_id']

    cancelled = client.post(f'/api/single-runs/{run["job_id"]}/cancel').json()
    assert cancelled['state'] == 'cancelled' and cancelled['assessment_id'] is None


def test_refusals(client, backend, scan):
    shown = order(client, scan.id)
    client.patch(f'/api/scans/{scan.id}/inputs', json={'values': {'years_service': 31}})
    response = client.post(f'/api/scans/{scan.id}/single-runs', json=shown)
    assert response.status_code == 409 and response.json()['error'] == 'ChangedSinceShown'

    bare = backend.scans.add('bare.csv', synthetic_grid())
    response = client.post(f'/api/scans/{bare.id}/single-runs', json=shown)
    assert response.status_code == 409 and 'no inputs yet' in response.json()['detail']

    assert client.post(f'/api/scans/{scan.id}/single-runs', json={'readings_fingerprint': 'x'}).status_code == 422
    assert client.post('/api/scans/nope/single-runs', json=shown).status_code == 404
    assert client.get('/api/single-runs/nope').status_code == 404
    assert client.post('/api/single-runs/nope/cancel').status_code == 404
