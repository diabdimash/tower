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
from typing import Any, Callable, Dict, List, Optional, Tuple

from backend.domain.fatigue_assessment import FatigueAssessment, FlawInputs
from backend.domain.fatigue_preset import FatiguePreset
from backend.domain.flaw import HistogramData, SourceCheck, StressHistogram
from backend.store.assessments import plain
from backend.store.fatigue_assessments import FatigueAssessmentStore
from backend.store.flaws import FlawStore
from backend.store.histogram_source import HistogramUnavailable, read_histogram, source_contents
from backend.store.histogram_sources import HistogramSourceStore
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
    def __init__(self, flaws: FlawStore, store: FatigueAssessmentStore, sources: HistogramSourceStore):
        self.flaws = flaws
        self.store = store
        self.sources = sources

    # ------------------------------------------------------------ histogram
    @staticmethod
    def capture(data: HistogramData, source: str, water_depth_ft: float, zone: str,
                source_name: Optional[str] = None) -> StressHistogram:
        """The record of a histogram read from a source for a depth and zone."""
        return StressHistogram(fingerprint=data.fingerprint, source=str(source), source_name=source_name,
                               water_depth_ft=water_depth_ft, zone=zone, captured_at=datetime.now(timezone.utc),
                               bins=len(data.stress_ranges_mpa), cycles_per_year=data.cycles_per_year)

    def choose_histogram(self, flaw_id: str, source: Path, water_depth_ft: float, zone: str,
                         source_name: Optional[str] = None) -> StressHistogram:
        """
        Read the stress histogram for this depth and zone from the source and
        assess the flaw against it from now on. Raises HistogramUnavailable;
        there is no fallback histogram. A folder added here as a source is
        recorded under its name unless one is given.
        """
        self.flaws.get(flaw_id)   # FlawNotFound before reading anything
        data = read_histogram(Path(source), water_depth_ft, zone)
        if source_name is None:
            named = self.sources.for_folder(source)
            source_name = named.name if named else None
        histogram = self.capture(data, str(source), water_depth_ft, zone, source_name)
        self.flaws.set_histogram(flaw_id, histogram, data)
        return histogram

    def choose_from(self, flaw_id: str, source_id: str, water_depth_ft: float, zone: str) -> StressHistogram:
        """choose_histogram from a source added here, by its id."""
        source = self.sources.get(source_id)
        return self.choose_histogram(flaw_id, Path(source.folder), water_depth_ft, zone, source.name)

    def source_contents(self, source_id: str) -> Dict[float, List[str]]:
        """The depths a source added here offers, each with its zones. Raises HistogramUnavailable."""
        return source_contents(Path(self.sources.get(source_id).folder))

    def check_source(self, flaw_id: str) -> SourceCheck:
        """
        Whether the flaw's histogram source still gives the bins the flaw holds,
        read again now. Nothing changes: taking the source's bins is
        use_source_histogram.
        """
        held = self.flaws.get(flaw_id).histogram
        if held is None:
            return SourceCheck(state='no_histogram')
        try:
            data = read_histogram(Path(held.source), held.water_depth_ft, held.zone)
        except HistogramUnavailable as e:
            return SourceCheck(state='unreachable', reason=str(e))
        if data.fingerprint == held.fingerprint:
            return SourceCheck(state='same')
        return SourceCheck(state='differs', source_histogram=self.capture(
            data, held.source, held.water_depth_ft, held.zone, held.source_name))

    def use_source_histogram(self, flaw_id: str) -> StressHistogram:
        """Take the bins the flaw's source gives now, for the same depth and zone."""
        held = self.flaws.get(flaw_id).histogram
        if held is None:
            raise NoHistogram(flaw_id)
        return self.choose_histogram(flaw_id, Path(held.source), held.water_depth_ft, held.zone, held.source_name)

    # ------------------------------------------------------------ presets
    def apply_preset(self, flaw_id: str, preset: FatiguePreset) -> Tuple[FlawInputs, Optional[str]]:
        """
        Fill the flaw's inputs from the preset (over v2's defaults when it has
        none) and link it. A preset with a water depth then chooses the
        histogram at that depth from the flaw's source and zone. When it can't
        (no histogram yet, or the source hasn't that depth) the inputs are
        applied all the same and a note says why the histogram wasn't.
        """
        inputs, _ = self.flaws.change_inputs(
            flaw_id, lambda current, _old: (preset.apply(current or FlawInputs()), preset.id))
        held = self.flaws.get(flaw_id).histogram
        depth = preset.water_depth_ft
        if depth is None or (held is not None and held.water_depth_ft == depth):
            return inputs, None
        if held is None:
            return inputs, f'"{preset.name}" is for {depth:g} ft: choose the histogram, as this flaw has none yet'
        try:
            self.choose_histogram(flaw_id, Path(held.source), depth, held.zone, held.source_name)
        except HistogramUnavailable as e:
            return inputs, f'"{preset.name}" is for {depth:g} ft, but its histogram could not be read: {e}'
        return inputs, None

    # ------------------------------------------------------------ assess
    def assess(self, flaw_id: str, progress: Optional[Callable[[float, str], None]] = None,
               assessment_id: Optional[str] = None, inputs: Optional[FlawInputs] = None,
               histogram: Optional[StressHistogram] = None) -> FatigueAssessment:
        """
        Assess the flaw and store the result: with its current inputs and
        histogram, or the ones a run was asked with (pinned when it was asked
        for). A job passes the id, so it can tell whether an item was already saved.
        """
        flaw = self.flaws.get(flaw_id)
        inputs = inputs or self.flaws.inputs(flaw_id)
        histogram = histogram or flaw.histogram
        if inputs is None:
            raise NoInputs(flaw_id)
        if histogram is None:
            raise NoHistogram(flaw_id)
        data = self.flaws.histogram_data(histogram.fingerprint)

        started = time.perf_counter()
        result = engine_assess(inputs.to_engine(), data.to_engine(histogram.water_depth_ft, histogram.zone),
                               flaw.name, progress)
        seconds = time.perf_counter() - started

        assessment = FatigueAssessment(
            id=assessment_id or uuid.uuid4().hex,
            flaw_id=flaw_id,
            created_at=datetime.now(timezone.utc),
            engine_version=ENGINE_VERSION,
            inputs_fingerprint=inputs.fingerprint,
            inputs=inputs,
            histogram=histogram,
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
        if _canonical(results_of(result)) != _canonical(assessment.results.as_stored()):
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
    # NaN compares equal as text, unlike as floats. Empty values are left out: an assessment that
    # came in a package carries every field the results model names, given or not.
    return json.dumps({k: v for k, v in values.items() if v is not None}, sort_keys=True)
