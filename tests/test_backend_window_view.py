"""One window's detail as the screen shows it: rebuilt, with its readings in bands, profiles and tables."""

import math

import numpy as np
import pytest
from fastapi.testclient import TestClient

from api.app import create_app
from backend.domain.assessment import CHECKS
from backend.domain.readings_edit import CellEdit, ReadingsEdit
from backend.services.assessments import DetailUnavailable
from backend.wiring import build_backend
from engine.corrosion import bands
from engine.corrosion.assessment import window_rows
from engine.corrosion.cleanliness import reading_limits
from test_backend_assessments import INPUTS, synthetic_grid

TABLES = {'collapse': {'year_progression', 'point_details'}, 'burst': {'year_summaries', 'subsection_details'},
          'cf_bottom': {'year_results'}, 'cf_top': {'year_results'}}


@pytest.fixture
def backend(tmp_path):
    return build_backend(tmp_path)


@pytest.fixture
def scan(backend):
    scan = backend.scans.add('synthetic', synthetic_grid())
    backend.scans.set_inputs(scan.id, INPUTS)
    return backend.scans.get(scan.id)


@pytest.mark.parametrize('check', CHECKS)
def test_a_window_shows_the_readings_it_covers(backend, scan, check):
    assessment = backend.assessments.assess(scan.id)
    grid = backend.scans.grid(scan.id)
    for k in (1, 3):
        view = backend.assessments.window(assessment.id, check, k)
        stored = backend.assessments.store.window(assessment.id, check, k)
        assert (view.window_num, view.position_mm, view.values) == (k, stored.position_mm, stored.values)
        assert view.remaining_life_years == stored.remaining_life_years and view.level is not None
        assert view.window_count == assessment.results['window_count']

        first, end = window_rows(INPUTS.to_engine(), grid.shape[0], k)
        r = view.readings
        assert r.first_row == first and r.row_labels == list(grid.row_labels[first:end])
        assert view.position_mm == r.axial_mm[0] == first * INPUTS.s_mm
        values = np.array([[np.nan if v is None else v for v in row] for row in r.values])
        assert np.array_equal(values, grid.readings[first:end], equal_nan=True)
        codes = bands.classify(grid.readings[first:end], **reading_limits(INPUTS.to_engine())).codes
        assert r.classes == codes.tolist()
        assert sum(b.count for b in r.bands) == int(((codes >= bands.FIRST_BAND)).sum())

        # The profiles cross at the thinnest valid reading
        valid = np.where(codes >= bands.VALID_UNBANDED, values, np.inf)
        assert r.thinnest.mm == valid.min() and values[r.thinnest.row, r.thinnest.col] == r.thinnest.mm
        assert len(view.axial_profile) == end - first and len(view.circumferential_profile) == grid.shape[1]
        assert view.axial_profile[r.thinnest.row] == r.thinnest.mm == view.circumferential_profile[r.thinnest.col]

        assert set(view.tables) == TABLES[check] and all(view.tables.values())
        assert view.sensitivity is None


def test_excluded_readings_are_shown_as_excluded(backend, scan):
    assessment = backend.assessments.assess(scan.id)
    view = backend.assessments.window(assessment.id, 'collapse', 3)   # rows 40-70: holds the garbage reading
    r = view.readings
    row = 50 - r.first_row
    assert r.values[row][7] == 4.0e8 and r.classes[row][7] == bands.ABOVE_LIMIT
    assert r.class_names[bands.ABOVE_LIMIT] == 'above the upper reading limit'


def test_the_sensitivity_study_when_asked_for(backend, scan):
    backend.scans.set_inputs(scan.id, INPUTS.model_copy(update={'run_cf_sensitivity': True}))
    assessment = backend.assessments.assess(scan.id)
    view = backend.assessments.window(assessment.id, 'cf_bottom', 2)
    study = view.sensitivity
    assert study.iterations and not math.isnan(study.critical_remaining_life_years)
    assert backend.assessments.window(assessment.id, 'collapse', 2).sensitivity is None


def test_an_edited_scan_still_shows_what_was_assessed(backend, scan):
    assessment = backend.assessments.assess(scan.id)
    before = backend.assessments.window(assessment.id, 'burst', 1)
    edit = ReadingsEdit(base=scan.fingerprint, cells=[CellEdit(row=before.readings.first_row, col=0, value=11.0)])
    backend.readings_edit.save(scan.id, edit)
    assert backend.assessments.window(assessment.id, 'burst', 1) == before


def test_refusals(backend, scan):
    client = TestClient(create_app(backend))
    assessment = backend.assessments.assess(scan.id)
    url = f'/api/assessments/{assessment.id}/windows'
    body = client.get(f'{url}/cf_top/2').json()
    assert body['check'] == 'cf_top' and body['readings']['thinnest'] is not None
    assert client.get(f'{url}/collapse/999').status_code == 404
    assert client.get(f'{url}/sideways/1').status_code == 422

    with backend.db.transaction() as conn:   # a stored row the engine no longer gives
        conn.execute("UPDATE assessment_windows SET values_json = replace(values_json, '\"window_num\": 2', "
                     "'\"window_num\": 2, \"was\": 1') WHERE assessment_id = ? AND window_num = 2", (assessment.id,))
    refused = client.get(f'{url}/collapse/2')
    assert refused.status_code == 409 and 'no longer reproduces' in refused.json()['detail']

    with backend.db.transaction() as conn:
        conn.execute("UPDATE assessments SET scan_fingerprint = 'not kept' WHERE id = ?", (assessment.id,))
    with pytest.raises(DetailUnavailable, match='no longer kept'):
        backend.assessments.window(assessment.id, 'collapse', 1)
