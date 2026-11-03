# backend/domain/batch.py
"""A Batch: a named, ordered set of scans assessed together. Each scan keeps its own inputs."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class Batch(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    name: str
    description: Optional[str] = None
    created_at: datetime
    n_scans: int
