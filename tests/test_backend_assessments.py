# tests/test_backend_assessments.py
"""Assessments of stored scans: typed inputs, what is stored, staleness, and rebuilt window detail (ADR 0003)."""

import dataclasses
import random

import pydantic
import pytest

from backend.domain.assessment import CHECKS, AssessmentInputs
from backend.domain.readings_edit import CellEdit, ReadingsEdit
from backend.domain.scan import ScanGrid
from backend.services.assessments import DetailUnavailable, NoInputs
from backend.store.assessments import AssessmentNotFound
from backend.wiring import build_backend
from engine.corrosion.assessment import assess as engine_assess
from engine.corrosion.calc_engine import CalcInputs

DERIVED_BY_ENGINE = {'corrosion_rate_gml_mm_per_yr', 'groove_depth_mm', 'c_factor'}
CHECK_FLAGS = {f'run_{c}' for c in CHECKS}
INPUTS = AssessmentInputs(global_window_points=30, global_window_step_points=15, global_start_col_points=10,
                          minimum_real_value_mm=5.0)


def synthetic_grid(rows=200, cols=45, seed=3):
    rng = random.Random(seed)
    readings = [[25.0 - rng.random() * 3 for _ in range(cols)] for _ in range(rows)]
    readings[50][7] = 4.0e8   # garbage reading: must be cleaned, not stored cleaned
    return ScanGrid.build([f'{i * 6.0} mm' for i in range(rows)], [f'{j * 6.0}mm' for j in range(cols)], readings)


@pytest.fixture
def backend(tmp_path):
    return build_backend(tmp_path)


@pytest.fixture
def scan(backend):
    scan = backend.scans.add('synthetic', synthetic_grid())
    backend.scans.set_inputs(scan.id, INPUTS)
    return scan


# ---------------------------------------------------------------- typed inputs
def test_inputs_match_the_engines_names_and_defaults():
    engine_fields = {f.name: f.default for f in dataclasses.fields(CalcInputs)}
    model = AssessmentInputs().model_dump()
    assert set(model) - CHECK_FLAGS == set(engine_fields) - DERIVED_BY_ENGINE
    for name in set(model) - CHECK_FLAGS:
        assert model[name] == engine_fields[name], name


def test_a_misspelled_input_is_rejected():
    with pytest.raises(pydantic.ValidationError):
        AssessmentInputs(nominal_wall_inch=1.0)
    with pytest.raises(pydantic.ValidationError):
        AssessmentInputs(nominal_wall_in=0)


def test_inputs_fingerprint_follows_values():
    assert AssessmentInputs().fingerprint == AssessmentInputs().fingerprint
    assert AssessmentInputs().fingerprint != AssessmentInputs(years_service=10).fingerprint


# ---------------------------------------------------------------- assessing
def test_needs_inputs(backend):
    bare = backend.scans.add('no inputs', synthetic_grid())
    with pytest.raises(NoInputs):
        backend.assessments.assess(bare.id)


def test_assess_stores_what_the_engine_gives(backend, scan):
    assessment = backend.assessments.assess(scan.id)
    direct = engine_assess(synthetic_grid().as_engine_grid(), INPUTS.to_engine())

    assert backend.assessments.get(assessment.id) == assessment
    assert backend.assessments.latest(scan.id) == assessment
    assert assessment.scan_fingerprint == scan.fingerprint
    assert assessment.inputs == INPUTS
    for check in CHECKS:
        assert assessment.check(check).remaining_life_years == direct[f'min_rl_{check}_years']
        stored = backend.assessments.windows(assessment.id, check)
        assert len(stored) == direct['window_count']
        assert [w.remaining_life_years for w in stored] == direct[f'series_{check}_years']


def test_assessments_accumulate_and_never_change(backend, scan):
    first = backend.assessments.assess(scan.id)
    backend.scans.set_inputs(scan.id, INPUTS.model_copy(update={'years_service': 12}))
    second = backend.assessments.assess(scan.id)
    assert [a.id for a in backend.assessments.for_scan(scan.id)] == [first.id, second.id]
    assert backend.assessments.get(first.id) == first


# ---------------------------------------------------------------- staleness
def test_stale_when_inputs_change(backend, scan):
    assessment = backend.assessments.assess(scan.id)
    assert not backend.assessments.is_stale(assessment)
    backend.scans.set_inputs(scan.id, INPUTS.model_copy(update={'years_service': 12}))
    assert backend.assessments.is_stale(assessment)
    backend.scans.set_inputs(scan.id, INPUTS)   # same values again: not stale
    assert not backend.assessments.is_stale(assessment)


