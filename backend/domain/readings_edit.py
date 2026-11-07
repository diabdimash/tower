# backend/domain/readings_edit.py
"""
Editing a scan's readings: a save sends the readings changed since the
version the editor started from (its base). The save is merged reading by
reading with whatever was saved since: a reading only the editor changed is
saved; one changed elsewhere too, to a different value, is a conflict, and
nothing is saved until the editor resolves it - an edit is never dropped or
silently overwritten.
"""

from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

from backend.domain.scan import Scan

Reading = Optional[float]   # mm; None is no reading


class CellEdit(BaseModel):
    model_config = ConfigDict(frozen=True, extra='forbid')

    row: int = Field(ge=0)
    col: int = Field(ge=0)
    value: Reading = Field(None, allow_inf_nan=False)


class ReadingsEdit(BaseModel):
    model_config = ConfigDict(frozen=True, extra='forbid')

    base: str                                     # fingerprint of the version the edits were made on
    cells: List[CellEdit] = Field(min_length=1)   # each reading at most once


class CellValue(BaseModel):
    model_config = ConfigDict(frozen=True)

    row: int
    col: int
    value: Reading


class EditConflict(BaseModel):
    """A reading changed both here and elsewhere since the base, to different values."""
    model_config = ConfigDict(frozen=True)

    row: int
    col: int
    base: Reading
    theirs: Reading   # as saved now
    yours: Reading


class EditOutcome(BaseModel):
    model_config = ConfigDict(frozen=True)

    # saved: a new version; unchanged: the readings already were as sent; conflict: nothing saved
    outcome: Literal['saved', 'unchanged', 'conflict']
    scan: Scan                      # as it is now; its fingerprint is the base for the next save
    others: List[CellValue]         # readings saved elsewhere since the base (conflicts aside)
    reload: bool = False            # too many others to list: fetch the readings again instead
    conflicts: List[EditConflict]
