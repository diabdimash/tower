# backend/store/v1_imports.py
"""Where imported scans came from in v1, and v1's results for them."""

import json
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from backend.domain.fatigue_assessment import FlawInputs
from backend.domain.v1_import import V1FatigueResult, V1Flaw, V1HistogramChoice, V1Result, V1Scan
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
            for i in range(0, len(ids), 500):   # older SQLite builds take at most 999 bound values at once
                chunk = ids[i:i + 500]
                found |= {r[0] for r in conn.execute(
                    f"SELECT v1_dataset_id FROM v1_scans WHERE v1_dataset_id IN ({', '.join('?' * len(chunk))})",
                    chunk)}
        return found

    def flaws_imported(self, v1_session_ids: Iterable[str]) -> set:
        """Which of these v1 fatigue sessions are already imported."""
        ids = list(v1_session_ids)
        with self.db.read() as conn:   # in chunks of 500, as above
            return {r[0] for i in range(0, len(ids), 500) for r in conn.execute(
                f"SELECT v1_session_id FROM v1_flaws WHERE v1_session_id IN ({', '.join('?' * len(ids[i:i + 500]))})",
                ids[i:i + 500])}

    def flaw_ids(self) -> List[str]:
        """Every imported flaw, in batch order where it has one."""
        with self.db.read() as conn:
            rows = conn.execute(
                'SELECT v.flaw_id FROM v1_flaws v LEFT JOIN flaw_batch_flaws f ON f.flaw_id = v.flaw_id '
                'LEFT JOIN flaw_batches b ON b.id = f.batch_id GROUP BY v.flaw_id '
                'ORDER BY MIN(b.created_at) IS NULL, MIN(b.created_at), MIN(f.position), v.imported_at').fetchall()
        return [r['flaw_id'] for r in rows]

    def record_flaw(self, source: V1Flaw, result: Optional[V1FatigueResult],
                    batch: Optional[Tuple[str, int]]) -> None:
        """The flaw's v1 result, its batch place, and where it came from, in one transaction; v1_flaws last."""
        with self.db.transaction() as conn:
            if result is not None:
                conn.execute(
                    'INSERT OR REPLACE INTO v1_fatigue_results (id, flaw_id, made_at, v1_inputs_json, inputs_json, '
                    'histogram_json, results_json) VALUES (?, ?, ?, ?, ?, ?, ?)',
                    (result.id, result.flaw_id, result.made_at.isoformat() if result.made_at else None,
                     to_json(result.v1_inputs), result.inputs.model_dump_json() if result.inputs else None,
                     result.histogram.model_dump_json(), to_json(result.results)))
            if batch is not None:
                conn.execute('INSERT OR IGNORE INTO flaw_batch_flaws (batch_id, flaw_id, position) VALUES (?, ?, ?)',
                             (batch[0], source.flaw_id, batch[1]))
            conn.execute('INSERT INTO v1_flaws (flaw_id, v1_session_id, imported_at, notes_json) VALUES (?, ?, ?, ?)',
                         (source.flaw_id, source.v1_session_id, source.imported_at.isoformat(),
                          json.dumps(source.notes)))

    def flaw_source(self, flaw_id: str) -> Optional[V1Flaw]:
        with self.db.read() as conn:
            row = conn.execute('SELECT * FROM v1_flaws WHERE flaw_id = ?', (flaw_id,)).fetchone()
        if row is None:
            return None
        return V1Flaw(flaw_id=row['flaw_id'], v1_session_id=row['v1_session_id'], imported_at=row['imported_at'],
                      notes=json.loads(row['notes_json']))

    def latest_fatigue_results(self) -> Dict[str, Dict[str, Any]]:
        """Flaw id -> the results of the newest result v1 showed for it, for every imported flaw that has one."""
        with self.db.read() as conn:
            rows = conn.execute('SELECT flaw_id, results_json FROM (SELECT *, ROW_NUMBER() OVER (PARTITION BY flaw_id '
                                'ORDER BY made_at DESC, id) AS newest FROM v1_fatigue_results) WHERE newest = 1').fetchall()
        return {r['flaw_id']: json.loads(r['results_json']) for r in rows}

    def fatigue_results(self, flaw_id: str) -> List[V1FatigueResult]:
        with self.db.read() as conn:
            rows = conn.execute('SELECT * FROM v1_fatigue_results WHERE flaw_id = ? ORDER BY made_at DESC, id',
                                (flaw_id,)).fetchall()
        return [V1FatigueResult(
            id=r['id'], flaw_id=r['flaw_id'], made_at=r['made_at'], v1_inputs=json.loads(r['v1_inputs_json']),
            inputs=FlawInputs.model_validate_json(r['inputs_json']) if r['inputs_json'] else None,
            histogram=V1HistogramChoice.model_validate_json(r['histogram_json']),
            results=json.loads(r['results_json'])) for r in rows]

    def add_fatigue_results(self, results: Sequence[V1FatigueResult]) -> None:
        """v1 fatigue results a flaw received in a .flaw carries (M8 slice 10); one already kept is left as it is."""
        with self.db.transaction() as conn:
            conn.executemany(
                'INSERT OR IGNORE INTO v1_fatigue_results (id, flaw_id, made_at, v1_inputs_json, inputs_json, '
                'histogram_json, results_json) VALUES (?, ?, ?, ?, ?, ?, ?)',
                [(r.id, r.flaw_id, r.made_at.isoformat() if r.made_at else None, to_json(r.v1_inputs),
                  r.inputs.model_dump_json() if r.inputs else None, r.histogram.model_dump_json(), to_json(r.results))
                 for r in results])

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

    def add_source(self, source: V1Scan) -> None:
        """Where a scan received in a v1 package came from in v1, with its notes; one already recorded stays."""
        with self.db.transaction() as conn:
            conn.execute(
                'INSERT OR IGNORE INTO v1_scans (scan_id, v1_dataset_id, v1_session_ids, v1_batch_items, imported_at, '
                'notes_json) VALUES (?, ?, ?, ?, ?, ?)',
                (source.scan_id, source.v1_dataset_id, json.dumps(source.v1_session_ids),
                 json.dumps(source.v1_batch_items), source.imported_at.isoformat(), json.dumps(source.notes)))

    def add_results(self, results: Sequence[V1Result]) -> None:
        """v1 results a scan received in a package carries (M7); one already kept is left as it is."""
        with self.db.transaction() as conn:
            conn.executemany(
                'INSERT OR IGNORE INTO v1_results (id, scan_id, kept_for, shown_by_v1, made_at, readings_changed, '
                'v1_inputs_json, inputs_json, results_json) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)',
                [(r.id, r.scan_id, r.kept_for, int(r.shown_by_v1), r.made_at.isoformat() if r.made_at else None,
                  int(r.readings_changed), to_json(r.v1_inputs), r.inputs.model_dump_json() if r.inputs else None,
                  to_json(r.results)) for r in results])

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
