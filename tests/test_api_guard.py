# tests/test_api_guard.py
"""The local API answers only Tower 2's own window (api/guard.py)."""

import pytest
from fastapi.testclient import TestClient

from api.app import create_app
from api.guard import TOKEN_COOKIE, TOKEN_HEADER, host_name, refusal
from backend.wiring import build_backend


@pytest.fixture
def backend(tmp_path):
    return build_backend(tmp_path / 'v2')


@pytest.mark.parametrize('host, name', [('127.0.0.1:47001', '127.0.0.1'), ('localhost', 'localhost'),
                                        ('[::1]:8081', '::1'), ('Evil.example:80', 'evil.example')])
def test_host_names(host, name):
    assert host_name(host) == name


def test_what_is_refused():
    ok = dict(path='/api/scans', host='127.0.0.1:47001', origin=None, token=None, sent_header=None, sent_cookie=None)
    assert refusal(**ok) is None
    assert refusal(**{**ok, 'host': 'rebound.example:47001'})                 # DNS rebinding
    assert refusal(**{**ok, 'origin': 'https://some.site'})                  # a page elsewhere posting a form
    assert refusal(**{**ok, 'origin': 'http://127.0.0.1:3000'})              # another local server's page
    assert refusal(**{**ok, 'origin': 'null'})                               # a sandboxed frame or a file
    assert refusal(**{**ok, 'origin': 'http://127.0.0.1:47001'}) is None     # the window itself
    assert refusal(**{**ok, 'token': 't'})                                   # no token sent
    assert refusal(**{**ok, 'token': 't', 'sent_header': 'x'})               # the wrong one
    assert refusal(**{**ok, 'token': 't', 'sent_header': 't'}) is None
    assert refusal(**{**ok, 'token': 't', 'sent_cookie': 't'}) is None
    assert refusal(**{**ok, 'path': '/assets/app.js', 'token': 't'}) is None  # the page needs none
    assert refusal(**{**ok, 'path': '/apis', 'token': 't'}) is None           # not under /api


def test_a_page_elsewhere_cannot_upload_a_scan(backend):
    client = TestClient(create_app(backend))
    sent = client.post('/api/scans', files={'file': ('x.csv', b'1,2\n3,4\n')}, headers={'Origin': 'https://some.site'})
    assert sent.status_code == 403 and sent.json()['error'] == 'Forbidden'
    assert backend.scans.list() == []


def test_a_rebound_host_is_refused(backend):
    assert TestClient(create_app(backend), base_url='http://rebound.example').get('/api/health').status_code == 403


def test_with_a_token_the_window_gets_it_with_the_page_and_others_are_refused(backend, tmp_path):
    dist = tmp_path / 'dist'
    dist.mkdir()
    (dist / 'index.html').write_text('<!doctype html><title>Tower</title>', encoding='utf-8')
    client = TestClient(create_app(backend, dist, token='this-run'))
    assert client.get('/api/health').status_code == 403
    assert client.get('/api/health', headers={TOKEN_HEADER: 'this-run'}).status_code == 200
    page = client.get('/scans')   # any page: index.html, which sets the cookie
    assert page.status_code == 200
    cookie = page.headers['set-cookie']
    assert f'{TOKEN_COOKIE}=this-run' in cookie and 'HttpOnly' in cookie and 'SameSite=strict' in cookie
    assert client.get('/api/health').status_code == 200   # the client now sends the cookie, as the window does
