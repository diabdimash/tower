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

from backend.domain.assessment import CHECKS, Assessment, AssessmentInputs, WindowSummary
from backend.store.assessments import AssessmentStore, to_json
from backend.store.scans import ScanStore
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
               assessment_id: Optional[str] = None) -> Assessment:
        """
        Assess the scan with its current inputs and store the result. A job
        passes the id, so it can tell whether an item was already saved.
        """
        inputs = self.scans.inputs(scan_id)
        if inputs is None:
            raise NoInputs(scan_id)
        scan = self.scans.get(scan_id)
        grid = self.scans.grid(scan_id)
        if grid.fingerprint != scan.fingerprint:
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

    def window_detail(self, assessment_id: str, check: str, window_num: int) -> WindowDetail:
        """Rebuild one window's detail and check it reproduces the stored summary."""
        assessment = self.store.get(assessment_id)
        summary = self.store.window(assessment_id, check, window_num)
        if self.scans.get(assessment.scan_id).fingerprint != assessment.scan_fingerprint:
            raise DetailUnavailable('the scan has been edited since this assessment was made')

        grid = self.scans.grid(assessment.scan_id)
        result = engine_assess(grid.as_engine_grid(), assessment.inputs.to_engine(), only_window=window_num)
        rebuilt = result['windows'].get(check) or []
        if len(rebuilt) != 1 or _canonical(_plain(_scalars(rebuilt[0]))) != _canonical(summary.values):
            raise DetailUnavailable(
                f'window {window_num} ({check}) no longer reproduces its stored results '
                f'(made by engine {assessment.engine_version}, this is {ENGINE_VERSION})')
        detail = {k: v for k, v in rebuilt[0].items() if not isinstance(v, SCALAR_TYPES)}
        return WindowDetail(summary=summary, detail=_plain(detail))


SCALAR_TYPES = (bool, int, float, str, type(None), np.generic)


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
