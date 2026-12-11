# api/routes/batches.py
"""Batches and their scans (M6 slice 1). A scan is in at most one batch."""

from typing import List

from fastapi import APIRouter, Depends, File, Response, UploadFile, status
from starlette.concurrency import run_in_threadpool

from api.background import JobLauncher
from api.deps import get_backend, get_job_launcher
from backend.domain.batch import Batch, BatchDeletion, BatchDraft, ScanIds
from backend.domain.batch_view import BatchOverview, ScanQuality
from backend.domain.bulk_inputs import SheetRead
from backend.domain.scan import Scan
from backend.services.export_jobs import ExportStatus
from backend.wiring import Backend

router = APIRouter(prefix='/batches', tags=['batches'])


@router.get('', response_model=List[Batch])
def list_batches(backend: Backend = Depends(get_backend)) -> List[Batch]:
    return backend.batch_service.list()


@router.post('', response_model=Batch, status_code=status.HTTP_201_CREATED)
def create_batch(draft: BatchDraft, backend: Backend = Depends(get_backend)) -> Batch:
    return backend.batch_service.create(draft)


@router.get('/{batch_id}', response_model=Batch)
def get_batch(batch_id: str, backend: Backend = Depends(get_backend)) -> Batch:
    return backend.batch_service.get(batch_id)


@router.put('/{batch_id}', response_model=Batch)
def rename_batch(batch_id: str, draft: BatchDraft, backend: Backend = Depends(get_backend)) -> Batch:
    """Its name and description."""
    return backend.batch_service.rename(batch_id, draft)


@router.get('/{batch_id}/overview', response_model=BatchOverview)
def batch_overview(batch_id: str, backend: Backend = Depends(get_backend)) -> BatchOverview:
    """Every scan in order with its state and newest answer, and how the batch stands against the levels."""
    return backend.batch_service.overview(batch_id)


@router.get('/{batch_id}/quality', response_model=List[ScanQuality])
async def batch_quality(batch_id: str, backend: Backend = Depends(get_backend)) -> List[ScanQuality]:
    """Each scan's valid readings and excluded counts, in order; the first time, each scan's readings are read."""
    return await run_in_threadpool(backend.batch_service.quality, batch_id)


@router.post('/{batch_id}/exports', response_model=ExportStatus, status_code=status.HTTP_202_ACCEPTED)
def export_batch(batch_id: str, backend: Backend = Depends(get_backend),
                 launch: JobLauncher = Depends(get_job_launcher)) -> ExportStatus:
    """Start writing the batch as v1's Excel workbook in the background; follow it at /api/exports/{job_id}."""
    started = backend.batch_export.start(batch_id)
    launch(started.job_id)
    return started


@router.get('/{batch_id}/deletion', response_model=BatchDeletion)
def batch_deletion(batch_id: str, backend: Backend = Depends(get_backend)) -> BatchDeletion:
    """What deleting it with its scans would take: scans, assessments and readings versions."""
    return backend.batch_service.deletion(batch_id)


@router.delete('/{batch_id}', response_model=BatchDeletion)
def delete_batch(batch_id: str, with_scans: bool = False, backend: Backend = Depends(get_backend)) -> BatchDeletion:
    """The batch; its scans stay, in no batch, unless with_scans (409 while one is being assessed)."""
    return backend.batch_service.delete(batch_id, with_scans)


@router.get('/{batch_id}/scans', response_model=List[Scan])
def batch_scans(batch_id: str, backend: Backend = Depends(get_backend)) -> List[Scan]:
    """In the batch's order."""
    return backend.batch_service.scans_of(batch_id)


@router.post('/{batch_id}/scans', response_model=List[Scan])
def move_scans(batch_id: str, scans: ScanIds, backend: Backend = Depends(get_backend)) -> List[Scan]:
    """Move scans into the batch, last and in the order given, out of any other batch. Returns its scans."""
    return backend.batch_service.move(batch_id, scans.scan_ids)


@router.post('/{batch_id}/scans/remove', response_model=List[Scan])
def remove_scans(batch_id: str, scans: ScanIds, backend: Backend = Depends(get_backend)) -> List[Scan]:
    """Take scans out of the batch; they stay, in no batch (422 for a scan not in it). Returns its scans."""
    return backend.batch_service.remove(batch_id, scans.scan_ids)


@router.put('/{batch_id}/scans/order', response_model=List[Scan])
def reorder_scans(batch_id: str, scans: ScanIds, backend: Backend = Depends(get_backend)) -> List[Scan]:
    """Every scan in the batch, once, in its new order (422 otherwise)."""
    return backend.batch_service.reorder(batch_id, scans.scan_ids)


@router.post('/{batch_id}/import', response_model=Scan, status_code=status.HTTP_201_CREATED)
async def import_into_batch(batch_id: str,
                            file: UploadFile = File(description='A measurement file: .csv, .xlsx or .xls'),
                            backend: Backend = Depends(get_backend)) -> Scan:
    """A new scan from a measurement file, last in the batch. Unreadable files are 422."""
    content = await file.read()
    return await run_in_threadpool(backend.batch_service.import_file, batch_id, content, file.filename or 'scan')


XLSX_TYPE = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'


@router.get('/{batch_id}/input-sheets/{key}', response_class=Response, responses={
    200: {'content': {XLSX_TYPE: {}}, 'description': 'The sheet, an .xlsx workbook'}})
def get_batch_input_sheet(batch_id: str, key: str, backend: Backend = Depends(get_backend)) -> Response:
    """One input for the batch's scans as a workbook to fill in: a row per scan, with the value it has now."""
    content = backend.input_sheets.write(batch_id, key)
    name = backend.input_sheets.filename(batch_id, key)
    return Response(content, media_type=XLSX_TYPE, headers={'Content-Disposition': f'attachment; filename="{name}"'})


@router.post('/{batch_id}/input-sheets/{key}/read', response_model=SheetRead)
async def read_batch_input_sheet(batch_id: str, key: str,
                           file: UploadFile = File(description='The filled-in sheet: .xlsx, or .csv / tab-separated text'),
                           backend: Backend = Depends(get_backend)) -> SheetRead:
    """The values in a filled-in sheet matched to the batch's scans; nothing saved. Unreadable sheets are 422."""
    content = await file.read()
    return await run_in_threadpool(backend.input_sheets.read, batch_id, key, content, file.filename or 'sheet')
