# backend/domain/compress.py
"""
Compress (M6 slice 8, under Advanced): what compress would do to each scan
before it is asked to, and how a compress run is getting on. A compressed
scan's readings are a new readings version (ADR 0008); scan.Compression
says how it was made.
"""

from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

from backend.domain.scan import Compression


class CompressPlan(BaseModel):
    """What compress would do to one scan: a Compression, or why it can't."""
    model_config = ConfigDict(frozen=True)

    scan_id: str
    name: str
    version: int                         # the readings version it would compress
    compression: Optional[Compression] = None
    refused: Optional[str] = None        # why it can't be compressed
    notes: List[str] = []                # worth knowing first (readings v1 didn't read, inputs that say otherwise)


class CompressOrder(BaseModel):
    """Compress these scans. bases: the readings version each was shown as (the grid's), else its current one."""
    model_config = ConfigDict(frozen=True, extra='forbid')

    scan_ids: List[str] = Field(min_length=1)
    bases: Dict[str, str] = {}


class CompressFailure(BaseModel):
    model_config = ConfigDict(frozen=True)

    scan_id: str
    name: str
    error: str


class CompressRun(BaseModel):
    """A compress job: how many of its scans are compressed, and why any weren't."""
    model_config = ConfigDict(frozen=True)

    job_id: str
    state: Literal['working', 'finished']
    total: int
    done: int
    failures: List[CompressFailure]
    refused: List[CompressPlan] = []     # scans asked for that compress couldn't take (start only)
