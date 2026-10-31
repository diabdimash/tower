"""
Regression tests for measurement-file ingestion.

Covers two bugs that shipped because single mode and batch mode each carried
their own copy of the parsing logic:

  1. A standard-layout workbook was detected as the special layout, because the
     probe tested cell E23 - which in a standard file is an ordinary
     measurement, so it always matched. Single mode silently kept roughly half
     the grid; batch mode, using a different probe, parsed the same file
     correctly.

  2. The special-layout branch skipped the row/column pruning the other
     branches get from _split_numeric_and_row_labels_simple, so header-only
     columns survived as all-NaN columns. On a real 2253x287 file, 221 of 286
     columns held no measurement, inflating the cleanliness cell count 4.5x
     and reporting 77% of the grid as empty.

Runnable either way:
    python -m pytest tests/test_ingest.py
    python tests/test_ingest.py
"""
import io
import sys
from pathlib import Path

import pandas as pd
from openpyxl import Workbook

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engine.corrosion.cleanliness import calculate_cleanliness
from app.utils.grid_parser import parse_measurement_file


# --------------------------------------------------------------- fixtures
def standard_xlsx(n_rows, n_cols):
    """Headers on row 7 from column B, row labels down column A from row 8."""
    wb = Workbook()
    ws = wb.active
    for r in range(1, 7):
        ws.cell(r, 1, f"meta{r}")
    for j in range(n_cols):
        ws.cell(7, 2 + j, f"C{j}")
    for i in range(n_rows):
        ws.cell(8 + i, 1, f"P{i}")
        for j in range(n_cols):
            ws.cell(8 + i, 2 + j, 10.0 + i * 0.1 + j * 0.01)
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def daq_xlsx(n_radial, n_axial, average_row=True, legend_rows=286,
             marker_row=21, marker_col=2, gap_every=0):
    """
    A Form 265 DAQ export, modelled on RUN_DAQ_0040_PIN__20231204_100127.xlsx.

    Layout, using that file's real geometry:
        row 20        'Axial Idx' in column D, axial indices from column E
        row 21        'WT (mm)' | 'Color Scale' | 'Radial Idx' | 'mm' | axial mm ->
        rows 22..     colour-scale legend in columns A/B, radial index in C,
                      radial mm in D, measurements from column E
        last label    'Average' - an aggregate, not a measurement

    legend_rows is the trap this whole module exists for: the colour-scale
    legend in columns A/B runs far past the last measurement row (286 vs 65 in
    the real file), so the sheet's used range badly overstates the grid.

    marker_row/marker_col shift the whole block to prove the parser locates the
    grid rather than relying on fixed offsets.
    """
    wb = Workbook()
    ws = wb.active
    r0, c0 = marker_row + 1, marker_col + 1        # openpyxl is 1-based

    ws.cell(1, 1, "Form 265")
    ws.cell(1, 2, "Wall Thickness Map")

    ws.cell(r0 - 1, c0 + 1, "Axial Idx")
    for j in range(n_axial):
        ws.cell(r0 - 1, c0 + 2 + j, j + 1)

    ws.cell(r0, c0 - 2, "WT (mm)")
    ws.cell(r0, c0 - 1, "Color Scale")
    ws.cell(r0, c0, "Radial Idx")                  # the corner marker
    ws.cell(r0, c0 + 1, "mm")
    for j in range(n_axial):
        ws.cell(r0, c0 + 2 + j, 6.0 * (j + 1))     # axial position, mm

    for i in range(n_radial):
        ws.cell(r0 + 1 + i, c0, i + 1)
        ws.cell(r0 + 1 + i, c0 + 1, 24.9 * (i + 1))
        for j in range(n_axial):
            if gap_every and (i * n_axial + j) % gap_every == 0:
                continue                            # genuine dropout
            ws.cell(r0 + 1 + i, c0 + 2 + j, 20.0 + i * 0.1 + j * 0.01)

    if average_row:
        r = r0 + 1 + n_radial
        ws.cell(r, c0 + 1, "Average")
        for j in range(n_axial):
            ws.cell(r, c0 + 2 + j, 99.0)

    # colour-scale legend, running well past the measurement rows
    for i in range(legend_rows):
        ws.cell(r0 + 1 + i, c0 - 2, 14.0 + i * 0.05)
        ws.cell(r0 + 1 + i, c0 - 1, i * 0.1)

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def csv_bytes(n_rows, n_cols):
    """7 preamble lines, header line, then label + measurements per line."""
    lines = [f"preamble,{i}" for i in range(7)]
    lines.append("Position," + ",".join(f"C{j}" for j in range(n_cols)))
    for i in range(n_rows):
        vals = ",".join(f"{10.0 + i * 0.1 + j * 0.01:.3f}" for j in range(n_cols))
        lines.append(f"P{i},{vals}")
    return ("\n".join(lines) + "\n").encode()


