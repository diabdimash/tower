import io
import numpy as np
import pandas as pd
import os
from datetime import datetime

# Column D of the special-layout files carries an aggregate row labelled
# 'Average'. It is not a measurement and must not reach the grid.
AGGREGATE_LABEL = 'average'

# Rows read when sniffing an Excel file's layout. Deep enough that a DAQ export
# with a longer-than-usual preamble still exposes its grid marker; the real
# exports put it on row 22. A missed marker falls back to the standard parser
# and silently mangles the grid, so err on the generous side.
PROBE_ROWS = 40

# Corner marker of the measurement grid in Form 265 DAQ exports.
RADIAL_MARKER = 'radial idx'


def _split_numeric_and_row_labels_simple(df_all: pd.DataFrame):
    # (0,0) is the row-label header; row 0 are column headers; col 0 are row labels
    
    
    # debug_dir = "debug_output"
    # if not os.path.exists(debug_dir):
    #     os.makedirs(debug_dir)
    
    # timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    # debug_file = os.path.join(debug_dir, f"split_debug_{timestamp}.txt")
    
    # with open(debug_file, 'w') as f:
    #     f.write("SPLIT FUNCTION DEBUG\n")
    #     f.write("=" * 80 + "\n")
    #     f.write(f"df_all shape: {df_all.shape}\n")
    #     f.write(f"First 5x5 of df_all:\n{df_all.iloc[:5, :5]}\n")
    #     f.write(f"\nRow 0 (should be headers): {df_all.iloc[0, :10].tolist()}\n")
    #     f.write(f"Col 0 (should be row labels): {df_all.iloc[:10, 0].tolist()}\n")
            

    row_label_name = 'Position'  # or extract from df_all.iat[0,0] if present

    # Get headers from row 0 (skip the first cell which is the corner)
    col_headers = df_all.iloc[0, 1:].astype(str).str.strip().tolist()
    
    # Get row labels from column 0 (skip the first cell)
    row_labels = df_all.iloc[1:, 0].astype(str).str.strip().fillna('').tolist()
    
    # Get numeric data starting from [1,1]
    num = df_all.iloc[1:, 1:].apply(pd.to_numeric, errors='coerce')
    
    # Rest of the function remains the same...
    # optional: drop completely empty rows/cols in the numeric block
    row_mask = num.notna().any(axis=1).to_numpy()
    num = num.loc[row_mask]
    row_labels = [lbl for lbl, keep in zip(row_labels, row_mask) if keep]

    col_mask = num.notna().any(axis=0).to_numpy()
    num = num.loc[:, col_mask]
    col_headers = [h for h, keep in zip(col_headers, col_mask) if keep]

    # to grid (NaN -> None)
    arr = num.to_numpy(dtype='float64', copy=False)
    grid_mm = [[(None if pd.isna(v) else float(v)) for v in row] for row in arr]

    return grid_mm, col_headers, row_labels, row_label_name


# ===========================================================================
# Upload ingestion - single entry point for every measurement file
#
# Both upload paths (single mode's grid screen and batch mode's
# DatasetStore.save_from_bytes) call parse_measurement_file. They used to
# carry separate copies of this logic that disagreed about which layout a
# workbook was in, so the same file parsed differently in the two screens.
# ===========================================================================

def _excel_engine(filename: str) -> str:
    """Reader for this workbook. Legacy .xls needs xlrd; openpyxl cannot read it."""
    return 'xlrd' if filename.lower().endswith('.xls') else 'openpyxl'


def _find_daq_origin(probe: pd.DataFrame):
    """
    Locate the measurement grid in a Form 265 DAQ export.

    These sheets label their own axes. The cell reading 'Radial Idx' sits at the
    corner of the grid:

        <Radial Idx> | <mm>     | axial position labels ->
        1            | 24.9     | measurements ->
        2            | 49.8     | measurements ->

    So from that one cell everything else follows: the radial (circumferential)
    labels are one column right, the measurements start two columns right and
    one row down, and the axial labels run along the marker's own row.

    Returns (marker_row, marker_col) or None if this is not a DAQ export.

    Offsets are derived rather than hardcoded because the surrounding preamble
    is not fixed. Testing a fixed cell such as E23 does not work: in a standard
    workbook E23 is an ordinary measurement, so a fixed probe matches every file.
    """
    max_r = len(probe)
    max_c = min(probe.shape[1], 12)
    for r in range(max_r):
        for c in range(max_c):
            value = probe.iat[r, c]
            if isinstance(value, str) and value.strip().lower() == RADIAL_MARKER:
                return r, c
    return None


