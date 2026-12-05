# api/routes/v1_import.py
"""
Bringing in v1's work (M11 slice 2, ADR 0004): what a v1 data folder would
bring across, new and here already, worked out without writing anything;
starting it; and following it. v1's folder is only ever read.
"""

from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from pydantic import BaseModel, ConfigDict

from api.background import JobLauncher
from api.deps import get_backend, get_job_launcher
from backend.domain.v1_import import V1ImportOffer, V1ImportRun
from backend.wiring import Backend, default_v1_root

router = APIRouter(prefix='/v1-import', tags=['v1 import'])


class V1ImportOrder(BaseModel):
    model_config = ConfigDict(frozen=True, extra='forbid')

    folder: Optional[str] = None   # None: v1's own data folder on this machine


@router.get('', response_model=V1ImportOffer)
def offer(folder: Optional[str] = Query(None, description="a v1 data folder; v1's own on this machine if not given"),
          backend: Backend = Depends(get_backend)) -> V1ImportOffer:
    """What bringing in the folder would do: each kind of thing, how many are here already, and what won't come across."""
    if folder:
        return backend.v1_import.offer(Path(folder))
    return backend.v1_import.offer(default_v1_root(), usual=True)


@router.post('', response_model=V1ImportRun, status_code=status.HTTP_202_ACCEPTED)
def start(order: V1ImportOrder, backend: Backend = Depends(get_backend),
          launch: JobLauncher = Depends(get_job_launcher)) -> V1ImportRun:
    """
    Bring the folder's work in: its presets and batches now, its scans and
    flaws in the background; follow it at /api/v1-import/{job_id}. What came
    across before is not brought again.
    """
    started = backend.v1_import.begin(Path(order.folder) if order.folder else default_v1_root())
    launch(started.job_id)
    return started


@router.get('/{job_id}', response_model=V1ImportRun)
def get_run(job_id: str, backend: Backend = Depends(get_backend)) -> V1ImportRun:
    return backend.v1_import.run(job_id)
