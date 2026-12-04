# api/routes/flaws.py
"""
Flaws (M8): the flaw list, a flaw's inputs, preset and stress histogram,
assessing it from its screen, and its answers with their growth history.
"""

from typing import List, Optional

from fastapi import APIRouter, Depends, Response, status
from starlette.concurrency import run_in_threadpool

from api.background import JobLauncher
from api.deps import get_backend, get_job_launcher
from backend.domain.flaw import SourceCheck
from backend.domain.home import FlawsOverview
from backend.domain.flaw_view import (FatigueAssessOrder, FatiguePresetChoice, FatigueResults, FatigueRun, FlawDraft,
                                      FlawInputsChange, FlawRow, FlawSheet, FlawV1Answer, GrowthHistory,
                                      HistogramBins, HistogramChoice)
from backend.wiring import Backend

router = APIRouter(tags=['flaws'])


class NewFlaw(FlawDraft):
    """A new flaw's name, and the flaw batch it goes last in, if any."""
    batch_id: Optional[str] = None


@router.get('/flaws', response_model=List[FlawRow])
def list_flaws(backend: Backend = Depends(get_backend)) -> List[FlawRow]:
    """Every flaw, oldest first, with its batch, preset, histogram, state and newest answer (and v1's, if imported)."""
    return backend.flaw_service.rows()


@router.get('/flaws/overview', response_model=FlawsOverview)
async def flaws_overview(backend: Backend = Depends(get_backend)) -> FlawsOverview:
    """Every flaw as the flaw list shows it, grouped by flaw batch: batches holding flaws newest first, then the rest."""
    return await run_in_threadpool(backend.home.flaws_overview)


@router.post('/flaws', response_model=FlawSheet, status_code=status.HTTP_201_CREATED)
def create_flaw(draft: NewFlaw, backend: Backend = Depends(get_backend)) -> FlawSheet:
    """A new flaw with no inputs or histogram yet."""
    return backend.flaw_service.create(draft.name, draft.batch_id)


@router.get('/flaws/{flaw_id}', response_model=FlawSheet)
def get_flaw(flaw_id: str, backend: Backend = Depends(get_backend)) -> FlawSheet:
    """The flaw's inputs as its screen shows them (v2's defaults until set), its preset, histogram and field rules."""
    return backend.flaw_service.sheet(flaw_id)


@router.put('/flaws/{flaw_id}/name', response_model=FlawSheet)
def rename_flaw(flaw_id: str, draft: FlawDraft, backend: Backend = Depends(get_backend)) -> FlawSheet:
    return backend.flaw_service.rename(flaw_id, draft.name)


