# api/readings.py
"""
A scan's readings as one binary response, so the grid gets even the largest
scan (644k readings) in a single request and reads it without parsing:

    bytes 0-3   b'TWR1'
    bytes 4-7   header length H, unsigned 32-bit little-endian
    next H      UTF-8 JSON {n_rows, n_cols, row_labels, column_labels, fingerprint},
                padded with spaces so the readings start on an 8-byte boundary
    the rest    n_rows x n_cols readings, float64 little-endian, row by row;
                NaN is no reading

frontend/src/api/readings.ts decodes it (and its test uses a file this module wrote).
"""

import hashlib
import json
import struct
from pathlib import Path
from typing import Optional

import numpy as np

from backend.domain.scan import ScanGrid

MAGIC = b'TWR1'
MEDIA_TYPE = 'application/vnd.tower.readings'


def encode(grid: ScanGrid, fingerprint: Optional[str] = None) -> bytes:
    """fingerprint: the grid's, when the caller knows it (hashing every reading again takes a while)."""
    header = json.dumps({
        'n_rows': grid.shape[0], 'n_cols': grid.shape[1],
        'row_labels': list(grid.row_labels), 'column_labels': list(grid.column_labels),
        'fingerprint': fingerprint or grid.fingerprint,
    }, ensure_ascii=False).encode('utf-8')
    header += b' ' * (-(len(MAGIC) + 4 + len(header)) % 8)
    values = np.ascontiguousarray(grid.readings, dtype='<f8')
    return MAGIC + struct.pack('<I', len(header)) + header + values.tobytes()


def decode(payload: bytes) -> ScanGrid:
    """The inverse of encode, for tests and tools."""
    if payload[:4] != MAGIC:
        raise ValueError('not a Tower readings payload')
    (length,) = struct.unpack('<I', payload[4:8])
    header = json.loads(payload[8:8 + length].decode('utf-8'))
    values = np.frombuffer(payload[8 + length:], dtype='<f8').reshape(header['n_rows'], header['n_cols'])
    return ScanGrid.build(header['row_labels'], header['column_labels'], values)


def etag(fingerprint: str, file: Path) -> str:
    """
    From the readings' fingerprint and their file's size and time, so a request the window already has
    is answered without reading the file. The file is replaced whenever it is written, labels and all
    (the fingerprint alone ignores labels), so its time changes with it.
    """
    found = file.stat()
    digest = hashlib.sha256(f'{MAGIC.decode()}/{fingerprint}/{found.st_size}/{found.st_mtime_ns}'.encode())
    return f'"{digest.hexdigest()[:32]}"'
