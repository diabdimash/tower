# api/routes/scans.py
"""Scans and their current inputs."""

from typing import List, Optional

from fastapi import APIRouter, Depends

from api.deps import get_backend
from backend.domain.assessment import AssessmentInputs
from backend.domain.scan import Scan
from backend.wiring import Backend

router = APIRouter(prefix='/scans', tags=['scans'])


@router.get('', response_model=List[Scan])
def list_scans(backend: Backend = Depends(get_backend)) -> List[Scan]:
    return backend.scans.list()


@router.get('/{scan_id}', response_model=Scan)
def get_scan(scan_id: str, backend: Backend = Depends(get_backend)) -> Scan:
    return backend.scans.get(scan_id)


@router.get('/{scan_id}/inputs', response_model=Optional[AssessmentInputs])
def get_inputs(scan_id: str, backend: Backend = Depends(get_backend)) -> Optional[AssessmentInputs]:
    """The scan's current inputs; null until set."""
    return backend.scans.inputs(scan_id)


@router.put('/{scan_id}/inputs', response_model=AssessmentInputs)
def set_inputs(scan_id: str, inputs: AssessmentInputs, backend: Backend = Depends(get_backend)) -> AssessmentInputs:
    """Replace the scan's current inputs; unknown or invalid values are rejected (422)."""
    backend.scans.set_inputs(scan_id, inputs)
    return backend.scans.inputs(scan_id)
