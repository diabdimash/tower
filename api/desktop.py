# api/desktop.py
"""
Tower v2 as a desktop window (ADR 0005): the API and the built frontend on a
free local port, shown in a native pywebview window. Closing the window
stops the server.

Installed, it writes a log a day in the data folder's `logs` (ASCII only, as
v1's frozen builds learned), and a failure at start is shown in an error
window rather than nothing.

One Tower 2 runs per data folder. The running one records
itself in the folder's `window/instance.json`; started again (a package
double-clicked, the shortcut), Tower 2 hands the package to it, or just
raises its window, and exits. The window keeps its browser storage in
`window/` and serves on a port fixed by the data folder, the page's origin,
so what the page stores is there at the next start.

    python -m api.desktop [--data-root FOLDER] [PACKAGE.corr]
                                     # with a package: the window opens on it, checked and
                                     # compared with this machine, ready to import
    python -m api.desktop --dev      # the window shows Vite's dev server (npm run dev),
                                     # with the API on port 8081 as Vite expects
"""

import argparse
import ctypes
import json
import logging
import multiprocessing
import os
import secrets
import socket
import sys
import threading
import time
import urllib.error
import urllib.request
import zlib
from datetime import date, timedelta
from pathlib import Path
from typing import NamedTuple, Optional

# A frozen build without a console has no stdout or stderr; any print would raise.
if sys.stdout is None:
    sys.stdout = open(os.devnull, 'w')
if sys.stderr is None:
    sys.stderr = open(os.devnull, 'w')

import psutil  # noqa: E402
import uvicorn  # noqa: E402
import webview  # noqa: E402
from pydantic import BaseModel  # noqa: E402

from api.app import API_PREFIX, create_app  # noqa: E402
from api.guard import TOKEN_HEADER  # noqa: E402
from api.static import frontend_dist, serve_frontend  # noqa: E402
from backend.app_version import app_version  # noqa: E402
from backend.logs import LOGS, file_handler, log_file_for  # noqa: E402
from backend.wiring import DataFolderRefused, build_backend  # noqa: E402

HOST = '127.0.0.1'
DEV_API_PORT = 8081          # what frontend/vite.config.ts proxies /api to
DEV_SERVER = 'http://localhost:5173'
STARTUP_TIMEOUT_S = 15
LOG_DAYS_KEPT = 30
WINDOW = 'window'            # in the data folder: the window's browser storage, and instance.json
INSTANCE = 'instance.json'   # the Tower 2 running on this data folder: its process and port
PORT_BASE, PORT_SPAN = 47000, 1000   # each data folder's own port is in this range
HAND_OVER_TIMEOUT_S = 30
ASFW_ANY = -1   # AllowSetForegroundWindow: any process

logger = logging.getLogger('tower2')


class WindowBridge:
    """What the page may ask of the desktop window, as window.pywebview.api (a browser has none of it)."""

    def __init__(self):
        self._may_close = False    # the page has agreed: the next close goes through
        self._asking = False       # the page is being asked; a second X closes regardless

    def _on_closing(self, window) -> bool:
        """
        The window's X asks the open screen first, as leaving a screen does (lib/leaving.ts): the
        grid flushes its edits and warns of conflicts. pywebview runs this on the window's own thread,
        which the page can't be asked from, so the close is cancelled and the page asked from another;
        it calls close_window when it agrees. A page that never answers can still be closed: a second X
        closes it.
        """
        if self._may_close or self._asking:
            return True
        self._asking = True

        def ask():
            try:
                hooked = window.evaluate_js(
                    'typeof window.__towerClose === "function" ? (window.__towerClose(), true) : false')
            except Exception:
                logger.exception("couldn't ask the page before closing")
                hooked = False
            if hooked is not True:   # no page to ask (for example, it failed to load)
                self.close_window()
        threading.Thread(target=ask, name='close-check', daemon=True).start()
        return False

    def close_window(self):
        """The page agrees to close: the window closes."""
        self._may_close = True
        for window in list(webview.windows):
            window.destroy()

    def stay_open(self):
        """The page asked to stay (unsaved edits the engineer kept): the next X asks again."""
        self._asking = False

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
    handler = file_handler(path)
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


def preferred_port(data_root: Path) -> int:
    """The data folder's own port: the window's origin, so its browser storage is found again at the next start."""
    return PORT_BASE + zlib.crc32(str(Path(data_root)).lower().encode('utf-8')) % PORT_SPAN


def port_for(data_root: Path) -> int:
    """The data folder's own port, or a free one when something else has it (its storage is then this run's only)."""
    port = preferred_port(data_root)
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind((HOST, port))
            return port
        except OSError:
            logger.warning('port %s is taken: what the page stores lasts this run only', port)
    return free_port()


def instance_file(data_root: Path) -> Path:
    return Path(data_root) / WINDOW / INSTANCE


def record_instance(data_root: Path, port: int, token: Optional[str] = None) -> Path:
    f = instance_file(data_root)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps({'pid': os.getpid(), 'port': port, 'token': token}), encoding='utf-8')
    return f


def forget_instance(data_root: Path) -> None:
    f = instance_file(data_root)
    try:
        if json.loads(f.read_text(encoding='utf-8')).get('pid') == os.getpid():
            f.unlink()
    except (OSError, ValueError):
        pass


