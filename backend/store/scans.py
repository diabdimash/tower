# backend/store/scans.py
"""
Scans: a row in the scans table plus the readings in scans/<id>.parquet.
"""

import json
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

from backend.domain.assessment import AssessmentInputs
from backend.domain.scan import Scan, ScanGrid
from backend.store.database import Database

ROW_LABEL_COLUMN = 'row_label'
COLUMN_LABELS_KEY = b'tower.column_labels'


class ScanNotFound(KeyError):
    pass


class ScanStore:
    def __init__(self, db: Database, folder: Path):
        self.db = db
        self.folder = Path(folder)
        self.folder.mkdir(parents=True, exist_ok=True)

    def _path(self, scan_id: str) -> Path:
        return self.folder / f'{scan_id}.parquet'

    def add(self, name: str, grid: ScanGrid, source_filename: Optional[str] = None,
            scan_id: Optional[str] = None) -> Scan:
        """A new scan; an import passes the id, so it can tell whether a scan was already added."""
        scan = Scan(
            id=scan_id or uuid.uuid4().hex,
            name=name,
            source_filename=source_filename,
            n_rows=grid.shape[0],
            n_cols=grid.shape[1],
            fingerprint=grid.fingerprint,
            created_at=datetime.now(timezone.utc),
        )
        path = self._path(scan.id)
        _write_grid(path, grid)
        try:
            with self.db.transaction() as conn:
                conn.execute(
                    'INSERT INTO scans (id, name, source_filename, n_rows, n_cols, fingerprint, created_at) '
                    'VALUES (?, ?, ?, ?, ?, ?, ?)',
                    (scan.id, scan.name, scan.source_filename, scan.n_rows, scan.n_cols,
                     scan.fingerprint, scan.created_at.isoformat()))
        except BaseException:
            path.unlink(missing_ok=True)
            raise
        return scan

    def get(self, scan_id: str) -> Scan:
        with self.db.read() as conn:
            row = conn.execute('SELECT * FROM scans WHERE id = ?', (scan_id,)).fetchone()
        if row is None:
            raise ScanNotFound(scan_id)
        return Scan(**dict(row))

    def exists(self, scan_id: str) -> bool:
        with self.db.read() as conn:
            return conn.execute('SELECT 1 FROM scans WHERE id = ?', (scan_id,)).fetchone() is not None

    def list(self) -> List[Scan]:
        with self.db.read() as conn:
            rows = conn.execute('SELECT * FROM scans ORDER BY created_at, id').fetchall()
        return [Scan(**dict(r)) for r in rows]

    def grid(self, scan_id: str) -> ScanGrid:
        self.get(scan_id)   # ScanNotFound for an unknown id, rather than a missing-file error
        return _read_grid(self._path(scan_id))

    def set_inputs(self, scan_id: str, inputs: AssessmentInputs) -> None:
        """The inputs the scan is assessed with from now on."""
        with self.db.transaction() as conn:
            if conn.execute('UPDATE scans SET inputs_json = ? WHERE id = ?',
                            (inputs.model_dump_json(), scan_id)).rowcount == 0:
                raise ScanNotFound(scan_id)

    def inputs(self, scan_id: str) -> Optional[AssessmentInputs]:
        """The scan's current inputs; None until set."""
        with self.db.read() as conn:
            row = conn.execute('SELECT inputs_json FROM scans WHERE id = ?', (scan_id,)).fetchone()
        if row is None:
            raise ScanNotFound(scan_id)
        return AssessmentInputs.model_validate_json(row['inputs_json']) if row['inputs_json'] else None

    def delete(self, scan_id: str) -> None:
        with self.db.transaction() as conn:   # its assessments go with it (ON DELETE CASCADE)
            if conn.execute('DELETE FROM scans WHERE id = ?', (scan_id,)).rowcount == 0:
                raise ScanNotFound(scan_id)
        # After the row is gone: a crash here leaves an orphan file, never a row without its readings
        self._path(scan_id).unlink(missing_ok=True)


def _write_grid(path: Path, grid: ScanGrid) -> None:
    columns = {ROW_LABEL_COLUMN: pa.array(grid.row_labels, type=pa.string())}
    for i in range(grid.shape[1]):
        columns[f'c{i}'] = pa.array(grid.readings[:, i], type=pa.float64())
    table = pa.table(columns).replace_schema_metadata(
        {COLUMN_LABELS_KEY: json.dumps(list(grid.column_labels)).encode('utf-8')})
    tmp = path.with_suffix('.parquet.tmp')
    pq.write_table(table, tmp)
    os.replace(tmp, path)   # never a half-written scan under the real name


def _read_grid(path: Path) -> ScanGrid:
    table = pq.read_table(path)
    column_labels = json.loads(table.schema.metadata[COLUMN_LABELS_KEY].decode('utf-8'))
    row_labels = table.column(ROW_LABEL_COLUMN).to_pylist()
    if column_labels:
        readings = np.column_stack([table.column(f'c{i}').to_numpy(zero_copy_only=False)
                                    for i in range(len(column_labels))])
    else:
        readings = np.empty((len(row_labels), 0))
    return ScanGrid.build(row_labels, column_labels, readings)
