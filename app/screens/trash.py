


# from typing import Dict, Optional, List, Tuple
# from nicegui import ui
# from ..screens import screen
# from ..components.nav import nav_header
# from ..components.command_palette import install_command_palette
# from ..services.calc_engine import CalcInputs, CalcEngine, MM_PER_IN
# import asyncio, queue, math

# BLUE = 'blue-input'


# @screen('/calc')
# def calc_screen(ctx):
#     """3-column calc page: Inputs | Results | Chart + LML/Global table - VBA parity."""
#     # ---------- NAV / PALETTE ----------
#     dsid = getattr(getattr(ctx, 'state', None), 'current_dataset_id', None)
#     nav_header(active='calc', dataset_id=dsid)
#     install_command_palette()

#     # ---------- styles ----------
#     ui.add_head_html("""
#     <style>
#       .sticky-toolbar { position: sticky; top: 56px; z-index: 15; }
#       .sticky-toolbar .toolbar { background:#fff; padding:6px 10px; border-bottom:1px solid #e5e7eb; }
#       .blue-input input { background:#eaf2ff !important; }
#       .kpi { padding:6px 0; border-bottom:1px dashed #eee; }
#       .kpi:last-child { border-bottom:none; }
#       .muted { color:#6b7280; }
#       .mono  { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace; }
#       .card-title { font-size: 13px; font-weight: 600; color:#4b5563; }
#     </style>
#     """)

#     # ---------- engine / state ----------
#     engine = CalcEngine()
#     inputs = CalcInputs()
#     values: Dict[str, ui.number] = {}
#     outputs: Dict[str, ui.label] = {}
#     metric_meta: Dict[str, tuple] = {}
#     _lml_tbl_ref = {'tbl': None}
#     _lml_chart_ref = {'chart': None}

#     # ---------- sticky toolbar ----------
#     with ui.element('div').classes('sticky-toolbar'):
#         with ui.row().classes('toolbar items-center justify-between'):
#             ui.label('Calculation Form').classes('text-sm text-gray-600')
#             with ui.row().classes('items-center gap-3'):
#                 grid_info = ui.label('-').classes('text-xs muted mono')
#                 mode_slider = ui.slider(min=0, max=1, step=1, value=1) \
#                     .props('snap markers') \
#                     .classes('w-40')
#                 mode_lbl = ui.label('Global').classes('text-xs text-gray-600')

#                 def _sync_mode_lbl(_):
#                     mode_lbl.set_text('Global' if int(mode_slider.value) == 1 else 'Local')
#                     _toggle_window_cards()

#                 mode_slider.on('change', _sync_mode_lbl)
#                 status_lbl = ui.label('Waiting for input…').classes('text-xs text-gray-500')
#                 pb = ui.linear_progress(value=0.0).props('rounded').classes('w-56').style('min-width:220px')
#                 calc_btn = ui.button('Calculate').props('outline')
#                 ui.button('Back to Grid',
#                           on_click=lambda: ui.run_javascript("window.location.assign('/')"),
#                           ).props('outline')

#     # ---------- helpers ----------
#     def _derive_c_mm(grid: list[list[float]] | None,
#                     ext_in: float, int_in: float, t_nom_in: float,
#                     default_bins: int = 64) -> float:
#         """Arc length per circumferential bin at the inner wall.
#         Assumes equal-angle bins. Chooses the 'circ' dimension as the
#         smaller of (rows, cols) if grid is present; else falls back to default_bins.
#         c_mm = π * D_in_mm / N"""
#         # inner diameter in mm (prefer explicit internal dia; else ext-2*nominal)
#         if (int_in or 0) > 0:
#             d_in_mm = float(int_in) * MM_PER_IN
#         else:
#             d_in_mm = max(0.0, (float(ext_in) - 2.0 * float(t_nom_in)) * MM_PER_IN)

#         # number of circumferential bins
#         if grid and len(grid) and len(grid[0]):
#             n_rows, n_cols = len(grid), len(grid[0])
#             N = min(n_rows, n_cols)          # robust guess (rows are usually the circ dim)
#         else:
#             N = default_bins

#         if d_in_mm <= 0 or N <= 0:
#             return 0.0
#         return math.pi * d_in_mm / N
    
#     def metric(label: str, unit: str = '', *keys: str, digits: int = 3) -> None:
#         canonical = keys[0] if keys else (
#             label.lower().replace(' ', '_').replace('.', '').replace('(', '').replace(')', '').replace("'", "")
#         )
#         with ui.row().classes('items-center justify-between kpi'):
#             ui.label(label).classes('text-[13px] text-gray-600')
#             val_lbl = ui.label('-').classes('text-[13px] font-semibold')
#         outputs[canonical] = val_lbl
#         metric_meta[canonical] = (unit, digits, keys or (canonical,))

#     def push_results(out: Dict[str, float]) -> None:
#         for key, (unit, digits, aliases) in metric_meta.items():
#             v = next((out[a] for a in aliases if a in out and out[a] is not None), None)
#             if v is None or (isinstance(v, float) and not math.isfinite(v)):
#                 outputs[key].set_text('-')
#             else:
#                 try:
#                     txt = f'{float(v):.{digits}f}'
#                 except Exception:
#                     txt = str(v)
#                 outputs[key].set_text((txt + (f' {unit}' if unit else '')).strip())

#     def _round3(x): return None if x is None else round(float(x), 3)

#     # ---------- layout (three columns) ----------
#     with ui.element('div').classes('w-full max-w-[1920px] mx-auto'):
#         with ui.row().classes('w-full gap-6 px-3 mt-2 items-start flex-wrap'):
#             # COL 1: INPUTS
#             with ui.column().classes('basis-[620px] shrink-0 max-w-full gap-3'):
#                 # CARD 1 - Pipe & Material
#                 with ui.card().classes('w-full'):
#                     ui.label('Pipe & Material').classes('card-title')
#                     with ui.grid(columns=3).classes('gap-2 w-full'):
#                         values['pipe_type'] = ui.select(
#                             options=['Main Pipe', 'Auxiliary Line'],
#                             value=inputs.pipe_type, label='Select Pipe Type'
#                         ).classes(BLUE)

#                         values['external_diameter_in'] = ui.number(
#                             value=inputs.external_diameter_in, min=0, step=0.001, label='External Diameter (in)'
#                         ).classes(BLUE)
#                         values['internal_diameter_in'] = ui.number(
#                             value=inputs.internal_diameter_in, min=0, step=0.001, label='Internal Diameter (in)'
#                         ).classes(BLUE)
#                         values['nominal_wall_in'] = ui.number(
#                             value=inputs.nominal_wall_in, min=0, step=0.001, label='Nominal Wall thickness (in)'
#                         ).classes(BLUE)

#                         # Reference WT = nominal * 25.4 (read-only)
#                         values['reference_wall_thickness_mm'] = ui.number(
#                             value=_round3(inputs.nominal_wall_in * MM_PER_IN), min=0,
#                             label='Reference Wall Thickness (mm)'
#                         ).props('readonly').classes(BLUE)

#                         values['loss_mm'] = ui.number(
#                             value=inputs.loss_mm, min=0, step=0.001,
#                             label='Loss (longitudinal and circumferential) (mm)'
#                         ).classes(BLUE)

#                         # corrosion rates (GML mirrors LML; GML read-only)
#                         values['corrosion_rate_lml_mm_per_yr'] = ui.number(
#                             value=inputs.corrosion_rate_lml_mm_per_yr, min=0, step=0.001,
#                             label='Corrosion rate (LML) (mm/yr)'
#                         ).classes(BLUE)
#                         values['corrosion_rate_gml_mm_per_yr'] = ui.number(
#                             value=_round3(inputs.corrosion_rate_lml_mm_per_yr), min=0,
#                             label='Corrosion rate (GML) (mm/yr)'
#                         ).props('readonly').classes(BLUE)

#                         # spacings
#                         values['s_mm'] = ui.number(
#                             value=inputs.s_mm, min=0, step=0.001, label='s (mm)'
#                         ).classes(BLUE)
#                         # values['c_factor'] = ui.number(
#                         #     value=inputs.c_factor, min=0, step=0.001, label='c (mm)'
#                         # ).classes(BLUE)
#                         values['c_factor'] = ui.number(
#                             value=inputs.c_factor, min=0, step=0.001,
#                             label='c (mm) - auto (π·D_in/N)'
#                         ).props('readonly').classes(BLUE)

#                 # CARD 2 - Loads & Design
#                 with ui.card().classes('w-full'):
#                     ui.label('Loads & Design').classes('card-title')
#                     with ui.grid(columns=3).classes('gap-2 w-full'):
#                         values['internal_design_pressure_psi'] = ui.number(
#                             value=inputs.internal_design_pressure_psi, min=0, step=0.001,
#                             label='Internal Design Pressure (psi)'
#                         ).classes(BLUE)
#                         values['allowable_stress_psi'] = ui.number(
#                             value=inputs.allowable_stress_psi, min=0, step=0.001,
#                             label='Allowable stress based on Yield capacity (psi)'
#                         ).classes(BLUE)
#                         values['yield_capacity_psi'] = ui.number(
#                             value=inputs.yield_capacity_psi, min=0, step=0.001,
#                             label='Yield capacity (psi)'
#                         ).classes(BLUE)

#                         values['axial_tension_kips'] = ui.number(
#                             value=inputs.axial_tension_kips, min=0, step=0.001,
#                             label='Axial Tension at collapse location (kips)'
#                         ).classes(BLUE)
#                         values['bending_mx_ft_kips'] = ui.number(
#                             value=inputs.bending_mx_ft_kips, min=0, step=0.001,
#                             label='Bending Moment at critical location for CF M(x) (ft-kips)'
#                         ).classes(BLUE)
#                         values['bending_my_ft_kips'] = ui.number(
#                             value=inputs.bending_my_ft_kips, min=0, step=0.001,
#                             label='Bending Moment at critical location for CF M(y) (ft-kips)'
#                         ).classes(BLUE)

#                         values['rsfa'] = ui.number(
#                             value=inputs.rsfa, min=0, max=10, step=0.001, label='RSFa'
#                         ).classes(BLUE)
#                         values['weld_efficiency_ec'] = ui.number(
#                             value=inputs.weld_efficiency_ec, min=0, max=1, step=0.001,
#                             label='Circumferential weld joint efficiency, Ec'
#                         ).classes(BLUE)
#                         values['years_service'] = ui.number(
#                             value=inputs.years_service, min=0, step=0.001, label='Years of Service'
#                         ).classes(BLUE)

#                 # CARD 3 - Circumferential Flaw (von Mises table) + groove depth
#                 with ui.card().classes('w-full'):
#                     ui.label('Circumferential Flaw (loads & geometry)').classes('card-title')
#                     with ui.grid(columns=3).classes('gap-2 w-full'):
#                         values['groove_angle_deg'] = ui.number(
#                             value=inputs.groove_angle_deg, min=0, step=0.001,
#                             label="θ' (Groove angle section) (deg)"
#                         ).classes(BLUE)
#                         values['groove_depth_mm'] = ui.number(
#                             value=inputs.groove_depth_mm, min=0,
#                             label='Groove Depth (mm) used in CF check'
#                         ).props('readonly').classes(BLUE)

#                     ui.separator().classes('my-2')

#                     ui.label('von Mises loads table (used only by CF)').classes('text-xs text-gray-500')

#                     with ui.grid(columns=4).classes('gap-2 w-full'):
#                         ui.label('').classes('muted')
#                         ui.label('Tension (kips)').classes('muted')
#                         ui.label('bending moment (ft-kips)').classes('muted')
#                         ui.label('internal pressure (psi)').classes('muted')

#                         ui.label('von Mises (Top)').classes('muted')
#                         values['von_mises_top_tension_kips'] = ui.number(
#                             value=inputs.von_mises_top_tension_kips, min=0, step=0.001
#                         ).classes(BLUE)
#                         values['von_mises_top_bending_ft_kips'] = ui.number(
#                             value=inputs.von_mises_top_bending_ft_kips, min=0, step=0.001
#                         ).classes(BLUE)
#                         values['von_mises_top_pressure_psi'] = ui.number(
#                             value=inputs.von_mises_top_pressure_psi, min=0, step=0.001
#                         ).classes(BLUE)

#                         ui.label('von Mises (Bottom)').classes('muted')
#                         values['von_mises_bottom_tension_kips'] = ui.number(
#                             value=inputs.von_mises_bottom_tension_kips, min=0, step=0.001
#                         ).classes(BLUE)
#                         values['von_mises_bottom_bending_ft_kips'] = ui.number(
#                             value=inputs.von_mises_bottom_bending_ft_kips, min=0, step=0.001
#                         ).classes(BLUE)
#                         values['von_mises_bottom_pressure_psi'] = ui.number(
#                             value=inputs.von_mises_bottom_pressure_psi, min=0, step=0.001
#                         ).classes(BLUE)

#                 # CARD 4 - Hydrostatics inputs
#                 with ui.card().classes('w-full'):
#                     ui.label('Hydrostatics (inputs)').classes('card-title')
#                     with ui.grid(columns=3).classes('gap-2 w-full'):
#                         values['top_internal_pressure_psi'] = ui.number(
#                             value=inputs.top_internal_pressure_psi, min=0, step=0.001,
#                             label='Top internal pressure (psi)'
#                         ).classes(BLUE)
#                         values['internal_mud_ppg'] = ui.number(
#                             value=inputs.internal_mud_ppg, min=0, step=0.001,
#                             label='Internal Mud (ppg)'
#                         ).classes(BLUE)
#                         values['water_depth_ft'] = ui.number(
#                             value=inputs.water_depth_ft, min=0, step=0.001,
#                             label='Water depth (ft)'
#                         ).classes(BLUE)

#                 # CARD 5 - Analysis options (Local/Global WT Data box)
#                 local_card = ui.card().classes('w-full')
#                 with local_card:
#                     ui.label('WT Data - Local (LML) options').classes('card-title')
#                     with ui.grid(columns=4).classes('gap-2 w-full'):
#                         values['axial_lml_col_size'] = ui.number(value=30, min=1, step=1,
#                                                                  label='Axial LML column size (−)').classes(BLUE)
#                         values['collapse_lml_col_size'] = ui.number(value=30, min=1, step=1,
#                                                                     label='Collapse LML column size (−)').classes(BLUE)
#                         values['von_mises_lml_col_size'] = ui.number(value=30, min=1, step=1,
#                                                                      label='von Mises LML column size (−)').classes(BLUE)
#                         values['burst_lml_col_size'] = ui.number(value=30, min=1, step=1,
#                                                                  label='Burst LML column size (−)').classes(BLUE)

#                 global_card = ui.card().classes('w-full')
#                 with global_card:
#                     ui.label('WT Data - Global options').classes('card-title')
#                     with ui.grid(columns=3).classes('gap-2 w-full'):
#                         values['global_window_points'] = ui.number(
#                             value=30, min=0, step=1, label='Global window (pts; 0=full)'
#                         ).classes(BLUE)
#                         values['global_window_step_points'] = ui.number(
#                             value=15, min=0, step=1, label='No overlapping cells (for GLOBAL) (pts)'
#                         ).classes(BLUE)
#                         values['global_no_overlap'] = ui.number(
#                             value=0, min=0, max=1, step=1, label='No overlap toggle (0/1)'
#                         ).classes(BLUE)
#                         values['global_start_col_points'] = ui.number(
#                             value=0, min=0, step=1, label='Global start column (pts)'
#                         ).classes(BLUE)

#             # COL 2: RESULTS (sticky)
#             with ui.column().classes('w-[420px] shrink-0 max-w-full gap-3'):
#                 with ui.card().classes('w-full sticky top-[108px]'):
#                     ui.label('Results').classes('card-title')

#                     metric('Min req. WT', 'mm', 'min_req_wt_mm', 'min_required_wt_mm', 'min_req_wt')
#                     metric('Loss (longitudinal and circumferential)', 'mm', 'loss_mm')
#                     metric('Reference Wall Thickness', 'mm', 'reference_wall_thickness_mm')
#                     metric('Collapse Pressure (calculated in WT assessment)', 'psi', 'collapse_pressure_psi')
#                     metric('Bottom internal pressure (mud)', 'psi', 'bottom_internal_pressure_mud_psi')
#                     metric('Bottom external pressure (water)', 'psi', 'bottom_external_pressure_water_psi')
#                     metric('Differential pressure', 'psi', 'differential_pressure_psi')

#                     ui.separator()
#                     ui.label('Detail (Internal Pressure)').classes('text-xs text-gray-500 mt-1')
#                     metric('IP Remaining life', 'yr', 'ip_remaining_life_years', digits=3)
#                     metric('IP RSFmin', '', 'ip_rsf_min', digits=3)
#                     metric('IP RSFa limit', '', 'ip_rsfa_limit', digits=3)
#                     metric('IP MAWP', 'psi', 'ip_mawp_psi', digits=3)

#                     ui.label('Detail (External Collapse)').classes('text-xs text-gray-500 mt-2')
#                     metric('EP Remaining life', 'yr', 'ep_remaining_life_years', digits=3)
#                     metric('EP Safety Factor', '', 'ep_safety_factor', digits=3)

#                     ui.label('Detail (Circumferential Flaw)').classes('text-xs text-gray-500 mt-2')
#                     metric('CF Remaining life', 'yr', 'cf_remaining_life_years', digits=3)
#                     metric('CF Safety Factor', '', 'cf_safety_factor', digits=3)
#                     metric('CF Max Stress', 'MPa', 'cf_maximum_stress_mpa', digits=3)
#                     metric('CF Hoop Stress', 'MPa', 'cf_sigma_circumferential_mpa', digits=3)

#             # COL 3: CHART then LML TABLE
#             with ui.column().classes('w-[620px] grow max-w-full gap-3'):
#                 with ui.card().classes('w-full'):
#                     ui.label('LML / Global Remaining Life Results').classes('card-title')
#                     chart = ui.echart({
#                         'tooltip': {'trigger': 'axis'},
#                         'legend': {'top': 6, 'left': 'center'},
#                         'grid':   {'left': 64, 'right': 24, 'top': 64, 'bottom': 44},
#                         'xAxis': [{'type': 'category',
#                                    'name': 'Longitudinal Distance (mm)',
#                                    'nameLocation': 'middle',
#                                    'nameGap': 30,
#                                    'axisLabel': {'margin': 12},
#                                    'data': []}],
#                         'yAxis': [{'type': 'value',
#                                    'name': 'Remaining Life (years)',
#                                    'nameLocation': 'middle',
#                                    'nameGap': 52,
#                                    'axisLabel': {'margin': 10}}],
#                         'series': [
#                             {'type': 'line', 'name': 'Tension/BM & Int. Pressure (Bottom)', 'data': [], 'showSymbol': True, 'symbol': 'circle', 'smooth': False},
#                             {'type': 'line', 'name': 'Collapse Pressure (Longitudinal)',     'data': [], 'showSymbol': True, 'symbol': 'circle', 'smooth': False},
#                             {'type': 'line', 'name': 'Tension (Top)',                         'data': [], 'showSymbol': True, 'symbol': 'circle', 'smooth': False},
#                             {'type': 'line', 'name': 'Burst Pressure (Longitudinal, Bottom)', 'data': [], 'showSymbol': True, 'symbol': 'circle', 'smooth': False},
#                         ],
#                     }).classes('w-full h-[400px]')
#                     _lml_chart_ref['chart'] = chart

#                 with ui.card().classes('w-full'):
#                     ui.label('Minimum Remaining Life table').classes('card-title')
#                     columns = [
#                         {'name': 'mode', 'label': 'Failure Modes', 'field': 'mode', 'align': 'left'},
#                         {'name': 'rl',   'label': 'Remaining Life (years)', 'field': 'rl', 'align': 'right'},
#                         {'name': 'pos',  'label': 'Block Start Position Along Longitudinal Direction (mm)', 'field': 'pos', 'align': 'right'},
#                     ]
#                     tbl = ui.table(columns=columns, rows=[]).classes('text-[13px]')
#                     _lml_tbl_ref['tbl'] = tbl

#     # ---------- helpers (visibility & derived fields) ----------
#     def _toggle_window_cards():
#         is_global = int(mode_slider.value) == 1
#         # local card visible only when Local mode
#         local_card.visible = not is_global
#         global_card.visible = is_global

#     def _recompute_derived_inputs():
#         """Mimic Excel formulas on the Input sheet; round to 3 dp and lock as needed."""
#         try:
#             # Reference WT = nominal * 25.4
#             ref_wt = round(float(values['nominal_wall_in'].value) * MM_PER_IN, 3)
#             values['reference_wall_thickness_mm'].value = ref_wt

#             # GML = LML
#             values['corrosion_rate_gml_mm_per_yr'].value = round(float(values['corrosion_rate_lml_mm_per_yr'].value), 3)

#             # Groove Depth = Nominal_mm - MinWall_mm - Loss_mm
#             grid = getattr(getattr(ctx, 'state', None), 'grid_mm', None)
#             t_nom_mm = float(values['nominal_wall_in'].value) * MM_PER_IN
#             # compute min wall like Excel WT Data (ignore <=0 or >2*Nominal)
#             wt_min = t_nom_mm
#             if grid and len(grid) and len(grid[0]):
#                 hi = 2.0 * max(0.0, t_nom_mm)
#                 for row in grid:
#                     for v in row:
#                         try:
#                             fv = float(v)
#                             if 0.0 < fv <= hi:
#                                 wt_min = min(wt_min, fv)
#                         except Exception:
#                             pass
#             loss = float(values['loss_mm'].value or 0.0)
#             gd = max(0.0, t_nom_mm - wt_min - loss)
#             values['groove_depth_mm'].value = round(gd, 3)

#             g = getattr(getattr(ctx, 'state', None), 'grid_mm', None)
#             c_auto = _derive_c_mm(
#                 g,
#                 float(values['external_diameter_in'].value or 0.0),
#                 float(values['internal_diameter_in'].value or 0.0),
#                 float(values['nominal_wall_in'].value or 0.0),
#                 default_bins=int(getattr(inputs, 'lml_row_size', 64) or 64),
#             )
#             values['c_factor'].value = round(c_auto, 3)
#             # VM bottom pressure rule for Main Pipe
#             # is_main = str(values['pipe_type'].value).lower().startswith('main')
#             # bottom_pressure = (
#             #     float(values['top_internal_pressure_psi'].value or 0.0)
#             #     + engine.psi_per_ft_mud_per_ppg * float(values['internal_mud_ppg'].value or 0.0) * float(values['water_depth_ft'].value or 0.0)
#             #     - engine.psi_per_ft_water * float(values['water_depth_ft'].value or 0.0)
#             # )
#             # vm_bottom = values['von_mises_bottom_pressure_psi']
#             # if is_main:
#             #     vm_bottom.value = round(bottom_pressure, 3)
#             #     vm_bottom.disable()
#             # else:
#             #     vm_bottom.enable()

#         except Exception:
#             pass

#     # mark-dirty (no auto-calc)
#     def mark_dirty(*_):
#         _recompute_derived_inputs()
#         status_lbl.set_text('Inputs changed - press Calculate')

#     for w in values.values():
#         w.on('change', mark_dirty)
#     mode_slider.on('change', mark_dirty)
#     _toggle_window_cards()
#     _recompute_derived_inputs()

#     # ---------- progress + updaters ----------
#     prog_q: "queue.Queue[tuple[float,str]]" = queue.Queue()

#     def _update_lml_table_and_chart(out: Dict[str, float]) -> None:
#         # ----- TABLE -----
#         tbl = _lml_tbl_ref['tbl']
#         if tbl:
#             mode = (out.get('mode') or out.get('analysis_mode') or '').lower()

#             if mode == 'global' and isinstance(out.get('windows'), list) and out['windows']:
#                 def _min_with_pos(key):
#                     best = None
#                     pos = None
#                     for w in out['windows']:
#                         v = w.get(key)
#                         if v is None:
#                             continue
#                         if best is None or (v < best):
#                             best = v
#                             pos = w.get('start_pos_mm')
#                     return best, pos

#                 rows = [
#                     {'mode': 'Collapse',
#                      'rl':  out.get('min_rl_collapse_years'),
#                      'pos': out.get('min_rl_collapse_pos_mm')},

#                     {'mode': 'Burst',
#                      'rl':  out.get('min_rl_burst_years'),
#                      'pos': out.get('min_rl_burst_pos_mm')},

#                     {'mode': 'Axial/BM/Internal Pressure',
#                      'rl':  (out.get('min_rl_cf_bottom_years')
#                              if (out.get('min_rl_cf_bottom_years') or 1e9) <= (out.get('min_rl_cf_top_years') or 1e9)
#                              else out.get('min_rl_cf_top_years')),
#                      'pos': (out.get('min_rl_cf_bottom_pos_mm')
#                              if (out.get('min_rl_cf_bottom_years') or 1e9) <= (out.get('min_rl_cf_top_years') or 1e9)
#                              else out.get('min_rl_cf_top_pos_mm'))},

#                     {'mode': 'Only Axial', 'rl': None, 'pos': None},
#                 ]
#             else:
#                 rows = [
#                     {'mode': 'Collapse',                   'rl': out.get('ep_remaining_life_years'), 'pos': None},
#                     {'mode': 'Burst',                      'rl': out.get('ip_remaining_life_years'), 'pos': None},
#                     {'mode': 'Axial/BM/Internal Pressure', 'rl': out.get('cf_remaining_life_years'), 'pos': None},
#                     {'mode': 'Only Axial',                 'rl': None,                                'pos': None},
#                 ]

#             # round 3 dp in table
#             for r in rows:
#                 if isinstance(r.get('rl'), (float, int)):
#                     r['rl'] = round(float(r['rl']), 3)
#                 if isinstance(r.get('pos'), (float, int)):
#                     r['pos'] = round(float(r['pos']), 3)

#             tbl.rows = rows
#             tbl.update()

#         # ----- CHART -----
#         ch = _lml_chart_ref['chart']
#         if not ch:
#             return

#         xs = out.get('positions_mm', []) or []
#         s_cf_bottom = out.get('series_cf_bottom_years', []) or []
#         s_collapse  = out.get('series_collapse_years', []) or []
#         s_cf_top    = out.get('series_cf_top_years', []) or []
#         s_burst     = out.get('series_burst_years', []) or []

#         opt = ch.options
#         if isinstance(opt.get('xAxis'), list) and opt['xAxis']:
#             opt['xAxis'][0]['data'] = xs
#         else:
#             opt['xAxis'] = [{'type': 'category', 'name': 'Longitudinal Distance (mm)', 'data': xs}]

#         opt.setdefault('series', [])
#         opt['series'].clear()
#         opt['series'].extend([
#             {'type': 'line', 'name': 'Tension/BM & Int. Pressure (Bottom)', 'data': s_cf_bottom, 'showSymbol': True, 'symbol': 'circle', 'smooth': False},
#             {'type': 'line', 'name': 'Collapse Pressure (Longitudinal)',    'data': s_collapse,  'showSymbol': True, 'symbol': 'circle', 'smooth': False},
#             {'type': 'line', 'name': 'Tension (Top)',                        'data': s_cf_top,   'showSymbol': True, 'symbol': 'circle', 'smooth': False},
#             {'type': 'line', 'name': 'Burst Pressure (Longitudinal, Bottom)','data': s_burst,    'showSymbol': True, 'symbol': 'circle', 'smooth': False},
#         ])
#         ch.update()

#     # ---------- calculate ----------
#     async def on_calculate_async():
#         data = {k: w.value for k, w in values.items()}
#         data['analysis_mode'] = 'global' if int(mode_slider.value) == 1 else 'local'
#         ins = CalcInputs.from_dict(data)
#         # keep visibility-specific flags
#         for k in ('axial_lml_col_size', 'collapse_lml_col_size', 'von_mises_lml_col_size', 'burst_lml_col_size',
#                   'global_window_points', 'global_window_step_points', 'global_no_overlap','global_start_col_points'):
#             if k in data:
#                 setattr(ins, k, data[k])

#         g = getattr(getattr(ctx, 'state', None), 'grid_mm', None)
#         grid_info.set_text(f'Using grid: {len(g)}×{len(g[0])}' if (g and len(g) and len(g[0]))
#                            else 'No grid attached (using nominal/reference values)')

#         c_auto = _derive_c_mm(
#             g,
#             float(values['external_diameter_in'].value or 0.0),
#             float(values['internal_diameter_in'].value or 0.0),
#             float(values['nominal_wall_in'].value or 0.0),
#             default_bins=int(getattr(inputs, 'lml_row_size', 64) or 64),
#         )
        
#         status_lbl.set_text('Calculating…')
#         calc_btn.disable()
#         pb.set_value(0.02)

#         def _progress(frac: float, label: str = ''):
#             try:
#                 prog_q.put_nowait((max(0.0, min(1.0, float(frac))), label or ''))
#             except Exception:
#                 pass

#         async def progress_drain():
#             while True:
#                 try:
#                     frac, _ = prog_q.get_nowait()
#                     pb.set_value(frac)
#                 except Exception:
#                     await asyncio.sleep(0.05)
#                 else:
#                     await asyncio.sleep(0)

#         drain_task = asyncio.create_task(progress_drain())
#         try:
#             out = await asyncio.to_thread(engine.compute, ins, g, ins.s_mm, c_auto, _progress)
#         finally:
#             drain_task.cancel()

#         # force 3 dp in prominent scalars that come from vba_port
#         for k in ('bottom_internal_pressure_mud_psi','bottom_external_pressure_water_psi',
#                   'differential_pressure_psi','ip_mawp_psi','ep_mawpr_psi'):
#             if k in out and isinstance(out[k], (float, int)):
#                 out[k] = round(float(out[k]), 3)

#         pb.set_value(1.0)
#         push_results(out)
#         _update_lml_table_and_chart(out)
#         status_lbl.set_text('Up to date')
#         calc_btn.enable()

#     for w in values.values():
#         w.on('blur', _recompute_derived_inputs)  # recalc on tab-out too

#     calc_btn.on('click', on_calculate_async)


from typing import Dict, Optional, List, Tuple, Any
from nicegui import ui
from ..screens import screen
from ..components.nav import nav_header
from ..components.command_palette import install_command_palette
from ..services.calc_engine import CalcInputs, CalcEngine, MM_PER_IN,PSI_PER_FT_WATER, PSI_PER_FT_MUD_PER_PPG
import asyncio, queue, math
from datetime import datetime
from ..components.grids.window_grid import create_grid_visualization
BLUE = 'blue-input'


@screen('/calc')
def calc_screen(ctx):
    # Storage for UI element references (needed to update tabs later)
    chart_instances = {
        'collapse': None,
        'burst': None,
        'cf_bottom': None,
        'cf_top': None
    }
    
    window_results_storage = {}
    analysis_ui_refs = {
        'collapse': {},
        'burst': {},
        'cf_bottom': {},
        'cf_top': {}
    }
    
    def setup_chart_click_events(chart_element, chart_name):
        """Setup click events for any chart."""
        js_code = f"""
            const chartEl = getElement({chart_element.id});
            if (chartEl && chartEl.chart) {{
                chartEl.chart.off('click');
                chartEl.chart.on('click', function(params) {{
                    if (params.componentType === 'series') {{
                        chartEl.$emit('series_click', {{
                            chartName: '{chart_name}',
                            dataIndex: params.dataIndex,
                            value: params.value,
                            name: params.name
                        }});
                    }}
                }});
                console.log('Click events configured for {chart_name}');
            }}
        """
        ui.run_javascript(js_code)

    """3-column calc page: Inputs | Results | Chart + LML/Global table - VBA parity."""
    # ---------- NAV / PALETTE ----------
    dsid = getattr(getattr(ctx, 'state', None), 'current_dataset_id', None)
    nav_header(active='calc', dataset_id=dsid)
    install_command_palette()


    # ---------- styles ----------
    ui.add_head_html("""
    <style>
      .sticky-toolbar { position: sticky; top: 56px; z-index: 15; }
      .sticky-toolbar .toolbar { background:#fff; padding:6px 10px; border-bottom:1px solid #e5e7eb; }
      .blue-input input { background:#eaf2ff !important; }
      .gray-input input { background:#f3f4f6 !important; }
      .kpi { padding:6px 0; border-bottom:1px dashed #eee; }
      .kpi:last-child { border-bottom:none; }
      .muted { color:#6b7280; }
      .mono  { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace; }
      .card-title { font-size: 13px; font-weight: 600; color:#4b5563; }
    </style>
    """)

    # ---------- engine / state ----------
    engine = CalcEngine()
    inputs = CalcInputs()
    values: Dict[str, ui.number] = {}
    outputs: Dict[str, ui.label] = {}
    metric_meta: Dict[str, tuple] = {}
    _lml_tbl_ref = {'tbl': None}
    _lml_chart_ref = {'chart': None}
    _last_run_analyses = {'analyses': None}

    # ---------- sticky toolbar ----------
    with ui.element('div').classes('sticky-toolbar'):
        with ui.row().classes('toolbar items-center justify-between'):
            ui.label('Calculation Form').classes('text-sm text-gray-600')
            with ui.row().classes('items-center gap-3'):
                grid_info = ui.label('-').classes('text-xs muted mono')
                mode_slider = ui.slider(min=0, max=1, step=1, value=1) \
                    .props('snap markers') \
                    .classes('w-40')
                mode_lbl = ui.label('Global').classes('text-xs text-gray-600')

                def _sync_mode_lbl(_):
                    mode_lbl.set_text('Global' if int(mode_slider.value) == 1 else 'Local')
                    _toggle_window_cards()

                mode_slider.on('change', _sync_mode_lbl)
                status_lbl = ui.label('Waiting for input…').classes('text-xs text-gray-500')
                pb = ui.linear_progress(value=0.0).props('rounded').classes('w-56').style('min-width:220px')
                calc_btn = ui.button('Calculate').props('outline')
                ui.button('Back to Grid',
                          on_click=lambda: ui.run_javascript("window.location.assign('/')"),
                          ).props('outline')

    # ---------- Analysis Selection ----------
    with ui.card().classes('w-full mx-3 mb-3'):
        with ui.row().classes('items-center justify-between p-2'):
            ui.label('Select Analyses to Run').classes('text-sm font-semibold')
            with ui.row().classes('gap-4'):
                analysis_toggles = {
                    'collapse': ui.checkbox('Collapse', value=True),
                    'burst': ui.checkbox('Burst', value=True),
                    'cf_bottom': ui.checkbox('CF Bottom', value=True),
                    'cf_top': ui.checkbox('CF Top', value=True),
                }
        
    # ---------- Navigation Tabs (5 tabs total) ----------
    tab_refs = {}
    tabs_container = ui.element('div').classes('w-full')
    tabs_container.visible = False  # Initially hidden until calculation

    with tabs_container:
        with ui.tabs().classes('w-full') as tabs:
            tab_overview = ui.tab('Overview', icon='dashboard')
            tab_refs['overview'] = tab_overview
            
            tab_collapse = ui.tab('Collapse', icon='compress')
            tab_refs['collapse'] = tab_collapse
            tab_collapse.visible = False
            
            tab_burst = ui.tab('Burst', icon='expand')
            tab_refs['burst'] = tab_burst
            tab_burst.visible = False
            
            tab_cf_bottom = ui.tab('CF Bottom', icon='south')
            tab_refs['cf_bottom'] = tab_cf_bottom
            tab_cf_bottom.visible = False
            
            tab_cf_top = ui.tab('CF Top', icon='north')
            tab_refs['cf_top'] = tab_cf_top
            tab_cf_top.visible = False

    # with ui.tab_panels(tabs, value=tab_overview).classes('w-full'):
    with ui.tab_panels(tabs, value=tab_overview).classes('w-full') as tab_panels:
        
        # ---------- OVERVIEW TAB ----------
        with ui.tab_panel(tab_overview):
            # ... existing 3-column layout ...
            pass

        # ---------- COLLAPSE TAB ----------
        # with ui.tab_panel(tab_collapse):
        #     with ui.row().classes('w-full gap-4 p-4'):
        #         with ui.column().classes('w-96'):
        #             with ui.card():
        #                 ui.label('Collapse Analysis').classes('font-semibold mb-2')
        #                 with ui.column().classes('gap-2'):
        #                     with ui.row().classes('justify-between'):
        #                         ui.label('Collapse Pressure:').classes('text-sm')
        #                         collapse_pressure_lbl = ui.label('-').classes('font-mono')
        #                     with ui.row().classes('justify-between'):
        #                         ui.label('Axial Tension:').classes('text-sm')
        #                         collapse_tension_lbl = ui.label('-').classes('font-mono')
                    
        #             with ui.card().classes('mt-4'):
        #                 ui.label('Results').classes('font-semibold mb-2')
        #                 collapse_rl_lbl = ui.label('-').classes('text-3xl font-bold text-blue-600')
        #                 ui.label('years remaining life').classes('text-sm text-gray-500')
                        
        #                 ui.separator().classes('my-3')
                        
        #                 with ui.row().classes('justify-between'):
        #                     ui.label('Safety Factor:').classes('text-sm')
        #                     collapse_sf_lbl = ui.label('-').classes('font-mono')
        #                 with ui.row().classes('justify-between'):
        #                     ui.label('MAWPr:').classes('text-sm')
        #                     collapse_mawpr_lbl = ui.label('-').classes('font-mono')
                
        #         with ui.column().classes('flex-1'):
        #             with ui.card().classes('w-full'):
        #                 ui.label('Collapse Profile').classes('font-semibold mb-2')
        #                 collapse_chart = ui.echart({
        #                     'tooltip': {'trigger': 'axis'},
        #                     'grid': {'left': 60, 'right': 30, 'top': 40, 'bottom': 60},
        #                     'xAxis': {
        #                         'type': 'category',
        #                         'name': 'Longitudinal Distance (mm)',
        #                         'nameLocation': 'middle',
        #                         'nameGap': 35,
        #                         'data': []
        #                     },
        #                     'yAxis': {
        #                         'type': 'value',
        #                         'name': 'Remaining Life (years)',
        #                         'nameLocation': 'middle',
        #                         'nameGap': 40
        #                     },
        #                     'series': [{
        #                         'name': 'Collapse',
        #                         'type': 'line',
        #                         'data': [],
        #                         'itemStyle': {'color': '#3b82f6'},
        #                         'lineStyle': {'width': 2},
        #                         'areaStyle': {'opacity': 0.1}
        #                     }]
        #                 }).classes('w-full h-96')
                
        #         analysis_ui_refs['collapse'] = {
        #             'chart': collapse_chart,
        #             'rl_lbl': collapse_rl_lbl,
        #             'sf_lbl': collapse_sf_lbl,
        #             'mawpr_lbl': collapse_mawpr_lbl,
        #             'pressure_lbl': collapse_pressure_lbl,
        #             'tension_lbl': collapse_tension_lbl
        #         }
        # ---------- COLLAPSE TAB ----------
        with ui.tab_panel(tab_collapse):
            with ui.column().classes('w-full'):
                with ui.row().classes('w-full gap-4 p-4'):
                    with ui.column().classes('w-96'):
                        with ui.card():
                            ui.label('Collapse Analysis').classes('font-semibold mb-2')
                            with ui.column().classes('gap-2'):
                                with ui.row().classes('justify-between'):
                                    ui.label('Collapse Pressure:').classes('text-sm')
                                    collapse_pressure_lbl = ui.label('-').classes('font-mono')
                                with ui.row().classes('justify-between'):
                                    ui.label('Axial Tension:').classes('text-sm')
                                    collapse_tension_lbl = ui.label('-').classes('font-mono')
                        
                        with ui.card().classes('mt-4'):
                            ui.label('Results').classes('font-semibold mb-2')
                            collapse_rl_lbl = ui.label('-').classes('text-3xl font-bold text-blue-600')
                            ui.label('years remaining life').classes('text-sm text-gray-500')
                            
                            ui.separator().classes('my-3')
                            
                            with ui.row().classes('justify-between'):
                                ui.label('Safety Factor:').classes('text-sm')
                                collapse_sf_lbl = ui.label('-').classes('font-mono')
                            with ui.row().classes('justify-between'):
                                ui.label('MAWPr:').classes('text-sm')
                                collapse_mawpr_lbl = ui.label('-').classes('font-mono')
                    
                    with ui.column().classes('flex-1'):
                        # Just a container - chart will be created on demand
                        collapse_chart_container = ui.card().classes('w-full h-96')
                
                collapse_window_details = ui.card().classes('w-full mx-4 mb-4')
                collapse_window_details.style('display: none')
                with collapse_window_details:
                    collapse_window_container = ui.column().classes('gap-3')
            
            analysis_ui_refs['collapse'] = {
                'chart_container': collapse_chart_container,
                'rl_lbl': collapse_rl_lbl,
                'sf_lbl': collapse_sf_lbl,
                'mawpr_lbl': collapse_mawpr_lbl,
                'pressure_lbl': collapse_pressure_lbl,
                'tension_lbl': collapse_tension_lbl,
                'window_details': collapse_window_details,
                'window_container': collapse_window_container
            }

        # ---------- BURST TAB ----------
        # with ui.tab_panel(tab_burst):
        #     with ui.row().classes('w-full gap-4 p-4'):
        #         with ui.column().classes('w-96'):
        #             with ui.card():
        #                 ui.label('Burst Analysis').classes('font-semibold mb-2')
        #                 with ui.column().classes('gap-2'):
        #                     with ui.row().classes('justify-between'):
        #                         ui.label('Design Pressure:').classes('text-sm')
        #                         burst_pressure_lbl = ui.label('-').classes('font-mono')
        #                     with ui.row().classes('justify-between'):
        #                         ui.label('RSFa:').classes('text-sm')
        #                         burst_rsfa_lbl = ui.label('-').classes('font-mono')
                    
        #             with ui.card().classes('mt-4'):
        #                 ui.label('Results').classes('font-semibold mb-2')
        #                 burst_rl_lbl = ui.label('-').classes('text-3xl font-bold text-red-600')
        #                 ui.label('years remaining life').classes('text-sm text-gray-500')
                        
        #                 ui.separator().classes('my-3')
                        
        #                 with ui.row().classes('justify-between'):
        #                     ui.label('RSF min:').classes('text-sm')
        #                     burst_rsf_lbl = ui.label('-').classes('font-mono')
        #                 with ui.row().classes('justify-between'):
        #                     ui.label('RSFa limit:').classes('text-sm')
        #                     burst_rsfa_limit_lbl = ui.label('-').classes('font-mono')
        #                 with ui.row().classes('justify-between'):
        #                     ui.label('MAWP:').classes('text-sm')
        #                     burst_mawp_lbl = ui.label('-').classes('font-mono')
                
        #         with ui.column().classes('flex-1'):
        #             with ui.card().classes('w-full'):
        #                 ui.label('Burst Profile').classes('font-semibold mb-2')
        #                 burst_chart = ui.echart({
        #                     'tooltip': {'trigger': 'axis'},
        #                     'grid': {'left': 60, 'right': 30, 'top': 40, 'bottom': 60},
        #                     'xAxis': {
        #                         'type': 'category',
        #                         'name': 'Longitudinal Distance (mm)',
        #                         'nameLocation': 'middle',
        #                         'nameGap': 35,
        #                         'data': []
        #                     },
        #                     'yAxis': {
        #                         'type': 'value',
        #                         'name': 'Remaining Life (years)',
        #                         'nameLocation': 'middle',
        #                         'nameGap': 40
        #                     },
        #                     'series': [{
        #                         'name': 'Burst',
        #                         'type': 'line',
        #                         'data': [],
        #                         'itemStyle': {'color': '#ef4444'},
        #                         'lineStyle': {'width': 2},
        #                         'areaStyle': {'opacity': 0.1}
        #                     }]
        #                 }).classes('w-full h-96')
                
        #         analysis_ui_refs['burst'] = {
        #             'chart': burst_chart,
        #             'rl_lbl': burst_rl_lbl,
        #             'rsf_lbl': burst_rsf_lbl,
        #             'rsfa_limit_lbl': burst_rsfa_limit_lbl,
        #             'mawp_lbl': burst_mawp_lbl,
        #             'pressure_lbl': burst_pressure_lbl,
        #             'rsfa_lbl': burst_rsfa_lbl
        #         }
        # ---------- BURST TAB ----------
        with ui.tab_panel(tab_burst):
            with ui.column().classes('w-full'):
                with ui.row().classes('w-full gap-4 p-4'):
                    with ui.column().classes('w-96'):
                        with ui.card():
                            ui.label('Burst Analysis').classes('font-semibold mb-2')
                            with ui.column().classes('gap-2'):
                                with ui.row().classes('justify-between'):
                                    ui.label('Design Pressure:').classes('text-sm')
                                    burst_pressure_lbl = ui.label('-').classes('font-mono')
                                with ui.row().classes('justify-between'):
                                    ui.label('RSFa:').classes('text-sm')
                                    burst_rsfa_lbl = ui.label('-').classes('font-mono')
                        
                        with ui.card().classes('mt-4'):
                            ui.label('Results').classes('font-semibold mb-2')
                            burst_rl_lbl = ui.label('-').classes('text-3xl font-bold text-red-600')
                            ui.label('years remaining life').classes('text-sm text-gray-500')
                            
                            ui.separator().classes('my-3')
                            
                            with ui.row().classes('justify-between'):
                                ui.label('RSF min:').classes('text-sm')
                                burst_rsf_lbl = ui.label('-').classes('font-mono')
                            with ui.row().classes('justify-between'):
                                ui.label('RSFa limit:').classes('text-sm')
                                burst_rsfa_limit_lbl = ui.label('-').classes('font-mono')
                            with ui.row().classes('justify-between'):
                                ui.label('MAWP:').classes('text-sm')
                                burst_mawp_lbl = ui.label('-').classes('font-mono')
                    
                    with ui.column().classes('flex-1'):
                        # Just a container - chart will be created on demand
                        burst_chart_container = ui.card().classes('w-full h-96')
                
                burst_window_details = ui.card().classes('w-full mx-4 mb-4')
                burst_window_details.style('display: none')
                with burst_window_details:
                    burst_window_container = ui.column().classes('gap-3')
            
            analysis_ui_refs['burst'] = {
                'chart_container': burst_chart_container,
                'rl_lbl': burst_rl_lbl,
                'rsf_lbl': burst_rsf_lbl,
                'rsfa_limit_lbl': burst_rsfa_limit_lbl,
                'mawp_lbl': burst_mawp_lbl,
                'pressure_lbl': burst_pressure_lbl,
                'rsfa_lbl': burst_rsfa_lbl,
                'window_details': burst_window_details,
                'window_container': burst_window_container
            }

        # ---------- CF BOTTOM TAB ----------
        # with ui.tab_panel(tab_cf_bottom):
        #     with ui.row().classes('w-full gap-4 p-4'):
        #         with ui.column().classes('w-96'):
        #             with ui.card():
        #                 ui.label('CF Bottom Analysis').classes('font-semibold mb-2')
        #                 ui.label('von Mises Bottom Loads').classes('text-xs text-gray-500 mb-2')
        #                 with ui.column().classes('gap-2'):
        #                     with ui.row().classes('justify-between'):
        #                         ui.label('Tension:').classes('text-sm')
        #                         cf_bot_tension_lbl = ui.label('-').classes('font-mono')
        #                     with ui.row().classes('justify-between'):
        #                         ui.label('Bending:').classes('text-sm')
        #                         cf_bot_bending_lbl = ui.label('-').classes('font-mono')
        #                     with ui.row().classes('justify-between'):
        #                         ui.label('Pressure:').classes('text-sm')
        #                         cf_bot_pressure_lbl = ui.label('-').classes('font-mono')
                    
        #             with ui.card().classes('mt-4'):
        #                 ui.label('Results').classes('font-semibold mb-2')
        #                 cf_bot_rl_lbl = ui.label('-').classes('text-3xl font-bold text-green-600')
        #                 ui.label('years remaining life').classes('text-sm text-gray-500')
                        
        #                 ui.separator().classes('my-3')
                        
        #                 with ui.row().classes('justify-between'):
        #                     ui.label('Safety Factor:').classes('text-sm')
        #                     cf_bot_sf_lbl = ui.label('-').classes('font-mono')
        #                 with ui.row().classes('justify-between'):
        #                     ui.label('Max Stress:').classes('text-sm')
        #                     cf_bot_stress_lbl = ui.label('-').classes('font-mono')
                
        #         with ui.column().classes('flex-1'):
        #             with ui.card().classes('w-full'):
        #                 ui.label('CF Bottom Profile').classes('font-semibold mb-2')
        #                 cf_bot_chart = ui.echart({
        #                     'tooltip': {'trigger': 'axis'},
        #                     'grid': {'left': 60, 'right': 30, 'top': 40, 'bottom': 60},
        #                     'xAxis': {
        #                         'type': 'category',
        #                         'name': 'Longitudinal Distance (mm)',
        #                         'nameLocation': 'middle',
        #                         'nameGap': 35,
        #                         'data': []
        #                     },
        #                     'yAxis': {
        #                         'type': 'value',
        #                         'name': 'Remaining Life (years)',
        #                         'nameLocation': 'middle',
        #                         'nameGap': 40
        #                     },
        #                     'series': [{
        #                         'name': 'CF Bottom',
        #                         'type': 'line',
        #                         'data': [],
        #                         'itemStyle': {'color': '#10b981'},
        #                         'lineStyle': {'width': 2},
        #                         'areaStyle': {'opacity': 0.1}
        #                     }]
        #                 }).classes('w-full h-96')
                
        #         analysis_ui_refs['cf_bottom'] = {
        #             'chart': cf_bot_chart,
        #             'rl_lbl': cf_bot_rl_lbl,
        #             'sf_lbl': cf_bot_sf_lbl,
        #             'stress_lbl': cf_bot_stress_lbl,
        #             'tension_lbl': cf_bot_tension_lbl,
        #             'bending_lbl': cf_bot_bending_lbl,
        #             'pressure_lbl': cf_bot_pressure_lbl
        #         }
        # ---------- CF BOTTOM TAB ----------
        # ---------- CF BOTTOM TAB ----------
        with ui.tab_panel(tab_cf_bottom):
            with ui.column().classes('w-full'):
                with ui.row().classes('w-full gap-4 p-4'):
                    with ui.column().classes('w-96'):
                        with ui.card():
                            ui.label('CF Bottom Analysis').classes('font-semibold mb-2')
                            ui.label('von Mises Bottom Loads').classes('text-xs text-gray-500 mb-2')
                            with ui.column().classes('gap-2'):
                                with ui.row().classes('justify-between'):
                                    ui.label('Tension:').classes('text-sm')
                                    cf_bot_tension_lbl = ui.label('-').classes('font-mono')
                                with ui.row().classes('justify-between'):
                                    ui.label('Bending:').classes('text-sm')
                                    cf_bot_bending_lbl = ui.label('-').classes('font-mono')
                                with ui.row().classes('justify-between'):
                                    ui.label('Pressure:').classes('text-sm')
                                    cf_bot_pressure_lbl = ui.label('-').classes('font-mono')
                        
                        with ui.card().classes('mt-4'):
                            ui.label('Results').classes('font-semibold mb-2')
                            cf_bot_rl_lbl = ui.label('-').classes('text-3xl font-bold text-green-600')
                            ui.label('years remaining life').classes('text-sm text-gray-500')
                            
                            ui.separator().classes('my-3')
                            
                            with ui.row().classes('justify-between'):
                                ui.label('Safety Factor:').classes('text-sm')
                                cf_bot_sf_lbl = ui.label('-').classes('font-mono')
                            with ui.row().classes('justify-between'):
                                ui.label('Max Stress:').classes('text-sm')
                                cf_bot_stress_lbl = ui.label('-').classes('font-mono')
                    
                    with ui.column().classes('flex-1'):
                        # Just a container - chart will be created on demand
                        cf_bot_chart_container = ui.card().classes('w-full h-96')
                
                cf_bot_window_details = ui.card().classes('w-full mx-4 mb-4')
                cf_bot_window_details.style('display: none')
                with cf_bot_window_details:
                    cf_bot_window_container = ui.column().classes('gap-3')
            
            analysis_ui_refs['cf_bottom'] = {
                'chart_container': cf_bot_chart_container,
                'rl_lbl': cf_bot_rl_lbl,
                'sf_lbl': cf_bot_sf_lbl,
                'stress_lbl': cf_bot_stress_lbl,
                'tension_lbl': cf_bot_tension_lbl,
                'bending_lbl': cf_bot_bending_lbl,
                'pressure_lbl': cf_bot_pressure_lbl,
                'window_details': cf_bot_window_details,
                'window_container': cf_bot_window_container
            }

        # ---------- CF TOP TAB ----------
        # with ui.tab_panel(tab_cf_top):
        #     with ui.row().classes('w-full gap-4 p-4'):
        #         with ui.column().classes('w-96'):
        #             with ui.card():
        #                 ui.label('CF Top Analysis').classes('font-semibold mb-2')
        #                 ui.label('von Mises Top Loads').classes('text-xs text-gray-500 mb-2')
        #                 with ui.column().classes('gap-2'):
        #                     with ui.row().classes('justify-between'):
        #                         ui.label('Tension:').classes('text-sm')
        #                         cf_top_tension_lbl = ui.label('-').classes('font-mono')
        #                     with ui.row().classes('justify-between'):
        #                         ui.label('Bending:').classes('text-sm')
        #                         cf_top_bending_lbl = ui.label('-').classes('font-mono')
        #                     with ui.row().classes('justify-between'):
        #                         ui.label('Pressure:').classes('text-sm')
        #                         cf_top_pressure_lbl = ui.label('-').classes('font-mono')
                    
        #             with ui.card().classes('mt-4'):
        #                 ui.label('Results').classes('font-semibold mb-2')
        #                 cf_top_rl_lbl = ui.label('-').classes('text-3xl font-bold text-amber-600')
        #                 ui.label('years remaining life').classes('text-sm text-gray-500')
                        
        #                 ui.separator().classes('my-3')
                        
        #                 with ui.row().classes('justify-between'):
        #                     ui.label('Safety Factor:').classes('text-sm')
        #                     cf_top_sf_lbl = ui.label('-').classes('font-mono')
        #                 with ui.row().classes('justify-between'):
        #                     ui.label('Max Stress:').classes('text-sm')
        #                     cf_top_stress_lbl = ui.label('-').classes('font-mono')
                
        #         with ui.column().classes('flex-1'):
        #             with ui.card().classes('w-full'):
        #                 ui.label('CF Top Profile').classes('font-semibold mb-2')
        #                 cf_top_chart = ui.echart({
        #                     'tooltip': {'trigger': 'axis'},
        #                     'grid': {'left': 60, 'right': 30, 'top': 40, 'bottom': 60},
        #                     'xAxis': {
        #                         'type': 'category',
        #                         'name': 'Longitudinal Distance (mm)',
        #                         'nameLocation': 'middle',
        #                         'nameGap': 35,
        #                         'data': []
        #                     },
        #                     'yAxis': {
        #                         'type': 'value',
        #                         'name': 'Remaining Life (years)',
        #                         'nameLocation': 'middle',
        #                         'nameGap': 40
        #                     },
        #                     'series': [{
        #                         'name': 'CF Top',
        #                         'type': 'line',
        #                         'data': [],
        #                         'itemStyle': {'color': '#f59e0b'},
        #                         'lineStyle': {'width': 2},
        #                         'areaStyle': {'opacity': 0.1}
        #                     }]
        #                 }).classes('w-full h-96')
                
        #         analysis_ui_refs['cf_top'] = {
        #             'chart': cf_top_chart,
        #             'rl_lbl': cf_top_rl_lbl,
        #             'sf_lbl': cf_top_sf_lbl,
        #             'stress_lbl': cf_top_stress_lbl,
        #             'tension_lbl': cf_top_tension_lbl,
        #             'bending_lbl': cf_top_bending_lbl,
        #             'pressure_lbl': cf_top_pressure_lbl
        #         }
        # ---------- CF TOP TAB ----------
        # ---------- CF TOP TAB ----------
        with ui.tab_panel(tab_cf_top):
            with ui.column().classes('w-full'):
                with ui.row().classes('w-full gap-4 p-4'):
                    with ui.column().classes('w-96'):
                        with ui.card():
                            ui.label('CF Top Analysis').classes('font-semibold mb-2')
                            ui.label('von Mises Top Loads').classes('text-xs text-gray-500 mb-2')
                            with ui.column().classes('gap-2'):
                                with ui.row().classes('justify-between'):
                                    ui.label('Tension:').classes('text-sm')
                                    cf_top_tension_lbl = ui.label('-').classes('font-mono')
                                with ui.row().classes('justify-between'):
                                    ui.label('Bending:').classes('text-sm')
                                    cf_top_bending_lbl = ui.label('-').classes('font-mono')
                                with ui.row().classes('justify-between'):
                                    ui.label('Pressure:').classes('text-sm')
                                    cf_top_pressure_lbl = ui.label('-').classes('font-mono')
                        
                        with ui.card().classes('mt-4'):
                            ui.label('Results').classes('font-semibold mb-2')
                            cf_top_rl_lbl = ui.label('-').classes('text-3xl font-bold text-amber-600')
                            ui.label('years remaining life').classes('text-sm text-gray-500')
                            
                            ui.separator().classes('my-3')
                            
                            with ui.row().classes('justify-between'):
                                ui.label('Safety Factor:').classes('text-sm')
                                cf_top_sf_lbl = ui.label('-').classes('font-mono')
                            with ui.row().classes('justify-between'):
                                ui.label('Max Stress:').classes('text-sm')
                                cf_top_stress_lbl = ui.label('-').classes('font-mono')
                    
                    with ui.column().classes('flex-1'):
                        # Just a container - chart will be created on demand
                        cf_top_chart_container = ui.card().classes('w-full h-96')
                
                cf_top_window_details = ui.card().classes('w-full mx-4 mb-4')
                cf_top_window_details.style('display: none')
                with cf_top_window_details:
                    cf_top_window_container = ui.column().classes('gap-3')
            
            analysis_ui_refs['cf_top'] = {
                'chart_container': cf_top_chart_container,
                'rl_lbl': cf_top_rl_lbl,
                'sf_lbl': cf_top_sf_lbl,
                'stress_lbl': cf_top_stress_lbl,
                'tension_lbl': cf_top_tension_lbl,
                'bending_lbl': cf_top_bending_lbl,
                'pressure_lbl': cf_top_pressure_lbl,
                'window_details': cf_top_window_details,
                'window_container': cf_top_window_container
            }

    def create_chart_if_needed(analysis_type: str):
        """Create chart when tab is activated."""
        print(f"DEBUG: create_chart_if_needed called for {analysis_type}")
        
        if chart_instances[analysis_type] is not None:
            print(f"DEBUG: Chart already exists for {analysis_type}")
            return  # Chart already exists
        
        refs = analysis_ui_refs[analysis_type]
        container = refs.get('chart_container')
        if not container:
            print(f"ERROR: No container for {analysis_type}")
            return
        
        print(f"DEBUG: Container found for {analysis_type}")
        
        # Get data if available
        x_data = []
        y_data = []
        if analysis_type in window_results_storage and window_results_storage[analysis_type]:
            windows = window_results_storage[analysis_type]
            x_data = [f"{w['position_mm']:.1f}" for w in windows]
            y_data = [w['remaining_life'] for w in windows]
            print(f"DEBUG: Found {len(windows)} windows for {analysis_type}")
        else:
            print(f"DEBUG: No data in window_results_storage for {analysis_type}")
        
        # Chart configs
        chart_configs = {
            'collapse': {'color': '#3b82f6', 'name': 'Collapse Profile'},
            'burst': {'color': '#ef4444', 'name': 'Burst Profile'},
            'cf_bottom': {'color': '#10b981', 'name': 'CF Bottom Profile'},
            'cf_top': {'color': '#f59e0b', 'name': 'CF Top Profile'}
        }
        
        config = chart_configs[analysis_type]
        
        # Create chart in container
        with container:
            container.clear()
            ui.label(config['name']).classes('font-semibold mb-2')
            
            chart = ui.echart({
                'tooltip': {
                    'trigger': 'axis',
                    'formatter': '''function(params) {
                        if (!params[0]) return '';
                        let p = params[0];
                        return `Window ${p.dataIndex + 1}<br/>
                                Position: ${p.axisValue} mm<br/>
                                Remaining Life: ${p.value} years<br/>
                                <b>Click for details</b>`;
                    }'''
                },
                'grid': {'left': 60, 'right': 30, 'top': 40, 'bottom': 60},
                'xAxis': {
                    'type': 'category',
                    'name': 'Longitudinal Distance (mm)',
                    'nameLocation': 'middle',
                    'nameGap': 35,
                    'data': x_data
                },
                'yAxis': {
                    'type': 'value',
                    'name': 'Remaining Life (years)',
                    'nameLocation': 'middle',
                    'nameGap': 40
                },
                'series': [{
                    'name': config['name'],
                    'type': 'line',
                    'data': y_data,
                    'itemStyle': {'color': config['color']},
                    'lineStyle': {'width': 2},
                    'areaStyle': {'opacity': 0.1},
                    'emphasis': {
                        'focus': 'series',
                        'itemStyle': {'borderWidth': 3}
                    }
                }]
            }).classes('w-full h-96')
            
            print(f"DEBUG: Chart created for {analysis_type}")
            
            # Store instance
            chart_instances[analysis_type] = chart
            refs['chart'] = chart
            
            # Set up click handler with proper closure
            def make_click_handler(a_type):
                return lambda e: _handle_chart_click(a_type, e.args if hasattr(e, 'args') else e)
            
            chart.on('series_click', make_click_handler(analysis_type))
            
            # Set up actual click events after chart is ready
            def setup_events():
                setup_chart_click_events(chart, analysis_type)
            
            ui.timer(0.5, setup_events, once=True)
            print(f"DEBUG: Setup complete for {analysis_type}")


    def on_tab_change():
        """Create chart when tab becomes visible."""
        current = tabs.value
        print(f"DEBUG: Tab changed to {current}")
        
        # Compare to string values, not tab objects
        if current == 'Collapse':
            print("DEBUG: Activating Collapse tab")
            create_chart_if_needed('collapse')
        elif current == 'Burst':
            print("DEBUG: Activating Burst tab")
            create_chart_if_needed('burst')
        elif current == 'CF Bottom':
            print("DEBUG: Activating CF Bottom tab")
            create_chart_if_needed('cf_bottom')
        elif current == 'CF Top':
            print("DEBUG: Activating CF Top tab")
            create_chart_if_needed('cf_top')
        elif current == 'Overview':
            print("DEBUG: Overview tab selected")
        else:
            print(f"DEBUG: Unknown tab value: {current}")

    # Register the handler
    tabs.on('update:model-value', on_tab_change)
    # ---------- Update function for all 4 individual charts ----------
    # def _update_individual_charts(out: Dict[str, Any]) -> None:
    #     """Update all 4 analysis tab charts and labels."""
        
    #     # Get the stored run_analyses
    #     run_analyses = _last_run_analyses.get('analyses', {})
    #     if not run_analyses:
    #         # Fall back to checking all if not stored
    #         run_analyses = {
    #             'collapse': True,
    #             'burst': True,
    #             'cf_bottom': True,
    #             'cf_top': True
    #         }
        
    #     xs = out.get('positions_mm', []) or []
        
    #     # Update Collapse
    #     if run_analyses.get('collapse', False) and (refs := analysis_ui_refs.get('collapse')):
    #         if 'chart' in refs:
    #             refs['chart'].options['xAxis']['data'] = xs
    #             refs['chart'].options['series'][0]['data'] = out.get('series_collapse_years', []) or []
    #             refs['chart'].update()
            
    #         # Handle None values safely
    #         ep_rl = out.get('ep_remaining_life_years')
    #         if 'rl_lbl' in refs:
    #             refs['rl_lbl'].set_text(f"{ep_rl:.1f}" if ep_rl is not None else "-")
    #         if 'sf_lbl' in refs:
    #             sf_val = out.get('ep_safety_factor')
    #             refs['sf_lbl'].set_text(f"{sf_val:.3f}" if sf_val is not None else "-")
    #         if 'mawpr_lbl' in refs:
    #             mawpr_val = out.get('ep_mawpr_psi')
    #             refs['mawpr_lbl'].set_text(f"{mawpr_val:.1f} psi" if mawpr_val is not None else "-")
    #         if 'pressure_lbl' in refs:
    #             refs['pressure_lbl'].set_text(f"{inputs.collapse_pressure_psi:.1f} psi")
    #         if 'tension_lbl' in refs:
    #             refs['tension_lbl'].set_text(f"{inputs.axial_tension_kips:.1f} kips")
        
    #     # Update Burst
    #     if run_analyses.get('burst', False) and (refs := analysis_ui_refs.get('burst')):
    #         if 'chart' in refs:
    #             refs['chart'].options['xAxis']['data'] = xs
    #             refs['chart'].options['series'][0]['data'] = out.get('series_burst_years', []) or []
    #             refs['chart'].update()
            
    #         ip_rl = out.get('ip_remaining_life_years')
    #         if 'rl_lbl' in refs:
    #             refs['rl_lbl'].set_text(f"{ip_rl:.1f}" if ip_rl is not None else "-")
    #         if 'rsf_lbl' in refs:
    #             rsf_val = out.get('ip_rsf_min')
    #             refs['rsf_lbl'].set_text(f"{rsf_val:.3f}" if rsf_val is not None else "-")
    #         if 'rsfa_limit_lbl' in refs:
    #             rsfa_val = out.get('ip_rsfa_limit')
    #             refs['rsfa_limit_lbl'].set_text(f"{rsfa_val:.3f}" if rsfa_val is not None else "-")
    #         if 'mawp_lbl' in refs:
    #             mawp_val = out.get('ip_mawp_psi')
    #             refs['mawp_lbl'].set_text(f"{mawp_val:.1f} psi" if mawp_val is not None else "-")
    #         if 'pressure_lbl' in refs:
    #             refs['pressure_lbl'].set_text(f"{inputs.internal_design_pressure_psi:.1f} psi")
    #         if 'rsfa_lbl' in refs:
    #             refs['rsfa_lbl'].set_text(f"{inputs.rsfa:.3f}")
        
    #     # Update CF Bottom
    #     if run_analyses.get('cf_bottom', False) and (refs := analysis_ui_refs.get('cf_bottom')):
    #         if 'chart' in refs:
    #             refs['chart'].options['xAxis']['data'] = xs
    #             refs['chart'].options['series'][0]['data'] = out.get('series_cf_bottom_years', []) or []
    #             refs['chart'].update()
            
    #         # Get CF bottom specific results if available
    #         cf_bottom_rl = out.get('min_rl_cf_bottom_years') or out.get('cf_remaining_life_years')
            
    #         if 'rl_lbl' in refs:
    #             refs['rl_lbl'].set_text(f"{cf_bottom_rl:.1f}" if cf_bottom_rl is not None else "-")
    #         if 'sf_lbl' in refs:
    #             sf_val = out.get('cf_safety_factor')
    #             refs['sf_lbl'].set_text(f"{sf_val:.3f}" if sf_val is not None else "-")
    #         if 'stress_lbl' in refs:
    #             stress_val = out.get('cf_maximum_stress_mpa')
    #             refs['stress_lbl'].set_text(f"{stress_val:.1f} MPa" if stress_val is not None else "-")
    #         if 'tension_lbl' in refs:
    #             refs['tension_lbl'].set_text(f"{inputs.von_mises_bottom_tension_kips:.1f} kips")
    #         if 'bending_lbl' in refs:
    #             refs['bending_lbl'].set_text(f"{inputs.von_mises_bottom_bending_ft_kips:.1f} ft-kips")
    #         if 'pressure_lbl' in refs:
    #             refs['pressure_lbl'].set_text(f"{inputs.von_mises_bottom_pressure_psi:.1f} psi")
        
    #     # Update CF Top
    #     if run_analyses.get('cf_top', False) and (refs := analysis_ui_refs.get('cf_top')):
    #         if 'chart' in refs:
    #             refs['chart'].options['xAxis']['data'] = xs
    #             refs['chart'].options['series'][0]['data'] = out.get('series_cf_top_years', []) or []
    #             refs['chart'].update()
            
    #         cf_top_rl = out.get('min_rl_cf_top_years')
            
    #         if 'rl_lbl' in refs:
    #             refs['rl_lbl'].set_text(f"{cf_top_rl:.1f}" if cf_top_rl is not None else "-")
    #         if 'sf_lbl' in refs:
    #             sf_val = out.get('cf_safety_factor')
    #             refs['sf_lbl'].set_text(f"{sf_val:.3f}" if sf_val is not None else "-")
    #         if 'stress_lbl' in refs:
    #             stress_val = out.get('cf_maximum_stress_mpa')
    #             refs['stress_lbl'].set_text(f"{stress_val:.1f} MPa" if stress_val is not None else "-")
    #         if 'tension_lbl' in refs:
    #             refs['tension_lbl'].set_text(f"{inputs.von_mises_top_tension_kips:.1f} kips")
    #         if 'bending_lbl' in refs:
    #             refs['bending_lbl'].set_text(f"{inputs.von_mises_top_bending_ft_kips:.1f} ft-kips")
    #         if 'pressure_lbl' in refs:
    #             refs['pressure_lbl'].set_text(f"{inputs.von_mises_top_pressure_psi:.1f} psi")
    # def _update_individual_charts(out: Dict[str, Any]) -> None:
    #     """Update all 4 analysis tab charts and labels with window-specific data."""
        
    #     # Get the stored run_analyses
    #     run_analyses = _last_run_analyses.get('analyses', {})
    #     if not run_analyses:
    #         run_analyses = {
    #             'collapse': True,
    #             'burst': True,
    #             'cf_bottom': True,
    #             'cf_top': True
    #         }
        
    #     # Update Collapse
    #     if run_analyses.get('collapse', False) and (refs := analysis_ui_refs.get('collapse')):
    #         if 'collapse' in window_results_storage and window_results_storage['collapse']:
    #             windows = window_results_storage['collapse']
                
    #             # Update chart with window data
    #             if 'chart' in refs and refs['chart']:
    #                 try:
    #                     x_data = [f"{w['position_mm']:.1f}" for w in windows]
    #                     y_data = [w['remaining_life'] for w in windows]
    #                     refs['chart'].options['xAxis']['data'] = x_data
    #                     refs['chart'].options['series'][0]['data'] = y_data
    #                     refs['chart'].update()
    #                 except Exception as e:
    #                     print(f"Error updating collapse chart: {e}")
                
    #             # Find window with minimum remaining life for summary
    #             min_rl = min(w['remaining_life'] for w in windows)
    #             critical_window = next(w for w in windows if w['remaining_life'] == min_rl)
                
    #             # Update labels with critical window data
    #             if 'rl_lbl' in refs:
    #                 refs['rl_lbl'].set_text(f"{critical_window['remaining_life']:.1f}")
    #             if 'sf_lbl' in refs:
    #                 refs['sf_lbl'].set_text(f"{critical_window.get('safety_factor', 0):.3f}")
    #             if 'mawpr_lbl' in refs:
    #                 refs['mawpr_lbl'].set_text(f"{critical_window.get('mawpr_psi', 0):.1f} psi")
    #             if 'pressure_lbl' in refs:
    #                 refs['pressure_lbl'].set_text(f"{inputs.collapse_pressure_psi:.1f} psi")
    #             if 'tension_lbl' in refs:
    #                 refs['tension_lbl'].set_text(f"{inputs.axial_tension_kips:.1f} kips")
    #         else:
    #             # Fallback to old method if no window data
    #             xs = out.get('positions_mm', []) or []
    #             if 'chart' in refs:
    #                 refs['chart'].options['xAxis']['data'] = xs
    #                 refs['chart'].options['series'][0]['data'] = out.get('series_collapse_years', []) or []
    #                 refs['chart'].update()
                
    #             ep_rl = out.get('ep_remaining_life_years')
    #             if 'rl_lbl' in refs:
    #                 refs['rl_lbl'].set_text(f"{ep_rl:.1f}" if ep_rl is not None else "-")
    #             if 'sf_lbl' in refs:
    #                 sf_val = out.get('ep_safety_factor')
    #                 refs['sf_lbl'].set_text(f"{sf_val:.3f}" if sf_val is not None else "-")
    #             if 'mawpr_lbl' in refs:
    #                 mawpr_val = out.get('ep_mawpr_psi')
    #                 refs['mawpr_lbl'].set_text(f"{mawpr_val:.1f} psi" if mawpr_val is not None else "-")
        
    #     # Update Burst
    #     if run_analyses.get('burst', False) and (refs := analysis_ui_refs.get('burst')):
    #         if 'burst' in window_results_storage and window_results_storage['burst']:
    #             windows = window_results_storage['burst']
                
    #             # Update chart with window data
    #             if 'chart' in refs:
    #                 x_data = [f"{w['position_mm']:.1f}" for w in windows]
    #                 y_data = [w['remaining_life'] for w in windows]
    #                 refs['chart'].options['xAxis']['data'] = x_data
    #                 refs['chart'].options['series'][0]['data'] = y_data
    #                 refs['chart'].update()
                
    #             # Find critical window
    #             min_rl = min(w['remaining_life'] for w in windows)
    #             critical_window = next(w for w in windows if w['remaining_life'] == min_rl)
                
    #             # Update labels
    #             if 'rl_lbl' in refs:
    #                 refs['rl_lbl'].set_text(f"{critical_window['remaining_life']:.1f}")
    #             if 'rsf_lbl' in refs:
    #                 refs['rsf_lbl'].set_text(f"{critical_window.get('rsf_min', 0):.3f}")
    #             if 'rsfa_limit_lbl' in refs:
    #                 refs['rsfa_limit_lbl'].set_text(f"{critical_window.get('rsfa_limit', 0):.3f}")
    #             if 'mawp_lbl' in refs:
    #                 refs['mawp_lbl'].set_text(f"{critical_window.get('mawp_psi', 0):.1f} psi")
    #             if 'pressure_lbl' in refs:
    #                 refs['pressure_lbl'].set_text(f"{inputs.internal_design_pressure_psi:.1f} psi")
    #             if 'rsfa_lbl' in refs:
    #                 refs['rsfa_lbl'].set_text(f"{inputs.rsfa:.3f}")
    #         else:
    #             # Fallback
    #             xs = out.get('positions_mm', []) or []
    #             if 'chart' in refs:
    #                 refs['chart'].options['xAxis']['data'] = xs
    #                 refs['chart'].options['series'][0]['data'] = out.get('series_burst_years', []) or []
    #                 refs['chart'].update()
                
    #             ip_rl = out.get('ip_remaining_life_years')
    #             if 'rl_lbl' in refs:
    #                 refs['rl_lbl'].set_text(f"{ip_rl:.1f}" if ip_rl is not None else "-")
    #             if 'rsf_lbl' in refs:
    #                 rsf_val = out.get('ip_rsf_min')
    #                 refs['rsf_lbl'].set_text(f"{rsf_val:.3f}" if rsf_val is not None else "-")
    #             if 'rsfa_limit_lbl' in refs:
    #                 rsfa_val = out.get('ip_rsfa_limit')
    #                 refs['rsfa_limit_lbl'].set_text(f"{rsfa_val:.3f}" if rsfa_val is not None else "-")
    #             if 'mawp_lbl' in refs:
    #                 mawp_val = out.get('ip_mawp_psi')
    #                 refs['mawp_lbl'].set_text(f"{mawp_val:.1f} psi" if mawp_val is not None else "-")
        
    #     # Update CF Bottom
    #     if run_analyses.get('cf_bottom', False) and (refs := analysis_ui_refs.get('cf_bottom')):
    #         if 'cf_bottom' in window_results_storage and window_results_storage['cf_bottom']:
    #             windows = window_results_storage['cf_bottom']
                
    #             # Update chart
    #             if 'chart' in refs:
    #                 x_data = [f"{w['position_mm']:.1f}" for w in windows]
    #                 y_data = [w['remaining_life'] for w in windows]
    #                 refs['chart'].options['xAxis']['data'] = x_data
    #                 refs['chart'].options['series'][0]['data'] = y_data
    #                 refs['chart'].update()
                
    #             # Find critical window
    #             min_rl = min(w['remaining_life'] for w in windows)
    #             critical_window = next(w for w in windows if w['remaining_life'] == min_rl)
                
    #             # Update labels
    #             if 'rl_lbl' in refs:
    #                 refs['rl_lbl'].set_text(f"{critical_window['remaining_life']:.1f}")
    #             if 'sf_lbl' in refs:
    #                 refs['sf_lbl'].set_text(f"{critical_window.get('safety_factor', 0):.3f}")
    #             if 'stress_lbl' in refs:
    #                 refs['stress_lbl'].set_text(f"{critical_window.get('max_stress_mpa', 0):.1f} MPa")
    #             if 'tension_lbl' in refs:
    #                 refs['tension_lbl'].set_text(f"{inputs.von_mises_bottom_tension_kips:.1f} kips")
    #             if 'bending_lbl' in refs:
    #                 refs['bending_lbl'].set_text(f"{inputs.von_mises_bottom_bending_ft_kips:.1f} ft-kips")
    #             if 'pressure_lbl' in refs:
    #                 refs['pressure_lbl'].set_text(f"{inputs.von_mises_bottom_pressure_psi:.1f} psi")
    #         else:
    #             # Fallback
    #             xs = out.get('positions_mm', []) or []
    #             if 'chart' in refs:
    #                 refs['chart'].options['xAxis']['data'] = xs
    #                 refs['chart'].options['series'][0]['data'] = out.get('series_cf_bottom_years', []) or []
    #                 refs['chart'].update()
                
    #             cf_bottom_rl = out.get('min_rl_cf_bottom_years') or out.get('cf_remaining_life_years')
    #             if 'rl_lbl' in refs:
    #                 refs['rl_lbl'].set_text(f"{cf_bottom_rl:.1f}" if cf_bottom_rl is not None else "-")
    #             if 'sf_lbl' in refs:
    #                 sf_val = out.get('cf_safety_factor')
    #                 refs['sf_lbl'].set_text(f"{sf_val:.3f}" if sf_val is not None else "-")
    #             if 'stress_lbl' in refs:
    #                 stress_val = out.get('cf_maximum_stress_mpa')
    #                 refs['stress_lbl'].set_text(f"{stress_val:.1f} MPa" if stress_val is not None else "-")
        
    #     # Update CF Top
    #     if run_analyses.get('cf_top', False) and (refs := analysis_ui_refs.get('cf_top')):
    #         if 'cf_top' in window_results_storage and window_results_storage['cf_top']:
    #             windows = window_results_storage['cf_top']
                
    #             # Update chart
    #             if 'chart' in refs:
    #                 x_data = [f"{w['position_mm']:.1f}" for w in windows]
    #                 y_data = [w['remaining_life'] for w in windows]
    #                 refs['chart'].options['xAxis']['data'] = x_data
    #                 refs['chart'].options['series'][0]['data'] = y_data
    #                 refs['chart'].update()
                
    #             # Find critical window
    #             min_rl = min(w['remaining_life'] for w in windows)
    #             critical_window = next(w for w in windows if w['remaining_life'] == min_rl)
                
    #             # Update labels
    #             if 'rl_lbl' in refs:
    #                 refs['rl_lbl'].set_text(f"{critical_window['remaining_life']:.1f}")
    #             if 'sf_lbl' in refs:
    #                 refs['sf_lbl'].set_text(f"{critical_window.get('safety_factor', 0):.3f}")
    #             if 'stress_lbl' in refs:
    #                 refs['stress_lbl'].set_text(f"{critical_window.get('max_stress_mpa', 0):.1f} MPa")
    #             if 'tension_lbl' in refs:
    #                 refs['tension_lbl'].set_text(f"{inputs.von_mises_top_tension_kips:.1f} kips")
    #             if 'bending_lbl' in refs:
    #                 refs['bending_lbl'].set_text(f"{inputs.von_mises_top_bending_ft_kips:.1f} ft-kips")
    #             if 'pressure_lbl' in refs:
    #                 refs['pressure_lbl'].set_text(f"{inputs.von_mises_top_pressure_psi:.1f} psi")
    #         else:
    #             # Fallback
    #             xs = out.get('positions_mm', []) or []
    #             if 'chart' in refs:
    #                 refs['chart'].options['xAxis']['data'] = xs
    #                 refs['chart'].options['series'][0]['data'] = out.get('series_cf_top_years', []) or []
    #                 refs['chart'].update()
                
    #             cf_top_rl = out.get('min_rl_cf_top_years')
    #             if 'rl_lbl' in refs:
    #                 refs['rl_lbl'].set_text(f"{cf_top_rl:.1f}" if cf_top_rl is not None else "-")
    #             if 'sf_lbl' in refs:
    #                 sf_val = out.get('cf_safety_factor')
    #                 refs['sf_lbl'].set_text(f"{sf_val:.3f}" if sf_val is not None else "-")
    #             if 'stress_lbl' in refs:
    #                 stress_val = out.get('cf_maximum_stress_mpa')
    #                 refs['stress_lbl'].set_text(f"{stress_val:.1f} MPa" if stress_val is not None else "-")
    def _update_individual_charts(out: Dict[str, Any]) -> None:
        """Update charts if they exist, and always update labels."""
        
        run_analyses = _last_run_analyses.get('analyses', {})
        if not run_analyses:
            run_analyses = {'collapse': True, 'burst': True, 'cf_bottom': True, 'cf_top': True}
        
        # Update each analysis type
        for analysis_type in ['collapse', 'burst', 'cf_bottom', 'cf_top']:
            if not run_analyses.get(analysis_type, False):
                continue
                
            refs = analysis_ui_refs.get(analysis_type, {})
            if not refs:
                continue
                
            # Update chart if it exists
            if chart_instances[analysis_type] and analysis_type in window_results_storage:
                windows = window_results_storage[analysis_type]
                if windows:
                    x_data = [f"{w['position_mm']:.1f}" for w in windows]
                    y_data = [w['remaining_life'] for w in windows]
                    
                    chart = chart_instances[analysis_type]
                    chart.options['xAxis']['data'] = x_data
                    chart.options['series'][0]['data'] = y_data
                    chart.update()
            
            # Update labels
            if analysis_type in window_results_storage and window_results_storage[analysis_type]:
                windows = window_results_storage[analysis_type]
                if windows:
                    min_rl = min(w['remaining_life'] for w in windows)
                    critical = next(w for w in windows if w['remaining_life'] == min_rl)
                    
                    # Update labels based on analysis type
                    if analysis_type == 'collapse':
                        if 'rl_lbl' in refs and refs['rl_lbl']:
                            refs['rl_lbl'].set_text(f"{critical['remaining_life']:.1f}")
                        if 'sf_lbl' in refs and refs['sf_lbl']:
                            refs['sf_lbl'].set_text(f"{critical.get('safety_factor', 0):.3f}")
                        if 'mawpr_lbl' in refs and refs['mawpr_lbl']:
                            refs['mawpr_lbl'].set_text(f"{critical.get('mawpr_psi', 0):.1f} psi")
                    
                    elif analysis_type == 'burst':
                        if 'rl_lbl' in refs and refs['rl_lbl']:
                            refs['rl_lbl'].set_text(f"{critical['remaining_life']:.1f}")
                        if 'rsf_lbl' in refs and refs['rsf_lbl']:
                            refs['rsf_lbl'].set_text(f"{critical.get('rsf_min', 0):.3f}")
                        if 'rsfa_limit_lbl' in refs and refs['rsfa_limit_lbl']:
                            refs['rsfa_limit_lbl'].set_text(f"{critical.get('rsfa_limit', 0):.3f}")
                        if 'mawp_lbl' in refs and refs['mawp_lbl']:
                            refs['mawp_lbl'].set_text(f"{critical.get('mawp_psi', 0):.1f} psi")
                    
                    elif analysis_type == 'cf_bottom':
                        if 'rl_lbl' in refs and refs['rl_lbl']:
                            refs['rl_lbl'].set_text(f"{critical['remaining_life']:.1f}")
                        if 'sf_lbl' in refs and refs['sf_lbl']:
                            refs['sf_lbl'].set_text(f"{critical.get('safety_factor', 0):.3f}")
                        if 'stress_lbl' in refs and refs['stress_lbl']:
                            refs['stress_lbl'].set_text(f"{critical.get('max_stress_mpa', 0):.1f} MPa")
                        if 'tension_lbl' in refs and refs['tension_lbl']:
                            refs['tension_lbl'].set_text(f"{inputs.von_mises_bottom_tension_kips:.1f} kips")
                        if 'bending_lbl' in refs and refs['bending_lbl']:
                            refs['bending_lbl'].set_text(f"{inputs.von_mises_bottom_bending_ft_kips:.1f} ft-kips")
                        if 'pressure_lbl' in refs and refs['pressure_lbl']:
                            refs['pressure_lbl'].set_text(f"{inputs.von_mises_bottom_pressure_psi:.1f} psi")

                    elif analysis_type == 'cf_top':
                        if 'rl_lbl' in refs and refs['rl_lbl']:
                            refs['rl_lbl'].set_text(f"{critical['remaining_life']:.1f}")
                        if 'sf_lbl' in refs and refs['sf_lbl']:
                            refs['sf_lbl'].set_text(f"{critical.get('safety_factor', 0):.3f}")
                        if 'stress_lbl' in refs and refs['stress_lbl']:
                            refs['stress_lbl'].set_text(f"{critical.get('max_stress_mpa', 0):.1f} MPa")
                        if 'tension_lbl' in refs and refs['tension_lbl']:
                            refs['tension_lbl'].set_text(f"{inputs.von_mises_top_tension_kips:.1f} kips")
                        if 'bending_lbl' in refs and refs['bending_lbl']:
                            refs['bending_lbl'].set_text(f"{inputs.von_mises_top_bending_ft_kips:.1f} ft-kips")
                        if 'pressure_lbl' in refs and refs['pressure_lbl']:
                            refs['pressure_lbl'].set_text(f"{inputs.von_mises_top_pressure_psi:.1f} psi")

    

    # ---------- helpers ----------
    def _derive_c_mm(grid: list[list[float]] | None,
                    ext_in: float, int_in: float, t_nom_in: float,
                    default_bins: int = 64) -> float:
        """Arc length per circumferential bin at the inner wall."""
        if (int_in or 0) > 0:
            d_in_mm = float(int_in) * MM_PER_IN
        else:
            d_in_mm = max(0.0, (float(ext_in) - 2.0 * float(t_nom_in)) * MM_PER_IN)

        if grid and len(grid) and len(grid[0]):
            n_rows, n_cols = len(grid), len(grid[0])
            N = min(n_rows, n_cols)
        else:
            N = default_bins

        if d_in_mm <= 0 or N <= 0:
            return 0.0
        return math.pi * d_in_mm / N
    
    def metric(label: str, unit: str = '', *keys: str, digits: int = 3) -> None:
        canonical = keys[0] if keys else (
            label.lower().replace(' ', '_').replace('.', '').replace('(', '').replace(')', '').replace("'", "")
        )
        with ui.row().classes('items-center justify-between kpi'):
            ui.label(label).classes('text-[13px] text-gray-600')
            val_lbl = ui.label('-').classes('text-[13px] font-semibold')
        outputs[canonical] = val_lbl
        metric_meta[canonical] = (unit, digits, keys or (canonical,))

    def push_results(out: Dict[str, float]) -> None:
        for key, (unit, digits, aliases) in metric_meta.items():
            v = next((out[a] for a in aliases if a in out and out[a] is not None), None)
            if v is None or (isinstance(v, float) and not math.isfinite(v)):
                outputs[key].set_text('-')
            else:
                try:
                    txt = f'{float(v):.{digits}f}'
                except Exception:
                    txt = str(v)
                outputs[key].set_text((txt + (f' {unit}' if unit else '')).strip())

    def _round3(x): return None if x is None else round(float(x), 3)

    # ---------- layout (three columns) ----------
    with ui.element('div').classes('w-full max-w-[1920px] mx-auto'):
        with ui.row().classes('w-full gap-6 px-3 mt-2 items-start flex-wrap'):
            
            # COL 1: INPUTS
            with ui.column().classes('basis-[620px] shrink-0 max-w-full gap-3'):
                
                # CARD 1 - Pipe Geometry
                with ui.card().classes('w-full'):
                    ui.label('Pipe Geometry').classes('card-title')
                    with ui.grid(columns=3).classes('gap-2 w-full'):
                        values['pipe_type'] = ui.select(
                            options=['Main Pipe', 'Auxiliary Line'],
                            value=inputs.pipe_type, label='Pipe Type'
                        ).classes(BLUE)

                        values['external_diameter_in'] = ui.number(
                            value=inputs.external_diameter_in, min=0, step=0.001, 
                            label='External Diameter (in)'
                        ).classes(BLUE)
                        
                        values['internal_diameter_in'] = ui.number(
                            value=inputs.internal_diameter_in, min=0, step=0.001, 
                            label='Internal Diameter (in)'
                        ).classes(BLUE)
                        
                        values['nominal_wall_in'] = ui.number(
                            value=inputs.nominal_wall_in, min=0, step=0.001, 
                            label='Nominal Wall Thickness (in)'
                        ).classes(BLUE)

                        # Calculated values (read-only)
                        values['min_req_wt_mm'] = ui.number(
                            value=0.0, min=0, label='Min Required WT (mm)'
                        ).props('readonly').classes('gray-input')
                        
                        values['reference_wall_thickness_mm'] = ui.number(
                            value=_round3(inputs.nominal_wall_in * MM_PER_IN), min=0,
                            label='Reference WT (mm)'
                        ).props('readonly').classes('gray-input')

                # CARD 2 - Material & Corrosion
                with ui.card().classes('w-full'):
                    ui.label('Material Properties').classes('card-title')
                    with ui.grid(columns=3).classes('gap-2 w-full'):
                        values['yield_capacity_psi'] = ui.number(
                            value=inputs.yield_capacity_psi, min=0, step=0.001,
                            label='Yield Capacity (psi)'
                        ).classes(BLUE)
                        
                        values['allowable_stress_psi'] = ui.number(
                            value=inputs.allowable_stress_psi, min=0, step=0.001,
                            label='Allowable Stress (psi)'
                        ).classes(BLUE)
                        
                        values['weld_efficiency_ec'] = ui.number(
                            value=inputs.weld_efficiency_ec, min=0, max=1, step=0.001,
                            label='Weld Efficiency Ec'
                        ).classes(BLUE)
                        
                        values['corrosion_rate_lml_mm_per_yr'] = ui.number(
                            value=inputs.corrosion_rate_lml_mm_per_yr, min=0, step=0.001,
                            label='Corrosion Rate LML (mm/yr)'
                        ).classes(BLUE)
                        
                        values['corrosion_rate_gml_mm_per_yr'] = ui.number(
                            value=_round3(inputs.corrosion_rate_lml_mm_per_yr), min=0,
                            label='Corrosion Rate GML (mm/yr)'
                        ).props('readonly').classes('gray-input')
                        
                        values['years_service'] = ui.number(
                            value=inputs.years_service, min=0, step=0.001, 
                            label='Years of Service'
                        ).classes(BLUE)

                # CARD 3 - Grid Spacing
                with ui.card().classes('w-full'):
                    ui.label('Grid Spacing').classes('card-title')
                    with ui.grid(columns=2).classes('gap-2 w-full'):
                        values['s_mm'] = ui.number(
                            value=inputs.s_mm, min=0, step=0.001, 
                            label='s - Axial Spacing (mm)'
                        ).classes(BLUE)
                        
                        values['c_factor'] = ui.number(
                            value=inputs.c_factor, min=0, step=0.001,
                            label='c - Circumferential (mm)'
                        ).props('readonly').classes('gray-input')

                # CARD 4 - Design Loads
                with ui.card().classes('w-full'):
                    ui.label('Design Loads').classes('card-title')
                    with ui.grid(columns=3).classes('gap-2 w-full'):        
                        values['collapse_pressure_psi'] = ui.number(
                            value=inputs.collapse_pressure_psi, min=0, step=0.001,
                            label='Collapse Pressure (psi)'
                        ).classes(BLUE)
                        
                        values['axial_tension_kips'] = ui.number(
                            value=inputs.axial_tension_kips, min=0, step=0.001,
                            label='Axial Tension (kips)'
                        ).classes(BLUE)
                        
                        values['bending_my_ft_kips'] = ui.number(
                            value=inputs.bending_my_ft_kips, min=0, step=0.001,
                            label='Bending Moment M(y) (ft-kips)'
                        ).classes(BLUE)
                        
                        values['rsfa'] = ui.number(
                            value=inputs.rsfa, min=0, max=10, step=0.001, 
                            label='RSFa'
                        ).classes(BLUE)

                # CARD 5 - von Mises Table (for Circumferential Flaw)
                with ui.card().classes('w-full'):
                    ui.label('Von Mises Loads (Circumferential Flaw)').classes('card-title')
                    with ui.grid(columns=4).classes('gap-2 w-full'):
                        ui.label('').classes('muted text-xs')
                        ui.label('Tension (kips)').classes('muted text-xs')
                        ui.label('Bending (ft-kips)').classes('muted text-xs')
                        ui.label('Pressure (psi)').classes('muted text-xs')

                        ui.label('Top').classes('muted')
                        values['von_mises_top_tension_kips'] = ui.number(
                            value=inputs.von_mises_top_tension_kips, min=0, step=0.001
                        ).classes(BLUE)
                        values['von_mises_top_bending_ft_kips'] = ui.number(
                            value=inputs.von_mises_top_bending_ft_kips, min=0, step=0.001
                        ).classes(BLUE)
                        values['von_mises_top_pressure_psi'] = ui.number(
                            value=inputs.von_mises_top_pressure_psi, min=0, step=0.001
                        ).classes(BLUE)

                        ui.label('Bottom').classes('muted')
                        values['von_mises_bottom_tension_kips'] = ui.number(
                            value=inputs.von_mises_bottom_tension_kips, min=0, step=0.001
                        ).classes(BLUE)
                        values['von_mises_bottom_bending_ft_kips'] = ui.number(
                            value=inputs.von_mises_bottom_bending_ft_kips, min=0, step=0.001
                        ).classes(BLUE)
                        values['von_mises_bottom_pressure_psi'] = ui.number(
                            value=inputs.von_mises_bottom_pressure_psi, min=0, step=0.001
                        ).classes(BLUE)

                # CARD 6 - Hydrostatics
                with ui.card().classes('w-full'):
                    ui.label('Hydrostatics').classes('card-title')
                    with ui.grid(columns=3).classes('gap-2 w-full'):
                        values['top_internal_pressure_psi'] = ui.number(
                            value=inputs.top_internal_pressure_psi, min=0, step=0.001,
                            label='Top Internal Pressure (psi)'
                        ).classes(BLUE)
                        values['internal_mud_ppg'] = ui.number(
                            value=inputs.internal_mud_ppg, min=0, step=0.001,
                            label='Internal Mud (ppg)'
                        ).classes(BLUE)
                        values['water_depth_ft'] = ui.number(
                            value=inputs.water_depth_ft, min=0, step=0.001,
                            label='Water Depth (ft)'
                        ).classes(BLUE)
                        
                        # Calculated hydrostatic pressures
                        values['bottom_internal_pressure_psi'] = ui.number(
                            value=0.0, min=0,
                            label='Bottom Internal Pressure (psi)'
                        ).props('readonly').classes('gray-input')
                        
                        values['bottom_external_pressure_psi'] = ui.number(
                            value=0.0, min=0,
                            label='Bottom External Pressure (psi)'
                        ).props('readonly').classes('gray-input')
                        
                        values['differential_pressure_psi'] = ui.number(
                            value=0.0, min=0,
                            label='Differential Pressure (psi)'
                        ).props('readonly').classes('gray-input')

                # CARD 7 - WT Data Analysis Options
                local_card = ui.card().classes('w-full')
                with local_card:
                    ui.label('WT Data - Local (LML) Options').classes('card-title')
                    with ui.grid(columns=4).classes('gap-2 w-full'):
                        values['axial_lml_col_size'] = ui.number(value=30, min=1, step=1,
                                                                 label='Axial Column Size').classes(BLUE)
                        values['collapse_lml_col_size'] = ui.number(value=30, min=1, step=1,
                                                                    label='Collapse Column Size').classes(BLUE)
                        values['von_mises_lml_col_size'] = ui.number(value=30, min=1, step=1,
                                                                     label='von Mises Column Size').classes(BLUE)
                        values['burst_lml_col_size'] = ui.number(value=30, min=1, step=1,
                                                                 label='Burst Column Size').classes(BLUE)

                global_card = ui.card().classes('w-full')
                with global_card:
                    ui.label('WT Data - Global Options').classes('card-title')
                    with ui.grid(columns=3).classes('gap-2 w-full'):
                        values['global_window_points'] = ui.number(
                            value=30, min=0, step=1, label='Window Size (pts)'
                        ).classes(BLUE)
                        values['global_window_step_points'] = ui.number(
                            value=15, min=0, step=1, label='Step Size (pts)'
                        ).classes(BLUE)
                        values['global_start_col_points'] = ui.number(
                            value=0, min=0, step=1, label='Start Column (pts)'
                        ).classes(BLUE)

            # # COL 2: RESULTS (sticky)
            # with ui.column().classes('w-[420px] shrink-0 max-w-full gap-3'):
            #     with ui.card().classes('w-full sticky top-[108px]'):
            #         ui.label('Results').classes('card-title')

            #         ui.label('Calculated Values').classes('text-xs text-gray-500 mt-1')
            #         metric('Loss (longitudinal/circumferential)', 'mm', 'loss_mm')
            #         metric('Groove Depth', 'mm', 'groove_depth_mm')
            #         metric('Groove Angle θ', 'deg', 'groove_angle_deg', 'theta_deg')
                    
            #         ui.separator()
            #         ui.label('Hydrostatic Pressures').classes('text-xs text-gray-500 mt-1')
            #         metric('Bottom Internal Pressure', 'psi', 'bottom_internal_pressure_mud_psi')
            #         metric('Bottom External Pressure', 'psi', 'bottom_external_pressure_water_psi')
            #         metric('Differential Pressure', 'psi', 'differential_pressure_psi')

            #         ui.separator()
            #         ui.label('Internal Pressure Analysis').classes('text-xs text-gray-500 mt-1')
            #         metric('IP Remaining Life', 'yr', 'ip_remaining_life_years', digits=1)
            #         metric('IP RSFmin', '', 'ip_rsf_min', digits=3)
            #         metric('IP RSFa limit', '', 'ip_rsfa_limit', digits=3)
            #         metric('IP MAWP', 'psi', 'ip_mawp_psi', digits=1)

            #         ui.label('External Collapse Analysis').classes('text-xs text-gray-500 mt-2')
            #         metric('EP Remaining Life', 'yr', 'ep_remaining_life_years', digits=1)
            #         metric('EP Safety Factor', '', 'ep_safety_factor', digits=3)
            #         metric('EP MAWPr', 'psi', 'ep_mawpr_psi', digits=1)

            #         ui.label('Circumferential Flaw Analysis').classes('text-xs text-gray-500 mt-2')
            #         metric('CF Remaining Life', 'yr', 'cf_remaining_life_years', digits=1)
            #         metric('CF Safety Factor', '', 'cf_safety_factor', digits=3)
            #         metric('CF Max Stress', 'MPa', 'cf_maximum_stress_mpa', digits=1)
            #         metric('CF Hoop Stress', 'MPa', 'cf_sigma_circumferential_mpa', digits=1)

            # COL 3: CHART and TABLE (rest remains same)
            with ui.column().classes('w-[620px] grow max-w-full gap-3'):
                with ui.card().classes('w-full'):
                    ui.label('LML / Global Remaining Life Results').classes('card-title')
                    chart = ui.echart({
                        'tooltip': {'trigger': 'axis'},
                        'legend': {'top': 6, 'left': 'center'},
                        'grid': {'left': 64, 'right': 24, 'top': 64, 'bottom': 44},
                        'xAxis': [{'type': 'category',
                                   'name': 'Longitudinal Distance (mm)',
                                   'nameLocation': 'middle',
                                   'nameGap': 30,
                                   'axisLabel': {'margin': 12},
                                   'data': []}],
                        'yAxis': [{'type': 'value',
                                   'name': 'Remaining Life (years)',
                                   'nameLocation': 'middle',
                                   'nameGap': 52,
                                   'axisLabel': {'margin': 10}}],
                        'series': [],
                    }).classes('w-full h-[400px]')
                    _lml_chart_ref['chart'] = chart
                    chart.update()
                with ui.card().classes('w-full'):
                    ui.label('Minimum Remaining Life Table').classes('card-title')
                    columns = [
                        {'name': 'mode', 'label': 'Failure Mode', 'field': 'mode', 'align': 'left'},
                        {'name': 'rl', 'label': 'Remaining Life (years)', 'field': 'rl', 'align': 'right'},
                        {'name': 'pos', 'label': 'Position (mm)', 'field': 'pos', 'align': 'right'},
                    ]
                    tbl = ui.table(columns=columns, rows=[]).classes('text-[13px]')
                    _lml_tbl_ref['tbl'] = tbl

            # with ui.element('div').classes('w-full max-w-[1920px] mx-auto px-3 mt-4'):
            #     with ui.card():
            #         ui.label('EVENT TEST CHART - Click on points to test').classes('font-semibold mb-2')
                    
            #         test_chart = ui.echart({
            #             'tooltip': {'trigger': 'axis'},
            #             'xAxis': {
            #                 'type': 'category',
            #                 'data': ['Point A', 'Point B', 'Point C', 'Point D', 'Point E']
            #             },
            #             'yAxis': {'type': 'value'},
            #             'series': [{
            #                 'name': 'Test Series',
            #                 'type': 'line',
            #                 'data': [10, 20, 15, 25, 30],
            #                 'showSymbol': True,
            #                 'symbolSize': 10,
            #                 'cursor': 'pointer',
            #                 'emphasis': {
            #                     'scale': 1.5,
            #                     'focus': 'series'
            #                 }
            #             }]
            #         }).classes('w-full h-64')
                    
            #         # Test console for output
            #         test_output = ui.textarea(label='Event Output').classes('w-full')
            #         test_output.value = "Waiting for events...\n"
                    
            #         def log_event(event_name, event_data):
            #             """Helper to log events to the test output."""
            #             import json
            #             timestamp = datetime.now().strftime('%H:%M:%S')
            #             try:
            #                 data_str = json.dumps(event_data, indent=2) if isinstance(event_data, dict) else str(event_data)
            #             except:
            #                 data_str = str(event_data)
            #             test_output.value += f"\n[{timestamp}] Event: {event_name}\n{data_str}\n---\n"
                    
            #         # Fixed setup function
            #         def setup_echart_events():
            #             """Setup proper ECharts event handling via JavaScript."""
            #             js_code = f"""
            #                 const chartEl = getElement({test_chart.id});
            #                 if (chartEl && chartEl.chart) {{
            #                     console.log('Found chart, setting up events');
                                
            #                     chartEl.chart.off('click');
                                
            #                     chartEl.chart.on('click', function(params) {{
            #                         console.log('ECharts click:', params);
                                    
            #                         if (params.componentType === 'series') {{
            #                             // Fix: emit event directly on the element
            #                             chartEl.$emit('echart_series_click', {{
            #                                 dataIndex: params.dataIndex,
            #                                 value: params.value,
            #                                 name: params.name,
            #                                 seriesName: params.seriesName
            #                             }});
            #                         }}
            #                     }});
                                
            #                     console.log('Events configured');
            #                 }} else {{
            #                     console.log('No chart instance found');
            #                 }}
            #             """
            #             ui.run_javascript(js_code)
            #             print("Setup events executed")
                    
            #         ui.button('Setup EChart Events', on_click=setup_echart_events)
                    
            #         # Listen for the custom event
            #         def handle_echart_click(e):
            #             data = e.args if hasattr(e, 'args') else e
            #             log_event('echart_series_click', data)
            #             print(f"Series clicked: {data}")
                    
            #         test_chart.on('echart_series_click', handle_echart_click)
                    
            #         # Register basic click (for comparison)
            #         test_chart.on('click', lambda e: log_event('click', {
            #             'type': type(e).__name__,
            #             'hasArgs': hasattr(e, 'args')
            #         }))
                    
            #         # Simpler test function
            #         def test_chart_api():
            #             js = f"""
            #                 const el = getElement({test_chart.id});
            #                 console.log('Element:', el);
            #                 console.log('Has chart?', el && el.chart);
            #                 if (el && el.chart) {{
            #                     console.log('Chart type:', el.chart.constructor.name);
            #                     const option = el.chart.getOption();
            #                     console.log('Chart has series:', option.series ? option.series.length : 0);
            #                 }}
            #             """
            #             ui.run_javascript(js)
                    
            #         ui.button('Test Chart API', on_click=test_chart_api)
                    
            #         # Alternative approach using run_method without callback
            #         def test_get_option():
            #             # This will log to console, not return to Python
            #             test_chart.run_method('getOption', [])
            #             print("Check browser console for chart options")
                    
            #         ui.button('Test Get Option', on_click=test_get_option)

    # ---------- helpers (visibility & derived fields) ----------
    # ---------- UNIVERSAL CLICK HANDLERS ----------
    def _handle_chart_click(analysis_type: str, event_data):
        """Universal handler for all chart clicks."""
        try:
            print(f"DEBUG: Chart click for {analysis_type}, data: {event_data}")
            
            if not event_data or not isinstance(event_data, dict):
                return
            
            if 'dataIndex' not in event_data:
                return
            
            window_idx = event_data['dataIndex']
            
            if analysis_type not in window_results_storage:
                return
            
            windows = window_results_storage[analysis_type]
            if window_idx >= len(windows):
                return
            
            window = windows[window_idx]
            _display_window_details(analysis_type, window)
            
        except Exception as e:
            print(f"ERROR in click handler: {e}")
            import traceback
            traceback.print_exc()

    # def _display_window_details(analysis_type: str, window: dict):
    #     """Universal window details display."""
    #     try:
    #         print(f"DEBUG: Displaying details for {analysis_type} window")
            
    #         refs = analysis_ui_refs[analysis_type]
    #         if 'window_container' not in refs:
    #             print(f"ERROR: No window_container for {analysis_type}")
    #             return
                
    #         container = refs['window_container']
    #         container.clear()
            
    #         with container:
    #             # Header
    #             ui.label(f'Window {window.get("window_num", "?")} - Position: {window.get("position_mm", 0):.1f} mm').classes('text-lg font-semibold mb-3')
                
    #             # Define metrics based on analysis type
    #             metrics = _get_analysis_metrics(analysis_type, window)
                
    #             # Display metrics in grid
    #             with ui.grid(columns=3).classes('gap-4'):
    #                 for label, value, unit in metrics:
    #                     _create_metric_card(label, value, unit)
                
    #             # Add progression tables based on analysis type
    #             _add_progression_tables(analysis_type, window)
            
    #         # Show the window details card
    #         if 'window_details' in refs:
    #             refs['window_details'].style('display: block')
    #             print(f"DEBUG: Window details should now be visible")
    #         else:
    #             print(f"ERROR: No window_details element for {analysis_type}")
                
    #     except Exception as e:
    #         print(f"ERROR in display_window_details: {e}")
    #         import traceback
    #         traceback.print_exc()
    # def _display_window_details(analysis_type: str, window: dict):
    #     """Universal window details display with grid visualization."""
    #     try:
    #         print(f"DEBUG: Displaying details for {analysis_type} window")
            
    #         refs = analysis_ui_refs[analysis_type]
    #         if 'window_container' not in refs:
    #             print(f"ERROR: No window_container for {analysis_type}")
    #             return
                
    #         container = refs['window_container']
    #         container.clear()
            
    #         with container:
    #             # Header
    #             window_num = window.get("window_num", "?")
    #             ui.label(f'Window {window_num} - Position: {window.get("position_mm", 0):.1f} mm').classes('text-lg font-semibold mb-3')
                
    #             # Add tabs for different views
    #             with ui.tabs().classes('w-full') as detail_tabs:
    #                 metrics_tab = ui.tab('Metrics', icon='analytics')
    #                 grid_tab = ui.tab('Grid Visualization', icon='grid_on')
    #                 tables_tab = ui.tab('Progression Tables', icon='table_chart')
                
    #             with ui.tab_panels(detail_tabs, value=metrics_tab).classes('w-full'):
                    
    #                 # Metrics tab
    #                 with ui.tab_panel(metrics_tab):
    #                     metrics = _get_analysis_metrics(analysis_type, window)
    #                     with ui.grid(columns=3).classes('gap-4'):
    #                         for label, value, unit in metrics:
    #                             _create_metric_card(label, value, unit)
                    
    #                 # Grid visualization tab
    #                 with ui.tab_panel(grid_tab):
    #                     create_grid_visualization(window, window_num)
                    
    #                 # Progression tables tab
    #                 with ui.tab_panel(tables_tab):
    #                     _add_progression_tables(analysis_type, window)
            
    #         # Show the window details card
    #         if 'window_details' in refs:
    #             refs['window_details'].style('display: block')
    #             print(f"DEBUG: Window details should now be visible")
    #         else:
    #             print(f"ERROR: No window_details element for {analysis_type}")
                
    #     except Exception as e:
    #         print(f"ERROR in display_window_details: {e}")
    #         import traceback
    #         traceback.print_exc()


    # def _display_window_details(analysis_type: str, window: dict):
    #     """Universal window details display with tabs."""
    #     try:
    #         refs = analysis_ui_refs[analysis_type]
    #         if 'window_container' not in refs:
    #             return
                
    #         container = refs['window_container']
    #         container.clear()
            
    #         with container:
    #             # Header with window info
    #             window_num = window.get("window_num", "?")
    #             position_mm = window.get("position_mm", 0)
    #             ui.label(f'Window {window_num} - Position: {position_mm:.1f} mm').classes('text-lg font-semibold mb-3')
                
    #             # Create tabs
    #             with ui.tabs().classes('w-full') as window_tabs:
    #                 metrics_tab = ui.tab('Metrics', icon='analytics')
    #                 grid_tab = ui.tab('Grid', icon='grid_on')
                
    #             with ui.tab_panels(window_tabs, value=metrics_tab).classes('w-full'):
                    
    #                 # Metrics tab - includes metrics and tables
    #                 with ui.tab_panel(metrics_tab):
    #                     # Metrics
    #                     metrics = _get_analysis_metrics(analysis_type, window)
    #                     with ui.grid(columns=3).classes('gap-4'):
    #                         for label, value, unit in metrics:
    #                             _create_metric_card(label, value, unit)
                        
    #                     # Progression tables
    #                     _add_progression_tables(analysis_type, window)
                    
    #                 # Grid tab
    #                 with ui.tab_panel(grid_tab):
    #                     create_grid_visualization(window)
            
    #         # Show the window details card
    #         if 'window_details' in refs:
    #             refs['window_details'].style('display: block')
                
    #     except Exception as e:
    #         print(f"ERROR in display_window_details: {e}")
    #         import traceback
    #         traceback.print_exc()
    def _display_window_details(analysis_type: str, window: dict):
        """Universal window details display with elegant design."""
        try:
            refs = analysis_ui_refs[analysis_type]
            if 'window_container' not in refs:
                return
                
            container = refs['window_container']
            container.clear()
            
            with container:
                # Elegant header with window number and position
                with ui.row().classes('items-center gap-4 mb-4'):
                    # Window number in colored box
                    window_num = window.get("window_num", "?")
                    with ui.element('div').classes('bg-blue-500 text-white px-3 py-1 rounded-lg font-bold'):
                        ui.label(f'{window_num}')
                    
                    # Position with elegant formatting
                    position_mm = window.get("position_mm", 0)
                    ui.label(f'Position: {position_mm:.1f} mm').classes('text-lg font-medium text-gray-700')
                
                # Create tabs
                with ui.tabs().classes('w-full') as window_tabs:
                    grid_tab = ui.tab('Grid', icon='dashboard')
                    tables_tab = ui.tab('Tables', icon='table_rows')
                
                with ui.tab_panels(window_tabs, value=grid_tab).classes('w-full'):
                    
                    # Grid tab - metrics and grid side by side, centered with padding
                    with ui.tab_panel(grid_tab):
                        with ui.row().classes('w-full justify-center'):
                            with ui.row().classes('gap-8').style('max-width: 1400px; width: 100%;'):
                                # Left: Metrics (30% of container)
                                with ui.column().style('flex: 0 0 30%;'):
                                    metrics = _get_analysis_metrics(analysis_type, window)
                                    with ui.grid(columns=1).classes('gap-3'):
                                        for label, value, unit in metrics:
                                            _create_metric_card(label, value, unit)
                                
                                # Right: Grid (65% of container)
                                with ui.column().style('flex: 0 0 65%;'):
                                    create_grid_visualization(window)
                    
                    # Tables tab
                    with ui.tab_panel(tables_tab):
                        _add_formatted_tables(analysis_type, window)
            
            # Show the window details card
            if 'window_details' in refs:
                refs['window_details'].style('display: block')
                
        except Exception as e:
            print(f"ERROR in display_window_details: {e}")
            import traceback
            traceback.print_exc()

    def _add_formatted_tables(analysis_type: str, window: dict):
        """Add formatted tables with auto-width columns in collapsible containers."""
        
        def format_number(val):
            """Format numbers to 3 decimal places."""
            try:
                return f'{float(val):.3f}'
            except:
                return str(val)
        
        # Determine which tables to show based on analysis type
        tables_to_show = []
        
        if analysis_type == 'burst':
            if window.get('subsection_details'):
                tables_to_show.append(('Subsection Details', 'subsection_details'))
            if window.get('year_summaries'):
                tables_to_show.append(('Year Summary', 'year_summaries'))
        elif analysis_type == 'collapse':
            if window.get('point_details'):
                tables_to_show.append(('Point Details', 'point_details'))
            if window.get('year_progression'):
                tables_to_show.append(('Year Progression', 'year_progression'))
        elif analysis_type in ['cf_bottom', 'cf_top']:
            if window.get('year_results'):
                tables_to_show.append(('Year Results', 'year_results'))
        
        # Center the tables container
        with ui.row().classes('w-full justify-center'):
            with ui.column().classes('gap-4').style('max-width: 1200px; width: 100%;'):
                for title, key in tables_to_show:
                    data = window.get(key, [])
                    if data:
                        # Collapsible expansion for each table
                        with ui.expansion(title, icon='table_chart').classes('w-full'):
                            _create_auto_width_table(data, format_number)

    def _create_auto_width_table(data: list, format_func):
        """Create a table with auto-width columns based on content."""
        if not data:
            return
        
        # Get column headers from first row
        headers = list(data[0].keys()) if data else []
        
        # Create centered container for table
        with ui.row().classes('w-full justify-center'):
            with ui.element('div').classes('overflow-auto inline-block'):
                with ui.element('table').classes('table-auto'):
                    # Header
                    with ui.element('thead'):
                        with ui.element('tr').classes('border-b bg-gray-50'):
                            for header in headers:
                                # Format header nicely (convert snake_case to Title Case)
                                formatted_header = header.replace('_', ' ').title()
                                with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium text-gray-700'):
                                    ui.label(formatted_header)
                    
                    # Body
                    with ui.element('tbody'):
                        for row in data[:100]:  # Limit rows to prevent performance issues
                            with ui.element('tr').classes('border-b hover:bg-gray-50'):
                                for header in headers:
                                    val = row.get(header, '')
                                    # Format numbers
                                    if isinstance(val, (int, float)):
                                        val = format_func(val)
                                    with ui.element('td').classes('px-3 py-2 text-sm'):
                                        ui.label(str(val))

    # def _get_analysis_metrics(analysis_type: str, window: dict) -> list:
    #     """Get metrics based on analysis type."""
    #     base_metrics = [
    #         ('Remaining Life', f'{window["remaining_life"]:.1f}', 'years'),
    #         ('Loss', f'{window["loss"]:.3f}', 'mm'),
    #         ('Est. Corr. Rate', f'{window["estimated_corr_rate"]:.3f}', 'mm/yr'),
    #         ('Reference Thickness', f'{window["tr"]:.3f}', 'mm')
    #     ]
        
    #     if analysis_type == 'collapse':
    #         specific = [
    #             ('Safety Factor', f'{window["safety_factor"]:.3f}', ''),
    #             ('MAWPr', f'{window["mawpr_psi"]:.1f}', 'psi')
    #         ]
    #     elif analysis_type == 'burst':
    #         specific = [
    #             ('RSF min', f'{window["rsf_min"]:.3f}', ''),
    #             ('RSFa limit', f'{window["rsfa_limit"]:.3f}', ''),
    #             ('MAWP', f'{window["mawp_psi"]:.1f}', 'psi'),
    #             ('Lambda max', f'{window.get("lambda_max", 0):.3f}', '')
    #         ]
    #     elif analysis_type in ['cf_bottom', 'cf_top']:
    #         specific = [
    #             ('Safety Factor', f'{window["safety_factor"]:.3f}', ''),
    #             ('Max Stress', f'{window.get("max_stress_mpa", 0):.1f}', 'MPa'),
    #             ('Theta', f'{window.get("theta", 0):.1f}', '°'),
    #             ('Groove Depth', f'{window.get("groove_depth", 0):.3f}', 'mm')
    #         ]
    #     else:
    #         specific = []
        
    #     return specific + base_metrics
    def _get_analysis_metrics(analysis_type: str, window: dict) -> list:
        """Get metrics based on analysis type."""
        base_metrics = [
            ('Remaining Life', f'{window.get("remaining_life", 0):.1f}', 'years'),
            ('Loss', f'{window.get("loss", 0):.3f}', 'mm'),
            ('Est. Corr. Rate', f'{window.get("estimated_corr_rate", 0):.3f}', 'mm/yr'),
            ('Reference Thickness', f'{window.get("tr", 0):.3f}', 'mm')
        ]
        
        if analysis_type == 'collapse':
            # Only the single allowable external pressure value
            specific = [
                ('Allowable External Pressure', f'{window.get("allowable_collapse_psi", 0):.1f}', 'psi')
            ]
        elif analysis_type == 'burst':
            # Only window-specific lambda (not the other metrics that are in year summaries)
            specific = [
                ('Lambda', f'{window.get("lambda", 0):.3f}', '')
            ]
        elif analysis_type in ['cf_bottom', 'cf_top']:
            # No specific metrics for CF - only base metrics
            specific = []
        else:
            specific = []
        
        return specific + base_metrics

    # def _add_progression_tables(analysis_type: str, window: dict):
    #     """Add progression tables based on analysis type."""
    #     with ui.expansion('Year Progression', icon='timeline').classes('w-full mt-4'):
    #         if analysis_type == 'collapse' and window.get('year_progression'):
    #             columns = [
    #                 {'name': 'year', 'label': 'Year', 'field': 'year', 'align': 'center'},
    #                 {'name': 'mawpr', 'label': 'MAWPr', 'field': 'mawpr', 'align': 'right'},
    #                 {'name': 'sf', 'label': 'Safety Factor', 'field': 'safety_factor', 'align': 'right'}
    #             ]
    #             rows = window['year_progression'][:10]
    #             ui.table(columns=columns, rows=rows, row_key='year').classes('w-full')
                
    #         elif analysis_type == 'burst' and window.get('year_summaries'):
    #             columns = [
    #                 {'name': 'year', 'label': 'Year', 'field': 'year', 'align': 'center'},
    #                 {'name': 'rsf', 'label': 'RSF min', 'field': 'rsf_min', 'align': 'right'},
    #                 {'name': 'lambda', 'label': 'Lambda', 'field': 'lambda_max', 'align': 'right'},
    #                 {'name': 'mawp', 'label': 'MAWP', 'field': 'mawp', 'align': 'right'}
    #             ]
    #             rows = window['year_summaries'][:10]
    #             ui.table(columns=columns, rows=rows, row_key='year').classes('w-full')
                
    #         elif analysis_type in ['cf_bottom', 'cf_top'] and window.get('year_results'):
    #             columns = [
    #                 {'name': 'year', 'label': 'Year', 'field': 'year', 'align': 'center'},
    #                 {'name': 'stress', 'label': 'Max Stress', 'field': 'maximum_stress', 'align': 'right'},
    #                 {'name': 'sf', 'label': 'Safety Factor', 'field': 'safety_factor', 'align': 'right'},
    #                 {'name': 'tc', 'label': 'tc', 'field': 'tc', 'align': 'right'}
    #             ]
    #             rows = window['year_results'][:10]
    #             ui.table(columns=columns, rows=rows, row_key='year').classes('w-full')
    def _add_progression_tables(analysis_type: str, window: dict):
        """Add progression tables based on analysis type."""
        
        # BURST - Subsection details table (Table 1)
        if analysis_type == 'burst' and window.get('subsection_details'):
            with ui.expansion('Subsection Details (Table 1)', icon='view_list').classes('w-full mt-4'):
                columns = [
                    {'name': 'i', 'label': 'i', 'field': 'i', 'align': 'center'},
                    {'name': 'ssi', 'label': 'Ssi', 'field': 'ssi', 'align': 'right'},
                    {'name': 'sei', 'label': 'Sei', 'field': 'sei', 'align': 'right'},
                    {'name': 'length', 'label': '2*Si', 'field': 'si_2', 'align': 'right'},  # Changed from length_2si
                    {'name': 'lambda_i', 'label': 'λi', 'field': 'lamda_i', 'align': 'right'},
                    {'name': 'start_idx', 'label': 'Start Index', 'field': 'ref_point_start', 'align': 'right'},  # Changed
                    {'name': 'end_idx', 'label': 'End Index', 'field': 'ref_point_end', 'align': 'right'},  # Changed
                    {'name': 'area_j', 'label': 'Area_j', 'field': 'area_j', 'align': 'right'},
                    {'name': 'area_0', 'label': 'Area_0', 'field': 'area_0', 'align': 'right'},
                    {'name': 'area_i', 'label': 'Area_i', 'field': 'area_i', 'align': 'right'},
                    {'name': 'di', 'label': 'Di', 'field': 'di', 'align': 'right'},
                    {'name': 'mti', 'label': 'Mti', 'field': 'mti', 'align': 'right'},
                    {'name': 'rsfi', 'label': 'RSFi', 'field': 'rsfi', 'align': 'right'},
                    {'name': 'ti', 'label': 'ti', 'field': 'ti', 'align': 'right'},
                    {'name': 'mawpi', 'label': 'MAWPi', 'field': 'mawpi', 'align': 'right'},
                    {'name': 'ref_point', 'label': 'Ref Point', 'field': 'reference_point_num', 'align': 'right'},
                    {'name': 'year', 'label': 'Year', 'field': 'year', 'align': 'right'},  # Changed from year_i
                    {'name': 'fca', 'label': 'FCA', 'field': 'fca', 'align': 'right'},
                    {'name': 'fcaml', 'label': 'FCAml', 'field': 'fca_ml', 'align': 'right'},  # Changed from fcaml
                    {'name': 'rt', 'label': 'Rt', 'field': 'rt', 'align': 'right'},
                    {'name': 'flag', 'label': 'Flag', 'field': 'flag', 'align': 'center'},
                    {'name': 'lim_flaw', 'label': 'Lim Flaw Check', 'field': 'lim_flaw_check', 'align': 'right'},
                    {'name': 'tc', 'label': 'tc', 'field': 'tc', 'align': 'right'},
                    {'name': 'rsfr', 'label': 'RSFr', 'field': 'rsfr', 'align': 'right'}
                ]
                rows = window.get('subsection_details', [])
                if rows:  # Safety check
                    ui.table(columns=columns, rows=rows, row_key='i').classes('w-full')
        
        # BURST - Year summaries table (Table 2)
        if analysis_type == 'burst' and window.get('year_summaries'):
            with ui.expansion('Year Summary (Table 2)', icon='timeline').classes('w-full mt-4'):
                columns = [
                    {'name': 'year', 'label': 'Year', 'field': 'year', 'align': 'center'},
                    {'name': 'rsf_min', 'label': 'RSFmin', 'field': 'rsf_min', 'align': 'right'},
                    {'name': 'lambda_max', 'label': 'LambdaMax', 'field': 'lambda_max', 'align': 'right'},
                    {'name': 'rsf_rsfa', 'label': 'RSFmin/RSFa', 'field': 'rsf_rsfa_ratio', 'align': 'right'},
                    {'name': 'rsf_rsfa_limit', 'label': 'RSFmin/RSFa_limit', 'field': 'rsf_rsfa_limit_ratio', 'align': 'right'},
                    {'name': 'rsfa_limit', 'label': 'RSFa_limit', 'field': 'rsfa_limit', 'align': 'right'},
                    {'name': 'mawp', 'label': 'MAWPi', 'field': 'mawp', 'align': 'right'}
                ]
                rows = window.get('year_summaries', [])
                if rows:  # Safety check
                    ui.table(columns=columns, rows=rows, row_key='year').classes('w-full')
        
        # COLLAPSE - Point-by-point details (Table 1)
        if analysis_type == 'collapse' and window.get('point_details'):
            with ui.expansion('Point Details (Table 1)', icon='view_list').classes('w-full mt-4'):
                columns = [
                    {'name': 'k', 'label': 'k', 'field': 'k', 'align': 'center'},
                    {'name': 'thickness', 'label': 'ti*25.4 (mm)', 'field': 'thickness_mm', 'align': 'right'},
                    {'name': 'position', 'label': 'Si Position (mm)', 'field': 'position_mm', 'align': 'right'},
                    {'name': 'allowable', 'label': 'AllowableCollapsePlastic (psi)', 'field': 'allowable_collapse_plastic_psi', 'align': 'right'},
                    {'name': 'year', 'label': 'year_i', 'field': 'year_i', 'align': 'center'}
                ]
                rows = window['point_details']
                ui.table(columns=columns, rows=rows, row_key='k').classes('w-full')
        
        # COLLAPSE - Year progression (Table 2)
        if analysis_type == 'collapse' and window.get('year_progression'):
            with ui.expansion('Year Progression (Table 2)', icon='timeline').classes('w-full mt-4'):
                columns = [
                    {'name': 'year', 'label': 'year_i', 'field': 'year', 'align': 'center'},
                    {'name': 'mawpr', 'label': 'MAWPr', 'field': 'mawpr', 'align': 'right'},
                    {'name': 'sf', 'label': 'Safety_factor', 'field': 'safety_factor', 'align': 'right'}
                ]
                rows = window['year_progression']
                ui.table(columns=columns, rows=rows, row_key='year').classes('w-full')
        
        # CF BOTTOM/TOP - Year results
        # CF BOTTOM/TOP - Year results
        if analysis_type in ['cf_bottom', 'cf_top'] and window.get('year_results'):
            with ui.expansion('Year Results', icon='timeline').classes('w-full mt-4'):
                columns = [
                    {'name': 'year', 'label': 'year', 'field': 'year', 'align': 'center'},
                    {'name': 'fca', 'label': 'FCA (mm)', 'field': 'fca_ml', 'align': 'right'},  # Changed from 'fca'
                    {'name': 'tc', 'label': 'tc (mm)', 'field': 'tc', 'align': 'right'},
                    {'name': 'di', 'label': 'Di (mm)', 'field': 'din_corr', 'align': 'right'},  # Changed from 'di'
                    {'name': 'df', 'label': 'Df (mm)', 'field': 'df', 'align': 'right'},
                    {'name': 'groove_length', 'label': 'Groove Length', 'field': 'c_groove_length', 'align': 'right'},  # Changed
                    {'name': 'rt', 'label': 'Rt', 'field': 'rt', 'align': 'right'},
                    {'name': 'ai', 'label': 'Ai (mm²)', 'field': 'ai', 'align': 'right'},
                    {'name': 'aio', 'label': 'Aio (mm²)', 'field': 'aio', 'align': 'right'},
                    {'name': 'lambda', 'label': 'λ', 'field': 'lamda_i', 'align': 'right'},  # Changed from 'lambda'
                    {'name': 'max_stress', 'label': 'Max Stress', 'field': 'maximum_stress', 'align': 'right'},
                    {'name': 'uf', 'label': 'Utilization Factor', 'field': 'utilization_factor', 'align': 'right'},  # Need to calculate
                    {'name': 'groove_depth', 'label': 'Groove Depth (mm)', 'field': 'd', 'align': 'right'}  # Changed from 'groove_depth'
                ]
                rows = window.get('year_results', [])
        
                # Add calculated utilization factor
                for row in rows:
                    if 'maximum_stress' in row and 'safety_factor' in row:
                        row['utilization_factor'] = 1.0 / row['safety_factor'] if row['safety_factor'] > 0 else 0
                
                if rows:  # Safety check
                    ui.table(columns=columns, rows=rows, row_key='year').classes('w-full')

    def _create_metric_card(label: str, value: str, unit: str):
        """Create a metric display card."""
        with ui.card().classes('p-3'):
            ui.label(label).classes('text-xs text-gray-500')
            with ui.row().classes('items-baseline gap-1'):
                ui.label(value).classes('text-lg font-semibold')
                if unit:
                    ui.label(unit).classes('text-sm text-gray-500')

    def _toggle_window_cards():
        is_global = int(mode_slider.value) == 1
        local_card.visible = not is_global
        global_card.visible = is_global

    def _recompute_derived_inputs():
        """Compute derived values that are calculated, not input."""
        try:
            # Reference WT = nominal * 25.4
            ref_wt = round(float(values['nominal_wall_in'].value) * MM_PER_IN, 3)
            values['reference_wall_thickness_mm'].value = ref_wt

            # GML mirrors LML
            values['corrosion_rate_gml_mm_per_yr'].value = round(float(values['corrosion_rate_lml_mm_per_yr'].value), 3)

            top_internal = float(values['top_internal_pressure_psi'].value or 0.0)
            mud_ppg = float(values['internal_mud_ppg'].value or 0.0)
            water_depth = float(values['water_depth_ft'].value or 0.0)
            
            bottom_internal = top_internal + (mud_ppg * PSI_PER_FT_MUD_PER_PPG * water_depth)
            bottom_external = PSI_PER_FT_WATER * water_depth
            differential = bottom_internal - bottom_external
            
            values['bottom_internal_pressure_psi'].value = round(bottom_internal, 3)
            values['bottom_external_pressure_psi'].value = round(bottom_external, 3)
            values['differential_pressure_psi'].value = round(differential, 3)

            # Auto-calculate c from grid/geometry
            g = getattr(getattr(ctx, 'state', None), 'grid_mm', None)
            c_auto = _derive_c_mm(
                g,
                float(values['external_diameter_in'].value or 0.0),
                float(values['internal_diameter_in'].value or 0.0),
                float(values['nominal_wall_in'].value or 0.0),
                default_bins=int(getattr(inputs, 'lml_row_size', 64) or 64),
            )
            values['c_factor'].value = round(c_auto, 3)

        except Exception:
            pass

    # Hidden inputs that need to be in the data dict but not shown
    # Create them as hidden values
    hidden_values = {
        'loss_mm': inputs.loss_mm,
        'groove_angle_deg': inputs.groove_angle_deg,
        'groove_depth_mm': inputs.groove_depth_mm,
        'bending_mx_ft_kips': inputs.bending_mx_ft_kips,
    }

    # mark-dirty (no auto-calc)
    def mark_dirty(*_):
        _recompute_derived_inputs()
        status_lbl.set_text('Inputs changed - press Calculate')

    for w in values.values():
        w.on('change', mark_dirty)
    mode_slider.on('change', mark_dirty)
    _toggle_window_cards()
    _recompute_derived_inputs()

    # ---------- progress + updaters (rest remains same) ----------
    prog_q: "queue.Queue[tuple[float,str]]" = queue.Queue()

    # def _update_lml_table_and_chart(out: Dict[str, float]) -> None:
    #     # Get the stored run_analyses
    #     run_analyses = _last_run_analyses.get('analyses', {})
    #     if not run_analyses:
    #         run_analyses = {'collapse': True, 'burst': True, 'cf_bottom': True, 'cf_top': True}
    #     # (same implementation as before)
    #     tbl = _lml_tbl_ref['tbl']
    #     if tbl:
    #         mode = (out.get('mode') or out.get('analysis_mode') or '').lower()

    #         if mode == 'global' and isinstance(out.get('windows'), dict):
    #             rows = [
    #                 {'mode': 'Collapse',
    #                  'rl': out.get('min_rl_collapse_years'),
    #                  'pos': out.get('min_rl_collapse_pos_mm')},
    #                 {'mode': 'Burst',
    #                  'rl': out.get('min_rl_burst_years'),
    #                  'pos': out.get('min_rl_burst_pos_mm')},
    #                 {'mode': 'Axial/BM/Internal Pressure',
    #                  'rl': (out.get('min_rl_cf_bottom_years')
    #                         if (out.get('min_rl_cf_bottom_years') or 1e9) <= (out.get('min_rl_cf_top_years') or 1e9)
    #                         else out.get('min_rl_cf_top_years')),
    #                  'pos': (out.get('min_rl_cf_bottom_pos_mm')
    #                         if (out.get('min_rl_cf_bottom_years') or 1e9) <= (out.get('min_rl_cf_top_years') or 1e9)
    #                         else out.get('min_rl_cf_top_pos_mm'))},
    #                 {'mode': 'Only Axial', 'rl': None, 'pos': None},
    #             ]
    #         else:
    #             rows = [
    #                 {'mode': 'Collapse', 'rl': out.get('ep_remaining_life_years'), 'pos': None},
    #                 {'mode': 'Burst', 'rl': out.get('ip_remaining_life_years'), 'pos': None},
    #                 {'mode': 'Axial/BM/Internal Pressure', 'rl': out.get('cf_remaining_life_years'), 'pos': None},
    #                 {'mode': 'Only Axial', 'rl': None, 'pos': None},
    #             ]

    #         for r in rows:
    #             if isinstance(r.get('rl'), (float, int)):
    #                 r['rl'] = round(float(r['rl']), 3)
    #             if isinstance(r.get('pos'), (float, int)):
    #                 r['pos'] = round(float(r['pos']), 3)

    #         tbl.rows = rows
    #         tbl.update()

    #     ch = _lml_chart_ref['chart']
    #     if not ch:
    #         return

    #     xs = out.get('positions_mm', []) or []
    #     s_cf_bottom = out.get('series_cf_bottom_years', []) or []
    #     s_collapse = out.get('series_collapse_years', []) or []
    #     s_cf_top = out.get('series_cf_top_years', []) or []
    #     s_burst = out.get('series_burst_years', []) or []

    #     opt = ch.options
    #     if isinstance(opt.get('xAxis'), list) and opt['xAxis']:
    #         opt['xAxis'][0]['data'] = xs
    #     else:
    #         opt['xAxis'] = [{'type': 'category', 'name': 'Longitudinal Distance (mm)', 'data': xs}]

    #     opt.setdefault('series', [])
    #     opt['series'].clear()
    #     opt['series'].extend([
    #         {'type': 'line', 'name': 'Tension/BM & Int. Pressure (Bottom)', 'data': s_cf_bottom, 'showSymbol': True, 'symbol': 'circle', 'smooth': False},
    #         {'type': 'line', 'name': 'Collapse Pressure (Longitudinal)', 'data': s_collapse, 'showSymbol': True, 'symbol': 'circle', 'smooth': False},
    #         {'type': 'line', 'name': 'Tension (Top)', 'data': s_cf_top, 'showSymbol': True, 'symbol': 'circle', 'smooth': False},
    #         {'type': 'line', 'name': 'Burst Pressure (Longitudinal, Bottom)', 'data': s_burst, 'showSymbol': True, 'symbol': 'circle', 'smooth': False},
    #     ])
    #     ch.update()

    # Debug refresh button
    with ui.row().classes('w-full justify-center mt-4'):
        def manual_refresh():
            if hasattr(calc_screen, 'last_output'):
                _update_individual_charts(calc_screen.last_output)
                ui.notify('Charts refreshed')
            else:
                ui.notify('No calculation results to refresh')
        
        ui.button('Manual Chart Refresh', on_click=manual_refresh).classes('bg-blue-500')
        
    def _update_lml_table_and_chart(out: Dict[str, float]) -> None:
        # Get the stored run_analyses
        run_analyses = _last_run_analyses.get('analyses', {})
        if not run_analyses:
            # Fall back to checking all if not stored
            run_analyses = {
                'collapse': True,
                'burst': True,
                'cf_bottom': True,
                'cf_top': True
            }
        
        # Update table
        tbl = _lml_tbl_ref['tbl']
        if tbl:
            mode = (out.get('mode') or out.get('analysis_mode') or '').lower()

            if mode == 'global' and isinstance(out.get('windows'), dict):
                rows = []
                
                if run_analyses.get('collapse', False):
                    rows.append({
                        'mode': 'Collapse',
                        'rl': out.get('min_rl_collapse_years'),
                        'pos': out.get('min_rl_collapse_pos_mm')
                    })
                
                if run_analyses.get('burst', False):
                    rows.append({
                        'mode': 'Burst',
                        'rl': out.get('min_rl_burst_years'),
                        'pos': out.get('min_rl_burst_pos_mm')
                    })
                
                # CF Bottom/Top combined row
                cf_bottom_rl = out.get('min_rl_cf_bottom_years') if run_analyses.get('cf_bottom', False) else None
                cf_top_rl = out.get('min_rl_cf_top_years') if run_analyses.get('cf_top', False) else None
                
                if cf_bottom_rl is not None or cf_top_rl is not None:
                    if cf_bottom_rl is not None and cf_top_rl is not None:
                        if cf_bottom_rl <= cf_top_rl:
                            rows.append({
                                'mode': 'Axial/BM/Internal Pressure',
                                'rl': cf_bottom_rl,
                                'pos': out.get('min_rl_cf_bottom_pos_mm')
                            })
                        else:
                            rows.append({
                                'mode': 'Axial/BM/Internal Pressure',
                                'rl': cf_top_rl,
                                'pos': out.get('min_rl_cf_top_pos_mm')
                            })
                    elif cf_bottom_rl is not None:
                        rows.append({
                            'mode': 'Axial/BM/Internal Pressure',
                            'rl': cf_bottom_rl,
                            'pos': out.get('min_rl_cf_bottom_pos_mm')
                        })
                    else:
                        rows.append({
                            'mode': 'Axial/BM/Internal Pressure',
                            'rl': cf_top_rl,
                            'pos': out.get('min_rl_cf_top_pos_mm')
                        })
                
                # Only add "Only Axial" if CF Top was run
                if run_analyses.get('cf_top', False):
                    rows.append({'mode': 'Only Axial', 'rl': None, 'pos': None})
                    
            else:
                rows = []
                if run_analyses.get('collapse', False):
                    rows.append({'mode': 'Collapse', 'rl': out.get('ep_remaining_life_years'), 'pos': None})
                if run_analyses.get('burst', False):
                    rows.append({'mode': 'Burst', 'rl': out.get('ip_remaining_life_years'), 'pos': None})
                if run_analyses.get('cf_bottom', False) or run_analyses.get('cf_top', False):
                    rows.append({'mode': 'Axial/BM/Internal Pressure', 'rl': out.get('cf_remaining_life_years'), 'pos': None})
                if run_analyses.get('cf_top', False):
                    rows.append({'mode': 'Only Axial', 'rl': None, 'pos': None})

            for r in rows:
                if isinstance(r.get('rl'), (float, int)):
                    r['rl'] = round(float(r['rl']), 3)
                if isinstance(r.get('pos'), (float, int)):
                    r['pos'] = round(float(r['pos']), 3)

            tbl.rows = rows
            tbl.update()

        
        # Update chart with extensive debugging
        ch = _lml_chart_ref['chart']
        if not ch:
            print("ERROR: Chart ref is None")
            return

        xs = out.get('positions_mm', []) or []
        
        # Get series data
        series_data = {
            'cf_bottom': out.get('series_cf_bottom_years', []),
            'collapse': out.get('series_collapse_years', []),
            'cf_top': out.get('series_cf_top_years', []),
            'burst': out.get('series_burst_years', [])
        }
        
        # Build new series
        new_series = []
        series_configs = [
            ('cf_bottom', 'Tension/BM & Int. Pressure (Bottom)', '#10b981'),
            ('collapse', 'Collapse Pressure (Longitudinal)', '#3b82f6'),
            ('cf_top', 'Tension (Top)', '#f59e0b'),
            ('burst', 'Burst Pressure (Longitudinal, Bottom)', '#ef4444')
        ]
        
        for key, name, color in series_configs:
            if run_analyses.get(key, False) and series_data[key]:
                new_series.append({
                    'type': 'line',
                    'name': name,
                    'data': series_data[key],
                    'showSymbol': True,
                    'symbol': 'circle',
                    'smooth': False,
                    'itemStyle': {'color': color},
                    'lineStyle': {'width': 2}
                })
        
        # APPROACH 1: Direct modification
        # Update xAxis data
        if isinstance(ch.options.get('xAxis'), list):
            ch.options['xAxis'][0]['data'] = xs
        else:
            ch.options['xAxis']['data'] = xs
        
        # Replace series
        ch.options['series'] = new_series
        
        # Force update
        ch.update()
        
        # If that doesn't work, try forcing a refresh with a small delay
        import asyncio
        async def delayed_update():
            await asyncio.sleep(0.1)
            ch.update()
        
        asyncio.create_task(delayed_update())
    # ---------- calculate ----------
    async def on_calculate_async():
        # Gather all inputs including hidden values
        data = {k: w.value for k, w in values.items()}
        data.update(hidden_values)  # Add hidden calculated values
        data['analysis_mode'] = 'global' if int(mode_slider.value) == 1 else 'local'
        
        run_analyses = {
            'collapse': analysis_toggles['collapse'].value,
            'burst': analysis_toggles['burst'].value,
            'cf_bottom': analysis_toggles['cf_bottom'].value,
            'cf_top': analysis_toggles['cf_top'].value,
        }
        
        _last_run_analyses['analyses'] = run_analyses

        ins = CalcInputs.from_dict(data)
        
        # Keep visibility-specific flags
        for k in ('axial_lml_col_size', 'collapse_lml_col_size', 'von_mises_lml_col_size', 'burst_lml_col_size',
                  'global_window_points', 'global_window_step_points', 'global_start_col_points'):
            if k in data:
                setattr(ins, k, data[k])

        g = getattr(getattr(ctx, 'state', None), 'grid_mm', None)
        grid_info.set_text(f'Using grid: {len(g)}×{len(g[0])}' if (g and len(g) and len(g[0]))
                           else 'No grid attached (using nominal/reference values)')

        c_auto = _derive_c_mm(
            g,
            float(values['external_diameter_in'].value or 0.0),
            float(values['internal_diameter_in'].value or 0.0),
            float(values['nominal_wall_in'].value or 0.0),
            default_bins=int(getattr(inputs, 'lml_row_size', 64) or 64),
        )
        
        status_lbl.set_text('Calculating…')
        calc_btn.disable()
        pb.set_value(0.02)

        def _progress(frac: float, label: str = '') -> None:
            try:
                prog_q.put_nowait((max(0.0, min(1.0, float(frac))), label or ''))
            except Exception:
                pass

        async def progress_drain():
            while True:
                try:
                    frac, _ = prog_q.get_nowait()
                    pb.set_value(frac)
                except Exception:
                    await asyncio.sleep(0.05)
                else:
                    await asyncio.sleep(0)

        drain_task = asyncio.create_task(progress_drain())
        try:
            out = await asyncio.to_thread(engine.compute, ins, g, ins.s_mm, c_auto, _progress, run_analyses)
            print(f"DEBUG on_calculate_async received:")
            print(f"  - run_analyses: {run_analyses}")
            print(f"  - positions_mm: {len(out.get('positions_mm', []))} points")
            print(f"  - series data lengths: collapse={len(out.get('series_collapse_years', []))}, "
                f"burst={len(out.get('series_burst_years', []))}, "
                f"cf_bottom={len(out.get('series_cf_bottom_years', []))}, "
                f"cf_top={len(out.get('series_cf_top_years', []))}")
        finally:
            drain_task.cancel()

        pb.set_value(1.0)
        push_results(out)
        _update_lml_table_and_chart(out)
        print(f"DEBUG: Output keys: {out.keys()}")
        print(f"DEBUG: Has windows? {'windows' in out}")

        # Store comprehensive window results
        if 'windows' in out:
            window_results_storage.clear()
            for analysis_type in ['collapse', 'burst', 'cf_bottom', 'cf_top']:
                if analysis_type in out['windows']:
                    window_results_storage[analysis_type] = out['windows'][analysis_type]
                    print(f"DEBUG: Stored {len(out['windows'][analysis_type])} windows for {analysis_type}")
                    # Debug: print first window data
                    if out['windows'][analysis_type]:
                        first_window = out['windows'][analysis_type][0]
                        print(f"First {analysis_type} window: pos={first_window.get('position_mm'):.1f}, rl={first_window.get('remaining_life'):.1f}")
        else:
            print("DEBUG: No 'windows' key in output!")

        # Hide all window details initially
        for refs in analysis_ui_refs.values():
            if 'window_details' in refs:
                refs['window_details'].style('display: none')
        _update_individual_charts(out)
        calc_screen.last_output = out

        if 'windows' in out:
            window_results_storage.clear()
            for analysis_type in ['collapse', 'burst', 'cf_bottom', 'cf_top']:
                if analysis_type in out['windows']:
                    window_results_storage[analysis_type] = out['windows'][analysis_type]

        # Hide all window details initially
        for refs in analysis_ui_refs.values():
            if 'window_details' in refs:
                refs['window_details'].style('display: none')

        # ADD THIS after the updates:
        tabs_container.visible = True
        tab_refs['overview'].visible = True
        tab_refs['collapse'].visible = run_analyses.get('collapse', False)
        tab_refs['burst'].visible = run_analyses.get('burst', False)
        tab_refs['cf_bottom'].visible = run_analyses.get('cf_bottom', False)
        tab_refs['cf_top'].visible = run_analyses.get('cf_top', False)

        # Set active tab
        if tab_refs['overview'].visible:
            tabs.value = tab_overview
        elif tab_refs['collapse'].visible:
            tabs.value = tab_collapse
        elif tab_refs['burst'].visible:
            tabs.value = tab_burst
        elif tab_refs['cf_bottom'].visible:
            tabs.value = tab_cf_bottom
        elif tab_refs['cf_top'].visible:
            tabs.value = tab_cf_top

        status_lbl.set_text('Up to date')
        calc_btn.enable()

    for w in values.values():
        w.on('blur', _recompute_derived_inputs)

    calc_btn.on('click', on_calculate_async)















































    
# # app/screens/batch_screen.py
# from nicegui import ui, app
# from typing import Dict, List, Optional
# import asyncio
# import uuid
# from datetime import datetime
# from pathlib import Path
# from urllib.parse import parse_qs, urlparse


# def batch_screen(ctx, batch_id=None):
#     """Batch processing screen with preset management and parallel execution."""
#     print(f"DEBUG batch_screen: Received batch_id = {batch_id}")
#     # Get current URL query parameters
#     if not hasattr(batch_screen, 'current_batch_id'):
#         batch_screen.current_batch_id = batch_id
#         batch_screen.selected_items = set()
#     elif batch_id != batch_screen.current_batch_id:
#         # Loading a different batch
#         batch_screen.current_batch_id = batch_id
#         batch_screen.selected_items = set()
    

#     batch = None
#     batch_name = None
#     if batch_screen.current_batch_id:
#         # Get fresh batch data every time
#         batch = ctx.batch_service.get_batch_session(batch_screen.current_batch_id)
#         if batch:
#             batch_name = batch['name']
#             # Store fresh data for use in refresh functions
#             batch_screen.current_batch_data = batch
#     # Header
#     with ui.header().classes('items-center justify-between q-px-md'):
#         with ui.row().classes('items-center gap-3'):
#             ui.button(icon='arrow_back', on_click=lambda: ui.navigate.to('/')).props('flat')
#             ui.icon('batch_prediction').classes('text-h5')
#             ui.label('Batch Analysis').classes('text-h5')
#             if batch_name:
#                 ui.label(f'- {batch_name}').classes('text-h5 text-blue')

#         with ui.row().classes('gap-2'):
#             ui.button('Browse Sessions', icon='folder_open',
#                 on_click=lambda: show_batch_browser(ctx)
#             ).props('flat')
            
#             ui.button('New Batch', icon='add',
#                 on_click=lambda: create_new_batch(ctx)
#             ).props('unelevated color=primary')
    
#     # Main content
#     with ui.row().classes('w-full').style('height: calc(100vh - 64px)'):
        
#         # Left panel - Files
#         with ui.column().classes('w-96 bg-grey-1 q-pa-md').style('overflow-y: auto'):
            
#             # File upload card
#             with ui.card().classes('w-full q-mb-md'):
#                 ui.label('Add Files').classes('text-subtitle1 q-mb-sm')
                
#                 def handle_upload(e):
#                     print(f"DEBUG: Upload event triggered")
#                     print(f"DEBUG: Event type: {type(e)}")
#                     print(f"DEBUG: Has 'files' attr: {hasattr(e, 'files')}")
#                     print(f"DEBUG: Has 'content' attr: {hasattr(e, 'content')}")
                    
#                     if not batch_screen.current_batch_id:
#                         # Create batch if none exists
#                         batch_screen.current_batch_id = ctx.batch_service.create_batch_session()
#                         print(f"DEBUG: Created new batch: {batch_screen.current_batch_id}")
                    
#                     files = []
                    
#                     # The issue is likely here - NiceGUI upload events work differently
#                     try:
#                         # For NiceGUI, the uploaded file is in e.content
#                         content = e.content.read()
#                         filename = e.name
#                         files.append((filename, content))
#                         print(f"DEBUG: Read file: {filename}, size: {len(content)} bytes")
#                     except Exception as ex:
#                         print(f"DEBUG: Error reading file: {ex}")
#                         ui.notify(f'Error reading file: {str(ex)}', type='negative')
#                         return
                    
#                     # Add files to batch
#                     try:
#                         item_ids = ctx.batch_service.add_files_to_batch(
#                             batch_screen.current_batch_id, 
#                             files
#                         )
#                         print(f"DEBUG: Added items to batch: {item_ids}")
#                         ui.notify(f'Added {len(files)} files', type='positive')
#                         refresh_file_list()
#                     except Exception as ex:
#                         print(f"DEBUG: Error adding to batch: {ex}")
#                         ui.notify(f'Error adding files: {str(ex)}', type='negative')
#                 ui.upload(
#                     label='Drop Excel/CSV files here',
#                     on_upload=handle_upload,
#                     multiple=True,
#                     auto_upload=True
#                 ).props('accept=".xlsx,.xls,.csv"').classes('w-full')
            
#             # File list
#             file_list_container = ui.column().classes('w-full gap-2')
            
#             def refresh_file_list():
#                 file_list_container.clear()
                
#                 if not batch_screen.current_batch_id:
#                     with file_list_container:
#                         ui.label('No batch session active').classes('text-grey-5')
#                     return
                
#                 batch = ctx.batch_service.get_batch_session(batch_screen.current_batch_id)
#                 batch_screen.current_batch_data = batch

#                 if not batch or not batch.get('items'):
#                     with file_list_container:
#                         ui.label('No files added yet').classes('text-grey-5')
#                     return
                
#                 with file_list_container:
#                     # Select all checkbox
#                     def toggle_all(e):
#                         if e.value:
#                             batch_screen.selected_items = {item['id'] for item in batch['items']}
#                         else:
#                             batch_screen.selected_items.clear()
#                         refresh_file_list()
                    
#                     with ui.row().classes('items-center w-full q-mb-sm'):
#                         ui.checkbox('Select All', on_change=toggle_all)
#                         ui.space()
#                         ui.label(f'{len(batch["items"])} files').classes('text-caption')
                    
#                     # File items
#                     for item in batch['items']:
#                         create_file_item(ctx, item)
            
#             def create_file_item(ctx, item):
#                 """Create a file item in the list."""
#                 is_selected = item['id'] in batch_screen.selected_items
                
#                 with ui.card().classes('w-full cursor-pointer').on('click', 
#                     lambda: toggle_item_selection(item['id'])):
                    
#                     with ui.row().classes('items-center no-wrap'):
#                         # Checkbox
#                         ui.checkbox(value=is_selected).props('dense')
                        
#                         # File info
#                         with ui.column().classes('flex-grow'):
#                             ui.label(item['filename']).classes('text-subtitle2')
                            
#                             # Status and preset
#                             with ui.row().classes('items-center gap-2'):
#                                 if item['status'] == 'complete':
#                                     ui.chip('Complete', color='green').props('size=sm')
                                    
#                                     # FIX: Parse results_summary if it's a string
#                                     if item.get('results_summary'):
#                                         import json
#                                         if isinstance(item['results_summary'], str):
#                                             try:
#                                                 summary = json.loads(item['results_summary'])
#                                                 min_rl = summary.get('min_rl')
#                                                 if min_rl is not None:  # FIX: Check for None explicitly
#                                                     ui.label(f'Min RL: {min_rl:.1f} years').classes('text-caption')
#                                             except:
#                                                 pass
#                                         elif isinstance(item['results_summary'], dict):
#                                             min_rl = item['results_summary'].get('min_rl')
#                                             if min_rl is not None:  # FIX: Also here
#                                                 ui.label(f'Min RL: {min_rl:.1f} years').classes('text-caption')
                                                
#                                 elif item['status'] == 'error':
#                                     ui.chip('Error', color='red').props('size=sm')
#                                 else:
#                                     ui.chip('Pending', color='grey').props('size=sm')
                                
#                                 ui.label(f"Preset: {item.get('preset_name', 'default')}").classes('text-caption')
                        
#                         # Actions
#                         if item.get('last_analysis_id'):
#                             ui.button(icon='visibility', 
#                                 on_click=lambda i=item: view_item_details(ctx, i)
#                             ).props('flat dense round')
            
#             def toggle_item_selection(item_id):
#                 if item_id in batch_screen.selected_items:
#                     batch_screen.selected_items.remove(item_id)
#                 else:
#                     batch_screen.selected_items.add(item_id)
#                 refresh_file_list()
            
#             refresh_file_list()
        
#         # Middle panel - Presets and controls
#         with ui.column().classes('w-96 q-pa-md bg-white').style('border-left: 1px solid #e0e0e0'):
            
#             # Presets section
#             with ui.card().classes('w-full q-mb-md'):
#                 ui.label('Input Presets').classes('text-subtitle1 q-mb-sm')
                
#                 preset_container = ui.column().classes('w-full gap-2')
                
#                 def refresh_presets():
#                     preset_container.clear()
                    
#                     if not batch_screen.current_batch_id:
#                         return
                    
#                     batch = ctx.batch_service.get_batch_session(batch_screen.current_batch_id)
#                     presets = batch.get('presets', {})
                    
#                     with preset_container:
#                         for preset_name, preset_data in presets.items():
#                             with ui.row().classes('items-center justify-between w-full'):
#                                 ui.label(preset_name).classes('text-subtitle2')
#                                 with ui.row().classes('gap-1'):
#                                     ui.button(icon='check', 
#                                         on_click=lambda p=preset_name: apply_preset_to_selected(ctx, p)
#                                     ).props('flat dense round').tooltip('Apply to selected') 
#                                     ui.button(icon='edit',
#                                         on_click=lambda p=preset_name: edit_preset(ctx, p)
#                                     ).props('flat' \
#                                     ' dense round')
                        
#                         ui.button('Add Preset', icon='add',
#                             on_click=lambda: create_preset_dialog(ctx)
#                         ).props('outline').classes('w-full')
                
#                 refresh_presets()
            
#             # Processing controls
#             with ui.card().classes('w-full'):
#                 ui.label('Processing Options').classes('text-subtitle1 q-mb-sm')
                
#                 # Worker count
#                 workers_input = ui.number('Parallel Workers', value=4, min=1, max=8).classes('w-full')
                
#                 # Run button
#                 async def run_batch():
#                     if not batch_screen.current_batch_id:
#                         ui.notify('No batch session active', type='warning')
#                         return
                    
#                     ui.notify('Starting batch processing...', type='info')
                    
#                     # Show progress
#                     progress_dialog = ui.dialog()
#                     with progress_dialog, ui.card().classes('w-96'):
#                         ui.label('Processing Files').classes('text-h6')
#                         progress_bar = ui.linear_progress(value=0)
#                         progress_label = ui.label('Initializing...')
                        
#                         async def update_progress(current, total, message):
#                             progress_bar.set_value(current / total if total > 0 else 0)
#                             progress_label.set_text(f'{message} ({current}/{total})')
                        
#                         progress_dialog.open()
                    
#                     try:
#                         # Run processing
#                         results = await ctx.parallel_executor.run_batch_parallel(
#                             batch_screen.current_batch_id,
#                             progress_callback=update_progress
#                         )
                        
#                         # Show results
#                         successes = sum(1 for _, _, err in results if err is None)
#                         failures = len(results) - successes
                        
#                         if failures > 0:
#                             ui.notify(f'Completed: {successes} succeeded, {failures} failed', type='warning')
#                         else:
#                             ui.notify(f'All {successes} files processed successfully!', type='positive')
                        
#                         refresh_file_list()
#                         refresh_results()
                        
#                     finally:
#                         progress_dialog.close()
                
#                 ui.button('Run Batch Processing', icon='play_arrow',
#                     on_click=run_batch
#                 ).props('unelevated color=green').classes('w-full')
        
#         # Right panel - Results
#         with ui.column().classes('flex-grow q-pa-md').style('overflow-y: auto'):
#             results_container = ui.column().classes('w-full')
            
#             def refresh_results():
#                 results_container.clear()
                
#                 if not batch_screen.current_batch_id:
#                     return
                
#                 batch = ctx.batch_service.get_batch_session(batch_screen.current_batch_id)
                
#                 with results_container:
#                     # Summary stats
#                     with ui.card().classes('w-full q-mb-md'):
#                         ui.label('Summary').classes('text-h6 q-mb-sm')
                        
#                         items = batch.get('items', [])
#                         total = len(items)
#                         complete = sum(1 for i in items if i['status'] == 'complete')
#                         pending = sum(1 for i in items if i['status'] == 'pending')
#                         errors = sum(1 for i in items if i['status'] == 'error')
                        
#                         with ui.row().classes('gap-4'):
#                             ui.label(f'Total: {total}').classes('text-subtitle1')
#                             ui.label(f'Complete: {complete}').classes('text-subtitle1 text-green')
#                             ui.label(f'Pending: {pending}').classes('text-subtitle1 text-grey')
#                             ui.label(f'Errors: {errors}').classes('text-subtitle1 text-red')
                    
#                     # Results table for completed items
#                     if complete > 0:
#                         with ui.card().classes('w-full'):
#                             ui.label('Results').classes('text-h6 q-mb-sm')
                            
#                             columns = [
#                                 {'name': 'file', 'label': 'File', 'field': 'filename', 'align': 'left'},
#                                 {'name': 'collapse', 'label': 'Collapse RL', 'field': 'collapse_rl', 'align': 'center'},
#                                 {'name': 'burst', 'label': 'Burst RL', 'field': 'burst_rl', 'align': 'center'},
#                                 {'name': 'cf_bottom', 'label': 'CF Bottom RL', 'field': 'cf_bottom_rl', 'align': 'center'},
#                                 {'name': 'cf_top', 'label': 'CF Top RL', 'field': 'cf_top_rl', 'align': 'center'},
#                                 {'name': 'min', 'label': 'Min RL', 'field': 'min_rl', 'align': 'center'},
#                                 {'name': 'action', 'label': 'Action', 'field': 'action', 'align': 'center'}
#                             ]
                            
#                             rows = []
#                             for item in items:
#                                 if item['status'] == 'complete' and item.get('results_summary'):
#                                     # FIX: Parse JSON string
#                                     import json
#                                     if isinstance(item['results_summary'], str):
#                                         summary = json.loads(item['results_summary'])
#                                     else:
#                                         summary = item['results_summary']
                                        
#                                     rows.append({
#                                         'filename': item['filename'],
#                                         'collapse_rl': f"{summary.get('collapse_rl', 0):.1f}" if summary.get('collapse_rl') is not None else 'N/A',
#                                         'burst_rl': f"{summary.get('burst_rl', 0):.1f}" if summary.get('burst_rl') is not None else 'N/A',
#                                         'cf_bottom_rl': f"{summary.get('cf_bottom_rl', 0):.1f}" if summary.get('cf_bottom_rl') is not None else 'N/A',
#                                         'cf_top_rl': f"{summary.get('cf_top_rl', 0):.1f}" if summary.get('cf_top_rl') is not None else 'N/A',
#                                         'min_rl': f"{summary.get('min_rl', 0):.1f}" if summary.get('min_rl') is not None else 'N/A',
#                                         'action': item['id']
#                                     })
                            
#                             table = ui.table(columns=columns, rows=rows).classes('w-full')
                            
#                             # Add view button slot
#                             table.add_slot('body-cell-action', '''
#                                 <q-td :props="props">
#                                     <q-btn @click="$parent.$emit('view', props.row.action)" 
#                                            icon="visibility" flat dense round />
#                                 </q-td>
#                             ''')
                            
#                             table.on('view', lambda e: view_item_by_id(ctx, e.args))
            
#             refresh_results()
    
#     # Helper functions
#     def view_item_details(ctx, item):
#         """Open item in full calc view."""
#         session_id = ctx.batch_service.open_batch_item_in_session(
#             batch_screen.current_batch_id, 
#             item['id']
#         )
#         ui.navigate.to(f'/corrosion/lml/session/{session_id}/calc')
    
#     def view_item_by_id(ctx, item_id):
#         batch = ctx.batch_service.get_batch_session(batch_screen.current_batch_id)
#         item = next((i for i in batch['items'] if i['id'] == item_id), None)
#         if item:
#             view_item_details(ctx, item)
    
#     def apply_preset_to_selected(ctx, preset_name):
#         for item_id in batch_screen.selected_items:
#             ctx.batch_service.update_item_preset(
#                 batch_screen.current_batch_id,
#                 item_id,
#                 preset_name
#             )
#         ui.notify(f'Applied preset "{preset_name}" to {len(batch_screen.selected_items)} files')
#         refresh_file_list()
    
#     # Add these functions inside batch_screen, after the existing helper functions:

#     def show_batch_browser(ctx):
#         """Show dialog to browse existing batch sessions."""
#         dialog = ui.dialog()
        
#         with dialog, ui.card().classes('w-[800px]'):
#             ui.label('Batch Sessions').classes('text-h6 q-mb-md')
            
#             sessions = ctx.batch_service.list_batch_sessions(limit=20)
            
#             if not sessions:
#                 ui.label('No batch sessions found').classes('text-grey-5')
#             else:
#                 with ui.column().classes('gap-2'):
#                     for session in sessions:
#                         with ui.card().classes('cursor-pointer hover:shadow-md').on(
#                             'click', lambda s=session: load_batch_session(s['id'], dialog)
#                         ):
#                             with ui.card_section():
#                                 with ui.row().classes('items-center justify-between'):
#                                     with ui.column():
#                                         ui.label(session['name']).classes('text-subtitle1')
#                                         ui.label(
#                                             f"{session.get('total_files', 0)} files • "
#                                             f"{session.get('completed', 0)} complete • "
#                                             f"Created: {session.get('created_at', '')[:10]}"
#                                         ).classes('text-caption text-grey-7')
                                    
#                                     ui.button(icon='delete',
#                                         on_click=lambda e, s=session: [
#                                             e.stop_propagation(),
#                                             delete_batch_confirm(ctx, s, dialog)
#                                         ]
#                                     ).props('flat round color=red')
            
#             with ui.row().classes('justify-end gap-2 q-mt-md'):
#                 ui.button('Cancel', on_click=dialog.close).props('outline')
#                 ui.button('New Batch', on_click=lambda: [dialog.close(), create_new_batch(ctx)])
        
#         dialog.open()
        
#         # def load_batch_session(batch_id, dialog):
#         #     """Load selected batch session."""
#         #     batch_screen.current_batch_id = batch_id
#         #     dialog.close()
#         #     refresh_file_list()
#         #     refresh_presets()
#         #     refresh_results()
#         #     ui.notify(f'Loaded batch session', type='positive')
#         def load_batch_session(batch_id, dialog):
#             """Load selected batch session."""
#             dialog.close()
#             # Navigate to the selected batch
#             ui.navigate.to(f'/corrosion/lml/batch/{batch_id}')

   
#     def create_new_batch(ctx):
#         """Create a new batch session."""
#         dialog = ui.dialog()
        
#         with dialog, ui.card():
#             ui.label('New Batch Session').classes('text-h6')
            
#             name_input = ui.input(
#                 'Name',
#                 value=f'Batch {datetime.now().strftime("%Y-%m-%d %H:%M")}'
#             ).classes('w-full')
            
#             desc_input = ui.textarea(
#                 'Description (optional)',
#                 value=''
#             ).props('rows=2').classes('w-full')
            
#             with ui.row().classes('justify-end gap-2 q-mt-md'):
#                 ui.button('Cancel', on_click=dialog.close).props('outline')
#                 ui.button('Create', on_click=lambda: create_and_navigate()).props('unelevated color=primary')
        
#         def create_and_navigate():
#             batch_id = ctx.batch_service.create_batch_session(
#                 name=name_input.value,
#                 description=desc_input.value
#             )
#             dialog.close()
#             # Navigate to the new batch
#             ui.navigate.to(f'/corrosion/lml/batch/{batch_id}')
        
#         dialog.open()

#     def edit_preset(ctx, preset_name):
#         """Edit an existing preset."""
#         dialog = ui.dialog()
        
#         # Get current preset values
#         preset_data = ctx.batch_service.get_preset(
#             batch_screen.current_batch_id,
#             preset_name
#         ) or {}
        
#         with dialog, ui.card().classes('w-[600px]'):
#             ui.label(f'Edit Preset: {preset_name}').classes('text-h6 q-mb-md')
            
#             # Input fields
#             inputs = {}
            
#             with ui.scroll_area().classes('w-full').style('max-height: 400px'):
#                 with ui.column().classes('gap-2'):
#                     # Key parameters
#                     inputs['external_diameter_in'] = ui.number(
#                         'External Diameter (in)',
#                         value=preset_data.get('external_diameter_in', 10.75)
#                     ).classes('w-full')
                    
#                     inputs['nominal_wall_in'] = ui.number(
#                         'Nominal Wall (in)',
#                         value=preset_data.get('nominal_wall_in', 0.5)
#                     ).classes('w-full')
                    
#                     inputs['yield_capacity_psi'] = ui.number(
#                         'Yield Capacity (psi)',
#                         value=preset_data.get('yield_capacity_psi', 65000)
#                     ).classes('w-full')
                    
#                     inputs['max_pressure_psi'] = ui.number(
#                         'Max Pressure (psi)',
#                         value=preset_data.get('max_pressure_psi', 2160)
#                     ).classes('w-full')
                    
#                     inputs['corrosion_rate_mpy'] = ui.number(
#                         'Corrosion Rate (mpy)',
#                         value=preset_data.get('corrosion_rate_mpy', 8.0)
#                     ).classes('w-full')
                    
#                     inputs['years_in_operation'] = ui.number(
#                         'Years in Operation',
#                         value=preset_data.get('years_in_operation', 10.0)
#                     ).classes('w-full')
            
#             with ui.row().classes('justify-end gap-2 q-mt-md'):
#                 ui.button('Cancel', on_click=dialog.close).props('outline')
#                 ui.button('Save', on_click=lambda: [
#                     save_preset(),
#                     dialog.close()
#                 ]).props('unelevated color=primary')
        
#         def save_preset():
#             # Gather input values
#             preset_values = {
#                 key: widget.value
#                 for key, widget in inputs.items()
#             }
            
#             # Save preset
#             ctx.batch_service.save_preset(
#                 batch_screen.current_batch_id,
#                 preset_name,
#                 preset_values
#             )
            
#             refresh_presets()
#             ui.notify(f'Saved preset "{preset_name}"', type='positive')
        
#         dialog.open()

#     def create_preset_dialog(ctx):
#         """Create a new preset."""
#         dialog = ui.dialog()
        
#         with dialog, ui.card().classes('w-[600px]'):
#             ui.label('Create New Preset').classes('text-h6 q-mb-md')
            
#             name_input = ui.input('Preset Name').classes('w-full q-mb-md')
            
#             # Input fields
#             inputs = {}
            
#             with ui.scroll_area().classes('w-full').style('max-height: 400px'):
#                 with ui.column().classes('gap-2'):
#                     # Default values
#                     inputs['external_diameter_in'] = ui.number(
#                         'External Diameter (in)', value=10.75
#                     ).classes('w-full')
                    
#                     inputs['nominal_wall_in'] = ui.number(
#                         'Nominal Wall (in)', value=0.5
#                     ).classes('w-full')
                    
#                     inputs['yield_capacity_psi'] = ui.number(
#                         'Yield Capacity (psi)', value=65000
#                     ).classes('w-full')
                    
#                     inputs['max_pressure_psi'] = ui.number(
#                         'Max Pressure (psi)', value=2160
#                     ).classes('w-full')
                    
#                     inputs['corrosion_rate_mpy'] = ui.number(
#                         'Corrosion Rate (mpy)', value=8.0
#                     ).classes('w-full')
                    
#                     inputs['years_in_operation'] = ui.number(
#                         'Years in Operation', value=10.0
#                     ).classes('w-full')
            
#             with ui.row().classes('justify-end gap-2 q-mt-md'):
#                 ui.button('Cancel', on_click=dialog.close).props('outline')
#                 ui.button('Create', on_click=lambda: [
#                     create_preset() if name_input.value else ui.notify('Please enter a preset name', type='warning'),
#                 ]).props('unelevated color=primary')
        
#         def create_preset():
#             # Gather input values
#             preset_values = {
#                 key: widget.value
#                 for key, widget in inputs.items()
#             }
            
#             # Save new preset
#             ctx.batch_service.save_preset(
#                 batch_screen.current_batch_id,
#                 name_input.value,
#                 preset_values
#             )
            
#             dialog.close()
#             refresh_presets()
#             ui.notify(f'Created preset "{name_input.value}"', type='positive')
        
#         dialog.open()

#     def delete_batch_confirm(ctx, session, parent_dialog):
#         """Confirm and delete batch session."""
#         confirm_dialog = ui.dialog()
        
#         with confirm_dialog, ui.card():
#             ui.label('Delete Batch Session?').classes('text-h6')
#             ui.label(f'Delete "{session["name"]}" with {session.get("total_files", 0)} files?')
#             ui.label('This cannot be undone.').classes('text-caption text-red')
            
#             with ui.row().classes('justify-end gap-2 q-mt-md'):
#                 ui.button('Cancel', on_click=confirm_dialog.close).props('outline')
#                 ui.button('Delete', on_click=lambda: [
#                     delete_batch(session['id']),
#                     confirm_dialog.close(),
#                     parent_dialog.close()
#                 ]).props('unelevated color=red')
        
#         def delete_batch(batch_id):
#             # Delete from database
#             with ctx.db.get_connection() as conn:
#                 conn.execute("DELETE FROM batch_sessions WHERE id = ?", (batch_id,))
#                 conn.commit()
            
#             # Clear current if it was deleted
#             if batch_screen.current_batch_id == batch_id:
#                 batch_screen.current_batch_id = None
#                 refresh_file_list()
#                 refresh_results()
            
#             ui.notify('Batch session deleted', type='positive')
        
#         confirm_dialog.open()



# # app/screens/batch_screen.py
# from nicegui import ui
# from typing import Dict, List, Optional
# import asyncio
# import uuid
# from datetime import datetime
# from pathlib import Path
# from starlette.formparsers import MultiPartParser
# MultiPartParser.spool_max_size = 1024 * 1024 * 10

# def batch_screen(ctx, batch_id=None):
#     """Batch processing screen with modern design."""
    
#     # Custom styles
#     ui.add_head_html('''
#     <style>
#     .batch-container {
#         max-width: 95%;
#         margin: 0 auto;
#         padding: 0 1rem;
#     }
#     .file-card {
#         background: white;
#         border-radius: 8px;
#         padding: 1rem;
#         transition: all 0.2s;
#         border: 2px solid transparent;
#         cursor: pointer;
#     }
#     .file-card:hover {
#         border-color: #e0e7ff;
#         background: #f8faff;
#     }
#     .file-card.selected {
#         border-color: #4f46e5;
#         background: #eef2ff;
#     }
#     .preset-card {
#         background: white;
#         border-radius: 8px;
#         padding: 0.75rem 1rem;
#         border: 1px solid #e5e7eb;
#         transition: all 0.2s;
#     }
#     .preset-card:hover {
#         border-color: #4f46e5;
#         box-shadow: 0 2px 4px rgba(0,0,0,0.05);
#     }
#     .upload-area {
#         border: 2px dashed #cbd5e1;
#         border-radius: 12px;
#         background: #f8fafc;
#         transition: all 0.3s;
#     }
#     .upload-area:hover {
#         border-color: #4f46e5;
#         background: #eef2ff;
#     }
#     .stat-mini {
#         background: white;
#         border-radius: 8px;
#         padding: 1rem;
#         border: 1px solid #e5e7eb;
#     }
#     .panel-section {
#         background: white;
#         border-radius: 12px;
#         padding: 1.5rem;
#         height: 100%;
#     }
#     </style>
#     ''')
    
#     # State management
#     if not hasattr(batch_screen, 'current_batch_id'):
#         batch_screen.current_batch_id = batch_id
#         batch_screen.selected_items = set()
#     elif batch_id != batch_screen.current_batch_id:
#         batch_screen.current_batch_id = batch_id
#         batch_screen.selected_items = set()
    
#     # Load batch data
#     batch = None
#     batch_name = None
#     if batch_screen.current_batch_id:
#         batch = ctx.batch_service.get_batch_session(batch_screen.current_batch_id)
#         if batch:
#             batch_name = batch['name']
#             batch_screen.current_batch_data = batch
    

#     def show_batch_browser(ctx):
#         """Show dialog to browse existing batch sessions."""
#         dialog = ui.dialog()
        
#         with dialog, ui.card().classes('w-[800px]'):
#             ui.label('Batch Sessions').classes('text-h6 q-mb-md')
            
#             sessions = ctx.batch_service.list_batch_sessions(limit=20)
            
#             if not sessions:
#                 ui.label('No batch sessions found').classes('text-grey-5')
#             else:
#                 with ui.column().classes('gap-2'):
#                     for session in sessions:
#                         with ui.card().classes('cursor-pointer hover:shadow-md').on(
#                             'click', lambda s=session: load_batch_session(s['id'], dialog)
#                         ):
#                             with ui.card_section():
#                                 with ui.row().classes('items-center justify-between'):
#                                     with ui.column():
#                                         ui.label(session['name']).classes('text-subtitle1')
#                                         ui.label(
#                                             f"{session.get('total_files', 0)} files • "
#                                             f"{session.get('completed', 0)} complete • "
#                                             f"Created: {session.get('created_at', '')[:10]}"
#                                         ).classes('text-caption text-grey-7')
                                    
#                                     ui.button(icon='delete',
#                                         on_click=lambda e, s=session: [
#                                             e.stop_propagation(),
#                                             delete_batch_confirm(ctx, s, dialog)
#                                         ]
#                                     ).props('flat round color=red')
            
#             with ui.row().classes('justify-end gap-2 q-mt-md'):
#                 ui.button('Cancel', on_click=dialog.close).props('outline')
#                 ui.button('New Batch', on_click=lambda: [dialog.close(), create_new_batch(ctx)])
        
#         dialog.open()
        
#         # def load_batch_session(batch_id, dialog):
#         #     """Load selected batch session."""
#         #     batch_screen.current_batch_id = batch_id
#         #     dialog.close()
#         #     refresh_file_list()
#         #     refresh_presets()
#         #     refresh_results()
#         #     ui.notify(f'Loaded batch session', type='positive')
#         def load_batch_session(batch_id, dialog):
#             """Load selected batch session."""
#             dialog.close()
#             # Navigate to the selected batch
#             ui.navigate.to(f'/corrosion/lml/batch/{batch_id}')

   
#     def create_new_batch(ctx):
#         """Create a new batch session."""
#         dialog = ui.dialog()
        
#         with dialog, ui.card():
#             ui.label('New Batch Session').classes('text-h6')
            
#             name_input = ui.input(
#                 'Name',
#                 value=f'Batch {datetime.now().strftime("%Y-%m-%d %H:%M")}'
#             ).classes('w-full')
            
#             desc_input = ui.textarea(
#                 'Description (optional)',
#                 value=''
#             ).props('rows=2').classes('w-full')
            
#             with ui.row().classes('justify-end gap-2 q-mt-md'):
#                 ui.button('Cancel', on_click=dialog.close).props('outline')
#                 ui.button('Create', on_click=lambda: create_and_navigate()).props('unelevated color=primary')
        
#         def create_and_navigate():
#             batch_id = ctx.batch_service.create_batch_session(
#                 name=name_input.value,
#                 description=desc_input.value
#             )
#             dialog.close()
#             # Navigate to the new batch
#             ui.navigate.to(f'/corrosion/lml/batch/{batch_id}')
        
#         dialog.open()

#     def edit_preset(ctx, preset_name):
#         """Edit an existing preset."""
#         dialog = ui.dialog()
        
#         # Get current preset values
#         preset_data = ctx.batch_service.get_preset(
#             batch_screen.current_batch_id,
#             preset_name
#         ) or {}
        
#         with dialog, ui.card().classes('w-[600px]'):
#             ui.label(f'Edit Preset: {preset_name}').classes('text-h6 q-mb-md')
            
#             # Input fields
#             inputs = {}
            
#             with ui.scroll_area().classes('w-full').style('max-height: 400px'):
#                 with ui.column().classes('gap-2'):
#                     # Key parameters
#                     inputs['external_diameter_in'] = ui.number(
#                         'External Diameter (in)',
#                         value=preset_data.get('external_diameter_in', 10.75)
#                     ).classes('w-full')
                    
#                     inputs['nominal_wall_in'] = ui.number(
#                         'Nominal Wall (in)',
#                         value=preset_data.get('nominal_wall_in', 0.5)
#                     ).classes('w-full')
                    
#                     inputs['yield_capacity_psi'] = ui.number(
#                         'Yield Capacity (psi)',
#                         value=preset_data.get('yield_capacity_psi', 65000)
#                     ).classes('w-full')
                    
#                     inputs['max_pressure_psi'] = ui.number(
#                         'Max Pressure (psi)',
#                         value=preset_data.get('max_pressure_psi', 2160)
#                     ).classes('w-full')
                    
#                     inputs['corrosion_rate_mpy'] = ui.number(
#                         'Corrosion Rate (mpy)',
#                         value=preset_data.get('corrosion_rate_mpy', 8.0)
#                     ).classes('w-full')
                    
#                     inputs['years_in_operation'] = ui.number(
#                         'Years in Operation',
#                         value=preset_data.get('years_in_operation', 10.0)
#                     ).classes('w-full')
            
#             with ui.row().classes('justify-end gap-2 q-mt-md'):
#                 ui.button('Cancel', on_click=dialog.close).props('outline')
#                 ui.button('Save', on_click=lambda: [
#                     save_preset(),
#                     dialog.close()
#                 ]).props('unelevated color=primary')
        
#         def save_preset():
#             # Gather input values
#             preset_values = {
#                 key: widget.value
#                 for key, widget in inputs.items()
#             }
            
#             # Save preset
#             ctx.batch_service.save_preset(
#                 batch_screen.current_batch_id,
#                 preset_name,
#                 preset_values
#             )
            
#             refresh_presets()
#             ui.notify(f'Saved preset "{preset_name}"', type='positive')
        
#         dialog.open()

#     def create_preset_dialog(ctx):
#         """Create a new preset."""
#         dialog = ui.dialog()
        
#         with dialog, ui.card().classes('w-[600px]'):
#             ui.label('Create New Preset').classes('text-h6 q-mb-md')
            
#             name_input = ui.input('Preset Name').classes('w-full q-mb-md')
            
#             # Input fields
#             inputs = {}
            
#             with ui.scroll_area().classes('w-full').style('max-height: 400px'):
#                 with ui.column().classes('gap-2'):
#                     # Default values
#                     inputs['external_diameter_in'] = ui.number(
#                         'External Diameter (in)', value=10.75
#                     ).classes('w-full')
                    
#                     inputs['nominal_wall_in'] = ui.number(
#                         'Nominal Wall (in)', value=0.5
#                     ).classes('w-full')
                    
#                     inputs['yield_capacity_psi'] = ui.number(
#                         'Yield Capacity (psi)', value=65000
#                     ).classes('w-full')
                    
#                     inputs['max_pressure_psi'] = ui.number(
#                         'Max Pressure (psi)', value=2160
#                     ).classes('w-full')
                    
#                     inputs['corrosion_rate_mpy'] = ui.number(
#                         'Corrosion Rate (mpy)', value=8.0
#                     ).classes('w-full')
                    
#                     inputs['years_in_operation'] = ui.number(
#                         'Years in Operation', value=10.0
#                     ).classes('w-full')
            
#             with ui.row().classes('justify-end gap-2 q-mt-md'):
#                 ui.button('Cancel', on_click=dialog.close).props('outline')
#                 ui.button('Create', on_click=lambda: [
#                     create_preset() if name_input.value else ui.notify('Please enter a preset name', type='warning'),
#                 ]).props('unelevated color=primary')
        
#         def create_preset():
#             # Gather input values
#             preset_values = {
#                 key: widget.value
#                 for key, widget in inputs.items()
#             }
            
#             # Save new preset
#             ctx.batch_service.save_preset(
#                 batch_screen.current_batch_id,
#                 name_input.value,
#                 preset_values
#             )
            
#             dialog.close()
#             refresh_presets()
#             ui.notify(f'Created preset "{name_input.value}"', type='positive')
        
#         dialog.open()

#     def delete_batch_confirm(ctx, session, parent_dialog):
#         """Confirm and delete batch session."""
#         confirm_dialog = ui.dialog()
        
#         with confirm_dialog, ui.card():
#             ui.label('Delete Batch Session?').classes('text-h6')
#             ui.label(f'Delete "{session["name"]}" with {session.get("total_files", 0)} files?')
#             ui.label('This cannot be undone.').classes('text-caption text-red')
            
#             with ui.row().classes('justify-end gap-2 q-mt-md'):
#                 ui.button('Cancel', on_click=confirm_dialog.close).props('outline')
#                 ui.button('Delete', on_click=lambda: [
#                     delete_batch(session['id']),
#                     confirm_dialog.close(),
#                     parent_dialog.close()
#                 ]).props('unelevated color=red')
        
#         def delete_batch(batch_id):
#             # Delete from database
#             with ctx.db.get_connection() as conn:
#                 conn.execute("DELETE FROM batch_sessions WHERE id = ?", (batch_id,))
#                 conn.commit()
            
#             # Clear current if it was deleted
#             if batch_screen.current_batch_id == batch_id:
#                 batch_screen.current_batch_id = None
#                 refresh_main_table()
#                 refresh_results()
            
#             ui.notify('Batch session deleted', type='positive')
        
#         confirm_dialog.open()


#     def view_item_details(ctx, item):
#         """Open item in full calc view."""
#         session_id = ctx.batch_service.open_batch_item_in_session(
#             batch_screen.current_batch_id, 
#             item['id']
#         )
#         ui.navigate.to(f'/corrosion/lml/session/{session_id}/calc')
    
#     def view_item_by_id(ctx, item_id):
#         batch = ctx.batch_service.get_batch_session(batch_screen.current_batch_id)
#         item = next((i for i in batch['items'] if i['id'] == item_id), None)
#         if item:
#             view_item_details(ctx, item)
    
#     def apply_preset_to_selected(ctx, preset_name):
#         for item_id in batch_screen.selected_items:
#             ctx.batch_service.update_item_preset(
#                 batch_screen.current_batch_id,
#                 item_id,
#                 preset_name
#             )
#         ui.notify(f'Applied preset "{preset_name}" to {len(batch_screen.selected_items)} files')
#         refresh_main_table()



#     # Header
#     with ui.header().classes('bg-white shadow-sm border-b'):
#         with ui.row().classes('batch-container w-full items-center justify-between'):
#             with ui.row().classes('items-center gap-3'):
#                 ui.button(icon='arrow_back', on_click=lambda: ui.navigate.to('/')).props('flat round')
#                 ui.icon('batch_prediction').classes('text-2xl text-indigo-600')
#                 ui.label('Batch Processing').classes('text-xl font-bold text-gray-900')
#                 if batch_name:
#                     ui.label(f'- {batch_name}').classes('text-xl text-indigo-600')
            
#             with ui.row().classes('gap-2'):
#                 ui.button('Browse', icon='folder_open',
#                     on_click=lambda: show_batch_browser(ctx)
#                 ).props('flat')
                
#                 ui.button('New Batch', icon='add_circle',
#                     on_click=lambda: create_new_batch(ctx)
#                 ).props('unelevated').classes('bg-indigo-600')
    
#     # Main content
#     with ui.column().classes('w-full min-h-screen bg-gray-50'):
#         with ui.element('div').classes('batch-container py-6'):
            
#             # If no batch selected, show empty state
#             if not batch_screen.current_batch_id:
#                 with ui.column().classes('items-center justify-center py-24'):
#                     ui.icon('batch_prediction').classes('text-6xl text-gray-300 mb-4')
#                     ui.label('No Batch Session Active').classes('text-2xl text-gray-600 mb-2')
#                     ui.label('Create a new batch or browse existing ones').classes('text-gray-500 mb-6')
#                     with ui.row().classes('gap-3'):
#                         ui.button('Create New Batch', icon='add',
#                             on_click=lambda: create_new_batch(ctx)
#                         ).props('unelevated').classes('bg-indigo-600')
#                         ui.button('Browse Existing', icon='folder_open',
#                             on_click=lambda: show_batch_browser(ctx)
#                         ).props('outline')
#                 return
            
#             # Summary stats
#             with ui.row().classes('gap-4 mb-6 w-full'):
#                 items = batch.get('items', []) if batch else []
#                 total = len(items)
#                 complete = sum(1 for i in items if i['status'] == 'complete')
#                 pending = sum(1 for i in items if i['status'] == 'pending')
#                 errors = sum(1 for i in items if i['status'] == 'error')
                
#                 stats = [
#                     ('Total Files', total, 'insert_drive_file', 'text-blue-600'),
#                     ('Completed', complete, 'check_circle', 'text-green-600'),
#                     ('Pending', pending, 'schedule', 'text-orange-600'),
#                     ('Errors', errors, 'error', 'text-red-600')
#                 ]
                
#                 for label, count, icon, color in stats:
#                     with ui.element('div').classes('stat-mini flex-1'):
#                         with ui.row().classes('items-center justify-between'):
#                             with ui.column():
#                                 ui.label(str(count)).classes('text-2xl font-bold text-gray-900')
#                                 ui.label(label).classes('text-sm text-gray-600')
#                             ui.icon(icon).classes(f'text-2xl {color}')
            


#             # if batch and any(item['status'] == 'complete' for item in batch.get('items', [])):
#             #     with ui.card().classes('w-full mb-6 p-4'):
#             #         ui.label('Results').classes('text-lg font-semibold text-gray-900 mb-4')
                    
#             #         columns = [
#             #             {'name': 'file', 'label': 'File', 'field': 'filename', 'align': 'left'},
#             #             {'name': 'collapse', 'label': 'Collapse RL', 'field': 'collapse_rl', 'align': 'center'},
#             #             {'name': 'burst', 'label': 'Burst RL', 'field': 'burst_rl', 'align': 'center'},
#             #             {'name': 'cf_bottom', 'label': 'CF Bottom RL', 'field': 'cf_bottom_rl', 'align': 'center'},
#             #             {'name': 'cf_top', 'label': 'CF Top RL', 'field': 'cf_top_rl', 'align': 'center'},
#             #             {'name': 'min', 'label': 'Min RL', 'field': 'min_rl', 'align': 'center'},
#             #             {'name': 'action', 'label': 'Action', 'field': 'action', 'align': 'center'}
#             #         ]
                    
#             #         rows = []
#             #         for item in batch.get('items', []):
#             #             if item['status'] == 'complete' and item.get('results_summary'):
#             #                 import json
#             #                 if isinstance(item['results_summary'], str):
#             #                     summary = json.loads(item['results_summary'])
#             #                 else:
#             #                     summary = item['results_summary']
                                
#             #                 rows.append({
#             #                     'filename': item['filename'],
#             #                     'collapse_rl': f"{summary.get('collapse_rl', 0):.1f}" if summary.get('collapse_rl') is not None else 'N/A',
#             #                     'burst_rl': f"{summary.get('burst_rl', 0):.1f}" if summary.get('burst_rl') is not None else 'N/A',
#             #                     'cf_bottom_rl': f"{summary.get('cf_bottom_rl', 0):.1f}" if summary.get('cf_bottom_rl') is not None else 'N/A',
#             #                     'cf_top_rl': f"{summary.get('cf_top_rl', 0):.1f}" if summary.get('cf_top_rl') is not None else 'N/A',
#             #                     'min_rl': f"{summary.get('min_rl', 0):.1f}" if summary.get('min_rl') is not None else 'N/A',
#             #                     'action': item['id']
#             #                 })
                    
#             #         if rows:
#             #             table = ui.table(columns=columns, rows=rows).classes('w-full')
#             #             table.add_slot('body-cell-action', '''
#             #                 <q-td :props="props">
#             #                     <q-btn @click="$parent.$emit('view', props.row.action)" 
#             #                         icon="visibility" flat dense round />
#             #                 </q-td>
#             #             ''')
#             #             table.on('view', lambda e: view_item_by_id(ctx, e.args))
#             #         else:
#             #             ui.label('No completed results yet').classes('text-gray-500')
#             with ui.card().classes('w-full mb-6 p-4'):
#                 ui.label('Files & Results').classes('text-lg font-semibold text-gray-900 mb-4')
                
#                 # Define table with all columns including inputs and results
#                 columns = [
#                     {'name': 'select', 'label': '', 'field': 'select', 'align': 'center', 'sortable': False},
#                     {'name': 'status', 'label': 'Status', 'field': 'status', 'align': 'center'},
#                     {'name': 'file', 'label': 'File', 'field': 'filename', 'align': 'left'},
#                     {'name': 'od', 'label': 'OD (in)', 'field': 'od', 'align': 'center'},
#                     {'name': 'wall', 'label': 'Wall (in)', 'field': 'wall', 'align': 'center'},
#                     {'name': 'collapse', 'label': 'Collapse RL', 'field': 'collapse_rl', 'align': 'center'},
#                     {'name': 'burst', 'label': 'Burst RL', 'field': 'burst_rl', 'align': 'center'},
#                     {'name': 'cf_bottom', 'label': 'CF Bottom RL', 'field': 'cf_bottom_rl', 'align': 'center'},
#                     {'name': 'cf_top', 'label': 'CF Top RL', 'field': 'cf_top_rl', 'align': 'center'},
#                     {'name': 'min', 'label': 'Min RL', 'field': 'min_rl', 'align': 'center'},
#                     {'name': 'action', 'label': 'Action', 'field': 'action', 'align': 'center'}
#                 ]
                
#                 main_table_container = ui.element('div')

#                 bulk_edit_panel = ui.element('div')

#                 def show_bulk_edit():
#                     bulk_edit_panel.clear()
#                     if not batch_screen.selected_items:
#                         return
                    
#                     with bulk_edit_panel:
#                         with ui.card().classes('w-full p-4 bg-blue-50 border-2 border-blue-300'):
#                             ui.label(f'Bulk Edit - {len(batch_screen.selected_items)} files selected').classes('font-bold mb-3')
                            
#                             with ui.row().classes('gap-4'):
#                                 bulk_od = ui.number('External Diameter (in)', placeholder='Leave empty to skip').props('dense outlined')
#                                 bulk_wall = ui.number('Nominal Wall (in)', placeholder='Leave empty to skip').props('dense outlined')
#                                 bulk_corr = ui.number('Corrosion Rate (mpy)', placeholder='Leave empty to skip').props('dense outlined')
#                                 bulk_years = ui.number('Years in Operation', placeholder='Leave empty to skip').props('dense outlined')
                                
#                             def apply_bulk():
#                                 updates = {}
#                                 if bulk_od.value: updates['external_diameter_in'] = bulk_od.value
#                                 if bulk_wall.value: updates['nominal_wall_in'] = bulk_wall.value
#                                 if bulk_corr.value: updates['corrosion_rate_mpy'] = bulk_corr.value
#                                 if bulk_years.value: updates['years_in_operation'] = bulk_years.value
                                
#                                 for item_id in batch_screen.selected_items:
#                                     # Update preset or inputs for this item
#                                     ctx.batch_service.update_item_inputs(
#                                         batch_screen.current_batch_id, item_id, updates
#                                     )
                                
#                                 ui.notify(f'Updated {len(batch_screen.selected_items)} files')
#                                 batch_screen.selected_items.clear()
#                                 refresh_main_table()
#                                 show_bulk_edit()
                                
#                             ui.button('Apply to Selected', on_click=apply_bulk).props('unelevated')
                            
#             # Main content grid
#             with ui.row().classes('gap-6 w-full'):
                
#                 # Left panel - Files
#                 with ui.column().classes('flex-1'):
#                     with ui.element('div').classes('panel-section'):
#                         ui.label('Files').classes('text-lg font-semibold text-gray-900 mb-4')
                        
#                         # Upload area
#                         upload_container = ui.element('div').classes('upload-area p-8 mb-4 text-center')
#                         with upload_container:
#                             ui.icon('cloud_upload').classes('text-4xl text-gray-400 mb-2')
#                             ui.label('Drop files here or click to browse').classes('text-gray-600')
#                             ui.label('CSV, Excel files supported').classes('text-sm text-gray-500')
                        
#                         # def handle_upload(e):
#                         #     if not batch_screen.current_batch_id:
#                         #         batch_screen.current_batch_id = ctx.batch_service.create_batch_session()
                            
#                         #     files = []
#                         #     try:
#                         #         content = e.content.read()
#                         #         filename = e.name
#                         #         files.append((filename, content))
                                
#                         #         item_ids = ctx.batch_service.add_files_to_batch(
#                         #             batch_screen.current_batch_id, 
#                         #             files
#                         #         )
#                         #         ui.notify(f'Added {filename}', type='positive')
#                         #         refresh_file_list()
#                         #     except Exception as ex:
#                         #         ui.notify(f'Error: {str(ex)}', type='negative')
                        
#                         # ui.upload(
#                         #     on_upload=handle_upload,
#                         #     multiple=True,
#                         #     auto_upload=True
#                         # ).props('accept=".xlsx,.xls,.csv" flat bordered').classes('w-full')
#                         def handle_upload(e):
#                             """Handle file upload one at a time."""
#                             try:
#                                 if not batch_screen.current_batch_id:
#                                     batch_screen.current_batch_id = ctx.batch_service.create_batch_session()
#                                     print(f"Created new batch: {batch_screen.current_batch_id}")
                                
#                                 # Read file content
#                                 content = e.content.read()
#                                 filename = e.name
                                
#                                 print(f"Processing file: {filename}, size: {len(content)} bytes")
                                
#                                 # Add to batch
#                                 item_ids = ctx.batch_service.add_files_to_batch(
#                                     batch_screen.current_batch_id, 
#                                     [(filename, content)]
#                                 )
                                
#                                 print(f"Added {filename} to batch")
                                
#                                 # Don't refresh UI on every file - too expensive
#                                 # Instead, use a timer to batch UI updates
                                
#                             except Exception as ex:
#                                 print(f"Error handling upload: {ex}")
#                                 import traceback
#                                 traceback.print_exc()

#                         # Create upload with simpler configuration
#                         upload = ui.upload(
#                             on_upload=handle_upload,
#                             multiple=True,
#                             auto_upload=True
#                         ).props('accept=".xlsx,.xls,.csv"').classes('w-full upload-area p-8')

                      
                        
#                         # File list
#                         with ui.row().classes('items-center justify-between mb-3'):
#                             ui.label('Files').classes('font-medium')
#                             if items:
#                                 select_all_checkbox = ui.checkbox('Select all', 
#                                     on_change=lambda e: toggle_all_selection(e.value)
#                                 )
                        
#                         file_list_container = ui.column().classes('gap-2 max-h-96 overflow-y-auto')
                
#                 # Middle panel - Presets & Processing
#                 with ui.column().classes('w-96'):
#                     with ui.element('div').classes('panel-section'):
#                         ui.label('Configuration').classes('text-lg font-semibold text-gray-900 mb-4')
                        
#                         # Presets section
#                         with ui.element('div').classes('mb-6'):
#                             with ui.row().classes('items-center justify-between mb-3'):
#                                 ui.label('Presets').classes('font-medium text-gray-700')
#                                 ui.button(icon='add').props('flat dense round').on(
#                                     'click', lambda: create_preset_dialog(ctx)
#                                 ).tooltip('Add Preset')
                            
#                             preset_container = ui.column().classes('gap-2')
                        
#                         # Processing controls
#                         ui.separator()
                        
#                         with ui.element('div').classes('mt-4'):
#                             ui.label('Processing').classes('font-medium text-gray-700 mb-3')
                            
#                             workers_input = ui.slider(min=1, max=8, value=4, step=1).props('label-always')
#                             ui.label('Parallel Workers').classes('text-sm text-gray-600 mb-4')
                            
#                             async def run_batch():
#                                 if not batch_screen.current_batch_id:
#                                     ui.notify('No batch session active', type='warning')
#                                     return
                                
#                                 await run_batch_processing(ctx)
                            
#                             ui.button('Run Processing', icon='play_arrow',
#                                 on_click=run_batch
#                             ).props('unelevated').classes('w-full bg-green-600')
                
#                 # Right panel - Results
#                 with ui.column().classes('flex-1'):
#                     with ui.element('div').classes('panel-section'):
#                         ui.label('Results').classes('text-lg font-semibold text-gray-900 mb-4')
                        
#                         results_container = ui.column().classes('gap-4')
            
#             # Helper functions
#             def toggle_all_selection(selected):
#                 if selected:
#                     batch_screen.selected_items = {item['id'] for item in items}
#                 else:
#                     batch_screen.selected_items.clear()
#                 refresh_main_table()
            
#             # def refresh_file_list():
#             #     file_list_container.clear()
                
#             #     batch = ctx.batch_service.get_batch_session(batch_screen.current_batch_id)
#             #     if not batch:
#             #         return
                    
#             #     items = batch.get('items', [])
                
#             #     with file_list_container:
#             #         for item in items:
#             #             is_selected = item['id'] in batch_screen.selected_items
                        
#             #             file_card = ui.element('div').classes(
#             #                 f'file-card {"selected" if is_selected else ""}'
#             #             ).on('click', lambda i=item['id']: toggle_item_selection(i))
                        
#             #             with file_card:
#             #                 with ui.row().classes('items-center gap-3'):
#             #                     # Checkbox
#             #                     ui.checkbox(value=is_selected).props('dense')
                                
#             #                     # Status icon
#             #                     if item['status'] == 'complete':
#             #                         ui.icon('check_circle').classes('text-green-500')
#             #                     elif item['status'] == 'error':
#             #                         ui.icon('error').classes('text-red-500')
#             #                     else:
#             #                         ui.icon('pending').classes('text-gray-400')
                                
#             #                     # File info
#             #                     with ui.column().classes('flex-grow'):
#             #                         ui.label(item['filename']).classes('font-medium text-gray-900')
                                    
#             #                         # Metadata
#             #                         meta = []
#             #                         if item.get('results_summary'):
#             #                             import json
#             #                             try:
#             #                                 summary = json.loads(item['results_summary']) if isinstance(item['results_summary'], str) else item['results_summary']
#             #                                 min_rl = summary.get('min_rl')
#             #                                 if min_rl is not None:
#             #                                     meta.append(f'Min RL: {min_rl:.1f} years')
#             #                             except:
#             #                                 pass
                                    
#             #                         meta.append(f"Preset: {item.get('preset_name', 'default')}")
                                    
#             #                         ui.label(' • '.join(meta)).classes('text-sm text-gray-600')
                                
#             #                     # Action
#             #                     if item.get('last_analysis_id'):
#             #                         ui.button(icon='visibility').props('flat dense round').on(
#             #                             'click', lambda i=item: view_item_details(ctx, i)
#             #                         )
#             def refresh_main_table():
#                 main_table_container.clear()
                
#                 batch = ctx.batch_service.get_batch_session(batch_screen.current_batch_id)
#                 if not batch:
#                     return
                
#                 items = batch.get('items', [])
#                 rows = []
                
#                 for item in items:
#                     # Get inputs for this item
#                     preset_name = item.get('preset_name', 'default')
#                     inputs = ctx.batch_service.get_preset(batch_screen.current_batch_id, preset_name)
                    
#                     # Build row data
#                     row = {
#                         'id': item['id'],
#                         'select': item['id'] in batch_screen.selected_items,
#                         'status': item['status'],
#                         'filename': item['filename'],
#                         'od': inputs.get('external_diameter_in', '-') if inputs else '-',
#                         'wall': inputs.get('nominal_wall_in', '-') if inputs else '-',
#                         'action': item['id']
#                     }
                    
#                     # Add results if available
#                     if item['status'] == 'complete' and item.get('results_summary'):
#                         import json
#                         summary = json.loads(item['results_summary']) if isinstance(item['results_summary'], str) else item['results_summary']
#                         row.update({
#                             'collapse_rl': f"{summary.get('collapse_rl', 0):.1f}" if summary.get('collapse_rl') is not None else '-',
#                             'burst_rl': f"{summary.get('burst_rl', 0):.1f}" if summary.get('burst_rl') is not None else '-',
#                             'cf_bottom_rl': f"{summary.get('cf_bottom_rl', 0):.1f}" if summary.get('cf_bottom_rl') is not None else '-',
#                             'cf_top_rl': f"{summary.get('cf_top_rl', 0):.1f}" if summary.get('cf_top_rl') is not None else '-',
#                             'min_rl': f"{summary.get('min_rl', 0):.1f}" if summary.get('min_rl') is not None else '-'
#                         })
#                     else:
#                         row.update({
#                             'collapse_rl': '-',
#                             'burst_rl': '-',
#                             'cf_bottom_rl': '-',
#                             'cf_top_rl': '-',
#                             'min_rl': '-'
#                         })
                    
#                     rows.append(row)
                
#                 with main_table_container:
#                     table = ui.table(columns=columns, rows=rows).classes('w-full')
                    
#                     # Add checkbox column
#                     table.add_slot('body-cell-select', '''
#                         <q-td :props="props">
#                             <q-checkbox :model-value="props.row.select" 
#                                 @update:model-value="$parent.$emit('toggle', props.row.id)" />
#                         </q-td>
#                     ''')
                    
#                     # Add status chip
#                     table.add_slot('body-cell-status', '''
#                         <q-td :props="props">
#                             <q-chip :color="props.row.status === 'complete' ? 'green' : 
#                                         props.row.status === 'error' ? 'red' : 'grey'" 
#                                     size="sm">
#                                 {{ props.row.status }}
#                             </q-chip>
#                         </q-td>
#                     ''')
                    
#                     # Keep existing action slot
#                     table.add_slot('body-cell-action', '''
#                         <q-td :props="props">
#                             <q-btn @click="$parent.$emit('view', props.row.action)" 
#                                 icon="visibility" flat dense round />
#                         </q-td>
#                     ''')
                    
#                     table.on('toggle', lambda e: toggle_selection(e.args))
#                     table.on('view', lambda e: view_item_by_id(ctx, e.args))

#             def toggle_selection(item_id):
#                 if item_id in batch_screen.selected_items:
#                     batch_screen.selected_items.remove(item_id)
#                 else:
#                     batch_screen.selected_items.add(item_id)
#                 refresh_main_table()
#                 show_bulk_edit()

#             # def toggle_item_selection(item_id):
#             #     if item_id in batch_screen.selected_items:
#             #         batch_screen.selected_items.remove(item_id)
#             #     else:
#             #         batch_screen.selected_items.add(item_id)
#             #     refresh_file_list()
            
#             def refresh_presets():
#                 preset_container.clear()
                
#                 if not batch_screen.current_batch_id:
#                     return
                
#                 batch = ctx.batch_service.get_batch_session(batch_screen.current_batch_id)
#                 presets = batch.get('presets', {})
                
#                 with preset_container:
#                     for preset_name, preset_data in presets.items():
#                         with ui.element('div').classes('preset-card'):
#                             with ui.row().classes('items-center justify-between'):
#                                 ui.label(preset_name).classes('font-medium')
#                                 with ui.row().classes('gap-1'):
#                                     ui.button(icon='check').props('flat dense round').tooltip('Apply to selected').on(
#                                         'click', lambda p=preset_name: apply_preset_to_selected(ctx, p)
#                                     )
#                                     ui.button(icon='edit').props('flat dense round').on(
#                                         'click', lambda p=preset_name: edit_preset(ctx, p)
#                                     )
            
#             def refresh_results():
#                 results_container.clear()
                
#                 batch = ctx.batch_service.get_batch_session(batch_screen.current_batch_id)
#                 if not batch:
#                     return
                
#                 items = batch.get('items', [])
#                 completed_items = [i for i in items if i['status'] == 'complete']
                
#                 with results_container:
#                     if not completed_items:
#                         with ui.column().classes('items-center py-12'):
#                             ui.icon('pending').classes('text-4xl text-gray-300 mb-2')
#                             ui.label('No results yet').classes('text-gray-500')
#                             ui.label('Run processing to see results').classes('text-sm text-gray-400')
#                     else:
#                         # Results table
#                         columns = [
#                             {'name': 'file', 'label': 'File', 'field': 'filename', 'align': 'left'},
#                             {'name': 'min_rl', 'label': 'Min RL (years)', 'field': 'min_rl', 'align': 'center'},
#                             {'name': 'action', 'label': '', 'field': 'action', 'align': 'center'}
#                         ]
                        
#                         rows = []
#                         for item in completed_items:
#                             if item.get('results_summary'):
#                                 import json
#                                 summary = json.loads(item['results_summary']) if isinstance(item['results_summary'], str) else item['results_summary']
#                                 rows.append({
#                                     'filename': item['filename'][:30],
#                                     'min_rl': f"{summary.get('min_rl', 0):.1f}" if summary.get('min_rl') is not None else 'N/A',
#                                     'action': item['id']
#                                 })
                        
#                         table = ui.table(columns=columns, rows=rows).classes('w-full')
#                         table.add_slot('body-cell-action', '''
#                             <q-td :props="props">
#                                 <q-btn @click="$parent.$emit('view', props.row.action)" 
#                                        icon="visibility" flat dense round />
#                             </q-td>
#                         ''')
#                         table.on('view', lambda e: view_item_by_id(ctx, e.args))
            
#             # Initial loads
#             refresh_main_table()
#             refresh_presets()
#             refresh_results()
    
#     # Keep all the helper function implementations from original code
#     def view_item_details(ctx, item):
#         session_id = ctx.batch_service.open_batch_item_in_session(
#             batch_screen.current_batch_id, 
#             item['id']
#         )
#         ui.navigate.to(f'/corrosion/lml/session/{session_id}/calc')
    
#     # ... (keep all other helper functions like show_batch_browser, create_new_batch, etc.)
    
#     async def run_batch_processing(ctx):
#         """Run batch processing with progress dialog."""
#         progress_dialog = ui.dialog()
#         with progress_dialog, ui.card().classes('w-96'):
#             ui.label('Processing Files').classes('text-xl font-semibold mb-4')
#             progress_bar = ui.linear_progress(value=0)
#             progress_label = ui.label('Initializing...')
            
#             async def update_progress(current, total, message):
#                 progress_bar.set_value(current / total if total > 0 else 0)
#                 progress_label.set_text(f'{message} ({current}/{total})')
            
#             progress_dialog.open()
        
#         try:
#             results = await ctx.parallel_executor.run_batch_parallel(
#                 batch_screen.current_batch_id,
#                 progress_callback=update_progress
#             )
            
#             successes = sum(1 for _, _, err in results if err is None)
#             failures = len(results) - successes
            
#             if failures > 0:
#                 ui.notify(f'Completed: {successes} succeeded, {failures} failed', type='warning')
#             else:
#                 ui.notify(f'All {successes} files processed successfully!', type='positive')
            
#             refresh_main_table()
#             refresh_results()
#         finally:
#             progress_dialog.close()

    





# # app/screens/batch_screen.py
# from nicegui import ui
# from typing import Dict, List, Optional
# import asyncio
# from datetime import datetime
# from pathlib import Path
# from starlette.formparsers import MultiPartParser
# MultiPartParser.spool_max_size = 1024 * 1024 * 10

# def batch_screen(ctx, batch_id=None):
#     """Batch processing screen with toggle between inputs and results."""
    
#     # Custom styles
#     ui.add_head_html('''
#     <style>
#     .batch-container {
#         max-width: 95%;
#         margin: 0 auto;
#         padding: 0 1rem;
#     }
#     .stat-mini {
#         background: white;
#         border-radius: 8px;
#         padding: 1rem;
#         border: 1px solid #e5e7eb;
#     }
#     .bulk-edit-panel {
#         background: #f0f9ff;
#         border: 2px solid #3b82f6;
#         border-radius: 8px;
#         padding: 1rem;
#     }
#     .view-toggle {
#         background: white;
#         border-radius: 8px;
#         padding: 0.25rem;
#     }
#     </style>
#     ''')
    
#     # State management
#     if not hasattr(batch_screen, 'state'):
#         batch_screen.state = {
#             'batch_id': batch_id,
#             'selected_items': set(),
#             'view_mode': 'inputs',  # 'inputs' or 'results'
#             'auto_refresh': True
#         }
#     elif batch_id != batch_screen.state['batch_id']:
#         batch_screen.state['batch_id'] = batch_id
#         batch_screen.state['selected_items'] = set()
    
#     # Load batch data
#     batch = None
#     if batch_screen.state['batch_id']:
#         batch = ctx.batch_service.get_batch_session(batch_screen.state['batch_id'])


#     # Dialog functions (inside batch_screen)
#     def show_batch_browser(ctx):
#         """Show dialog to browse existing batch sessions."""
#         dialog = ui.dialog()
        
#         with dialog, ui.card().classes('w-[800px]'):
#             ui.label('Batch Sessions').classes('text-lg font-semibold mb-4')
            
#             sessions = ctx.batch_service.list_batch_sessions(limit=20)
            
#             if not sessions:
#                 ui.label('No batch sessions found').classes('text-gray-500')
#             else:
#                 for session in sessions:
#                     with ui.card().classes('cursor-pointer hover:shadow-md mb-2').on(
#                         'click', lambda s=session: [
#                             dialog.close(),
#                             ui.navigate.to(f'/corrosion/lml/batch/{s["id"]}')
#                         ]
#                     ):
#                         with ui.row().classes('items-center justify-between'):
#                             with ui.column():
#                                 ui.label(session['name']).classes('font-semibold')
#                                 ui.label(f"{session.get('total_files', 0)} files • Created: {session.get('created_at', '')[:10]}").classes('text-sm text-gray-600')
                            
#                             ui.button(icon='delete').props('flat round color=red').on(
#                                 'click', lambda e, s=session: [e.stop_propagation(), delete_batch(s['id'])]
#                             )
        
#         dialog.open()
    
#     def create_new_batch(ctx):
#         """Create a new batch session."""
#         dialog = ui.dialog()
        
#         with dialog, ui.card().classes('w-96'):
#             ui.label('New Batch Session').classes('text-lg font-semibold mb-4')
            
#             name_input = ui.input('Name', value=f'Batch {datetime.now().strftime("%Y-%m-%d %H:%M")}').classes('w-full')
            
#             def create():
#                 batch_id = ctx.batch_service.create_batch_session(name=name_input.value)
#                 dialog.close()
#                 ui.navigate.to(f'/corrosion/lml/batch/{batch_id}')
            
#             with ui.row().classes('justify-end gap-2 mt-4'):
#                 ui.button('Cancel', on_click=dialog.close).props('flat')
#                 ui.button('Create', on_click=create).props('unelevated').classes('bg-indigo-600')
        
#         dialog.open()
    
#     def delete_batch(batch_id):
#         """Delete batch session."""
#         with ctx.db.get_connection() as conn:
#             conn.execute("DELETE FROM batch_sessions WHERE id = ?", (batch_id,))
#             conn.commit()
#         ui.notify('Batch deleted')

    
#     # Header
#     with ui.header().classes('bg-white shadow-sm border-b'):
#         with ui.row().classes('batch-container w-full items-center justify-between'):
#             with ui.row().classes('items-center gap-3'):
#                 ui.button(icon='arrow_back', on_click=lambda: ui.navigate.to('/')).props('flat round')
#                 ui.icon('batch_prediction').classes('text-2xl text-indigo-600')
#                 ui.label('Batch Processing').classes('text-xl font-bold text-gray-900')
#                 if batch:
#                     ui.label(f'- {batch["name"]}').classes('text-xl text-indigo-600')
            
#             with ui.row().classes('gap-2'):
#                 ui.button('Browse', icon='folder_open', on_click=lambda: show_batch_browser(ctx)).props('flat')
#                 ui.button('New Batch', icon='add_circle', on_click=lambda: create_new_batch(ctx)).props('unelevated').classes('bg-indigo-600')
    
#     # Main content
#     with ui.column().classes('w-full min-h-screen bg-gray-50'):
#         with ui.element('div').classes('batch-container py-6'):
            
#             # Empty state
#             if not batch_screen.state['batch_id']:
#                 with ui.column().classes('items-center justify-center py-24'):
#                     ui.icon('batch_prediction').classes('text-6xl text-gray-300 mb-4')
#                     ui.label('No Batch Session Active').classes('text-2xl text-gray-600 mb-2')
#                     with ui.row().classes('gap-3'):
#                         ui.button('Create New Batch', icon='add', on_click=lambda: create_new_batch(ctx)).props('unelevated').classes('bg-indigo-600')
#                         ui.button('Browse Existing', icon='folder_open', on_click=lambda: show_batch_browser(ctx)).props('outline')
#                 return
            
#             # Summary stats
#             stats_container = ui.row().classes('gap-4 mb-6 w-full')
            
#             # Main table card with toggle
#             with ui.card().classes('w-full mb-6 p-4'):
#                 with ui.row().classes('items-center justify-between mb-4'):
#                     ui.label('Batch Files').classes('text-lg font-semibold text-gray-900')
                    
#                     # View toggle
#                     with ui.element('div').classes('view-toggle'):
#                         toggle = ui.toggle(['inputs', 'results'], value=batch_screen.state['view_mode']).props('dense')
                
#                 main_table_container = ui.element('div')

#                 # Define columns for both views
#                 input_columns = [
#                     {'name': 'select', 'label': '', 'field': 'select', 'align': 'center'},
#                     {'name': 'status', 'label': 'Status', 'field': 'status', 'align': 'center'},
#                     {'name': 'file', 'label': 'File', 'field': 'filename', 'align': 'left'},
#                     {'name': 'pipe_type', 'label': 'Pipe Type', 'field': 'pipe_type', 'align': 'center'},
#                     {'name': 'od', 'label': 'OD (in)', 'field': 'external_diameter_in', 'align': 'center'},
#                     {'name': 'id', 'label': 'ID (in)', 'field': 'internal_diameter_in', 'align': 'center'},
#                     {'name': 'wall', 'label': 'Wall (in)', 'field': 'nominal_wall_in', 'align': 'center'},
#                     {'name': 'yield', 'label': 'Yield (psi)', 'field': 'yield_capacity_psi', 'align': 'center'},
#                     {'name': 'corr_rate', 'label': 'Corr Rate (mpy)', 'field': 'corrosion_rate_mpy', 'align': 'center'},
#                     {'name': 'years', 'label': 'Years', 'field': 'years_in_operation', 'align': 'center'},
#                     {'name': 's_mm', 'label': 'S (mm)', 'field': 's_mm', 'align': 'center'},
#                     {'name': 'mode', 'label': 'Mode', 'field': 'mode', 'align': 'center'},
#                     {'name': 'action', 'label': '', 'field': 'action', 'align': 'center'}
#                 ]
                
#                 results_columns = [
#                     {'name': 'select', 'label': '', 'field': 'select', 'align': 'center'},
#                     {'name': 'status', 'label': 'Status', 'field': 'status', 'align': 'center'},
#                     {'name': 'file', 'label': 'File', 'field': 'filename', 'align': 'left'},
#                     {'name': 'collapse', 'label': 'Collapse RL', 'field': 'collapse_rl', 'align': 'center'},
#                     {'name': 'burst', 'label': 'Burst RL', 'field': 'burst_rl', 'align': 'center'},
#                     {'name': 'cf_bottom', 'label': 'CF Bottom', 'field': 'cf_bottom_rl', 'align': 'center'},
#                     {'name': 'cf_top', 'label': 'CF Top', 'field': 'cf_top_rl', 'align': 'center'},
#                     {'name': 'min', 'label': 'Min RL', 'field': 'min_rl', 'align': 'center'},
#                     {'name': 'action', 'label': '', 'field': 'action', 'align': 'center'}
#                 ]
                
#                 def refresh_main_table():
#                     main_table_container.clear()
                    
#                     batch = ctx.batch_service.get_batch_session(batch_screen.state['batch_id'])
#                     if not batch:
#                         return
                    
#                     items = batch.get('items', [])
#                     columns = input_columns if batch_screen.state['view_mode'] == 'inputs' else results_columns
#                     rows = []
                    
#                     for item in items:
#                         preset_name = item.get('preset_name', 'default')
#                         preset = ctx.batch_service.get_preset(batch_screen.state['batch_id'], preset_name) or {}
                        
#                         row = {
#                             'id': item['id'],
#                             'select': item['id'] in batch_screen.state['selected_items'],
#                             'status': item['status'],
#                             'filename': item['filename'][:40],
#                             'action': item['id']
#                         }
                        
#                         if batch_screen.state['view_mode'] == 'inputs':
#                             row.update({
#                                 'pipe_type': preset.get('pipe_type', 'Standard'),
#                                 'external_diameter_in': preset.get('external_diameter_in', '-'),
#                                 'internal_diameter_in': preset.get('internal_diameter_in', '-'),
#                                 'nominal_wall_in': preset.get('nominal_wall_in', '-'),
#                                 'yield_capacity_psi': preset.get('yield_capacity_psi', '-'),
#                                 'corrosion_rate_mpy': preset.get('corrosion_rate_mpy', '-'),
#                                 'years_in_operation': preset.get('years_in_operation', '-'),
#                                 's_mm': preset.get('s_mm', 9.5),
#                                 'mode': preset.get('mode', 'Global')
#                             })
#                         else:
#                             # Add results
#                             if item.get('results_summary'):
#                                 import json
#                                 summary = json.loads(item['results_summary']) if isinstance(item['results_summary'], str) else item['results_summary']
#                                 row.update({
#                                     'collapse_rl': f"{summary.get('collapse_rl', 0):.1f}" if summary.get('collapse_rl') is not None else '-',
#                                     'burst_rl': f"{summary.get('burst_rl', 0):.1f}" if summary.get('burst_rl') is not None else '-',
#                                     'cf_bottom_rl': f"{summary.get('cf_bottom_rl', 0):.1f}" if summary.get('cf_bottom_rl') is not None else '-',
#                                     'cf_top_rl': f"{summary.get('cf_top_rl', 0):.1f}" if summary.get('cf_top_rl') is not None else '-',
#                                     'min_rl': f"{summary.get('min_rl', 0):.1f}" if summary.get('min_rl') is not None else '-'
#                                 })
#                             else:
#                                 row.update({
#                                     'collapse_rl': '-',
#                                     'burst_rl': '-',
#                                     'cf_bottom_rl': '-',
#                                     'cf_top_rl': '-',
#                                     'min_rl': '-'
#                                 })
                        
#                         rows.append(row)
                    
#                     with main_table_container:
#                         # Store as reactive data
#                         table_data = {'rows': rows, 'selected': list(batch_screen.state['selected_items'])}
                        
#                         table = ui.table(columns=columns, rows=rows).classes('w-full')
                        
#                         # Use v-model for checkboxes
#                         table.add_slot('body-cell-select', '''
#                             <q-td :props="props">
#                                 <q-checkbox 
#                                     :model-value="props.row.id in $parent.selected"
#                                     @update:model-value="val => $parent.$emit('toggle', {id: props.row.id, val: val})" />
#                             </q-td>
#                         ''')
                        
#                         # Handle toggle without refresh
#                         def handle_toggle(e):
#                             if e.args['val']:
#                                 batch_screen.state['selected_items'].add(e.args['id'])
#                             else:
#                                 batch_screen.state['selected_items'].discard(e.args['id'])
#                             show_bulk_edit()  # Only update bulk edit, not table
                        
#                         table.on('toggle', handle_toggle)


#                 toggle.on('update:model-value', lambda e: [
#                     batch_screen.state.__setitem__('view_mode', e.args[1]['label'] if isinstance(e.args, list) else e.args),
#                     refresh_main_table()
#                 ])
#             # Bulk edit panel
#             bulk_edit_panel = ui.element('div').classes('mb-6')
            
#             # Processing controls
#             with ui.row().classes('gap-4 w-full'):
#                 # Upload section
#                 with ui.card().classes('flex-1 p-4'):
#                     ui.label('Add Files').classes('font-semibold mb-3')
                    
#                     def handle_upload(e):
#                         if not batch_screen.state['batch_id']:
#                             batch_screen.state['batch_id'] = ctx.batch_service.create_batch_session()
                        
#                         try:
#                             content = e.content.read()
#                             filename = e.name
#                             ctx.batch_service.add_files_to_batch(
#                                 batch_screen.state['batch_id'],
#                                 [(filename, content)]
#                             )
#                         except Exception as ex:
#                             ui.notify(f'Error: {str(ex)}', type='negative')
                    
#                     ui.upload(on_upload=handle_upload, multiple=True, auto_upload=True).props('accept=".xlsx,.xls,.csv"').classes('w-full')
                
#                 # Processing settings
#                 with ui.card().classes('flex-1 p-4'):
#                     ui.label('Processing').classes('font-semibold mb-3')
#                     workers_slider = ui.slider(min=1, max=8, value=4, step=1).props('label-always')
#                     ui.label('Parallel Workers').classes('text-sm text-gray-600')
                    
#                     async def run_batch():
#                         if not batch_screen.state['batch_id']:
#                             ui.notify('No batch session', type='warning')
#                             return
#                         await run_batch_processing(ctx, workers_slider.value)
                    
#                     ui.button('Run All Pending', icon='play_arrow', on_click=run_batch).props('unelevated').classes('w-full bg-green-600 mt-3')

#             def show_bulk_edit():
#                 bulk_edit_panel.clear()
#                 if not batch_screen.state['selected_items']:
#                     return
                
#                 with bulk_edit_panel:
#                     with ui.element('div').classes('bulk-edit-panel'):
#                         ui.label(f'Bulk Edit - {len(batch_screen.state["selected_items"])} files selected').classes('font-bold mb-3')
                        
#                         bulk_inputs = {}
                        
#                         with ui.row().classes('gap-4 flex-wrap'):
#                             # Pipe configuration
#                             with ui.column().classes('gap-2'):
#                                 ui.label('Pipe Configuration').classes('text-sm font-medium')
#                                 bulk_inputs['pipe_type'] = ui.select(['Standard', 'Heavy Wall', 'Extra Heavy'], label='Pipe Type').props('dense outlined')
#                                 bulk_inputs['external_diameter_in'] = ui.number('External Diameter (in)').props('dense outlined')
#                                 bulk_inputs['internal_diameter_in'] = ui.number('Internal Diameter (in)').props('dense outlined')
#                                 bulk_inputs['nominal_wall_in'] = ui.number('Nominal Wall (in)').props('dense outlined')
#                                 bulk_inputs['yield_capacity_psi'] = ui.number('Yield Capacity (psi)').props('dense outlined')
                            
#                             # Corrosion parameters
#                             with ui.column().classes('gap-2'):
#                                 ui.label('Corrosion Parameters').classes('text-sm font-medium')
#                                 bulk_inputs['corrosion_rate_mpy'] = ui.number('Corrosion Rate (mpy)').props('dense outlined')
#                                 bulk_inputs['years_in_operation'] = ui.number('Years in Operation').props('dense outlined')
#                                 bulk_inputs['s_mm'] = ui.number('Axial Spacing S (mm)').props('dense outlined')
#                                 bulk_inputs['c_mm'] = ui.number('Circumferential Spacing C (mm)').props('dense outlined')
                            
#                             # Analysis settings
#                             with ui.column().classes('gap-2'):
#                                 ui.label('Analysis Settings').classes('text-sm font-medium')
#                                 bulk_inputs['mode'] = ui.select(['Global', 'Local'], label='Analysis Mode', value='Global').props('dense outlined')
#                                 bulk_inputs['max_pressure_psi'] = ui.number('Max Pressure (psi)').props('dense outlined')
                                
#                                 # Analysis types to run
#                                 ui.label('Analyses to Run:').classes('text-xs')
#                                 bulk_inputs['run_collapse'] = ui.checkbox('Collapse', value=True)
#                                 bulk_inputs['run_burst'] = ui.checkbox('Burst', value=True) 
#                                 bulk_inputs['run_cf'] = ui.checkbox('Connection Fatigue', value=True)
#                                 bulk_inputs['run_sensitivity'] = ui.checkbox('Sensitivity', value=False)
                        
#                         def apply_bulk():
#                             updates = {}
#                             for key, widget in bulk_inputs.items():
#                                 if hasattr(widget, 'value') and widget.value is not None and widget.value != '':
#                                     updates[key] = widget.value
                            
#                             if not updates:
#                                 ui.notify('No changes to apply', type='warning')
#                                 return
                            
#                             # Update each selected item's preset
#                             batch = ctx.batch_service.get_batch_session(batch_screen.state['batch_id'])
#                             for item_id in batch_screen.state['selected_items']:
#                                 item = next((i for i in batch['items'] if i['id'] == item_id), None)
#                                 if item:
#                                     preset_name = item.get('preset_name', 'default')
#                                     current_preset = ctx.batch_service.get_preset(batch_screen.state['batch_id'], preset_name) or {}
                                    
#                                     # Merge all updates
#                                     new_preset = {**current_preset, **updates}
                                    
#                                     # Create unique preset for this item
#                                     custom_preset_name = f"custom_{item_id[:8]}"
#                                     ctx.batch_service.save_preset(batch_screen.state['batch_id'], custom_preset_name, new_preset)
#                                     ctx.batch_service.update_item_preset(batch_screen.state['batch_id'], item_id, custom_preset_name)
                            
#                             ui.notify(f'Updated {len(batch_screen.state["selected_items"])} files')
#                             batch_screen.state['selected_items'].clear()
#                             refresh_main_table()
#                             show_bulk_edit()
                        
#                         with ui.row().classes('gap-2 mt-4'):
#                             ui.button('Apply Changes', icon='save', on_click=apply_bulk).props('unelevated').classes('bg-indigo-600')
#                             ui.button('Clear Selection', on_click=lambda: [
#                                 batch_screen.state['selected_items'].clear(),
#                                 refresh_main_table(),
#                                 show_bulk_edit()
#                             ]).props('flat')
            
#             def toggle_selection(item_id):
#                 if item_id in batch_screen.state['selected_items']:
#                     batch_screen.state['selected_items'].remove(item_id)
#                 else:
#                     batch_screen.state['selected_items'].add(item_id)
#                 refresh_main_table()
#                 show_bulk_edit()
            
#             def view_item_by_id(ctx, item_id):
#                 batch = ctx.batch_service.get_batch_session(batch_screen.state['batch_id'])
#                 item = next((i for i in batch['items'] if i['id'] == item_id), None)
#                 if item:
#                     session_id = ctx.batch_service.open_batch_item_in_session(
#                         batch_screen.state['batch_id'],
#                         item['id']
#                     )
#                     ui.navigate.to(f'/corrosion/lml/session/{session_id}/calc')
            
#             def refresh_stats():
#                 stats_container.clear()
#                 batch = ctx.batch_service.get_batch_session(batch_screen.state['batch_id'])
#                 items = batch.get('items', []) if batch else []
                
#                 stats = [
#                     ('Total Files', len(items), 'insert_drive_file', 'text-blue-600'),
#                     ('Completed', sum(1 for i in items if i['status'] == 'complete'), 'check_circle', 'text-green-600'),
#                     ('Pending', sum(1 for i in items if i['status'] == 'pending'), 'schedule', 'text-orange-600'),
#                     ('Errors', sum(1 for i in items if i['status'] == 'error'), 'error', 'text-red-600')
#                 ]
                
#                 with stats_container:
#                     for label, count, icon, color in stats:
#                         with ui.element('div').classes('stat-mini flex-1'):
#                             with ui.row().classes('items-center justify-between'):
#                                 with ui.column():
#                                     ui.label(str(count)).classes('text-2xl font-bold text-gray-900')
#                                     ui.label(label).classes('text-sm text-gray-600')
#                                 ui.icon(icon).classes(f'text-2xl {color}')
            
#             # Auto-refresh
#             ui.timer(3.0, lambda: [refresh_stats(), refresh_main_table()])
            
#             # Initial load
#             refresh_stats()
#             refresh_main_table()
#             show_bulk_edit()
    
#     # Processing function
#     async def run_batch_processing(ctx, workers=4):
#         """Run batch processing."""
#         progress_dialog = ui.dialog()
#         with progress_dialog, ui.card().classes('w-96'):
#             ui.label('Processing Files').classes('text-xl font-semibold mb-4')
#             progress_bar = ui.linear_progress(value=0)
#             progress_label = ui.label('Initializing...')
            
#             async def update_progress(current, total, message):
#                 progress_bar.set_value(current / total if total > 0 else 0)
#                 progress_label.set_text(f'{message} ({current}/{total})')
            
#             progress_dialog.open()
        
#         try:
#             # Update worker count in executor
#             ctx.parallel_executor.max_workers = workers
            
#             results = await ctx.parallel_executor.run_batch_parallel(
#                 batch_screen.state['batch_id'],
#                 progress_callback=update_progress
#             )
            
#             successes = sum(1 for _, _, err in results if err is None)
#             failures = len(results) - successes
            
#             if failures > 0:
#                 ui.notify(f'Completed: {successes} succeeded, {failures} failed', type='warning')
#             else:
#                 ui.notify(f'All {successes} files processed successfully!', type='positive')
            
#         finally:
#             progress_dialog.close()















# # app/screens/session_selector.py
# from nicegui import ui
# from datetime import datetime

# def session_selector(ctx):
#     """Session selector showing all sessions including those from batch."""
    
#     # Header
#     with ui.header().classes('items-center justify-between q-px-md'):
#         with ui.row().classes('items-center gap-3'):
#             ui.button(icon='arrow_back', on_click=lambda: ui.navigate.to('/')).props('flat')
#             ui.icon('history').classes('text-h5')
#             ui.label('Analysis Sessions').classes('text-h5')
        
#         with ui.row().classes('gap-2'):
#             # Filter options
#             filter_type = ui.select(
#                 ['All', 'Regular', 'From Batch'],
#                 value='All',
#                 on_change=lambda: refresh_sessions()
#             ).props('dense outlined')
            
#             ui.button('New Session', icon='add',
#                 on_click=lambda: create_new_session(ctx)
#             ).props('unelevated color=primary')
    
#     # Main content
#     with ui.column().classes('w-full max-w-6xl mx-auto q-pa-md gap-3'):
        
#         session_container = ui.column().classes('w-full gap-3')
        
#         def refresh_sessions():
#             session_container.clear()
            
#             # Get sessions from database
#             sessions = ctx.session_service.get_recent(limit=50)
            
#             # Filter based on selection
#             filter_value = filter_type.value
#             if filter_value == 'Regular':
#                 sessions = [s for s in sessions if not s.get('source_batch_item_id')]
#             elif filter_value == 'From Batch':
#                 sessions = [s for s in sessions if s.get('source_batch_item_id')]
            
#             with session_container:
#                 if not sessions:
#                     ui.label('No sessions found').classes('text-grey-5 text-center q-pa-lg')
#                     return
                
#                 for session in sessions:
#                     create_session_card(ctx, session)
        
#         def create_session_card(ctx, session):
#             """Create a session card."""
#             print(f"DEBUG: Session ID: {session['id']}")
#             print(f"DEBUG: source_batch_item_id: {session.get('source_batch_item_id')}")

#             batch_info = None
#             if session.get('source_batch_item_id'):
#                 batch_info = ctx.session_service.get_batch_info_for_session(session['id'])
            
#             batch_name = batch_info['batch_name'] if batch_info else None
#             batch_id = batch_info['batch_id'] if batch_info else None

#             print(f"DEBUG: batch_name: {batch_name}, batch_id: {batch_id}")
            
#             with ui.card().classes('w-full cursor-pointer hover:shadow-lg transition-shadow'):
#                 with ui.card_section():
#                     with ui.row().classes('items-center justify-between'):
#                         # Session info
#                         with ui.column():
#                             with ui.row().classes('items-center gap-2'):
#                                 ui.label(session['name']).classes('text-h6')
                                
#                                 # Status chips - show batch name if from batch
#                                 if session.get('source_batch_item_id') and batch_name:
#                                     ui.chip(f'Batch: {batch_name}', color='blue').props('outline size=sm')
                                
#                                 if session.get('current_results'):
#                                     ui.chip('Has Results', color='green').props('size=sm')
#                                 elif session.get('current_inputs'):
#                                     ui.chip('Has Inputs', color='orange').props('size=sm')
#                                 else:
#                                     ui.chip('Empty', color='grey').props('size=sm')
                            
#                             # Details
#                             with ui.row().classes('items-center gap-4 text-caption text-grey-7 q-mt-xs'):
#                                 if session.get('dataset_id'):
#                                     # Get dataset info - FIXED
#                                     try:
#                                         dataset = ctx.datasets.get(session['dataset_id'])
#                                         if dataset:
#                                             # Check if dataset has df attribute with shape
#                                             if hasattr(dataset, 'df'):
#                                                 rows, cols = dataset.df.shape
#                                                 ui.label(f'Dataset: {dataset.source_filename or dataset.id[:8]}')
#                                                 ui.label(f'Grid: {rows}×{cols}')
#                                             else:
#                                                 # Fallback - query from database
#                                                 with ctx.db.get_connection() as conn:
#                                                     ds_info = conn.execute(
#                                                         "SELECT row_count, col_count FROM datasets WHERE id = ?",
#                                                         (session['dataset_id'],)
#                                                     ).fetchone()
#                                                     if ds_info:
#                                                         ui.label(f'Dataset: {dataset.source_filename or dataset.id[:8]}')
#                                                         ui.label(f'Grid: {ds_info["row_count"]}×{ds_info["col_count"]}')
#                                     except Exception as e:
#                                         print(f"Error getting dataset info: {e}")
                                
#                                 if session.get('created_at'):
#                                     created = datetime.fromisoformat(session['created_at'])
#                                     ui.label(f'Created: {created.strftime("%Y-%m-%d %H:%M")}')
                                
#                                 if session.get('last_calculated_at'):
#                                     calculated = datetime.fromisoformat(session['last_calculated_at'])
#                                     ui.label(f'Calculated: {calculated.strftime("%Y-%m-%d %H:%M")}')
                        
#                         # Actions
#                         with ui.row().classes('gap-2'):
#                             if batch_id:
#                                 print(f"DEBUG: Creating Back to Batch button with batch_id: {batch_id}")
#                                 # Fix: Use default parameter to capture the value
#                                 ui.button('Back to Batch', icon='batch_prediction',
#                                     on_click=lambda bid=batch_id: (
#                                         print(f"DEBUG: Navigating to batch: {bid}"),
#                                         ui.navigate.to(f'/corrosion/lml/batch/{bid}')
#                                     )[1]  # Return the second element (navigation result)
#                                 ).props('flat')
                            
#                             ui.button('Open', icon='arrow_forward',
#                                 on_click=lambda s=session: open_session(ctx, s['id'])
#                             ).props('unelevated')
                            
#                             ui.button(icon='delete',
#                                 on_click=lambda s=session: delete_session_confirm(ctx, s)
#                             ).props('flat round color=red')
        
#         refresh_sessions()
    
#     # Helper functions
#     def open_session(ctx, session_id):
#         """Open a session in calc screen."""
#         ui.navigate.to(f'/corrosion/lml/session/{session_id}/calc')
    
    
#     def create_new_session(ctx):
#         """Create a new empty session."""
#         session_id = ctx.session_service.create_session(
#             session_type='single',
#             name=f'Session {datetime.now().strftime("%Y-%m-%d %H:%M")}'
#         )
#         ui.navigate.to(f'/corrosion/lml/session/{session_id}/grid')
    
#     def delete_session_confirm(ctx, session):
#         """Confirm and delete session."""
#         dialog = ui.dialog()
        
#         with dialog, ui.card():
#             ui.label('Delete Session?').classes('text-h6')
#             ui.label(f'Delete "{session["name"]}"? This cannot be undone.')
            
#             with ui.row().classes('gap-2 q-mt-md'):
#                 ui.button('Cancel', on_click=dialog.close).props('outline')
#                 ui.button('Delete', 
#                     on_click=lambda: [
#                         ctx.session_service.delete_session(session['id']),
#                         ui.notify('Session deleted'),
#                         dialog.close(),
#                         refresh_sessions()
#                     ]
#                 ).props('unelevated color=red')
        
#         dialog.open()

























# # app/screens/session_selector.py
# from nicegui import ui
# from datetime import datetime

# def session_selector(ctx):
#     """Session selector with modern design."""
    
#     # Custom styles
#     ui.add_head_html('''
#     <style>
#     .session-card {
#         background: white;
#         border-radius: 12px;
#         transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
#         border: 1px solid #e5e7eb;
#     }
#     .session-card:hover {
#         transform: translateY(-2px);
#         box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
#         border-color: rgba(99, 102, 241, 0.2);
#     }
#     .content-container {
#         max-width: 1400px;
#         margin: 0 auto;
#         padding: 0 1.5rem;
#     }
#     .stat-card {
#         background: white;
#         border-radius: 12px;
#         padding: 1.5rem;
#         border: 1px solid #e5e7eb;
#     }
#     .filter-chip {
#         transition: all 0.2s;
#     }
#     .filter-chip:hover {
#         transform: scale(1.05);
#     }
#     .hero-gradient {
#         background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
#     }
#     </style>
#     ''')
    
#     # State for filtering
#     filter_state = {'value': 'All', 'search': ''}
    
#     # Header
#     with ui.header().classes('bg-white shadow-sm border-b'):
#         with ui.row().classes('content-container w-full items-center justify-between'):
#             with ui.row().classes('items-center gap-3'):
#                 ui.button(icon='arrow_back', on_click=lambda: ui.navigate.to('/')).props('flat round')
#                 ui.icon('folder_open').classes('text-2xl text-indigo-600')
#                 ui.label('Analysis Sessions').classes('text-xl font-bold text-gray-900')
            
#             with ui.row().classes('gap-2'):
#                 def create_new_session():
#                     session_id = ctx.session_service.create_session(
#                         session_type='single',
#                         name=f'Analysis {datetime.now().strftime("%H:%M")}'
#                     )
#                     ui.navigate.to(f'/corrosion/lml/session/{session_id}/grid')
                
#                 ui.button('New Session', icon='add_circle', 
#                     on_click=create_new_session
#                 ).props('unelevated').classes('bg-indigo-600')
    
#     # Main content
#     with ui.column().classes('w-full min-h-screen bg-gray-50'):
#         with ui.element('div').classes('content-container w-full py-8'):
            
#             # Stats bar
#             with ui.row().classes('gap-4 mb-6'):
#                 sessions = ctx.session_service.get_recent(limit=100)
                
#                 stats = [
#                     ('Total Sessions', len(sessions), 'folder', 'text-blue-600'),
#                     ('With Results', len([s for s in sessions if s.get('current_results')]), 'check_circle', 'text-green-600'),
#                     ('From Batch', len([s for s in sessions if s.get('source_batch_item_id')]), 'batch_prediction', 'text-purple-600'),
#                     ('This Week', len([s for s in sessions if _is_this_week(s)]), 'schedule', 'text-orange-600')
#                 ]
                
#                 for label, count, icon, color in stats:
#                     with ui.element('div').classes('stat-card flex-1'):
#                         with ui.row().classes('items-center justify-between'):
#                             with ui.column().classes('gap-1'):
#                                 ui.label(str(count)).classes('text-2xl font-bold text-gray-900')
#                                 ui.label(label).classes('text-sm text-gray-600')
#                             ui.icon(icon).classes(f'text-3xl {color} opacity-80')
            
#             # Filter and Search Bar
#             with ui.card().classes('w-full p-4 mb-6'):
#                 with ui.row().classes('items-center justify-between gap-4'):
#                     # Filter chips
#                     with ui.row().classes('gap-2'):
#                         ui.label('Filter:').classes('text-sm font-medium text-gray-700')
                        
#                         for filter_option in ['All', 'Regular', 'From Batch', 'With Results']:
#                             def make_filter_click(opt):
#                                 def click():
#                                     filter_state['value'] = opt
#                                     refresh_sessions()
#                                 return click
                            
#                             is_active = filter_state['value'] == filter_option
#                             chip_classes = 'filter-chip cursor-pointer'
#                             if is_active:
#                                 ui.chip(filter_option, icon='check').props('color=indigo').classes(chip_classes).on('click', make_filter_click(filter_option))
#                             else:
#                                 ui.chip(filter_option).props('outline').classes(chip_classes).on('click', make_filter_click(filter_option))
                    
#                     # Search
#                     search_input = ui.input(placeholder='Search sessions...', 
#                         on_change=lambda e: update_search(e.value)
#                     ).props('outlined dense').classes('w-64')
#                     search_input.props('prepend-icon=search')
            
#             # Sessions container
#             session_container = ui.column().classes('w-full gap-4')
            
#             def update_search(value):
#                 filter_state['search'] = value
#                 refresh_sessions()
            
#             def refresh_sessions():
#                 session_container.clear()
                
#                 # Get all sessions
#                 all_sessions = ctx.session_service.get_recent(limit=100)
                
#                 # Apply filters
#                 filtered = all_sessions
                
#                 if filter_state['value'] == 'Regular':
#                     filtered = [s for s in filtered if not s.get('source_batch_item_id')]
#                 elif filter_state['value'] == 'From Batch':
#                     filtered = [s for s in filtered if s.get('source_batch_item_id')]
#                 elif filter_state['value'] == 'With Results':
#                     filtered = [s for s in filtered if s.get('current_results')]
                
#                 # Apply search
#                 if filter_state['search']:
#                     search_term = filter_state['search'].lower()
#                     filtered = [s for s in filtered if search_term in s.get('name', '').lower()]
                
#                 with session_container:
#                     if not filtered:
#                         # Empty state
#                         with ui.column().classes('items-center py-12'):
#                             ui.icon('inbox').classes('text-6xl text-gray-300 mb-4')
#                             ui.label('No sessions found').classes('text-xl text-gray-500 mb-2')
#                             ui.label('Try adjusting your filters or create a new session').classes('text-sm text-gray-400')
#                             ui.button('Create New Session', icon='add', on_click=create_new_session).props('flat').classes('text-indigo-600 mt-4')
#                     else:
#                         # Group by date
#                         grouped = {}
#                         for session in filtered:
#                             created = datetime.fromisoformat(session['created_at'])
#                             date_key = created.strftime('%Y-%m-%d')
#                             if date_key not in grouped:
#                                 grouped[date_key] = []
#                             grouped[date_key].append(session)
                        
#                         # Display grouped sessions
#                         for date_str, day_sessions in sorted(grouped.items(), reverse=True):
#                             # Date header
#                             date_obj = datetime.strptime(date_str, '%Y-%m-%d')
#                             today = datetime.now().date()
                            
#                             if date_obj.date() == today:
#                                 date_label = 'Today'
#                             elif date_obj.date() == (today - datetime.timedelta(days=1)):
#                                 date_label = 'Yesterday'
#                             else:
#                                 date_label = date_obj.strftime('%B %d, %Y')
                            
#                             ui.label(date_label).classes('text-sm font-semibold text-gray-600 mb-2 mt-4')
                            
#                             # Session cards for this date
#                             for session in sorted(day_sessions, key=lambda x: x['created_at'], reverse=True):
#                                 create_session_card(ctx, session)
            
#             def create_session_card(ctx, session):
#                 """Create a beautiful session card."""
#                 batch_info = None
#                 if session.get('source_batch_item_id'):
#                     batch_info = ctx.session_service.get_batch_info_for_session(session['id'])
                
#                 with ui.element('div').classes('session-card p-5'):
#                     with ui.row().classes('items-center justify-between'):
#                         # Left side - Session info
#                         with ui.row().classes('items-center gap-4 flex-grow'):
#                             # Status indicator
#                             if session.get('current_results'):
#                                 ui.icon('check_circle').classes('text-3xl text-green-500')
#                             elif session.get('current_inputs'):
#                                 ui.icon('pending').classes('text-3xl text-orange-500')
#                             else:
#                                 ui.icon('circle').classes('text-3xl text-gray-400')
                            
#                             # Session details
#                             with ui.column().classes('gap-1 flex-grow'):
#                                 with ui.row().classes('items-center gap-2'):
#                                     ui.label(session['name']).classes('text-lg font-semibold text-gray-900')
                                    
#                                     # Status badges
#                                     if batch_info:
#                                         ui.badge(f'Batch: {batch_info["batch_name"]}', color='purple').props('outline')

#                                     if session.get('current_results'):
#                                         ui.badge('Calculated', color='green').props('outline')
                                
#                                 # Metadata row
#                                 with ui.row().classes('items-center gap-4 text-sm text-gray-600'):
#                                     if session.get('dataset_id'):
#                                         try:
#                                             dataset = ctx.datasets.get(session['dataset_id'])
#                                             if dataset and hasattr(dataset, 'df'):
#                                                 rows, cols = dataset.df.shape
#                                                 with ui.row().classes('items-center gap-1'):
#                                                     ui.icon('grid_on').classes('text-sm')
#                                                     ui.label(f'{rows}×{cols} grid')
                                                
#                                                 if dataset.source_filename:
#                                                     with ui.row().classes('items-center gap-1'):
#                                                         ui.icon('insert_drive_file').classes('text-sm')
#                                                         ui.label(dataset.source_filename[:30])
#                                         except:
#                                             pass
                                    
#                                     # Time
#                                     created = datetime.fromisoformat(session['created_at'])
#                                     with ui.row().classes('items-center gap-1'):
#                                         ui.icon('schedule').classes('text-sm')
#                                         ui.label(created.strftime('%H:%M'))
                        
#                         # Right side - Actions
#                         with ui.row().classes('gap-2'):
#                             if batch_info and batch_info.get('batch_id'):
#                                 ui.button(icon='batch_prediction').props('flat round').tooltip('Back to Batch').on(
#                                     'click', lambda bid=batch_info['batch_id']: ui.navigate.to(f'/corrosion/lml/batch/{bid}')
#                                 )
                            
#                             ui.button(icon='visibility').props('flat round').tooltip('View').on(
#                                 'click', lambda sid=session['id']: ui.navigate.to(f'/corrosion/lml/session/{sid}/calc')
#                             )
                            
#                             ui.button(icon='delete').props('flat round color=red').tooltip('Delete').on(
#                                 'click', lambda s=session: delete_session_confirm(ctx, s)
#                             )
            
#             def delete_session_confirm(ctx, session):
#                 """Confirm and delete session."""
#                 dialog = ui.dialog()
                
#                 with dialog, ui.card().classes('w-96'):
#                     ui.label('Delete Session').classes('text-xl font-semibold mb-2')
#                     ui.label(f'Are you sure you want to delete "{session["name"]}"?').classes('text-gray-700 mb-1')
#                     ui.label('This action cannot be undone.').classes('text-sm text-red-600 mb-4')
                    
#                     with ui.row().classes('justify-end gap-2'):
#                         ui.button('Cancel', on_click=dialog.close).props('flat')
#                         ui.button('Delete', 
#                             on_click=lambda: [
#                                 ctx.session_service.delete_session(session['id']),
#                                 ui.notify('Session deleted', type='positive'),
#                                 dialog.close(),
#                                 refresh_sessions()
#                             ]
#                         ).props('unelevated').classes('bg-red-600')
                
#                 dialog.open()
            
#             # Initial load
#             refresh_sessions()

# def _is_this_week(session):
#     """Check if session was created this week."""
#     try:
#         created = datetime.fromisoformat(session['created_at'])
#         now = datetime.now()
#         week_start = now - datetime.timedelta(days=now.weekday())
#         return created >= week_start
#     except:
#         return False




# # app/screens/session_selector.py
# from nicegui import ui
# from datetime import datetime

# def session_selector(ctx):
#     """Session selector with modern design."""
    
#     # Custom styles
#     ui.add_head_html('''
#     <style>
#     .session-card {
#         background: white;
#         border-radius: 12px;
#         transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
#         border: 1px solid #e5e7eb;
#         min-height: 120px;
#     }
#     .session-card:hover {
#         transform: translateY(-2px);
#         box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
#         border-color: rgba(99, 102, 241, 0.2);
#     }
#     .content-container {
#         max-width: 1400px;
#         margin: 0 auto;
#         padding: 0 1.5rem;
#     }
#     .stat-card {
#         background: white;
#         border-radius: 12px;
#         padding: 1.5rem;
#         border: 1px solid #e5e7eb;
#         min-height: 100px;
#     }
#     .filter-chip-active {
#         background: #4f46e5 !important;
#         color: white !important;
#     }
#     </style>
#     ''')
    
#     # Header
#     with ui.header().classes('bg-white shadow-sm border-b'):
#         with ui.row().classes('content-container w-full items-center justify-between'):
#             with ui.row().classes('items-center gap-3'):
#                 ui.button(icon='arrow_back', on_click=lambda: ui.navigate.to('/')).props('flat round')
#                 ui.icon('folder_open').classes('text-2xl text-indigo-600')
#                 ui.label('Analysis Sessions').classes('text-xl font-bold text-gray-900')
            
#             with ui.row().classes('gap-2'):
#                 def create_new_session():
#                     session_id = ctx.session_service.create_session(
#                         session_type='single',
#                         name=f'Analysis {datetime.now().strftime("%H:%M")}'
#                     )
#                     ui.navigate.to(f'/corrosion/lml/session/{session_id}/grid')
                
#                 ui.button('New Session', icon='add_circle', 
#                     on_click=create_new_session
#                 ).props('unelevated').classes('bg-indigo-600')
    
#     # Main content - gray background full width
#     with ui.column().classes('w-full min-h-screen bg-gray-50'):
#         # Content wrapper without padding on container
#         with ui.element('div').classes('w-full py-8'):
            
#             # Stats bar - add content-container here
#             with ui.element('div').classes('content-container mb-6'):
#                 with ui.row().classes('gap-4'):
#                     sessions = ctx.session_service.get_recent(limit=100)
                    
#                     stats = [
#                         ('Total Sessions', len(sessions), 'folder', 'text-blue-600'),
#                         ('With Results', len([s for s in sessions if s.get('current_results')]), 'check_circle', 'text-green-600'),
#                         ('From Batch', len([s for s in sessions if s.get('source_batch_item_id')]), 'batch_prediction', 'text-purple-600'),
#                         ('This Week', len([s for s in sessions if _is_this_week(s)]), 'schedule', 'text-orange-600')
#                     ]
                    
#                     for label, count, icon, color in stats:
#                         with ui.element('div').classes('stat-card flex-1'):
#                             with ui.row().classes('items-center justify-between h-full'):
#                                 with ui.column().classes('gap-1'):
#                                     ui.label(str(count)).classes('text-2xl font-bold text-gray-900')
#                                     ui.label(label).classes('text-sm text-gray-600')
#                                 ui.icon(icon).classes(f'text-3xl {color} opacity-80')
            
#             # Filter and Search Bar - add content-container
#             with ui.element('div').classes('content-container mb-6'):
#                 filter_container = ui.card().classes('w-full p-4')
                
#             # Sessions container - add content-container
#             with ui.element('div').classes('content-container'):
#                 session_container = ui.column().classes('w-full gap-4')
            
#             # Create filter UI with proper state management
#             current_filter = {'value': 'All', 'search': ''}
            
#             with filter_container:
#                 with ui.row().classes('items-center justify-between gap-4'):
#                     # Filter chips container
#                     filter_row = ui.row().classes('gap-2 items-center')
#                     with filter_row:
#                         ui.label('Filter:').classes('text-sm font-medium text-gray-700')
                        
#                     # Search
#                     search_input = ui.input(placeholder='Search sessions...').props('outlined dense').classes('w-64')
#                     search_input.props('prepend-icon=search')
            
#             def create_filter_chips():
#                 """Create filter chips with proper state."""
#                 filter_row.clear()
#                 with filter_row:
#                     ui.label('Filter:').classes('text-sm font-medium text-gray-700')
                    
#                     for filter_option in ['All', 'Regular', 'From Batch', 'With Results']:
#                         is_active = current_filter['value'] == filter_option
                        
#                         if is_active:
#                             chip = ui.chip(filter_option, icon='check').props('color=indigo')
#                         else:
#                             chip = ui.chip(filter_option).props('outline')
                        
#                         chip.classes('cursor-pointer')
#                         chip.on('click', lambda opt=filter_option: update_filter(opt))
            
#             def update_filter(value):
#                 current_filter['value'] = value
#                 create_filter_chips()
#                 refresh_sessions()
            
#             def update_search():
#                 current_filter['search'] = search_input.value
#                 refresh_sessions()
            
#             search_input.on('change', update_search)
            
#             def refresh_sessions():
#                 session_container.clear()
                
#                 # Get all sessions
#                 all_sessions = ctx.session_service.get_recent(limit=100)
                
#                 # Apply filters
#                 filtered = all_sessions
                
#                 if current_filter['value'] == 'Regular':
#                     filtered = [s for s in filtered if not s.get('source_batch_item_id')]
#                 elif current_filter['value'] == 'From Batch':
#                     filtered = [s for s in filtered if s.get('source_batch_item_id')]
#                 elif current_filter['value'] == 'With Results':
#                     filtered = [s for s in filtered if s.get('current_results')]
                
#                 # Apply search
#                 if current_filter['search']:
#                     search_term = current_filter['search'].lower()
#                     filtered = [s for s in filtered if search_term in s.get('name', '').lower()]
                
#                 with session_container:
#                     if not filtered:
#                         # Empty state
#                         with ui.column().classes('items-center py-12'):
#                             ui.icon('inbox').classes('text-6xl text-gray-300 mb-4')
#                             ui.label('No sessions found').classes('text-xl text-gray-500 mb-2')
#                             ui.label('Try adjusting your filters or create a new session').classes('text-sm text-gray-400')
#                             ui.button('Create New Session', icon='add', on_click=create_new_session).props('flat').classes('text-indigo-600 mt-4')
#                     else:
#                         # Group by date
#                         grouped = {}
#                         for session in filtered:
#                             created = datetime.fromisoformat(session['created_at'])
#                             date_key = created.strftime('%Y-%m-%d')
#                             if date_key not in grouped:
#                                 grouped[date_key] = []
#                             grouped[date_key].append(session)
                        
#                         # Display grouped sessions
#                         for date_str, day_sessions in sorted(grouped.items(), reverse=True):
#                             # Date header
#                             date_obj = datetime.strptime(date_str, '%Y-%m-%d')
#                             today = datetime.now().date()
                            
#                             if date_obj.date() == today:
#                                 date_label = 'Today'
#                             elif date_obj.date() == (today - datetime.timedelta(days=1)):
#                                 date_label = 'Yesterday'
#                             else:
#                                 date_label = date_obj.strftime('%B %d, %Y')
                            
#                             ui.label(date_label).classes('text-sm font-semibold text-gray-600 mb-2 mt-4')
                            
#                             # Session cards for this date
#                             for session in sorted(day_sessions, key=lambda x: x['created_at'], reverse=True):
#                                 create_session_card(ctx, session)
            
#             def create_session_card(ctx, session):
#                 """Create a standardized session card."""
#                 batch_info = None
#                 if session.get('source_batch_item_id'):
#                     batch_info = ctx.session_service.get_batch_info_for_session(session['id'])
                
#                 with ui.element('div').classes('session-card p-5'):
#                     with ui.row().classes('items-center justify-between h-full'):
#                         # Left side - Session info
#                         with ui.row().classes('items-center gap-4 flex-grow'):
#                             # Status indicator
#                             if session.get('current_results'):
#                                 ui.icon('check_circle').classes('text-3xl text-green-500')
#                             elif session.get('current_inputs'):
#                                 ui.icon('pending').classes('text-3xl text-orange-500')
#                             else:
#                                 ui.icon('circle').classes('text-3xl text-gray-400')
                            
#                             # Session details
#                             with ui.column().classes('gap-1 flex-grow min-w-0'):
#                                 with ui.row().classes('items-center gap-2 flex-wrap'):
#                                     ui.label(session['name']).classes('text-lg font-semibold text-gray-900')
                                    
#                                     # Status badges
#                                     if batch_info:
#                                         ui.chip(f'Batch: {batch_info["batch_name"]}').props('outline color=purple')
                                    
#                                     if session.get('current_results'):
#                                         ui.chip('Calculated').props('outline color=green')
                                
#                                 # Metadata row - standardized with placeholders
#                                 with ui.row().classes('items-center gap-4 text-sm text-gray-600'):
#                                     # Grid info
#                                     grid_text = 'No grid'
#                                     file_text = 'No file'
                                    
#                                     if session.get('dataset_id'):
#                                         try:
#                                             dataset = ctx.datasets.get(session['dataset_id'])
#                                             if dataset and hasattr(dataset, 'df'):
#                                                 rows, cols = dataset.df.shape
#                                                 grid_text = f'{rows}×{cols} grid'
                                                
#                                                 if dataset.source_filename:
#                                                     file_text = dataset.source_filename[:30]
#                                         except:
#                                             pass
                                    
#                                     with ui.row().classes('items-center gap-1'):
#                                         ui.icon('grid_on').classes('text-sm')
#                                         ui.label(grid_text)
                                    
#                                     with ui.row().classes('items-center gap-1'):
#                                         ui.icon('insert_drive_file').classes('text-sm')
#                                         ui.label(file_text)
                                    
#                                     # Time - always present
#                                     created = datetime.fromisoformat(session['created_at'])
#                                     with ui.row().classes('items-center gap-1'):
#                                         ui.icon('schedule').classes('text-sm')
#                                         ui.label(created.strftime('%H:%M'))
                        
#                         # Right side - Actions (fixed width)
#                         with ui.row().classes('gap-2'):
#                             if batch_info and batch_info.get('batch_id'):
#                                 ui.button(icon='batch_prediction').props('flat round').tooltip('Back to Batch').on(
#                                     'click', lambda bid=batch_info['batch_id']: ui.navigate.to(f'/corrosion/lml/batch/{bid}')
#                                 )
                            
#                             ui.button(icon='visibility').props('flat round').tooltip('View').on(
#                                 'click', lambda sid=session['id']: ui.navigate.to(f'/corrosion/lml/session/{sid}/calc')
#                             )
                            
#                             ui.button(icon='delete').props('flat round color=red').tooltip('Delete').on(
#                                 'click', lambda s=session: delete_session_confirm(ctx, s)
#                             )
            
#             def delete_session_confirm(ctx, session):
#                 """Confirm and delete session."""
#                 dialog = ui.dialog()
                
#                 with dialog, ui.card().classes('w-96'):
#                     ui.label('Delete Session').classes('text-xl font-semibold mb-2')
#                     ui.label(f'Are you sure you want to delete "{session["name"]}"?').classes('text-gray-700 mb-1')
#                     ui.label('This action cannot be undone.').classes('text-sm text-red-600 mb-4')
                    
#                     with ui.row().classes('justify-end gap-2'):
#                         ui.button('Cancel', on_click=dialog.close).props('flat')
#                         ui.button('Delete', 
#                             on_click=lambda: [
#                                 ctx.session_service.delete_session(session['id']),
#                                 ui.notify('Session deleted', type='positive'),
#                                 dialog.close(),
#                                 refresh_sessions()
#                             ]
#                         ).props('unelevated').classes('bg-red-600')
                
#                 dialog.open()
            
#             # Initial setup
#             create_filter_chips()
#             refresh_sessions()

# def _is_this_week(session):
#     """Check if session was created this week."""
#     try:
#         created = datetime.fromisoformat(session['created_at'])
#         now = datetime.now()
#         week_start = now - datetime.timedelta(days=now.weekday())
#         return created >= week_start
#     except:
#         return False










































# # app/screens/batch/batch_screen.py
# import asyncio
# from nicegui import ui
# from .state import BatchScreenState
# from .components import (
#     BatchTable, BulkEditPanel, StatsPanel,
#     show_batch_browser, create_new_batch_dialog
# )
# from .utils import run_batch_processing, handle_file_upload
# from app.services.export_service import ExportService
# from datetime import datetime
# import json 

# # class BatchUploadManager:
# #     def __init__(self, ctx, state, components):
# #         self.ctx = ctx
# #         self.state = state
# #         self.components = components
# #         self.pending_files = []
# #         self.process_timer = None
    
# #     def handle_upload(self, e):
# #         """Queue files for processing."""
# #         try:
# #             if e:
# #                 # NiceGUI passes single file with 'content' and 'name' attributes
# #                 self.pending_files.append({
# #                     'name': e.name,
# #                     'content': e.content.read() if hasattr(e.content, 'read') else e.content
# #                 })
                
# #                 # Start/restart processing timer
# #                 self._schedule_processing()
# #         except RuntimeError:
# #             # Client disconnected, but files are queued
# #             pass
# #         except Exception as ex:
# #             print(f"Upload error: {ex}")
    
# #     def _schedule_processing(self):
# #         """Process files after uploads stop."""
# #         if self.process_timer:
# #             self.process_timer.cancel()
        
# #         async def process_batch():
# #             await asyncio.sleep(1.0)  # Wait for more files
            
# #             if self.pending_files and self.state.batch_id:
# #                 # Process all files
# #                 files_to_add = [(f['name'], f['content']) for f in self.pending_files]
                
# #                 try:
# #                     item_ids = self.ctx.batch_service.add_files_to_batch(
# #                         self.state.batch_id, 
# #                         files_to_add
# #                     )
                    
# #                     # Clear queue
# #                     self.pending_files.clear()
                    
# #                     # Try to refresh UI if client still exists
# #                     try:
# #                         self.components['stats'].refresh()
# #                         self.components['table'].refresh()
# #                         self.components['bulk_edit'].refresh()
# #                         ui.notify(f'Added {len(files_to_add)} files', type='positive')
# #                     except:
# #                         pass  # Client gone, but files were processed
                        
# #                 except Exception as e:
# #                     print(f"Batch processing error: {e}")
        
# #         self.process_timer = asyncio.create_task(process_batch())

# class BatchUploadManager:
#     def __init__(self, ctx, state, components):
#         self.ctx = ctx
#         self.state = state
#         self.components = components
#         self.pending_files = []
#         self.process_timer = None
    
#     def handle_upload(self, e):
#         """Queue files for processing."""
#         try:
#             if e:
#                 # NiceGUI passes single file with 'content' and 'name' attributes
#                 self.pending_files.append({
#                     'name': e.name,
#                     'content': e.content.read() if hasattr(e.content, 'read') else e.content
#                 })
                
#                 # Show immediate feedback
#                 ui.notify(f'Uploading {e.name}...', type='info', timeout=1)
                
#                 # Start/restart processing timer
#                 self._schedule_processing()
#         except Exception as ex:
#             print(f"Upload error: {ex}")
#             ui.notify(f'Upload failed: {str(ex)}', type='negative')
    
#     def _schedule_processing(self):
#         """Process files after uploads stop."""
#         if self.process_timer:
#             self.process_timer.cancel()
        
#         async def process_batch():
#             await asyncio.sleep(0.5)  # Reduced wait time
            
#             if self.pending_files and self.state.batch_id:
#                 files_to_add = [(f['name'], f['content']) for f in self.pending_files]
                
#                 try:
#                     # Process files
#                     item_ids = self.ctx.batch_service.add_files_to_batch(
#                         self.state.batch_id, 
#                         files_to_add
#                     )
                    
#                     # Get file count before clearing
#                     file_count = len(self.pending_files)
                    
#                     # Clear queue
#                     self.pending_files.clear()
                    
#                     # Refresh UI components
#                     try:
#                         self.components['stats'].refresh()
#                         self.components['table'].refresh()
#                         self.components['bulk_edit'].refresh()
#                     except:
#                         pass  # Client might be gone
                    
#                     # Show success notification - this should work if UI context is still valid
#                     ui.notify(
#                         f'Successfully added {file_count} file{"s" if file_count > 1 else ""}', 
#                         type='positive',
#                         position='top',
#                         close_button=True
#                     )
                        
#                 except Exception as e:
#                     print(f"Batch processing error: {e}")
#                     # Try to show error notification
#                     try:
#                         ui.notify(f'Failed to add files: {str(e)}', type='negative')
#                     except:
#                         pass
        
#         self.process_timer = asyncio.create_task(process_batch())

# def batch_screen(ctx, batch_id=None):
#     """Main batch processing screen - organized and optimized."""
    
#     # Add styles
#     ui.add_head_html('''
#     <style>
#     .batch-container {
#         max-width: 1400px;
#         margin: 0 auto;
#     }

#     @keyframes fadeIn {
#     from { opacity: 0; transform: translateY(-10px); }
#     to { opacity: 1; transform: translateY(0); }
#     }
#     @keyframes fadeOut {
#         from { opacity: 1; transform: translateY(0); }
#         to { opacity: 0; transform: translateY(-10px); }
#     }
#     .animate-in { animation: fadeIn 0.3s ease-out; }
#     .animate-out { animation: fadeOut 0.3s ease-out; }
#     .fade-in { animation: fadeIn 0.3s ease-out; }
#     .fade-out { animation: fadeOut 0.3s ease-out; }
                        
#     </style>
#     ''')
    
#     # Initialize or update state
#     if not hasattr(batch_screen, 'state'):
#         batch_screen.state = BatchScreenState()
    
#     if batch_id != batch_screen.state.batch_id:
#         batch_screen.state.reset(batch_id)
    
#     # Load batch data
#     batch = None
#     if batch_screen.state.batch_id:
#         batch = ctx.batch_service.get_batch_session(batch_screen.state.batch_id)
    
#     # Create component references
#     components = {}
    
#     # Build UI
#     create_header(ctx, batch)
    
#     # Main content area
#     with ui.column().classes('w-full min-h-screen bg-gray-50'):
#         with ui.element('div').classes('batch-container py-6 px-4'):
            
#             # Check for empty state
#             if not batch_screen.state.batch_id:
#                 show_empty_state(ctx)
#                 return
            
#             # Stats panel
#             stats_container = ui.row().classes('gap-4 mb-6 w-full')
#             components['stats'] = StatsPanel(ctx, batch_screen.state, stats_container)
#             components['stats'].refresh()
            
#             # Main table card
#             with ui.card().classes('w-full mb-6 p-4'):
#                 with ui.row().classes('items-center justify-between mb-4'):
#                     ui.label('Batch Files').classes('text-lg font-semibold text-gray-900')
                    
#                     with ui.row().classes('gap-3 items-center'):
#                         # Select all button
#                         select_all_btn = ui.button('Select All', icon='check_box').props('flat')
#                         clear_selection_btn = ui.button('Clear', icon='check_box_outline_blank').props('flat')
                        
#                         # Refresh button
#                         ui.button(icon='refresh').props('flat round').on(
#                             'click', lambda: refresh_all(components)
#                         ).tooltip('Refresh')
                        
#                         # View toggle
#                         toggle = ui.toggle(
#                             ['inputs', 'results'], 
#                             value=batch_screen.state.view_mode
#                         ).props('dense')
                
#                 # Table container
#                 table_container = ui.element('div')
            
#             # Bulk edit panel
#             bulk_edit_container = ui.element('div').classes('mb-6')
#             components['bulk_edit'] = BulkEditPanel(ctx, batch_screen.state, bulk_edit_container)
            
#             # Initialize table
#             components['table'] = BatchTable(ctx, batch_screen.state, table_container)
#             components['table'].on_data_change = lambda: refresh_all(components)
#             # Setup event handlers
#             setup_event_handlers(ctx, batch_screen.state, components, toggle, select_all_btn, clear_selection_btn)
            
#             # Initial refresh
#             refresh_all(components)
            
#             # Processing controls
#             create_control_panels(ctx, batch_screen.state, components)
            
#             # Smart refresh timer - only when processing
#             setup_smart_refresh(ctx, batch_screen.state, components)

# def create_header(ctx, batch):
#     """Create header section."""
#     with ui.header().classes('bg-white shadow-sm border-b'):
#         with ui.row().classes('w-full items-center justify-between px-6'):
#             with ui.row().classes('items-center gap-3'):
#                 ui.button(icon='arrow_back', on_click=lambda: ui.navigate.to('/')).props('flat round')
#                 ui.icon('batch_prediction').classes('text-2xl text-indigo-600')
#                 ui.label('Batch Processing').classes('text-xl font-bold text-gray-900')
#                 if batch:
#                     ui.label(f'- {batch["name"]}').classes('text-xl text-indigo-600')
            
#             with ui.row().classes('gap-2'):
#                 # ui.button('Browse', icon='folder_open',
#                 #     on_click=lambda: show_batch_browser(
#                 #         ctx, 
#                 #         lambda bid: ui.navigate.to(f'/corrosion/lml/batch/{bid}')
#                 #     )
#                 # ).props('flat')
#                 ui.button('Browse', icon='folder_open',
#                     on_click=lambda: show_batch_browser(
#                         ctx, 
#                         lambda bid: ui.navigate.to(f'/corrosion/lml/batch/{bid}'),
#                         current_batch_id=batch_screen.state.batch_id  # Pass current batch
#                     )
#                 ).props('flat')
                
#                 ui.button('New Batch', icon='add_circle',
#                     on_click=lambda: create_new_batch_dialog(
#                         ctx,
#                         lambda bid: ui.navigate.to(f'/corrosion/lml/batch/{bid}')
#                     )
#                 ).props('unelevated').classes('bg-indigo-600')

# def show_empty_state(ctx):
#     """Show empty state when no batch selected."""
#     with ui.column().classes('items-center justify-center py-24'):
#         ui.icon('batch_prediction').classes('text-6xl text-gray-300 mb-4')
#         ui.label('No Batch Session Active').classes('text-2xl text-gray-600 mb-2')
#         ui.label('Create a new batch or browse existing ones').classes('text-gray-500 mb-6')
        
#         with ui.row().classes('gap-3'):
#             ui.button('Create New Batch', icon='add',
#                 on_click=lambda: create_new_batch_dialog(
#                     ctx,
#                     lambda bid: ui.navigate.to(f'/corrosion/lml/batch/{bid}')
#                 )
#             ).props('unelevated').classes('bg-indigo-600')
            
#             ui.button('Browse Existing', icon='folder_open',
#                 on_click=lambda: show_batch_browser(
#                     ctx,
#                     lambda bid: ui.navigate.to(f'/corrosion/lml/batch/{bid}')
#                 )
#             ).props('outline')

# # def setup_event_handlers(ctx, state, components, toggle):
# #     """Setup all event handlers."""
    
# #     def on_view_change(e):
# #         # Extract value from toggle event
# #         if isinstance(e.args, list) and len(e.args) > 1:
# #             value = e.args[1]['label']
# #         else:
# #             value = e.args
        
# #         state.view_mode = value
# #         components['table'].refresh(on_selection_change=on_selection_change)
    
# #     def on_selection_change(item_id):
# #         # Toggle selection without refreshing table
# #         state.toggle_selection(item_id)
# #         components['bulk_edit'].refresh()
    
# #     toggle.on('update:model-value', on_view_change)
    
# #     # Set initial table handlers
# #     components['table'].refresh(on_selection_change=on_selection_change)
# def setup_event_handlers(ctx, state, components, toggle, select_all_btn, clear_selection_btn):
#     """Setup all event handlers with proper initialization."""
    
#     def on_view_change(e):
#         # Extract value from toggle event
#         if isinstance(e.args, list) and len(e.args) > 1:
#             value = e.args[1]['label']
#         else:
#             value = e.args
        
#         state.view_mode = value
#         components['table'].refresh(on_selection_change=on_selection_change)
    
#     def on_selection_change(item_id):
#         # Toggle selection
#         state.toggle_selection(item_id)
#         # Always refresh bulk edit panel
#         components['bulk_edit'].refresh()
    
#     # Select all/clear functions now have access to on_selection_change
#     def select_all():
#         batch = ctx.batch_service.get_batch_session(state.batch_id)
#         if batch:
#             items = batch.get('items', [])
#             state.selected_items = {item['id'] for item in items}
#             components['table'].refresh(on_selection_change=on_selection_change)
#             components['bulk_edit'].refresh()

#     def clear_selection():
#         state.selected_items.clear()
#         components['table'].refresh(on_selection_change=on_selection_change)
#         components['bulk_edit'].refresh()
    
#     # Bind button handlers
#     select_all_btn.on('click', select_all)
#     clear_selection_btn.on('click', clear_selection)
    
#     # Store refresh callback in state for bulk edit to use
#     state.refresh_callback = lambda: refresh_all(components)
    
#     # Bind toggle handler
#     toggle.on('update:model-value', on_view_change)
    
#     # Initial table setup with selection handler
#     components['table'].refresh(on_selection_change=on_selection_change)
    
#     # Initial bulk edit refresh to ensure it's ready
#     components['bulk_edit'].refresh()

# def create_control_panels(ctx, state, components):
#     """Create upload and processing control panels."""
    
#     # Track uploads to refresh only after all complete
#     # upload_counter = {'count': 0, 'timer': None}
    
#     # def handle_upload_with_refresh(e):
#     #     """Handle upload and refresh after batch completes."""
#     #     upload_counter['count'] += 1
        
#     #     # Upload the file
#     #     success = handle_file_upload(ctx, state, e)
        
#     #     # Cancel previous timer if exists
#     #     if upload_counter['timer']:
#     #         upload_counter['timer'].cancel()
        
#     #     # Set new timer to refresh after uploads stop coming
#     #     async def delayed_refresh():
#     #         await asyncio.sleep(1.0)  # Wait 1 second after last upload
#     #         upload_counter['count'] = 0
#     #         refresh_all(components)
        
#     #     upload_counter['timer'] = asyncio.create_task(delayed_refresh())
#     upload_manager = BatchUploadManager(ctx, state, components)
    
#     with ui.row().classes('gap-4 w-full'):
#         # Export section
#         with ui.card().classes('flex-1 p-4'):
#             ui.label('Export Results').classes('font-semibold mb-3')
            
#             def export_to_excel():
#                 if not state.batch_id:
#                     ui.notify('No batch session', type='warning')
#                     return
                
#                 try:
#                     # DEBUG: Check what's actually in the results
#                     batch = ctx.batch_service.get_batch_session(state.batch_id)
#                     print("\n=== DEBUG BATCH EXPORT ===")
#                     print(f"Batch has {len(batch.get('items', []))} items")
                    
#                     # Check first complete item
#                     for item in batch.get('items', []):
#                         if item.get('status') == 'complete':
#                             print(f"\nItem: {item['filename']}")
#                             print(f"Status: {item['status']}")
                            
#                             # Check results_summary
#                             if item.get('results_summary'):
#                                 print(f"Results summary type: {type(item['results_summary'])}")
#                                 if isinstance(item['results_summary'], str):
#                                     # It might be JSON string
#                                     try:
#                                         summary = json.loads(item['results_summary'])
#                                         print(f"Parsed JSON keys: {summary.keys()}")
#                                         print(f"Sample values: {json.dumps(summary, indent=2)[:500]}")
#                                     except:
#                                         print(f"Results summary string: {item['results_summary'][:200]}")
#                                 elif isinstance(item['results_summary'], dict):
#                                     print(f"Results summary keys: {item['results_summary'].keys()}")
#                                     print(f"Results summary: {json.dumps(item['results_summary'], indent=2)}")
#                             else:
#                                 print("No results_summary found!")
#                             break
#                     print("=== END DEBUG ===\n")
                    
#                     # Now do the actual export
#                     from app.services.export_service import ExportService
#                     export_service = ExportService(ctx.batch_service)
                    
#                     from datetime import datetime
#                     from pathlib import Path
                    
#                     downloads = Path.home() / 'Downloads'
#                     output_path = export_service.export_batch_to_excel(
#                         state.batch_id,
#                         downloads / f"batch_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
#                     )
                    
#                     ui.notify(f'Exported to {output_path.name}', type='positive')
                    
#                     # Open file location (Windows)
#                     import os
#                     os.startfile(output_path.parent)
                    
#                 except Exception as e:
#                     print(f"Export error: {e}")
#                     import traceback
#                     traceback.print_exc()
#                     ui.notify(f'Export failed: {str(e)}', type='negative')
            
#             ui.button('Export to Excel', icon='download',
#                 on_click=export_to_excel
#             ).props('unelevated').classes('w-full bg-green-600')
            
#             # Export options
#             with ui.column().classes('gap-2 mt-3'):
#                 export_complete_only = ui.checkbox('Complete files only', value=True)
#                 include_details = ui.checkbox('Include detailed results', value=False)

#         # Upload section
#         with ui.card().classes('flex-1 p-4'):
#             ui.label('Add Files').classes('font-semibold mb-3')
            
#             # ui.upload(
#             #     on_upload=handle_upload_with_refresh,
#             #     multiple=True,
#             #     auto_upload=True
#             # ).props('accept=".xlsx,.xls,.csv"').classes('w-full')
#             ui.upload(
#                 on_upload=upload_manager.handle_upload,  # Use manager's handler
#                 multiple=True,
#                 auto_upload=True
#             ).props('accept=".xlsx,.xls,.csv"').classes('w-full')

#         # Processing section
#         with ui.card().classes('flex-1 p-4'):
#             ui.label('Processing Settings').classes('font-semibold mb-3')
            
#             workers_slider = ui.slider(
#                 min=1, max=8, value=8, step=1
#             ).props('label-always')
#             ui.label('Parallel Workers').classes('text-sm text-gray-600 mb-3')
            
#             # async def run_processing():
#             #     if not state.batch_id:
#             #         ui.notify('No batch session', type='warning')
#             #         return
                
#             #     results = await run_batch_processing(
#             #         ctx, state, workers_slider.value
#             #     )
#             #     refresh_all(components)
            
#             # ui.button('Run All Pending', icon='play_arrow',
#             #     on_click=run_processing
#             # ).props('unelevated').classes('w-full bg-green-600')

#             async def run_all_pending():
#                 if not state.batch_id:
#                     ui.notify('No batch session', type='warning')
#                     return
                
#                 results = await run_batch_processing(
#                     ctx, state, workers_slider.value
#                 )
#                 refresh_all(components)
            
#             async def run_selected():
#                 if not state.selected_items:
#                     ui.notify('No files selected', type='warning')
#                     return
                
#                 # Mark selected items as pending
#                 for item_id in state.selected_items:
#                     ctx.batch_service.update_item_status(state.batch_id, item_id, 'pending')
                
#                 # Run processing
#                 results = await run_batch_processing(
#                     ctx, state, workers_slider.value
#                 )
                
#                 # Clear selection after processing
#                 state.selected_items.clear()
#                 refresh_all(components)
            
#             with ui.row().classes('gap-2 w-full'):
#                 ui.button('Run All Pending', icon='play_arrow',
#                     on_click=run_all_pending
#                 ).props('unelevated').classes('w-full bg-green-600')
                
#                 ui.button('Run Selected', icon='play_circle_outline',
#                     on_click=run_selected
#                 ).props('unelevated').classes('w-full bg-blue-600')


# def refresh_all(components):
#     """Refresh all components safely."""
#     try:
#         components['stats'].refresh()
#         components['table'].refresh()
#         components['bulk_edit'].refresh()
#     except RuntimeError:
#         pass  # Ignore client deleted errors

# def setup_smart_refresh(ctx, state, components):
#     """Only refresh during active processing."""
    
#     def check_and_refresh():
#         try:
#             batch = ctx.batch_service.get_batch_session(state.batch_id)
#             if batch:
#                 items = batch.get('items', [])
#                 # Only refresh if actively processing
#                 if any(i['status'] == 'processing' for i in items):
#                     refresh_all(components)
#         except RuntimeError:
#             pass  # Ignore client errors
    
#     # Check every 3 seconds only for processing status
#     ui.timer(3.0, check_and_refresh)





























































































# # app/screens/batch/batch_screen.py
# import asyncio
# from nicegui import ui, context
# from .state import BatchScreenState
# from .components import (
#     BatchTable, BulkEditPanel, StatsPanel,
#     show_batch_browser, create_new_batch_dialog
# )
# from .utils import run_batch_processing, handle_file_upload
# from app.services.export_service import ExportService
# from datetime import datetime
# import json 
# import traceback
# import numpy as np

# class BatchUploadManager:
#     """Simplified upload manager that processes files immediately."""
    
#     def __init__(self, ctx, state, components):
#         self.ctx = ctx
#         self.state = state
#         self.components = components
#         # self.upload_queue = asyncio.Queue()
#         # self.processing = False
#         # # Start background processor
#         # asyncio.create_task(self._process_uploads())
#         self.active_uploads = set()  # Track in-progress uploads
#         self.failed_uploads = []     # Track failures for retry
#         self.db_semaphore = asyncio.Semaphore(5)
#         self.locked_batch_id = None
#         self.upload_lock = asyncio.Lock()

#     async def _process_uploads(self):
#         """Background task to process uploads sequentially."""
#         while True:
#             try:
#                 # Wait for next upload
#                 file_data = await self.upload_queue.get()
                
#                 if file_data and self.state.batch_id:
#                     await self._add_single_file(file_data)
                    
#             except Exception as e:
#                 print(f"Upload processor error: {e}")
#                 traceback.print_exc()
    
#     async def _add_single_file(self, file_data):
#         """Add a single file to the batch."""
#         try:
#             filename = file_data['name']
#             content = file_data['content']
            
#             # Log what we're adding
#             print(f"Adding file: {filename}, content size: {len(content) if content else 0} bytes")
            
#             # Add single file - NOT as a list
#             try:
#                 # Try adding as a single file first
#                 item_id = self.ctx.batch_service.add_file_to_batch(
#                     self.state.batch_id, 
#                     filename,
#                     content
#                 )
#                 print(f"Successfully added {filename} with ID: {item_id}")
#             except AttributeError:
#                 # Fallback to list method if single method doesn't exist
#                 item_ids = self.ctx.batch_service.add_files_to_batch(
#                     self.state.batch_id, 
#                     [(filename, content)]  # Single item list
#                 )
#                 print(f"Successfully added {filename} with IDs: {item_ids}")
            
#             # Refresh UI - wrapped in try/except for disconnected clients
#             try:
#                 await asyncio.sleep(0.1)  # Small delay for UI update
#                 self.components['stats'].refresh()
#                 self.components['table'].refresh()
#                 self.components['bulk_edit'].refresh()
#                 ui.notify(f'Added {filename}', type='positive', timeout=2)
#             except RuntimeError:
#                 pass  # Client disconnected
                
#         except Exception as e:
#             error_msg = f"Failed to add {file_data.get('name', 'file')}: {str(e)}"
#             print(error_msg)
#             traceback.print_exc()
            
#             # Try to show error in UI
#             try:
#                 ui.notify(error_msg, type='negative', timeout=5)
#             except:
#                 pass
    
#     # def handle_upload(self, e):
#     #     """Queue file for processing."""
#     #     try:
#     #         if not e:
#     #             return
                
#     #         if not self.state.batch_id:
#     #             ui.notify('No batch session active', type='warning')
#     #             return
            
#     #         # Read content immediately
#     #         if hasattr(e.content, 'read'):
#     #             content = e.content.read()
#     #         else:
#     #             content = e.content
            
#     #         # Validate content
#     #         if not content:
#     #             ui.notify(f'Empty file: {e.name}', type='warning')
#     #             return
            
#     #         # Queue for processing
#     #         file_data = {
#     #             'name': e.name,
#     #             'content': content
#     #         }
            
#     #         # Add to queue (non-blocking)
#     #         asyncio.create_task(self.upload_queue.put(file_data))
            
#     #         # Immediate feedback
#     #         ui.notify(f'Processing {e.name}...', type='info', timeout=1)
            
#     #     except Exception as ex:
#     #         error_msg = f"Upload error for {e.name if e else 'file'}: {str(ex)}"
#     #         print(error_msg)
#     #         traceback.print_exc()
#     #         ui.notify(error_msg, type='negative')

#     def handle_upload(self, e):
#         """Handle upload immediately - with batch ID validation."""
#         try:
#             if not e:
#                 return
            
#             # ✅ CRITICAL: Lock batch ID on first upload
#             if self.locked_batch_id is None:
#                 self.locked_batch_id = self.state.batch_id
#                 print(f"🔒 LOCKED batch ID: {self.locked_batch_id}")
            
#             # ✅ Validate we're still on the same batch
#             if self.state.batch_id != self.locked_batch_id:
#                 print(f"! WARNING: Batch ID changed from {self.locked_batch_id} to {self.state.batch_id}")
#                 ui.notify(
#                     f'Batch changed during upload! Files may go to wrong batch.',
#                     type='warning',
#                     timeout=5000
#                 )
#                 # Use the locked batch ID
#                 target_batch_id = self.locked_batch_id
#             else:
#                 target_batch_id = self.locked_batch_id
            
#             # Read content immediately
#             try:
#                 content = e.content.read() if hasattr(e.content, 'read') else e.content
#             except Exception as read_error:
#                 print(f"Failed to read file {e.name}: {read_error}")
#                 return
            
#             filename = e.name
            
#             if not content:
#                 print(f"Empty file skipped: {filename}")
#                 return
            
#             upload_id = f"{filename}_{id(content)}"
#             if upload_id in self.active_uploads:
#                 return
            
#             self.active_uploads.add(upload_id)
            
#             # ✅ Pass the LOCKED batch ID to background task
#             asyncio.create_task(
#                 self._process_file_background(filename, content, upload_id, target_batch_id)
#             )
            
#             print(f"OK Queued for processing: {filename} -> batch {target_batch_id}")
            
#         except Exception as ex:
#             print(f"Upload handler error for {e.name if e else 'unknown'}: {ex}")
#             traceback.print_exc()
    
#     def handle_upload_from_staged(self, file_data: dict):
#         """Handle upload from staged file data (no NiceGUI event object)."""
#         try:
#             # Lock batch on first upload
#             if self.locked_batch_id is None:
#                 self.locked_batch_id = self.state.batch_id
#                 print(f"🔒 LOCKED batch ID: {self.locked_batch_id}")
            
#             filename = file_data['name']
#             content = file_data['content']
            
#             if not content:
#                 print(f"Empty file skipped: {filename}")
#                 return
            
#             upload_id = f"{filename}_{id(content)}"
#             if upload_id in self.active_uploads:
#                 return
            
#             self.active_uploads.add(upload_id)
            
#             # Process in background
#             asyncio.create_task(
#                 self._process_file_background(filename, content, upload_id, self.locked_batch_id)
#             )
            
#             print(f"OK Queued for processing: {filename} -> batch {self.locked_batch_id}")
            
#         except Exception as ex:
#             print(f"Upload handler error for {file_data.get('name', 'unknown')}: {ex}")
#             traceback.print_exc()

#     async def _process_file_background(self, filename: str, content: bytes, upload_id: str, batch_id: str):
#         """
#         Process file with EXPLICIT batch_id parameter.
#         This prevents using wrong batch if state changes.
#         """
#         max_retries = 3
#         retry_delay = 1.0
        
#         # ✅ Validate batch still exists
#         batch = self.ctx.batch_service.get_batch_session(batch_id)
#         if not batch:
#             print(f"❌ ERROR: Batch {batch_id} not found! Cannot add {filename}")
#             ui.notify(f'Batch {batch_id} not found - cannot add {filename}', type='negative')
#             self.active_uploads.discard(upload_id)
#             return
        
#         print(f"Processing {filename} for batch {batch_id} (name: {batch.get('name', 'unknown')})")
        
#         for attempt in range(max_retries):
#             try:
#                 print(f"Processing {filename} (attempt {attempt + 1}/{max_retries}) -> batch {batch_id}")
                
#                 async with self.db_semaphore:
#                     # ✅ Use explicit batch_id, not self.state.batch_id
#                     item_ids = await asyncio.to_thread(
#                         self._add_file_sync,
#                         batch_id,  # ✅ Pass locked batch_id
#                         filename,
#                         content
#                     )
                
#                 if item_ids and len(item_ids) > 0:
#                     print(f"OK Successfully added {filename} with ID: {item_ids[0]} to batch {batch_id}")
                    
#                     # Only refresh if still on same batch
#                     try:
#                         if self.state.batch_id == batch_id:
#                             self.components['stats'].refresh()
#                             self.components['table'].refresh()
#                             self.components['bulk_edit'].refresh()
#                             ui.notify(f'OK {filename}', type='positive', timeout=1)
#                         else:
#                             print(f"! Skipping UI refresh - user switched batches")
#                     except RuntimeError:
#                         print(f"Note: UI refresh failed for {filename} but file was added")
                    
#                     self.active_uploads.discard(upload_id)
                    
#                     # ✅ Unlock when all uploads complete
#                     if len(self.active_uploads) == 0:
#                         print(f"🔓 UNLOCKED batch ID (all uploads complete)")
#                         self.locked_batch_id = None
                    
#                     return
#                 else:
#                     raise Exception("add_files_to_batch returned empty list")
                
#             except Exception as e:
#                 error_msg = str(e)
#                 print(f"Attempt {attempt + 1} failed for {filename}: {error_msg}")
                
#                 if attempt < max_retries - 1:
#                     if "FOREIGN KEY" in error_msg:
#                         await asyncio.sleep(3.0)
#                     else:
#                         await asyncio.sleep(retry_delay * (2 ** attempt))
#                 else:
#                     print(f"❌ FAILED after {max_retries} attempts: {filename}")
#                     self.failed_uploads.append({
#                         'filename': filename,
#                         'error': error_msg,
#                         'content': content,
#                         'batch_id': batch_id  # ✅ Store which batch this should go to
#                     })
                    
#                     try:
#                         ui.notify(f'Failed: {filename}', type='negative', timeout=5)
#                     except:
#                         pass
        
#         self.active_uploads.discard(upload_id)
        
#         # ✅ Unlock when all uploads complete
#         if len(self.active_uploads) == 0:
#             print(f"🔓 UNLOCKED batch ID (all uploads complete)")
#             self.locked_batch_id = None
    
#     def _add_file_sync(self, batch_id: str, filename: str, content: bytes) -> list:
#         """
#         Synchronous file addition with EXPLICIT batch_id.
#         """
#         try:
#             # ✅ Double-check batch exists before adding
#             batch = self.ctx.batch_service.get_batch_session(batch_id)
#             if not batch:
#                 raise ValueError(f"Batch {batch_id} does not exist!")
            
#             result = self.ctx.batch_service.add_files_to_batch(
#                 batch_id,  # ✅ Use explicit parameter
#                 [(filename, content)]
#             )
            
#             return result if result else []
                
#         except Exception as e:
#             print(f"_add_file_sync error for {filename} -> batch {batch_id}: {e}")
#             traceback.print_exc()
#             raise
    
#     def get_status(self):
#         """Get current upload status."""
#         return {
#             'active': len(self.active_uploads),
#             'failed': len(self.failed_uploads),
#             'locked_batch_id': self.locked_batch_id  # ✅ Expose locked batch
#         }
    
#     async def retry_failed(self, client):
#         """Retry all failed uploads to their original batch."""
#         if not self.failed_uploads:
#             try:
#                 with client:
#                     ui.notify('No failed uploads to retry', type='info')
#             except:
#                 pass
#             return
        
#         failed_copy = self.failed_uploads.copy()
#         self.failed_uploads.clear()
        
#         try:
#             with client:
#                 ui.notify(f'Retrying {len(failed_copy)} failed uploads...', type='info')
#         except:
#             pass
        
#         for item in failed_copy:
#             upload_id = f"{item['filename']}_retry"
#             self.active_uploads.add(upload_id)
            
#             # ✅ Use the original batch_id from failed upload
#             original_batch_id = item.get('batch_id', self.state.batch_id)
            
#             asyncio.create_task(
#                 self._process_file_background(
#                     item['filename'],
#                     item['content'],
#                     upload_id,
#                     original_batch_id  # ✅ Retry to correct batch
#                 )
#             )

# def batch_screen(ctx, batch_id=None):
#     """Main batch processing screen - organized and optimized."""
    
#     # Add styles
#     ui.add_head_html('''
#     <style>
#     .batch-container {
#         # max-width: 1600px;
#         min-width: 1330px;
#         margin: 0 auto;
#     }

#     @keyframes fadeIn {
#     from { opacity: 0; transform: translateY(-10px); }
#     to { opacity: 1; transform: translateY(0); }
#     }
#     @keyframes fadeOut {
#         from { opacity: 1; transform: translateY(0); }
#         to { opacity: 0; transform: translateY(-10px); }
#     }
#     .animate-in { animation: fadeIn 0.3s ease-out; }
#     .animate-out { animation: fadeOut 0.3s ease-out; }
#     .fade-in { animation: fadeIn 0.3s ease-out; }
#     .fade-out { animation: fadeOut 0.3s ease-out; }
                        
#     </style>
#     ''')
    
#     ui.add_head_html("""
#         <script src="https://unpkg.com/gsap@3.12.5/dist/gsap.min.js"></script>
#         <script src="https://unpkg.com/gsap@3.12.5/dist/Draggable.min.js"></script>
#     """)

#     ui.add_body_html("""
#         <script>
#             function initDraggableClass() {
#                 Draggable.create(".draggable", {
#                     type: "x,y",
#                     dragClickables: false,
#                     allowEventDefault: true,
#                     bounds: "body"
#                 });
#             };
#             window.addEventListener("DOMContentLoaded", (event) => {
#                 gsap.registerPlugin(Draggable);
#                 initDraggableClass();
#             });
#         </script>
#     """)

#     # Initialize or update state
#     if not hasattr(batch_screen, 'state'):
#         batch_screen.state = BatchScreenState()
    
#     if batch_id != batch_screen.state.batch_id:
#         batch_screen.state.reset(batch_id)
    
#     # Load batch data
#     batch = None
#     if batch_screen.state.batch_id:
#         batch = ctx.batch_service.get_batch_session(batch_screen.state.batch_id)
    
#     # Create component references
#     components = {}
    
#     def auto_calculate_corrosion_rates():
#         """Auto-calculate corrosion rates for selected files."""
#         if not batch_screen.state.selected_items:  # <- Fixed: batch_screen.state
#             ui.notify('Please select files first', type='warning')
#             return
        
#         batch = ctx.batch_service.get_batch_session(batch_screen.state.batch_id)  # <- Fixed
#         if not batch:
#             return
        
#         results = {
#             'success': [],
#             'skipped': [],
#             'errors': []
#         }
        
#         for item_id in batch_screen.state.selected_items:  # <- Fixed
#             item = next((i for i in batch.get('items', []) if i['id'] == item_id), None)
#             if not item:
#                 continue
            
#             filename = item['filename']
            
#             try:
#                 # Get preset data
#                 preset_name = item.get('preset_name', 'default')
#                 preset = ctx.batch_service.get_preset(batch_screen.state.batch_id, preset_name) or {}  # <- Fixed
                
#                 # Validation 1: Check years_service
#                 years_service = preset.get('years_service', 0)
#                 if not years_service or years_service <= 0:
#                     results['skipped'].append({
#                         'file': filename,
#                         'reason': 'Years in service is 0 or not set'
#                     })
#                     continue
                
#                 # Get nominal wall in mm
#                 nominal_wall_in = preset.get('nominal_wall_in', 0)
#                 if not nominal_wall_in or nominal_wall_in <= 0:
#                     results['skipped'].append({
#                         'file': filename,
#                         'reason': 'Nominal wall thickness not set'
#                     })
#                     continue
                
#                 nominal_wall_mm = nominal_wall_in * 25.4  # Convert to mm
                
#                 # Load grid data
#                 dataset_id = item.get('dataset_id')
#                 if not dataset_id:
#                     results['skipped'].append({
#                         'file': filename,
#                         'reason': 'No grid data found'
#                     })
#                     continue
                
#                 dataset = ctx.datasets.get(dataset_id)
#                 if not dataset or dataset.df is None:
#                     results['skipped'].append({
#                         'file': filename,
#                         'reason': 'Could not load grid data'
#                     })
#                     continue
                
#                 print(f"\nAuto-corrosion for {filename}:")
#                 print(f"  Dataset shape: {dataset.df.shape}")
#                 print(f"  Is compressed: {item.get('is_compressed', False)}")

#                 # ✅ Check what's actually IN the dataframe
#                 print(f"  First 5 rows, first 5 data columns:")
#                 print(dataset.df.iloc[:5, 1:6])  # Show actual data
#                 print(f"  Data column names: {dataset.df.columns[1:6].tolist()}")

#                 # Get grid values (skip first column which is typically labels)
#                 grid = dataset.df.iloc[:, 1:].values.tolist()
                
#                 # Apply minimum_real_value_mm filter if specified
#                 min_filter = preset.get('minimum_real_value_mm', 0)
                

                
#                 # Flatten grid and filter
#                 all_values = []
#                 sentinel_count  = 0
#                 below_min_count = 0
#                 total_valid_numeric = 0

#                 # for row in grid:
#                 #     for val in row:
#                 #         if val is not None:
#                 #             try:
#                 #                 float_val = float(val)
#                 #                 # Apply filter if specified
#                 #                 if float_val > max_realistic_thickness:
#                 #                     invalid_count += 1
#                 #                     continue

#                 #                 if min_filter > 0:
#                 #                     if float_val >= min_filter:
#                 #                         all_values.append(float_val)
#                 #                 else:
#                 #                     all_values.append(float_val)
#                 #             except (ValueError, TypeError):
#                 #                 continue
                
#                 # print(f"  Filtered out {invalid_count} sentinel values (>{max_realistic_thickness}mm)")
#                 # print(f"  Valid values after filter: {len(all_values)}")
                
#                 MIN_REALISTIC_THICKNESS = 0.1  # mm - anything below this is noise/missing data
#                 MAX_REALISTIC_THICKNESS = 100.0  # mm - anything above this is sentinel/error

#                 for row in grid:
#                     for val in row:
#                         # Skip None/NaN
#                         if val is None or (isinstance(val, float) and np.isnan(val)):
#                             continue
                        
#                         try:
#                             float_val = float(val)
#                             total_valid_numeric += 1
                            
#                             # ✅ Filter: Must be in realistic range (0.1mm to 100mm)
#                             if float_val < MIN_REALISTIC_THICKNESS or float_val > MAX_REALISTIC_THICKNESS:
#                                 sentinel_count += 1
#                                 continue
                            
#                             # Apply minimum filter if set
#                             if min_filter is not None and min_filter > 0:
#                                 if float_val < min_filter:
#                                     below_min_count += 1
#                                     continue
                            
#                             # Value passed all filters
#                             all_values.append(float_val)
                            
#                         except (ValueError, TypeError):
#                             continue
                
#                 print(f"  Total numeric values: {total_valid_numeric}")
#                 print(f"  Filtered out {sentinel_count} sentinel/invalid values (>100mm or <0)")
#                 print(f"  Filtered out {below_min_count} values below minimum filter")
#                 print(f"  Valid values remaining: {len(all_values)}")
                
#                 if all_values:
#                     print(f"  Value range: {min(all_values):.3f} - {max(all_values):.3f} mm")
                
                

#                 # Validation 2: Check if we have values
#                 if not all_values:
#                     results['skipped'].append({
#                         'file': filename,
#                         'reason': f'No valid grid values (checked {total_valid_numeric} cells, filtered {sentinel_count} sentinel + {below_min_count} below minimum)'
#                     })
#                     continue
                
#                 # Get minimum measured thickness
#                 t_min_measured = min(all_values)
                
#                 # Calculate corrosion rate
#                 calculated_rate = (nominal_wall_mm - t_min_measured) / years_service
                
#                 # Validation 3: Check for negative rate
#                 if calculated_rate < 0:
#                     results['skipped'].append({
#                         'file': filename,
#                         'reason': f'Negative corrosion rate (min thickness {t_min_measured:.3f} > nominal {nominal_wall_mm:.3f})'
#                     })
#                     continue
                
#                 # Update preset with calculated rate
#                 preset['corrosion_rate_lml_mm_per_yr'] = round(calculated_rate, 3)
                
#                 # Mark as modified if it was from a preset
#                 if preset.get('config_base_model'):
#                     preset['config_is_modified'] = True
#                     base_display = preset.get('config_display', 'Custom').replace(' [Modified]', '')
#                     preset['config_display'] = f"{base_display} [Modified]"
                
#                 # Save preset
#                 ctx.batch_service.save_preset(batch_screen.state.batch_id, preset_name, preset)  # <- Fixed
                
#                 # Mark as pending if was complete
#                 if item['status'] in ['complete', 'error']:
#                     ctx.batch_service.update_item_status(batch_screen.state.batch_id, item_id, 'pending')
                
#                 results['success'].append({
#                     'file': filename,
#                     'rate': calculated_rate,
#                     't_min': t_min_measured,
#                     'nominal': nominal_wall_mm
#                 })
                
#             except Exception as e:
#                 results['errors'].append({
#                     'file': filename,
#                     'error': str(e)
#                 })
        
#         # Show summary
#         show_calculation_summary(results, context.client)
        
#         # Refresh table
#         components['table'].refresh()

    
#     # def compress_selected_grids(ctx, components):
#     #     """Compress grids for all selected files."""
#     #     state = batch_screen.state
        
#     #     if not state.selected_items:
#     #         ui.notify('No files selected', type='warning')
#     #         return
        
#     #     batch = ctx.batch_service.get_batch_session(state.batch_id)
#     #     if not batch:
#     #         return
        
#     #     results = {
#     #         'success': [],
#     #         'skipped_not_csv': [],
#     #         'skipped_compressed': [],
#     #         'errors': []
#     #     }
        
#     #     for item_id in state.selected_items:
#     #         item = next((i for i in batch['items'] if i['id'] == item_id), None)
#     #         if not item:
#     #             continue
            
#     #         filename = item['filename']
            
#     #         try:
#     #             # Check if CSV
#     #             if not filename.lower().endswith('.csv'):
#     #                 results['skipped_not_csv'].append({
#     #                     'file': filename,
#     #                     'reason': 'Not a CSV file'
#     #                 })
#     #                 continue
                
#     #             # Check if already compressed
#     #             if ctx.batch_service.is_item_compressed(state.batch_id, item_id):
#     #                 results['skipped_compressed'].append({
#     #                     'file': filename,
#     #                     'reason': 'Already compressed'
#     #                 })
#     #                 continue
                
#     #             dataset_id = item['dataset_id']
                
#     #             # Get original size
#     #             dataset = ctx.datasets.get(dataset_id)
#     #             original_size = f"{dataset.df.shape[0]}×{dataset.df.shape[1]}"
                
#     #             # Compress the dataset
#     #             new_hash, pipe_type = ctx.datasets.compress_dataset(dataset_id)
                
#     #             # Get compressed size
#     #             dataset = ctx.datasets.get(dataset_id)
#     #             compressed_size = f"{dataset.df.shape[0]}×{dataset.df.shape[1]}"
                
#     #             # Mark as compressed in batch
#     #             ctx.batch_service.mark_item_compressed(
#     #                 state.batch_id, 
#     #                 item_id,
#     #                 original_size,
#     #                 compressed_size
#     #             )
                
#     #             # Mark as pending if was complete (needs recalculation)
#     #             if item['status'] in ['complete', 'error']:
#     #                 ctx.batch_service.update_item_status(state.batch_id, item_id, 'pending')
                
#     #             results['success'].append({
#     #                 'file': filename,
#     #                 'pipe_type': pipe_type,
#     #                 'original': original_size,
#     #                 'compressed': compressed_size
#     #             })
                
#     #         except Exception as e:
#     #             results['errors'].append({
#     #                 'file': filename,
#     #                 'error': str(e)
#     #             })
#     #             traceback.print_exc()
        
#     #     # Show summary
#     #     show_compression_summary(results)
        
#     #     # Refresh display
#     #     refresh_all(components)

#     async def compress_selected_grids(ctx, components, client):  # ✅ Add client parameter
#         """Compress grids for all selected files - with operation lock."""
#         state = batch_screen.state
        
#         if not state.selected_items:
#             ui.notify('No files selected', type='warning')
#             return
        
#         # Check if already running
#         if hasattr(state, 'compression_running') and state.compression_running:
#             ui.notify('Compression already in progress', type='warning')
#             return
        
#         batch = ctx.batch_service.get_batch_session(state.batch_id)
#         if not batch:
#             return
        
#         results = {
#             'success': [],
#             'skipped_not_csv': [],
#             'skipped_compressed': [],
#             'errors': []
#         }
        
#         # Set lock flag
#         state.compression_running = True
        
#         # ✅ Use the captured client context
#         with client:
#             with ui.dialog().props('persistent') as progress_dialog, ui.card():
#                 ui.label('Compressing Grids...').classes('text-lg font-semibold mb-4')
#                 progress_label = ui.label('Preparing...')

#                 with ui.linear_progress(value=0, show_value=False, size='2em').props('instant-feedback') as progress_bar:
#                     percentage_label = ui.label('0%').classes('text-lg text-white font-bold absolute-center')
                
#                 with ui.row().classes('items-center gap-2 mt-2'):
#                     ui.icon('lock', size='sm').classes('text-orange-600')
#                     ui.label('Operation in progress - please wait').classes('text-sm text-gray-600')
                
#                 count_label = ui.label('0 / 0').classes('text-sm text-gray-500 mt-2')
        
#         progress_dialog.open()
        
#         try:
#             total = len(state.selected_items)
#             processed = 0
            
#             for item_id in state.selected_items:
#                 item = next((i for i in batch['items'] if i['id'] == item_id), None)
#                 if not item:
#                     continue
                
#                 filename = item['filename']
#                 processed += 1
                
#                 # Update progress
#                 progress_value = processed / total
#                 progress_bar.set_value(progress_value)
#                 percentage_label.set_text(f'{progress_value * 100:.0f}%')  # Shows "33%" inside the bar
#                 count_label.set_text(f'{processed} / {total}')

#                 progress_label.set_text(f'Processing: {filename}')
#                 # progress_bar.set_value((processed / total) * 100) 
#                 # count_label.set_text(f'{processed} / {total}')
#                 # count_label.set_text(f'{processed} / {total}')
#                 # progress_bar.set_value(processed / total)
#                 await asyncio.sleep(0.1)
                
#                 try:
#                     if not filename.lower().endswith('.csv'):
#                         results['skipped_not_csv'].append({
#                             'file': filename,
#                             'reason': 'Not a CSV file'
#                         })
#                         continue
                    
#                     if ctx.batch_service.is_item_compressed(state.batch_id, item_id):
#                         results['skipped_compressed'].append({
#                             'file': filename,
#                             'reason': 'Already compressed'
#                         })
#                         continue
                    
#                     dataset_id = item['dataset_id']
#                     dataset = ctx.datasets.get(dataset_id)
#                     original_size = f"{dataset.df.shape[0]}×{dataset.df.shape[1]}"
                    
#                     # Run compression in background thread
#                     new_hash, pipe_type = await asyncio.to_thread(
#                         ctx.datasets.compress_dataset,
#                         dataset_id
#                     )
                    
#                     dataset = ctx.datasets.get(dataset_id)
#                     compressed_size = f"{dataset.df.shape[0]}×{dataset.df.shape[1]}"
                    
#                     ctx.batch_service.mark_item_compressed(
#                         state.batch_id, 
#                         item_id,
#                         original_size,
#                         compressed_size
#                     )
                    
#                     if item['status'] in ['complete', 'error']:
#                         ctx.batch_service.update_item_status(state.batch_id, item_id, 'pending')
                    
#                     results['success'].append({
#                         'file': filename,
#                         'pipe_type': pipe_type,
#                         'original': original_size,
#                         'compressed': compressed_size
#                     })
                    
#                 except Exception as e:
#                     results['errors'].append({
#                         'file': filename,
#                         'error': str(e)
#                     })
#                     traceback.print_exc()
            
#             progress_label.set_text('Compression complete!')
#             progress_bar.set_value(1.0)
#             await asyncio.sleep(0.5)
            
#         finally:
#             state.compression_running = False
#             progress_dialog.close()
        
#         show_compression_summary(results, client)
#         refresh_all(components)


#     def show_compression_summary(results,client):
#         """Show summary dialog with professional centered design."""
#         success_count = len(results['success'])
#         skip_csv_count = len(results['skipped_not_csv'])
#         skip_compressed_count = len(results['skipped_compressed'])
#         error_count = len(results['errors'])

#         with client:
#             with ui.dialog() as dialog, ui.card().classes('w-[700px]'):
#                 # Header with close button
#                 with ui.row().classes('items-center justify-between w-full mb-6'):
#                     ui.label('Compression Results').classes('text-xl font-semibold')
#                     ui.button(icon='close', on_click=dialog.close).props('flat round dense')
                
#                 # ✅ Centered summary statistics in a ROW (not grid)
#                 with ui.row().classes('justify-center gap-4 mb-6 w-full'):
#                     if success_count > 0:
#                         with ui.card().classes('p-4 bg-green-50 border border-green-200 min-w-[140px]'):
#                             with ui.column().classes('items-center gap-2'):
#                                 ui.icon('check_circle', size='40px').classes('text-green-600')
#                                 ui.label(str(success_count)).classes('text-3xl font-bold text-green-700')
#                                 ui.label('Compressed').classes('text-sm text-green-600 font-medium')
                    
#                     if skip_csv_count > 0:
#                         with ui.card().classes('p-4 bg-blue-50 border border-blue-200 min-w-[140px]'):
#                             with ui.column().classes('items-center gap-2'):
#                                 ui.icon('description', size='40px').classes('text-blue-600')
#                                 ui.label(str(skip_csv_count)).classes('text-3xl font-bold text-blue-700')
#                                 ui.label('Non-CSV').classes('text-sm text-blue-600 font-medium')
                    
#                     if skip_compressed_count > 0:
#                         with ui.card().classes('p-4 bg-gray-50 border border-gray-200 min-w-[140px]'):
#                             with ui.column().classes('items-center gap-2'):
#                                 ui.icon('done_all', size='40px').classes('text-gray-600')
#                                 ui.label(str(skip_compressed_count)).classes('text-3xl font-bold text-gray-700')
#                                 ui.label('Already Done').classes('text-sm text-gray-600 font-medium')
                    
#                     if error_count > 0:
#                         with ui.card().classes('p-4 bg-red-50 border border-red-200 min-w-[140px]'):
#                             with ui.column().classes('items-center gap-2'):
#                                 ui.icon('error', size='40px').classes('text-red-600')
#                                 ui.label(str(error_count)).classes('text-3xl font-bold text-red-700')
#                                 ui.label('Errors').classes('text-sm text-red-600 font-medium')
                
#                 ui.separator().classes('mb-4')
                
#                 # Tabs with better styling
#                 with ui.tabs().classes('w-full bg-gray-50 rounded-lg') as tabs:
#                     success_tab = ui.tab('Compressed', icon='check_circle')
#                     skipped_tab = ui.tab('Skipped', icon='info')
#                     errors_tab = ui.tab('Errors', icon='error')
                
#                 with ui.tab_panels(tabs, value=success_tab).classes('w-full min-h-[300px]'):
#                     # ✅ Success panel with better layout
#                     with ui.tab_panel(success_tab).classes('p-4'):
#                         if results['success']:
#                             with ui.column().classes('gap-3 max-h-[350px] overflow-y-auto'):
#                                 for item in results['success']:
#                                     with ui.card().classes('w-full p-4 bg-white border border-green-200 hover:shadow-md transition-shadow'):
#                                         with ui.row().classes('items-center justify-between w-full gap-4'):
#                                             # Left side - file info
#                                             with ui.row().classes('items-center gap-3 flex-grow'):
#                                                 ui.icon('check_circle', size='24px').classes('text-green-600')
#                                                 with ui.column().classes('gap-0.5'):
#                                                     ui.label(item['file']).classes('font-semibold text-gray-800')
#                                                     ui.label(f"Type: {item['pipe_type']}").classes('text-xs text-gray-500')
                                            
#                                             # Right side - compression info
#                                             with ui.column().classes('items-end gap-1'):
#                                                 with ui.row().classes('items-center gap-2 bg-green-50 px-3 py-1 rounded'):
#                                                     ui.label(item['original']).classes('text-sm font-mono text-gray-700')
#                                                     ui.icon('arrow_forward', size='16px').classes('text-green-600')
#                                                     ui.label(item['compressed']).classes('text-sm font-mono text-green-700 font-bold')
                                                
#                                                 # Reduction percentage
#                                                 try:
#                                                     orig_rows, orig_cols = map(int, item['original'].split('×'))
#                                                     comp_rows, comp_cols = map(int, item['compressed'].split('×'))
#                                                     reduction = (1 - (comp_rows * comp_cols) / (orig_rows * orig_cols)) * 100
#                                                     ui.label(f'↓ {reduction:.0f}% smaller').classes('text-xs text-green-600 font-medium')
#                                                 except:
#                                                     pass
#                         else:
#                             # ✅ Better empty state
#                             with ui.column().classes('items-center justify-center py-16 w-full'):
#                                 ui.icon('check_circle_outline', size='64px').classes('text-gray-300 mb-3')
#                                 ui.label('No files were compressed').classes('text-lg text-gray-500')
#                                 ui.label('All selected files were already compressed or skipped').classes('text-sm text-gray-400 mt-1')
                    
#                     # ✅ Skipped panel
#                     with ui.tab_panel(skipped_tab).classes('p-4'):
#                         all_skipped = results['skipped_not_csv'] + results['skipped_compressed']
#                         if all_skipped:
#                             with ui.column().classes('gap-3 max-h-[350px] overflow-y-auto'):
#                                 for item in all_skipped:
#                                     with ui.card().classes('w-full p-4 bg-white border border-gray-200'):
#                                         with ui.row().classes('items-center gap-3'):
#                                             ui.icon('info', size='24px').classes('text-gray-600')
#                                             with ui.column().classes('gap-0.5 flex-grow'):
#                                                 ui.label(item['file']).classes('font-semibold text-gray-800')
#                                                 ui.label(item['reason']).classes('text-sm text-gray-600')
#                         else:
#                             with ui.column().classes('items-center justify-center py-16 w-full'):
#                                 ui.icon('done_all', size='64px').classes('text-gray-300 mb-3')
#                                 ui.label('No files were skipped').classes('text-lg text-gray-500')
                    
#                     # ✅ Errors panel
#                     with ui.tab_panel(errors_tab).classes('p-4'):
#                         if results['errors']:
#                             with ui.column().classes('gap-3 max-h-[350px] overflow-y-auto'):
#                                 for item in results['errors']:
#                                     with ui.card().classes('w-full p-4 bg-white border border-red-200'):
#                                         with ui.row().classes('items-start gap-3'):
#                                             ui.icon('error', size='24px').classes('text-red-600 mt-0.5')
#                                             with ui.column().classes('gap-1 flex-grow'):
#                                                 ui.label(item['file']).classes('font-semibold text-gray-800')
#                                                 with ui.card().classes('bg-red-50 p-2 mt-1 border-l-4 border-red-400'):
#                                                     ui.label(item['error']).classes('text-sm text-red-700 font-mono')
#                         else:
#                             with ui.column().classes('items-center justify-center py-16 w-full'):
#                                 ui.icon('check_circle', size='64px').classes('text-gray-300 mb-3')
#                                 ui.label('No errors occurred').classes('text-lg text-gray-500')
#                                 ui.label('All operations completed successfully').classes('text-sm text-gray-400 mt-1')
            
#             dialog.open()
            
#     def show_calculation_summary(results,client):
#         """Show summary dialog of auto-calculation results."""
#         success_count = len(results['success'])
#         skip_count = len(results['skipped'])
#         error_count = len(results['errors'])
        
#         with client:
#             with ui.dialog() as dialog, ui.card().classes('w-[600px]'):
#                 ui.label('Auto-Calculation Results').classes('text-lg font-semibold mb-4')
                
#                 # Summary chips
#                 with ui.row().classes('gap-2 mb-4'):
#                     if success_count > 0:
#                         ui.chip(f'{success_count} Updated', icon='check_circle', color='green')
#                     if skip_count > 0:
#                         ui.chip(f'{skip_count} Skipped', icon='warning', color='orange')
#                     if error_count > 0:
#                         ui.chip(f'{error_count} Errors', icon='error', color='red')
                
#                 # Detailed results in tabs
#                 with ui.tabs().classes('w-full') as tabs:
#                     success_tab = ui.tab('Success', icon='check_circle')
#                     skipped_tab = ui.tab('Skipped', icon='warning') 
#                     errors_tab = ui.tab('Errors', icon='error')
                
#                 with ui.tab_panels(tabs, value=success_tab).classes('w-full'):
#                     with ui.tab_panel(success_tab):
#                         if results['success']:
#                             with ui.column().classes('gap-2 max-h-[400px] overflow-y-auto'):
#                                 for item in results['success']:
#                                     with ui.card().classes('w-full bg-green-50'):
#                                         ui.label(item['file']).classes('font-medium')
#                                         ui.label(f"Calculated rate: {item['rate']:.3f} mm/yr").classes('text-sm text-gray-700')
#                                         ui.label(f"Min measured: {item['t_min']:.3f} mm | Nominal: {item['nominal']:.3f} mm").classes('text-xs text-gray-500')
#                         else:
#                             ui.label('No files were successfully updated').classes('text-gray-500')
                    
#                     with ui.tab_panel(skipped_tab):
#                         if results['skipped']:
#                             with ui.column().classes('gap-2 max-h-[400px] overflow-y-auto'):
#                                 for item in results['skipped']:
#                                     with ui.card().classes('w-full bg-orange-50'):
#                                         ui.label(item['file']).classes('font-medium')
#                                         ui.label(f"Reason: {item['reason']}").classes('text-sm text-gray-700')
#                         else:
#                             ui.label('No files were skipped').classes('text-gray-500')
                    
#                     with ui.tab_panel(errors_tab):
#                         if results['errors']:
#                             with ui.column().classes('gap-2 max-h-[400px] overflow-y-auto'):
#                                 for item in results['errors']:
#                                     with ui.card().classes('w-full bg-red-50'):
#                                         ui.label(item['file']).classes('font-medium')
#                                         ui.label(f"Error: {item['error']}").classes('text-sm text-gray-700')
#                         else:
#                             ui.label('No errors occurred').classes('text-gray-500')
                
#                 ui.button('Close', on_click=dialog.close).props('outline').classes('mt-4')
            
#             dialog.open()

#     async def run_all_pending():
#         """Run all pending files with selected worker count."""
#         if not batch_screen.state.batch_id:
#             ui.notify('No batch session', type='warning')
#             return
        
#         try:
#             batch = ctx.batch_service.get_batch_session(batch_screen.state.batch_id)
#             pending_count = sum(1 for item in batch.get('items', []) 
#                             if item.get('status') == 'pending')
            
#             if pending_count == 0:
#                 ui.notify('No pending files to process', type='info')
#                 return
            
#             ui.notify(f'Processing {pending_count} files with {workers_knob.value} workers...', type='info')
            
#             results = await run_batch_processing(
#                 ctx, batch_screen.state, int(workers_knob.value)
#             )
            
#             refresh_all(components)
            
#             success_count = sum(1 for r in results if r[2] is None)
#             error_count = sum(1 for r in results if r[2] is not None)
            
#             if error_count > 0:
#                 ui.notify(f'Processed: {success_count} successful, {error_count} errors', 
#                         type='warning', timeout=5)
#             else:
#                 ui.notify(f'OK Successfully processed {success_count} files', 
#                         type='positive', timeout=5)
                
#         except Exception as e:
#             print(f"Processing error: {e}")
#             import traceback
#             traceback.print_exc()
#             ui.notify(f'Processing failed: {str(e)}', type='negative')

#     async def run_selected():
#         """Run selected files with selected worker count."""
#         if not batch_screen.state.selected_items:
#             ui.notify('No files selected', type='warning')
#             return
        
#         try:
#             # Mark selected as pending
#             for item_id in batch_screen.state.selected_items:
#                 ctx.batch_service.update_item_status(batch_screen.state.batch_id, item_id, 'pending')
            
#             ui.notify(f'Processing {len(batch_screen.state.selected_items)} files with {workers_knob.value} workers...', type='info')
            
#             results = await run_batch_processing(
#                 ctx, batch_screen.state, int(workers_knob.value)
#             )
            
#             batch_screen.state.selected_items.clear()
#             refresh_all(components)
            
#             success_count = sum(1 for r in results if r[2] is None)
#             if success_count > 0:
#                 ui.notify(f'OK Successfully processed {success_count} files', type='positive')
                
#         except Exception as e:
#             print(f"Selected processing error: {e}")
#             ui.notify(f'Processing failed: {str(e)}', type='negative')
            
#     # Build UI
#     create_header(ctx, batch)
    
#     # Main content area
#     with ui.column().classes('w-full min-h-screen bg-gray-50'):
#         with ui.element('div').classes('batch-container py-6 px-4'):
            
#             # Check for empty state
#             if not batch_screen.state.batch_id:
#                 show_empty_state(ctx)
#                 return
            
#             # Stats panel
#             stats_container = ui.row().classes('gap-4 mb-6 w-full')
#             components['stats'] = StatsPanel(ctx, batch_screen.state, stats_container)
#             components['stats'].refresh()
            
#             # with ui.column().classes('w-full').style(' max-width: 1600px; margin: 0 auto'):

#             # Main table card
#             # with ui.card().classes('w-full mb-6 p-4'):
#             with ui.element('div').classes('w-full mb-6 '):
#                 # with ui.row().classes('items-center justify-between mb-4'):
#                 #     ui.label('Batch Files').classes('text-lg font-semibold text-gray-900')
                    
#                 #     with ui.row().classes('gap-3 items-center'):
#                 #         # Select all button
#                 #         # select_all_btn = ui.button('Select All', icon='check_box').props('flat')
#                 #         # clear_selection_btn = ui.button('Clear', icon='check_box_outline_blank').props('flat')
                        
#                 #         # Refresh button
#                 #         ui.button(icon='refresh').props('flat round').on(
#                 #             'click', lambda: refresh_all(components)
#                 #         ).tooltip('Refresh')
                        
#                 #         # View toggle
#                 #         toggle = ui.toggle(
#                 #             ['inputs', 'results'], 
#                 #             value=batch_screen.state.view_mode
#                 #         ).props('dense')
#                 # Header bar with subtle background

#                 # # Main table section - single unified card
#                 # with ui.card().classes('w-full mb-4 p-4'):
#                 #     with ui.row().classes('items-center gap-4 w-full'):
#                 #         ui.label('Batch Files').classes('text-lg font-semibold text-gray-900')
                        
#                 #         # Refresh button
#                 #         ui.button(icon='refresh').props('flat round dense').on(
#                 #             'click', lambda: refresh_all(components)
#                 #         ).tooltip('Refresh')
                        
#                 #         ui.button(icon='calculate').props('flat dense').tooltip(
#                 #             'Auto-calculate corrosion rate from grid data'
#                 #         ).on('click', auto_calculate_corrosion_rates)
#                 #         ui.label('Auto-Corrosion').classes('text-sm text-gray-600')
                        
#                 #         ui.button(icon='compress').props('flat dense color=orange').tooltip(
#                 #             'Compress selected file grid (MT: 164->64, CK: 60->45, BR: 53->45)'
#                 #         ).on('click', lambda: compress_selected_grids(ctx, components))  
#                 #         ui.label('Compress').classes('text-sm text-orange-600')
                        
#                 #         ui.separator().props('vertical')

#                 #         # View toggle
#                 #         toggle = ui.toggle(
#                 #             ['inputs', 'results'], 
#                 #             value=batch_screen.state.view_mode
#                 #         ).props('dense')

#                 # with ui.card().classes('w-full mb-4 p-4'):
#                 #     with ui.row().classes('items-center gap-4 w-full justify-between'):  # ✅ Added justify-between
#                 #         # Left side - controls
#                 #         with ui.row().classes('items-center gap-4'):
#                 #             ui.label('Batch Files').classes('text-lg font-semibold text-gray-900')
                            
#                 #             # Refresh button
#                 #             ui.button(icon='refresh').props('flat round dense').on(
#                 #                 'click', lambda: refresh_all(components)
#                 #             ).tooltip('Refresh')
                            
#                 #             ui.button(icon='calculate').props('flat dense').tooltip(
#                 #                 'Auto-calculate corrosion rate from grid data'
#                 #             ).on('click', auto_calculate_corrosion_rates)
#                 #             ui.label('Auto-Corrosion').classes('text-sm text-gray-600')
                            
#                 #             ui.button(icon='compress').props('flat dense color=orange').tooltip(
#                 #                 'Compress selected file grid (MT: 164->64, CK: 60->45, BR: 53->45)'
#                 #             ).on('click', lambda: compress_selected_grids(ctx, components))  
#                 #             ui.label('Compress').classes('text-sm text-orange-600')
                            
#                 #             ui.separator().props('vertical')

#                 #             # View toggle
#                 #             toggle = ui.toggle(
#                 #                 ['inputs', 'results'], 
#                 #                 value=batch_screen.state.view_mode
#                 #             ).props('dense')
                        
#                 #         # ✅ Right side - Export button
#                 #         with ui.row().classes('items-center gap-2'):
#                 #             def export_to_excel():
#                 #                 if not batch_screen.state.batch_id:
#                 #                     ui.notify('No batch session', type='warning')
#                 #                     return
                                
#                 #                 try:
#                 #                     from app.services.export_service import ExportService
#                 #                     from datetime import datetime
#                 #                     from pathlib import Path
                                    
#                 #                     export_service = ExportService(ctx.batch_service)
#                 #                     downloads = Path.home() / 'Downloads'
                                    
#                 #                     batch = ctx.batch_service.get_batch_session(batch_screen.state.batch_id)
#                 #                     batch_name = batch.get('name', 'batch') if batch else 'batch'
#                 #                     safe_name = "".join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in batch_name)
                                    
#                 #                     output_path = export_service.export_batch_to_excel(
#                 #                         batch_screen.state.batch_id,
#                 #                         downloads / f"{safe_name}_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
#                 #                     )
                                    
#                 #                     ui.notify(f'OK Exported to {output_path.name}', type='positive', timeout=5)
                                    
#                 #                     # Open file location
#                 #                     import os
#                 #                     import platform
#                 #                     if platform.system() == 'Windows':
#                 #                         os.startfile(output_path.parent)
#                 #                     elif platform.system() == 'Darwin':
#                 #                         os.system(f'open "{output_path.parent}"')
#                 #                     else:
#                 #                         os.system(f'xdg-open "{output_path.parent}"')
                                    
#                 #                 except Exception as e:
#                 #                     print(f"Export error: {e}")
#                 #                     import traceback
#                 #                     traceback.print_exc()
#                 #                     ui.notify(f'Export failed: {str(e)}', type='negative')
                            
#                 #             ui.button('Export to Excel', icon='download', on_click=export_to_excel).props('outline color=green')

#                 # Main table section - single unified card
#                 with ui.card().classes('w-full mb-4 p-4'):
#                     with ui.row().classes('items-center gap-4 w-full justify-between'):
#                         # Left side - main controls
#                         with ui.row().classes('items-center gap-4'):
#                             ui.label('Batch Files').classes('text-lg font-semibold text-gray-900')
                            
#                             # Refresh button
#                             ui.button(icon='refresh').props('flat round dense').on(
#                                 'click', lambda: refresh_all(components)
#                             ).tooltip('Refresh')
                            
#                             ui.button(icon='calculate').props('flat dense').tooltip(
#                                 'Auto-calculate corrosion rate from grid data'
#                             ).on('click', auto_calculate_corrosion_rates)
#                             ui.label('Auto-Corrosion').classes('text-sm text-gray-600')
                            
#                             # ui.button(icon='compress').props('flat dense color=orange').tooltip(
#                             #     'Compress selected file grid (MT: 164->64, CK: 60->45, BR: 53->45)'
#                             # ).on('click', lambda: compress_selected_grids(ctx, components))  
#                             # ui.label('Compress').classes('text-sm text-orange-600')
#                             # Store button reference
#                             compress_btn = ui.button(icon='compress').props('flat dense color=orange').tooltip(
#                                 'Compress selected file grid (MT: 164->64, CK: 60->45, BR: 53->45)'
#                             ).on('click', lambda: asyncio.create_task(
#                                 compress_selected_grids(ctx, components, context.client)  # ✅ Pass client
#                             ))

#                             ui.label('Compress').classes('text-sm text-orange-600')

#                             # Timer for button state
#                             def update_compress_button():
#                                 if hasattr(batch_screen.state, 'compression_running') and batch_screen.state.compression_running:
#                                     compress_btn.disable()
#                                 else:
#                                     compress_btn.enable()

#                             ui.timer(0.5, update_compress_button)
                                                        
#                             ui.separator().props('vertical')

#                             # View toggle
#                             toggle = ui.toggle(
#                                 ['inputs', 'results'], 
#                                 value=batch_screen.state.view_mode
#                             ).props('dense')
                            
#                             # ui.separator().props('vertical')
                            
#                             # # ✅ Processing controls - compact version
#                             # with ui.row().classes('items-center gap-3'):
#                             #     # Workers knob
#                             #     workers_knob = ui.knob(
#                             #         value=4, 
#                             #         min=1, 
#                             #         max=8, 
#                             #         step=1,
#                             #         show_value=True
#                             #     ).props('size="30px" color="primary"').classes('q-mr-xs').tooltip('Parallel Workers')
                                
#                             #     # Processing FAB
#                             #     with ui.fab('play_arrow', color='green', direction='right'):
#                             #         ui.fab_action('play_circle_outline', on_click=run_selected).tooltip('Run Selected')
#                             #         ui.fab_action('playlist_play', on_click=run_all_pending).tooltip('Run All Pending')
                                
#                             #     ui.label('Process').classes('text-sm text-green-600 font-medium')
                        
#                         # Right side - Export button
#                         with ui.row().classes('items-center gap-2'):
#                             def export_to_excel():
#                                 if not batch_screen.state.batch_id:
#                                     ui.notify('No batch session', type='warning')
#                                     return
                                
#                                 try:
#                                     from app.services.export_service import ExportService
#                                     from datetime import datetime
#                                     from pathlib import Path
                                    
#                                     export_service = ExportService(ctx.batch_service)
#                                     downloads = Path.home() / 'Downloads'
                                    
#                                     batch = ctx.batch_service.get_batch_session(batch_screen.state.batch_id)
#                                     batch_name = batch.get('name', 'batch') if batch else 'batch'
#                                     safe_name = "".join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in batch_name)
                                    
#                                     output_path = export_service.export_batch_to_excel(
#                                         batch_screen.state.batch_id,
#                                         downloads / f"{safe_name}_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
#                                     )
                                    
#                                     ui.notify(f'OK Exported to {output_path.name}', type='positive', timeout=5)
                                    
#                                     # Open file location
#                                     import os
#                                     import platform
#                                     if platform.system() == 'Windows':
#                                         os.startfile(output_path.parent)
#                                     elif platform.system() == 'Darwin':
#                                         os.system(f'open "{output_path.parent}"')
#                                     else:
#                                         os.system(f'xdg-open "{output_path.parent}"')
                                    
#                                 except Exception as e:
#                                     print(f"Export error: {e}")
#                                     import traceback
#                                     traceback.print_exc()
#                                     ui.notify(f'Export failed: {str(e)}', type='negative')
                            
#                             ui.button('Export to Excel', icon='download', on_click=export_to_excel).props('outline color=green')
                    
#                     # # Table container
#                     # table_container = ui.element('div')
                        
#                 # Table container
#                 table_container = ui.element('div')

#                 with ui.element('div').classes('fixed bottom-6 right-6 z-50 draggable'):  # <- Added 'draggable' class
#                     with ui.card().classes('shadow-2xl p-3'):
#                         with ui.column().classes('items-center gap-2'):
#                             # Drag handle
#                             with ui.row().classes('items-center justify-center gap-2 w-full'):
#                                 ui.icon('drag_indicator', size='sm').classes('text-gray-400')
                            
#                             # Workers knob
#                             workers_knob = ui.knob(
#                                 value=4, 
#                                 min=1, 
#                                 max=8, 
#                                 step=1,
#                                 show_value=True,
#                                 color='primary'
#                             ).props('size="60px"').tooltip('Parallel Workers')
                            
#                             ui.label('Workers').classes('text-xs text-gray-600')
                            
#                             # FAB
#                             with ui.fab('play_arrow', color='green', direction='down'):
#                                 ui.fab_action('playlist_play', on_click=run_all_pending).props('label="Pending"')
#                                 ui.fab_action('play_circle_outline', on_click=run_selected).props('label="Selected"')

#                 # Reinitialize draggable after a short delay to ensure element is rendered
#                 ui.timer(0.5, lambda: ui.run_javascript('initDraggableClass();'), once=True)
                
#                 # with ui.element('div').classes('fixed bottom-6 right-6 z-50'):
#                 #     with ui.card().classes('fixed bottom-6 right-6 z-50 shadow-2xl p-4').props('draggable'):
#                 #         with ui.column().classes('items-center gap-2'):
#                 #             # Workers knob on top
#                 #             workers_knob = ui.knob(
#                 #                 value=4, 
#                 #                 min=1, 
#                 #                 max=8, 
#                 #                 step=1,
#                 #                 show_value=True,
#                 #                 color='primary'
#                 #             ).props('size="60px"').tooltip('Parallel Workers')
                            
#                 #             ui.label('Workers').classes('text-xs text-gray-600')
                            
#                 #             # FAB below
#                 #             with ui.fab('play_arrow', color='green', direction='up'):
#                 #                 ui.fab_action('playlist_play', on_click=run_all_pending)
#                 #                 ui.fab_action('play_circle_outline', on_click=run_selected)
 
                                
#             # Bulk edit panel
#             # bulk_edit_container = ui.element('div').classes('mb-6')
#             bulk_edit_container = ui.element('div').classes('mb-6 w-full')
#             components['bulk_edit'] = BulkEditPanel(ctx, batch_screen.state, bulk_edit_container)
            
#             # Initialize table
#             components['table'] = BatchTable(ctx, batch_screen.state, table_container)
#             components['table'].on_data_change = lambda: refresh_all(components)
#             # Setup event handlers
#             setup_event_handlers(ctx, batch_screen.state, components, toggle)
            
#             # Initial refresh
#             refresh_all(components)
            
#             # Processing controls
#             create_control_panels(ctx, batch_screen.state, components)
            
#             # Smart refresh timer - only when processing
#             setup_smart_refresh(ctx, batch_screen.state, components)

            


# def create_header(ctx, batch):
#     """Create header section."""
#     with ui.header().classes('bg-white shadow-sm border-b'):
#         with ui.row().classes('w-full items-center justify-between px-6'):
#             with ui.row().classes('items-center gap-3'):
#                 ui.button(icon='arrow_back', on_click=lambda: ui.navigate.to('/')).props('flat round')
#                 ui.icon('batch_prediction').classes('text-2xl text-indigo-600')
#                 ui.label('Batch Processing').classes('text-xl font-bold text-gray-900')
#                 if batch:
#                     ui.label(f'- {batch["name"]}').classes('text-xl text-indigo-600')
            
#             with ui.row().classes('gap-2'):
               
#                 ui.button('Browse', icon='folder_open',
#                     on_click=lambda: show_batch_browser(
#                         ctx, 
#                         lambda bid: ui.navigate.to(f'/corrosion/lml/batch/{bid}'),
#                         current_batch_id=batch_screen.state.batch_id  # Pass current batch
#                     )
#                 ).props('flat')
                
#                 ui.button('New Batch', icon='add_circle',
#                     on_click=lambda: create_new_batch_dialog(
#                         ctx,
#                         lambda bid: ui.navigate.to(f'/corrosion/lml/batch/{bid}')
#                     )
#                 ).props('unelevated').classes('bg-indigo-600')

# def show_empty_state(ctx):
#     """Show empty state when no batch selected."""
#     with ui.column().classes('items-center justify-center py-24'):
#         ui.icon('batch_prediction').classes('text-6xl text-gray-300 mb-4')
#         ui.label('No Batch Session Active').classes('text-2xl text-gray-600 mb-2')
#         ui.label('Create a new batch or browse existing ones').classes('text-gray-500 mb-6')
        
#         with ui.row().classes('gap-3'):
#             ui.button('Create New Batch', icon='add',
#                 on_click=lambda: create_new_batch_dialog(
#                     ctx,
#                     lambda bid: ui.navigate.to(f'/corrosion/lml/batch/{bid}')
#                 )
#             ).props('unelevated').classes('bg-indigo-600')
            
#             ui.button('Browse Existing', icon='folder_open',
#                 on_click=lambda: show_batch_browser(
#                     ctx,
#                     lambda bid: ui.navigate.to(f'/corrosion/lml/batch/{bid}')
#                 )
#             ).props('outline')


# # def setup_event_handlers(ctx, state, components, toggle, select_all_btn, clear_selection_btn):
# def setup_event_handlers(ctx, state, components, toggle):
#     """Setup all event handlers with proper initialization."""
    
#     def on_view_change(e):
#         # Extract value from toggle event
#         if isinstance(e.args, list) and len(e.args) > 1:
#             value = e.args[1]['label']
#         else:
#             value = e.args
        
#         state.view_mode = value
#         components['table'].refresh(on_selection_change=on_selection_change)
    
#     def on_selection_change(item_id):
#         # Toggle selection
#         state.toggle_selection(item_id)
#         # Always refresh bulk edit panel
#         components['bulk_edit'].refresh()
    
#     # # Select all/clear functions now have access to on_selection_change
#     # def select_all():
#     #     batch = ctx.batch_service.get_batch_session(state.batch_id)
#     #     if batch:
#     #         items = batch.get('items', [])
#     #         state.selected_items = {item['id'] for item in items}
#     #         components['table'].refresh(on_selection_change=on_selection_change)
#     #         components['bulk_edit'].refresh()

#     # def clear_selection():
#     #     state.selected_items.clear()
#     #     components['table'].refresh(on_selection_change=on_selection_change)
#     #     components['bulk_edit'].refresh()
    
#     # # Bind button handlers
#     # select_all_btn.on('click', select_all)
#     # clear_selection_btn.on('click', clear_selection)
    
#     # Store refresh callback in state for bulk edit to use
#     state.refresh_callback = lambda: refresh_all(components)
    
#     # Bind toggle handler
#     toggle.on('update:model-value', on_view_change)
    
#     # Initial table setup with selection handler
#     components['table'].refresh(on_selection_change=on_selection_change)
    
#     # Initial bulk edit refresh to ensure it's ready
#     components['bulk_edit'].refresh()

# # def create_control_panels(ctx, state, components):
# #     """Create upload and processing control panels."""
    
# #     upload_manager = BatchUploadManager(ctx, state, components)
    
# #     with ui.row().classes('gap-4 w-full'):
# #         # Export section
# #         with ui.card().classes('flex-1 p-4'):
# #             ui.label('Export Results').classes('font-semibold mb-3')
            
# #             def export_to_excel():
# #                 if not state.batch_id:
# #                     ui.notify('No batch session', type='warning')
# #                     return
                
# #                 try:
# #                     # DEBUG: Check what's actually in the results
# #                     batch = ctx.batch_service.get_batch_session(state.batch_id)
# #                     print("\n=== DEBUG BATCH EXPORT ===")
# #                     print(f"Batch has {len(batch.get('items', []))} items")
                    
# #                     # Check first complete item
# #                     for item in batch.get('items', []):
# #                         if item.get('status') == 'complete':
# #                             print(f"\nItem: {item['filename']}")
# #                             print(f"Status: {item['status']}")
                            
# #                             # Check results_summary
# #                             if item.get('results_summary'):
# #                                 print(f"Results summary type: {type(item['results_summary'])}")
# #                                 if isinstance(item['results_summary'], str):
# #                                     # It might be JSON string
# #                                     try:
# #                                         summary = json.loads(item['results_summary'])
# #                                         print(f"Parsed JSON keys: {summary.keys()}")
# #                                         print(f"Sample values: {json.dumps(summary, indent=2)[:500]}")
# #                                     except:
# #                                         print(f"Results summary string: {item['results_summary'][:200]}")
# #                                 elif isinstance(item['results_summary'], dict):
# #                                     print(f"Results summary keys: {item['results_summary'].keys()}")
# #                                     print(f"Results summary: {json.dumps(item['results_summary'], indent=2)}")
# #                             else:
# #                                 print("No results_summary found!")
# #                             break
# #                     print("=== END DEBUG ===\n")
                    
# #                     # Now do the actual export
# #                     from app.services.export_service import ExportService
# #                     export_service = ExportService(ctx.batch_service)
                    
# #                     from datetime import datetime
# #                     from pathlib import Path
                    
# #                     downloads = Path.home() / 'Downloads'
# #                     output_path = export_service.export_batch_to_excel(
# #                         state.batch_id,
# #                         downloads / f"batch_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
# #                     )
                    
# #                     ui.notify(f'Exported to {output_path.name}', type='positive')
                    
# #                     # Open file location (Windows)
# #                     import os
# #                     os.startfile(output_path.parent)
                    
# #                 except Exception as e:
# #                     print(f"Export error: {e}")
# #                     import traceback
# #                     traceback.print_exc()
# #                     ui.notify(f'Export failed: {str(e)}', type='negative')
            
# #             ui.button('Export to Excel', icon='download',
# #                 on_click=export_to_excel
# #             ).props('unelevated').classes('w-full bg-green-600')
            
# #             # Export options
# #             with ui.column().classes('gap-2 mt-3'):
# #                 export_complete_only = ui.checkbox('Complete files only', value=True)
# #                 include_details = ui.checkbox('Include detailed results', value=False)

# #         # Upload section
# #         with ui.card().classes('flex-1 p-4'):
# #             ui.label('Add Files').classes('font-semibold mb-3')
            
# #             # ui.upload(
# #             #     on_upload=handle_upload_with_refresh,
# #             #     multiple=True,
# #             #     auto_upload=True
# #             # ).props('accept=".xlsx,.xls,.csv"').classes('w-full')
# #             ui.upload(
# #                 on_upload=upload_manager.handle_upload,  # Use manager's handler
# #                 multiple=True,
# #                 auto_upload=True
# #             ).props('accept=".xlsx,.xls,.csv"').classes('w-full')

# #         # Processing section
# #         with ui.card().classes('flex-1 p-4'):
# #             ui.label('Processing Settings').classes('font-semibold mb-3')
            
# #             workers_slider = ui.slider(
# #                 min=1, max=8, value=8, step=1
# #             ).props('label-always')
# #             ui.label('Parallel Workers').classes('text-sm text-gray-600 mb-3')
          

# #             async def run_all_pending():
# #                 if not state.batch_id:
# #                     ui.notify('No batch session', type='warning')
# #                     return
                
# #                 results = await run_batch_processing(
# #                     ctx, state, workers_slider.value
# #                 )
# #                 refresh_all(components)
            
# #             async def run_selected():
# #                 if not state.selected_items:
# #                     ui.notify('No files selected', type='warning')
# #                     return
                
# #                 # Mark selected items as pending
# #                 for item_id in state.selected_items:
# #                     ctx.batch_service.update_item_status(state.batch_id, item_id, 'pending')
                
# #                 # Run processing
# #                 results = await run_batch_processing(
# #                     ctx, state, workers_slider.value
# #                 )
                
# #                 # Clear selection after processing
# #                 state.selected_items.clear()
# #                 refresh_all(components)
            
# #             with ui.row().classes('gap-2 w-full'):
# #                 ui.button('Run All Pending', icon='play_arrow',
# #                     on_click=run_all_pending
# #                 ).props('unelevated').classes('w-full bg-green-600')
                
# #                 ui.button('Run Selected', icon='play_circle_outline',
# #                     on_click=run_selected
# #                 ).props('unelevated').classes('w-full bg-blue-600')





# def create_control_panels(ctx, state, components):
#     """Create upload with guaranteed file capture."""
    
#     upload_manager = BatchUploadManager(ctx, state, components)
    
#     # ✅ File staging area (not tied to client after selection)
#     staged_files = []
    
#     with ui.row().classes('gap-4 w-full'):
#         with ui.card().classes('flex-1 p-4'):
#             ui.label('Add Files').classes('font-semibold text-lg mb-2')
            
#             # ✅ Batch lock indicator
#             lock_label = ui.label('').classes('text-xs text-orange-600 mb-2')
            
#             # ✅ Upload with auto_upload=False (captures ALL files before client can disconnect)
#             def on_upload(e):
#                 """Capture file content immediately into staging."""
#                 try:
#                     content = e.content.read() if hasattr(e.content, 'read') else e.content
#                     if content:
#                         staged_files.append({'name': e.name, 'content': content})
#                         file_list_label.set_text(f'{len(staged_files)} files selected')
#                         upload_btn.set_text(f'Upload {len(staged_files)} Files')
#                         upload_btn.enable()
#                 except Exception as ex:
#                     print(f"Failed to stage {e.name}: {ex}")
            
#             upload_widget = ui.upload(
#                 on_upload=on_upload,
#                 multiple=True,
#                 auto_upload=False  # ✅ Critical: Capture all files first
#             ).props('accept=".xlsx,.xls,.csv" color="primary"').classes('w-full')
            
#             file_list_label = ui.label('No files selected').classes('text-sm text-gray-500 mt-2')
            
#             # ✅ Upload button processes all staged files
#             async def start_upload():
#                 if not staged_files:
#                     ui.notify('No files selected', type='warning')
#                     return
                
#                 total = len(staged_files)
#                 upload_btn.disable()
#                 upload_btn.set_text(f'Uploading {total} files...')
                
#                 # Lock batch and process all files
#                 for file_data in staged_files:
#                     upload_manager.handle_upload_from_staged(file_data)
                
#                 # Clear staging
#                 staged_files.clear()
#                 file_list_label.set_text('Upload in progress...')
                
#                 ui.notify(f'Queued all {total} files', type='positive')
            
#             with ui.row().classes('gap-2 mt-3 w-full'):
#                 upload_btn = ui.button('Upload Files', icon='upload',
#                     on_click=start_upload
#                 ).props('color=primary').classes('flex-1')
#                 upload_btn.disable()
                
#                 def clear_staged():
#                     staged_files.clear()
#                     file_list_label.set_text('No files selected')
#                     upload_btn.set_text('Upload Files')
#                     upload_btn.disable()
                
#                 ui.button('Clear', icon='clear', on_click=clear_staged).props('outline')
            
#             # Status monitor
#             status_label = ui.label('Ready').classes('text-sm mt-2')
            
#             def update_status():
#                 try:
#                     status = upload_manager.get_status()
#                     locked = status.get('locked_batch_id')
                    
#                     if locked:
#                         batch = ctx.batch_service.get_batch_session(locked)
#                         if batch:
#                             lock_label.set_text(f'🔒 Uploading to: {batch.get("name", "unknown")}')
#                             lock_label.set_visibility(True)
#                     else:
#                         lock_label.set_visibility(False)
                    
#                     active = status['active']
#                     failed = status['failed']
                    
#                     batch = ctx.batch_service.get_batch_session(state.batch_id)
#                     count = len(batch.get('items', [])) if batch else 0
                    
#                     if active > 0:
#                         status_label.set_text(f'⏳ Processing {active} files... ({count} added)')
#                         upload_btn.set_text(f'Processing {active}...')
#                     elif failed > 0:
#                         status_label.set_text(f'! {count} added, {failed} failed')
#                         upload_btn.set_text('Upload Files')
#                         upload_btn.enable()
#                     else:
#                         status_label.set_text(f'OK {count} files in batch')
#                         upload_btn.set_text('Upload Files')
#                         upload_btn.enable()
#                 except:
#                     pass
            
#             ui.timer(1.0, update_status)


# # In create_control_panels function, add status display:

# # def create_control_panels(ctx, state, components):
# #     """Create upload and processing control panels."""
    
# #     upload_manager = BatchUploadManager(ctx, state, components)
    
# #     with ui.row().classes('gap-4 w-full'):
# #         # Upload section with status
# #         with ui.card().classes('flex-1 p-4'):
# #             with ui.row().classes('items-center justify-between mb-3'):
# #                 ui.label('Add Files').classes('font-semibold')
                
# #                 # ✅ Status indicator
# #                 status_label = ui.label('Ready').classes('text-sm text-gray-600')
            
# #             # Upload widget
# #             upload_widget = ui.upload(
# #                 on_upload=upload_manager.handle_upload,
# #                 multiple=True,
# #                 auto_upload=True,
# #                 label='Drop files here or click to browse'
# #             ).props('accept=".xlsx,.xls,.csv" color="primary"').classes('w-full')
            
# #             # ✅ Status monitor
# #             def update_status():
# #                 try:
# #                     status = upload_manager.get_status()
# #                     active = status['active']
# #                     failed = status['failed']
                    
# #                     if active > 0:
# #                         status_label.set_text(f'Processing {active} files...')
# #                         status_label.classes('text-blue-600 font-medium', remove='text-gray-600 text-red-600 text-green-600')
# #                     elif failed > 0:
# #                         status_label.set_text(f'{failed} failed - click retry')
# #                         status_label.classes('text-red-600 font-medium', remove='text-gray-600 text-blue-600 text-green-600')
# #                     else:
# #                         batch = ctx.batch_service.get_batch_session(state.batch_id)
# #                         count = len(batch.get('items', [])) if batch else 0
# #                         status_label.set_text(f'{count} files in batch')
# #                         status_label.classes('text-green-600', remove='text-gray-600 text-blue-600 text-red-600')
# #                 except:
# #                     pass
            
# #             ui.timer(1.0, update_status)  # Update every second
            
# #             # ✅ Retry button
# #             with ui.row().classes('mt-2 gap-2'):
# #                 ui.button('Retry Failed', icon='refresh',
# #                     on_click=lambda: asyncio.create_task(
# #                         upload_manager.retry_failed(context.client)  # ✅ Pass client
# #                     )
# #                 ).props('flat dense color=red').bind_visibility_from(
# #                     upload_manager, 'failed_uploads', lambda x: len(x) > 0
# #                 )

# # def create_control_panels(ctx, state, components):
# #     """Create upload and processing control panels with fixed upload handling."""
    
# #     # Create upload manager
# #     upload_manager = BatchUploadManager(ctx, state, components)
    
# #     with ui.row().classes('gap-4 w-full'):
# #         # # Export section
# #         # with ui.card().classes('flex-1 p-4'):
# #         #     ui.label('Export Results').classes('font-semibold mb-3')
            
# #         #     def export_to_excel():
# #         #         if not state.batch_id:
# #         #             ui.notify('No batch session', type='warning')
# #         #             return
                
# #         #         try:
# #         #             from app.services.export_service import ExportService
# #         #             from datetime import datetime
# #         #             from pathlib import Path
                    
# #         #             export_service = ExportService(ctx.batch_service)
# #         #             downloads = Path.home() / 'Downloads'
                    
# #         #             # Create filename with batch name if available
# #         #             batch = ctx.batch_service.get_batch_session(state.batch_id)
# #         #             batch_name = batch.get('name', 'batch') if batch else 'batch'
# #         #             safe_name = "".join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in batch_name)
                    
# #         #             output_path = export_service.export_batch_to_excel(
# #         #                 state.batch_id,
# #         #                 downloads / f"{safe_name}_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
# #         #             )
                    
# #         #             ui.notify(f'Exported to {output_path.name}', type='positive', timeout=5)
                    
# #         #             # Try to open file location
# #         #             import os
# #         #             import platform
# #         #             if platform.system() == 'Windows':
# #         #                 os.startfile(output_path.parent)
# #         #             elif platform.system() == 'Darwin':  # macOS
# #         #                 os.system(f'open "{output_path.parent}"')
# #         #             else:  # Linux
# #         #                 os.system(f'xdg-open "{output_path.parent}"')
                    
# #         #         except Exception as e:
# #         #             print(f"Export error: {e}")
# #         #             traceback.print_exc()
# #         #             ui.notify(f'Export failed: {str(e)}', type='negative')
            
# #         #     ui.button('Export to Excel', icon='download',
# #         #         on_click=export_to_excel
# #         #     ).props('unelevated').classes('w-full bg-green-600')
            
# #         #     # Export options
# #         #     with ui.column().classes('gap-2 mt-3'):
# #         #         export_complete_only = ui.checkbox('Complete files only', value=True)
# #         #         include_details = ui.checkbox('Include detailed results', value=False)

# #         # Upload section with improved UI
# #         with ui.card().classes('flex-1 p-4'):
# #             ui.label('Add Files').classes('font-semibold mb-3')
            
# #             # Main upload widget
# #             upload_widget = ui.upload(
# #                 on_upload=upload_manager.handle_upload,
# #                 multiple=True,
# #                 auto_upload=True,
# #                 label='Drop files here or click to browse'
# #             ).props('accept=".xlsx,.xls,.csv" color="primary"').classes('w-full')
            
# #             # File counter
# #             with ui.row().classes('mt-2 items-center gap-2'):
# #                 ui.icon('description').classes('text-gray-500')
# #                 file_count_label = ui.label('0 files in batch').classes('text-sm text-gray-600')
            
# #             # Update file count periodically
# #             def update_file_count():
# #                 try:
# #                     batch = ctx.batch_service.get_batch_session(state.batch_id)
# #                     if batch:
# #                         count = len(batch.get('items', []))
# #                         file_count_label.set_text(f'{count} file{"s" if count != 1 else ""} in batch')
# #                 except:
# #                     pass
            
# #             ui.timer(2.0, update_file_count)











#         # # Processing section
#         # with ui.card().classes('flex-1 p-4'):
#         #     ui.label('Processing Settings').classes('font-semibold mb-3')
            
#         #     workers_slider = ui.slider(
#         #         min=1, max=8, value=4, step=1
#         #     ).props('label-always')
#         #     ui.label('Parallel Workers').classes('text-sm text-gray-600 mb-3')
            
#         #     async def run_all_pending():
#         #         if not state.batch_id:
#         #             ui.notify('No batch session', type='warning')
#         #             return
                
#         #         try:
#         #             # Get pending count
#         #             batch = ctx.batch_service.get_batch_session(state.batch_id)
#         #             pending_count = sum(1 for item in batch.get('items', []) 
#         #                               if item.get('status') == 'pending')
                    
#         #             if pending_count == 0:
#         #                 ui.notify('No pending files to process', type='info')
#         #                 return
                    
#         #             ui.notify(f'Processing {pending_count} files...', type='info')
                    
#         #             results = await run_batch_processing(
#         #                 ctx, state, workers_slider.value
#         #             )
                    
#         #             print(f"DEBUG: Results type: {type(results)}")
#         #             if results:
#         #                 print(f"DEBUG: First result: {results[0]}")
#         #                 print(f"DEBUG: First result type: {type(results[0])}")

#         #             # Refresh all components
#         #             refresh_all(components)
                    
#         #             # Show results
#         #             # success_count = sum(1 for r in results if r.get('status') == 'complete')
#         #             # error_count = sum(1 for r in results if r.get('status') == 'error')
#         #             success_count = sum(1 for r in results if r[2] is None)  # error is None = success
#         #             error_count = sum(1 for r in results if r[2] is not None)  # error exists = failure
                    
#         #             if error_count > 0:
#         #                 ui.notify(f'Processed: {success_count} successful, {error_count} errors', 
#         #                         type='warning', timeout=5)
#         #             else:
#         #                 ui.notify(f'Successfully processed {success_count} files', 
#         #                         type='positive', timeout=5)
                        
#         #         except Exception as e:
#         #             print(f"Processing error: {e}")
#         #             traceback.print_exc()
#         #             ui.notify(f'Processing failed: {str(e)}', type='negative')
            
#         #     async def run_selected():
#         #         if not state.selected_items:
#         #             ui.notify('No files selected', type='warning')
#         #             return
                
#         #         try:
#         #             # Mark selected items as pending
#         #             for item_id in state.selected_items:
#         #                 ctx.batch_service.update_item_status(state.batch_id, item_id, 'pending')
                    
#         #             ui.notify(f'Processing {len(state.selected_items)} selected files...', type='info')
                    
#         #             # Run processing
#         #             results = await run_batch_processing(
#         #                 ctx, state, workers_slider.value
#         #             )
                    
#         #             # Clear selection after processing
#         #             state.selected_items.clear()
#         #             refresh_all(components)
                    
#         #             # Show results
#         #             success_count = sum(1 for r in results if r.get('status') == 'complete')
#         #             if success_count > 0:
#         #                 ui.notify(f'Successfully processed {success_count} files', type='positive')
                        
#         #         except Exception as e:
#         #             print(f"Selected processing error: {e}")
#         #             ui.notify(f'Processing failed: {str(e)}', type='negative')
            
#         #     with ui.row().classes('gap-2 w-full'):
#         #         ui.button('Run All Pending', icon='play_arrow',
#         #             on_click=run_all_pending
#         #         ).props('unelevated').classes('w-full bg-green-600')
                
#         #         ui.button('Run Selected', icon='play_circle_outline',
#         #             on_click=run_selected
#         #         ).props('unelevated').classes('w-full bg-blue-600')


# def refresh_all(components):
#     """Refresh all components safely."""
#     try:
#         components['stats'].refresh()
#         components['table'].refresh()
#         components['bulk_edit'].refresh()
#     except RuntimeError:
#         pass  # Ignore client deleted errors

# def setup_smart_refresh(ctx, state, components):
#     """Only refresh during active processing."""
    
#     def check_and_refresh():
#         try:
#             batch = ctx.batch_service.get_batch_session(state.batch_id)
#             if batch:
#                 items = batch.get('items', [])
#                 # Only refresh if actively processing
#                 if any(i['status'] == 'processing' for i in items):
#                     refresh_all(components)
#         except RuntimeError:
#             pass  # Ignore client errors
    
#     # Check every 3 seconds only for processing status
#     ui.timer(3.0, check_and_refresh)





































































































# # app/screens/batch/batch_screen.py
# import asyncio
# from nicegui import ui, context, app
# from .state import BatchScreenState
# from .components import (
#     BatchTable, BulkEditPanel, StatsPanel,
#     show_batch_browser, create_new_batch_dialog
# )
# from .utils import run_batch_processing, handle_file_upload
# from app.services.export_service import ExportService
# from datetime import datetime
# import json 
# import traceback
# import numpy as np
# from app.screens.components.cleanliness_prefetch import prefetch_cleanliness_if_needed
# import tempfile
# from pathlib import Path
# from app.screens.utils import run_auto_corrosion

# class BatchUploadManager:
#     """Simplified upload manager that processes files immediately."""
    
#     def __init__(self, ctx, state, components):
#         self.ctx = ctx
#         self.state = state
#         self.components = components
#         # self.upload_queue = asyncio.Queue()
#         # self.processing = False
#         # # Start background processor
#         # asyncio.create_task(self._process_uploads())
#         self.active_uploads = set()  # Track in-progress uploads
#         self.failed_uploads = []     # Track failures for retry
#         self.db_semaphore = asyncio.Semaphore(5)
#         # self.client_id = context.client.id if context.client else None
#         # self.locked_batch_id = None
#         self.client = context.client  # Store entire client object
#         self.client_id = context.client.id if context.client else None
#         self.locked_batch_id = None

#     def _is_client_valid(self):
#         """Check if client is still valid without triggering warnings."""
#         try:
#             # Check if client exists and is not deleted
#             if not self.client:
#                 return False
            
#             # Check internal deleted flag (NiceGUI sets this)
#             if hasattr(self.client, '_deleted') and self.client._deleted:
#                 return False
            
#             # Check if client is still in the global clients
#             from nicegui import core
#             if hasattr(core, 'clients'):
#                 return self.client in core.clients.values()
            
#             return True
#         except:
#             return False
    
#     async def _process_uploads(self):
#         """Background task to process uploads sequentially."""
#         while True:
#             try:
#                 # Wait for next upload
#                 file_data = await self.upload_queue.get()
                
#                 if file_data and self.state.batch_id:
#                     await self._add_single_file(file_data)
                    
#             except Exception as e:
#                 print(f"Upload processor error: {e}")
#                 traceback.print_exc()
    
#     async def _add_single_file(self, file_data):
#         """Add a single file to the batch."""
#         try:
#             filename = file_data['name']
#             content = file_data['content']
            
#             # Log what we're adding
#             print(f"Adding file: {filename}, content size: {len(content) if content else 0} bytes")
            
#             # Add single file - NOT as a list
#             try:
#                 # Try adding as a single file first
#                 item_id = self.ctx.batch_service.add_file_to_batch(
#                     self.state.batch_id, 
#                     filename,
#                     content
#                 )
#                 print(f"Successfully added {filename} with ID: {item_id}")
#             except AttributeError:
#                 # Fallback to list method if single method doesn't exist
#                 item_ids = self.ctx.batch_service.add_files_to_batch(
#                     self.state.batch_id, 
#                     [(filename, content)]  # Single item list
#                 )
#                 print(f"Successfully added {filename} with IDs: {item_ids}")
            
#             # Refresh UI - wrapped in try/except for disconnected clients
#             try:
#                 await asyncio.sleep(0.1)  # Small delay for UI update
#                 self.components['stats'].refresh()
#                 self.components['table'].refresh()
#                 self.components['bulk_edit'].refresh()
#                 ui.notify(f'Added {filename}', type='positive', timeout=2)
#             except RuntimeError:
#                 pass  # Client disconnected
                
#         except Exception as e:
#             error_msg = f"Failed to add {file_data.get('name', 'file')}: {str(e)}"
#             print(error_msg)
#             traceback.print_exc()
            
#             # Try to show error in UI
#             try:
#                 ui.notify(error_msg, type='negative', timeout=5)
#             except:
#                 pass
    
    

#     def handle_upload(self, e):
#         """Handle upload immediately - with batch ID validation."""
#         try:
#             if not e:
#                 return
            
#             # ✅ Lock in client storage
#             lock_key = f'upload_lock_{self.client_id}'
            
#             if lock_key not in app.storage.client or app.storage.client[lock_key] is None:
#                 current_batch = app.storage.client.get('current_batch_id', self.state.batch_id)
#                 app.storage.client[lock_key] = current_batch
#                 self.locked_batch_id = current_batch
#                 print(f" LOCKED batch ID: {self.locked_batch_id} (client: {self.client_id})")
#             else:
#                 self.locked_batch_id = app.storage.client[lock_key]
            
#             # ✅ Validate we're still on the same batch
#             if self.state.batch_id != self.locked_batch_id:
#                 print(f" WARNING: Batch ID changed from {self.locked_batch_id} to {self.state.batch_id}")
#                 ui.notify(
#                     f'Batch changed during upload! Files may go to wrong batch.',
#                     type='warning',
#                     timeout=5000
#                 )
#                 # Use the locked batch ID
#                 target_batch_id = self.locked_batch_id
#             else:
#                 target_batch_id = self.locked_batch_id
            
#             # Read content immediately
#             try:
#                 content = e.content.read() if hasattr(e.content, 'read') else e.content
#             except Exception as read_error:
#                 print(f"Failed to read file {e.name}: {read_error}")
#                 return
            
#             filename = e.name
            
#             if not content:
#                 print(f"Empty file skipped: {filename}")
#                 return
            
#             upload_id = f"{filename}_{id(content)}"
#             if upload_id in self.active_uploads:
#                 return
            
#             self.active_uploads.add(upload_id)
            
#             # ✅ Pass the LOCKED batch ID to background task
#             asyncio.create_task(
#                 self._process_file_background(filename, content, upload_id, target_batch_id)
#             )
            
#             print(f"OK Queued for processing: {filename} -> batch {target_batch_id}")
            
#         except Exception as ex:
#             print(f"Upload handler error for {e.name if e else 'unknown'}: {ex}")
#             traceback.print_exc()
    
#     def handle_upload_from_staged(self, file_data: dict):
#         """Handle upload from staged file data (no NiceGUI event object)."""
#         try:
#             if self.locked_batch_id is None:
#                 self.locked_batch_id = self.state.batch_id
#                 print(f" LOCKED batch ID: {self.locked_batch_id} (client: {self.client_id})")

#             # # Lock batch on first upload
#             # if self.locked_batch_id is None:
#             #     self.locked_batch_id = self.state.batch_id
#             #     print(f" LOCKED batch ID: {self.locked_batch_id}")
            
#             filename = file_data['name']
#             content = file_data['content']
            
#             if not content:
#                 print(f"Empty file skipped: {filename}")
#                 return
            
#             upload_id = f"{filename}_{id(content)}"
#             if upload_id in self.active_uploads:
#                 return
            
#             self.active_uploads.add(upload_id)
            
#             # Process in background
#             asyncio.create_task(
#                 self._process_file_background(filename, content, upload_id, self.locked_batch_id)
#             )
            
#             print(f"OK Queued for processing: {filename} -> batch {self.locked_batch_id}")
            
#         except Exception as ex:
#             print(f"Upload handler error for {file_data.get('name', 'unknown')}: {ex}")
#             traceback.print_exc()

#     async def _process_file_background(self, filename: str, content: bytes, upload_id: str, batch_id: str):
#         """
#         Process file with EXPLICIT batch_id parameter.
#         This prevents using wrong batch if state changes.
#         """
#         max_retries = 3
#         retry_delay = 1.0
        
#         # ✅ Validate batch still exists
#         batch = self.ctx.batch_service.get_batch_session(batch_id)
#         if not batch:
#             print(f" ERROR: Batch {batch_id} not found! Cannot add {filename}")
#             ui.notify(f'Batch {batch_id} not found - cannot add {filename}', type='negative')
#             self.active_uploads.discard(upload_id)
#             return
        
#         print(f"Processing {filename} for batch {batch_id} (name: {batch.get('name', 'unknown')})")
        
#         for attempt in range(max_retries):
#             try:
#                 print(f"Processing {filename} (attempt {attempt + 1}/{max_retries}) -> batch {batch_id}")
                
#                 async with self.db_semaphore:
#                     # ✅ Use explicit batch_id, not self.state.batch_id
#                     item_ids = await asyncio.to_thread(
#                         self._add_file_sync,
#                         batch_id,  # ✅ Pass locked batch_id
#                         filename,
#                         content
#                     )
                
#                 if item_ids and len(item_ids) > 0:
#                     print(f" Successfully added {filename} with ID: {item_ids[0]} to batch {batch_id}")
                    
#                     # Only refresh if still on same batch
#                     # try:
#                     #     if self.client and self.state.batch_id == batch_id:
#                     #         with self.client:
#                     #             self.components['stats'].refresh()
#                     #             self.components['table'].refresh()
#                     #             self.components['bulk_edit'].refresh()
#                     #             ui.notify(f'OK {filename}', type='positive', timeout=1)
#                     #     elif self.state.batch_id != batch_id:
#                     #         print(f"! Skipping UI refresh - user switched batches")
#                     if self._is_client_valid() and self.state.batch_id == batch_id:
#                         try:
#                             with self.client:
#                                 self.components['stats'].refresh()
#                                 self.components['table'].refresh()
#                                 self.components['bulk_edit'].refresh()
#                                 ui.notify(f' {filename}', type='positive', timeout=1)
#                         except Exception as e:
#                             print(f"Note: UI refresh failed for {filename} (but file was added)")
#                     elif not self._is_client_valid():
#                         print(f"Note: Skipping UI refresh for {filename} - client no longer valid")
                    
#                     self.active_uploads.discard(upload_id)
                    
#                     # ✅ Unlock when all uploads complete
#                     if len(self.active_uploads) == 0:
#                         self.locked_batch_id = None
#                         print(f" UNLOCKED batch ID (all uploads complete)")
                        
#                         # ✅ Final refresh - only if client still valid
#                         if self._is_client_valid():
#                             try:
#                                 with self.client:
#                                     self.components['stats'].refresh()
#                                     self.components['table'].refresh()
#                                     self.components['bulk_edit'].refresh()
#                             except Exception:
#                                 pass
                    
#                     return
#                 else:
#                     raise Exception("add_files_to_batch returned empty list")
                
#             except Exception as e:
#                 error_msg = str(e)
#                 print(f"Attempt {attempt + 1} failed for {filename}: {error_msg}")
                
#                 if attempt < max_retries - 1:
#                     if "FOREIGN KEY" in error_msg:
#                         await asyncio.sleep(3.0)
#                     else:
#                         await asyncio.sleep(retry_delay * (2 ** attempt))
#                 else:
#                     print(f" FAILED after {max_retries} attempts: {filename}")
#                     self.failed_uploads.append({
#                         'filename': filename,
#                         'error': error_msg,
#                         'content': content,
#                         'batch_id': batch_id  # ✅ Store which batch this should go to
#                     })
                    
#                     try:
#                         ui.notify(f'Failed: {filename}', type='negative', timeout=5)
#                     except:
#                         pass
        
#         self.active_uploads.discard(upload_id)
        
#         # ✅ Unlock when all uploads complete
#         if len(self.active_uploads) == 0:
#             self.locked_batch_id = None
#             print(f" UNLOCKED batch ID (all uploads complete)")
    
#     def _add_file_sync(self, batch_id: str, filename: str, content: bytes) -> list:
#         """
#         Synchronous file addition with EXPLICIT batch_id.
#         """
#         try:
#             # ✅ Double-check batch exists before adding
#             batch = self.ctx.batch_service.get_batch_session(batch_id)
#             if not batch:
#                 raise ValueError(f"Batch {batch_id} does not exist!")
            
#             result = self.ctx.batch_service.add_files_to_batch(
#                 batch_id,  # ✅ Use explicit parameter
#                 [(filename, content)]
#             )
            
#             return result if result else []
                
#         except Exception as e:
#             print(f"_add_file_sync error for {filename} -> batch {batch_id}: {e}")
#             traceback.print_exc()
#             raise
    
#     def get_status(self):
#         """Get current upload status."""
#         from nicegui import app
        
#         lock_key = f'upload_lock_{self.client_id}'
#         locked = app.storage.client.get(lock_key) if lock_key in app.storage.client else None
        
#         return {
#             'active': len(self.active_uploads),
#             'failed': len(self.failed_uploads),
#             'locked_batch_id': locked or self.locked_batch_id
#         }
    
#     async def retry_failed(self, client):
#         """Retry all failed uploads to their original batch."""
#         if not self.failed_uploads:
#             try:
#                 with client:
#                     ui.notify('No failed uploads to retry', type='info')
#             except:
#                 pass
#             return
        
#         failed_copy = self.failed_uploads.copy()
#         self.failed_uploads.clear()
        
#         try:
#             with client:
#                 ui.notify(f'Retrying {len(failed_copy)} failed uploads...', type='info')
#         except:
#             pass
        
#         for item in failed_copy:
#             upload_id = f"{item['filename']}_retry"
#             self.active_uploads.add(upload_id)
            
#             # ✅ Use the original batch_id from failed upload
#             original_batch_id = item.get('batch_id', self.state.batch_id)
            
#             asyncio.create_task(
#                 self._process_file_background(
#                     item['filename'],
#                     item['content'],
#                     upload_id,
#                     original_batch_id  #  Retry to correct batch
#                 )
#             )

# def batch_screen(ctx, batch_id=None):
#     """Main batch processing screen - organized and optimized."""
    
#     # Add styles
#     ui.add_head_html('''
#     <style>
#     .batch-container {
#         # max-width: 1600px;
#         min-width: 1330px;
#         margin: 0 auto;
#     }

#     @keyframes fadeIn {
#     from { opacity: 0; transform: translateY(-10px); }
#     to { opacity: 1; transform: translateY(0); }
#     }
#     @keyframes fadeOut {
#         from { opacity: 1; transform: translateY(0); }
#         to { opacity: 0; transform: translateY(-10px); }
#     }
#     .animate-in { animation: fadeIn 0.3s ease-out; }
#     .animate-out { animation: fadeOut 0.3s ease-out; }
#     .fade-in { animation: fadeIn 0.3s ease-out; }
#     .fade-out { animation: fadeOut 0.3s ease-out; }
                        
#     </style>
#     ''')
    
#     ui.add_head_html("""
#         <script src="https://unpkg.com/gsap@3.12.5/dist/gsap.min.js"></script>
#         <script src="https://unpkg.com/gsap@3.12.5/dist/Draggable.min.js"></script>
#     """)

#     ui.add_body_html("""
#         <script>
#             function initDraggableClass() {
#                 Draggable.create(".draggable", {
#                     type: "x,y",
#                     dragClickables: false,
#                     allowEventDefault: true,
#                     bounds: "body"
#                 });
#             };
#             window.addEventListener("DOMContentLoaded", (event) => {
#                 gsap.registerPlugin(Draggable);
#                 initDraggableClass();
#             });
#         </script>
#     """)

#     # # Initialize or update state
#     # if not hasattr(batch_screen, 'state'):
#     #     batch_screen.state = BatchScreenState()
    
#     # if batch_id != batch_screen.state.batch_id:
#     #     batch_screen.state.reset(batch_id)
    
#     # # Load batch data
#     # batch = None
#     # if batch_screen.state.batch_id:
#     #     batch = ctx.batch_service.get_batch_session(batch_screen.state.batch_id)

#     from nicegui import app
    
#     if 'batch_screen_state' not in app.storage.client:
#         app.storage.client['batch_screen_state'] = BatchScreenState()

#     state = app.storage.client['batch_screen_state']

#     # Initialize/update batch_id for this tab
#     if batch_id and batch_id != state.batch_id:
#         state.reset(batch_id)
#         app.storage.client['current_batch_id'] = batch_id
#     elif batch_id is None and 'current_batch_id' in app.storage.client:
#         # Restore from client storage
#         state.batch_id = app.storage.client['current_batch_id']

#     # Load batch data
#     batch = None
#     if state.batch_id:
#         batch = ctx.batch_service.get_batch_session(state.batch_id)
    
            
#     # Create component references
#     components = {}
    
#     # def auto_calculate_corrosion_rates():
#     #     """Auto-calculate corrosion rates for selected files."""
#     #     if not state.selected_items:  # <- Fixed: batch_screen.state
#     #         ui.notify('Please select files first', type='warning')
#     #         return
        
#     #     batch = ctx.batch_service.get_batch_session(state.batch_id)  # <- Fixed
#     #     if not batch:
#     #         return
        
#     #     results = {
#     #         'success': [],
#     #         'skipped': [],
#     #         'errors': []
#     #     }
        
#     #     for item_id in state.selected_items:  # <- Fixed
#     #         item = next((i for i in batch.get('items', []) if i['id'] == item_id), None)
#     #         if not item:
#     #             continue
            
#     #         filename = item['filename']
            
#     #         try:
#     #             # Get preset data
#     #             # preset_name = item.get('preset_name', 'default')
#     #             # preset = ctx.batch_service.get_preset(state.batch_id, preset_name) or {}  # <- Fixed

#     #             # preset_name = item.get('preset_name', 'default')
#     #             # preset = ctx.batch_service.get_preset(state.batch_id, preset_name) or {}

#     #             # Get item's inputs
#     #             preset = ctx.batch_service.get_item_inputs(state.batch_id, item_id)

#     #             # other_items = [i for i in batch.get('items', [])
#     #             #             if i['id'] != item_id and i.get('preset_name') == preset_name]
#     #             # if other_items:
#     #             #     preset_name = f"calc_{item_id[:8]}"
#     #             #     preset = dict(preset)
#     #             #     ctx.batch_service.save_preset(state.batch_id, preset_name, preset)
#     #             #     ctx.batch_service.update_item_preset(state.batch_id, item_id, preset_name)
                
#     #             # Validation 1: Check years_service
#     #             years_service = preset.get('years_service', 0)
#     #             if not years_service or years_service <= 0:
#     #                 results['skipped'].append({
#     #                     'file': filename,
#     #                     'reason': 'Years in service is 0 or not set'
#     #                 })
#     #                 continue
                
#     #             # Get nominal wall in mm
#     #             nominal_wall_in = preset.get('nominal_wall_in', 0)
#     #             if not nominal_wall_in or nominal_wall_in <= 0:
#     #                 results['skipped'].append({
#     #                     'file': filename,
#     #                     'reason': 'Nominal wall thickness not set'
#     #                 })
#     #                 continue
                
#     #             nominal_wall_mm = nominal_wall_in * 25.4  # Convert to mm
                
#     #             # Load grid data
#     #             dataset_id = item.get('dataset_id')
#     #             if not dataset_id:
#     #                 results['skipped'].append({
#     #                     'file': filename,
#     #                     'reason': 'No grid data found'
#     #                 })
#     #                 continue
                
#     #             dataset = ctx.datasets.get(dataset_id)
#     #             if not dataset or dataset.df is None:
#     #                 results['skipped'].append({
#     #                     'file': filename,
#     #                     'reason': 'Could not load grid data'
#     #                 })
#     #                 continue
                
#     #             print(f"\nAuto-corrosion for {filename}:")
#     #             print(f"  Dataset shape: {dataset.df.shape}")
#     #             print(f"  Is compressed: {item.get('is_compressed', False)}")

#     #             #  Check what's actually IN the dataframe
#     #             print(f"  First 5 rows, first 5 data columns:")
#     #             print(dataset.df.iloc[:5, 1:6])  # Show actual data
#     #             print(f"  Data column names: {dataset.df.columns[1:6].tolist()}")

#     #             # Get grid values (skip first column which is typically labels)
#     #             grid = dataset.df.iloc[:, 1:].values.tolist()
                
#     #             # Apply minimum_real_value_mm filter if specified
#     #             min_filter = preset.get('minimum_real_value_mm', 0)
                

                
#     #             # Flatten grid and filter
#     #             all_values = []
#     #             sentinel_count  = 0
#     #             below_min_count = 0
#     #             total_valid_numeric = 0

             
                
#     #             MIN_REALISTIC_THICKNESS = 0.1  # mm - anything below this is noise/missing data
#     #             MAX_REALISTIC_THICKNESS = 100.0  # mm - anything above this is sentinel/error

#     #             for row in grid:
#     #                 for val in row:
#     #                     # Skip None/NaN
#     #                     if val is None or (isinstance(val, float) and np.isnan(val)):
#     #                         continue
                        
#     #                     try:
#     #                         float_val = float(val)
#     #                         total_valid_numeric += 1
                            
#     #                         #  Filter: Must be in realistic range (0.1mm to 100mm)
#     #                         if float_val < MIN_REALISTIC_THICKNESS or float_val > MAX_REALISTIC_THICKNESS:
#     #                             sentinel_count += 1
#     #                             continue
                            
#     #                         # Apply minimum filter if set
#     #                         if min_filter is not None and min_filter > 0:
#     #                             if float_val < min_filter:
#     #                                 below_min_count += 1
#     #                                 continue
                            
#     #                         # Value passed all filters
#     #                         all_values.append(float_val)
                            
#     #                     except (ValueError, TypeError):
#     #                         continue
                
#     #             print(f"  Total numeric values: {total_valid_numeric}")
#     #             print(f"  Filtered out {sentinel_count} sentinel/invalid values (>100mm or <0)")
#     #             print(f"  Filtered out {below_min_count} values below minimum filter")
#     #             print(f"  Valid values remaining: {len(all_values)}")
                
#     #             if all_values:
#     #                 print(f"  Value range: {min(all_values):.3f} - {max(all_values):.3f} mm")
                
                

#     #             # Validation 2: Check if we have values
#     #             if not all_values:
#     #                 results['skipped'].append({
#     #                     'file': filename,
#     #                     'reason': f'No valid grid values (checked {total_valid_numeric} cells, filtered {sentinel_count} sentinel + {below_min_count} below minimum)'
#     #                 })
#     #                 continue
                
#     #             # Get minimum measured thickness
#     #             t_min_measured = min(all_values)
                
#     #             # Calculate corrosion rate
#     #             calculated_rate = (nominal_wall_mm - t_min_measured) / years_service
                
#     #             # Validation 3: Check for negative rate
#     #             if calculated_rate < 0:
#     #                 results['skipped'].append({
#     #                     'file': filename,
#     #                     'reason': f'Negative corrosion rate (min thickness {t_min_measured:.3f} > nominal {nominal_wall_mm:.3f})'
#     #                 })
#     #                 continue
                
#     #             # # Update preset with calculated rate
#     #             # preset['corrosion_rate_lml_mm_per_yr'] = round(calculated_rate, 3)
                
#     #             # # Mark as modified if it was from a preset
#     #             # if preset.get('config_base_model'):
#     #             #     preset['config_is_modified'] = True
#     #             #     base_display = preset.get('config_display', 'Custom').replace(' [Modified]', '')
#     #             #     preset['config_display'] = f"{base_display} [Modified]"
                
#     #             # # Save preset
#     #             # ctx.batch_service.save_preset(state.batch_id, preset_name, preset)  # <- Fixed

#     #             # Build updates
#     #             updates = {'corrosion_rate_lml_mm_per_yr': round(calculated_rate, 3)}
                
#     #             # Mark as modified if it was from a preset
#     #             if preset.get('config_base_model'):
#     #                 updates['config_is_modified'] = True
#     #                 base_display = preset.get('config_display', 'Custom').replace(' [Modified]', '')
#     #                 updates['config_display'] = f"{base_display} [Modified]"
                
#     #             # Update item's inputs directly
#     #             ctx.batch_service.update_item_inputs(state.batch_id, item_id, updates)
                
#     #             # Mark as pending if was complete
#     #             if item['status'] in ['complete', 'error']:
#     #                 ctx.batch_service.update_item_status(state.batch_id, item_id, 'pending')
                
#     #             results['success'].append({
#     #                 'file': filename,
#     #                 'rate': calculated_rate,
#     #                 't_min': t_min_measured,
#     #                 'nominal': nominal_wall_mm
#     #             })
                
#     #         except Exception as e:
#     #             results['errors'].append({
#     #                 'file': filename,
#     #                 'error': str(e)
#     #             })
        
#     #     # Show summary
#     #     show_calculation_summary(results, context.client)
        
#     #     # Refresh table
#     #     components['table'].refresh()

   
#     async def compress_selected_grids(ctx, components, client):  #  Add client parameter
#         """Compress grids for all selected files - with operation lock."""
        
#         if not state.selected_items:
#             ui.notify('No files selected', type='warning')
#             return
        
#         # Check if already running
#         if hasattr(state, 'compression_running') and state.compression_running:
#             ui.notify('Compression already in progress', type='warning')
#             return
        
#         batch = ctx.batch_service.get_batch_session(state.batch_id)
#         if not batch:
#             return
        
#         results = {
#             'success': [],
#             'skipped_not_csv': [],
#             'skipped_compressed': [],
#             'errors': []
#         }
        
#         # Set lock flag
#         state.compression_running = True
        
#         # ✅ Use the captured client context
#         with client:
#             with ui.dialog().props('persistent') as progress_dialog, ui.card():
#                 ui.label('Compressing Grids...').classes('text-lg font-semibold mb-4')
#                 progress_label = ui.label('Preparing...')

#                 with ui.linear_progress(value=0, show_value=False, size='2em').props('instant-feedback') as progress_bar:
#                     percentage_label = ui.label('0%').classes('text-lg text-white font-bold absolute-center')
                
#                 with ui.row().classes('items-center gap-2 mt-2'):
#                     ui.icon('lock', size='sm').classes('text-orange-600')
#                     ui.label('Operation in progress - please wait').classes('text-sm text-gray-600')
                
#                 count_label = ui.label('0 / 0').classes('text-sm text-gray-500 mt-2')
        
#         progress_dialog.open()
        
#         try:
#             total = len(state.selected_items)
#             processed = 0
            
#             for item_id in state.selected_items:
#                 item = next((i for i in batch['items'] if i['id'] == item_id), None)
#                 if not item:
#                     continue
                
#                 filename = item['filename']
#                 processed += 1
                
#                 # Update progress
#                 progress_value = processed / total
#                 progress_bar.set_value(progress_value)
#                 percentage_label.set_text(f'{progress_value * 100:.0f}%')  # Shows "33%" inside the bar
#                 count_label.set_text(f'{processed} / {total}')

#                 progress_label.set_text(f'Processing: {filename}')
#                 # progress_bar.set_value((processed / total) * 100) 
#                 # count_label.set_text(f'{processed} / {total}')
#                 # count_label.set_text(f'{processed} / {total}')
#                 # progress_bar.set_value(processed / total)
#                 await asyncio.sleep(0.1)
                
#                 try:
#                     if not filename.lower().endswith('.csv'):
#                         results['skipped_not_csv'].append({
#                             'file': filename,
#                             'reason': 'Not a CSV file'
#                         })
#                         continue
                    
#                     if ctx.batch_service.is_item_compressed(state.batch_id, item_id):
#                         results['skipped_compressed'].append({
#                             'file': filename,
#                             'reason': 'Already compressed'
#                         })
#                         continue
                    
#                     dataset_id = item['dataset_id']
#                     dataset = ctx.datasets.get(dataset_id)
#                     original_size = f"{dataset.df.shape[0]}×{dataset.df.shape[1]}"
                    
#                     # Run compression in background thread
#                     new_hash, pipe_type = await asyncio.to_thread(
#                         ctx.datasets.compress_dataset,
#                         dataset_id
#                     )
                    
#                     dataset = ctx.datasets.get(dataset_id)
#                     compressed_size = f"{dataset.df.shape[0]}×{dataset.df.shape[1]}"
                    
#                     ctx.batch_service.mark_item_compressed(
#                         state.batch_id, 
#                         item_id,
#                         original_size,
#                         compressed_size
#                     )
                    
#                     if item['status'] in ['complete', 'error']:
#                         ctx.batch_service.update_item_status(state.batch_id, item_id, 'pending')
                    
#                     results['success'].append({
#                         'file': filename,
#                         'pipe_type': pipe_type,
#                         'original': original_size,
#                         'compressed': compressed_size
#                     })
                    
#                 except Exception as e:
#                     results['errors'].append({
#                         'file': filename,
#                         'error': str(e)
#                     })
#                     traceback.print_exc()
            
#             progress_label.set_text('Compression complete!')
#             progress_bar.set_value(1.0)
#             await asyncio.sleep(0.5)
            
#         finally:
#             state.compression_running = False
#             progress_dialog.close()
        
#         show_compression_summary(results, client)
#         refresh_all(components)


#     def show_compression_summary(results,client):
#         """Show summary dialog with professional centered design."""
#         success_count = len(results['success'])
#         skip_csv_count = len(results['skipped_not_csv'])
#         skip_compressed_count = len(results['skipped_compressed'])
#         error_count = len(results['errors'])

#         with client:
#             with ui.dialog() as dialog, ui.card().classes('w-[700px]'):
#                 # Header with close button
#                 with ui.row().classes('items-center justify-between w-full mb-6'):
#                     ui.label('Compression Results').classes('text-xl font-semibold')
#                     ui.button(icon='close', on_click=dialog.close).props('flat round dense')
                
#                 # ✅ Centered summary statistics in a ROW (not grid)
#                 with ui.row().classes('justify-center gap-4 mb-6 w-full'):
#                     if success_count > 0:
#                         with ui.card().classes('p-4 bg-green-50 border border-green-200 min-w-[140px]'):
#                             with ui.column().classes('items-center gap-2'):
#                                 ui.icon('check_circle', size='40px').classes('text-green-600')
#                                 ui.label(str(success_count)).classes('text-3xl font-bold text-green-700')
#                                 ui.label('Compressed').classes('text-sm text-green-600 font-medium')
                    
#                     if skip_csv_count > 0:
#                         with ui.card().classes('p-4 bg-blue-50 border border-blue-200 min-w-[140px]'):
#                             with ui.column().classes('items-center gap-2'):
#                                 ui.icon('description', size='40px').classes('text-blue-600')
#                                 ui.label(str(skip_csv_count)).classes('text-3xl font-bold text-blue-700')
#                                 ui.label('Non-CSV').classes('text-sm text-blue-600 font-medium')
                    
#                     if skip_compressed_count > 0:
#                         with ui.card().classes('p-4 bg-gray-50 border border-gray-200 min-w-[140px]'):
#                             with ui.column().classes('items-center gap-2'):
#                                 ui.icon('done_all', size='40px').classes('text-gray-600')
#                                 ui.label(str(skip_compressed_count)).classes('text-3xl font-bold text-gray-700')
#                                 ui.label('Already Done').classes('text-sm text-gray-600 font-medium')
                    
#                     if error_count > 0:
#                         with ui.card().classes('p-4 bg-red-50 border border-red-200 min-w-[140px]'):
#                             with ui.column().classes('items-center gap-2'):
#                                 ui.icon('error', size='40px').classes('text-red-600')
#                                 ui.label(str(error_count)).classes('text-3xl font-bold text-red-700')
#                                 ui.label('Errors').classes('text-sm text-red-600 font-medium')
                
#                 ui.separator().classes('mb-4')
                
#                 # Tabs with better styling
#                 with ui.tabs().classes('w-full bg-gray-50 rounded-lg') as tabs:
#                     success_tab = ui.tab('Compressed', icon='check_circle')
#                     skipped_tab = ui.tab('Skipped', icon='info')
#                     errors_tab = ui.tab('Errors', icon='error')
                
#                 with ui.tab_panels(tabs, value=success_tab).classes('w-full min-h-[300px]'):
#                     # ✅ Success panel with better layout
#                     with ui.tab_panel(success_tab).classes('p-4'):
#                         if results['success']:
#                             with ui.column().classes('gap-3 max-h-[350px] overflow-y-auto'):
#                                 for item in results['success']:
#                                     with ui.card().classes('w-full p-4 bg-white border border-green-200 hover:shadow-md transition-shadow'):
#                                         with ui.row().classes('items-center justify-between w-full gap-4'):
#                                             # Left side - file info
#                                             with ui.row().classes('items-center gap-3 flex-grow'):
#                                                 ui.icon('check_circle', size='24px').classes('text-green-600')
#                                                 with ui.column().classes('gap-0.5'):
#                                                     ui.label(item['file']).classes('font-semibold text-gray-800')
#                                                     ui.label(f"Type: {item['pipe_type']}").classes('text-xs text-gray-500')
                                            
#                                             # Right side - compression info
#                                             with ui.column().classes('items-end gap-1'):
#                                                 with ui.row().classes('items-center gap-2 bg-green-50 px-3 py-1 rounded'):
#                                                     ui.label(item['original']).classes('text-sm font-mono text-gray-700')
#                                                     ui.icon('arrow_forward', size='16px').classes('text-green-600')
#                                                     ui.label(item['compressed']).classes('text-sm font-mono text-green-700 font-bold')
                                                
#                                                 # Reduction percentage
#                                                 try:
#                                                     orig_rows, orig_cols = map(int, item['original'].split('×'))
#                                                     comp_rows, comp_cols = map(int, item['compressed'].split('×'))
#                                                     reduction = (1 - (comp_rows * comp_cols) / (orig_rows * orig_cols)) * 100
#                                                     ui.label(f'↓ {reduction:.0f}% smaller').classes('text-xs text-green-600 font-medium')
#                                                 except:
#                                                     pass
#                         else:
#                             # ✅ Better empty state
#                             with ui.column().classes('items-center justify-center py-16 w-full'):
#                                 ui.icon('check_circle_outline', size='64px').classes('text-gray-300 mb-3')
#                                 ui.label('No files were compressed').classes('text-lg text-gray-500')
#                                 ui.label('All selected files were already compressed or skipped').classes('text-sm text-gray-400 mt-1')
                    
#                     # ✅ Skipped panel
#                     with ui.tab_panel(skipped_tab).classes('p-4'):
#                         all_skipped = results['skipped_not_csv'] + results['skipped_compressed']
#                         if all_skipped:
#                             with ui.column().classes('gap-3 max-h-[350px] overflow-y-auto'):
#                                 for item in all_skipped:
#                                     with ui.card().classes('w-full p-4 bg-white border border-gray-200'):
#                                         with ui.row().classes('items-center gap-3'):
#                                             ui.icon('info', size='24px').classes('text-gray-600')
#                                             with ui.column().classes('gap-0.5 flex-grow'):
#                                                 ui.label(item['file']).classes('font-semibold text-gray-800')
#                                                 ui.label(item['reason']).classes('text-sm text-gray-600')
#                         else:
#                             with ui.column().classes('items-center justify-center py-16 w-full'):
#                                 ui.icon('done_all', size='64px').classes('text-gray-300 mb-3')
#                                 ui.label('No files were skipped').classes('text-lg text-gray-500')
                    
#                     # ✅ Errors panel
#                     with ui.tab_panel(errors_tab).classes('p-4'):
#                         if results['errors']:
#                             with ui.column().classes('gap-3 max-h-[350px] overflow-y-auto'):
#                                 for item in results['errors']:
#                                     with ui.card().classes('w-full p-4 bg-white border border-red-200'):
#                                         with ui.row().classes('items-start gap-3'):
#                                             ui.icon('error', size='24px').classes('text-red-600 mt-0.5')
#                                             with ui.column().classes('gap-1 flex-grow'):
#                                                 ui.label(item['file']).classes('font-semibold text-gray-800')
#                                                 with ui.card().classes('bg-red-50 p-2 mt-1 border-l-4 border-red-400'):
#                                                     ui.label(item['error']).classes('text-sm text-red-700 font-mono')
#                         else:
#                             with ui.column().classes('items-center justify-center py-16 w-full'):
#                                 ui.icon('check_circle', size='64px').classes('text-gray-300 mb-3')
#                                 ui.label('No errors occurred').classes('text-lg text-gray-500')
#                                 ui.label('All operations completed successfully').classes('text-sm text-gray-400 mt-1')
            
#             dialog.open()
            
#     # def show_calculation_summary(results,client):
#     #     """Show summary dialog of auto-calculation results."""
#     #     success_count = len(results['success'])
#     #     skip_count = len(results['skipped'])
#     #     error_count = len(results['errors'])
        
#     #     with client:
#     #         with ui.dialog() as dialog, ui.card().classes('w-[600px]'):
#     #             ui.label('Auto-Calculation Results').classes('text-lg font-semibold mb-4')
                
#     #             # Summary chips
#     #             with ui.row().classes('gap-2 mb-4'):
#     #                 if success_count > 0:
#     #                     ui.chip(f'{success_count} Updated', icon='check_circle', color='green')
#     #                 if skip_count > 0:
#     #                     ui.chip(f'{skip_count} Skipped', icon='warning', color='orange')
#     #                 if error_count > 0:
#     #                     ui.chip(f'{error_count} Errors', icon='error', color='red')
                
#     #             # Detailed results in tabs
#     #             with ui.tabs().classes('w-full') as tabs:
#     #                 success_tab = ui.tab('Success', icon='check_circle')
#     #                 skipped_tab = ui.tab('Skipped', icon='warning') 
#     #                 errors_tab = ui.tab('Errors', icon='error')
                
#     #             with ui.tab_panels(tabs, value=success_tab).classes('w-full'):
#     #                 with ui.tab_panel(success_tab):
#     #                     if results['success']:
#     #                         with ui.column().classes('gap-2 max-h-[400px] overflow-y-auto'):
#     #                             for item in results['success']:
#     #                                 with ui.card().classes('w-full bg-green-50'):
#     #                                     ui.label(item['file']).classes('font-medium')
#     #                                     ui.label(f"Calculated rate: {item['rate']:.3f} mm/yr").classes('text-sm text-gray-700')
#     #                                     ui.label(f"Min measured: {item['t_min']:.3f} mm | Nominal: {item['nominal']:.3f} mm").classes('text-xs text-gray-500')
#     #                     else:
#     #                         ui.label('No files were successfully updated').classes('text-gray-500')
                    
#     #                 with ui.tab_panel(skipped_tab):
#     #                     if results['skipped']:
#     #                         with ui.column().classes('gap-2 max-h-[400px] overflow-y-auto'):
#     #                             for item in results['skipped']:
#     #                                 with ui.card().classes('w-full bg-orange-50'):
#     #                                     ui.label(item['file']).classes('font-medium')
#     #                                     ui.label(f"Reason: {item['reason']}").classes('text-sm text-gray-700')
#     #                     else:
#     #                         ui.label('No files were skipped').classes('text-gray-500')
                    
#     #                 with ui.tab_panel(errors_tab):
#     #                     if results['errors']:
#     #                         with ui.column().classes('gap-2 max-h-[400px] overflow-y-auto'):
#     #                             for item in results['errors']:
#     #                                 with ui.card().classes('w-full bg-red-50'):
#     #                                     ui.label(item['file']).classes('font-medium')
#     #                                     ui.label(f"Error: {item['error']}").classes('text-sm text-gray-700')
#     #                     else:
#     #                         ui.label('No errors occurred').classes('text-gray-500')
                
#     #             ui.button('Close', on_click=dialog.close).props('outline').classes('mt-4')
            
#     #         dialog.open()

#     # async def run_all_pending():
#     #     """Run all pending files with selected worker count."""
#     #     if not state.batch_id:
#     #         ui.notify('No batch session', type='warning')
#     #         return
        
#     #     try:
#     #         batch = ctx.batch_service.get_batch_session(state.batch_id)
#     #         pending_count = sum(1 for item in batch.get('items', []) 
#     #                         if item.get('status') == 'pending')
            
#     #         if pending_count == 0:
#     #             ui.notify('No pending files to process', type='info')
#     #             return
            
#     #         ui.notify(f'Processing {pending_count} files with {workers_knob.value} workers...', type='info')
            
#     #         results = await run_batch_processing(
#     #             ctx, state, int(workers_knob.value)
#     #         )
            
#     #         refresh_all(components)
            
#     #         success_count = sum(1 for r in results if r[2] is None)
#     #         error_count = sum(1 for r in results if r[2] is not None)
            
#     #         if error_count > 0:
#     #             ui.notify(f'Processed: {success_count} successful, {error_count} errors', 
#     #                     type='warning', timeout=5)
#     #         else:
#     #             ui.notify(f'OK Successfully processed {success_count} files', 
#     #                     type='positive', timeout=5)
                
#     #     except Exception as e:
#     #         print(f"Processing error: {e}")
#     #         import traceback
#     #         traceback.print_exc()
#     #         ui.notify(f'Processing failed: {str(e)}', type='negative')

#     # async def run_selected():
#     #     """Run selected files with selected worker count."""
#     #     if not state.selected_items:
#     #         ui.notify('No files selected', type='warning')
#     #         return
        
#     #     try:
#     #         # Mark selected as pending
#     #         for item_id in state.selected_items:
#     #             ctx.batch_service.update_item_status(state.batch_id, item_id, 'pending')
            
#     #         ui.notify(f'Processing {len(state.selected_items)} files with {workers_knob.value} workers...', type='info')
            
#     #         results = await run_batch_processing(
#     #             ctx, state, int(workers_knob.value)
#     #         )
            
#     #         state.selected_items.clear()
#     #         refresh_all(components)
            
#     #         success_count = sum(1 for r in results if r[2] is None)
#     #         if success_count > 0:
#     #             ui.notify(f'OK Successfully processed {success_count} files', type='positive')
                
#     #     except Exception as e:
#     #         print(f"Selected processing error: {e}")
#     #         ui.notify(f'Processing failed: {str(e)}', type='negative')


#     async def run_all_pending():
#         """Run all pending files."""
#         if not state.batch_id:
#             ui.notify('No batch session', type='warning')
#             return
        
#         try:
#             batch = ctx.batch_service.get_batch_session(state.batch_id)
#             pending_count = sum(1 for item in batch.get('items', []) 
#                             if item.get('status') == 'pending')
            
#             if pending_count == 0:
#                 ui.notify('No pending files to process', type='info')
#                 return
            
#             # No workers param - auto-tuned
#             results = await run_batch_processing(ctx, state)
            
#             refresh_all(components)
            
#             success_count = sum(1 for r in results if r[2] is None)
#             error_count = sum(1 for r in results if r[2] is not None)
            
#             if error_count > 0:
#                 ui.notify(f'Processed: {success_count} successful, {error_count} errors', 
#                         type='warning', timeout=5)
#             else:
#                 ui.notify(f'OK Successfully processed {success_count} files', 
#                         type='positive', timeout=5)
                
#         except Exception as e:
#             print(f"Processing error: {e}")
#             traceback.print_exc()
#             ui.notify(f'Processing failed: {str(e)}', type='negative')

#     async def run_selected():
#         """Run selected files."""
#         if not state.selected_items:
#             ui.notify('No files selected', type='warning')
#             return
        
#         try:
#             for item_id in state.selected_items:
#                 ctx.batch_service.update_item_status(state.batch_id, item_id, 'pending')
            
#             # No workers param - auto-tuned  
#             results = await run_batch_processing(ctx, state)
            
#             state.selected_items.clear()
#             refresh_all(components)
            
#             success_count = sum(1 for r in results if r[2] is None)
#             if success_count > 0:
#                 ui.notify(f'OK Successfully processed {success_count} files', type='positive')
                
#         except Exception as e:
#             print(f"Selected processing error: {e}")
#             ui.notify(f'Processing failed: {str(e)}', type='negative')
            
#     # Build UI
#     # create_header(ctx, batch, state)
#     import_dialog = create_header(ctx, batch, state)
    
#     # Main content area
#     with ui.column().classes('w-full min-h-screen bg-gray-50'):
#         with ui.element('div').classes('batch-container py-6 px-4'):
            
#             # Check for empty state
#             if not state.batch_id:
#                 # show_empty_state(ctx)
#                 show_empty_state(ctx, import_dialog)
#                 return
            
#             # Stats panel
#             stats_container = ui.row().classes('gap-4 mb-6 w-full')
#             components['stats'] = StatsPanel(ctx, state, stats_container)
#             components['stats'].refresh()
            
#             # with ui.column().classes('w-full').style(' max-width: 1600px; margin: 0 auto'):

#             # Main table card
#             # with ui.card().classes('w-full mb-6 p-4'):
#             with ui.element('div').classes('w-full mb-6 '):
                
#                 # Main table section - single unified card
#                 with ui.card().classes('w-full mb-4 p-4'):
#                     with ui.row().classes('items-center gap-4 w-full justify-between'):
#                         # Left side - main controls
#                         with ui.row().classes('items-center gap-4'):
#                             ui.label('Batch Files').classes('text-lg font-semibold text-gray-900')
                            
#                             # Refresh button
#                             ui.button(icon='refresh').props('flat round dense').on(
#                                 'click', lambda: refresh_all(components)
#                             ).tooltip('Refresh')
                            
#                             # ui.button(icon='calculate').props('flat dense').tooltip(
#                             #     'Auto-calculate corrosion rate from grid data'
#                             # ).on('click', auto_calculate_corrosion_rates)
#                             # ui.label('Auto-Corrosion').classes('text-sm text-gray-600')
#                             ui.button(icon='calculate').props('flat dense').tooltip(
#                                 'Auto-calculate corrosion rate from grid data'
#                             ).on('click', lambda: asyncio.create_task(
#                                 run_auto_corrosion(ctx, state, components, context.client)
#                             ))
#                             ui.label('Auto-Corrosion').classes('text-sm text-gray-600')

                            
#                             # ui.button(icon='compress').props('flat dense color=orange').tooltip(
#                             #     'Compress selected file grid (MT: 164->64, CK: 60->45, BR: 53->45)'
#                             # ).on('click', lambda: compress_selected_grids(ctx, components))  
#                             # ui.label('Compress').classes('text-sm text-orange-600')
#                             # Store button reference
#                             compress_btn = ui.button(icon='compress').props('flat dense color=orange').tooltip(
#                                 'Compress selected file grid (MT: 164->64, CK: 60->45, BR: 53->45)'
#                             ).on('click', lambda: asyncio.create_task(
#                                 compress_selected_grids(ctx, components, context.client)  # ✅ Pass client
#                             ))

#                             ui.label('Compress').classes('text-sm text-orange-600')

#                             # Timer for button state
#                             def update_compress_button():
#                                 if hasattr(state, 'compression_running') and state.compression_running:
#                                     compress_btn.disable()
#                                 else:
#                                     compress_btn.enable()

#                             ui.timer(0.5, update_compress_button)
                                                        
#                             ui.separator().props('vertical')

#                             # View toggle
#                             # toggle = ui.toggle(
#                             #     ['inputs', 'results', 'cleanliness'], 
#                             #     value=state.view_mode
#                             # ).props('dense')
#                             toggle = ui.toggle(
#                                 {
#                                     'inputs': ' Inputs',
#                                     'results': ' Results', 
#                                     'cleanliness': ' Quality'
#                                 },
#                                 value=state.view_mode
#                             ).props('spread no-caps dense ').classes('w-80')
                            
                           
                        
#                         # Right side - Export button
#                         with ui.row().classes('items-center gap-2'):
#                             def export_to_excel():
#                                 if not state.batch_id:
#                                     ui.notify('No batch session', type='warning')
#                                     return
                                
#                                 try:
#                                     from app.services.export_service import ExportService
#                                     from datetime import datetime
#                                     from pathlib import Path
                                    
#                                     # export_service = ExportService(ctx.batch_service)
#                                     export_service = ExportService(ctx.batch_service, ctx.datasets, ctx.cleanliness_cache)
#                                     downloads = Path.home() / 'Downloads'
                                    
#                                     batch = ctx.batch_service.get_batch_session(state.batch_id)
#                                     batch_name = batch.get('name', 'batch') if batch else 'batch'
#                                     safe_name = "".join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in batch_name)
                                    
#                                     output_path = export_service.export_batch_to_excel(
#                                         state.batch_id,
#                                         downloads / f"{safe_name}_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
#                                     )
                                    
#                                     ui.notify(f'OK Exported to {output_path.name}', type='positive', timeout=5)
                                    
#                                     # Open file location
#                                     import os
#                                     import platform
#                                     if platform.system() == 'Windows':
#                                         os.startfile(output_path.parent)
#                                     elif platform.system() == 'Darwin':
#                                         os.system(f'open "{output_path.parent}"')
#                                     else:
#                                         os.system(f'xdg-open "{output_path.parent}"')
                                    
#                                 except Exception as e:
#                                     print(f"Export error: {e}")
#                                     import traceback
#                                     traceback.print_exc()
#                                     ui.notify(f'Export failed: {str(e)}', type='negative')
                            
#                             ui.button('Export to Excel', icon='download', on_click=export_to_excel).props('outline color=green')
#                             # ui.button('Share Package', icon='ios_share', on_click=export_package).props('outline color=indigo')
#                     # # Table container
#                     # table_container = ui.element('div')
                        
#                 # Table container
#                 table_container = ui.element('div')

#                 # with ui.element('div').classes('fixed bottom-6 right-6 z-50 draggable'):  # <- Added 'draggable' class
#                 #     with ui.card().classes('shadow-2xl p-3'):
#                 #         with ui.column().classes('items-center gap-2'):
#                 #             # Drag handle
#                 #             with ui.row().classes('items-center justify-center gap-2 w-full'):
#                 #                 ui.icon('drag_indicator', size='sm').classes('text-gray-400')
                            
#                 #             # Workers knob
#                 #             workers_knob = ui.knob(
#                 #                 value=4, 
#                 #                 min=1, 
#                 #                 max=8, 
#                 #                 step=1,
#                 #                 show_value=True,
#                 #                 color='primary'
#                 #             ).props('size="60px"').tooltip('Parallel Workers')
                            
#                 #             ui.label('Workers').classes('text-xs text-gray-600')
                            
#                 #             # FAB
#                 #             with ui.fab('play_arrow', color='green', direction='down'):
#                 #                 ui.fab_action('playlist_play', on_click=run_all_pending).props('label="Pending"')
#                 #                 ui.fab_action('play_circle_outline', on_click=run_selected).props('label="Selected"')

#                 with ui.element('div').classes('fixed bottom-6 right-6 z-50'):
#                     with ui.column().classes('items-center gap-2'):
#                         with ui.fab('play_arrow', color='green'):
#                             ui.fab_action('playlist_play', on_click=run_all_pending).props('label="All Pending"')
#                             ui.fab_action('check_circle', on_click=run_selected).props('label="Selected Only"')

#                 # Reinitialize draggable after a short delay to ensure element is rendered
#                 ui.timer(0.5, lambda: ui.run_javascript('initDraggableClass();'), once=True)
                
            
                                
#             # Bulk edit panel
#             # bulk_edit_container = ui.element('div').classes('mb-6')
#             bulk_edit_container = ui.element('div').classes('mb-6 w-full')
#             components['bulk_edit'] = BulkEditPanel(ctx, state, bulk_edit_container)
            
#             # Initialize table
#             components['table'] = BatchTable(ctx, state, table_container)
#             components['table'].on_data_change = lambda: refresh_all(components)
#             # Setup event handlers
#             setup_event_handlers(ctx, state, components, toggle)
            
#             # Initial refresh
#             refresh_all(components)
            
#             # Processing controls
#             create_control_panels(ctx, state, components)
            
#             # Smart refresh timer - only when processing
#             setup_smart_refresh(ctx, state, components)


# def create_header(ctx, batch, state):
#     """Create header section."""
#     async def handle_import(e):
#         from app.services.sharing_service import SharingService
#         try:
#             content = e.content.read() if hasattr(e.content, 'read') else e.content
#             tmp = Path(tempfile.mktemp(suffix='.corr'))
#             tmp.write_bytes(content)
#             sharing = SharingService(ctx)
#             result = sharing.import_package(tmp)
#             tmp.unlink(missing_ok=True)
#             import_dialog.close()
#             ui.notify(f"Imported: {result['name']} ({result.get('items_imported', 0)} items)", type='positive')
#             ui.navigate.to(f'/corrosion/lml/batch/{result["batch_id"]}')
#         except Exception as ex:
#             ui.notify(f'Import failed: {ex}', type='negative')    

#     def export_package():
#         if not state.batch_id:
#             ui.notify('No batch loaded', type='warning')
#             return
#         try:
#             from app.services.sharing_service import SharingService
#             sharing = SharingService(ctx)
#             zip_path = sharing.export_batch(state.batch_id, Path.home() / 'Downloads')
#             size_kb = zip_path.stat().st_size / 1024
#             ui.notify(f'Exported: {zip_path.name} ({size_kb:.0f} KB)', type='positive')
#             import platform, os
#             if platform.system() == 'Windows':
#                 os.startfile(zip_path.parent)
#             elif platform.system() == 'Darwin':
#                 os.system(f'open "{zip_path.parent}"')
#             else:
#                 os.system(f'xdg-open "{zip_path.parent}"')
#         except Exception as e:
#             ui.notify(f'Export failed: {e}', type='negative')
            
#     with ui.header().classes('bg-white shadow-sm border-b'):
#         with ui.row().classes('w-full items-center justify-between px-6'):
#             with ui.row().classes('items-center gap-3'):
#                 ui.button(icon='arrow_back', on_click=lambda: ui.navigate.to('/')).props('flat round')
#                 ui.icon('batch_prediction').classes('text-2xl text-indigo-600')
#                 ui.label('Batch Processing').classes('text-xl font-bold text-gray-900')
#                 if batch:
#                     ui.label(f'- {batch["name"]}').classes('text-xl text-indigo-600')
            
#             with ui.row().classes('gap-2'):
                
#                 # ui.button('Export', icon='ios_share',
#                 #     on_click=export_package
#                 # ).props('outline')

#                 # ui.button('Import', icon='file_upload',
#                 #     on_click=open_import_dialog
#                 # ).props('outline')
                
#                 # ui.button('Browse', icon='folder_open',
#                 #     on_click=lambda: show_batch_browser(
#                 #         ctx, 
#                 #         lambda bid: ui.navigate.to(f'/corrosion/lml/batch/{bid}'),
#                 #         current_batch_id=state.batch_id  # Pass current batch
#                 #     )
#                 # ).props('flat')
                
#                 # ui.button('New Batch', icon='add_circle',
#                 #     on_click=lambda: create_new_batch_dialog(
#                 #         ctx,
#                 #         lambda bid: ui.navigate.to(f'/corrosion/lml/batch/{bid}')
#                 #     )
#                 # ).props('unelevated').classes('bg-indigo-600')

#                 with ui.dialog() as import_dialog, ui.card().classes('w-96 p-6'):
#                     with ui.column().classes('w-full items-center gap-4'):
#                         # ui.icon('file_upload', size='2rem').classes('text-indigo-500')
#                         ui.label('Import Batch Package').classes('text-lg font-semibold')
#                         ui.upload(
#                             label='Select .corr file',
#                             auto_upload=True,
#                             on_upload=handle_import,
#                             max_files=1,
#                         ).props('accept=".corr,.zip" flat bordered').classes('w-full')
#                         ui.button('Cancel', on_click=import_dialog.close).props('flat color=grey')

#                 ui.button('Browse', icon='folder_open',
#                     on_click=lambda: show_batch_browser(
#                         ctx,
#                         lambda bid: ui.navigate.to(f'/corrosion/lml/batch/{bid}'),
#                         current_batch_id=state.batch_id
#                     )
#                 ).props('flat')

#                 ui.button('New Batch', icon='add_circle',
#                     on_click=lambda: create_new_batch_dialog(
#                         ctx,
#                         lambda bid: ui.navigate.to(f'/corrosion/lml/batch/{bid}')
#                     )
#                 ).props('unelevated').classes('bg-indigo-600')

#                 with ui.button(icon='more_vert').props('flat round dense'):
#                     with ui.menu():
#                         ui.menu_item('Import Package', on_click=import_dialog.open)
#                         if state.batch_id:
#                             ui.menu_item('Export Package', on_click=export_package)

#     return import_dialog


# def show_empty_state(ctx,import_dialog):
#     """Show empty state when no batch selected."""
#     with ui.column().classes('items-center justify-center py-24'):
#         ui.icon('batch_prediction').classes('text-6xl text-gray-300 mb-4')
#         ui.label('No Batch Session Active').classes('text-2xl text-gray-600 mb-2')
#         ui.label('Create a new batch or browse existing ones').classes('text-gray-500 mb-6')
        
#         with ui.row().classes('gap-3'):
#             ui.button('Create New Batch', icon='add',
#                 on_click=lambda: create_new_batch_dialog(
#                     ctx,
#                     lambda bid: ui.navigate.to(f'/corrosion/lml/batch/{bid}')
#                 )
#             ).props('unelevated').classes('bg-indigo-600')
            
#             ui.button('Browse Existing', icon='folder_open',
#                 on_click=lambda: show_batch_browser(
#                     ctx,
#                     lambda bid: ui.navigate.to(f'/corrosion/lml/batch/{bid}')
#                 )
#             ).props('outline')

#             ui.button('Import Package', icon='file_upload',
#                 on_click=import_dialog.open
#             ).props('outline')


# # def setup_event_handlers(ctx, state, components, toggle, select_all_btn, clear_selection_btn):
# def setup_event_handlers(ctx, state, components, toggle):
#     """Setup all event handlers with proper initialization."""
    
#     # def on_view_change(e):
#     #     # Extract value from toggle event
#     #     if isinstance(e.args, list) and len(e.args) > 1:
#     #         value = e.args[1]['label']
#     #     else:
#     #         value = e.args
        
#     #     state.view_mode = value
#     #     components['table'].refresh(on_selection_change=on_selection_change)

#     # async def on_view_change(e):
#     #     # Extract value from toggle event
#     #     if isinstance(e.args, list) and len(e.args) > 1:
#     #         value = e.args[1]['label']
#     #     else:
#     #         value = e.args
        
#     #     state.view_mode = value
        
#     #     # Pre-calculate cleanliness with progress dialog when switching to that tab
#     #     if value == 'cleanliness':
#     #         await prefetch_cleanliness_if_needed(
#     #             ctx, 
#     #             state.batch_id, 
#     #             lambda: components['table'].refresh(on_selection_change=on_selection_change)
#     #         )
#     #     else:
#     #         components['table'].refresh(on_selection_change=on_selection_change)

#     client = context.client

#     # async def on_view_change(e):
#     #     # Format: e.args = [index, {'value': index, 'label': 'results'}]
#     #     # Extract label from second element
#     #     if isinstance(e.args, list) and len(e.args) >= 2 and isinstance(e.args[1], dict):
#     #         value = e.args[1].get('label')
#     #     else:
#     #         value = e.args
        
#     #     # Validate it's a valid view mode
#     #     valid_modes = ['inputs', 'results', 'cleanliness']
#     #     if value not in valid_modes:
#     #         print(f"WARNING: Invalid view mode '{value}', ignoring")
#     #         return
        
#     #     state.view_mode = value
        
#     #     # Refresh table for the new view mode
#     #     components['table'].refresh(on_selection_change=on_selection_change)
        
#     #     # If cleanliness view, start background calculation
#     #     if value == 'cleanliness':
#     #         from app.screens.components.cleanliness_prefetch import prefetch_cleanliness_if_needed
            
#     #         def refresh_table():
#     #             if state.view_mode == 'cleanliness':
#     #                 components['table'].refresh(on_selection_change=on_selection_change)
            
#     #         asyncio.create_task(
#     #             prefetch_cleanliness_if_needed(
#     #                 ctx, 
#     #                 state.batch_id,
#     #                 client,
#     #                 state,
#     #                 on_complete=refresh_table,
#     #                 table_refresh=refresh_table
#     #             )
#     #         )

#     async def on_view_change(e):
#         # Format with dict: e.args = ['results', {'value': 'results', 'label': ' Results'}]
#         # Format with list: e.args = [1, {'value': 1, 'label': 'results'}]
        
#         if isinstance(e.args, list) and len(e.args) >= 2 and isinstance(e.args[1], dict):
#             # Use 'value' (the key) not 'label' (the display text)
#             value = e.args[1].get('value')
            
#             # If value is an index (list toggle), convert to string
#             if isinstance(value, int):
#                 modes = ['inputs', 'results', 'cleanliness']
#                 value = modes[value] if value < len(modes) else None
#         else:
#             value = e.args
        
#         # Validate it's a valid view mode
#         valid_modes = ['inputs', 'results', 'cleanliness']
#         if value not in valid_modes:
#             print(f"WARNING: Invalid view mode '{value}', ignoring")
#             return
        
#         state.view_mode = value
        
#         # Refresh table for the new view mode
#         components['table'].refresh(on_selection_change=on_selection_change)
        
#         # If cleanliness view, start background calculation
#         if value == 'cleanliness':
#             from app.screens.components.cleanliness_prefetch import prefetch_cleanliness_if_needed
            
#             def refresh_table():
#                 if state.view_mode == 'cleanliness':
#                     components['table'].refresh(on_selection_change=on_selection_change)
            
#             asyncio.create_task(
#                 prefetch_cleanliness_if_needed(
#                     ctx, 
#                     state.batch_id,
#                     client,
#                     state,
#                     on_complete=refresh_table,
#                     table_refresh=refresh_table
#                 )
#             )
    
#     def on_selection_change(item_id):
#         # Toggle selection
#         state.toggle_selection(item_id)
#         # Always refresh bulk edit panel
#         components['bulk_edit'].refresh()
    
#     # # Select all/clear functions now have access to on_selection_change
#     # def select_all():
#     #     batch = ctx.batch_service.get_batch_session(state.batch_id)
#     #     if batch:
#     #         items = batch.get('items', [])
#     #         state.selected_items = {item['id'] for item in items}
#     #         components['table'].refresh(on_selection_change=on_selection_change)
#     #         components['bulk_edit'].refresh()

#     # def clear_selection():
#     #     state.selected_items.clear()
#     #     components['table'].refresh(on_selection_change=on_selection_change)
#     #     components['bulk_edit'].refresh()
    
#     # # Bind button handlers
#     # select_all_btn.on('click', select_all)
#     # clear_selection_btn.on('click', clear_selection)
    
#     # Store refresh callback in state for bulk edit to use
#     state.refresh_callback = lambda: refresh_all(components)
    
#     # Bind toggle handler
#     toggle.on('update:model-value', on_view_change)
    
#     # Initial table setup with selection handler
#     components['table'].refresh(on_selection_change=on_selection_change)
    
#     # Initial bulk edit refresh to ensure it's ready
#     components['bulk_edit'].refresh()



# def create_control_panels(ctx, state, components):
#     """Create upload with non-blocking file capture."""
    
#     from nicegui import app, context
    
#     upload_manager = BatchUploadManager(ctx, state, components)
#     staged_files = []
#     upload_timer = None  # ✅ Debounce timer
    
#     # ✅ Store client reference at creation time
#     client = context.client
    
#     with ui.row().classes('gap-4 w-full'):
#         with ui.card().classes('flex-1 p-4'):
#             ui.label('Add Files').classes('font-semibold text-lg mb-2')
            
#             # Batch lock indicator
#             lock_label = ui.label('').classes('text-xs text-orange-600 mb-2')
#             lock_label.set_visibility(False)
            
#             # File counter
#             file_list_label = ui.label('No files selected').classes('text-sm text-gray-500 mt-2')
            
#             # Progress indicator
#             with ui.row().classes('items-center gap-2 w-full').style('display: none') as progress_row:
#                 ui.spinner(size='sm', color='primary')
#                 progress_label = ui.label('')
            
#             # ✅ Upload ALL staged files (called after debounce delay)
#             async def start_all_uploads():
#                 """Upload all staged files in one batch."""
#                 nonlocal upload_timer
                
#                 try:
#                     with client:
#                         progress_row.style('display: none')
                        
#                         if not staged_files:
#                             file_list_label.set_text('No files selected')
#                             return
                        
#                         total = len(staged_files)
#                         file_list_label.set_text(f'Uploading {total} files...')
                    
#                     print(f"Starting upload of {total} files...")
                    
#                     # Queue ALL files for upload at once
#                     for file_data in staged_files:
#                         upload_manager.handle_upload_from_staged(file_data)
                    
#                     # Clear staging
#                     staged_files.clear()
#                     upload_timer = None
                    
#                     # Notify
#                     with client:
#                         ui.notify(f'OK Queued {total} files for upload', type='positive')
                        
#                 except Exception as ex:
#                     print(f"start_all_uploads error: {ex}")
#                     import traceback
#                     traceback.print_exc()
            
#             # ✅ Async file staging with debounce timer
#             async def on_upload(e):
#                 """Async file staging - prevents UI freeze."""
#                 nonlocal upload_timer
                
#                 try:
#                     with client:
#                         # Show progress
#                         if len(staged_files) == 0:
#                             progress_row.style('display: flex')
                    
#                     # Read file content
#                     content = e.content.read() if hasattr(e.content, 'read') else e.content
                    
#                     if content:
#                         staged_files.append({'name': e.name, 'content': content})
                        
#                         # Update UI
#                         with client:
#                             progress_label.set_text(f'Reading files...')
#                             file_list_label.set_text(f'{len(staged_files)} files read')
                        
#                         # ✅ Cancel existing timer and start new one
#                         # This creates a "debounce" - we wait 1 second after the LAST file
#                         if upload_timer:
#                             upload_timer.cancel()
                        
#                         # Start new timer - if no more files come in 1 second, upload everything
#                         upload_timer = asyncio.create_task(debounce_upload())
                        
#                         # Yield control to UI thread
#                         await asyncio.sleep(0)
                        
#                 except Exception as ex:
#                     print(f"Failed to stage {e.name}: {ex}")
#                     try:
#                         with client:
#                             ui.notify(f'Failed to read {e.name}', type='warning')
#                     except:
#                         pass
            
#             # ✅ Debounce helper - wait 1 second after last file
#             async def debounce_upload():
#                 """Wait 1 second, then upload if no more files arrive."""
#                 await asyncio.sleep(1.0)  # Wait 1 second
#                 print(f"Debounce timer expired, uploading {len(staged_files)} files")
#                 await start_all_uploads()
            
#             # ✅ Upload widget
#             upload_widget = ui.upload(
#                 on_upload=on_upload,
#                 multiple=True,
#                 auto_upload=True,
#                 on_rejected=lambda: ui.notify('Some files were rejected', type='warning')
#             ).props('accept=".xlsx,.xls,.csv"').style('display: none')
            
#             # ✅ SINGLE BUTTON
#             with ui.row().classes('gap-2 mt-3 w-full'):
#                 def trigger_file_picker():
#                     nonlocal upload_timer
#                     staged_files.clear()
#                     if upload_timer:
#                         upload_timer.cancel()
#                         upload_timer = None
#                     with client:
#                         progress_row.style('display: none')
#                         file_list_label.set_text('Opening file picker...')
#                     upload_widget.reset()
#                     # Trigger the native file picker
#                     ui.run_javascript(f'''
#                         document.querySelector('input[type="file"][accept*=".csv"]').click();
#                     ''')
                
#                 ui.button(
#                     'Select & Upload Files', 
#                     icon='upload_file',
#                     on_click=trigger_file_picker
#                 ).props('color=primary size=lg').classes('flex-1')
            
#             # Status panel
#             with ui.card().classes('w-full p-3 bg-gray-50 mt-3'):
#                 status_label = ui.label('Ready').classes('text-sm font-medium mb-2')
                
#                 with ui.column().classes('w-full gap-1').style('display: none') as progress_container:
#                     with ui.row().classes('items-center gap-2 w-full'):
#                         with ui.linear_progress(value=0, show_value=False, size='1.5em').props('instant-feedback') as progress_bar:
#                             progress_bar.classes('flex-1')
#                         progress_text = ui.label('0%').classes('text-xs font-bold min-w-[3rem] text-right')
#                     detail_label = ui.label('').classes('text-xs text-gray-600')
            
#             def update_status():
#                 try:
#                     status = upload_manager.get_status()
#                     locked = status.get('locked_batch_id')
                    
#                     if locked:
#                         batch = ctx.batch_service.get_batch_session(locked)
#                         if batch:
#                             lock_label.set_text(f' Uploading to: {batch.get("name", "unknown")}')
#                             lock_label.set_visibility(True)
#                     else:
#                         lock_label.set_visibility(False)
                    
#                     active = status['active']
#                     failed = status['failed']
                    
#                     batch = ctx.batch_service.get_batch_session(state.batch_id)
#                     count = len(batch.get('items', [])) if batch else 0
                    
#                     if active > 0:
#                         if not hasattr(update_status, 'peak_active'):
#                             update_status.peak_active = active
#                             update_status.completed = 0
                        
#                         if active > update_status.peak_active:
#                             update_status.peak_active = active
                        
#                         current_completed = update_status.peak_active - active
#                         if current_completed > update_status.completed:
#                             update_status.completed = current_completed
                        
#                         total_files = update_status.peak_active
#                         progress = update_status.completed / total_files if total_files > 0 else 0
                        
#                         progress_container.style('display: flex')
#                         progress_bar.set_value(progress)
#                         progress_text.set_text(f'{int(progress * 100)}%')
                        
#                         status_label.set_text(f' Upload in Progress')
#                         detail_label.set_text(
#                             f'{update_status.completed}/{total_files} files added  •  '
#                             f'{active} processing  •  '
#                             f'{count} total in batch'
#                         )
#                     else:
#                         progress_container.style('display: none')
                        
#                         if hasattr(update_status, 'peak_active'):
#                             del update_status.peak_active
#                             del update_status.completed
                        
#                         if failed > 0:
#                             status_label.set_text(f'! Upload Complete with Errors')
#                             detail_label.set_text(f'{count} files in batch  •  {failed} failed')
#                             detail_label.classes('text-orange-600', remove='text-gray-600')
#                             progress_container.style('display: flex')
#                         else:
#                             status_label.set_text(f'OK Ready')
#                             detail_label.set_text(f'{count} files in batch')
#                             detail_label.classes('text-gray-600', remove='text-orange-600')
#                 except Exception as e:
#                     print(f"Status update error: {e}")
            
#             ui.timer(0.5, update_status)

# # def refresh_all(components):
# #     """Refresh all components safely."""
# #     try:
# #         components['stats'].refresh()
# #         components['table'].refresh()
# #         components['bulk_edit'].refresh()
# #     except RuntimeError:
# #         pass  # Ignore client deleted errors

# def refresh_all(components):
#     """Refresh all components safely."""
#     try:
#         components['stats'].refresh()
#         components['table'].refresh()
#         components['bulk_edit'].refresh()
#     except (RuntimeError, AttributeError):
#         # Client deleted - normal when user navigates away
#         pass
#     except Exception as e:
#         print(f"Refresh error: {e}")

# # def setup_smart_refresh(ctx, state, components):
# #     """Only refresh during active processing."""
    
# #     def check_and_refresh():
# #         try:
# #             batch = ctx.batch_service.get_batch_session(state.batch_id)
# #             if batch:
# #                 items = batch.get('items', [])
# #                 # Only refresh if actively processing
# #                 if any(i['status'] == 'processing' for i in items):
# #                     refresh_all(components)
# #         except RuntimeError:
# #             pass  # Ignore client errors
    
# #     # Check every 3 seconds only for processing status
# #     ui.timer(3.0, check_and_refresh)

# def setup_smart_refresh(ctx, state, components):
#     """Only refresh during active processing."""
    
#     def check_and_refresh():
#         try:
#             batch = ctx.batch_service.get_batch_session(state.batch_id)
#             if batch:
#                 items = batch.get('items', [])
#                 # Only refresh if actively processing
#                 if any(i['status'] == 'processing' for i in items):
#                     refresh_all(components)
#         except (RuntimeError, AttributeError):
#             # Client deleted - stop trying to refresh
#             pass
#         except Exception as e:
#             print(f"Smart refresh error: {e}")
    
#     # Check every 3 seconds only for processing status
#     ui.timer(3.0, check_and_refresh)










