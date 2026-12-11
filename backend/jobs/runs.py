# backend/jobs/runs.py
"""
How a run stands, for every kind of run: a single run (one item: a scan or a flaw assessed from its
screen) and a batch run (one item per scan or flaw, through the shared lane). Each run service keeps
its own plan and its own model; states, timings and failure messages are described the same way here.
"""

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Callable, Iterable, Optional

from backend.domain.job import Job
from backend.jobs.lane import Lane
from backend.jobs.runner import JobRunner
from backend.store.jobs import STALE_AFTER, JobNotFound, is_live

NO_REASON = 'it stopped without saying why'


def reason(error: Optional[str]) -> str:
    """A failed item's first line, exception name kept ("ScanNotFound: ..."); never the traceback."""
    return (error or NO_REASON).splitlines()[0]


def message(error: Optional[str]) -> str:
    """A failed item's first line without the exception name, for messages read as sentences."""
    first = reason(error)
    name, _, rest = first.partition(': ')
    return rest if rest and name.isidentifier() else first


def now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass(frozen=True)
class SingleState:
    state: str                       # starting, running, done, failed, cancelled, interrupted
    stopping: bool
    fraction: Optional[float]
    stage: Optional[str]
    result: Optional[str]            # the item's result (an assessment id) once done
    error: Optional[str]
    finished_at: Optional[datetime]
    seconds: float


@dataclass(frozen=True)
class BatchState:
    state: str                       # queued, running, done, cancelled, interrupted
    stopping: bool
    seconds: float
    eta_seconds: Optional[float]
    queued_behind: Optional[str]     # the run ahead of it in the lane, by name
    finished_at: Optional[datetime]


class RunTracker:
    """The runs of one job kind: found by id, cancelled, and described."""

    def __init__(self, jobs: JobRunner, kind: str, lane: Optional[Callable[[], Lane]] = None,
                 lane_kinds: Iterable[str] = ()):
        self.jobs = jobs
        self.kind = kind
        self._lane = lane   # read when needed: the owning service's lane, which a test may swap
        self.lane_kinds = tuple(lane_kinds) or (kind,)   # every kind of run sharing the lane, for "queued behind"

    @property
    def lane(self) -> Optional[Lane]:
        return self._lane() if self._lane else None

    def job(self, job_id: str) -> Job:
        """The job, if it is a run of this kind; JobNotFound otherwise."""
        job = self.jobs.get(job_id)
        if job.kind != self.kind:
            raise JobNotFound(job_id)
        return job

    def cancel(self, job_id: str) -> None:
        self.job(job_id)
        self.jobs.cancel(job_id)

    # ---- one item

    def going(self, job: Job) -> bool:
        """Some process is running it, or it was asked for moments ago and is about to be."""
        return (self.jobs.is_running_here(job.id) or is_live(job)
                or (job.state == 'queued' and now() - job.created_at < STALE_AFTER))

    def single(self, job: Job, launching: bool = False) -> SingleState:
        """launching: the caller is about to launch it, so it is starting whatever its job says now."""
        item = self.jobs.items(job.id)[0]
        fraction = stage = result = error = None
        stopping = False
        if item.state == 'done':
            state, result = 'done', item.result
        elif item.state == 'failed':
            state, error = 'failed', reason(item.error)
        elif item.state == 'cancelled':
            state = 'cancelled'
        elif launching or self.going(job):
            progress = self.jobs.progress(job.id)
            state = 'running' if progress else 'starting'
            if progress:
                fraction, stage = progress[0].fraction, progress[0].stage
            stopping = self.jobs.is_stopping(job.id)
        else:
            state = 'interrupted'
        stopped = state not in ('starting', 'running')
        finished = (item.finished_at or job.finished_at) if stopped else None
        until = (finished or job.heartbeat_at or job.started_at or job.created_at) if stopped else now()
        # Done: how long the assessment itself took, not counting a wait while the app was stopped
        seconds = (item.seconds if state == 'done' and item.seconds is not None
                   else max(0.0, (until - job.created_at).total_seconds()))
        return SingleState(state=state, stopping=stopping, fraction=fraction, stage=stage, result=result,
                           error=error, finished_at=finished, seconds=seconds)

    # ---- many items, through the lane

    def batch_state(self, job: Job) -> str:
        if job.state == 'finished' or (job.pending == 0 and job.state != 'running'):
            return 'done' if job.cancelled == 0 else 'cancelled'
        if job.state == 'cancelled':
            return 'cancelled'
        lane = self.lane
        if self.jobs.is_running_here(job.id) or (lane and lane.current() == job.id) or is_live(job):
            return 'running'
        if lane and job.id in lane.waiting():
            return 'queued'
        return 'interrupted'

    def going_batch(self, job: Job) -> bool:
        return self.batch_state(job) in ('queued', 'running')

    def batch(self, job: Job) -> BatchState:
        state = self.batch_state(job)
        until = job.finished_at if state not in ('running', 'queued') and job.finished_at else now()
        seconds = max(0.0, (until - job.started_at).total_seconds()) if job.started_at else 0.0
        finished = job.done + job.failed
        eta = seconds / finished * job.pending if state == 'running' and finished and job.pending else None
        behind = None
        if state == 'queued':
            ahead = sorted((j for kind in self.lane_kinds for j in self.jobs.store.by_kind(kind, ('queued', 'running'))
                            if j.created_at < job.created_at and self.going_batch(j)),
                           key=lambda j: j.created_at)
            behind = ahead[0].name if ahead else None
        return BatchState(state=state, stopping=self.jobs.is_stopping(job.id), seconds=seconds, eta_seconds=eta,
                          queued_behind=behind,
                          finished_at=job.finished_at if state in ('done', 'cancelled') else None)
