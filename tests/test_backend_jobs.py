# tests/test_backend_jobs.py
"""The job runner: items in worker processes, failures kept to their item, cancel, resume, memory cap."""

import subprocess
import sys
import threading
import time
from datetime import datetime, timedelta, timezone

import pytest

from backend.domain.assessment import AssessmentInputs
from backend.jobs import assess as assess_task
from backend.jobs import memory
from backend.jobs.runner import WORKER_DIED, JobRunner, UnknownJobKind
from backend.store.jobs import STALE_AFTER, JobBusy, JobFinished
from backend.wiring import build_backend
from test_backend_assessments import INPUTS, synthetic_grid

TASKS = {'test': 'job_tasks_for_tests', 'assess': 'backend.jobs.assess'}


@pytest.fixture
def backend(tmp_path):
    return build_backend(tmp_path)


@pytest.fixture
def runner(backend):
    return JobRunner(backend, backend.jobs.store, tasks=TASKS, max_workers=2)


def runs_of(backend, key):
    runs = backend.data_root / 'runs'
    return len(list(runs.glob(f'{key}.*'))) if runs.exists() else 0


def states(runner, job_id):
    return {i.key: i.state for i in runner.items(job_id)}


# ---------------------------------------------------------------- outcomes
def test_a_failed_item_does_not_stop_the_job(runner, backend):
    job = runner.create('test', ['ok-1', 'fail-1', 'ok-2', 'ok-3'])
    events = []
    finished = runner.run(job.id, on_event=events.append)

    assert finished.state == 'finished'
    assert (finished.done, finished.failed, finished.pending) == (3, 1, 0)
    items = {i.key: i for i in runner.items(job.id)}
    assert items['ok-2'].result == 'ok-2' and items['ok-2'].error is None
    assert items['fail-1'].error.startswith('ValueError: fail-1 is broken')
    assert all(i.attempts == 1 and i.peak_mb > 0 for i in items.values())

    assert [e.type for e in events] == ['started'] + ['item'] * 4 + ['stopped']
    assert events[-1].job.state == 'finished' and events[-2].job.done + events[-2].job.failed == 4
    assert events[1].eta_seconds is not None and events[-1].eta_seconds is None


def test_duplicate_keys_become_one_item(runner):
    assert runner.create('test', ['ok-1', 'ok-2', 'ok-1']).total == 2


def test_unknown_kinds_and_empty_jobs_are_refused(runner):
    with pytest.raises(UnknownJobKind):
        runner.create('reticulate', ['ok-1'])
    with pytest.raises(ValueError):
        runner.create('test', [])


def test_a_finished_job_has_nothing_to_run(runner):
    job = runner.create('test', ['ok-1'])
    runner.run(job.id)
    with pytest.raises(JobFinished):
        runner.run(job.id)


def test_a_listener_error_does_not_stop_the_job(runner):
    def broken_listener(event):
        raise RuntimeError('listener bug')
    job = runner.create('test', ['ok-1', 'ok-2'])
    assert runner.run(job.id, on_event=broken_listener).done == 2


# ---------------------------------------------------------------- worker deaths
def test_items_running_when_a_worker_dies_are_retried_alone(runner, backend):
    # die-once-1 and die-2 start together and both go down; alone, die-once-1 succeeds
    job = runner.create('test', ['die-once-1', 'die-2', 'ok-1', 'ok-2'])
    finished = runner.run(job.id)

    assert finished.state == 'finished'
    items = {i.key: i for i in runner.items(job.id)}
    assert items['die-once-1'].state == 'done' and items['die-once-1'].attempts == 2
    assert items['die-2'].state == 'failed' and items['die-2'].error == WORKER_DIED
    assert items['die-2'].attempts == 2
    assert runs_of(backend, 'die-2') in (1, 2)   # 1 when the pool broke before it got going
    assert items['ok-1'].state == items['ok-2'].state == 'done' and items['ok-1'].attempts == 1


