# backend/services/v1_comparison.py
"""
Re-run with v2 (M3 slice 6): assess every imported scan with v2 and compare
each answer v1 showed with v2's, on the inputs v1 used.

Each scan is assessed with its current inputs (reusing an assessment that is
up to date). A v1 result made with those same inputs is compared with that
assessment; one made with other inputs - changed in v1 since, or the other
of v1's two input copies - is compared with v2 run on its own inputs, which
is not stored as an assessment. So every difference is the engine's.
"""

import csv
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from backend.domain.assessment import Assessment
from backend.domain.job import Job
from backend.domain.v1_comparison import (ComparisonReport, V1Comparison, headline_differences)
from backend.jobs.assess import assessment_id as job_assessment_id
from backend.services.assessments import AssessmentService
from backend.store.batches import BatchStore
from backend.store.scans import ScanStore
from backend.store.v1_comparisons import V1ComparisonStore
from backend.store.v1_imports import V1ImportStore
from engine import ENGINE_VERSION
from engine.corrosion.assessment import circumferential_spacing_mm

COMPARE_JOB = 'compare_v1'


class V1ComparisonService:
    def __init__(self, scans: ScanStore, assessments: AssessmentService, imports: V1ImportStore,
                 comparisons: V1ComparisonStore, batches: BatchStore, jobs):
        self.scans = scans
        self.assessments = assessments
        self.imports = imports
        self.comparisons = comparisons
        self.batches = batches
        self.jobs = jobs

    def start(self) -> Job:
        """A job over every imported scan."""
        return self.jobs.create(COMPARE_JOB, self.imports.scan_ids(), name=f'Re-run v1 scans with engine {ENGINE_VERSION}')

    def compare_scan(self, job_id: str, scan_id: str) -> str:
        """Assess the scan and compare each v1 result shown for it; safe to repeat. Returns the assessment id, if any."""
        assessment = self._assessment(job_id, scan_id)
        scan = self.scans.get(scan_id)
        for v1 in self.imports.results(scan_id):
            if not v1.shown_by_v1 or self.comparisons.get(v1.id, ENGINE_VERSION):
                continue
            base = dict(v1_result_id=v1.id, scan_id=scan_id, engine_version=ENGINE_VERSION,
                        compared_at=datetime.now(timezone.utc), v1_c_mm=_float(v1.v1_inputs.get('c_mm')))
            if v1.readings_changed:
                comparison = V1Comparison(**base, basis='not compared',
                                          not_compared_because='the readings were edited in v1 after this result')
            elif v1.inputs is None:
                comparison = V1Comparison(**base, basis='not compared',
                                          not_compared_because='v2 rejects the inputs it was made with')
            else:
                if assessment is not None and assessment.inputs_fingerprint == v1.inputs.fingerprint:
                    v2, basis, used = assessment.results, 'current inputs', assessment.id
                else:
                    v2, basis, used = self.assessments.evaluate(scan_id, v1.inputs), 'v1 inputs', None
                comparison = V1Comparison(**base, basis=basis, assessment_id=used,
                                          v2_c_mm=_spacing(v1.inputs, scan.n_rows, scan.n_cols),
                                          differences=headline_differences(v1.results, v2))
            self.comparisons.save(comparison)
        return assessment.id if assessment else ''

    def _assessment(self, job_id: str, scan_id: str) -> Optional[Assessment]:
        """The scan's up-to-date assessment, made now if there isn't one; None without current inputs."""
        if self.scans.inputs(scan_id) is None:
            return None
        latest = self.assessments.latest(scan_id)
        if latest and not self.assessments.is_stale(latest) and not self.assessments.made_by_older_engine(latest):
            return latest
        wanted = job_assessment_id(job_id, scan_id)
        if self.assessments.exists(wanted):
            return self.assessments.get(wanted)
        return self.assessments.assess(scan_id, assessment_id=wanted)

    # ------------------------------------------------------------ report
    def report(self, engine_version: str = ENGINE_VERSION) -> ComparisonReport:
        comparisons = self.comparisons.for_engine(engine_version)
        names = {s.id: s.name for s in self.scans.list()}
        batch_names = self.batches.names_by_scan()
        kept_for = {r.id: r for sid in {c.scan_id for c in comparisons if c.differs} for r in self.imports.results(sid)}
        not_compared: Dict[str, int] = {}
        by_check: Dict[str, int] = {}
        rows: List[Dict[str, Any]] = []
        for c in comparisons:
            if c.basis == 'not compared':
                not_compared[c.not_compared_because] = not_compared.get(c.not_compared_because, 0) + 1
            for d in c.differences:
                by_check[d.key] = by_check.get(d.key, 0) + 1
                v1 = kept_for[c.v1_result_id]
                rows.append({
                    'scan': names.get(c.scan_id), 'batch': '; '.join(batch_names.get(c.scan_id, [])),
                    'check': d.key, 'v1_years': d.v1_years, 'v2_years': d.v2_years,
                    'change_years': (d.v2_years - d.v1_years) if None not in (d.v1_years, d.v2_years) else None,
                    'v1_position_mm': d.v1_position_mm, 'v2_position_mm': d.v2_position_mm,
                    'basis': c.basis, 'v1_c_mm': c.v1_c_mm, 'v2_c_mm': c.v2_c_mm,
                    'v1_kept_for': v1.kept_for, 'v1_made_at': v1.made_at.isoformat() if v1.made_at else None,
                    'scan_id': c.scan_id, 'v1_result_id': c.v1_result_id,
                })
        compared = [c for c in comparisons if c.basis != 'not compared']
        return ComparisonReport(
            engine_version=engine_version, v1_results=len(comparisons), compared=len(compared),
            on_current_inputs=sum(c.basis == 'current inputs' for c in compared),
            on_v1_inputs=sum(c.basis == 'v1 inputs' for c in compared),
            identical=sum(not c.differs for c in compared), differ=sum(c.differs for c in compared),
            not_compared=not_compared, differences_by_check=by_check, rows=rows)

    @staticmethod
    def write_csv(report: ComparisonReport, path: Path) -> None:
        """One row per differing check."""
        columns = list(report.rows[0]) if report.rows else ['scan', 'check', 'v1_years', 'v2_years']
        with open(path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=columns)
            writer.writeheader()
            writer.writerows(report.rows)


def _float(value: Any) -> Optional[float]:
    try:
        return None if value is None else float(value)
    except (TypeError, ValueError):
        return None


def _spacing(inputs, n_rows: int, n_cols: int) -> float:
    """v2's circumferential spacing c for a scan this shape (only the shape matters)."""
    row = [0.0] * n_cols
    return circumferential_spacing_mm(inputs.to_engine(), [row] * n_rows)
