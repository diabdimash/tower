"""Single runs: what was shown is what is assessed, one run of a scan at a time, progress, cancel, failure."""

import threading
from datetime import datetime, timezone

import pytest

from backend.domain.single_run import AssessOrder
from backend.services.single_runs import RUN_JOB, AlreadyBeingAssessed, ChangedSinceShown
from backend.services.assessments import NoInputs
from backend.store.jobs import STALE_AFTER
from backend.wiring import build_backend
from test_backend_assessments import INPUTS, synthetic_grid
from test_backend_jobs import wait_for


@pytest.fixture
def backend(tmp_path):
    return build_backend(tmp_path)


@pytest.fixture
def scan(backend):
    scan = backend.scans.add('synthetic', synthetic_grid())
    backend.scans.set_inputs(scan.id, INPUTS)
    return backend.scans.get(scan.id)


def as_shown(backend, scan_id):
    return AssessOrder(readings_fingerprint=backend.scans.get(scan_id).fingerprint,
                       inputs_fingerprint=backend.scans.inputs(scan_id).fingerprint)


def launch(backend, job_id):
    thread = threading.Thread(target=backend.jobs.run, args=(job_id,))
    thread.start()
    return thread


def test_a_run_assesses_what_was_shown_and_stores_it(backend, scan):
    run, needs_launch = backend.single_runs.start(scan.id, as_shown(backend, scan.id))
    assert needs_launch and run.state == 'starting' and run.readings_version == 1
    # Changed after asking, before running: the run still assesses what was shown
    backend.scans.set_inputs(scan.id, INPUTS.model_copy(update={'years_service': 31}))
    launch(backend, run.job_id).join(120)

    done = backend.single_runs.get(run.job_id)
    assert done.state == 'done' and done.error is None and done.finished_at is not None and done.seconds > 0
    assessment = backend.assessments.get(done.assessment_id)
    assert assessment.inputs == INPUTS and assessment.scan_fingerprint == scan.fingerprint
    assert backend.single_runs.latest(scan.id) == done


def test_what_cant_be_assessed_as_shown_is_refused(backend, scan):
    shown = as_shown(backend, scan.id)
    with pytest.raises(ChangedSinceShown, match='readings'):
        backend.single_runs.start(scan.id, shown.model_copy(update={'readings_fingerprint': 'old'}))
    with pytest.raises(ChangedSinceShown, match='inputs'):
        backend.single_runs.start(scan.id, shown.model_copy(update={'inputs_fingerprint': 'old'}))
    bare = backend.scans.add('bare', synthetic_grid())
    with pytest.raises(NoInputs):
        backend.single_runs.start(bare.id, shown)
    assert backend.single_runs.latest(scan.id) is None


def test_one_run_of_a_scan_at_a_time(backend, scan):
    first, _ = backend.single_runs.start(scan.id, as_shown(backend, scan.id))
    again, needs_launch = backend.single_runs.start(scan.id, as_shown(backend, scan.id))
    assert again.job_id == first.job_id and not needs_launch   # joined, not doubled

    backend.scans.set_inputs(scan.id, INPUTS.model_copy(update={'years_service': 31}))
    with pytest.raises(AlreadyBeingAssessed):
        backend.single_runs.start(scan.id, as_shown(backend, scan.id))

    backend.single_runs.cancel(first.job_id)
    other, needs_launch = backend.single_runs.start(scan.id, as_shown(backend, scan.id))
    assert other.job_id != first.job_id and needs_launch


def age(backend, job_id):
    """As if the app that asked for it stopped long ago."""
    long_ago = (datetime.now(timezone.utc) - 2 * STALE_AFTER).isoformat()
    with backend.db.transaction() as conn:
        conn.execute('UPDATE jobs SET created_at = ? WHERE id = ?', (long_ago, job_id))


def test_a_run_left_by_a_stopped_app_is_carried_on_or_replaced(backend, scan):
    left, _ = backend.single_runs.start(scan.id, as_shown(backend, scan.id))
    age(backend, left.job_id)
    assert backend.single_runs.latest(scan.id).state == 'interrupted'

    again, needs_launch = backend.single_runs.start(scan.id, as_shown(backend, scan.id))
    assert again.job_id == left.job_id and needs_launch   # the same readings and inputs: carried on
    assert again.state == 'starting'   # so the screen follows it

    backend.scans.set_inputs(scan.id, INPUTS.model_copy(update={'years_service': 31}))
    other, needs_launch = backend.single_runs.start(scan.id, as_shown(backend, scan.id))
    assert other.job_id != left.job_id and needs_launch
    assert backend.single_runs.get(left.job_id).state == 'cancelled'


def test_a_run_reports_each_window_as_it_goes(backend):
    big = backend.scans.add('big', synthetic_grid(rows=1500, cols=64))
    backend.scans.set_inputs(big.id, INPUTS)
    run, _ = backend.single_runs.start(big.id, as_shown(backend, big.id))
    thread = launch(backend, run.job_id)
    running = wait_for(lambda: (r := backend.single_runs.get(run.job_id)).state == 'running' and r, 120)
    thread.join(120)

    assert 0 <= running.fraction < 1 and ('window' in running.stage or running.stage == 'Compiling results')
    assert backend.single_runs.get(run.job_id).state == 'done'


def test_cancel_stops_a_run_and_stores_nothing(backend, scan):
    run, _ = backend.single_runs.start(scan.id, as_shown(backend, scan.id))
    thread = launch(backend, run.job_id)
    wait_for(lambda: backend.jobs.is_running_here(run.job_id))
    stopping = backend.single_runs.cancel(run.job_id)
    assert stopping.stopping or stopping.state == 'cancelled'
    thread.join(120)

    stopped = backend.single_runs.get(run.job_id)
    assert stopped.state == 'cancelled' and stopped.assessment_id is None and not stopped.stopping
    assert backend.assessments.for_scan(scan.id) == []


def test_cancel_before_it_starts(backend, scan):
    run, _ = backend.single_runs.start(scan.id, as_shown(backend, scan.id))
    assert backend.single_runs.cancel(run.job_id).state == 'cancelled'
    launch(backend, run.job_id).join(60)   # the launch that was on its way does nothing
    assert backend.assessments.for_scan(scan.id) == []


def test_a_failed_run_says_why(backend, scan):
    params = {'readings_fingerprint': 'gone', 'inputs': INPUTS.model_dump(mode='json')}
    job = backend.jobs.create(RUN_JOB, [scan.id], name=scan.name, params=params)
    backend.jobs.run(job.id)

    failed = backend.single_runs.get(job.id)
    assert failed.state == 'failed' and failed.readings_version is None
    assert failed.error.startswith('ReadingsVersionNotFound') and '\n' not in failed.error


def test_other_jobs_are_not_runs(backend, scan):
    from backend.store.jobs import JobNotFound
    other = backend.jobs.create('assess', [scan.id])
    with pytest.raises(JobNotFound):
        backend.single_runs.get(other.id)
    with pytest.raises(JobNotFound):
        backend.single_runs.cancel(other.id)
