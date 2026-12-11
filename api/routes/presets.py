# api/routes/presets.py
"""Presets: sets of inputs a scan's inputs can be filled from; made, edited and deleted here (M6 slice 5)."""

from typing import List

from fastapi import APIRouter, Depends, status

from api.deps import get_backend
from backend.domain.preset import Preset, PresetDeletion, PresetDraft, PresetsOverview
from backend.wiring import Backend

router = APIRouter(prefix='/presets', tags=['presets'])


@router.get('', response_model=List[Preset])
def list_presets(backend: Backend = Depends(get_backend)) -> List[Preset]:
    return backend.presets.list()


@router.get('/overview', response_model=PresetsOverview)
def presets_overview(backend: Backend = Depends(get_backend)) -> PresetsOverview:
    """Every preset with how many scans were last filled from it and how many of those differ from it now."""
    return backend.preset_service.overview()


@router.post('', response_model=Preset, status_code=status.HTTP_201_CREATED)
def create_preset(draft: PresetDraft, backend: Backend = Depends(get_backend)) -> Preset:
    """409 if another preset has the name."""
    return backend.preset_service.create(draft)


@router.post('/riser-models', response_model=List[Preset])
def add_riser_presets(backend: Backend = Depends(get_backend)) -> List[Preset]:
    """Add v1's riser presets (FT-H, HMF, MR-6) that aren't here yet; returns those added."""
    return backend.preset_service.add_riser_presets()


@router.put('/{preset_id}', response_model=Preset)
def update_preset(preset_id: str, draft: PresetDraft, backend: Backend = Depends(get_backend)) -> Preset:
    """Its name, offering and inputs. Scans filled from it keep theirs, and show where they now differ."""
    return backend.preset_service.update(preset_id, draft)


@router.delete('/{preset_id}', response_model=PresetDeletion)
def delete_preset(preset_id: str, backend: Backend = Depends(get_backend)) -> PresetDeletion:
    """Scans filled from it keep their inputs, and no longer name it."""
    return backend.preset_service.delete(preset_id)
