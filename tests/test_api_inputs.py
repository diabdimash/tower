# tests/test_api_inputs.py
"""The inputs screen's routes: the input sheet, changes, presets and the auto corrosion rate."""

from datetime import datetime, timezone

import numpy as np
import pytest
from fastapi.testclient import TestClient

from api.app import create_app
from backend.domain.preset import Preset
from backend.domain.scan import ScanGrid
from backend.wiring import build_backend


@pytest.fixture
def backend(tmp_path):
    return build_backend(tmp_path / 'v2')


@pytest.fixture
def client(backend):
    return TestClient(create_app(backend))


@pytest.fixture
def scan(backend):
    readings = np.full((8, 4), 24.0)
    readings[2, 1] = 21.4
    return backend.scans.add('joint.csv', ScanGrid.build([str(i) for i in range(8)], ['0', '90', '180', '270'], readings))


def test_the_sheet_changes_and_rejections(client, scan):
    sheet = client.get(f'/api/scans/{scan.id}/input-sheet').json()
    assert sheet['is_set'] is False and sheet['inputs']['nominal_wall_in'] == 1.0
    assert sheet['derived']['c_mm'] == pytest.approx(round(np.pi * 19.25 * 25.4 / 4, 3))

    response = client.patch(f'/api/scans/{scan.id}/inputs', json={'values': {'years_service': 12}})
    assert response.status_code == 200 and response.json()['is_set'] and response.json()['inputs']['years_service'] == 12

    response = client.patch(f'/api/scans/{scan.id}/inputs', json={'values': {'weld_efficiency_ec': 1.5, 'rsfa': 'high'}})
    assert response.status_code == 422
    body = response.json()
    assert body['error'] == 'ValidationError'
    assert {tuple(p['loc']) for p in body['problems']} == {('rsfa',)}   # the model's own check comes first
    response = client.patch(f'/api/scans/{scan.id}/inputs', json={'values': {'weld_efficiency_ec': 1.5}})
    assert response.status_code == 422
    assert [(p['loc'], p['msg']) for p in response.json()['problems']] == [(['weld_efficiency_ec'], 'must be at most 1')]

    assert client.patch(f'/api/scans/{scan.id}/inputs', json={'values': {}}).status_code == 422
    assert client.patch('/api/scans/nope/inputs', json={'values': {'years_service': 1}}).status_code == 404


def test_presets_are_listed_and_fill_the_inputs(client, backend, scan):
    backend.presets.add(Preset(id='p1', name='FT-H - Booster Line', category='Manufacturer', manufacturer='FT-H',
                               pipe_type='Booster Line', inputs={'pipe_type': 'Booster Line', 'nominal_wall_in': 0.5},
                               created_at=datetime.now(timezone.utc)))
    assert [p['name'] for p in client.get('/api/presets').json()] == ['FT-H - Booster Line']
    sheet = client.post(f'/api/scans/{scan.id}/inputs/preset', json={'preset_id': 'p1'}).json()
    assert sheet['preset'] == {'id': 'p1', 'name': 'FT-H - Booster Line', 'short_name': 'FT-H'} and sheet['inputs']['nominal_wall_in'] == 0.5
    assert sheet['derived']['corrosion_rate_floor_mm_per_yr'] == 0.285
    assert client.post(f'/api/scans/{scan.id}/inputs/preset', json={'preset_id': 'nope'}).status_code == 404


def test_the_auto_corrosion_rate_or_why_not(client, scan):
    rate = client.get(f'/api/scans/{scan.id}/auto-corrosion-rate').json()
    assert rate['thinnest_reading_mm'] == 21.4 and rate['rate_mm_per_yr'] == pytest.approx(0.444)
    client.patch(f'/api/scans/{scan.id}/inputs', json={'values': {'years_service': 0}})
    response = client.get(f'/api/scans/{scan.id}/auto-corrosion-rate')
    assert response.status_code == 409 and response.json()['error'] == 'NoCorrosionRate'
