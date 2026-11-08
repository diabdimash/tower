"""An assessment's results: the headline answer per check, remaining life along the scan, and what changed."""

import math

import pytest
from fastapi.testclient import TestClient

from api.app import create_app
from backend.domain.assessment import CHECKS
from backend.domain.readings_edit import CellEdit, ReadingsEdit
from backend.domain.remaining_life import RemainingLifeLimits
from backend.wiring import build_backend
from test_backend_assessments import INPUTS, synthetic_grid


@pytest.fixture
def backend(tmp_path):
    return build_backend(tmp_path)


@pytest.fixture
def scan(backend):
    scan = backend.scans.add('synthetic', synthetic_grid())
    backend.scans.set_inputs(scan.id, INPUTS)
    return backend.scans.get(scan.id)


def test_remaining_life_levels():
    limits = RemainingLifeLimits()
    assert (limits.red_below, limits.amber_below) == (20, 50)
    assert [limits.level(y) for y in (0, 19.9, 20, 49.9, 50, 300)] == ['red', 'red', 'amber', 'amber', 'ok', 'ok']
    assert limits.level(None) is None and limits.level(math.nan) is None


def test_headline_answer_is_the_engines(backend, scan):
    assessment = backend.assessments.assess(scan.id)
    results = backend.assessments.results(assessment.id)
    assert [c.check for c in results.checks] == list(CHECKS)
    assert results.changed is None and not results.state.stale
    for answer in results.checks:
        assert answer.ran
        assert answer.remaining_life_years == assessment.results[f'min_rl_{answer.check}_years']
        assert answer.position_mm == assessment.results[f'min_rl_{answer.check}_pos_mm']
        assert answer.level == results.limits.level(answer.remaining_life_years)
        assert answer.window_count == assessment.results['window_count']
        window = backend.assessments.store.window(assessment.id, answer.check, answer.window_num)
        assert window.remaining_life_years == answer.remaining_life_years
        assert answer.values.items() <= window.values.items() and 'remaining_life' not in answer.values
        # the first window with that remaining life, as the engine picks it
        along = next(a for a in results.along if a.check == answer.check)
        first = along.remaining_life_years.index(answer.remaining_life_years)
        assert along.window_num[first] == answer.window_num
    burst = results.checks[CHECKS.index('burst')]
    assert burst.values['mawp_psi'] == assessment.results['ip_mawp_psi']
    assert results.derived['window_count'] == assessment.results['window_count']
    assert results.state.lowest_remaining_life_years == min(c.remaining_life_years for c in results.checks)
    assert results.state.lowest_level == results.limits.level(results.state.lowest_remaining_life_years)


def test_along_the_scan_is_window_by_window(backend, scan):
    assessment = backend.assessments.assess(scan.id)
    results = backend.assessments.results(assessment.id)
    assert [a.check for a in results.along] == list(CHECKS)
    for along in results.along:
        windows = backend.assessments.windows(assessment.id, along.check)
        assert along.window_num == [w.window_num for w in windows] == sorted(along.window_num)
        assert along.position_mm == [w.position_mm for w in windows]
        assert along.remaining_life_years == [w.remaining_life_years for w in windows]
        assert along.level == [results.limits.level(w.remaining_life_years) for w in windows]


def test_a_check_not_run_says_so(backend, scan):
    backend.scans.set_inputs(scan.id, INPUTS.model_copy(update={'run_burst': False, 'run_cf_top': False}))
    results = backend.assessments.results(backend.assessments.assess(scan.id).id)
    burst = results.checks[CHECKS.index('burst')]
    assert not burst.ran and burst.remaining_life_years is None and burst.level is None and burst.values == {}
    assert [a.check for a in results.along] == ['collapse', 'cf_bottom']
    assert results.state.lowest_remaining_life_years == min(c.remaining_life_years for c in results.checks if c.ran)


def test_sensitivity_when_asked_for(backend, scan):
    plain = backend.assessments.results(backend.assessments.assess(scan.id).id)
    assert all(c.sensitivity is None for c in plain.checks)
    backend.scans.set_inputs(scan.id, INPUTS.model_copy(update={'run_cf_sensitivity': True}))
    assessment = backend.assessments.assess(scan.id)
    results = backend.assessments.results(assessment.id)
    for answer in results.checks:
        if answer.check in ('cf_bottom', 'cf_top'):
            assert answer.sensitivity.remaining_life_years == assessment.results[f'min_rl_{answer.check}_sens_years']
            assert answer.sensitivity.position_mm == assessment.results[f'min_rl_{answer.check}_sens_pos_mm']
            assert answer.sensitivity.level == results.limits.level(answer.sensitivity.remaining_life_years)
            assert 'sensitivity' not in answer.values
        else:
            assert answer.sensitivity is None


def test_sensitivity_along_the_scan(backend, scan):
    plain = backend.assessments.results(backend.assessments.assess(scan.id).id)
    assert all(a.sensitivity_years is None for a in plain.along)
    backend.scans.set_inputs(scan.id, INPUTS.model_copy(update={'run_cf_sensitivity': True}))
    assessment = backend.assessments.assess(scan.id)
    results = backend.assessments.results(assessment.id)
    for along in results.along:
        if along.check not in ('cf_bottom', 'cf_top'):
            assert along.sensitivity_years is None
            continue
        # each window's study's critical remaining life, as its detail rebuilds it; the lowest is the headline's
        assert along.sensitivity_years == [backend.assessments.window(assessment.id, along.check, n).sensitivity
                                           .critical_remaining_life_years for n in along.window_num]
        answer = next(c for c in results.checks if c.check == along.check)
        assert min(y for y in along.sensitivity_years if y is not None) == answer.sensitivity.remaining_life_years


def test_a_stale_assessment_says_what_changed(backend, scan):
    assessment = backend.assessments.assess(scan.id)
    backend.scans.set_inputs(scan.id, INPUTS.model_copy(update={'years_service': 12, 'rsfa': 0.85}))
    changed = backend.assessments.results(assessment.id).changed
    assert changed.readings_now_version is None and not changed.inputs_cleared
    assert [(c.key, c.was, c.now) for c in changed.inputs] == [('years_service', 9.0, 12.0), ('rsfa', 0.9, 0.85)]

    backend.scans.set_inputs(scan.id, INPUTS)
    backend.readings_edit.save(scan.id, ReadingsEdit(base=scan.fingerprint, cells=[CellEdit(row=3, col=4, value=11.0)]))
    results = backend.assessments.results(assessment.id)
    assert results.state.stale and results.inputs == INPUTS
    assert (results.changed.readings_was_version, results.changed.readings_now_version) == (1, 2)
    assert results.changed.inputs == []

    with backend.db.transaction() as conn:
        conn.execute('UPDATE scans SET inputs_json = NULL WHERE id = ?', (scan.id,))
    changed = backend.assessments.results(assessment.id).changed
    assert changed.inputs_cleared and changed.inputs == []


def test_results_route(backend, scan):
    client = TestClient(create_app(backend))
    assessment = backend.assessments.assess(scan.id)
    body = client.get(f'/api/assessments/{assessment.id}/results').json()
    assert body['limits'] == {'red_below': 20, 'amber_below': 50}
    assert body['state']['assessment_id'] == assessment.id and body['checks'][0]['check'] == 'collapse'
    assert client.get('/api/assessments/nope/results').status_code == 404
