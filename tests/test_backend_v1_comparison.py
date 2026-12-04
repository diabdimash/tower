# tests/test_backend_v1_comparison.py
"""Re-run with v2: each v1 result shown is compared on the inputs it was made with, and the report lists differences."""

from datetime import datetime, timezone

import pytest

from backend.domain.v1_comparison import headline_differences
from backend.domain.v1_import import V1Result, V1Scan
from backend.jobs.runner import JobRunner
from backend.wiring import build_backend
from engine import ENGINE_VERSION
from test_backend_assessments import INPUTS, synthetic_grid

FAST = INPUTS.model_copy(update={'run_cf_bottom': False, 'run_cf_top': False})
OTHER = FAST.model_copy(update={'years_service': 3.0})


def v1_result(rid, scan_id, results, inputs=FAST, shown=True, readings_changed=False):
    return V1Result(id=rid, scan_id=scan_id, kept_for='batch item', shown_by_v1=shown, made_at='2026-01-01T00:00:00',
                    readings_changed=readings_changed, v1_inputs={**inputs.model_dump(), 'c_mm': 26.2},
                    inputs=inputs, results=results)


@pytest.fixture
def setup(tmp_path):
    backend = build_backend(tmp_path)
    scan = backend.scans.add('joint-1.csv', synthetic_grid())
    backend.scans.set_inputs(scan.id, FAST)
    v2_now = backend.assessments.evaluate(scan.id, FAST)
    v2_other = backend.assessments.evaluate(scan.id, OTHER)
    wrong = {**v2_now, 'min_rl_collapse_years': v2_now['min_rl_collapse_years'] + 5}
    backend.v1_import.imports.record(
        V1Scan(scan_id=scan.id, v1_dataset_id='d1', v1_session_ids=[], v1_batch_items=['i1'],
               imported_at=datetime.now(timezone.utc), notes=[]),
        [v1_result('same', scan.id, v2_now),
         v1_result('differs', scan.id, wrong),
         v1_result('other-inputs', scan.id, v2_other, inputs=OTHER),
         v1_result('edited-since', scan.id, v2_now, readings_changed=True),
         v1_result('not-shown', scan.id, wrong, shown=False)],
        [])
    return backend, scan, v2_now


def run_compare(backend):
    job = backend.v1_comparison.start()
    return JobRunner(backend, backend.jobs.store, max_workers=1).run(job.id)


def test_each_shown_v1_result_is_compared_on_its_own_inputs(setup):
    backend, scan, v2_now = setup
    assert run_compare(backend).done == 1

    by_id = {c.v1_result_id: c for c in backend.v1_comparison.comparisons.for_engine(ENGINE_VERSION)}
    assert set(by_id) == {'same', 'differs', 'other-inputs', 'edited-since'}   # never the one v1 didn't show
    assessment = backend.assessments.latest(scan.id)
    assert by_id['same'].basis == 'current inputs' and by_id['same'].assessment_id == assessment.id
    assert not by_id['same'].differs
    assert by_id['other-inputs'].basis == 'v1 inputs' and not by_id['other-inputs'].differs
    assert by_id['edited-since'].basis == 'not compared'
    [d] = by_id['differs'].differences
    assert d.key == 'min_rl_collapse_years' and d.v1_years == d.v2_years + 5
    assert by_id['same'].v1_c_mm == 26.2 and by_id['same'].v2_c_mm > 0
    assert len(backend.assessments.for_scan(scan.id)) == 1   # v1's other inputs are not stored as an assessment


def test_the_report_lists_every_differing_check(setup, tmp_path):
    backend, _, _ = setup
    run_compare(backend)
    report = backend.v1_comparison.report()
    assert (report.v1_results, report.compared, report.identical, report.differ) == (4, 3, 2, 1)
    assert (report.on_current_inputs, report.on_v1_inputs) == (2, 1)
    assert report.not_compared == {'the readings were edited in v1 after this result': 1}
    assert report.differences_by_check == {'min_rl_collapse_years': 1}
    [row] = report.rows
    assert row['scan'] == 'joint-1.csv' and row['change_years'] == -5
    backend.v1_comparison.write_csv(report, tmp_path / 'diff.csv')
    assert (tmp_path / 'diff.csv').read_text(encoding='utf-8').count('\n') == 2


def test_running_again_reuses_the_assessment_and_comparisons(setup):
    backend, scan, _ = setup
    run_compare(backend)
    first = {c.v1_result_id: c.compared_at for c in backend.v1_comparison.comparisons.for_engine(ENGINE_VERSION)}
    run_compare(backend)
    assert len(backend.assessments.for_scan(scan.id)) == 1
    assert {c.v1_result_id: c.compared_at for c in backend.v1_comparison.comparisons.for_engine(ENGINE_VERSION)} == first


def test_headline_differences():
    v1 = {'min_rl_burst_years': 60, 'min_rl_cf_top_years': None, 'min_rl_collapse_years': 8.0}
    assert headline_differences(v1, {'min_rl_burst_years': 60.0, 'min_rl_collapse_years': 8.0 + 1e-9}) == []
    [d] = headline_differences(v1, {'min_rl_burst_years': 60, 'min_rl_collapse_years': 8.0,
                                    'min_rl_cf_top_years': 4.0})
    assert d.key == 'min_rl_cf_top_years' and d.v1_years is None and d.v2_years == 4.0   # only v2 ran it
