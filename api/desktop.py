# api/desktop.py
"""
Tower v2 as a desktop window (ADR 0005): the API and the built frontend on a
free local port, shown in a native pywebview window. Closing the window
stops the server.

    python -m api.desktop [--data-root FOLDER] [PACKAGE.corr]
                                     # with a package: the window opens on it, checked and
                                     # compared with this machine (M7), ready to import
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


class WindowBridge:
    """What the page may ask of the desktop window, as window.pywebview.api (a browser has none of it)."""

    def choose_folder(self):
        """A folder chosen in the system's Browse dialog, or None if cancelled. Adding a histogram source uses it."""
        if not webview.windows:
            return None
        chosen = webview.windows[0].create_file_dialog(webview.FOLDER_DIALOG)
        return str(chosen[0]) if chosen else None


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


def open_package(app, path: Path) -> str:
    """
    A package given on the command line: received and checked like one sent from
    the window; gives the address the window opens on, which shows its dialog.
    """
    with open(path, 'rb') as f:
        received = app.state.backend.package_import.receive(f, path.name)
    app.state.launch_job(received.id)
    return f'/?package={received.id}'


def main() -> None:
    parser = argparse.ArgumentParser(prog='python -m api.desktop')
    parser.add_argument('--data-root', type=Path, default=None)
    parser.add_argument('--dev', action='store_true', help="show Vite's dev server instead of the built frontend")
    parser.add_argument('package', type=Path, nargs='?', help='a .corr or .flaw package to open (as a double-click does)')
    args = parser.parse_args()
    if args.package is not None and not args.package.is_file():
        parser.exit(2, f'{args.package} is not a file\n')

    try:
        backend = build_backend(args.data_root)
    except DataFolderRefused as e:
        parser.exit(2, f'{e}\n')   # the reason, not a traceback
    if args.dev:
        app = create_app(backend)
        server, url = start_server(app, DEV_API_PORT), DEV_SERVER
    else:
        dist = frontend_dist()
        if dist is None:
            raise FrontendNotBuilt('no frontend/dist: run `npm run build` in frontend/, or use --dev')
        port = free_port()
        app = create_app(backend, dist)
        server, url = start_server(app, port), f'http://{HOST}:{port}/'
    if args.package is not None:
        url = url.rstrip('/') + open_package(app, args.package)

    webview.settings['ALLOW_DOWNLOADS'] = True   # exports are downloaded from the window
    webview.create_window('Tower', url, width=1440, height=900, min_size=(1024, 640), js_api=WindowBridge())
    try:
        webview.start()
    finally:
        server.should_exit = True
        server.thread.join(timeout=5)


if __name__ in {'__main__', '__mp_main__'}:
    multiprocessing.freeze_support()   # jobs run in spawned worker processes
    if __name__ == '__main__':
        main()
