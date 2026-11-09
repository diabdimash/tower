# backend/services/flaw_batch_export.py
"""
A flaw batch as an Excel workbook (M8 slice 9), v1's sheets first, then v2's.

- Output: the MATLAB original's output sheet, column for column, so the
  spreadsheets that read it keep working: headings in rows 2 to 5, a flaw a
  row from row 6, A to G its joint list row (Joint #, Weld ID, a, 2c, p, Type,
  Zone), then H aend, I 2cend, J Nc, K Life to Frac, L Nc/Ntot, unrounded.
  v1 wrote its own variant (the failure mode in L, values rounded); v2 keeps
  MATLAB's columns and puts the failure mode and the answer's state after
  them, in M and N, where nothing that reads A to L looks.
- Summary: v1's, with v2's counts of each state.
- v2's sheets: Flaws (each flaw's state, why, its newest answer and v1's),
  Inputs (each flaw's inputs now), Histograms (the histogram each flaw's
  answer was made with) and Histogram bins (each one's stress ranges and
  cycles, once however many flaws used it).

A row's joint list columns and its answer come from the same assessment, so
a stale answer is written with the inputs it was made with (the Inputs sheet
has the flaw's inputs now, and N says it is stale). A flaw never assessed
has its joint list columns from its inputs now and H to L empty.

Nothing is assessed to write it. Written by a job (backend/jobs/
export_flaw_batch.py) into the data folder's exports/ folder.
"""

import math
import os
import uuid
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

import xlsxwriter

from backend.domain.fatigue_assessment import FatigueAssessment, FlawInputs
from backend.domain.flaw import HistogramData, StressHistogram
from backend.domain.flaw_batch import FlawBatch
from backend.domain.flaw_view import FlawRow
from backend.services.export_jobs import ExportJobs, ExportStatus, safe_filename
from engine import ENGINE_VERSION

FLAW_BATCH_EXPORT_JOB = 'export_flaw_batch'

# The MATLAB original's output sheet (writeResults.m into a workbook laid out as the joint list's input sheet)
OUTPUT_HEADINGS = ['Joint #', 'Weld ID', 'Flaw size', None, 'Embedment', 'Type', 'Zone',
                   'aend', '2cend', 'Nc', 'Life to Frac', 'Nc/Ntot']
OUTPUT_SUBHEADINGS = [None, None, 'a', '2c', 'p']
FIRST_ROW = 6   # 1-based, as Excel numbers rows

STATE_TEXT = {'not_ready': 'Not ready', 'never': 'Not assessed', 'stale': 'Stale',
              'older_engine': 'Older engine', 'up_to_date': 'Up to date'}

UNITS = {'_mm': 'mm', '_mpa': 'MPa', '_percent': '%', '_ft': 'ft'}

Report = Callable[[float, str], None]


@dataclass(frozen=True)
class FlawEntry:
    row: FlawRow
    inputs: Optional[FlawInputs]              # now
    answer: Optional[FatigueAssessment]       # the newest


@dataclass(frozen=True)
class FlawBatchWorkbook:
    batch: FlawBatch
    made_at: datetime
    entries: List[FlawEntry]
    bins: Dict[str, HistogramData]            # fingerprint -> bins, for every histogram an answer used


