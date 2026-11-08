# backend/domain/batch.py
"""
A Batch: a named, ordered set of scans assessed together. Each scan keeps its
own inputs, and is in at most one batch (CONTEXT.md).
"""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class Batch(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    name: str
    description: Optional[str] = None
    created_at: datetime
    n_scans: int


def _name(value: str) -> str:
    value = value.strip()
    if not value:
        raise ValueError('a batch needs a name')
    return value


class BatchDraft(BaseModel):
    """A new batch, or a batch's name and description changed."""
    model_config = ConfigDict(frozen=True, extra='forbid')

    name: str = Field(max_length=200)
    description: Optional[str] = Field(default=None, max_length=2000)

    _strip = field_validator('name')(_name)


class ScanIds(BaseModel):
    """Scans to move into a batch, take out of it, or its scans in a new order."""
    model_config = ConfigDict(frozen=True, extra='forbid')

    scan_ids: List[str] = Field(min_length=1)


class BatchDeletion(BaseModel):
    """What deleting a batch takes with it, said before it is done and after."""
    model_config = ConfigDict(frozen=True)

    batch_id: str
    name: str
    scans: int                  # in the batch
    assessments: int            # of those scans
    readings_versions: int      # of those scans
    scans_deleted: bool = False # True once done with its scans; False: they stay, in no batch
