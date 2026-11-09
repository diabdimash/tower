# backend/domain/flaw_batch_run.py
"""
A flaw batch run (M8): assessing a flaw batch's flaws as their screens would,
one job item per flaw, as a corrosion batch run does (domain/batch_run.py).
Each flaw's inputs and stress histogram are pinned when Assess is pressed, so
an edit made while the run goes makes that flaw stale afterwards but never
changes its answer. One flaw batch run goes at a time; others queue behind it.
"""

from datetime import datetime
from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, ConfigDict

from backend.domain.fatigue_assessment import FlawInputs
from backend.domain.flaw import StressHistogram

FLAW_BATCH_RUN_JOB = 'flaw_batch_run'

FlawBatchRunState = Literal['queued', 'running', 'done', 'cancelled', 'interrupted']


class FlawBatchRunOrder(BaseModel):
    """Assess the flaws that need it, or exactly those named (Assess selected)."""
    model_config = ConfigDict(frozen=True, extra='forbid')

    flaw_ids: Optional[List[str]] = None


class FlawRunPins(BaseModel):
    """What one flaw of a run is assessed with."""
    model_config = ConfigDict(frozen=True)

    inputs: FlawInputs
    histogram: StressHistogram


class FlawBatchRunParams(BaseModel):
    """A flaw batch run job's params: what was asked for, and each flaw's pinned inputs and histogram."""
    model_config = ConfigDict(frozen=True)

    batch_id: str
    chosen: bool                         # Assess selected
    reasons: Dict[str, int]              # flaws taken, by why: never, stale, older_engine, chosen
    left_out: Dict[str, List[str]]       # flaw ids not taken, by why: not_ready, being_assessed
    pins: Dict[str, FlawRunPins]         # flaw id -> what it is assessed with


class FlawProgress(BaseModel):
    model_config = ConfigDict(frozen=True)

    flaw_id: str
    name: str
    fraction: Optional[float]
    stage: Optional[str]


class FlawRunFailure(BaseModel):
    """A flaw the run couldn't assess, and why."""
    model_config = ConfigDict(frozen=True)

    flaw_id: str
    name: str
    error: str


class FlawBatchRun(BaseModel):
    model_config = ConfigDict(frozen=True)

    job_id: str
    batch_id: str
    state: FlawBatchRunState
    stopping: bool                       # cancel asked for; flaws not started aren't
    chosen: bool
    reasons: Dict[str, int]
    left_out: Dict[str, List[str]]
    total: int
    done: int
    failed: int
    cancelled: int
    pending: int
    running: List[FlawProgress]
    failures: List[FlawRunFailure]
    created_at: datetime
    started_at: Optional[datetime]
    finished_at: Optional[datetime]
    seconds: float                       # since it started (or how long it took)
    eta_seconds: Optional[float]         # while running, from the flaws done so far
    queued_behind: Optional[str]         # queued: the flaw batch whose run goes first


class FlawBatchRunStart(BaseModel):
    model_config = ConfigDict(frozen=True)

    run: FlawBatchRun
    joined: bool                         # a run of this flaw batch was going already; this is it