@router.delete('/flaws/{flaw_id}', status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
def delete_flaw(flaw_id: str, backend: Backend = Depends(get_backend)) -> Response:
    """The flaw and its assessments; 409 while it is being assessed."""
    backend.flaw_service.delete(flaw_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.patch('/flaws/{flaw_id}/inputs', response_model=FlawSheet)
def change_flaw_inputs(flaw_id: str, change: FlawInputsChange, backend: Backend = Depends(get_backend)) -> FlawSheet:
    """
    Save some inputs' new values over the inputs as they are saved now. A value
    that can't be used is rejected (422, each problem at its input) and nothing is saved.
    """
    return backend.flaw_service.change_inputs(flaw_id, change)


@router.post('/flaws/{flaw_id}/inputs/preset', response_model=FlawSheet)
async def apply_fatigue_preset(flaw_id: str, choice: FatiguePresetChoice,
                               backend: Backend = Depends(get_backend)) -> FlawSheet:
    """
    Fill the inputs the fatigue preset holds and link it; a preset with a water
    depth also chooses the histogram at that depth. `note` says when it couldn't.
    """
    return await run_in_threadpool(backend.flaw_service.apply_preset, flaw_id, choice.preset_id)


@router.put('/flaws/{flaw_id}/histogram', response_model=FlawSheet)
async def choose_histogram(flaw_id: str, choice: HistogramChoice, backend: Backend = Depends(get_backend)) -> FlawSheet:
    """Read the histogram for a depth and zone from a source added here, and assess the flaw against it from now on."""
    return await run_in_threadpool(backend.flaw_service.choose_histogram, flaw_id, choice)


@router.get('/flaws/{flaw_id}/source-check', response_model=SourceCheck)
async def check_histogram_source(flaw_id: str, backend: Backend = Depends(get_backend)) -> SourceCheck:
    """Whether the flaw's histogram source still gives the bins it holds, read again now; nothing changes."""
    return await run_in_threadpool(backend.flaw_service.check_source, flaw_id)


@router.post('/flaws/{flaw_id}/histogram/from-source', response_model=FlawSheet)
async def use_source_histogram(flaw_id: str, backend: Backend = Depends(get_backend)) -> FlawSheet:
    """Take the bins the flaw's source gives now, for the same depth and zone."""
    return await run_in_threadpool(backend.flaw_service.use_source_histogram, flaw_id)


@router.get('/histograms/{fingerprint}', response_model=HistogramBins)
def get_histogram_bins(fingerprint: str, backend: Backend = Depends(get_backend)) -> HistogramBins:
    """A stored histogram's bins (a flaw's, or one an assessment used), for its chart."""
    return backend.flaw_service.histogram_bins(fingerprint)


# ---------------------------------------------------------------- assessing

@router.post('/flaws/{flaw_id}/fatigue-runs', response_model=FatigueRun, status_code=status.HTTP_202_ACCEPTED)
def start_fatigue_run(flaw_id: str, order: FatigueAssessOrder, backend: Backend = Depends(get_backend),
                      launch: JobLauncher = Depends(get_job_launcher)) -> FatigueRun:
    """
    Assess the flaw's inputs and histogram as the screen shows them, in the
    background; follow it at /api/fatigue-runs/{job_id}. A run of the same
    already going is returned rather than doubled. 409 when the flaw has no
    inputs or histogram, when what was shown has since changed, or when it is
    being assessed with something else.
    """
    run, needs_launch = backend.fatigue_runs.start(flaw_id, order)
    if needs_launch:
        launch(run.job_id)
    return run


@router.get('/flaws/{flaw_id}/fatigue-runs/latest', response_model=Optional[FatigueRun])
def latest_fatigue_run(flaw_id: str, backend: Backend = Depends(get_backend)) -> Optional[FatigueRun]:
    """The flaw's newest run, in whatever state; null if it has never had one."""
    return backend.fatigue_runs.latest(flaw_id)


@router.get('/fatigue-runs/{job_id}', response_model=FatigueRun)
def get_fatigue_run(job_id: str, backend: Backend = Depends(get_backend)) -> FatigueRun:
    return backend.fatigue_runs.get(job_id)


@router.post('/fatigue-runs/{job_id}/cancel', response_model=FatigueRun)
def cancel_fatigue_run(job_id: str, backend: Backend = Depends(get_backend)) -> FatigueRun:
    """Stop the run at its next report; nothing is stored. A run that has already stopped is left as it is."""
    return backend.fatigue_runs.cancel(job_id)


# ---------------------------------------------------------------- answers

@router.get('/flaws/{flaw_id}/fatigue-assessments', response_model=List[FatigueResults])
def list_fatigue_assessments(flaw_id: str, backend: Backend = Depends(get_backend)) -> List[FatigueResults]:
    """The flaw's assessments, newest first, each with its headline and whether it still describes the flaw."""
    return backend.flaw_service.assessments(flaw_id)


@router.get('/flaws/{flaw_id}/v1-result', response_model=Optional[FlawV1Answer])
def get_v1_result(flaw_id: str, backend: Backend = Depends(get_backend)) -> Optional[FlawV1Answer]:
    """For a flaw imported from v1: the newest result v1 showed, and what it was made with; null otherwise."""
    return backend.flaw_service.v1_answer(flaw_id)


@router.get('/fatigue-assessments/{assessment_id}', response_model=FatigueResults)
def get_fatigue_assessment(assessment_id: str, backend: Backend = Depends(get_backend)) -> FatigueResults:
    """The assessment, its headline, and, when it no longer describes the flaw, what has changed."""
    return backend.flaw_service.results(assessment_id)


@router.get('/fatigue-assessments/{assessment_id}/growth', response_model=GrowthHistory)
async def get_growth_history(assessment_id: str, backend: Backend = Depends(get_backend)) -> GrowthHistory:
    """
    The crack's growth year by year and its FAD path, rebuilt (ADR 0003); 409
    HistoryUnavailable when it no longer reproduces the stored results.
    """
    return await run_in_threadpool(backend.flaw_service.growth, assessment_id)
