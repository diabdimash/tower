# backend/domain/bulk_inputs.py
"""
Inputs for many scans at once (M6 slice 4): what they share and where they
differ, a change that sets only the inputs typed (and a preset's, if one is
chosen), and each scan's auto corrosion rate.
"""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field

from backend.domain.assessment import Scalar
from backend.domain.scan_inputs import AutoCorrosionRate, PresetName


class ScanChoice(BaseModel):
    model_config = ConfigDict(frozen=True, extra='forbid')

    scan_ids: List[str] = Field(min_length=1)


class BulkSheet(BaseModel):
    """
    The chosen scans' inputs together: each input they agree on with its
    value, each they differ on with how many values it has. A scan without
    inputs counts as the defaults, as its own inputs screen shows them.
    """
    model_config = ConfigDict(frozen=True)

    scans: int
    agreed: Dict[str, Scalar]
    mixed: Dict[str, int]              # input -> how many different values
    without_inputs: List[str]          # scan ids
    presets: Dict[str, int]            # preset name -> scans filled from it ("" for none)
    pipe_types: List[str]              # the pipe types an input may be


class BulkChange(BaseModel):
    """Set these inputs on every scan chosen: a preset's inputs first, then the values typed. Nothing else changes."""
    model_config = ConfigDict(frozen=True, extra='forbid')

    scan_ids: List[str] = Field(min_length=1)
    values: Dict[str, Any] = {}
    preset_id: Optional[str] = None


class BulkOutcome(BaseModel):
    model_config = ConfigDict(frozen=True)

    changed: List[str]                 # scan ids whose inputs changed
    unchanged: List[str]               # already had every value
    now_stale: List[str]               # changed, and their newest assessment, up to date before, is now stale
    preset: Optional[PresetName]


class ScanRate(BaseModel):
    """A scan's auto corrosion rate, or why it has none."""
    model_config = ConfigDict(frozen=True)

    scan_id: str
    name: str
    rate: Optional[AutoCorrosionRate]
    why: Optional[str]
    current_mm_per_yr: float           # the corrosion rate its inputs have now


class RatesUsed(BaseModel):
    model_config = ConfigDict(frozen=True)

    rates: List[ScanRate]              # as worked out when used ("current" is what each had before)
    outcome: BulkOutcome
