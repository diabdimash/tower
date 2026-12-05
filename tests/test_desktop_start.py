# tests/test_desktop_start.py
"""
Starting the desktop window (M11 slice 1): the app's own version, the log a
day in the data folder, and a failure at start shown rather than nothing.
"""

import logging
import sqlite3
import sys
import threading
from datetime import date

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


def test_the_app_is_tower_2_at_2_0_0_beside_its_engine(tmp_path):
    backend = build_backend(tmp_path / 'v2')
    client = TestClient(create_app(backend))
    assert (app_version().name, app_version().version) == ('Tower 2', '2.0.0')
    body = client.get('/api/health').json()
    assert body['app_version'] == '2.0.0' and body['engine_version'] == backend.engine_version != '2.0.0'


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
    assert 'Tower 2 2.0.0' in text and "couldn't start" in text and 'RuntimeError' in text


def test_the_failure_reaches_stderr_without_a_window(capsys, monkeypatch, tmp_path):
    monkeypatch.setattr(sys, 'platform', 'linux')
    desktop.show_failure('no room in the data folder', tmp_path / 'app.log')
    err = capsys.readouterr().err
    assert "Tower 2 couldn't start." in err and 'no room in the data folder' in err and 'app.log' in err
