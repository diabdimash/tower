# tests/test_desktop_start.py
"""
Starting the desktop window: the app's own version, the log a
day in the data folder, and a failure at start shown rather than nothing.
"""

import json
import logging
import sqlite3
import sys
import threading
from datetime import date
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api import desktop
from api.app import create_app
from backend.app_version import app_version
from backend.wiring import build_backend


@pytest.fixture
def restored_logging():
    root = logging.getLogger()
    handlers, level = list(root.handlers), root.level
    hooks = sys.excepthook, threading.excepthook
    yield
    for h in root.handlers:
        if h not in handlers:
            h.close()
    root.handlers[:] = handlers
    root.setLevel(level)
    sys.excepthook, threading.excepthook = hooks


@pytest.fixture
def failures(monkeypatch):
    shown = []
    monkeypatch.setattr(desktop, 'show_failure', lambda message, log=None: shown.append((message, log)))
    return shown


def test_the_app_reports_its_version_beside_its_engine(tmp_path):
    backend = build_backend(tmp_path / 'v2')
    client = TestClient(create_app(backend))
    v = json.loads((Path(__file__).resolve().parents[1] / 'version2.json').read_text(encoding='utf-8'))
    assert (app_version().name, app_version().version) == ('Tower 2', v['version'])
    body = client.get('/api/health').json()
    assert body['app_version'] == v['version'] and body['engine_version'] == backend.engine_version


def test_the_log_is_a_file_a_day_ascii_only(tmp_path, restored_logging):
    logs = tmp_path / 'logs'
    path = desktop.start_logging(logs, today=date(2026, 12, 5))
    assert path == logs / 'app_20261205.log'
    logging.getLogger('tower2').warning('wall 22.9 mm ≤ t_min, ± 0.1')
    for h in logging.getLogger().handlers:
        h.flush()
    raw = path.read_bytes()
    assert raw.isascii()
    assert b'wall 22.9 mm \\u2264 t_min, \\xb1 0.1' in raw


def test_old_logs_are_dropped_and_others_kept(tmp_path, restored_logging):
    logs = tmp_path / 'logs'
    logs.mkdir()
    for name in ('app_20261001.log', 'app_20261105.log', 'app_20261106.log', 'notes.txt'):
        (logs / name).write_text('x')
    desktop.start_logging(logs, today=date(2026, 12, 5))
    assert sorted(p.name for p in logs.iterdir()) == ['app_20261105.log', 'app_20261106.log', 'app_20261205.log',
                                                      'notes.txt']


def test_a_page_dropping_its_connection_is_not_logged(tmp_path, restored_logging):
    path = desktop.start_logging(tmp_path / 'logs', today=date(2026, 12, 5))
    try:
        raise ConnectionResetError(10054, 'An existing connection was forcibly closed by the remote host')
    except ConnectionResetError:
        logging.getLogger('asyncio').error('Exception in callback', exc_info=True)
    logging.getLogger('asyncio').error('a real asyncio error')
    for h in logging.getLogger().handlers:
        h.flush()
    text = path.read_text(encoding='ascii')
    assert 'ConnectionResetError' not in text and 'a real asyncio error' in text


def test_uncaught_errors_are_logged(tmp_path, restored_logging):
    path = desktop.start_logging(tmp_path / 'logs', today=date(2026, 12, 5))
    try:
        raise ValueError('lost the scan')
    except ValueError:
        sys.excepthook(*sys.exc_info())
    for h in logging.getLogger().handlers:
        h.flush()
    text = path.read_text(encoding='ascii')
    assert 'uncaught error' in text and 'ValueError: lost the scan' in text


def test_a_v1_folder_is_refused_in_a_window_and_not_written_to(tmp_path, failures, restored_logging):
    v1 = tmp_path / 'Tower'
    v1.mkdir()
    sqlite3.connect(v1 / 'metadata.db').close()
    before = sorted(p.name for p in v1.iterdir())
    assert desktop.main(['--data-root', str(v1)]) == 2
    [(message, log)] = failures
    assert message and log is None
    assert sorted(p.name for p in v1.iterdir()) == before


