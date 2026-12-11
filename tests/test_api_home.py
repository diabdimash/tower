# tests/test_api_home.py
"""Home: each module by batch, counted as a batch's summary counts it, with the scans and flaws in no batch last."""

import numpy as np
import pytest
from fastapi.testclient import TestClient

from api.app import create_app
from backend.domain.scan import ScanGrid
from backend.services.home import flaw_summary
from backend.wiring import build_backend
from test_backend_assessments import INPUTS, synthetic_grid


@pytest.fixture
def backend(tmp_path):
    return build_backend(tmp_path / 'v2')


@pytest.fixture
def client(backend):
    return TestClient(create_app(backend))


def small(backend, name):
    grid = ScanGrid.build(['0 mm', '6 mm'], ['0', '1'], np.array([[24.0, 25.1], [24.2, 25.0]]))
    return backend.scans.add(name, grid, source_filename=name)


def test_corrosion_by_batch_as_the_batch_counts_it(client, backend):
    old = backend.batches.add('Old', created_at='2026-01-01T00:00:00')   # from v1: no time zone
    new = backend.batches.add('New', created_at='2026-06-01T00:00:00+00:00')
    backend.batches.add('Empty')
    a, b, loose = small(backend, 'a.csv'), small(backend, 'b.csv'), small(backend, 'loose.csv')
    backend.batches.move_scans(old.id, [a.id])
    backend.batches.move_scans(new.id, [b.id])

    corrosion = client.get('/api/home').json()['corrosion']
    assert [g['name'] for g in corrosion['groups']] == ['New', 'Old', 'Scans on their own']   # newest first, then loose
    assert corrosion['groups'][2]['id'] is None
    assert corrosion['empty_batches'] == 1
    assert corrosion['summary']['scans'] == 3 and corrosion['summary']['no_inputs'] == 3
    batch_view = client.get(f'/api/batches/{old.id}/overview').json()['summary']
    assert corrosion['groups'][1]['summary'] == batch_view


def test_an_answer_counts_by_its_level(backend):
    scan = backend.scans.add('joint.csv', synthetic_grid())
    backend.scans.set_inputs(scan.id, INPUTS)
    backend.assessments.assess(scan.id)
    summary = backend.home.home().corrosion.summary
    lowest = backend.assessments.latest_states()[scan.id].lowest_remaining_life_years
    assert summary.lowest.remaining_life_years == lowest
    assert summary.red + summary.amber + summary.ok == 1


def test_fatigue_by_flaw_batch(client, backend):
    batch = backend.flaw_batches.add('Riser A joints')
    backend.flaw_batches.add('Empty')
    inside = client.post('/api/flaws', json={'name': 'RA-01'}).json()['flaw']
    client.post('/api/flaws', json={'name': 'J-001'})
    backend.flaw_batches.add_flaw(batch.id, inside['id'])

    fatigue = client.get('/api/home').json()['fatigue']
    assert [g['name'] for g in fatigue['groups']] == ['Riser A joints', 'Flaws on their own']
    assert fatigue['empty_batches'] == 1
    assert fatigue['summary']['flaws'] == 2 and fatigue['summary']['not_ready'] == 2
    assert fatigue['summary']['needs_assessing'] == 0 and fatigue['summary']['lowest'] is None


def test_flaw_summary_levels_by_the_backends_limits():
    from types import SimpleNamespace as N
    rows = [N(id='1', name='a', state='up_to_date', answer=N(remaining_life_years=7.0, failure_mode='FAD')),
            N(id='2', name='b', state='stale', answer=N(remaining_life_years=23.0, failure_mode='FAD')),
            N(id='3', name='c', state='never', answer=None)]
    s = flaw_summary(rows)
    assert (s.red, s.amber, s.ok, s.stale, s.never, s.needs_assessing) == (1, 1, 0, 1, 1, 2)
    assert s.lowest.flaw_id == '1' and s.lowest.level == 'red'


def test_the_sidebar_has_counts_and_names_only(client, backend):
    from test_backend_assessments import synthetic_grid
    backend.scans.add('loose', synthetic_grid(rows=60, cols=45))
    held = backend.scans.add('held', synthetic_grid(rows=60, cols=45))
    batch = backend.batches.add('Riser A')
    backend.batch_service.move(batch.id, [held.id])
    body = client.get('/api/sidebar').json()
    assert body['loose_scans'] == len([s for s in backend.scans.list() if s.batch_id is None])
    assert {'id': batch.id, 'name': 'Riser A', 'n': 1} in body['batches']
    assert body['loose_flaws'] == len([r for r in backend.flaw_service.rows() if r.batch is None])