# ---------------------------------------------------------------- cancel and resume
def test_cancel_keeps_finished_items_and_running_again_carries_on(runner, backend):
    keys = [f'slow-{i}' for i in range(8)]
    job = runner.create('test', keys)
    cancel = threading.Event()

    def cancel_after_first(event):
        if event.type == 'item':
            cancel.set()
    stopped = runner.run(job.id, on_event=cancel_after_first, cancel=cancel)

    assert stopped.state == 'cancelled'
    assert stopped.pending == 0 and 1 <= stopped.done < 8 and stopped.cancelled == 8 - stopped.done
    assert job.id in [j.id for j in runner.resumable()]

    resumed = runner.run(job.id)
    assert resumed.state == 'finished' and resumed.done == 8
    assert all(runs_of(backend, k) == 1 for k in keys)   # nothing run twice


def test_a_job_left_running_by_a_crash_resumes_with_only_its_unfinished_items(runner, backend):
    job = runner.create('test', ['ok-1', 'ok-2', 'ok-3'])
    store = backend.jobs.store
    store.claim(job.id)
    store.finish_item(job.id, 0, 'done', result='ok-1')
    assert runner.resumable() == []   # still heartbeating, as far as anyone can tell
    with pytest.raises(JobBusy):
        runner.run(job.id)

    stale = (datetime.now(timezone.utc) - STALE_AFTER - timedelta(seconds=1)).isoformat()
    with backend.db.transaction() as conn:   # the process that claimed it stopped
        conn.execute('UPDATE jobs SET heartbeat_at = ? WHERE id = ?', (stale, job.id))
    assert [j.id for j in runner.resumable()] == [job.id]

    finished = runner.run(job.id)
    assert finished.state == 'finished' and finished.done == 3
    assert runs_of(backend, 'ok-1') == 0 and runs_of(backend, 'ok-2') == runs_of(backend, 'ok-3') == 1


def test_a_job_whose_process_is_gone_resumes_at_once(runner, backend):
    job = runner.create('test', ['ok-1'])
    backend.jobs.store.claim(job.id)
    gone = subprocess.run([sys.executable, '-c', 'import os; print(os.getpid())'],
                          capture_output=True, text=True).stdout.strip()
    with backend.db.transaction() as conn:   # heartbeat still fresh, but its process has exited
        conn.execute('UPDATE jobs SET runner_pid = ? WHERE id = ?', (int(gone), job.id))
    assert [j.id for j in runner.resumable()] == [job.id]
    assert runner.run(job.id).done == 1


def test_an_error_in_the_running_process_releases_the_job(runner, backend):
    job = runner.create('test', ['ok-1', 'ok-2'])

    def crash(event):
        raise KeyboardInterrupt
    with pytest.raises(KeyboardInterrupt):
        runner.run(job.id, on_event=crash)   # not an Exception, so the listener guard lets it through
    assert [j.id for j in runner.resumable()] == [job.id]
    assert runner.run(job.id).done == 2


# ---------------------------------------------------------------- progress and stopping part way
def run_in_thread(runner, job_id):
    out = {}
    thread = threading.Thread(target=lambda: out.setdefault('job', runner.run(job_id)))
    thread.start()
    return thread, out


def wait_for(condition, seconds=30.0):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        value = condition()
        if value:
            return value
        time.sleep(0.05)
    raise AssertionError('timed out')


def test_a_running_item_reports_how_far_it_has_got(runner, backend):
    job = runner.create('test', ['steps-1'])
    thread, out = run_in_thread(runner, job.id)
    first = wait_for(lambda: runner.progress(job.id))[0]
    later = wait_for(lambda: [p for p in runner.progress(job.id) if p.fraction > first.fraction])[0]
    thread.join(60)

    assert first.key == 'steps-1' and first.stage.startswith('Step: ')
    assert 0 <= first.fraction < later.fraction < 1
    assert out['job'].state == 'finished' and runner.progress(job.id) == []


def test_cancel_stops_a_reporting_item_part_way(runner, backend):
    job = runner.create('test', ['steps-1'])
    thread, out = run_in_thread(runner, job.id)
    wait_for(lambda: runner.progress(job.id))
    asked = time.monotonic()
    runner.cancel(job.id)
    assert runner.is_stopping(job.id) or not thread.is_alive()
    thread.join(60)

    assert time.monotonic() - asked < 2.5   # its next report, not its end (3 s)
    assert out['job'].state == 'cancelled' and out['job'].cancelled == 1
    assert not (backend.data_root / 'runs' / 'finished.steps-1').exists()
    assert runner.items(job.id)[0].error is None
    assert job.id in [j.id for j in runner.resumable()]

    assert runner.run(job.id).state == 'finished'   # run again: carries on
    assert (backend.data_root / 'runs' / 'finished.steps-1').exists()


