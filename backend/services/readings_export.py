# backend/services/readings_export.py
"""
A scan's readings as an Excel workbook, coloured by thickness band as the
grid shows them (one set of bands, engine/corrosion/bands.py).

The Readings sheet is in the standard Excel measurement layout, so v2's own
reader (backend/store/measurement_files.py) reads an export back to the same
readings: six rows saying what was exported, then a header row of axial
positions with one row per circumferential position below it. A Bands sheet
lists each band's range and count.

Exports are written by a job (backend/jobs/export_readings.py), off the
screen's thread, into the data folder's exports/ folder.
"""

import os
import time
import uuid
from pathlib import Path
from typing import Dict, Literal, Optional, Tuple

import numpy as np
import xlsxwriter
from pydantic import BaseModel, ConfigDict

from backend.domain.reading_view import ReadingLimits
from backend.domain.scan import Scan, ScanGrid
from backend.store.scans import ReadingsVersionNotFound, ScanStore
from engine.corrosion.bands import BANDS, CLASS_NAMES, FIRST_BAND, NO_READING, VALID_UNBANDED, band_ranges_mm, classify
from engine.corrosion.cleanliness import reading_limits

EXPORT_JOB = 'export_readings'
KEEP_EXPORTS_SECONDS = 24 * 3600   # a written workbook is there to be downloaded, not kept

ExportView = Literal['all', 'valid']   # every reading, or only those an assessment uses (excluded left blank)

EXCEL_MAX_COLUMNS = 16_384
PREAMBLE_ROWS = 6     # as measurement_files.EXCEL_PREAMBLE_ROWS
CORNER = 'Position'
READING_FORMAT = '0.000'

# The light theme's --band-0..6 and --excluded (frontend/src/index.css) as hex; a test keeps them equal
BAND_COLOURS = ('#FFAAA7', '#FFBE96', '#FFD384', '#FAEA89', '#D2F399', '#AEF1BB', '#A2E9CF')
EXCLUDED_COLOUR = '#DEDEE0'
EXCLUDED_PATTERN = 14  # Excel's 'light up' diagonal stripes, like the grid's


class ExportRequest(BaseModel):
    """What to export: which readings version, which view, against which limits."""
    model_config = ConfigDict(frozen=True, extra='forbid')

    fingerprint: str
    view: ExportView
    limits: ReadingLimits


class ExportStatus(BaseModel):
    model_config = ConfigDict(frozen=True)

    job_id: str
    state: Literal['working', 'ready', 'failed']
    filename: str                 # the name the workbook is offered under
    error: Optional[str] = None   # why it failed


class TooWideForExcel(Exception):
    """The scan has more axial positions than an Excel sheet has columns."""


class ExportNotFound(KeyError):
    pass


class ExportNotReady(Exception):
    """The workbook is still being written, or writing it failed."""


