# tests/test_backend_flaw_export.py
"""
A flaw batch as an Excel workbook (M8 slice 9): the MATLAB original's output
sheet column for column, v1's summary, then v2's sheets, written by a job.
"""

import io

import openpyxl
import pytest
from fastapi.testclient import TestClient

from api.app import create_app
from backend.wiring import build_backend
from fatigue_source_for_tests import make_source

CRACK = {'initial_a_mm': 1.6, 'initial_2c_mm': 4.0, 'max_years': 30, 'n_increments': 4}

# The MATLAB original's output sheet, row 4, A to L (writeResults.m into a workbook laid out as
# loadJointList.m's input sheet; as found in the MATLAB-layout workbooks on the reviewing machine)
MATLAB_HEADINGS = ('Joint #', 'Weld ID', 'Flaw size', None, 'Embedment', 'Type', 'Zone',
                   'aend', '2cend', 'Nc', 'Life to Frac', 'Nc/Ntot')
# v1's own variant (app/screens/fatigue/batch/handlers.py on_export_results): the same A to K, its failure mode in L
V1_HEADINGS = ('Joint #', 'Weld ID', 'Flaw size', '', 'Embedment', 'Type', 'Zone',
               'aend', '2cend', 'Nc', 'Life to Frac', 'Failure Mode')


@pytest.fixture
def backend(tmp_path):
    return build_backend(tmp_path / 'v2')


@pytest.fixture
def launched():
    return []


@pytest.fixture
def client(backend, launched):
    app = create_app(backend)
    app.state.launch_job = launched.append
    return TestClient(app)


@pytest.fixture
def batch(client, backend, launched, tmp_path):
    folder = make_source(tmp_path / 'Brava')
    source = client.post('/api/histogram-sources', json={'name': 'Brava', 'folder': str(folder)}).json()
    batch_id = client.post('/api/flaw-batches', json={'name': 'Riser A'}).json()['id']
    ids = []
    for name in ('J-1', 'J-2', 'J-3'):
        flaw_id = client.post('/api/flaws', json={'name': name, 'batch_id': batch_id}).json()['flaw']['id']
        ids.append(flaw_id)
        if name == 'J-3':
            continue   # not ready
        client.patch(f'/api/flaws/{flaw_id}/inputs', json={'values': CRACK})
        sheet = client.put(f'/api/flaws/{flaw_id}/histogram',
                           json={'source_id': source['id'], 'water_depth_ft': 5000, 'zone': 'A'}).json()
        run = client.post(f'/api/flaws/{flaw_id}/fatigue-runs', json={
            'inputs_fingerprint': sheet['inputs_fingerprint'], 'histogram_fingerprint': sheet['flaw']['histogram']['fingerprint']}).json()
        backend.jobs.run(launched.pop())
        assert client.get(f"/api/fatigue-runs/{run['job_id']}").json()['state'] == 'done'
    client.patch(f'/api/flaws/{ids[1]}/inputs', json={'values': {'initial_a_mm': 2.0}})   # J-2 stale
    return {'id': batch_id, 'flaws': ids}


def exported(client, backend, launched, batch_id):
    started = client.post(f'/api/flaw-batches/{batch_id}/exports')
    assert started.status_code == 202
    status = started.json()
    assert status['filename'].startswith('Riser A fatigue export ') and status['filename'].endswith('.xlsx')
    backend.jobs.run(launched.pop())
    assert client.get(f"/api/exports/{status['job_id']}").json()['state'] == 'ready'
    file = client.get(f"/api/exports/{status['job_id']}/file")
    assert file.status_code == 200
    return openpyxl.load_workbook(io.BytesIO(file.content))


