# api/errors.py
"""
Backend exceptions as HTTP responses, in one shape the frontend can rely on:

    {"error": "<exception name>", "detail": "<message>"}

Anything not found is 404; anything that can't be done in the current state
(no inputs yet, a job already running, detail that no longer reproduces) is
409; inputs the backend rejects are 422. An unexpected error is 500 with its
name, never a stack trace; a full disk, a file held by another program and a
stored record that no longer reads get a plain message instead of the OS's.
"""

import errno
import logging
import traceback
from pathlib import Path
from typing import List, Optional, Union

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException
from pydantic import BaseModel, ValidationError

from backend.services.single_runs import AlreadyBeingAssessed, AssessedInBatch, ChangedSinceShown
from backend.services.batch_runs import NotInThisBatch, NothingToAssess
from backend.services.assessments import DetailUnavailable
from backend.services.batches import NotInBatch, ScanBusy
from backend.services.assessments import NoInputs as NoScanInputs
from backend.services.fatigue import HistoryUnavailable, NoHistogram
from backend.services.fatigue import NoInputs as NoFlawInputs
from backend.services.flaws import FatiguePresetNameTaken, FlawBusy, HistogramNotFound, NotInThisFlawBatch
from backend.services.compress import NotCompressible, NothingToCompress, ReadingsSavedSince
from backend.services.readings_edit import ReadingsBusy, ReadingsReshaped, RejectedEdit
from backend.services.readings_export import ExportNotFound, ExportNotReady, TooWideForExcel
from backend.services.rejected import RejectedInputs
from backend.services.scan_inputs import NoCorrosionRate
from backend.services.input_sheets import UnknownSheetInput, UnreadableSheet
from backend.store.assessments import AssessmentNotFound
from backend.store.batches import BatchNotFound
from backend.store.fatigue_assessments import FatigueAssessmentNotFound
from backend.store.fatigue_presets import FatiguePresetNotFound
from backend.store.flaw_batches import FlawBatchNotFound
from backend.store.flaws import FlawNotFound
from backend.store.histogram_sources import HistogramSourceNotFound, HistogramSourceTaken
from backend.store.histogram_source import HistogramUnavailable
from backend.store.measurement_files import UnreadableFile
from backend.services.joint_lists import JointListRefused
from backend.store.jobs import JobBusy, JobFinished, JobNotFound
from backend.store.presets import PresetNameTaken, PresetNotFound
from backend.services.package_import import PackageNotReady
from backend.services.updates import NoUpdate
from backend.services.v1_import import V1FolderRefused, V1ImportRunning
from backend.store.scans import ReadingsMissing, ReadingsVersionNotFound, ScanNotFound

logger = logging.getLogger(__name__)

NOT_FOUND = (ScanNotFound, AssessmentNotFound, BatchNotFound, PresetNotFound, FlawNotFound,
             FatigueAssessmentNotFound, FlawBatchNotFound, FatiguePresetNotFound, JobNotFound,
             ReadingsVersionNotFound, ExportNotFound, HistogramSourceNotFound, HistogramNotFound)
REJECTED = (UnreadableFile, RejectedEdit, NotInBatch, NotInThisBatch, NotInThisFlawBatch, JointListRefused,
            V1FolderRefused, UnknownSheetInput, UnreadableSheet)   # a file or value the backend can't use: 422, like rejected inputs
CONFLICTS = (PackageNotReady, NoScanInputs, NoFlawInputs, NoHistogram, DetailUnavailable, HistoryUnavailable,
             HistogramUnavailable, JobBusy, JobFinished, ReadingsBusy, TooWideForExcel, ExportNotReady,
             NoCorrosionRate, ChangedSinceShown, AlreadyBeingAssessed, ScanBusy, AssessedInBatch, NothingToAssess, PresetNameTaken,
             HistogramSourceTaken, FlawBusy, FatiguePresetNameTaken, ReadingsMissing,
             ReadingsReshaped, NothingToCompress, ReadingsSavedSince, NotCompressible, V1ImportRunning,
             NoUpdate)


