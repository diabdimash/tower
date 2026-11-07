# backend/domain/window_view.py
"""
One window of an assessment as its detail screen shows it (ADR 0003: the
detail is rebuilt on request, never stored): its results, the readings it
covers in thickness bands, its axial and circumferential profiles, and the
year-by-year tables, as the engine gives them.
"""

from typing import Dict, List, Optional

from pydantic import BaseModel, ConfigDict

from backend.domain.assessment import Scalar
from backend.domain.reading_view import BandCount
from backend.domain.remaining_life import RemainingLifeLevel


class Reading(BaseModel):
    model_config = ConfigDict(frozen=True)

    row: int      # within the window
    col: int
    mm: float


class WindowReadings(BaseModel):
    """
    The readings the window covers, from the readings version the assessment
    was made from, row by row along the scan (rows) and around it (columns).
    """
    model_config = ConfigDict(frozen=True)

    first_row: int                        # the scan row the window starts at, 0-based
    row_labels: List[str]                 # the scan's labels for the window's rows
    column_labels: List[str]
    axial_mm: List[float]                 # each row's position along the scan, as the engine reckons it (row x s)
    circumferential_mm: List[float]       # each column's position around the pipe (column x c)
    values: List[List[Optional[float]]]   # None: no reading
    classes: List[List[int]]              # each reading's class (engine/corrosion/bands.py), by the assessment's limits
    class_names: Dict[int, str]
    bands: List[BandCount]                # the window's valid readings in each thickness band
    thinnest: Optional[Reading]           # the thinnest valid reading: where the window's profiles cross


class SensitivityStudy(BaseModel):
    """A CF window's sensitivity study: the remaining life over a sweep of metal loss."""
    model_config = ConfigDict(frozen=True)

    critical_loss_mm: Optional[float]
    critical_remaining_life_years: Optional[float]
    max_stress_mpa: Optional[float]
    iterations: List[Dict[str, Scalar]]   # one row per iteration per year, as the engine gives them


class WindowView(BaseModel):
    model_config = ConfigDict(frozen=True)

    assessment_id: str
    check: str
    window_num: int
    window_count: int                     # of this check in the assessment
    position_mm: Optional[float]
    remaining_life_years: Optional[float]
    level: Optional[RemainingLifeLevel]
    values: Dict[str, Scalar]             # the window's results, as stored
    readings: WindowReadings
    axial_profile: List[Optional[float]]           # per row: the thinnest valid reading around the pipe
    circumferential_profile: List[Optional[float]]  # per column: the thinnest valid reading along the window
    tables: Dict[str, List[Dict[str, Scalar]]]     # the year-by-year tables, by the engine's names
    sensitivity: Optional[SensitivityStudy]
