# backend/domain/reading_view.py
"""
How a scan's readings stand against reading limits: which are valid, which
are excluded and why, and how the valid ones fall into thickness bands
(engine/corrosion/bands.py). What the grid colours by and reports show.
"""

from typing import Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field

from backend.domain.assessment import AssessmentInputs


class ReadingLimits(BaseModel):
    """The inputs that decide which readings are valid; the same fields as AssessmentInputs."""
    model_config = ConfigDict(frozen=True, extra='forbid')

    nominal_wall_in: Optional[float] = Field(None, gt=0)          # None: no nominal, so no bands or upper limit
    minimum_real_value_mm: Optional[float] = Field(None, ge=0)    # None or 0: no minimum
    upper_reading_limit: float = Field(1.2, gt=0)

    @classmethod
    def of(cls, inputs: Optional[AssessmentInputs]) -> 'ReadingLimits':
        if inputs is None:
            return cls()
        return cls(nominal_wall_in=inputs.nominal_wall_in, minimum_real_value_mm=inputs.minimum_real_value_mm,
                   upper_reading_limit=inputs.upper_reading_limit)


class BandCount(BaseModel):
    model_config = ConfigDict(frozen=True)

    code: int                     # the reading class code the grid colours by
    name: str
    low_pct: float                # share of nominal, %
    high_pct: float
    low_mm: Optional[float]       # for this nominal; None without one
    high_mm: Optional[float]
    count: int


class ExcludedCounts(BaseModel):
    model_config = ConfigDict(frozen=True)

    no_reading: int               # missing, or 0
    negative: int
    above_limit: int              # above the Upper Reading Limit x nominal
    below_min_real: int


class ReadingSummary(BaseModel):
    model_config = ConfigDict(frozen=True)

    limits: ReadingLimits
    limits_are_the_scans: bool    # False when other limits were asked for (a preview; nothing is saved)
    nominal_mm: Optional[float]
    upper_limit_mm: Optional[float]
    total: int
    valid: int
    valid_pct: float
    low_valid_share: bool         # under the engine's low-cleanliness threshold (50%): treat the scan with care
    excluded: ExcludedCounts
    bands: List[BandCount]
    unbanded: int                 # valid but not banded: no nominal, or above the top band
    valid_min_mm: Optional[float]
    valid_max_mm: Optional[float]
    valid_mean_mm: Optional[float]
    class_names: Dict[int, str]   # every reading class code, named (codes 1-3 are the excluded readings)
