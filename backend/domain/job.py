# backend/domain/job.py
"""
Jobs: long work split into items that each succeed or fail on their own.

A batch of assessments is a job whose items are scan ids; imports and
exports are jobs too. Items run in worker processes and are recorded as
each one finishes, so a crash loses only the items that were running.
"""

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict

JobState = Literal['queued', 'running', 'finished', 'cancelled']
ItemState = Literal['pending', 'done', 'failed', 'cancelled']


class JobItem(BaseModel):
    model_config = ConfigDict(frozen=True)

    position: int
    key: str                       # what the item works on, e.g. a scan id
    state: ItemState
    attempts: int
    result: Optional[str] = None   # e.g. the assessment id
    error: Optional[str] = None
    seconds: Optional[float] = None
    peak_mb: Optional[float] = None   # the worker's peak memory so far, when it finished this item
    finished_at: Optional[datetime] = None


class Job(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    kind: str
    name: Optional[str]
    state: JobState
    created_at: datetime
    started_at: Optional[datetime]
    finished_at: Optional[datetime]
    heartbeat_at: Optional[datetime]
    runner_pid: Optional[int]   # the process running it, while it runs
    total: int
    pending: int
    done: int
    failed: int
    cancelled: int


class ItemProgress(BaseModel):
    """How far a running item has got, as its task last reported it."""
    model_config = ConfigDict(frozen=True)

    key: str
    fraction: float    # 0..1
    stage: str         # e.g. "Burst: window 12 of 38"


class JobEvent(BaseModel):
    """Sent as a job starts, as each item finishes, and as the job stops."""
    model_config = ConfigDict(frozen=True)

    type: Literal['started', 'item', 'stopped']
    job: Job
    item: Optional[JobItem] = None
    workers: int
    elapsed_seconds: float
    eta_seconds: Optional[float] = None


class JobSubject(BaseModel):
    """What a job was about, so it can be opened: a batch, a flaw batch, a scan or a flaw."""
    model_config = ConfigDict(frozen=True)

    kind: Literal['batch', 'flaw_batch', 'scan', 'flaw']
    id: str


class JobActivity(BaseModel):
    """A job as Home lists it: 'stopped' when it was running in a process that has since stopped."""
    model_config = ConfigDict(frozen=True)

    id: str
    kind: str
    name: Optional[str]
    state: Literal['queued', 'running', 'finished', 'cancelled', 'stopped']
    created_at: datetime
    finished_at: Optional[datetime]
    total: int
    done: int
    failed: int
    cancelled: int
    about: Optional[JobSubject] = None
