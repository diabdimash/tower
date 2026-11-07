# api/routes/assessments.py
"""Assessments across scans."""

from typing import Dict

from fastapi import APIRouter, Depends

from api.deps import get_backend
from backend.domain.assessment import AssessmentState
from backend.wiring import Backend

router = APIRouter(prefix='/assessments', tags=['assessments'])


@router.get('/latest', response_model=Dict[str, AssessmentState])
def latest_assessment_states(backend: Backend = Depends(get_backend)) -> Dict[str, AssessmentState]:
    """Scan id -> its newest assessment's state, for every scan that has been assessed."""
    return backend.assessments.latest_states()
