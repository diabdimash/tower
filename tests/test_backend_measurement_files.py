# tests/test_backend_measurement_files.py
"""v2 reads measurement files exactly as v1's parser did, on every layout, and says why when it can't."""

import io

import numpy as np
import pytest
from openpyxl import Workbook

from backend.domain.scan import ScanGrid
from backend.store.measurement_files import UnreadableFile, read_measurement_file
from test_ingest import csv_bytes, daq_xlsx, standard_xlsx


def v1_grid(content, filename):
    from app.utils.grid_parser import parse_measurement_file
    frame = parse_measurement_file(content, filename)
    return ScanGrid.build(frame.iloc[:, 0], frame.columns[1:], frame.iloc[:, 1:].to_numpy(dtype=float))


def messy_csv():
    """Text in readings, a blank and a repeated header, an empty row and column, an Average column."""
    lines = [f'preamble,{i}' for i in range(7)]
    lines.append('Position,A,,A,Average,B,')
    lines.append('0 mm,24.1,24.2,bad,24.0,,')
    lines.append('6 mm,,,,,,')
    lines.append('12 mm,23.9,-1,25.0,24.1,,')
    return ('\n'.join(lines) + '\n').encode()


def blank_headers_xlsx():
    wb = Workbook()
    ws = wb.active
    for r in range(1, 7):
        ws.cell(r, 1, f'meta{r}')
    for j, header in enumerate(['0 mm', None, '12 mm', '0 mm']):
        ws.cell(7, 2 + j, header)
    for i in range(5):
        ws.cell(8 + i, 1, f'R{i}')
        for j in range(4):
            ws.cell(8 + i, 2 + j, 20 + i + j / 10 if (i + j) % 3 else 'n/a')
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def daq_whole_number_positions():
    """Axial positions read as 4.0, 8, 12.0, ...: numeric columns come back as floats, mixed ones keep integers."""
    from openpyxl import load_workbook
    wb = load_workbook(io.BytesIO(daq_xlsx(8, 6, legend_rows=20)))
    ws = wb.active
    for j in range(6):
        if j % 2:   # as in the real exports: these columns also hold text, so pandas keeps 8 an integer
            ws.cell(5, 5 + j, f'note {j}')
        ws.cell(22, 5 + j, 4 * (j + 1))
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


CASES = {
    'csv': (csv_bytes(12, 9), 'a.csv'),
    'csv messy': (messy_csv(), 'messy.csv'),
    'standard xlsx': (standard_xlsx(10, 64), 'b.xlsx'),
    'standard xlsx blank headers': (blank_headers_xlsx(), 'blank.xlsx'),
    'daq': (daq_xlsx(64, 40), 'daq.xlsx'),
    'daq whole-number positions': (daq_whole_number_positions(), 'daq3.xlsx'),
    'daq shifted, dropouts, no average': (daq_xlsx(30, 25, average_row=False, marker_row=30, marker_col=5,
                                                   gap_every=7), 'daq2.xlsx'),
}


@pytest.mark.parametrize('case', sorted(CASES))
def test_reads_every_layout_as_v1_did(case):
    content, filename = CASES[case]
    v1, v2 = v1_grid(content, filename), read_measurement_file(content, filename)
    assert v2.row_labels == v1.row_labels and v2.column_labels == v1.column_labels
    np.testing.assert_array_equal(v2.readings, v1.readings)
    assert v2.fingerprint == v1.fingerprint


def test_a_daq_export_is_turned_to_axial_rows_without_its_legend_or_average():
    grid = read_measurement_file(daq_xlsx(64, 40), 'daq.xlsx')
    assert grid.shape == (40, 64)
    assert grid.row_labels[0] == '6.0' and grid.column_labels[0] == '24.9'
    assert not np.any(grid.readings == 99.0)   # the Average row


def test_messy_values_become_missing_readings_and_headers_unique():
    grid = read_measurement_file(messy_csv(), 'messy.csv')
    assert grid.row_labels == ('0 mm', '12 mm')   # the empty row is dropped
    assert grid.column_labels == ('A', 'Nan1', 'A_1')   # Average and the empty columns are dropped
    assert np.isnan(grid.readings[0, 2]) and grid.readings[1, 1] == -1   # text is no reading; -1 kept raw


@pytest.mark.parametrize('content, filename, why', [
    (b'x', 'scan.txt', 'not a .csv'),
    (b'not a workbook', 'scan.xlsx', 'could not be read'),
    (('\n' * 8 + 'Position,a,b\nr1,,\n').encode(), 'empty.csv', 'no readings found'),
])
def test_an_unreadable_file_says_why(content, filename, why):
    with pytest.raises(UnreadableFile, match=why):
        read_measurement_file(content, filename)
