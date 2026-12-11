# backend/services/batch_export.py
"""
A batch as an Excel workbook: v1's sheets with v1's content,
so a client's reports look as they always have - Summary, Detailed Results,
Input Parameters, Data Cleanliness, Window Summary, and each scan's window
mean and minimum thickness by axial position.

Nothing is assessed to write it. The answers are each scan's newest stored
assessment, exactly as the batch table shows them, and each row says when
that answer is stale, by an older engine, failed since or missing (v1 left
results out unless a scan was "complete", and editing anything made it
"pending"). Inputs, valid readings and window thickness are the scan's
current ones, as the table's other views show them; window statistics and
valid-reading counts are the engine's own code (v1's, ported), not a second
version.

Written by a job (backend/jobs/export_batch.py) into the data folder's
exports/ folder, so the screen is never held up; v1 wrote it on the screen's
thread straight into Downloads.
"""

import os
import uuid
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Callable, Dict, List, Optional

import xlsxwriter

from backend.domain.batch import Batch
from backend.domain.batch_run import BatchRun
from backend.domain.batch_view import BatchOverview, BatchRow, CheckCell, ScanState
from backend.domain.preset import Preset
from backend.domain.reading_view import ReadingSummary
from backend.domain.remaining_life import REMAINING_LIFE_LIMITS, check_life
from backend.services.batches import summarise
from backend.services.export_jobs import ExportJobs, ExportStatus, safe_filename
from backend.store.presets import PresetNotFound
from engine import ENGINE_VERSION
from engine.corrosion.window_stats import FileWindowStats, stats_from_inputs

BATCH_EXPORT_JOB = 'export_batch'
SCAN_EXPORT_JOB = 'export_scan_results'   # one scan's answer in the same workbook, as a batch of one

POSITION_DP = 3   # positions are compared at this precision when lining scans up (as v1)

STATE_TEXT: Dict[ScanState, str] = {
    'up_to_date': 'Up to date', 'stale': 'Stale', 'older_engine': 'Older engine', 'failed': 'Failed',
    'not_assessed': 'Not assessed', 'no_inputs': 'No inputs',
}

# How the inputs are named when a stale answer says which changed (as the inputs screen names them)
INPUT_LABELS = {
    'pipe_type': 'pipe type', 'external_diameter_in': 'external diameter', 'internal_diameter_in': 'internal diameter',
    'nominal_wall_in': 'nominal wall thickness', 'loss_mm': 'loss',
    'corrosion_rate_lml_mm_per_yr': 'corrosion rate', 'years_service': 'years in service',
    'internal_design_pressure_psi': 'internal design pressure', 'allowable_stress_psi': 'allowable stress',
    'yield_capacity_psi': 'yield capacity', 'rsfa': 'RSFa', 'weld_efficiency_ec': 'weld efficiency',
    'collapse_pressure_psi': 'collapse pressure', 's_mm': 'axial spacing (s)',
    'axial_tension_kips': 'axial tension', 'bending_mx_ft_kips': 'bending moment Mx',
    'bending_my_ft_kips': 'bending moment My', 'groove_angle_deg': 'groove angle',
    'von_mises_top_tension_kips': 'von Mises top tension', 'von_mises_top_bending_ft_kips': 'von Mises top bending',
    'von_mises_top_pressure_psi': 'von Mises top pressure',
    'von_mises_bottom_tension_kips': 'von Mises bottom tension',
    'von_mises_bottom_bending_ft_kips': 'von Mises bottom bending',
    'von_mises_bottom_pressure_psi': 'von Mises bottom pressure',
    'top_internal_pressure_psi': 'top internal pressure', 'internal_mud_ppg': 'internal mud weight',
    'water_depth_ft': 'water depth', 'global_window_points': 'window length',
    'global_window_step_points': 'window step', 'global_start_col_points': 'readings skipped at the start',
    'minimum_real_value_mm': 'Min Real Value', 'upper_reading_limit': 'Upper Reading Limit',
    'run_collapse': 'collapse check', 'run_burst': 'burst check', 'run_cf_bottom': 'CF bottom check',
    'run_cf_top': 'CF top check', 'run_cf_sensitivity': 'CF sensitivity',
}

Report = Callable[[float, str], None]


