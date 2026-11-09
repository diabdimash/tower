# backend/domain/joint_list.py
"""
A joint list (CONTEXT.md): the MATLAB original's spreadsheet of flaws, one
per row, imported as a flaw batch (M8). Its rows as read
(store/joint_list.py), what an import would make of them, and what it made.
"""

from typing import List, Optional

from pydantic import BaseModel, ConfigDict

from backend.domain.flaw_batch import FlawBatch


class JointRow(BaseModel):
    """One flaw a joint list gives."""
    model_config = ConfigDict(frozen=True)

    row: int                   # as Excel numbers it
    name: str                  # the joint id
    weld_type: str
    crack_location: str
    initial_a_mm: float
    initial_2c_mm: float
    embedment_p_mm: float
    zone: str


class RefusedRow(BaseModel):
    """A row that can't be a flaw, and why."""
    model_config = ConfigDict(frozen=True)

    row: int
    name: Optional[str]
    why: str


class JointList(BaseModel):
    model_config = ConfigDict(frozen=True)

    sheet: str
    rows: List[JointRow]
    refused: List[RefusedRow]


class JointListPreview(BaseModel):
    """What importing the joint list would make, before anything is: its flaws, the rows refused and why."""
    model_config = ConfigDict(frozen=True)

    sheet: str
    flaws: List[JointRow]
    refused: List[RefusedRow]
    notes: List[str]           # worth knowing, not refusing: joint ids used twice


class JointListImported(BaseModel):
    model_config = ConfigDict(frozen=True)

    batch: FlawBatch
    flaws: int
    refused: List[RefusedRow]
