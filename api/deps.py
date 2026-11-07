# api/deps.py
"""The backend a request is served from (set by create_app)."""

from fastapi import Request

from backend.wiring import Backend


def get_backend(request: Request) -> Backend:
    return request.app.state.backend