@dataclass(frozen=True)
class ScanEntry:
    """One scan's row in every sheet."""
    row: BatchRow
    quality: Optional[ReadingSummary]
    windows: Optional[FileWindowStats]   # None without inputs: no window geometry to use
    preset: Optional[Preset]


@dataclass(frozen=True)
class BatchWorkbook:
    overview: BatchOverview
    scans: List[ScanEntry]
    written_at: datetime                 # local time
    run: Optional[BatchRun]              # a batch run going (queued or running) as it was written
    one_scan: bool = False               # one scan's export: its summary names the scan, not a batch


class BatchExportService:
    def __init__(self, batch_service, batch_runs, scans, presets, jobs, files: ExportJobs):
        self.batch_service = batch_service
        self.batch_runs = batch_runs
        self.scans = scans
        self.presets = presets
        self.jobs = jobs
        self.files = files

    def start(self, batch_id: str) -> ExportStatus:
        """Queue writing the batch's workbook as a job; the caller runs the job. Poll its status at exports."""
        batch = self.batch_service.batches.get(batch_id)
        self.files.prune()
        job = self.jobs.create(BATCH_EXPORT_JOB, [batch_id], name=batch_export_filename(batch.name, datetime.now()),
                               params={'batch_id': batch_id})
        return self.files.status(job.id)

    def size(self, batch_id: str) -> int:
        """Readings held at once: scans are read one at a time."""
        return max((s.n_rows * s.n_cols for s in self.batch_service.scans_of(batch_id)), default=0)

    def write(self, job_id: str, batch_id: str, report: Report = lambda fraction, stage: None) -> str:
        """The job's task: write the workbook (once; a rerun finds it written)."""
        path = self.files.path(job_id)
        if not path.exists():
            write_batch_workbook(path, self.collect(batch_id, report))
        return path.name

    # ---- one scan, in the same workbook ----------------------------------------------
    def start_scan(self, scan_id: str) -> ExportStatus:
        """Queue writing one scan's results workbook as a job; the caller runs the job."""
        scan = self.scans.get(scan_id)
        self.files.prune()
        job = self.jobs.create(SCAN_EXPORT_JOB, [scan_id], name=scan_export_filename(scan.name, datetime.now()),
                               params={'scan_id': scan_id})
        return self.files.status(job.id)

    def size_scan(self, scan_id: str) -> int:
        scan = self.scans.get(scan_id)
        return scan.n_rows * scan.n_cols

    def write_scan(self, job_id: str, scan_id: str, report: Report = lambda fraction, stage: None) -> str:
        path = self.files.path(job_id)
        if not path.exists():
            write_batch_workbook(path, self.collect_scan(scan_id, report))
        return path.name

    def collect_scan(self, scan_id: str, report: Report = lambda fraction, stage: None) -> BatchWorkbook:
        """The workbook for one scan: the batch export's sheets with its one row."""
        scan = self.scans.get(scan_id)
        rows = self.batch_service.rows([scan_id])
        itself = Batch(id=scan.batch_id or '', name=scan.name, created_at=scan.created_at, n_scans=1)
        overview = BatchOverview(batch=itself, engine_version_now=ENGINE_VERSION, limits=REMAINING_LIFE_LIMITS,
                                 rows=rows, summary=summarise(rows))
        report(0.0, 'Reading the valid readings')
        quality = {q.scan_id: q.summary for q in self.batch_service.quality_of([scan_id])}
        return self._collect(overview, quality, None, report, one_scan=True)

    def collect(self, batch_id: str, report: Report = lambda fraction, stage: None) -> BatchWorkbook:
        """Everything the workbook says, read from the store; nothing is assessed."""
        overview = self.batch_service.overview(batch_id)
        report(0.0, 'Reading the valid readings')
        quality = {q.scan_id: q.summary for q in self.batch_service.quality(batch_id)}
        run = self.batch_runs.latest(batch_id)
        going = run if run is not None and run.state in ('queued', 'running') else None
        return self._collect(overview, quality, going, report)

    def _collect(self, overview: BatchOverview, quality: Dict[str, ReadingSummary], going: Optional[BatchRun],
                 report: Report, one_scan: bool = False) -> BatchWorkbook:
        presets: Dict[str, Optional[Preset]] = {}
        entries = []
        n = len(overview.rows)
        for i, row in enumerate(overview.rows):
            report(i / max(n, 1), f'Scan {i + 1} of {n}')
            windows = None
            if row.inputs is not None:
                grid = self.scans.grid(row.scan.id).readings.tolist()   # as v1 gave it: lists, NaN for no reading
                windows = stats_from_inputs(grid, row.inputs.model_dump())
            entries.append(ScanEntry(row=row, quality=quality.get(row.scan.id), windows=windows,
                                     preset=self._preset(row, presets)))
        report(1.0, 'Writing the workbook')
        return BatchWorkbook(overview=overview, scans=entries, written_at=datetime.now(), run=going, one_scan=one_scan)

    def _preset(self, row: BatchRow, seen: Dict[str, Optional[Preset]]) -> Optional[Preset]:
        if row.preset is None:
            return None
        if row.preset.id not in seen:
            try:
                seen[row.preset.id] = self.presets.get(row.preset.id)
            except PresetNotFound:
                seen[row.preset.id] = None
        return seen[row.preset.id]


