# backend/services/batch_runs.py
"""
Batch runs (backend/domain/batch_run.py): assessing a batch's scans that
need it, or those chosen, each with the readings and inputs it had when
Assess was pressed; following and cancelling a run; and each scan's newest
failed run, single or batch, for the batch screen.

A batch run is a job of kind 'batch_run', one item per scan, run on the
backend's lane so batch runs go one after another. Asking again while one
goes joins it. One cut short by the app stopping is closed when asked again
and the batch planned afresh: the scans it finished are up to date by then,
so only the rest are assessed, with what they have now.
"""

from datetime import datetime, timezone
from typing import Dict, List, Optional

from backend.domain.batch_run import (BATCH_RUN_JOB, BatchRun, BatchRunOrder, BatchRunParams, BatchRunStart,
                                      FailedRun, ScanProgress)
from backend.domain.batch_view import NEEDS_ASSESSING
from backend.domain.job import Job
from backend.domain.single_run import RunPins
from backend.jobs.lane import Lane
from backend.jobs.runner import JobRunner
from backend.services.single_runs import RUN_JOB
from backend.store.batches import BatchStore
from backend.store.jobs import JobNotFound, is_live
from backend.store.scans import ScanStore


class NothingToAssess(Exception):
    """No scan in the batch (or of those chosen) can be assessed now."""


class NotInThisBatch(Exception):
    """Scans chosen that are not the batch's."""


