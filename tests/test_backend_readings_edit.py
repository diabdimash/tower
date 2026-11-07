# tests/test_backend_readings_edit.py
"""Editing readings: every save a new version (ADR 0008), merged reading by reading, conflicts never lose an edit."""

import json
import math
import threading

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import pydantic
import pytest

from backend.domain.readings_edit import CellEdit, ReadingsEdit
from backend.domain.scan import ScanGrid
from backend.services.readings_edit import RejectedEdit
from backend.store.scans import ReadingsVersionNotFound, ScanNotFound
from backend.wiring import build_backend

NAN = float('nan')


def grid():
    return ScanGrid.build(['0 mm', '6 mm', '12 mm'], ['0', '90', '180', '270'],
                          [[24.0, 25.1, 23.9, 24.4], [24.2, NAN, 24.4, 25.0], [23.1, 24.0, 24.8, 4.0e8]])


@pytest.fixture
def backend(tmp_path):
    return build_backend(tmp_path)


@pytest.fixture
def scan(backend):
    return backend.scans.add('joint.csv', grid())


def save(backend, scan_id, base, *cells):
    return backend.readings_edit.save(scan_id, ReadingsEdit(base=base, cells=[
        CellEdit(row=r, col=c, value=v) for r, c, v in cells]))


def files(backend, scan_id):
    return sorted(p.name for p in (backend.scans.folder / scan_id).glob('*.parquet'))


# ---------------------------------------------------------------- versions
def test_a_new_scan_is_version_1(backend, scan):
    assert scan.version == 1
    [v1] = backend.scans.versions(scan.id)
    assert (v1.number, v1.fingerprint, v1.changed) == (1, scan.fingerprint, 0)
    assert files(backend, scan.id) == [f'{scan.fingerprint}.parquet']


def test_a_save_is_a_new_version_and_the_old_one_is_kept(backend, scan):
    out = save(backend, scan.id, scan.fingerprint, (1, 1, 24.6), (2, 3, None))
    assert out.outcome == 'saved' and out.scan.version == 2 and out.others == [] and out.conflicts == []
    now = backend.scans.grid(scan.id)
    assert now.readings[1, 1] == 24.6 and math.isnan(now.readings[2, 3])
    assert now.fingerprint == out.scan.fingerprint == backend.scans.get(scan.id).fingerprint

    old = backend.scans.grid(scan.id, scan.fingerprint)
    assert np.array_equal(old.readings, grid().readings, equal_nan=True)
    assert [(v.number, v.changed) for v in backend.scans.versions(scan.id)] == [(1, 0), (2, 2)]
    assert now.row_labels == grid().row_labels and now.column_labels == grid().column_labels


def test_undoing_back_to_earlier_readings_reuses_their_file(backend, scan):
    v2 = save(backend, scan.id, scan.fingerprint, (0, 0, 30.0)).scan
    v3 = save(backend, scan.id, v2.fingerprint, (0, 0, 24.0)).scan
    assert v3.version == 3 and v3.fingerprint == scan.fingerprint
    assert len(files(backend, scan.id)) == 2
    assert backend.scans.version_numbers(scan.id) == {scan.fingerprint: 1, v2.fingerprint: 2}


def test_saving_what_is_already_there_saves_nothing(backend, scan):
    out = save(backend, scan.id, scan.fingerprint, (0, 0, 24.0), (1, 1, None))
    assert out.outcome == 'unchanged' and out.scan == scan
    assert len(backend.scans.versions(scan.id)) == 1


def test_an_unknown_base_or_scan(backend, scan):
    with pytest.raises(ReadingsVersionNotFound):
        save(backend, scan.id, 'not-a-version', (0, 0, 1.0))
    with pytest.raises(ScanNotFound):
        save(backend, 'nope', scan.fingerprint, (0, 0, 1.0))


def test_bad_edits_are_rejected(backend, scan):
    with pytest.raises(RejectedEdit, match='outside'):
        save(backend, scan.id, scan.fingerprint, (3, 0, 1.0))
    with pytest.raises(RejectedEdit, match='outside'):
        save(backend, scan.id, scan.fingerprint, (0, 4, 1.0))
    with pytest.raises(RejectedEdit, match='more than once'):
        save(backend, scan.id, scan.fingerprint, (0, 0, 1.0), (0, 0, 2.0))
    for value in (NAN, math.inf):
        with pytest.raises(pydantic.ValidationError):
            CellEdit(row=0, col=0, value=value)
    with pytest.raises(pydantic.ValidationError):
        ReadingsEdit(base=scan.fingerprint, cells=[])
    assert len(backend.scans.versions(scan.id)) == 1


# ---------------------------------------------------------------- merging
def test_a_save_from_an_older_base_merges_with_what_was_saved_since(backend, scan):
    elsewhere = save(backend, scan.id, scan.fingerprint, (0, 1, 26.0)).scan
    out = save(backend, scan.id, scan.fingerprint, (2, 0, 23.5))   # still on version 1
    assert out.outcome == 'saved' and out.scan.version == 3
    assert [(o.row, o.col, o.value) for o in out.others] == [(0, 1, 26.0)]   # so the editor can show it
    now = backend.scans.grid(scan.id).readings
    assert now[0, 1] == 26.0 and now[2, 0] == 23.5
    assert elsewhere.version == 2


