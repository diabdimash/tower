# tests/test_api_flaws_overview.py
"""Every flaw grouped by flaw batch (M9 slice 7): each in its batch's order, the flaws in none last, newest first."""

import pytest
from fastapi.testclient import TestClient

from api.app import create_app
from backend.wiring import build_backend


@pytest.fixture
def backend(tmp_path):
    return build_backend(tmp_path / 'v2')


@pytest.fixture
def client(backend):
    return TestClient(create_app(backend))


def flaw(client, name):
    return client.post('/api/flaws', json={'name': name}).json()['flaw']['id']


def test_grouped_by_flaw_batch_in_its_order_then_the_rest(client, backend):
    batch = backend.flaw_batches.add('Riser A joints')
    backend.flaw_batches.add('Empty')
    a, b = flaw(client, 'RA-01'), flaw(client, 'RA-02')
    loose1, loose2 = flaw(client, 'J-001'), flaw(client, 'J-002')
    backend.flaw_batches.add_flaw(batch.id, b)
    backend.flaw_batches.add_flaw(batch.id, a)

    body = client.get('/api/flaws/overview').json()
    groups = body['groups']
    assert [g['batch']['name'] if g['batch'] else None for g in groups] == ['Riser A joints', None]
    assert [r['name'] for r in groups[0]['rows']] == ['RA-02', 'RA-01']          # the batch's own order
    assert [r['name'] for r in groups[1]['rows']] == ['J-002', 'J-001']          # newest first
    assert body['empty_batches'] == 1
    assert groups[0]['summary']['flaws'] == 2 and groups[0]['summary']['not_ready'] == 2

    # rows as the flaw list gives them; no inputs yet, so no crack or level
    listed = {r['id']: r for r in client.get('/api/flaws').json()}
    assert groups[0]['rows'][0] == listed[b]
    assert listed[b]['initial_a_mm'] is None and listed[b]['level'] is None


def test_a_row_carries_its_crack_embedment_only_when_embedded(client):
    surface, embedded = flaw(client, 'S'), flaw(client, 'E')
    client.patch(f'/api/flaws/{surface}/inputs', json={'values': {'initial_a_mm': 1.5, 'embedment_p_mm': 3.0}})
    client.patch(f'/api/flaws/{embedded}/inputs', json={'values': {'crack_location': 'EMB', 'embedment_p_mm': 3.0}})
    rows = {r['name']: r for r in client.get('/api/flaws').json()}
    assert (rows['S']['initial_a_mm'], rows['S']['embedment_p_mm']) == (1.5, None)
    assert rows['E']['embedment_p_mm'] == 3.0 and rows['E']['initial_2c_mm'] == 2.0
