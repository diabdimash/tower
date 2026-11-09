# tests/test_backend_share.py
"""
Share (M7 slice 2): a batch, a selection of scans or one scan written as a
.corr package by a job, offered under a name that says what it holds.
Scans that are all in one batch travel with it, in its order.
"""

from datetime import datetime, timedelta
from urllib.parse import quote

import pytest
from fastapi.testclient import TestClient

from api.app import create_app
from backend.domain.batch import BatchDraft
from backend.domain.package import ShareOrder, package_filename
from backend.services.packages import read_package
from backend.wiring import build_backend
from test_backend_assessments import synthetic_grid



def named(pattern: str) -> set:
    """A package's name as made today, or yesterday when the test ran across midnight."""
    now = datetime.now()
    return {pattern.format(day.strftime('%Y-%m-%d')) for day in (now, now - timedelta(days=1))}


@pytest.fixture
def backend(tmp_path):
    return build_backend(tmp_path / 'v2')


def scans_in_a_batch(backend):
    a = backend.scans.add('AMS-026-BR.CSV', synthetic_grid(rows=60, cols=45))
    b = backend.scans.add('AMS-027-BR.CSV', synthetic_grid(rows=60, cols=45, seed=4))
    c = backend.scans.add('loose', synthetic_grid(rows=60, cols=45, seed=5))
    batch = backend.batch_service.create(BatchDraft(name='Riser A'))
    backend.batch_service.move(batch.id, [b.id, a.id])
    return batch, a, b, c


def shared(backend, order):
    started = backend.share.start(order)
    assert started.state == 'working'
    backend.jobs.run(started.job_id)
    status = backend.exports.status(started.job_id)
    assert status.state == 'ready', status.error
    path, name = backend.exports.file(started.job_id)
    assert path.suffix == '.corr'
    return read_package(path), name


def test_a_batch_is_shared_with_its_order(backend):
    batch, a, b, _ = scans_in_a_batch(backend)
    package, name = shared(backend, ShareOrder(batch_id=batch.id, history='full'))
    assert name in named('Riser A {}.corr')
    assert package.manifest.batch.name == 'Riser A' and package.manifest.scan_ids == [b.id, a.id]
    assert package.manifest.history == 'full'


def test_scans_all_in_one_batch_travel_with_it_in_its_order(backend):
    batch, a, b, _ = scans_in_a_batch(backend)
    package, name = shared(backend, ShareOrder(scan_ids=[a.id, b.id]))
    assert name in named('Riser A (2 scans) {}.corr')
    assert package.manifest.batch.id == batch.id and package.manifest.batch.scan_ids == [b.id, a.id]
    assert package.manifest.scan_ids == [b.id, a.id] and package.manifest.history == 'current'


def test_other_scans_travel_as_chosen_without_a_batch(backend):
    _, a, _, loose = scans_in_a_batch(backend)
    package, name = shared(backend, ShareOrder(scan_ids=[loose.id, a.id]))
    assert name in named('2 scans {}.corr')
    assert package.manifest.batch is None and package.manifest.scan_ids == [loose.id, a.id]
    package, name = shared(backend, ShareOrder(scan_ids=[a.id]))
    assert name in named('AMS-026-BR {}.corr')   # the measurement file's extension left off


def test_package_names():
    when = datetime(2026, 11, 8)
    assert package_filename('Brava: main tubes', None, 340, when) == 'Brava_ main tubes 2026-11-08.corr'
    assert package_filename('Riser A', None, 1, when) == 'Riser A 2026-11-08.corr'
    assert package_filename('Riser A', 'joint.xlsx', 1, when) == 'joint 2026-11-08.corr'
    assert package_filename('Riser A', None, 3, when, selection=True) == 'Riser A (3 scans) 2026-11-08.corr'
    assert package_filename(None, None, 3, when) == '3 scans 2026-11-08.corr'
    assert package_filename(None, 'BVS-001--MW.CSV', 1, when) == 'BVS-001--MW 2026-11-08.corr'
    assert package_filename(None, '///', 1, when) == '___ 2026-11-08.corr'


def test_an_order_names_a_batch_or_scans(backend):
    with pytest.raises(ValueError):
        ShareOrder()
    with pytest.raises(ValueError):
        ShareOrder(batch_id='b', scan_ids=['s'])
    with pytest.raises(ValueError):
        ShareOrder(scan_ids=[])


def test_share_over_http(backend):
    app = create_app(backend)
    client = TestClient(app)
    launched = []
    app.state.launch_job = launched.append
    batch, a, b, _ = scans_in_a_batch(backend)
    started = client.post('/api/packages', json={'batch_id': batch.id, 'history': 'current'})
    assert started.status_code == 202 and launched == [started.json()['job_id']]
    job_id = started.json()['job_id']
    assert client.get(f'/api/exports/{job_id}').json()['state'] == 'working'
    backend.jobs.run(job_id)
    status = client.get(f'/api/exports/{job_id}').json()
    assert status.pop('filename') in named('Riser A {}.corr')
    assert status == {'job_id': job_id, 'state': 'ready', 'error': None, 'progress': None, 'stage': None}
    filename = client.get(f'/api/exports/{job_id}').json()['filename']
    file = client.get(f'/api/exports/{job_id}/file')
    assert file.status_code == 200 and file.headers['content-type'] == 'application/zip'
    assert quote(filename) in file.headers['content-disposition'] and file.content[:2] == b'PK'
    assert client.post('/api/packages', json={'scan_ids': ['nope']}).status_code == 404
    assert client.post('/api/packages', json={}).status_code == 422
    assert client.post('/api/packages', json={'scan_ids': [a.id], 'history': 'some'}).status_code == 422
