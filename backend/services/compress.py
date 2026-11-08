# backend/services/compress.py
"""
Compress (M6 slice 8): v1's resampling of a scan's readings round the pipe
to its pipe type's standard count (engine/corrosion/grid_compression.py,
unchanged), saved as a new readings version that says it was compressed. The
earlier versions stay, so assessments made from them stay explained; the
scan's answers become stale; an edit made on the earlier shape is refused
(readings_edit.ReadingsReshaped).

The pipe type is read from the number of readings round the pipe, as v1
did. Two counts v1 would have taken are refused here, because v1's data
shows what they are:
- 64: already a main tube's standard count (210 of v1's scans, every one a
  main tube). v1 reads 64 as choke/kill and would take it on to 45.
- more than 164: v1 reads any count from 160 up as a main tube and drops
  every reading past the 164th. Only its DAQ workbooks (286, 299) are that
  wide, and v1 never compressed those (it compressed CSV files only).
A scan already compressed is refused too, by name.

A run is a `compress` job, one item per scan, each pinned to the readings
version it had (or was shown as) when Compress was pressed.
"""

from typing import Dict, List, Optional, Sequence

import numpy as np
import pandas as pd

from backend.domain.assessment import AssessmentInputs
from backend.domain.compress import CompressFailure, CompressOrder, CompressPlan, CompressRun
from backend.domain.scan import Compression, Scan, ScanGrid
from backend.store.jobs import JobNotFound
from backend.store.scans import ReadingsMoved, ScanStore
from engine.corrosion.grid_compression import column_map, compress_csv_grid, detect_pipe_type

COMPRESS_JOB = 'compress'
PIPE_TYPES = {'MT': 'Main Tube', 'CK': 'Choke/Kill Line', 'BR': 'Booster Line'}   # as the inputs name them
MAIN_TUBE_COMPRESSED = 64
MAIN_TUBE_RAW = 164


class NothingToCompress(Exception):
    """None of the scans asked for can be compressed; the message says why."""


class ReadingsSavedSince(Exception):
    """The readings were saved since the version Compress was asked for."""


class NotCompressible(Exception):
    pass


class CompressService:
    def __init__(self, scans: ScanStore, jobs):
        self.scans = scans
        self.jobs = jobs

    # ---- before ----

    def preview(self, scan_ids: Sequence[str]) -> List[CompressPlan]:
        """What compress would do to each scan, in the order asked; nothing is written."""
        compressed = self.scans.compressions(scan_ids)
        inputs = self.scans.all_inputs()
        return [plan_for(self.scans.get(i), inputs.get(i), compressed.get(i)) for i in scan_ids]

    def start(self, order: CompressOrder) -> CompressRun:
        """Queue compressing the scans that can be; the caller runs the job. Those that can't are said."""
        plans = self.preview(list(dict.fromkeys(order.scan_ids)))
        scans = {p.scan_id: self.scans.get(p.scan_id) for p in plans}
        for scan_id, base in order.bases.items():
            if scan_id in scans and scans[scan_id].fingerprint != base:
                raise ReadingsSavedSince(f'{scans[scan_id].name}: its readings were saved since they were shown '
                                        f'(now v{scans[scan_id].version}); nothing was compressed')
        ready = [p for p in plans if p.compression is not None]
        refused = [p for p in plans if p.compression is None]
        if not ready:
            raise NothingToCompress('; '.join(f'{p.name}: {p.refused}' for p in refused))
        bases = {p.scan_id: scans[p.scan_id].fingerprint for p in ready}
        job = self.jobs.create(COMPRESS_JOB, [p.scan_id for p in ready],
                               name=f'Compress {len(ready)} scan{"" if len(ready) == 1 else "s"}',
                               params={'bases': bases})
        return self.status(job.id).model_copy(update={'refused': refused})

    def status(self, job_id: str) -> CompressRun:
        job = self.jobs.get(job_id)
        if job.kind != COMPRESS_JOB:
            raise JobNotFound(f'{job_id} is not a compress run')
        items = self.jobs.items(job_id)
        failures = []
        for item in items:
            if item.state in ('failed', 'cancelled'):
                name = self.scans.get(item.key).name if self.scans.exists(item.key) else item.key
                failures.append(CompressFailure(scan_id=item.key, name=name,
                                                error=_message(item.error) if item.error else 'cancelled'))
        working = job.state in ('queued', 'running') or any(i.state == 'pending' for i in items)
        return CompressRun(job_id=job_id, state='working' if working else 'finished', total=len(items),
                           done=sum(i.state == 'done' for i in items), failures=failures)

    # ---- the job's task ----

    def compress(self, job_id: str, scan_id: str) -> str:
        """Compress one scan's pinned readings into a new version; gives its fingerprint. Safe to run twice."""
        base = self.jobs.store.params(job_id)['bases'][scan_id]
        scan = self.scans.get(scan_id)
        if scan.fingerprint != base:
            done = self._compressed_from(scan_id, base)
            if done:
                return done   # this run did it before stopping
            raise ReadingsSavedSince(f'its readings were saved since Compress was pressed (now v{scan.version}); '
                                    'nothing was compressed')
        plan = plan_for(scan, self.scans.inputs(scan_id), self.scans.compressions([scan_id]).get(scan_id))
        if plan.compression is None:
            raise NotCompressible(plan.refused)
        grid, compression = compress_grid(self.scans.grid(scan_id, base))
        try:
            saved = self.scans.save_readings(scan_id, grid, replacing=base, changed=int(grid.readings.size),
                                             compression=compression)
        except ReadingsMoved:
            raise ReadingsSavedSince('its readings were saved while it was being compressed; nothing was compressed')
        return saved.fingerprint

    def _compressed_from(self, scan_id: str, base: str) -> Optional[str]:
        versions = self.scans.versions(scan_id)
        for before, after in zip(versions, versions[1:]):
            if before.fingerprint == base and after.compression is not None:
                return after.fingerprint
        return None


