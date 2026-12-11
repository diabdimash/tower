# backend/store/scans.py
"""
Scans: a row in the scans table, and every saved version of its readings
(ADR 0008) as scans/<id>/<fingerprint>.parquet, listed in readings_versions.

A version is never changed or removed while its scan exists: saving new
readings adds a version, and the scan's fingerprint moves to it. Saving
readings the scan already had (e.g. after undoing an edit) reuses that file.
"""

import json
import os
import re
import shutil
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import BinaryIO, Callable, Dict, List, Optional, Sequence, Tuple, Union

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

from backend.domain.assessment import AssessmentInputs
from backend.domain.origin import Origin
from backend.domain.scan import Compression, ReadingsVersion, Scan, ScanGrid
from backend.store.database import Database

READING_COLUMN = 'reading'                     # row by row, NaN for no reading
SHAPE_KEY = b'tower.shape'
ROW_LABELS_KEY = b'tower.row_labels'
COLUMN_LABELS_KEY = b'tower.column_labels'
LEGACY_ROW_LABEL_COLUMN = 'row_label'          # scans written before versions: one column per position


class ScanNotFound(KeyError):
    pass


class ReadingsVersionNotFound(KeyError):
    """The fingerprint isn't a saved version of this scan's readings."""


class ReadingsMissing(Exception):
    """The scan's readings file is gone from the data folder, or can't be read."""


class ReadingsMoved(Exception):
    """The scan's readings were saved by someone else since the version this save started from."""


