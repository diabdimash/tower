# backend/domain/scan.py
"""
A Scan: one inspection file's wall-thickness readings.

Scan is the record kept about it (and what the API shows); ScanGrid is the
readings themselves with their row and column labels. Readings are stored
raw - garbage included - and only cleaned when assessed.
"""

import hashlib
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional, Sequence, Tuple

import numpy as np
from pydantic import BaseModel, ConfigDict

from backend.domain.origin import Origin


class Scan(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    name: str
    source_filename: Optional[str] = None
    n_rows: int
    n_cols: int
    fingerprint: str       # of the current readings; see ScanGrid.fingerprint
    version: int = 1       # the current readings' version number (ADR 0008)
    created_at: datetime
    batch_id: Optional[str] = None   # the batch it is in; a scan is in at most one


class Compression(BaseModel):
    """What compress did to make a readings version: v1's resampling round the pipe for a pipe type."""
    model_config = ConfigDict(frozen=True)

    pipe_type: str         # as the inputs name it: 'Main Tube', 'Choke/Kill Line', 'Booster Line'
    from_cols: int         # readings round the pipe before
    to_cols: int           # and after
    unread_cols: int = 0   # readings round the pipe past the pipe type's standard count, not read (as v1)


class ReadingsVersion(BaseModel):
    """One saved version of a scan's readings: 1 is as imported, each save adds the next."""
    model_config = ConfigDict(frozen=True)

    number: int
    fingerprint: str
    saved_at: datetime
    changed: int           # readings that differ from the version before (all of them, when compressed)
    compression: Optional[Compression] = None   # made by compress, not by editing
    made_from: Optional[str] = None   # the fingerprint of the version it was made from; None for the first
    origin: Optional[Origin] = None   # received from another machine: where from; None when made here


@dataclass(frozen=True, eq=False)
class ScanGrid:
    """
    Readings in mm, one row per axial position and one column per
    circumferential position. NaN means no reading. Read-only.
    """
    row_labels: Tuple[str, ...]
    column_labels: Tuple[str, ...]
    readings: np.ndarray

    @classmethod
    def build(cls, row_labels: Sequence, column_labels: Sequence, readings) -> 'ScanGrid':
        values = np.array(readings, dtype=np.float64)   # a copy, so the caller's array can't change it
        if values.ndim != 2:
            raise ValueError(f'readings must be 2-D, got shape {values.shape}')
        if values.shape != (len(row_labels), len(column_labels)):
            raise ValueError(f'readings are {values.shape} but there are {len(row_labels)} row '
                             f'and {len(column_labels)} column labels')
        values.flags.writeable = False
        return cls(tuple(str(r) for r in row_labels), tuple(str(c) for c in column_labels), values)

    @property
    def shape(self) -> Tuple[int, int]:
        return self.readings.shape

    @property
    def fingerprint(self) -> str:
        """
        SHA-256 of the readings and their shape - not the labels, which don't
        change an assessment. Missing readings and signed zeros are
        normalised so the same values always give the same fingerprint.
        """
        values = np.where(np.isnan(self.readings), np.nan, self.readings + 0.0)
        digest = hashlib.sha256()
        digest.update(np.asarray(values.shape, dtype='<i8').tobytes())
        digest.update(np.ascontiguousarray(values, dtype='<f8').tobytes())
        return digest.hexdigest()

    def as_engine_grid(self) -> List[List[float]]:
        """The grid as the engine takes it: lists of floats, NaN for no reading."""
        return self.readings.tolist()
