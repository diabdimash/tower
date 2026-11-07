# backend/domain/flaw_batch.py
"""A Flaw batch: a named, ordered set of flaws assessed together. Each flaw keeps its own inputs."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class FlawBatch(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    name: str
    description: Optional[str] = None
    created_at: datetime
    n_flaws: int
