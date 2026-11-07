# backend/store/measurement_files.py
"""
Reading an inspection's measurement file into a scan's readings.

Three layouts, as v1's app/utils/grid_parser.py reads them (a test keeps the
two identical on every layout):

- CSV: 7 preamble lines, a header line (corner, then one header per
  circumferential position), then one line per axial position: its label,
  then its readings.
- Standard Excel: 6 preamble rows, then the same block rotated: headers
  down column A are axial positions, the header row carries circumferential
  positions. It is turned to the CSV orientation.
- Form 265 DAQ Excel export: the grid is found from its 'Radial Idx' corner
  marker (anywhere in the first 40 rows and 12 columns), its extents come from
  its labelled axes rather than the sheet's used range (a colour legend runs
  far past the grid), its 'Average' row is dropped, and it is turned too.

Then, whatever the layout: readings become numbers (text becomes no
reading), the 'Average' column and any row or column with no reading at all
are dropped, and blank or repeated column headers are made unique.
"""

import io
from typing import List, Optional, Tuple

import numpy as np
import pandas as pd

from backend.domain.scan import ScanGrid

EXTENSIONS = ('.csv', '.xlsx', '.xls')
AGGREGATE_LABEL = 'average'
PROBE_ROWS = 40          # rows searched for the DAQ marker; real exports put it on row 22
PROBE_COLUMNS = 12
RADIAL_MARKER = 'radial idx'
CSV_PREAMBLE_LINES = 7
EXCEL_PREAMBLE_ROWS = 6


class UnreadableFile(ValueError):
    """The file isn't a measurement file this reader understands; the message says why."""


def read_measurement_file(content: bytes, filename: str) -> ScanGrid:
    """A scan's readings (mm) with their axial row labels and circumferential column labels."""
    name = filename.lower()
    if not name.endswith(EXTENSIONS):
        raise UnreadableFile(f'{filename}: not a .csv, .xlsx or .xls file')
    try:
        if name.endswith('.csv'):
            frame = _read_csv(content)
        else:
            frame = _read_excel(content, 'xlrd' if name.endswith('.xls') else 'openpyxl')
        labels, headers, readings = _finalise(frame)
    except UnreadableFile:
        raise
    except Exception as e:   # a damaged or mislabelled file: pandas, openpyxl and xlrd each raise their own
        raise UnreadableFile(f'{filename}: could not be read ({type(e).__name__}: {e})') from e
    return ScanGrid.build(labels, headers, readings)


# ------------------------------------------------------------------ layouts
def _read_csv(content: bytes) -> pd.DataFrame:
    block = pd.read_csv(io.BytesIO(content), header=None, skiprows=CSV_PREAMBLE_LINES, engine='python')
    readings, headers, labels = _split_block(block)
    frame = pd.DataFrame(readings, columns=headers)
    frame.insert(0, 'Position', labels)
    return frame


def _read_excel(content: bytes, engine: str) -> pd.DataFrame:
    probe = pd.read_excel(io.BytesIO(content), header=None, nrows=PROBE_ROWS, engine=engine)
    origin = _find_daq_origin(probe)
    if origin is not None:
        return _read_daq(content, engine, *origin)
    block = pd.read_excel(io.BytesIO(content), header=None, skiprows=EXCEL_PREAMBLE_ROWS, engine=engine)
    readings, headers, labels = _split_block(block)
    frame = pd.DataFrame(np.array(readings, dtype=object).T, columns=labels)   # rotated relative to CSV
    frame.insert(0, 'Position', headers)
    return frame


