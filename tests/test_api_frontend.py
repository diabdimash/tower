# tests/test_api_frontend.py
"""The built frontend is served beside the API, and never in the API's place."""

import pytest
from fastapi.testclient import TestClient

from api.app import create_app
from api.desktop import free_port, open_package, start_server
from backend.wiring import build_backend


@pytest.fixture
def dist(tmp_path):
    dist = tmp_path / 'dist'
    (dist / 'assets').mkdir(parents=True)
    (dist / 'index.html').write_text('<div id="root"></div>', encoding='utf-8')
    (dist / 'assets' / 'index-abc123.js').write_text('console.log(1)', encoding='utf-8')
    (dist / 'favicon.svg').write_text('<svg/>', encoding='utf-8')
    return dist


@pytest.fixture
def client(tmp_path, dist):
    return TestClient(create_app(build_backend(tmp_path / 'v2'), dist))


def test_the_page_is_served_for_any_app_route(client):
    for path in ('/', '/scans', '/scans/abc/grid'):
        response = client.get(path)
        assert response.status_code == 200 and 'id="root"' in response.text
        assert response.headers['cache-control'] == 'no-cache'


def test_assets_are_served_and_cached_forever(client):
    response = client.get('/assets/index-abc123.js')
    assert response.status_code == 200 and response.text == 'console.log(1)'
    assert 'immutable' in response.headers['cache-control']
    assert client.get('/favicon.svg').text == '<svg/>'


def test_the_api_still_wins_and_unknown_api_routes_are_404(client):
    assert client.get('/api/health').json()['status'] == 'ok'
    for path in ('/api/nope', '/api'):
        response = client.get(path)
        assert response.status_code == 404 and response.json()['error'] == 'NotFound'


def test_files_outside_the_build_are_never_served(client, tmp_path):
    (tmp_path / 'secret.txt').write_text('no', encoding='utf-8')
    assert 'id="root"' in client.get('/../secret.txt').text
    assert 'id="root"' in client.get('/%2e%2e/secret.txt').text


def test_without_a_build_only_the_api_is_served(tmp_path):
    client = TestClient(create_app(build_backend(tmp_path / 'v2')))
    assert client.get('/api/health').status_code == 200
    response = client.get('/')
    assert response.status_code == 404 and response.json()['error'] == 'NotFound'


def test_the_desktop_server_starts_on_a_free_port_and_stops(tmp_path, dist):
    import urllib.request
    port = free_port()
    server = start_server(create_app(build_backend(tmp_path / 'v2'), dist), port)
    try:
        page = urllib.request.urlopen(f'http://127.0.0.1:{port}/scans', timeout=5).read().decode()
        assert 'id="root"' in page
    finally:
        server.should_exit = True
        server.thread.join(timeout=5)
    assert not server.thread.is_alive()


def test_a_package_given_to_the_desktop_app_opens_in_its_dialog(tmp_path):
    from test_backend_assessments import synthetic_grid
    there = build_backend(tmp_path / 'there')
    path = there.packages.write(tmp_path / 'riser.corr', [there.scans.add('joint', synthetic_grid(rows=60, cols=45))], None)
    here = build_backend(tmp_path / 'here')
    app = create_app(here)
    launched = []
    app.state.launch_job = launched.append
    address = open_package(app, path)
    received_id = address.removeprefix('/?package=')
    assert launched == [received_id]
    here.jobs.run(received_id)
    status = here.package_import.status(received_id)
    assert status.state == 'ready' and status.filename == 'riser.corr' and status.preview.new_scans == 1
