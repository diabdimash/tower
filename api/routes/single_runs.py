"""
Single runs: assessing a scan from its screen, followed until it is
stored, failed or cancelled (backend/domain/single_run.py).
"""

from typing import Optional

from fastapi import APIRouter, Depends, status

from api.background import JobLauncher
from api.deps import get_backend, get_job_launcher
from backend.domain.single_run import SingleRun, AssessOrder
from backend.wiring import Backend

router = APIRouter(tags=['single runs'])


@router.post('/scans/{scan_id}/single-runs', response_model=SingleRun, status_code=status.HTTP_202_ACCEPTED)
def start_single_run(scan_id: str, order: AssessOrder, backend: Backend = Depends(get_backend),
                         launch: JobLauncher = Depends(get_job_launcher)) -> SingleRun:
    """
    Assess the scan's readings and inputs as the screen shows them, in the
    background; follow it at /api/single-runs/{job_id}. A run of the same
    already going is returned rather than doubled. 409 when the scan has no
    inputs, when what was shown has since changed, or when it is being
    assessed with something else.
    """
    run, needs_launch = backend.single_runs.start(scan_id, order)
    if needs_launch:
        launch(run.job_id)
    return run


@router.get('/scans/{scan_id}/single-runs/latest', response_model=Optional[SingleRun])
def latest_single_run(scan_id: str, backend: Backend = Depends(get_backend)) -> Optional[SingleRun]:
    """The scan's newest run, in whatever state; null if it has never had one."""
    return backend.single_runs.latest(scan_id)


@router.get('/single-runs/{job_id}', response_model=SingleRun)
def get_single_run(job_id: str, backend: Backend = Depends(get_backend)) -> SingleRun:
    return backend.single_runs.get(job_id)


@router.post('/single-runs/{job_id}/cancel', response_model=SingleRun)
def cancel_single_run(job_id: str, backend: Backend = Depends(get_backend)) -> SingleRun:
    """Stop the run, at its next window; nothing is stored. A run that has already stopped is left as it is."""
    return backend.single_runs.cancel(job_id)
