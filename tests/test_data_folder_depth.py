# tests/test_data_folder_depth.py
"""
Windows can't open a path longer than 259 characters unless long paths are
on, and v2 keeps files up to ROOM characters below its data folder. A folder
too deep for that is refused before anything is written, with the reason,
rather than failing every scan write with "path not found".
"""

import sys
from pathlib import Path

import pytest

from backend.store.data_folder import MAX_PATH, ROOM, DataFolderTooDeep
from backend.wiring import DataFolderRefused, NotAV2DataFolder, build_backend
from test_backend_assessments import synthetic_grid

windows_only = pytest.mark.skipif(sys.platform != 'win32', reason='the 259-character limit is Windows only')


def folder_of_length(base: Path, length: int) -> Path:
    base = base.resolve()
    pad = length - len(str(base)) - 1
    assert pad > 0, f'{base} is already {len(str(base))} characters'
    return base / ('d' * pad)


def test_room_is_the_deepest_file_v2_writes(tmp_path):
    backend = build_backend(tmp_path / 'v2')
    scan = backend.scans.add('joint', synthetic_grid(rows=60, cols=8))
    [readings] = (backend.data_root / 'scans').rglob('*.parquet')
    temporary = len('.12345678.tmp')            # written beside it first, then renamed
    assert len(str(readings.relative_to(backend.data_root))) + temporary == ROOM
    for kind in backend.exports.kinds:           # workbooks and packages
        export = backend.exports.path(backend.jobs.create(kind, ['x']).id)
        assert len(str(export.relative_to(backend.data_root))) + temporary < ROOM
    assert scan.id and len(scan.fingerprint) == 64


@windows_only
def test_the_deepest_folder_that_fits_works(tmp_path):
    root = folder_of_length(tmp_path, MAX_PATH - 1 - ROOM)
    backend = build_backend(root)
    scan = backend.scans.add('joint', synthetic_grid(rows=60, cols=8))
    assert backend.scans.grid(scan.id).shape == (60, 8)


@windows_only
def test_a_folder_one_deeper_is_refused_with_the_reason(tmp_path):
    root = folder_of_length(tmp_path, MAX_PATH - ROOM)
    with pytest.raises(DataFolderTooDeep) as refused:
        build_backend(root)
    why = str(refused.value)
    assert str(root) in why and f'{MAX_PATH - ROOM} characters' in why and f'at most {MAX_PATH - 1 - ROOM}' in why
    assert isinstance(refused.value, DataFolderRefused)
    assert not root.exists()   # nothing left behind


@windows_only
def test_a_deep_folder_is_used_where_long_paths_work(tmp_path, monkeypatch):
    monkeypatch.setattr('backend.store.data_folder._deep_write_works', lambda root: True)
    root = folder_of_length(tmp_path, MAX_PATH - ROOM + 5)
    assert build_backend(root).data_root == root


def test_a_v1_folder_is_refused_the_same_way(tmp_path):
    (tmp_path / 'metadata.db').write_bytes(b'')
    with pytest.raises(DataFolderRefused):
        build_backend(tmp_path)
    assert issubclass(NotAV2DataFolder, DataFolderRefused)