class Running(NamedTuple):
    port: int
    token: Optional[str]   # what its API asks for (api/guard.py)


def running_instance(data_root: Path) -> Optional[Running]:
    """Another Tower 2 running on this data folder, if one is: its process lives and its API says this folder."""
    try:
        info = json.loads(instance_file(data_root).read_text(encoding='utf-8'))
        pid, port, token = int(info['pid']), int(info['port']), info.get('token')
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None
    if pid == os.getpid() or not psutil.pid_exists(pid):
        return None
    try:
        request = urllib.request.Request(f'http://{HOST}:{port}{API_PREFIX}/health', headers=_token_header(token))
        with urllib.request.urlopen(request, timeout=3) as r:
            served = Path(json.loads(r.read())['data_root'])
    except (OSError, ValueError, KeyError):
        return None
    return Running(port, token) if served.resolve() == Path(data_root).resolve() else None


def _token_header(token: Optional[str]) -> dict:
    return {TOKEN_HEADER: token} if token else {}


def hand_over(running: Running, package: Optional[Path]) -> None:
    """Ask the Tower 2 running on this folder to open the package (or only to show itself)."""
    body = json.dumps({'package': str(package.resolve()) if package else None}).encode('utf-8')
    if sys.platform == 'win32':
        # Windows lets only the process the user just started take the foreground: pass that on
        ctypes.windll.user32.AllowSetForegroundWindow(ASFW_ANY)
    request = urllib.request.Request(f'http://{HOST}:{running.port}{API_PREFIX}/window/show', data=body, method='POST',
                                     headers={'Content-Type': 'application/json', **_token_header(running.token)})
    with urllib.request.urlopen(request, timeout=HAND_OVER_TIMEOUT_S):
        pass


class ShowOrder(BaseModel):
    package: Optional[str] = None   # a package's path on this machine, to open as a double-click does


def add_window_route(app) -> None:
    """POST /api/window/show: another start of Tower 2 hands over to this one (see hand_over)."""

    def show(order: ShowOrder) -> dict:
        window = getattr(app.state, 'window', None)
        received = None
        if order.package:
            received = open_package(app, Path(order.package)).split('package=')[1]
        if window is not None:
            if received:
                # The shell opens the package dialog on this event (frontend/src/lib/openPackage.ts)
                window.evaluate_js('window.dispatchEvent(new CustomEvent("tower:open-package", '
                                   f'{{detail: {{receivedId: {json.dumps(received)}}}}}))')
            # Both run on the window's own thread (pywebview's show also activates it). Not on_top: pywebview
            # sets that from the calling thread, which froze Tower 2 when a hand-over came as its page loaded.
            window.restore()
            window.show()
        return {'received': received}

    app.add_api_route(f'{API_PREFIX}/window/show', show, methods=['POST'], include_in_schema=False)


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
        # Only now: a refused folder (for example, v1's) is never written to
        log = start_logging(backend.data_root / LOGS)
        backend.tidy()
        version = app_version()
        running = None if args.dev else running_instance(backend.data_root)
        if running is not None:
            hand_over(running, args.package)
            logger.info('handed %s to the Tower 2 already open on port %s', args.package or 'the start', running.port)
            return 0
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
    bridge = WindowBridge()
    window = webview.create_window(app_version().name, url, width=1440, height=900, min_size=(1024, 640),
                                   js_api=bridge)
    window.events.closing += bridge._on_closing
    server.app.state.window = window
    if not args.dev:
        record_instance(backend.data_root, server.port, server.app.state.token)
    try:
        # Kept between starts, in the data folder (with the port fixed by the folder, the page's origin)
        webview.start(private_mode=False, storage_path=str(backend.data_root / WINDOW))
    except Exception as e:
        logger.exception('the window failed')
        show_failure(f'The window failed: {type(e).__name__}: {e}', log)
        return 1
    finally:
        forget_instance(backend.data_root)
        server.should_exit = True
        server.thread.join(timeout=5)
        logger.info('closed')
    return 0


def serve(backend, args):
    """Start the API (and the built frontend, unless --dev); give the server and the address the window opens."""
    # The installed window's API answers only callers holding this run's token (api/guard.py). In
    # development Vite serves the page and can't hand it over, so there is none.
    app = create_app(backend, token=None if args.dev else secrets.token_urlsafe(32))
    add_window_route(app)   # before the frontend's routes, which answer every other path
    if args.dev:
        port, url = DEV_API_PORT, DEV_SERVER
    else:
        dist = frontend_dist()
        if dist is None:
            raise FrontendNotBuilt('no frontend/dist: run `npm run build` in frontend/, or use --dev')
        serve_frontend(app, dist, API_PREFIX, app.state.token)
        port = port_for(backend.data_root)
        url = f'http://{HOST}:{port}/'
    server = start_server(app, port)
    server.app, server.port = app, port
    if args.package is not None:
        url = url.rstrip('/') + open_package(app, args.package)
    return server, url


if __name__ in {'__main__', '__mp_main__'}:
    multiprocessing.freeze_support()   # jobs run in spawned worker processes
    if __name__ == '__main__':
        sys.exit(main())
