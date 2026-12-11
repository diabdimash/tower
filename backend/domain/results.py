# backend/domain/results.py
"""
What an assessment's results screen shows: the headline answer per check
(and the CF sensitivity study when it was asked for), each check's remaining
life along the scan, and, when the assessment is stale, what has changed
since it was made.

How remaining life is judged is backend/domain/remaining_life.py's.
"""

from typing import Dict, List, Optional

from pydantic import BaseModel, ConfigDict

from backend.domain.assessment import AssessmentInputs, AssessmentState, Scalar
from backend.domain.remaining_life import RemainingLifeLevel, RemainingLifeLimits


class SensitivityAnswer(BaseModel):
    """The lowest critical remaining life in a CF check's sensitivity study, and where."""
    model_config = ConfigDict(frozen=True)

    remaining_life_years: Optional[float]
    level: Optional[RemainingLifeLevel]
    position_mm: Optional[float]


class CheckAnswer(BaseModel):
    """
    One check's part of the headline answer: its worst remaining life over the
    windows and the window it falls in (the first, on a tie), with that
    window's other results. A check that wasn't run has ran False and nothing
    else; one that ran over no windows has ran True and no remaining life.
    """
    model_config = ConfigDict(frozen=True)

    check: str
    ran: bool
    remaining_life_years: Optional[float] = None
    level: Optional[RemainingLifeLevel] = None
    position_mm: Optional[float] = None
    window_num: Optional[int] = None
    window_count: int = 0
    values: Dict[str, Scalar] = {}            # the governing window's results, as the engine gave them
    sensitivity: Optional[SensitivityAnswer] = None   # CF checks, when the study was asked for


class AlongScan(BaseModel):
    """One check's remaining life window by window, in window order (columns, to stay small)."""
    model_config = ConfigDict(frozen=True)

    check: str
    window_num: List[int]
    position_mm: List[Optional[float]]
    remaining_life_years: List[Optional[float]]
    level: List[Optional[RemainingLifeLevel]]
    # CF checks with the sensitivity study asked for: each window's critical remaining
    # life (None where a window has none, or was assessed before it was kept)
    sensitivity_years: Optional[List[Optional[float]]] = None


class InputChange(BaseModel):
    model_config = ConfigDict(frozen=True)

    key: str
    was: Scalar
    now: Scalar


class WhatChanged(BaseModel):
    """Why a stale assessment no longer describes its scan."""
    model_config = ConfigDict(frozen=True)

    readings_was_version: Optional[int]   # None: that version's number is not known
    readings_now_version: Optional[int]   # None when the readings haven't changed
    inputs: List[InputChange]             # the inputs whose values differ now, in the inputs' order
    inputs_cleared: bool                  # the scan has no inputs now


class Governing(BaseModel):
    """The check that sets the headline answer, as every lowest counts it (check_life), and its worst window."""
    model_config = ConfigDict(frozen=True)

    check: str
    remaining_life_years: float
    level: RemainingLifeLevel
    by_sensitivity: bool                  # a CF check answered by its sensitivity study
    window_num: Optional[int]             # the check's own worst window


class AssessmentResults(BaseModel):
    model_config = ConfigDict(frozen=True)

    state: AssessmentState
    engine_version_now: str               # this engine's version, to say what an older one's is older than
    scan_id: str
    seconds: float
    inputs: AssessmentInputs              # what it was made with
    limits: RemainingLifeLimits
    checks: List[CheckAnswer]             # every check, in CHECKS order
    governing: Optional[Governing]        # None when no check gave a remaining life
    along: List[AlongScan]                # each check that ran; none for an older assessment (windows_kept False)
    windows_kept: bool = True             # False: older than the scan's newest five, so only each check's worst window is kept
    derived: Dict[str, Scalar]            # values the engine calculated once for the scan: pressures, windowing, ...
    changed: Optional[WhatChanged]        # None unless the assessment is stale


def input_changes(was: AssessmentInputs, now: AssessmentInputs) -> List[InputChange]:
    old, new = was.model_dump(), now.model_dump()
    return [InputChange(key=k, was=old[k], now=new[k]) for k in old if old[k] != new[k]]
