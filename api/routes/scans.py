# api/routes/scans.py
"""Scans: their readings and saved versions of them, inputs, assessment states, and exports."""

from typing import List, Optional

from fastapi import APIRouter, Depends, File, Query, Request, Response, UploadFile, status
from pydantic import BaseModel, ConfigDict, Field
from starlette.concurrency import run_in_threadpool

from api import readings as readings_format
from api.background import JobLauncher
from api.deps import get_backend, get_job_launcher
from backend.domain.assessment import AssessmentInputs, AssessmentState
from backend.domain.batch_view import ScansOverview
from backend.domain.reading_view import ReadingLimits, ReadingSummary
from backend.domain.readings_edit import EditOutcome, ReadingsEdit
from backend.domain.scan import ReadingsVersion, Scan
from backend.domain.scan_inputs import AutoCorrosionRate, InputsChange, PresetChoice, ScanInputs
from backend.services.readings_export import ExportStatus, ExportView
from backend.wiring import Backend

router = APIRouter(prefix='/scans', tags=['scans'])


@router.get('', response_model=List[Scan])
def list_scans(backend: Backend = Depends(get_backend)) -> List[Scan]:
    return backend.scans.list()


@router.get('/overview', response_model=ScansOverview)
async def scans_overview(backend: Backend = Depends(get_backend)) -> ScansOverview:
    """Every scan as its batch's table shows it, grouped by batch: batches holding scans newest first, then the rest."""
    return await run_in_threadpool(backend.batch_service.scans_overview)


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
    scan = backend.scans.get(scan_id)
    file = backend.scans.readings_file(scan_id, scan.fingerprint)
    if not file.exists():
        backend.scans.grid(scan_id)   # raises ReadingsMissing, naming the scan
    tag = readings_format.etag(scan.fingerprint, file)
    headers = {'ETag': tag, 'Cache-Control': 'no-cache'}
    if request.headers.get('if-none-match') == tag:
        return Response(status_code=status.HTTP_304_NOT_MODIFIED, headers=headers)
    grid = backend.scans.grid(scan_id, scan.fingerprint)
    return Response(readings_format.encode(grid, scan.fingerprint), media_type=readings_format.MEDIA_TYPE, headers=headers)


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
        return _with(backend, scan_id, self.given) if self.given else None


def _with(backend: Backend, scan_id: str, given: dict) -> ReadingLimits:
    """The scan's own reading limits with the given ones in place of its values."""
    own = ReadingLimits.of(backend.scans.inputs(scan_id))
    return ReadingLimits(**{**own.model_dump(), **given})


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


@router.post('/{scan_id}/readings/edits', response_model=EditOutcome)
def save_readings_edit(scan_id: str, edit: ReadingsEdit, backend: Backend = Depends(get_backend)) -> EditOutcome:
    """
    Save edited readings as a new version of the scan's readings (ADR 0008),
    merged with anything saved since `base`. A reading changed elsewhere too
    comes back as a conflict, and then nothing is saved.
    """
    return backend.readings_edit.save(scan_id, edit)


@router.get('/{scan_id}/readings/versions', response_model=List[ReadingsVersion])
def list_readings_versions(scan_id: str, backend: Backend = Depends(get_backend)) -> List[ReadingsVersion]:
    """Every saved version of the scan's readings, oldest first."""
    return backend.readings_edit.versions(scan_id)


@router.get('/{scan_id}/assessments', response_model=List[AssessmentState])
def list_assessment_states(scan_id: str, backend: Backend = Depends(get_backend)) -> List[AssessmentState]:
    """The scan's assessments, newest first, and whether each still describes the scan."""
    return backend.assessments.states(scan_id)


class ExportOrder(BaseModel):
    """
    Which readings to export: a saved version (default: the current one), all
    readings or only valid ones, against the scan's reading limits or with
    any of them replaced, as the grid's preview does.
    """
    model_config = ConfigDict(frozen=True, extra='forbid')

    view: ExportView = 'all'
    fingerprint: Optional[str] = None
    nominal_wall_in: Optional[float] = Field(None, gt=0)
    minimum_real_value_mm: Optional[float] = Field(None, ge=0)
    upper_reading_limit: Optional[float] = Field(None, gt=0)


@router.post('/{scan_id}/exports', response_model=ExportStatus, status_code=status.HTTP_202_ACCEPTED)
def export_readings(scan_id: str, order: ExportOrder, backend: Backend = Depends(get_backend),
                    launch: JobLauncher = Depends(get_job_launcher)) -> ExportStatus:
    """Start writing the readings as an Excel workbook in the background; follow it at /api/exports/{job_id}."""
    given = order.model_dump(include={'nominal_wall_in', 'minimum_real_value_mm', 'upper_reading_limit'},
                             exclude_none=True)
    started = backend.readings_export.start(scan_id, order.view, _with(backend, scan_id, given), order.fingerprint)
    launch(started.job_id)
    return started


@router.post('/{scan_id}/result-exports', response_model=ExportStatus, status_code=status.HTTP_202_ACCEPTED)
def export_results(scan_id: str, backend: Backend = Depends(get_backend),
                   launch: JobLauncher = Depends(get_job_launcher)) -> ExportStatus:
    """Start writing the scan's results as the batch export's workbook, for this one scan; follow it at /api/exports/{job_id}."""
    started = backend.batch_export.start_scan(scan_id)
    launch(started.job_id)
    return started


@router.get('/{scan_id}/inputs', response_model=Optional[AssessmentInputs])
def get_inputs(scan_id: str, backend: Backend = Depends(get_backend)) -> Optional[AssessmentInputs]:
    """The scan's current inputs; null until set."""
    return backend.scans.inputs(scan_id)


@router.get('/{scan_id}/input-sheet', response_model=ScanInputs)
def get_input_sheet(scan_id: str, backend: Backend = Depends(get_backend)) -> ScanInputs:
    """The scan's inputs as the inputs screen shows them (the defaults until set), with their preset and derived values."""
    return backend.scan_inputs.get(scan_id)


@router.patch('/{scan_id}/inputs', response_model=ScanInputs)
def change_inputs(scan_id: str, change: InputsChange, backend: Backend = Depends(get_backend)) -> ScanInputs:
    """
    Save some inputs' new values over the inputs as they are saved now. A value
    that can't be used is rejected (422, each problem at its input) and nothing is saved.
    """
    return backend.scan_inputs.change(scan_id, change)


@router.post('/{scan_id}/inputs/preset', response_model=ScanInputs)
def apply_preset(scan_id: str, choice: PresetChoice, backend: Backend = Depends(get_backend)) -> ScanInputs:
    """Fill the inputs the preset holds; the others stay as they are."""
    return backend.scan_inputs.apply_preset(scan_id, choice.preset_id)


@router.get('/{scan_id}/auto-corrosion-rate', response_model=AutoCorrosionRate)
def get_auto_corrosion_rate(scan_id: str, backend: Backend = Depends(get_backend)) -> AutoCorrosionRate:
    """The corrosion rate the scan's thinnest valid reading implies with its saved inputs; not saved. 409 when there is none."""
    return backend.scan_inputs.auto_corrosion_rate(scan_id)
