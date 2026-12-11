# backend/services/fatigue_runs.py
"""
Fatigue runs: a flaw assessed from its screen, as a one-item job of kind
'fatigue_run' (backend/jobs/fatigue_run.py), as a corrosion single run is
(services/single_runs.py). A run assesses the inputs and histogram that were
shown when it was asked for, not whatever they are by the time it runs, and a
flaw has at most one run going at a time.
"""

from typing import Callable, Optional, Tuple

from backend.domain.fatigue_assessment import FlawInputs
from backend.domain.flaw_view import FatigueAssessOrder, FatigueRun
from backend.domain.job import Job
from backend.jobs.runner import JobRunner
from backend.jobs.runs import RunTracker
from backend.services.fatigue import NoHistogram, NoInputs
from backend.services.single_runs import AlreadyBeingAssessed, ChangedSinceShown
from backend.store.flaws import FlawStore

FATIGUE_RUN_JOB = 'fatigue_run'


class FatigueRunService:
    def __init__(self, flaws: FlawStore, jobs: JobRunner):
        self.flaws = flaws
        self.jobs = jobs
        self.runs = RunTracker(jobs, FATIGUE_RUN_JOB)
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
        if self.runs.going(job):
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
        return self._run(self.runs.job(job_id))

    def cancel(self, job_id: str) -> FatigueRun:
        """Stop the run: at once if it hasn't started, else at its next report. Nothing is stored."""
        self.runs.cancel(job_id)
        return self.get(job_id)

    def _pins(self, job_id: str) -> Tuple[str, str]:
        params = self.jobs.store.params(job_id)
        return FlawInputs(**params['inputs']).fingerprint, params['histogram']['fingerprint']

    def _run(self, job: Job, launching: bool = False) -> FatigueRun:
        inputs_fp, histogram_fp = self._pins(job.id)
        at = self.runs.single(job, launching)
        return FatigueRun(
            job_id=job.id, flaw_id=self.jobs.items(job.id)[0].key, state=at.state, stopping=at.stopping,
            fraction=at.fraction, stage=at.stage, inputs_fingerprint=inputs_fp, histogram_fingerprint=histogram_fp,
            created_at=job.created_at, finished_at=at.finished_at, seconds=at.seconds,
            assessment_id=at.result, error=at.error)
