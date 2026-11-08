# tests/test_backend_batches.py
"""Batches and their scans (M6 slice 1): a scan is in at most one batch, moving never copies, deleting asks."""

import pytest
from fastapi.testclient import TestClient

from api.app import create_app
from backend.domain.batch import BatchDraft
from backend.services.batches import NotInBatch, ScanBusy
from backend.store.batches import BatchNotFound
from backend.store.migrations import migrate
from backend.store.scans import ScanNotFound
from backend.wiring import build_backend
from test_backend_assessments import INPUTS, synthetic_grid
from test_ingest import csv_bytes


@pytest.fixture
def backend(tmp_path):
    return build_backend(tmp_path)


@pytest.fixture
def scans(backend):
    return [backend.scans.add(f'joint {i}', synthetic_grid(rows=60, seed=i)).id for i in range(4)]


def names(scan_list):
    return [s.name for s in scan_list]


def test_a_batch_is_made_renamed_and_listed(backend):
    service = backend.batch_service
    batch = service.create(BatchDraft(name='  Brava master  '))
    assert (batch.name, batch.n_scans, batch.description) == ('Brava master', 0, None)
    renamed = service.rename(batch.id, BatchDraft(name='Brava', description='Main tubes, 2026'))
    assert (renamed.name, renamed.description) == ('Brava', 'Main tubes, 2026')
    assert [b.id for b in service.list()] == [batch.id]
    with pytest.raises(ValueError):
        BatchDraft(name='   ')
    with pytest.raises(BatchNotFound):
        service.rename('nope', BatchDraft(name='x'))


def test_moving_scans_keeps_one_batch_each_and_never_copies(backend, scans):
    service = backend.batch_service
    a = service.create(BatchDraft(name='A'))
    b = service.create(BatchDraft(name='B'))
    assert names(service.move(a.id, [scans[2], scans[0], scans[1]])) == ['joint 2', 'joint 0', 'joint 1']
    backend.scans.set_inputs(scans[0], INPUTS)
    assessment = backend.assessments.assess(scans[0])

    # into B: out of A, last in B in the order given; the scan itself is untouched
    assert names(service.move(b.id, [scans[3], scans[0]])) == ['joint 3', 'joint 0']
    assert names(service.scans_of(a.id)) == ['joint 2', 'joint 1']
    moved = backend.scans.get(scans[0])
    assert moved.batch_id == b.id and backend.scans.inputs(scans[0]) == INPUTS
    assert [x.id for x in backend.assessments.for_scan(scans[0])] == [assessment.id]
    assert len(backend.scans.list()) == 4
    assert {s.id: s.batch_id for s in backend.scans.list()} == {scans[0]: b.id, scans[1]: a.id, scans[2]: a.id, scans[3]: b.id}

    # moving one already there changes nothing; an unknown scan moves nothing
    assert names(service.move(b.id, [scans[0]])) == ['joint 3', 'joint 0']
    with pytest.raises(ScanNotFound):
        service.move(a.id, [scans[3], 'nope'])
    assert backend.scans.get(scans[3]).batch_id == b.id
    assert [x.n_scans for x in service.list()] == [2, 2]


def test_taking_scans_out_keeps_them(backend, scans):
    service = backend.batch_service
    a = service.create(BatchDraft(name='A'))
    service.move(a.id, scans)
    assert names(service.remove(a.id, [scans[1], scans[3]])) == ['joint 0', 'joint 2']
    assert backend.scans.get(scans[1]).batch_id is None and len(backend.scans.list()) == 4
    with pytest.raises(NotInBatch):
        service.remove(a.id, [scans[1]])


def test_reordering_names_every_scan_once(backend, scans):
    service = backend.batch_service
    a = service.create(BatchDraft(name='A'))
    service.move(a.id, scans)
    assert names(service.reorder(a.id, [scans[3], scans[1], scans[0], scans[2]])) == ['joint 3', 'joint 1', 'joint 0', 'joint 2']
    for bad in ([scans[0], scans[1], scans[2]], [scans[0], scans[0], scans[1], scans[2]], [*scans[:3], 'nope']):
        with pytest.raises(NotInBatch):
            service.reorder(a.id, bad)
    assert names(service.scans_of(a.id)) == ['joint 3', 'joint 1', 'joint 0', 'joint 2']


def test_a_file_imported_into_a_batch_joins_it_last(backend, scans):
    service = backend.batch_service
    a = service.create(BatchDraft(name='A'))
    service.move(a.id, [scans[0]])
    scan = service.import_file(a.id, csv_bytes(12, 9), 'joint-7.csv')
    assert scan.batch_id == a.id and names(service.scans_of(a.id)) == ['joint 0', 'joint-7.csv']
    with pytest.raises(BatchNotFound):
        service.import_file('nope', csv_bytes(12, 9), 'joint-8.csv')
    assert len(backend.scans.list()) == 5   # nothing read for an unknown batch


