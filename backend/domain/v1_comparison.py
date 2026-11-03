# backend/domain/v1_comparison.py
"""
Comparing v1's headline answers with v2's (M3 slice 6).

A scan's headline answer is each check's minimum remaining life, plus the
circumferential flaw sensitivity values when they were run. A v1 result is
compared with v2 on the inputs that v1 result was made with, so a
difference is the engine's, never a change of inputs.
"""

import math
from datetime import datetime
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, ConfigDict

HEADLINE = {   # remaining life (years) -> where it is (mm)
    'min_rl_collapse_years': 'min_rl_collapse_pos_mm',
    'min_rl_burst_years': 'min_rl_burst_pos_mm',
    'min_rl_cf_bottom_years': 'min_rl_cf_bottom_pos_mm',
    'min_rl_cf_top_years': 'min_rl_cf_top_pos_mm',
    'min_rl_cf_bottom_sens_years': 'min_rl_cf_bottom_sens_pos_mm',
    'min_rl_cf_top_sens_years': 'min_rl_cf_top_sens_pos_mm',
}

TOLERANCE_YEARS = 1e-6

Basis = Literal['current inputs', 'v1 inputs', 'not compared']


class Difference(BaseModel):
    model_config = ConfigDict(frozen=True)

    key: str
    v1_years: Optional[float]
    v2_years: Optional[float]
    v1_position_mm: Optional[float]
    v2_position_mm: Optional[float]


class V1Comparison(BaseModel):
    model_config = ConfigDict(frozen=True)

    v1_result_id: str
    scan_id: str
    engine_version: str
    compared_at: datetime
    basis: Basis                       # what v2 was run with: the scan's stored assessment, or v1's inputs
    not_compared_because: Optional[str] = None
    assessment_id: Optional[str] = None
    v1_c_mm: Optional[float] = None    # circumferential spacing v1 used, when it recorded one
    v2_c_mm: Optional[float] = None
    differences: List[Difference] = []

    @property
    def differs(self) -> bool:
        return bool(self.differences)


def _number(value: Any) -> Optional[float]:
    if value is None or isinstance(value, bool):
        return None
    value = float(value)
    return None if math.isnan(value) else value


def headline_differences(v1: Dict[str, Any], v2: Dict[str, Any]) -> List[Difference]:
    """Checks whose minimum remaining life differs. A value only one side computed counts as a difference."""
    differences = []
    for key, position in HEADLINE.items():
        a, b = _number(v1.get(key)), _number(v2.get(key))
        same = (a is None and b is None) or (a is not None and b is not None and abs(a - b) <= TOLERANCE_YEARS)
        if not same:
            differences.append(Difference(key=key, v1_years=a, v2_years=b, v1_position_mm=_number(v1.get(position)),
                                          v2_position_mm=_number(v2.get(position))))
    return differences


class ComparisonReport(BaseModel):
    """Every v1 result shown to users, against v2."""
    model_config = ConfigDict(frozen=True)

    engine_version: str
    v1_results: int
    compared: int
    on_current_inputs: int
    on_v1_inputs: int
    identical: int
    differ: int
    not_compared: Dict[str, int]       # reason -> count
    differences_by_check: Dict[str, int]
    rows: List[Dict[str, Any]]         # one per differing check: scan, batch, values, c