def plan_for(scan: Scan, inputs: Optional[AssessmentInputs], compressed: Optional[Compression]) -> CompressPlan:
    """What compress would do to the scan's current readings."""
    n = scan.n_cols
    plan = dict(scan_id=scan.id, name=scan.name, version=scan.version)
    if compressed is not None:
        return CompressPlan(**plan, refused=f'already compressed ({compressed.pipe_type.lower()}, '
                                            f'{compressed.from_cols} → {compressed.to_cols} round the pipe)')
    if n == MAIN_TUBE_COMPRESSED:
        return CompressPlan(**plan, refused=f'{n} readings round the pipe is already a main tube\'s standard count')
    if n > MAIN_TUBE_RAW:
        return CompressPlan(**plan, refused=f'{n} readings round the pipe is more than a main tube\'s '
                                            f'{MAIN_TUBE_RAW}: compress would leave out every reading past the '
                                            f'{MAIN_TUBE_RAW}th')
    try:
        code = detect_pipe_type(n)
    except ValueError:
        return CompressPlan(**plan, refused=f'{n} readings round the pipe fits no pipe type (compress takes a main '
                                            'tube\'s 160-164, a choke/kill line\'s 58-69 or a booster line\'s 50-57)')
    groups = column_map(code)
    read = max(max(g) for g in groups) + 1
    unread = max(0, n - read)
    compression = Compression(pipe_type=PIPE_TYPES[code], from_cols=n, to_cols=len(groups), unread_cols=unread)
    notes = []
    if unread:
        notes.append(f'the last {unread} of its {n} readings round the pipe are not read, as in v1 '
                     f'(a {PIPE_TYPES[code].lower()} is compressed from {read})')
    if n < read:
        notes.append(f'it has {read - n} fewer readings round the pipe than a {PIPE_TYPES[code].lower()}\'s '
                     f'{read}: the last groups take what there is, as in v1')
    if inputs is not None and inputs.pipe_type != PIPE_TYPES[code]:
        notes.append(f'its inputs say {inputs.pipe_type}')
    return CompressPlan(**plan, compression=compression, notes=notes)


def compress_grid(grid: ScanGrid) -> tuple:
    """v1's compress of the readings, as v1 gave it a grid: the labels, then the readings round the pipe."""
    n_rows, n_cols = grid.shape
    frame = pd.DataFrame(grid.readings, columns=range(1, n_cols + 1))
    frame.insert(0, 0, list(grid.row_labels))
    out, code = compress_csv_grid(frame)
    readings = out.iloc[:, 1:].to_numpy(dtype=np.float64)
    columns = [str(i) for i in range(1, readings.shape[1] + 1)]   # as v1 named them
    read = max(max(g) for g in column_map(code)) + 1
    compression = Compression(pipe_type=PIPE_TYPES[code], from_cols=n_cols, to_cols=readings.shape[1],
                              unread_cols=max(0, n_cols - read))
    return ScanGrid.build(grid.row_labels, columns, readings), compression


def _message(error: str) -> str:
    """A failed item's reason without the traceback or exception name."""
    first = error.splitlines()[0]
    name, _, rest = first.partition(': ')
    return rest if rest and name.isidentifier() else first
