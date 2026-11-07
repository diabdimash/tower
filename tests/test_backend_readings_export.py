# tests/test_backend_readings_export.py
"""The Excel export: readable back by v2's own reader, coloured as the grid is, written by a job."""

import math

import numpy as np
import openpyxl
import pytest

from backend.domain.reading_view import ReadingLimits
from backend.domain.readings_edit import CellEdit, ReadingsEdit
from backend.domain.scan import ScanGrid
from backend.services import readings_export
from backend.services.readings_export import (BAND_COLOURS, EXCLUDED_COLOUR, ExportNotReady, TooWideForExcel,
                                              export_filename, write_workbook)
from backend.store.measurement_files import read_measurement_file
from backend.store.scans import ReadingsVersionNotFound
from backend.wiring import build_backend
from oklch import light_tokens

NAN = float('nan')
NOMINAL_IN = 1.0   # 25.4 mm
LIMITS = ReadingLimits(nominal_wall_in=NOMINAL_IN, minimum_real_value_mm=5.0, upper_reading_limit=1.2)


def grid():
    # 0 mm row: below 60%, 60-82%, 99.5-105%, negative; 6 mm: no reading, 0, above the limit, below min real
    return ScanGrid.build(['0', '6.5', '13'], ['0', '90', '180', '270'],
                          [[14.0, 18.0, 25.5, -1.0], [NAN, 0.0, 4.0e8, 3.0], [24.0, 24.5, 25.0, 25.3]])


@pytest.fixture
def backend(tmp_path):
    return build_backend(tmp_path / 'v2')


@pytest.fixture
def scan(backend):
    return backend.scans.add('joint 7.csv', grid())


def cell(sheet, axial: int, circ: int):
    """The cell for grid row `axial`, column `circ`: axial positions run across."""
    return sheet.cell(row=8 + circ, column=2 + axial)


def test_the_colours_are_the_grids():
    tokens = light_tokens()
    assert BAND_COLOURS == tuple(tokens[f'band-{i}'] for i in range(7))
    assert EXCLUDED_COLOUR == tokens['excluded']


def test_an_export_reads_back_as_the_same_readings(tmp_path, scan):
    path = tmp_path / 'out.xlsx'
    write_workbook(path, scan, 1, grid(), 'all', LIMITS)
    back = read_measurement_file(path.read_bytes(), 'out.xlsx')
    # Positions come back as numbers, as from any inspection workbook (the reader is v1's)
    numbers = lambda labels: [float(label) for label in labels]
    assert numbers(back.row_labels) == numbers(grid().row_labels)
    assert numbers(back.column_labels) == numbers(grid().column_labels)
    assert np.array_equal(back.readings, grid().readings, equal_nan=True)
    assert back.fingerprint == grid().fingerprint


def test_cells_are_coloured_by_band_and_excluded_ones_striped(tmp_path, scan):
    path = tmp_path / 'out.xlsx'
    write_workbook(path, scan, 2, grid(), 'all', LIMITS)
    sheet = openpyxl.load_workbook(path)['Readings']
    fill = lambda a, c: cell(sheet, a, c).fill
    assert fill(0, 0).fgColor.rgb == 'FF' + BAND_COLOURS[0][1:]     # 14 mm: below 60%
    assert fill(0, 1).fgColor.rgb == 'FF' + BAND_COLOURS[1][1:]     # 18 mm: 60-82%
    assert fill(0, 2).fgColor.rgb == 'FF' + BAND_COLOURS[5][1:]     # 25.5 mm: 99.5-105%
    for a, c in ((0, 3), (1, 2), (1, 3)):                            # negative, above the limit, below min real
        assert fill(a, c).patternType == 'lightUp' and fill(a, c).fgColor.rgb == 'FF' + EXCLUDED_COLOUR[1:]
    assert cell(sheet, 1, 0).value is None                          # no reading
    assert cell(sheet, 0, 0).number_format == '0.000'
    assert sheet['B2'].value == 'joint 7.csv' and sheet['B3'].value == '2'
    bands = openpyxl.load_workbook(path)['Bands']
    counts = {bands.cell(row=r, column=1).value: bands.cell(row=r, column=4).value for r in range(2, bands.max_row + 1)}
    assert counts['below 60%'] == 1 and counts['negative'] == 1 and counts['Total'] == 12


def test_the_valid_view_leaves_excluded_readings_blank(tmp_path, scan):
    path = tmp_path / 'out.xlsx'
    write_workbook(path, scan, 1, grid(), 'valid', LIMITS)
    sheet = openpyxl.load_workbook(path)['Readings']
    assert [cell(sheet, 0, c).value for c in range(4)] == [14.0, 18.0, 25.5, None]
    assert [cell(sheet, 1, c).value for c in range(4)] == [None, None, None, None]   # 0 is no reading: blank too
    assert 'valid readings only' in sheet['B6'].value


def test_without_a_nominal_nothing_is_banded(tmp_path, scan):
    path = tmp_path / 'out.xlsx'
    write_workbook(path, scan, 1, grid(), 'all', ReadingLimits())
    sheet = openpyxl.load_workbook(path)['Readings']
    assert cell(sheet, 0, 0).fill.patternType is None and cell(sheet, 0, 0).value == 14.0
    assert sheet['B4'].value == 'not set'


def test_a_scan_too_wide_for_a_sheet_is_refused(tmp_path, scan, backend, monkeypatch):
    monkeypatch.setattr(readings_export, 'EXCEL_MAX_COLUMNS', 3)
    with pytest.raises(TooWideForExcel):
        write_workbook(tmp_path / 'out' / 'out.xlsx', scan, 1, grid(), 'all', LIMITS)
    assert not (tmp_path / 'out').exists()
    with pytest.raises(TooWideForExcel):
        backend.readings_export.start(scan.id, 'all', LIMITS)
    assert backend.jobs.list() == []


def test_the_offered_name():
    s = lambda name: type('S', (), {'name': name})()
    assert export_filename(s('BVS-002-CK.CSV'), 3, 'all') == 'BVS-002-CK v3 readings.xlsx'
    assert export_filename(s('a/b:c'), None, 'valid') == 'a_b_c valid readings.xlsx'


def test_an_export_job_writes_the_version_asked_for(backend, scan):
    edited = backend.readings_edit.save(scan.id, ReadingsEdit(base=scan.fingerprint, cells=[
        CellEdit(row=2, col=0, value=11.0)])).scan
    started = backend.readings_export.start(scan.id, 'all', LIMITS, fingerprint=scan.fingerprint)
    assert started.state == 'working' and started.filename == 'joint 7 v1 readings.xlsx'
    with pytest.raises(ExportNotReady):
        backend.readings_export.file(started.job_id)

    backend.jobs.run(started.job_id)
    assert backend.readings_export.status(started.job_id).state == 'ready'
    path, name = backend.readings_export.file(started.job_id)
    back = read_measurement_file(path.read_bytes(), name)
    assert back.readings[2, 0] == 24.0 and back.fingerprint == scan.fingerprint   # version 1, not the edit
    assert edited.version == 2

    with pytest.raises(ReadingsVersionNotFound):
        backend.readings_export.start(scan.id, 'all', LIMITS, fingerprint='nope')


def test_a_failed_export_says_why(backend, scan):
    started = backend.readings_export.start(scan.id, 'all', LIMITS)
    backend.scans.delete(scan.id)
    backend.jobs.run(started.job_id)
    status = backend.readings_export.status(started.job_id)
    assert status.state == 'failed' and 'ScanNotFound' in status.error and '\n' not in status.error
    with pytest.raises(ExportNotReady):
        backend.readings_export.file(started.job_id)