def test_a_job_cancelled_before_it_starts_never_runs(runner, backend):
    job = runner.create('test', ['ok-1'])
    assert runner.cancel(job.id).state == 'cancelled'
    assert runner.run(job.id).state == 'cancelled'   # the launch that was on its way
    assert runs_of(backend, 'ok-1') == 0
    assert runner.cancel(runner.create('test', ['ok-2']).id).cancelled == 1


def test_cancelling_a_finished_job_leaves_it(runner):
    job = runner.create('test', ['ok-1'])
    runner.run(job.id)
    assert runner.cancel(job.id).state == 'finished'


# ---------------------------------------------------------------- assessments
def test_a_batch_of_assessments(backend):
    a = backend.scans.add('a', synthetic_grid(seed=1))
    b = backend.scans.add('b', synthetic_grid(rows=120, seed=2))
    no_inputs = backend.scans.add('no inputs', synthetic_grid(seed=3))
    for scan in (a, b):
        backend.scans.set_inputs(scan.id, INPUTS)
    runner = JobRunner(backend, backend.jobs.store, max_workers=2)

    job = runner.create('assess', [a.id, b.id, no_inputs.id, 'no-such-scan'], name='batch')
    finished = runner.run(job.id)

    assert (finished.done, finished.failed) == (2, 2)
    items = {i.key: i for i in runner.items(job.id)}
    assert items[no_inputs.id].error.startswith('NoInputs')
    assert items['no-such-scan'].error.startswith('ScanNotFound')
    for scan in (a, b):
        assessment = backend.assessments.latest(scan.id)
        assert items[scan.id].result == assessment.id == assess_task.assessment_id(job.id, scan.id)
        assert not backend.assessments.is_stale(assessment)


def test_assessing_an_item_again_does_not_make_a_second_copy(backend):
    scan = backend.scans.add('a', synthetic_grid())
    backend.scans.set_inputs(scan.id, AssessmentInputs(**{**INPUTS.model_dump(), 'run_cf_bottom': False,
                                                          'run_cf_top': False}))
    first = assess_task.run(backend, 'job-1', scan.id)
    assert assess_task.run(backend, 'job-1', scan.id) == first
    assert len(backend.assessments.for_scan(scan.id)) == 1


# ---------------------------------------------------------------- memory
def test_workers_are_capped_by_free_memory(monkeypatch):
    big = 466_000
    monkeypatch.setattr(memory.os, 'cpu_count', lambda: 12)
    monkeypatch.setattr(memory, 'available_bytes', lambda: 64 * 2 ** 30)
    assert memory.worker_count([big] * 100) == 11                    # cores, less one for the app
    monkeypatch.setattr(memory, 'available_bytes', lambda: memory.RESERVE_BYTES + 3 * memory.estimate_bytes(big))
    assert memory.worker_count([10] * 99 + [big]) == 3               # sized for the largest item
    monkeypatch.setattr(memory, 'available_bytes', lambda: 0)
    assert memory.worker_count([big] * 100) == 1                     # always at least one
    assert memory.worker_count([10, 10]) == 1 and memory.worker_count([10] * 5, max_workers=2) == 1


def test_the_estimate_covers_the_measured_peaks():
    # Fresh-process peaks measured on the corpus: (readings, MB)
    for readings, peak_mb in [(8_520, 110), (236_539, 293), (265_020, 324), (462_480, 415), (466_088, 362)]:
        assert memory.estimate_bytes(readings) / memory.MB > peak_mb * 1.2


def test_a_job_starts_an_item_without_room_only_when_nothing_else_runs(monkeypatch):
    # Every job in the process counts against one budget: a single run started during a batch run
    # waits for memory, while a job alone always makes progress
    monkeypatch.setattr(memory, 'available_bytes', lambda: 0)
    assert memory.items_running() == 0
    assert memory.may_start(400_000, own_in_flight=0)        # alone: goes
    memory.items_started(3)                                  # another job's items
    try:
        assert not memory.may_start(400_000, own_in_flight=0)
        monkeypatch.setattr(memory, 'available_bytes', lambda: 64 * 2 ** 30)
        assert memory.may_start(400_000, own_in_flight=0)     # room now
    finally:
        memory.items_finished(3)
    assert memory.items_running() == 0
