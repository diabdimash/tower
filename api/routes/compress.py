# api/routes/compress.py
"""Compress (M6 slice 8): what it would do, and a run of it in the background."""

from typing import List

from fastapi import APIRouter, Depends, status

from api.background import JobLauncher
from api.deps import get_backend, get_job_launcher
from backend.domain.bulk_inputs import ScanChoice
from backend.domain.compress import CompressOrder, CompressPlan, CompressRun
from backend.wiring import Backend

router = APIRouter(prefix='/compress', tags=['compress'])


@router.post('/preview', response_model=List[CompressPlan])
def preview_compress(choice: ScanChoice, backend: Backend = Depends(get_backend)) -> List[CompressPlan]:
    """What compress would do to each scan, or why it can't; nothing is written."""
    return backend.compress.preview(choice.scan_ids)


@router.post('', response_model=CompressRun, status_code=status.HTTP_202_ACCEPTED)
def start_compress(order: CompressOrder, backend: Backend = Depends(get_backend),
                   launch: JobLauncher = Depends(get_job_launcher)) -> CompressRun:
    """Compress the scans that can be, in the background; those that can't are listed. Follow it at /compress/{job_id}."""
    started = backend.compress.start(order)
    launch(started.job_id)
    return started


@router.get('/{job_id}', response_model=CompressRun)
def get_compress(job_id: str, backend: Backend = Depends(get_backend)) -> CompressRun:
    return backend.compress.status(job_id)
