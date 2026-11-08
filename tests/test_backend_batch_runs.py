# tests/test_backend_batch_runs.py
"""Batch runs (M6 slice 3): what needs assessing is taken, pinned at the press; one at a time; join, cancel, carry on."""

import pytest
from fastapi.testclient import TestClient

from api.app import create_app
from backend.domain.batch import BatchDraft
from backend.domain.batch_run import BATCH_RUN_JOB, BatchRunOrder, BatchRunParams
from backend.jobs.assess import assessment_id
from backend.services.batch_runs import NotInThisBatch, NothingToAssess
from backend.services.single_runs import AssessedInBatch
from backend.domain.single_run import AssessOrder
from backend.wiring import build_backend
from test_backend_assessments import INPUTS, synthetic_grid

BROKEN = INPUTS.model_copy(update={'external_diameter_in': 0.5, 'internal_diameter_in': 0.4})   # the engine fails on it


class HeldLane:
    """A lane that takes jobs but runs none until told, so a test can act between the press and the run."""

    def __init__(self, runner):
        self.runner = runner
        self._waiting = []

    def submit(self, job_id):
        self._waiting.append(job_id)

    def waiting(self):
        return list(self._waiting)

    def current(self):
        return None

    def run_all(self):
        while self._waiting:
            self.runner.run(self._waiting.pop(0))


@pytest.fixture
def backend(tmp_path):
    backend = build_backend(tmp_path)
    backend.jobs.max_workers = 2
    return backend


@pytest.fixture
def batch(backend):
    """Five scans: up to date, stale, not assessed, without inputs, and one whose inputs the engine fails on."""
    service = backend.batch_service
    b = service.create(BatchDraft(name='Brava'))
    ids = [backend.scans.add(f'joint {i}', synthetic_grid(rows=60, seed=i)).id for i in range(5)]
    service.move(b.id, ids)
    for scan_id in ids[:3]:
        backend.scans.set_inputs(scan_id, INPUTS)
    backend.assessments.assess(ids[0])
    backend.assessments.assess(ids[1])
    backend.scans.set_inputs(ids[1], INPUTS.model_copy(update={'years_service': 12}))
    backend.scans.set_inputs(ids[4], BROKEN)
    return b, ids


def held(backend, monkeypatch):
    lane = HeldLane(backend.jobs)
    monkeypatch.setattr(backend.batch_runs, 'lane', lane)
    return lane


def states(backend, batch_id):
    return [r.state for r in backend.batch_service.overview(batch_id).rows]


def test_a_run_takes_what_needs_assessing_and_says_what_it_left_out(backend, batch):
    b, ids = batch
    up_to_date, stale, never, no_inputs, broken = ids
    start = backend.batch_runs.start(b.id, BatchRunOrder())
    run = start.run
    assert not start.joined and run.total == 3 and run.reasons == {'stale': 1, 'not_assessed': 2}
    assert run.left_out == {'no_inputs': [no_inputs]}
    assert backend.batch_runs.lane.wait_idle(120)

    done = backend.batch_runs.get(run.job_id)
    assert (done.state, done.done, done.failed, done.pending) == ('done', 2, 1, 0)
    assert done.seconds > 0 and done.finished_at is not None and done.eta_seconds is None
    for scan_id in (stale, never):
        assert backend.assessments.latest(scan_id).id == assessment_id(run.job_id, scan_id)
    view = {r.scan.id: r for r in backend.batch_service.overview(b.id).rows}
    assert [view[s].state for s in ids] == ['up_to_date', 'up_to_date', 'up_to_date', 'no_inputs', 'failed']
    assert 'math domain error' in view[broken].failure
    assert len(backend.assessments.for_scan(up_to_date)) == 1   # up to date: left alone

    # Now only the failed one needs it; asked again, it fails again with its reason
    again = backend.batch_runs.start(b.id, BatchRunOrder()).run
    assert again.total == 1 and again.reasons == {'failed': 1}
    backend.batch_runs.lane.wait_idle(120)
    backend.scans.set_inputs(broken, INPUTS)   # mended: no longer failed, just not assessed
    assert {r.scan.id: r.state for r in backend.batch_service.overview(b.id).rows}[broken] == 'not_assessed'


def test_each_scan_is_assessed_with_what_it_had_at_the_press(backend, batch, monkeypatch):
    b, ids = batch
    lane = held(backend, monkeypatch)
    run = backend.batch_runs.start(b.id, BatchRunOrder()).run
    backend.scans.set_inputs(ids[2], INPUTS.model_copy(update={'rsfa': 0.8}))   # edited while it waits
    lane.run_all()
    assessed = backend.assessments.latest(ids[2])
    assert assessed.id == assessment_id(run.job_id, ids[2]) and assessed.inputs == INPUTS
    assert states(backend, b.id)[2] == 'stale'   # its answer is the press's; the edit makes it stale


