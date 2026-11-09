# backend/services/fatigue_runs.py
"""
Fatigue runs: a flaw assessed from its screen, as a one-item job of kind
'fatigue_run' (backend/jobs/fatigue_run.py), as a corrosion single run is
(services/single_runs.py). A run assesses the inputs and histogram that were
shown when it was asked for, not whatever they are by the time it runs, and a
flaw has at most one run going at a time.
"""

from datetime import datetime, timezone
from typing import Callable, Optional, Tuple

from backend.domain.fatigue_assessment import FlawInputs
from backend.domain.flaw_view import FatigueAssessOrder, FatigueRun
from backend.domain.job import Job
from backend.jobs.runner import JobRunner
from backend.services.fatigue import NoHistogram, NoInputs
from backend.services.single_runs import AlreadyBeingAssessed, ChangedSinceShown, _reason
from backend.store.flaws import FlawStore
from backend.store.jobs import STALE_AFTER, JobNotFound, is_live

FATIGUE_RUN_JOB = 'fatigue_run'


class FatigueRunService:
    def __init__(self, flaws: FlawStore, jobs: JobRunner):
        self.flaws = flaws
        self.jobs = jobs
        self.assessing_in_batch: Callable[[str], bool] = lambda flaw_id: False   # set by the wiring

    def start(self, flaw_id: str, order: FatigueAssessOrder) -> Tuple[FatigueRun, bool]:
        """
        Ask for the flaw to be assessed as shown, and whether the caller must
        launch the job. A run of the same already going is joined; one left by
        an app that stopped is carried on.
        """
        flaw = self.flaws.get(flaw_id)
        inputs = self.flaws.inputs(flaw_id)
        if inputs is None:
            raise NoInputs(f'{flaw.name} has no inputs yet; set them, or keep the defaults, first')
        if flaw.histogram is None:
            raise NoHistogram(f'{flaw.name} has no stress histogram; choose one first')
        if inputs.fingerprint != order.inputs_fingerprint:
            raise ChangedSinceShown('the inputs have been changed elsewhere since they were shown')
        if flaw.histogram.fingerprint != order.histogram_fingerprint:
            raise ChangedSinceShown('the stress histogram has been changed elsewhere since it was shown')
        if self.assessing_in_batch(flaw_id):
            raise AlreadyBeingAssessed(f"{flaw.name} is still to be assessed by its flaw batch's run; "
                                       'wait for it or cancel it first')

        pins = {'inputs': inputs.model_dump(mode='json'), 'histogram': flaw.histogram.model_dump(mode='json')}
        job, created = self.jobs.store.create_unless_pending(FATIGUE_RUN_JOB, flaw_id, name=flaw.name, params=pins)
        if created:
            return self._run(job, launching=True), True
        same = self._pins(job.id) == (inputs.fingerprint, flaw.histogram.fingerprint)
        if self._going(job):
            if not same:
                raise AlreadyBeingAssessed(f'{flaw.name} is being assessed already, with other inputs or another '
                                           'histogram; wait for it or cancel it first')
            return self._run(job), False
        if same:   # left by an app that stopped: carry on with it
            return self._run(job, launching=True), True
        self.jobs.cancel(job.id)
        return self.start(flaw_id, order)

    def busy(self, flaw_id: str) -> bool:
        """A run of the flaw is going now."""
        job = self.jobs.store.latest_with_key(FATIGUE_RUN_JOB, flaw_id)
        return job is not None and self._run(job).state in ('starting', 'running')

    def latest(self, flaw_id: str) -> Optional[FatigueRun]:
        self.flaws.get(flaw_id)
        job = self.jobs.store.latest_with_key(FATIGUE_RUN_JOB, flaw_id)
        return self._run(job) if job else None

    def get(self, job_id: str) -> FatigueRun:
        return self._run(self._job(job_id))

    def cancel(self, job_id: str) -> FatigueRun:
        """Stop the run: at once if it hasn't started, else at its next report. Nothing is stored."""
        self._job(job_id)
        self.jobs.cancel(job_id)
        return self.get(job_id)

    def _job(self, job_id: str) -> Job:
        job = self.jobs.get(job_id)
        if job.kind != FATIGUE_RUN_JOB:
            raise JobNotFound(job_id)
        return job

    def _pins(self, job_id: str) -> Tuple[str, str]:
        params = self.jobs.store.params(job_id)
        return FlawInputs(**params['inputs']).fingerprint, params['histogram']['fingerprint']

    def _going(self, job: Job) -> bool:
        return (self.jobs.is_running_here(job.id) or is_live(job)
                or (job.state == 'queued' and _now() - job.created_at < STALE_AFTER))

    def _run(self, job: Job, launching: bool = False) -> FatigueRun:
        item = self.jobs.items(job.id)[0]
        inputs_fp, histogram_fp = self._pins(job.id)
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
        return FatigueRun(
            job_id=job.id, flaw_id=item.key, state=state, stopping=stopping, fraction=fraction, stage=stage,
            inputs_fingerprint=inputs_fp, histogram_fingerprint=histogram_fp, created_at=job.created_at,
            finished_at=finished,
            seconds=item.seconds if state == 'done' and item.seconds is not None
            else max(0.0, (until - job.created_at).total_seconds()),
            assessment_id=assessment_id, error=error)


def _now() -> datetime:
    return datetime.now(timezone.utc)
