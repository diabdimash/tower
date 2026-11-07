# tests/test_backend_fatigue.py
"""Fatigue assessments of flaws (ADR 0003): inputs, the captured histogram, stored results, rebuilt history, jobs."""

import dataclasses
import sqlite3

import pytest

from backend.domain.fatigue_assessment import FlawInputs
from backend.jobs import assess_fatigue
from backend.jobs.runner import JobRunner
from backend.services.fatigue import HistoryUnavailable, NoHistogram, NoInputs
from backend.store.histogram_source import HistogramUnavailable, read_histogram
from backend.wiring import build_backend
from engine.fatigue.assessment import INPUT_NAMES, build_input
from fatigue_source_for_tests import make_source

INPUTS = FlawInputs(initial_a_mm=1.6, initial_2c_mm=4.0, max_years=40, n_increments=10)


@pytest.fixture
def backend(tmp_path):
    return build_backend(tmp_path / 'v2')


@pytest.fixture
def source(tmp_path):
    return make_source(tmp_path / 'histograms')


@pytest.fixture
def flaw(backend, source):
    flaw = backend.flaws.add('J-001')
    backend.flaws.set_inputs(flaw.id, INPUTS)
    backend.fatigue.choose_histogram(flaw.id, source, 5000, 'A')
    return backend.flaws.get(flaw.id)


def test_inputs_are_the_engines_names():
    assert set(FlawInputs.model_fields) == set(INPUT_NAMES)


def test_a_mistyped_input_is_rejected():
    with pytest.raises(ValueError):
        FlawInputs(environment='{\'value\': 1}')   # v1 ran anything unrecognised as MARINE
    with pytest.raises(ValueError):
        FlawInputs(primary_membrane_mpa=444)       # v1's name: the input is design_yield_mpa


@pytest.mark.parametrize('values', [
    {},
    {'weld_type': 'A', 'crack_location': 'EMB', 'embedment_p_mm': 7.0, 'design_yield_mpa': 520.0},
    {'weld_type': 'C', 'environment': 'AIR', 'cathodic_protection': 'FREE', 'km_misalignment': 1.2},
    {'paris_C1': 3e-17, 'paris_m2': 2.5, 'primary_bending_mpa': 12.0, 'in_weld': False},
])
def test_the_engine_builds_the_same_input_as_v1s_session(values, source):
    from app.services.fatigue.fatigue_runner import FatigueRunner
    from app.services.fatigue.fatigue_service import FatigueSession

    inputs = FlawInputs(**values)
    histogram = read_histogram(source, 5000, 'A').to_engine(5000, 'A')
    row = {**inputs.model_dump(), 'primary_membrane_mpa': inputs.design_yield_mpa, 'id': 's', 'name': 'J-001'}
    session = FatigueSession.from_row(row)
    v1 = FatigueRunner()._build_input(session, histogram)
    v2 = build_input(inputs.to_engine(), histogram, 'J-001')
    for field in dataclasses.fields(v2):
        if field.name != 'histogram':
            assert getattr(v2, field.name) == getattr(v1, field.name), field.name


def test_the_histogram_reader_matches_v1s_loader(source):
    from app.services.fatigue.histogram_loader import HistogramLoader
    from engine.fatigue.types import Zone

    for zone in ('A', 'C'):
        v1 = HistogramLoader().load_histogram(zone=Zone(zone), depth_ft=5000, dataset_path=source)
        v2 = read_histogram(source, 5000, zone)
        assert v2.stress_ranges_mpa.tolist() == v1.stress_ranges_mpa.tolist()
        assert v2.cycle_counts.tolist() == v1.cycle_counts.tolist()


def test_a_missing_histogram_file_is_an_error_not_half_a_histogram(source):
    (source / 'D5' / 'Zone-1' / 'VIV' / 'VIV-Zone-1-Hist-5000ft.csv').unlink()   # v1 used the WM file alone
    with pytest.raises(HistogramUnavailable):
        read_histogram(source, 5000, 'A')
    with pytest.raises(HistogramUnavailable):
        read_histogram(source, 3000, 'C')