def test_asking_again_joins_and_a_single_run_points_to_the_batch(backend, batch, monkeypatch):
    b, ids = batch
    held(backend, monkeypatch)
    first = backend.batch_runs.start(b.id, BatchRunOrder())
    assert first.run.state == 'queued'
    again = backend.batch_runs.start(b.id, BatchRunOrder(scan_ids=[ids[0]]))
    assert again.joined and again.run.job_id == first.run.job_id
    scan = backend.scans.get(ids[2])
    order = AssessOrder(readings_fingerprint=scan.fingerprint, inputs_fingerprint=backend.scans.inputs(ids[2]).fingerprint)
    with pytest.raises(AssessedInBatch, match="Brava's run"):
        backend.single_runs.start(ids[2], order)


def test_batches_queue_behind_the_one_running(backend, batch, monkeypatch):
    b, _ = batch
    other = backend.batch_service.create(BatchDraft(name='Regate'))
    scan = backend.scans.add('joint 9', synthetic_grid(rows=60, seed=9)).id
    backend.batch_service.move(other.id, [scan])
    backend.scans.set_inputs(scan, INPUTS)
    lane = held(backend, monkeypatch)
    first = backend.batch_runs.start(b.id, BatchRunOrder()).run
    second = backend.batch_runs.start(other.id, BatchRunOrder()).run
    assert second.state == 'queued' and second.queued_behind == 'Brava'
    assert first.queued_behind is None
    lane.run_all()
    assert backend.batch_runs.get(second.job_id).state == 'done'


def test_cancelling_a_queued_run_keeps_nothing_running(backend, batch, monkeypatch):
    b, _ = batch
    lane = held(backend, monkeypatch)
    run = backend.batch_runs.start(b.id, BatchRunOrder()).run
    cancelled = backend.batch_runs.cancel(run.job_id)
    assert (cancelled.state, cancelled.cancelled, cancelled.pending) == ('cancelled', 3, 0)
    lane.run_all()   # picked up after: nothing runs
    assert backend.batch_runs.get(run.job_id).done == 0


def test_a_run_cut_short_is_closed_and_the_rest_planned_afresh(backend, batch, monkeypatch):
    b, ids = batch
    lane = held(backend, monkeypatch)
    run = backend.batch_runs.start(b.id, BatchRunOrder()).run
    lane._waiting.clear()   # the app stopped before running it
    assert backend.batch_runs.latest(b.id).state == 'interrupted'
    again = backend.batch_runs.start(b.id, BatchRunOrder())
    assert not again.joined and again.run.job_id != run.job_id and again.run.total == 3
    assert backend.batch_runs.get(run.job_id).state == 'cancelled'


def test_assess_selected_takes_exactly_those_with_inputs(backend, batch, monkeypatch):
    b, ids = batch
    held(backend, monkeypatch)
    run = backend.batch_runs.start(b.id, BatchRunOrder(scan_ids=[ids[0], ids[3]])).run
    assert run.chosen and run.total == 1 and run.reasons == {'chosen': 1} and run.left_out == {'no_inputs': [ids[3]]}
    params = BatchRunParams(**backend.jobs.store.params(run.job_id))
    assert list(params.pins) == [ids[0]] and params.pins[ids[0]].inputs == INPUTS
    with pytest.raises(NotInThisBatch):
        backend.batch_runs.start(b.id, BatchRunOrder(scan_ids=['nope']))


def test_nothing_to_assess_says_so(backend):
    b = backend.batch_service.create(BatchDraft(name='Empty'))
    scan = backend.scans.add('joint', synthetic_grid(rows=60)).id
    backend.batch_service.move(b.id, [scan])
    with pytest.raises(NothingToAssess, match='1 without inputs'):
        backend.batch_runs.start(b.id, BatchRunOrder())
    backend.scans.set_inputs(scan, INPUTS)
    backend.assessments.assess(scan)
    with pytest.raises(NothingToAssess):
        backend.batch_runs.start(b.id, BatchRunOrder())


def test_routes(backend, batch, monkeypatch):
    b, ids = batch
    lane = held(backend, monkeypatch)
    client = TestClient(create_app(backend))
    started = client.post(f'/api/batches/{b.id}/runs', json={})
    assert started.status_code == 202 and started.json()['run']['total'] == 3
    job_id = started.json()['run']['job_id']
    assert client.get(f'/api/batches/{b.id}/runs/latest').json()['job_id'] == job_id
    assert client.post(f'/api/batch-runs/{job_id}/cancel').json()['state'] == 'cancelled'
    lane.run_all()
    assert client.post(f'/api/batches/{b.id}/runs', json={'scan_ids': ['nope']}).status_code == 422
    assert client.get('/api/batch-runs/nope').status_code == 404
    assert len(backend.jobs.store.by_kind(BATCH_RUN_JOB, ('cancelled',))) == 1