class ReadingsExportService:
    def __init__(self, scans: ScanStore, jobs, folder: Path):
        self.scans = scans
        self.jobs = jobs
        self.folder = Path(folder)

    def start(self, scan_id: str, view: ExportView, limits: ReadingLimits,
              fingerprint: Optional[str] = None) -> ExportStatus:
        """
        Queue writing the workbook of one readings version (default: the
        current one) as a job; the caller runs the job. Poll status().
        """
        scan = self.scans.get(scan_id)
        fingerprint = fingerprint or scan.fingerprint
        version = self.scans.version_numbers(scan_id).get(fingerprint)
        if version is None:
            raise ReadingsVersionNotFound(f'{scan_id} has no saved readings {fingerprint}')
        if scan.n_rows + 1 > EXCEL_MAX_COLUMNS:
            raise TooWideForExcel(f'{scan.n_rows} axial positions; an Excel sheet has room for '
                                  f'{EXCEL_MAX_COLUMNS - 1}')
        self._prune()
        request = ExportRequest(fingerprint=fingerprint, view=view, limits=limits)
        job = self.jobs.create(EXPORT_JOB, [scan_id], name=export_filename(scan, version, view),
                               params=request.model_dump())
        return self.status(job.id)

    def status(self, job_id: str) -> ExportStatus:
        job = self.jobs.get(job_id)
        if job.kind != EXPORT_JOB:
            raise ExportNotFound(job_id)
        item = self.jobs.items(job_id)[0]
        if item.state == 'done':
            return ExportStatus(job_id=job_id, state='ready', filename=job.name)
        if item.state == 'pending' and job.state != 'cancelled':
            return ExportStatus(job_id=job_id, state='working', filename=job.name)
        error = (item.error or 'cancelled').splitlines()[0]   # the message, not the traceback
        return ExportStatus(job_id=job_id, state='failed', filename=job.name, error=error)

    def file(self, job_id: str) -> Tuple[Path, str]:
        """The written workbook and the name to offer it under."""
        status = self.status(job_id)
        path = self._path(job_id)
        if status.state != 'ready' or not path.exists():
            raise ExportNotReady(status.error or f'{status.filename} is still being written')
        return path, status.filename

    def write(self, job_id: str, scan_id: str) -> str:
        """The job's task: write the workbook (once; a rerun finds it written)."""
        path = self._path(job_id)
        if not path.exists():
            request = ExportRequest(**self.jobs.store.params(job_id))
            scan = self.scans.get(scan_id)
            grid = self.scans.grid(scan_id, request.fingerprint)
            version = self.scans.version_numbers(scan_id).get(request.fingerprint)
            write_workbook(path, scan, version, grid, request.view, request.limits)
        return path.name

    def _path(self, job_id: str) -> Path:
        return self.folder / f'{job_id}.xlsx'

    def _prune(self) -> None:
        if not self.folder.exists():
            return
        cutoff = time.time() - KEEP_EXPORTS_SECONDS
        for path in self.folder.glob('*.xlsx'):
            try:
                if path.stat().st_mtime < cutoff:
                    path.unlink()
            except OSError:
                pass   # being downloaded right now; next time


def export_filename(scan: Scan, version: Optional[int], view: ExportView) -> str:
    """The name the workbook is offered under."""
    stem = scan.name.rsplit('.', 1)[0] if scan.name.lower().endswith(('.csv', '.xlsx', '.xls')) else scan.name
    safe = ''.join(ch if ch.isalnum() or ch in ' -_.()' else '_' for ch in stem).strip() or 'scan'
    suffix = f' v{version}' if version else ''
    return f'{safe}{suffix} {"valid readings" if view == "valid" else "readings"}.xlsx'


def write_workbook(path: Path, scan: Scan, version: Optional[int], grid: ScanGrid, view: ExportView,
                   limits: ReadingLimits) -> None:
    """Write the workbook to path, atomically: a reader never sees half a file."""
    n_rows, n_cols = grid.shape
    if n_rows + 1 > EXCEL_MAX_COLUMNS:
        raise TooWideForExcel(f'{n_rows} axial positions; an Excel sheet has room for {EXCEL_MAX_COLUMNS - 1}')
    engine_limits = reading_limits(limits.model_dump())   # exactly as the grid view classes them
    nominal_mm = engine_limits['nominal_mm']
    classes = classify(grid.readings, **engine_limits)

    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f'{path.name}.{uuid.uuid4().hex[:8]}.tmp')
    book = xlsxwriter.Workbook(str(tmp), {'constant_memory': True, 'nan_inf_to_errors': False})
    try:
        formats = _formats(book)
        bold = book.add_format({'bold': True})
        sheet = book.add_worksheet('Readings')
        preamble = [
            ('Tower readings export', None),
            ('Scan', scan.name),
            ('Readings version', f'{version}' if version else '-'),
            ('Nominal wall', f'{limits.nominal_wall_in:g} in ({nominal_mm:.3f} mm)' if nominal_mm else 'not set'),
            ('Reading limits', _limits_text(limits)),
            ('Readings shown', 'valid readings only; excluded readings left blank' if view == 'valid'
             else 'all; excluded readings striped grey'),
        ]
        for r, (label, value) in enumerate(preamble):
            sheet.write_string(r, 0, label, bold)
            if value is not None:
                sheet.write_string(r, 1, value)
        assert len(preamble) == PREAMBLE_ROWS

        # Header row: axial positions across; then one row per circumferential position
        sheet.write_string(PREAMBLE_ROWS, 0, CORNER, bold)
        for i, label in enumerate(grid.row_labels):
            _write_label(sheet, PREAMBLE_ROWS, 1 + i, label, bold)
        readings, codes = grid.readings.T, classes.codes.T
        for j, label in enumerate(grid.column_labels):
            r = PREAMBLE_ROWS + 1 + j
            _write_label(sheet, r, 0, label, bold)
            for i in range(n_rows):
                value, code = readings[j, i], int(codes[j, i])
                if np.isnan(value) or (view == 'valid' and code < VALID_UNBANDED):
                    continue
                sheet.write_number(r, 1 + i, float(value), formats[code])
        sheet.freeze_panes(PREAMBLE_ROWS + 1, 1)
        sheet.set_column(0, 0, 12)

        _bands_sheet(book, bold, formats, classes, nominal_mm)
        book.close()
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def _write_label(sheet, row: int, col: int, label: str, style) -> None:
    """A position as a number when it is one (as in an inspection's own workbook), else as text."""
    try:
        number = float(label)
    except ValueError:
        number = None
    if number is not None and np.isfinite(number):
        sheet.write_number(row, col, number, style)
    else:
        sheet.write_string(row, col, label, style)


