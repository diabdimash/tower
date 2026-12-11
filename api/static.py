# api/static.py
"""
Serving the built frontend (frontend/dist) from the same app as the API, so
the desktop window needs one local server and no CORS.

Files under /assets are served as they are, with long caching (their names
carry a content hash). Any other path that isn't /api gets index.html, so
the frontend's own routes (/scans/<id>) survive a reload.
"""

import sys
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from api.guard import TOKEN_COOKIE

INDEX = 'index.html'


def frontend_dist() -> Optional[Path]:
    """The built frontend: bundled beside the code when frozen, frontend/dist in development; None if not built."""
    base = Path(getattr(sys, '_MEIPASS', Path(__file__).resolve().parents[1]))
    dist = base / 'frontend' / 'dist'
    return dist if (dist / INDEX).is_file() else None


class _ImmutableAssets(StaticFiles):
    async def get_response(self, path, scope):
        response = await super().get_response(path, scope)
        if response.status_code == 200:
            response.headers['Cache-Control'] = 'public, max-age=31536000, immutable'
        return response


def serve_frontend(app: FastAPI, dist: Path, api_prefix: str, token: Optional[str] = None) -> None:
    """
    Add the frontend's routes; call after the API's, so the API always wins. With a token, the page
    hands it to the window as a cookie, which the API then asks for (api/guard.py).
    """
    dist = Path(dist).resolve()
    api = api_prefix.strip('/')
    index = dist / INDEX
    if (dist / 'assets').is_dir():
        app.mount('/assets', _ImmutableAssets(directory=dist / 'assets'), name='assets')

    @app.get('/{path:path}', include_in_schema=False)
    def page(path: str):
        if path == api or path.startswith(api + '/'):
            raise HTTPException(status_code=404)   # an unknown API route is never the app's page
        candidate = (dist / path).resolve()
        if path and candidate.is_file() and candidate.is_relative_to(dist):
            return FileResponse(candidate)   # e.g. favicon
        if token is None:
            return FileResponse(index, headers={'Cache-Control': 'no-cache'})
        # no-store: a cached page would skip this, and the token changes every start
        page = FileResponse(index, headers={'Cache-Control': 'no-store'})
        page.set_cookie(TOKEN_COOKIE, token, httponly=True, samesite='strict', path='/')
        return page