def batch_export_filename(batch_name: str, when: datetime) -> str:
    """The name the workbook is offered under (frontend/src/screens/batches/exportName.ts says the same)."""
    return f'{safe_filename(batch_name, "batch")} export {when:%Y-%m-%d}.xlsx'


def scan_export_filename(scan_name: str, when: datetime) -> str:
    """One scan's: its name without the measurement file's extension, then 'results' (exportName.ts too)."""
    stem = scan_name[:-len(ext)] if (ext := os.path.splitext(scan_name)[1]).lower() in ('.csv', '.xlsx', '.xls') else scan_name
    return f'{safe_filename(stem, "scan")} results {when:%Y-%m-%d}.xlsx'


# ---- what each row says -------------------------------------------------------

def configuration(entry: ScanEntry) -> str:
    """v1's Configuration: the preset the inputs were filled from, '[Modified]' when changed since, else Custom."""
    if entry.row.inputs is None:
        return 'No inputs'
    if entry.row.preset is None:
        return 'Custom'
    return f'{entry.row.preset.name} [Modified]' if entry.row.changed_from_preset else entry.row.preset.name


def state_why(row: BatchRow, engine_now: str) -> str:
    """Why a scan's answer is what it is (as the batch table's tooltip says it)."""
    if row.state == 'failed':
        return f'Its last run failed: {row.failure or "no reason given"}'
    if row.state == 'no_inputs':
        return 'No inputs set yet'
    if row.state == 'not_assessed':
        return 'Never assessed'
    if row.state == 'older_engine':
        return f'Made by engine {row.assessment.engine_version if row.assessment else "?"}; this is {engine_now}'
    if row.state != 'stale':
        return ''
    parts = []
    a = row.assessment
    if a is not None and a.readings_changed:
        parts.append(f'readings saved since (assessed on v{a.readings_version or "?"}, now v{row.scan.version})')
    if row.inputs_cleared:
        parts.append('inputs cleared since')
    elif row.changed_inputs:
        parts.append('inputs changed since: ' + ', '.join(INPUT_LABELS.get(k, k) for k in row.changed_inputs))
    text = '; '.join(parts)
    return text[:1].upper() + text[1:]


def results(row: BatchRow) -> List[Optional[float]]:
    """v1's result columns: Collapse, Burst, CF Bottom, CF Top, CF Bottom (S), CF Top (S), Min RL."""
    cells: Dict[str, CheckCell] = {c.check: c for c in row.checks}
    life = lambda check: cells[check].remaining_life_years if check in cells and cells[check].ran else None
    sens = lambda check: cells[check].sensitivity_years if check in cells and cells[check].ran else None
    values = [life('collapse'), life('burst'), life('cf_bottom'), life('cf_top'), sens('cf_bottom'), sens('cf_top')]
    answers = [life('collapse'), life('burst'), check_life(life('cf_bottom'), sens('cf_bottom')),
               check_life(life('cf_top'), sens('cf_top'))]
    present = [v for v in answers if v is not None]
    return values + [min(present) if present else None]   # a CF check's sensitivity answer replaces its own