def test_the_output_sheet_is_the_matlab_original_s(client, backend, launched, batch):
    book = exported(client, backend, launched, batch['id'])
    assert book.sheetnames == ['Output', 'Summary', 'Flaws', 'Inputs', 'Histograms', 'Histogram bins']
    ws = book['Output']
    assert ws['B2'].value == 'BS 7910' and ws['B3'].value == 'Riser A'
    row4 = tuple(c.value for c in ws[4][:12])
    assert row4 == MATLAB_HEADINGS
    assert row4[:11] == tuple(None if h == '' else h for h in V1_HEADINGS[:11])   # v1's own A to K too
    assert (ws['M4'].value, ws['N4'].value) == ('Failure Mode', 'State')
    assert tuple(c.value for c in ws[5][:5]) == (None, None, 'a', '2c', 'p')

    answers = {r['name']: r for r in client.get(f"/api/flaw-batches/{batch['id']}/flaws").json()}
    one = client.get(f"/api/fatigue-assessments/{answers['J-1']['answer']['assessment_id']}").json()['assessment']
    r = one['results']
    j1 = [c.value for c in ws[6][:14]]
    assert j1[:7] == ['J-1', 'B', 1.6, 4, 0, 'EXT', 'A']
    # unrounded (v1 rounded to 2 and 4 places): to the 16 figures a workbook holds
    assert j1[7:11] == pytest.approx([r['final_a_mm'], r['final_2c_mm'], r['cycles_to_failure'], r['remaining_life_years']], rel=1e-15)
    assert j1[11] == pytest.approx(r['cycles_to_failure'] / one['histogram']['cycles_per_year'])           # Nc/Ntot
    assert j1[12:] == [r['failure_mode'], 'Up to date']

    j2 = [c.value for c in ws[7][:14]]
    assert j2[2] == 1.6 and j2[13] == 'Stale'          # the inputs its answer was made with, said to be stale
    j3 = [c.value for c in ws[8][:14]]
    assert j3[0] == 'J-3' and j3[7:13] == [None] * 6 and j3[13] == 'Not ready'


def test_the_offered_name_is_the_screen_s():
    from datetime import datetime
    from backend.services.flaw_batch_export import flaw_export_filename
    when = datetime(2026, 11, 9, 9, 0)
    assert flaw_export_filename('Riser A', when) == 'Riser A fatigue export 2026-11-09.xlsx'   # exportName.test.ts
    assert flaw_export_filename('  ', when) == 'flaw batch fatigue export 2026-11-09.xlsx'


def test_v1_s_summary_then_v2_s_sheets(client, backend, launched, batch):
    book = exported(client, backend, launched, batch['id'])
    summary = {r[0]: r[1] for r in book['Summary'].iter_rows(values_only=True) if r[0]}
    assert summary['Batch Name'] == 'Riser A' and summary['Total Sessions'] == 3
    assert (summary['Completed'], summary['Pending'], summary['Needs Recalc']) == (1, 1, 1)
    assert summary['Water Depth (ft)'] == '5000' and 'Brava' in summary['Histogram Path']

    flaws = list(book['Flaws'].iter_rows(min_row=2, values_only=True))
    assert [(f[0], f[1]) for f in flaws] == [('J-1', 'Up to date'), ('J-2', 'Stale'), ('J-3', 'Not ready')]
    assert flaws[1][2] == 'inputs changed: initial_a_mm' and flaws[2][3] is None

    inputs = book['Inputs']
    names = [c.value for c in inputs[1]]
    a = names.index('initial_a_mm')
    assert inputs.cell(2, a + 1).value == 'mm'
    assert inputs.cell(4, a + 1).value == 2.0                    # J-2's inputs now
    assert inputs.cell(5, 2).value == 'no inputs yet'

    hist = list(book['Histograms'].iter_rows(min_row=2, values_only=True))
    assert [(h[0], h[1], h[2], h[4], h[5]) for h in hist[:2]] == [('J-1', 'H1', 'Brava', 5000, 'A'), ('J-2', 'H1', 'Brava', 5000, 'A')]
    assert hist[0][10] == 'the same' and hist[2][1] == 'not assessed'
    bins = book['Histogram bins']
    assert bins['A1'].value == 'H1' and bins['A2'].value == 'Stress range (MPa)'
    assert sum(1 for _ in bins.iter_rows(min_row=3, max_col=1, values_only=True)) == hist[0][6]   # every bin
