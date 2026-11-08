# backend/domain/package_import.py
"""Importing a package (M7, ADR 0009): what was asked for, and how the run is getting on."""

from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict


class ImportOrder(BaseModel):
    """copy: new scans and a new batch, unrelated to anything here (merge comes in slice 5)."""
    model_config = ConfigDict(frozen=True, extra='forbid')

    mode: Literal['copy']


class ImportFailure(BaseModel):
    model_config = ConfigDict(frozen=True)

    scan_id: str               # as the package names it
    name: str
    error: str


class ImportRun(BaseModel):
    model_config = ConfigDict(frozen=True)

    job_id: str
    received_id: str
    mode: Literal['copy']
    state: Literal['working', 'finished']
    total: int
    done: int
    failures: List[ImportFailure] = []
    batch_id: Optional[str] = None   # the batch the scans went into here
    scan_ids: List[str] = []         # the scans made here so far, in the package's order
