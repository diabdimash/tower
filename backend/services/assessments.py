# backend/services/assessments.py
"""
Corrosion assessments of stored scans (ADR 0003).

An assessment uses the scan's current inputs and is stored with its scalar
results, one summary row per window per check, the engine version, and
fingerprints of the readings and inputs. Window detail is recomputed on
request and checked against the stored summary row.
"""

import json
import math
import threading
import time
import uuid
from collections import OrderedDict
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np
from pydantic import BaseModel, ConfigDict

from backend.domain.assessment import CHECKS, Assessment, AssessmentInputs, AssessmentState, WindowSummary
from backend.domain.reading_view import BandCount
from backend.domain.remaining_life import REMAINING_LIFE_LIMITS, check_life, governing
from backend.domain.results import (AlongScan, AssessmentResults, CheckAnswer, Governing,
                                    SensitivityAnswer, WhatChanged, input_changes)
from backend.domain.window_view import Reading, SensitivityStudy, WindowReadings, WindowView
from backend.store.assessments import KEEP_FULL, AssessmentNotFound, AssessmentStore, to_json
from backend.store.scans import ReadingsVersionNotFound, ScanStore
from engine import ENGINE_VERSION
from engine.corrosion import bands
from engine.corrosion.assessment import assess as engine_assess
from engine.corrosion.assessment import circumferential_spacing_mm, window_rows
from engine.corrosion.cleanliness import reading_limits


class NoInputs(Exception):
    """The scan has no inputs set, so it can't be assessed."""


class DetailUnavailable(Exception):
    """A window's detail can't be rebuilt to match its stored results; re-run the assessment."""


class WindowDetail(BaseModel):
    model_config = ConfigDict(frozen=True)

    summary: WindowSummary
    detail: Dict[str, Any]   # profiles, year-by-year tables, the window's readings, sensitivity