def cleanliness_pct(q: ReadingSummary) -> Optional[float]:
    """v1's final cleanliness: the share of valid readings, to 2 dp."""
    return round(q.valid / q.total * 100, 2) if q.total else None


# ---- the workbook -------------------------------------------------------------

THIN = 1
BLUE, GREEN_HEAD, PURPLE, TEAL = '#4472C4', '#70AD47', '#9B59B6', '#16A085'
TITLE_COLOUR = '#1F4E78'
GOOD = {'bg_color': '#C6EFCE', 'font_color': '#006100'}
WARN = {'bg_color': '#FFEB9C', 'font_color': '#9C5700'}
BAD = {'bg_color': '#FFC7CE', 'font_color': '#9C0006'}
WORST = {'bg_color': '#FF6B6B', 'font_color': '#FFFFFF'}
NONE = {'bg_color': '#EDEDED', 'font_color': '#595959'}
STATE_STYLE: Dict[ScanState, dict] = {
    'up_to_date': GOOD, 'stale': WARN, 'older_engine': WARN, 'failed': BAD, 'not_assessed': NONE, 'no_inputs': NONE,
}
NOT_CURRENT = {'font_color': '#808080', 'italic': True}   # an answer that no longer describes the scan


class _Styles:
    """xlsxwriter formats, made once per combination."""

    def __init__(self, book):
        self.book = book
        self._made: Dict[tuple, object] = {}

    def __call__(self, **props):
        key = tuple(sorted(props.items()))
        if key not in self._made:
            self._made[key] = self.book.add_format(props)
        return self._made[key]

    def header(self, colour: str, **extra):
        return self(bold=True, font_color='#FFFFFF', bg_color=colour, align='center', valign='vcenter',
                    text_wrap=True, **extra)


