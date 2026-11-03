# backend/store/v1_comparisons.py
"""Comparisons of v1 results with v2, one per v1 result per engine version."""

import json
from typing import List, Optional

from backend.domain.v1_comparison import Difference, V1Comparison
from backend.store.database import Database


class V1ComparisonStore:
    def __init__(self, db: Database):
        self.db = db

    def save(self, c: V1Comparison) -> None:
        with self.db.transaction() as conn:
            conn.execute(
                'INSERT OR REPLACE INTO v1_comparisons (v1_result_id, engine_version, scan_id, compared_at, basis, '
                'not_compared_because, assessment_id, v1_c_mm, v2_c_mm, differences_json) '
                'VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                (c.v1_result_id, c.engine_version, c.scan_id, c.compared_at.isoformat(), c.basis,
                 c.not_compared_because, c.assessment_id, c.v1_c_mm, c.v2_c_mm,
                 json.dumps([d.model_dump() for d in c.differences])))

    def get(self, v1_result_id: str, engine_version: str) -> Optional[V1Comparison]:
        with self.db.read() as conn:
            row = conn.execute('SELECT * FROM v1_comparisons WHERE v1_result_id = ? AND engine_version = ?',
                               (v1_result_id, engine_version)).fetchone()
        return _comparison(row) if row else None

    def for_engine(self, engine_version: str) -> List[V1Comparison]:
        with self.db.read() as conn:
            rows = conn.execute('SELECT * FROM v1_comparisons WHERE engine_version = ? ORDER BY scan_id, v1_result_id',
                                (engine_version,)).fetchall()
        return [_comparison(r) for r in rows]


def _comparison(row) -> V1Comparison:
    return V1Comparison(
        v1_result_id=row['v1_result_id'], scan_id=row['scan_id'], engine_version=row['engine_version'],
        compared_at=row['compared_at'], basis=row['basis'], not_compared_because=row['not_compared_because'],
        assessment_id=row['assessment_id'], v1_c_mm=row['v1_c_mm'], v2_c_mm=row['v2_c_mm'],
        differences=[Difference(**d) for d in json.loads(row['differences_json'])])
