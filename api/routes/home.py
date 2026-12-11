# api/routes/home.py
"""Home: how each module stands, by batch; and the sidebar's counts."""

from fastapi import APIRouter, Depends
from starlette.concurrency import run_in_threadpool

from api.deps import get_backend
from backend.domain.home import Home, Sidebar
from backend.wiring import Backend

router = APIRouter(prefix='/home', tags=['home'])


@router.get('', response_model=Home)
async def home(backend: Backend = Depends(get_backend)) -> Home:
    """Each module's scans or flaws counted by remaining life level and state, overall and per batch."""
    return await run_in_threadpool(backend.home.home)


# Not under /home: the sidebar reads it on every move, whatever the screen
sidebar_router = APIRouter(prefix='/sidebar', tags=['home'])


@sidebar_router.get('', response_model=Sidebar)
def sidebar(backend: Backend = Depends(get_backend)) -> Sidebar:
    """How many scans and flaws are in no batch, and every batch and flaw batch with its count."""
    return backend.home.sidebar()
