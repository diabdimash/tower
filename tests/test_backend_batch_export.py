# tests/test_backend_batch_export.py
"""A batch as v1's Excel workbook (M6 slice 7): v1's sheets, the stored answers with their states, written by a job."""

from datetime import datetime

import openpyxl
import pytest
from fastapi.testclient import TestClient

from api.app import create_app
from backend.domain.batch import BatchDraft
from backend.domain.readings_edit import CellEdit, ReadingsEdit
from backend.services.batch_export import (INPUT_LABELS, batch_export_filename, results, state_why,
                                           write_batch_workbook)
from backend.services.export_jobs import ExportNotFound, ExportNotReady
from backend.store.batches import BatchNotFound
from backend.domain.assessment import AssessmentInputs
from backend.wiring import build_backend
from engine.corrosion.window_stats import stats_from_inputs
from test_backend_assessments import INPUTS, synthetic_grid
from test_backend_batches import _failed_run

V1_SHEETS = ['Summary', 'Detailed Results', 'Input Parameters', 'Data Cleanliness', 'Window Summary',
             'Window Mean (mm)', 'Window Min (mm)']


@pytest.fixture
def backend(tmp_path):
    return build_backend(tmp_path / 'v2')


@pytest.fixture
def batch(backend, monkeypatch):
    """Six scans, one in each state: up to date (with the CF sensitivity study), stale, older engine, failed, not assessed, no inputs."""
    service = backend.batch_service
    b = service.create(BatchDraft(name='Brava: main tubes', description='2026 campaign'))
    ids = [backend.scans.add(f'joint {i}.csv', synthetic_grid(rows=60 + 15 * i, seed=i)).id for i in range(6)]
    service.move(b.id, ids)
    up_to_date, stale, older, failed, not_assessed, no_inputs = ids
    backend.scans.set_inputs(up_to_date, INPUTS.model_copy(update={'run_cf_sensitivity': True}))
    for scan_id in (stale, older, failed, not_assessed):
        backend.scans.set_inputs(scan_id, INPUTS)
    for scan_id in (up_to_date, stale, older, failed):
        backend.assessments.assess(scan_id)
    backend.scans.set_inputs(stale, INPUTS.model_copy(update={'corrosion_rate_lml_mm_per_yr': 0.3, 'years_service': 12}))
    with backend.db.transaction() as conn:
        conn.execute("UPDATE assessments SET engine_version = '1.0.0' WHERE scan_id = ?", (older,))
    run = _failed_run(backend, failed)
    monkeypatch.setattr(backend.batch_service, 'failures', lambda: {failed: run})
    return b, dict(zip(['up_to_date', 'stale', 'older', 'failed', 'not_assessed', 'no_inputs'], ids))


def rows_of(sheet, first_row: int):
    """Each data row from first_row down, as a list of values."""
    return [list(r) for r in sheet.iter_rows(min_row=first_row, values_only=True) if r[0] is not None]


def label_value(sheet, label: str):
    for a, b, *_ in sheet.iter_rows(values_only=True):
        if a == label:
            return b
    raise KeyError(label)


