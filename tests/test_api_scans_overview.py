# tests/test_api_scans_overview.py
"""Every scan grouped by batch (M9 slice 3): each group as its batch's table shows it, the scans in none last."""

import numpy as np
import pytest
from fastapi.testclient import TestClient

from api.app import create_app
from backend.domain.scan import ScanGrid
from backend.wiring import build_backend


@pytest.fixture
def backend(tmp_path):
    return build_backend(tmp_path / 'v2')


@pytest.fixture
def client(backend):
    return TestClient(create_app(backend))


def small(backend, name):
    grid = ScanGrid.build(['0 mm', '6 mm'], ['0', '1'], np.array([[24.0, 25.1], [24.2, 25.0]]))
    return backend.scans.add(name, grid, source_filename=name)


def test_grouped_by_batch_newest_first_then_the_rest(client, backend):
    old = backend.batches.add('Old', created_at='2026-01-01T00:00:00')   # from v1: no time zone
    new = backend.batches.add('New', created_at='2026-06-01T00:00:00+00:00')
    backend.batches.add('Empty')
    a, b, c = small(backend, 'a.csv'), small(backend, 'b.csv'), small(backend, 'c.csv')
    loose1, loose2 = small(backend, 'loose-1.csv'), small(backend, 'loose-2.csv')
    backend.batches.move_scans(old.id, [b.id, a.id])   # the batch's own order
    backend.batches.move_scans(new.id, [c.id])

    body = client.get('/api/scans/overview').json()
    groups = body['groups']
    assert [g['batch']['name'] if g['batch'] else None for g in groups] == ['New', 'Old', None]
    assert [r['scan']['name'] for r in groups[1]['rows']] == ['b.csv', 'a.csv']
    assert [r['scan']['name'] for r in groups[2]['rows']] == ['loose-2.csv', 'loose-1.csv']   # newest first
    assert body['empty_batches'] == 1

    batch_view = client.get(f'/api/batches/{old.id}/overview').json()
    assert groups[1]['rows'] == batch_view['rows'] and groups[1]['summary'] == batch_view['summary']
