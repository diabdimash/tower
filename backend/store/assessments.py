# backend/store/assessments.py
"""
Assessments: one row each, plus one summary row per window per check.
Window detail is never stored (ADR 0003).

Only a scan's newest KEEP_FULL assessments keep every window row. An older one
keeps its row, so its answers, inputs and engine version stay, and per check only
the window its answer comes from (its worst, the first on a tie); the number of
windows each check had is kept in window_counts_json, which is NULL while every
row is there. Window rows are most of an assessment's size (about 0.5 MB each),
so this bounds a scan's assessments at about KEEP_FULL x that however often it
is assessed again.
"""

import dataclasses
import enum
import json
from typing import Any, Dict, List, Optional, Sequence

import numpy as np

from backend.domain.assessment import Assessment, AssessmentInputs, WindowSummary
from backend.domain.origin import Origin
from backend.store.database import Database


KEEP_FULL = 5   # a scan's newest assessments that keep every window row


class AssessmentNotFound(KeyError):
    pass


# Which assessments of a scan (or of every scan) are past the newest KEEP_FULL
_OLDER = ('SELECT id FROM (SELECT id, ROW_NUMBER() OVER (PARTITION BY scan_id ORDER BY created_at DESC, id DESC) AS n '
          'FROM assessments {where}) WHERE n > {keep}')
# Mark them, with each check's window count, before their rows go
_COUNT = ('UPDATE assessments SET window_counts_json = (SELECT json_group_object(check_name, n) FROM '
          '(SELECT check_name, COUNT(*) AS n FROM assessment_windows w WHERE w.assessment_id = assessments.id '
          'GROUP BY check_name)) WHERE window_counts_json IS NULL AND id IN ({older})')
# Of a marked assessment's rows keep each check's worst window, as the results pick it
# (lowest remaining life, the first window on a tie; a NaN life is stored as NULL)
_TRIM = ('DELETE FROM assessment_windows WHERE assessment_id IN (SELECT id FROM assessments WHERE '
         'window_counts_json IS NOT NULL {also}) AND rowid NOT IN (SELECT rowid FROM (SELECT rowid, ROW_NUMBER() '
         'OVER (PARTITION BY assessment_id, check_name ORDER BY remaining_life_years IS NULL, remaining_life_years, '
         'window_num) AS r, remaining_life_years AS y FROM assessment_windows) WHERE r = 1 AND y IS NOT NULL)')



def slim_all(keep: int) -> tuple:
    """The same for every scan at once, keeping each scan's newest `keep` whole: the statements of the migration that brought the rule in."""
    return _COUNT.format(older=_OLDER.format(where='', keep=keep)), _TRIM.format(also='')


