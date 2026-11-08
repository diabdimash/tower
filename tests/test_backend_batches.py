# tests/test_backend_batches.py
"""Batches and their scans (M6 slice 1): a scan is in at most one batch, moving never copies, deleting asks."""

import pytest
from fastapi.testclient import TestClient

from api.app import create_app
from backend.domain.batch import BatchDraft
from backend.services.batches import NotInBatch, ScanBusy
from backend.store.batches import BatchNotFound
from backend.store.migrations import MIGRATIONS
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
        for statement in next(m for m in MIGRATIONS if m.name == 'one_batch_per_scan').statements:
            conn.execute(statement)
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


# ---------------------------------------------------------------- the batch screen (slice 2)
from datetime import datetime, timedelta, timezone   # noqa: E402

from backend.domain.preset import Preset   # noqa: E402
from backend.domain.readings_edit import CellEdit, ReadingsEdit   # noqa: E402
from backend.domain.single_run import SingleRun   # noqa: E402


def _failed_run(backend, scan_id, error='the engine refused: no windows'):
    scan = backend.scans.get(scan_id)
    return SingleRun(job_id='j', scan_id=scan_id, state='failed', stopping=False, fraction=None, stage=None,
                     readings_version=scan.version, inputs_fingerprint=backend.scans.inputs(scan_id).fingerprint,
                     created_at=datetime.now(timezone.utc) + timedelta(seconds=5), finished_at=None, seconds=0,
                     assessment_id=None, error=error)


def test_the_overview_says_each_scans_state_and_answer(backend, scans, monkeypatch):
    service = backend.batch_service
    a = service.create(BatchDraft(name='A'))
    six = scans + [backend.scans.add(f'joint {i}', synthetic_grid(rows=60, seed=i)).id for i in (4, 5)]
    service.move(a.id, six)
    up_to_date, stale_inputs, stale_readings, older, failed, not_assessed = six[:6]
    for scan_id in six[:5]:
        backend.scans.set_inputs(scan_id, INPUTS)
        backend.assessments.assess(scan_id)
    backend.scans.set_inputs(not_assessed, INPUTS)
    no_inputs = backend.scans.add('joint 6', synthetic_grid(rows=60, seed=6)).id
    service.move(a.id, [no_inputs])

    backend.scans.set_inputs(stale_inputs, INPUTS.model_copy(update={'years_service': 12, 'rsfa': 0.85}))
    scan = backend.scans.get(stale_readings)
    backend.readings_edit.save(stale_readings, ReadingsEdit(base=scan.fingerprint, cells=[CellEdit(row=3, col=4, value=11.0)]))
    with backend.db.transaction() as conn:
        conn.execute("UPDATE assessments SET engine_version = '1.0.0' WHERE scan_id = ?", (older,))
    run = _failed_run(backend, failed)   # on the inputs it has now
    monkeypatch.setattr(backend.single_runs, 'failed_latest', lambda: {failed: run})

    view = service.overview(a.id)
    rows = {r.scan.id: r for r in view.rows}
    assert [r.position for r in view.rows] == list(range(1, 8)) and [r.scan.id for r in view.rows] == six + [no_inputs]
    assert {k: rows[k].state for k in rows} == {
        up_to_date: 'up_to_date', stale_inputs: 'stale', stale_readings: 'stale', older: 'older_engine',
        failed: 'failed', not_assessed: 'not_assessed', no_inputs: 'no_inputs'}
    assert rows[stale_inputs].changed_inputs == ['years_service', 'rsfa'] and not rows[stale_inputs].inputs_cleared
    assert rows[stale_readings].changed_inputs == [] and rows[stale_readings].assessment.readings_changed
    assert rows[failed].failure == 'the engine refused: no windows'
    assert rows[not_assessed].checks == [] and rows[not_assessed].lowest_remaining_life_years is None

    # each check's answer is the newest assessment's, levelled by the backend
    newest = backend.assessments.latest(up_to_date)
    row = rows[up_to_date]
    assert [c.check for c in row.checks] == ['collapse', 'burst', 'cf_bottom', 'cf_top']
    for cell in row.checks:
        assert cell.ran and cell.remaining_life_years == newest.check(cell.check).remaining_life_years
        assert cell.level == view.limits.level(cell.remaining_life_years) and cell.sensitivity_years is None
    assert row.lowest_remaining_life_years == min(c.remaining_life_years for c in row.checks)

    s = view.summary
    assert (s.scans, s.stale, s.older_engine, s.failed, s.not_assessed, s.no_inputs, s.needs_assessing) == (7, 2, 1, 1, 1, 1, 5)
    answered = [r for r in view.rows if r.lowest_remaining_life_years is not None]
    assert s.red + s.amber + s.ok == len(answered) == 5
    assert s.lowest.remaining_life_years == min(r.lowest_remaining_life_years for r in answered)
    assert s.lowest.scan_id == next(r.scan.id for r in answered if r.lowest_remaining_life_years == s.lowest.remaining_life_years)

    # a failure on inputs since changed is not the scan's state any more
    backend.scans.set_inputs(failed, INPUTS.model_copy(update={'years_service': 11}))
    assert {r.scan.id: r.state for r in service.overview(a.id).rows}[failed] == 'stale'


