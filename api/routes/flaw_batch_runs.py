# api/routes/flaw_batch_runs.py
"""Flaw batch runs (M8 slice 7): assessing a flaw batch's flaws that need it, or those chosen, followed until done."""

from typing import Optional

from fastapi import APIRouter, Depends, status

from api.deps import get_backend
from backend.domain.flaw_batch_run import FlawBatchRun, FlawBatchRunOrder, FlawBatchRunStart
from backend.wiring import Backend

router = APIRouter(tags=['flaw batch runs'])


@router.post('/flaw-batches/{batch_id}/runs', response_model=FlawBatchRunStart, status_code=status.HTTP_202_ACCEPTED)
def start_flaw_batch_run(batch_id: str, order: FlawBatchRunOrder,
                         backend: Backend = Depends(get_backend)) -> FlawBatchRunStart:
    """
    Assess the flaw batch's flaws that need it (never assessed, stale, older
    engine), or exactly those named, each with the inputs and histogram it has
    now; flaws without inputs or a histogram, or being assessed on their own,
    are listed rather than taken. A run of the flaw batch already going is
    returned (joined) instead. Runs go one flaw batch at a time; others queue.
    409 when nothing can be assessed.
    """
    return backend.flaw_batch_runs.start(batch_id, order)


@router.get('/flaw-batches/{batch_id}/runs/latest', response_model=Optional[FlawBatchRun])
def latest_flaw_batch_run(batch_id: str, backend: Backend = Depends(get_backend)) -> Optional[FlawBatchRun]:
    """The flaw batch's newest run, in whatever state; null if it has never had one."""
    return backend.flaw_batch_runs.latest(batch_id)


@router.get('/flaw-batch-runs/{job_id}', response_model=FlawBatchRun)
def get_flaw_batch_run(job_id: str, backend: Backend = Depends(get_backend)) -> FlawBatchRun:
    return backend.flaw_batch_runs.get(job_id)


@router.post('/flaw-batch-runs/{job_id}/cancel', response_model=FlawBatchRun)
def cancel_flaw_batch_run(job_id: str, backend: Backend = Depends(get_backend)) -> FlawBatchRun:
    """Flaws not started aren't; a running one stops at its next report; finished ones keep their answers."""
    return backend.flaw_batch_runs.cancel(job_id)