def plain(value: Any) -> Any:
    """Engine output as plain JSON values: dataclasses, enums and numpy values converted, NaN kept."""
    if isinstance(value, dict):
        return {str(k): plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [plain(v) for v in value]
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        return {f.name: plain(getattr(value, f.name)) for f in dataclasses.fields(value)}
    if isinstance(value, enum.Enum):
        return plain(value.value)
    if isinstance(value, np.ndarray):
        return plain(value.tolist())
    if isinstance(value, np.generic):
        return value.item()
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    raise TypeError(f'cannot store a {type(value).__name__}')


def to_json(value: Any) -> str:
    return json.dumps(plain(value))


class AssessmentStore:
    def __init__(self, db: Database):
        self.db = db

    def save(self, assessment: Assessment, windows: Sequence[WindowSummary],
             window_counts: Optional[Dict[str, int]] = None) -> None:
        """
        The assessment and its window rows, or nothing; then the scan's assessments past its
        newest KEEP_FULL keep only their worst windows. window_counts is given for one received
        that way already (a package carries it), else every window is given.
        """
        with self.db.transaction() as conn:
            conn.execute(
                'INSERT INTO assessments (id, scan_id, created_at, engine_version, scan_fingerprint, '
                'inputs_fingerprint, inputs_json, results_json, seconds, origin_json, window_counts_json) '
                'VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                (assessment.id, assessment.scan_id, assessment.created_at.isoformat(), assessment.engine_version,
                 assessment.scan_fingerprint, assessment.inputs_fingerprint,
                 assessment.inputs.model_dump_json(), to_json(assessment.results), assessment.seconds,
                 assessment.origin.model_dump_json() if assessment.origin else None,
                 json.dumps(window_counts) if window_counts is not None else None))
            conn.executemany(
                'INSERT INTO assessment_windows (assessment_id, check_name, window_num, position_mm, '
                'remaining_life_years, values_json, sensitivity_years) VALUES (?, ?, ?, ?, ?, ?, ?)',
                [(assessment.id, w.check, w.window_num, w.position_mm, w.remaining_life_years, to_json(w.values),
                  w.sensitivity_remaining_life_years)
                 for w in windows])
            self._slim(conn, assessment.scan_id)

    @staticmethod
    def _slim(conn, scan_id: str) -> None:
        conn.execute(_COUNT.format(older=_OLDER.format(where='WHERE scan_id = ?', keep=KEEP_FULL)), (scan_id,))
        conn.execute(_TRIM.format(also='AND scan_id = ?'), (scan_id,))

    def window_counts(self, assessment_id: str) -> Optional[Dict[str, int]]:
        """Each check's number of windows when only the worst are kept; None while every window row is."""
        with self.db.read() as conn:
            row = conn.execute('SELECT window_counts_json FROM assessments WHERE id = ?', (assessment_id,)).fetchone()
        if row is None:
            raise AssessmentNotFound(assessment_id)
        return json.loads(row[0]) if row[0] is not None else None

    def get(self, assessment_id: str) -> Assessment:
        with self.db.read() as conn:
            row = conn.execute('SELECT * FROM assessments WHERE id = ?', (assessment_id,)).fetchone()
        if row is None:
            raise AssessmentNotFound(assessment_id)
        return _assessment(row)

    def exists(self, assessment_id: str) -> bool:
        with self.db.read() as conn:
            return conn.execute('SELECT 1 FROM assessments WHERE id = ?', (assessment_id,)).fetchone() is not None

    def for_scan(self, scan_id: str) -> List[Assessment]:
        """Oldest first."""
        with self.db.read() as conn:
            rows = conn.execute('SELECT * FROM assessments WHERE scan_id = ? ORDER BY created_at, id',
                                (scan_id,)).fetchall()
        return [_assessment(r) for r in rows]

    def latest(self, scan_id: str) -> Optional[Assessment]:
        with self.db.read() as conn:
            row = conn.execute('SELECT * FROM assessments WHERE scan_id = ? ORDER BY created_at DESC, id DESC '
                               'LIMIT 1', (scan_id,)).fetchone()
        return _assessment(row) if row else None

    def latest_per_scan(self) -> Dict[str, Assessment]:
        """Scan id -> its newest assessment."""
        with self.db.read() as conn:
            rows = conn.execute(
                'SELECT * FROM (SELECT *, ROW_NUMBER() OVER (PARTITION BY scan_id ORDER BY created_at DESC, id DESC) '
                'AS newest FROM assessments) WHERE newest = 1').fetchall()
        return {r['scan_id']: _assessment(r) for r in rows}

    def windows(self, assessment_id: str, check: Optional[str] = None) -> List[WindowSummary]:
        sql = 'SELECT * FROM assessment_windows WHERE assessment_id = ?'
        args: tuple = (assessment_id,)
        if check is not None:
            sql += ' AND check_name = ?'
            args += (check,)
        with self.db.read() as conn:
            rows = conn.execute(sql + ' ORDER BY check_name, window_num', args).fetchall()
        return [_window(r) for r in rows]

    def window(self, assessment_id: str, check: str, window_num: int) -> WindowSummary:
        with self.db.read() as conn:
            row = conn.execute('SELECT * FROM assessment_windows WHERE assessment_id = ? AND check_name = ? '
                               'AND window_num = ?', (assessment_id, check, window_num)).fetchone()
        if row is None:
            raise AssessmentNotFound(f'{assessment_id} {check} window {window_num}')
        return _window(row)


def _assessment(row) -> Assessment:
    return Assessment(
        id=row['id'], scan_id=row['scan_id'], created_at=row['created_at'], engine_version=row['engine_version'],
        scan_fingerprint=row['scan_fingerprint'], inputs_fingerprint=row['inputs_fingerprint'],
        inputs=AssessmentInputs.model_validate_json(row['inputs_json']),
        results=json.loads(row['results_json']), seconds=row['seconds'],
        origin=Origin.model_validate_json(row['origin_json']) if row['origin_json'] else None)


def _window(row) -> WindowSummary:
    return WindowSummary(check=row['check_name'], window_num=row['window_num'], position_mm=row['position_mm'],
                         remaining_life_years=row['remaining_life_years'], values=json.loads(row['values_json']),
                         sensitivity_remaining_life_years=row['sensitivity_years'])
