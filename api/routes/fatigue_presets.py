# api/routes/fatigue_presets.py
"""Fatigue presets (M8): named values for some of a flaw's inputs, and perhaps a water depth."""

from typing import List

from fastapi import APIRouter, Depends, status

from api.deps import get_backend
from backend.domain.fatigue_preset import FatiguePreset
from backend.domain.flaw_view import FatiguePresetDeletion, FatiguePresetDraft, FatiguePresetUse
from backend.wiring import Backend

router = APIRouter(prefix='/fatigue-presets', tags=['fatigue presets'])


@router.get('', response_model=List[FatiguePreset])
def list_fatigue_presets(backend: Backend = Depends(get_backend)) -> List[FatiguePreset]:
    return backend.fatigue_presets.list()


@router.get('/overview', response_model=List[FatiguePresetUse])
def fatigue_presets_overview(backend: Backend = Depends(get_backend)) -> List[FatiguePresetUse]:
    """Every fatigue preset with how many flaws were last filled from it and how many of those differ from it now."""
    return backend.flaw_service.preset_overview()


@router.post('', response_model=FatiguePreset, status_code=status.HTTP_201_CREATED)
def create_fatigue_preset(draft: FatiguePresetDraft, backend: Backend = Depends(get_backend)) -> FatiguePreset:
    """409 if another fatigue preset has the name; 422 for an input it can't hold."""
    return backend.flaw_service.create_preset(draft)


@router.put('/{preset_id}', response_model=FatiguePreset)
def update_fatigue_preset(preset_id: str, draft: FatiguePresetDraft,
                          backend: Backend = Depends(get_backend)) -> FatiguePreset:
    """Its name, description, inputs and water depth. Flaws filled from it keep theirs, and show where they now differ."""
    return backend.flaw_service.update_preset(preset_id, draft)


@router.delete('/{preset_id}', response_model=FatiguePresetDeletion)
def delete_fatigue_preset(preset_id: str, backend: Backend = Depends(get_backend)) -> FatiguePresetDeletion:
    """Flaws filled from it keep their inputs, and no longer name it."""
    return backend.flaw_service.delete_preset(preset_id)