class ScanStore:
    def __init__(self, db: Database, folder: Path):
        self.db = db
        self.folder = Path(folder)
        self.folder.mkdir(parents=True, exist_ok=True)
        self._move_legacy_files()

    def _path(self, scan_id: str, fingerprint: str) -> Path:
        return self._scan_folder(scan_id) / f'{_plain_name(fingerprint)}.parquet'

    def _scan_folder(self, scan_id: str) -> Path:
        # Ids can come from a received package. A name like '..' or 'C:/Users' must never
        # turn into a folder outside this one, which delete() would then remove.
        return self.folder / _plain_name(scan_id)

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
            version=1,
            created_at=datetime.now(timezone.utc),
        )
        path = self._path(scan.id, scan.fingerprint)
        write_grid(path, grid)
        try:
            with self.db.transaction() as conn:
                conn.execute(
                    'INSERT INTO scans (id, name, source_filename, n_rows, n_cols, fingerprint, version, created_at) '
                    'VALUES (?, ?, ?, ?, ?, ?, 1, ?)',
                    (scan.id, scan.name, scan.source_filename, scan.n_rows, scan.n_cols,
                     scan.fingerprint, scan.created_at.isoformat()))
                conn.execute('INSERT INTO readings_versions (scan_id, number, fingerprint, saved_at, changed) '
                             'VALUES (?, 1, ?, ?, 0)', (scan.id, scan.fingerprint, scan.created_at.isoformat()))
        except BaseException:
            shutil.rmtree(path.parent, ignore_errors=True)
            raise
        return scan

    def get(self, scan_id: str) -> Scan:
        with self.db.read() as conn:
            row = conn.execute(_SELECT + ' WHERE s.id = ?', (scan_id,)).fetchone()
        if row is None:
            raise ScanNotFound(scan_id)
        return Scan(**dict(row))

    def exists(self, scan_id: str) -> bool:
        with self.db.read() as conn:
            return conn.execute('SELECT 1 FROM scans WHERE id = ?', (scan_id,)).fetchone() is not None

    def list(self) -> List[Scan]:
        with self.db.read() as conn:
            rows = conn.execute(_SELECT + ' ORDER BY s.created_at, s.id').fetchall()
        return [Scan(**dict(r)) for r in rows]

    def grid(self, scan_id: str, fingerprint: Optional[str] = None) -> ScanGrid:
        """The current readings, or the saved version with this fingerprint."""
        scan = self.get(scan_id)   # ScanNotFound for an unknown id, rather than a missing-file error
        if fingerprint is not None and fingerprint != scan.fingerprint:
            with self.db.read() as conn:
                known = conn.execute('SELECT 1 FROM readings_versions WHERE scan_id = ? AND fingerprint = ?',
                                     (scan_id, fingerprint)).fetchone()
            if known is None:
                raise ReadingsVersionNotFound(f'{scan_id} has no saved readings {fingerprint}')
        path = self._path(scan_id, fingerprint or scan.fingerprint)
        if not path.exists():
            raise ReadingsMissing(f"the readings of {scan.name} are missing from the data folder ({path.name})")
        try:
            return read_grid(path)
        except (OSError, ValueError, KeyError) as e:   # pyarrow's errors are OSError and ValueError
            raise ReadingsMissing(f"the readings of {scan.name} can't be read ({path.name}): {e}") from e

    def save_readings(self, scan_id: str, grid: ScanGrid, replacing: str, changed: int,
                      compression: Optional[Compression] = None) -> Scan:
        """
        Save new readings as the scan's next version, provided its current
        readings are still `replacing` (a fingerprint); ReadingsMoved if not.
        Only compress changes the readings round the pipe (`compression` says how).
        """
        scan = self.get(scan_id)
        expected = (scan.n_rows, compression.to_cols if compression else scan.n_cols)
        if grid.shape != expected:
            raise ValueError(f'readings are {grid.shape}, the scan is {(scan.n_rows, scan.n_cols)}'
                             + (f', compressed to {expected[1]} round the pipe' if compression else ''))
        path = self._path(scan_id, grid.fingerprint)
        if not path.exists():   # written first: a crash leaves an unlisted file, never a listed one missing
            write_grid(path, grid)
        saved_at = datetime.now(timezone.utc).isoformat()
        with self.db.transaction() as conn:
            moved = conn.execute('UPDATE scans SET fingerprint = ?, version = version + 1, n_cols = ? '
                                 'WHERE id = ? AND fingerprint = ?',
                                 (grid.fingerprint, grid.shape[1], scan_id, replacing))
            if moved.rowcount == 0:
                if conn.execute('SELECT 1 FROM scans WHERE id = ?', (scan_id,)).fetchone() is None:
                    raise ScanNotFound(scan_id)
                raise ReadingsMoved(scan_id)
            number = conn.execute('SELECT version FROM scans WHERE id = ?', (scan_id,)).fetchone()[0]
            conn.execute('INSERT INTO readings_versions (scan_id, number, fingerprint, saved_at, changed, '
                         'compression_json, made_from) VALUES (?, ?, ?, ?, ?, ?, ?)',
                         (scan_id, number, grid.fingerprint, saved_at, changed,
                          compression.model_dump_json() if compression else None, replacing))
        return self.get(scan_id)

    def add_received(self, scan_id: str, name: str, source_filename: Optional[str],
                     versions: Sequence[Tuple[ReadingsVersion, ScanGrid]]) -> Scan:
        """
        A scan received from another machine, with its readings versions
        oldest first, each kept as given - its number, when it was saved, what it
        was made from, how it was made and where it came from. The last is current.
        """
        if not versions:
            raise ValueError('a scan needs its readings')
        current = versions[-1][1]
        scan = Scan(id=scan_id, name=name, source_filename=source_filename, n_rows=current.shape[0],
                    n_cols=current.shape[1], fingerprint=current.fingerprint, version=versions[-1][0].number,
                    created_at=datetime.now(timezone.utc))
        for version, grid in versions:   # files first: a crash leaves unlisted files, never a listed one missing
            if grid.fingerprint != version.fingerprint:
                raise ValueError(f'version {version.number} of {name} does not match its fingerprint')
            path = self._path(scan_id, version.fingerprint)
            if not path.exists():
                write_grid(path, grid)
        with self.db.transaction() as conn:
            conn.execute('INSERT INTO scans (id, name, source_filename, n_rows, n_cols, fingerprint, version, created_at) '
                         'VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
                         (scan.id, scan.name, scan.source_filename, scan.n_rows, scan.n_cols, scan.fingerprint,
                          scan.version, scan.created_at.isoformat()))
            conn.executemany(
                'INSERT INTO readings_versions (scan_id, number, fingerprint, saved_at, changed, compression_json, '
                'made_from, origin_json) VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
                [(scan_id, v.number, v.fingerprint, v.saved_at.isoformat(), v.changed,
                  v.compression.model_dump_json() if v.compression else None, v.made_from,
                  v.origin.model_dump_json() if v.origin else None) for v, _ in versions])
        return scan

    def add_versions(self, scan_id: str, versions: Sequence[Tuple[ReadingsVersion, ScanGrid]]) -> Dict[str, int]:
        """
        Readings versions received for a scan here (a merge), oldest first:
        each one this scan lacks is added under its next number, keeping when it
        was saved, what it was made from, how it was made and where it came from.
        The current readings don't change. Gives each fingerprint's number here.
        """
        known = {v.fingerprint: v.number for v in self.versions(scan_id)}
        new = []
        for version, grid in versions:
            if version.fingerprint in known or any(v.fingerprint == version.fingerprint for v, _ in new):
                continue
            if grid.fingerprint != version.fingerprint:
                raise ValueError(f'a received version of {scan_id} does not match its fingerprint')
            path = self._path(scan_id, version.fingerprint)
            if not path.exists():
                write_grid(path, grid)
            new.append((version, grid))
        if new:
            with self.db.transaction() as conn:
                last = conn.execute('SELECT MAX(number) FROM readings_versions WHERE scan_id = ?', (scan_id,)).fetchone()[0]
                rows = []
                for i, (v, _) in enumerate(new, start=(last or 0) + 1):
                    rows.append((scan_id, i, v.fingerprint, v.saved_at.isoformat(), v.changed,
                                 v.compression.model_dump_json() if v.compression else None, v.made_from,
                                 v.origin.model_dump_json() if v.origin else None))
                    known[v.fingerprint] = i
                conn.executemany(
                    'INSERT INTO readings_versions (scan_id, number, fingerprint, saved_at, changed, compression_json, '
                    'made_from, origin_json) VALUES (?, ?, ?, ?, ?, ?, ?, ?)', rows)
        return known

    def set_current(self, scan_id: str, fingerprint: str) -> Scan:
        """Make a version the scan already has its current readings (a merge, M7): its newest with that fingerprint."""
        grid = self.grid(scan_id, fingerprint)
        with self.db.transaction() as conn:
            row = conn.execute('SELECT MAX(number) FROM readings_versions WHERE scan_id = ? AND fingerprint = ?',
                               (scan_id, fingerprint)).fetchone()
            if row[0] is None:
                raise ReadingsVersionNotFound(f'{scan_id} has no readings {fingerprint}')
            conn.execute('UPDATE scans SET fingerprint = ?, version = ?, n_cols = ? WHERE id = ?',
                         (fingerprint, row[0], grid.shape[1], scan_id))
        return self.get(scan_id)

    def readings_file(self, scan_id: str, fingerprint: str) -> Path:
        """Where a readings version of the scan is kept (it may be missing for a version saved before ADR 0008)."""
        return self._path(scan_id, fingerprint)

    def versions(self, scan_id: str) -> List[ReadingsVersion]:
        """Every saved version, oldest first."""
        self.get(scan_id)
        with self.db.read() as conn:
            rows = conn.execute('SELECT number, fingerprint, saved_at, changed, compression_json, made_from, origin_json '
                                'FROM readings_versions WHERE scan_id = ? ORDER BY number', (scan_id,)).fetchall()
        return [_version(r) for r in rows]

    def compressions(self, scan_ids: Optional[Sequence[str]] = None) -> Dict[str, Compression]:
        """Each scan's newest compress (a scan never compressed is left out)."""
        with self.db.read() as conn:
            rows = conn.execute(
                'SELECT v.scan_id, v.compression_json FROM readings_versions v JOIN scans s ON s.id = v.scan_id '
                'WHERE v.compression_json IS NOT NULL AND v.number <= s.version ORDER BY v.number').fetchall()
        wanted = set(scan_ids) if scan_ids is not None else None
        return {r[0]: Compression.model_validate_json(r[1]) for r in rows if wanted is None or r[0] in wanted}

    def version_numbers(self, scan_id: str) -> Dict[str, int]:
        """Fingerprint -> the first version that had those readings."""
        numbers: Dict[str, int] = {}
        for version in self.versions(scan_id):
            numbers.setdefault(version.fingerprint, version.number)
        return numbers

    def all_version_numbers(self) -> Dict[str, Dict[str, int]]:
        """version_numbers for every scan at once."""
        with self.db.read() as conn:
            rows = conn.execute('SELECT scan_id, fingerprint, MIN(number) FROM readings_versions '
                                'GROUP BY scan_id, fingerprint').fetchall()
        numbers: Dict[str, Dict[str, int]] = {}
        for scan_id, fingerprint, number in rows:
            numbers.setdefault(scan_id, {})[fingerprint] = number
        return numbers

    def all_inputs(self) -> Dict[str, Optional[AssessmentInputs]]:
        """Every scan's current inputs at once."""
        with self.db.read() as conn:
            rows = conn.execute('SELECT id, inputs_json FROM scans').fetchall()
        return {r['id']: AssessmentInputs.model_validate_json(r['inputs_json']) if r['inputs_json'] else None
                for r in rows}

    def set_inputs(self, scan_id: str, inputs: AssessmentInputs) -> None:
        """The inputs the scan is assessed with from now on."""
        with self.db.transaction() as conn:
            if conn.execute('UPDATE scans SET inputs_json = ? WHERE id = ?',
                            (inputs.derived().model_dump_json(), scan_id)).rowcount == 0:
                raise ScanNotFound(scan_id)

    def change_inputs(self, scan_id: str, change: Callable[[Optional[AssessmentInputs], Optional[str]],
                                                         Tuple[AssessmentInputs, Optional[str]]]
                      ) -> Tuple[AssessmentInputs, Optional[str]]:
        """
        Read the scan's inputs and preset id, and store what change makes of
        them, under one write lock: a change saved meanwhile by another window
        or process is never overwritten by one made from an older read.
        """
        with self.db.transaction() as conn:
            row = conn.execute('SELECT inputs_json, inputs_preset_id FROM scans WHERE id = ?', (scan_id,)).fetchone()
            if row is None:
                raise ScanNotFound(scan_id)
            current = AssessmentInputs.model_validate_json(row['inputs_json']) if row['inputs_json'] else None
            inputs, preset_id = change(current, row['inputs_preset_id'])
            inputs = inputs.derived()   # the internal diameter is never typed: OD - 2 x wall
            conn.execute('UPDATE scans SET inputs_json = ?, inputs_preset_id = ? WHERE id = ?',
                         (inputs.model_dump_json(), preset_id, scan_id))
        return inputs, preset_id

    def change_many_inputs(self, scan_ids: Sequence[str],
                           change: Callable[[str, Optional[AssessmentInputs], Optional[str]],
                                            Tuple[AssessmentInputs, Optional[str]]],
                           verdict: Callable[[], None]
                           ) -> Dict[str, Tuple[AssessmentInputs, Optional[str]]]:
        """
        change_inputs for many scans under one write lock: each scan's inputs
        and preset id as change makes them, then verdict(), which may raise
        to leave every scan as it was.
        """
        out = {}
        with self.db.transaction() as conn:
            for scan_id in scan_ids:
                row = conn.execute('SELECT inputs_json, inputs_preset_id FROM scans WHERE id = ?', (scan_id,)).fetchone()
                if row is None:
                    raise ScanNotFound(scan_id)
                current = AssessmentInputs.model_validate_json(row['inputs_json']) if row['inputs_json'] else None
                inputs, preset_id = change(scan_id, current, row['inputs_preset_id'])
                inputs = inputs.derived()
                conn.execute('UPDATE scans SET inputs_json = ?, inputs_preset_id = ? WHERE id = ?',
                             (inputs.model_dump_json(), preset_id, scan_id))
                out[scan_id] = (inputs, preset_id)
            verdict()
        return out

    def all_inputs_preset_ids(self) -> Dict[str, Optional[str]]:
        """Scan id -> the preset its inputs were last filled from, for every scan."""
        with self.db.read() as conn:
            return {r['id']: r['inputs_preset_id'] for r in conn.execute('SELECT id, inputs_preset_id FROM scans')}

    def inputs_preset_id(self, scan_id: str) -> Optional[str]:
        """The preset the scan's inputs were last filled from, if any."""
        with self.db.read() as conn:
            row = conn.execute('SELECT inputs_preset_id FROM scans WHERE id = ?', (scan_id,)).fetchone()
        if row is None:
            raise ScanNotFound(scan_id)
        return row['inputs_preset_id']

    def inputs(self, scan_id: str) -> Optional[AssessmentInputs]:
        """The scan's current inputs; None until set."""
        with self.db.read() as conn:
            row = conn.execute('SELECT inputs_json FROM scans WHERE id = ?', (scan_id,)).fetchone()
        if row is None:
            raise ScanNotFound(scan_id)
        return AssessmentInputs.model_validate_json(row['inputs_json']) if row['inputs_json'] else None

    def delete(self, scan_id: str) -> None:
        try:
            folder: Optional[Path] = self._scan_folder(scan_id)
        except ValueError:
            folder = None   # an id that names no folder of ours: remove the row, touch no files
        with self.db.transaction() as conn:   # its assessments and versions go with it (ON DELETE CASCADE)
            if conn.execute('DELETE FROM scans WHERE id = ?', (scan_id,)).rowcount == 0:
                raise ScanNotFound(scan_id)
        # After the row is gone: a crash here leaves orphan files, never a row without its readings
        if folder is not None:
            shutil.rmtree(folder, ignore_errors=True)

    def count_in_no_batch(self) -> int:
        with self.db.read() as conn:
            return conn.execute('SELECT COUNT(*) FROM scans WHERE id NOT IN (SELECT scan_id FROM batch_scans)').fetchone()[0]

    def _move_legacy_files(self) -> None:
        """Scans saved before versions were scans/<id>.parquet; each becomes its scan's version 1."""
        legacy = list(self.folder.glob('*.parquet'))
        if not legacy:
            return
        with self.db.read() as conn:
            fingerprints = dict(conn.execute('SELECT id, fingerprint FROM scans').fetchall())
        for path in legacy:
            fingerprint = fingerprints.get(path.stem)
            if fingerprint is None:
                continue   # not a scan's (left over from an interrupted delete)
            target = self._path(path.stem, fingerprint)
            target.parent.mkdir(exist_ok=True)
            try:
                os.replace(path, target)
            except FileNotFoundError:
                pass   # another process (a job worker) moved it first


