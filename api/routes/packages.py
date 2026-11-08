# api/routes/packages.py
"""Packages (M7, ADR 0009): sharing scans as a .corr, written in the background."""

from fastapi import APIRouter, Depends, status

from api.background import JobLauncher
from api.deps import get_backend, get_job_launcher
from backend.domain.package import ShareOrder
from backend.services.export_jobs import ExportStatus
from backend.wiring import Backend

router = APIRouter(prefix='/packages', tags=['packages'])


@router.post('', response_model=ExportStatus, status_code=status.HTTP_202_ACCEPTED)
def share(order: ShareOrder, backend: Backend = Depends(get_backend),
          launch: JobLauncher = Depends(get_job_launcher)) -> ExportStatus:
    """
    Write a batch, or scans, as a .corr package in the background; follow it at
    /api/exports/{job_id}, and fetch it from /file once ready. Scans all in one
    batch travel with it, in its order.
    """
    started = backend.share.start(order)
    launch(started.job_id)
    return started