def test_checks_not_run_sensitivity_and_presets_in_the_overview(backend, scans):
    service = backend.batch_service
    a = service.create(BatchDraft(name='A'))
    service.move(a.id, scans[:1])
    preset = backend.presets.add(Preset(id='p1', name='FT-H - Booster Line', inputs={'years_service': 9.0, 'rsfa': 0.8},
                                        created_at=datetime.now(timezone.utc)))
    backend.scans.set_inputs(scans[0], INPUTS.model_copy(update={'run_burst': False, 'run_cf_sensitivity': True}))
    backend.scan_inputs.apply_preset(scans[0], preset.id)
    assessment = backend.assessments.assess(scans[0])
    row = service.overview(a.id).rows[0]
    assert row.preset.name == 'FT-H - Booster Line' and row.changed_from_preset == []
    cells = {c.check: c for c in row.checks}
    assert not cells['burst'].ran and cells['burst'].remaining_life_years is None
    for check in ('cf_bottom', 'cf_top'):
        assert cells[check].sensitivity_years == assessment.results[f'min_rl_{check}_sens_years']
        assert cells[check].sensitivity_level == service.overview(a.id).limits.level(cells[check].sensitivity_years)
    backend.scans.set_inputs(scans[0], backend.scans.inputs(scans[0]).model_copy(update={'rsfa': 0.9}))
    assert service.overview(a.id).rows[0].changed_from_preset == ['rsfa']


def test_quality_is_each_scans_reading_summary_and_kept(backend, scans, monkeypatch):
    service = backend.batch_service
    a = service.create(BatchDraft(name='A'))
    service.move(a.id, scans)
    backend.scans.set_inputs(scans[1], INPUTS)
    first = service.quality(a.id)
    assert [q.scan_id for q in first] == scans
    for q in first:
        assert q.summary == backend.reading_view.summary(q.scan_id)
    assert first[1].summary.limits.minimum_real_value_mm == INPUTS.minimum_real_value_mm

    def no_reading(*args, **kwargs):
        raise AssertionError('read a scan again')
    monkeypatch.setattr(backend.scans, 'grid', no_reading)
    assert service.quality(a.id) == first   # kept: no readings read
    backend.scans.set_inputs(scans[2], INPUTS)   # other limits: worked out again
    with pytest.raises(AssertionError, match='read a scan again'):
        service.quality(a.id)


def test_only_a_scans_newest_run_counts_as_its_failure(backend):
    store = backend.jobs.store
    older = store.create('single_run', ['a'])
    store.finish_item(older.id, 0, 'failed', error='boom')
    newer = store.create('single_run', ['a'])
    store.finish_item(newer.id, 0, 'done', result='x')
    failed = store.create('single_run', ['b'])
    store.finish_item(failed.id, 0, 'failed', error='no windows')
    other_kind = store.create('assess', ['c'])
    store.finish_item(other_kind.id, 0, 'failed', error='boom')
    assert store.newest_failed_keys('single_run') == {'b': failed.id}
