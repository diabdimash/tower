# api/routes/home.py
"""Home (M9 slice 2): how each module stands, by batch."""

from fastapi import APIRouter, Depends
from starlette.concurrency import run_in_threadpool

from api.deps import get_backend
from backend.domain.home import Home
from backend.wiring import Backend

router = APIRouter(prefix='/home', tags=['home'])


@router.get('', response_model=Home)
async def home(backend: Backend = Depends(get_backend)) -> Home:
    """Each module's scans or flaws counted by remaining life level and state, overall and per batch."""
    return await run_in_threadpool(backend.home.home)
