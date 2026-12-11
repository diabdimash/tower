# backend/domain/home.py
"""
Home: how each module stands, as its batches do. Corrosion
counts each batch's scans as a batch's summary does; fatigue counts each
flaw batch's flaws the same way, by the same remaining life levels.
"""

from typing import List, Optional

from pydantic import BaseModel, ConfigDict

from backend.domain.batch_view import BatchSummary
from backend.domain.flaw_batch import FlawBatch
from backend.domain.flaw_view import FlawRow, FlawState
from backend.domain.remaining_life import RemainingLifeLevel, RemainingLifeLimits

# Flaw states that an assessment would bring up to date (a flaw not ready can't be assessed)
FLAWS_NEEDING_ASSESSMENT = ('stale', 'older_engine', 'never')


class CorrosionGroup(BaseModel):
    """A batch's scans, or the scans in no batch (id None)."""
    model_config = ConfigDict(frozen=True)

    id: Optional[str]
    name: str
    summary: BatchSummary


class FlawLowest(BaseModel):
    model_config = ConfigDict(frozen=True)

    flaw_id: str
    name: str
    remaining_life_years: float
    level: Optional[RemainingLifeLevel]
    failure_mode: Optional[str]
    state: FlawState


class FlawSummary(BaseModel):
    """How flaws stand: each flaw with an answer counted by its level, then by state, and the lowest."""
    model_config = ConfigDict(frozen=True)

    flaws: int
    red: int
    amber: int
    ok: int
    stale: int
    older_engine: int
    never: int
    not_ready: int
    needs_assessing: int               # stale + older engine + never assessed
    lowest: Optional[FlawLowest]


class FatigueGroup(BaseModel):
    """A flaw batch's flaws, or the flaws in no flaw batch (id None)."""
    model_config = ConfigDict(frozen=True)

    id: Optional[str]
    name: str
    summary: FlawSummary


class ModuleCorrosion(BaseModel):
    model_config = ConfigDict(frozen=True)

    summary: BatchSummary
    groups: List[CorrosionGroup]       # batches holding scans, newest first, then the scans in none
    empty_batches: int


class ModuleFatigue(BaseModel):
    model_config = ConfigDict(frozen=True)

    summary: FlawSummary
    groups: List[FatigueGroup]         # flaw batches holding flaws, newest first, then the flaws in none
    empty_batches: int


class Home(BaseModel):
    model_config = ConfigDict(frozen=True)

    limits: RemainingLifeLimits
    corrosion: ModuleCorrosion
    fatigue: ModuleFatigue


class SidebarBatch(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    name: str
    n: int   # its scans or flaws


class Sidebar(BaseModel):
    """What the sidebar shows: counts, and every batch's name for the pinned ones. Read on each move, so kept small."""
    model_config = ConfigDict(frozen=True)

    loose_scans: int   # scans in no batch, as the Scans screen lists them
    batches: List[SidebarBatch]
    loose_flaws: int
    flaw_batches: List[SidebarBatch]


class FlawGroup(BaseModel):
    """A flaw batch's flaws in its own order, or the flaws in no flaw batch (batch None) newest first."""
    model_config = ConfigDict(frozen=True)

    batch: Optional[FlawBatch]
    summary: FlawSummary
    rows: List[FlawRow]


class FlawsOverview(BaseModel):
    """Every flaw, grouped as the flaw list shows them (M9 slice 7): flaw batches holding flaws newest first, then the rest."""
    model_config = ConfigDict(frozen=True)

    limits: RemainingLifeLimits
    groups: List[FlawGroup]
    empty_batches: int
