# backend/services/flaw_batch_runs.py
"""
Flaw batch runs (backend/domain/flaw_batch_run.py): assessing a flaw batch's
flaws that need it, or those chosen, each with the inputs and histogram it
had when Assess was pressed; following and cancelling a run. As corrosion's
batch runs (services/batch_runs.py): a job of kind 'flaw_batch_run', one item
per flaw, on its own lane so flaw batch runs go one after another. Asking
again while one goes joins it; one cut short by the app stopping is closed
when asked again and the batch planned afresh.
"""

from datetime import datetime, timezone
from typing import Callable, Dict, List, Optional

from backend.domain.flaw_batch_run import (FLAW_BATCH_RUN_JOB, FlawBatchRun, FlawBatchRunOrder, FlawBatchRunParams,
                                           FlawBatchRunStart, FlawProgress, FlawRunFailure, FlawRunPins)
from backend.domain.job import Job
from backend.jobs.lane import Lane
from backend.jobs.runner import JobRunner
from backend.services.batch_runs import NothingToAssess
from backend.services.flaws import NotInThisFlawBatch
from backend.store.flaw_batches import FlawBatchStore
from backend.store.flaws import FlawNotFound, FlawStore
from backend.store.jobs import JobNotFound, is_live

NEEDS_ASSESSING = ('never', 'stale', 'older_engine')