def test_needs_inputs_and_a_histogram(backend, source):
    flaw = backend.flaws.add('J-002')
    with pytest.raises(NoInputs):
        backend.fatigue.assess(flaw.id)
    backend.flaws.set_inputs(flaw.id, INPUTS)
    with pytest.raises(NoHistogram):
        backend.fatigue.assess(flaw.id)


def test_assess_stores_the_engines_results(backend, flaw):
    assessment = backend.fatigue.assess(flaw.id)
    assert backend.fatigue.get(assessment.id) == assessment
    assert assessment.histogram == flaw.histogram and assessment.inputs == INPUTS
    assert assessment.remaining_life_years > 0
    assert {'failure_mode', 'final_a_mm', 'final_2c_mm', 'final_Kr', 'final_Lr', 'cycles_to_failure'} <= set(
        assessment.results)
    assert 'history' not in assessment.results and 'paris_law' not in assessment.results
    assert not backend.fatigue.is_stale(assessment)


def test_a_changed_input_or_histogram_makes_it_stale(backend, flaw, source):
    assessment = backend.fatigue.assess(flaw.id)
    backend.flaws.set_inputs(flaw.id, INPUTS.model_copy(update={'initial_a_mm': 2.0}))
    assert backend.fatigue.is_stale(assessment)
    backend.flaws.set_inputs(flaw.id, INPUTS)
    assert not backend.fatigue.is_stale(assessment)
    backend.fatigue.choose_histogram(flaw.id, source, 5000, 'C')
    assert backend.fatigue.is_stale(assessment)


def test_the_histogram_is_captured_and_the_source_no_longer_matters(backend, flaw, source):
    before = backend.fatigue.assess(flaw.id)
    for path in source.rglob('*.csv'):
        path.write_text('stress,cycles\n9,9\n', encoding='utf-8')   # the source changes afterwards
    again = backend.fatigue.assess(flaw.id)
    assert again.results == before.results


def test_flaws_with_the_same_histogram_share_one_file(backend, flaw, source):
    other = backend.flaws.add('J-003')
    backend.fatigue.choose_histogram(other.id, source, 5000, 'A')
    assert backend.flaws.get(other.id).histogram.fingerprint == flaw.histogram.fingerprint
    assert len(list((backend.data_root / 'histograms').glob('*.npz'))) == 1


def test_growth_history_is_rebuilt_and_checked(backend, flaw):
    assessment = backend.fatigue.assess(flaw.id)
    history = backend.fatigue.growth_history(assessment.id)
    assert len(history['years']) == len(history['a_mm']) > 1
    assert history['a_mm'][0] == pytest.approx(INPUTS.initial_a_mm, abs=0.1)

    with sqlite3.connect(backend.db.path) as conn:   # a stored result the engine no longer gives
        conn.execute("UPDATE fatigue_assessments SET results_json = json_set(results_json, '$.final_a_mm', 99)")
    with pytest.raises(HistoryUnavailable):
        backend.fatigue.growth_history(assessment.id)


def test_a_batch_job_assesses_each_flaw_once(backend, flaw, source):
    second = backend.flaws.add('J-004')
    backend.flaws.set_inputs(second.id, INPUTS.model_copy(update={'weld_type': 'A'}))
    backend.fatigue.choose_histogram(second.id, source, 5000, 'C')
    runner = JobRunner(backend, backend.jobs.store, max_workers=2)
    job = runner.create('assess_fatigue', [flaw.id, second.id], name='fatigue batch')
    finished = runner.run(job.id)
    assert (finished.state, finished.done, finished.failed) == ('finished', 2, 0)
    first = backend.fatigue.latest(flaw.id)
    assert assess_fatigue.run(backend, job.id, flaw.id) == first.id   # an item re-run on resume makes no copy
    assert len(backend.fatigue.for_flaw(flaw.id)) == len(backend.fatigue.for_flaw(second.id)) == 1
