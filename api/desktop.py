# api/desktop.py
"""
Tower v2 as a desktop window (ADR 0005): the API and the built frontend on a
free local port, shown in a native pywebview window. Closing the window
stops the server.

    python -m api.desktop [--data-root FOLDER]
    python -m api.desktop --dev      # the window shows Vite's dev server (npm run dev),
                                     # with the API on port 8081 as Vite expects
"""

import argparse
import multiprocessing
import os
import socket
import sys
import threading
import time
from pathlib import Path

# A frozen build without a console has no stdout or stderr; any print would raise.
if sys.stdout is None:
    sys.stdout = open(os.devnull, 'w')
if sys.stderr is None:
    sys.stderr = open(os.devnull, 'w')

import uvicorn  # noqa: E402
import webview  # noqa: E402

from api.app import create_app  # noqa: E402
from api.static import frontend_dist  # noqa: E402
from backend.wiring import DataFolderRefused, build_backend  # noqa: E402

HOST = '127.0.0.1'
DEV_API_PORT = 8081          # what frontend/vite.config.ts proxies /api to
DEV_SERVER = 'http://localhost:5173'
STARTUP_TIMEOUT_S = 15


class FrontendNotBuilt(Exception):
    """There is no frontend/dist to show; run `npm run build` in frontend/, or use --dev."""


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, 0))
        return s.getsockname()[1]


def start_server(app, port: int) -> uvicorn.Server:
    """Serve the app on a background thread and return once it accepts requests."""
    server = uvicorn.Server(uvicorn.Config(app, host=HOST, port=port, log_level='warning', ws='none'))
    thread = threading.Thread(target=server.run, name='tower-api', daemon=True)
    thread.start()
    deadline = time.monotonic() + STARTUP_TIMEOUT_S
    while not server.started:
        if not thread.is_alive() or time.monotonic() > deadline:
            raise RuntimeError(f'the API did not start on {HOST}:{port}')
        time.sleep(0.05)
    server.thread = thread
    return server


def main() -> None:
    parser = argparse.ArgumentParser(prog='python -m api.desktop')
    parser.add_argument('--data-root', type=Path, default=None)
    parser.add_argument('--dev', action='store_true', help="show Vite's dev server instead of the built frontend")
    args = parser.parse_args()

    try:
        backend = build_backend(args.data_root)
    except DataFolderRefused as e:
        parser.exit(2, f'{e}\n')   # the reason, not a traceback
    if args.dev:
        server, url = start_server(create_app(backend), DEV_API_PORT), DEV_SERVER
    else:
        dist = frontend_dist()
        if dist is None:
            raise FrontendNotBuilt('no frontend/dist: run `npm run build` in frontend/, or use --dev')
        port = free_port()
        server, url = start_server(create_app(backend, dist), port), f'http://{HOST}:{port}/'

    webview.settings['ALLOW_DOWNLOADS'] = True   # exports are downloaded from the window
    webview.create_window('Tower', url, width=1440, height=900, min_size=(1024, 640))
    try:
        webview.start()
    finally:
        server.should_exit = True
        server.thread.join(timeout=5)


if __name__ in {'__main__', '__mp_main__'}:
    multiprocessing.freeze_support()   # jobs run in spawned worker processes
    if __name__ == '__main__':
        main()
