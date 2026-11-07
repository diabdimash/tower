# tests/test_api_editing.py
"""Editing readings, their versions, assessment states and exports over HTTP."""

import numpy as np
import pytest
from fastapi.testclient import TestClient

from api import readings as readings_format
from api.app import create_app
from backend.domain.assessment import AssessmentInputs
from backend.domain.scan import ScanGrid
from backend.store.measurement_files import read_measurement_file
from backend.wiring import build_backend


@pytest.fixture
def backend(tmp_path):
    return build_backend(tmp_path / 'v2')


@pytest.fixture
def app(backend):
    return create_app(backend)


@pytest.fixture
def client(app):
    return TestClient(app)


@pytest.fixture
def scan(backend):
    grid = ScanGrid.build(['0', '6', '12'], ['0', '90', '180'],
                          np.array([[24.0, 25.1, 23.9], [24.2, np.nan, 24.4], [23.0, 24.0, 4.0e8]]))
    return backend.scans.add('joint-1.csv', grid)


def edit(client, scan_id, base, *cells):
    return client.post(f'/api/scans/{scan_id}/readings/edits', json={
        'base': base, 'cells': [{'row': r, 'col': c, 'value': v} for r, c, v in cells]})


def test_an_edit_is_saved_as_the_next_version(client, scan):
    response = edit(client, scan.id, scan.fingerprint, (1, 1, 24.6), (0, 0, None))
    assert response.status_code == 200
    body = response.json()
    assert body['outcome'] == 'saved' and body['scan']['version'] == 2 and body['conflicts'] == []
    assert body['scan']['fingerprint'] != scan.fingerprint

    grid = readings_format.decode(client.get(f'/api/scans/{scan.id}/readings').content)
    assert grid.readings[1, 1] == 24.6 and np.isnan(grid.readings[0, 0])
    versions = client.get(f'/api/scans/{scan.id}/readings/versions').json()
    assert [(v['number'], v['changed']) for v in versions] == [(1, 0), (2, 2)]


def test_a_conflict_comes_back_with_both_values(client, scan):
    edit(client, scan.id, scan.fingerprint, (2, 2, 25.0))
    body = edit(client, scan.id, scan.fingerprint, (2, 2, 26.0)).json()
    assert body['outcome'] == 'conflict' and body['scan']['version'] == 2
    assert body['conflicts'] == [{'row': 2, 'col': 2, 'base': 4.0e8, 'theirs': 25.0, 'yours': 26.0}]


def test_bad_edits_are_422_and_an_unknown_base_404(client, scan):
    outside = edit(client, scan.id, scan.fingerprint, (3, 0, 1.0))
    assert outside.status_code == 422 and outside.json()['error'] == 'RejectedEdit'
    assert edit(client, scan.id, scan.fingerprint, (0, -1, 1.0)).status_code == 422
    nan = client.post(f'/api/scans/{scan.id}/readings/edits',
                      content=b'{"base": "%s", "cells": [{"row": 0, "col": 0, "value": NaN}]}' % scan.fingerprint.encode(),
                      headers={'content-type': 'application/json'})
    assert nan.status_code == 422
    unknown = edit(client, scan.id, 'nope', (0, 0, 1.0))
    assert unknown.status_code == 404 and unknown.json()['error'] == 'ReadingsVersionNotFound'


def test_assessment_states_follow_edits(client, backend, scan):
    assert client.get(f'/api/scans/{scan.id}/assessments').json() == []
    assert client.get('/api/assessments/latest').json() == {}
    backend.scans.set_inputs(scan.id, AssessmentInputs(global_window_points=2, global_window_step_points=1,
                                                       global_start_col_points=0))
    assessment = backend.assessments.assess(scan.id)
    [state] = client.get(f'/api/scans/{scan.id}/assessments').json()
    assert state['assessment_id'] == assessment.id and state['stale'] is False and state['readings_version'] == 1

    edit(client, scan.id, scan.fingerprint, (0, 1, 25.0))
    latest = client.get('/api/assessments/latest').json()[scan.id]
    assert (latest['stale'], latest['readings_changed'], latest['inputs_changed']) == (True, True, False)


def test_an_export_runs_in_the_background_and_is_downloaded(app, client, backend, scan):
    launched = []
    app.state.launch_job = launched.append          # held, so the test sees it working first
    response = client.post(f'/api/scans/{scan.id}/exports', json={'view': 'all', 'nominal_wall_in': 1.0})
    assert response.status_code == 202
    status = response.json()
    assert status['state'] == 'working' and status['filename'] == 'joint-1 v1 readings.xlsx'
    assert launched == [status['job_id']]
    early = client.get(f'/api/exports/{status["job_id"]}/file')
    assert early.status_code == 409 and early.json()['error'] == 'ExportNotReady'

    backend.jobs.run(status['job_id'])
    assert client.get(f'/api/exports/{status["job_id"]}').json()['state'] == 'ready'
    download = client.get(f'/api/exports/{status["job_id"]}/file')
    assert download.status_code == 200
    assert "filename*=utf-8''joint-1%20v1%20readings.xlsx" in download.headers['content-disposition']
    back = read_measurement_file(download.content, 'x.xlsx')
    assert back.fingerprint == scan.fingerprint

    assert client.get('/api/exports/nope').status_code == 404
    assert client.post(f'/api/scans/{scan.id}/exports', json={'view': 'some'}).status_code == 422
