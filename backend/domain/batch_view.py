# backend/domain/batch_view.py
"""
What the batch screen shows: one row per scan in the batch's
order with its state, each check's answer and its inputs; a summary of how
the batch's answers fall against the remaining life levels; and, on request,
each scan's valid readings. Levels and states are calculated here, never in
the screen.
"""

from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict

from backend.domain.assessment import AssessmentInputs, AssessmentState
from backend.domain.batch import Batch
from backend.domain.reading_view import ReadingSummary
from backend.domain.remaining_life import RemainingLifeLevel, RemainingLifeLimits
from backend.domain.scan import Compression, Scan
from backend.domain.scan_inputs import PresetName

# What a scan's answer is now. Those but up_to_date and no_inputs need assessing.
ScanState = Literal['up_to_date', 'stale', 'older_engine', 'failed', 'not_assessed', 'no_inputs']
NEEDS_ASSESSING = ('stale', 'older_engine', 'failed', 'not_assessed')


class CheckCell(BaseModel):
    """One check's lowest remaining life in the scan's newest assessment."""
    model_config = ConfigDict(frozen=True)

    check: str
    ran: bool
    remaining_life_years: Optional[float] = None
    level: Optional[RemainingLifeLevel] = None
    sensitivity_years: Optional[float] = None          # CF checks with the sensitivity study asked for
    sensitivity_level: Optional[RemainingLifeLevel] = None
    # As every lowest counts it (check_life): the sensitivity answer where there is one, else its own
    life_years: Optional[float] = None
    life_level: Optional[RemainingLifeLevel] = None
    by_sensitivity: bool = False


class BatchRow(BaseModel):
    model_config = ConfigDict(frozen=True)

    position: int                      # 1-based, in the batch's order
    scan: Scan
    state: ScanState
    assessment: Optional[AssessmentState]   # its newest, if any: whether the readings changed since, and from which version
    changed_inputs: List[str]          # stale: the inputs whose values differ now, in the inputs' order
    inputs_cleared: bool               # stale: the scan has no inputs now
    failure: Optional[str]             # failed: why its last run failed
    checks: List[CheckCell]            # every check in CHECKS order; empty without an assessment
    lowest_remaining_life_years: Optional[float]
    lowest_level: Optional[RemainingLifeLevel]
    lowest_check: Optional[str] = None  # the check that sets it
    inputs: Optional[AssessmentInputs]  # current
    preset: Optional[PresetName]
    changed_from_preset: List[str]
    compressed: Optional[Compression] = None   # its readings were compressed (its newest compress)


class Lowest(BaseModel):
    model_config = ConfigDict(frozen=True)

    scan_id: str
    name: str
    remaining_life_years: float
    level: Optional[RemainingLifeLevel]
    state: ScanState


class BatchSummary(BaseModel):
    """
    How the batch's scans stand: each scan with an answer (its newest
    assessment, stale or not) counted by the level of its lowest remaining
    life; then the scans whose answer is stale, by an older engine or failed,
    and those with no answer.
    """
    model_config = ConfigDict(frozen=True)

    scans: int
    red: int
    amber: int
    ok: int
    stale: int
    older_engine: int
    failed: int
    not_assessed: int
    no_inputs: int
    needs_assessing: int               # stale + older engine + failed + not assessed
    lowest: Optional[Lowest]           # the batch's lowest remaining life, over scans with an answer


class BatchOverview(BaseModel):
    model_config = ConfigDict(frozen=True)

    batch: Batch
    engine_version_now: str            # what an older engine's answer is older than
    limits: RemainingLifeLimits
    rows: List[BatchRow]
    summary: BatchSummary


class ScanGroup(BaseModel):
    """A batch's scans in its order, or the scans in no batch (batch None), newest first."""
    model_config = ConfigDict(frozen=True)

    batch: Optional[Batch]
    rows: List[BatchRow]
    summary: BatchSummary


class ScansOverview(BaseModel):
    """Every scan, grouped by batch: batches holding scans newest first, then the scans in none (M9 slice 3)."""
    model_config = ConfigDict(frozen=True)

    engine_version_now: str
    limits: RemainingLifeLimits
    groups: List[ScanGroup]
    empty_batches: int

class ScanQuality(BaseModel):
    model_config = ConfigDict(frozen=True)

    scan_id: str
    summary: ReadingSummary
