# backend/services/input_sheets.py
"""
One input for a whole batch through a spreadsheet: a workbook with
a row per scan of the batch, its name and the value it has now, which the user
fills in Excel (or pastes from one) and gives back. Reading it back matches
each row to its scan, by the scan's id where the row keeps it, else by name
(case and the file's extension ignored), and says in words what it couldn't
use. Nothing is saved here: the values read go to BulkInputsService.change_each.
"""

import csv
import io
import re
from typing import Dict, List, Optional, Tuple

import xlsxwriter

from backend.domain.assessment import AssessmentInputs
from backend.domain.bulk_inputs import SheetRead, SheetValue
from backend.domain.scan import Scan
from backend.store.batches import BatchStore
from backend.store.scans import ScanStore

# The inputs a sheet can carry: its column header and its unit
SHEET_INPUTS: Dict[str, Tuple[str, str]] = {
    'minimum_real_value_mm': ('Min real value', 'mm'),
}

ID_HEADER = 'Scan ID (leave as it is)'
EXTENSIONS = re.compile(r'\.(csv|xlsx|xls)$', re.IGNORECASE)


class UnknownSheetInput(ValueError):
    pass


class UnreadableSheet(ValueError):
    pass


class InputSheetService:
    def __init__(self, batches: BatchStore, scans: ScanStore):
        self.batches = batches
        self.scans = scans

    def filename(self, batch_id: str, key: str) -> str:
        label, _ = _input(key)
        name = re.sub(r'[\\/:*?"<>|]+', ' ', self.batches.get(batch_id).name).strip() or 'batch'
        return f'{name} {label.lower()}.xlsx'

    def write(self, batch_id: str, key: str) -> bytes:
        """The batch's scans in its order, each with the value it has now, ready to fill in."""
        label, unit = _input(key)
        scans, inputs = self._scans(batch_id)
        out = io.BytesIO()
        book = xlsxwriter.Workbook(out, {'in_memory': True})
        ws = book.add_worksheet(label[:31])
        head = book.add_format({'bold': True, 'bg_color': '#F2F2F2', 'bottom': 1, 'text_wrap': True, 'valign': 'top'})
        fill = book.add_format({'bg_color': '#FFF8E1', 'num_format': '0.000', 'locked': False})
        grey = book.add_format({'font_color': '#8C8C8C'})
        num = book.add_format({'num_format': '0.000', 'font_color': '#595959'})
        headers = ['Scan', f'{label} ({unit})', 'Pipe type', 'Nominal wall (mm)', ID_HEADER]
        for c, h in enumerate(headers):
            ws.write_string(0, c, h, head)
        for r, scan in enumerate(scans, start=1):
            own = inputs.get(scan.id)
            ws.write_string(r, 0, scan.name)
            value = getattr(own, key) if own else None
            if value is None:
                ws.write_blank(r, 1, None, fill)
            else:
                ws.write_number(r, 1, value, fill)
            if own and own.pipe_type:
                ws.write_string(r, 2, own.pipe_type, grey)
            if own and own.nominal_wall_in:
                ws.write_number(r, 3, own.nominal_wall_in * 25.4, num)
            ws.write_string(r, 4, scan.id, grey)
        ws.set_column(0, 0, max(16, min(48, max((len(s.name) for s in scans), default=10) + 2)))
        ws.set_column(1, 1, 16)
        ws.set_column(2, 2, 18)
        ws.set_column(3, 3, 12)
        ws.set_column(4, 4, 36)
        ws.set_row(0, 30)
        ws.freeze_panes(1, 1)
        note = book.add_format({'italic': True, 'font_color': '#595959'})
        ws.write_string(len(scans) + 2, 0, f'Fill in the {label.lower()} column (shaded) and load this file back into the batch. '
                                            'Rows left blank keep the value they have.', note)
        book.close()
        return out.getvalue()

    def read(self, batch_id: str, key: str, content: bytes, filename: str) -> SheetRead:
        """The values in a filled-in sheet (.xlsx, or .csv / text pasted from one), matched to the batch's scans."""
        _input(key)
        scans, inputs = self._scans(batch_id)
        rows = _rows(content, filename)
        by_id = {s.id: s for s in scans}
        by_name: Dict[str, List[Scan]] = {}
        for s in scans:
            by_name.setdefault(_plain(s.name), []).append(s)
        start, name_col, value_col, id_col = _columns(rows, key)
        values: Dict[str, SheetValue] = {}
        problems: List[str] = []
        blank = 0
        rowed = set()   # the scans the sheet has a row for, blank or not
        for n, row in enumerate(rows[start:], start=start + 1):
            cell = lambda c: row[c] if c is not None and c < len(row) else None
            name, value, sid = cell(name_col), cell(value_col), cell(id_col)
            if _empty(name) and _empty(sid):
                continue
            scan = by_id.get(str(sid).strip()) if not _empty(sid) else None
            if scan is None:
                found = by_name.get(_plain(str(name))) if not _empty(name) else None
                if not found:
                    if not _note(name):
                        problems.append(f'Row {n}: no scan in this batch is called "{name}"')
                    continue
                if len(found) > 1:
                    problems.append(f'Row {n}: {len(found)} scans in this batch are called "{name}"; '
                                    'use the downloaded sheet, which tells them apart')
                    continue
                scan = found[0]
            rowed.add(scan.id)
            if _empty(value):
                blank += 1
                continue
            number = _number(value)
            if number is None:
                problems.append(f'Row {n} ({scan.name}): "{value}" is not a number')
                continue
            if scan.id in values and values[scan.id].value != number:
                problems.append(f'{scan.name} has two values ({_fmt(values[scan.id].value)} and {_fmt(number)}); '
                                'the later one is used')
            own = inputs.get(scan.id)
            values[scan.id] = SheetValue(scan_id=scan.id, name=scan.name, value=number,
                                         current=getattr(own, key) if own else None)
        missing = [s.name for s in scans if s.id not in rowed]
        ordered = [values[s.id] for s in scans if s.id in values]
        return SheetRead(key=key, values=ordered, blank=blank, problems=problems,
                         missing=missing if len(missing) < len(scans) else [])

    def _scans(self, batch_id: str) -> Tuple[List[Scan], Dict[str, AssessmentInputs]]:
        ids = self.batches.scan_ids(batch_id)
        return [self.scans.get(i) for i in ids], self.scans.all_inputs()


