from io import BytesIO
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font
from typing import List, Optional, Tuple
from app.models.bands import Band

def dataframe_to_xlsx_bytes(df: pd.DataFrame, bands: List[Band]) -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = "Grid"
    ws.append([str(c) for c in df.columns])

    fill_cache = {}
    font_cache = {"white": Font(color="FFFFFFFF"), "black": Font(color="FF000000")}
    def style_for_value(v: float):
        for i, b in enumerate(bands):
            if v >= b.lo and (v <= b.hi if i == len(bands)-1 else v < b.hi):
                bg_hex = "FF" + b.bg.upper()
                fg_hex = "FF" + b.fg.upper() if b.fg else None
                if bg_hex not in fill_cache:
                    fill_cache[bg_hex] = PatternFill("solid", fgColor=bg_hex)
                if fg_hex == "FFFFFFFF":
                    font = font_cache["white"]
                elif fg_hex == "FF000000":
                    font = font_cache["black"]
                else:
                    font = Font(color=fg_hex) if fg_hex else None
                return fill_cache[bg_hex], font
        return None, None

    for _, row in df.iterrows():
        ws.append([row[c] for c in df.columns])

    for r in range(2, ws.max_row + 1):
        for c in range(1, ws.max_column + 1):
            cell = ws.cell(row=r, column=c)
            try:
                v = float(cell.value)
            except Exception:
                continue
            fill, font = style_for_value(v)
            if fill: cell.fill = fill
            if font: cell.font = font

    bio = BytesIO()
    wb.save(bio)
    bio.seek(0)
    return bio.read()
