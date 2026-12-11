# backend/store/fatigue_assessments.py
"""Fatigue assessments: one row each. The crack growth history is never stored (ADR 0003)."""

import json
from typing import Dict, List, Optional

from backend.domain.fatigue_assessment import FatigueAssessment, FlawInputs
from backend.domain.flaw import StressHistogram
from backend.domain.origin import Origin
from backend.store.assessments import to_json
from backend.store.database import Database


class FatigueAssessmentNotFound(KeyError):
    pass


class FatigueAssessmentStore:
    def __init__(self, db: Database):
        self.db = db

    def save(self, assessment: FatigueAssessment) -> None:
        with self.db.transaction() as conn:
            conn.execute(
                'INSERT INTO fatigue_assessments (id, flaw_id, created_at, engine_version, inputs_fingerprint, '
                'histogram_fingerprint, inputs_json, histogram_json, results_json, seconds, origin_json) '
                'VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                (assessment.id, assessment.flaw_id, assessment.created_at.isoformat(), assessment.engine_version,
                 assessment.inputs_fingerprint, assessment.histogram.fingerprint, assessment.inputs.model_dump_json(),
                 assessment.histogram.model_dump_json(), to_json(assessment.results.as_stored()), assessment.seconds,
                 assessment.origin.model_dump_json() if assessment.origin else None))

    def get(self, assessment_id: str) -> FatigueAssessment:
        with self.db.read() as conn:
            row = conn.execute('SELECT * FROM fatigue_assessments WHERE id = ?', (assessment_id,)).fetchone()
        if row is None:
            raise FatigueAssessmentNotFound(assessment_id)
        return _assessment(row)

    def exists(self, assessment_id: str) -> bool:
        with self.db.read() as conn:
            return conn.execute('SELECT 1 FROM fatigue_assessments WHERE id = ?',
                                (assessment_id,)).fetchone() is not None

    def for_flaw(self, flaw_id: str) -> List[FatigueAssessment]:
        """Oldest first."""
        with self.db.read() as conn:
            rows = conn.execute('SELECT * FROM fatigue_assessments WHERE flaw_id = ? ORDER BY created_at, id',
                                (flaw_id,)).fetchall()
        return [_assessment(r) for r in rows]

    def latest_per_flaw(self) -> Dict[str, FatigueAssessment]:
        """Flaw id -> its newest fatigue assessment."""
        with self.db.read() as conn:
            rows = conn.execute(
                'SELECT * FROM (SELECT *, ROW_NUMBER() OVER (PARTITION BY flaw_id ORDER BY created_at DESC, id DESC) '
                'AS newest FROM fatigue_assessments) WHERE newest = 1').fetchall()
        return {r['flaw_id']: _assessment(r) for r in rows}

    def count_for(self, flaw_ids: List[str]) -> int:
        # In chunks: older SQLite builds take at most 999 bound values in one statement
        with self.db.read() as conn:
            return sum(conn.execute(f"SELECT COUNT(*) FROM fatigue_assessments WHERE flaw_id IN "
                                    f"({', '.join('?' * len(chunk))})", chunk).fetchone()[0]
                       for chunk in (flaw_ids[i:i + 500] for i in range(0, len(flaw_ids), 500)))

    def latest(self, flaw_id: str) -> Optional[FatigueAssessment]:
        with self.db.read() as conn:
            row = conn.execute('SELECT * FROM fatigue_assessments WHERE flaw_id = ? '
                               'ORDER BY created_at DESC, id DESC LIMIT 1', (flaw_id,)).fetchone()
        return _assessment(row) if row else None


def _assessment(row) -> FatigueAssessment:
    return FatigueAssessment(
        id=row['id'], flaw_id=row['flaw_id'], created_at=row['created_at'], engine_version=row['engine_version'],
        inputs_fingerprint=row['inputs_fingerprint'], inputs=FlawInputs.model_validate_json(row['inputs_json']),
        histogram=StressHistogram.model_validate_json(row['histogram_json']),
        results=json.loads(row['results_json']), seconds=row['seconds'],
        origin=Origin.model_validate_json(row['origin_json']) if row['origin_json'] else None)