class AssessmentService:
    def __init__(self, scans: ScanStore, store: AssessmentStore):
        self.scans = scans
        self.store = store
        # The engine's run for one window: about 0.15 s on a 270k-reading scan, most of it whole-scan
        # work, and the same for every check of that window. Assessments never change, so a run is
        # kept by (assessment, window) for the next click; the few newest only, as each holds its readings.
        self._windows: 'OrderedDict[Tuple[str, int], Tuple[Any, Any, Dict]]' = OrderedDict()
        self._windows_lock = threading.Lock()

    def assess(self, scan_id: str, progress: Optional[Callable[..., None]] = None,
               assessment_id: Optional[str] = None, inputs: Optional[AssessmentInputs] = None,
               fingerprint: Optional[str] = None) -> Assessment:
        """
        Assess the scan and store the result: with its current inputs and
        readings, or with the inputs and the saved readings version given (as
        a single run pins them when it starts). A job passes the id, so
        it can tell whether an item was already saved.
        """
        inputs = inputs if inputs is not None else self.scans.inputs(scan_id)
        if inputs is None:
            raise NoInputs(scan_id)
        expected = fingerprint or self.scans.get(scan_id).fingerprint
        grid = self.scans.grid(scan_id, expected)
        if grid.fingerprint != expected:
            raise RuntimeError(f'scan {scan_id}: stored readings do not match their fingerprint')

        started = time.perf_counter()
        result = engine_assess(grid.as_engine_grid(), inputs.to_engine(), progress)
        seconds = time.perf_counter() - started

        assessment = Assessment(
            id=assessment_id or uuid.uuid4().hex,
            scan_id=scan_id,
            created_at=datetime.now(timezone.utc),
            engine_version=ENGINE_VERSION,
            scan_fingerprint=grid.fingerprint,
            inputs_fingerprint=inputs.fingerprint,
            inputs=inputs,
            results=_plain(_scalars(result)),
            seconds=seconds,
        )
        self.store.save(assessment, _window_summaries(result))
        return assessment

    def evaluate(self, scan_id: str, inputs: AssessmentInputs) -> Dict[str, Any]:
        """The scalar results of assessing the scan with these inputs, without storing an assessment."""
        grid = self.scans.grid(scan_id)
        return _plain(_scalars(engine_assess(grid.as_engine_grid(), inputs.to_engine())))

    def get(self, assessment_id: str) -> Assessment:
        return self.store.get(assessment_id)

    def exists(self, assessment_id: str) -> bool:
        return self.store.exists(assessment_id)

    def latest(self, scan_id: str) -> Optional[Assessment]:
        return self.store.latest(scan_id)

    def for_scan(self, scan_id: str) -> List[Assessment]:
        return self.store.for_scan(scan_id)

    def windows(self, assessment_id: str, check: Optional[str] = None) -> List[WindowSummary]:
        return self.store.windows(assessment_id, check)

    def window_counts(self, assessment_id: str) -> Optional[Dict[str, int]]:
        """Each check's window count for an older assessment that keeps only its worst windows; None for a whole one."""
        return self.store.window_counts(assessment_id)

    def is_stale(self, assessment: Assessment) -> bool:
        """The scan's readings or its current inputs have changed since the assessment was made."""
        scan = self.scans.get(assessment.scan_id)
        current = self.scans.inputs(assessment.scan_id)
        return (assessment.scan_fingerprint != scan.fingerprint
                or current is None or assessment.inputs_fingerprint != current.fingerprint)

    @staticmethod
    def made_by_older_engine(assessment: Assessment) -> bool:
        return assessment.engine_version != ENGINE_VERSION

    def states(self, scan_id: str) -> List[AssessmentState]:
        """Every assessment of the scan, newest first, and whether each is stale."""
        scan = self.scans.get(scan_id)
        current = self.scans.inputs(scan_id)
        numbers = self.scans.version_numbers(scan_id)
        return [_state(a, scan.fingerprint, current, numbers) for a in reversed(self.store.for_scan(scan_id))]

    def latest_states(self, latest=None, inputs=None, scans=None) -> Dict[str, AssessmentState]:
        """
        Scan id -> the state of its newest assessment, for every scan that has one. A caller that has
        just read the newest assessments, the inputs or the scans passes them, so they aren't read twice.
        """
        latest = self.store.latest_per_scan() if latest is None else latest
        inputs = self.scans.all_inputs() if inputs is None else inputs
        numbers = self.scans.all_version_numbers()
        return {scan.id: _state(latest[scan.id], scan.fingerprint, inputs[scan.id], numbers.get(scan.id, {}))
                for scan in (self.scans.list() if scans is None else scans) if scan.id in latest}

    def results(self, assessment_id: str) -> AssessmentResults:
        """The assessment's headline answer, each check's remaining life along the scan, and what has changed since."""
        assessment = self.store.get(assessment_id)
        scan = self.scans.get(assessment.scan_id)
        current = self.scans.inputs(assessment.scan_id)
        numbers = self.scans.version_numbers(assessment.scan_id)
        state = _state(assessment, scan.fingerprint, current, numbers)
        counts = self.store.window_counts(assessment_id)
        windows: Dict[str, List[WindowSummary]] = {check: [] for check in CHECKS}
        for window in self.store.windows(assessment_id):
            windows[window.check].append(window)
        for rows in windows.values():
            rows.sort(key=lambda w: w.window_num)
        changed = None
        if state.stale:
            changed = WhatChanged(
                readings_was_version=state.readings_version,
                readings_now_version=scan.version if state.readings_changed else None,
                inputs=input_changes(assessment.inputs, current) if current is not None else [],
                inputs_cleared=current is None)
        checks = [_answer(assessment, check, windows[check], counts) for check in CHECKS]
        return AssessmentResults(
            state=state, engine_version_now=ENGINE_VERSION, scan_id=assessment.scan_id, seconds=assessment.seconds,
            inputs=assessment.inputs,
            limits=REMAINING_LIFE_LIMITS,
            checks=checks, governing=_governing(checks),
            along=[AlongScan(check=check, window_num=[w.window_num for w in rows],
                             position_mm=[_number(w.position_mm) for w in rows],
                             remaining_life_years=[_number(w.remaining_life_years) for w in rows],
                             level=[REMAINING_LIFE_LIMITS.level(w.remaining_life_years) for w in rows],
                             sensitivity_years=[_number(w.sensitivity_remaining_life_years) for w in rows]
                             if _sensitivity_asked(assessment, check) else None)
                   for check, rows in windows.items() if _ran(assessment, check) and counts is None],
            windows_kept=counts is None,
            derived={k: v for k, v in assessment.results.items() if k in DERIVED},
            changed=changed)

    def window_detail(self, assessment_id: str, check: str, window_num: int) -> WindowDetail:
        """Rebuild one window's detail and check it reproduces the stored summary."""
        _, summary, _, detail = self._rebuild(assessment_id, check, window_num)
        return WindowDetail(summary=summary, detail=detail)

    def window(self, assessment_id: str, check: str, window_num: int) -> WindowView:
        """
        One window as its detail screen shows it: rebuilt, checked against its
        stored results, with the readings it covers in thickness bands. Refused
        (DetailUnavailable) unless the readings found are exactly those the
        engine assessed.
        """
        assessment, summary, (grid, engine_grid), detail = self._rebuild(assessment_id, check, window_num)
        inputs = assessment.inputs.to_engine()
        span = window_rows(inputs, grid.shape[0], window_num)
        if span is None:
            raise DetailUnavailable(f"window {window_num} is not one of this scan's windows")
        first, end = span
        values = np.asarray(grid.readings[first:end], dtype=np.float64)
        limits = reading_limits(inputs)
        found = bands.classify(values, **limits)
        valid = found.codes >= bands.VALID_UNBANDED
        assessed = np.array([[np.nan if v is None else v for v in row] for row in detail.get('window_grid') or []],
                            dtype=np.float64).T
        shown = np.where(valid, values, np.nan)
        if assessed.shape != shown.shape or not np.array_equal(np.where(assessed == 0, np.nan, assessed), shown,
                                                                 equal_nan=True):
            raise DetailUnavailable(f'the readings window {window_num} covers are not those it was assessed on')

        s_mm = assessment.inputs.s_mm
        c_mm = circumferential_spacing_mm(inputs, engine_grid)
        thinnest = None
        if valid.any():
            at = np.unravel_index(np.argmin(np.where(valid, values, np.inf)), values.shape)
            thinnest = Reading(row=int(at[0]), col=int(at[1]), mm=float(values[at]))
        nominal = limits['nominal_mm']
        readings = WindowReadings(
            first_row=first,
            row_labels=list(grid.row_labels[first:end]), column_labels=list(grid.column_labels),
            axial_mm=[round(r * s_mm, 6) for r in range(first, end)],
            circumferential_mm=[round(c * c_mm, 6) for c in range(values.shape[1])],
            values=[[None if math.isnan(v) else float(v) for v in row] for row in values],
            classes=found.codes.tolist(), class_names=bands.CLASS_NAMES,
            bands=[BandCount(code=bands.FIRST_BAND + i, name=band.name, low_pct=band.low * 100,
                             high_pct=band.high * 100, low_mm=low, high_mm=high,
                             count=found.counts.get(bands.FIRST_BAND + i, 0))
                   for i, (band, (low, high)) in enumerate(zip(bands.BANDS, bands.band_ranges_mm(nominal)))],
            thinnest=thinnest)
        sensitivity = detail.get('sensitivity')
        tables = {k: v for k, v in detail.items()
                  if k in WINDOW_TABLES and isinstance(v, list) and all(isinstance(r, dict) for r in v)}
        return WindowView(
            assessment_id=assessment_id, check=check, window_num=window_num,
            window_count=_window_count(self.store.window_counts(assessment_id), check,
                                       lambda: len(self.store.windows(assessment_id, check))),
            position_mm=summary.position_mm,
            remaining_life_years=_number(summary.remaining_life_years),
            level=REMAINING_LIFE_LIMITS.level(summary.remaining_life_years),
            values=summary.values, readings=readings,
            axial_profile=[_number(v) for v in detail.get('axial_profile') or []],
            circumferential_profile=[_number(v) for v in detail.get('circum_profile') or []],
            tables=tables,
            sensitivity=None if not isinstance(sensitivity, dict) else SensitivityStudy(
                critical_loss_mm=_number(sensitivity.get('critical_loss_mm')),
                critical_remaining_life_years=_number(sensitivity.get('critical_remaining_life')),
                max_stress_mpa=_number(sensitivity.get('max_stress_found')),
                iterations=sensitivity.get('iterations') or []))

    def _rebuild(self, assessment_id: str, check: str, window_num: int):
        """The assessment, the window's stored row, the readings it was made from, and the window rebuilt."""
        assessment = self.store.get(assessment_id)
        try:
            summary = self.store.window(assessment_id, check, window_num)
        except AssessmentNotFound:
            if self.store.window_counts(assessment_id) is None:
                raise
            raise DetailUnavailable(
                f"window {window_num} ({check}) of this assessment isn't kept: only a scan's newest "
                f'{KEEP_FULL} assessments keep every window. Assess again to see it.') from None
        grid, engine_grid, result = self._engine_window(assessment, window_num)
        rebuilt = result['windows'].get(check) or []
        if len(rebuilt) != 1 or _canonical(_plain(_scalars(rebuilt[0]))) != _canonical(summary.values):
            raise DetailUnavailable(
                f'window {window_num} ({check}) no longer reproduces its stored results '
                f'(made by engine {assessment.engine_version}, this is {ENGINE_VERSION})')
        detail = {k: v for k, v in rebuilt[0].items() if not isinstance(v, SCALAR_TYPES)}
        return assessment, summary, (grid, engine_grid), _plain(detail)

    def _engine_window(self, assessment: Assessment, window_num: int):
        """The readings the assessment was made from, as they are and as the engine takes them, and its run for this window."""
        key = (assessment.id, window_num)
        with self._windows_lock:
            if key in self._windows:
                self._windows.move_to_end(key)
                return self._windows[key]
        try:   # the readings it was made from, even if the scan has been edited since (ADR 0008)
            grid = self.scans.grid(assessment.scan_id, assessment.scan_fingerprint)
        except ReadingsVersionNotFound:
            raise DetailUnavailable('the readings this assessment was made from are no longer kept') from None
        engine_grid = grid.as_engine_grid()
        found = (grid, engine_grid, engine_assess(engine_grid, assessment.inputs.to_engine(), only_window=window_num))
        with self._windows_lock:
            self._windows[key] = found
            while len(self._windows) > WINDOW_RUNS_KEPT:
                self._windows.popitem(last=False)
        return found