def cells(df):
    """Cell count exactly as the cleanliness call sites compute it."""
    return calculate_cleanliness(df.iloc[:, 1:].values.tolist()).total_cells


# ------------------------------------------------------------------ tests
def test_standard_xlsx_keeps_every_measurement():
    """Bug 1: the standard layout must not be parsed as the special layout."""
    df = parse_measurement_file(standard_xlsx(30, 60), "f.xlsx")
    assert df.shape == (60, 31)
    assert cells(df) == 30 * 60


def test_standard_xlsx_at_main_tube_width():
    df = parse_measurement_file(standard_xlsx(30, 165), "f.xlsx")
    assert cells(df) == 30 * 165


def test_daq_export_is_transposed_to_axial_rows():
    """64 radial x 200 axial in the sheet becomes 200 rows x 64 measurements."""
    df = parse_measurement_file(daq_xlsx(64, 200), "f.xlsx")
    assert df.shape == (200, 65)
    assert cells(df) == 200 * 64


def test_colour_scale_legend_does_not_inflate_the_grid():
    """
    Bug 2: the legend in columns A/B runs to row 286 while only 64 radial
    positions carry measurements. Trusting the used range previously produced
    221 all-empty columns and reported ~77% of the grid as empty.
    """
    df = parse_measurement_file(daq_xlsx(64, 200, legend_rows=286), "f.xlsx")
    stats = calculate_cleanliness(df.iloc[:, 1:].values.tolist())
    assert df.shape[1] - 1 == 64
    assert stats.total_cells == 200 * 64
    assert stats.original_empty == 0
    assert stats.partial_cleanliness_pct == 100.0


def test_average_row_is_excluded():
    """The instrument's aggregate row is not a measurement."""
    df = parse_measurement_file(daq_xlsx(64, 200, average_row=True), "f.xlsx")
    assert "Average" not in [str(c) for c in df.columns]
    assert df.shape[1] - 1 == 64


def test_genuine_dropouts_are_still_counted_as_empty():
    """Pruning must remove phantom columns without hiding real dropouts."""
    df = parse_measurement_file(daq_xlsx(64, 200, gap_every=23), "f.xlsx")
    stats = calculate_cleanliness(df.iloc[:, 1:].values.tolist())
    assert stats.total_cells == 200 * 64
    assert stats.original_empty > 0
    assert stats.partial_cleanliness_pct < 100.0


def test_grid_is_located_not_hardcoded():
    """The same export shifted down and right must parse identically."""
    a = parse_measurement_file(daq_xlsx(64, 200), "f.xlsx")
    b = parse_measurement_file(daq_xlsx(64, 200, marker_row=27, marker_col=5), "f.xlsx")
    assert a.shape == b.shape
    assert list(a.columns) == list(b.columns)


def test_no_all_nan_columns_survive_parsing():
    df = parse_measurement_file(daq_xlsx(64, 200), "f.xlsx")
    assert df.iloc[:, 1:].isna().all(axis=0).sum() == 0


def test_csv_orientation_is_unchanged():
    """CSV arrives already oriented and must not be transposed."""
    df = parse_measurement_file(csv_bytes(40, 60), "f.csv")
    assert df.shape == (40, 61)
    assert cells(df) == 40 * 60


def test_unsupported_extension_raises():
    try:
        parse_measurement_file(b"x", "f.txt")
    except ValueError:
        return
    raise AssertionError("expected ValueError for unsupported file type")


if __name__ == "__main__":
    failures = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print(f"PASS  {name}")
            except Exception as exc:
                failures += 1
                print(f"FAIL  {name}: {type(exc).__name__}: {exc}")
    print(f"\n{'ALL PASS' if not failures else str(failures) + ' FAILED'}")
    sys.exit(1 if failures else 0)