def test_the_same_reading_changed_both_ways_is_a_conflict_and_nothing_is_saved(backend, scan):
    elsewhere = save(backend, scan.id, scan.fingerprint, (1, 1, 26.0), (0, 0, 20.0)).scan
    out = save(backend, scan.id, scan.fingerprint, (1, 1, 22.0), (2, 2, 25.5))
    assert out.outcome == 'conflict' and out.scan == elsewhere
    [conflict] = out.conflicts
    assert (conflict.row, conflict.col, conflict.base, conflict.theirs, conflict.yours) == (1, 1, None, 26.0, 22.0)
    assert [(o.row, o.col, o.value) for o in out.others] == [(0, 0, 20.0)]
    assert backend.scans.get(scan.id).version == 2 and backend.scans.grid(scan.id).readings[2, 2] == 24.8

    # Keeping yours: send it again from the version now saved
    kept = save(backend, scan.id, out.scan.fingerprint, (1, 1, 22.0), (2, 2, 25.5))
    assert kept.outcome == 'saved' and backend.scans.grid(scan.id).readings[1, 1] == 22.0


def test_the_same_reading_changed_to_the_same_value_is_no_conflict(backend, scan):
    save(backend, scan.id, scan.fingerprint, (1, 1, 26.0))
    out = save(backend, scan.id, scan.fingerprint, (1, 1, 26.0), (0, 3, 24.5))
    assert out.outcome == 'saved' and out.conflicts == []
    assert [v.changed for v in backend.scans.versions(scan.id)] == [0, 1, 1]


def test_saves_racing_each_other_all_land(backend, scan):
    errors = []

    def edit(col):
        try:
            # Every thread starts from version 1; whichever lands later merges on top
            assert save(backend, scan.id, scan.fingerprint, (0, col, 30.0 + col)).outcome == 'saved'
        except Exception as e:   # pragma: no cover - reported below
            errors.append(e)

    threads = [threading.Thread(target=edit, args=(c,)) for c in range(4)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert errors == []
    assert backend.scans.grid(scan.id).readings[0].tolist() == [30.0, 31.0, 32.0, 33.0]
    assert [v.number for v in backend.scans.versions(scan.id)] == [1, 2, 3, 4, 5]


def test_a_save_from_another_process_landing_in_between_is_merged_on_top(tmp_path):
    backend = build_backend(tmp_path)
    scan = backend.scans.add('joint.csv', grid())
    other = build_backend(tmp_path)   # e.g. a second app window: its own process, its own lock
    real_save = backend.scans.save_readings
    calls = []

    def save_after_the_other(*args, **kwargs):
        if not calls:   # the other process's save lands after ours read the readings, before ours is saved
            save(other, scan.id, scan.fingerprint, (0, 3, 30.0))
        calls.append(1)
        return real_save(*args, **kwargs)

    backend.scans.save_readings = save_after_the_other
    out = save(backend, scan.id, scan.fingerprint, (2, 0, 20.0))
    assert out.outcome == 'saved' and len(calls) == 2   # refused once, merged again, saved
    now = backend.scans.grid(scan.id).readings
    assert now[0, 3] == 30.0 and now[2, 0] == 20.0
    assert [v.number for v in backend.scans.versions(scan.id)] == [1, 2, 3]


# ---------------------------------------------------------------- storage
def test_scans_saved_before_versions_are_moved_into_place(tmp_path):
    backend = build_backend(tmp_path)
    scan = backend.scans.add('old', grid())
    # Put it back as the store kept scans before versions: scans/<id>.parquet, one column per position
    g = grid()
    columns = {'row_label': pa.array(g.row_labels, type=pa.string())}
    for i in range(g.shape[1]):
        columns[f'c{i}'] = pa.array(g.readings[:, i], type=pa.float64())
    legacy = pa.table(columns).replace_schema_metadata(
        {b'tower.column_labels': json.dumps(list(g.column_labels)).encode('utf-8')})
    (backend.scans.folder / scan.id / f'{scan.fingerprint}.parquet').unlink()
    (backend.scans.folder / scan.id).rmdir()
    pq.write_table(legacy, backend.scans.folder / f'{scan.id}.parquet')

    reopened = build_backend(tmp_path)
    assert not (reopened.scans.folder / f'{scan.id}.parquet').exists()
    back = reopened.scans.grid(scan.id)
    assert back.fingerprint == scan.fingerprint and back.row_labels == g.row_labels
    assert save(reopened, scan.id, scan.fingerprint, (0, 0, 1.0)).outcome == 'saved'


def test_deleting_a_scan_removes_every_version(backend, scan):
    save(backend, scan.id, scan.fingerprint, (0, 0, 1.0))
    backend.scans.delete(scan.id)
    assert not (backend.scans.folder / scan.id).exists()
    with backend.db.read() as conn:
        assert conn.execute('SELECT COUNT(*) FROM readings_versions').fetchone()[0] == 0