def test_a_package_that_isnt_there_is_shown(tmp_path, failures, restored_logging):
    assert desktop.main(['--data-root', str(tmp_path / 'v2'), str(tmp_path / 'gone.corr')]) == 2
    assert failures == [(f"{tmp_path / 'gone.corr'} is not a file.", None)]


def test_anything_else_at_start_is_shown_with_the_log(tmp_path, failures, restored_logging, monkeypatch):
    def broken(backend, args):
        raise RuntimeError('the API did not start on 127.0.0.1:1')

    monkeypatch.setattr(desktop, 'serve', broken)
    assert desktop.main(['--data-root', str(tmp_path / 'v2')]) == 1
    [(message, log)] = failures
    assert message == 'RuntimeError: the API did not start on 127.0.0.1:1'
    assert log == tmp_path / 'v2' / 'logs' / f'app_{date.today():%Y%m%d}.log'
    for h in logging.getLogger().handlers:
        h.flush()
    text = log.read_text(encoding='ascii')
    assert f'Tower 2 {app_version().version}' in text and "couldn't start" in text and 'RuntimeError' in text


def test_the_failure_reaches_stderr_without_a_window(capsys, monkeypatch, tmp_path):
    monkeypatch.setattr(sys, 'platform', 'linux')
    desktop.show_failure('no room in the data folder', tmp_path / 'app.log')
    err = capsys.readouterr().err
    assert "Tower 2 couldn't start." in err and 'no room in the data folder' in err and 'app.log' in err



# ---------------------------------------------------------------------------
# One Tower 2 per data folder, its window's storage kept

import json  # noqa: E402
import os  # noqa: E402
import socket  # noqa: E402

from api.desktop import free_port, start_server  # noqa: E402


def test_each_data_folder_has_its_own_lasting_port(tmp_path):
    a, b = tmp_path / 'a', tmp_path / 'b'
    assert desktop.preferred_port(a) == desktop.preferred_port(a) == desktop.preferred_port(str(a).upper())
    assert desktop.preferred_port(a) != desktop.preferred_port(b)
    assert desktop.PORT_BASE <= desktop.preferred_port(a) < desktop.PORT_BASE + desktop.PORT_SPAN


def test_a_taken_port_falls_back_to_a_free_one(tmp_path, monkeypatch):
    with socket.socket() as taken:
        taken.bind(('127.0.0.1', 0))
        taken.listen()
        monkeypatch.setattr(desktop, 'preferred_port', lambda root: taken.getsockname()[1])
        port = desktop.port_for(tmp_path)
        assert port != taken.getsockname()[1]
    monkeypatch.undo()
    assert desktop.port_for(tmp_path) == desktop.preferred_port(tmp_path)


def test_the_instance_file_is_this_process_and_only_it_removes_it(tmp_path):
    f = desktop.record_instance(tmp_path, 47123, 'tok')
    assert json.loads(f.read_text(encoding='utf-8')) == {'pid': os.getpid(), 'port': 47123, 'token': 'tok'}
    assert desktop.running_instance(tmp_path) is None   # ourselves
    desktop.forget_instance(tmp_path)
    assert not f.exists()
    f.write_text(json.dumps({'pid': os.getpid() + 1, 'port': 1}), encoding='utf-8')
    desktop.forget_instance(tmp_path)   # another's: left
    assert f.exists()


def other_instance(root, port, monkeypatch, token=None):
    desktop.instance_file(root).parent.mkdir(parents=True, exist_ok=True)
    desktop.instance_file(root).write_text(json.dumps({'pid': 4242, 'port': port, 'token': token}), encoding='utf-8')
    monkeypatch.setattr(desktop.psutil, 'pid_exists', lambda pid: pid == 4242)