class Problem(BaseModel):
    loc: List[Union[str, int]]   # where in the request, e.g. ["body", "nominal_wall_in"]
    msg: str
    type: str


class ApiError(BaseModel):
    """The body of every error response."""
    error: str                   # the backend exception's name, e.g. ScanNotFound
    detail: str
    problems: Optional[List[Problem]] = None   # 422 only


# Declared on every route, so the generated types know the error shape
RESPONSES = {404: {'model': ApiError, 'description': 'Not found'},
             409: {'model': ApiError, 'description': 'Not possible in the current state'},
             422: {'model': ApiError, 'description': 'Rejected request or inputs'}}


def body(error: Exception) -> dict:
    detail = error.args[0] if isinstance(error, KeyError) and error.args else str(error)
    return {'error': type(error).__name__, 'detail': str(detail)}


def install(app: FastAPI) -> None:
    @app.exception_handler(ValidationError)
    async def rejected(request: Request, error: ValidationError):
        if _raised_in_store(error):   # a stored record that no longer fits its model: not the user's input
            logger.exception('unreadable record on %s %s', request.method, request.url.path)
            return JSONResponse(status_code=500, content={
                'error': 'UnreadableRecord',
                'detail': 'Tower found a saved record it cannot read. The log in the data folder names it.'})
        return _rejected(error.errors(include_url=False), str(error))

    @app.exception_handler(RequestValidationError)
    async def request_rejected(request: Request, error: RequestValidationError):
        return _rejected(error.errors(), 'the request does not match what this route takes')

    @app.exception_handler(HTTPException)
    async def http_error(request: Request, error: HTTPException):   # no such route, wrong method
        name = {404: 'NotFound', 405: 'MethodNotAllowed'}.get(error.status_code, 'HTTPError')
        return JSONResponse(status_code=error.status_code, content={'error': name, 'detail': str(error.detail)},
                            headers=getattr(error, 'headers', None))

    @app.exception_handler(RejectedInputs)
    async def inputs_rejected(request: Request, error: RejectedInputs):
        return _rejected(error.problems, str(error))

    for kind in NOT_FOUND:
        app.add_exception_handler(kind, _not_found)
    for kind in CONFLICTS:
        app.add_exception_handler(kind, _conflict)
    for kind in REJECTED:
        app.add_exception_handler(kind, _unusable)

    @app.exception_handler(Exception)
    async def unexpected(request: Request, error: Exception):
        logger.exception('unexpected error on %s %s', request.method, request.url.path)
        return JSONResponse(status_code=500, content=_plain(error) or body(error))


def _rejected(problems, detail: str) -> JSONResponse:
    problems = [{k: v for k, v in p.items() if k in ('loc', 'msg', 'type')} for p in problems]
    return JSONResponse(status_code=422, content={'error': 'ValidationError', 'detail': detail, 'problems': problems})


async def _not_found(request: Request, error: Exception):
    return JSONResponse(status_code=404, content=body(error))


async def _unusable(request: Request, error: Exception):
    return JSONResponse(status_code=422, content=body(error))


async def _conflict(request: Request, error: Exception):
    return JSONResponse(status_code=409, content=body(error))


def _raised_in_store(error: Exception) -> bool:
    """Whether the error came from reading the database or the data folder (backend/store), not from a request."""
    return any(Path(f.filename).parent == _STORE for f in traceback.extract_tb(error.__traceback__))


_STORE = Path(__file__).resolve().parent.parent / 'backend' / 'store'


# Windows reports a file open in another program as errno 13 with winerror 32 (sharing) or 33 (lock)
_IN_USE = {32, 33}


def _plain(error: Exception) -> Optional[dict]:
    """The OS errors a user can act on, in words; None for any other error."""
    if not isinstance(error, OSError):
        return None
    if error.errno == errno.ENOSPC:
        return {'error': 'DiskFull', 'detail': 'The disk is full. Free some space and try again.'}
    if getattr(error, 'winerror', None) in _IN_USE:
        name = f' ({Path(error.filename).name})' if error.filename else ''
        return {'error': 'FileInUse', 'detail': f'A file Tower needs is open in another program{name}. Close it and try again.'}
    return None