class FlawBatchExportService:
    def __init__(self, flaws, batches, fatigue, flaw_service, jobs, files: ExportJobs):
        self.flaws = flaws
        self.batches = batches
        self.fatigue = fatigue
        self.flaw_service = flaw_service
        self.jobs = jobs
        self.files = files

    def start(self, batch_id: str) -> ExportStatus:
        """Queue writing the flaw batch's workbook as a job; the caller runs the job. Poll its status at exports."""
        batch = self.batches.get(batch_id)
        self.files.prune()
        job = self.jobs.create(FLAW_BATCH_EXPORT_JOB, [batch_id], name=flaw_export_filename(batch.name, datetime.now()),
                               params={'batch_id': batch_id})
        return self.files.status(job.id)

    def write(self, job_id: str, batch_id: str, report: Report = lambda fraction, stage: None) -> str:
        """The job's task: write the workbook (once; a rerun finds it written)."""
        path = self.files.path(job_id)
        if not path.exists():
            report(0.0, 'Reading the flaws')
            book = self.collect(batch_id)
            report(0.5, 'Writing the workbook')
            write_flaw_workbook(path, book)
        return path.name

    def collect(self, batch_id: str) -> FlawBatchWorkbook:
        """Everything the workbook says, read from the store; nothing is assessed."""
        batch = self.batches.get(batch_id)
        rows = self.flaw_service.rows(self.batches.flaw_ids(batch_id))
        inputs = self.flaws.all_inputs()
        latest = self.fatigue.store.latest_per_flaw()
        entries = [FlawEntry(row=r, inputs=inputs.get(r.id), answer=latest.get(r.id)) for r in rows]
        bins = {}
        for e in entries:
            if e.answer and e.answer.histogram.fingerprint not in bins:
                bins[e.answer.histogram.fingerprint] = self.flaws.histogram_data(e.answer.histogram.fingerprint)
        return FlawBatchWorkbook(batch=batch, made_at=datetime.now(), entries=entries, bins=bins)


def flaw_export_filename(batch_name: str, when: datetime) -> str:
    """'Riser A fatigue export 2026-11-09.xlsx'."""
    return f'{safe_filename(batch_name, "flaw batch")} fatigue export {when:%Y-%m-%d}.xlsx'


# ---------------------------------------------------------------- the workbook

def write_flaw_workbook(path: Path, book: FlawBatchWorkbook) -> None:
    """Write the workbook to path, atomically: a reader never sees half a file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f'{path.name}.{uuid.uuid4().hex[:8]}.tmp')
    workbook = xlsxwriter.Workbook(str(tmp), {'nan_inf_to_errors': False})
    try:
        bold = workbook.add_format({'bold': True})
        title = workbook.add_format({'bold': True, 'font_size': 14})
        head = workbook.add_format({'bold': True, 'align': 'center'})
        sub = workbook.add_format({'italic': True, 'align': 'center'})
        names = _histogram_names(book)
        _output_sheet(workbook.add_worksheet('Output'), book, title, bold, head, sub)
        _summary_sheet(workbook.add_worksheet('Summary'), book, bold)
        _flaws_sheet(workbook.add_worksheet('Flaws'), book, head)
        _inputs_sheet(workbook.add_worksheet('Inputs'), book, head, sub)
        _histograms_sheet(workbook.add_worksheet('Histograms'), book, head, names)
        _bins_sheet(workbook.add_worksheet('Histogram bins'), book, head, sub, names)
        workbook.close()
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def _number(value: Any) -> Optional[float]:
    """A result as a cell: None for one that isn't a finite number (Excel has no NaN or infinity)."""
    return float(value) if isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) else None


def _put(ws, row: int, col: int, value: Any, fmt=None) -> None:
    if value is None:
        return
    if fmt is None:
        ws.write(row, col, value)
    else:
        ws.write(row, col, value, fmt)


def nc_over_ntot(answer: FatigueAssessment) -> Optional[float]:
    """MATLAB's Nc/Ntot: the cycles to failure over the histogram's cycles a year."""
    nc = _number(answer.results.get('cycles_to_failure'))
    per_year = answer.histogram.cycles_per_year
    return nc / per_year if nc is not None and per_year else None


