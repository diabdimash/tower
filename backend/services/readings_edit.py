# backend/services/readings_edit.py
"""
Saving edits to a scan's readings as a new version (ADR 0008), merged
reading by reading with anything saved since the editor's base version
(backend/domain/readings_edit.py).
"""

import threading
from collections import defaultdict
from typing import DefaultDict, List, Optional

import numpy as np

from backend.domain.readings_edit import CellValue, EditConflict, EditOutcome, ReadingsEdit
from backend.domain.scan import ReadingsVersion, ScanGrid
from backend.store.scans import ReadingsMoved, ScanStore

MAX_OTHERS = 10_000    # beyond this the editor reloads the readings rather than patching them
SAVE_ATTEMPTS = 5      # against saves from another process; ones in this process queue (see save)


class RejectedEdit(ValueError):
    """An edit names a reading the scan doesn't have, or the same reading twice."""


class ReadingsBusy(Exception):
    """Other saves kept landing first; try again."""


class ReadingsReshaped(Exception):
    """
    The readings were compressed since the version the edit was made on, so
    they have another number of readings round the pipe: the edit is refused,
    never merged (no reading of the old shape is one of the new).
    """


class ReadingsEditService:
    def __init__(self, scans: ScanStore):
        self.scans = scans
        self._locks: DefaultDict[str, threading.Lock] = defaultdict(threading.Lock)
        self._locks_lock = threading.Lock()

    def versions(self, scan_id: str) -> List[ReadingsVersion]:
        return self.scans.versions(scan_id)

    def save(self, scan_id: str, edit: ReadingsEdit) -> EditOutcome:
        # Saves to one scan from this process (the API's threads) take turns, so they merge one on top
        # of another instead of racing; the store's check on the current version still guards against
        # another process saving in between, and then the merge is simply done again.
        with self._lock(scan_id):
            for _ in range(SAVE_ATTEMPTS):
                try:
                    return self._save_once(scan_id, edit)
                except ReadingsMoved:
                    continue
        raise ReadingsBusy(f'{scan_id}: other saves kept landing first')

    def _lock(self, scan_id: str) -> threading.Lock:
        with self._locks_lock:
            return self._locks[scan_id]

    def _save_once(self, scan_id: str, edit: ReadingsEdit) -> EditOutcome:
        scan = self.scans.get(scan_id)
        rows = np.fromiter((c.row for c in edit.cells), dtype=np.int64, count=len(edit.cells))
        cols = np.fromiter((c.col for c in edit.cells), dtype=np.int64, count=len(edit.cells))
        yours = np.array([np.nan if c.value is None else c.value for c in edit.cells], dtype=np.float64)
        base = self.scans.grid(scan_id, edit.base)
        if base.shape != (scan.n_rows, scan.n_cols):
            raise ReadingsReshaped(f'the readings were compressed to {scan.n_cols} round the pipe since these edits '
                                   f'were made on {base.shape[1]}; they were not saved. Open the scan again to edit '
                                   'the compressed readings')
        _check_cells(rows, cols, scan.n_rows, scan.n_cols)

        current = base if edit.base == scan.fingerprint else self.scans.grid(scan_id)
        was, now = base.readings[rows, cols], current.readings[rows, cols]
        untouched = _same(now, was)            # nobody else changed it
        already = _same(now, yours)            # it already is what was sent
        conflict = ~untouched & ~already

        conflicts = [EditConflict(row=int(r), col=int(c), base=_reading(b), theirs=_reading(t), yours=_reading(y))
                     for r, c, b, t, y in zip(rows[conflict], cols[conflict], was[conflict], now[conflict],
                                              yours[conflict])]
        others, reload = _others(base, current, set(zip(rows[conflict].tolist(), cols[conflict].tolist())))
        if conflicts:
            return EditOutcome(outcome='conflict', scan=scan, others=others, reload=reload, conflicts=conflicts)

        apply = untouched & ~already
        if not apply.any():
            return EditOutcome(outcome='unchanged', scan=scan, others=others, reload=reload, conflicts=[])
        readings = current.readings.copy()
        readings[rows[apply], cols[apply]] = yours[apply]
        grid = ScanGrid.build(current.row_labels, current.column_labels, readings)
        saved = self.scans.save_readings(scan_id, grid, replacing=current.fingerprint, changed=int(apply.sum()))
        return EditOutcome(outcome='saved', scan=saved, others=others, reload=reload, conflicts=[])


def _check_cells(rows: np.ndarray, cols: np.ndarray, n_rows: int, n_cols: int) -> None:
    outside = (rows >= n_rows) | (cols >= n_cols)
    if outside.any():
        i = int(np.argmax(outside))
        raise RejectedEdit(f'row {rows[i]}, column {cols[i]} is outside the scan ({n_rows} x {n_cols})')
    flat = rows * n_cols + cols
    if np.unique(flat).size != flat.size:
        raise RejectedEdit('the same reading is edited more than once')


def _same(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    return (a == b) | (np.isnan(a) & np.isnan(b))


def _reading(value: float) -> Optional[float]:
    return None if np.isnan(value) else float(value)


def _others(base: ScanGrid, current: ScanGrid, skip: set) -> tuple:
    """Readings saved elsewhere since the base, as cells - or reload=True when there are too many."""
    if base is current:
        return [], False
    rows, cols = np.nonzero(~_same(base.readings, current.readings))
    if rows.size > MAX_OTHERS:
        return [], True
    values = current.readings[rows, cols]
    return [CellValue(row=int(r), col=int(c), value=_reading(v))
            for r, c, v in zip(rows, cols, values) if (int(r), int(c)) not in skip], False
