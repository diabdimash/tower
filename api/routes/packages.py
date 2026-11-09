# api/routes/packages.py
"""Packages (M7, ADR 0009): sharing scans as a .corr and flaws as a .flaw (M8 slice 10), and opening either."""

from fastapi import APIRouter, Depends, File, UploadFile, status
from starlette.concurrency import run_in_threadpool

from api.background import JobLauncher
from api.deps import get_backend, get_job_launcher
from backend.domain.flaw_package import FlawShareOrder
from backend.domain.package import ShareOrder
from backend.domain.package_import import FlawImportOrder, FlawImportRun, ImportOrder, ImportRun
from backend.domain.package_preview import ReceivedPackage
from backend.services.export_jobs import ExportStatus
from backend.wiring import Backend

router = APIRouter(prefix='/packages', tags=['packages'])


@router.post('', response_model=ExportStatus, status_code=status.HTTP_202_ACCEPTED)
def share(order: ShareOrder, backend: Backend = Depends(get_backend),
          launch: JobLauncher = Depends(get_job_launcher)) -> ExportStatus:
    """
    Write a batch, or scans, as a .corr package in the background; follow it at
    /api/exports/{job_id}, and fetch it from /file once ready. Scans all in one
    batch travel with it, in its order.
    """
    started = backend.share.start(order)
    launch(started.job_id)
    return started


@router.post('/flaws', response_model=ExportStatus, status_code=status.HTTP_202_ACCEPTED)
def share_flaws(order: FlawShareOrder, backend: Backend = Depends(get_backend),
                launch: JobLauncher = Depends(get_job_launcher)) -> ExportStatus:
    """
    Write a flaw batch, or flaws, as a .flaw package in the background; follow
    it at /api/exports/{job_id}, and fetch it from /file once ready. Flaws all
    in one flaw batch travel with it, in its order.
    """
    started = backend.flaw_share.start(order)
    launch(started.job_id)
    return started


@router.post('/received', response_model=ReceivedPackage, status_code=status.HTTP_202_ACCEPTED)
async def receive(file: UploadFile = File(description='A .corr or .flaw package'), backend: Backend = Depends(get_backend),
                  launch: JobLauncher = Depends(get_job_launcher)) -> ReceivedPackage:
    """
    Open a package sent to this machine, either kind: it is saved, then
    checked in the background and compared with this machine; follow it at
    /api/packages/received/{id} for the preview (`kind` says which). Nothing is imported.
    """
    received = await run_in_threadpool(backend.package_import.receive, file.file, file.filename or 'package.corr')
    launch(received.id)
    return received


@router.get('/received/{received_id}', response_model=ReceivedPackage)
def get_received(received_id: str, backend: Backend = Depends(get_backend)) -> ReceivedPackage:
    """A received package: being checked, refused and why, or ready with what importing it would do here."""
    return backend.package_import.status(received_id)


@router.post('/received/{received_id}/import', response_model=ImportRun, status_code=status.HTTP_202_ACCEPTED)
def import_package(received_id: str, order: ImportOrder, backend: Backend = Depends(get_backend),
                   launch: JobLauncher = Depends(get_job_launcher)) -> ImportRun:
    """Import a checked package, as copies or merged into the scans here, in the background; follow it at /api/packages/imports/{job_id}."""
    started = backend.package_import.start(received_id, order)
    launch(started.job_id)
    return started


@router.get('/imports/{job_id}', response_model=ImportRun)
def get_import(job_id: str, backend: Backend = Depends(get_backend)) -> ImportRun:
    return backend.package_import.import_status(job_id)


@router.post('/received/{received_id}/import-flaws', response_model=FlawImportRun,
             status_code=status.HTTP_202_ACCEPTED)
def import_flaw_package(received_id: str, order: FlawImportOrder, backend: Backend = Depends(get_backend),
                        launch: JobLauncher = Depends(get_job_launcher)) -> FlawImportRun:
    """Import a checked .flaw, as copies or merged into the flaws here, in the background; follow it at /api/packages/flaw-imports/{job_id}."""
    started = backend.flaw_package_import.start(received_id, order)
    launch(started.job_id)
    return started


@router.get('/flaw-imports/{job_id}', response_model=FlawImportRun)
def get_flaw_import(job_id: str, backend: Backend = Depends(get_backend)) -> FlawImportRun:
    return backend.flaw_package_import.import_status(job_id)