def test_a_stale_or_foreign_instance_is_not_handed_to(tmp_path, monkeypatch):
    root = tmp_path / 'v2'
    assert desktop.running_instance(root) is None   # no file
    other_instance(root, free_port(), monkeypatch)
    assert desktop.running_instance(root) is None   # its process lives, but nothing serves its port
    monkeypatch.setattr(desktop.psutil, 'pid_exists', lambda pid: False)
    assert desktop.running_instance(root) is None   # its process is gone
    desktop.instance_file(root).write_text('{"pid": ', encoding='utf-8')
    assert desktop.running_instance(root) is None   # half written

    port = free_port()
    server = start_server(create_app(build_backend(tmp_path / 'elsewhere')), port)
    try:
        other_instance(root, port, monkeypatch)
        assert desktop.running_instance(root) is None   # it serves another data folder
    finally:
        server.should_exit = True
        server.thread.join(timeout=5)


class FakeWindow:
    def __init__(self):
        self.calls = []

    def evaluate_js(self, script):
        self.calls.append(('js', script))

    def restore(self):
        self.calls.append('restore')

    def show(self):
        self.calls.append('show')

    def __setattr__(self, name, value):
        if name == 'on_top':
            self.calls.append(('on_top', value))
        object.__setattr__(self, name, value)


def test_a_second_start_hands_its_package_to_the_tower_2_open_on_the_folder(tmp_path, monkeypatch, restored_logging):
    from test_backend_assessments import synthetic_grid
    there = build_backend(tmp_path / 'there')
    package = there.packages.write(tmp_path / 'riser.corr', [there.scans.add('joint', synthetic_grid(rows=60, cols=45))],
                                   None)
    root = tmp_path / 'v2'
    app = create_app(build_backend(root), token='this-run')   # as the installed window's API asks for one
    desktop.add_window_route(app)
    launched = []
    app.state.launch_job = launched.append
    app.state.window = window = FakeWindow()
    port = free_port()
    server = start_server(app, port)
    try:
        other_instance(root, port, monkeypatch, token='wrong')
        assert desktop.running_instance(root) is None   # refused without this run's token
        other_instance(root, port, monkeypatch, token='this-run')
        assert desktop.running_instance(root) == desktop.Running(port, 'this-run')
        opened = []
        monkeypatch.setattr(desktop, 'serve', lambda *a: opened.append(a))
        assert desktop.main(['--data-root', str(root), str(package)]) == 0
        assert opened == []   # no second window
        assert len(launched) == 1
        js = [c[1] for c in window.calls if isinstance(c, tuple) and c[0] == 'js']
        assert js == ['window.dispatchEvent(new CustomEvent("tower:open-package", '
                      f'{{detail: {{receivedId: "{launched[0]}"}}}}))']
        # Only calls pywebview runs on the window's own thread: its on_top setter runs on the caller's, and
        # froze Tower 2 when a hand-over came while the page loaded
        assert window.calls[-2:] == ['restore', 'show'] and not any(c[0] == 'on_top' for c in window.calls if isinstance(c, tuple))

        window.calls.clear()   # started again with no package: only shown
        assert desktop.main(['--data-root', str(root)]) == 0
        assert window.calls == ['restore', 'show'] and len(launched) == 1
    finally:
        server.should_exit = True
        server.thread.join(timeout=5)


def test_the_window_route_is_not_in_the_api_schema(tmp_path):
    app = create_app(build_backend(tmp_path / 'v2'))
    desktop.add_window_route(app)
    assert '/api/window/show' not in TestClient(app).get('/api/openapi.json').json()['paths']


def test_a_job_worker_logs_its_warnings_to_the_apps_file(tmp_path):
    import logging
    from datetime import date
    from backend.logs import LOGS, log_file_for, log_from_worker
    root = logging.getLogger()
    before = list(root.handlers)
    try:
        log_from_worker(tmp_path)
        logging.getLogger('engine.fatigue').warning('crack grew past the wall, dK=12.0')
        logging.getLogger('engine.fatigue').info('not kept')
    finally:
        for h in root.handlers[len(before):]:
            h.close()
            root.removeHandler(h)
    text = log_file_for(tmp_path / LOGS, date.today()).read_text(encoding='ascii')
    assert 'worker' in text and 'dK=12.0' in text and 'not kept' not in text