def write_batch_workbook(path: Path, book: BatchWorkbook) -> None:
    """Write the workbook to path, atomically: a reader never sees half a file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f'{path.name}.{uuid.uuid4().hex[:8]}.tmp')
    workbook = xlsxwriter.Workbook(str(tmp), {'nan_inf_to_errors': False})
    try:
        styles = _Styles(workbook)
        _summary_sheet(workbook.add_worksheet('Summary'), styles, book)
        _results_sheet(workbook.add_worksheet('Detailed Results'), styles, book)
        _inputs_sheet(workbook.add_worksheet('Input Parameters'), styles, book)
        _cleanliness_sheet(workbook.add_worksheet('Data Cleanliness'), styles, book)
        _window_summary_sheet(workbook.add_worksheet('Window Summary'), styles, book)
        _window_matrix_sheet(workbook.add_worksheet('Window Mean (mm)'), styles, book, 'mean')
        _window_matrix_sheet(workbook.add_worksheet('Window Min (mm)'), styles, book, 'min')
        workbook.close()
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def _local(when: datetime) -> str:
    return (when.astimezone() if when.tzinfo else when).strftime('%Y-%m-%d %H:%M:%S')


def _put(sheet, r: int, c: int, value, style=None) -> None:
    """A value as its own kind of cell; None leaves the cell empty (with its style, if any)."""
    if value is None:
        if style is not None:
            sheet.write_blank(r, c, None, style)
    elif isinstance(value, bool):
        sheet.write_string(r, c, 'Yes' if value else 'No', style)
    elif isinstance(value, (int, float)):
        sheet.write_number(r, c, value, style)
    else:
        sheet.write_string(r, c, str(value), style)


def _cleanliness_style(styles: _Styles, pct: float, four_levels: bool, **extra):
    if pct >= 90:
        level = GOOD
    elif pct >= 70:
        level = WARN
    elif pct >= 50 or not four_levels:
        level = BAD
    else:
        level = WORST
    return styles(bold=True, num_format='0.0', align='center', **level, **extra)


def _summary_sheet(ws, styles: _Styles, book: BatchWorkbook) -> None:
    o = book.overview
    s = o.summary
    what = 'Scan' if book.one_scan else 'Batch'
    ws.merge_range(0, 0, 0, 3, f'{what} Export Report', styles(bold=True, font_size=16, font_color=TITLE_COLOUR))
    ws.write_string(2, 0, f'{what} Information', styles(bold=True, font_size=12))
    lowest = (f'{s.lowest.remaining_life_years:.1f} years ({s.lowest.name})' if s.lowest else '-')
    info = [
        (f'{what} Name:', o.batch.name),
        ('Description:', o.batch.description or ''),
        ('Created:', _local(o.batch.created_at)),
        ('Written:', book.written_at.strftime('%Y-%m-%d %H:%M:%S')),
        ('Engine:', o.engine_version_now),
        ('Total Files:', s.scans),
        ('Up to date:', s.scans - s.stale - s.older_engine - s.failed - s.not_assessed - s.no_inputs),
        ('Stale:', s.stale),
        ('Older engine:', s.older_engine),
        ('Failed:', s.failed),
        ('Not assessed:', s.not_assessed),
        ('No inputs:', s.no_inputs),
        (f'Below {o.limits.red_below:g} years:', s.red),
        (f'{o.limits.red_below:g} to {o.limits.amber_below:g} years:', s.amber),
        (f'{o.limits.amber_below:g} years or more:', s.ok),
        ('Lowest:', lowest),
    ]
    if book.run is not None:
        info.append(('Batch run:', f'{book.run.state} when written: {book.run.done} of {book.run.total} done; '
                                   'the rest show their answers from before it'))
    bold = styles(bold=True)
    for i, (label, value) in enumerate(info):
        ws.write_string(3 + i, 0, label, bold)
        _put(ws, 3 + i, 1, value, styles(align='left'))
    notes = 3 + len(info) + 1
    italic = styles(italic=True, font_color='#595959')
    ws.write_string(notes, 0, "Each scan's answer is its newest assessment, as the batch table shows it. When its "
                              'State is not Up to date, the answer (in grey) no longer describes its readings and '
                              'inputs; Detailed Results says why.', italic)
    ws.write_string(notes + 1, 0, "Min RL is the lowest of the checks' remaining lives; a CF check run with the "
                                  'sensitivity study counts with its sensitivity answer (S) in place of its own.', italic)

    row = notes + 3
    ws.write_string(row, 0, 'Results Summary', styles(bold=True, font_size=12))
    row += 1
    headers = ['File', 'State', 'Configuration', 'Cleanliness\n(%)', 'Valid\nCells', 'Corr Rate\n(mm/yr)',
               'Min Real\n(mm)', 'Collapse RL', 'Burst RL', 'CF Bottom RL', 'CF Top RL', 'CF Bottom (S)',
               'CF Top (S)', 'Min RL']
    for c, h in enumerate(headers):
        ws.write_string(row, c, h, styles.header(BLUE))
    header_row = row
    for e in book.scans:
        row += 1
        r = e.row
        ws.write_string(row, 0, r.scan.name)
        ws.write_string(row, 1, STATE_TEXT[r.state], styles(**STATE_STYLE[r.state]))
        ws.write_string(row, 2, configuration(e))
        if e.quality is not None and e.quality.total:
            pct = cleanliness_pct(e.quality)
            ws.write_number(row, 3, pct, _cleanliness_style(styles, pct, four_levels=False))
            ws.write_number(row, 4, e.quality.valid, styles(align='right'))
        if r.inputs is not None:
            _put(ws, row, 5, r.inputs.corrosion_rate_lml_mm_per_yr, styles(num_format='0.000', align='right'))
            _put(ws, row, 6, r.inputs.minimum_real_value_mm, styles(num_format='0.000', align='right'))
        if r.assessment is not None:
            extra = NOT_CURRENT if r.state != 'up_to_date' else {}
            for c, value in enumerate(results(r), 7):
                _put(ws, row, c, value, styles(num_format='0.0', align='right', **extra) if value is not None else None)
    for c in range(len(headers)):
        ws.set_column(c, c, 13)
    for c, width in ((0, 30), (2, 25), (3, 12), (4, 10), (5, 11), (6, 11)):
        ws.set_column(c, c, width)
    ws.freeze_panes(header_row + 1, 1)


def _results_sheet(ws, styles: _Styles, book: BatchWorkbook) -> None:
    headers = ['File', 'State', 'Configuration', 'Cleanliness (%)', 'Valid Cells', 'OD (in)', 'ID (in)',
               'Thickness (in)', 'Corr Rate (mm/yr)', 'Min Real (mm)', 'Years Service', 'Start Column', 's (mm)',
               'Collapse RL', 'Burst RL', 'CF Bottom RL', 'CF Top RL', 'CF Bottom (S)', 'CF Top (S)', 'Min RL',
               'Why', 'Assessed', 'Readings Version', 'Engine']
    for c, h in enumerate(headers):
        ws.write_string(0, c, h, styles.header(BLUE, border=THIN))
    engine_now = book.overview.engine_version_now
    for i, e in enumerate(book.scans):
        row, r = i + 1, e.row
        q, inputs = e.quality, r.inputs
        values = [r.scan.name, STATE_TEXT[r.state], configuration(e),
                  cleanliness_pct(q) if q is not None else None, q.valid if q is not None else None]
        values += ([inputs.external_diameter_in, inputs.internal_diameter_in, inputs.nominal_wall_in,
                    inputs.corrosion_rate_lml_mm_per_yr, inputs.minimum_real_value_mm, inputs.years_service,
                    inputs.start_column, inputs.s_mm] if inputs is not None else [None] * 8)
        values += results(r) if r.assessment is not None else [None] * 7
        a = r.assessment
        values += [state_why(r, engine_now) or None, _local(a.created_at) if a else None,
                   a.readings_version if a else None, a.engine_version if a else None]
        dimmed = NOT_CURRENT if r.state != 'up_to_date' else {}
        for c, value in enumerate(values):
            col = c + 1   # v1's 1-based column numbers, for its number formats
            props = {'border': THIN}
            if col == 2:
                props.update(STATE_STYLE[r.state])
            if isinstance(value, (int, float)) and not isinstance(value, bool) and 4 <= col <= 20:
                props['align'] = 'right'
                props['num_format'] = '0.0' if col == 4 else '0' if col == 5 else '0.000' if col <= 13 else '0.0'
                if col >= 14:
                    props.update(dimmed)
            _put(ws, row, c, value, styles(**props))
            if value is None:
                ws.write_blank(row, c, None, styles(border=THIN))
    for c in range(len(headers)):
        ws.set_column(c, c, 12)
    ws.set_column(0, 0, 30)
    ws.set_column(2, 2, 25)
    ws.set_column(20, 20, 60)
    ws.set_column(21, 21, 19)
    ws.freeze_panes(1, 1)


def _inputs_sheet(ws, styles: _Styles, book: BatchWorkbook) -> None:
    headers = ['File', 'Configuration', 'Pipe Type', 'Joint Type', 'Riser Model', 'External Dia (in)',
               'Internal Dia (in)', 'Wall Thickness (in)', 'Corrosion Rate LML (mm/yr)', 'Years in Service',
               'Min Real Value (mm)', 'Start Column', 's (mm)', 'Axial Tension (kips)', 'Bending My (ft-kips)',
               'Collapse Pressure (psi)', 'Top Internal Pressure (psi)', 'VM Top Tension (kips)',
               'VM Top Bending (ft-kips)', 'VM Bottom Tension (kips)', 'VM Bottom Bending (ft-kips)',
               'VM Bottom Pressure (psi)', 'Run Burst', 'Run Collapse', 'Run CF Bottom', 'Run CF Top',
               'Sensitivity Analysis']
    for c, h in enumerate(headers):
        ws.write_string(0, c, h, styles.header(GREEN_HEAD))
    for i, e in enumerate(book.scans):
        row, x = i + 1, e.row.inputs
        ws.write_string(row, 0, e.row.scan.name)
        ws.write_string(row, 1, configuration(e))
        if x is None:
            continue
        values = [x.pipe_type, e.preset.joint_type if e.preset else '', e.preset.manufacturer if e.preset else '',
                  x.external_diameter_in, x.internal_diameter_in, x.nominal_wall_in, x.corrosion_rate_lml_mm_per_yr,
                  x.years_service, x.minimum_real_value_mm, x.start_column, x.s_mm, x.axial_tension_kips,
                  x.bending_my_ft_kips, x.collapse_pressure_psi, x.top_internal_pressure_psi,
                  x.von_mises_top_tension_kips, x.von_mises_top_bending_ft_kips, x.von_mises_bottom_tension_kips,
                  x.von_mises_bottom_bending_ft_kips, x.von_mises_bottom_pressure_psi,
                  x.run_burst, x.run_collapse, x.run_cf_bottom, x.run_cf_top, x.run_cf_sensitivity]
        for c, value in enumerate(values, 2):
            _put(ws, row, c, value if value != '' else None)
    for c in range(len(headers)):
        ws.set_column(c, c, 15)
    ws.set_column(0, 0, 30)
    ws.set_column(1, 1, 25)


def _cleanliness_sheet(ws, styles: _Styles, book: BatchWorkbook) -> None:
    ws.merge_range(0, 0, 0, 11, 'Data Cleanliness Analysis', styles(bold=True, font_size=14, font_color=TITLE_COLOUR))
    ws.write_string(2, 0, 'Filter Layers:', styles(bold=True))
    legend = ['• Empty: Original empty cells (None/NaN), and readings of 0',
              '• Negative: Values < 0 (always filtered)',
              "• Above Threshold: Values > the Upper Reading Limit × nominal wall thickness (1.2 unless set)",
              '• Below Min Real: Values < user-defined minimum']
    for i, line in enumerate(legend):
        ws.write_string(3 + i, 0, line)
    headers = ['File', 'Cleanliness (%)', 'Total Cells', 'Empty', 'Negative', 'Above Threshold', 'Below Min Real',
               'Total Filtered', 'Valid Cells', 'Nominal (mm)', 'Min Real (mm)', 'Threshold (mm)']
    for c, h in enumerate(headers):
        ws.write_string(8, c, h, styles.header(PURPLE, border=THIN))
    border = styles(border=THIN)
    for i, e in enumerate(book.scans):
        row, q = 9 + i, e.quality
        ws.write_string(row, 0, e.row.scan.name, border)
        if q is None or not q.total:
            ws.write_string(row, 1, '-', styles(border=THIN, align='center'))
            for c in range(2, 12):
                ws.write_blank(row, c, None, styles(border=THIN, align='center'))
            continue
        ws.write_number(row, 1, cleanliness_pct(q), _cleanliness_style(styles, cleanliness_pct(q), four_levels=True,
                                                                       border=THIN))
        x = q.excluded
        counts = [q.total, x.no_reading, x.negative, x.above_limit, x.below_min_real, q.total - q.valid, q.valid]
        for c, value in enumerate(counts, 2):
            props = {'border': THIN, 'align': 'right'}
            if 3 <= c <= 6 and value > 0:
                props['font_color'] = '#9C5700'
            if c == 8:
                props.update(font_color='#006100', bold=True)
            ws.write_number(row, c, value, styles(**props))
        threshold = round(q.upper_limit_mm, 3) if q.upper_limit_mm else None
        for c, value in enumerate([q.nominal_mm, q.limits.minimum_real_value_mm or None, threshold], 9):
            _put(ws, row, c, value, styles(border=THIN, align='right', num_format='0.000'))
    ws.set_column(0, 0, 30)
    ws.set_column(1, 1, 14)
    ws.set_column(2, 11, 12)
    ws.freeze_panes(9, 0)


def _window_summary_sheet(ws, styles: _Styles, book: BatchWorkbook) -> None:
    headers = ['File', 'Windows', 'File Mean (mm)', 'File Min (mm)', 'Worst Window #', 'Worst Window At (mm)',
               'Worst Window Min (mm)', 'Window Size (pts)', 'Step Size (pts)']
    ws.merge_range(0, 0, 0, len(headers) - 1, 'Window Statistics - Summary',
                   styles(bold=True, font_size=14, font_color=TITLE_COLOUR))
    ws.write_string(2, 0, 'Notes:', styles(bold=True))
    ws.write_string(3, 0, '• A window is an axial slice: Window Size points wide, advanced by Step Size, from Start Column')
    ws.write_string(4, 0, '• Mean and Min ignore empty cells and cells removed by the cleanliness filters')
    ws.write_string(5, 0, '• File Mean counts every valid cell once, so overlapping windows are not double-counted')
    ws.write_string(6, 0, '• Worst Window is the window with the lowest minimum - see the Window Min sheet for the profile')
    ws.write_string(7, 0, '• File Mean and File Min cover the whole scan. Windows start after the Start Column offset '
                          'and stop at the last full window, so File Min can be lower than every window minimum.',
                    styles(italic=True, font_color='#C0504D'))
    header_row = 9
    for c, h in enumerate(headers):
        ws.write_string(header_row, c, h, styles.header(TEAL, border=THIN))
    border = styles(border=THIN)
    note = styles(italic=True, font_color='#999999')
    row = header_row + 1
    for e in book.scans:
        stats = e.windows
        ws.write_string(row, 0, e.row.scan.name, border)
        if stats is None or not stats.windows:
            why = ('No inputs, so no window size to use' if e.row.inputs is None
                   else 'No windows - check window size against grid length')
            ws.merge_range(row, 1, row, len(headers) - 1, why, note)
            row += 1
            continue
        scored = [w for w in stats.windows if w.min_mm is not None]
        worst = min(scored, key=lambda w: w.min_mm) if scored else None
        values = [stats.window_count,
                  round(stats.file_mean_mm, 4) if stats.file_mean_mm is not None else None,
                  round(stats.file_min_mm, 4) if stats.file_min_mm is not None else None,
                  worst.window_num if worst else None,
                  round(worst.position_mm, 2) if worst else None,
                  round(worst.min_mm, 4) if worst else None,
                  stats.window_points, stats.step_points]
        for c, value in enumerate(values, 1):
            _put(ws, row, c, value, border)
            if value is None:
                ws.write_blank(row, c, None, border)
        row += 1
    if row > header_row + 1:
        ws.autofilter(header_row, 0, row - 1, len(headers) - 1)
    ws.freeze_panes(header_row + 1, 1)
    for c, width in enumerate([34, 10, 15, 14, 15, 20, 20, 16, 14]):
        ws.set_column(c, c, width)


def _window_matrix_sheet(ws, styles: _Styles, book: BatchWorkbook, metric: str) -> None:
    """
    Windows down the side, scans across the top, keyed on axial position, so
    a row is the same place along the riser in every column; a scan with no
    window there leaves a gap rather than being shifted into line (as v1).
    """
    label = 'Mean' if metric == 'mean' else 'Min'
    usable = [(e.row.scan.name, e.windows) for e in book.scans if e.windows and e.windows.windows]
    ws.merge_range(0, 0, 0, 3, f'Window {label} Wall Thickness (mm)',
                   styles(bold=True, font_size=14, font_color=TITLE_COLOUR))
    ws.write_string(2, 0, f'Each row is one axial position. Each column is one file. Values are the {label.lower()} '
                          'of that window.')
    ws.write_string(3, 0, 'A blank cell means that file has no window at that position.')
    header_row = 5
    head = styles(bold=True, font_color='#FFFFFF', bg_color=TEAL, align='center', valign='bottom', text_wrap=True,
                  border=THIN)
    ws.write_string(header_row, 0, 'Win #', head)
    ws.write_string(header_row, 1, 'Position (mm)', head)
    for c, (name, _) in enumerate(usable, 2):
        ws.write_string(header_row, c, name, head)

    rows: Dict[float, Dict[int, Optional[float]]] = {}
    numbers: Dict[float, set] = {}
    for c, (_, stats) in enumerate(usable, 2):
        for w in stats.windows:
            key = round(w.position_mm, POSITION_DP)
            rows.setdefault(key, {})[c] = w.mean_mm if metric == 'mean' else w.min_mm
            numbers.setdefault(key, set()).add(w.window_num)

    border = styles(border=THIN)
    row = header_row + 1
    for position in sorted(rows):
        seen = numbers[position]
        _put(ws, row, 0, next(iter(seen)) if len(seen) == 1 else None, border)   # numbered only when every scan agrees
        if len(seen) != 1:
            ws.write_blank(row, 0, None, border)
        ws.write_number(row, 1, round(position, 2), border)
        for c in range(2, len(usable) + 2):
            value = rows[position].get(c)
            if value is None:
                ws.write_blank(row, c, None, border)
            else:
                ws.write_number(row, c, round(value, 4), border)
        row += 1
    if not usable:
        ws.write_string(header_row + 1, 0, 'No window statistics available for this batch',
                        styles(italic=True, font_color='#999999'))
    ws.freeze_panes(header_row + 1, 2)
    ws.set_column(0, 0, 8)
    ws.set_column(1, 1, 14)
    if usable:
        ws.set_column(2, len(usable) + 1, 16)
