# backend/store/data_folder.py
"""
Whether a data folder leaves room for v2's files.

Windows can't open a path longer than 259 characters (MAX_PATH less its
terminating NUL) unless long paths are turned on for the machine and the
program, and v2 keeps files up to ROOM characters below its data folder:
a scan's readings are written as `scans/<scan id>/<fingerprint>.parquet`,
beside it first as `<that>.<8 hex>.tmp`. In a folder deeper than
MAX_PATH - 1 - ROOM characters every scan write failed with "path not
found", so such a folder is refused with the reason before anything is
written - unless a file that deep can be written there after all (long
paths on), which is tried rather than read from the registry, since it is
pyarrow's own file calls that must cope. tests/test_data_folder_depth.py
checks ROOM against the files v2 really writes.
"""

import shutil
import sys
import uuid
from pathlib import Path

MAX_PATH = 259                    # characters in a full path Windows will open without long paths

SCAN_ID = 32                      # uuid hex (store/scans.py; an imported scan's uuid5 hex too)
FINGERPRINT = 64                  # sha256 hex of the readings
TEMPORARY = len('.12345678.tmp')  # store/scans.py::_write_grid writes beside the file, then renames
ROOM = len('scans') + 1 + SCAN_ID + 1 + FINGERPRINT + len('.parquet') + TEMPORARY


class DataFolderRefused(Exception):
    """The chosen data folder can't be v2's; the message says why and what to do."""


class DataFolderTooDeep(DataFolderRefused):
    """The data folder's path leaves no room for v2's files on this machine."""


def check_room(root: Path, suggestion: Path) -> None:
    """Refuse root (raise DataFolderTooDeep) when v2's deepest file below it can't be written; else return."""
    root = Path(root)
    if sys.platform != 'win32' or len(str(root)) + 1 + ROOM <= MAX_PATH:
        return
    if _deep_write_works(root):
        return
    deepest = MAX_PATH - 1 - ROOM
    raise DataFolderTooDeep(
        f'The data folder {root} is {len(str(root))} characters long. Tower keeps files up to {ROOM} characters '
        f'further down, and Windows can\'t open a path longer than {MAX_PATH} characters unless long paths are '
        f'turned on, which they aren\'t for this folder: a file that deep couldn\'t be written there. Choose a '
        f'folder whose path is at most {deepest} characters long, such as the default, {suggestion}.')


def _deep_write_works(root: Path) -> bool:
    """Write and read back a parquet file as deep below root as v2's deepest, leaving nothing behind."""
    import pyarrow as pa
    import pyarrow.parquet as pq

    existing = next(p for p in [root, *root.parents] if p.exists())
    try:
        root.mkdir(parents=True, exist_ok=True)
        probe = root / f'{uuid.uuid4().hex}'.ljust(ROOM, 'p')
        pq.write_table(pa.table({'probe': [1.0]}), probe)
        pq.read_table(probe)
        probe.unlink()
        return True
    except OSError:
        return False
    finally:
        if existing != root:   # take away the folders made for the try; a kept one is made again by the backend
            top = root
            while top.parent != existing:
                top = top.parent
            shutil.rmtree(top, ignore_errors=True)