def test_the_workbook_has_v1s_sheets_with_each_scans_answer_and_state(tmp_path, backend, batch):
    b, ids = batch
    book = backend.batch_export.collect(b.id)
    path = tmp_path / 'out.xlsx'
    write_batch_workbook(path, book)
    wb = openpyxl.load_workbook(path)
    assert wb.sheetnames == V1_SHEETS

    summary = wb['Summary']
    assert label_value(summary, 'Batch Name:') == 'Brava: main tubes'
    assert label_value(summary, 'Description:') == '2026 campaign'
    assert label_value(summary, 'Engine:') == backend.engine_version
    assert [label_value(summary, f'{k}:') for k in ('Total Files', 'Up to date', 'Stale', 'Older engine', 'Failed',
                                                     'Not assessed', 'No inputs')] == [6, 1, 1, 1, 1, 1, 1]

    detail = wb['Detailed Results']
    header = [c.value for c in detail[1]]
    assert header[:20] == ['File', 'State', 'Configuration', 'Cleanliness (%)', 'Valid Cells', 'OD (in)', 'ID (in)',
                           'Thickness (in)', 'Corr Rate (mm/yr)', 'Min Real (mm)', 'Years Service', 'Start Column',
                           's (mm)', 'Collapse RL', 'Burst RL', 'CF Bottom RL', 'CF Top RL', 'CF Bottom (S)',
                           'CF Top (S)', 'Min RL']
    found = {r[0]: dict(zip(header, r)) for r in rows_of(detail, 2)}
    assert [r[0] for r in rows_of(detail, 2)] == [f'joint {i}.csv' for i in range(6)]   # the batch's order
    assert {name: r['State'] for name, r in found.items()} == {
        'joint 0.csv': 'Up to date', 'joint 1.csv': 'Stale', 'joint 2.csv': 'Older engine', 'joint 3.csv': 'Failed',
        'joint 4.csv': 'Not assessed', 'joint 5.csv': 'No inputs'}
    assert found['joint 1.csv']['Why'] == 'Inputs changed since: corrosion rate, years in service'
    assert found['joint 2.csv']['Why'] == f'Made by engine 1.0.0; this is {backend.engine_version}'
    assert found['joint 3.csv']['Why'] == 'Its last run failed: the engine refused: no windows'
    assert found['joint 0.csv']['Why'] is None and found['joint 0.csv']['Engine'] == backend.engine_version

    # the stored answers, as the table shows them: a stale one still shows, with its state
    overview = {r.scan.id: r for r in backend.batch_service.overview(b.id).rows}
    for key in ('up_to_date', 'stale', 'older', 'failed'):
        row = overview[ids[key]]
        cells = {c.check: c.remaining_life_years for c in row.checks}
        r = found[row.scan.name]
        assert (r['Collapse RL'], r['Burst RL'], r['CF Bottom RL'], r['CF Top RL']) == (
            cells['collapse'], cells['burst'], cells['cf_bottom'], cells['cf_top'])
    for name in ('joint 4.csv', 'joint 5.csv'):
        assert found[name]['Collapse RL'] is None and found[name]['Min RL'] is None
    # the inputs are the scan's current ones (the stale answer was made with 0.201)
    assert found['joint 1.csv']['Corr Rate (mm/yr)'] == 0.3 and found['joint 1.csv']['Years Service'] == 12
    assert found['joint 5.csv']['OD (in)'] is None

    # v1's Min RL counts the CF sensitivity answers
    up = overview[ids['up_to_date']]
    sens = [c.sensitivity_years for c in up.checks if c.sensitivity_years is not None]
    assert sens, 'the sensitivity study was asked for'
    lives = [c.remaining_life_years for c in up.checks if c.remaining_life_years is not None]
    assert found['joint 0.csv']['Min RL'] == min(lives + sens)
    assert found['joint 0.csv']['CF Bottom (S)'] == next(c.sensitivity_years for c in up.checks if c.check == 'cf_bottom')

    # valid readings: the batch's own counts (the quality view's)
    quality = {q.scan_id: q.summary for q in backend.batch_service.quality(b.id)}
    clean = {r[0]: r for r in rows_of(wb['Data Cleanliness'], 10)}
    q = quality[ids['up_to_date']]
    assert clean['joint 0.csv'][1:9] == [round(q.valid / q.total * 100, 2), q.total, q.excluded.no_reading,
                                         q.excluded.negative, q.excluded.above_limit, q.excluded.below_min_real,
                                         q.total - q.valid, q.valid]
    assert q.excluded.above_limit == 1   # the garbage reading
    assert found['joint 0.csv']['Valid Cells'] == q.valid