def test_stale_when_readings_change_and_still_explained(backend, scan):
    assessment = backend.assessments.assess(scan.id)
    before = backend.assessments.window_detail(assessment.id, 'collapse', 1)
    backend.readings_edit.save(scan.id, ReadingsEdit(base=scan.fingerprint, cells=[CellEdit(row=3, col=4, value=11.0)]))
    assert backend.assessments.is_stale(assessment)
    # Rebuilt from the readings it was made from, not the edited ones (ADR 0008)
    assert backend.assessments.window_detail(assessment.id, 'collapse', 1) == before

    [state] = backend.assessments.states(scan.id)
    assert (state.readings_version, state.readings_changed, state.inputs_changed, state.stale) == (1, True, False, True)
    assert backend.assessments.latest_states() == {scan.id: state}
    fresh = backend.assessments.assess(scan.id)
    newest, oldest = backend.assessments.states(scan.id)
    assert (newest.assessment_id, newest.readings_version, newest.stale) == (fresh.id, 2, False)
    assert oldest.assessment_id == assessment.id and oldest.stale
    assert backend.assessments.latest_states()[scan.id] == newest


def test_detail_is_unavailable_once_its_readings_are_gone(backend, scan):
    assessment = backend.assessments.assess(scan.id)
    with backend.db.transaction() as conn:
        conn.execute("UPDATE assessments SET scan_fingerprint = 'not kept' WHERE id = ?", (assessment.id,))
    with pytest.raises(DetailUnavailable, match='no longer kept'):
        backend.assessments.window_detail(assessment.id, 'collapse', 1)


def test_older_engine_is_flagged(backend, scan):
    assessment = backend.assessments.assess(scan.id)
    assert not backend.assessments.made_by_older_engine(assessment)
    assert backend.assessments.made_by_older_engine(assessment.model_copy(update={'engine_version': '1.0.7'}))


# ---------------------------------------------------------------- window detail
def test_window_detail_is_rebuilt_and_checked(backend, scan):
    assessment = backend.assessments.assess(scan.id)
    full = engine_assess(synthetic_grid().as_engine_grid(), INPUTS.to_engine())
    for check in CHECKS:
        detail = backend.assessments.window_detail(assessment.id, check, 2)
        assert detail.summary.window_num == 2
        assert detail.detail['axial_profile'] == full['windows'][check][1]['axial_profile']
        assert 'window_grid' in detail.detail


def test_window_detail_refuses_results_it_cannot_reproduce(backend, scan):
    assessment = backend.assessments.assess(scan.id)
    with backend.db.transaction() as conn:
        conn.execute("UPDATE assessment_windows SET values_json = json_set(values_json, '$.remaining_life', 999) "
                     "WHERE assessment_id = ? AND check_name = 'burst' AND window_num = 1", (assessment.id,))
    with pytest.raises(DetailUnavailable, match='no longer reproduces'):
        backend.assessments.window_detail(assessment.id, 'burst', 1)
    with pytest.raises(AssessmentNotFound):
        backend.assessments.window_detail(assessment.id, 'burst', 999)


def test_deleting_a_scan_deletes_its_assessments(backend, scan):
    assessment = backend.assessments.assess(scan.id)
    backend.scans.delete(scan.id)
    with pytest.raises(AssessmentNotFound):
        backend.assessments.get(assessment.id)
    assert backend.assessments.windows(assessment.id) == []


# ---------------------------------------------------------------- which rows a window covers
@pytest.mark.parametrize('update', [{}, {'global_start_col_points': 0}, {'global_start_col_points': 500},
                                    {'global_window_points': 400}, {'global_window_step_points': 7}])
def test_window_rows_are_the_rows_the_engine_assesses(update):
    from engine.corrosion.assessment import window_rows
    from engine.corrosion.cleanliness import apply_cleanliness_filter, reading_limits
    import numpy as np
    grid = synthetic_grid()
    inputs = INPUTS.model_copy(update=update).to_engine()
    readings = [list(r) for r in grid.readings]
    cleaned, _ = apply_cleanliness_filter(readings, **reading_limits(inputs))
    count = engine_assess(readings, inputs)['window_count']
    assert window_rows(inputs, len(readings), count + 1) is None and window_rows(inputs, len(readings), 0) is None
    for k in sorted({1, 2, count} & set(range(1, count + 1))):   # a window longer than the scan leaves none
        window = engine_assess(readings, inputs, only_window=k)['windows']['collapse'][0]['window_grid']
        first, end = window_rows(inputs, len(readings), k)
        mine = np.array([[np.nan if v is None else v for v in row] for row in cleaned[first:end]], dtype=float).T
        theirs = np.array([[np.nan if v is None else v for v in row] for row in window], dtype=float)
        assert np.array_equal(mine, theirs, equal_nan=True)
