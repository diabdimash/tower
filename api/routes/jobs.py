# api/routes/jobs.py
"""Recent jobs (M9 slice 2): what Home lists as running and recent work."""

from typing import List

from fastapi import APIRouter, Depends, Query

from api.deps import get_backend
from backend.domain.job import JobActivity
from backend.wiring import Backend

router = APIRouter(prefix='/jobs', tags=['jobs'])


@router.get('', response_model=List[JobActivity])
def recent_jobs(limit: int = Query(20, ge=1, le=200), backend: Backend = Depends(get_backend)) -> List[JobActivity]:
    """The newest first, each with whether it is still running and what it was about."""
    return backend.activity.recent(limit)
