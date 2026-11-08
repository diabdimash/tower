"""
Single runs (backend/domain/single_run.py): asking for one, following
it, cancelling it.

A run is a one-item job of kind 'single_run', its item the scan id, its
params the readings version and inputs it assesses. The caller launches the
job when start() says to (api/background.py runs it on a thread).
"""

from datetime import datetime, timezone
from typing import Callable, Optional, Tuple

from backend.domain.single_run import SingleRun, AssessOrder, RunPins
from backend.domain.job import Job
from backend.jobs.runner import JobRunner
from backend.services.assessments import NoInputs
from backend.store.jobs import STALE_AFTER, JobNotFound, is_live
from backend.store.scans import ScanStore

RUN_JOB = 'single_run'


class ChangedSinceShown(Exception):
    """The readings or inputs the screen asked to assess are no longer the scan's."""


class AssessedInBatch(Exception):
    """A batch run going now still has the scan to assess."""


class AlreadyBeingAssessed(Exception):
    """The scan is being assessed already, with readings or inputs other than the ones asked for."""


class SingleRunService:
    def __init__(self, scans: ScanStore, jobs: JobRunner):
        self.scans = scans
        self.jobs = jobs
        # Set by the wiring: the name of the batch whose going run still has the scan to assess, if any
        self.assessing_in_batch: Callable[[str], Optional[str]] = lambda scan_id: None

    def start(self, scan_id: str, order: AssessOrder) -> Tuple[SingleRun, bool]:
        """
        Ask for the scan to be assessed as shown, and whether the caller must
        launch the job. A run of the scan already going, of the same readings
        and inputs, is joined rather than doubled; one left by an app that
        stopped is carried on.
        """
        scan = self.scans.get(scan_id)
        inputs = self.scans.inputs(scan_id)
        if inputs is None:
            raise NoInputs(f"{scan.name} has no inputs yet; set them, or keep the defaults, first")
        if scan.fingerprint != order.readings_fingerprint:
            version = self.scans.version_numbers(scan_id).get(scan.fingerprint)
            raise ChangedSinceShown(f'the readings have been changed elsewhere since they were shown '
                                    f'(they are now version {version})')
        if inputs.fingerprint != order.inputs_fingerprint:
            raise ChangedSinceShown('the inputs have been changed elsewhere since they were shown')
        batch = self.assessing_in_batch(scan_id)
        if batch is not None:
            raise AssessedInBatch(f"{scan.name} is in {batch}'s run, which is still to assess it: "
                                  'follow it on the batch, or cancel that run first')

        pins = RunPins(readings_fingerprint=scan.fingerprint, inputs=inputs)
        job, created = self.jobs.store.create_unless_pending(RUN_JOB, scan_id, name=scan.name,
                                                             params=pins.model_dump(mode='json'))
        if created:
            return self._run(job, launching=True), True
        if self._going(job):
            if RunPins(**self.jobs.store.params(job.id)) != pins:
                raise AlreadyBeingAssessed(f'{scan.name} is being assessed already, with other readings or inputs; '
                                        'wait for it or cancel it first')
            return self._run(job), False
        # Left by an app that stopped: carry on with it if it assesses the same, else replace it
        if RunPins(**self.jobs.store.params(job.id)) == pins:
            return self._run(job, launching=True), True
        self.jobs.cancel(job.id)
        return self.start(scan_id, order)

    def latest(self, scan_id: str) -> Optional[SingleRun]:
        """The scan's newest run, in whatever state."""
        self.scans.get(scan_id)   # ScanNotFound for an unknown scan
        job = self.jobs.store.latest_with_key(RUN_JOB, scan_id)
        return self._run(job) if job else None

    def get(self, job_id: str) -> SingleRun:
        return self._run(self._job(job_id))

    def cancel(self, job_id: str) -> SingleRun:
        """Stop the run: at once if it hasn't started, else at its next window. Nothing is stored."""
        self._job(job_id)
        self.jobs.cancel(job_id)
        return self.get(job_id)

    def _job(self, job_id: str) -> Job:
        job = self.jobs.get(job_id)
        if job.kind != RUN_JOB:
            raise JobNotFound(job_id)
        return job

    def _going(self, job: Job) -> bool:
        """Some process is running it, or it was asked for moments ago and is about to be."""
        return (self.jobs.is_running_here(job.id) or is_live(job)
                or (job.state == 'queued' and _now() - job.created_at < STALE_AFTER))

    def _run(self, job: Job, launching: bool = False) -> SingleRun:
        """launching: the caller is about to launch it, so it is starting whatever its job says now."""
        item = self.jobs.items(job.id)[0]
        pins = RunPins(**self.jobs.store.params(job.id))
        fraction = stage = assessment_id = error = None
        stopping = False
        if item.state == 'done':
            state, assessment_id = 'done', item.result
        elif item.state == 'failed':
            state, error = 'failed', _reason(item.error)
        elif item.state == 'cancelled':
            state = 'cancelled'
        elif launching or self._going(job):
            progress = self.jobs.progress(job.id)
            state = 'running' if progress else 'starting'
            if progress:
                fraction, stage = progress[0].fraction, progress[0].stage
            stopping = self.jobs.is_stopping(job.id)
        else:
            state = 'interrupted'
        stopped = state not in ('starting', 'running')
        finished = (item.finished_at or job.finished_at) if stopped else None
        until = (finished or job.heartbeat_at or job.started_at or job.created_at) if stopped else _now()
        return SingleRun(
            job_id=job.id, scan_id=item.key, state=state, stopping=stopping, fraction=fraction, stage=stage,
            readings_version=self.scans.version_numbers(item.key).get(pins.readings_fingerprint),
            inputs_fingerprint=pins.inputs.fingerprint, created_at=job.created_at, finished_at=finished,
            # Done: how long the assessment itself took, not counting a wait while the app was stopped
            seconds=item.seconds if state == 'done' and item.seconds is not None
            else max(0.0, (until - job.created_at).total_seconds()),
            assessment_id=assessment_id, error=error)


def _reason(error: Optional[str]) -> str:
    """The message, not the traceback."""
    return (error or 'it stopped without saying why').splitlines()[0]


def _now() -> datetime:
    return datetime.now(timezone.utc)