def test_the_window_sheets_are_the_engines_window_statistics(tmp_path, backend, batch):
    b, ids = batch
    path = tmp_path / 'out.xlsx'
    write_batch_workbook(path, backend.batch_export.collect(b.id))
    wb = openpyxl.load_workbook(path)

    grid = backend.scans.grid(ids['up_to_date']).readings.tolist()
    stats = stats_from_inputs(grid, backend.scans.inputs(ids['up_to_date']).model_dump())
    summary = {r[0]: r for r in rows_of(wb['Window Summary'], 11)}
    worst = min((w for w in stats.windows if w.min_mm is not None), key=lambda w: w.min_mm)
    assert summary['joint 0.csv'][1:] == [stats.window_count, round(stats.file_mean_mm, 4), round(stats.file_min_mm, 4),
                                          worst.window_num, round(worst.position_mm, 2), round(worst.min_mm, 4), 30, 15]
    assert summary['joint 5.csv'][1] == 'No inputs, so no window size to use'

    for title, metric in (('Window Mean (mm)', 'mean_mm'), ('Window Min (mm)', 'min_mm')):
        sheet = wb[title]
        names = [c.value for c in sheet[6]]
        assert names[:2] == ['Win #', 'Position (mm)'] and 'joint 5.csv' not in names
        column = names.index('joint 0.csv')
        by_position = {r[1]: r[column] for r in sheet.iter_rows(min_row=7, values_only=True)}
        for w in stats.windows:
            assert by_position[round(w.position_mm, 2)] == round(getattr(w, metric), 4)
        # longer scans have windows further along: those rows are blank for the shorter ones
        last = max(by_position)
        assert by_position[last] is None


def test_how_a_row_names_a_changed_readings_version(backend, batch):
    b, ids = batch
    scan = backend.scans.get(ids['up_to_date'])
    backend.readings_edit.save(scan.id, ReadingsEdit(base=scan.fingerprint, cells=[CellEdit(row=1, col=1, value=20.0)]))
    row = next(r for r in backend.batch_service.overview(b.id).rows if r.scan.id == scan.id)
    assert state_why(row, backend.engine_version) == 'Readings saved since (assessed on v1, now v2)'
    assert results(row)[:4] == [c.remaining_life_years for c in row.checks]


def test_every_input_has_a_name_for_a_stale_answer():
    assert set(INPUT_LABELS) <= set(AssessmentInputs.model_fields)
    shown = {'analysis_mode', 'axial_lml_col_size', 'collapse_lml_col_size', 'von_mises_lml_col_size',
             'burst_lml_col_size', 'global_no_overlap', 'lml_row_size', 'start_column', 'start_row'}   # local LML mode only
    assert set(AssessmentInputs.model_fields) - set(INPUT_LABELS) <= shown


def test_the_offered_name():
    when = datetime(2026, 11, 8, 14, 5)
    assert batch_export_filename('Brava: main tubes', when) == 'Brava_ main tubes export 2026-11-08.xlsx'
    assert batch_export_filename('///', when) == '___ export 2026-11-08.xlsx'
    assert batch_export_filename('   ', when) == 'batch export 2026-11-08.xlsx'
    assert batch_export_filename('Jöint (2)', when) == 'Jöint (2) export 2026-11-08.xlsx'


def test_an_export_job_writes_the_workbook_and_offers_it(backend):
    b = backend.batch_service.create(BatchDraft(name='Small'))
    scan = backend.scans.add('joint.csv', synthetic_grid(rows=60))
    backend.batch_service.move(b.id, [scan.id])
    backend.scans.set_inputs(scan.id, INPUTS)
    backend.assessments.assess(scan.id)

    started = backend.batch_export.start(b.id)
    assert started.state == 'working' and started.filename.startswith('Small export ')
    with pytest.raises(ExportNotReady):
        backend.exports.file(started.job_id)
    backend.jobs.run(started.job_id)
    assert backend.exports.status(started.job_id).state == 'ready'
    path, name = backend.exports.file(started.job_id)
    assert name == started.filename
    detail = openpyxl.load_workbook(path)['Detailed Results']
    assert [detail.cell(2, 1).value, detail.cell(2, 2).value] == ['joint.csv', 'Up to date']

    with pytest.raises(BatchNotFound):
        backend.batch_export.start('nope')
    assessing = backend.jobs.create('assess', [scan.id])
    with pytest.raises(ExportNotFound):
        backend.exports.status(assessing.id)   # not an export