def _split_block(block: pd.DataFrame) -> Tuple[List[List[Optional[float]]], List[str], List[str]]:
    """Header row and label column off a block; readings as numbers, empty rows and columns dropped."""
    headers = block.iloc[0, 1:].astype(str).str.strip().tolist()
    labels = block.iloc[1:, 0].astype(str).str.strip().fillna('').tolist()
    numbers = block.iloc[1:, 1:].apply(pd.to_numeric, errors='coerce')

    rows = numbers.notna().any(axis=1).to_numpy()
    numbers = numbers.loc[rows]
    labels = [label for label, keep in zip(labels, rows) if keep]
    columns = numbers.notna().any(axis=0).to_numpy()
    numbers = numbers.loc[:, columns]
    headers = [header for header, keep in zip(headers, columns) if keep]

    values = numbers.to_numpy(dtype='float64', copy=False)
    readings = [[None if pd.isna(v) else float(v) for v in row] for row in values]
    return readings, [str(h) for h in headers], [str(label) for label in labels]


def _find_daq_origin(probe: pd.DataFrame) -> Optional[Tuple[int, int]]:
    """Row and column of the 'Radial Idx' corner marker, if this is a Form 265 DAQ export."""
    for r in range(len(probe)):
        for c in range(min(probe.shape[1], PROBE_COLUMNS)):
            value = probe.iat[r, c]
            if isinstance(value, str) and value.strip().lower() == RADIAL_MARKER:
                return r, c
    return None


def _read_daq(content: bytes, engine: str, marker_row: int, marker_col: int) -> pd.DataFrame:
    """
    Marker row: axial positions from two columns right. Below the marker: the
    radial index, its position (mm) one column right, then the readings.
    """
    sheet = pd.read_excel(io.BytesIO(content), header=None, engine=engine)
    label_col, first_col = marker_col + 1, marker_col + 2
    axial = sheet.iloc[marker_row, first_col:].to_numpy()
    radial = sheet.iloc[marker_row + 1:, label_col].to_numpy()
    grid = sheet.iloc[marker_row + 1:, first_col:].to_numpy()

    rows, columns = pd.notna(radial), pd.notna(axial)   # a labelled position is real; the rest is legend
    grid, radial, axial = grid[rows][:, columns], radial[rows], axial[columns]
    measured = np.array([str(v).strip().lower() != AGGREGATE_LABEL for v in radial], dtype=bool)
    grid, radial = grid[measured], radial[measured]
    if grid.size == 0:
        raise UnreadableFile('the DAQ export has no measurement rows')

    frame = pd.DataFrame(grid.T, columns=[str(v) for v in radial])
    frame.insert(0, 'Position', axial)
    return frame


# ------------------------------------------------------------------ all layouts
def _finalise(frame: pd.DataFrame) -> Tuple[list, List[str], np.ndarray]:
    """Row labels, unique column headers and readings, without the aggregate or empty rows and columns."""
    labels = frame.iloc[:, 0].tolist()
    names = [str(c) for c in frame.columns[1:]]
    numbers = pd.DataFrame(frame.iloc[:, 1:].to_numpy()).apply(pd.to_numeric, errors='coerce')

    aggregate = np.array([n.strip().lower() == AGGREGATE_LABEL for n in names], dtype=bool)
    columns = numbers.notna().any(axis=0).to_numpy() & ~aggregate
    numbers = numbers.loc[:, columns]
    names = [n for n, keep in zip(names, columns) if keep]
    rows = numbers.notna().any(axis=1).to_numpy()
    numbers = numbers.loc[rows]
    labels = [label for label, keep in zip(labels, rows) if keep]
    if numbers.shape[0] == 0 or numbers.shape[1] == 0:
        raise UnreadableFile('no readings found - check the layout (headers on row 7, or a DAQ export)')

    # As one column, as v1 stored them: whole and fractional positions together read 8.0, not 8
    return pd.Series(labels).tolist(), _unique(names), numbers.to_numpy(dtype='float64')


def _unique(names: List[str]) -> List[str]:
    """Blank headers become Nan1, Nan2, ...; a repeated header gets _1, _2, ..."""
    seen, out, blanks = {}, [], 0
    for name in names:
        if name == '' or name.lower() == 'nan':
            blanks += 1
            out.append(f'Nan{blanks}')
        elif name in seen:
            seen[name] += 1
            out.append(f'{name}_{seen[name]}')
        else:
            seen[name] = 0
            out.append(name)
    return out
