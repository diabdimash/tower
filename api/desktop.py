# api/desktop.py
"""
Tower v2 as a desktop window (ADR 0005): the API and the built frontend on a
free local port, shown in a native pywebview window. Closing the window
stops the server.

Installed, it writes a log a day in the data folder's `logs` (ASCII only, as
v1's frozen builds learned), and a failure at start is shown in an error
window rather than nothing.

    python -m api.desktop [--data-root FOLDER] [PACKAGE.corr]
                                     # with a package: the window opens on it, checked and
                                     # compared with this machine (M7), ready to import
    python -m api.desktop --dev      # the window shows Vite's dev server (npm run dev),
                                     # with the API on port 8081 as Vite expects
"""

import argparse
import logging
import multiprocessing
import os
import socket
import sys
import threading
import time
from datetime import date, timedelta
from pathlib import Path
from typing import Optional

# A frozen build without a console has no stdout or stderr; any print would raise.
if sys.stdout is None:
    sys.stdout = open(os.devnull, 'w')
if sys.stderr is None:
    sys.stderr = open(os.devnull, 'w')

import uvicorn  # noqa: E402
import webview  # noqa: E402

from api.app import create_app  # noqa: E402
from api.static import frontend_dist  # noqa: E402
from backend.app_version import app_version  # noqa: E402
from backend.wiring import DataFolderRefused, build_backend  # noqa: E402

HOST = '127.0.0.1'
DEV_API_PORT = 8081          # what frontend/vite.config.ts proxies /api to
DEV_SERVER = 'http://localhost:5173'
STARTUP_TIMEOUT_S = 15
LOGS = 'logs'                # in the data folder
LOG_DAYS_KEPT = 30

logger = logging.getLogger('tower2')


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


class CannotStart(Exception):
    """A reason Tower 2 can't start that the engineer can act on; shown as it is, without a traceback."""


def log_file_for(logs: Path, day: date) -> Path:
    return logs / f'app_{day:%Y%m%d}.log'


def _not_a_dropped_connection(record: logging.LogRecord) -> bool:
    """asyncio on Windows logs a page closing its connection as an error; it isn't one."""
    return not (record.name == 'asyncio' and record.exc_info and isinstance(record.exc_info[1], ConnectionResetError))


def start_logging(logs: Path, today: Optional[date] = None) -> Path:
    """
    Log to today's file in `logs`, ASCII only (anything else written as
    escapes), dropping files older than LOG_DAYS_KEPT days; uncaught errors,
    on any thread, are logged too. Gives the file.
    """
    today = today or date.today()
    logs.mkdir(parents=True, exist_ok=True)
    oldest = log_file_for(logs, today - timedelta(days=LOG_DAYS_KEPT)).name
    for old in logs.glob('app_????????.log'):
        if old.name < oldest:
            try:
                old.unlink()
            except OSError:
                pass   # in use, or not ours to remove: tried again next start
    path = log_file_for(logs, today)
    handler = logging.FileHandler(path, encoding='ascii', errors='backslashreplace')
    handler.setFormatter(logging.Formatter('%(asctime)s %(levelname)s %(name)s: %(message)s'))
    handler.addFilter(_not_a_dropped_connection)
    root = logging.getLogger()
    root.addHandler(handler)
    root.setLevel(logging.INFO)

    def log_uncaught(kind, value, tb):
        logger.error('uncaught error', exc_info=(kind, value, tb))

    def log_uncaught_on_thread(a):
        logger.error('uncaught error on thread %s', a.thread.name if a.thread else '?',
                     exc_info=(a.exc_type, a.exc_value, a.exc_traceback))

    sys.excepthook = log_uncaught
    threading.excepthook = log_uncaught_on_thread
    return path


def show_failure(message: str, log: Optional[Path] = None) -> None:
    """Tell the engineer why Tower 2 didn't start: an error window on Windows, and stderr always."""
    text = f"Tower 2 couldn't start.\n\n{message}"
    if log is not None:
        text += f'\n\nThe log has the details: {log}'
    print(text, file=sys.stderr)
    if sys.platform == 'win32':
        try:
            import ctypes
            MB_ICONERROR = 0x10
            ctypes.windll.user32.MessageBoxW(None, text, 'Tower 2', MB_ICONERROR)
        except Exception:   # no window possible: stderr was the best there is
            pass


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, 0))
        return s.getsockname()[1]


def start_server(app, port: int) -> uvicorn.Server:
    """Serve the app on a background thread and return once it accepts requests."""
    # Its warnings and errors go to the log like everything else's (log_config=None leaves logging alone)
    server = uvicorn.Server(uvicorn.Config(app, host=HOST, port=port, log_level='warning', log_config=None,
                                           access_log=False, ws='none'))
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


def main(argv: Optional[list] = None) -> int:
    """Open the window and return once it is closed: 0, or non-zero when Tower 2 couldn't start (shown, and logged)."""
    parser = argparse.ArgumentParser(prog='python -m api.desktop')
    parser.add_argument('--data-root', type=Path, default=None)
    parser.add_argument('--dev', action='store_true', help="show Vite's dev server instead of the built frontend")
    parser.add_argument('package', type=Path, nargs='?', help='a .corr or .flaw package to open (as a double-click does)')
    args = parser.parse_args(argv)

    log = None
    try:
        if args.package is not None and not args.package.is_file():
            raise CannotStart(f'{args.package} is not a file.')
        try:
            backend = build_backend(args.data_root)
        except DataFolderRefused as e:
            raise CannotStart(str(e)) from e   # the reason, not a traceback
        # Only now: a refused folder (v1's, say) is never written to
        log = start_logging(backend.data_root / LOGS)
        version = app_version()
        logger.info('%s %s (build %s), engine %s, data folder %s', version.name, version.version, version.build,
                    backend.engine_version, backend.data_root)
        server, url = serve(backend, args)
        logger.info('serving %s', url)
    except CannotStart as e:
        logger.error("couldn't start: %s", e)
        show_failure(str(e), log)
        return 2
    except Exception as e:
        logger.exception("couldn't start")
        show_failure(f'{type(e).__name__}: {e}', log)
        return 1

    webview.settings['ALLOW_DOWNLOADS'] = True   # exports are downloaded from the window
    webview.create_window(app_version().name, url, width=1440, height=900, min_size=(1024, 640), js_api=WindowBridge())
    try:
        webview.start()
    except Exception as e:
        logger.exception('the window failed')
        show_failure(f'The window failed: {type(e).__name__}: {e}', log)
        return 1
    finally:
        server.should_exit = True
        server.thread.join(timeout=5)
        logger.info('closed')
    return 0


def serve(backend, args):
    """Start the API (and the built frontend, unless --dev); give the server and the address the window opens."""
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
    return server, url


if __name__ in {'__main__', '__mp_main__'}:
    multiprocessing.freeze_support()   # jobs run in spawned worker processes
    if __name__ == '__main__':
        sys.exit(main())
