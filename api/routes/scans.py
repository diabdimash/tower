# api/routes/scans.py
"""Scans and their current inputs."""

from typing import List, Optional

from fastapi import APIRouter, Depends, File, Query, Request, Response, UploadFile, status
from starlette.concurrency import run_in_threadpool

from api import readings as readings_format
from api.deps import get_backend
from backend.domain.assessment import AssessmentInputs
from backend.domain.reading_view import ReadingLimits, ReadingSummary
from backend.domain.scan import Scan
from backend.wiring import Backend

router = APIRouter(prefix='/scans', tags=['scans'])


@router.get('', response_model=List[Scan])
def list_scans(backend: Backend = Depends(get_backend)) -> List[Scan]:
    return backend.scans.list()


@router.post('/import', response_model=Scan, status_code=status.HTTP_201_CREATED)
async def import_scan(file: UploadFile = File(description='A measurement file: .csv, .xlsx or .xls'),
                      backend: Backend = Depends(get_backend)) -> Scan:
    """A new scan from a measurement file, named after it and with no inputs yet. Unreadable files are 422."""
    content = await file.read()
    # Reading a workbook takes a moment; off the event loop, so other requests carry on
    return await run_in_threadpool(backend.scan_import.import_file, content, file.filename or 'scan')


@router.get('/{scan_id}', response_model=Scan)
def get_scan(scan_id: str, backend: Backend = Depends(get_backend)) -> Scan:
    return backend.scans.get(scan_id)


@router.get('/{scan_id}/readings', response_class=Response, responses={
    200: {'content': {readings_format.MEDIA_TYPE: {}},
          'description': 'The readings in the binary layout api/readings.py describes'},
    304: {'description': 'Unchanged since the ETag sent in If-None-Match'}})
def get_readings(scan_id: str, request: Request, backend: Backend = Depends(get_backend)) -> Response:
    """The scan's readings and labels in one binary response, revalidated by ETag."""
    grid = backend.scans.grid(scan_id)
    tag = readings_format.etag(grid)
    headers = {'ETag': tag, 'Cache-Control': 'no-cache'}
    if request.headers.get('if-none-match') == tag:
        return Response(status_code=status.HTTP_304_NOT_MODIFIED, headers=headers)
    return Response(readings_format.encode(grid), media_type=readings_format.MEDIA_TYPE, headers=headers)


class PreviewLimits:
    """
    Reading limits to try instead of the scan's own: any given replaces the
    scan's value (minimum_real_value_mm=0 means no minimum). Nothing is saved.
    """

    def __init__(self, nominal_wall_in: Optional[float] = Query(None, gt=0),
                 minimum_real_value_mm: Optional[float] = Query(None, ge=0),
                 upper_reading_limit: Optional[float] = Query(None, gt=0)):
        self.given = {k: v for k, v in (('nominal_wall_in', nominal_wall_in),
                                        ('minimum_real_value_mm', minimum_real_value_mm),
                                        ('upper_reading_limit', upper_reading_limit)) if v is not None}

    def limits(self, backend: Backend, scan_id: str) -> Optional[ReadingLimits]:
        if not self.given:
            return None
        own = ReadingLimits.of(backend.scans.inputs(scan_id))
        return ReadingLimits(**{**own.model_dump(), **self.given})


@router.get('/{scan_id}/reading-summary', response_model=ReadingSummary)
def get_reading_summary(scan_id: str, preview: PreviewLimits = Depends(),
                        backend: Backend = Depends(get_backend)) -> ReadingSummary:
    """How the scan's readings stand against its reading limits (or the ones given): valid, excluded, bands."""
    return backend.reading_view.summary(scan_id, preview.limits(backend, scan_id))


@router.get('/{scan_id}/reading-classes', response_class=Response, responses={
    200: {'content': {'application/octet-stream': {}},
          'description': "One byte per reading, row by row: its class code (engine/corrosion/bands.py)"}})
def get_reading_classes(scan_id: str, preview: PreviewLimits = Depends(),
                        backend: Backend = Depends(get_backend)) -> Response:
    """Each reading's class against the scan's reading limits (or the ones given), for colouring the grid."""
    codes = backend.reading_view.classes(scan_id, preview.limits(backend, scan_id))
    return Response(codes.tobytes(), media_type='application/octet-stream', headers={'Cache-Control': 'no-store'})


@router.get('/{scan_id}/inputs', response_model=Optional[AssessmentInputs])
def get_inputs(scan_id: str, backend: Backend = Depends(get_backend)) -> Optional[AssessmentInputs]:
    """The scan's current inputs; null until set."""
    return backend.scans.inputs(scan_id)


@router.put('/{scan_id}/inputs', response_model=AssessmentInputs)
def set_inputs(scan_id: str, inputs: AssessmentInputs, backend: Backend = Depends(get_backend)) -> AssessmentInputs:
    """Replace the scan's current inputs; unknown or invalid values are rejected (422)."""
    backend.scans.set_inputs(scan_id, inputs)
    return backend.scans.inputs(scan_id)
