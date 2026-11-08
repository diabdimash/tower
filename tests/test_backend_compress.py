# tests/test_backend_compress.py
"""Compress (M6 slice 8): said before it is done, a new readings version, refused where v1 would go wrong."""

import pytest
from fastapi.testclient import TestClient

from api.app import create_app
from backend.domain.batch import BatchDraft
from backend.domain.compress import CompressOrder
from backend.domain.readings_edit import CellEdit, ReadingsEdit
from backend.services.compress import NothingToCompress, ReadingsSavedSince
from backend.services.readings_edit import ReadingsReshaped
from backend.wiring import build_backend
from test_backend_assessments import INPUTS, synthetic_grid


@pytest.fixture
def backend(tmp_path):
    return build_backend(tmp_path / 'v2')


def add(backend, name, cols, rows=80, seed=1):
    return backend.scans.add(name, synthetic_grid(rows=rows, cols=cols, seed=seed))


def test_the_preview_says_what_compress_would_do_or_why_not(backend):
    main = add(backend, 'main', 164)
    booster = add(backend, 'booster', 55)
    backend.scans.set_inputs(booster.id, INPUTS)   # its inputs say Main Tube
    done = add(backend, 'done', 64)
    daq = add(backend, 'daq', 286)
    narrow = add(backend, 'narrow', 45)
    plans = {p.name: p for p in backend.compress.preview([main.id, booster.id, done.id, daq.id, narrow.id])}

    m = plans['main'].compression
    assert (m.pipe_type, m.from_cols, m.to_cols, m.unread_cols) == ('Main Tube', 164, 64, 0)
    assert plans['main'].notes == [] and plans['main'].version == 1
    b = plans['booster'].compression
    assert (b.pipe_type, b.to_cols, b.unread_cols) == ('Booster Line', 45, 2)
    assert plans['booster'].notes == [
        'the last 2 of its 55 readings round the pipe are not read, as in v1 (a booster line is compressed from 53)',
        'its inputs say Main Tube']
    assert plans['done'].compression is None and "already a main tube's standard count" in plans['done'].refused
    assert 'leave out every reading past the 164th' in plans['daq'].refused
    assert plans['narrow'].refused.startswith('45 readings round the pipe fits no pipe type')


def test_a_compressed_scan_is_a_new_version_and_its_answer_stale(backend):
    scan = add(backend, 'joint', 164)
    backend.scans.set_inputs(scan.id, INPUTS)
    assessment = backend.assessments.assess(scan.id)
    batch = backend.batch_service.create(BatchDraft(name='B'))
    backend.batch_service.move(batch.id, [scan.id])

    run = backend.compress.start(CompressOrder(scan_ids=[scan.id]))
    assert (run.state, run.total, run.done, run.refused) == ('working', 1, 0, [])
    backend.jobs.run(run.job_id)
    finished = backend.compress.status(run.job_id)
    assert (finished.state, finished.done, finished.failures) == ('finished', 1, [])

    now = backend.scans.get(scan.id)
    assert (now.n_rows, now.n_cols, now.version) == (80, 64, 2)
    v1, v2 = backend.scans.versions(scan.id)
    assert v1.compression is None and v2.compression.from_cols == 164 and v2.changed == 80 * 64
    assert backend.scans.grid(scan.id, scan.fingerprint).shape == (80, 164)   # the earlier version is kept
    [state] = backend.assessments.states(scan.id)
    assert state.assessment_id == assessment.id and state.readings_changed and state.readings_version == 1
    assert backend.assessments.window(assessment.id, 'burst', 1) is not None   # still explained, from version 1
    row = backend.batch_service.overview(batch.id).rows[0]
    assert row.state == 'stale' and row.compressed == v2.compression

    # again: refused, by name; and the job is safe to run twice
    assert backend.compress.preview([scan.id])[0].refused == 'already compressed (main tube, 164 → 64 round the pipe)'
    with pytest.raises(NothingToCompress, match='joint: already compressed'):
        backend.compress.start(CompressOrder(scan_ids=[scan.id]))
    assert backend.compress.compress(run.job_id, scan.id) == now.fingerprint
    assert len(backend.scans.versions(scan.id)) == 2


def test_an_edit_on_the_readings_before_compress_is_refused(backend):
    scan = add(backend, 'joint', 60)
    backend.jobs.run(backend.compress.start(CompressOrder(scan_ids=[scan.id])).job_id)
    with pytest.raises(ReadingsReshaped, match='compressed to 45 round the pipe since these edits were made on 60'):
        backend.readings_edit.save(scan.id, ReadingsEdit(base=scan.fingerprint, cells=[CellEdit(row=1, col=50, value=20.0)]))
    compressed = backend.scans.get(scan.id)
    saved = backend.readings_edit.save(scan.id, ReadingsEdit(base=compressed.fingerprint,
                                                             cells=[CellEdit(row=1, col=40, value=20.0)]))
    assert saved.outcome == 'saved' and saved.scan.version == 3
    assert backend.scans.versions(scan.id)[-1].compression is None


def test_readings_saved_after_the_press_are_not_compressed(backend):
    scan = add(backend, 'joint', 53)
    other = add(backend, 'other', 53, seed=2)
    run = backend.compress.start(CompressOrder(scan_ids=[scan.id, other.id]))
    backend.readings_edit.save(scan.id, ReadingsEdit(base=scan.fingerprint, cells=[CellEdit(row=1, col=1, value=20.0)]))
    backend.jobs.run(run.job_id)
    finished = backend.compress.status(run.job_id)
    assert finished.done == 1 and [(f.name, f.error) for f in finished.failures] == [
        ('joint', 'its readings were saved since Compress was pressed (now v2); nothing was compressed')]
    assert backend.scans.get(scan.id).n_cols == 53 and backend.scans.get(other.id).n_cols == 45

    # from the grid: the version it showed must still be the current one
    shown = backend.scans.get(other.id)
    third = add(backend, 'third', 53, seed=3)
    with pytest.raises(ReadingsSavedSince):
        backend.compress.start(CompressOrder(scan_ids=[third.id], bases={third.id: shown.fingerprint}))


def test_compress_over_http(backend):
    app = create_app(backend)
    client = TestClient(app)
    launched = []
    app.state.launch_job = launched.append
    scan = add(backend, 'joint', 164)
    done = add(backend, 'done', 64)
    preview = client.post('/api/compress/preview', json={'scan_ids': [scan.id, done.id]}).json()
    assert [p['compression'] and p['compression']['to_cols'] for p in preview] == [64, None]
    started = client.post('/api/compress', json={'scan_ids': [scan.id, done.id]})
    assert started.status_code == 202
    body = started.json()
    assert body['total'] == 1 and [p['name'] for p in body['refused']] == ['done'] and launched == [body['job_id']]
    backend.jobs.run(body['job_id'])
    assert client.get(f'/api/compress/{body["job_id"]}').json()['state'] == 'finished'
    refused = client.post('/api/compress', json={'scan_ids': [done.id]})
    assert refused.status_code == 409 and refused.json()['error'] == 'NothingToCompress'
    edit = client.post(f'/api/scans/{scan.id}/readings/edits',
                       json={'base': scan.fingerprint, 'cells': [{'row': 0, 'col': 100, 'value': 20.0}]})
    assert edit.status_code == 409 and edit.json()['error'] == 'ReadingsReshaped'
    assert client.post('/api/compress', json={'scan_ids': []}).status_code == 422
