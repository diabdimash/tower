# backend/services/fatigue.py
"""
Fatigue assessments of flaws (ADR 0003).

A flaw is assessed with its current inputs against its captured stress
histogram, and the assessment is stored with its single-value results, the
engine version, the inputs' fingerprint and the histogram it used. The crack
growth history behind a result is recomputed on request and checked against
the stored results.
"""

import dataclasses
import json
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, Optional

from backend.domain.fatigue_assessment import FatigueAssessment, FlawInputs
from backend.domain.flaw import HistogramData, StressHistogram
from backend.store.assessments import plain
from backend.store.fatigue_assessments import FatigueAssessmentStore
from backend.store.flaws import FlawStore
from backend.store.histogram_source import read_histogram
from engine import ENGINE_VERSION
from engine.fatigue.assessment import assess as engine_assess

# Kept with the inputs (paris_law), or about the run rather than the flaw
NOT_RESULTS = frozenset({'history', 'paris_law', 'joint_id', 'started_at', 'completed_at', 'calculation_time_seconds'})


class NoInputs(Exception):
    """The flaw has no inputs set, so it can't be assessed."""


class NoHistogram(Exception):
    """The flaw has no stress histogram chosen, so it can't be assessed."""


class HistoryUnavailable(Exception):
    """An assessment's crack growth can't be rebuilt to match its stored results; re-run it."""


class FatigueService:
    def __init__(self, flaws: FlawStore, store: FatigueAssessmentStore):
        self.flaws = flaws
        self.store = store

    # ------------------------------------------------------------ histogram
    @staticmethod
    def capture(data: HistogramData, source: str, water_depth_ft: float, zone: str) -> StressHistogram:
        """The record of a histogram read from a source for a depth and zone."""
        return StressHistogram(fingerprint=data.fingerprint, source=str(source), water_depth_ft=water_depth_ft,
                               zone=zone, captured_at=datetime.now(timezone.utc), bins=len(data.stress_ranges_mpa),
                               cycles_per_year=data.cycles_per_year)

    def choose_histogram(self, flaw_id: str, source: Path, water_depth_ft: float, zone: str) -> StressHistogram:
        """
        Read the stress histogram for this depth and zone from the source and
        assess the flaw against it from now on. Raises HistogramUnavailable;
        there is no fallback histogram.
        """
        self.flaws.get(flaw_id)   # FlawNotFound before reading anything
        data = read_histogram(Path(source), water_depth_ft, zone)
        histogram = self.capture(data, str(source), water_depth_ft, zone)
        self.flaws.set_histogram(flaw_id, histogram, data)
        return histogram

    # ------------------------------------------------------------ assess
    def assess(self, flaw_id: str, progress: Optional[Callable[[float, str], None]] = None,
               assessment_id: Optional[str] = None) -> FatigueAssessment:
        """
        Assess the flaw with its current inputs and histogram and store the
        result. A job passes the id, so it can tell whether an item was already saved.
        """
        flaw = self.flaws.get(flaw_id)
        inputs = self.flaws.inputs(flaw_id)
        if inputs is None:
            raise NoInputs(flaw_id)
        if flaw.histogram is None:
            raise NoHistogram(flaw_id)
        data = self.flaws.histogram_data(flaw.histogram.fingerprint)

        started = time.perf_counter()
        result = engine_assess(inputs.to_engine(), data.to_engine(flaw.histogram.water_depth_ft, flaw.histogram.zone),
                               flaw.name, progress)
        seconds = time.perf_counter() - started

        assessment = FatigueAssessment(
            id=assessment_id or uuid.uuid4().hex,
            flaw_id=flaw_id,
            created_at=datetime.now(timezone.utc),
            engine_version=ENGINE_VERSION,
            inputs_fingerprint=inputs.fingerprint,
            inputs=inputs,
            histogram=flaw.histogram,
            results=results_of(result),
            seconds=seconds,
        )
        self.store.save(assessment)
        return assessment

    def evaluate(self, inputs: FlawInputs, data: HistogramData, water_depth_ft: float, zone: str) -> Dict[str, Any]:
        """The results of assessing these inputs against this histogram, without storing an assessment."""
        return results_of(engine_assess(inputs.to_engine(), data.to_engine(water_depth_ft, zone)))

    def get(self, assessment_id: str) -> FatigueAssessment:
        return self.store.get(assessment_id)

    def exists(self, assessment_id: str) -> bool:
        return self.store.exists(assessment_id)

    def latest(self, flaw_id: str) -> Optional[FatigueAssessment]:
        return self.store.latest(flaw_id)

    def for_flaw(self, flaw_id: str):
        return self.store.for_flaw(flaw_id)

    def is_stale(self, assessment: FatigueAssessment) -> bool:
        """The flaw's current inputs or its histogram have changed since the assessment was made."""
        flaw = self.flaws.get(assessment.flaw_id)
        current = self.flaws.inputs(assessment.flaw_id)
        return (current is None or assessment.inputs_fingerprint != current.fingerprint
                or flaw.histogram is None or flaw.histogram.fingerprint != assessment.histogram.fingerprint)

    @staticmethod
    def made_by_older_engine(assessment: FatigueAssessment) -> bool:
        return assessment.engine_version != ENGINE_VERSION

    def growth_history(self, assessment_id: str) -> Dict[str, Any]:
        """
        The crack's growth year by year and its FAD path, rebuilt and checked
        against the stored results: depth a, length 2c, Lr and Kr (static and
        per-cycle), delta K, and the FAD curve.
        """
        assessment = self.store.get(assessment_id)
        data = self.flaws.histogram_data(assessment.histogram.fingerprint)
        result = engine_assess(assessment.inputs.to_engine(),
                               data.to_engine(assessment.histogram.water_depth_ft, assessment.histogram.zone))
        if _canonical(results_of(result)) != _canonical(assessment.results):
            raise HistoryUnavailable(
                f'assessment {assessment_id} no longer reproduces its stored results '
                f'(made by engine {assessment.engine_version}, this is {ENGINE_VERSION})')
        history = result.history
        return plain({
            'years': history.years, 'a_mm': history.depths, 'two_c_mm': history.lengths,
            'Lr': history.Lr_values, 'Kr': history.Kr_values,
            'Lr_dyn': history.Lr_dyn_values, 'Kr_dyn': history.Kr_dyn_values, 'delta_K': history.delta_K_values,
            'fad_curve_Lr': history.fad_curve_Lr, 'fad_curve_Kr': history.fad_curve_Kr,
        })


def results_of(result) -> Dict[str, Any]:
    """A crack growth result's single values, exactly as storing and reloading gives them."""
    values = {f.name: getattr(result, f.name) for f in dataclasses.fields(result) if f.name not in NOT_RESULTS}
    return json.loads(json.dumps(plain(values)))


def _canonical(values: Dict[str, Any]) -> str:
    return json.dumps(values, sort_keys=True)   # NaN compares equal as text, unlike as floats