WINDOW_RUNS_KEPT = 4   # engine runs kept for window detail (AssessmentService._engine_window)

# The year-by-year tables a window's detail carries, by the engine's names
WINDOW_TABLES = ('year_progression', 'point_details', 'year_summaries', 'subsection_details', 'year_results')


SCALAR_TYPES = (bool, int, float, str, type(None), np.generic)


# What the engine works out once for the whole scan, shown beside the headline answer
DERIVED = ('window_count', 'window_width', 'window_step', 'bottom_internal_pressure_mud_psi',
           'bottom_external_pressure_water_psi', 'differential_pressure_psi')


def _ran(assessment: Assessment, check: str) -> bool:
    return bool(getattr(assessment.inputs, f'run_{check}'))


def _sensitivity_asked(assessment: Assessment, check: str) -> bool:
    return bool(assessment.inputs.run_cf_sensitivity) and check in ('cf_bottom', 'cf_top')


def _sensitivity(assessment: Assessment, check: str) -> Optional[float]:
    """A CF check's sensitivity study answer, when the study was asked for."""
    return _number(assessment.results.get(f'min_rl_{check}_sens_years')) if _sensitivity_asked(assessment, check) else None


def _number(value: Optional[float]) -> Optional[float]:
    return None if value is None or (isinstance(value, float) and math.isnan(value)) else value


