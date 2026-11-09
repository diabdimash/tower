# backend/store/joint_list.py
"""
Joint lists (M8, CONTEXT.md): the MATLAB original's spreadsheet of flaws to
assess, one per row, read as v1's JointLoader reads it
(app/services/fatigue/joint_loader.py; tests/test_backend_joint_list.py keeps
the two equal):

    sheet "input" (any case; else the first sheet), data from row 6
    A Joint #   B Weld ID (A, B, C)   C a   D 2c   E p   F Type   G Zone

A row with no joint id is not a flaw and is skipped. Every other row is a
flaw or is refused with why. Where v1 quietly took a default, v2 refuses
instead (M8's review of v1):
- a p that isn't a number (v1 took 0);
- an embedded crack (EMB, EPL) without a p above 0 (v1 assessed it at p = 0).
v2 also reads a column of numbers alone (joint ids 7, 8; zones 3, 1, with a
blank row between) as whole numbers: pandas gives them as 7.0 and 3.0, so v1
named the flaw "7.0" and refused zone "3.0".
"""

import io
import math
from typing import Any, List, Optional

import pandas as pd

from backend.domain.joint_list import JointList, JointRow, RefusedRow
from backend.store.measurement_files import UnreadableFile

SHEET = 'input'
FIRST_ROW = 6          # 1-based, as Excel numbers rows: rows 1-5 are the sheet's headings
COLUMNS = 7            # A to G

WELD_TYPES = {'A', 'B', 'C'}
LOCATIONS = {'EXT': 'EXT', 'EXTERNAL': 'EXT', 'INT': 'INT', 'INTERNAL': 'INT', 'EMB': 'EMB', 'EMBEDDED': 'EMB',
             'PLT': 'PLT', 'PLATE': 'PLT', 'EPL': 'EPL', 'EMBEDDEDPLATE': 'EPL', 'EMBPLATE': 'EPL'}
ZONES = {'A': 'A', 'B': 'B', 'C': 'C', 'D': 'D', 'E': 'E', '1': 'A', '2': 'B', '3': 'C', '4': 'D', '5': 'E'}
EMBEDDED = {'EMB', 'EPL'}


def read_joint_list(content: bytes, filename: str) -> JointList:
    """The flaws a joint list gives, and the rows it refuses. UnreadableFile for a file that isn't one."""
    engine = 'xlrd' if filename.lower().endswith('.xls') else 'openpyxl'
    try:
        book = pd.ExcelFile(io.BytesIO(content), engine=engine)
        sheet = next((s for s in book.sheet_names if s.lower() == SHEET), book.sheet_names[0])
        frame = pd.read_excel(book, sheet_name=sheet, header=None, skiprows=FIRST_ROW - 1)
    except Exception as e:   # not a workbook, or a damaged one: openpyxl and xlrd each raise their own
        raise UnreadableFile(f'{filename} could not be read as a workbook: {e}') from None
    if frame.shape[1] < COLUMNS:
        raise UnreadableFile(f'{filename}: sheet "{sheet}" has no joint list (columns A to G, from row {FIRST_ROW})')

    rows: List[JointRow] = []
    refused: List[RefusedRow] = []
    for i, values in enumerate(frame.itertuples(index=False, name=None)):
        number = FIRST_ROW + i
        joint, weld, a, two_c, p, location, zone = values[:COLUMNS]
        name = _text(joint)
        if not name:
            continue   # not a flaw: a blank row, or notes below the list
        try:
            rows.append(_flaw(number, name, weld, a, two_c, p, location, zone))
        except ValueError as e:
            refused.append(RefusedRow(row=number, name=name, why=str(e)))
    return JointList(sheet=sheet, rows=rows, refused=refused)


def _flaw(row: int, name: str, weld: Any, a: Any, two_c: Any, p: Any, location: Any, zone: Any) -> JointRow:
    weld_type = _text(weld).upper()
    if weld_type not in WELD_TYPES:
        raise ValueError(f'weld ID "{_text(weld)}" is not A, B or C')
    a_mm, two_c_mm = _number(a), _number(two_c)
    if a_mm is None or two_c_mm is None:
        raise ValueError(f'the crack size a = "{_text(a)}", 2c = "{_text(two_c)}" is not two numbers')
    if a_mm <= 0 or two_c_mm <= 0:
        raise ValueError('the crack size a and 2c must be more than 0')
    crack_location = LOCATIONS.get(_text(location).upper())
    if crack_location is None:
        raise ValueError(f'type "{_text(location)}" is not EXTERNAL, INTERNAL, EMBEDDED, PLATE or EMBPLATE')
    if _text(p) == '':
        p_mm = 0.0
    else:
        p_mm = _number(p)
        if p_mm is None:
            raise ValueError(f'the embedment p = "{_text(p)}" is not a number')
    if crack_location in EMBEDDED and p_mm <= 0:
        raise ValueError('an embedded crack needs its embedment p, more than 0')
    zone_name = ZONES.get(_text(zone).upper())
    if zone_name is None:
        raise ValueError(f'zone "{_text(zone)}" is not A to E (or 1 to 5)')
    return JointRow(row=row, name=name, weld_type=weld_type, crack_location=crack_location, initial_a_mm=a_mm,
                    initial_2c_mm=two_c_mm, embedment_p_mm=p_mm, zone=zone_name)


def _text(value: Any) -> str:
    """A cell as text: empty for a blank one, a whole number without its ".0"."""
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return ''
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value).strip()


def _number(value: Any) -> Optional[float]:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None