class BatchRunService:
    def __init__(self, batches: BatchStore, scans: ScanStore, jobs: JobRunner, batch_service, single_runs):
        self.batches = batches
        self.scans = scans
        self.jobs = jobs
        self.batch_service = batch_service     # for each scan's state
        self.single_runs = single_runs
        self.lane = Lane(jobs, name='batch-runs')

    # ------------------------------------------------------------ start
    def start(self, batch_id: str, order: BatchRunOrder) -> BatchRunStart:
        """Assess what the order asks, pinned now; a run of the batch already going is joined instead."""
        batch = self.batches.get(batch_id)
        if order.scan_ids is not None:   # checked before joining, so a wrong choice is said either way
            mine = set(self.batches.scan_ids(batch_id))
            strangers = [s for s in order.scan_ids if s not in mine]
            if strangers:
                raise NotInThisBatch(f'{len(strangers)} of the scans chosen are not in this batch')
        latest = self.jobs.store.latest_with_param(BATCH_RUN_JOB, 'batch_id', batch_id)
        if latest is not None:
            run = self._describe(latest)
            if run.state in ('queued', 'running'):
                return BatchRunStart(run=run, joined=True)
            if run.state == 'interrupted':   # cut short when the app stopped: close it, then plan afresh
                self.jobs.store.stop(latest.id, cancelled=True)

        params = self._plan(batch_id, order)
        if not params.pins:
            left = params.left_out
            why = (f"{len(left['no_inputs'])} without inputs" if left.get('no_inputs') else '') or \
                  (f"{len(left['being_assessed'])} being assessed on their own" if left.get('being_assessed') else '')
            raise NothingToAssess(f'nothing in {batch.name} needs assessing now' + (f' ({why})' if why else ''))
        ids = [s for s in self.batches.scan_ids(batch_id) if s in params.pins]   # in the batch's order
        job = self.jobs.create(BATCH_RUN_JOB, ids, name=batch.name, params=params.model_dump(mode='json'))
        self.lane.submit(job.id)
        return BatchRunStart(run=self._describe(self.jobs.get(job.id)), joined=False)

    def _plan(self, batch_id: str, order: BatchRunOrder) -> BatchRunParams:
        rows = {r.scan.id: r for r in self.batch_service.overview(batch_id).rows}
        if order.scan_ids is not None:
            wanted = [rows[s] for s in dict.fromkeys(order.scan_ids)]
        else:
            wanted = [r for r in rows.values() if r.state in NEEDS_ASSESSING or r.state == 'no_inputs']
        reasons: Dict[str, int] = {}
        left_out: Dict[str, List[str]] = {'no_inputs': [], 'being_assessed': []}
        pins: Dict[str, RunPins] = {}
        for row in wanted:
            if row.inputs is None:
                left_out['no_inputs'].append(row.scan.id)
                continue
            run = self.single_runs.latest(row.scan.id)
            if run is not None and run.state in ('starting', 'running'):
                left_out['being_assessed'].append(row.scan.id)
                continue
            why = 'chosen' if order.scan_ids is not None else row.state
            reasons[why] = reasons.get(why, 0) + 1
            pins[row.scan.id] = RunPins(readings_fingerprint=row.scan.fingerprint, inputs=row.inputs)
        return BatchRunParams(batch_id=batch_id, chosen=order.scan_ids is not None, reasons=reasons,
                              left_out={k: v for k, v in left_out.items() if v}, pins=pins)

    # ------------------------------------------------------------ follow, cancel
    def latest(self, batch_id: str) -> Optional[BatchRun]:
        """The batch's newest run, in whatever state."""
        self.batches.get(batch_id)
        job = self.jobs.store.latest_with_param(BATCH_RUN_JOB, 'batch_id', batch_id)
        return self._describe(job) if job else None

    def get(self, job_id: str) -> BatchRun:
        return self._describe(self._job(job_id))

    def cancel(self, job_id: str) -> BatchRun:
        """Scans not started aren't; running ones stop at their next window. Finished ones keep their answers."""
        self._job(job_id)
        self.jobs.cancel(job_id)
        return self.get(job_id)

    def assessing_in(self, scan_id: str) -> Optional[str]:
        """The name of the batch whose going run still has the scan to assess, if any."""
        for job in self.jobs.store.with_pending_key(BATCH_RUN_JOB, scan_id):
            if self._state(job) in ('queued', 'running'):
                return job.name or 'its batch'
        return None

    # ------------------------------------------------------------ failures, for the batch screen
    def failures(self) -> Dict[str, FailedRun]:
        """Scan id -> its newest run, single or batch, where that run failed on it."""
        found = self.jobs.store.newest_failed_items([RUN_JOB, BATCH_RUN_JOB])
        params: Dict[str, dict] = {}
        out = {}
        for scan_id, (job_id, error) in found.items():
            if job_id not in params:
                params[job_id] = self.jobs.store.params(job_id)
            p = params[job_id]
            pins = RunPins(**p) if 'pins' not in p else BatchRunParams(**p).pins.get(scan_id)
            if pins is None:
                continue
            out[scan_id] = FailedRun(job_id=job_id, created_at=self.jobs.get(job_id).created_at,
                                     readings_fingerprint=pins.readings_fingerprint,
                                     inputs_fingerprint=pins.inputs.fingerprint,
                                     error=(error or 'it stopped without saying why').splitlines()[0])
        return out

    # ------------------------------------------------------------ describing a run
    def _job(self, job_id: str) -> Job:
        job = self.jobs.get(job_id)
        if job.kind != BATCH_RUN_JOB:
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

    def _describe(self, job: Job) -> BatchRun:
        params = BatchRunParams(**self.jobs.store.params(job.id))
        state = self._state(job)
        names = {}
        running = []
        for p in self.jobs.progress(job.id):
            if p.key not in names:
                names[p.key] = self.scans.get(p.key).name
            running.append(ScanProgress(scan_id=p.key, name=names[p.key], fraction=p.fraction, stage=p.stage))
        now = datetime.now(timezone.utc)
        until = job.finished_at if state not in ('running', 'queued') and job.finished_at else now
        seconds = max(0.0, (until - job.started_at).total_seconds()) if job.started_at else 0.0
        finished = job.done + job.failed
        eta = seconds / finished * job.pending if state == 'running' and finished and job.pending else None
        behind = None
        if state == 'queued':
            ahead = [j for j in self.jobs.store.by_kind(BATCH_RUN_JOB, ('queued', 'running'))
                     if j.created_at < job.created_at and self._state(j) in ('queued', 'running')]
            behind = ahead[0].name if ahead else None
        return BatchRun(
            job_id=job.id, batch_id=params.batch_id, state=state, stopping=self.jobs.is_stopping(job.id),
            chosen=params.chosen, reasons=params.reasons, left_out=params.left_out,
            total=job.total, done=job.done, failed=job.failed, cancelled=job.cancelled, pending=job.pending,
            running=running, created_at=job.created_at, started_at=job.started_at,
            finished_at=job.finished_at if state in ('done', 'cancelled') else None,
            seconds=seconds, eta_seconds=eta, queued_behind=behind)