def _window_count(counts: Optional[Dict[str, int]], check: str, whole) -> int:
    """How many windows the check had: kept in counts for an older assessment, else its rows (whole())."""
    return int(counts.get(check, 0)) if counts is not None else whole()


def _answer(assessment: Assessment, check: str, rows: List[WindowSummary],
            counts: Optional[Dict[str, int]] = None) -> CheckAnswer:
    """
    The check's worst window (the first, on a tie, as the engine picks its minimum). An older
    assessment keeps only that window's row and, in counts, how many windows there were.
    """
    if not _ran(assessment, check):
        return CheckAnswer(check=check, ran=False)
    window_count = _window_count(counts, check, lambda: len(rows))
    lives = [(w.remaining_life_years, w) for w in rows if _number(w.remaining_life_years) is not None]
    sensitivity = None
    if _sensitivity_asked(assessment, check):
        years = _number(assessment.results.get(f'min_rl_{check}_sens_years'))
        sensitivity = SensitivityAnswer(remaining_life_years=years, level=REMAINING_LIFE_LIMITS.level(years),
                                        position_mm=assessment.results.get(f'min_rl_{check}_sens_pos_mm'))
    if not lives:
        return CheckAnswer(check=check, ran=True, window_count=window_count, sensitivity=sensitivity)
    least = min(years for years, _ in lives)
    worst = next(w for years, w in lives if years == least)
    return CheckAnswer(
        check=check, ran=True, remaining_life_years=least, level=REMAINING_LIFE_LIMITS.level(least),
        position_mm=worst.position_mm, window_num=worst.window_num, window_count=window_count,
        values={k: v for k, v in worst.values.items() if k not in ('window_num', 'position_mm', 'remaining_life', 'sensitivity')},
        sensitivity=sensitivity)


