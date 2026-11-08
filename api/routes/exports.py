# api/routes/exports.py
"""Files written in the background (workbooks, packages): how one is getting on, and the file once written."""

from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse

from api.deps import get_backend
from backend.services.export_jobs import ExportStatus
from backend.wiring import Backend

router = APIRouter(prefix='/exports', tags=['exports'])

XLSX = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
MEDIA_TYPES = {'.xlsx': XLSX, '.corr': 'application/zip'}


@router.get('/{job_id}', response_model=ExportStatus)
def get_export(job_id: str, backend: Backend = Depends(get_backend)) -> ExportStatus:
    return backend.exports.status(job_id)


@router.get('/{job_id}/file', response_class=FileResponse, responses={
    200: {'content': {media: {} for media in MEDIA_TYPES.values()}, 'description': 'The file, offered under its name'}})
def get_export_file(job_id: str, backend: Backend = Depends(get_backend)) -> FileResponse:
    """The written file; 409 while it is still being written or if writing it failed."""
    path, filename = backend.exports.file(job_id)
    return FileResponse(path, media_type=MEDIA_TYPES.get(path.suffix, 'application/octet-stream'), filename=filename)