def test_deleting_a_batch_keeps_its_scans_unless_asked(backend, scans):
    service = backend.batch_service
    a = service.create(BatchDraft(name='A'))
    b = service.create(BatchDraft(name='B'))
    service.move(a.id, scans[:2])
    service.move(b.id, scans[2:])
    backend.scans.set_inputs(scans[2], INPUTS)
    backend.assessments.assess(scans[2])
    backend.assessments.assess(scans[2])

    told = service.deletion(b.id)
    assert (told.name, told.scans, told.assessments, told.readings_versions, told.scans_deleted) == ('B', 2, 2, 2, False)

    kept = service.delete(a.id)
    assert (kept.scans, kept.scans_deleted) == (2, False)
    assert backend.scans.get(scans[0]).batch_id is None and len(backend.scans.list()) == 4
    with pytest.raises(BatchNotFound):
        service.get(a.id)

    gone = service.delete(b.id, with_scans=True)
    assert (gone.scans, gone.assessments, gone.scans_deleted) == (2, 2, True)
    assert [s.id for s in backend.scans.list()] == scans[:2]
    assert not (backend.data_root / 'scans' / scans[2]).exists()
    assert backend.assessments.for_scan(scans[2]) == []


def test_a_batch_whose_scan_is_being_assessed_keeps_its_scans(backend, scans, monkeypatch):
    service = backend.batch_service
    a = service.create(BatchDraft(name='A'))
    service.move(a.id, scans[:2])
    monkeypatch.setattr(service, '_being_assessed', lambda scan_id: scan_id == scans[1])
    with pytest.raises(ScanBusy, match='joint 1 is being assessed'):
        service.delete(a.id, with_scans=True)
    assert service.get(a.id).n_scans == 2
    assert service.delete(a.id).scans_deleted is False   # keeping them is still fine


def test_the_store_allows_one_batch_per_scan_and_the_migration_settles_old_ones(tmp_path):
    backend = build_backend(tmp_path)
    scan = backend.scans.add('joint', synthetic_grid(rows=60)).id
    first = backend.batches.add('first')
    second = backend.batches.add('second')
    backend.batches.add_scan(first.id, scan)
    backend.batches.add_scan(second.id, scan)   # the import's add: in a batch already, so nothing
    assert backend.batches.scan_ids(second.id) == []

    # a database from before migration 10 with a scan in two batches keeps it in the first
    with backend.db.transaction() as conn:
        conn.execute('DROP INDEX idx_batch_scans_scan')
        conn.execute('CREATE INDEX idx_batch_scans_scan ON batch_scans (scan_id)')
        conn.execute('INSERT INTO batch_scans (batch_id, scan_id, position) VALUES (?, ?, 0)', (second.id, scan))
        conn.execute('DELETE FROM schema_version WHERE version = 10')
    migrate(backend.db)
    assert backend.batches.scan_ids(first.id) == [scan] and backend.batches.scan_ids(second.id) == []
    assert backend.scans.get(scan).batch_id == first.id


def test_routes(backend, scans):
    client = TestClient(create_app(backend))
    made = client.post('/api/batches', json={'name': 'Brava'})
    assert made.status_code == 201
    batch_id = made.json()['id']
    assert client.post('/api/batches', json={'name': ' '}).status_code == 422
    assert client.put(f'/api/batches/{batch_id}', json={'name': 'Brava 2'}).json()['name'] == 'Brava 2'

    moved = client.post(f'/api/batches/{batch_id}/scans', json={'scan_ids': [scans[1], scans[0]]})
    assert [s['name'] for s in moved.json()] == ['joint 1', 'joint 0']
    assert client.get('/api/scans').json()[0]['batch_id'] == batch_id
    order = client.put(f'/api/batches/{batch_id}/scans/order', json={'scan_ids': [scans[0], scans[1]]})
    assert [s['name'] for s in order.json()] == ['joint 0', 'joint 1']
    bad = client.put(f'/api/batches/{batch_id}/scans/order', json={'scan_ids': [scans[0]]})
    assert bad.status_code == 422 and bad.json()['error'] == 'NotInBatch'

    imported = client.post(f'/api/batches/{batch_id}/import', files={'file': ('joint-7.csv', csv_bytes(12, 9), 'text/csv')})
    assert imported.status_code == 201 and imported.json()['batch_id'] == batch_id
    removed = client.post(f'/api/batches/{batch_id}/scans/remove', json={'scan_ids': [scans[1]]})
    assert [s['name'] for s in removed.json()] == ['joint 0', 'joint-7.csv']

    assert client.get(f'/api/batches/{batch_id}/deletion').json()['scans'] == 2
    deleted = client.delete(f'/api/batches/{batch_id}', params={'with_scans': True})
    assert deleted.json()['scans_deleted'] is True
    assert client.get(f'/api/batches/{batch_id}').status_code == 404
    assert len(client.get('/api/scans').json()) == 3
