# tests/test_backend_input_sheets.py
"""One input for a whole batch through a spreadsheet: written with each scan's value, read back, applied at once."""

import io

import openpyxl
import pytest
from fastapi.testclient import TestClient

from api.app import create_app
from backend.domain.bulk_inputs import EachChange, ScanValue
from backend.services.input_sheets import UnknownSheetInput
from backend.services.rejected import RejectedInputs
from backend.wiring import build_backend
from test_backend_assessments import INPUTS, synthetic_grid

KEY = 'minimum_real_value_mm'


@pytest.fixture
def backend(tmp_path):
    return build_backend(tmp_path)


@pytest.fixture
def batch(backend):
    """A batch of three scans: two with inputs (min real 3.0 and none), one without."""
    b = backend.batches.add('Field joints')
    ids = [backend.scans.add(f'JOINT-{i}.csv', synthetic_grid(rows=60, seed=i)).id for i in range(3)]
    for i in ids:
        backend.batches.add_scan(b.id, i)
    backend.scans.set_inputs(ids[0], INPUTS.model_copy(update={KEY: 3.0}))
    backend.scans.set_inputs(ids[1], INPUTS.model_copy(update={KEY: None}))
    return b.id, ids


def test_the_sheet_has_a_row_per_scan_with_its_value_now(backend, batch):
    batch_id, ids = batch
    book = openpyxl.load_workbook(io.BytesIO(backend.input_sheets.write(batch_id, KEY)))
    rows = list(book.worksheets[0].iter_rows(values_only=True))
    assert rows[0][:2] == ('Scan', 'Min real value (mm)') and rows[0][4].startswith('Scan ID')
    assert [r[0] for r in rows[1:4]] == ['JOINT-0.csv', 'JOINT-1.csv', 'JOINT-2.csv']
    assert [r[1] for r in rows[1:4]] == [3.0, None, None]
    assert [r[4] for r in rows[1:4]] == ids
    assert backend.input_sheets.filename(batch_id, KEY) == 'Field joints min real value.xlsx'


def test_a_filled_sheet_reads_back_matched_to_its_scans(backend, batch):
    batch_id, ids = batch
    book = openpyxl.load_workbook(io.BytesIO(backend.input_sheets.write(batch_id, KEY)))
    ws = book.worksheets[0]
    ws['B2'], ws['B3'], ws['B4'] = 4.5, '5,25', None   # a decimal comma; the last left blank
    ws['A3'] = 'renamed in Excel'   # the scan id still matches it
    out = io.BytesIO()
    book.save(out)
    read = backend.input_sheets.read(batch_id, KEY, out.getvalue(), 'filled.xlsx')
    assert [(v.scan_id, v.value, v.current) for v in read.values] == [(ids[0], 4.5, 3.0), (ids[1], 5.25, None)]
    assert read.blank == 1 and read.problems == [] and read.missing == []


def test_pasted_names_and_values_match_by_name_and_say_what_they_cant_use(backend, batch):
    batch_id, ids = batch
    text = 'Scan\tMin real\njoint-0\t2.5\nJOINT-2.CSV\t1.75 mm\nNOPE-9\t3\nJOINT-1.csv\tabc\n'
    read = backend.input_sheets.read(batch_id, KEY, text.encode(), 'pasted.tsv')
    assert [(v.scan_id, v.value) for v in read.values] == [(ids[0], 2.5), (ids[2], 1.75)]
    assert read.problems == ['Row 4: no scan in this batch is called "NOPE-9"', 'Row 5 (JOINT-1.csv): "abc" is not a number']
    assert read.missing == []
    headless = backend.input_sheets.read(batch_id, KEY, b'JOINT-0,2.0\n', 'pasted.csv')
    assert [v.value for v in headless.values] == [2.0] and headless.missing == ['JOINT-1.csv', 'JOINT-2.csv']


def test_each_scan_gets_its_own_value_or_none_does(backend, batch):
    _, ids = batch
    out = backend.bulk_inputs.change_each(EachChange(key=KEY, values=[ScanValue(scan_id=ids[0], value=4.0),
                                                                      ScanValue(scan_id=ids[2], value=1.5)]))
    assert out.changed == [ids[0], ids[2]]
    assert backend.scans.inputs(ids[0]).minimum_real_value_mm == 4.0
    assert backend.scans.inputs(ids[2]).minimum_real_value_mm == 1.5   # the defaults, with the value
    assert backend.scans.inputs(ids[0]).external_diameter_in == INPUTS.external_diameter_in   # nothing else changes
    with pytest.raises(RejectedInputs):
        backend.bulk_inputs.change_each(EachChange(key=KEY, values=[ScanValue(scan_id=ids[0], value=9.0),
                                                                    ScanValue(scan_id=ids[1], value=-1.0)]))
    assert backend.scans.inputs(ids[0]).minimum_real_value_mm == 4.0   # refused for one: none changed
    with pytest.raises(UnknownSheetInput):
        backend.input_sheets.write(batch[0], 'yield_capacity_psi')


def test_the_sheet_over_http(backend, batch):
    batch_id, ids = batch
    client = TestClient(create_app(backend))
    got = client.get(f'/api/batches/{batch_id}/input-sheets/{KEY}')
    assert got.status_code == 200 and got.content[:2] == b'PK'
    read = client.post(f'/api/batches/{batch_id}/input-sheets/{KEY}/read',
                       files={'file': ('pasted.tsv', b'JOINT-1\t2.0\n', 'text/tab-separated-values')})
    assert read.status_code == 200 and read.json()['values'][0]['scan_id'] == ids[1]
    change = {'key': KEY, 'values': [{'scan_id': ids[1], 'value': 2.0}]}
    preview = client.post('/api/scan-inputs/each/preview', json=change)
    assert preview.status_code == 200 and preview.json()['changed'] == [ids[1]]
    assert backend.scans.inputs(ids[1]).minimum_real_value_mm is None   # a preview saves nothing
    assert client.post('/api/scan-inputs/each', json=change).json()['changed'] == [ids[1]]
    assert backend.scans.inputs(ids[1]).minimum_real_value_mm == 2.0
    assert client.get(f'/api/batches/{batch_id}/input-sheets/nope').status_code == 422
