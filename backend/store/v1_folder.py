# backend/store/v1_folder.py
"""
Read-only access to a v1 data folder (ADR 0004). The database is opened
immutable (or read-only while v1 has it open) and readings are only ever
read, so v1 stays exactly as it was and stays usable.
"""

import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional

import pandas as pd

from backend.domain.scan import ScanGrid

V1_DATABASE = 'metadata.db'


class NotAV1DataFolder(Exception):
    pass


# v1's batch screen lists a batch's items ORDER BY created_at alone (display_order
# is never set: every item of each of v1's batches has the same one), and items
# added in the same second come back as inserted, so the rowid breaks the tie.
_ITEM_ORDER = "COALESCE({t}.created_at, ''), {t}.rowid"


class V1Folder:
    def __init__(self, root: Path):
        self.root = Path(root).resolve()
        if not (self.root / V1_DATABASE).is_file():
            raise NotAV1DataFolder(f'{self.root} has no {V1_DATABASE}')

    @contextmanager
    def _read(self) -> Iterator[sqlite3.Connection]:
        # v1's database is in WAL mode. Opened read-only, SQLite still makes its -wal and -shm files
        # when they aren't there, and can't remove them after; so when they aren't (v1 isn't running,
        # and closed cleanly), it is opened as immutable, and nothing in the folder changes. When they
        # are, v1 may be writing: read-only then reads what v1 has written so far.
        db = self.root / V1_DATABASE
        live = all(db.with_name(db.name + end).exists() for end in ('-wal', '-shm'))
        conn = sqlite3.connect(db.as_uri() + ('?mode=ro' if live else '?immutable=1'), uri=True, timeout=30)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()

    def _rows(self, sql: str, *args) -> List[Dict[str, Any]]:
        with self._read() as conn:
            return [dict(r) for r in conn.execute(sql, args).fetchall()]

    # ------------------------------------------------------------ whole folder
    def datasets(self) -> List[Dict[str, Any]]:
        return self._rows('SELECT id, source_filename, row_count, col_count, grid_hash FROM datasets')

    def sessions(self) -> List[Dict[str, Any]]:
        return self._rows('SELECT id, name, dataset_id, source_batch_item_id, current_inputs, updated_at FROM sessions')

    def batches(self) -> List[Dict[str, Any]]:
        return self._rows('SELECT id, name, description, created_at FROM batch_sessions ORDER BY created_at, id')

    def batch_items(self) -> List[Dict[str, Any]]:
        """Each batch's items in the order v1's batch screen lists them (see _ITEM_ORDER)."""
        return self._rows('SELECT b.id, b.batch_session_id, b.dataset_id, b.filename '
                          'FROM batch_items b JOIN batch_sessions s ON s.id = b.batch_session_id '
                          'ORDER BY s.created_at, s.id, ' + _ITEM_ORDER.format(t='b'))

    def presets(self) -> List[Dict[str, Any]]:
        return self._rows('SELECT * FROM presets ORDER BY category, name')

    def preset_named(self, name: str) -> Optional[Dict[str, Any]]:
        rows = self._rows('SELECT * FROM presets WHERE name = ? ORDER BY created_at, id', name)
        return rows[0] if rows else None

    def fatigue_sessions(self) -> List[Dict[str, Any]]:
        """Batch sessions first, in batch order, then single sessions oldest first."""
        return self._rows('SELECT f.* FROM fatigue_sessions f LEFT JOIN fatigue_batch_sessions b ON b.id = f.batch_id '
                          'ORDER BY b.id IS NULL, b.created_at, b.id, f.batch_sort_order, f.created_at, f.id')

    def fatigue_batch_order(self, batch_id: str) -> List[str]:
        """A fatigue batch's sessions as v1 lists them (FatigueService.list_sessions): by sort order, then when made."""
        return [r['id'] for r in self._rows('SELECT id FROM fatigue_sessions WHERE batch_id = ? '
                                            'ORDER BY batch_sort_order, created_at', batch_id)]

    def fatigue_batches(self) -> List[Dict[str, Any]]:
        return self._rows('SELECT id, name, description, created_at FROM fatigue_batch_sessions '
                          'ORDER BY created_at, id')

    def fatigue_presets(self) -> List[Dict[str, Any]]:
        return self._rows('SELECT * FROM fatigue_presets ORDER BY name')

    def has_readings(self, dataset_id: str) -> bool:
        return (self.root / 'datasets' / dataset_id / 'data.parquet').is_file()

    # ------------------------------------------------------------ one dataset
    def dataset(self, dataset_id: str) -> Dict[str, Any]:
        rows = self._rows('SELECT * FROM datasets WHERE id = ?', dataset_id)
        if not rows:
            raise KeyError(f'v1 dataset {dataset_id}')
        return rows[0]

    def sessions_for(self, dataset_id: str) -> List[Dict[str, Any]]:
        """Most recently changed first."""
        return self._rows('SELECT * FROM sessions WHERE dataset_id = ? ORDER BY updated_at DESC, id', dataset_id)

    def batch_items_for(self, dataset_id: str) -> List[Dict[str, Any]]:
        """With `position`: the item's place in its batch as v1's batch screen lists it, from 0."""
        return self._rows('SELECT b.*, (SELECT COUNT(*) FROM batch_items o WHERE o.batch_session_id = b.batch_session_id '
                          "AND (COALESCE(o.created_at, '') < COALESCE(b.created_at, '') "
                          "OR (COALESCE(o.created_at, '') = COALESCE(b.created_at, '') AND o.rowid < b.rowid))) "
                          'AS position FROM batch_items b WHERE b.dataset_id = ? ORDER BY ' + _ITEM_ORDER.format(t='b'),
                          dataset_id)

    def analysis(self, analysis_id: Optional[str]) -> Optional[Dict[str, Any]]:
        rows = self._rows("SELECT * FROM analyses WHERE id = ? AND status = 'complete'", analysis_id)
        return rows[0] if rows else None

    def latest_batch_analysis(self, batch_item_id: str) -> Optional[Dict[str, Any]]:
        """The latest batch run v1 tagged with the item (older batch runs were not always tagged)."""
        return self._latest('batch_item_id = ? AND session_id IS NULL', batch_item_id)

    def latest_analysis_on(self, dataset_id: str) -> Optional[Dict[str, Any]]:
        """The newest run on these readings, whatever v1 tagged it with."""
        return self._latest('dataset_id = ?', dataset_id)

    def latest_session_analysis(self, session_id: str) -> Optional[Dict[str, Any]]:
        return self._latest('session_id = ?', session_id)

    def _latest(self, where: str, *args) -> Optional[Dict[str, Any]]:
        rows = self._rows(f"SELECT * FROM analyses WHERE {where} AND status = 'complete' "
                          'ORDER BY COALESCE(completed_at, started_at, created_at) DESC, id LIMIT 1', *args)
        return rows[0] if rows else None

    def fatigue_session(self, session_id: str) -> Dict[str, Any]:
        rows = self._rows('SELECT * FROM fatigue_sessions WHERE id = ?', session_id)
        if not rows:
            raise KeyError(f'v1 fatigue session {session_id}')
        return rows[0]

    def fatigue_analysis(self, analysis_id: Optional[str]) -> Optional[Dict[str, Any]]:
        rows = self._rows('SELECT * FROM fatigue_analyses WHERE id = ?', analysis_id)
        return rows[0] if rows else None

    def grid(self, dataset_id: str) -> ScanGrid:
        """
        v1 keeps a scan as data.parquet: the first column is the row labels
        (axial positions), the rest one column per circumferential position.
        """
        return grid_from_v1_frame(pd.read_parquet(self.root / 'datasets' / dataset_id / 'data.parquet'))


def grid_from_v1_frame(frame: pd.DataFrame) -> ScanGrid:
    """A v1 dataset's frame (its data.parquet) as readings: row labels first, a column per circumferential position."""
    frame = frame[[c for c in frame.columns if not str(c).startswith('_')]]   # v1's row ids, if any
    return ScanGrid.build(frame.iloc[:, 0], frame.columns[1:],
                          frame.iloc[:, 1:].apply(pd.to_numeric, errors='coerce').to_numpy(dtype=float))


def loads(value: Optional[str]) -> Optional[Dict[str, Any]]:
    return json.loads(value) if value else None
