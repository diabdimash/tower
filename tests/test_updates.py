# tests/test_updates.py
"""
Updates: Tower 2's update file read as v1 reads its own, compared
with the version running; an unreachable file is no news; and the installer
shown is only ever the one the file names.
"""

import asyncio
import json
import time
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api.app import create_app
from backend.app_version import app_version
from backend.services import updates
from backend.services.updates import NoUpdate, check, entry, newer, show_installer
from backend.wiring import build_backend


def write(path: Path, raw) -> Path:
    path.write_text(json.dumps(raw) if not isinstance(raw, str) else raw, encoding='utf-8')
    return path


def test_versions_compare_as_v1_compares_them():
    assert newer('2.0.1', '2.0.0') and newer('2.1', '2.0.9') and newer('10.0.0', '9.9.9')
    assert not newer('2.0.0', '2.0.0') and not newer('1.0.7', '2.0.0') and not newer('', '2.0.0')
    assert not newer('2.0.0-beta', '1.0.0')


def test_a_newer_version_is_news(tmp_path):
    f = write(tmp_path / 'latest.json', entry('2.0.1', r'G:\Tower Updates\Setup_Tower2_2.0.1.exe', ['Faster 3D'], 160.4))
    news = check(f, '2.0.0')
    assert news.current == '2.0.0'
    assert news.update.model_dump() == {'version': '2.0.1', 'notes': ['Faster 3D'],
                                        'installer': r'G:\Tower Updates\Setup_Tower2_2.0.1.exe', 'size_mb': 160.0,
                                        'sha256': None}


def test_the_same_or_an_older_version_is_no_news(tmp_path):
    for v in ('2.0.0', '1.0.7'):
        assert check(write(tmp_path / 'latest.json', entry(v, 'x.exe', [])), '2.0.0').update is None


def test_one_note_as_text_is_one_note(tmp_path):
    f = write(tmp_path / 'latest.json', {'version': '2.0.1', 'download_url': 'x.exe', 'release_notes': 'Fixes'})
    assert check(f, '2.0.0').update.notes == ['Fixes'] and check(f, '2.0.0').update.size_mb is None


def test_a_file_that_cant_be_had_is_no_news(tmp_path, monkeypatch):
    assert check(tmp_path / 'not there.json', '2.0.0').update is None
    assert check(write(tmp_path / 'broken.json', '{"version": "3.0'), '2.0.0').update is None
    assert check(write(tmp_path / 'list.json', '[1, 2]'), '2.0.0').update is None
    # a drive that hangs: no news, without waiting for it
    hanging = write(tmp_path / 'hanging.json', entry('9.0.0', 'x.exe', []))
    monkeypatch.setattr(updates, 'READ_TIMEOUT_S', 0.2)
    monkeypatch.setattr(Path, 'read_text', lambda *a, **k: time.sleep(2) or '{}')
    started = time.monotonic()
    assert check(hanging, '2.0.0').update is None and time.monotonic() - started < 1.5


def test_v1s_own_client_reads_the_entry_v2_publishes(tmp_path, monkeypatch):
    from update import update_client
    f = write(tmp_path / 'latest.json', entry('2.0.0', r'G:\Tower Updates\Setup_Tower2_2.0.0.exe',
                                              ['Tower 2: a new interface', 'Scans in 3D'], 160))
    monkeypatch.setattr(update_client, 'GDRIVE_VERSION_FILE', str(f))
    seen = asyncio.run(update_client.UpdateChecker('1.0.7').check())
    assert (seen.version, seen.download_url, seen.release_notes, seen.size_mb) == (
        '2.0.0', r'G:\Tower Updates\Setup_Tower2_2.0.0.exe', ['Tower 2: a new interface', 'Scans in 3D'], 160)
    assert check(f, '2.0.0').update is None   # v2 at 2.0.0 itself has no news from it
    assert check(f, '1.0.7').update.version == '2.0.0'


def test_the_installer_is_shown_in_explorer(tmp_path, monkeypatch):
    installer = tmp_path / 'Setup_Tower2_2.0.1.exe'
    installer.write_bytes(b'MZ')
    f = write(tmp_path / 'latest.json', entry('2.0.1', str(installer), []))
    started = []
    monkeypatch.setattr(updates.subprocess, 'Popen', lambda args: started.append(args))
    monkeypatch.setattr(updates.sys, 'platform', 'win32')
    assert show_installer(f, '2.0.0').version == '2.0.1'
    assert started == [['explorer', f'/select,{installer}']]


def test_an_installer_with_another_hash_is_not_shown(tmp_path, monkeypatch):
    import hashlib
    installer = tmp_path / 'Setup_Tower2_2.0.1.exe'
    installer.write_bytes(b'MZ')
    started = []
    monkeypatch.setattr(updates.subprocess, 'Popen', lambda args: started.append(args))
    good = hashlib.sha256(b'MZ').hexdigest()
    assert show_installer(write(tmp_path / 'ok.json', entry('2.0.1', str(installer), [], sha256=good.upper())),
                          '2.0.0').sha256 == good
    with pytest.raises(NoUpdate, match='hash differs'):
        show_installer(write(tmp_path / 'bad.json', entry('2.0.1', str(installer), [], sha256='0' * 64)), '2.0.0')
    assert len(started) == 1


def test_an_http_address_is_refused(tmp_path, monkeypatch):
    opened = []
    monkeypatch.setattr(updates.webbrowser, 'open', opened.append)
    with pytest.raises(NoUpdate, match='only https'):
        show_installer(write(tmp_path / 'latest.json', entry('2.0.1', 'HTTP://example.com/setup.exe', [])), '2.0.0')
    assert opened == []


def test_a_web_address_opens_in_the_browser(tmp_path, monkeypatch):
    opened = []
    monkeypatch.setattr(updates.webbrowser, 'open', opened.append)
    show_installer(write(tmp_path / 'latest.json', entry('2.0.1', 'https://example.com/setup.exe', [])), '2.0.0')
    assert opened == ['https://example.com/setup.exe']


def test_no_installer_to_show(tmp_path, monkeypatch):
    monkeypatch.setattr(updates.subprocess, 'Popen', lambda args: pytest.fail('nothing should start'))
    with pytest.raises(NoUpdate):
        show_installer(write(tmp_path / 'latest.json', entry('2.0.0', 'x.exe', [])), '2.0.0')
    with pytest.raises(NoUpdate, match="isn't where"):
        show_installer(write(tmp_path / 'latest.json', entry('2.0.1', str(tmp_path / 'gone.exe'), [])), '2.0.0')


def test_the_api(tmp_path, monkeypatch):
    client = TestClient(create_app(build_backend(tmp_path / 'v2')))
    monkeypatch.setenv(updates.UPDATE_FILE_ENV, str(write(tmp_path / 'latest.json', entry('99.0.0', 'gone.exe', ['A']))))
    body = client.get('/api/update').json()
    assert body['current'] == app_version().version and body['update']['version'] == '99.0.0' and body['update']['notes'] == ['A']
    r = client.post('/api/update/installer')
    assert r.status_code == 409 and r.json()['error'] == 'NoUpdate'
    monkeypatch.setenv(updates.UPDATE_FILE_ENV, str(tmp_path / 'none.json'))
    assert client.get('/api/update').json() == {'current': app_version().version, 'update': None}


def test_tower_2_has_its_own_update_file_beside_v1s():
    # A Tower 2 release must not show in v1's banner while the two are separate apps
    assert Path(updates.SHARED_FILE).name == 'latest-tower2.json'
    assert Path(updates.SHARED_FILE).parent == Path(updates.SHARED_FOLDER)
