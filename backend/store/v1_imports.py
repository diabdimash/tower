# backend/store/v1_imports.py
"""Where imported scans came from in v1, and v1's results for them."""

import json
from typing import Iterable, List, Optional, Sequence, Tuple

from backend.domain.v1_import import V1Result, V1Scan
from backend.store.assessments import to_json
from backend.store.database import Database


class V1ImportStore:
    def __init__(self, db: Database):
        self.db = db

    def imported(self, v1_dataset_ids: Iterable[str]) -> set:
        """Which of these v1 datasets are already imported."""
        ids = list(v1_dataset_ids)
        found = set()
        with self.db.read() as conn:
            for i in range(0, len(ids), 500):
                chunk = ids[i:i + 500]
                found |= {r[0] for r in conn.execute(
                    f"SELECT v1_dataset_id FROM v1_scans WHERE v1_dataset_id IN ({', '.join('?' * len(chunk))})",
                    chunk)}
        return found

    def scan_ids(self) -> List[str]:
        """Every imported scan, in batch order where it has one."""
        with self.db.read() as conn:
            rows = conn.execute(
                'SELECT v.scan_id FROM v1_scans v LEFT JOIN batch_scans s ON s.scan_id = v.scan_id '
                'LEFT JOIN batches b ON b.id = s.batch_id GROUP BY v.scan_id '
                'ORDER BY MIN(b.created_at) IS NULL, MIN(b.created_at), MIN(s.position), v.imported_at').fetchall()
        return [r['scan_id'] for r in rows]

    def record(self, source: V1Scan, results: Sequence[V1Result], batches: Sequence[Tuple[str, int]]) -> None:
        """
        The scan's v1 results, its batch places, and where it came from, in
        one transaction. The v1_scans row is what marks the import complete.
        """
        with self.db.transaction() as conn:
            conn.executemany(
                'INSERT OR REPLACE INTO v1_results (id, scan_id, kept_for, shown_by_v1, made_at, readings_changed, '
                'v1_inputs_json, inputs_json, results_json) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)',
                [(r.id, r.scan_id, r.kept_for, int(r.shown_by_v1), r.made_at.isoformat() if r.made_at else None,
                  int(r.readings_changed),
                  to_json(r.v1_inputs), r.inputs.model_dump_json() if r.inputs else None, to_json(r.results))
                 for r in results])
            conn.executemany('INSERT OR IGNORE INTO batch_scans (batch_id, scan_id, position) VALUES (?, ?, ?)',
                             [(batch_id, source.scan_id, position) for batch_id, position in batches])
            conn.execute(
                'INSERT INTO v1_scans (scan_id, v1_dataset_id, v1_session_ids, v1_batch_items, imported_at, notes_json) '
                'VALUES (?, ?, ?, ?, ?, ?)',
                (source.scan_id, source.v1_dataset_id, json.dumps(source.v1_session_ids),
                 json.dumps(source.v1_batch_items), source.imported_at.isoformat(), json.dumps(source.notes)))

    def source(self, scan_id: str) -> Optional[V1Scan]:
        with self.db.read() as conn:
            row = conn.execute('SELECT * FROM v1_scans WHERE scan_id = ?', (scan_id,)).fetchone()
        if row is None:
            return None
        return V1Scan(scan_id=row['scan_id'], v1_dataset_id=row['v1_dataset_id'],
                      v1_session_ids=json.loads(row['v1_session_ids']), v1_batch_items=json.loads(row['v1_batch_items']),
                      imported_at=row['imported_at'], notes=json.loads(row['notes_json']))

    def results(self, scan_id: str) -> List[V1Result]:
        """Newest first."""
        with self.db.read() as conn:
            rows = conn.execute('SELECT * FROM v1_results WHERE scan_id = ? ORDER BY made_at DESC, id',
                                (scan_id,)).fetchall()
        return [V1Result(id=r['id'], scan_id=r['scan_id'], kept_for=r['kept_for'],
                         shown_by_v1=bool(r['shown_by_v1']), made_at=r['made_at'],
                         readings_changed=bool(r['readings_changed']), v1_inputs=json.loads(r['v1_inputs_json']),
                         inputs=json.loads(r['inputs_json']) if r['inputs_json'] else None,
                         results=json.loads(r['results_json']))
                for r in rows]
