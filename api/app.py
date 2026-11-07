# api/app.py
"""Builds the FastAPI app over a backend."""

from fastapi import FastAPI
from fastapi.routing import APIRoute

from api import errors
from api.routes import scans, system
from backend.wiring import Backend

API_PREFIX = '/api'


def create_app(backend: Backend) -> FastAPI:
    app = FastAPI(title='Tower', version=backend.engine_version, openapi_url=f'{API_PREFIX}/openapi.json',
                  docs_url=f'{API_PREFIX}/docs', redoc_url=None, generate_unique_id_function=_operation_id)
    app.state.backend = backend
    errors.install(app)
    for module in (system, scans):
        app.include_router(module.router, prefix=API_PREFIX, responses=errors.RESPONSES)
    return app


def _operation_id(route: APIRoute) -> str:
    """The route function's name (list_scans), which names the operation in the generated types."""
    return route.name
