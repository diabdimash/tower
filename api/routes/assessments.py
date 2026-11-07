# api/routes/assessments.py
"""Assessments across scans."""

from typing import Dict

from fastapi import APIRouter, Depends

from api.deps import get_backend
from backend.domain.assessment import AssessmentState
from backend.domain.results import AssessmentResults
from backend.wiring import Backend

router = APIRouter(prefix='/assessments', tags=['assessments'])


@router.get('/latest', response_model=Dict[str, AssessmentState])
def latest_assessment_states(backend: Backend = Depends(get_backend)) -> Dict[str, AssessmentState]:
    """Scan id -> its newest assessment's state, for every scan that has been assessed."""
    return backend.assessments.latest_states()


@router.get('/{assessment_id}/results', response_model=AssessmentResults)
def get_assessment_results(assessment_id: str, backend: Backend = Depends(get_backend)) -> AssessmentResults:
    """
    The headline answer per check, each check's remaining life window by
    window along the scan, and, when the assessment is stale, what has changed.
    """
    return backend.assessments.results(assessment_id)
