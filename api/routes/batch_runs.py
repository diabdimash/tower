# api/routes/batch_runs.py
"""Batch runs (M6 slice 3): assessing a batch's scans that need it, or those chosen, followed until done."""

from typing import Optional

from fastapi import APIRouter, Depends, status

from api.deps import get_backend
from backend.domain.batch_run import BatchRun, BatchRunOrder, BatchRunStart
from backend.wiring import Backend

router = APIRouter(tags=['batch runs'])


@router.post('/batches/{batch_id}/runs', response_model=BatchRunStart, status_code=status.HTTP_202_ACCEPTED)
def start_batch_run(batch_id: str, order: BatchRunOrder, backend: Backend = Depends(get_backend)) -> BatchRunStart:
    """
    Assess the batch's scans that need it (never assessed, stale, older
    engine, failed), or exactly those named, each with the readings and
    inputs it has now; scans without inputs, or being assessed on their own,
    are listed rather than taken. A run of the batch already going is
    returned (joined) instead. Runs go one batch at a time; others queue.
    409 when nothing can be assessed.
    """
    return backend.batch_runs.start(batch_id, order)


@router.get('/batches/{batch_id}/runs/latest', response_model=Optional[BatchRun])
def latest_batch_run(batch_id: str, backend: Backend = Depends(get_backend)) -> Optional[BatchRun]:
    """The batch's newest run, in whatever state; null if it has never had one."""
    return backend.batch_runs.latest(batch_id)


@router.get('/batch-runs/{job_id}', response_model=BatchRun)
def get_batch_run(job_id: str, backend: Backend = Depends(get_backend)) -> BatchRun:
    return backend.batch_runs.get(job_id)


@router.post('/batch-runs/{job_id}/cancel', response_model=BatchRun)
def cancel_batch_run(job_id: str, backend: Backend = Depends(get_backend)) -> BatchRun:
    """Scans not started aren't, running ones stop at their next window; finished ones keep their answers."""
    return backend.batch_runs.cancel(job_id)
