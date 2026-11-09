# api/routes/histogram_sources.py
"""Histogram sources (M8): stress histogram folders added on this machine under a name."""

from typing import List

from fastapi import APIRouter, Depends, Response, status
from starlette.concurrency import run_in_threadpool

from api.deps import get_backend
from backend.domain.flaw import HistogramSource
from backend.domain.flaw_view import SourceDepth, SourceDraft, SourceRename
from backend.wiring import Backend

router = APIRouter(prefix='/histogram-sources', tags=['histogram sources'])


@router.get('', response_model=List[HistogramSource])
def list_histogram_sources(backend: Backend = Depends(get_backend)) -> List[HistogramSource]:
    """By name."""
    return backend.flaw_service.sources()


@router.post('', response_model=HistogramSource, status_code=status.HTTP_201_CREATED)
def add_histogram_source(draft: SourceDraft, backend: Backend = Depends(get_backend)) -> HistogramSource:
    """409 when the name, or the folder, is already a source here."""
    return backend.flaw_service.add_source(draft)


@router.put('/{source_id}', response_model=HistogramSource)
def rename_histogram_source(source_id: str, draft: SourceRename,
                            backend: Backend = Depends(get_backend)) -> HistogramSource:
    """Flaws keep the name their histogram was chosen under."""
    return backend.histogram_sources.rename(source_id, draft.name)


@router.delete('/{source_id}', status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
def remove_histogram_source(source_id: str, backend: Backend = Depends(get_backend)) -> Response:
    """Forget it here; flaws keep their histograms."""
    backend.histogram_sources.remove(source_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get('/{source_id}/depths', response_model=List[SourceDepth])
async def histogram_source_depths(source_id: str, backend: Backend = Depends(get_backend)) -> List[SourceDepth]:
    """The water depths its files offer, shallowest first, each with its zones; 409 when it can't be read."""
    return await run_in_threadpool(backend.flaw_service.source_depths, source_id)
