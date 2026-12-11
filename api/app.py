# api/app.py
"""Builds the FastAPI app over a backend, and the frontend beside it when given."""

from pathlib import Path
from typing import Optional

from fastapi import FastAPI
from fastapi.routing import APIRoute

from api import errors, static
from api.guard import LocalOnly
from api.background import thread_launcher
from api.routes import (single_runs, assessments, batch_runs, batches, compress, exports, fatigue_presets, flaw_batch_runs,
                        flaw_batches, flaw_inputs, joint_lists,
                        flaws, histogram_sources, home, jobs, packages, presets, scan_inputs, scans, system, update, v1_import)
from backend.wiring import Backend

API_PREFIX = '/api'


def create_app(backend: Backend, frontend: Optional[Path] = None, token: Optional[str] = None) -> FastAPI:
    """token: required on every /api request when given (api/guard.py); the installed window passes one."""
    app = FastAPI(title='Tower', version=backend.engine_version, openapi_url=f'{API_PREFIX}/openapi.json',
                  docs_url=f'{API_PREFIX}/docs', redoc_url=None, generate_unique_id_function=_operation_id)
    app.state.backend = backend
    app.state.launch_job = thread_launcher(backend)
    app.state.token = token
    app.add_middleware(LocalOnly, token=token, api_prefix=API_PREFIX)
    errors.install(app)
    for module in (system, scans, scan_inputs, batches, batch_runs, assessments, single_runs, exports, packages, presets,
                   compress, flaws, flaw_batches, flaw_batch_runs, flaw_inputs, joint_lists, fatigue_presets,
                   histogram_sources, home, jobs, v1_import, update):
        app.include_router(module.router, prefix=API_PREFIX, responses=errors.RESPONSES)
    app.include_router(home.sidebar_router, prefix=API_PREFIX, responses=errors.RESPONSES)
    if frontend is not None:
        static.serve_frontend(app, frontend, API_PREFIX, token)
    return app


def _operation_id(route: APIRoute) -> str:
    """The route function's name (list_scans), which names the operation in the generated types."""
    return route.name