# A scan with the batch it is in (at most one: the index on batch_scans.scan_id is unique)
_SELECT = 'SELECT s.*, b.batch_id FROM scans s LEFT JOIN batch_scans b ON b.scan_id = s.id'


def _version(row) -> ReadingsVersion:
    found = dict(row)
    compression = found.pop('compression_json')
    origin = found.pop('origin_json')
    return ReadingsVersion(**found, compression=Compression.model_validate_json(compression) if compression else None,
                           origin=Origin.model_validate_json(origin) if origin else None)


def write_grid(path: Path, grid: ScanGrid) -> None:
    """One column of readings, row by row; shape and labels in the file's metadata."""
    table = pa.table({READING_COLUMN: pa.array(np.ascontiguousarray(grid.readings).ravel(), type=pa.float64())})
    table = table.replace_schema_metadata({
        SHAPE_KEY: json.dumps(list(grid.shape)).encode('utf-8'),
        ROW_LABELS_KEY: json.dumps(list(grid.row_labels)).encode('utf-8'),
        COLUMN_LABELS_KEY: json.dumps(list(grid.column_labels)).encode('utf-8'),
    })
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f'{path.name}.{uuid.uuid4().hex[:8]}.tmp')
    pq.write_table(table, tmp, compression='zstd')
    os.replace(tmp, path)   # never a half-written version under the real name


