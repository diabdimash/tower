# backend/domain/origin.py
"""Where something received from another machine came from (M7, ADR 0009)."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class Origin(BaseModel):
    """
    The package something was shared in, and the machine and user that shared it.
    In a package's manifest `package` is unset; a readings version or assessment
    received in it is stored with the package's file name too.
    """
    model_config = ConfigDict(frozen=True)

    shared_at: datetime
    engine_version: str
    schema_version: int
    machine: Optional[str] = None   # None for a v1 package: v1 recorded neither
    user: Optional[str] = None
    package: Optional[str] = None
