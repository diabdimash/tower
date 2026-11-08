# backend/domain/batch_run.py
"""
A batch run (CONTEXT.md): assessing a batch's scans as single runs would,
one job item per scan. What each scan is assessed with is pinned when Assess
is pressed, so an edit made while the run goes makes that scan stale
afterwards but never changes its answer. One batch run goes at a time; others
queue behind it.
"""

from datetime import datetime
from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, ConfigDict

from backend.domain.single_run import RunPins

BATCH_RUN_JOB = 'batch_run'

BatchRunState = Literal['queued', 'running', 'done', 'cancelled', 'interrupted']


class BatchRunOrder(BaseModel):
    """Assess the scans that need it, or exactly those named (Assess selected)."""
    model_config = ConfigDict(frozen=True, extra='forbid')

    scan_ids: Optional[List[str]] = None


class BatchRunParams(BaseModel):
    """A batch run job's params: what was asked for, and each scan's pinned readings and inputs."""
    model_config = ConfigDict(frozen=True)

    batch_id: str
    chosen: bool                         # Assess selected
    reasons: Dict[str, int]              # scans taken, by why: not_assessed, stale, older_engine, failed, chosen
    left_out: Dict[str, List[str]]       # scan ids not taken, by why: no_inputs, being_assessed
    pins: Dict[str, RunPins]             # scan id -> what it is assessed with


class ScanProgress(BaseModel):
    model_config = ConfigDict(frozen=True)

    scan_id: str
    name: str
    fraction: Optional[float]
    stage: Optional[str]


class BatchRun(BaseModel):
    model_config = ConfigDict(frozen=True)

    job_id: str
    batch_id: str
    state: BatchRunState
    stopping: bool                       # cancel asked for; running scans stop at their next window
    chosen: bool
    reasons: Dict[str, int]
    left_out: Dict[str, List[str]]
    total: int
    done: int
    failed: int
    cancelled: int
    pending: int
    running: List[ScanProgress]
    created_at: datetime
    started_at: Optional[datetime]
    finished_at: Optional[datetime]
    seconds: float                       # since it started (or how long it took)
    eta_seconds: Optional[float]         # while running, from the scans done so far
    queued_behind: Optional[str]         # queued: the batch whose run goes first


class BatchRunStart(BaseModel):
    model_config = ConfigDict(frozen=True)

    run: BatchRun
    joined: bool                         # a run of this batch was going already; this is it


class FailedRun(BaseModel):
    """A scan's newest run, single or batch, that failed on it: with what, when, and why."""
    model_config = ConfigDict(frozen=True)

    job_id: str
    created_at: datetime
    readings_fingerprint: str
    inputs_fingerprint: str
    error: str
