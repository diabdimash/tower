# app/components/grids/ut_grid.py
from typing import List, Tuple, Callable, Optional, Any
from nicegui import ui
from app.models.bands import Band, DEFAULT_BANDS
from app.styles.ag_dynamic_css import inject_band_css_initial, update_cell_css_after

DECIMALS = 3

def build_grid(
    dataset_id: str,
    headers: List[str],
    bands: Optional[List[Band]] = None,
) -> Tuple[Any, Callable[[int], None], Callable[[], None]]:
    """Returns (grid, apply_cell_scale(percent), flush_now())."""
    bands = bands or DEFAULT_BANDS

    label_header = str(headers[0])
    data_headers = [str(h) for h in headers[1:]]

    # ---- Color-band rules (client-side) ----
    cell_class_rules = {}
    for i, b in enumerate(bands):
        op = '<=' if i == len(bands) - 1 else '<'
        cell_class_rules[f'band{i}'] = (
            f'(typeof value === "number") && (value >= {b.lo}) && (value {op} {b.hi})'
        )

    # ---- Columns ----
    col_defs = [
        {'field': '_rid', 'hide': True, 'colId': '_rid'},
        {
            'field': 'label',
            'headerName': label_header,
            'headerTooltip': label_header,
            'pinned': 'left',
            'width': 160,
            'resizable': True,
            'sortable': True,
            'headerClass': 'hdr-label',
            'editable': False,
            'colId': 'label',
        },
    ]
    for idx, hdr in enumerate(data_headers):
        fid = f'c{idx}'
        col_defs.append({
            'field': fid,
            'headerName': hdr,
            'headerTooltip': hdr,
            'editable': True,
            'type': 'numericColumn',
            'cellDataType': 'number',
            'cellClassRules': cell_class_rules,
            'cellClass': 'num',
            'width': 100,
            'resizable': True,
            'sortable': True,
            'headerClass': 'hdr-data',
            'colId': fid,
            ':valueParser': (
                "p => {"
                "  const raw = (p.newValue ?? '').toString().trim();"
                "  if (raw === '') return p.oldValue;"
                "  const v = parseFloat(raw.replace(',', '.'));"
                "  return Number.isFinite(v) ? v : p.oldValue;"
                "}"
            ),
            ':valueFormatter': (
                "(p) => {"
                "  if (p.value == null || isNaN(p.value)) return '';"
                "  const dp = (window.UT_FMT && typeof window.UT_FMT.decimals==='number') ? window.UT_FMT.decimals : 3;"
                "  try { return Number(p.value).toLocaleString(undefined,{maximumFractionDigits:dp, minimumFractionDigits:3}); }"
                "  catch(_) { return String(p.value); }"
                "}"
            ),
        })

    # ---- Grid ----
    with ui.element('div').props('id="gridbox"').classes('w-full h-[80vh] p-2'):
        inject_band_css_initial(bands)

        grid = ui.aggrid({
            'columnDefs': col_defs,
            'defaultColDef': {
                'sortable': True,
                'resizable': True,
                'cellClassRules': cell_class_rules,
                ':tooltipValueGetter': "(p) => (p.value == null ? '' : String(p.value))",
            },
            'rowHeight': 28,
            'headerHeight': 28,
            'animateRows': True,
            ':getRowId': '(p) => String(p.data._rid)',
            'rowModelType': 'infinite',
            'cacheBlockSize': 200,
            'maxBlocksInCache': 5,
            ':datasource': f"""{{
              getRows: async function(params) {{
                try {{
                  const start = params.startRow || 0;
                  const end = params.endRow || start + 200;
                  const q = new URLSearchParams({{ start: String(start), end: String(end) }});
                  const res = await fetch('/api/grid/{dataset_id}/rows?' + q);
                  const json = await res.json();
                  params.successCallback(json.rows, json.lastRow);
                }} catch (e) {{
                  console.error(e);
                  params.failCallback();
                }}
              }}
            }}"""
        }).classes('w-full h-full ag-theme-alpine rounded-lg shadow-md')

        # # ---- gridReady: capture Grid API (columnApi is absent in your build)
        # grid.on('gridReady', lambda _: grid.run_grid_method("""
        # g => {
        #   try {
        #     window.UT_AG = { api: (g?.api ?? g) };
        #     console.log('[UT] gridReady via g: api captured', !!window.UT_AG.api);
        #   } catch (err) { console.error('stash api failed', err); }
        # }
        # """))

        # # ---- load patch client (micro-batched optimistic patches)
        # ui.run_javascript(f"""
        #   (async () => {{
        #     try {{
        #       const mod = await import('/static/js/patch_client.js');
        #       window.UT = window.UT || {{}};
        #       window.UT.PC = window.UT.PC || mod.UT.PC;
        #       window.UT.PC.init('{dataset_id}', {{ debounceMs: 250 }});
        #       if (window.UT_AG?.api) window.UT.PC.setGridApi(window.UT_AG.api);
        #     }} catch (err) {{
        #       console.error('patch_client load failed', err);
        #     }}
        #   }})();
        # """)

        # ---- gridReady: capture Grid API AND initialize patch client
        grid.on('gridReady', lambda _: grid.run_grid_method(f"""
        g => {{
          try {{
            window.UT_AG = {{ api: (g?.api ?? g) }};
            console.log('[UT] gridReady via g: api captured', !!window.UT_AG.api);
            
            // Initialize patch client after grid is ready
            (async () => {{
              try {{
                console.log('[UT] Loading patch_client...');
                const mod = await import('/static/js/patch_client.js');
                window.UT = window.UT || {{}};
                window.UT.PC = mod.UT.PC;
                console.log('[UT] patch_client loaded:', !!window.UT.PC);
                
                window.UT.PC.init('{dataset_id}', {{ debounceMs: 250 }});
                
                if (window.UT_AG?.api) {{
                  window.UT.PC.setGridApi(window.UT_AG.api);
                  console.log('[UT] Grid API linked to patch client');
                }}
              }} catch (err) {{
                console.error('[UT] patch_client init failed', err);
              }}
            }})();
            
          }} catch (err) {{ 
            console.error('[UT] gridReady failed', err); 
          }}
        }}
        """))

        # ---- optimistic patches on edit (enqueue to batch client)
        # js_patch = """
        # e => {
        #   const rid = String(e?.data?._rid ?? '');
        #   const colId = e?.column?.getColId?.() ?? e?.colDef?.colId ?? null;
        #   const newValue = e?.newValue ?? null;
        #   if (window.UT?.PC) {
        #     window.UT.PC.enqueue({
        #       rid,
        #       col: colId,
        #       value: (newValue === '' ? null : Number(newValue))
        #     });
        #   }
        # }
        # """
        # grid.on('cellValueChanged', lambda _: None, js_handler=js_patch)
        # ---- optimistic patches on edit (enqueue to batch client)
        js_patch = """
        e => {
          console.log('[UT] cellValueChanged event:', e);
          
          const rid = String(e?.data?._rid ?? e?.rowId ?? '');
          const colId = e?.colId ?? e?.column?.getColId?.() ?? e?.colDef?.colId ?? null;
          const newValue = e?.newValue ?? null;
          
          console.log('[UT] Extracted:', {rid, colId, newValue});
          console.log('[UT] window.UT?.PC exists?', !!window.UT?.PC);
          
          if (window.UT?.PC) {
            console.log('[UT] Calling enqueue...');
            window.UT.PC.enqueue({
              rid,
              col: colId,
              value: (newValue === '' ? null : Number(newValue))
            });
          } else {
            console.error('[UT] window.UT.PC is not available!');
          }
        }
        """
        grid.on('cellValueChanged', lambda _: None, js_handler=js_patch)

        # ---- flush helper (pre-calc / navigation)
        def flush_now():
            ui.run_javascript("window.UT?.PC?.flush()")

        # ---- sizing with NO columnApi: update colDefs widths and set heights
        def apply_cell_scale(
            scale_pct: int,
            excel_ratio: float = 1.6,   # data col width = ratio * rowHeight
            label_ratio: float = 2.2,   # label col width = ratio * rowHeight
            base_font: int = 12,
        ) -> None:
            s = max(1, int(scale_pct)) / 100.0
            font_px  = max(6,  int(base_font * s))
            row_h    = max(font_px + 4, int(28 * s))
            header_h = max(font_px + 6, int(28 * s))
            hdr_data_px  = max(8,  int(font_px - 3))
            hdr_label_px = font_px

            data_w  = max(40, int(row_h * excel_ratio))
            label_w = max(80, int(row_h * label_ratio))

            # 1) Heights via Grid API (supported in infinite model)
            grid.run_grid_method(
                """
                g => {
                  try {
                    const api = g?.api ?? g;
                    api?.setGridOption?.('rowHeight', ROW_H);
                    api?.setGridOption?.('headerHeight', HDR_H);
                    api?.refreshHeader?.();
                    api?.redrawRows?.();
                  } catch(e) { console.warn('height set failed', e); }
                }
                """.replace("ROW_H", str(row_h)).replace("HDR_H", str(header_h))
            )

            # 2) Widths: re-apply columnDefs with updated width for each column (no columnApi)
            #    We retry a few times until api is captured, then set widths in one batch.
            col_ids = ['label'] + [f'c{j}' for j in range(len(data_headers))]
            ui.run_javascript(
              """
          (function sizeCols(attempt){
            const api = window.UT_AG?.api;
            if (!api) {
              if ((attempt || 0) < 20) return setTimeout(() => sizeCols((attempt||0)+1), 50);
              console.warn('[UT] widths: Grid API not ready after retries');
              return;
            }

            const ids    = IDS_JSON;
            const labelW = LABEL_W;
            const dataW  = DATA_W;
            const isData = (id) => id !== 'label';

            console.log('[UT] target widths ->', { labelW, dataW, ids });

            let applied = false;

            // 1) Try the modern, columnApi-free method
            try {
              if (typeof api.applyColumnState === 'function') {
                const state = ids.map(id => ({
                  colId: id,
                  width: isData(id) ? dataW : labelW,
                }));
                api.applyColumnState({ state, applyOrder: false });
                applied = true;
              }
            } catch (e) {
              console.warn('[UT] applyColumnState failed', e);
            }

            // 2) Fallback: rebuild columnDefs and apply
            if (!applied) {
              try {
                const defs = (api.getColumnDefs && api.getColumnDefs()) || [];
                const idSet = new Set(ids);
                for (const d of defs) {
                  if (!d) continue;
                  const id = d.colId || d.field || '';
                  if (!idSet.has(id)) continue;
                  d.width = isData(id) ? dataW : labelW;
                  if ('flex' in d) delete d.flex;          // prevent flex from overriding
                  // don't force a tiny minWidth; let AG theme defaults apply
                }
                if (typeof api.setGridOption === 'function') {
                  api.setGridOption('columnDefs', defs);
                } else if (typeof api.setColumnDefs === 'function') {
                  api.setColumnDefs(defs);
                }
              } catch (e) {
                console.error('[UT] setGridOption(columnDefs) fallback failed', e);
              }
            }

            // 3) Nudge header layout & log actual DOM widths after paint
            requestAnimationFrame(() => {
              try { api.refreshHeader?.(); } catch(_) {}
              setTimeout(() => {
                const nodes = document.querySelectorAll('#gridbox .ag-header-cell[col-id]');
                const out = [];
                nodes.forEach(el => out.push({ id: el.getAttribute('col-id') || '', clientWidth: el.clientWidth }));
                console.log('[UT] header cell widths (DOM):', out);
              }, 0);
            });
          })(0);
          """
              .replace("IDS_JSON", __import__('json').dumps(col_ids))
              .replace("LABEL_W", str(label_w))
              .replace("DATA_W", str(data_w))
          )

            # 3) CSS for text metrics & ellipsis (no overlap)
            update_cell_css_after(
                font_px=font_px,
                row_h=row_h,
                header_h=header_h,
                hdr_label_px=hdr_label_px,
                hdr_data_px=hdr_data_px,
            )

            # 4) width-aware number formatting (optional)
            ui.run_javascript("""
              window.UT_FMT = window.UT_FMT || {};
              (function(){
                const w = DATA_W;
                let dp = 3;
                if (w < 70) dp = 0; else if (w < 90) dp = 1; else if (w < 110) dp = 2;
                window.UT_FMT.decimals = dp;
              })();
            """.replace("DATA_W", str(data_w)))

        # initial formatting (100%) - run after gridReady to ensure API captured
        grid.on('gridReady', lambda _: apply_cell_scale(100))

        return grid, apply_cell_scale, flush_now