def _governing(checks: List[CheckAnswer]) -> Optional[Governing]:
    by_check = {c.check: c for c in checks}
    sets = governing((c.check, c.remaining_life_years, c.sensitivity.remaining_life_years if c.sensitivity else None)
                     for c in checks if c.ran)
    if sets is None:
        return None
    check, life, by_sensitivity = sets
    return Governing(check=check, remaining_life_years=life, level=REMAINING_LIFE_LIMITS.level(life),
                     by_sensitivity=by_sensitivity, window_num=by_check[check].window_num)


def _state(assessment: Assessment, fingerprint: str, inputs: Optional[AssessmentInputs],
           numbers: Dict[str, int]) -> AssessmentState:
    lives = [y for check in CHECKS if _ran(assessment, check)
             for y in [check_life(_number(assessment.check(check).remaining_life_years), _sensitivity(assessment, check))]
             if y is not None]
    return AssessmentState(
        assessment_id=assessment.id, created_at=assessment.created_at, engine_version=assessment.engine_version,
        readings_version=numbers.get(assessment.scan_fingerprint),
        readings_changed=assessment.scan_fingerprint != fingerprint,
        inputs_changed=inputs is None or inputs.fingerprint != assessment.inputs_fingerprint,
        older_engine=assessment.engine_version != ENGINE_VERSION,
        lowest_remaining_life_years=min(lives) if lives else None)


def _scalars(values: Dict[str, Any]) -> Dict[str, Any]:
    """The single values in an engine result; anything bigger is detail."""
    return {k: v for k, v in values.items() if isinstance(v, SCALAR_TYPES)}


def _plain(value: Any) -> Any:
    """Exactly what storing and reloading gives: plain numbers and lists, NaN kept."""
    return json.loads(to_json(value))


def _canonical(values: Dict[str, Any]) -> str:
    return json.dumps(values, sort_keys=True)   # NaN compares equal as text, unlike as floats


def _critical_years(study: Any) -> Optional[float]:
    """A window's sensitivity study's critical remaining life; the engine gives the study as a dataclass or a dict."""
    if study is None:
        return None
    years = study.get('critical_remaining_life') if isinstance(study, dict) else getattr(study, 'critical_remaining_life', None)
    return _number(_plain(years))


def _window_summaries(result: Dict[str, Any]) -> List[WindowSummary]:
    summaries = []
    for check in CHECKS:
        for window in result['windows'].get(check) or []:
            values = _plain(_scalars(window))
            summaries.append(WindowSummary(
                check=check,
                window_num=values['window_num'],
                position_mm=values.get('position_mm'),
                remaining_life_years=values.get('remaining_life'),
                values=values,
                sensitivity_remaining_life_years=_critical_years(window.get('sensitivity')),
            ))
    return summaries