def _output_sheet(ws, book: FlawBatchWorkbook, title, bold, head, sub) -> None:
    ws.write(1, 1, 'BS 7910', title)
    ws.write(2, 1, book.batch.name, bold)
    for c, text in enumerate(OUTPUT_HEADINGS + ['Failure Mode', 'State']):
        _put(ws, 3, c, text, head)
    for c, text in enumerate(OUTPUT_SUBHEADINGS):
        _put(ws, 4, c, text, sub)
    for i, e in enumerate(book.entries):
        r = FIRST_ROW - 1 + i
        made = e.answer.inputs if e.answer else e.inputs
        zone = e.answer.histogram.zone if e.answer else (e.row.histogram.zone if e.row.histogram else None)
        ws.write(r, 0, e.row.name)
        if made is not None:
            ws.write(r, 1, made.weld_type)
            ws.write(r, 2, made.initial_a_mm)
            ws.write(r, 3, made.initial_2c_mm)
            ws.write(r, 4, made.embedment_p_mm)
            ws.write(r, 5, made.crack_location)
        _put(ws, r, 6, zone)
        if e.answer:
            res = e.answer.results
            _put(ws, r, 7, _number(res.get('final_a_mm')))
            _put(ws, r, 8, _number(res.get('final_2c_mm')))
            _put(ws, r, 9, _number(res.get('cycles_to_failure')))
            _put(ws, r, 10, _number(res.get('remaining_life_years')))
            _put(ws, r, 11, nc_over_ntot(e.answer))
            _put(ws, r, 12, res.get('failure_mode') if isinstance(res.get('failure_mode'), str) else None)
        ws.write(r, 13, STATE_TEXT[e.row.state])
    for c, width in enumerate([16, 9, 8, 8, 10, 8, 7, 12, 12, 16, 12, 12, 16, 14]):
        ws.set_column(c, c, width)


def _summary_sheet(ws, book: FlawBatchWorkbook, bold) -> None:
    states = [e.row.state for e in book.entries]
    sources = sorted({e.answer.histogram.source for e in book.entries if e.answer} |
                     {e.row.histogram.source for e in book.entries if e.row.histogram})
    depths = sorted({e.answer.histogram.water_depth_ft for e in book.entries if e.answer} |
                    {e.row.histogram.water_depth_ft for e in book.entries if e.row.histogram})
    lines = [
        ('Batch Summary', None), (None, None),
        ('Batch Name', book.batch.name),
        ('Export Date', book.made_at.strftime('%Y-%m-%d %H:%M:%S')),
        (None, None),
        ('Total Sessions', len(states)),
        ('Completed', states.count('up_to_date')),
        ('Pending', states.count('never') + states.count('not_ready')),
        ('Needs Recalc', states.count('stale') + states.count('older_engine')),
        (None, None),
        ('Settings', None),
        ('Histogram Path', '; '.join(sources) or 'Not set'),
        # a number, as v1 writes it, when the flaws share one depth; else each, as text
        ('Water Depth (ft)', depths[0] if len(depths) == 1 else ', '.join(f'{d:g}' for d in depths) or 'N/A'),
        (None, None),
        ('Written by', f'Tower v2, engine {ENGINE_VERSION}'),
        ('Not ready (no inputs or histogram)', states.count('not_ready')),
        ('Never assessed', states.count('never')),
        ('Stale', states.count('stale')),
        ('By an older engine', states.count('older_engine')),
    ]
    for r, (label, value) in enumerate(lines):
        if label is not None:
            ws.write(r, 0, label, bold if label in ('Batch Summary', 'Settings') else None)
        _put(ws, r, 1, value)
    ws.set_column(0, 0, 34)
    ws.set_column(1, 1, 50)


def _flaws_sheet(ws, book: FlawBatchWorkbook, head) -> None:
    columns = ['Joint #', 'State', 'Why', 'Remaining life (years)', 'Failure mode', 'Assessed', 'Engine',
               'Fatigue preset', 'v1 remaining life (years)', 'v1 failure mode']
    for c, text in enumerate(columns):
        ws.write(0, c, text, head)
    for i, e in enumerate(book.entries, 1):
        row = e.row
        ws.write(i, 0, row.name)
        ws.write(i, 1, STATE_TEXT[row.state])
        _put(ws, i, 2, '; '.join(row.why) or None)
        if row.answer:
            _put(ws, i, 3, _number(row.answer.remaining_life_years))
            _put(ws, i, 4, row.answer.failure_mode)
            ws.write(i, 5, row.answer.created_at.astimezone().strftime('%Y-%m-%d %H:%M'))
            ws.write(i, 6, row.answer.engine_version)
        _put(ws, i, 7, row.preset.name if row.preset else None)
        if row.v1:
            _put(ws, i, 8, _number(row.v1.remaining_life_years))
            _put(ws, i, 9, row.v1.failure_mode)
    for c, width in enumerate([16, 13, 50, 12, 16, 17, 8, 20, 12, 16]):
        ws.set_column(c, c, width)
    ws.freeze_panes(1, 1)


