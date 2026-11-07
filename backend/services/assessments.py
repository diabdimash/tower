# backend/services/assessments.py
"""
Corrosion assessments of stored scans (ADR 0003).

An assessment uses the scan's current inputs and is stored with its scalar
results, one summary row per window per check, the engine version, and
fingerprints of the readings and inputs. Window detail is recomputed on
request and checked against the stored summary row.
"""

import json
import time
import uuid
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List, Optional

import numpy as np
from pydantic import BaseModel, ConfigDict

from backend.domain.assessment import CHECKS, Assessment, AssessmentInputs, AssessmentState, WindowSummary
from backend.store.assessments import AssessmentStore, to_json
from backend.store.scans import ReadingsVersionNotFound, ScanStore
from engine import ENGINE_VERSION
from engine.corrosion.assessment import assess as engine_assess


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

    def latest_states(self) -> Dict[str, AssessmentState]:
        """Scan id -> the state of its newest assessment, for every scan that has one."""
        latest = self.store.latest_per_scan()
        inputs, numbers = self.scans.all_inputs(), self.scans.all_version_numbers()
        return {scan.id: _state(latest[scan.id], scan.fingerprint, inputs[scan.id], numbers.get(scan.id, {}))
                for scan in self.scans.list() if scan.id in latest}

    def window_detail(self, assessment_id: str, check: str, window_num: int) -> WindowDetail:
        """Rebuild one window's detail and check it reproduces the stored summary."""
        assessment = self.store.get(assessment_id)
        summary = self.store.window(assessment_id, check, window_num)
        try:   # the readings it was made from, even if the scan has been edited since (ADR 0008)
            grid = self.scans.grid(assessment.scan_id, assessment.scan_fingerprint)
        except ReadingsVersionNotFound:
            raise DetailUnavailable('the readings this assessment was made from are no longer kept') from None
        result = engine_assess(grid.as_engine_grid(), assessment.inputs.to_engine(), only_window=window_num)
        rebuilt = result['windows'].get(check) or []
        if len(rebuilt) != 1 or _canonical(_plain(_scalars(rebuilt[0]))) != _canonical(summary.values):
            raise DetailUnavailable(
                f'window {window_num} ({check}) no longer reproduces its stored results '
                f'(made by engine {assessment.engine_version}, this is {ENGINE_VERSION})')
        detail = {k: v for k, v in rebuilt[0].items() if not isinstance(v, SCALAR_TYPES)}
        return WindowDetail(summary=summary, detail=_plain(detail))


SCALAR_TYPES = (bool, int, float, str, type(None), np.generic)


def _state(assessment: Assessment, fingerprint: str, inputs: Optional[AssessmentInputs],
           numbers: Dict[str, int]) -> AssessmentState:
    return AssessmentState(
        assessment_id=assessment.id, created_at=assessment.created_at, engine_version=assessment.engine_version,
        readings_version=numbers.get(assessment.scan_fingerprint),
        readings_changed=assessment.scan_fingerprint != fingerprint,
        inputs_changed=inputs is None or inputs.fingerprint != assessment.inputs_fingerprint,
        older_engine=assessment.engine_version != ENGINE_VERSION)


def _scalars(values: Dict[str, Any]) -> Dict[str, Any]:
    """The single values in an engine result; anything bigger is detail."""
    return {k: v for k, v in values.items() if isinstance(v, SCALAR_TYPES)}


def _plain(value: Any) -> Any:
    """Exactly what storing and reloading gives: plain numbers and lists, NaN kept."""
    return json.loads(to_json(value))


def _canonical(values: Dict[str, Any]) -> str:
    return json.dumps(values, sort_keys=True)   # NaN compares equal as text, unlike as floats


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
            ))
    return summaries