def read_grid(path: Union[Path, BinaryIO]) -> ScanGrid:
    """A readings file as written by write_grid: a path, or the file's bytes opened (a package's)."""
    table = pq.read_table(path)
    metadata = table.schema.metadata
    column_labels = json.loads(metadata[COLUMN_LABELS_KEY].decode('utf-8'))
    if LEGACY_ROW_LABEL_COLUMN in table.column_names:
        row_labels = table.column(LEGACY_ROW_LABEL_COLUMN).to_pylist()
        if column_labels:
            readings = np.column_stack([table.column(f'c{i}').to_numpy(zero_copy_only=False)
                                        for i in range(len(column_labels))])
        else:
            readings = np.empty((len(row_labels), 0))
        return ScanGrid.build(row_labels, column_labels, readings)
    row_labels = json.loads(metadata[ROW_LABELS_KEY].decode('utf-8'))
    shape = tuple(json.loads(metadata[SHAPE_KEY].decode('utf-8')))
    readings = table.column(READING_COLUMN).to_numpy(zero_copy_only=False).reshape(shape)
    return ScanGrid.build(row_labels, column_labels, readings)


_PLAIN = re.compile(r'[A-Za-z0-9_-]{1,64}')


def _plain_name(part: str) -> str:
    """A scan id or fingerprint, refused unless it is one plain folder or file name."""
    if not isinstance(part, str) or not _PLAIN.fullmatch(part):
        raise ValueError(f'not a valid scan id or fingerprint: {part!r}')
    return part