def _unit(name: str) -> Optional[str]:
    return next((u for suffix, u in UNITS.items() if name.endswith(suffix)), None)


def _inputs_sheet(ws, book: FlawBatchWorkbook, head, sub) -> None:
    names = list(FlawInputs.model_fields)
    ws.write(0, 0, 'Joint #', head)
    for c, name in enumerate(names, 1):
        ws.write(0, c, name, head)
        _put(ws, 1, c, _unit(name), sub)
    for i, e in enumerate(book.entries, 2):
        ws.write(i, 0, e.row.name)
        if e.inputs is None:
            ws.write(i, 1, 'no inputs yet')
            continue
        for c, name in enumerate(names, 1):
            _put(ws, i, c, getattr(e.inputs, name))
    ws.set_column(0, 0, 16)
    ws.set_column(1, len(names), 13)
    ws.freeze_panes(2, 1)


def _histogram_names(book: FlawBatchWorkbook) -> Dict[str, str]:
    """Each histogram an answer used, by a short name: H1, H2, ... in the order the flaws first use them."""
    names: Dict[str, str] = {}
    for e in book.entries:
        if e.answer and e.answer.histogram.fingerprint not in names:
            names[e.answer.histogram.fingerprint] = f'H{len(names) + 1}'
    return names


def _histograms_sheet(ws, book: FlawBatchWorkbook, head, names: Dict[str, str]) -> None:
    columns = ['Joint #', 'Histogram', 'Source', 'Folder', 'Water depth (ft)', 'Zone', 'Bins', 'Cycles a year',
               'Read', 'Fingerprint', "The flaw's histogram now"]
    for c, text in enumerate(columns):
        ws.write(0, c, text, head)
    for i, e in enumerate(book.entries, 1):
        ws.write(i, 0, e.row.name)
        if not e.answer:
            ws.write(i, 1, 'not assessed')
            continue
        h: StressHistogram = e.answer.histogram
        ws.write(i, 1, names[h.fingerprint])
        _put(ws, i, 2, h.source_name)
        ws.write(i, 3, h.source)
        ws.write(i, 4, h.water_depth_ft)
        ws.write(i, 5, h.zone)
        ws.write(i, 6, h.bins)
        ws.write(i, 7, h.cycles_per_year)
        ws.write(i, 8, h.captured_at.astimezone().strftime('%Y-%m-%d %H:%M'))
        ws.write(i, 9, h.fingerprint)
        now = e.row.histogram
        ws.write(i, 10, 'the same' if now and now.fingerprint == h.fingerprint else ('none' if not now else 'another'))
    for c, width in enumerate([16, 10, 16, 40, 10, 6, 6, 14, 17, 18, 14]):
        ws.set_column(c, c, width)
    ws.freeze_panes(1, 1)


def _bins_sheet(ws, book: FlawBatchWorkbook, head, sub, names: Dict[str, str]) -> None:
    for k, (fingerprint, name) in enumerate(names.items()):
        data = book.bins[fingerprint]
        c = 2 * k
        ws.write(0, c, name, head)
        ws.write(1, c, 'Stress range (MPa)', sub)
        ws.write(1, c + 1, 'Cycles a year', sub)
        for j, (s, n) in enumerate(zip(data.stress_ranges_mpa, data.cycle_counts), 2):
            ws.write(j, c, float(s))
            ws.write(j, c + 1, float(n))
        ws.set_column(c, c + 1, 14)
    ws.freeze_panes(2, 0)
