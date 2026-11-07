# backend/services/v1_fatigue_comparison.py
"""
v1's fatigue results against v2 (M3 slice 7), the fatigue half of the re-run
with v2.

Each imported flaw's v1 result is compared with v2 on the inputs and stress
histogram choice it was made with: the flaw's up-to-date assessment when they
are the flaw's current ones, otherwise v2 run on them without storing
anything. v1 kept few fatigue results and each runs in seconds, so the
comparison is made when asked for rather than stored.
"""

import math
from pathlib import Path
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, ConfigDict

from backend.domain.v1_import import V1FatigueResult
from backend.services.fatigue import FatigueService
from backend.store.flaws import FlawStore
from backend.store.histogram_source import HistogramUnavailable, read_histogram
from backend.store.v1_imports import V1ImportStore
from engine import ENGINE_VERSION

HEADLINE = {   # v2 result -> v1's column
    'remaining_life_years': 'remaining_life_years',
    'failure_mode': 'failure_mode',
    'final_a_mm': 'final_a_mm',
    'final_2c_mm': 'final_2c_mm',
    'stable_a_mm': 'stable_a_mm',
    'stable_2c_mm': 'stable_2c_mm',
    'final_Lr': 'final_lr',
    'final_Kr': 'final_kr',
    'cycles_to_failure': 'cycles_to_failure',
}

RELATIVE_TOLERANCE = 1e-9


class FatigueDifference(BaseModel):
    model_config = ConfigDict(frozen=True)

    key: str
    v1: Any
    v2: Any


class V1FatigueComparison(BaseModel):
    model_config = ConfigDict(frozen=True)

    v1_result_id: str
    flaw_id: str
    flaw_name: str
    basis: Literal['current inputs', 'v1 inputs', 'not compared']
    not_compared_because: Optional[str] = None
    assessment_id: Optional[str] = None
    differences: List[FatigueDifference] = []

    @property
    def differs(self) -> bool:
        return bool(self.differences)


def fatigue_differences(v1: Dict[str, Any], v2: Dict[str, Any]) -> List[FatigueDifference]:
    differences = []
    for key, v1_key in HEADLINE.items():
        a, b = v1.get(v1_key), v2.get(key)
        if not _same(a, b):
            differences.append(FatigueDifference(key=key, v1=a, v2=b))
    return differences


def _same(a: Any, b: Any) -> bool:
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        if math.isnan(a) or math.isnan(b):
            return math.isnan(a) and math.isnan(b)
        return abs(a - b) <= RELATIVE_TOLERANCE * max(1.0, abs(a), abs(b))
    return a == b


class V1FatigueComparisonService:
    def __init__(self, flaws: FlawStore, fatigue: FatigueService, imports: V1ImportStore):
        self.flaws = flaws
        self.fatigue = fatigue
        self.imports = imports

    def compare_flaw(self, flaw_id: str) -> List[V1FatigueComparison]:
        """
        Compare the flaw's v1 result with v2. On its current inputs this
        assesses the flaw (and stores that) unless an up-to-date assessment exists.
        """
        flaw = self.flaws.get(flaw_id)
        comparisons = []
        for v1 in self.imports.fatigue_results(flaw_id):
            base = dict(v1_result_id=v1.id, flaw_id=flaw_id, flaw_name=flaw.name)
            if v1.inputs is None:
                comparisons.append(V1FatigueComparison(**base, basis='not compared',
                                                       not_compared_because='v2 does not accept its inputs'))
                continue
            same_histogram = flaw.histogram is not None and _same_choice(flaw.histogram, v1)
            if same_histogram and v1.inputs == self.flaws.inputs(flaw_id):
                assessment = self.fatigue.latest(flaw_id)
                if (assessment is None or self.fatigue.is_stale(assessment)
                        or self.fatigue.made_by_older_engine(assessment)):
                    assessment = self.fatigue.assess(flaw_id)
                comparisons.append(V1FatigueComparison(
                    **base, basis='current inputs', assessment_id=assessment.id,
                    differences=fatigue_differences(v1.results, assessment.results)))
                continue
            try:
                data = (self.flaws.histogram_data(flaw.histogram.fingerprint) if same_histogram else
                        read_histogram(Path(v1.histogram.source or ''), v1.histogram.water_depth_ft, v1.histogram.zone))
            except HistogramUnavailable as e:
                comparisons.append(V1FatigueComparison(**base, basis='not compared',
                                                       not_compared_because=f'its stress histogram: {e}'))
                continue
            v2 = self.fatigue.evaluate(v1.inputs, data, v1.histogram.water_depth_ft, v1.histogram.zone)
            comparisons.append(V1FatigueComparison(**base, basis='v1 inputs',
                                                   differences=fatigue_differences(v1.results, v2)))
        return comparisons

    def report(self) -> Dict[str, Any]:
        """Every imported flaw's v1 result against v2, and a count of what differs."""
        comparisons = [c for flaw_id in self.imports.flaw_ids() for c in self.compare_flaw(flaw_id)]
        by_key: Dict[str, int] = {}
        for c in comparisons:
            for d in c.differences:
                by_key[d.key] = by_key.get(d.key, 0) + 1
        compared = [c for c in comparisons if c.basis != 'not compared']
        return {
            'engine_version': ENGINE_VERSION,
            'v1_results': len(comparisons),
            'compared': len(compared),
            'on_current_inputs': sum(c.basis == 'current inputs' for c in comparisons),
            'on_v1_inputs': sum(c.basis == 'v1 inputs' for c in comparisons),
            'identical': sum(not c.differs for c in compared),
            'differ': sum(c.differs for c in compared),
            'not_compared': {c.flaw_name: c.not_compared_because for c in comparisons if c.basis == 'not compared'},
            'differences_by_key': by_key,
            'comparisons': comparisons,
        }


def _same_choice(histogram, v1: V1FatigueResult) -> bool:
    return (v1.histogram.source is not None and Path(histogram.source) == Path(v1.histogram.source)
            and float(histogram.water_depth_ft) == float(v1.histogram.water_depth_ft)
            and histogram.zone == v1.histogram.zone)
