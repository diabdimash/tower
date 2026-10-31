# app/styles/ag_dynamic_css.py
from typing import List, Optional
from nicegui import ui
from app.models.bands import Band


def band_css_rules(bands: List[Band]) -> str:
    rules = []
    for i, b in enumerate(bands):
        fg = b.fg or ('FFFFFF' if b.bg in ['000000', '0000FF', 'A349A4'] else '000000')
        rules.append(
            f'.ag-theme-alpine .band{i} {{'
            f'  background-color: #{b.bg} !important;'
            f'  color: #{fg} !important;'
            f'  font-weight: 500;'
            f'}}'
        )
    return "\n".join(rules)


def inject_band_css_initial(bands: List[Band]) -> None:
    ui.add_head_html(f'<style id="band-css">{band_css_rules(bands)}</style>')


def replace_band_css_after(bands: List[Band]) -> None:
    rules = band_css_rules(bands).replace('\\', '\\\\').replace('`', '\\`')
    ui.run_javascript(f"""
    (function(){{
      const css = `{rules}`;
      let el = document.getElementById('band-css');
      if(!el) {{ el = document.createElement('style'); el.id = 'band-css'; document.head.appendChild(el); }}
      el.textContent = css;
    }})();
    """)


def update_cell_css_after(font_px: int, row_h: int, header_h: int,
                          hdr_label_px: Optional[int] = None,
                          hdr_data_px: Optional[int] = None) -> None:
    hdr_label_px = hdr_label_px or font_px
    hdr_data_px  = hdr_data_px or max(8, font_px - 3)
    ui.run_javascript(f"""
    (function(){{
      const css = `
        #gridbox .ag-cell {{
          font-size: {font_px}px;
          line-height: {row_h}px;
          display: flex; align-items: center;
          white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
          padding-left: 8px; padding-right: 8px;
        }}
        #gridbox .ag-cell.num {{
          font-variant-numeric: tabular-nums;
          font-family: ui-monospace, Menlo, Consolas, "Liberation Mono", monospace;
        }}
        #gridbox .ag-header {{
          height: {header_h}px !important; overflow: hidden;
        }}
        #gridbox .ag-header-cell, #gridbox .ag-header-group-cell {{
          line-height: {header_h}px; overflow: hidden;
        }}
        #gridbox .ag-header-cell-text {{
          font-size: {hdr_data_px}px;
          white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
          display: block; max-width: 100%;
        }}
        #gridbox .hdr-label .ag-header-cell-text {{ font-size: {hdr_label_px}px; }}
        #gridbox .hdr-data  .ag-header-cell-text {{ font-size: {hdr_data_px}px; }}
        #gridbox .ag-pinned-left-header, #gridbox .ag-pinned-left-cols-container {{
          overflow: visible;
        }}
      `;
      let el = document.getElementById('agcellcss');
      if(!el) {{ el = document.createElement('style'); el.id='agcellcss'; document.head.appendChild(el); }}
      el.textContent = css;
    }})();
    """)
