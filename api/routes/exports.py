# api/routes/exports.py
"""Exports written in the background: how one is getting on, and the file once written."""

from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse

from api.deps import get_backend
from backend.services.readings_export import ExportStatus
from backend.wiring import Backend

router = APIRouter(prefix='/exports', tags=['exports'])

XLSX = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'


@router.get('/{job_id}', response_model=ExportStatus)
def get_export(job_id: str, backend: Backend = Depends(get_backend)) -> ExportStatus:
    return backend.readings_export.status(job_id)


@router.get('/{job_id}/file', response_class=FileResponse, responses={
    200: {'content': {XLSX: {}}, 'description': 'The workbook, offered under its export name'}})
def get_export_file(job_id: str, backend: Backend = Depends(get_backend)) -> FileResponse:
    """The written workbook; 409 while it is still being written or if writing it failed."""
    path, filename = backend.readings_export.file(job_id)
    return FileResponse(path, media_type=XLSX, filename=filename)