def _formats(book) -> Dict[int, object]:
    """A cell format per class code."""
    plain = book.add_format({'num_format': READING_FORMAT})
    excluded = book.add_format({'num_format': READING_FORMAT, 'pattern': EXCLUDED_PATTERN,
                                'fg_color': EXCLUDED_COLOUR, 'bg_color': '#FFFFFF'})
    formats: Dict[int, object] = {code: plain for code in CLASS_NAMES}
    for code in CLASS_NAMES:
        if NO_READING < code < VALID_UNBANDED:
            formats[code] = excluded
    for i, colour in enumerate(BAND_COLOURS):
        formats[FIRST_BAND + i] = book.add_format({'num_format': READING_FORMAT, 'bg_color': colour})
    return formats


def _bands_sheet(book, bold, formats, classes, nominal_mm: Optional[float]) -> None:
    sheet = book.add_worksheet('Bands')
    for c, title in enumerate(('Band', 'From (mm)', 'To (mm)', 'Readings')):
        sheet.write_string(0, c, title, bold)
    ranges = band_ranges_mm(nominal_mm) if nominal_mm else [(None, None)] * len(BANDS)
    row = 1
    for i, (band, (low, high)) in enumerate(zip(BANDS, ranges)):
        sheet.write_string(row, 0, band.name, formats[FIRST_BAND + i])
        if low is not None:
            sheet.write_number(row, 1, low, formats[VALID_UNBANDED])
            sheet.write_number(row, 2, high, formats[VALID_UNBANDED])
        sheet.write_number(row, 3, classes.counts.get(FIRST_BAND + i, 0))
        row += 1
    for code in sorted(CLASS_NAMES):
        if code < FIRST_BAND:
            sheet.write_string(row, 0, CLASS_NAMES[code], formats[code] if code != NO_READING else None)
            sheet.write_number(row, 3, classes.counts.get(code, 0))
            row += 1
    sheet.write_string(row, 0, 'Total', bold)
    sheet.write_number(row, 3, classes.total, bold)
    if nominal_mm is None:
        sheet.write_string(row + 2, 0, 'No nominal wall thickness, so no readings are banded.')
    sheet.set_column(0, 0, 30)
    sheet.set_column(1, 3, 12)


def _limits_text(limits: ReadingLimits) -> str:
    parts = []
    if limits.minimum_real_value_mm:
        parts.append(f'min real value {limits.minimum_real_value_mm:g} mm')
    parts.append(f'upper reading limit {limits.upper_reading_limit:g} x nominal'
                 if limits.upper_reading_limit else 'no upper reading limit')
    return '; '.join(parts)
