# tests/test_api_jobs.py
"""Recent jobs for Home: newest first, what each was about, and a job whose process stopped shown as stopped."""

from datetime import datetime, timedelta, timezone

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


def test_newest_first_with_what_each_was_about(client, backend):
    store = backend.jobs.store
    batch = backend.batches.add('Real joints')
    run = store.create('batch_run', ['s1', 's2'], name='Real joints', params={'batch_id': batch.id})
    one = store.create('single_run', ['scan-7'], name='joint-7.csv')
    other = store.create('open_package', ['package'], name='a.corr')

    rows = client.get('/api/jobs').json()
    assert [r['id'] for r in rows] == [other.id, one.id, run.id]
    by_id = {r['id']: r for r in rows}
    assert by_id[run.id]['about'] == {'kind': 'batch', 'id': batch.id}
    assert by_id[run.id]['total'] == 2 and by_id[run.id]['state'] == 'queued'
    assert by_id[one.id]['about'] == {'kind': 'scan', 'id': 'scan-7'}
    assert by_id[other.id]['about'] is None
    assert len(client.get('/api/jobs', params={'limit': 1}).json()) == 1


def test_a_running_job_with_no_live_process_is_stopped(client, backend):
    store = backend.jobs.store
    job = store.create('batch_run', ['s1'], name='B', params={})
    with backend.db.transaction() as conn:   # running, but its process stopped long ago
        conn.execute("UPDATE jobs SET state = 'running', runner_pid = 999999999, heartbeat_at = ? WHERE id = ?",
                     ((datetime.now(timezone.utc) - timedelta(hours=1)).isoformat(), job.id))
    assert client.get('/api/jobs').json()[0]['state'] == 'stopped'


def test_a_job_left_queued_is_stopped(client, backend):
    store = backend.jobs.store
    job = store.create('batch_run', ['s1'], name='B', params={})
    assert client.get('/api/jobs').json()[0]['state'] == 'queued'   # just made: about to start
    with backend.db.transaction() as conn:   # made an hour ago, never started
        conn.execute("UPDATE jobs SET created_at = ? WHERE id = ?", ((datetime.now(timezone.utc) - timedelta(hours=1)).isoformat(), job.id))
    assert client.get('/api/jobs').json()[0]['state'] == 'stopped'
