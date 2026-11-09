# api/routes/flaw_batches.py
"""Flaw batches and their flaws (M8). A flaw is in at most one flaw batch."""

from typing import List

from fastapi import APIRouter, Depends, status

from api.background import JobLauncher
from api.deps import get_backend, get_job_launcher
from backend.domain.flaw_batch import FlawBatch
from backend.domain.flaw_view import FlawBatchDeletion, FlawBatchDraft, FlawIds, FlawRow
from backend.services.export_jobs import ExportStatus
from backend.wiring import Backend

router = APIRouter(prefix='/flaw-batches', tags=['flaw batches'])


@router.get('', response_model=List[FlawBatch])
def list_flaw_batches(backend: Backend = Depends(get_backend)) -> List[FlawBatch]:
    return backend.flaw_service.batch_list()


@router.post('', response_model=FlawBatch, status_code=status.HTTP_201_CREATED)
def create_flaw_batch(draft: FlawBatchDraft, backend: Backend = Depends(get_backend)) -> FlawBatch:
    return backend.flaw_service.create_batch(draft)


@router.get('/{batch_id}', response_model=FlawBatch)
def get_flaw_batch(batch_id: str, backend: Backend = Depends(get_backend)) -> FlawBatch:
    return backend.flaw_batches.get(batch_id)


@router.put('/{batch_id}', response_model=FlawBatch)
def rename_flaw_batch(batch_id: str, draft: FlawBatchDraft, backend: Backend = Depends(get_backend)) -> FlawBatch:
    """Its name and description."""
    return backend.flaw_service.rename_batch(batch_id, draft)


@router.get('/{batch_id}/flaws', response_model=List[FlawRow])
def flaw_batch_rows(batch_id: str, backend: Backend = Depends(get_backend)) -> List[FlawRow]:
    """The batch's flaws in its order, each as the flaw list shows it."""
    return backend.flaw_service.batch_rows(batch_id)


@router.post('/{batch_id}/flaws', response_model=List[FlawRow])
def move_flaws(batch_id: str, flaws: FlawIds, backend: Backend = Depends(get_backend)) -> List[FlawRow]:
    """Move flaws into the batch, last and in the order given, out of any other batch. Returns its flaws."""
    return backend.flaw_service.move(batch_id, flaws.flaw_ids)


@router.post('/{batch_id}/flaws/remove', response_model=List[FlawRow])
def remove_flaws(batch_id: str, flaws: FlawIds, backend: Backend = Depends(get_backend)) -> List[FlawRow]:
    """Take flaws out of the batch; they stay, in no batch (422 for a flaw not in it). Returns its flaws."""
    return backend.flaw_service.remove(batch_id, flaws.flaw_ids)


@router.put('/{batch_id}/flaws/order', response_model=List[FlawRow])
def reorder_flaws(batch_id: str, flaws: FlawIds, backend: Backend = Depends(get_backend)) -> List[FlawRow]:
    """Every flaw in the batch, once, in its new order (422 otherwise)."""
    return backend.flaw_service.reorder(batch_id, flaws.flaw_ids)


@router.post('/{batch_id}/exports', response_model=ExportStatus, status_code=status.HTTP_202_ACCEPTED)
def export_flaw_batch(batch_id: str, backend: Backend = Depends(get_backend),
                      launch: JobLauncher = Depends(get_job_launcher)) -> ExportStatus:
    """
    Start writing the flaw batch as an Excel workbook in the background (the
    MATLAB output sheet and v1's summary, then v2's sheets); follow it at
    /api/exports/{job_id}.
    """
    started = backend.flaw_batch_export.start(batch_id)
    launch(started.job_id)
    return started


@router.get('/{batch_id}/deletion', response_model=FlawBatchDeletion)
def flaw_batch_deletion(batch_id: str, backend: Backend = Depends(get_backend)) -> FlawBatchDeletion:
    """What deleting it with its flaws would take: flaws and assessments."""
    return backend.flaw_service.batch_deletion(batch_id)


@router.delete('/{batch_id}', response_model=FlawBatchDeletion)
def delete_flaw_batch(batch_id: str, with_flaws: bool = False,
                      backend: Backend = Depends(get_backend)) -> FlawBatchDeletion:
    """The batch; its flaws stay, in no batch, unless with_flaws (409 while one is being assessed)."""
    return backend.flaw_service.delete_batch(batch_id, with_flaws)