def test_the_batch_export_over_http(backend):
    app = create_app(backend)
    client = TestClient(app)
    launched = []
    app.state.launch_job = launched.append
    b = backend.batch_service.create(BatchDraft(name='Over HTTP'))
    response = client.post(f'/api/batches/{b.id}/exports')
    assert response.status_code == 202
    status = response.json()
    assert status['state'] == 'working' and launched == [status['job_id']]
    backend.jobs.run(status['job_id'])
    download = client.get(f'/api/exports/{status["job_id"]}/file')
    assert download.status_code == 200 and 'Over%20HTTP%20export' in download.headers['content-disposition']
    assert client.post('/api/batches/nope/exports').status_code == 404


def test_one_scans_results_in_the_same_workbook(backend):
    b = backend.batch_service.create(BatchDraft(name='Campaign'))
    scan = backend.scans.add('Riser 7.CSV', synthetic_grid(rows=60))
    loose = backend.scans.add('loose.csv', synthetic_grid(rows=60, seed=3))
    backend.batch_service.move(b.id, [scan.id])
    backend.scans.set_inputs(scan.id, INPUTS)
    backend.assessments.assess(scan.id)

    started = backend.batch_export.start_scan(scan.id)
    assert started.state == 'working' and started.filename.startswith('Riser 7 results ')
    backend.jobs.run(started.job_id)
    path, name = backend.exports.file(started.job_id)
    book = openpyxl.load_workbook(path)
    assert book.sheetnames == V1_SHEETS
    summary = book['Summary']
    assert summary.cell(1, 1).value == 'Scan Export Report' and summary.cell(4, 2).value == 'Riser 7.CSV'
    detail = book['Detailed Results']
    assert [detail.cell(2, 1).value, detail.cell(2, 2).value] == ['Riser 7.CSV', 'Up to date']
    assert detail.cell(3, 1).value is None   # only this scan

    plain = backend.batch_export.start_scan(loose.id)   # a scan in no batch, never assessed
    backend.jobs.run(plain.job_id)
    detail = openpyxl.load_workbook(backend.exports.file(plain.job_id)[0])['Detailed Results']
    assert detail.cell(2, 1).value == 'loose.csv'


def test_the_scan_results_export_over_http(backend):
    app = create_app(backend)
    client = TestClient(app)
    launched = []
    app.state.launch_job = launched.append
    scan = backend.scans.add('joint.csv', synthetic_grid(rows=60))
    response = client.post(f'/api/scans/{scan.id}/result-exports')
    assert response.status_code == 202
    status = response.json()
    assert launched == [status['job_id']] and status['filename'].startswith('joint results ')
    backend.jobs.run(status['job_id'])
    assert client.get(f'/api/exports/{status["job_id"]}/file').status_code == 200
    assert client.post('/api/scans/nope/result-exports').status_code == 404


def test_the_scan_export_name():
    when = datetime(2026, 12, 11, 9, 0)
    from backend.services.batch_export import scan_export_filename
    assert scan_export_filename('AMS-114-SCAN2-BR.CSV', when) == 'AMS-114-SCAN2-BR results 2026-12-11.xlsx'
    assert scan_export_filename('Riser 7', when) == 'Riser 7 results 2026-12-11.xlsx'
    assert scan_export_filename('a/b.xlsx', when) == 'a_b results 2026-12-11.xlsx'


def test_a_cf_checks_sensitivity_answer_replaces_its_own_in_the_lowest():
    """CF bottom 8 y, with the sensitivity study 10 y: the check counts as 10 y, lower or higher."""
    from types import SimpleNamespace
    from backend.domain.batch_view import CheckCell
    from backend.domain.remaining_life import check_life
    assert check_life(8.0, 10.0) == 10.0 and check_life(12.0, 9.0) == 9.0
    assert check_life(8.0, None) == 8.0 and check_life(None, None) is None
    row = SimpleNamespace(checks=[
        CheckCell(check='collapse', ran=True, remaining_life_years=30.0),
        CheckCell(check='burst', ran=True, remaining_life_years=25.0),
        CheckCell(check='cf_bottom', ran=True, remaining_life_years=8.0, sensitivity_years=10.0),
        CheckCell(check='cf_top', ran=True, remaining_life_years=14.0),
    ])
    assert results(row) == [30.0, 25.0, 8.0, 14.0, 10.0, None, 10.0]
