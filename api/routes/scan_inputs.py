# api/routes/scan_inputs.py
"""Inputs for many scans at once (M6 slice 4): their sheet, a change to all of them, and their auto corrosion rates."""

from typing import List

from fastapi import APIRouter, Depends
from starlette.concurrency import run_in_threadpool

from api.deps import get_backend
from backend.domain.bulk_inputs import BulkChange, BulkOutcome, BulkSheet, EachChange, RatesUsed, ScanChoice, ScanRate
from backend.wiring import Backend

router = APIRouter(prefix='/scan-inputs', tags=['scan inputs'])


@router.post('/sheet', response_model=BulkSheet)
def bulk_sheet(choice: ScanChoice, backend: Backend = Depends(get_backend)) -> BulkSheet:
    """The chosen scans' inputs together: those they agree on, and how many values each of the others has."""
    return backend.bulk_inputs.sheet(choice.scan_ids)


@router.post('', response_model=BulkOutcome)
def bulk_change(change: BulkChange, backend: Backend = Depends(get_backend)) -> BulkOutcome:
    """
    Set the values given (after a preset's, if one is named) on every scan
    chosen, and nothing else; under the rules one scan's inputs follow. A
    value refused for any scan is 422 with the scans named, and saves nothing.
    """
    return backend.bulk_inputs.change(change)


@router.post('/preview', response_model=BulkOutcome)
def bulk_preview(change: BulkChange, backend: Backend = Depends(get_backend)) -> BulkOutcome:
    """What the change would do (the scans it changes, the answers it makes stale), or 422 for what it refuses; nothing saved."""
    return backend.bulk_inputs.preview(change)


@router.post('/auto-corrosion-rates', response_model=List[ScanRate])
async def auto_corrosion_rates(choice: ScanChoice, backend: Backend = Depends(get_backend)) -> List[ScanRate]:
    """Each scan's auto corrosion rate with its saved inputs, or why it has none; nothing saved."""
    return await run_in_threadpool(backend.bulk_inputs.auto_rates, choice.scan_ids)


@router.post('/auto-corrosion-rates/use', response_model=RatesUsed)
async def use_auto_corrosion_rates(choice: ScanChoice, backend: Backend = Depends(get_backend)) -> RatesUsed:
    """Work each rate out again and save it as that scan's corrosion rate; scans without one are left as they are."""
    return await run_in_threadpool(backend.bulk_inputs.use_auto_rates, choice.scan_ids)


@router.post('/each', response_model=BulkOutcome)
def each_change(change: EachChange, backend: Backend = Depends(get_backend)) -> BulkOutcome:
    """One input set to each scan's own value, on every scan or (any value refused) none; 422 says which."""
    return backend.bulk_inputs.change_each(change)


@router.post('/each/preview', response_model=BulkOutcome)
def each_preview(change: EachChange, backend: Backend = Depends(get_backend)) -> BulkOutcome:
    """What each_change would do, or what it refuses; nothing saved."""
    return backend.bulk_inputs.change_each(change, dry_run=True)