def _input(key: str) -> Tuple[str, str]:
    if key not in SHEET_INPUTS:
        raise UnknownSheetInput(f'there is no sheet for the input {key}')
    return SHEET_INPUTS[key]


def _rows(content: bytes, filename: str) -> List[List[object]]:
    """The sheet's cells, row by row: the first worksheet of a workbook, or delimited text."""
    if content[:2] == b'PK' or filename.lower().endswith('.xlsx'):
        try:
            import openpyxl
            book = openpyxl.load_workbook(io.BytesIO(content), read_only=True, data_only=True)
            return [list(r) for r in book.worksheets[0].iter_rows(values_only=True)]
        except Exception as e:
            raise UnreadableSheet(f"the workbook couldn't be read: {e}") from None
    try:
        text = content.decode('utf-8-sig')
    except UnicodeDecodeError:
        text = content.decode('cp1252', errors='replace')
    lines = [l for l in text.splitlines() if l.strip()]
    if not lines:
        raise UnreadableSheet('there is nothing in it')
    sample = '\n'.join(lines[:20])
    delimiter = '\t' if '\t' in sample else ';' if sample.count(';') > sample.count(',') else ','
    return [list(r) for r in csv.reader(lines, delimiter=delimiter)]


def _columns(rows: List[List[object]], key: str) -> Tuple[int, int, int, Optional[int]]:
    """Where the rows start and which columns hold the name, the value and the scan id."""
    label, _ = _input(key)
    for i, row in enumerate(rows[:10]):
        heads = [str(c).strip().lower() if c is not None else '' for c in row]
        if any(h.startswith('scan') or h in ('file', 'name', 'filename') for h in heads):
            name_col = next(c for c, h in enumerate(heads) if h.startswith('scan') or h in ('file', 'name', 'filename'))
            id_col = next((c for c, h in enumerate(heads) if h.startswith('scan id')), None)
            if id_col == name_col:
                id_col = None
            value_col = next((c for c, h in enumerate(heads) if label.lower() in h or 'min real' in h), None)
            if value_col is None:
                value_col = name_col + 1
            return i + 1, name_col, value_col, id_col
    return 0, 0, 1, None   # no header row: name, then value


def _plain(name: str) -> str:
    return EXTENSIONS.sub('', name.strip()).lower()


def _empty(v: object) -> bool:
    return v is None or (isinstance(v, str) and not v.strip())


def _note(v: object) -> bool:
    """The sheet's own note line under the rows."""
    return isinstance(v, str) and v.startswith('Fill in the ')


def _number(v: object) -> Optional[float]:
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    text = str(v).strip().replace(' ', '')
    text = re.sub(r'(mm)$', '', text, flags=re.IGNORECASE)
    if re.fullmatch(r'-?\d+,\d+', text):
        text = text.replace(',', '.')   # a decimal comma
    try:
        return float(text)
    except ValueError:
        return None


def _fmt(v: float) -> str:
    return f'{v:g}'