class FlawBatchRunService:
    def __init__(self, batches: FlawBatchStore, flaws: FlawStore, jobs: JobRunner, rows: Callable,
                 assessed_alone: Callable[[str], bool]):
        self.batches = batches
        self.flaws = flaws
        self.jobs = jobs
        self.rows = rows                       # flaw ids -> their FlawRows (FlawService.rows), for each flaw's state
        self.assessed_alone = assessed_alone   # a flaw's own run (from its screen) is going
        self.lane = Lane(jobs, name='flaw-batch-runs')

    # ------------------------------------------------------------ start
    def start(self, batch_id: str, order: FlawBatchRunOrder) -> FlawBatchRunStart:
        """Assess what the order asks, pinned now; a run of the flaw batch already going is joined instead."""
        batch = self.batches.get(batch_id)
        if order.flaw_ids is not None:   # checked before joining, so a wrong choice is said either way
            mine = set(self.batches.flaw_ids(batch_id))
            strangers = [f for f in order.flaw_ids if f not in mine]
            if strangers:
                raise NotInThisFlawBatch(f'{len(strangers)} of the flaws chosen are not in this flaw batch')
        latest = self.jobs.store.latest_with_param(FLAW_BATCH_RUN_JOB, 'batch_id', batch_id)
        if latest is not None:
            run = self._describe(latest)
            if run.state in ('queued', 'running'):
                return FlawBatchRunStart(run=run, joined=True)
            if run.state == 'interrupted':   # cut short when the app stopped: close it, then plan afresh
                self.jobs.store.stop(latest.id, cancelled=True)

        params = self._plan(batch_id, order)
        if not params.pins:
            left = params.left_out
            why = (f"{len(left['not_ready'])} without inputs or a histogram" if left.get('not_ready') else '') or \
                  (f"{len(left['being_assessed'])} being assessed on their own" if left.get('being_assessed') else '')
            raise NothingToAssess(f'nothing in {batch.name} needs assessing now' + (f' ({why})' if why else ''))
        ids = [f for f in self.batches.flaw_ids(batch_id) if f in params.pins]   # in the batch's order
        job = self.jobs.create(FLAW_BATCH_RUN_JOB, ids, name=batch.name, params=params.model_dump(mode='json'))
        self.lane.submit(job.id)
        return FlawBatchRunStart(run=self._describe(self.jobs.get(job.id)), joined=False)

    def _plan(self, batch_id: str, order: FlawBatchRunOrder) -> FlawBatchRunParams:
        ids = self.batches.flaw_ids(batch_id)
        rows = {r.id: r for r in self.rows(ids)}
        inputs = self.flaws.all_inputs()
        if order.flaw_ids is not None:
            wanted = [rows[f] for f in dict.fromkeys(order.flaw_ids)]
        else:
            wanted = [r for r in rows.values() if r.state in NEEDS_ASSESSING or r.state == 'not_ready']
        reasons: Dict[str, int] = {}
        left_out: Dict[str, List[str]] = {'not_ready': [], 'being_assessed': []}
        pins: Dict[str, FlawRunPins] = {}
        for row in wanted:
            flaw_inputs = inputs.get(row.id)
            if flaw_inputs is None or row.histogram is None:
                left_out['not_ready'].append(row.id)
                continue
            if self.assessed_alone(row.id):
                left_out['being_assessed'].append(row.id)
                continue
            why = 'chosen' if order.flaw_ids is not None else row.state
            reasons[why] = reasons.get(why, 0) + 1
            pins[row.id] = FlawRunPins(inputs=flaw_inputs, histogram=row.histogram)
        return FlawBatchRunParams(batch_id=batch_id, chosen=order.flaw_ids is not None, reasons=reasons,
                                  left_out={k: v for k, v in left_out.items() if v}, pins=pins)

    # ------------------------------------------------------------ follow, cancel
    def latest(self, batch_id: str) -> Optional[FlawBatchRun]:
        """The flaw batch's newest run, in whatever state."""
        self.batches.get(batch_id)
        job = self.jobs.store.latest_with_param(FLAW_BATCH_RUN_JOB, 'batch_id', batch_id)
        return self._describe(job) if job else None

    def get(self, job_id: str) -> FlawBatchRun:
        return self._describe(self._job(job_id))

    def cancel(self, job_id: str) -> FlawBatchRun:
        """Flaws not started aren't; a running one stops at its next report. Finished ones keep their answers."""
        self._job(job_id)
        self.jobs.cancel(job_id)
        return self.get(job_id)

    def assessing(self, flaw_id: str) -> bool:
        """A going flaw batch run still has the flaw to assess."""
        return any(self._state(job) in ('queued', 'running')
                   for job in self.jobs.store.with_pending_key(FLAW_BATCH_RUN_JOB, flaw_id))

    # ------------------------------------------------------------ describing a run
    def _job(self, job_id: str) -> Job:
        job = self.jobs.get(job_id)
        if job.kind != FLAW_BATCH_RUN_JOB:
            raise JobNotFound(job_id)
        return job

    def _state(self, job: Job) -> str:
        if job.state == 'finished' or (job.pending == 0 and job.state != 'running'):
            return 'done' if job.cancelled == 0 else 'cancelled'
        if job.state == 'cancelled':
            return 'cancelled'
        if self.jobs.is_running_here(job.id) or self.lane.current() == job.id or is_live(job):
            return 'running'
        if job.id in self.lane.waiting():
            return 'queued'
        return 'interrupted'

    def _describe(self, job: Job) -> FlawBatchRun:
        params = FlawBatchRunParams(**self.jobs.store.params(job.id))
        state = self._state(job)
        names: Dict[str, str] = {}

        def name(flaw_id: str) -> str:
            if flaw_id not in names:
                try:
                    names[flaw_id] = self.flaws.get(flaw_id).name
                except FlawNotFound:   # deleted since
                    names[flaw_id] = 'a deleted flaw'
            return names[flaw_id]

        running = [FlawProgress(flaw_id=p.key, name=name(p.key), fraction=p.fraction, stage=p.stage)
                   for p in self.jobs.progress(job.id)]
        failures = [FlawRunFailure(flaw_id=i.key, name=name(i.key),
                                   error=(i.error or 'it stopped without saying why').splitlines()[0])
                    for i in self.jobs.store.items(job.id, 'failed')] if job.failed else []
        now = datetime.now(timezone.utc)
        until = job.finished_at if state not in ('running', 'queued') and job.finished_at else now
        seconds = max(0.0, (until - job.started_at).total_seconds()) if job.started_at else 0.0
        finished = job.done + job.failed
        eta = seconds / finished * job.pending if state == 'running' and finished and job.pending else None
        behind = None
        if state == 'queued':
            ahead = [j for j in self.jobs.store.by_kind(FLAW_BATCH_RUN_JOB, ('queued', 'running'))
                     if j.created_at < job.created_at and self._state(j) in ('queued', 'running')]
            behind = ahead[0].name if ahead else None
        return FlawBatchRun(
            job_id=job.id, batch_id=params.batch_id, state=state, stopping=self.jobs.is_stopping(job.id),
            chosen=params.chosen, reasons=params.reasons, left_out=params.left_out,
            total=job.total, done=job.done, failed=job.failed, cancelled=job.cancelled, pending=job.pending,
            running=running, failures=failures, created_at=job.created_at, started_at=job.started_at,
            finished_at=job.finished_at if state in ('done', 'cancelled') else None,
            seconds=seconds, eta_seconds=eta, queued_behind=behind)