def _parse_daq_excel(content: bytes, engine: str, marker_row: int, marker_col: int) -> pd.DataFrame:
    """
    Read a Form 265 DAQ export into the canonical orientation.

    The grid is stored rotated (radial down, axial across) and is transposed so
    that rows become axial positions, matching the CSV files.

    Extents come from the axis labels, not from the sheet's used range: columns
    A and B carry a colour-scale legend that runs hundreds of rows past the last
    measurement, and trusting the used range is what previously produced
    hundreds of phantom all-empty columns.
    """
    full = pd.read_excel(io.BytesIO(content), header=None, engine=engine)

    label_col = marker_col + 1        # radial position in mm
    first_col = marker_col + 2        # first measurement column

    axial = full.iloc[marker_row, first_col:].to_numpy()
    radial = full.iloc[marker_row + 1:, label_col].to_numpy()
    grid = full.iloc[marker_row + 1:, first_col:].to_numpy()

    # A labelled axis position is a real one; everything else is legend or padding.
    keep_rows = pd.notna(radial)
    keep_cols = pd.notna(axial)
    grid = grid[keep_rows][:, keep_cols]
    radial = radial[keep_rows]
    axial = axial[keep_cols]

    # The trailing 'Average' row is an aggregate, not a measurement.
    is_aggregate = np.array([str(v).strip().lower() == AGGREGATE_LABEL for v in radial])
    grid = grid[~is_aggregate]
    radial = radial[~is_aggregate]

    if grid.size == 0:
        raise ValueError("DAQ export contains no measurement rows")

    df = pd.DataFrame(grid.T, columns=[str(v) for v in radial])
    df.insert(0, 'Position', axial)
    return df


def _finalise(df: pd.DataFrame) -> pd.DataFrame:
    """
    Coerce measurements to numbers, drop what is not a measurement, and make
    the column names safe.

    Dropped: the 'Average' aggregate column, columns holding no measurement at
    all, and rows holding no measurement at all. Empty columns are dropped
    rather than kept as NaN because they otherwise inflate the cell count that
    cleanliness divides by, which understates the quality of every grid.

    Operates positionally throughout - the raw column names are not unique
    (blank labels repeat), so name-based selection is unsafe here.
    """
    labels = df.iloc[:, 0].tolist()
    label_col = str(df.columns[0])
    names = [str(c) for c in df.columns[1:]]

    # Integer columns keep this frame addressable while names are still dirty.
    num = pd.DataFrame(df.iloc[:, 1:].to_numpy()).apply(pd.to_numeric, errors='coerce')

    is_aggregate = np.array([n.strip().lower() == AGGREGATE_LABEL for n in names])
    has_data = num.notna().any(axis=0).to_numpy()
    keep_cols = has_data & ~is_aggregate

    num = num.loc[:, keep_cols]
    names = [n for n, keep in zip(names, keep_cols) if keep]

    keep_rows = num.notna().any(axis=1).to_numpy()
    num = num.loc[keep_rows]
    labels = [lbl for lbl, keep in zip(labels, keep_rows) if keep]

    if num.shape[0] == 0 or num.shape[1] == 0:
        raise ValueError(
            "No measurement data found in file - check the layout "
            "(expected headers on row 7 or row 22)"
        )

    # Blank and duplicate headers would collide once this becomes a DataFrame.
    seen = {}
    safe_names = []
    blanks = 0
    for name in names:
        if name == '' or name.lower() == 'nan':
            blanks += 1
            safe_names.append(f'Nan{blanks}')
        elif name in seen:
            seen[name] += 1
            safe_names.append(f'{name}_{seen[name]}')
        else:
            seen[name] = 0
            safe_names.append(name)

    out = pd.DataFrame(num.to_numpy(), columns=safe_names)
    out.insert(0, label_col, labels)
    return out


def parse_measurement_file(content: bytes, filename: str) -> pd.DataFrame:
    """
    Parse an uploaded measurement file into the canonical grid layout:
    first column = position labels, remaining columns = circumferential
    measurements.

    Accepts .csv, .xlsx and .xls. Raises ValueError on anything else.
    """
    name = filename.lower()

    if name.endswith('.csv'):
        df_all = pd.read_csv(io.BytesIO(content), header=None, skiprows=7, engine='python')
        grid_mm, col_headers, row_labels, row_label_name = _split_numeric_and_row_labels_simple(df_all)
        # CSV already arrives in the canonical orientation.
        df = pd.DataFrame(grid_mm, columns=[str(h) for h in col_headers])
        df.insert(0, str(row_label_name), row_labels)

    elif name.endswith(('.xlsx', '.xls')):
        engine = _excel_engine(filename)
        probe = pd.read_excel(io.BytesIO(content), header=None, nrows=PROBE_ROWS, engine=engine)

        origin = _find_daq_origin(probe)
        if origin is not None:
            df = _parse_daq_excel(content, engine, *origin)
        else:
            df_all = pd.read_excel(io.BytesIO(content), header=None, skiprows=6, engine=engine)
            grid_mm, col_headers, row_labels, row_label_name = _split_numeric_and_row_labels_simple(df_all)
            # Excel arrives rotated relative to CSV.
            grid = np.array(grid_mm, dtype=object).T
            df = pd.DataFrame(grid, columns=[str(h) for h in row_labels])
            df.insert(0, 'Position', col_headers)

    else:
        raise ValueError(f"Unsupported file type: {filename}")

    return _finalise(df)