# api/routes/flaw_inputs.py
"""Inputs for many flaws at once (M8 slice 7): their sheet, a change to all of them, and their histograms' sources."""

from typing import List

from fastapi import APIRouter, Depends
from starlette.concurrency import run_in_threadpool

from api.deps import get_backend
from backend.domain.flaw_view import FlawBulkChange, FlawBulkOutcome, FlawBulkSheet, FlawChoice, FlawSourceCheck
from backend.wiring import Backend

router = APIRouter(prefix='/flaw-inputs', tags=['flaw inputs'])


@router.post('/sheet', response_model=FlawBulkSheet)
def flaw_bulk_sheet(choice: FlawChoice, backend: Backend = Depends(get_backend)) -> FlawBulkSheet:
    """The chosen flaws' inputs together: those they agree on, and how many values each of the others has."""
    return backend.flaw_bulk_inputs.sheet(choice.flaw_ids)


@router.post('', response_model=FlawBulkOutcome)
async def flaw_bulk_change(change: FlawBulkChange, backend: Backend = Depends(get_backend)) -> FlawBulkOutcome:
    """
    Set the values given (after a fatigue preset's, if one is named) on every
    flaw chosen, and nothing else, under the rules one flaw's inputs follow. A
    value refused for any flaw is 422 with the flaws named, and saves nothing.
    A preset's water depth then re-chooses each flaw's histogram at that depth;
    notes say where it couldn't.
    """
    return await run_in_threadpool(backend.flaw_bulk_inputs.change, change)


@router.post('/preview', response_model=FlawBulkOutcome)
def flaw_bulk_preview(change: FlawBulkChange, backend: Backend = Depends(get_backend)) -> FlawBulkOutcome:
    """What the change would do (flaws changed, answers made stale, histograms re-chosen), or 422; nothing saved."""
    return backend.flaw_bulk_inputs.preview(change)


@router.post('/source-checks', response_model=List[FlawSourceCheck])
async def flaw_source_checks(choice: FlawChoice, backend: Backend = Depends(get_backend)) -> List[FlawSourceCheck]:
    """Each flaw's histogram against its source, read again now (each source file once); nothing changes."""
    return await run_in_threadpool(backend.flaw_bulk_inputs.check_sources, choice.flaw_ids)


@router.post('/histograms/from-source', response_model=List[str])
async def use_source_histograms(choice: FlawChoice, backend: Backend = Depends(get_backend)) -> List[str]:
    """Take the bins each flaw's source gives now; returns the flaws whose histogram changed."""
    return await run_in_threadpool(backend.flaw_bulk_inputs.use_sources, choice.flaw_ids)
