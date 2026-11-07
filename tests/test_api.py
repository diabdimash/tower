# tests/test_api.py
"""The HTTP API over the backend: routes, the error shape, and that every not-found and conflict is mapped."""

import inspect
from pathlib import Path

import numpy as np
import pytest
from fastapi.testclient import TestClient

import backend.store as store_package
from api import errors
from api.app import create_app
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
    grid = ScanGrid.build(['0 mm', '6 mm'], ['0', '1', '2'], np.array([[24.0, 25.1, 23.9], [24.2, 25.0, 24.4]]))
    return backend.scans.add('joint-1.csv', grid, source_filename='joint-1.csv')


def test_health_names_the_engine_and_schema(client, backend):
    body = client.get('/api/health').json()
    assert body['status'] == 'ok' and body['engine_version'] == backend.engine_version
    assert body['schema_version'] == backend.schema_version > 0


def test_scans_are_listed_and_fetched(client, scan):
    assert [s['id'] for s in client.get('/api/scans').json()] == [scan.id]
    body = client.get(f'/api/scans/{scan.id}').json()
    assert (body['name'], body['n_rows'], body['n_cols'], body['fingerprint']) == (
        'joint-1.csv', 2, 3, scan.fingerprint)


def test_inputs_round_trip_and_bad_ones_are_rejected(client, scan):
    assert client.get(f'/api/scans/{scan.id}/inputs').json() is None
    put = client.put(f'/api/scans/{scan.id}/inputs', json={'nominal_wall_in': 1.25, 'years_service': 12})
    assert put.status_code == 200 and put.json()['nominal_wall_in'] == 1.25
    assert client.get(f'/api/scans/{scan.id}/inputs').json()['years_service'] == 12

    misspelled = client.put(f'/api/scans/{scan.id}/inputs', json={'nominal_wal_in': 1.25})
    assert misspelled.status_code == 422 and misspelled.json()['error'] == 'ValidationError'
    assert any('nominal_wal_in' in p['loc'] for p in misspelled.json()['problems'])
    assert client.put(f'/api/scans/{scan.id}/inputs', json={'nominal_wall_in': -1}).status_code == 422


def test_an_unknown_scan_is_404_in_the_one_error_shape(client):
    for response in (client.get('/api/scans/nope'), client.get('/api/scans/nope/inputs'),
                     client.put('/api/scans/nope/inputs', json={})):
        assert response.status_code == 404
        assert response.json() == {'error': 'ScanNotFound', 'detail': 'nope'}


def test_every_not_found_in_the_backend_is_mapped():
    import importlib
    import pkgutil
    found = set()
    for info in pkgutil.iter_modules(store_package.__path__):
        module = importlib.import_module(f'backend.store.{info.name}')
        found |= {cls for _, cls in inspect.getmembers(module, inspect.isclass)
                  if cls.__module__ == module.__name__ and cls.__name__.endswith('NotFound')}
    assert found == set(errors.NOT_FOUND)


def test_the_schema_is_served(client):
    paths = client.get('/api/openapi.json').json()['paths']
    assert {'/api/health', '/api/scans', '/api/scans/{scan_id}', '/api/scans/{scan_id}/inputs'} <= set(paths)


def test_a_measurement_file_becomes_a_scan(client, backend):
    from test_ingest import csv_bytes
    response = client.post('/api/scans/import', files={'file': ('joint-7.csv', csv_bytes(12, 9), 'text/csv')})
    assert response.status_code == 201
    scan = response.json()
    assert (scan['name'], scan['source_filename'], scan['n_rows'], scan['n_cols']) == ('joint-7.csv', 'joint-7.csv', 12, 9)
    assert backend.scans.get(scan['id']).fingerprint == scan['fingerprint']
    assert client.get(f"/api/scans/{scan['id']}/inputs").json() is None


def test_an_unreadable_file_is_422_and_adds_nothing(client, backend):
    response = client.post('/api/scans/import', files={'file': ('notes.txt', b'hello', 'text/plain')})
    assert response.status_code == 422
    assert response.json()['error'] == 'UnreadableFile' and 'notes.txt' in response.json()['detail']
    assert backend.scans.list() == []


def test_readings_come_as_one_binary_response_and_revalidate(client, scan, backend):
    from api import readings
    response = client.get(f'/api/scans/{scan.id}/readings')
    assert response.status_code == 200 and response.headers['content-type'] == readings.MEDIA_TYPE
    grid = readings.decode(response.content)
    stored = backend.scans.grid(scan.id)
    assert grid.row_labels == stored.row_labels and grid.column_labels == stored.column_labels
    assert grid.readings.tolist() == stored.readings.tolist() and grid.fingerprint == scan.fingerprint
    assert (8 + int.from_bytes(response.content[4:8], 'little')) % 8 == 0   # readings 8-byte aligned

    again = client.get(f'/api/scans/{scan.id}/readings', headers={'If-None-Match': response.headers['etag']})
    assert again.status_code == 304 and again.content == b''
    assert client.get('/api/scans/nope/readings').status_code == 404


def test_missing_readings_travel_as_nan(backend, client):
    from api import readings
    grid = ScanGrid.build(['a', 'b'], ['x'], np.array([[np.nan], [-0.0]]))
    scan = backend.scans.add('gaps', grid)
    decoded = readings.decode(client.get(f'/api/scans/{scan.id}/readings').content)
    assert np.isnan(decoded.readings[0, 0]) and decoded.fingerprint == scan.fingerprint


FIXTURE = Path(__file__).resolve().parents[1] / 'frontend' / 'src' / 'api' / 'readings.fixture.bin'


def fixture_grid():
    return ScanGrid.build(['0 mm', '6 mm', '12 mm'], ['0°', '120°'],
                          np.array([[24.1, np.nan], [-0.0, 25.5], [23.0, 1e-3]]))


def test_the_frontends_readings_fixture_is_what_the_encoder_writes():
    """frontend/src/api/readings.test.ts decodes this file; rewrite it with: python -c "import tests.test_api as t; t.write_fixture()" """
    from api import readings
    assert FIXTURE.read_bytes() == readings.encode(fixture_grid()), 'readings.fixture.bin is stale: run write_fixture()'


def write_fixture():
    from api import readings
    FIXTURE.write_bytes(readings.encode(fixture_grid()))
