# api/routes/presets.py
"""Presets: sets of inputs a scan's inputs can be filled from."""

from typing import List

from fastapi import APIRouter, Depends

from api.deps import get_backend
from backend.domain.preset import Preset
from backend.wiring import Backend

router = APIRouter(prefix='/presets', tags=['presets'])


@router.get('', response_model=List[Preset])
def list_presets(backend: Backend = Depends(get_backend)) -> List[Preset]:
    return backend.presets.list()
