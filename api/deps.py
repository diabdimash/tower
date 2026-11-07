# api/deps.py
"""The backend a request is served from (set by create_app)."""

from fastapi import Request

from api.background import JobLauncher
from backend.wiring import Backend


def get_backend(request: Request) -> Backend:
    return request.app.state.backend


def get_job_launcher(request: Request) -> JobLauncher:
    """Starts a job without waiting for it (api/background.py); tests swap it."""
    return request.app.state.launch_job
