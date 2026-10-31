# from typing import Dict, Optional, List, Tuple, Any
# from nicegui import ui
# from ..screens import screen
# from ..components.nav import nav_header
# from ..components.command_palette import install_command_palette
# from ..services.calc_engine import CalcInputs, CalcEngine, MM_PER_IN,PSI_PER_FT_WATER, PSI_PER_FT_MUD_PER_PPG
# import asyncio, queue, math
# from datetime import datetime
# from ..components.grids.window_grid import create_grid_visualization
# from ..services.calc_state_manager import CalcSession
# from urllib.parse import parse_qs

# BLUE = 'blue-input'
# CONTAINER_CLASS = 'w-full max-w-[1920px] mx-auto px-3'
# COLUMN_GAP_X = 'gap-6'   # Gap X between elements in same row
# COLUMN_GAP_Y = 'gap-6'  # Gap Y between columns  
# CHART_COLUMN_CLASS = 'flex-1 min-w-0'
# RESULTS_COLUMN_WIDTH = '15%'

# def _check_grid_changed(current_grid, saved_grid):
#     """Check if grid has changed by comparing dimensions and a sample of values."""
#     if current_grid is None and saved_grid is None:
#         return False
#     if (current_grid is None) != (saved_grid is None):
#         return True
#     if current_grid and saved_grid:
#         # Compare dimensions
#         if len(current_grid) != len(saved_grid):
#             return True
#         if current_grid and len(current_grid) > 0:
#             if len(current_grid[0]) != len(saved_grid[0]):
#                 return True
#         # Sample check: compare first, middle, and last values
#         try:
#             if current_grid[0][0] != saved_grid[0][0]:
#                 return True
#             mid_row = len(current_grid) // 2
#             mid_col = len(current_grid[0]) // 2 if current_grid[0] else 0
#             if current_grid[mid_row][mid_col] != saved_grid[mid_row][mid_col]:
#                 return True
#         except (IndexError, TypeError):
#             return True
#     return False

# @screen('/corrosion/lml/calc')
# def calc_screen(ctx, dataset_id: str, analysis_id: Optional[str] = None):
#     # Now dataset_id is passed directly - no need for JavaScript!
#     if not dataset_id:
#         ui.notify('No dataset specified', type='error')
#         ui.navigate.to('/corrosion/lml/single')
#         return
    
#     # Load dataset immediately
#     dataset = ctx.datasets.get(dataset_id)
#     if not dataset:
#         ui.notify('Dataset not found', type='error')
#         ui.navigate.to('/corrosion/lml/single')
#         return
    
#     current_grid = dataset.df.iloc[:, 1:].values.tolist()
    
#     # Load analysis if provided
#     calc_session = None
#     if analysis_id:
#         calc_session = ctx.analysis_service.get_analysis(analysis_id)
    
#     # Load dataset and grid
#     if dataset_id:
#         dataset = ctx.datasets.get(dataset_id)
#         if dataset:
#             current_grid = dataset.df.iloc[:, 1:].values.tolist()
    
#     # Extract saved state
#     preserved_inputs = None
#     preserved_results = None
#     preserved_run_analyses = None
#     preserved_grid = None
    
#     if calc_session:
#         preserved_inputs = calc_session.get('inputs')
#         preserved_results = calc_session.get('results')
#         metadata = calc_session.get('metadata', {})
#         preserved_run_analyses = metadata.get('run_analyses')
#         preserved_grid = calc_session.get('grid_data')
    
#     # Check if grid changed
#     grid_changed = _check_grid_changed(current_grid, preserved_grid)
        
    

#     inputs = CalcInputs()

#     # Storage for UI element references (needed to update tabs later)
#     chart_instances = {
#         'collapse': None,
#         'burst': None,
#         'cf_bottom': None,
#         'cf_top': None
#     }
    
#     window_results_storage = {}
#     analysis_ui_refs = {
#         'collapse': {},
#         'burst': {},
#         'cf_bottom': {},
#         'cf_top': {}
#     }

#     def setup_chart_click_events(chart_element, chart_name):
#         """Setup click events for any chart."""
#         js_code = f"""
#             const chartEl = getElement({chart_element.id});
#             if (chartEl && chartEl.chart) {{
#                 chartEl.chart.off('click');
#                 chartEl.chart.on('click', function(params) {{
#                     if (params.componentType === 'series') {{
#                         chartEl.$emit('series_click', {{
#                             chartName: '{chart_name}',
#                             dataIndex: params.dataIndex,
#                             value: params.value,
#                             name: params.name
#                         }});
#                     }}
#                 }});
#                 console.log('Click events configured for {chart_name}');
#             }}
#         """
#         ui.run_javascript(js_code)

#     """3-column calc page: Inputs | Chart + LML/Global table - VBA parity."""
#     # ---------- NAV / PALETTE ----------
#     nav_header(active='calc', dataset_id=dataset_id)
#     install_command_palette()


#     # ---------- styles ----------
#     ui.add_head_html("""
#     <style>
#     #   .sticky-toolbar { position: sticky; top: 56px; z-index: 15; }
#     #   .sticky-toolbar .toolbar { background:#fff; padding:6px 10px; border-bottom:1px solid #e5e7eb; }
#     .sticky-toolbar { 
#         position: sticky; 
#         top: 56px; 
#         z-index: 15; 
#         padding-top: 8px;  /* Add top padding */
#         padding-bottom: 8px;  /* Add bottom padding */
#     }
#     .sticky-toolbar .toolbar { 
#         background:#fff; 
#         padding:6px 10px; 
#         border-bottom:1px solid #e5e7eb; 
#     }                 
#     #   .blue-input input { background:#eaf2ff !important; }
#     #   .gray-input input { background:#f3f4f6 !important; }
#       .kpi { padding:6px 0; border-bottom:1px dashed #eee; }
#       .kpi:last-child { border-bottom:none; }
#       .muted { color:#6b7280; }
#       .mono  { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace; }
#       .card-title { font-size: 13px; font-weight: 600; color:#4b5563; }
                     
#       /* Modern input field styling */
#     .blue-input .q-field__control {
#         background: linear-gradient(to right, #eaf2ff 0%, #f5f9ff 100%) !important;
#         border-radius: 6px;
#         padding: 2px 12px;
#         border: 1px solid #c8dcff;
#         transition: all 0.2s ease;
#     }
    
#     .blue-input .q-field__control:hover {
#         border-color: #a8c8ff;
#         box-shadow: 0 1px 3px rgba(59, 130, 246, 0.1);
#     }
    
#     .gray-input .q-field__control {
#         background: #f9fafb !important;
#         border-radius: 6px;
#         padding: 2px 12px;
#         border: 1px solid #e5e7eb;
#     }
    
#     /* Remove inner input background */
#     .blue-input input,
#     .gray-input input {
#         background: transparent !important;
#     }
    
#     /* Better focus states */
#     .blue-input.q-field--focused .q-field__control {
#         border-color: #3b82f6 !important;
#         box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1) !important;
#     }
                     
#     /* Smooth animations for window details */
#     .window-details-card {
#         overflow: hidden;
#         transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
#     }
    
#     .window-details-entering {
#         animation: slideDown 0.4s ease-out forwards;
#     }
    
#     .window-details-hiding {
#         animation: slideUp 0.3s ease-in forwards;
#     }
    
#     @keyframes slideDown {
#         from {
#         opacity: 0;
#         transform: translateY(-20px) scale(0.95);
#         }
#         to {
#         opacity: 1;
#         transform: translateY(0) scale(1);
#         }
#     }
    
#     @keyframes slideUp {
#         from {
#         opacity: 1;
#         transform: translateY(0) scale(1);
#         }
#         to {
#         opacity: 0;
#         transform: translateY(-20px) scale(0.95);
#         }
#     }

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
#     _last_run_analyses = {'analyses': None}

#     # ---------- sticky toolbar ----------
#     # with ui.element('div').classes('sticky-toolbar'):
#     #     with ui.row().classes('toolbar items-center justify-between'):
#     #         ui.label('Calculation Form').classes('text-sm text-gray-600')
#     #         with ui.row().classes('items-center gap-3'):
#     #             grid_info = ui.label('-').classes('text-xs muted mono')
#     #             mode_slider = ui.slider(min=0, max=1, step=1, value=1) \
#     #                 .props('snap markers') \
#     #                 .classes('w-40')
#     #             mode_lbl = ui.label('Global').classes('text-xs text-gray-600')

#     #             def _sync_mode_lbl(_):
#     #                 mode_lbl.set_text('Global' if int(mode_slider.value) == 1 else 'Local')
#     #                 _toggle_window_cards()

#     #             mode_slider.on('change', _sync_mode_lbl)
#     #             status_lbl = ui.label('Waiting for input…').classes('text-xs text-gray-500')
#     #             pb = ui.linear_progress(value=0.0).props('rounded').classes('w-56').style('min-width:220px')
#     #             calc_btn = ui.button('Calculate').props('outline')
#     #             ui.button('Back to Grid',
#     #                       on_click=lambda: ui.run_javascript("window.location.assign('/')"),
#     #                       ).props('outline')

#     # ---------- sticky toolbar ----------
#     # with ui.element('div').classes('sticky-toolbar'):
#     #     with ui.row().classes('toolbar items-center justify-between py-2'):  # Added py-2 for padding
#     #         ui.label('Calculation Form').classes('text-sm text-gray-600')
#     #         with ui.row().classes('items-center gap-3'):
#     #             grid_info = ui.label('-').classes('text-xs muted mono')
                
#     #             # Replace slider with switch
#     #             ui.label('Local').classes('text-xs text-gray-600')
#     #             mode_switch = ui.switch(value=True)  # True = Global, False = Local
#     #             mode_lbl = ui.label('Global').classes('text-xs text-gray-600')
                
#     #             def _sync_mode_lbl(e):
#     #                 is_global = e.value
#     #                 mode_lbl.set_text('Global' if is_global else 'Local')
#     #                 mode_lbl.classes('font-semibold' if is_global else '', remove='font-semibold' if not is_global else '')
#     #                 ui.label('Local').classes('font-semibold' if not is_global else '', remove='font-semibold' if is_global else '')
#     #                 _toggle_window_cards()
                
#     #             mode_switch.on('change', _sync_mode_lbl)
#     #             status_lbl = ui.label('Waiting for input…').classes('text-xs text-gray-500')
#     #             pb = ui.linear_progress(value=0.0).props('rounded').classes('w-56').style('min-width:220px')
#     #             calc_btn = ui.button('Calculate').props('outline')
#     #             ui.button('Back to Grid',
#     #                     on_click=lambda: ui.run_javascript("window.location.assign('/')"),
#     #                     ).props('outline')
#     with ui.element('div').classes('sticky-toolbar'):
#         with ui.row().classes('toolbar items-center justify-between py-2'):
#             ui.label('Calculation Form').classes('text-sm text-gray-600')
#             with ui.row().classes('items-center gap-3'):
#                 grid_info = ui.label('-').classes('text-xs muted mono')
                
#                 # Switch with labels
#                 ui.label('Local').classes('text-xs text-gray-600')
#                 mode_switch = ui.switch(value=True)  # True = Global, False = Local
#                 mode_lbl = ui.label('Global').classes('text-xs text-gray-600')
                
#                 status_lbl = ui.label('Waiting for input…').classes('text-xs text-gray-500')
#                 pb = ui.linear_progress(value=0.0).props('rounded').classes('w-56').style('min-width:220px')
#                 calc_btn = ui.button('Calculate').props('outline')
#                 # ui.button('Back to Grid',
#                 #         on_click=lambda: ui.run_javascript("window.location.assign('/corrosion/lml/single')"),
#                 #         ).props('outline')
#                 def go_to_grid():
#                     if dataset_id:
#                         ui.navigate.to(f'/corrosion/lml/single?dataset_id={dataset_id}')
#                     else:
#                         ui.navigate.to('/corrosion/lml/single')
                
#                 ui.button('Back to Grid', on_click=go_to_grid).props('outline')

#     if grid_changed and calc_session:
#         with ui.element('div').classes(CONTAINER_CLASS):
#             with ui.card().classes('w-full mb-3 bg-yellow-50 border-yellow-300'):
#                 with ui.row().classes('items-center gap-3'):
#                     ui.icon('warning', size='lg').classes('text-yellow-600')
#                     ui.label('Grid data has changed since last calculation. Previous results have been cleared to avoid confusion. Please run Calculate again with the new grid.').classes('text-sm')
                    
#     # ---------- Analysis Selection ----------
#     # with ui.card().classes('w-full mx-3 mb-3'):
#     with ui.element('div').classes(CONTAINER_CLASS):
#         with ui.card().classes('w-full mb-3'):
#             with ui.row().classes('items-center justify-between p-2'):
#                 ui.label('Select Analyses to Run').classes('text-sm font-semibold')
#                 with ui.row().classes('gap-4'):
#                     analysis_toggles = {
#                         'collapse': ui.checkbox('Collapse', value=True),
#                         'burst': ui.checkbox('Burst', value=True),
#                         'cf_bottom': ui.checkbox('CF Bottom', value=True),
#                         'cf_top': ui.checkbox('CF Top', value=True),
#                     }

#                     ui.separator().props('vertical')
#                     cf_sensitivity_checkbox = ui.checkbox('Sensitivity (Global CF)', value=False)
        
#     # ---------- Navigation Tabs (5 tabs total) ----------
#     tab_refs = {}
#     tabs_container = ui.element('div').classes('w-full')
#     tabs_container.visible = False  # Initially hidden until calculation

#     with tabs_container:
#         with ui.tabs().classes('w-full') as tabs:
#             tab_overview = ui.tab('Overview', icon='dashboard')
#             tab_refs['overview'] = tab_overview
            
#             tab_collapse = ui.tab('Collapse', icon='compress')
#             tab_refs['collapse'] = tab_collapse
#             tab_collapse.visible = False
            
#             tab_burst = ui.tab('Burst', icon='expand')
#             tab_refs['burst'] = tab_burst
#             tab_burst.visible = False
            
#             tab_cf_bottom = ui.tab('CF Bottom', icon='south')
#             tab_refs['cf_bottom'] = tab_cf_bottom
#             tab_cf_bottom.visible = False
            
#             tab_cf_top = ui.tab('CF Top', icon='north')
#             tab_refs['cf_top'] = tab_cf_top
#             tab_cf_top.visible = False

#         # with ui.tab_panels(tabs, value=tab_overview).classes('w-full'):
#         with ui.tab_panels(tabs, value=tab_overview).classes('w-full') as tab_panels:
            
#             # ---------- OVERVIEW TAB ----------
#             with ui.tab_panel(tab_overview):
#                 # ... existing 3-column layout ...
#                 pass
            
#             # ---------- COLLAPSE TAB ----------
#             with ui.tab_panel(tab_collapse).style('padding: 16px 0'):
#                 # with ui.column().classes('w-full '):
#                 with ui.element('div').classes(CONTAINER_CLASS): 
#                     # Analysis-specific row
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} items-stretch'):
#                         # Results cards column (width based on content)
#                         results_column = ui.column().classes(f'shrink-0 {COLUMN_GAP_X}')
#                         results_column.style(f'width: {RESULTS_COLUMN_WIDTH}') 
#                         with results_column:
#                             with ui.card().classes('w-full'):
#                                 ui.label('Collapse Analysis').classes('font-semibold mb-2')
#                                 with ui.column().classes('w-full'):
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Collapse Pressure:').classes('text-sm')
#                                         collapse_pressure_lbl = ui.label('-').classes('font-mono')
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Axial Tension:').classes('text-sm')
#                                         collapse_tension_lbl = ui.label('-').classes('font-mono')
                            
#                             with ui.card().classes('w-full'):
#                                 ui.label('Results').classes('font-semibold mb-2')
#                                 collapse_rl_lbl = ui.label('-').classes('text-3xl font-bold text-blue-600')
#                                 ui.label('years remaining life').classes('text-sm text-gray-500')
                                
#                                 ui.separator().classes('my-1')
                                
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('Safety Factor:').classes('text-sm')
#                                     collapse_sf_lbl = ui.label('-').classes('font-mono')
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('MAWPr:').classes('text-sm')
#                                     collapse_mawpr_lbl = ui.label('-').classes('font-mono')
                        
#                         # Chart column (flexible width)
#                         with ui.column().classes(f'{CHART_COLUMN_CLASS} flex'):
#                             collapse_chart_container = ui.card().classes('w-full h-full flex-1')
                    
#                     # Window details row (aligned with chart above)
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} mt-6'):
#                         # Spacer to align with cards column
#                         spacer = ui.element('div').classes('shrink-0')
#                         spacer.style(f'width: {RESULTS_COLUMN_WIDTH}')
                        
#                         # Window details (same width as chart)
#                         with ui.column().classes(CHART_COLUMN_CLASS):
#                             collapse_window_details = ui.card().classes('w-full')
#                             collapse_window_details.style('display: none')
#                             with collapse_window_details:
#                                 collapse_window_container = ui.column().classes('gap-3')
                
#                 analysis_ui_refs['collapse'] = {
#                     'chart_container': collapse_chart_container,
#                     'rl_lbl': collapse_rl_lbl,
#                     'sf_lbl': collapse_sf_lbl,
#                     'mawpr_lbl': collapse_mawpr_lbl,
#                     'pressure_lbl': collapse_pressure_lbl,
#                     'tension_lbl': collapse_tension_lbl,
#                     'window_details': collapse_window_details,
#                     'window_container': collapse_window_container
#                 }
            
#             # ---------- BURST TAB ----------
#             # ---------- BURST TAB ----------
#             with ui.tab_panel(tab_burst).style('padding: 16px 0'):
#                 with ui.element('div').classes(CONTAINER_CLASS):
#                     # Analysis-specific row
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} items-stretch'):
#                         # Results cards column - FIXED WIDTH
#                         results_column = ui.column().classes(f'shrink-0 {COLUMN_GAP_X}')
#                         results_column.style(f'width: {RESULTS_COLUMN_WIDTH}') 
#                         with results_column:
#                             with ui.card().classes('w-full'):
#                                 ui.label('Burst Analysis').classes('font-semibold mb-2')
#                                 with ui.column().classes('w-full'):
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Design Pressure:').classes('text-sm')
#                                         burst_pressure_lbl = ui.label('-').classes('font-mono')
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('RSFa:').classes('text-sm')
#                                         burst_rsfa_lbl = ui.label('-').classes('font-mono')
                            
#                             with ui.card().classes('w-full'):
#                                 ui.label('Results').classes('font-semibold mb-2')
#                                 burst_rl_lbl = ui.label('-').classes('text-3xl font-bold text-red-600')
#                                 ui.label('years remaining life').classes('text-sm text-gray-500')
                                
#                                 ui.separator().classes('my-1')
                                
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('RSF min:').classes('text-sm')
#                                     burst_rsf_lbl = ui.label('-').classes('font-mono')
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('RSFa limit:').classes('text-sm')
#                                     burst_rsfa_limit_lbl = ui.label('-').classes('font-mono')
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('MAWP:').classes('text-sm')
#                                     burst_mawp_lbl = ui.label('-').classes('font-mono')
                        
#                         # Chart column
#                         with ui.column().classes(f'{CHART_COLUMN_CLASS} flex'):
#                             burst_chart_container = ui.card().classes('w-full h-full flex-1')
                    
#                     # Window details row
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} mt-6'):
#                         # Spacer
#                         spacer = ui.element('div').classes('shrink-0')
#                         spacer.style(f'width: {RESULTS_COLUMN_WIDTH}')
                        
#                         # Window details
#                         with ui.column().classes(CHART_COLUMN_CLASS):
#                             burst_window_details = ui.card().classes('w-full')
#                             burst_window_details.style('display: none')
#                             with burst_window_details:
#                                 burst_window_container = ui.column().classes('gap-3')
                
#                 analysis_ui_refs['burst'] = {
#                     'chart_container': burst_chart_container,
#                     'rl_lbl': burst_rl_lbl,
#                     'rsf_lbl': burst_rsf_lbl,
#                     'rsfa_limit_lbl': burst_rsfa_limit_lbl,
#                     'mawp_lbl': burst_mawp_lbl,
#                     'pressure_lbl': burst_pressure_lbl,
#                     'rsfa_lbl': burst_rsfa_lbl,
#                     'window_details': burst_window_details,
#                     'window_container': burst_window_container
#                 }

            
#             # ---------- CF BOTTOM TAB ----------
#             with ui.tab_panel(tab_cf_bottom).style('padding: 16px 0'):
#                 with ui.element('div').classes(CONTAINER_CLASS):
#                     # Analysis-specific row
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} items-stretch'):
#                         # Results cards column - FIXED WIDTH
#                         results_column = ui.column().classes(f'shrink-0 {COLUMN_GAP_X}')
#                         results_column.style(f'width: {RESULTS_COLUMN_WIDTH}') 
#                         with results_column:
#                             with ui.card().classes('w-full'):
#                                 ui.label('CF Bottom Analysis').classes('font-semibold mb-2')
#                                 ui.label('von Mises Bottom Loads').classes('text-xs text-gray-500 mb-2')
#                                 with ui.column().classes('w-full'):
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Tension:').classes('text-sm')
#                                         cf_bot_tension_lbl = ui.label('-').classes('font-mono')
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Bending:').classes('text-sm')
#                                         cf_bot_bending_lbl = ui.label('-').classes('font-mono')
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Pressure:').classes('text-sm')
#                                         cf_bot_pressure_lbl = ui.label('-').classes('font-mono')
                            
#                             with ui.card().classes('w-full'):
#                                 ui.label('Results').classes('font-semibold mb-2')
#                                 cf_bot_rl_lbl = ui.label('-').classes('text-3xl font-bold text-green-600')
#                                 ui.label('years remaining life').classes('text-sm text-gray-500')
                                
#                                 ui.separator().classes('my-1')
                                
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('Safety Factor:').classes('text-sm')
#                                     cf_bot_sf_lbl = ui.label('-').classes('font-mono')
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('Max Stress:').classes('text-sm')
#                                     cf_bot_stress_lbl = ui.label('-').classes('font-mono')
                        
#                         # Chart column
#                         with ui.column().classes(f'{CHART_COLUMN_CLASS} flex'):
#                             cf_bot_chart_container = ui.card().classes('w-full h-full flex-1')
                    
#                     # Window details row
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} mt-6'):
#                         # Spacer
#                         spacer = ui.element('div').classes('shrink-0')
#                         spacer.style(f'width: {RESULTS_COLUMN_WIDTH}')
                        
#                         # Window details
#                         with ui.column().classes(CHART_COLUMN_CLASS):
#                             cf_bot_window_details = ui.card().classes('w-full')
#                             cf_bot_window_details.style('display: none')
#                             with cf_bot_window_details:
#                                 cf_bot_window_container = ui.column().classes('gap-3')
                
#                 analysis_ui_refs['cf_bottom'] = {
#                     'chart_container': cf_bot_chart_container,
#                     'rl_lbl': cf_bot_rl_lbl,
#                     'sf_lbl': cf_bot_sf_lbl,
#                     'stress_lbl': cf_bot_stress_lbl,
#                     'tension_lbl': cf_bot_tension_lbl,
#                     'bending_lbl': cf_bot_bending_lbl,
#                     'pressure_lbl': cf_bot_pressure_lbl,
#                     'window_details': cf_bot_window_details,
#                     'window_container': cf_bot_window_container
#                 }

            
#             # ---------- CF TOP TAB ----------
#             with ui.tab_panel(tab_cf_top).style('padding: 16px 0'):
#                 with ui.element('div').classes(CONTAINER_CLASS):
#                     # Analysis-specific row
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} items-stretch'):
#                         # Results cards column - FIXED WIDTH
#                         results_column = ui.column().classes(f'shrink-0 {COLUMN_GAP_X}')
#                         results_column.style(f'width: {RESULTS_COLUMN_WIDTH}') 
#                         with results_column:
#                             with ui.card().classes('w-full'):
#                                 ui.label('CF Top Analysis').classes('font-semibold mb-2')
#                                 ui.label('von Mises Top Loads').classes('text-xs text-gray-500 mb-2')
#                                 with ui.column().classes('w-full'):
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Tension:').classes('text-sm')
#                                         cf_top_tension_lbl = ui.label('-').classes('font-mono')
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Bending:').classes('text-sm')
#                                         cf_top_bending_lbl = ui.label('-').classes('font-mono')
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Pressure:').classes('text-sm')
#                                         cf_top_pressure_lbl = ui.label('-').classes('font-mono')
                            
#                             with ui.card().classes('w-full'):
#                                 ui.label('Results').classes('font-semibold mb-2')
#                                 cf_top_rl_lbl = ui.label('-').classes('text-3xl font-bold text-amber-600')
#                                 ui.label('years remaining life').classes('text-sm text-gray-500')
                                
#                                 ui.separator().classes('my-1')
                                
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('Safety Factor:').classes('text-sm')
#                                     cf_top_sf_lbl = ui.label('-').classes('font-mono')
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('Max Stress:').classes('text-sm')
#                                     cf_top_stress_lbl = ui.label('-').classes('font-mono')
                        
#                         # Chart column
#                         with ui.column().classes(f'{CHART_COLUMN_CLASS} flex'):
#                             cf_top_chart_container = ui.card().classes('w-full h-full flex-1')
                    
#                     # Window details row
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} mt-6'):
#                         # Spacer
#                         spacer = ui.element('div').classes('shrink-0')
#                         spacer.style(f'width: {RESULTS_COLUMN_WIDTH}')
                        
#                         # Window details
#                         with ui.column().classes(CHART_COLUMN_CLASS):
#                             cf_top_window_details = ui.card().classes('w-full')
#                             cf_top_window_details.style('display: none')
#                             with cf_top_window_details:
#                                 cf_top_window_container = ui.column().classes('gap-3')
                
#                 analysis_ui_refs['cf_top'] = {
#                     'chart_container': cf_top_chart_container,
#                     'rl_lbl': cf_top_rl_lbl,
#                     'sf_lbl': cf_top_sf_lbl,
#                     'stress_lbl': cf_top_stress_lbl,
#                     'tension_lbl': cf_top_tension_lbl,
#                     'bending_lbl': cf_top_bending_lbl,
#                     'pressure_lbl': cf_top_pressure_lbl,
#                     'window_details': cf_top_window_details,
#                     'window_container': cf_top_window_container
#                 }

#     # def create_chart_if_needed(analysis_type: str):
#     #     """Create chart when tab is activated."""
#     #     print(f"DEBUG: create_chart_if_needed called for {analysis_type}")
        
#     #     if chart_instances[analysis_type] is not None:
#     #         print(f"DEBUG: Chart already exists for {analysis_type}")
#     #         return  # Chart already exists
        
#     #     refs = analysis_ui_refs[analysis_type]
#     #     container = refs.get('chart_container')
#     #     if not container:
#     #         print(f"ERROR: No container for {analysis_type}")
#     #         return
        
#     #     print(f"DEBUG: Container found for {analysis_type}")
        
#     #     # Get data if available
#     #     x_data = []
#     #     y_data = []
#     #     sensitivity_data = None

#     #     if analysis_type in window_results_storage and window_results_storage[analysis_type]:
#     #         windows = window_results_storage[analysis_type]
#     #         x_data = [f"{w['position_mm']:.1f}" for w in windows]
#     #         y_data = [w['remaining_life'] for w in windows]

#     #         if analysis_type in ['cf_bottom', 'cf_top'] and windows:
#     #             critical_window = min(windows, key=lambda w: w['remaining_life'])
#     #             if critical_window.get('sensitivity'):
#     #                 sensitivity_data = critical_window['sensitivity']

#     #         print(f"DEBUG: Found {len(windows)} windows for {analysis_type}")
#     #     else:
#     #         print(f"DEBUG: No data in window_results_storage for {analysis_type}")
        
#     #     # Chart configs
#     #     chart_configs = {
#     #         'collapse': {'color': '#3b82f6', 'name': 'Collapse Profile'},
#     #         'burst': {'color': '#ef4444', 'name': 'Burst Profile'},
#     #         'cf_bottom': {'color': '#10b981', 'name': 'CF Bottom Profile'},
#     #         'cf_top': {'color': '#f59e0b', 'name': 'CF Top Profile'}
#     #     }
        
#     #     config = chart_configs[analysis_type]
        
#     #     # Create chart in container
#     #     with container:
#     #         container.clear()
#     #         ui.label(config['name']).classes('font-semibold mb-2')
            
#     #         chart = ui.echart({
#     #             'tooltip': {
#     #                 'trigger': 'axis',
#     #                 'formatter': 'Window {dataIndex} <br/>Position: {b} mm<br/>Remaining Life: {c} years'
#     #             },
#     #             'grid': {'left': 60, 'right': 30, 'top': 40, 'bottom': 60},
#     #             'xAxis': {
#     #                 'type': 'category',
#     #                 'name': 'Longitudinal Distance (mm)',
#     #                 'nameLocation': 'middle',
#     #                 'nameGap': 35,
#     #                 'data': x_data
#     #             },
#     #             'yAxis': {
#     #                 'type': 'value',
#     #                 'name': 'Remaining Life (years)',
#     #                 'nameLocation': 'middle',
#     #                 'nameGap': 40
#     #             },
#     #             'series': [{
#     #                 'name': config['name'],
#     #                 'type': 'line',
#     #                 'data': y_data,
#     #                 'itemStyle': {'color': config['color']},
#     #                 'lineStyle': {'width': 2},
#     #                 'areaStyle': {'opacity': 0.1},
#     #                 'emphasis': {
#     #                     'focus': 'series',
#     #                     'itemStyle': {'borderWidth': 3}
#     #                 }
#     #             }]
#     #         }).classes('w-full h-full')
            
#     #         print(f"DEBUG: Chart created for {analysis_type}")
            
#     #         # Store instance
#     #         chart_instances[analysis_type] = chart
#     #         refs['chart'] = chart
            
#     #         # Set up click handler with proper closure
#     #         def make_click_handler(a_type):
#     #             return lambda e: _handle_chart_click(a_type, e.args if hasattr(e, 'args') else e)
            
#     #         chart.on('series_click', make_click_handler(analysis_type))
            
#     #         # Set up actual click events after chart is ready
#     #         def setup_events():
#     #             setup_chart_click_events(chart, analysis_type)
            
#     #         ui.timer(0.5, setup_events, once=True)
#     #         print(f"DEBUG: Setup complete for {analysis_type}")
#     def create_chart_if_needed(analysis_type: str):
#         """Create chart when tab is activated."""
#         print(f"DEBUG: create_chart_if_needed called for {analysis_type}")
        
#         if chart_instances[analysis_type] is not None:
#             print(f"DEBUG: Chart already exists for {analysis_type}")
#             return
        
#         refs = analysis_ui_refs[analysis_type]
#         container = refs.get('chart_container')
#         if not container:
#             print(f"ERROR: No container for {analysis_type}")
#             return
        
#         # Get data if available
#         x_data = []
#         y_data = []
#         sensitivity_y_data = []  # For sensitivity series
#         has_sensitivity = False
        
#         if analysis_type in window_results_storage and window_results_storage[analysis_type]:
#             windows = window_results_storage[analysis_type]
#             x_data = [f"{w['position_mm']:.1f}" for w in windows]
#             y_data = [w['remaining_life'] for w in windows]
            
#             # Check for sensitivity data (for CF analyses)
#             if analysis_type in ['cf_bottom', 'cf_top']:
#                 for window in windows:
#                     if window.get('sensitivity'):
#                         sens = window['sensitivity']
#                         # Check if it's a dataclass or dict
#                         if hasattr(sens, 'critical_remaining_life'):  # It's a dataclass
#                             sensitivity_y_data.append(sens.critical_remaining_life)
#                             has_sensitivity = True
#                         elif isinstance(sens, dict) and 'critical_remaining_life' in sens:  # It's a dict
#                             sensitivity_y_data.append(sens['critical_remaining_life'])
#                             has_sensitivity = True
#                         else:
#                             sensitivity_y_data.append(window['remaining_life'])
#                     else:
#                         # If no sensitivity for this window, use base value
#                         sensitivity_y_data.append(window['remaining_life'])
        
#         # Chart configs
#         chart_configs = {
#             'collapse': {'color': '#3b82f6', 'name': 'Collapse Profile'},
#             'burst': {'color': '#ef4444', 'name': 'Burst Profile'},
#             'cf_bottom': {'color': '#10b981', 'name': 'CF Bottom Profile'},
#             'cf_top': {'color': '#f59e0b', 'name': 'CF Top Profile'}
#         }
        
#         config = chart_configs[analysis_type]
        
#         # Create chart in container
#         with container:
#             container.clear()
#             ui.label(config['name']).classes('font-semibold mb-2')
            
#             # Build chart options
#             chart_options = {
#                 'tooltip': {'trigger': 'axis'},
#                 'grid': {'left': 60, 'right': 30, 'top': 60, 'bottom': 60},
#                 'xAxis': {
#                     'type': 'category',
#                     'name': 'Longitudinal Distance (mm)',
#                     'nameLocation': 'middle',
#                     'nameGap': 35,
#                     'data': x_data
#                 },
#                 'yAxis': {
#                     'type': 'value',
#                     'name': 'Remaining Life (years)',
#                     'nameLocation': 'middle',
#                     'nameGap': 40
#                 },
#                 'series': [{
#                     'name': config['name'],
#                     'type': 'line',
#                     'data': y_data,
#                     'itemStyle': {'color': config['color']},
#                     'lineStyle': {'width': 2},
#                     'areaStyle': {'opacity': 0.1}
#                 }]
#             }
            
#             # Add sensitivity series if available
#             if sensitivity_y_data and has_sensitivity:
#                 chart_options['series'].append({
#                     'name': 'Sensitivity (Max RL)',
#                     'type': 'line',
#                     'data': sensitivity_y_data,
#                     'lineStyle': {
#                         'width': 2,
#                         'type': 'dashed',
#                         'color': '#ff6b6b'
#                     },
#                     'itemStyle': {'color': '#ff6b6b'},
#                     'symbol': 'diamond',
#                     'symbolSize': 4
#                 })
                
#                 # Add legend
#                 chart_options['legend'] = {
#                     'data': [config['name'], 'Sensitivity (Max RL)'],
#                     'top': 10
#                 }
                
#                 print(f"DEBUG: Added sensitivity series with {len(sensitivity_y_data)} points")
#                 print(f"  Base RL range: {min(y_data):.1f} - {max(y_data):.1f}")
#                 print(f"  Sens RL range: {min(sensitivity_y_data):.1f} - {max(sensitivity_y_data):.1f}")
            
#             chart = ui.echart(chart_options).classes('w-full h-full')
            
#             # Store instance
#             chart_instances[analysis_type] = chart
#             refs['chart'] = chart
            
#             # Set up click handler
#             def make_click_handler(a_type):
#                 return lambda e: _handle_chart_click(a_type, e.args if hasattr(e, 'args') else e)
            
#             chart.on('series_click', make_click_handler(analysis_type))
            
#             # Set up actual click events after chart is ready
#             def setup_events():
#                 setup_chart_click_events(chart, analysis_type)
            
#             ui.timer(0.5, setup_events, once=True)
            

#     def on_tab_change():
#         """Create chart when tab becomes visible."""
#         current = tabs.value
#         print(f"DEBUG: Tab changed to {current}")
        
#         # Compare to string values, not tab objects
#         if current == 'Collapse':
#             print("DEBUG: Activating Collapse tab")
#             create_chart_if_needed('collapse')
#         elif current == 'Burst':
#             print("DEBUG: Activating Burst tab")
#             create_chart_if_needed('burst')
#         elif current == 'CF Bottom':
#             print("DEBUG: Activating CF Bottom tab")
#             create_chart_if_needed('cf_bottom')
#         elif current == 'CF Top':
#             print("DEBUG: Activating CF Top tab")
#             create_chart_if_needed('cf_top')
#         elif current == 'Overview':
#             print("DEBUG: Overview tab selected")
#         else:
#             print(f"DEBUG: Unknown tab value: {current}")

#     # Register the handler
#     tabs.on('update:model-value', on_tab_change)
    
#     def _update_individual_charts(out: Dict[str, Any]) -> None:
#         """Update charts if they exist, and always update labels."""
        
#         run_analyses = _last_run_analyses.get('analyses', {})
#         if not run_analyses:
#             run_analyses = {'collapse': True, 'burst': True, 'cf_bottom': True, 'cf_top': True}
        
#         # Update each analysis type
#         for analysis_type in ['collapse', 'burst', 'cf_bottom', 'cf_top']:
#             if not run_analyses.get(analysis_type, False):
#                 continue
                
#             refs = analysis_ui_refs.get(analysis_type, {})
#             if not refs:
#                 continue
                
#             # Update chart if it exists
#             if chart_instances[analysis_type] and analysis_type in window_results_storage:
#                 windows = window_results_storage[analysis_type]
#                 if windows:
#                     x_data = [f"{w['position_mm']:.1f}" for w in windows]
#                     y_data = [w['remaining_life'] for w in windows]
                    
#                     chart = chart_instances[analysis_type]
#                     chart.options['xAxis']['data'] = x_data
#                     chart.options['series'][0]['data'] = y_data
#                     chart.update()
            
#             # Update labels
#             if analysis_type in window_results_storage and window_results_storage[analysis_type]:
#                 windows = window_results_storage[analysis_type]
#                 if windows:
#                     min_rl = min(w['remaining_life'] for w in windows)
#                     critical = next(w for w in windows if w['remaining_life'] == min_rl)
                    
#                     # Update labels based on analysis type
#                     if analysis_type == 'collapse':
#                         if 'rl_lbl' in refs and refs['rl_lbl']:
#                             refs['rl_lbl'].set_text(f"{critical['remaining_life']:.1f}")
#                         if 'sf_lbl' in refs and refs['sf_lbl']:
#                             refs['sf_lbl'].set_text(f"{critical.get('safety_factor', 0):.3f}")
#                         if 'mawpr_lbl' in refs and refs['mawpr_lbl']:
#                             refs['mawpr_lbl'].set_text(f"{critical.get('mawpr_psi', 0):.1f} psi")
                    
#                     elif analysis_type == 'burst':
#                         if 'rl_lbl' in refs and refs['rl_lbl']:
#                             refs['rl_lbl'].set_text(f"{critical['remaining_life']:.1f}")
#                         if 'rsf_lbl' in refs and refs['rsf_lbl']:
#                             refs['rsf_lbl'].set_text(f"{critical.get('rsf_min', 0):.3f}")
#                         if 'rsfa_limit_lbl' in refs and refs['rsfa_limit_lbl']:
#                             refs['rsfa_limit_lbl'].set_text(f"{critical.get('rsfa_limit', 0):.3f}")
#                         if 'mawp_lbl' in refs and refs['mawp_lbl']:
#                             refs['mawp_lbl'].set_text(f"{critical.get('mawp_psi', 0):.1f} psi")
                    
#                     elif analysis_type == 'cf_bottom':
#                         if 'rl_lbl' in refs and refs['rl_lbl']:
#                             refs['rl_lbl'].set_text(f"{critical['remaining_life']:.1f}")
#                         if 'sf_lbl' in refs and refs['sf_lbl']:
#                             refs['sf_lbl'].set_text(f"{critical.get('safety_factor', 0):.3f}")
#                         if 'stress_lbl' in refs and refs['stress_lbl']:
#                             refs['stress_lbl'].set_text(f"{critical.get('max_stress_mpa', 0):.1f} MPa")
#                         if 'tension_lbl' in refs and refs['tension_lbl']:
#                             refs['tension_lbl'].set_text(f"{inputs.von_mises_bottom_tension_kips:.1f} kips")
#                         if 'bending_lbl' in refs and refs['bending_lbl']:
#                             refs['bending_lbl'].set_text(f"{inputs.von_mises_bottom_bending_ft_kips:.1f} ft-kips")
#                         if 'pressure_lbl' in refs and refs['pressure_lbl']:
#                             refs['pressure_lbl'].set_text(f"{inputs.von_mises_bottom_pressure_psi:.1f} psi")

#                     elif analysis_type == 'cf_top':
#                         if 'rl_lbl' in refs and refs['rl_lbl']:
#                             refs['rl_lbl'].set_text(f"{critical['remaining_life']:.1f}")
#                         if 'sf_lbl' in refs and refs['sf_lbl']:
#                             refs['sf_lbl'].set_text(f"{critical.get('safety_factor', 0):.3f}")
#                         if 'stress_lbl' in refs and refs['stress_lbl']:
#                             refs['stress_lbl'].set_text(f"{critical.get('max_stress_mpa', 0):.1f} MPa")
#                         if 'tension_lbl' in refs and refs['tension_lbl']:
#                             refs['tension_lbl'].set_text(f"{inputs.von_mises_top_tension_kips:.1f} kips")
#                         if 'bending_lbl' in refs and refs['bending_lbl']:
#                             refs['bending_lbl'].set_text(f"{inputs.von_mises_top_bending_ft_kips:.1f} ft-kips")
#                         if 'pressure_lbl' in refs and refs['pressure_lbl']:
#                             refs['pressure_lbl'].set_text(f"{inputs.von_mises_top_pressure_psi:.1f} psi")

    

#     # ---------- helpers ----------
#     def _derive_c_mm(grid: list[list[float]] | None,
#                     ext_in: float, int_in: float, t_nom_in: float,
#                     default_bins: int = 64) -> float:
#         """Arc length per circumferential bin at the inner wall."""
#         if (int_in or 0) > 0:
#             d_in_mm = float(int_in) * MM_PER_IN
#         else:
#             d_in_mm = max(0.0, (float(ext_in) - 2.0 * float(t_nom_in)) * MM_PER_IN)

#         if grid and len(grid) and len(grid[0]):
#             n_rows, n_cols = len(grid), len(grid[0])
#             N = min(n_rows, n_cols)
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

#     # ---------- layout (two columns) ----------
#     # with ui.element('div').classes('w-full max-w-[1920px] mx-auto'):
#     with ui.element('div').classes(CONTAINER_CLASS):
#         # with ui.row().classes('w-full gap-6 px-3 mt-2 items-start flex-wrap'):
#         with ui.row().classes(f'w-full {COLUMN_GAP_X} items-start'):
            
#             # COL 1: INPUTS
#             # with ui.column().classes('basis-[560px] shrink-0 max-w-full gap-3'):
#             # COL 1: INPUTS (fixed width)
#             input_column = ui.column().classes('w-[35%] shrink-0 gap-3')
#             with input_column:
#                 # CARD 1 - Pipe Geometry
#                 with ui.card().classes('w-full'):
#                     ui.label('Pipe Geometry').classes('card-title')
#                     with ui.grid(columns=3).classes('gap-2 w-full'):
#                         values['pipe_type'] = ui.select(
#                             options=['Main Pipe', 'Auxiliary Line'],
#                             value=inputs.pipe_type, label='Pipe Type'
#                         ).classes(BLUE)

#                         values['external_diameter_in'] = ui.number(
#                             value=inputs.external_diameter_in, min=0, step=0.001, 
#                             label='External Diameter (in)'
#                         ).classes(BLUE)
                        
#                         values['internal_diameter_in'] = ui.number(
#                             value=inputs.internal_diameter_in, min=0, step=0.001, 
#                             label='Internal Diameter (in)'
#                         ).classes(BLUE)
                        
#                         values['nominal_wall_in'] = ui.number(
#                             value=inputs.nominal_wall_in, min=0, step=0.001, 
#                             label='Nominal Wall Thickness (in)'
#                         ).classes(BLUE)

#                         # Calculated values (read-only)
#                         values['min_req_wt_mm'] = ui.number(
#                             value=0.0, min=0, label='Min Required WT (mm)'
#                         ).props('readonly').classes('gray-input')
                        
#                         values['reference_wall_thickness_mm'] = ui.number(
#                             value=_round3(inputs.nominal_wall_in * MM_PER_IN), min=0,
#                             label='Reference WT (mm)'
#                         ).props('readonly').classes('gray-input')

#                 # CARD 2 - Material & Corrosion
#                 with ui.card().classes('w-full'):
#                     ui.label('Material Properties').classes('card-title')
#                     with ui.grid(columns=3).classes('gap-2 w-full'):
#                         values['yield_capacity_psi'] = ui.number(
#                             value=inputs.yield_capacity_psi, min=0, step=0.001,
#                             label='Yield Capacity (psi)'
#                         ).classes(BLUE)
                        
#                         values['allowable_stress_psi'] = ui.number(
#                             value=inputs.allowable_stress_psi, min=0, step=0.001,
#                             label='Allowable Stress (psi)'
#                         ).classes(BLUE)
                        
#                         values['weld_efficiency_ec'] = ui.number(
#                             value=inputs.weld_efficiency_ec, min=0, max=1, step=0.001,
#                             label='Weld Efficiency Ec'
#                         ).classes(BLUE)
                        
#                         values['corrosion_rate_lml_mm_per_yr'] = ui.number(
#                             value=inputs.corrosion_rate_lml_mm_per_yr, min=0, step=0.001,
#                             label='Corrosion Rate LML (mm/yr)'
#                         ).classes(BLUE)
                        
#                         values['corrosion_rate_gml_mm_per_yr'] = ui.number(
#                             value=_round3(inputs.corrosion_rate_lml_mm_per_yr), min=0,
#                             label='Corrosion Rate GML (mm/yr)'
#                         ).props('readonly').classes('gray-input')
                        
#                         values['years_service'] = ui.number(
#                             value=inputs.years_service, min=0, step=0.001, 
#                             label='Years of Service'
#                         ).classes(BLUE)

#                 # CARD 3 - Grid Spacing
#                 with ui.card().classes('w-full'):
#                     ui.label('Grid Spacing').classes('card-title')
#                     with ui.grid(columns=2).classes('gap-2 w-full'):
#                         values['s_mm'] = ui.number(
#                             value=inputs.s_mm, min=0, step=0.001, 
#                             label='s - Axial Spacing (mm)'
#                         ).classes(BLUE)
                        
#                         values['c_factor'] = ui.number(
#                             value=inputs.c_factor, min=0, step=0.001,
#                             label='c - Circumferential (mm)'
#                         ).props('readonly').classes('gray-input')

#                 # CARD 4 - Design Loads
#                 with ui.card().classes('w-full'):
#                     ui.label('Design Loads').classes('card-title')
#                     with ui.grid(columns=3).classes('gap-2 w-full'):        
#                         values['collapse_pressure_psi'] = ui.number(
#                             value=inputs.collapse_pressure_psi, min=0, step=0.001,
#                             label='Collapse Pressure (psi)'
#                         ).classes(BLUE)
                        
#                         values['axial_tension_kips'] = ui.number(
#                             value=inputs.axial_tension_kips, min=0, step=0.001,
#                             label='Axial Tension (kips)'
#                         ).classes(BLUE)
                        
#                         values['bending_my_ft_kips'] = ui.number(
#                             value=inputs.bending_my_ft_kips, min=0, step=0.001,
#                             label='Bending Moment M(y) (ft-kips)'
#                         ).classes(BLUE)
                        
#                         values['rsfa'] = ui.number(
#                             value=inputs.rsfa, min=0, max=10, step=0.001, 
#                             label='RSFa'
#                         ).classes(BLUE)

#                 # CARD 5 - von Mises Table (for Circumferential Flaw)
#                 with ui.card().classes('w-full'):
#                     ui.label('Von Mises Loads (Circumferential Flaw)').classes('card-title')
#                     with ui.grid(columns=4).classes('gap-2 w-full'):
#                         ui.label('').classes('muted text-xs')
#                         ui.label('Tension (kips)').classes('muted text-xs')
#                         ui.label('Bending (ft-kips)').classes('muted text-xs')
#                         ui.label('Pressure (psi)').classes('muted text-xs')

#                         ui.label('Top').classes('muted')
#                         values['von_mises_top_tension_kips'] = ui.number(
#                             value=inputs.von_mises_top_tension_kips, min=0, step=0.001
#                         ).classes(BLUE)
#                         values['von_mises_top_bending_ft_kips'] = ui.number(
#                             value=inputs.von_mises_top_bending_ft_kips, min=0, step=0.001
#                         ).classes(BLUE)
#                         values['von_mises_top_pressure_psi'] = ui.number(
#                             value=inputs.von_mises_top_pressure_psi, min=0, step=0.001
#                         ).classes(BLUE)

#                         ui.label('Bottom').classes('muted')
#                         values['von_mises_bottom_tension_kips'] = ui.number(
#                             value=inputs.von_mises_bottom_tension_kips, min=0, step=0.001
#                         ).classes(BLUE)
#                         values['von_mises_bottom_bending_ft_kips'] = ui.number(
#                             value=inputs.von_mises_bottom_bending_ft_kips, min=0, step=0.001
#                         ).classes(BLUE)
#                         values['von_mises_bottom_pressure_psi'] = ui.number(
#                             value=inputs.von_mises_bottom_pressure_psi, min=0, step=0.001
#                         ).classes(BLUE)

#                 # CARD 6 - Hydrostatics
#                 with ui.card().classes('w-full'):
#                     ui.label('Hydrostatics').classes('card-title')
#                     with ui.grid(columns=3).classes('gap-2 w-full'):
#                         values['top_internal_pressure_psi'] = ui.number(
#                             value=inputs.top_internal_pressure_psi, min=0, step=0.001,
#                             label='Top Internal Pressure (psi)'
#                         ).classes(BLUE)
#                         values['internal_mud_ppg'] = ui.number(
#                             value=inputs.internal_mud_ppg, min=0, step=0.001,
#                             label='Internal Mud (ppg)'
#                         ).classes(BLUE)
#                         values['water_depth_ft'] = ui.number(
#                             value=inputs.water_depth_ft, min=0, step=0.001,
#                             label='Water Depth (ft)'
#                         ).classes(BLUE)
                        
#                         # Calculated hydrostatic pressures
#                         values['bottom_internal_pressure_psi'] = ui.number(
#                             value=0.0, min=0,
#                             label='Bottom Internal Pressure (psi)'
#                         ).props('readonly').classes('gray-input')
                        
#                         values['bottom_external_pressure_psi'] = ui.number(
#                             value=0.0, min=0,
#                             label='Bottom External Pressure (psi)'
#                         ).props('readonly').classes('gray-input')
                        
#                         values['differential_pressure_psi'] = ui.number(
#                             value=0.0, min=0,
#                             label='Differential Pressure (psi)'
#                         ).props('readonly').classes('gray-input')

#                 # CARD 7 - WT Data Analysis Options
#                 local_card = ui.card().classes('w-full')
#                 with local_card:
#                     ui.label('WT Data - Local (LML) Options').classes('card-title')
#                     with ui.grid(columns=4).classes('gap-2 w-full'):
#                         values['axial_lml_col_size'] = ui.number(value=30, min=1, step=1,
#                                                                  label='Axial Column Size').classes(BLUE)
#                         values['collapse_lml_col_size'] = ui.number(value=30, min=1, step=1,
#                                                                     label='Collapse Column Size').classes(BLUE)
#                         values['von_mises_lml_col_size'] = ui.number(value=30, min=1, step=1,
#                                                                      label='von Mises Column Size').classes(BLUE)
#                         values['burst_lml_col_size'] = ui.number(value=30, min=1, step=1,
#                                                                  label='Burst Column Size').classes(BLUE)

#                 global_card = ui.card().classes('w-full')
#                 with global_card:
#                     ui.label('WT Data - Global Options').classes('card-title')
#                     with ui.grid(columns=3).classes('gap-2 w-full'):
#                         values['global_window_points'] = ui.number(
#                             value=30, min=0, step=1, label='Window Size (pts)'
#                         ).classes(BLUE)
#                         values['global_window_step_points'] = ui.number(
#                             value=15, min=0, step=1, label='Step Size (pts)'
#                         ).classes(BLUE)
#                         values['global_start_col_points'] = ui.number(
#                             value=10, min=0, step=1, label='Start Column (pts)'
#                         ).classes(BLUE)


#             # COL 2: CHART and TABLE (rest remains same)
#             # with ui.column().classes('w-[620px] grow max-w-full gap-3'):
#             chart_column = ui.column().classes('flex-1 min-w-0 gap-3')
#             with chart_column:
#                 with ui.card().classes('w-full'):
#                     ui.label('LML / Global Remaining Life Results').classes('card-title')
#                     chart = ui.echart({
#                         'tooltip': {'trigger': 'axis'},
#                         'legend': {'top': 6, 'left': 'center'},
#                         'grid': {'left': 64, 'right': 24, 'top': 64, 'bottom': 44},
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
#                         'series': [],
#                     }).classes('w-full h-[400px]')
#                     _lml_chart_ref['chart'] = chart
#                     chart.update()
#                 # with ui.card().classes('w-full'):
#                 #     ui.label('Minimum Remaining Life Table').classes('card-title')
#                 #     columns = [
#                 #         {'name': 'mode', 'label': 'Failure Mode', 'field': 'mode', 'align': 'left'},
#                 #         {'name': 'rl', 'label': 'Remaining Life (years)', 'field': 'rl', 'align': 'right'},
#                 #         {'name': 'pos', 'label': 'Position (mm)', 'field': 'pos', 'align': 'right'},
#                 #     ]
#                 #     tbl = ui.table(columns=columns, rows=[]).classes('text-[13px]')
#                 #     _lml_tbl_ref['tbl'] = tbl
#                 with ui.card().classes(''):
#                     ui.label('Minimum Remaining Life Table').classes('card-title mb-3')
                    
#                     columns = [
#                         {
#                             'name': 'mode', 
#                             'label': 'Analysis Type', 
#                             'field': 'mode', 
#                             'align': 'left',
#                             'sortable': True
#                         },
#                         {
#                             'name': 'rl', 
#                             'label': 'Remaining Life (years)', 
#                             'field': 'rl', 
#                             'align': 'center',
#                             'sortable': True
#                         },
#                         {
#                             'name': 'pos', 
#                             'label': 'Position (mm)', 
#                             'field': 'pos', 
#                             'align': 'center',
#                             'sortable': True
#                         },
#                     ]
                    
#                     tbl = ui.table(
#                         columns=columns,
#                         rows=[],
#                         row_key='mode'
#                     ).classes('').style('min-width: 500px; min-height: 180px')
                    
#                     # Style the table
#                     tbl.props('flat dense')
                    
#                     # Add color coding for remaining life values
#                     tbl.add_slot('body-cell-rl', '''
#                         <q-td :props="props">
#                             <div class="text-center">
#                                 <span v-if="props.value !== null && props.value !== undefined" 
#                                     :class="{
#                                         'text-red-600 font-bold': props.value < 20,
#                                         'text-amber-600 font-semibold': props.value >= 20 && props.value < 50,
#                                         'text-green-600': props.value >= 50
#                                     }">
#                                     {{ typeof props.value === 'number' ? props.value.toFixed(1) : props.value }}
#                                 </span>
#                                 <span v-else class="text-gray-400">-</span>
#                             </div>
#                         </q-td>
#                     ''')
                    
#                     # Style position column
#                     tbl.add_slot('body-cell-pos', '''
#                         <q-td :props="props">
#                             <div class="text-center font-mono text-sm">
#                                 <span v-if="props.value !== null && props.value !== undefined">
#                                     {{ typeof props.value === 'number' ? props.value.toFixed(1) : props.value }}
#                                 </span>
#                                 <span v-else class="text-gray-400">-</span>
#                             </div>
#                         </q-td>
#                     ''')
                    
#                     # Style the mode column with colored badges
#                     tbl.add_slot('body-cell-mode', '''
#                         <q-td :props="props">
#                             <q-badge 
#                                 :color="props.value === 'Collapse' ? 'blue' :
#                                         props.value === 'Burst' ? 'red' :
#                                         props.value === 'CF Bottom' ? 'green' :
#                                         props.value === 'CF Top' ? 'amber' : 'grey'"
#                                 class="px-2 py-1">
#                                 {{ props.value }}
#                             </q-badge>
#                         </q-td>
#                     ''')
                    
#                     _lml_tbl_ref['tbl'] = tbl





#     # ---------- helpers (visibility & derived fields) ----------
#     # ---------- UNIVERSAL CLICK HANDLERS ----------
#     def _handle_chart_click(analysis_type: str, event_data):
#         """Universal handler for all chart clicks."""
#         try:
#             print(f"DEBUG: Chart click for {analysis_type}, data: {event_data}")
            
#             if not event_data or not isinstance(event_data, dict):
#                 return
            
#             if 'dataIndex' not in event_data:
#                 return
            
#             window_idx = event_data['dataIndex']
            
#             if analysis_type not in window_results_storage:
#                 return
            
#             windows = window_results_storage[analysis_type]
#             if window_idx >= len(windows):
#                 return
            
#             window = windows[window_idx]
#             _display_window_details(analysis_type, window)
            
#         except Exception as e:
#             print(f"ERROR in click handler: {e}")
#             import traceback
#             traceback.print_exc()

#     # def _display_window_details(analysis_type: str, window: dict):
#     #     """Universal window details display with elegant design."""
#     #     try:
#     #         refs = analysis_ui_refs[analysis_type]
#     #         if 'window_container' not in refs:
#     #             return
                
#     #         container = refs['window_container']
#     #         container.clear()
            
#     #         with container:
#     #             # Elegant header with window number and position
#     #             with ui.row().classes('items-center gap-4 mb-4'):
#     #                 # Window number in colored box
#     #                 window_num = window.get("window_num", "?")
#     #                 with ui.element('div').classes('bg-blue-500 text-white px-3 py-1 rounded-lg font-bold'):
#     #                     ui.label(f'Window {window_num}')
                    
#     #                 # Position with elegant formatting
#     #                 position_mm = window.get("position_mm", 0)
#     #                 ui.label(f'Position: {position_mm:.1f} mm').classes('text-lg font-medium text-gray-700')
                
#     #             # Create tabs
#     #             with ui.tabs().classes('w-full') as window_tabs:
#     #                 grid_tab = ui.tab('Grid', icon='dashboard')
#     #                 tables_tab = ui.tab('Tables', icon='table_rows')
                
#     #             with ui.tab_panels(window_tabs, value=grid_tab).classes('w-full'):
                    
#     #                 # Grid tab - metrics and grid side by side, centered with adjustable gap
#     #                 with ui.tab_panel(grid_tab):
#     #                     with ui.row().classes('w-full justify-center'):
#     #                         # Adjust gap-12 to change distance between columns (gap-4, gap-8, gap-12, gap-16, etc.)
#     #                         with ui.row().classes('gap-12').style('max-width: 1400px; width: 100%;'):
#     #                             # Left: Metrics (fixed width for square cards)
#     #                             with ui.column().style('width: 350px;'):
#     #                                 metrics = _get_analysis_metrics(analysis_type, window)
#     #                                 with ui.grid(columns=2).classes('gap-3'):
#     #                                     for label, value, unit in metrics:
#     #                                         _create_square_metric_card(label, value, unit)
                                
#     #                             # Right: Grid (flexible width)
#     #                             with ui.column().classes('flex-1'):
#     #                                 create_grid_visualization(window)
                    
#     #                 # Tables tab
#     #                 with ui.tab_panel(tables_tab):
#     #                     _add_formatted_tables(analysis_type, window)
            
#     #         # Show the window details card
#     #         if 'window_details' in refs:
#     #             refs['window_details'].style('display: block')
                
#     #     except Exception as e:
#     #         print(f"ERROR in display_window_details: {e}")
#     #         import traceback
#     #         traceback.print_exc()

#     def _display_window_details(analysis_type: str, window: dict):
#         """Universal window details display with elegant design."""
#         try:
#             refs = analysis_ui_refs[analysis_type]
#             if 'window_container' not in refs:
#                 return
                
#             container = refs['window_container']
#             container.clear()
            
#             with container:
#                 # Header with window number, position, and CLOSE BUTTON
#                 with ui.row().classes('items-center justify-between mb-4 w-full'):
#                     # Left side: Window info
#                     with ui.row().classes('items-center gap-4'):
#                         # Window number in colored box
#                         window_num = window.get("window_num", "?")
#                         with ui.element('div').classes('bg-blue-500 text-white px-3 py-1 rounded-lg font-bold'):
#                             ui.label(f'Window {window_num}')
                        
#                         # Position with elegant formatting
#                         position_mm = window.get("position_mm", 0)
#                         ui.label(f'Position: {position_mm:.1f} mm').classes('text-lg font-medium text-gray-700')
                    
#                     # Right side: Close button
#                     def hide_details():
#                         if 'window_details' in refs:
#                             # refs['window_details'].style('display: none')
#                             card = refs['window_details']
#                             card.classes(remove='window-details-entering')
#                             card.classes('window-details-hiding')
#                             # Hide after animation completes
#                             ui.timer(0.3, lambda: card.style('display: none'), once=True)
                    
#                     ui.button(icon='close', on_click=hide_details).props('flat round dense').classes('text-gray-500 hover:text-gray-700')
                
#                 # Create tabs (rest stays the same)
#                 with ui.tabs().classes('w-full') as window_tabs:
#                     grid_tab = ui.tab('Grid', icon='dashboard')
#                     tables_tab = ui.tab('Tables', icon='table_rows')
                
#                 with ui.tab_panels(window_tabs, value=grid_tab).classes('w-full'):
                    
#                     # Grid tab - metrics and grid side by side, centered with adjustable gap
#                     with ui.tab_panel(grid_tab):
#                         with ui.row().classes('w-full justify-center'):
#                             # Adjust gap-12 to change distance between columns (gap-4, gap-8, gap-12, gap-16, etc.)
#                             with ui.row().classes('gap-12').style('max-width: 1400px; width: 100%;'):
#                                 # Left: Metrics (fixed width for square cards)
#                                 with ui.column().style('width: 350px;'):
#                                     metrics = _get_analysis_metrics(analysis_type, window)
#                                     with ui.grid(columns=2).classes('gap-3'):
#                                         for label, value, unit in metrics:
#                                             _create_square_metric_card(label, value, unit)
                                
#                                 # Right: Grid (flexible width)
#                                 with ui.column().classes('flex-1'):
#                                     create_grid_visualization(window)
                    
#                     # Tables tab
#                     with ui.tab_panel(tables_tab):
#                         _add_formatted_tables(analysis_type, window)
            
#             # Show the window details card
#             if 'window_details' in refs:
#                 # refs['window_details'].style('display: block')
#                 card = refs['window_details']
#                 card.classes(remove='window-details-hiding')
#                 card.style('display: block')
#                 card.classes('window-details-card window-details-entering')
#                 ui.timer(0.4, lambda: card.classes(remove='window-details-entering'), once=True)
                
#         except Exception as e:
#             print(f"ERROR in display_window_details: {e}")
#             import traceback
#             traceback.print_exc()
            
#     def _create_square_metric_card(label: str, value: str, unit: str):
#         """Create a square metric card."""
#         with ui.card().classes('p-3').style('width: 120px; height: 120px; display: flex; flex-direction: column; justify-content: center; align-items: center;'):
#             ui.label(label).classes('text-sm text-gray-600 text-center').style('margin: 0 0 -6px 0;')
#             ui.label(value).classes('text-base font-bold text-center').style('margin:0 0 -6px 0;')
#             ui.label(unit).classes('text-sm text-gray-500 text-center').style('margin: 0 0 0 0;')

#     def _add_formatted_tables(analysis_type: str, window: dict):
#         """Add formatted tables with auto-width columns in collapsible containers."""
        
#         def format_number(val):
#             """Format numbers to 3 decimal places."""
#             try:
#                 return f'{float(val):.3f}'
#             except:
#                 return str(val)
        
#         # Determine which tables to show based on analysis type
#         tables_to_show = []
        
#         if analysis_type == 'burst':
#             if window.get('subsection_details'):
#                 tables_to_show.append(('Subsection Details', 'subsection_details'))
#             if window.get('year_summaries'):
#                 tables_to_show.append(('Year Summary', 'year_summaries'))
#         elif analysis_type == 'collapse':
#             if window.get('point_details'):
#                 tables_to_show.append(('Point Details', 'point_details'))
#             if window.get('year_progression'):
#                 tables_to_show.append(('Year Progression', 'year_progression'))
#         elif analysis_type in ['cf_bottom', 'cf_top']:
#             if window.get('year_results'):
#                 tables_to_show.append(('Year Results', 'year_results'))

#             if window.get('sensitivity'):
#                 sens = window['sensitivity']
#                 # Check if it's a dataclass with iterations
#                 if hasattr(sens, 'iterations') and sens.iterations:
#                     tables_to_show.append(('Sensitivity Analysis (31 Iterations)', 'sensitivity_iterations'))
        
#         # # Center the tables container
#         # with ui.row().classes('w-full justify-center'):
#         #     with ui.column().classes('gap-4').style('max-width: 1200px; width: 100%;'):
#         #         for title, key in tables_to_show:
#         #             data = window.get(key, [])
#         #             if data:
#         #                 # Collapsible expansion for each table
#         #                 with ui.expansion(title, icon='table_chart').classes('w-full'):
#         #                     _create_auto_width_table(data, format_number)

#         # Center the tables container
#         with ui.row().classes('w-full justify-center'):
#             with ui.column().classes('gap-4').style('max-width: 1200px; width: 100%;'):
#                 for title, key in tables_to_show:
#                     if key == 'sensitivity_iterations':
#                         # Special handling for sensitivity iterations
#                         sens = window.get('sensitivity')
#                         if hasattr(sens, 'iterations'):
#                             data = sens.iterations
#                         else:
#                             continue
#                     else:
#                         data = window.get(key, [])
                    
#                     if data:
#                         # Collapsible expansion for each table
#                         with ui.expansion(title, icon='table_chart').classes('w-full'):
#                             if key == 'sensitivity_iterations':
#                                 # Special formatting for sensitivity table
#                                 _create_sensitivity_iterations_table(data)
#                             else:
#                                 _create_auto_width_table(data, format_number)

#     def _create_sensitivity_iterations_table(iterations: list):
#         """Create a special table for sensitivity iterations grouped by iteration number."""
#         if not iterations:
#             return
        
#         # Group iterations by iteration number
#         from collections import defaultdict
#         grouped = defaultdict(list)
#         for item in iterations:
#             if hasattr(item, 'iteration'):
#                 grouped[item.iteration].append(item)
        
#         # Create container with scroll
#         with ui.row().classes('w-full justify-center'):
#             with ui.element('div').classes('overflow-auto inline-block').style('max-height: 600px'):
#                 # Create a summary table first
#                 with ui.element('div').classes('mb-4'):
#                     ui.label('Iteration Summary').classes('font-semibold mb-2')
#                     with ui.element('table').classes('table-auto mb-4'):
#                         with ui.element('thead'):
#                             with ui.element('tr').classes('border-b bg-gray-50'):
#                                 with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
#                                     ui.label('Iteration')
#                                 with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
#                                     ui.label('Loss (mm)')
#                                 with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
#                                     ui.label('Remaining Life')
#                                 with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
#                                     ui.label('Max Stress (MPa)')
#                                 with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
#                                     ui.label('Final SF')
                        
#                         with ui.element('tbody'):
#                             for iter_num in sorted(grouped.keys()):
#                                 iter_data = grouped[iter_num]
#                                 if iter_data:
#                                     first = iter_data[0]
#                                     last = iter_data[-1]  # Last year data
                                    
#                                     with ui.element('tr').classes('border-b hover:bg-gray-50'):
#                                         with ui.element('td').classes('px-3 py-2 text-sm'):
#                                             ui.label(str(iter_num + 1))
#                                         with ui.element('td').classes('px-3 py-2 text-sm'):
#                                             ui.label(f"{first.loss_mm:.6f}")
#                                         with ui.element('td').classes('px-3 py-2 text-sm font-semibold'):
#                                             ui.label(f"{first.remaining_life:.0f}")
#                                         # Find max stress across all years for this iteration
#                                         max_stress = max((d.maximum_stress for d in iter_data), default=0)
#                                         with ui.element('td').classes('px-3 py-2 text-sm'):
#                                             ui.label(f"{max_stress:.1f}")
#                                         with ui.element('td').classes('px-3 py-2 text-sm'):
#                                             ui.label(f"{last.safety_factor:.3f}")
                
#                 # Detailed year-by-year data (collapsible for each iteration)
#                 ui.label('Detailed Year-by-Year Results').classes('font-semibold mb-2')
#                 for iter_num in sorted(grouped.keys()):  # Show first 10 iterations expanded
#                     iter_data = grouped[iter_num]
#                     if iter_data:
#                         loss_mm = iter_data[0].loss_mm if iter_data else 0
#                         with ui.expansion(f'Iteration {iter_num + 1} (Loss: {loss_mm:.3f} mm)', 
#                                         value=(iter_num < 3)).classes('w-full mb-2'):  # Expand first 3
#                             _create_iteration_detail_table(iter_data)

#     def _create_iteration_detail_table(iter_data: list):
#         """Create detailed table for a single iteration."""
#         with ui.element('table').classes('table-auto'):
#             with ui.element('thead'):
#                 with ui.element('tr').classes('border-b bg-gray-50 text-xs'):
#                     headers = ['Year', 'FCAml', 'tc', 'Din_corr', 'Df', 'Groove Length', 
#                             'Rt', 'Ai', 'Aio', 'Lambda', 'Max Stress', 'SF']
#                     for header in headers:
#                         with ui.element('th').classes('px-2 py-1 text-left font-medium'):
#                             ui.label(header)
            
#             with ui.element('tbody'):
#                 for row in iter_data:
#                     with ui.element('tr').classes('border-b hover:bg-gray-50 text-xs'):
#                         with ui.element('td').classes('px-2 py-1'):
#                             ui.label(str(row.year))
#                         with ui.element('td').classes('px-2 py-1'):
#                             ui.label(f"{row.fca_ml:.3f}")
#                         with ui.element('td').classes('px-2 py-1'):
#                             ui.label(f"{row.tc:.3f}")
#                         with ui.element('td').classes('px-2 py-1'):
#                             ui.label(f"{row.din_corr:.3f}")
#                         with ui.element('td').classes('px-2 py-1'):
#                             ui.label(f"{row.df:.3f}")
#                         with ui.element('td').classes('px-2 py-1'):
#                             ui.label(f"{row.c_groove_length:.3f}")
#                         with ui.element('td').classes('px-2 py-1'):
#                             ui.label(f"{row.rt:.3f}")
#                         with ui.element('td').classes('px-2 py-1'):
#                             ui.label(f"{row.ai:.3f}")
#                         with ui.element('td').classes('px-2 py-1'):
#                             ui.label(f"{row.aio:.3f}")
#                         with ui.element('td').classes('px-2 py-1'):
#                             ui.label(f"{row.lamda_i:.3f}")
#                         with ui.element('td').classes('px-2 py-1'):
#                             ui.label(f"{row.maximum_stress:.1f}")
#                         with ui.element('td').classes('px-2 py-1 font-semibold'):
#                             ui.label(f"{row.safety_factor:.3f}")
                        
#     def _create_auto_width_table(data: list, format_func):
#         """Create a table with auto-width columns based on content."""
#         if not data:
#             return
        
#         # Get column headers from first row
#         headers = list(data[0].keys()) if data else []
        
#         # Create centered container for table
#         with ui.row().classes('w-full justify-center'):
#             with ui.element('div').classes('overflow-auto inline-block'):
#                 with ui.element('table').classes('table-auto'):
#                     # Header
#                     with ui.element('thead'):
#                         with ui.element('tr').classes('border-b bg-gray-50'):
#                             for header in headers:
#                                 # Format header nicely (convert snake_case to Title Case)
#                                 formatted_header = header.replace('_', ' ').title()
#                                 with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium text-gray-700'):
#                                     ui.label(formatted_header)
                    
#                     # Body - NO LIMIT on rows
#                     with ui.element('tbody'):
#                         for row in data:
#                             with ui.element('tr').classes('border-b hover:bg-gray-50'):
#                                 for header in headers:
#                                     val = row.get(header, '')
#                                     # Format numbers
#                                     if isinstance(val, (int, float)):
#                                         val = format_func(val)
#                                     with ui.element('td').classes('px-3 py-2 text-sm'):
#                                         ui.label(str(val))

#     def _get_analysis_metrics(analysis_type: str, window: dict) -> list:
#         """Get metrics based on analysis type."""
#         base_metrics = [
#             ('Remaining Life', f'{window.get("remaining_life", 0):.1f}', 'years'),
#             ('Loss', f'{window.get("loss", 0):.3f}', 'mm'),
#             ('Est. Corr. Rate', f'{window.get("estimated_corr_rate", 0):.3f}', 'mm/yr'),
#             ('Reference Thickness', f'{window.get("tr", 0):.3f}', 'mm')
#         ]
        
#         if analysis_type == 'collapse':
#             # Only the single allowable external pressure value
#             specific = [
#                 ('Allowable Ext Pressure', f'{window.get("allowable_collapse_psi", 0):.1f}', 'psi')
#             ]
#         elif analysis_type == 'burst':
#             # Only window-specific lambda (not the other metrics that are in year summaries)
#             specific = [
#                 ('Lambda', f'{window.get("lambda", 0):.3f}', '')
#             ]
#         elif analysis_type in ['cf_bottom', 'cf_top']:
#             # No specific metrics for CF - only base metrics
#             specific = []
#         else:
#             specific = []
        
#         return specific + base_metrics

    
#     # def _add_progression_tables(analysis_type: str, window: dict):
#     #     """Add progression tables based on analysis type."""
        
#     #     # BURST - Subsection details table (Table 1)
#     #     if analysis_type == 'burst' and window.get('subsection_details'):
#     #         with ui.expansion('Subsection Details (Table 1)', icon='view_list').classes('w-full mt-4'):
#     #             columns = [
#     #                 {'name': 'i', 'label': 'i', 'field': 'i', 'align': 'center'},
#     #                 {'name': 'ssi', 'label': 'Ssi', 'field': 'ssi', 'align': 'right'},
#     #                 {'name': 'sei', 'label': 'Sei', 'field': 'sei', 'align': 'right'},
#     #                 {'name': 'length', 'label': '2*Si', 'field': 'si_2', 'align': 'right'},  # Changed from length_2si
#     #                 {'name': 'lambda_i', 'label': 'λi', 'field': 'lamda_i', 'align': 'right'},
#     #                 {'name': 'start_idx', 'label': 'Start Index', 'field': 'ref_point_start', 'align': 'right'},  # Changed
#     #                 {'name': 'end_idx', 'label': 'End Index', 'field': 'ref_point_end', 'align': 'right'},  # Changed
#     #                 {'name': 'area_j', 'label': 'Area_j', 'field': 'area_j', 'align': 'right'},
#     #                 {'name': 'area_0', 'label': 'Area_0', 'field': 'area_0', 'align': 'right'},
#     #                 {'name': 'area_i', 'label': 'Area_i', 'field': 'area_i', 'align': 'right'},
#     #                 {'name': 'di', 'label': 'Di', 'field': 'di', 'align': 'right'},
#     #                 {'name': 'mti', 'label': 'Mti', 'field': 'mti', 'align': 'right'},
#     #                 {'name': 'rsfi', 'label': 'RSFi', 'field': 'rsfi', 'align': 'right'},
#     #                 {'name': 'ti', 'label': 'ti', 'field': 'ti', 'align': 'right'},
#     #                 {'name': 'mawpi', 'label': 'MAWPi', 'field': 'mawpi', 'align': 'right'},
#     #                 {'name': 'ref_point', 'label': 'Ref Point', 'field': 'reference_point_num', 'align': 'right'},
#     #                 {'name': 'year', 'label': 'Year', 'field': 'year', 'align': 'right'},  # Changed from year_i
#     #                 {'name': 'fca', 'label': 'FCA', 'field': 'fca', 'align': 'right'},
#     #                 {'name': 'fcaml', 'label': 'FCAml', 'field': 'fca_ml', 'align': 'right'},  # Changed from fcaml
#     #                 {'name': 'rt', 'label': 'Rt', 'field': 'rt', 'align': 'right'},
#     #                 {'name': 'flag', 'label': 'Flag', 'field': 'flag', 'align': 'center'},
#     #                 {'name': 'lim_flaw', 'label': 'Lim Flaw Check', 'field': 'lim_flaw_check', 'align': 'right'},
#     #                 {'name': 'tc', 'label': 'tc', 'field': 'tc', 'align': 'right'},
#     #                 {'name': 'rsfr', 'label': 'RSFr', 'field': 'rsfr', 'align': 'right'}
#     #             ]
#     #             rows = window.get('subsection_details', [])
#     #             if rows:  # Safety check
#     #                 ui.table(columns=columns, rows=rows, row_key='i').classes('w-full')
        
#     #     # BURST - Year summaries table (Table 2)
#     #     if analysis_type == 'burst' and window.get('year_summaries'):
#     #         with ui.expansion('Year Summary (Table 2)', icon='timeline').classes('w-full mt-4'):
#     #             columns = [
#     #                 {'name': 'year', 'label': 'Year', 'field': 'year', 'align': 'center'},
#     #                 {'name': 'rsf_min', 'label': 'RSFmin', 'field': 'rsf_min', 'align': 'right'},
#     #                 {'name': 'lambda_max', 'label': 'LambdaMax', 'field': 'lambda_max', 'align': 'right'},
#     #                 {'name': 'rsf_rsfa', 'label': 'RSFmin/RSFa', 'field': 'rsf_rsfa_ratio', 'align': 'right'},
#     #                 {'name': 'rsf_rsfa_limit', 'label': 'RSFmin/RSFa_limit', 'field': 'rsf_rsfa_limit_ratio', 'align': 'right'},
#     #                 {'name': 'rsfa_limit', 'label': 'RSFa_limit', 'field': 'rsfa_limit', 'align': 'right'},
#     #                 {'name': 'mawp', 'label': 'MAWPi', 'field': 'mawp', 'align': 'right'}
#     #             ]
#     #             rows = window.get('year_summaries', [])
#     #             if rows:  # Safety check
#     #                 ui.table(columns=columns, rows=rows, row_key='year').classes('w-full')
        
#     #     # COLLAPSE - Point-by-point details (Table 1)
#     #     if analysis_type == 'collapse' and window.get('point_details'):
#     #         with ui.expansion('Point Details (Table 1)', icon='view_list').classes('w-full mt-4'):
#     #             columns = [
#     #                 {'name': 'k', 'label': 'k', 'field': 'k', 'align': 'center'},
#     #                 {'name': 'thickness', 'label': 'ti*25.4 (mm)', 'field': 'thickness_mm', 'align': 'right'},
#     #                 {'name': 'position', 'label': 'Si Position (mm)', 'field': 'position_mm', 'align': 'right'},
#     #                 {'name': 'allowable', 'label': 'AllowableCollapsePlastic (psi)', 'field': 'allowable_collapse_plastic_psi', 'align': 'right'},
#     #                 {'name': 'year', 'label': 'year_i', 'field': 'year_i', 'align': 'center'}
#     #             ]
#     #             rows = window['point_details']
#     #             ui.table(columns=columns, rows=rows, row_key='k').classes('w-full')
        
#     #     # COLLAPSE - Year progression (Table 2)
#     #     if analysis_type == 'collapse' and window.get('year_progression'):
#     #         with ui.expansion('Year Progression (Table 2)', icon='timeline').classes('w-full mt-4'):
#     #             columns = [
#     #                 {'name': 'year', 'label': 'year_i', 'field': 'year', 'align': 'center'},
#     #                 {'name': 'mawpr', 'label': 'MAWPr', 'field': 'mawpr', 'align': 'right'},
#     #                 {'name': 'sf', 'label': 'Safety_factor', 'field': 'safety_factor', 'align': 'right'}
#     #             ]
#     #             rows = window['year_progression']
#     #             ui.table(columns=columns, rows=rows, row_key='year').classes('w-full')
        
#     #     # CF BOTTOM/TOP - Year results
#     #     # CF BOTTOM/TOP - Year results
#     #     if analysis_type in ['cf_bottom', 'cf_top'] and window.get('year_results'):
#     #         with ui.expansion('Year Results', icon='timeline').classes('w-full mt-4'):
#     #             columns = [
#     #                 {'name': 'year', 'label': 'year', 'field': 'year', 'align': 'center'},
#     #                 {'name': 'fca', 'label': 'FCA (mm)', 'field': 'fca_ml', 'align': 'right'},  # Changed from 'fca'
#     #                 {'name': 'tc', 'label': 'tc (mm)', 'field': 'tc', 'align': 'right'},
#     #                 {'name': 'di', 'label': 'Di (mm)', 'field': 'din_corr', 'align': 'right'},  # Changed from 'di'
#     #                 {'name': 'df', 'label': 'Df (mm)', 'field': 'df', 'align': 'right'},
#     #                 {'name': 'groove_length', 'label': 'Groove Length', 'field': 'c_groove_length', 'align': 'right'},  # Changed
#     #                 {'name': 'rt', 'label': 'Rt', 'field': 'rt', 'align': 'right'},
#     #                 {'name': 'ai', 'label': 'Ai (mm²)', 'field': 'ai', 'align': 'right'},
#     #                 {'name': 'aio', 'label': 'Aio (mm²)', 'field': 'aio', 'align': 'right'},
#     #                 {'name': 'lambda', 'label': 'λ', 'field': 'lamda_i', 'align': 'right'},  # Changed from 'lambda'
#     #                 {'name': 'max_stress', 'label': 'Max Stress', 'field': 'maximum_stress', 'align': 'right'},
#     #                 {'name': 'uf', 'label': 'Utilization Factor', 'field': 'utilization_factor', 'align': 'right'},  # Need to calculate
#     #                 {'name': 'groove_depth', 'label': 'Groove Depth (mm)', 'field': 'd', 'align': 'right'}  # Changed from 'groove_depth'
#     #             ]
#     #             rows = window.get('year_results', [])
        
#     #             # Add calculated utilization factor
#     #             for row in rows:
#     #                 if 'maximum_stress' in row and 'safety_factor' in row:
#     #                     row['utilization_factor'] = 1.0 / row['safety_factor'] if row['safety_factor'] > 0 else 0
                
#     #             if rows:  # Safety check
#     #                 ui.table(columns=columns, rows=rows, row_key='year').classes('w-full')

#     def _create_metric_card(label: str, value: str, unit: str):
#         """Create a metric display card."""
#         with ui.card().classes('p-3'):
#             ui.label(label).classes('text-xs text-gray-500')
#             with ui.row().classes('items-baseline gap-1'):
#                 ui.label(value).classes('text-lg font-semibold')
#                 if unit:
#                     ui.label(unit).classes('text-sm text-gray-500')

#     # def _toggle_window_cards():
#     #     is_global = mode_switch.value
#     #     local_card.visible = not is_global
#     #     global_card.visible = is_global
#     def _toggle_window_cards():
#         """Toggle visibility of Local/Global option cards based on mode."""
#         is_global = mode_switch.value
#         local_card.visible = not is_global
#         global_card.visible = is_global

#     def _recompute_derived_inputs():
#         """Compute derived values that are calculated, not input."""
#         try:
#             # Reference WT = nominal * 25.4
#             ref_wt = round(float(values['nominal_wall_in'].value) * MM_PER_IN, 3)
#             values['reference_wall_thickness_mm'].value = ref_wt

#             # GML mirrors LML
#             values['corrosion_rate_gml_mm_per_yr'].value = round(float(values['corrosion_rate_lml_mm_per_yr'].value), 3)

#             top_internal = float(values['top_internal_pressure_psi'].value or 0.0)
#             mud_ppg = float(values['internal_mud_ppg'].value or 0.0)
#             water_depth = float(values['water_depth_ft'].value or 0.0)
            
#             bottom_internal = top_internal + (mud_ppg * PSI_PER_FT_MUD_PER_PPG * water_depth)
#             bottom_external = PSI_PER_FT_WATER * water_depth
#             differential = bottom_internal - bottom_external
            
#             values['bottom_internal_pressure_psi'].value = round(bottom_internal, 3)
#             values['bottom_external_pressure_psi'].value = round(bottom_external, 3)
#             values['differential_pressure_psi'].value = round(differential, 3)

#             # Auto-calculate c from grid/geometry
#             g = getattr(getattr(ctx, 'state', None), 'grid_mm', None)
#             c_auto = _derive_c_mm(
#                 g,
#                 float(values['external_diameter_in'].value or 0.0),
#                 float(values['internal_diameter_in'].value or 0.0),
#                 float(values['nominal_wall_in'].value or 0.0),
#                 default_bins=int(getattr(inputs, 'lml_row_size', 64) or 64),
#             )
#             values['c_factor'].value = round(c_auto, 3)

#         except Exception:
#             pass

#     # Hidden inputs that need to be in the data dict but not shown
#     # Create them as hidden values
#     hidden_values = {
#         'loss_mm': inputs.loss_mm,
#         'groove_angle_deg': inputs.groove_angle_deg,
#         'groove_depth_mm': inputs.groove_depth_mm,
#         'bending_mx_ft_kips': inputs.bending_mx_ft_kips,
#     }



#     # ---------- progress + updaters (rest remains same) ----------
#     prog_q: "queue.Queue[tuple[float,str]]" = queue.Queue()

    

#     # # Debug refresh button
#     # with ui.row().classes('w-full justify-center mt-4'):
#     #     def manual_refresh():
#     #         if hasattr(calc_screen, 'last_output'):
#     #             _update_individual_charts(calc_screen.last_output)
#     #             ui.notify('Charts refreshed')
#     #         else:
#     #             ui.notify('No calculation results to refresh')
        
#     #     ui.button('Manual Chart Refresh', on_click=manual_refresh).classes('bg-blue-500')
#     def _restore_results(results):
#         """Restore calculation results to UI."""
#         if results:
#             push_results(results)
#             _update_lml_table_and_chart(results)
            
#             run_analyses = preserved_run_analyses or {
#                 'collapse': True,
#                 'burst': True, 
#                 'cf_bottom': True,
#                 'cf_top': True
#             }
            
#             _last_run_analyses['analyses'] = run_analyses
#             # Show tabs
#             tabs_container.visible = True
#             tab_refs['overview'].visible = True
#             tab_refs['collapse'].visible = run_analyses.get('collapse', False)
#             tab_refs['burst'].visible = run_analyses.get('burst', False)
#             tab_refs['cf_bottom'].visible = run_analyses.get('cf_bottom', False)
#             tab_refs['cf_top'].visible = run_analyses.get('cf_top', False)

#             # Restore window results
#             if 'windows' in results:
#                 window_results_storage.clear()
#                 for analysis_type in ['collapse', 'burst', 'cf_bottom', 'cf_top']:
#                     if analysis_type in results['windows']:
#                         window_results_storage[analysis_type] = results['windows'][analysis_type]

#             _update_individual_charts(preserved_results)

#     # def _sync_batch_with_calc(ctx, calc_session):
#     #     """Sync calculation results back to batch."""
#     #     if not calc_session.parent_batch_id:
#     #         return
        
#     #     batch_session = ctx.batch.active_sessions.get(calc_session.parent_batch_id)
#     #     if not batch_session:
#     #         return
        
#     #     for file_tab in batch_session.file_tabs:
#     #         if file_tab.file_id == calc_session.file_id:
#     #             file_tab.calc_full_data = calc_session.results
#     #             file_tab.calc_results = {
#     #                 'ep_remaining_life_years': calc_session.results.get('ep_remaining_life_years', 0),
#     #                 'ip_remaining_life_years': calc_session.results.get('ip_remaining_life_years', 0),
#     #                 'min_rl_cf_bottom_years': calc_session.results.get('min_rl_cf_bottom_years', 0),
#     #                 'min_rl_cf_top_years': calc_session.results.get('min_rl_cf_top_years', 0),
#     #             }
#     #             file_tab.status = 'complete'
#     #             ctx.batch.save_session(batch_session.session_id)
#     #             break
            

#     def _update_lml_table_and_chart(out: Dict[str, float]) -> None:
#         # Get the stored run_analyses
#         run_analyses = _last_run_analyses.get('analyses', {})
#         if not run_analyses:
#             # Fall back to checking all if not stored
#             run_analyses = {
#                 'collapse': True,
#                 'burst': True,
#                 'cf_bottom': True,
#                 'cf_top': True
#             }
        
#         # Update table
#         tbl = _lml_tbl_ref['tbl']
#         if tbl:
#             mode = (out.get('mode') or out.get('analysis_mode') or '').lower()

#             if mode == 'global' and isinstance(out.get('windows'), dict):
#                 rows = []
                
#                 # Add Collapse row
#                 if run_analyses.get('collapse', False):
#                     rows.append({
#                         'mode': 'Collapse',
#                         'rl': out.get('min_rl_collapse_years'),
#                         'pos': out.get('min_rl_collapse_pos_mm')
#                     })
                
#                 # Add Burst row
#                 if run_analyses.get('burst', False):
#                     rows.append({
#                         'mode': 'Burst',
#                         'rl': out.get('min_rl_burst_years'),
#                         'pos': out.get('min_rl_burst_pos_mm')
#                     })
                
#                 # Add CF Bottom row
#                 if run_analyses.get('cf_bottom', False):
#                     rows.append({
#                         'mode': 'CF Bottom',
#                         'rl': out.get('min_rl_cf_bottom_years'),
#                         'pos': out.get('min_rl_cf_bottom_pos_mm')
#                     })
                
#                 # Add CF Top row
#                 if run_analyses.get('cf_top', False):
#                     rows.append({
#                         'mode': 'CF Top',
#                         'rl': out.get('min_rl_cf_top_years'),
#                         'pos': out.get('min_rl_cf_top_pos_mm')
#                     })
                    
#             else:  # Local mode
#                 rows = []
                
#                 # In local mode, still show all 4 analyses
#                 if run_analyses.get('collapse', False):
#                     rows.append({
#                         'mode': 'Collapse', 
#                         'rl': out.get('ep_remaining_life_years'), 
#                         'pos': None
#                     })
                
#                 if run_analyses.get('burst', False):
#                     rows.append({
#                         'mode': 'Burst', 
#                         'rl': out.get('ip_remaining_life_years'), 
#                         'pos': None
#                     })
                
#                 if run_analyses.get('cf_bottom', False):
#                     rows.append({
#                         'mode': 'CF Bottom',
#                         'rl': out.get('cf_bottom_remaining_life_years') or out.get('cf_remaining_life_years'),
#                         'pos': None
#                     })
                
#                 if run_analyses.get('cf_top', False):
#                     rows.append({
#                         'mode': 'CF Top',
#                         'rl': out.get('cf_top_remaining_life_years') or out.get('cf_remaining_life_years'),
#                         'pos': None
#                     })

#             # Format the values
#             for r in rows:
#                 if isinstance(r.get('rl'), (float, int)):
#                     r['rl'] = round(float(r['rl']), 1)
#                 else:
#                     r['rl'] = None  # Set to None if no value
                    
#                 if isinstance(r.get('pos'), (float, int)):
#                     r['pos'] = round(float(r['pos']), 1)
#                 else:
#                     r['pos'] = None  # Set to None if no value

#             tbl.rows = rows
#             tbl.update()

        
#         # Update chart with extensive debugging
#         ch = _lml_chart_ref['chart']
#         if not ch:
#             print("ERROR: Chart ref is None")
#             return

#         xs = out.get('positions_mm', []) or []
        
#         # Get series data
#         series_data = {
#             'cf_bottom': out.get('series_cf_bottom_years', []),
#             'collapse': out.get('series_collapse_years', []),
#             'cf_top': out.get('series_cf_top_years', []),
#             'burst': out.get('series_burst_years', [])
#         }
        
#         # Build new series
#         new_series = []
#         series_configs = [
#             ('cf_bottom', 'Tension/BM & Int. Pressure (Bottom)', '#10b981'),
#             ('collapse', 'Collapse Pressure (Longitudinal)', '#3b82f6'),
#             ('cf_top', 'Tension (Top)', '#f59e0b'),
#             ('burst', 'Burst Pressure (Longitudinal, Bottom)', '#ef4444')
#         ]
        
#         for key, name, color in series_configs:
#             if run_analyses.get(key, False) and series_data[key]:
#                 new_series.append({
#                     'type': 'line',
#                     'name': name,
#                     'data': series_data[key],
#                     'showSymbol': True,
#                     'symbol': 'circle',
#                     'smooth': False,
#                     'itemStyle': {'color': color},
#                     'lineStyle': {'width': 2}
#                 })
        
#         # APPROACH 1: Direct modification
#         # Update xAxis data
#         if isinstance(ch.options.get('xAxis'), list):
#             ch.options['xAxis'][0]['data'] = xs
#         else:
#             ch.options['xAxis']['data'] = xs
        
#         # Replace series
#         ch.options['series'] = new_series
        
#         # Force update
#         ch.update()
        
#         # If that doesn't work, try forcing a refresh with a small delay
#         import asyncio
#         async def delayed_update():
#             await asyncio.sleep(0.1)
#             ch.update()
        
#         asyncio.create_task(delayed_update())

#     if preserved_results:
#         # Call this after all UI elements are created
#         ui.timer(0.1, lambda: _restore_results(preserved_results), once=True)

#     # ---------- calculate ----------
#     async def on_calculate_async():
#         if not current_grid:
#             print(current_grid)
#             ui.notify('No dataset loaded', type='error')
#             return

#         # Gather all inputs including hidden values
#         data = {k: w.value for k, w in values.items()}
#         print(f"DEBUG: Captured yield_capacity in data dict = {data.get('yield_capacity_psi')}")

#         session_id = None
#         file_id = None

#         data.update(hidden_values)  # Add hidden calculated values
#         # data['analysis_mode'] = 'global' if int(mode_slider.value) == 1 else 'local'
#         data['analysis_mode'] = 'global' if mode_switch.value else 'local'
#         data['run_cf_sensitivity'] = cf_sensitivity_checkbox.value if mode_switch.value else False
        
#         run_analyses = {
#             'collapse': analysis_toggles['collapse'].value,
#             'burst': analysis_toggles['burst'].value,
#             'cf_bottom': analysis_toggles['cf_bottom'].value,
#             'cf_top': analysis_toggles['cf_top'].value,
#         }
        
#         _last_run_analyses['analyses'] = run_analyses

#         ins = CalcInputs.from_dict(data)
        
#         print(f"DEBUG: CalcInputs.yield_capacity_psi = {ins.yield_capacity_psi}")
#         # Keep visibility-specific flags
#         for k in ('axial_lml_col_size', 'collapse_lml_col_size', 'von_mises_lml_col_size', 'burst_lml_col_size',
#                   'global_window_points', 'global_window_step_points', 'global_start_col_points'):
#             if k in data:
#                 setattr(ins, k, data[k])

#         g = current_grid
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

#         def _progress(frac: float, label: str = '') -> None:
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
#             out = await asyncio.to_thread(engine.compute, ins, g, ins.s_mm, c_auto, _progress, run_analyses)
#             print(f"DEBUG on_calculate_async received:")
#             print(f"  - run_analyses: {run_analyses}")
#             print(f"  - positions_mm: {len(out.get('positions_mm', []))} points")
#             print(f"  - series data lengths: collapse={len(out.get('series_collapse_years', []))}, "
#                 f"burst={len(out.get('series_burst_years', []))}, "
#                 f"cf_bottom={len(out.get('series_cf_bottom_years', []))}, "
#                 f"cf_top={len(out.get('series_cf_top_years', []))}")
#         finally:
#             drain_task.cancel()

#         pb.set_value(1.0)
#         push_results(out)
#         _update_lml_table_and_chart(out)

#         # ========== ADD THIS SECTION HERE ==========
#         # Save calculation state
#         # session_id = ctx.calc_state.save_calc_state(
#         #     dataset_id=dataset_id,
#         #     file_id=file_id,  # This is now defined
#         #     inputs=ins,
#         #     results=out,
#         #     mode='batch' if is_batch_mode else 'single',
#         #     batch_info={
#         #         'batch_id': getattr(ctx.state, 'batch_return_session_id', None),
#         #         'file_id': file_id
#         #     } if is_batch_mode else None,
#         #     grid_mm=g,
#         #     run_analyses=run_analyses  # Add this too
#         # )
#         # ctx.state.calc_session_id = session_id
        
#         # # Sync with batch if needed
#         # if is_batch_mode:  # Changed from from_batch
#         #     _sync_batch_with_calc(ctx, CalcSession(
#         #         session_id=session_id,
#         #         dataset_id=dataset_id,
#         #         inputs=ins,
#         #         results=out,
#         #         mode='batch',
#         #         parent_batch_id=getattr(ctx.state, 'batch_return_session_id', None),
#         #         file_id=file_id,
#         #         grid_mm=g
#         #     ))
#         analysis_id = await asyncio.to_thread(
#             ctx.analysis_service.run_analysis,
#             'corrosion_lml',
#             dataset_id,
#             data,  # inputs as dict
#             current_grid,
#             session_id,
#             file_id
#         )
        
#         # Update URL to include analysis_id
#         new_url = f'/corrosion/lml/calc/{dataset_id}/{analysis_id}'
        
#         # Navigate to the new URL with the analysis_id
#         ui.navigate.to(new_url)
        
#         ui.notify('Analysis saved', type='positive')
#         # ========== END OF NEW SECTION ==========

#         print(f"DEBUG: Output keys: {out.keys()}")
#         print(f"DEBUG: Has windows? {'windows' in out}")

#         # Store comprehensive window results
#         if 'windows' in out:
#             window_results_storage.clear()
#             for analysis_type in ['collapse', 'burst', 'cf_bottom', 'cf_top']:
#                 if analysis_type in out['windows']:
#                     window_results_storage[analysis_type] = out['windows'][analysis_type]
#                     print(f"DEBUG: Stored {len(out['windows'][analysis_type])} windows for {analysis_type}")
#                     # Debug: print first window data
#                     if out['windows'][analysis_type]:
#                         first_window = out['windows'][analysis_type][0]
#                         print(f"First {analysis_type} window: pos={first_window.get('position_mm'):.1f}, rl={first_window.get('remaining_life'):.1f}")
#         else:
#             print("DEBUG: No 'windows' key in output!")

#         # Hide all window details initially
#         for refs in analysis_ui_refs.values():
#             if 'window_details' in refs:
#                 refs['window_details'].style('display: none')
#         _update_individual_charts(out)
#         calc_screen.last_output = out

#         if 'windows' in out:
#             window_results_storage.clear()
#             for analysis_type in ['collapse', 'burst', 'cf_bottom', 'cf_top']:
#                 if analysis_type in out['windows']:
#                     window_results_storage[analysis_type] = out['windows'][analysis_type]

#         # Hide all window details initially
#         for refs in analysis_ui_refs.values():
#             if 'window_details' in refs:
#                 refs['window_details'].style('display: none')

#         # ADD THIS after the updates:
#         tabs_container.visible = True
#         tab_refs['overview'].visible = True
#         tab_refs['collapse'].visible = run_analyses.get('collapse', False)
#         tab_refs['burst'].visible = run_analyses.get('burst', False)
#         tab_refs['cf_bottom'].visible = run_analyses.get('cf_bottom', False)
#         tab_refs['cf_top'].visible = run_analyses.get('cf_top', False)

#         # Set active tab
#         if tab_refs['overview'].visible:
#             tabs.value = tab_overview
#         elif tab_refs['collapse'].visible:
#             tabs.value = tab_collapse
#         elif tab_refs['burst'].visible:
#             tabs.value = tab_burst
#         elif tab_refs['cf_bottom'].visible:
#             tabs.value = tab_cf_bottom
#         elif tab_refs['cf_top'].visible:
#             tabs.value = tab_cf_top

#         status_lbl.set_text('Up to date')
#         calc_btn.enable()

    
    

#     def mark_dirty(*_):
#         """Mark form as dirty when any input changes."""
#         _recompute_derived_inputs()
#         _toggle_window_cards()
#         status_lbl.set_text('Inputs changed - press Calculate')

#     def on_mode_change(e):
#         """Handle mode switch changes."""
#         is_global = e.value
#         # Update label
#         mode_lbl.set_text('Global' if is_global else 'Local')
#         # Toggle card visibility
#         _toggle_window_cards()
#         # Mark form as dirty
#         mark_dirty()

#     if preserved_inputs:  # <-- Change from calc_session to preserved_inputs
#         print(f"DEBUG: Restoring saved inputs to UI")
        
#         # For each field, update its value from saved inputs
#         for field_name, ui_element in values.items():
#             if hasattr(preserved_inputs, field_name):  # <-- Use preserved_inputs
#                 saved_value = getattr(preserved_inputs, field_name)
#                 if saved_value is not None:
#                     ui_element.value = saved_value
#                     print(f"  Restored {field_name} = {saved_value}")
        
#         # Restore mode switch if it exists
#         if hasattr(preserved_inputs, 'analysis_mode'):  # <-- Use preserved_inputs
#             mode_switch.value = (preserved_inputs.analysis_mode == 'global')
        
#         # Restore analysis toggles
#         if preserved_run_analyses:  # <-- Use preserved_run_analyses directly
#             for key, toggle in analysis_toggles.items():
#                 if key in preserved_run_analyses:
#                     toggle.value = preserved_run_analyses[key]
        
#         # Now call the function to update derived fields
#         _recompute_derived_inputs()
#         _toggle_window_cards()

#     # ---------- ATTACH ALL HANDLERS ----------

#     # Input field handlers
#     for w in values.values():
#         w.on('change', mark_dirty)
#         w.on('blur', _recompute_derived_inputs)

#     # Mode switch handler (using the correct method)
#     mode_switch.on_value_change(on_mode_change)

#     # Calculate button handler
#     calc_btn.on('click', on_calculate_async)

#     # ---------- INITIAL SETUP ----------
#     _toggle_window_cards()
#     _recompute_derived_inputs()


































































# from typing import Dict, Optional, List, Tuple, Any
# from nicegui import ui
# from ..screens import screen
# from ..components.nav import nav_header
# from ..components.command_palette import install_command_palette
# from ..services.calc_engine import CalcInputs, CalcEngine, MM_PER_IN,PSI_PER_FT_WATER, PSI_PER_FT_MUD_PER_PPG
# import asyncio, queue, math
# from datetime import datetime
# from ..components.grids.window_grid import create_grid_visualization
# from ..services.calc_state_manager import CalcSession
# from urllib.parse import parse_qs

# BLUE = 'blue-input'
# CONTAINER_CLASS = 'w-full max-w-[1920px] mx-auto px-3'
# COLUMN_GAP_X = 'gap-6'   # Gap X between elements in same row
# COLUMN_GAP_Y = 'gap-6'  # Gap Y between columns  
# CHART_COLUMN_CLASS = 'flex-1 min-w-0'
# RESULTS_COLUMN_WIDTH = '15%'

# def _check_grid_changed(current_grid, saved_grid):
#     """Check if grid has changed by comparing dimensions and a sample of values."""
#     if current_grid is None and saved_grid is None:
#         return False
#     if (current_grid is None) != (saved_grid is None):
#         return True
#     if current_grid and saved_grid:
#         # Compare dimensions
#         if len(current_grid) != len(saved_grid):
#             return True
#         if current_grid and len(current_grid) > 0:
#             if len(current_grid[0]) != len(saved_grid[0]):
#                 return True
#         # Sample check: compare first, middle, and last values
#         try:
#             if current_grid[0][0] != saved_grid[0][0]:
#                 return True
#             mid_row = len(current_grid) // 2
#             mid_col = len(current_grid[0]) // 2 if current_grid[0] else 0
#             if current_grid[mid_row][mid_col] != saved_grid[mid_row][mid_col]:
#                 return True
#         except (IndexError, TypeError):
#             return True
#     return False

# @screen('/corrosion/lml/calc')
# def calc_screen(ctx, dataset_id: str, analysis_id: Optional[str] = None):
#     # Now dataset_id is passed directly - no need for JavaScript!
#     if not dataset_id:
#         ui.notify('No dataset specified', type='error')
#         ui.navigate.to('/corrosion/lml/single')
#         return
    
#     # Load dataset immediately
#     dataset = ctx.datasets.get(dataset_id)
#     if not dataset:
#         ui.notify('Dataset not found', type='error')
#         ui.navigate.to('/corrosion/lml/single')
#         return
    
#     current_grid = dataset.df.iloc[:, 1:].values.tolist()
    
#     # Load analysis if provided
#     calc_session = None
#     if analysis_id:
#         calc_session = ctx.analysis_service.get_analysis(analysis_id)
    
    
    
#     # Extract saved state
#     preserved_inputs = None
#     preserved_results = None
#     preserved_run_analyses = None
#     preserved_grid = None
    
#     if calc_session:
#         preserved_inputs = calc_session.get('inputs')
#         preserved_results = calc_session.get('results')
#         metadata = calc_session.get('metadata', {})
#         preserved_run_analyses = metadata.get('run_analyses')
#         preserved_grid = calc_session.get('grid_data')
    
#     # Check if grid changed
#     grid_changed = False
#     if analysis_id and calc_session:  # Only check if loading an old analysis
#         grid_changed = _check_grid_changed(current_grid, preserved_grid)
        
    

#     inputs = CalcInputs()

#     # Storage for UI element references (needed to update tabs later)
#     chart_instances = {
#         'collapse': None,
#         'burst': None,
#         'cf_bottom': None,
#         'cf_top': None
#     }
    
#     window_results_storage = {}
#     analysis_ui_refs = {
#         'collapse': {},
#         'burst': {},
#         'cf_bottom': {},
#         'cf_top': {}
#     }

#     def setup_chart_click_events(chart_element, chart_name):
#         """Setup click events for any chart."""
#         js_code = f"""
#             const chartEl = getElement({chart_element.id});
#             if (chartEl && chartEl.chart) {{
#                 chartEl.chart.off('click');
#                 chartEl.chart.on('click', function(params) {{
#                     if (params.componentType === 'series') {{
#                         chartEl.$emit('series_click', {{
#                             chartName: '{chart_name}',
#                             dataIndex: params.dataIndex,
#                             value: params.value,
#                             name: params.name
#                         }});
#                     }}
#                 }});
#                 console.log('Click events configured for {chart_name}');
#             }}
#         """
#         ui.run_javascript(js_code)

#     """3-column calc page: Inputs | Chart + LML/Global table - VBA parity."""
#     # ---------- NAV / PALETTE ----------
#     nav_header(active='calc', dataset_id=dataset_id)
#     install_command_palette()


#     # ---------- styles ----------
#     ui.add_head_html("""
#     <style>
#     #   .sticky-toolbar { position: sticky; top: 56px; z-index: 15; }
#     #   .sticky-toolbar .toolbar { background:#fff; padding:6px 10px; border-bottom:1px solid #e5e7eb; }
#     .sticky-toolbar { 
#         position: sticky; 
#         top: 56px; 
#         z-index: 15; 
#         padding-top: 8px;  /* Add top padding */
#         padding-bottom: 8px;  /* Add bottom padding */
#     }
#     .sticky-toolbar .toolbar { 
#         background:#fff; 
#         padding:6px 10px; 
#         border-bottom:1px solid #e5e7eb; 
#     }                 
#     #   .blue-input input { background:#eaf2ff !important; }
#     #   .gray-input input { background:#f3f4f6 !important; }
#       .kpi { padding:6px 0; border-bottom:1px dashed #eee; }
#       .kpi:last-child { border-bottom:none; }
#       .muted { color:#6b7280; }
#       .mono  { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace; }
#       .card-title { font-size: 13px; font-weight: 600; color:#4b5563; }
                     
#       /* Modern input field styling */
#     .blue-input .q-field__control {
#         background: linear-gradient(to right, #eaf2ff 0%, #f5f9ff 100%) !important;
#         border-radius: 6px;
#         padding: 2px 12px;
#         border: 1px solid #c8dcff;
#         transition: all 0.2s ease;
#     }
    
#     .blue-input .q-field__control:hover {
#         border-color: #a8c8ff;
#         box-shadow: 0 1px 3px rgba(59, 130, 246, 0.1);
#     }
    
#     .gray-input .q-field__control {
#         background: #f9fafb !important;
#         border-radius: 6px;
#         padding: 2px 12px;
#         border: 1px solid #e5e7eb;
#     }
    
#     /* Remove inner input background */
#     .blue-input input,
#     .gray-input input {
#         background: transparent !important;
#     }
    
#     /* Better focus states */
#     .blue-input.q-field--focused .q-field__control {
#         border-color: #3b82f6 !important;
#         box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1) !important;
#     }
                     
#     /* Smooth animations for window details */
#     .window-details-card {
#         overflow: hidden;
#         transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
#     }
    
#     .window-details-entering {
#         animation: slideDown 0.4s ease-out forwards;
#     }
    
#     .window-details-hiding {
#         animation: slideUp 0.3s ease-in forwards;
#     }
    
#     @keyframes slideDown {
#         from {
#         opacity: 0;
#         transform: translateY(-20px) scale(0.95);
#         }
#         to {
#         opacity: 1;
#         transform: translateY(0) scale(1);
#         }
#     }
    
#     @keyframes slideUp {
#         from {
#         opacity: 1;
#         transform: translateY(0) scale(1);
#         }
#         to {
#         opacity: 0;
#         transform: translateY(-20px) scale(0.95);
#         }
#     }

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
#     _last_run_analyses = {'analyses': None}


#     with ui.element('div').classes('sticky-toolbar'):
#         with ui.row().classes('toolbar items-center justify-between py-2'):
#             ui.label('Calculation Form').classes('text-sm text-gray-600')
#             with ui.row().classes('items-center gap-3'):
#                 grid_info = ui.label('-').classes('text-xs muted mono')
                
#                 # Switch with labels
#                 ui.label('Local').classes('text-xs text-gray-600')
#                 mode_switch = ui.switch(value=True)  # True = Global, False = Local
#                 mode_lbl = ui.label('Global').classes('text-xs text-gray-600')
                
#                 status_lbl = ui.label('Waiting for input…').classes('text-xs text-gray-500')
#                 pb = ui.linear_progress(value=0.0).props('rounded').classes('w-56').style('min-width:220px')
#                 calc_btn = ui.button('Calculate').props('outline')
#                 # ui.button('Back to Grid',
#                 #         on_click=lambda: ui.run_javascript("window.location.assign('/corrosion/lml/single')"),
#                 #         ).props('outline')
#                 def go_to_grid():
#                     if dataset_id:
#                         ui.navigate.to(f'/corrosion/lml/single?dataset_id={dataset_id}')
#                     else:
#                         ui.navigate.to('/corrosion/lml/single')
                
#                 ui.button('Back to Grid', on_click=go_to_grid).props('outline')

#     if grid_changed and calc_session:
#         with ui.element('div').classes(CONTAINER_CLASS):
#             with ui.card().classes('w-full mb-3 bg-yellow-50 border-yellow-300'):
#                 with ui.row().classes('items-center gap-3'):
#                     ui.icon('warning', size='lg').classes('text-yellow-600')
#                     ui.label('Grid data has changed since last calculation. Previous results have been cleared to avoid confusion. Please run Calculate again with the new grid.').classes('text-sm')
                    
#     # ---------- Analysis Selection ----------
#     # with ui.card().classes('w-full mx-3 mb-3'):
#     with ui.element('div').classes(CONTAINER_CLASS):
#         with ui.card().classes('w-full mb-3'):
#             with ui.row().classes('items-center justify-between p-2'):
#                 ui.label('Select Analyses to Run').classes('text-sm font-semibold')
#                 with ui.row().classes('gap-4'):
#                     analysis_toggles = {
#                         'collapse': ui.checkbox('Collapse', value=True),
#                         'burst': ui.checkbox('Burst', value=True),
#                         'cf_bottom': ui.checkbox('CF Bottom', value=True),
#                         'cf_top': ui.checkbox('CF Top', value=True),
#                     }

#                     ui.separator().props('vertical')
#                     cf_sensitivity_checkbox = ui.checkbox('Sensitivity (Global CF)', value=False)
        
#     # ---------- Navigation Tabs (5 tabs total) ----------
#     tab_refs = {}
#     tabs_container = ui.element('div').classes('w-full')
#     tabs_container.visible = False  # Initially hidden until calculation

#     with tabs_container:
#         with ui.tabs().classes('w-full') as tabs:
#             tab_overview = ui.tab('Overview', icon='dashboard')
#             tab_refs['overview'] = tab_overview
            
#             tab_collapse = ui.tab('Collapse', icon='compress')
#             tab_refs['collapse'] = tab_collapse
#             tab_collapse.visible = False
            
#             tab_burst = ui.tab('Burst', icon='expand')
#             tab_refs['burst'] = tab_burst
#             tab_burst.visible = False
            
#             tab_cf_bottom = ui.tab('CF Bottom', icon='south')
#             tab_refs['cf_bottom'] = tab_cf_bottom
#             tab_cf_bottom.visible = False
            
#             tab_cf_top = ui.tab('CF Top', icon='north')
#             tab_refs['cf_top'] = tab_cf_top
#             tab_cf_top.visible = False

#         # with ui.tab_panels(tabs, value=tab_overview).classes('w-full'):
#         with ui.tab_panels(tabs, value=tab_overview).classes('w-full') as tab_panels:
            
#             # ---------- OVERVIEW TAB ----------
#             with ui.tab_panel(tab_overview):
#                 # ... existing 3-column layout ...
#                 pass
            
#             # ---------- COLLAPSE TAB ----------
#             with ui.tab_panel(tab_collapse).style('padding: 16px 0'):
#                 # with ui.column().classes('w-full '):
#                 with ui.element('div').classes(CONTAINER_CLASS): 
#                     # Analysis-specific row
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} items-stretch'):
#                         # Results cards column (width based on content)
#                         results_column = ui.column().classes(f'shrink-0 {COLUMN_GAP_X}')
#                         results_column.style(f'width: {RESULTS_COLUMN_WIDTH}') 
#                         with results_column:
#                             with ui.card().classes('w-full'):
#                                 ui.label('Collapse Analysis').classes('font-semibold mb-2')
#                                 with ui.column().classes('w-full'):
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Collapse Pressure:').classes('text-sm')
#                                         collapse_pressure_lbl = ui.label('-').classes('font-mono')
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Axial Tension:').classes('text-sm')
#                                         collapse_tension_lbl = ui.label('-').classes('font-mono')
                            
#                             with ui.card().classes('w-full'):
#                                 ui.label('Results').classes('font-semibold mb-2')
#                                 collapse_rl_lbl = ui.label('-').classes('text-3xl font-bold text-blue-600')
#                                 ui.label('years remaining life').classes('text-sm text-gray-500')
                                
#                                 ui.separator().classes('my-1')
                                
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('Safety Factor:').classes('text-sm')
#                                     collapse_sf_lbl = ui.label('-').classes('font-mono')
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('MAWPr:').classes('text-sm')
#                                     collapse_mawpr_lbl = ui.label('-').classes('font-mono')
                        
#                         # Chart column (flexible width)
#                         with ui.column().classes(f'{CHART_COLUMN_CLASS} flex'):
#                             collapse_chart_container = ui.card().classes('w-full h-full flex-1')
                    
#                     # Window details row (aligned with chart above)
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} mt-6'):
#                         # Spacer to align with cards column
#                         spacer = ui.element('div').classes('shrink-0')
#                         spacer.style(f'width: {RESULTS_COLUMN_WIDTH}')
                        
#                         # Window details (same width as chart)
#                         with ui.column().classes(CHART_COLUMN_CLASS):
#                             collapse_window_details = ui.card().classes('w-full')
#                             collapse_window_details.style('display: none')
#                             with collapse_window_details:
#                                 collapse_window_container = ui.column().classes('gap-3')
                
#                 analysis_ui_refs['collapse'] = {
#                     'chart_container': collapse_chart_container,
#                     'rl_lbl': collapse_rl_lbl,
#                     'sf_lbl': collapse_sf_lbl,
#                     'mawpr_lbl': collapse_mawpr_lbl,
#                     'pressure_lbl': collapse_pressure_lbl,
#                     'tension_lbl': collapse_tension_lbl,
#                     'window_details': collapse_window_details,
#                     'window_container': collapse_window_container
#                 }
            
#             # ---------- BURST TAB ----------
#             # ---------- BURST TAB ----------
#             with ui.tab_panel(tab_burst).style('padding: 16px 0'):
#                 with ui.element('div').classes(CONTAINER_CLASS):
#                     # Analysis-specific row
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} items-stretch'):
#                         # Results cards column - FIXED WIDTH
#                         results_column = ui.column().classes(f'shrink-0 {COLUMN_GAP_X}')
#                         results_column.style(f'width: {RESULTS_COLUMN_WIDTH}') 
#                         with results_column:
#                             with ui.card().classes('w-full'):
#                                 ui.label('Burst Analysis').classes('font-semibold mb-2')
#                                 with ui.column().classes('w-full'):
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Design Pressure:').classes('text-sm')
#                                         burst_pressure_lbl = ui.label('-').classes('font-mono')
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('RSFa:').classes('text-sm')
#                                         burst_rsfa_lbl = ui.label('-').classes('font-mono')
                            
#                             with ui.card().classes('w-full'):
#                                 ui.label('Results').classes('font-semibold mb-2')
#                                 burst_rl_lbl = ui.label('-').classes('text-3xl font-bold text-red-600')
#                                 ui.label('years remaining life').classes('text-sm text-gray-500')
                                
#                                 ui.separator().classes('my-1')
                                
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('RSF min:').classes('text-sm')
#                                     burst_rsf_lbl = ui.label('-').classes('font-mono')
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('RSFa limit:').classes('text-sm')
#                                     burst_rsfa_limit_lbl = ui.label('-').classes('font-mono')
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('MAWP:').classes('text-sm')
#                                     burst_mawp_lbl = ui.label('-').classes('font-mono')
                        
#                         # Chart column
#                         with ui.column().classes(f'{CHART_COLUMN_CLASS} flex'):
#                             burst_chart_container = ui.card().classes('w-full h-full flex-1')
                    
#                     # Window details row
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} mt-6'):
#                         # Spacer
#                         spacer = ui.element('div').classes('shrink-0')
#                         spacer.style(f'width: {RESULTS_COLUMN_WIDTH}')
                        
#                         # Window details
#                         with ui.column().classes(CHART_COLUMN_CLASS):
#                             burst_window_details = ui.card().classes('w-full')
#                             burst_window_details.style('display: none')
#                             with burst_window_details:
#                                 burst_window_container = ui.column().classes('gap-3')
                
#                 analysis_ui_refs['burst'] = {
#                     'chart_container': burst_chart_container,
#                     'rl_lbl': burst_rl_lbl,
#                     'rsf_lbl': burst_rsf_lbl,
#                     'rsfa_limit_lbl': burst_rsfa_limit_lbl,
#                     'mawp_lbl': burst_mawp_lbl,
#                     'pressure_lbl': burst_pressure_lbl,
#                     'rsfa_lbl': burst_rsfa_lbl,
#                     'window_details': burst_window_details,
#                     'window_container': burst_window_container
#                 }

            
#             # ---------- CF BOTTOM TAB ----------
#             with ui.tab_panel(tab_cf_bottom).style('padding: 16px 0'):
#                 with ui.element('div').classes(CONTAINER_CLASS):
#                     # Analysis-specific row
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} items-stretch'):
#                         # Results cards column - FIXED WIDTH
#                         results_column = ui.column().classes(f'shrink-0 {COLUMN_GAP_X}')
#                         results_column.style(f'width: {RESULTS_COLUMN_WIDTH}') 
#                         with results_column:
#                             with ui.card().classes('w-full'):
#                                 ui.label('CF Bottom Analysis').classes('font-semibold mb-2')
#                                 ui.label('von Mises Bottom Loads').classes('text-xs text-gray-500 mb-2')
#                                 with ui.column().classes('w-full'):
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Tension:').classes('text-sm')
#                                         cf_bot_tension_lbl = ui.label('-').classes('font-mono')
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Bending:').classes('text-sm')
#                                         cf_bot_bending_lbl = ui.label('-').classes('font-mono')
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Pressure:').classes('text-sm')
#                                         cf_bot_pressure_lbl = ui.label('-').classes('font-mono')
                            
#                             with ui.card().classes('w-full'):
#                                 ui.label('Results').classes('font-semibold mb-2')
#                                 cf_bot_rl_lbl = ui.label('-').classes('text-3xl font-bold text-green-600')
#                                 ui.label('years remaining life').classes('text-sm text-gray-500')
                                
#                                 ui.separator().classes('my-1')
                                
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('Safety Factor:').classes('text-sm')
#                                     cf_bot_sf_lbl = ui.label('-').classes('font-mono')
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('Max Stress:').classes('text-sm')
#                                     cf_bot_stress_lbl = ui.label('-').classes('font-mono')
                        
#                         # Chart column
#                         with ui.column().classes(f'{CHART_COLUMN_CLASS} flex'):
#                             cf_bot_chart_container = ui.card().classes('w-full h-full flex-1')
                    
#                     # Window details row
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} mt-6'):
#                         # Spacer
#                         spacer = ui.element('div').classes('shrink-0')
#                         spacer.style(f'width: {RESULTS_COLUMN_WIDTH}')
                        
#                         # Window details
#                         with ui.column().classes(CHART_COLUMN_CLASS):
#                             cf_bot_window_details = ui.card().classes('w-full')
#                             cf_bot_window_details.style('display: none')
#                             with cf_bot_window_details:
#                                 cf_bot_window_container = ui.column().classes('gap-3')
                
#                 analysis_ui_refs['cf_bottom'] = {
#                     'chart_container': cf_bot_chart_container,
#                     'rl_lbl': cf_bot_rl_lbl,
#                     'sf_lbl': cf_bot_sf_lbl,
#                     'stress_lbl': cf_bot_stress_lbl,
#                     'tension_lbl': cf_bot_tension_lbl,
#                     'bending_lbl': cf_bot_bending_lbl,
#                     'pressure_lbl': cf_bot_pressure_lbl,
#                     'window_details': cf_bot_window_details,
#                     'window_container': cf_bot_window_container
#                 }

            
#             # ---------- CF TOP TAB ----------
#             with ui.tab_panel(tab_cf_top).style('padding: 16px 0'):
#                 with ui.element('div').classes(CONTAINER_CLASS):
#                     # Analysis-specific row
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} items-stretch'):
#                         # Results cards column - FIXED WIDTH
#                         results_column = ui.column().classes(f'shrink-0 {COLUMN_GAP_X}')
#                         results_column.style(f'width: {RESULTS_COLUMN_WIDTH}') 
#                         with results_column:
#                             with ui.card().classes('w-full'):
#                                 ui.label('CF Top Analysis').classes('font-semibold mb-2')
#                                 ui.label('von Mises Top Loads').classes('text-xs text-gray-500 mb-2')
#                                 with ui.column().classes('w-full'):
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Tension:').classes('text-sm')
#                                         cf_top_tension_lbl = ui.label('-').classes('font-mono')
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Bending:').classes('text-sm')
#                                         cf_top_bending_lbl = ui.label('-').classes('font-mono')
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Pressure:').classes('text-sm')
#                                         cf_top_pressure_lbl = ui.label('-').classes('font-mono')
                            
#                             with ui.card().classes('w-full'):
#                                 ui.label('Results').classes('font-semibold mb-2')
#                                 cf_top_rl_lbl = ui.label('-').classes('text-3xl font-bold text-amber-600')
#                                 ui.label('years remaining life').classes('text-sm text-gray-500')
                                
#                                 ui.separator().classes('my-1')
                                
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('Safety Factor:').classes('text-sm')
#                                     cf_top_sf_lbl = ui.label('-').classes('font-mono')
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('Max Stress:').classes('text-sm')
#                                     cf_top_stress_lbl = ui.label('-').classes('font-mono')
                        
#                         # Chart column
#                         with ui.column().classes(f'{CHART_COLUMN_CLASS} flex'):
#                             cf_top_chart_container = ui.card().classes('w-full h-full flex-1')
                    
#                     # Window details row
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} mt-6'):
#                         # Spacer
#                         spacer = ui.element('div').classes('shrink-0')
#                         spacer.style(f'width: {RESULTS_COLUMN_WIDTH}')
                        
#                         # Window details
#                         with ui.column().classes(CHART_COLUMN_CLASS):
#                             cf_top_window_details = ui.card().classes('w-full')
#                             cf_top_window_details.style('display: none')
#                             with cf_top_window_details:
#                                 cf_top_window_container = ui.column().classes('gap-3')
                
#                 analysis_ui_refs['cf_top'] = {
#                     'chart_container': cf_top_chart_container,
#                     'rl_lbl': cf_top_rl_lbl,
#                     'sf_lbl': cf_top_sf_lbl,
#                     'stress_lbl': cf_top_stress_lbl,
#                     'tension_lbl': cf_top_tension_lbl,
#                     'bending_lbl': cf_top_bending_lbl,
#                     'pressure_lbl': cf_top_pressure_lbl,
#                     'window_details': cf_top_window_details,
#                     'window_container': cf_top_window_container
#                 }

#     def create_chart_if_needed(analysis_type: str):
#         """Create chart when tab is activated."""
#         print(f"DEBUG: create_chart_if_needed called for {analysis_type}")
        
#         if chart_instances[analysis_type] is not None:
#             print(f"DEBUG: Chart already exists for {analysis_type}")
#             return
        
#         refs = analysis_ui_refs[analysis_type]
#         container = refs.get('chart_container')
#         if not container:
#             print(f"ERROR: No container for {analysis_type}")
#             return
        
#         # Get data if available
#         x_data = []
#         y_data = []
#         sensitivity_y_data = []  # For sensitivity series
#         has_sensitivity = False
        
#         if analysis_type in window_results_storage and window_results_storage[analysis_type]:
#             windows = window_results_storage[analysis_type]
#             x_data = [f"{w['position_mm']:.1f}" for w in windows]
#             y_data = [w['remaining_life'] for w in windows]
            
#             # Check for sensitivity data (for CF analyses)
#             if analysis_type in ['cf_bottom', 'cf_top']:
#                 for window in windows:
#                     if window.get('sensitivity'):
#                         sens = window['sensitivity']
#                         # Check if it's a dataclass or dict
#                         if hasattr(sens, 'critical_remaining_life'):  # It's a dataclass
#                             sensitivity_y_data.append(sens.critical_remaining_life)
#                             has_sensitivity = True
#                         elif isinstance(sens, dict) and 'critical_remaining_life' in sens:  # It's a dict
#                             sensitivity_y_data.append(sens['critical_remaining_life'])
#                             has_sensitivity = True
#                         else:
#                             sensitivity_y_data.append(window['remaining_life'])
#                     else:
#                         # If no sensitivity for this window, use base value
#                         sensitivity_y_data.append(window['remaining_life'])
        
#         # Chart configs
#         chart_configs = {
#             'collapse': {'color': '#3b82f6', 'name': 'Collapse Profile'},
#             'burst': {'color': '#ef4444', 'name': 'Burst Profile'},
#             'cf_bottom': {'color': '#10b981', 'name': 'CF Bottom Profile'},
#             'cf_top': {'color': '#f59e0b', 'name': 'CF Top Profile'}
#         }
        
#         config = chart_configs[analysis_type]
        
#         # Create chart in container
#         with container:
#             container.clear()
#             ui.label(config['name']).classes('font-semibold mb-2')
            
#             # Build chart options
#             chart_options = {
#                 'tooltip': {'trigger': 'axis'},
#                 'grid': {'left': 60, 'right': 30, 'top': 60, 'bottom': 60},
#                 'xAxis': {
#                     'type': 'category',
#                     'name': 'Longitudinal Distance (mm)',
#                     'nameLocation': 'middle',
#                     'nameGap': 35,
#                     'data': x_data
#                 },
#                 'yAxis': {
#                     'type': 'value',
#                     'name': 'Remaining Life (years)',
#                     'nameLocation': 'middle',
#                     'nameGap': 40
#                 },
#                 'series': [{
#                     'name': config['name'],
#                     'type': 'line',
#                     'data': y_data,
#                     'itemStyle': {'color': config['color']},
#                     'lineStyle': {'width': 2},
#                     'areaStyle': {'opacity': 0.1}
#                 }]
#             }
            
#             # Add sensitivity series if available
#             if sensitivity_y_data and has_sensitivity:
#                 chart_options['series'].append({
#                     'name': 'Sensitivity (Max RL)',
#                     'type': 'line',
#                     'data': sensitivity_y_data,
#                     'lineStyle': {
#                         'width': 2,
#                         'type': 'dashed',
#                         'color': '#ff6b6b'
#                     },
#                     'itemStyle': {'color': '#ff6b6b'},
#                     'symbol': 'diamond',
#                     'symbolSize': 4
#                 })
                
#                 # Add legend
#                 chart_options['legend'] = {
#                     'data': [config['name'], 'Sensitivity (Max RL)'],
#                     'top': 10
#                 }
                
#                 print(f"DEBUG: Added sensitivity series with {len(sensitivity_y_data)} points")
#                 print(f"  Base RL range: {min(y_data):.1f} - {max(y_data):.1f}")
#                 print(f"  Sens RL range: {min(sensitivity_y_data):.1f} - {max(sensitivity_y_data):.1f}")
            
#             chart = ui.echart(chart_options).classes('w-full h-full')
            
#             # Store instance
#             chart_instances[analysis_type] = chart
#             refs['chart'] = chart
            
#             # Set up click handler
#             def make_click_handler(a_type):
#                 return lambda e: _handle_chart_click(a_type, e.args if hasattr(e, 'args') else e)
            
#             chart.on('series_click', make_click_handler(analysis_type))
            
#             # Set up actual click events after chart is ready
#             def setup_events():
#                 setup_chart_click_events(chart, analysis_type)
            
#             # ui.timer(0.5, setup_events, once=True)
            

#     def on_tab_change():
#         """Create chart when tab becomes visible."""
#         current = tabs.value
#         print(f"DEBUG: Tab changed to {current}")
        
#         # Compare to string values, not tab objects
#         if current == 'Collapse':
#             print("DEBUG: Activating Collapse tab")
#             create_chart_if_needed('collapse')
#         elif current == 'Burst':
#             print("DEBUG: Activating Burst tab")
#             create_chart_if_needed('burst')
#         elif current == 'CF Bottom':
#             print("DEBUG: Activating CF Bottom tab")
#             create_chart_if_needed('cf_bottom')
#         elif current == 'CF Top':
#             print("DEBUG: Activating CF Top tab")
#             create_chart_if_needed('cf_top')
#         elif current == 'Overview':
#             print("DEBUG: Overview tab selected")
#         else:
#             print(f"DEBUG: Unknown tab value: {current}")

#     # Register the handler
#     tabs.on('update:model-value', on_tab_change)
    
#     def _update_individual_charts(out: Dict[str, Any]) -> None:
#         """Update charts if they exist, and always update labels."""
        
#         run_analyses = _last_run_analyses.get('analyses', {})
#         if not run_analyses:
#             run_analyses = {'collapse': True, 'burst': True, 'cf_bottom': True, 'cf_top': True}
        
#         # Update each analysis type
#         for analysis_type in ['collapse', 'burst', 'cf_bottom', 'cf_top']:
#             if not run_analyses.get(analysis_type, False):
#                 continue
                
#             refs = analysis_ui_refs.get(analysis_type, {})
#             if not refs:
#                 continue
                
#             # Update chart if it exists
#             if chart_instances[analysis_type] and analysis_type in window_results_storage:
#                 windows = window_results_storage[analysis_type]
#                 if windows:
#                     x_data = [f"{w['position_mm']:.1f}" for w in windows]
#                     y_data = [w['remaining_life'] for w in windows]
                    
#                     chart = chart_instances[analysis_type]
#                     chart.options['xAxis']['data'] = x_data
#                     chart.options['series'][0]['data'] = y_data
#                     chart.update()
            
#             # Update labels
#             if analysis_type in window_results_storage and window_results_storage[analysis_type]:
#                 windows = window_results_storage[analysis_type]
#                 if windows:
#                     min_rl = min(w['remaining_life'] for w in windows)
#                     critical = next(w for w in windows if w['remaining_life'] == min_rl)
                    
#                     # Update labels based on analysis type
#                     if analysis_type == 'collapse':
#                         if 'rl_lbl' in refs and refs['rl_lbl']:
#                             refs['rl_lbl'].set_text(f"{critical['remaining_life']:.1f}")
#                         if 'sf_lbl' in refs and refs['sf_lbl']:
#                             refs['sf_lbl'].set_text(f"{critical.get('safety_factor', 0):.3f}")
#                         if 'mawpr_lbl' in refs and refs['mawpr_lbl']:
#                             refs['mawpr_lbl'].set_text(f"{critical.get('mawpr_psi', 0):.1f} psi")
                    
#                     elif analysis_type == 'burst':
#                         if 'rl_lbl' in refs and refs['rl_lbl']:
#                             refs['rl_lbl'].set_text(f"{critical['remaining_life']:.1f}")
#                         if 'rsf_lbl' in refs and refs['rsf_lbl']:
#                             refs['rsf_lbl'].set_text(f"{critical.get('rsf_min', 0):.3f}")
#                         if 'rsfa_limit_lbl' in refs and refs['rsfa_limit_lbl']:
#                             refs['rsfa_limit_lbl'].set_text(f"{critical.get('rsfa_limit', 0):.3f}")
#                         if 'mawp_lbl' in refs and refs['mawp_lbl']:
#                             refs['mawp_lbl'].set_text(f"{critical.get('mawp_psi', 0):.1f} psi")
                    
#                     elif analysis_type == 'cf_bottom':
#                         if 'rl_lbl' in refs and refs['rl_lbl']:
#                             refs['rl_lbl'].set_text(f"{critical['remaining_life']:.1f}")
#                         if 'sf_lbl' in refs and refs['sf_lbl']:
#                             refs['sf_lbl'].set_text(f"{critical.get('safety_factor', 0):.3f}")
#                         if 'stress_lbl' in refs and refs['stress_lbl']:
#                             refs['stress_lbl'].set_text(f"{critical.get('max_stress_mpa', 0):.1f} MPa")
#                         if 'tension_lbl' in refs and refs['tension_lbl']:
#                             refs['tension_lbl'].set_text(f"{inputs.von_mises_bottom_tension_kips:.1f} kips")
#                         if 'bending_lbl' in refs and refs['bending_lbl']:
#                             refs['bending_lbl'].set_text(f"{inputs.von_mises_bottom_bending_ft_kips:.1f} ft-kips")
#                         if 'pressure_lbl' in refs and refs['pressure_lbl']:
#                             refs['pressure_lbl'].set_text(f"{inputs.von_mises_bottom_pressure_psi:.1f} psi")

#                     elif analysis_type == 'cf_top':
#                         if 'rl_lbl' in refs and refs['rl_lbl']:
#                             refs['rl_lbl'].set_text(f"{critical['remaining_life']:.1f}")
#                         if 'sf_lbl' in refs and refs['sf_lbl']:
#                             refs['sf_lbl'].set_text(f"{critical.get('safety_factor', 0):.3f}")
#                         if 'stress_lbl' in refs and refs['stress_lbl']:
#                             refs['stress_lbl'].set_text(f"{critical.get('max_stress_mpa', 0):.1f} MPa")
#                         if 'tension_lbl' in refs and refs['tension_lbl']:
#                             refs['tension_lbl'].set_text(f"{inputs.von_mises_top_tension_kips:.1f} kips")
#                         if 'bending_lbl' in refs and refs['bending_lbl']:
#                             refs['bending_lbl'].set_text(f"{inputs.von_mises_top_bending_ft_kips:.1f} ft-kips")
#                         if 'pressure_lbl' in refs and refs['pressure_lbl']:
#                             refs['pressure_lbl'].set_text(f"{inputs.von_mises_top_pressure_psi:.1f} psi")

    

#     # ---------- helpers ----------
#     def _derive_c_mm(grid: list[list[float]] | None,
#                     ext_in: float, int_in: float, t_nom_in: float,
#                     default_bins: int = 64) -> float:
#         """Arc length per circumferential bin at the inner wall."""
#         if (int_in or 0) > 0:
#             d_in_mm = float(int_in) * MM_PER_IN
#         else:
#             d_in_mm = max(0.0, (float(ext_in) - 2.0 * float(t_nom_in)) * MM_PER_IN)

#         if grid and len(grid) and len(grid[0]):
#             n_rows, n_cols = len(grid), len(grid[0])
#             N = min(n_rows, n_cols)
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

#     # ---------- layout (two columns) ----------
#     # with ui.element('div').classes('w-full max-w-[1920px] mx-auto'):
#     with ui.element('div').classes(CONTAINER_CLASS):
#         # with ui.row().classes('w-full gap-6 px-3 mt-2 items-start flex-wrap'):
#         with ui.row().classes(f'w-full {COLUMN_GAP_X} items-start'):
            
#             # COL 1: INPUTS
#             # with ui.column().classes('basis-[560px] shrink-0 max-w-full gap-3'):
#             # COL 1: INPUTS (fixed width)
#             input_column = ui.column().classes('w-[35%] shrink-0 gap-3')
#             with input_column:
#                 # CARD 1 - Pipe Geometry
#                 with ui.card().classes('w-full'):
#                     ui.label('Pipe Geometry').classes('card-title')
#                     with ui.grid(columns=3).classes('gap-2 w-full'):
#                         values['pipe_type'] = ui.select(
#                             options=['Main Pipe', 'Auxiliary Line'],
#                             value=inputs.pipe_type, label='Pipe Type'
#                         ).classes(BLUE)

#                         values['external_diameter_in'] = ui.number(
#                             value=inputs.external_diameter_in, min=0, step=0.001, 
#                             label='External Diameter (in)'
#                         ).classes(BLUE)
                        
#                         values['internal_diameter_in'] = ui.number(
#                             value=inputs.internal_diameter_in, min=0, step=0.001, 
#                             label='Internal Diameter (in)'
#                         ).classes(BLUE)
                        
#                         values['nominal_wall_in'] = ui.number(
#                             value=inputs.nominal_wall_in, min=0, step=0.001, 
#                             label='Nominal Wall Thickness (in)'
#                         ).classes(BLUE)

#                         # Calculated values (read-only)
#                         values['min_req_wt_mm'] = ui.number(
#                             value=0.0, min=0, label='Min Required WT (mm)'
#                         ).props('readonly').classes('gray-input')
                        
#                         values['reference_wall_thickness_mm'] = ui.number(
#                             value=_round3(inputs.nominal_wall_in * MM_PER_IN), min=0,
#                             label='Reference WT (mm)'
#                         ).props('readonly').classes('gray-input')

#                 # CARD 2 - Material & Corrosion
#                 with ui.card().classes('w-full'):
#                     ui.label('Material Properties').classes('card-title')
#                     with ui.grid(columns=3).classes('gap-2 w-full'):
#                         values['yield_capacity_psi'] = ui.number(
#                             value=inputs.yield_capacity_psi, min=0, step=0.001,
#                             label='Yield Capacity (psi)'
#                         ).classes(BLUE)
                        
#                         values['allowable_stress_psi'] = ui.number(
#                             value=inputs.allowable_stress_psi, min=0, step=0.001,
#                             label='Allowable Stress (psi)'
#                         ).classes(BLUE)
                        
#                         values['weld_efficiency_ec'] = ui.number(
#                             value=inputs.weld_efficiency_ec, min=0, max=1, step=0.001,
#                             label='Weld Efficiency Ec'
#                         ).classes(BLUE)
                        
#                         values['corrosion_rate_lml_mm_per_yr'] = ui.number(
#                             value=inputs.corrosion_rate_lml_mm_per_yr, min=0, step=0.001,
#                             label='Corrosion Rate LML (mm/yr)'
#                         ).classes(BLUE)
                        
#                         values['corrosion_rate_gml_mm_per_yr'] = ui.number(
#                             value=_round3(inputs.corrosion_rate_lml_mm_per_yr), min=0,
#                             label='Corrosion Rate GML (mm/yr)'
#                         ).props('readonly').classes('gray-input')
                        
#                         values['years_service'] = ui.number(
#                             value=inputs.years_service, min=0, step=0.001, 
#                             label='Years of Service'
#                         ).classes(BLUE)

#                 # CARD 3 - Grid Spacing
#                 with ui.card().classes('w-full'):
#                     ui.label('Grid Spacing').classes('card-title')
#                     with ui.grid(columns=2).classes('gap-2 w-full'):
#                         values['s_mm'] = ui.number(
#                             value=inputs.s_mm, min=0, step=0.001, 
#                             label='s - Axial Spacing (mm)'
#                         ).classes(BLUE)
                        
#                         values['c_factor'] = ui.number(
#                             value=inputs.c_factor, min=0, step=0.001,
#                             label='c - Circumferential (mm)'
#                         ).props('readonly').classes('gray-input')

#                 # CARD 4 - Design Loads
#                 with ui.card().classes('w-full'):
#                     ui.label('Design Loads').classes('card-title')
#                     with ui.grid(columns=3).classes('gap-2 w-full'):        
#                         values['collapse_pressure_psi'] = ui.number(
#                             value=inputs.collapse_pressure_psi, min=0, step=0.001,
#                             label='Collapse Pressure (psi)'
#                         ).classes(BLUE)
                        
#                         values['axial_tension_kips'] = ui.number(
#                             value=inputs.axial_tension_kips, min=0, step=0.001,
#                             label='Axial Tension (kips)'
#                         ).classes(BLUE)
                        
#                         values['bending_my_ft_kips'] = ui.number(
#                             value=inputs.bending_my_ft_kips, min=0, step=0.001,
#                             label='Bending Moment M(y) (ft-kips)'
#                         ).classes(BLUE)
                        
#                         values['rsfa'] = ui.number(
#                             value=inputs.rsfa, min=0, max=10, step=0.001, 
#                             label='RSFa'
#                         ).classes(BLUE)

#                 # CARD 5 - von Mises Table (for Circumferential Flaw)
#                 with ui.card().classes('w-full'):
#                     ui.label('Von Mises Loads (Circumferential Flaw)').classes('card-title')
#                     with ui.grid(columns=4).classes('gap-2 w-full'):
#                         ui.label('').classes('muted text-xs')
#                         ui.label('Tension (kips)').classes('muted text-xs')
#                         ui.label('Bending (ft-kips)').classes('muted text-xs')
#                         ui.label('Pressure (psi)').classes('muted text-xs')

#                         ui.label('Top').classes('muted')
#                         values['von_mises_top_tension_kips'] = ui.number(
#                             value=inputs.von_mises_top_tension_kips, min=0, step=0.001
#                         ).classes(BLUE)
#                         values['von_mises_top_bending_ft_kips'] = ui.number(
#                             value=inputs.von_mises_top_bending_ft_kips, min=0, step=0.001
#                         ).classes(BLUE)
#                         values['von_mises_top_pressure_psi'] = ui.number(
#                             value=inputs.von_mises_top_pressure_psi, min=0, step=0.001
#                         ).classes(BLUE)

#                         ui.label('Bottom').classes('muted')
#                         values['von_mises_bottom_tension_kips'] = ui.number(
#                             value=inputs.von_mises_bottom_tension_kips, min=0, step=0.001
#                         ).classes(BLUE)
#                         values['von_mises_bottom_bending_ft_kips'] = ui.number(
#                             value=inputs.von_mises_bottom_bending_ft_kips, min=0, step=0.001
#                         ).classes(BLUE)
#                         values['von_mises_bottom_pressure_psi'] = ui.number(
#                             value=inputs.von_mises_bottom_pressure_psi, min=0, step=0.001
#                         ).classes(BLUE)

#                 # CARD 6 - Hydrostatics
#                 with ui.card().classes('w-full'):
#                     ui.label('Hydrostatics').classes('card-title')
#                     with ui.grid(columns=3).classes('gap-2 w-full'):
#                         values['top_internal_pressure_psi'] = ui.number(
#                             value=inputs.top_internal_pressure_psi, min=0, step=0.001,
#                             label='Top Internal Pressure (psi)'
#                         ).classes(BLUE)
#                         values['internal_mud_ppg'] = ui.number(
#                             value=inputs.internal_mud_ppg, min=0, step=0.001,
#                             label='Internal Mud (ppg)'
#                         ).classes(BLUE)
#                         values['water_depth_ft'] = ui.number(
#                             value=inputs.water_depth_ft, min=0, step=0.001,
#                             label='Water Depth (ft)'
#                         ).classes(BLUE)
                        
#                         # Calculated hydrostatic pressures
#                         values['bottom_internal_pressure_psi'] = ui.number(
#                             value=0.0, min=0,
#                             label='Bottom Internal Pressure (psi)'
#                         ).props('readonly').classes('gray-input')
                        
#                         values['bottom_external_pressure_psi'] = ui.number(
#                             value=0.0, min=0,
#                             label='Bottom External Pressure (psi)'
#                         ).props('readonly').classes('gray-input')
                        
#                         values['differential_pressure_psi'] = ui.number(
#                             value=0.0, min=0,
#                             label='Differential Pressure (psi)'
#                         ).props('readonly').classes('gray-input')

#                 # CARD 7 - WT Data Analysis Options
#                 local_card = ui.card().classes('w-full')
#                 with local_card:
#                     ui.label('WT Data - Local (LML) Options').classes('card-title')
#                     with ui.grid(columns=4).classes('gap-2 w-full'):
#                         values['axial_lml_col_size'] = ui.number(value=30, min=1, step=1,
#                                                                  label='Axial Column Size').classes(BLUE)
#                         values['collapse_lml_col_size'] = ui.number(value=30, min=1, step=1,
#                                                                     label='Collapse Column Size').classes(BLUE)
#                         values['von_mises_lml_col_size'] = ui.number(value=30, min=1, step=1,
#                                                                      label='von Mises Column Size').classes(BLUE)
#                         values['burst_lml_col_size'] = ui.number(value=30, min=1, step=1,
#                                                                  label='Burst Column Size').classes(BLUE)

#                 global_card = ui.card().classes('w-full')
#                 with global_card:
#                     ui.label('WT Data - Global Options').classes('card-title')
#                     with ui.grid(columns=3).classes('gap-2 w-full'):
#                         values['global_window_points'] = ui.number(
#                             value=30, min=0, step=1, label='Window Size (pts)'
#                         ).classes(BLUE)
#                         values['global_window_step_points'] = ui.number(
#                             value=15, min=0, step=1, label='Step Size (pts)'
#                         ).classes(BLUE)
#                         values['global_start_col_points'] = ui.number(
#                             value=10, min=0, step=1, label='Start Column (pts)'
#                         ).classes(BLUE)


#             # COL 2: CHART and TABLE (rest remains same)
#             # with ui.column().classes('w-[620px] grow max-w-full gap-3'):
#             chart_column = ui.column().classes('flex-1 min-w-0 gap-3')
#             with chart_column:
#                 with ui.card().classes('w-full'):
#                     ui.label('LML / Global Remaining Life Results').classes('card-title')
#                     chart = ui.echart({
#                         'tooltip': {'trigger': 'axis'},
#                         'legend': {'top': 6, 'left': 'center'},
#                         'grid': {'left': 64, 'right': 24, 'top': 64, 'bottom': 44},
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
#                         'series': [],
#                     }).classes('w-full h-[400px]')
#                     _lml_chart_ref['chart'] = chart
#                     chart.update()
#                 # with ui.card().classes('w-full'):
#                 #     ui.label('Minimum Remaining Life Table').classes('card-title')
#                 #     columns = [
#                 #         {'name': 'mode', 'label': 'Failure Mode', 'field': 'mode', 'align': 'left'},
#                 #         {'name': 'rl', 'label': 'Remaining Life (years)', 'field': 'rl', 'align': 'right'},
#                 #         {'name': 'pos', 'label': 'Position (mm)', 'field': 'pos', 'align': 'right'},
#                 #     ]
#                 #     tbl = ui.table(columns=columns, rows=[]).classes('text-[13px]')
#                 #     _lml_tbl_ref['tbl'] = tbl
#                 with ui.card().classes(''):
#                     ui.label('Minimum Remaining Life Table').classes('card-title mb-3')
                    
#                     columns = [
#                         {
#                             'name': 'mode', 
#                             'label': 'Analysis Type', 
#                             'field': 'mode', 
#                             'align': 'left',
#                             'sortable': True
#                         },
#                         {
#                             'name': 'rl', 
#                             'label': 'Remaining Life (years)', 
#                             'field': 'rl', 
#                             'align': 'center',
#                             'sortable': True
#                         },
#                         {
#                             'name': 'pos', 
#                             'label': 'Position (mm)', 
#                             'field': 'pos', 
#                             'align': 'center',
#                             'sortable': True
#                         },
#                     ]
                    
#                     tbl = ui.table(
#                         columns=columns,
#                         rows=[],
#                         row_key='mode'
#                     ).classes('').style('min-width: 500px; min-height: 180px')
                    
#                     # Style the table
#                     tbl.props('flat dense')
                    
#                     # Add color coding for remaining life values
#                     tbl.add_slot('body-cell-rl', '''
#                         <q-td :props="props">
#                             <div class="text-center">
#                                 <span v-if="props.value !== null && props.value !== undefined" 
#                                     :class="{
#                                         'text-red-600 font-bold': props.value < 20,
#                                         'text-amber-600 font-semibold': props.value >= 20 && props.value < 50,
#                                         'text-green-600': props.value >= 50
#                                     }">
#                                     {{ typeof props.value === 'number' ? props.value.toFixed(1) : props.value }}
#                                 </span>
#                                 <span v-else class="text-gray-400">-</span>
#                             </div>
#                         </q-td>
#                     ''')
                    
#                     # Style position column
#                     tbl.add_slot('body-cell-pos', '''
#                         <q-td :props="props">
#                             <div class="text-center font-mono text-sm">
#                                 <span v-if="props.value !== null && props.value !== undefined">
#                                     {{ typeof props.value === 'number' ? props.value.toFixed(1) : props.value }}
#                                 </span>
#                                 <span v-else class="text-gray-400">-</span>
#                             </div>
#                         </q-td>
#                     ''')
                    
#                     # Style the mode column with colored badges
#                     tbl.add_slot('body-cell-mode', '''
#                         <q-td :props="props">
#                             <q-badge 
#                                 :color="props.value === 'Collapse' ? 'blue' :
#                                         props.value === 'Burst' ? 'red' :
#                                         props.value === 'CF Bottom' ? 'green' :
#                                         props.value === 'CF Top' ? 'amber' : 'grey'"
#                                 class="px-2 py-1">
#                                 {{ props.value }}
#                             </q-badge>
#                         </q-td>
#                     ''')
                    
#                     _lml_tbl_ref['tbl'] = tbl





#     # ---------- helpers (visibility & derived fields) ----------
#     # ---------- UNIVERSAL CLICK HANDLERS ----------
#     def _handle_chart_click(analysis_type: str, event_data):
#         """Universal handler for all chart clicks."""
#         try:
#             print(f"DEBUG: Chart click for {analysis_type}, data: {event_data}")
            
#             if not event_data or not isinstance(event_data, dict):
#                 return
            
#             if 'dataIndex' not in event_data:
#                 return
            
#             window_idx = event_data['dataIndex']
            
#             if analysis_type not in window_results_storage:
#                 return
            
#             windows = window_results_storage[analysis_type]
#             if window_idx >= len(windows):
#                 return
            
#             window = windows[window_idx]
#             _display_window_details(analysis_type, window)
            
#         except Exception as e:
#             print(f"ERROR in click handler: {e}")
#             import traceback
#             traceback.print_exc()


#     def _display_window_details(analysis_type: str, window: dict):
#         """Universal window details display with elegant design."""
#         try:
#             refs = analysis_ui_refs[analysis_type]
#             if 'window_container' not in refs:
#                 return
                
#             container = refs['window_container']
#             container.clear()
            
#             with container:
#                 # Header with window number, position, and CLOSE BUTTON
#                 with ui.row().classes('items-center justify-between mb-4 w-full'):
#                     # Left side: Window info
#                     with ui.row().classes('items-center gap-4'):
#                         # Window number in colored box
#                         window_num = window.get("window_num", "?")
#                         with ui.element('div').classes('bg-blue-500 text-white px-3 py-1 rounded-lg font-bold'):
#                             ui.label(f'Window {window_num}')
                        
#                         # Position with elegant formatting
#                         position_mm = window.get("position_mm", 0)
#                         ui.label(f'Position: {position_mm:.1f} mm').classes('text-lg font-medium text-gray-700')
                    
#                     # Right side: Close button
#                     def hide_details():
#                         if 'window_details' in refs:
#                             # refs['window_details'].style('display: none')
#                             card = refs['window_details']
#                             card.classes(remove='window-details-entering')
#                             card.classes('window-details-hiding')
#                             # Hide after animation completes
#                             ui.timer(0.3, lambda: card.style('display: none'), once=True)
                    
#                     ui.button(icon='close', on_click=hide_details).props('flat round dense').classes('text-gray-500 hover:text-gray-700')
                
#                 # Create tabs (rest stays the same)
#                 with ui.tabs().classes('w-full') as window_tabs:
#                     grid_tab = ui.tab('Grid', icon='dashboard')
#                     tables_tab = ui.tab('Tables', icon='table_rows')
                
#                 with ui.tab_panels(window_tabs, value=grid_tab).classes('w-full'):
                    
#                     # Grid tab - metrics and grid side by side, centered with adjustable gap
#                     with ui.tab_panel(grid_tab):
#                         with ui.row().classes('w-full justify-center'):
#                             # Adjust gap-12 to change distance between columns (gap-4, gap-8, gap-12, gap-16, etc.)
#                             with ui.row().classes('gap-12').style('max-width: 1400px; width: 100%;'):
#                                 # Left: Metrics (fixed width for square cards)
#                                 with ui.column().style('width: 350px;'):
#                                     metrics = _get_analysis_metrics(analysis_type, window)
#                                     with ui.grid(columns=2).classes('gap-3'):
#                                         for label, value, unit in metrics:
#                                             _create_square_metric_card(label, value, unit)
                                
#                                 # Right: Grid (flexible width)
#                                 with ui.column().classes('flex-1'):
#                                     create_grid_visualization(window)
                    
#                     # Tables tab
#                     with ui.tab_panel(tables_tab):
#                         _add_formatted_tables(analysis_type, window)
            
#             # Show the window details card
#             if 'window_details' in refs:
#                 # refs['window_details'].style('display: block')
#                 card = refs['window_details']
#                 card.classes(remove='window-details-hiding')
#                 card.style('display: block')
#                 card.classes('window-details-card window-details-entering')
#                 ui.timer(0.4, lambda: card.classes(remove='window-details-entering'), once=True)
                
#         except Exception as e:
#             print(f"ERROR in display_window_details: {e}")
#             import traceback
#             traceback.print_exc()
            
#     def _create_square_metric_card(label: str, value: str, unit: str):
#         """Create a square metric card."""
#         with ui.card().classes('p-3').style('width: 120px; height: 120px; display: flex; flex-direction: column; justify-content: center; align-items: center;'):
#             ui.label(label).classes('text-sm text-gray-600 text-center').style('margin: 0 0 -6px 0;')
#             ui.label(value).classes('text-base font-bold text-center').style('margin:0 0 -6px 0;')
#             ui.label(unit).classes('text-sm text-gray-500 text-center').style('margin: 0 0 0 0;')

#     def _add_formatted_tables(analysis_type: str, window: dict):
#         """Add formatted tables with auto-width columns in collapsible containers."""
        
#         def format_number(val):
#             """Format numbers to 3 decimal places."""
#             try:
#                 return f'{float(val):.3f}'
#             except:
#                 return str(val)
        
#         # Determine which tables to show based on analysis type
#         tables_to_show = []
        
#         if analysis_type == 'burst':
#             if window.get('subsection_details'):
#                 tables_to_show.append(('Subsection Details', 'subsection_details'))
#             if window.get('year_summaries'):
#                 tables_to_show.append(('Year Summary', 'year_summaries'))
#         elif analysis_type == 'collapse':
#             if window.get('point_details'):
#                 tables_to_show.append(('Point Details', 'point_details'))
#             if window.get('year_progression'):
#                 tables_to_show.append(('Year Progression', 'year_progression'))
#         elif analysis_type in ['cf_bottom', 'cf_top']:
#             if window.get('year_results'):
#                 tables_to_show.append(('Year Results', 'year_results'))

#             if window.get('sensitivity'):
#                 sens = window['sensitivity']
#                 # Check if it's a dataclass with iterations
#                 if hasattr(sens, 'iterations') and sens.iterations:
#                     tables_to_show.append(('Sensitivity Analysis (31 Iterations)', 'sensitivity_iterations'))
        
#         # # Center the tables container
#         # with ui.row().classes('w-full justify-center'):
#         #     with ui.column().classes('gap-4').style('max-width: 1200px; width: 100%;'):
#         #         for title, key in tables_to_show:
#         #             data = window.get(key, [])
#         #             if data:
#         #                 # Collapsible expansion for each table
#         #                 with ui.expansion(title, icon='table_chart').classes('w-full'):
#         #                     _create_auto_width_table(data, format_number)

#         # Center the tables container
#         with ui.row().classes('w-full justify-center'):
#             with ui.column().classes('gap-4').style('max-width: 1200px; width: 100%;'):
#                 for title, key in tables_to_show:
#                     if key == 'sensitivity_iterations':
#                         # Special handling for sensitivity iterations
#                         sens = window.get('sensitivity')
#                         if hasattr(sens, 'iterations'):
#                             data = sens.iterations
#                         else:
#                             continue
#                     else:
#                         data = window.get(key, [])
                    
#                     if data:
#                         # Collapsible expansion for each table
#                         with ui.expansion(title, icon='table_chart').classes('w-full'):
#                             if key == 'sensitivity_iterations':
#                                 # Special formatting for sensitivity table
#                                 _create_sensitivity_iterations_table(data)
#                             else:
#                                 _create_auto_width_table(data, format_number)

#     def _create_sensitivity_iterations_table(iterations: list):
#         """Create a special table for sensitivity iterations grouped by iteration number."""
#         if not iterations:
#             return
        
#         # Group iterations by iteration number
#         from collections import defaultdict
#         grouped = defaultdict(list)
#         for item in iterations:
#             if hasattr(item, 'iteration'):
#                 grouped[item.iteration].append(item)
        
#         # Create container with scroll
#         with ui.row().classes('w-full justify-center'):
#             with ui.element('div').classes('overflow-auto inline-block').style('max-height: 600px'):
#                 # Create a summary table first
#                 with ui.element('div').classes('mb-4'):
#                     ui.label('Iteration Summary').classes('font-semibold mb-2')
#                     with ui.element('table').classes('table-auto mb-4'):
#                         with ui.element('thead'):
#                             with ui.element('tr').classes('border-b bg-gray-50'):
#                                 with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
#                                     ui.label('Iteration')
#                                 with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
#                                     ui.label('Loss (mm)')
#                                 with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
#                                     ui.label('Remaining Life')
#                                 with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
#                                     ui.label('Max Stress (MPa)')
#                                 with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
#                                     ui.label('Final SF')
                        
#                         with ui.element('tbody'):
#                             for iter_num in sorted(grouped.keys()):
#                                 iter_data = grouped[iter_num]
#                                 if iter_data:
#                                     first = iter_data[0]
#                                     last = iter_data[-1]  # Last year data
                                    
#                                     with ui.element('tr').classes('border-b hover:bg-gray-50'):
#                                         with ui.element('td').classes('px-3 py-2 text-sm'):
#                                             ui.label(str(iter_num + 1))
#                                         with ui.element('td').classes('px-3 py-2 text-sm'):
#                                             ui.label(f"{first.loss_mm:.6f}")
#                                         with ui.element('td').classes('px-3 py-2 text-sm font-semibold'):
#                                             ui.label(f"{first.remaining_life:.0f}")
#                                         # Find max stress across all years for this iteration
#                                         max_stress = max((d.maximum_stress for d in iter_data), default=0)
#                                         with ui.element('td').classes('px-3 py-2 text-sm'):
#                                             ui.label(f"{max_stress:.1f}")
#                                         with ui.element('td').classes('px-3 py-2 text-sm'):
#                                             ui.label(f"{last.safety_factor:.3f}")
                
#                 # Detailed year-by-year data (collapsible for each iteration)
#                 ui.label('Detailed Year-by-Year Results').classes('font-semibold mb-2')
#                 for iter_num in sorted(grouped.keys()):  # Show first 10 iterations expanded
#                     iter_data = grouped[iter_num]
#                     if iter_data:
#                         loss_mm = iter_data[0].loss_mm if iter_data else 0
#                         with ui.expansion(f'Iteration {iter_num + 1} (Loss: {loss_mm:.3f} mm)', 
#                                         value=(iter_num < 3)).classes('w-full mb-2'):  # Expand first 3
#                             _create_iteration_detail_table(iter_data)

#     def _create_iteration_detail_table(iter_data: list):
#         """Create detailed table for a single iteration."""
#         with ui.element('table').classes('table-auto'):
#             with ui.element('thead'):
#                 with ui.element('tr').classes('border-b bg-gray-50 text-xs'):
#                     headers = ['Year', 'FCAml', 'tc', 'Din_corr', 'Df', 'Groove Length', 
#                             'Rt', 'Ai', 'Aio', 'Lambda', 'Max Stress', 'SF']
#                     for header in headers:
#                         with ui.element('th').classes('px-2 py-1 text-left font-medium'):
#                             ui.label(header)
            
#             with ui.element('tbody'):
#                 for row in iter_data:
#                     with ui.element('tr').classes('border-b hover:bg-gray-50 text-xs'):
#                         with ui.element('td').classes('px-2 py-1'):
#                             ui.label(str(row.year))
#                         with ui.element('td').classes('px-2 py-1'):
#                             ui.label(f"{row.fca_ml:.3f}")
#                         with ui.element('td').classes('px-2 py-1'):
#                             ui.label(f"{row.tc:.3f}")
#                         with ui.element('td').classes('px-2 py-1'):
#                             ui.label(f"{row.din_corr:.3f}")
#                         with ui.element('td').classes('px-2 py-1'):
#                             ui.label(f"{row.df:.3f}")
#                         with ui.element('td').classes('px-2 py-1'):
#                             ui.label(f"{row.c_groove_length:.3f}")
#                         with ui.element('td').classes('px-2 py-1'):
#                             ui.label(f"{row.rt:.3f}")
#                         with ui.element('td').classes('px-2 py-1'):
#                             ui.label(f"{row.ai:.3f}")
#                         with ui.element('td').classes('px-2 py-1'):
#                             ui.label(f"{row.aio:.3f}")
#                         with ui.element('td').classes('px-2 py-1'):
#                             ui.label(f"{row.lamda_i:.3f}")
#                         with ui.element('td').classes('px-2 py-1'):
#                             ui.label(f"{row.maximum_stress:.1f}")
#                         with ui.element('td').classes('px-2 py-1 font-semibold'):
#                             ui.label(f"{row.safety_factor:.3f}")
                        
#     def _create_auto_width_table(data: list, format_func):
#         """Create a table with auto-width columns based on content."""
#         if not data:
#             return
        
#         # Get column headers from first row
#         headers = list(data[0].keys()) if data else []
        
#         # Create centered container for table
#         with ui.row().classes('w-full justify-center'):
#             with ui.element('div').classes('overflow-auto inline-block'):
#                 with ui.element('table').classes('table-auto'):
#                     # Header
#                     with ui.element('thead'):
#                         with ui.element('tr').classes('border-b bg-gray-50'):
#                             for header in headers:
#                                 # Format header nicely (convert snake_case to Title Case)
#                                 formatted_header = header.replace('_', ' ').title()
#                                 with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium text-gray-700'):
#                                     ui.label(formatted_header)
                    
#                     # Body - NO LIMIT on rows
#                     with ui.element('tbody'):
#                         for row in data:
#                             with ui.element('tr').classes('border-b hover:bg-gray-50'):
#                                 for header in headers:
#                                     val = row.get(header, '')
#                                     # Format numbers
#                                     if isinstance(val, (int, float)):
#                                         val = format_func(val)
#                                     with ui.element('td').classes('px-3 py-2 text-sm'):
#                                         ui.label(str(val))

#     def _get_analysis_metrics(analysis_type: str, window: dict) -> list:
#         """Get metrics based on analysis type."""
#         base_metrics = [
#             ('Remaining Life', f'{window.get("remaining_life", 0):.1f}', 'years'),
#             ('Loss', f'{window.get("loss", 0):.3f}', 'mm'),
#             ('Est. Corr. Rate', f'{window.get("estimated_corr_rate", 0):.3f}', 'mm/yr'),
#             ('Reference Thickness', f'{window.get("tr", 0):.3f}', 'mm')
#         ]
        
#         if analysis_type == 'collapse':
#             # Only the single allowable external pressure value
#             specific = [
#                 ('Allowable Ext Pressure', f'{window.get("allowable_collapse_psi", 0):.1f}', 'psi')
#             ]
#         elif analysis_type == 'burst':
#             # Only window-specific lambda (not the other metrics that are in year summaries)
#             specific = [
#                 ('Lambda', f'{window.get("lambda", 0):.3f}', '')
#             ]
#         elif analysis_type in ['cf_bottom', 'cf_top']:
#             # No specific metrics for CF - only base metrics
#             specific = []
#         else:
#             specific = []
        
#         return specific + base_metrics


#     def _create_metric_card(label: str, value: str, unit: str):
#         """Create a metric display card."""
#         with ui.card().classes('p-3'):
#             ui.label(label).classes('text-xs text-gray-500')
#             with ui.row().classes('items-baseline gap-1'):
#                 ui.label(value).classes('text-lg font-semibold')
#                 if unit:
#                     ui.label(unit).classes('text-sm text-gray-500')

#     # def _toggle_window_cards():
#     #     is_global = mode_switch.value
#     #     local_card.visible = not is_global
#     #     global_card.visible = is_global
#     def _toggle_window_cards():
#         """Toggle visibility of Local/Global option cards based on mode."""
#         is_global = mode_switch.value
#         local_card.visible = not is_global
#         global_card.visible = is_global

#     def _recompute_derived_inputs():
#         """Compute derived values that are calculated, not input."""
#         try:
#             # Reference WT = nominal * 25.4
#             ref_wt = round(float(values['nominal_wall_in'].value) * MM_PER_IN, 3)
#             values['reference_wall_thickness_mm'].value = ref_wt

#             # GML mirrors LML
#             values['corrosion_rate_gml_mm_per_yr'].value = round(float(values['corrosion_rate_lml_mm_per_yr'].value), 3)

#             top_internal = float(values['top_internal_pressure_psi'].value or 0.0)
#             mud_ppg = float(values['internal_mud_ppg'].value or 0.0)
#             water_depth = float(values['water_depth_ft'].value or 0.0)
            
#             bottom_internal = top_internal + (mud_ppg * PSI_PER_FT_MUD_PER_PPG * water_depth)
#             bottom_external = PSI_PER_FT_WATER * water_depth
#             differential = bottom_internal - bottom_external
            
#             values['bottom_internal_pressure_psi'].value = round(bottom_internal, 3)
#             values['bottom_external_pressure_psi'].value = round(bottom_external, 3)
#             values['differential_pressure_psi'].value = round(differential, 3)

#             # Auto-calculate c from grid/geometry
#             g = getattr(getattr(ctx, 'state', None), 'grid_mm', None)
#             c_auto = _derive_c_mm(
#                 g,
#                 float(values['external_diameter_in'].value or 0.0),
#                 float(values['internal_diameter_in'].value or 0.0),
#                 float(values['nominal_wall_in'].value or 0.0),
#                 default_bins=int(getattr(inputs, 'lml_row_size', 64) or 64),
#             )
#             values['c_factor'].value = round(c_auto, 3)

#         except Exception:
#             pass

#     # Hidden inputs that need to be in the data dict but not shown
#     # Create them as hidden values
#     hidden_values = {
#         'loss_mm': inputs.loss_mm,
#         'groove_angle_deg': inputs.groove_angle_deg,
#         'groove_depth_mm': inputs.groove_depth_mm,
#         'bending_mx_ft_kips': inputs.bending_mx_ft_kips,
#     }



#     # ---------- progress + updaters (rest remains same) ----------
#     prog_q: "queue.Queue[tuple[float,str]]" = queue.Queue()

    

#     # # Debug refresh button
#     # with ui.row().classes('w-full justify-center mt-4'):
#     #     def manual_refresh():
#     #         if hasattr(calc_screen, 'last_output'):
#     #             _update_individual_charts(calc_screen.last_output)
#     #             ui.notify('Charts refreshed')
#     #         else:
#     #             ui.notify('No calculation results to refresh')
        
#     #     ui.button('Manual Chart Refresh', on_click=manual_refresh).classes('bg-blue-500')
#     def _restore_results(results):
#         """Restore calculation results to UI."""
#         if results:
#             push_results(results)
#             _update_lml_table_and_chart(results)
            
#             run_analyses = preserved_run_analyses or {
#                 'collapse': True,
#                 'burst': True, 
#                 'cf_bottom': True,
#                 'cf_top': True
#             }
            
#             _last_run_analyses['analyses'] = run_analyses
#             # Show tabs
#             tabs_container.visible = True
#             tab_refs['overview'].visible = True
#             tab_refs['collapse'].visible = run_analyses.get('collapse', False)
#             tab_refs['burst'].visible = run_analyses.get('burst', False)
#             tab_refs['cf_bottom'].visible = run_analyses.get('cf_bottom', False)
#             tab_refs['cf_top'].visible = run_analyses.get('cf_top', False)

#             # Restore window results
#             if 'windows' in results:
#                 window_results_storage.clear()
#                 for analysis_type in ['collapse', 'burst', 'cf_bottom', 'cf_top']:
#                     if analysis_type in results['windows']:
#                         window_results_storage[analysis_type] = results['windows'][analysis_type]

#             _update_individual_charts(preserved_results)

#     # def _sync_batch_with_calc(ctx, calc_session):
#     #     """Sync calculation results back to batch."""
#     #     if not calc_session.parent_batch_id:
#     #         return
        
#     #     batch_session = ctx.batch.active_sessions.get(calc_session.parent_batch_id)
#     #     if not batch_session:
#     #         return
        
#     #     for file_tab in batch_session.file_tabs:
#     #         if file_tab.file_id == calc_session.file_id:
#     #             file_tab.calc_full_data = calc_session.results
#     #             file_tab.calc_results = {
#     #                 'ep_remaining_life_years': calc_session.results.get('ep_remaining_life_years', 0),
#     #                 'ip_remaining_life_years': calc_session.results.get('ip_remaining_life_years', 0),
#     #                 'min_rl_cf_bottom_years': calc_session.results.get('min_rl_cf_bottom_years', 0),
#     #                 'min_rl_cf_top_years': calc_session.results.get('min_rl_cf_top_years', 0),
#     #             }
#     #             file_tab.status = 'complete'
#     #             ctx.batch.save_session(batch_session.session_id)
#     #             break
            

#     def _update_lml_table_and_chart(out: Dict[str, float]) -> None:
#         # Get the stored run_analyses
#         run_analyses = _last_run_analyses.get('analyses', {})
#         if not run_analyses:
#             # Fall back to checking all if not stored
#             run_analyses = {
#                 'collapse': True,
#                 'burst': True,
#                 'cf_bottom': True,
#                 'cf_top': True
#             }
        
#         # Update table
#         tbl = _lml_tbl_ref['tbl']
#         if tbl:
#             mode = (out.get('mode') or out.get('analysis_mode') or '').lower()

#             if mode == 'global' and isinstance(out.get('windows'), dict):
#                 rows = []
                
#                 # Add Collapse row
#                 if run_analyses.get('collapse', False):
#                     rows.append({
#                         'mode': 'Collapse',
#                         'rl': out.get('min_rl_collapse_years'),
#                         'pos': out.get('min_rl_collapse_pos_mm')
#                     })
                
#                 # Add Burst row
#                 if run_analyses.get('burst', False):
#                     rows.append({
#                         'mode': 'Burst',
#                         'rl': out.get('min_rl_burst_years'),
#                         'pos': out.get('min_rl_burst_pos_mm')
#                     })
                
#                 # Add CF Bottom row
#                 if run_analyses.get('cf_bottom', False):
#                     rows.append({
#                         'mode': 'CF Bottom',
#                         'rl': out.get('min_rl_cf_bottom_years'),
#                         'pos': out.get('min_rl_cf_bottom_pos_mm')
#                     })
                
#                 # Add CF Top row
#                 if run_analyses.get('cf_top', False):
#                     rows.append({
#                         'mode': 'CF Top',
#                         'rl': out.get('min_rl_cf_top_years'),
#                         'pos': out.get('min_rl_cf_top_pos_mm')
#                     })
                    
#             else:  # Local mode
#                 rows = []
                
#                 # In local mode, still show all 4 analyses
#                 if run_analyses.get('collapse', False):
#                     rows.append({
#                         'mode': 'Collapse', 
#                         'rl': out.get('ep_remaining_life_years'), 
#                         'pos': None
#                     })
                
#                 if run_analyses.get('burst', False):
#                     rows.append({
#                         'mode': 'Burst', 
#                         'rl': out.get('ip_remaining_life_years'), 
#                         'pos': None
#                     })
                
#                 if run_analyses.get('cf_bottom', False):
#                     rows.append({
#                         'mode': 'CF Bottom',
#                         'rl': out.get('cf_bottom_remaining_life_years') or out.get('cf_remaining_life_years'),
#                         'pos': None
#                     })
                
#                 if run_analyses.get('cf_top', False):
#                     rows.append({
#                         'mode': 'CF Top',
#                         'rl': out.get('cf_top_remaining_life_years') or out.get('cf_remaining_life_years'),
#                         'pos': None
#                     })

#             # Format the values
#             for r in rows:
#                 if isinstance(r.get('rl'), (float, int)):
#                     r['rl'] = round(float(r['rl']), 1)
#                 else:
#                     r['rl'] = None  # Set to None if no value
                    
#                 if isinstance(r.get('pos'), (float, int)):
#                     r['pos'] = round(float(r['pos']), 1)
#                 else:
#                     r['pos'] = None  # Set to None if no value

#             tbl.rows = rows
#             tbl.update()

        
#         # Update chart with extensive debugging
#         ch = _lml_chart_ref['chart']
#         if not ch:
#             print("ERROR: Chart ref is None")
#             return

#         xs = out.get('positions_mm', []) or []
        
#         # Get series data
#         series_data = {
#             'cf_bottom': out.get('series_cf_bottom_years', []),
#             'collapse': out.get('series_collapse_years', []),
#             'cf_top': out.get('series_cf_top_years', []),
#             'burst': out.get('series_burst_years', [])
#         }
        
#         # Build new series
#         new_series = []
#         series_configs = [
#             ('cf_bottom', 'Tension/BM & Int. Pressure (Bottom)', '#10b981'),
#             ('collapse', 'Collapse Pressure (Longitudinal)', '#3b82f6'),
#             ('cf_top', 'Tension (Top)', '#f59e0b'),
#             ('burst', 'Burst Pressure (Longitudinal, Bottom)', '#ef4444')
#         ]
        
#         for key, name, color in series_configs:
#             if run_analyses.get(key, False) and series_data[key]:
#                 new_series.append({
#                     'type': 'line',
#                     'name': name,
#                     'data': series_data[key],
#                     'showSymbol': True,
#                     'symbol': 'circle',
#                     'smooth': False,
#                     'itemStyle': {'color': color},
#                     'lineStyle': {'width': 2}
#                 })
        
#         # APPROACH 1: Direct modification
#         # Update xAxis data
#         if isinstance(ch.options.get('xAxis'), list):
#             ch.options['xAxis'][0]['data'] = xs
#         else:
#             ch.options['xAxis']['data'] = xs
        
#         # Replace series
#         ch.options['series'] = new_series
        
#         # Force update
#         ch.update()
        
#         # If that doesn't work, try forcing a refresh with a small delay
#         import asyncio
#         async def delayed_update():
#             await asyncio.sleep(0.1)
#             ch.update()
        
#         asyncio.create_task(delayed_update())

#     if preserved_results:
#         # Call this after all UI elements are created
#         # ui.timer(0.1, lambda: _restore_results(preserved_results), once=True)
#         _restore_results(preserved_results)

#     # ---------- calculate ----------
#     async def on_calculate_async():
#         if not current_grid:
#             print(current_grid)
#             ui.notify('No dataset loaded', type='error')
#             return

#         # Gather all inputs including hidden values
#         data = {k: w.value for k, w in values.items()}
#         print(f"DEBUG: Captured yield_capacity in data dict = {data.get('yield_capacity_psi')}")

#         session_id = None
#         file_id = None

#         data.update(hidden_values)  # Add hidden calculated values
#         # data['analysis_mode'] = 'global' if int(mode_slider.value) == 1 else 'local'
#         data['analysis_mode'] = 'global' if mode_switch.value else 'local'
#         data['run_cf_sensitivity'] = cf_sensitivity_checkbox.value if mode_switch.value else False
        
#         run_analyses = {
#             'collapse': analysis_toggles['collapse'].value,
#             'burst': analysis_toggles['burst'].value,
#             'cf_bottom': analysis_toggles['cf_bottom'].value,
#             'cf_top': analysis_toggles['cf_top'].value,
#         }
        
#         _last_run_analyses['analyses'] = run_analyses

#         ins = CalcInputs.from_dict(data)
        
#         print(f"DEBUG: CalcInputs.yield_capacity_psi = {ins.yield_capacity_psi}")
#         # Keep visibility-specific flags
#         for k in ('axial_lml_col_size', 'collapse_lml_col_size', 'von_mises_lml_col_size', 'burst_lml_col_size',
#                   'global_window_points', 'global_window_step_points', 'global_start_col_points'):
#             if k in data:
#                 setattr(ins, k, data[k])

#         g = current_grid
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

#         def _progress(frac: float, label: str = '') -> None:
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
#             out = await asyncio.to_thread(engine.compute, ins, g, ins.s_mm, c_auto, _progress, run_analyses)
#             print(f"DEBUG on_calculate_async received:")
#             print(f"  - run_analyses: {run_analyses}")
#             print(f"  - positions_mm: {len(out.get('positions_mm', []))} points")
#             print(f"  - series data lengths: collapse={len(out.get('series_collapse_years', []))}, "
#                 f"burst={len(out.get('series_burst_years', []))}, "
#                 f"cf_bottom={len(out.get('series_cf_bottom_years', []))}, "
#                 f"cf_top={len(out.get('series_cf_top_years', []))}")
#         finally:
#             drain_task.cancel()

#         pb.set_value(1.0)
#         push_results(out)
#         _update_lml_table_and_chart(out)

#         analysis_id = await asyncio.to_thread(
#             ctx.analysis_service.run_analysis,
#             'corrosion_lml',
#             dataset_id,
#             data,  # inputs as dict
#             current_grid,
#             session_id,
#         )
        
#         # Update URL to include analysis_id
#         new_url = f'/corrosion/lml/calc/{dataset_id}/{analysis_id}'
        
#         # Navigate to the new URL with the analysis_id
#         ui.navigate.to(new_url)
        
#         ui.notify('Analysis saved', type='positive')
#         # ========== END OF NEW SECTION ==========

#         print(f"DEBUG: Output keys: {out.keys()}")
#         print(f"DEBUG: Has windows? {'windows' in out}")

#         # Store comprehensive window results
#         if 'windows' in out:
#             window_results_storage.clear()
#             for analysis_type in ['collapse', 'burst', 'cf_bottom', 'cf_top']:
#                 if analysis_type in out['windows']:
#                     window_results_storage[analysis_type] = out['windows'][analysis_type]
#                     print(f"DEBUG: Stored {len(out['windows'][analysis_type])} windows for {analysis_type}")
#                     # Debug: print first window data
#                     if out['windows'][analysis_type]:
#                         first_window = out['windows'][analysis_type][0]
#                         print(f"First {analysis_type} window: pos={first_window.get('position_mm'):.1f}, rl={first_window.get('remaining_life'):.1f}")
#         else:
#             print("DEBUG: No 'windows' key in output!")

#         # Hide all window details initially
#         for refs in analysis_ui_refs.values():
#             if 'window_details' in refs:
#                 refs['window_details'].style('display: none')
#         _update_individual_charts(out)
#         calc_screen.last_output = out

#         if 'windows' in out:
#             window_results_storage.clear()
#             for analysis_type in ['collapse', 'burst', 'cf_bottom', 'cf_top']:
#                 if analysis_type in out['windows']:
#                     window_results_storage[analysis_type] = out['windows'][analysis_type]

#         # Hide all window details initially
#         for refs in analysis_ui_refs.values():
#             if 'window_details' in refs:
#                 refs['window_details'].style('display: none')

#         # ADD THIS after the updates:
#         tabs_container.visible = True
#         tab_refs['overview'].visible = True
#         tab_refs['collapse'].visible = run_analyses.get('collapse', False)
#         tab_refs['burst'].visible = run_analyses.get('burst', False)
#         tab_refs['cf_bottom'].visible = run_analyses.get('cf_bottom', False)
#         tab_refs['cf_top'].visible = run_analyses.get('cf_top', False)

#         # Set active tab
#         if tab_refs['overview'].visible:
#             tabs.value = tab_overview
#         elif tab_refs['collapse'].visible:
#             tabs.value = tab_collapse
#         elif tab_refs['burst'].visible:
#             tabs.value = tab_burst
#         elif tab_refs['cf_bottom'].visible:
#             tabs.value = tab_cf_bottom
#         elif tab_refs['cf_top'].visible:
#             tabs.value = tab_cf_top

#         status_lbl.set_text('Up to date')
#         calc_btn.enable()

    
    

#     def mark_dirty(*_):
#         """Mark form as dirty when any input changes."""
#         _recompute_derived_inputs()
#         _toggle_window_cards()
#         status_lbl.set_text('Inputs changed - press Calculate')

#     def on_mode_change(e):
#         """Handle mode switch changes."""
#         is_global = e.value
#         # Update label
#         mode_lbl.set_text('Global' if is_global else 'Local')
#         # Toggle card visibility
#         _toggle_window_cards()
#         # Mark form as dirty
#         mark_dirty()

#     if preserved_inputs:  # <-- Change from calc_session to preserved_inputs
#         print(f"DEBUG: Restoring saved inputs to UI")
        
#         # For each field, update its value from saved inputs
#         for field_name, ui_element in values.items():
#             if hasattr(preserved_inputs, field_name):  # <-- Use preserved_inputs
#                 saved_value = getattr(preserved_inputs, field_name)
#                 if saved_value is not None:
#                     ui_element.value = saved_value
#                     print(f"  Restored {field_name} = {saved_value}")
        
#         # Restore mode switch if it exists
#         if hasattr(preserved_inputs, 'analysis_mode'):  # <-- Use preserved_inputs
#             mode_switch.value = (preserved_inputs.analysis_mode == 'global')
        
#         # Restore analysis toggles
#         if preserved_run_analyses:  # <-- Use preserved_run_analyses directly
#             for key, toggle in analysis_toggles.items():
#                 if key in preserved_run_analyses:
#                     toggle.value = preserved_run_analyses[key]
        
#         # Now call the function to update derived fields
#         _recompute_derived_inputs()
#         _toggle_window_cards()

#     # ---------- ATTACH ALL HANDLERS ----------

#     # Input field handlers
#     for w in values.values():
#         w.on('change', mark_dirty)
#         w.on('blur', _recompute_derived_inputs)

#     # Mode switch handler (using the correct method)
#     mode_switch.on_value_change(on_mode_change)

#     # Calculate button handler
#     calc_btn.on('click', on_calculate_async)

#     # ---------- INITIAL SETUP ----------
#     _toggle_window_cards()
#     _recompute_derived_inputs()
































































#         # app/screens/calc_screen.py
# from typing import Dict, Optional, List, Tuple, Any
# from nicegui import ui
# from ..screens import screen
# from ..components.nav import nav_header
# from ..components.command_palette import install_command_palette
# from ..services.calc_engine import CalcInputs, CalcEngine, MM_PER_IN, PSI_PER_FT_WATER, PSI_PER_FT_MUD_PER_PPG
# import asyncio
# import queue
# import math
# import json
# from datetime import datetime
# from ..components.grids.window_grid import create_grid_visualization
# from pathlib import Path
# from app.presets.riser_presets import (
#     get_manufacturers,
#     get_preset, 
#     get_pipe_types, 
#     requires_joint_selection,
#     get_joint_types,
#     has_presets
# )


# BLUE = 'blue-input'
# CONTAINER_CLASS = 'w-full max-w-[1920px] mx-auto px-3'
# COLUMN_GAP_X = 'gap-6'
# COLUMN_GAP_Y = 'gap-6'
# CHART_COLUMN_CLASS = 'flex-1 min-w-0'
# RESULTS_COLUMN_WIDTH = '15%'

# class ScreenState:
#     """Track screen state efficiently."""
#     is_dirty = False
#     is_auto_populating = False
#     last_saved_values = {}
#     save_timer = None

# @screen('/corrosion/lml/session/{session_id}/calc')
# def calc_screen(ctx, session_id: str):
#     """Calculation screen for analysis session."""
    
#     # Get session
#     session = ctx.session_service.get_session(session_id)
#     if not session:
#         ui.notify('Session not found', type='error')
#         ui.navigate.to('/')
#         return
    
#     # Check if from batch
#     is_from_batch = bool(session.get('source_batch_item_id'))
#     batch_info = None

#     # class PopulateState:
#     #     """Track whether we're auto-populating to avoid false dirty marking."""
#     #     auto_populating = False

#     if is_from_batch:
#         batch_info = ctx.batch_service.get_batch_info_for_item(session['source_batch_item_id'])
#         if batch_info:
#             # print(f"DEBUG: Found batch_info: {batch_info}")
#             if batch_info.get('last_analysis_id'):
#                 calc_screen.last_analysis_id = batch_info['last_analysis_id']
#                 print(f"DEBUG: Pre-loaded analysis_id from batch: {calc_screen.last_analysis_id}")
#         else:
#             print(f"DEBUG: No batch_info found for item {session['source_batch_item_id']}")
#     else:
#         print(f"DEBUG: Not from batch - source_batch_item_id: {session.get('source_batch_item_id')}")

#     # Check if session has dataset
#     if not session.get('dataset_id'):
#         ui.notify('No grid data loaded. Please load a dataset first.', type='warning')
#         ui.navigate.to(f'/corrosion/lml/session/{session_id}/grid')
#         return
    
#     # Load dataset and current grid
#     dataset = ctx.datasets.get(session['dataset_id'])
#     current_grid = dataset.df.iloc[:, 1:].values.tolist()

#     # ===== ADD DEBUG LINES HERE (after session and dataset are loaded) =====
#     print(f"DEBUG Session ID: {session_id}")
#     print(f"DEBUG Session grid_hash from service: {session.get('grid_hash')}")
#     print(f"DEBUG Dataset grid_hash: {dataset.grid_hash}")
    
#     # Direct DB check
#     with ctx.db.get_connection() as conn:
#         db_session = conn.execute(
#             "SELECT grid_hash FROM sessions WHERE id = ?", 
#             (session_id,)
#         ).fetchone()
#         print(f"DEBUG Direct DB grid_hash: {db_session['grid_hash'] if db_session else 'None'}")
    
#     current_grid_hash = dataset.grid_hash
    
#     stored_grid_hash = session.get('grid_hash')

#     print(f"Grid check - Current hash: {current_grid_hash}, Stored hash: {stored_grid_hash}")

#     grid_changed = False
#     if stored_grid_hash and current_grid_hash:
#         grid_changed = (stored_grid_hash != current_grid_hash)
#         print(f"Grid changed: {grid_changed}")
        
    
#     # Load saved state
#     # Load saved state
#     preserved_inputs = session.get('current_inputs', {}) or {}  # Ensure it's never None
#     preserved_results = session.get('current_results')

#     # Extract preserved_run_analyses from preserved_inputs (handle None/empty case)
#     # preserved_run_analyses = {
#     #     'collapse': preserved_inputs.get('run_collapse', True) if preserved_inputs else True,
#     #     'burst': preserved_inputs.get('run_burst', True) if preserved_inputs else True,
#     #     'cf_bottom': preserved_inputs.get('run_cf_bottom', True) if preserved_inputs else True,
#     #     'cf_top': preserved_inputs.get('run_cf_top', True) if preserved_inputs else True
#     # }
#     preserved_run_analyses = {}
#     if preserved_inputs:
#         preserved_run_analyses = {
#             'collapse': preserved_inputs.get('run_collapse', True),
#             'burst': preserved_inputs.get('run_burst', True),
#             'cf_bottom': preserved_inputs.get('run_cf_bottom', True),
#             'cf_top': preserved_inputs.get('run_cf_top', True)
#         }
#     else:
#         # Determine from results what was actually run
#         preserved_run_analyses = {
#             'collapse': 'min_rl_collapse_years' in preserved_results if preserved_results else True,
#             'burst': 'min_rl_burst_years' in preserved_results if preserved_results else True,
#             'cf_bottom': 'min_rl_cf_bottom_years' in preserved_results if preserved_results else True,
#             'cf_top': 'min_rl_cf_top_years' in preserved_results if preserved_results else True
#         }

#     # Navigation header
#     # Pass both session_id and session_name
#     nav_header(active='calc', session_id=session_id, session_name=session.get('name', 'Analysis'))
#     install_command_palette()
    
            
#     def setup_chart_click_events(chart_element, chart_name):
#         """Setup click events for any chart."""
#         js_code = f"""
#             const chartEl = getElement({chart_element.id});
#             if (chartEl && chartEl.chart) {{
#                 chartEl.chart.off('click');
#                 chartEl.chart.on('click', function(params) {{
#                     if (params.componentType === 'series') {{
#                         chartEl.$emit('series_click', {{
#                             chartName: '{chart_name}',
#                             dataIndex: params.dataIndex,
#                             value: params.value,
#                             name: params.name
#                         }});
#                     }}
#                 }});
#             }}
#         """
#         ui.run_javascript(js_code)

#     # Add styles
#     ui.add_head_html("""
#     <style>
#     .sticky-toolbar { 
#         position: sticky; 
#         top: 56px; 
#         z-index: 15; 
#         padding-top: 8px;
#         padding-bottom: 8px;
#     }
#     .sticky-toolbar .toolbar { 
#         background:#fff; 
#         padding:6px 10px; 
#         border-bottom:1px solid #e5e7eb; 
#     }
#     .session-info { 
#         background: #f3f4f6; 
#         padding: 8px 16px; 
#         border-bottom: 1px solid #e5e7eb; 
#     }
#     .blue-input .q-field__control {
#         background: linear-gradient(to right, #eaf2ff 0%, #f5f9ff 100%) !important;
#         border-radius: 6px;
#         padding: 2px 12px;
#         border: 1px solid #c8dcff;
#         transition: all 0.2s ease;
#     }
#     .blue-input .q-field__control:hover {
#         border-color: #a8c8ff;
#         box-shadow: 0 1px 3px rgba(59, 130, 246, 0.1);
#     }
#     .gray-input .q-field__control {
#         background: #f9fafb !important;
#         border-radius: 6px;
#         padding: 2px 12px;
#         border: 1px solid #e5e7eb;
#     }
#     .blue-input input,
#     .gray-input input {
#         background: transparent !important;
#     }
#     .blue-input.q-field--focused .q-field__control {
#         border-color: #3b82f6 !important;
#         box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1) !important;
#     }
#     .kpi { padding:6px 0; border-bottom:1px dashed #eee; }
#     .kpi:last-child { border-bottom:none; }
#     .muted { color:#6b7280; }
#     .mono { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }
#     .card-title { font-size: 13px; font-weight: 600; color:#4b5563; }
#     /* Window animations */
#     .window-details-card {
#         overflow: hidden;
#         transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
#     }
#     .window-details-entering {
#         animation: slideDown 0.4s ease-out forwards;
#     }
#     .window-details-hiding {
#         animation: slideUp 0.3s ease-in forwards;
#     }
#     @keyframes slideDown {
#         from { opacity: 0; transform: translateY(-20px) scale(0.95); }
#         to { opacity: 1; transform: translateY(0) scale(1); }
#     }
#     @keyframes slideUp {
#         from { opacity: 1; transform: translateY(0) scale(1); }
#         to { opacity: 0; transform: translateY(-20px) scale(0.95); }
#     }
#     </style>
#     """)
#     # if session.get('needs_recalc'):
#     #     with ui.element('div').classes('w-full bg-yellow-50 border-l-4 border-yellow-400 p-4 mb-4'):
#     #         ui.label('! Inputs have been updated from batch. Please recalculate to see new results.').classes('text-yellow-800')
            
#     with ui.element('div').classes('session-info'):
#         with ui.row().classes('items-center justify-between'):
#             with ui.row().classes('items-center gap-4'):
#                 ui.icon('calculate').classes('text-gray-600')
#                 ui.label(f'Session: {session["name"]}').classes('font-medium')
#                 if dataset:
#                     ui.label(f'• Dataset: {dataset.source_filename or dataset.id}').classes('text-sm text-gray-600')
#                     ui.label(f'• Grid: {len(current_grid)}×{len(current_grid[0]) if current_grid else 0}').classes('text-sm text-gray-600')
#                 if is_from_batch:
#                     ui.separator().props('vertical')
#                     ui.label(f'File: {batch_info["filename"]}').classes('text-caption text-blue')
#                     ui.label(f'Preset: {batch_info.get("preset_name", "default")}').classes('text-caption')

#             # Make status reactive
#             status_container = ui.row().classes('items-center')
            
#             def update_status_chip():
#                 status_container.clear()
#                 with status_container:
#                     if grid_changed:
#                         ui.chip('Grid Changed - Recalculation Needed', icon='warning', color='orange')
#                     elif session.get('current_results'):
#                         ui.chip('Calculated', icon='check_circle', color='green')
#                     else:
#                         ui.chip('No Results', icon='pending', color='gray')
            
#             update_status_chip()
            
#             # Store the update function for later use
#             calc_screen.update_status = update_status_chip

#     # Initialize engine and storage
#     engine = CalcEngine()
#     inputs = CalcInputs()
#     values: Dict[str, ui.number] = {}
#     outputs: Dict[str, ui.label] = {}
#     inputs_calculated = False  
#     initial_inputs_snapshot = None
#     metric_meta: Dict[str, tuple] = {}
#     _lml_tbl_ref = {'tbl': None}
#     _lml_chart_ref = {'chart': None}
#     _last_run_analyses = {'analyses': None}
    
#     def get_configuration_metadata(preset_state, values):
#         """Generate configuration metadata from current preset state."""
#         metadata = {}
        
#         if preset_state['selected_model'] and preset_state['selected_pipe_type']:
#             metadata['config_base_model'] = preset_state['selected_model']
#             metadata['config_base_pipe'] = preset_state['selected_pipe_type']
#             metadata['config_base_joint'] = preset_state.get('selected_joint_type')
            
#             # Check if modified
#             is_modified = check_if_modified_from_preset(preset_state, values)
#             metadata['config_is_modified'] = is_modified
            
#             # Build display name
#             display = f"{preset_state['selected_model']} - {preset_state['selected_pipe_type']}"
#             if preset_state.get('selected_joint_type') and preset_state['selected_pipe_type'] == 'Main Tube':
#                 display += f" ({preset_state['selected_joint_type']})"
#             if is_modified:
#                 display += " [Modified]"
#             metadata['config_display'] = display
#         else:
#             metadata['config_base_model'] = None
#             metadata['config_base_pipe'] = None
#             metadata['config_base_joint'] = None
#             metadata['config_is_modified'] = False
#             metadata['config_display'] = 'Custom'
        
#         return metadata

#     def check_if_modified_from_preset(preset_state, values):
#         """Check if current values differ from selected preset."""
#         if not preset_state['selected_model'] or not preset_state['selected_pipe_type']:
#             return False
        
#         joint_type = preset_state.get('selected_joint_type') if preset_state['selected_pipe_type'] == 'Main Tube' else None
#         preset_values = get_preset(
#             preset_state['selected_model'],
#             preset_state['selected_pipe_type'],
#             joint_type
#         )
        
#         if not preset_values:
#             return False
        
#         # Compare relevant fields
#         for key, preset_value in preset_values.items():
#             if key in values:
#                 current_value = values[key].value
#                 if isinstance(preset_value, (int, float)) and isinstance(current_value, (int, float)):
#                     if abs(preset_value - current_value) > 0.001:
#                         return True
#                 elif str(preset_value) != str(current_value):
#                     return True
        
#         return False

#     # Chart and window storage
#     chart_instances = {
#         'collapse': None,
#         'burst': None,
#         'cf_bottom': None,
#         'cf_top': None
#     }
#     window_results_storage = {}
#     analysis_ui_refs = {
#         'collapse': {},
#         'burst': {},
#         'cf_bottom': {},
#         'cf_top': {}
#     }
    
#     # Hidden values
#     hidden_values = {
#         'loss_mm': inputs.loss_mm,
#         'groove_angle_deg': inputs.groove_angle_deg,
#         'groove_depth_mm': inputs.groove_depth_mm,
#         'bending_mx_ft_kips': inputs.bending_mx_ft_kips,
#     }
    
#     # Progress queue
#     prog_q: queue.Queue[tuple[float, str]] = queue.Queue()
    
#     # Toolbar with session context
#     with ui.element('div').classes('sticky-toolbar'):
#         with ui.row().classes('toolbar items-center justify-between py-2'):
#             ui.label('Calculation Parameters').classes('text-sm text-gray-600')
#             with ui.row().classes('items-center gap-3'):
        
#                 grid_info = ui.label('-').classes('text-xs muted mono')
#                 # Mode switch
#                 ui.label('Local').classes('text-xs text-gray-600')
#                 mode_switch = ui.switch(value=preserved_inputs.get('analysis_mode') == 'global')
#                 ui.label('Global').classes('text-xs text-gray-600')
                
#                 status_lbl = ui.label('Ready').classes('text-xs text-gray-500')
#                 pb = ui.linear_progress(value=0.0).props('rounded').classes('w-56')
                
#                 calc_btn = ui.button('Calculate', icon='calculate').props('unelevated color=primary')
                
#                 def go_to_grid():
#                     # Save current inputs before navigating
#                     save_current_inputs()
#                     ui.navigate.to(f'/corrosion/lml/session/{session_id}/grid')
                
#                 ui.button('Back to Grid', icon='grid_on', on_click=go_to_grid).props('outline')
                
#                 def check_unsaved_changes(callback):
#                     """Check for unsaved changes before navigation."""
#                     nonlocal inputs_calculated
                    
#                     if not inputs_calculated:
#                         current_inputs = {k: w.value for k, w in values.items()}
#                         if current_inputs != initial_inputs_snapshot:
#                             with ui.dialog() as dialog, ui.card():
#                                 ui.label('You have uncalculated changes.')
#                                 ui.label('These changes will not be saved to the batch.')
#                                 with ui.row():
#                                     ui.button('Continue', on_click=lambda: (dialog.close(), callback()))
#                                     ui.button('Cancel', on_click=dialog.close)
#                             dialog.open()
#                             return
#                     callback()

#                 # if is_from_batch and batch_info:
#                 #     ui.button('Back to Batch', icon='batch_prediction',
#                 #         on_click=lambda: ui.navigate.to(f'/corrosion/lml/batch/{batch_info["batch_session_id"]}')
#                 #     ).props('outline')
#                 if is_from_batch and batch_info:
#                     # def go_back_to_batch():
#                     #     nonlocal inputs_calculated
#                     #     # Save current inputs as preset before going back
#                     #     if inputs_calculated and session.get('source_batch_item_id'):
#                     #         # Gather current inputs
#                     #         current_inputs = {k: w.value for k, w in values.items()}
#                     #         current_inputs.update(hidden_values)
#                     #         current_inputs['run_collapse'] = analysis_toggles['collapse'].value
#                     #         current_inputs['run_burst'] = analysis_toggles['burst'].value
#                     #         current_inputs['run_cf_bottom'] = analysis_toggles['cf_bottom'].value
#                     #         current_inputs['run_cf_top'] = analysis_toggles['cf_top'].value

#                     #         # Include preset info if selected
#                     #         if preset_state['selected_model']:
#                     #             current_inputs['riser_model'] = preset_state['selected_model']
#                     #             current_inputs['pipe_configuration'] = preset_state['selected_pipe_type']
#                     #             if preset_state.get('selected_joint_type'):
#                     #                 current_inputs['joint_type'] = preset_state['selected_joint_type']
                                
#                     #             # Build configuration string
#                     #             config = f"{preset_state['selected_model']}"
#                     #             if preset_state['selected_pipe_type']:
#                     #                 config += f" - {preset_state['selected_pipe_type']}"
#                     #             if preset_state.get('selected_joint_type') and preset_state['selected_pipe_type'] == 'Main Tube':
#                     #                 config += f" ({preset_state['selected_joint_type']})"
#                     #             current_inputs['configuration'] = config
                                
#                     #         # Save as preset for this batch item
#                     #         preset_name = f"updated_{session['source_batch_item_id'][:8]}"
#                     #         ctx.batch_service.save_preset(
#                     #             batch_info['batch_session_id'],
#                     #             preset_name,
#                     #             current_inputs
#                     #         )
#                     #         ctx.batch_service.update_item_preset(
#                     #             batch_info['batch_session_id'],
#                     #             session['source_batch_item_id'],
#                     #             preset_name
#                     #         )
                        
#                     #     # Navigate back with page reload
#                     #     ui.run_javascript(f'window.location.href = "/corrosion/lml/batch/{batch_info["batch_session_id"]}"')

#                     # def go_back_to_batch():
#                     #     nonlocal inputs_calculated
#                     #     # Save current inputs as preset before going back
#                     #     if inputs_calculated and session.get('source_batch_item_id'):
#                     #         # Gather current inputs INCLUDING configuration metadata
#                     #         current_inputs = {k: w.value for k, w in values.items()}
#                     #         current_inputs.update(hidden_values)
#                     #         current_inputs['run_collapse'] = analysis_toggles['collapse'].value
#                     #         current_inputs['run_burst'] = analysis_toggles['burst'].value
#                     #         current_inputs['run_cf_bottom'] = analysis_toggles['cf_bottom'].value
#                     #         current_inputs['run_cf_top'] = analysis_toggles['cf_top'].value
                            
#                     #         # Add configuration metadata
#                     #         config_metadata = get_configuration_metadata(preset_state, values)
#                     #         current_inputs.update(config_metadata)
                            
#                     #         # Save as preset for this batch item
#                     #         preset_name = f"updated_{session['source_batch_item_id'][:8]}"
#                     #         ctx.batch_service.save_preset(
#                     #             batch_info['batch_session_id'],
#                     #             preset_name,
#                     #             current_inputs
#                     #         )
#                     #         ctx.batch_service.update_item_preset(
#                     #             batch_info['batch_session_id'],
#                     #             session['source_batch_item_id'],
#                     #             preset_name
#                     #         )
                        
#                     #     # Navigate back with page reload
#                     #     ui.run_javascript(f'window.location.href = "/corrosion/lml/batch/{batch_info["batch_session_id"]}"')
                    

#                     def go_back_to_batch():
#                         nonlocal inputs_calculated
                        
#                         # Save if dirty
#                         if ScreenState.is_dirty:
#                             save_current_inputs()
                        
#                         ui.run_javascript('window.markClean && window.markClean();')

#                         # Always sync current state back to batch
#                         if session.get('source_batch_item_id'):
#                             # Get current session inputs (already saved)
#                             current_session = ctx.session_service.get_session(session_id)
#                             if current_session and current_session.get('current_inputs'):
#                                 # Update batch preset
#                                 preset_name = f"updated_{session['source_batch_item_id'][:8]}"
#                                 ctx.batch_service.save_preset(
#                                     batch_info['batch_session_id'],
#                                     preset_name,
#                                     current_session['current_inputs']
#                                 )
#                                 ctx.batch_service.update_item_preset(
#                                     batch_info['batch_session_id'],
#                                     session['source_batch_item_id'],
#                                     preset_name
#                                 )
                        
#                         # Navigate back with page reload
#                         ui.run_javascript(f'window.location.href = "/corrosion/lml/batch/{batch_info["batch_session_id"]}"')


#                     # ui.button('Back to Batch', icon='batch_prediction',
#                     #     on_click=go_back_to_batch
#                     # ).props('outline')
#                     ui.button('Back to Batch', icon='batch_prediction',
#                         on_click=lambda: check_unsaved_changes(go_back_to_batch)
#                     ).props('outline')
                    
#                 # def save_and_close():
#                 #     save_current_inputs()
#                 #     sync_to_batch_if_needed()
#                 #     ui.navigate.to('/')
#                 def save_and_close():
#                     nonlocal inputs_calculated
                    
#                     save_current_inputs()  # Always save to session for later return
                    
#                     # Clear dirty flag
#                     ui.run_javascript('window.markClean && window.markClean();')

#                     # Only sync to batch if calculated
#                     if is_from_batch and batch_info and inputs_calculated:
#                         # Gather current inputs
#                         current_inputs = {k: w.value for k, w in values.items()}
#                         current_inputs.update(hidden_values)
#                         current_inputs['run_collapse'] = analysis_toggles['collapse'].value
#                         current_inputs['run_burst'] = analysis_toggles['burst'].value
#                         current_inputs['run_cf_bottom'] = analysis_toggles['cf_bottom'].value
#                         current_inputs['run_cf_top'] = analysis_toggles['cf_top'].value
                        
#                         # Save as preset for this batch item
#                         preset_name = f"updated_{session['source_batch_item_id'][:8]}"
#                         ctx.batch_service.save_preset(
#                             batch_info['batch_session_id'],
#                             preset_name,
#                             current_inputs
#                         )
#                         ctx.batch_service.update_item_preset(
#                             batch_info['batch_session_id'],
#                             session['source_batch_item_id'],
#                             preset_name
#                         )
                        
#                         # Update results if available
#                         if hasattr(calc_screen, 'last_output') and calc_screen.last_output:
#                             ctx.batch_service.update_batch_item_results(
#                                 session['source_batch_item_id'], 
#                                 calc_screen.last_output
#                             )
                    
#                     ui.navigate.to('/')
                
#                 ui.button('Save & Close', icon='save', on_click=save_and_close).props('outline')

#                 # Batch navigation at the end with label and spacing
#                 if is_from_batch and batch_info:
#                     # Add some spacing
#                     ui.space().classes('w-8')
#                     ui.separator().props('vertical')
                    
#                     # Label for batch navigation
#                     ui.label('Batch Files:').classes('text-xs text-gray-600 font-semibold')
                    
#                     prev_item = ctx.batch_service.get_adjacent_batch_item(
#                         batch_info['batch_session_id'], 
#                         batch_info['id'], 
#                         -1
#                     )
#                     next_item = ctx.batch_service.get_adjacent_batch_item(
#                         batch_info['batch_session_id'], 
#                         batch_info['id'], 
#                         1
#                     )
                    
#                     # Fix navigation to force page reload
#                     def navigate_to_batch_item_reload(batch_session_id, item_id):
#                         """Navigate with page reload."""
#                         new_session_id = ctx.batch_service.open_batch_item_in_session(batch_session_id, item_id)
#                         # Force page reload with JavaScript
#                         ui.run_javascript(f'window.location.href = "/corrosion/lml/session/{new_session_id}/calc"')
                    
#                     if prev_item:
#                         ui.button(icon='navigate_before').props('flat round').tooltip('Previous File').on(
#                             'click', lambda: navigate_to_batch_item_reload(
#                                 batch_info['batch_session_id'], prev_item['id']
#                             )
#                         )
#                     else:
#                         # Disabled placeholder
#                         ui.button(icon='navigate_before').props('flat round disabled').tooltip('No previous file')
                    
#                     # Current file indicator
#                     ui.label(batch_info['filename']).classes('text-xs font-medium')
                    
#                     if next_item:
#                         ui.button(icon='navigate_next').props('flat round').tooltip('Next File').on(
#                             'click', lambda: navigate_to_batch_item_reload(
#                                 batch_info['batch_session_id'], next_item['id']
#                             )
#                         )
#                     else:
#                         # Disabled placeholder
#                         ui.button(icon='navigate_next').props('flat round disabled').tooltip('No next file')
                        
#     # Warning if grid changed
#     if grid_changed:
#         with ui.element('div').classes(CONTAINER_CLASS):
#             with ui.card().classes('w-full mb-3 bg-yellow-50 border-yellow-300'):
#                 with ui.row().classes('items-center gap-3'):
#                     ui.icon('warning', size='lg').classes('text-yellow-600')
#                     ui.label(
#                         'Grid data has changed since last calculation. '
#                         'Previous results are shown but may not be accurate. '
#                         'Please run Calculate again.'
#                     ).classes('text-sm')
    
#     # Analysis Selection
#     # ---------- Analysis Selection ----------
#     # with ui.card().classes('w-full mx-3 mb-3'):
#     with ui.element('div').classes(CONTAINER_CLASS):
#         with ui.card().classes('w-full mb-3'):
#             with ui.row().classes('items-center justify-between p-2'):
#                 ui.label('Select Analyses to Run').classes('text-sm font-semibold')
#                 with ui.row().classes('gap-4'):
#                     analysis_toggles = {
#                         'collapse': ui.checkbox('Collapse', value=True),
#                         'burst': ui.checkbox('Burst', value=True),
#                         'cf_bottom': ui.checkbox('CF Bottom', value=True),
#                         'cf_top': ui.checkbox('CF Top', value=True),
#                     }

#                     ui.separator().props('vertical')
#                     cf_sensitivity_checkbox = ui.checkbox('Sensitivity (Global CF)', value=False)
        
#     # ---------- Navigation Tabs (5 tabs total) ----------
#     tab_refs = {}
#     tabs_container = ui.element('div').classes('w-full')
#     tabs_container.visible = False  # Initially hidden until calculation

#     with tabs_container:
#         with ui.tabs().classes('w-full') as tabs:
#             tab_overview = ui.tab('Overview', icon='dashboard')
#             tab_refs['overview'] = tab_overview
            
#             tab_collapse = ui.tab('Collapse', icon='compress')
#             tab_refs['collapse'] = tab_collapse
#             tab_collapse.visible = False
            
#             tab_burst = ui.tab('Burst', icon='expand')
#             tab_refs['burst'] = tab_burst
#             tab_burst.visible = False
            
#             tab_cf_bottom = ui.tab('CF Bottom', icon='south')
#             tab_refs['cf_bottom'] = tab_cf_bottom
#             tab_cf_bottom.visible = False
            
#             tab_cf_top = ui.tab('CF Top', icon='north')
#             tab_refs['cf_top'] = tab_cf_top
#             tab_cf_top.visible = False

#         # with ui.tab_panels(tabs, value=tab_overview).classes('w-full'):
#         with ui.tab_panels(tabs, value=tab_overview).classes('w-full') as tab_panels:
            
#             # ---------- OVERVIEW TAB ----------
#             with ui.tab_panel(tab_overview):
#                 # ... existing 3-column layout ...
#                 pass
            
#             # ---------- COLLAPSE TAB ----------
#             with ui.tab_panel(tab_collapse).style('padding: 16px 0'):
#                 # with ui.column().classes('w-full '):
#                 with ui.element('div').classes(CONTAINER_CLASS): 
#                     # Analysis-specific row
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} items-stretch'):
#                         # Results cards column (width based on content)
#                         results_column = ui.column().classes(f'shrink-0 {COLUMN_GAP_X}')
#                         results_column.style(f'width: {RESULTS_COLUMN_WIDTH}') 
#                         with results_column:
#                             with ui.card().classes('w-full'):
#                                 ui.label('Collapse Analysis').classes('font-semibold mb-2')
#                                 with ui.column().classes('w-full'):
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Collapse Pressure:').classes('text-sm')
#                                         collapse_pressure_lbl = ui.label('-').classes('font-mono')
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Axial Tension:').classes('text-sm')
#                                         collapse_tension_lbl = ui.label('-').classes('font-mono')
                            
#                             with ui.card().classes('w-full'):
#                                 ui.label('Results').classes('font-semibold mb-2')
#                                 collapse_rl_lbl = ui.label('-').classes('text-3xl font-bold text-blue-600')
#                                 ui.label('years remaining life').classes('text-sm text-gray-500')
                                
#                                 ui.separator().classes('my-1')
                                
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('Safety Factor:').classes('text-sm')
#                                     collapse_sf_lbl = ui.label('-').classes('font-mono')
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('MAWPr:').classes('text-sm')
#                                     collapse_mawpr_lbl = ui.label('-').classes('font-mono')
                        
#                         # Chart column (flexible width)
#                         with ui.column().classes(f'{CHART_COLUMN_CLASS} flex'):
#                             collapse_chart_container = ui.card().classes('w-full h-full flex-1')
                    
#                     # Window details row (aligned with chart above)
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} mt-6'):
#                         # Spacer to align with cards column
#                         spacer = ui.element('div').classes('shrink-0')
#                         spacer.style(f'width: {RESULTS_COLUMN_WIDTH}')
                        
#                         # Window details (same width as chart)
#                         with ui.column().classes(CHART_COLUMN_CLASS):
#                             collapse_window_details = ui.card().classes('w-full')
#                             collapse_window_details.style('display: none')
#                             with collapse_window_details:
#                                 collapse_window_container = ui.column().classes('gap-3')
                
#                 analysis_ui_refs['collapse'] = {
#                     'chart_container': collapse_chart_container,
#                     'rl_lbl': collapse_rl_lbl,
#                     'sf_lbl': collapse_sf_lbl,
#                     'mawpr_lbl': collapse_mawpr_lbl,
#                     'pressure_lbl': collapse_pressure_lbl,
#                     'tension_lbl': collapse_tension_lbl,
#                     'window_details': collapse_window_details,
#                     'window_container': collapse_window_container
#                 }
            
#             # ---------- BURST TAB ----------
#             # ---------- BURST TAB ----------
#             with ui.tab_panel(tab_burst).style('padding: 16px 0'):
#                 with ui.element('div').classes(CONTAINER_CLASS):
#                     # Analysis-specific row
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} items-stretch'):
#                         # Results cards column - FIXED WIDTH
#                         results_column = ui.column().classes(f'shrink-0 {COLUMN_GAP_X}')
#                         results_column.style(f'width: {RESULTS_COLUMN_WIDTH}') 
#                         with results_column:
#                             with ui.card().classes('w-full'):
#                                 ui.label('Burst Analysis').classes('font-semibold mb-2')
#                                 with ui.column().classes('w-full'):
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Design Pressure:').classes('text-sm')
#                                         burst_pressure_lbl = ui.label('-').classes('font-mono')
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('RSFa:').classes('text-sm')
#                                         burst_rsfa_lbl = ui.label('-').classes('font-mono')
                            
#                             with ui.card().classes('w-full'):
#                                 ui.label('Results').classes('font-semibold mb-2')
#                                 burst_rl_lbl = ui.label('-').classes('text-3xl font-bold text-red-600')
#                                 ui.label('years remaining life').classes('text-sm text-gray-500')
                                
#                                 ui.separator().classes('my-1')
                                
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('RSF min:').classes('text-sm')
#                                     burst_rsf_lbl = ui.label('-').classes('font-mono')
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('RSFa limit:').classes('text-sm')
#                                     burst_rsfa_limit_lbl = ui.label('-').classes('font-mono')
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('MAWP:').classes('text-sm')
#                                     burst_mawp_lbl = ui.label('-').classes('font-mono')
                        
#                         # Chart column
#                         with ui.column().classes(f'{CHART_COLUMN_CLASS} flex'):
#                             burst_chart_container = ui.card().classes('w-full h-full flex-1')
                    
#                     # Window details row
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} mt-6'):
#                         # Spacer
#                         spacer = ui.element('div').classes('shrink-0')
#                         spacer.style(f'width: {RESULTS_COLUMN_WIDTH}')
                        
#                         # Window details
#                         with ui.column().classes(CHART_COLUMN_CLASS):
#                             burst_window_details = ui.card().classes('w-full')
#                             burst_window_details.style('display: none')
#                             with burst_window_details:
#                                 burst_window_container = ui.column().classes('gap-3')
                
#                 analysis_ui_refs['burst'] = {
#                     'chart_container': burst_chart_container,
#                     'rl_lbl': burst_rl_lbl,
#                     'rsf_lbl': burst_rsf_lbl,
#                     'rsfa_limit_lbl': burst_rsfa_limit_lbl,
#                     'mawp_lbl': burst_mawp_lbl,
#                     'pressure_lbl': burst_pressure_lbl,
#                     'rsfa_lbl': burst_rsfa_lbl,
#                     'window_details': burst_window_details,
#                     'window_container': burst_window_container
#                 }

            
#             # ---------- CF BOTTOM TAB ----------
#             with ui.tab_panel(tab_cf_bottom).style('padding: 16px 0'):
#                 with ui.element('div').classes(CONTAINER_CLASS):
#                     # Analysis-specific row
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} items-stretch'):
#                         # Results cards column - FIXED WIDTH
#                         results_column = ui.column().classes(f'shrink-0 {COLUMN_GAP_X}')
#                         results_column.style(f'width: {RESULTS_COLUMN_WIDTH}') 
#                         with results_column:
#                             with ui.card().classes('w-full'):
#                                 ui.label('CF Bottom Analysis').classes('font-semibold mb-2')
#                                 ui.label('von Mises Bottom Loads').classes('text-xs text-gray-500 mb-2')
#                                 with ui.column().classes('w-full'):
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Tension:').classes('text-sm')
#                                         cf_bot_tension_lbl = ui.label('-').classes('font-mono')
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Bending:').classes('text-sm')
#                                         cf_bot_bending_lbl = ui.label('-').classes('font-mono')
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Pressure:').classes('text-sm')
#                                         cf_bot_pressure_lbl = ui.label('-').classes('font-mono')
                            
#                             with ui.card().classes('w-full'):
#                                 ui.label('Results').classes('font-semibold mb-2')
#                                 cf_bot_rl_lbl = ui.label('-').classes('text-3xl font-bold text-green-600')
#                                 ui.label('years remaining life').classes('text-sm text-gray-500')
                                
#                                 ui.separator().classes('my-1')
                                
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('Safety Factor:').classes('text-sm')
#                                     cf_bot_sf_lbl = ui.label('-').classes('font-mono')
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('Max Stress:').classes('text-sm')
#                                     cf_bot_stress_lbl = ui.label('-').classes('font-mono')
                        
#                         # Chart column
#                         with ui.column().classes(f'{CHART_COLUMN_CLASS} flex'):
#                             cf_bot_chart_container = ui.card().classes('w-full h-full flex-1')
                    
#                     # Window details row
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} mt-6'):
#                         # Spacer
#                         spacer = ui.element('div').classes('shrink-0')
#                         spacer.style(f'width: {RESULTS_COLUMN_WIDTH}')
                        
#                         # Window details
#                         with ui.column().classes(CHART_COLUMN_CLASS):
#                             cf_bot_window_details = ui.card().classes('w-full')
#                             cf_bot_window_details.style('display: none')
#                             with cf_bot_window_details:
#                                 cf_bot_window_container = ui.column().classes('gap-3')
                
#                 analysis_ui_refs['cf_bottom'] = {
#                     'chart_container': cf_bot_chart_container,
#                     'rl_lbl': cf_bot_rl_lbl,
#                     'sf_lbl': cf_bot_sf_lbl,
#                     'stress_lbl': cf_bot_stress_lbl,
#                     'tension_lbl': cf_bot_tension_lbl,
#                     'bending_lbl': cf_bot_bending_lbl,
#                     'pressure_lbl': cf_bot_pressure_lbl,
#                     'window_details': cf_bot_window_details,
#                     'window_container': cf_bot_window_container
#                 }

            
#             # ---------- CF TOP TAB ----------
#             with ui.tab_panel(tab_cf_top).style('padding: 16px 0'):
#                 with ui.element('div').classes(CONTAINER_CLASS):
#                     # Analysis-specific row
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} items-stretch'):
#                         # Results cards column - FIXED WIDTH
#                         results_column = ui.column().classes(f'shrink-0 {COLUMN_GAP_X}')
#                         results_column.style(f'width: {RESULTS_COLUMN_WIDTH}') 
#                         with results_column:
#                             with ui.card().classes('w-full'):
#                                 ui.label('CF Top Analysis').classes('font-semibold mb-2')
#                                 ui.label('von Mises Top Loads').classes('text-xs text-gray-500 mb-2')
#                                 with ui.column().classes('w-full'):
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Tension:').classes('text-sm')
#                                         cf_top_tension_lbl = ui.label('-').classes('font-mono')
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Bending:').classes('text-sm')
#                                         cf_top_bending_lbl = ui.label('-').classes('font-mono')
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Pressure:').classes('text-sm')
#                                         cf_top_pressure_lbl = ui.label('-').classes('font-mono')
                            
#                             with ui.card().classes('w-full'):
#                                 ui.label('Results').classes('font-semibold mb-2')
#                                 cf_top_rl_lbl = ui.label('-').classes('text-3xl font-bold text-amber-600')
#                                 ui.label('years remaining life').classes('text-sm text-gray-500')
                                
#                                 ui.separator().classes('my-1')
                                
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('Safety Factor:').classes('text-sm')
#                                     cf_top_sf_lbl = ui.label('-').classes('font-mono')
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('Max Stress:').classes('text-sm')
#                                     cf_top_stress_lbl = ui.label('-').classes('font-mono')
                        
#                         # Chart column
#                         with ui.column().classes(f'{CHART_COLUMN_CLASS} flex'):
#                             cf_top_chart_container = ui.card().classes('w-full h-full flex-1')
                    
#                     # Window details row
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} mt-6'):
#                         # Spacer
#                         spacer = ui.element('div').classes('shrink-0')
#                         spacer.style(f'width: {RESULTS_COLUMN_WIDTH}')
                        
#                         # Window details
#                         with ui.column().classes(CHART_COLUMN_CLASS):
#                             cf_top_window_details = ui.card().classes('w-full')
#                             cf_top_window_details.style('display: none')
#                             with cf_top_window_details:
#                                 cf_top_window_container = ui.column().classes('gap-3')
                
#                 analysis_ui_refs['cf_top'] = {
#                     'chart_container': cf_top_chart_container,
#                     'rl_lbl': cf_top_rl_lbl,
#                     'sf_lbl': cf_top_sf_lbl,
#                     'stress_lbl': cf_top_stress_lbl,
#                     'tension_lbl': cf_top_tension_lbl,
#                     'bending_lbl': cf_top_bending_lbl,
#                     'pressure_lbl': cf_top_pressure_lbl,
#                     'window_details': cf_top_window_details,
#                     'window_container': cf_top_window_container
#                 }

#     def create_chart_if_needed(analysis_type: str):
#         """Create chart when tab is activated."""
#         print(f"DEBUG: create_chart_if_needed called for {analysis_type}")
        
#         if chart_instances[analysis_type] is not None:
#             print(f"DEBUG: Chart already exists for {analysis_type}")
#             return
        
#         refs = analysis_ui_refs[analysis_type]
#         container = refs.get('chart_container')
#         if not container:
#             print(f"ERROR: No container for {analysis_type}")
#             return
        

#         # Get data if available
#         x_data = []
#         y_data = []
#         sensitivity_y_data = []  # For sensitivity series
#         has_sensitivity = False
        
#         if analysis_type in window_results_storage and window_results_storage[analysis_type]:
#             windows = window_results_storage[analysis_type]
#             x_data = [f"{w['position_mm']:.1f}" for w in windows]
#             y_data = [w['remaining_life'] for w in windows]
            
#             # Check for sensitivity data (for CF analyses)
#             if analysis_type in ['cf_bottom', 'cf_top']:
#                 for window in windows:
#                     if window.get('sensitivity'):
#                         sens = window['sensitivity']
#                         # Check if it's a dataclass or dict
#                         if hasattr(sens, 'critical_remaining_life'):  # It's a dataclass
#                             sensitivity_y_data.append(sens.critical_remaining_life)
#                             has_sensitivity = True
#                         elif isinstance(sens, dict) and 'critical_remaining_life' in sens:  # It's a dict
#                             sensitivity_y_data.append(sens['critical_remaining_life'])
#                             has_sensitivity = True
#                         else:
#                             sensitivity_y_data.append(window['remaining_life'])
#                     else:
#                         # If no sensitivity for this window, use base value
#                         sensitivity_y_data.append(window['remaining_life'])
        
#         # Chart configs
#         chart_configs = {
#             'collapse': {'color': '#3b82f6', 'name': 'Collapse Profile'},
#             'burst': {'color': '#ef4444', 'name': 'Burst Profile'},
#             'cf_bottom': {'color': '#10b981', 'name': 'CF Bottom Profile'},
#             'cf_top': {'color': '#f59e0b', 'name': 'CF Top Profile'}
#         }
        
#         config = chart_configs[analysis_type]
        
#         # Create chart in container
#         with container:
#             container.clear()
#             ui.label(config['name']).classes('font-semibold mb-2')
            
#             # Build chart options
#             chart_options = {
#                 'tooltip': {'trigger': 'axis'},
#                 'grid': {'left': 60, 'right': 30, 'top': 60, 'bottom': 60},
#                 'xAxis': {
#                     'type': 'category',
#                     'name': 'Longitudinal Distance (mm)',
#                     'nameLocation': 'middle',
#                     'nameGap': 35,
#                     'data': x_data
#                 },
#                 'yAxis': {
#                     'type': 'value',
#                     'name': 'Remaining Life (years)',
#                     'nameLocation': 'middle',
#                     'nameGap': 40
#                 },
#                 'series': [{
#                     'name': config['name'],
#                     'type': 'line',
#                     'data': y_data,
#                     'itemStyle': {'color': config['color']},
#                     'lineStyle': {'width': 2},
#                     'areaStyle': {'opacity': 0.1}
#                 }]
#             }
            
#             # Add sensitivity series if available
#             if sensitivity_y_data and has_sensitivity:
#                 chart_options['series'].append({
#                     'name': 'Sensitivity (Max RL)',
#                     'type': 'line',
#                     'data': sensitivity_y_data,
#                     'lineStyle': {
#                         'width': 2,
#                         'type': 'dashed',
#                         'color': '#ff6b6b'
#                     },
#                     'itemStyle': {'color': '#ff6b6b'},
#                     'symbol': 'diamond',
#                     'symbolSize': 4
#                 })
                
#                 # Add legend
#                 chart_options['legend'] = {
#                     'data': [config['name'], 'Sensitivity (Max RL)'],
#                     'top': 10
#                 }
                
#                 print(f"DEBUG: Added sensitivity series with {len(sensitivity_y_data)} points")
#                 print(f"  Base RL range: {min(y_data):.1f} - {max(y_data):.1f}")
#                 print(f"  Sens RL range: {min(sensitivity_y_data):.1f} - {max(sensitivity_y_data):.1f}")
            
#             chart = ui.echart(chart_options).classes('w-full h-full')
            
#             # Store instance
#             chart_instances[analysis_type] = chart
#             refs['chart'] = chart
            
#             # Set up click handler
#             def make_click_handler(a_type):
#                 return lambda e: _handle_chart_click(a_type, e.args if hasattr(e, 'args') else e)
            
#             chart.on('series_click', make_click_handler(analysis_type))
            
#             # Set up actual click events after chart is ready
#             def setup_events():
#                 setup_chart_click_events(chart, analysis_type)
            
#             ui.timer(0.5, setup_events, once=True)
            

#     def on_tab_change():
#         """Create chart when tab becomes visible."""
#         current = tabs.value
#         print(f"DEBUG: Tab changed to {current}")
        
#         # Compare to string values, not tab objects
#         if current == 'Collapse':
#             print("DEBUG: Activating Collapse tab")
#             create_chart_if_needed('collapse')
#         elif current == 'Burst':
#             print("DEBUG: Activating Burst tab")
#             create_chart_if_needed('burst')
#         elif current == 'CF Bottom':
#             print("DEBUG: Activating CF Bottom tab")
#             create_chart_if_needed('cf_bottom')
#         elif current == 'CF Top':
#             print("DEBUG: Activating CF Top tab")
#             create_chart_if_needed('cf_top')
#         elif current == 'Overview':
#             print("DEBUG: Overview tab selected")
#         else:
#             print(f"DEBUG: Unknown tab value: {current}")

#     # Register the handler
#     tabs.on('update:model-value', on_tab_change)
    
#     def _update_individual_charts(out: Dict[str, Any]) -> None:
#         """Update charts if they exist, and always update labels."""
        
#         run_analyses = _last_run_analyses.get('analyses', {})
#         if not run_analyses:
#             run_analyses = {'collapse': True, 'burst': True, 'cf_bottom': True, 'cf_top': True}
        
#         # Update each analysis type
#         for analysis_type in ['collapse', 'burst', 'cf_bottom', 'cf_top']:
#             if not run_analyses.get(analysis_type, False):
#                 continue
                
#             refs = analysis_ui_refs.get(analysis_type, {})
#             if not refs:
#                 continue
                
#             # Update chart if it exists
#             if chart_instances[analysis_type] and analysis_type in window_results_storage:
#                 windows = window_results_storage[analysis_type]
#                 if windows:
#                     x_data = [f"{w['position_mm']:.1f}" for w in windows]
#                     y_data = [w['remaining_life'] for w in windows]
                    
#                     chart = chart_instances[analysis_type]
#                     chart.options['xAxis']['data'] = x_data
#                     chart.options['series'][0]['data'] = y_data
#                     chart.update()
            
#             # Update labels
#             if analysis_type in window_results_storage and window_results_storage[analysis_type]:
#                 windows = window_results_storage[analysis_type]
#                 if windows:
#                     min_rl = min(w['remaining_life'] for w in windows)
#                     critical = next(w for w in windows if w['remaining_life'] == min_rl)
                    
#                     # Update labels based on analysis type
#                     if analysis_type == 'collapse':
#                         if 'rl_lbl' in refs and refs['rl_lbl']:
#                             refs['rl_lbl'].set_text(f"{critical['remaining_life']:.1f}")
#                         if 'sf_lbl' in refs and refs['sf_lbl']:
#                             refs['sf_lbl'].set_text(f"{critical.get('safety_factor', 0):.3f}")
#                         if 'mawpr_lbl' in refs and refs['mawpr_lbl']:
#                             refs['mawpr_lbl'].set_text(f"{critical.get('mawpr_psi', 0):.1f} psi")
                    
#                     elif analysis_type == 'burst':
#                         if 'rl_lbl' in refs and refs['rl_lbl']:
#                             refs['rl_lbl'].set_text(f"{critical['remaining_life']:.1f}")
#                         if 'rsf_lbl' in refs and refs['rsf_lbl']:
#                             refs['rsf_lbl'].set_text(f"{critical.get('rsf_min', 0):.3f}")
#                         if 'rsfa_limit_lbl' in refs and refs['rsfa_limit_lbl']:
#                             refs['rsfa_limit_lbl'].set_text(f"{critical.get('rsfa_limit', 0):.3f}")
#                         if 'mawp_lbl' in refs and refs['mawp_lbl']:
#                             refs['mawp_lbl'].set_text(f"{critical.get('mawp_psi', 0):.1f} psi")
                    
#                     elif analysis_type == 'cf_bottom':
#                         if 'rl_lbl' in refs and refs['rl_lbl']:
#                             refs['rl_lbl'].set_text(f"{critical['remaining_life']:.1f}")
#                         if 'sf_lbl' in refs and refs['sf_lbl']:
#                             refs['sf_lbl'].set_text(f"{critical.get('safety_factor', 0):.3f}")
#                         if 'stress_lbl' in refs and refs['stress_lbl']:
#                             refs['stress_lbl'].set_text(f"{critical.get('max_stress_mpa', 0):.1f} MPa")
#                         if 'tension_lbl' in refs and refs['tension_lbl']:
#                             refs['tension_lbl'].set_text(f"{inputs.von_mises_bottom_tension_kips:.1f} kips")
#                         if 'bending_lbl' in refs and refs['bending_lbl']:
#                             refs['bending_lbl'].set_text(f"{inputs.von_mises_bottom_bending_ft_kips:.1f} ft-kips")
#                         if 'pressure_lbl' in refs and refs['pressure_lbl']:
#                             refs['pressure_lbl'].set_text(f"{inputs.von_mises_bottom_pressure_psi:.1f} psi")

#                     elif analysis_type == 'cf_top':
#                         if 'rl_lbl' in refs and refs['rl_lbl']:
#                             refs['rl_lbl'].set_text(f"{critical['remaining_life']:.1f}")
#                         if 'sf_lbl' in refs and refs['sf_lbl']:
#                             refs['sf_lbl'].set_text(f"{critical.get('safety_factor', 0):.3f}")
#                         if 'stress_lbl' in refs and refs['stress_lbl']:
#                             refs['stress_lbl'].set_text(f"{critical.get('max_stress_mpa', 0):.1f} MPa")
#                         if 'tension_lbl' in refs and refs['tension_lbl']:
#                             refs['tension_lbl'].set_text(f"{inputs.von_mises_top_tension_kips:.1f} kips")
#                         if 'bending_lbl' in refs and refs['bending_lbl']:
#                             refs['bending_lbl'].set_text(f"{inputs.von_mises_top_bending_ft_kips:.1f} ft-kips")
#                         if 'pressure_lbl' in refs and refs['pressure_lbl']:
#                             refs['pressure_lbl'].set_text(f"{inputs.von_mises_top_pressure_psi:.1f} psi")
    
#     # Helper functions
#     def save_current_inputs():
#         """Save current inputs to session."""
#         data = {k: w.value for k, w in values.items()}
#         data.update(hidden_values)
#         data['analysis_mode'] = 'global' if mode_switch.value else 'local'
#         data['run_cf_sensitivity'] = cf_sensitivity_checkbox.value
#         data['run_collapse'] = analysis_toggles['collapse'].value
#         data['run_burst'] = analysis_toggles['burst'].value
#         data['run_cf_bottom'] = analysis_toggles['cf_bottom'].value
#         data['run_cf_top'] = analysis_toggles['cf_top'].value
        
#         # Ensure start_column is set from the appropriate field based on mode
#         if mode_switch.value and 'global_start_col_points' in values:
#             # In global mode, also save global_start_col_points as start_column
#             data['start_column'] = values['global_start_col_points'].value
#         elif 'start_column' in values:
#             # In local mode, use the start_column field
#             data['start_column'] = values['start_column'].value
            
#         # Add configuration metadata
#         config_metadata = get_configuration_metadata(preset_state, values)
#         data.update(config_metadata)
            
#         # Update session
#         ctx.session_service.update_inputs(session_id, data)

#         # # If from batch, sync back
#         # if is_from_batch and batch_info and inputs_calculated:
#         #     sync_to_batch(data)

#         ScreenState.last_saved_values = {k: w.value for k, w in values.items()}
#         ScreenState.is_dirty = False
#         # Clear browser dirty flag
#         ui.run_javascript('window.markClean && window.markClean();')
#         status_lbl.set_text('Inputs saved')
    
#     def sync_to_batch(data):
#         """Sync current inputs back to batch item."""
#         if not is_from_batch or not batch_info:
#             return
        
#         # Create or update preset for this batch item
#         preset_name = f"calc_{session['source_batch_item_id'][:8]}"
#         ctx.batch_service.save_preset(
#             batch_info['batch_session_id'],
#             preset_name,
#             data
#         )
#         ctx.batch_service.update_item_preset(
#             batch_info['batch_session_id'],
#             session['source_batch_item_id'],
#             preset_name
#         )
        
#     # def mark_dirty(*_):
#     #     """Mark form as dirty when inputs change."""
#     #     nonlocal inputs_calculated

#     #     _recompute_derived_inputs()
#     #     _toggle_window_cards()
#     #     status_lbl.set_text('Inputs modified - Calculate to update')
        
#     #     inputs_calculated = False

#     #     # Auto-save inputs after a short delay
#     #     if hasattr(mark_dirty, 'timer'):
#     #         mark_dirty.timer.cancel()
        
#     #     async def delayed_save():
#     #         await asyncio.sleep(2)
#     #         save_current_inputs()
        
#     #     mark_dirty.timer = asyncio.create_task(delayed_save())

#     # def mark_dirty(*_):
#     #     """Mark form as dirty when inputs change."""
#     #     nonlocal inputs_calculated
        
#     #     # CHECK THE FLAG - don't mark dirty during auto-population
#     #     if PopulateState.auto_populating:
#     #         return
        
#     #     _recompute_derived_inputs()
#     #     _toggle_window_cards()
        
#     #     # Update configuration status display
#     #     config_metadata = get_configuration_metadata(preset_state, values)
#     #     if config_metadata['config_display']:
#     #         preset_status.set_text(f'OK Using: {config_metadata["config_display"]}')
        
#     #     status_lbl.set_text('Inputs modified - Calculate to update')
#     #     inputs_calculated = False
        
#     #     # Auto-save after delay
#     #     if hasattr(mark_dirty, 'timer'):
#     #         mark_dirty.timer.cancel()
        
#     #     async def delayed_save():
#     #         await asyncio.sleep(2)
#     #         save_current_inputs()
        
#     #     mark_dirty.timer = asyncio.create_task(delayed_save())

#     def mark_dirty(*_):
#         """Mark form as dirty when inputs change."""
#         nonlocal inputs_calculated
        
#         # Skip during auto-population
#         if ScreenState.is_auto_populating:
#             return
        
#         _recompute_derived_inputs()
#         _toggle_window_cards()
        
#         # Check if actually dirty
#         current_values = {k: w.value for k, w in values.items()}
#         if current_values == ScreenState.last_saved_values:
#             return  # No actual change
        
#         ScreenState.is_dirty = True
#         inputs_calculated = False
        
#         # Update browser dirty flag
#         ui.run_javascript('window.markDirty && window.markDirty();')
        
#         # Update configuration status display
#         config_metadata = get_configuration_metadata(preset_state, values)
#         if config_metadata['config_display']:
#             preset_status.set_text(f'OK Using: {config_metadata["config_display"]}')
        
#         status_lbl.set_text('Modified - saving in 2s...')
        
#         # Cancel previous save timer
#         if ScreenState.save_timer:
#             ScreenState.save_timer.cancel()
        
#         # Debounced save
#         async def delayed_save():
#             await asyncio.sleep(2)
#             save_current_inputs()
#             ScreenState.is_dirty = False
#             status_lbl.set_text('All changes saved')
#             ui.run_javascript('window.markClean && window.markClean();')
        
#         ScreenState.save_timer = asyncio.create_task(delayed_save())
    
#     async def on_calculate_async():
#         nonlocal inputs_calculated

#         if not current_grid:
#             ui.notify('No grid data available', type='error')
#             return
        
#         # Gather inputs (keep all this)
        

#         data = {k: w.value for k, w in values.items()}
#         data.update(hidden_values)
#         data['analysis_mode'] = 'global' if mode_switch.value else 'local'
#         data['run_cf_sensitivity'] = cf_sensitivity_checkbox.value
#         data['run_collapse'] = analysis_toggles['collapse'].value
#         data['run_burst'] = analysis_toggles['burst'].value
#         data['run_cf_bottom'] = analysis_toggles['cf_bottom'].value
#         data['run_cf_top'] = analysis_toggles['cf_top'].value

#         c_auto = _derive_c_mm(
#             current_grid,
#             float(values['external_diameter_in'].value or 0.0),
#             float(values['internal_diameter_in'].value or 0.0),
#             float(values['nominal_wall_in'].value or 0.0)
#         )
        
#         # Add it to the inputs
#         data['c_auto'] = c_auto

#         run_analyses = {
#             'collapse': analysis_toggles['collapse'].value,
#             'burst': analysis_toggles['burst'].value,
#             'cf_bottom': analysis_toggles['cf_bottom'].value,
#             'cf_top': analysis_toggles['cf_top'].value,
#         }
        
#         _last_run_analyses['analyses'] = run_analyses
        
#         # Update UI
#         status_lbl.set_text('Calculating…')
#         calc_btn.disable()
#         pb.set_value(0.02)
        
#         # Progress handling
#         def _progress(frac: float, label: str = '') -> None:
#             try:
#                 prog_q.put_nowait((max(0.0, min(1.0, float(frac))), label or ''))
#             except Exception:
#                 pass
        
#         # Progress monitor (keep this)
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
#             # CALL SERVICE - it does everything
#             analysis_id, out = await asyncio.to_thread(
#                 ctx.analysis_service.run_analysis,
#                 analysis_type='corrosion_lml',
#                 session_id=session_id,
#                 dataset_id=session['dataset_id'],
#                 inputs=data,
#                 grid_data=current_grid,
#                 progress_callback=_progress,
#                 run_analyses=run_analyses,
#                 batch_item_id=session.get('source_batch_item_id') 
#             )

#             calc_screen.last_analysis_id = analysis_id

#         finally:
#             drain_task.cancel()
        
#         pb.set_value(1.0)
        
#         # Display results
#         push_results(out)
#         _update_lml_table_and_chart(out)
        
#         # Store window results
#         if 'windows' in out:
#             window_results_storage.clear()
#             for analysis_type in ['collapse', 'burst', 'cf_bottom', 'cf_top']:
#                 if analysis_type in out['windows']:
#                     window_results_storage[analysis_type] = out['windows'][analysis_type]
        
#         _update_individual_charts(out)
        
#         # Show tabs
#         tabs_container.visible = True
#         tab_refs['overview'].visible = True
#         # for key, toggle in analysis_toggles.items():
#         #     if toggle.value:
#         #         tab_refs[key].visible = True
#         for key, toggle in analysis_toggles.items():
#             tab_refs[key].visible = toggle.value 
        
#         calc_screen.last_output = out
        
#         # Done!
#         status_lbl.set_text('Up to date')
#         if hasattr(calc_screen, 'update_status'):
#             calc_screen.update_status()
#         calc_btn.enable()
#         inputs_calculated = True
#         ui.notify('Calculation complete', type='positive')
#         ScreenState.is_dirty = False
#         ui.run_javascript('window.markClean && window.markClean();')
#         # if is_from_batch and batch_info and out:
#         #     ctx.batch_service.update_batch_item_results(
#         #         session['source_batch_item_id'], 
#         #         out
#         #     )
#         #     print(f"DEBUG: Updated batch item {session['source_batch_item_id']} with new results")

#     def _derive_c_mm(grid: list[list[float]] | None,
#                     ext_in: float, int_in: float, t_nom_in: float,
#                     default_bins: int = 64) -> float:
#         """Arc length per circumferential bin at the inner wall."""
#         if (int_in or 0) > 0:
#             d_in_mm = float(int_in) * MM_PER_IN
#         else:
#             d_in_mm = max(0.0, (float(ext_in) - 2.0 * float(t_nom_in)) * MM_PER_IN)

#         if grid and len(grid) and len(grid[0]):
#             n_rows, n_cols = len(grid), len(grid[0])
#             N = min(n_rows, n_cols)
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

#     # ---------- layout (two columns) ----------
#     # with ui.element('div').classes('w-full max-w-[1920px] mx-auto'):
#     with ui.element('div').classes(CONTAINER_CLASS):
#         # with ui.row().classes('w-full gap-6 px-3 mt-2 items-start flex-wrap'):
#         with ui.row().classes(f'w-full {COLUMN_GAP_X} items-start'):
            
#             # COL 1: INPUTS
#             # with ui.column().classes('basis-[560px] shrink-0 max-w-full gap-3'):
#             # COL 1: INPUTS (fixed width)
#             input_column = ui.column().classes('w-[35%] shrink-0 gap-3')
#             with input_column:
#                 preset_state = {
#                     'selected_model': None,
#                     'selected_pipe_type': None,
#                     'selected_joint_type': 'Slick'
#                 }

#                 # CARD 0 - Presets (NEW)
#                 with ui.card().classes('w-full'):
#                     ui.label('Configuration Presets').classes('card-title mb-2')
#                     # ui.label('Select manufacturer and configuration to auto-populate fields').classes('text-xs text-gray-500 mb-3')
                    
#                     with ui.row().classes('gap-3 w-full items-end'):
#                         # Manufacturer/Model selection
#                         model_select = ui.select(
#                             get_manufacturers(),
#                             label='Riser Model',
#                             value=None,
#                             clearable=True,
#                             on_change=lambda e: on_model_change(e.value)
#                         ).props('outlined dense').classes('flex-1')
#                         model_select.tooltip('Select manufacturer model to load presets')
                        
#                         # Pipe type selection (hidden initially)
#                         pipe_type_select = ui.select(
#                             get_pipe_types(),
#                             label='Pipe Configuration',
#                             value=None,
#                             clearable=True,
#                             on_change=lambda e: on_pipe_type_change(e.value)
#                         ).props('outlined dense').classes('flex-1')
#                         pipe_type_select.visible = False
                        
#                         # Joint type container (will be populated dynamically)
#                         joint_container = ui.element('div').classes('flex-1')
                        
#                     # Status indicator
#                     preset_status = ui.label('').classes('text-sm text-gray-600 italic mt-2')
                    
#                     # Store references for joint selector
#                     joint_select_ref = {'widget': None}

#                     # Helper functions for presets
#                     def setup_joint_selector():
#                         """Setup the joint type selector for Main Tube."""
#                         joint_container.clear()
                        
#                         if preset_state['selected_pipe_type'] and requires_joint_selection(preset_state['selected_pipe_type']):
#                             with joint_container:
#                                 joint_select = ui.select(
#                                     get_joint_types(),
#                                     label='Joint Type',
#                                     value=preset_state['selected_joint_type'],
#                                     on_change=lambda e: on_joint_type_change(e.value)
#                                 ).props('outlined dense').classes('w-full')
#                                 joint_select_ref['widget'] = joint_select
                    
#                     def on_model_change(model):
#                         """Handle manufacturer model selection."""
#                         preset_state['selected_model'] = model
                        
#                         if not model:
#                             pipe_type_select.visible = False
#                             preset_status.set_text('')
#                             joint_container.clear()
#                             return
                        
#                         # Check if manufacturer has presets
#                         if not has_presets(model):
#                             preset_status.set_text(f'{model} presets not configured yet')
#                             pipe_type_select.visible = False
#                             return
                        
#                         # Show and update pipe type selector
#                         available_types = get_pipe_types(model)
#                         pipe_type_select.set_options(available_types)
#                         pipe_type_select.set_value(None)
#                         pipe_type_select.visible = True
#                         preset_status.set_text('')  # Clear status when changing model
                    
#                     def on_pipe_type_change(pipe_type):
#                         """Handle pipe type selection - auto-populate fields."""
#                         preset_state['selected_pipe_type'] = pipe_type
                        
#                         if not pipe_type:
#                             joint_container.clear()
#                             return

#                         if ScreenState.is_auto_populating:
#                             return
        
#                         if requires_joint_selection(pipe_type):
#                             # For Main Tube, setup joint selector and auto-populate with default Slick
#                             setup_joint_selector()
#                             # Automatically populate with Slick as default
#                             preset_state['selected_joint_type'] = 'Slick'
#                             auto_populate_fields()
#                         else:
#                             # For other pipe types, clear joint and auto-populate immediately
#                             joint_container.clear()
#                             preset_state['selected_joint_type'] = None
#                             auto_populate_fields()
                    
#                     def on_joint_type_change(joint_type):
#                         """Handle joint type selection."""
#                         preset_state['selected_joint_type'] = joint_type
#                         auto_populate_fields()
                    
#                     def auto_populate_fields():
#                         """Populate all fields from selected preset."""
#                         if not preset_state['selected_model'] or not preset_state['selected_pipe_type']:
#                             return
                        
#                         joint_type = preset_state.get('selected_joint_type') if requires_joint_selection(preset_state['selected_pipe_type']) else None
#                         preset_values = get_preset(preset_state['selected_model'], preset_state['selected_pipe_type'], joint_type)
                        
#                         if not preset_values:
#                             preset_status.set_text(f'No preset for {preset_state["selected_model"]} - {preset_state["selected_pipe_type"]}')
#                             return
                        
#                         # SET FLAG TO TRUE BEFORE POPULATING
#                         ScreenState.is_auto_populating = True
                        
#                         try:
#                             # Apply values to all input fields
#                             applied_count = 0
#                             for key, value in preset_values.items():
#                                 if key in values:
#                                     widget = values[key]
#                                     if hasattr(widget, 'set_value'):
#                                         widget.set_value(value)
#                                     elif hasattr(widget, 'value'):
#                                         widget.value = value
#                                     applied_count += 1
                            
#                             # Update pipe_type dropdown
#                             if 'pipe_type' in values and preset_state['selected_pipe_type']:
#                                 values['pipe_type'].set_value(preset_state['selected_pipe_type'])
                            
#                             # Ensure start_column has default
#                             if 'start_column' not in preset_values and 'start_column' in values:
#                                 values['start_column'].value = 10
                        
#                         finally:
#                             # ALWAYS SET FLAG BACK TO FALSE (even if error occurs)
#                             ScreenState.is_auto_populating = False
                        
#                         # Update status - fresh preset, not modified
#                         config_desc = f"{preset_state['selected_model']} - {preset_state['selected_pipe_type']}"
#                         if joint_type:
#                             config_desc += f" ({joint_type})"
#                         preset_status.set_text(f'OK Loaded: {config_desc}')
                        
#                         # Flash effect
#                         ui.run_javascript('''
#                             document.querySelectorAll('.blue-input').forEach(el => {
#                                 el.style.transition = 'background-color 0.3s';
#                                 el.style.backgroundColor = '#e0f2fe';
#                                 setTimeout(() => {
#                                     el.style.backgroundColor = '';
#                                 }, 500);
#                             });
#                         ''')
                        
#                         # Save the fresh preset state
#                         save_current_inputs()

#                 # CARD 1 - Pipe Geometry
#                 with ui.card().classes('w-full'):
#                     ui.label('Pipe Geometry').classes('card-title')
#                     with ui.grid(columns=3).classes('gap-2 w-full'):
#                         # values['pipe_type'] = ui.select(
#                         #     options=['Main Tube', 'Choke/Kill Line', 'Booster Line'],
#                         #     value=inputs.pipe_type, label='Pipe Type'
#                         # ).classes(BLUE)
#                         values['pipe_type'] = ui.select(
#                             options=['Main Tube', 'Choke/Kill Line', 'Booster Line'],
#                             value=inputs.pipe_type, 
#                             label='Pipe Type',
#                             on_change=lambda e: on_manual_pipe_type_change(e.value)
#                         ).classes(BLUE)
                        

#                         values['external_diameter_in'] = ui.number(
#                             value=inputs.external_diameter_in, min=0, step=0.001, 
#                             label='External Diameter (in)'
#                         ).classes(BLUE)
                        
#                         values['internal_diameter_in'] = ui.number(
#                             value=inputs.internal_diameter_in, min=0, step=0.001, 
#                             label='Internal Diameter (in)'
#                         ).classes(BLUE)
                        
#                         values['nominal_wall_in'] = ui.number(
#                             value=inputs.nominal_wall_in, min=0, step=0.001, 
#                             label='Nominal Wall Thickness (in)'
#                         ).classes(BLUE)

#                         # Calculated values (read-only)
#                         values['min_req_wt_mm'] = ui.number(
#                             value=0.0, min=0, label='Min Required WT (mm)'
#                         ).props('readonly').classes('gray-input')
                        
#                         values['reference_wall_thickness_mm'] = ui.number(
#                             value=_round3(inputs.nominal_wall_in * MM_PER_IN), min=0,
#                             label='Reference WT (mm)'
#                         ).props('readonly').classes('gray-input')

#                 # CARD 2 - Material & Corrosion
#                 with ui.card().classes('w-full'):
#                     ui.label('Material Properties').classes('card-title')
#                     with ui.grid(columns=3).classes('gap-2 w-full'):
#                         values['yield_capacity_psi'] = ui.number(
#                             value=inputs.yield_capacity_psi, min=0, step=0.001,
#                             label='Yield Capacity (psi)'
#                         ).classes(BLUE)
                        
#                         values['allowable_stress_psi'] = ui.number(
#                             value=inputs.allowable_stress_psi, min=0, step=0.001,
#                             label='Allowable Stress (psi)'
#                         ).classes(BLUE)
                        
#                         values['weld_efficiency_ec'] = ui.number(
#                             value=inputs.weld_efficiency_ec, min=0, max=1, step=0.001,
#                             label='Weld Efficiency Ec'
#                         ).classes(BLUE)
                        
#                         values['corrosion_rate_lml_mm_per_yr'] = ui.number(
#                             value=inputs.corrosion_rate_lml_mm_per_yr, min=0, step=0.001,
#                             label='Corrosion Rate LML (mm/yr)'
#                         ).classes(BLUE)
                        
#                         values['corrosion_rate_gml_mm_per_yr'] = ui.number(
#                             value=_round3(inputs.corrosion_rate_lml_mm_per_yr), min=0,
#                             label='Corrosion Rate GML (mm/yr)'
#                         ).props('readonly').classes('gray-input')
                        
#                         values['years_service'] = ui.number(
#                             value=inputs.years_service, min=0, step=0.001, 
#                             label='Years of Service'
#                         ).classes(BLUE)

#                 # CARD 3 - Grid Spacing
#                 with ui.card().classes('w-full'):
#                     ui.label('Grid Spacing').classes('card-title')
#                     with ui.grid(columns=2).classes('gap-2 w-full'):
#                         values['s_mm'] = ui.number(
#                             value=inputs.s_mm, min=0, step=0.001, 
#                             label='s - Axial Spacing (mm)'
#                         ).classes(BLUE)
                        
#                         values['c_factor'] = ui.number(
#                             value=inputs.c_factor, min=0, step=0.001,
#                             label='c - Circumferential (mm)'
#                         ).props('readonly').classes('gray-input')

#                 # CARD 4 - Design Loads
#                 with ui.card().classes('w-full'):
#                     ui.label('Design Loads').classes('card-title')
#                     with ui.grid(columns=3).classes('gap-2 w-full'):        
#                         values['collapse_pressure_psi'] = ui.number(
#                             value=inputs.collapse_pressure_psi, min=0, step=0.001,
#                             label='Collapse Pressure (psi)'
#                         ).classes(BLUE)
                        
#                         values['axial_tension_kips'] = ui.number(
#                             value=inputs.axial_tension_kips, min=0, step=0.001,
#                             label='Axial Tension (kips)'
#                         ).classes(BLUE)
                        
#                         values['bending_my_ft_kips'] = ui.number(
#                             value=inputs.bending_my_ft_kips, min=0, step=0.001,
#                             label='Bending Moment M(y) (ft-kips)'
#                         ).classes(BLUE)
                        
#                         values['rsfa'] = ui.number(
#                             value=inputs.rsfa, min=0, max=10, step=0.001, 
#                             label='RSFa'
#                         ).classes(BLUE)

#                 # CARD 5 - von Mises Table (for Circumferential Flaw)
#                 with ui.card().classes('w-full'):
#                     ui.label('Von Mises Loads (Circumferential Flaw)').classes('card-title')
#                     with ui.grid(columns=4).classes('gap-2 w-full'):
#                         ui.label('').classes('muted text-xs')
#                         ui.label('Tension (kips)').classes('muted text-xs')
#                         ui.label('Bending (ft-kips)').classes('muted text-xs')
#                         ui.label('Pressure (psi)').classes('muted text-xs')

#                         ui.label('Top').classes('muted')
#                         values['von_mises_top_tension_kips'] = ui.number(
#                             value=inputs.von_mises_top_tension_kips, min=0, step=0.001
#                         ).classes(BLUE)
#                         values['von_mises_top_bending_ft_kips'] = ui.number(
#                             value=inputs.von_mises_top_bending_ft_kips, min=0, step=0.001
#                         ).classes(BLUE)
#                         values['von_mises_top_pressure_psi'] = ui.number(
#                             value=inputs.von_mises_top_pressure_psi, min=0, step=0.001
#                         ).classes(BLUE)

#                         ui.label('Bottom').classes('muted')
#                         values['von_mises_bottom_tension_kips'] = ui.number(
#                             value=inputs.von_mises_bottom_tension_kips, min=0, step=0.001
#                         ).classes(BLUE)
#                         values['von_mises_bottom_bending_ft_kips'] = ui.number(
#                             value=inputs.von_mises_bottom_bending_ft_kips, min=0, step=0.001
#                         ).classes(BLUE)
#                         values['von_mises_bottom_pressure_psi'] = ui.number(
#                             value=inputs.von_mises_bottom_pressure_psi, min=0, step=0.001
#                         ).classes(BLUE)

#                 # CARD 6 - Hydrostatics
#                 with ui.card().classes('w-full'):
#                     ui.label('Hydrostatics').classes('card-title')
#                     with ui.grid(columns=3).classes('gap-2 w-full'):
#                         values['top_internal_pressure_psi'] = ui.number(
#                             value=inputs.top_internal_pressure_psi, min=0, step=0.001,
#                             label='Top Internal Pressure (psi)'
#                         ).classes(BLUE)
#                         values['internal_mud_ppg'] = ui.number(
#                             value=inputs.internal_mud_ppg, min=0, step=0.001,
#                             label='Internal Mud (ppg)'
#                         ).classes(BLUE)
#                         values['water_depth_ft'] = ui.number(
#                             value=inputs.water_depth_ft, min=0, step=0.001,
#                             label='Water Depth (ft)'
#                         ).classes(BLUE)
                        
#                         # Calculated hydrostatic pressures
#                         values['bottom_internal_pressure_psi'] = ui.number(
#                             value=0.0, min=0,
#                             label='Bottom Internal Pressure (psi)'
#                         ).props('readonly').classes('gray-input')
                        
#                         values['bottom_external_pressure_psi'] = ui.number(
#                             value=0.0, min=0,
#                             label='Bottom External Pressure (psi)'
#                         ).props('readonly').classes('gray-input')
                        
#                         values['differential_pressure_psi'] = ui.number(
#                             value=0.0, min=0,
#                             label='Differential Pressure (psi)'
#                         ).props('readonly').classes('gray-input')

#                 # CARD 7 - WT Data Analysis Options
#                 local_card = ui.card().classes('w-full')
#                 with local_card:
#                     ui.label('WT Data - Local (LML) Options').classes('card-title')
#                     with ui.grid(columns=4).classes('gap-2 w-full'):
#                         values['axial_lml_col_size'] = ui.number(value=30, min=1, step=1,
#                                                                  label='Axial Column Size').classes(BLUE)
#                         values['collapse_lml_col_size'] = ui.number(value=30, min=1, step=1,
#                                                                     label='Collapse Column Size').classes(BLUE)
#                         values['von_mises_lml_col_size'] = ui.number(value=30, min=1, step=1,
#                                                                      label='von Mises Column Size').classes(BLUE)
#                         values['burst_lml_col_size'] = ui.number(value=30, min=1, step=1,
#                                                                  label='Burst Column Size').classes(BLUE)
#                         values['start_column'] = ui.number(
#                             value=inputs.start_column, min=1, step=1,
#                             label='Start Column'
#                         ).classes(BLUE)
                        
#                 global_card = ui.card().classes('w-full')
#                 with global_card:
#                     ui.label('WT Data - Global Options').classes('card-title')
#                     with ui.grid(columns=3).classes('gap-2 w-full'):
#                         values['global_window_points'] = ui.number(
#                             value=30, min=0, step=1, label='Window Size (pts)'
#                         ).classes(BLUE)
#                         values['global_window_step_points'] = ui.number(
#                             value=15, min=0, step=1, label='Step Size (pts)'
#                         ).classes(BLUE)
#                         values['global_start_col_points'] = ui.number(
#                             value=10, min=0, step=1, label='Start Column (pts)'
#                         ).classes(BLUE)


#             # COL 2: CHART and TABLE (rest remains same)
#             # with ui.column().classes('w-[620px] grow max-w-full gap-3'):
#             chart_column = ui.column().classes('flex-1 min-w-0 gap-3')
#             with chart_column:
#                 with ui.card().classes('w-full'):
#                     ui.label('LML / Global Remaining Life Results').classes('card-title')
#                     chart = ui.echart({
#                         'tooltip': {'trigger': 'axis'},
#                         'legend': {'top': 6, 'left': 'center'},
#                         'grid': {'left': 64, 'right': 24, 'top': 64, 'bottom': 44},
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
#                         'series': [],
#                     }).classes('w-full h-[400px]')
#                     _lml_chart_ref['chart'] = chart
#                     chart.update()
#                 # with ui.card().classes('w-full'):
#                 #     ui.label('Minimum Remaining Life Table').classes('card-title')
#                 #     columns = [
#                 #         {'name': 'mode', 'label': 'Failure Mode', 'field': 'mode', 'align': 'left'},
#                 #         {'name': 'rl', 'label': 'Remaining Life (years)', 'field': 'rl', 'align': 'right'},
#                 #         {'name': 'pos', 'label': 'Position (mm)', 'field': 'pos', 'align': 'right'},
#                 #     ]
#                 #     tbl = ui.table(columns=columns, rows=[]).classes('text-[13px]')
#                 #     _lml_tbl_ref['tbl'] = tbl
#                 with ui.card().classes(''):
#                     ui.label('Minimum Remaining Life Table').classes('card-title mb-3')
                    
#                     columns = [
#                         {
#                             'name': 'mode', 
#                             'label': 'Analysis Type', 
#                             'field': 'mode', 
#                             'align': 'left',
#                             'sortable': True
#                         },
#                         {
#                             'name': 'rl', 
#                             'label': 'Remaining Life (years)', 
#                             'field': 'rl', 
#                             'align': 'center',
#                             'sortable': True
#                         },
#                         {
#                             'name': 'pos', 
#                             'label': 'Position (mm)', 
#                             'field': 'pos', 
#                             'align': 'center',
#                             'sortable': True
#                         },
#                     ]
                    
#                     tbl = ui.table(
#                         columns=columns,
#                         rows=[],
#                         row_key='mode'
#                     ).classes('').style('min-width: 500px; min-height: 180px')
                    
#                     # Style the table
#                     tbl.props('flat dense')
                    
#                     # Add color coding for remaining life values
#                     tbl.add_slot('body-cell-rl', '''
#                         <q-td :props="props">
#                             <div class="text-center">
#                                 <span v-if="props.value !== null && props.value !== undefined" 
#                                     :class="{
#                                         'text-red-600 font-bold': props.value < 20,
#                                         'text-amber-600 font-semibold': props.value >= 20 && props.value < 50,
#                                         'text-green-600': props.value >= 50
#                                     }">
#                                     {{ typeof props.value === 'number' ? props.value.toFixed(1) : props.value }}
#                                 </span>
#                                 <span v-else class="text-gray-400">-</span>
#                             </div>
#                         </q-td>
#                     ''')
                    
#                     # Style position column
#                     tbl.add_slot('body-cell-pos', '''
#                         <q-td :props="props">
#                             <div class="text-center font-mono text-sm">
#                                 <span v-if="props.value !== null && props.value !== undefined">
#                                     {{ typeof props.value === 'number' ? props.value.toFixed(1) : props.value }}
#                                 </span>
#                                 <span v-else class="text-gray-400">-</span>
#                             </div>
#                         </q-td>
#                     ''')
                    
#                     # Style the mode column with colored badges
#                     tbl.add_slot('body-cell-mode', '''
#                         <q-td :props="props">
#                             <q-badge 
#                                 :color="props.value === 'Collapse' ? 'blue' :
#                                         props.value === 'Burst' ? 'red' :
#                                         props.value === 'CF Bottom' ? 'green' :
#                                         props.value === 'CF Top' ? 'amber' : 'grey'"
#                                 class="px-2 py-1">
#                                 {{ props.value }}
#                             </q-badge>
#                         </q-td>
#                     ''')
                    
#                     _lml_tbl_ref['tbl'] = tbl





#     # ---------- helpers (visibility & derived fields) ----------
#     def on_mode_change(e):
#         """Handle mode switch changes."""
#         is_global = mode_switch.value
#         # Sync start column values between modes
#         if is_global and 'start_column' in values and 'global_start_col_points' in values:
#             # Switching to global - copy local start_column to global_start_col_points
#             values['global_start_col_points'].value = values['start_column'].value
#         elif not is_global and 'global_start_col_points' in values and 'start_column' in values:
#             # Switching to local - copy global_start_col_points to start_column
#             values['start_column'].value = values['global_start_col_points'].value
            
#         # Toggle card visibility
#         _toggle_window_cards()
#         # Mark form as dirty
#         mark_dirty()
#     # ---------- UNIVERSAL CLICK HANDLERS ----------
#     def _handle_chart_click(analysis_type: str, event_data):
#         """Universal handler for all chart clicks."""
#         try:
#             print(f"DEBUG: Chart click for {analysis_type}, data: {event_data}")
            
#             if not event_data or not isinstance(event_data, dict):
#                 return
            
#             if 'dataIndex' not in event_data:
#                 return
            
#             window_idx = event_data['dataIndex']
            
#             if analysis_type not in window_results_storage:
#                 # return
#                 if hasattr(calc_screen, 'last_analysis_id'):
#                     # Get window storage service
#                     window_storage = ctx.analysis_service.window_storage
                    
#                     # Load this specific window type (20-30ms)
#                     windows = window_storage.load_windows(
#                         calc_screen.last_analysis_id, 
#                         analysis_type
#                     )
                    
#                     # Store in memory for this session
#                     window_results_storage[analysis_type] = windows
            
#             windows = window_results_storage[analysis_type]
#             if window_idx >= len(windows):
#                 return
            
#             window = windows[window_idx]
#             _display_window_details(analysis_type, window)
            
#         except Exception as e:
#             print(f"ERROR in click handler: {e}")
#             import traceback
#             traceback.print_exc()


#     def _display_window_details(analysis_type: str, window: dict):
#         """Universal window details display with elegant design."""
#         try:
#             refs = analysis_ui_refs[analysis_type]
#             if 'window_container' not in refs:
#                 return
                
#             container = refs['window_container']
#             container.clear()
            
#             with container:
#                 # Header with window number, position, and CLOSE BUTTON
#                 with ui.row().classes('items-center justify-between mb-4 w-full'):
#                     # Left side: Window info
#                     with ui.row().classes('items-center gap-4'):
#                         # Window number in colored box
#                         window_num = window.get("window_num", "?")
#                         with ui.element('div').classes('bg-blue-500 text-white px-3 py-1 rounded-lg font-bold'):
#                             ui.label(f'Window {window_num}')
                        
#                         # Position with elegant formatting
#                         position_mm = window.get("position_mm", 0)
#                         ui.label(f'Position: {position_mm:.1f} mm').classes('text-lg font-medium text-gray-700')
                    
#                     # Right side: Close button
#                     def hide_details():
#                         if 'window_details' in refs:
#                             # refs['window_details'].style('display: none')
#                             card = refs['window_details']
#                             card.classes(remove='window-details-entering')
#                             card.classes('window-details-hiding')
#                             # Hide after animation completes
#                             ui.timer(0.3, lambda: card.style('display: none'), once=True)
                    
#                     ui.button(icon='close', on_click=hide_details).props('flat round dense').classes('text-gray-500 hover:text-gray-700')
                
#                 # Create tabs (rest stays the same)
#                 with ui.tabs().classes('w-full') as window_tabs:
#                     grid_tab = ui.tab('Grid', icon='dashboard')
#                     tables_tab = ui.tab('Tables', icon='table_rows')
                
#                 with ui.tab_panels(window_tabs, value=grid_tab).classes('w-full'):
                    
#                     # Grid tab - metrics and grid side by side, centered with adjustable gap
#                     with ui.tab_panel(grid_tab):
#                         with ui.row().classes('w-full justify-center'):
#                             # Adjust gap-12 to change distance between columns (gap-4, gap-8, gap-12, gap-16, etc.)
#                             with ui.row().classes('gap-12').style('max-width: 1400px; width: 100%;'):
#                                 # Left: Metrics (fixed width for square cards)
#                                 with ui.column().style('width: 350px;'):
#                                     metrics = _get_analysis_metrics(analysis_type, window)
#                                     with ui.grid(columns=2).classes('gap-3'):
#                                         for label, value, unit in metrics:
#                                             _create_square_metric_card(label, value, unit)
                                
#                                 # Right: Grid (flexible width)
#                                 with ui.column().classes('flex-1'):
#                                     create_grid_visualization(window)
                    
#                     # Tables tab
#                     with ui.tab_panel(tables_tab):
#                         _add_formatted_tables(analysis_type, window)
            
#             # Show the window details card
#             if 'window_details' in refs:
#                 # refs['window_details'].style('display: block')
#                 card = refs['window_details']
#                 card.classes(remove='window-details-hiding')
#                 card.style('display: block')
#                 card.classes('window-details-card window-details-entering')
#                 ui.timer(0.4, lambda: card.classes(remove='window-details-entering'), once=True)
                
#         except Exception as e:
#             print(f"ERROR in display_window_details: {e}")
#             import traceback
#             traceback.print_exc()
            
#     def _create_square_metric_card(label: str, value: str, unit: str):
#         """Create a square metric card."""
#         with ui.card().classes('p-3').style('width: 120px; height: 120px; display: flex; flex-direction: column; justify-content: center; align-items: center;'):
#             ui.label(label).classes('text-sm text-gray-600 text-center').style('margin: 0 0 -6px 0;')
#             ui.label(value).classes('text-base font-bold text-center').style('margin:0 0 -6px 0;')
#             ui.label(unit).classes('text-sm text-gray-500 text-center').style('margin: 0 0 0 0;')

#     def _add_formatted_tables(analysis_type: str, window: dict):
#         """Add formatted tables with auto-width columns in collapsible containers."""
        
#         def format_number(val):
#             """Format numbers to 3 decimal places."""
#             try:
#                 return f'{float(val):.3f}'
#             except:
#                 return str(val)
        
#         # Determine which tables to show based on analysis type
#         tables_to_show = []
        
#         if analysis_type == 'burst':
#             if window.get('subsection_details'):
#                 tables_to_show.append(('Subsection Details', 'subsection_details'))
#             if window.get('year_summaries'):
#                 tables_to_show.append(('Year Summary', 'year_summaries'))
#         elif analysis_type == 'collapse':
#             if window.get('point_details'):
#                 tables_to_show.append(('Point Details', 'point_details'))
#             if window.get('year_progression'):
#                 tables_to_show.append(('Year Progression', 'year_progression'))
#         elif analysis_type in ['cf_bottom', 'cf_top']:
#             if window.get('year_results'):
#                 tables_to_show.append(('Year Results', 'year_results'))

#             if window.get('sensitivity'):
#                 sens = window['sensitivity']
#                 # Check if it's a dataclass with iterations
#                 if isinstance(sens, dict):
#                     # From Parquet - check if iterations key exists and has data
#                     if 'iterations' in sens and sens['iterations']:
#                         tables_to_show.append(('Sensitivity Analysis', 'sensitivity_iterations'))
#                 elif hasattr(sens, 'iterations'):
#                     # From fresh calc - check if iterations attribute exists and has data
#                     if sens.iterations:
#                         tables_to_show.append(('Sensitivity Analysis', 'sensitivity_iterations'))
        
#         # # Center the tables container
#         # with ui.row().classes('w-full justify-center'):
#         #     with ui.column().classes('gap-4').style('max-width: 1200px; width: 100%;'):
#         #         for title, key in tables_to_show:
#         #             data = window.get(key, [])
#         #             if data:
#         #                 # Collapsible expansion for each table
#         #                 with ui.expansion(title, icon='table_chart').classes('w-full'):
#         #                     _create_auto_width_table(data, format_number)

#         # Center the tables container
#         # with ui.row().classes('w-full justify-center'):
#         #     with ui.column().classes('gap-4').style('max-width: 1200px; width: 100%;'):
#         #         for title, key in tables_to_show:
#         #             if key == 'sensitivity_iterations':
#         #                 # Special handling for sensitivity iterations
#         #                 sens = window.get('sensitivity')
#         #                 if hasattr(sens, 'iterations'):
#         #                     data = sens.iterations
#         #                 else:
#         #                     continue
#         #             else:
#         #                 data = window.get(key, [])
                    
#         #             if data:
#         #                 # Collapsible expansion for each table
#         #                 with ui.expansion(title, icon='table_chart').classes('w-full'):
#         #                     if key == 'sensitivity_iterations':
#         #                         # Special formatting for sensitivity table
#         #                         _create_sensitivity_iterations_table(data)
#         #                     else:
#         #                         _create_auto_width_table(data, format_number)
#         with ui.row().classes('w-full justify-center'):
#             with ui.column().classes('gap-4').style('max-width: 1200px; width: 100%;'):
#                 for title, key in tables_to_show:
#                     if key == 'sensitivity_iterations':
#                         # Special handling for sensitivity iterations
#                         sens = window.get('sensitivity')
#                         if sens:
#                             # Get iterations from either dict or dataclass
#                             if isinstance(sens, dict):
#                                 data = sens.get('iterations', [])
#                             else:
#                                 data = sens.iterations if hasattr(sens, 'iterations') else []
                            
#                             if data:
#                                 with ui.expansion(title, icon='table_chart').classes('w-full'):
#                                     _create_sensitivity_iterations_table(data)
#                     else:
#                         data = window.get(key, [])
#                         if data:
#                             with ui.expansion(title, icon='table_chart').classes('w-full'):
#                                 _create_auto_width_table(data, format_number)

#     # def _create_sensitivity_iterations_table(iterations: list):
#     #     """Create a special table for sensitivity iterations grouped by iteration number."""
#     #     if not iterations:
#     #         return
        
#     #     # Group iterations by iteration number
#     #     from collections import defaultdict
#     #     grouped = defaultdict(list)
#     #     for item in iterations:
#     #         if hasattr(item, 'iteration'):
#     #             grouped[item.iteration].append(item)
        
#     #     # Create container with scroll
#     #     with ui.row().classes('w-full justify-center'):
#     #         with ui.element('div').classes('overflow-auto inline-block').style('max-height: 600px'):
#     #             # Create a summary table first
#     #             with ui.element('div').classes('mb-4'):
#     #                 ui.label('Iteration Summary').classes('font-semibold mb-2')
#     #                 with ui.element('table').classes('table-auto mb-4'):
#     #                     with ui.element('thead'):
#     #                         with ui.element('tr').classes('border-b bg-gray-50'):
#     #                             with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
#     #                                 ui.label('Iteration')
#     #                             with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
#     #                                 ui.label('Loss (mm)')
#     #                             with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
#     #                                 ui.label('Remaining Life')
#     #                             with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
#     #                                 ui.label('Max Stress (MPa)')
#     #                             with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
#     #                                 ui.label('Final SF')
                        
#     #                     with ui.element('tbody'):
#     #                         for iter_num in sorted(grouped.keys()):
#     #                             iter_data = grouped[iter_num]
#     #                             if iter_data:
#     #                                 first = iter_data[0]
#     #                                 last = iter_data[-1]  # Last year data
                                    
#     #                                 with ui.element('tr').classes('border-b hover:bg-gray-50'):
#     #                                     with ui.element('td').classes('px-3 py-2 text-sm'):
#     #                                         ui.label(str(iter_num + 1))
#     #                                     with ui.element('td').classes('px-3 py-2 text-sm'):
#     #                                         ui.label(f"{first.loss_mm:.6f}")
#     #                                     with ui.element('td').classes('px-3 py-2 text-sm font-semibold'):
#     #                                         ui.label(f"{first.remaining_life:.0f}")
#     #                                     # Find max stress across all years for this iteration
#     #                                     max_stress = max((d.maximum_stress for d in iter_data), default=0)
#     #                                     with ui.element('td').classes('px-3 py-2 text-sm'):
#     #                                         ui.label(f"{max_stress:.1f}")
#     #                                     with ui.element('td').classes('px-3 py-2 text-sm'):
#     #                                         ui.label(f"{last.safety_factor:.3f}")
                
#     #             # Detailed year-by-year data (collapsible for each iteration)
#     #             ui.label('Detailed Year-by-Year Results').classes('font-semibold mb-2')
#     #             for iter_num in sorted(grouped.keys()):  # Show first 10 iterations expanded
#     #                 iter_data = grouped[iter_num]
#     #                 if iter_data:
#     #                     loss_mm = iter_data[0].loss_mm if iter_data else 0
#     #                     with ui.expansion(f'Iteration {iter_num + 1} (Loss: {loss_mm:.3f} mm)', 
#     #                                     value=(iter_num < 3)).classes('w-full mb-2'):  # Expand first 3
#     #                         _create_iteration_detail_table(iter_data)


#     def _create_sensitivity_iterations_table(iterations: list):
#         """Create a special table for sensitivity iterations grouped by iteration number."""
#         if not iterations:
#             return
        
#         # Group iterations by iteration number
#         from collections import defaultdict
#         grouped = defaultdict(list)
#         for item in iterations:
#             # Handle both dataclass and dict formats
#             if isinstance(item, dict):
#                 grouped[item['iteration']].append(item)
#             elif hasattr(item, 'iteration'):
#                 grouped[item.iteration].append(item)
        
#         # Create container with scroll
#         with ui.row().classes('w-full justify-center'):
#             with ui.element('div').classes('overflow-auto inline-block').style('max-height: 600px'):
#                 # Create a summary table first
#                 with ui.element('div').classes('mb-4'):
#                     ui.label('Iteration Summary').classes('font-semibold mb-2')
#                     with ui.element('table').classes('table-auto mb-4'):
#                         with ui.element('thead'):
#                             with ui.element('tr').classes('border-b bg-gray-50'):
#                                 with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
#                                     ui.label('Iteration')
#                                 with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
#                                     ui.label('Loss (mm)')
#                                 with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
#                                     ui.label('Remaining Life')
#                                 with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
#                                     ui.label('Max Stress (MPa)')
#                                 with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
#                                     ui.label('Final SF')
                        
#                         with ui.element('tbody'):
#                             for iter_num in sorted(grouped.keys()):
#                                 iter_data = grouped[iter_num]
#                                 if iter_data:
#                                     first = iter_data[0]
#                                     last = iter_data[-1]
                                    
#                                     # Extract values handling both formats
#                                     if isinstance(first, dict):
#                                         loss_mm = first['loss_mm']
#                                         remaining_life = first['remaining_life']
#                                         max_stress = max((d['maximum_stress'] for d in iter_data), default=0)
#                                         final_sf = last['safety_factor']
#                                     else:
#                                         loss_mm = first.loss_mm
#                                         remaining_life = first.remaining_life
#                                         max_stress = max((d.maximum_stress for d in iter_data), default=0)
#                                         final_sf = last.safety_factor
                                    
#                                     with ui.element('tr').classes('border-b hover:bg-gray-50'):
#                                         with ui.element('td').classes('px-3 py-2 text-sm'):
#                                             ui.label(str(iter_num + 1))
#                                         with ui.element('td').classes('px-3 py-2 text-sm'):
#                                             ui.label(f"{loss_mm:.6f}")
#                                         with ui.element('td').classes('px-3 py-2 text-sm font-semibold'):
#                                             ui.label(f"{remaining_life:.0f}")
#                                         with ui.element('td').classes('px-3 py-2 text-sm'):
#                                             ui.label(f"{max_stress:.1f}")
#                                         with ui.element('td').classes('px-3 py-2 text-sm'):
#                                             ui.label(f"{final_sf:.3f}")
                
#                 # Detailed year-by-year data (collapsible for each iteration)
#                 ui.label('Detailed Year-by-Year Results').classes('font-semibold mb-2')
#                 for iter_num in sorted(grouped.keys()):
#                     iter_data = grouped[iter_num]
#                     if iter_data:
#                         # Get loss_mm handling both formats
#                         first = iter_data[0]
#                         if isinstance(first, dict):
#                             loss_mm = first['loss_mm']
#                         else:
#                             loss_mm = first.loss_mm
                        
#                         with ui.expansion(f'Iteration {iter_num + 1} (Loss: {loss_mm:.3f} mm)', 
#                                         value=(iter_num < 3)).classes('w-full mb-2'):
#                             _create_iteration_detail_table(iter_data)

#     def _create_iteration_detail_table(iter_data: list):
#         """Create detailed table for a single iteration."""
#         with ui.element('table').classes('table-auto'):
#             with ui.element('thead'):
#                 with ui.element('tr').classes('border-b bg-gray-50 text-xs'):
#                     headers = ['Year', 'FCAml', 'tc', 'Din_corr', 'Df', 'Groove Length', 
#                             'Rt', 'Ai', 'Aio', 'Lambda', 'Max Stress', 'SF']
#                     for header in headers:
#                         with ui.element('th').classes('px-2 py-1 text-left font-medium'):
#                             ui.label(header)
            
#             with ui.element('tbody'):
#                 for row in iter_data:
#                     # Extract values handling both formats
#                     if isinstance(row, dict):
#                         values = [
#                             str(row['year']),
#                             f"{row['fca_ml']:.3f}",
#                             f"{row['tc']:.3f}",
#                             f"{row['din_corr']:.3f}",
#                             f"{row['df']:.3f}",
#                             f"{row['c_groove_length']:.3f}",
#                             f"{row['rt']:.3f}",
#                             f"{row['ai']:.3f}",
#                             f"{row['aio']:.3f}",
#                             f"{row['lamda_i']:.3f}",
#                             f"{row['maximum_stress']:.1f}",
#                             f"{row['safety_factor']:.3f}"
#                         ]
#                     else:
#                         values = [
#                             str(row.year),
#                             f"{row.fca_ml:.3f}",
#                             f"{row.tc:.3f}",
#                             f"{row.din_corr:.3f}",
#                             f"{row.df:.3f}",
#                             f"{row.c_groove_length:.3f}",
#                             f"{row.rt:.3f}",
#                             f"{row.ai:.3f}",
#                             f"{row.aio:.3f}",
#                             f"{row.lamda_i:.3f}",
#                             f"{row.maximum_stress:.1f}",
#                             f"{row.safety_factor:.3f}"
#                         ]
                    
#                     with ui.element('tr').classes('border-b hover:bg-gray-50 text-xs'):
#                         for value in values:
#                             with ui.element('td').classes('px-2 py-1'):
#                                 ui.label(value)
                                
#     # def _create_iteration_detail_table(iter_data: list):
#     #     """Create detailed table for a single iteration."""
#     #     with ui.element('table').classes('table-auto'):
#     #         with ui.element('thead'):
#     #             with ui.element('tr').classes('border-b bg-gray-50 text-xs'):
#     #                 headers = ['Year', 'FCAml', 'tc', 'Din_corr', 'Df', 'Groove Length', 
#     #                         'Rt', 'Ai', 'Aio', 'Lambda', 'Max Stress', 'SF']
#     #                 for header in headers:
#     #                     with ui.element('th').classes('px-2 py-1 text-left font-medium'):
#     #                         ui.label(header)
            
#     #         with ui.element('tbody'):
#     #             for row in iter_data:
#     #                 with ui.element('tr').classes('border-b hover:bg-gray-50 text-xs'):
#     #                     with ui.element('td').classes('px-2 py-1'):
#     #                         ui.label(str(row.year))
#     #                     with ui.element('td').classes('px-2 py-1'):
#     #                         ui.label(f"{row.fca_ml:.3f}")
#     #                     with ui.element('td').classes('px-2 py-1'):
#     #                         ui.label(f"{row.tc:.3f}")
#     #                     with ui.element('td').classes('px-2 py-1'):
#     #                         ui.label(f"{row.din_corr:.3f}")
#     #                     with ui.element('td').classes('px-2 py-1'):
#     #                         ui.label(f"{row.df:.3f}")
#     #                     with ui.element('td').classes('px-2 py-1'):
#     #                         ui.label(f"{row.c_groove_length:.3f}")
#     #                     with ui.element('td').classes('px-2 py-1'):
#     #                         ui.label(f"{row.rt:.3f}")
#     #                     with ui.element('td').classes('px-2 py-1'):
#     #                         ui.label(f"{row.ai:.3f}")
#     #                     with ui.element('td').classes('px-2 py-1'):
#     #                         ui.label(f"{row.aio:.3f}")
#     #                     with ui.element('td').classes('px-2 py-1'):
#     #                         ui.label(f"{row.lamda_i:.3f}")
#     #                     with ui.element('td').classes('px-2 py-1'):
#     #                         ui.label(f"{row.maximum_stress:.1f}")
#     #                     with ui.element('td').classes('px-2 py-1 font-semibold'):
#     #                         ui.label(f"{row.safety_factor:.3f}")
                        
#     def _create_auto_width_table(data: list, format_func):
#         """Create a table with auto-width columns based on content."""
#         if not data:
#             return
        
#         # Get column headers from first row
#         headers = list(data[0].keys()) if data else []
        
#         # Create centered container for table
#         with ui.row().classes('w-full justify-center'):
#             with ui.element('div').classes('overflow-auto inline-block'):
#                 with ui.element('table').classes('table-auto'):
#                     # Header
#                     with ui.element('thead'):
#                         with ui.element('tr').classes('border-b bg-gray-50'):
#                             for header in headers:
#                                 # Format header nicely (convert snake_case to Title Case)
#                                 formatted_header = header.replace('_', ' ').title()
#                                 with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium text-gray-700'):
#                                     ui.label(formatted_header)
                    
#                     # Body - NO LIMIT on rows
#                     with ui.element('tbody'):
#                         for row in data:
#                             with ui.element('tr').classes('border-b hover:bg-gray-50'):
#                                 for header in headers:
#                                     val = row.get(header, '')
#                                     # Format numbers
#                                     if isinstance(val, (int, float)):
#                                         val = format_func(val)
#                                     with ui.element('td').classes('px-3 py-2 text-sm'):
#                                         ui.label(str(val))

#     def _get_analysis_metrics(analysis_type: str, window: dict) -> list:
#         """Get metrics based on analysis type."""
#         base_metrics = [
#             ('Remaining Life', f'{window.get("remaining_life", 0):.1f}', 'years'),
#             ('Loss', f'{window.get("loss", 0):.3f}', 'mm'),
#             ('Est. Corr. Rate', f'{window.get("estimated_corr_rate", 0):.3f}', 'mm/yr'),
#             ('Reference Thickness', f'{window.get("tr", 0):.3f}', 'mm')
#         ]
        
#         if analysis_type == 'collapse':
#             # Only the single allowable external pressure value
#             specific = [
#                 ('Allowable Ext Pressure', f'{window.get("allowable_collapse_psi", 0):.1f}', 'psi')
#             ]
#         elif analysis_type == 'burst':
#             # Only window-specific lambda (not the other metrics that are in year summaries)
#             specific = [
#                 ('Lambda', f'{window.get("lambda", 0):.3f}', '')
#             ]
#         elif analysis_type in ['cf_bottom', 'cf_top']:
#             # No specific metrics for CF - only base metrics
#             specific = []
#         else:
#             specific = []
        
#         return specific + base_metrics


#     def _create_metric_card(label: str, value: str, unit: str):
#         """Create a metric display card."""
#         with ui.card().classes('p-3'):
#             ui.label(label).classes('text-xs text-gray-500')
#             with ui.row().classes('items-baseline gap-1'):
#                 ui.label(value).classes('text-lg font-semibold')
#                 if unit:
#                     ui.label(unit).classes('text-sm text-gray-500')

#     # def _toggle_window_cards():
#     #     is_global = mode_switch.value
#     #     local_card.visible = not is_global
#     #     global_card.visible = is_global
#     def _toggle_window_cards():
#         """Toggle visibility of Local/Global option cards based on mode."""
#         is_global = mode_switch.value
#         local_card.visible = not is_global
#         global_card.visible = is_global

#     def _recompute_derived_inputs():
#         """Compute derived values that are calculated, not input."""
#         try:
#             # Reference WT = nominal * 25.4
#             ref_wt = round(float(values['nominal_wall_in'].value) * MM_PER_IN, 3)
#             values['reference_wall_thickness_mm'].value = ref_wt

#             # GML mirrors LML
#             values['corrosion_rate_gml_mm_per_yr'].value = round(float(values['corrosion_rate_lml_mm_per_yr'].value), 3)

#             top_internal = float(values['top_internal_pressure_psi'].value or 0.0)
#             mud_ppg = float(values['internal_mud_ppg'].value or 0.0)
#             water_depth = float(values['water_depth_ft'].value or 0.0)
            
#             bottom_internal = top_internal + (mud_ppg * PSI_PER_FT_MUD_PER_PPG * water_depth)
#             bottom_external = PSI_PER_FT_WATER * water_depth
#             differential = bottom_internal - bottom_external
            
#             values['bottom_internal_pressure_psi'].value = round(bottom_internal, 3)
#             values['bottom_external_pressure_psi'].value = round(bottom_external, 3)
#             values['differential_pressure_psi'].value = round(differential, 3)

#             # Auto-calculate c from grid/geometry
#             g = getattr(getattr(ctx, 'state', None), 'grid_mm', None)
#             c_auto = _derive_c_mm(
#                 g,
#                 float(values['external_diameter_in'].value or 0.0),
#                 float(values['internal_diameter_in'].value or 0.0),
#                 float(values['nominal_wall_in'].value or 0.0),
#                 default_bins=int(getattr(inputs, 'lml_row_size', 64) or 64),
#             )
#             values['c_factor'].value = round(c_auto, 3)

#         except Exception:
#             pass

#     def on_manual_pipe_type_change(pipe_type):
#         """Handle manual pipe type changes (not from preset)."""
#         # Update the preset state to reflect manual change
#         preset_state['selected_pipe_type'] = pipe_type
#         # Don't auto-populate, just mark dirty
#         mark_dirty()

#     # def _restore_results(results):
#     #     """Restore calculation results to UI."""
#     #     if results:
#     #         push_results(results)
#     #         _update_lml_table_and_chart(results)
            
#     #         run_analyses = preserved_run_analyses or {
#     #             'collapse': True,
#     #             'burst': True, 
#     #             'cf_bottom': True,
#     #             'cf_top': True
#     #         }
            
#     #         _last_run_analyses['analyses'] = run_analyses
#     #         # Show tabs
#     #         tabs_container.visible = True
#     #         tab_refs['overview'].visible = True
#     #         tab_refs['collapse'].visible = run_analyses.get('collapse', False)
#     #         tab_refs['burst'].visible = run_analyses.get('burst', False)
#     #         tab_refs['cf_bottom'].visible = run_analyses.get('cf_bottom', False)
#     #         tab_refs['cf_top'].visible = run_analyses.get('cf_top', False)

#     #         # Restore window results
#     #         # if 'windows' in results:
#     #         #     window_results_storage.clear()
#     #         #     for analysis_type in ['collapse', 'burst', 'cf_bottom', 'cf_top']:
#     #         #         if analysis_type in results['windows']:
#     #         #             window_results_storage[analysis_type] = results['windows'][analysis_type]

#     #         # if 'windows' not in results and 'analysis_id' in results:
#     #         #     # Windows not in results, they're in Parquet
#     #         #     calc_screen.last_analysis_id = results['analysis_id']
#     #         #     # Don't load windows yet - wait for user click
#     #         # elif 'windows' in results:
#     #         #     # Legacy: windows still in results
#     #         #     window_results_storage.clear()
#     #         #     for analysis_type in ['collapse', 'burst', 'cf_bottom', 'cf_top']:
#     #         #         if analysis_type in results['windows']:
#     #         #             window_results_storage[analysis_type] = results['windows'][analysis_type]

#     #         # Get analysis_id
#     #         if is_from_batch and batch_info and batch_info.get('last_analysis_id'):
#     #             calc_screen.last_analysis_id = batch_info['last_analysis_id']
#     #         elif 'analysis_id' in results:
#     #             calc_screen.last_analysis_id = results['analysis_id']
            
#     #         # SIMPLE FIX: Just load all windows immediately if not present
#     #         if 'windows' not in results and hasattr(calc_screen, 'last_analysis_id'):
#     #             # print(f"Loading all windows from Parquet for analysis {calc_screen.last_analysis_id}")
                
#     #             analysis_dir = Path(f"data/analysis_windows/{calc_screen.last_analysis_id}")
#     #             if analysis_dir.exists():
#     #                 print(f"Found window files: {list(analysis_dir.glob('*.parquet'))}")

#     #             window_storage = ctx.analysis_service.window_storage
                
#     #             # Load all window types at once
#     #             all_windows = window_storage.load_windows(calc_screen.last_analysis_id)
                
#     #             # Store in memory
#     #             for analysis_type in ['collapse', 'burst', 'cf_bottom', 'cf_top']:
#     #                 if analysis_type in all_windows:
#     #                     print(f"Loaded {len(all_windows[analysis_type])} windows for {analysis_type}")
#     #                     should_exist = preserved_run_analyses.get(analysis_type, False)
#     #                     if not should_exist:
#     #                         print(f"WARNING: Loaded {analysis_type} but it shouldn't exist!")

#     #                     window_results_storage[analysis_type] = all_windows[analysis_type]
#     #                     print(f"Loaded {len(all_windows[analysis_type])} windows for {analysis_type}")
            
#     #         elif 'windows' in results:
#     #             # Legacy: windows still in results
#     #             window_results_storage.clear()
#     #             for analysis_type in ['collapse', 'burst', 'cf_bottom', 'cf_top']:
#     #                 if analysis_type in results['windows']:
#     #                     window_results_storage[analysis_type] = results['windows'][analysis_type]

                            

#     #         _update_individual_charts(results)

#     def _restore_results(results):
#         """Restore calculation results to UI."""
#         if results:
#             push_results(results)
#             _update_lml_table_and_chart(results)
            
#             run_analyses = preserved_run_analyses or {
#                 'collapse': True,
#                 'burst': True, 
#                 'cf_bottom': True,
#                 'cf_top': True
#             }
            
#             _last_run_analyses['analyses'] = run_analyses
#             # Show tabs
#             tabs_container.visible = True
#             tab_refs['overview'].visible = True
#             tab_refs['collapse'].visible = run_analyses.get('collapse', False)
#             tab_refs['burst'].visible = run_analyses.get('burst', False)
#             tab_refs['cf_bottom'].visible = run_analyses.get('cf_bottom', False)
#             tab_refs['cf_top'].visible = run_analyses.get('cf_top', False)

#             if 'analysis_id' in results:
#                 # Use the analysis_id from current results (this is the RIGHT one)
#                 calc_screen.last_analysis_id = results['analysis_id']
#                 print(f"DEBUG: Using analysis_id from results: {calc_screen.last_analysis_id}")
#             elif is_from_batch and batch_info and batch_info.get('last_analysis_id'):
#                 # Fallback to batch_info (might be outdated)
#                 calc_screen.last_analysis_id = batch_info['last_analysis_id']
#                 print(f"DEBUG: WARNING - Using analysis_id from batch_info (might be outdated): {calc_screen.last_analysis_id}")
            
#             if 'windows' not in results and hasattr(calc_screen, 'last_analysis_id'):
#                 # Only load windows that should exist
#                 window_storage = ctx.analysis_service.window_storage
                
#                 for analysis_type in ['collapse', 'burst', 'cf_bottom', 'cf_top']:
#                     # Only load if this analysis was actually run
#                     if preserved_run_analyses.get(analysis_type, False):
#                         windows = window_storage.load_windows(calc_screen.last_analysis_id, analysis_type)
#                         if windows:
#                             window_results_storage[analysis_type] = windows
#                             print(f"Loaded {len(windows)} windows for {analysis_type}")
#                     else:
#                         print(f"Skipping {analysis_type} - not run in this analysis")
            
#             # elif 'windows' in results:
#             #     # Legacy: windows still in results
#             #     window_results_storage.clear()
#             #     for analysis_type in ['collapse', 'burst', 'cf_bottom', 'cf_top']:
#             #         if analysis_type in results['windows']:
#             #             window_results_storage[analysis_type] = results['windows'][analysis_type]

                            

#             _update_individual_charts(results)

            
#     # Helper functions for batch navigation
#     def navigate_to_batch_item(ctx, batch_session_id, item_id):
#         """Navigate to a batch item."""
#         session_id = ctx.batch_service.open_batch_item_in_session(batch_session_id, item_id)
#         ui.navigate.to(f'/corrosion/lml/session/{session_id}/calc')

#     def save_session(ctx, session_id):
#         """Save current session state."""
#         # Just notify - batch update happens in on_calculate_async
#         ui.notify('Session saved', type='positive')

#     def sync_to_batch_if_needed():
#         """Sync current state to batch item if this session is from a batch."""
#         if not is_from_batch or not batch_info:
#             return
        
#         # Gather current inputs
#         current_inputs = {k: w.value for k, w in values.items()}
#         current_inputs.update(hidden_values)
        
#         # Save as preset for this batch item
#         preset_name = f"updated_{session['source_batch_item_id'][:8]}"
#         ctx.batch_service.save_preset(
#             batch_info['batch_session_id'],
#             preset_name,
#             current_inputs
#         )
#         ctx.batch_service.update_item_preset(
#             batch_info['batch_session_id'],
#             session['source_batch_item_id'],
#             preset_name
#         )
        
#         # # Update results if available
#         # if hasattr(calc_screen, 'last_output') and calc_screen.last_output:
#         #     ctx.batch_service.update_batch_item_results(
#         #         session['source_batch_item_id'], 
#         #         calc_screen.last_output
#         #     )

#     def _update_lml_table_and_chart(out: Dict[str, float]) -> None:
#         # Get the stored run_analyses

#         # run_analyses = _last_run_analyses.get('analyses', {})
#         # if not run_analyses:
#         #     # Fall back to checking all if not stored
#         #     run_analyses = {
#         #         'collapse': True,
#         #         'burst': True,
#         #         'cf_bottom': True,
#         #         'cf_top': True
#         #     }

#         run_analyses = {
#             'collapse': out.get('min_rl_collapse_years') is not None,
#             'burst': out.get('min_rl_burst_years') is not None,
#             'cf_bottom': out.get('min_rl_cf_bottom_years') is not None,
#             'cf_top': out.get('min_rl_cf_top_years') is not None
#         }
        
#         # Update table
#         tbl = _lml_tbl_ref['tbl']
#         if tbl:
#             mode = (out.get('mode') or out.get('analysis_mode') or '').lower()
#             # if mode == 'global' and isinstance(out.get('windows'), dict):
#             if mode == 'global':
#                 rows = []
#                 # Add Collapse row
#                 if run_analyses.get('collapse', False):
#                     rows.append({
#                         'mode': 'Collapse',
#                         'rl': out.get('min_rl_collapse_years'),
#                         'pos': out.get('min_rl_collapse_pos_mm')
#                     })
                
#                 # Add Burst row
#                 if run_analyses.get('burst', False):
#                     rows.append({
#                         'mode': 'Burst',
#                         'rl': out.get('min_rl_burst_years'),
#                         'pos': out.get('min_rl_burst_pos_mm')
#                     })
                
#                 # Add CF Bottom row
#                 if run_analyses.get('cf_bottom', False):
#                     rows.append({
#                         'mode': 'CF Bottom',
#                         'rl': out.get('min_rl_cf_bottom_years'),
#                         'pos': out.get('min_rl_cf_bottom_pos_mm')
#                     })
                
#                 # Add CF Top row
#                 if run_analyses.get('cf_top', False):
#                     rows.append({
#                         'mode': 'CF Top',
#                         'rl': out.get('min_rl_cf_top_years'),
#                         'pos': out.get('min_rl_cf_top_pos_mm')
#                     })
                    
#             else:  # Local mode
#                 rows = []
                
#                 # In local mode, still show all 4 analyses
#                 if run_analyses.get('collapse', False):
#                     rows.append({
#                         'mode': 'Collapse', 
#                         'rl': out.get('ep_remaining_life_years'), 
#                         'pos': None
#                     })
                
#                 if run_analyses.get('burst', False):
#                     rows.append({
#                         'mode': 'Burst', 
#                         'rl': out.get('ip_remaining_life_years'), 
#                         'pos': None
#                     })
                
#                 if run_analyses.get('cf_bottom', False):
#                     rows.append({
#                         'mode': 'CF Bottom',
#                         'rl': out.get('cf_bottom_remaining_life_years') or out.get('cf_remaining_life_years'),
#                         'pos': None
#                     })
                
#                 if run_analyses.get('cf_top', False):
#                     rows.append({
#                         'mode': 'CF Top',
#                         'rl': out.get('cf_top_remaining_life_years') or out.get('cf_remaining_life_years'),
#                         'pos': None
#                     })

#             # Format the values
#             for r in rows:
#                 if isinstance(r.get('rl'), (float, int)):
#                     r['rl'] = round(float(r['rl']), 1)
#                 else:
#                     r['rl'] = None  # Set to None if no value
                    
#                 if isinstance(r.get('pos'), (float, int)):
#                     r['pos'] = round(float(r['pos']), 1)
#                 else:
#                     r['pos'] = None  # Set to None if no value

#             tbl.rows = rows
#             tbl.update()

        
#         # Update chart with extensive debugging
#         ch = _lml_chart_ref['chart']
#         if not ch:
#             print("ERROR: Chart ref is None")
#             return

#         xs = out.get('positions_mm', []) or []
        
#         # Get series data
#         series_data = {
#             'cf_bottom': out.get('series_cf_bottom_years', []),
#             'collapse': out.get('series_collapse_years', []),
#             'cf_top': out.get('series_cf_top_years', []),
#             'burst': out.get('series_burst_years', [])
#         }
        
#         # Build new series
#         new_series = []
#         series_configs = [
#             ('cf_bottom', 'Tension/BM & Int. Pressure (Bottom)', '#10b981'),
#             ('collapse', 'Collapse Pressure (Longitudinal)', '#3b82f6'),
#             ('cf_top', 'Tension (Top)', '#f59e0b'),
#             ('burst', 'Burst Pressure (Longitudinal, Bottom)', '#ef4444')
#         ]
        
#         for key, name, color in series_configs:
#             if run_analyses.get(key, False) and series_data[key]:
#                 new_series.append({
#                     'type': 'line',
#                     'name': name,
#                     'data': series_data[key],
#                     'showSymbol': True,
#                     'symbol': 'circle',
#                     'smooth': False,
#                     'itemStyle': {'color': color},
#                     'lineStyle': {'width': 2}
#                 })
        
#         # APPROACH 1: Direct modification
#         # Update xAxis data
#         if isinstance(ch.options.get('xAxis'), list):
#             ch.options['xAxis'][0]['data'] = xs
#         else:
#             ch.options['xAxis']['data'] = xs
        
#         # Replace series
#         ch.options['series'] = new_series
        
#         # Force update
#         ch.update()
        
#         # If that doesn't work, try forcing a refresh with a small delay
#         import asyncio
#         async def delayed_update():
#             await asyncio.sleep(0.1)
#             ch.update()
        
#         asyncio.create_task(delayed_update())
    
#     # # Restore saved inputs if available
#     # if preserved_inputs:
#     #     for field_name, ui_element in values.items():
#     #         if field_name in preserved_inputs:
#     #             saved_value = preserved_inputs[field_name]
#     #             if saved_value is not None:
#     #                 ui_element.value = saved_value
        
#     #     # Restore mode
#     #     if preserved_inputs.get('analysis_mode'):
#     #         mode_switch.value = (preserved_inputs['analysis_mode'] == 'global')
        
#     #     # Restore analysis toggles
#     #     for key, toggle in analysis_toggles.items():
#     #         if f'run_{key}' in preserved_inputs:
#     #             toggle.value = preserved_inputs[f'run_{key}']
#     #     if 'run_cf_sensitivity' in preserved_inputs:
#     #         cf_sensitivity_checkbox.value = preserved_inputs['run_cf_sensitivity']

#     #     # Restore preset selections if available
#     #     if preserved_inputs.get('riser_model'):
#     #         preset_state['selected_model'] = preserved_inputs['riser_model']
#     #         model_select.set_value(preserved_inputs['riser_model'])
            
#     #         if preserved_inputs.get('pipe_configuration'):
#     #             preset_state['selected_pipe_type'] = preserved_inputs['pipe_configuration']
                
#     #             # Show pipe type selector
#     #             available_types = get_pipe_types(preserved_inputs['riser_model'])
#     #             pipe_type_select.set_options(available_types)
#     #             pipe_type_select.set_value(preserved_inputs['pipe_configuration'])
#     #             pipe_type_select.visible = True
                
#     #             # Setup joint selector if needed
#     #             if requires_joint_selection(preserved_inputs['pipe_configuration']):
#     #                 preset_state['selected_joint_type'] = preserved_inputs.get('joint_type', 'Slick')
#     #                 setup_joint_selector()
#     #                 # Set the joint value on the widget if it exists
#     #                 if joint_select_ref['widget']:
#     #                     joint_select_ref['widget'].set_value(preset_state['selected_joint_type'])
            
#     #         # Update status
#     #         if preserved_inputs.get('configuration'):
#     #             preset_status.set_text(f'OK Using: {preserved_inputs["configuration"]}')
                
#     #     initial_inputs_snapshot = preserved_inputs.copy()
#     #     inputs_calculated = bool(preserved_results and not grid_changed)

#     # Restore saved inputs if available
#     if preserved_inputs:
#         # FIRST: Set a flag to prevent auto-population during restoration
#         # PopulateState.auto_populating = True
#         ScreenState.is_auto_populating = True

#         # Restore all field values FIRST (before setting dropdowns)
#         for field_name, ui_element in values.items():
#             if field_name in preserved_inputs:
#                 saved_value = preserved_inputs[field_name]
#                 if saved_value is not None:
#                     ui_element.value = saved_value
        
#         # Restore mode
#         if preserved_inputs.get('analysis_mode'):
#             mode_switch.value = (preserved_inputs['analysis_mode'] == 'global')
        
#         # Restore analysis toggles
#         for key, toggle in analysis_toggles.items():
#             if f'run_{key}' in preserved_inputs:
#                 toggle.value = preserved_inputs[f'run_{key}']
#         if 'run_cf_sensitivity' in preserved_inputs:
#             cf_sensitivity_checkbox.value = preserved_inputs['run_cf_sensitivity']
        
#         # Restore configuration preset selections WITHOUT triggering auto-populate
#         if preserved_inputs.get('config_base_model'):
#             preset_state['selected_model'] = preserved_inputs['config_base_model']
#             preset_state['selected_pipe_type'] = preserved_inputs.get('config_base_pipe')
#             preset_state['selected_joint_type'] = preserved_inputs.get('config_base_joint')
            
#             # Set UI elements (but don't trigger handlers yet)
#             model_select.set_value(preset_state['selected_model'])
            
#             if preset_state['selected_pipe_type']:
#                 # Show pipe type selector
#                 available_types = get_pipe_types(preset_state['selected_model'])
#                 pipe_type_select.set_options(available_types)
#                 pipe_type_select.set_value(preset_state['selected_pipe_type'])
#                 pipe_type_select.visible = True
                
#                 # Setup joint selector if needed
#                 if requires_joint_selection(preset_state['selected_pipe_type']) and preset_state['selected_joint_type']:
#                     setup_joint_selector()
#                     if joint_select_ref['widget']:
#                         joint_select_ref['widget'].set_value(preset_state['selected_joint_type'])
        
#         # NOW re-enable auto-population
#         # PopulateState.auto_populating = False
        
#         # Show configuration status (this is just display, not loading values)
#         if preserved_inputs.get('config_display'):
#             preset_status.set_text(f'OK Using: {preserved_inputs["config_display"]}')
        
#         initial_inputs_snapshot = preserved_inputs.copy()
#         inputs_calculated = bool(preserved_results and not grid_changed)


#     # Restore results if available and grid hasn't changed
#     if preserved_results and not grid_changed:
#         _restore_results(preserved_results)
    
#     ScreenState.is_auto_populating = False
#     ScreenState.last_saved_values = {k: w.value for k, w in values.items()}
#     ScreenState.is_dirty = False
#     ui.run_javascript('window.markClean && window.markClean();')

#     ui.run_javascript("""
#         let isDirty = false;
        
#         window.markDirty = function() { 
#             isDirty = true; 
#             document.body.classList.add('has-unsaved');
#         };
        
#         window.markClean = function() { 
#             isDirty = false;
#             document.body.classList.remove('has-unsaved');
#         };
        
#         // Warn on close if dirty
#         window.addEventListener('beforeunload', function(e) {
#             if (isDirty) {
#                 // Try to save before warning
#                 const data = {
#                     session_id: '%s',
#                     values: %s
#                 };
                
#                 // Emergency save with keepalive
#                 fetch('/api/session/emergency-save', {
#                     method: 'POST',
#                     headers: {'Content-Type': 'application/json'},
#                     body: JSON.stringify(data),
#                     keepalive: true
#                 });
                
#                 // Show warning
#                 e.preventDefault();
#                 e.returnValue = 'You have unsaved changes. Are you sure?';
#                 return e.returnValue;
#             }
#         });
        
#         // Save on visibility change (tab switch)
#         document.addEventListener('visibilitychange', function() {
#             if (document.hidden && isDirty) {
#                 window.markClean();
#                 // Trigger save through Python
#                 pywebview.api.trigger_save && pywebview.api.trigger_save();
#             }
#         });
#     """ % (session_id, json.dumps({k: w.value for k, w in values.items()})))
        
#     # Attach handlers
#     for w in values.values():
#         w.on('change', mark_dirty)
#         w.on('blur', _recompute_derived_inputs)
    
#     mode_switch.on('update:model-value', on_mode_change)
#     calc_btn.on('click', on_calculate_async)
    
#     # Initial setup
#     _toggle_window_cards()
#     _recompute_derived_inputs()


















# #Latest version
#         # app/screens/calc_screen.py
# from typing import Dict, Optional, List, Tuple, Any
# from nicegui import ui
# from ..screens import screen
# from ..components.nav import nav_header
# from ..components.command_palette import install_command_palette
# from ..services.calc_engine import CalcInputs, CalcEngine, MM_PER_IN, PSI_PER_FT_WATER, PSI_PER_FT_MUD_PER_PPG
# import asyncio
# import queue
# import math
# import json
# from datetime import datetime
# from ..components.grids.window_grid import create_grid_visualization
# from pathlib import Path
# from app.presets.riser_presets import (
#     get_manufacturers,
#     get_preset, 
#     get_pipe_types, 
#     requires_joint_selection,
#     get_joint_types,
#     has_presets
# )


# BLUE = 'blue-input'
# CONTAINER_CLASS = 'w-full max-w-[1920px] mx-auto px-3'
# COLUMN_GAP_X = 'gap-6'
# COLUMN_GAP_Y = 'gap-6'
# CHART_COLUMN_CLASS = 'flex-1 min-w-0'
# RESULTS_COLUMN_WIDTH = '15%'

# class ScreenState:
#     """Track screen state efficiently."""
#     is_dirty = False
#     is_auto_populating = False
#     last_saved_values = {}
#     save_timer = None

# @screen('/corrosion/lml/session/{session_id}/calc')
# def calc_screen(ctx, session_id: str):
#     """Calculation screen for analysis session."""
    
#     # Get session
#     session = ctx.session_service.get_session(session_id)
#     if not session:
#         ui.notify('Session not found', type='error')
#         ui.navigate.to('/')
#         return

#     # Check if from batch
#     is_from_batch = bool(session.get('source_batch_item_id'))
#     batch_info = None

#     # class PopulateState:
#     #     """Track whether we're auto-populating to avoid false dirty marking."""
#     #     auto_populating = False

#     if is_from_batch:
#         batch_info = ctx.batch_service.get_batch_info_for_item(session['source_batch_item_id'])
#         if batch_info:
#             # print(f"DEBUG: Found batch_info: {batch_info}")
#             if batch_info.get('last_analysis_id'):
#                 calc_screen.last_analysis_id = batch_info['last_analysis_id']
#                 print(f"DEBUG: Pre-loaded analysis_id from batch: {calc_screen.last_analysis_id}")
#         else:
#             print(f"DEBUG: No batch_info found for item {session['source_batch_item_id']}")
#     else:
#         print(f"DEBUG: Not from batch - source_batch_item_id: {session.get('source_batch_item_id')}")

#     inputs_calculated = False

#     # Check if session has dataset
#     if not session.get('dataset_id'):
#         ui.notify('No grid data loaded. Please load a dataset first.', type='warning')
#         ui.navigate.to(f'/corrosion/lml/session/{session_id}/grid')
#         return
    
#     # Load dataset and current grid
#     dataset = ctx.datasets.get(session['dataset_id'])
#     current_grid = dataset.df.iloc[:, 1:].values.tolist()

#     # ===== ADD DEBUG LINES HERE (after session and dataset are loaded) =====
#     print(f"DEBUG Session ID: {session_id}")
#     print(f"DEBUG Session grid_hash from service: {session.get('grid_hash')}")
#     print(f"DEBUG Dataset grid_hash: {dataset.grid_hash}")
    
#     # Direct DB check
#     with ctx.db.get_connection() as conn:
#         db_session = conn.execute(
#             "SELECT grid_hash FROM sessions WHERE id = ?", 
#             (session_id,)
#         ).fetchone()
#         print(f"DEBUG Direct DB grid_hash: {db_session['grid_hash'] if db_session else 'None'}")
    
#     current_grid_hash = dataset.grid_hash
    
#     stored_grid_hash = session.get('grid_hash')

#     print(f"Grid check - Current hash: {current_grid_hash}, Stored hash: {stored_grid_hash}")

#     grid_changed = False
#     if stored_grid_hash is None:
#         # No checkpoint - if we have results, something's wrong
#         grid_changed = session.get('current_results') is not None
#     elif current_grid_hash != stored_grid_hash:
#         grid_changed = True
        
    
#     # Load saved state
#     # Load saved state
#     preserved_inputs = session.get('current_inputs', {}) or {}  # Ensure it's never None
#     preserved_results = session.get('current_results')

#     needs_recalc_from_db = ctx.session_service._check_needs_recalc(session)
#     print(f"DEBUG needs_recalc_from_db: {needs_recalc_from_db}")
#     print(f"DEBUG session has input_hash: {session.get('inputs_hash')}")
#     print(f"DEBUG session has last_calc_input_hash: {session.get('last_calc_input_hash')}")

#     # If they differ, let's see the actual values
#     if session.get('inputs_hash') != session.get('last_calc_input_hash'):
#         print(f"  Hash mismatch!")
#         print(f"  Current input_hash: {session.get('inputs_hash')}")
#         print(f"  Last calc hash: {session.get('last_calc_input_hash')}")
        
#     # Also check if the batch thinks it's complete
#     if is_from_batch and batch_info:
#         print(f"DEBUG batch item status: {batch_info.get('status')}")

#     # Initialize based on database check
#     # if needs_recalc_from_db or grid_changed:
#     #     inputs_calculated = False
#     # elif preserved_results:
#     #     inputs_calculated = True
#     # else:
#     #     inputs_calculated = False

#     # Initialize calculation state with clear hierarchy
#     if grid_changed:
#         # Grid change always invalidates results
#         inputs_calculated = False
#     elif is_from_batch and batch_info:
#         # For batch items, trust the batch status
#         inputs_calculated = (batch_info.get('status') == 'complete' and bool(preserved_results))
#     elif preserved_results:
#         # For standalone sessions, check if inputs changed since last calc
#         needs_recalc = ctx.session_service._check_needs_recalc(session)
#         inputs_calculated = not needs_recalc
#     else:
#         # No results = not calculated
#         inputs_calculated = False
        
#     # Extract preserved_run_analyses from preserved_inputs (handle None/empty case)
#     # preserved_run_analyses = {
#     #     'collapse': preserved_inputs.get('run_collapse', True) if preserved_inputs else True,
#     #     'burst': preserved_inputs.get('run_burst', True) if preserved_inputs else True,
#     #     'cf_bottom': preserved_inputs.get('run_cf_bottom', True) if preserved_inputs else True,
#     #     'cf_top': preserved_inputs.get('run_cf_top', True) if preserved_inputs else True
#     # }
#     preserved_run_analyses = {}
#     if preserved_inputs:
#         preserved_run_analyses = {
#             'collapse': preserved_inputs.get('run_collapse', True),
#             'burst': preserved_inputs.get('run_burst', True),
#             'cf_bottom': preserved_inputs.get('run_cf_bottom', True),
#             'cf_top': preserved_inputs.get('run_cf_top', True)
#         }
#     else:
#         # Determine from results what was actually run
#         preserved_run_analyses = {
#             'collapse': 'min_rl_collapse_years' in preserved_results if preserved_results else True,
#             'burst': 'min_rl_burst_years' in preserved_results if preserved_results else True,
#             'cf_bottom': 'min_rl_cf_bottom_years' in preserved_results if preserved_results else True,
#             'cf_top': 'min_rl_cf_top_years' in preserved_results if preserved_results else True
#         }

#     # Navigation header
#     # Pass both session_id and session_name
#     nav_header(active='calc', session_id=session_id, session_name=session.get('name', 'Analysis'))
#     install_command_palette()
    
            
#     def setup_chart_click_events(chart_element, chart_name):
#         """Setup click events for any chart."""
#         js_code = f"""
#             const chartEl = getElement({chart_element.id});
#             if (chartEl && chartEl.chart) {{
#                 chartEl.chart.off('click');
#                 chartEl.chart.on('click', function(params) {{
#                     if (params.componentType === 'series') {{
#                         chartEl.$emit('series_click', {{
#                             chartName: '{chart_name}',
#                             dataIndex: params.dataIndex,
#                             value: params.value,
#                             name: params.name
#                         }});
#                     }}
#                 }});
#             }}
#         """
#         ui.run_javascript(js_code)

#     # Add styles
#     ui.add_head_html("""
#     <style>
#     .sticky-toolbar { 
#         position: sticky; 
#         top: 56px; 
#         z-index: 15; 
#         padding-top: 8px;
#         padding-bottom: 8px;
#     }
#     .sticky-toolbar .toolbar { 
#         background:#fff; 
#         padding:6px 10px; 
#         border-bottom:1px solid #e5e7eb; 
#     }
#     .session-info { 
#         background: #f3f4f6; 
#         padding: 8px 16px; 
#         border-bottom: 1px solid #e5e7eb; 
#     }
#     .blue-input .q-field__control {
#         background: linear-gradient(to right, #eaf2ff 0%, #f5f9ff 100%) !important;
#         border-radius: 6px;
#         padding: 2px 12px;
#         border: 1px solid #c8dcff;
#         transition: all 0.2s ease;
#     }
#     .blue-input .q-field__control:hover {
#         border-color: #a8c8ff;
#         box-shadow: 0 1px 3px rgba(59, 130, 246, 0.1);
#     }
#     .gray-input .q-field__control {
#         background: #f9fafb !important;
#         border-radius: 6px;
#         padding: 2px 12px;
#         border: 1px solid #e5e7eb;
#     }
#     .blue-input input,
#     .gray-input input {
#         background: transparent !important;
#     }
#     .blue-input.q-field--focused .q-field__control {
#         border-color: #3b82f6 !important;
#         box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1) !important;
#     }
#     .kpi { padding:6px 0; border-bottom:1px dashed #eee; }
#     .kpi:last-child { border-bottom:none; }
#     .muted { color:#6b7280; }
#     .mono { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }
#     .card-title { font-size: 13px; font-weight: 600; color:#4b5563; }
#     /* Window animations */
#     .window-details-card {
#         overflow: hidden;
#         transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
#     }
#     .window-details-entering {
#         animation: slideDown 0.4s ease-out forwards;
#     }
#     .window-details-hiding {
#         animation: slideUp 0.3s ease-in forwards;
#     }
#     @keyframes slideDown {
#         from { opacity: 0; transform: translateY(-20px) scale(0.95); }
#         to { opacity: 1; transform: translateY(0) scale(1); }
#     }
#     @keyframes slideUp {
#         from { opacity: 1; transform: translateY(0) scale(1); }
#         to { opacity: 0; transform: translateY(-20px) scale(0.95); }
#     }
#     </style>
#     """)
#     # if session.get('needs_recalc'):
#     #     with ui.element('div').classes('w-full bg-yellow-50 border-l-4 border-yellow-400 p-4 mb-4'):
#     #         ui.label('! Inputs have been updated from batch. Please recalculate to see new results.').classes('text-yellow-800')
            
#     with ui.element('div').classes('session-info'):
#         with ui.row().classes('items-center justify-between'):
#             with ui.row().classes('items-center gap-4'):
#                 ui.icon('calculate').classes('text-gray-600')
#                 ui.label(f'Session: {session["name"]}').classes('font-medium')
#                 if dataset:
#                     ui.label(f'• Dataset: {dataset.source_filename or dataset.id}').classes('text-sm text-gray-600')
#                     ui.label(f'• Grid: {len(current_grid)}×{len(current_grid[0]) if current_grid else 0}').classes('text-sm text-gray-600')
#                 if is_from_batch:
#                     ui.separator().props('vertical')
#                     ui.label(f'File: {batch_info["filename"]}').classes('text-caption text-blue')
#                     ui.label(f'Preset: {batch_info.get("preset_name", "default")}').classes('text-caption')

#             # Make status reactive
#             status_container = ui.row().classes('items-center')
            
#             # def update_status_chip():
#             #     status_container.clear()
#             #     with status_container:
#             #         if grid_changed:
#             #             ui.chip('Grid Changed - Recalculation Needed', icon='warning', color='orange')
#             #         elif session.get('current_results'):
#             #             ui.chip('Calculated', icon='check_circle', color='green')
#             #         else:
#             #             ui.chip('No Results', icon='pending', color='gray')
#             # def update_status_chip():
#             #     status_container.clear()
#             #     with status_container:
#             #         # Check both grid changes AND uncalculated inputs
#             #         if grid_changed:
#             #             ui.chip('Grid Changed - Recalculation Needed', icon='warning', color='orange')
#             #         elif not inputs_calculated and preserved_results:
#             #             # Had results but inputs changed
#             #             ui.chip('Inputs Changed - Recalculation Needed', icon='warning', color='orange')
#             #         elif session.get('current_results') and inputs_calculated:
#             #             ui.chip('Calculated', icon='check_circle', color='green')
#             #         elif session.get('current_results'):
#             #             # Has old results but status unclear
#             #             ui.chip('Results May Be Outdated', icon='info', color='blue')
#             #         else:
#             #             ui.chip('No Results', icon='pending', color='gray')

#             def update_status_chip():
#                 status_container.clear()
#                 with status_container:
#                     # Check if we have current results (either preserved or just calculated)
#                     has_results = bool(preserved_results or (hasattr(calc_screen, 'last_output') and calc_screen.last_output))
                    
#                     if grid_changed:
#                         ui.chip('Grid Changed - Recalculation Needed', icon='warning', color='orange')
#                     elif has_results and not inputs_calculated:
#                         ui.chip('Inputs Changed - Recalculation Needed', icon='warning', color='orange')
#                     elif has_results and inputs_calculated:
#                         ui.chip('Calculated', icon='check_circle', color='green')
#                     elif has_results:
#                         ui.chip('Has Results', icon='check_circle', color='blue')
#                     else:
#                         ui.chip('No Results', icon='pending', color='gray')
                            
#             update_status_chip()

#             # Store the update function for later use
#             calc_screen.update_status = update_status_chip

#     # Initialize engine and storage
#     engine = CalcEngine()
#     inputs = CalcInputs()
#     values: Dict[str, ui.number] = {}
#     outputs: Dict[str, ui.label] = {}
    
#     initial_inputs_snapshot = None
#     metric_meta: Dict[str, tuple] = {}
#     _lml_tbl_ref = {'tbl': None}
#     _lml_chart_ref = {'chart': None}
#     _last_run_analyses = {'analyses': None}
    
#     def get_configuration_metadata(preset_state, values):
#         """Generate configuration metadata from current preset state."""
#         metadata = {}
        
#         if preset_state['selected_model'] and preset_state['selected_pipe_type']:
#             metadata['config_base_model'] = preset_state['selected_model']
#             metadata['config_base_pipe'] = preset_state['selected_pipe_type']
#             metadata['config_base_joint'] = preset_state.get('selected_joint_type')
            
#             # Check if modified
#             is_modified = check_if_modified_from_preset(preset_state, values)
#             metadata['config_is_modified'] = is_modified
            
#             # Build display name
#             display = f"{preset_state['selected_model']} - {preset_state['selected_pipe_type']}"
#             if preset_state.get('selected_joint_type') and preset_state['selected_pipe_type'] == 'Main Tube':
#                 display += f" ({preset_state['selected_joint_type']})"
#             if is_modified:
#                 display += " [Modified]"
#             metadata['config_display'] = display
#         else:
#             metadata['config_base_model'] = None
#             metadata['config_base_pipe'] = None
#             metadata['config_base_joint'] = None
#             metadata['config_is_modified'] = False
#             metadata['config_display'] = 'Custom'
        
#         return metadata

#     def check_if_modified_from_preset(preset_state, values):
#         """Check if current values differ from selected preset."""
#         if not preset_state['selected_model'] or not preset_state['selected_pipe_type']:
#             return False
        
#         joint_type = preset_state.get('selected_joint_type') if preset_state['selected_pipe_type'] == 'Main Tube' else None
#         preset_values = get_preset(
#             preset_state['selected_model'],
#             preset_state['selected_pipe_type'],
#             joint_type
#         )
        
#         if not preset_values:
#             return False
        
#         # Compare relevant fields
#         for key, preset_value in preset_values.items():
#             if key in values:
#                 current_value = values[key].value
#                 if isinstance(preset_value, (int, float)) and isinstance(current_value, (int, float)):
#                     if abs(preset_value - current_value) > 0.001:
#                         return True
#                 elif str(preset_value) != str(current_value):
#                     return True
        
#         return False

#     # Chart and window storage
#     chart_instances = {
#         'collapse': None,
#         'burst': None,
#         'cf_bottom': None,
#         'cf_top': None
#     }
#     window_results_storage = {}
#     analysis_ui_refs = {
#         'collapse': {},
#         'burst': {},
#         'cf_bottom': {},
#         'cf_top': {}
#     }
    
#     # Hidden values
#     hidden_values = {
#         'loss_mm': inputs.loss_mm,
#         'groove_angle_deg': inputs.groove_angle_deg,
#         'groove_depth_mm': inputs.groove_depth_mm,
#         'bending_mx_ft_kips': inputs.bending_mx_ft_kips,
#     }
    
#     # Progress queue
#     prog_q: queue.Queue[tuple[float, str]] = queue.Queue()
    
#     # Toolbar with session context
#     with ui.element('div').classes('sticky-toolbar'):
#         with ui.row().classes('toolbar items-center justify-between py-2'):
#             ui.label('Calculation Parameters').classes('text-sm text-gray-600')
#             with ui.row().classes('items-center gap-3'):
        
#                 grid_info = ui.label('-').classes('text-xs muted mono')
#                 # Mode switch
#                 ui.label('Local').classes('text-xs text-gray-600')
#                 mode_switch = ui.switch(value=preserved_inputs.get('analysis_mode') == 'global')
#                 ui.label('Global').classes('text-xs text-gray-600')
                
#                 status_lbl = ui.label('Ready').classes('text-xs text-gray-500')
#                 pb = ui.linear_progress(value=0.0).props('rounded').classes('w-56')
                
#                 calc_btn = ui.button('Calculate', icon='calculate').props('unelevated color=primary')
                
#                 def go_to_grid():
#                     # Save current inputs before navigating
#                     # save_current_inputs()
#                     ui.navigate.to(f'/corrosion/lml/session/{session_id}/grid')
                
#                 ui.button('Back to Grid', icon='grid_on', on_click=go_to_grid).props('outline')
                
#                 # def check_unsaved_changes(callback):
#                 #     """Check for unsaved changes before navigation."""
#                 #     nonlocal inputs_calculated
                    
#                 #     if not inputs_calculated:
#                 #         current_inputs = {k: w.value for k, w in values.items()}
#                 #         if current_inputs != initial_inputs_snapshot:
#                 #             with ui.dialog() as dialog, ui.card():
#                 #                 ui.label('You have uncalculated changes.')
#                 #                 ui.label('These changes will not be saved to the batch.')
#                 #                 with ui.row():
#                 #                     ui.button('Continue', on_click=lambda: (dialog.close(), callback()))
#                 #                     ui.button('Cancel', on_click=dialog.close)
#                 #             dialog.open()
#                 #             return
#                 #     callback()

#                 def check_unsaved_changes(callback):
#                     """Check for unsaved changes before navigation."""
#                     if ScreenState.is_dirty or (not inputs_calculated and ScreenState.last_saved_values != {k: w.value for k, w in values.items()}):
#                         with ui.dialog() as dialog, ui.card():
#                             ui.label('You have unsaved changes.')
#                             ui.label('Do you want to continue without saving?')
#                             with ui.row():
#                                 ui.button('Save & Continue', on_click=lambda: (save_current_inputs(), dialog.close(), callback()))
#                                 ui.button('Continue Without Saving', on_click=lambda: (dialog.close(), callback()))
#                                 ui.button('Cancel', on_click=dialog.close)
#                         dialog.open()
#                     else:
#                         callback()

#                 # if is_from_batch and batch_info:
#                 #     ui.button('Back to Batch', icon='batch_prediction',
#                 #         on_click=lambda: ui.navigate.to(f'/corrosion/lml/batch/{batch_info["batch_session_id"]}')
#                 #     ).props('outline')
#                 if is_from_batch and batch_info:
#                     # def go_back_to_batch():
#                     #     nonlocal inputs_calculated
#                     #     # Save current inputs as preset before going back
#                     #     if inputs_calculated and session.get('source_batch_item_id'):
#                     #         # Gather current inputs
#                     #         current_inputs = {k: w.value for k, w in values.items()}
#                     #         current_inputs.update(hidden_values)
#                     #         current_inputs['run_collapse'] = analysis_toggles['collapse'].value
#                     #         current_inputs['run_burst'] = analysis_toggles['burst'].value
#                     #         current_inputs['run_cf_bottom'] = analysis_toggles['cf_bottom'].value
#                     #         current_inputs['run_cf_top'] = analysis_toggles['cf_top'].value

#                     #         # Include preset info if selected
#                     #         if preset_state['selected_model']:
#                     #             current_inputs['riser_model'] = preset_state['selected_model']
#                     #             current_inputs['pipe_configuration'] = preset_state['selected_pipe_type']
#                     #             if preset_state.get('selected_joint_type'):
#                     #                 current_inputs['joint_type'] = preset_state['selected_joint_type']
                                
#                     #             # Build configuration string
#                     #             config = f"{preset_state['selected_model']}"
#                     #             if preset_state['selected_pipe_type']:
#                     #                 config += f" - {preset_state['selected_pipe_type']}"
#                     #             if preset_state.get('selected_joint_type') and preset_state['selected_pipe_type'] == 'Main Tube':
#                     #                 config += f" ({preset_state['selected_joint_type']})"
#                     #             current_inputs['configuration'] = config
                                
#                     #         # Save as preset for this batch item
#                     #         preset_name = f"updated_{session['source_batch_item_id'][:8]}"
#                     #         ctx.batch_service.save_preset(
#                     #             batch_info['batch_session_id'],
#                     #             preset_name,
#                     #             current_inputs
#                     #         )
#                     #         ctx.batch_service.update_item_preset(
#                     #             batch_info['batch_session_id'],
#                     #             session['source_batch_item_id'],
#                     #             preset_name
#                     #         )
                        
#                     #     # Navigate back with page reload
#                     #     ui.run_javascript(f'window.location.href = "/corrosion/lml/batch/{batch_info["batch_session_id"]}"')

#                     # def go_back_to_batch():
#                     #     nonlocal inputs_calculated
#                     #     # Save current inputs as preset before going back
#                     #     if inputs_calculated and session.get('source_batch_item_id'):
#                     #         # Gather current inputs INCLUDING configuration metadata
#                     #         current_inputs = {k: w.value for k, w in values.items()}
#                     #         current_inputs.update(hidden_values)
#                     #         current_inputs['run_collapse'] = analysis_toggles['collapse'].value
#                     #         current_inputs['run_burst'] = analysis_toggles['burst'].value
#                     #         current_inputs['run_cf_bottom'] = analysis_toggles['cf_bottom'].value
#                     #         current_inputs['run_cf_top'] = analysis_toggles['cf_top'].value
                            
#                     #         # Add configuration metadata
#                     #         config_metadata = get_configuration_metadata(preset_state, values)
#                     #         current_inputs.update(config_metadata)
                            
#                     #         # Save as preset for this batch item
#                     #         preset_name = f"updated_{session['source_batch_item_id'][:8]}"
#                     #         ctx.batch_service.save_preset(
#                     #             batch_info['batch_session_id'],
#                     #             preset_name,
#                     #             current_inputs
#                     #         )
#                     #         ctx.batch_service.update_item_preset(
#                     #             batch_info['batch_session_id'],
#                     #             session['source_batch_item_id'],
#                     #             preset_name
#                     #         )
                        
#                     #     # Navigate back with page reload
#                     #     ui.run_javascript(f'window.location.href = "/corrosion/lml/batch/{batch_info["batch_session_id"]}"')
                    

#                     def go_back_to_batch():
#                         nonlocal inputs_calculated
                        
#                         # Save if dirty
#                         if ScreenState.is_dirty:
#                             save_current_inputs()
                        
#                         ui.run_javascript('window.markClean && window.markClean();')

#                         # Always sync current state back to batch
#                         if session.get('source_batch_item_id'):
#                             # Get current session inputs (already saved)
#                             current_session = ctx.session_service.get_session(session_id)
#                             if current_session and current_session.get('current_inputs'):
#                                 current_inputs = current_session['current_inputs']
            
#                                 # Ensure preset info is included
#                                 if not current_inputs.get('config_display') and preset_state['selected_model']:
#                                     config_metadata = get_configuration_metadata(preset_state, values)
#                                     current_inputs.update(config_metadata)
                                    
#                                 # Update batch preset
#                                 preset_name = f"updated_{session['source_batch_item_id'][:8]}"
#                                 ctx.batch_service.save_preset(
#                                     batch_info['batch_session_id'],
#                                     preset_name,
#                                     current_session['current_inputs']
#                                 )
#                                 ctx.batch_service.update_item_preset(
#                                     batch_info['batch_session_id'],
#                                     session['source_batch_item_id'],
#                                     preset_name
#                                 )
                        
#                         # Navigate back with page reload
#                         ui.run_javascript(f'window.location.href = "/corrosion/lml/batch/{batch_info["batch_session_id"]}"')


#                     # ui.button('Back to Batch', icon='batch_prediction',
#                     #     on_click=go_back_to_batch
#                     # ).props('outline')
#                     ui.button('Back to Batch', icon='batch_prediction',
#                         on_click=lambda: check_unsaved_changes(go_back_to_batch)
#                     ).props('outline')
                    
#                 # def save_and_close():
#                 #     save_current_inputs()
#                 #     sync_to_batch_if_needed()
#                 #     ui.navigate.to('/')
#                 def save_and_close():
#                     nonlocal inputs_calculated
                    
#                     save_current_inputs()  # Always save to session for later return
                    
#                     # Clear dirty flag
#                     ui.run_javascript('window.markClean && window.markClean();')

#                     # Only sync to batch if calculated
#                     if is_from_batch and batch_info and inputs_calculated:
#                         # Gather current inputs
#                         current_inputs = {k: w.value for k, w in values.items()}
#                         current_inputs.update(hidden_values)
#                         current_inputs['run_collapse'] = analysis_toggles['collapse'].value
#                         current_inputs['run_burst'] = analysis_toggles['burst'].value
#                         current_inputs['run_cf_bottom'] = analysis_toggles['cf_bottom'].value
#                         current_inputs['run_cf_top'] = analysis_toggles['cf_top'].value
                        
#                         # Save as preset for this batch item
#                         preset_name = f"updated_{session['source_batch_item_id'][:8]}"
#                         ctx.batch_service.save_preset(
#                             batch_info['batch_session_id'],
#                             preset_name,
#                             current_inputs
#                         )
#                         ctx.batch_service.update_item_preset(
#                             batch_info['batch_session_id'],
#                             session['source_batch_item_id'],
#                             preset_name
#                         )
                        
#                         # Update results if available
#                         if hasattr(calc_screen, 'last_output') and calc_screen.last_output:
#                             ctx.batch_service.update_batch_item_results(
#                                 session['source_batch_item_id'], 
#                                 calc_screen.last_output
#                             )
                    
#                     ui.navigate.to('/')
                
#                 ui.button('Save & Close', icon='save', on_click=save_and_close).props('outline')

#                 # Batch navigation at the end with label and spacing
#                 if is_from_batch and batch_info:
#                     # Add some spacing
#                     ui.space().classes('w-8')
#                     ui.separator().props('vertical')
                    
#                     # Label for batch navigation
#                     ui.label('Batch Files:').classes('text-xs text-gray-600 font-semibold')
                    
#                     prev_item = ctx.batch_service.get_adjacent_batch_item(
#                         batch_info['batch_session_id'], 
#                         batch_info['id'], 
#                         -1
#                     )
#                     next_item = ctx.batch_service.get_adjacent_batch_item(
#                         batch_info['batch_session_id'], 
#                         batch_info['id'], 
#                         1
#                     )
                    
#                     # Fix navigation to force page reload
#                     def navigate_to_batch_item_reload(batch_session_id, item_id):
#                         """Navigate with page reload."""
#                         new_session_id = ctx.batch_service.open_batch_item_in_session(batch_session_id, item_id)
#                         # Force page reload with JavaScript
#                         ui.run_javascript(f'window.location.href = "/corrosion/lml/session/{new_session_id}/calc"')
                    
#                     if prev_item:
#                         ui.button(icon='navigate_before').props('flat round').tooltip('Previous File').on(
#                             'click', lambda: navigate_to_batch_item_reload(
#                                 batch_info['batch_session_id'], prev_item['id']
#                             )
#                         )
#                     else:
#                         # Disabled placeholder
#                         ui.button(icon='navigate_before').props('flat round disabled').tooltip('No previous file')
                    
#                     # Current file indicator
#                     ui.label(batch_info['filename']).classes('text-xs font-medium')
                    
#                     if next_item:
#                         ui.button(icon='navigate_next').props('flat round').tooltip('Next File').on(
#                             'click', lambda: navigate_to_batch_item_reload(
#                                 batch_info['batch_session_id'], next_item['id']
#                             )
#                         )
#                     else:
#                         # Disabled placeholder
#                         ui.button(icon='navigate_next').props('flat round disabled').tooltip('No next file')
                        
#     # Warning if grid changed
#     if grid_changed:
#         with ui.element('div').classes(CONTAINER_CLASS):
#             with ui.card().classes('w-full mb-3 bg-yellow-50 border-yellow-300'):
#                 with ui.row().classes('items-center gap-3'):
#                     ui.icon('warning', size='lg').classes('text-yellow-600')
#                     ui.label(
#                         'Grid data has changed since last calculation. '
#                         'Previous results are shown but may not be accurate. '
#                         'Please run Calculate again.'
#                     ).classes('text-sm')
    
#     # Analysis Selection
#     # ---------- Analysis Selection ----------
#     # with ui.card().classes('w-full mx-3 mb-3'):
#     with ui.element('div').classes(CONTAINER_CLASS):
#         with ui.card().classes('w-full mb-3'):
#             with ui.row().classes('items-center justify-between p-2'):
#                 ui.label('Select Analyses to Run').classes('text-sm font-semibold')
#                 with ui.row().classes('gap-4'):
#                     analysis_toggles = {
#                         'collapse': ui.checkbox('Collapse', value=True),
#                         'burst': ui.checkbox('Burst', value=True),
#                         'cf_bottom': ui.checkbox('CF Bottom', value=True),
#                         'cf_top': ui.checkbox('CF Top', value=True),
#                     }

#                     ui.separator().props('vertical')
#                     cf_sensitivity_checkbox = ui.checkbox('Sensitivity (Global CF)', value=False)
        
#     # ---------- Navigation Tabs (5 tabs total) ----------
#     tab_refs = {}
#     tabs_container = ui.element('div').classes('w-full')
#     tabs_container.visible = False  # Initially hidden until calculation

#     with tabs_container:
#         with ui.tabs().classes('w-full') as tabs:
#             tab_overview = ui.tab('Overview', icon='dashboard')
#             tab_refs['overview'] = tab_overview
            
#             tab_collapse = ui.tab('Collapse', icon='compress')
#             tab_refs['collapse'] = tab_collapse
#             tab_collapse.visible = False
            
#             tab_burst = ui.tab('Burst', icon='expand')
#             tab_refs['burst'] = tab_burst
#             tab_burst.visible = False
            
#             tab_cf_bottom = ui.tab('CF Bottom', icon='south')
#             tab_refs['cf_bottom'] = tab_cf_bottom
#             tab_cf_bottom.visible = False
            
#             tab_cf_top = ui.tab('CF Top', icon='north')
#             tab_refs['cf_top'] = tab_cf_top
#             tab_cf_top.visible = False

#         # with ui.tab_panels(tabs, value=tab_overview).classes('w-full'):
#         with ui.tab_panels(tabs, value=tab_overview).classes('w-full') as tab_panels:
            
#             # ---------- OVERVIEW TAB ----------
#             with ui.tab_panel(tab_overview):
#                 # ... existing 3-column layout ...
#                 pass
            
#             # ---------- COLLAPSE TAB ----------
#             with ui.tab_panel(tab_collapse).style('padding: 16px 0'):
#                 # with ui.column().classes('w-full '):
#                 with ui.element('div').classes(CONTAINER_CLASS): 
#                     # Analysis-specific row
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} items-stretch'):
#                         # Results cards column (width based on content)
#                         results_column = ui.column().classes(f'shrink-0 {COLUMN_GAP_X}')
#                         results_column.style(f'width: {RESULTS_COLUMN_WIDTH}') 
#                         with results_column:
#                             with ui.card().classes('w-full'):
#                                 ui.label('Collapse Analysis').classes('font-semibold mb-2')
#                                 with ui.column().classes('w-full'):
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Collapse Pressure:').classes('text-sm')
#                                         collapse_pressure_lbl = ui.label('-').classes('font-mono')
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Axial Tension:').classes('text-sm')
#                                         collapse_tension_lbl = ui.label('-').classes('font-mono')
                            
#                             with ui.card().classes('w-full'):
#                                 ui.label('Results').classes('font-semibold mb-2')
#                                 collapse_rl_lbl = ui.label('-').classes('text-3xl font-bold text-blue-600')
#                                 ui.label('years remaining life').classes('text-sm text-gray-500')
                                
#                                 ui.separator().classes('my-1')
                                
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('Safety Factor:').classes('text-sm')
#                                     collapse_sf_lbl = ui.label('-').classes('font-mono')
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('MAWPr:').classes('text-sm')
#                                     collapse_mawpr_lbl = ui.label('-').classes('font-mono')
                        
#                         # Chart column (flexible width)
#                         with ui.column().classes(f'{CHART_COLUMN_CLASS} flex'):
#                             collapse_chart_container = ui.card().classes('w-full h-full flex-1')
                    
#                     # Window details row (aligned with chart above)
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} mt-6'):
#                         # Spacer to align with cards column
#                         spacer = ui.element('div').classes('shrink-0')
#                         spacer.style(f'width: {RESULTS_COLUMN_WIDTH}')
                        
#                         # Window details (same width as chart)
#                         with ui.column().classes(CHART_COLUMN_CLASS):
#                             collapse_window_details = ui.card().classes('w-full')
#                             collapse_window_details.style('display: none')
#                             with collapse_window_details:
#                                 collapse_window_container = ui.column().classes('gap-3')
                
#                 analysis_ui_refs['collapse'] = {
#                     'chart_container': collapse_chart_container,
#                     'rl_lbl': collapse_rl_lbl,
#                     'sf_lbl': collapse_sf_lbl,
#                     'mawpr_lbl': collapse_mawpr_lbl,
#                     'pressure_lbl': collapse_pressure_lbl,
#                     'tension_lbl': collapse_tension_lbl,
#                     'window_details': collapse_window_details,
#                     'window_container': collapse_window_container
#                 }
            
#             # ---------- BURST TAB ----------
#             # ---------- BURST TAB ----------
#             with ui.tab_panel(tab_burst).style('padding: 16px 0'):
#                 with ui.element('div').classes(CONTAINER_CLASS):
#                     # Analysis-specific row
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} items-stretch'):
#                         # Results cards column - FIXED WIDTH
#                         results_column = ui.column().classes(f'shrink-0 {COLUMN_GAP_X}')
#                         results_column.style(f'width: {RESULTS_COLUMN_WIDTH}') 
#                         with results_column:
#                             with ui.card().classes('w-full'):
#                                 ui.label('Burst Analysis').classes('font-semibold mb-2')
#                                 with ui.column().classes('w-full'):
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Design Pressure:').classes('text-sm')
#                                         burst_pressure_lbl = ui.label('-').classes('font-mono')
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('RSFa:').classes('text-sm')
#                                         burst_rsfa_lbl = ui.label('-').classes('font-mono')
                            
#                             with ui.card().classes('w-full'):
#                                 ui.label('Results').classes('font-semibold mb-2')
#                                 burst_rl_lbl = ui.label('-').classes('text-3xl font-bold text-red-600')
#                                 ui.label('years remaining life').classes('text-sm text-gray-500')
                                
#                                 ui.separator().classes('my-1')
                                
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('RSF min:').classes('text-sm')
#                                     burst_rsf_lbl = ui.label('-').classes('font-mono')
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('RSFa limit:').classes('text-sm')
#                                     burst_rsfa_limit_lbl = ui.label('-').classes('font-mono')
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('MAWP:').classes('text-sm')
#                                     burst_mawp_lbl = ui.label('-').classes('font-mono')
                        
#                         # Chart column
#                         with ui.column().classes(f'{CHART_COLUMN_CLASS} flex'):
#                             burst_chart_container = ui.card().classes('w-full h-full flex-1')
                    
#                     # Window details row
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} mt-6'):
#                         # Spacer
#                         spacer = ui.element('div').classes('shrink-0')
#                         spacer.style(f'width: {RESULTS_COLUMN_WIDTH}')
                        
#                         # Window details
#                         with ui.column().classes(CHART_COLUMN_CLASS):
#                             burst_window_details = ui.card().classes('w-full')
#                             burst_window_details.style('display: none')
#                             with burst_window_details:
#                                 burst_window_container = ui.column().classes('gap-3')
                
#                 analysis_ui_refs['burst'] = {
#                     'chart_container': burst_chart_container,
#                     'rl_lbl': burst_rl_lbl,
#                     'rsf_lbl': burst_rsf_lbl,
#                     'rsfa_limit_lbl': burst_rsfa_limit_lbl,
#                     'mawp_lbl': burst_mawp_lbl,
#                     'pressure_lbl': burst_pressure_lbl,
#                     'rsfa_lbl': burst_rsfa_lbl,
#                     'window_details': burst_window_details,
#                     'window_container': burst_window_container
#                 }

            
#             # ---------- CF BOTTOM TAB ----------
#             with ui.tab_panel(tab_cf_bottom).style('padding: 16px 0'):
#                 with ui.element('div').classes(CONTAINER_CLASS):
#                     # Analysis-specific row
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} items-stretch'):
#                         # Results cards column - FIXED WIDTH
#                         results_column = ui.column().classes(f'shrink-0 {COLUMN_GAP_X}')
#                         results_column.style(f'width: {RESULTS_COLUMN_WIDTH}') 
#                         with results_column:
#                             with ui.card().classes('w-full'):
#                                 ui.label('CF Bottom Analysis').classes('font-semibold mb-2')
#                                 ui.label('von Mises Bottom Loads').classes('text-xs text-gray-500 mb-2')
#                                 with ui.column().classes('w-full'):
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Tension:').classes('text-sm')
#                                         cf_bot_tension_lbl = ui.label('-').classes('font-mono')
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Bending:').classes('text-sm')
#                                         cf_bot_bending_lbl = ui.label('-').classes('font-mono')
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Pressure:').classes('text-sm')
#                                         cf_bot_pressure_lbl = ui.label('-').classes('font-mono')
                            
#                             with ui.card().classes('w-full'):
#                                 ui.label('Results').classes('font-semibold mb-2')
#                                 cf_bot_rl_lbl = ui.label('-').classes('text-3xl font-bold text-green-600')
#                                 ui.label('years remaining life').classes('text-sm text-gray-500')
                                
#                                 ui.separator().classes('my-1')
                                
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('Safety Factor:').classes('text-sm')
#                                     cf_bot_sf_lbl = ui.label('-').classes('font-mono')
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('Max Stress:').classes('text-sm')
#                                     cf_bot_stress_lbl = ui.label('-').classes('font-mono')
                        
#                         # Chart column
#                         with ui.column().classes(f'{CHART_COLUMN_CLASS} flex'):
#                             cf_bot_chart_container = ui.card().classes('w-full h-full flex-1')
                    
#                     # Window details row
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} mt-6'):
#                         # Spacer
#                         spacer = ui.element('div').classes('shrink-0')
#                         spacer.style(f'width: {RESULTS_COLUMN_WIDTH}')
                        
#                         # Window details
#                         with ui.column().classes(CHART_COLUMN_CLASS):
#                             cf_bot_window_details = ui.card().classes('w-full')
#                             cf_bot_window_details.style('display: none')
#                             with cf_bot_window_details:
#                                 cf_bot_window_container = ui.column().classes('gap-3')
                
#                 analysis_ui_refs['cf_bottom'] = {
#                     'chart_container': cf_bot_chart_container,
#                     'rl_lbl': cf_bot_rl_lbl,
#                     'sf_lbl': cf_bot_sf_lbl,
#                     'stress_lbl': cf_bot_stress_lbl,
#                     'tension_lbl': cf_bot_tension_lbl,
#                     'bending_lbl': cf_bot_bending_lbl,
#                     'pressure_lbl': cf_bot_pressure_lbl,
#                     'window_details': cf_bot_window_details,
#                     'window_container': cf_bot_window_container
#                 }

            
#             # ---------- CF TOP TAB ----------
#             with ui.tab_panel(tab_cf_top).style('padding: 16px 0'):
#                 with ui.element('div').classes(CONTAINER_CLASS):
#                     # Analysis-specific row
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} items-stretch'):
#                         # Results cards column - FIXED WIDTH
#                         results_column = ui.column().classes(f'shrink-0 {COLUMN_GAP_X}')
#                         results_column.style(f'width: {RESULTS_COLUMN_WIDTH}') 
#                         with results_column:
#                             with ui.card().classes('w-full'):
#                                 ui.label('CF Top Analysis').classes('font-semibold mb-2')
#                                 ui.label('von Mises Top Loads').classes('text-xs text-gray-500 mb-2')
#                                 with ui.column().classes('w-full'):
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Tension:').classes('text-sm')
#                                         cf_top_tension_lbl = ui.label('-').classes('font-mono')
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Bending:').classes('text-sm')
#                                         cf_top_bending_lbl = ui.label('-').classes('font-mono')
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Pressure:').classes('text-sm')
#                                         cf_top_pressure_lbl = ui.label('-').classes('font-mono')
                            
#                             with ui.card().classes('w-full'):
#                                 ui.label('Results').classes('font-semibold mb-2')
#                                 cf_top_rl_lbl = ui.label('-').classes('text-3xl font-bold text-amber-600')
#                                 ui.label('years remaining life').classes('text-sm text-gray-500')
                                
#                                 ui.separator().classes('my-1')
                                
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('Safety Factor:').classes('text-sm')
#                                     cf_top_sf_lbl = ui.label('-').classes('font-mono')
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('Max Stress:').classes('text-sm')
#                                     cf_top_stress_lbl = ui.label('-').classes('font-mono')
                        
#                         # Chart column
#                         with ui.column().classes(f'{CHART_COLUMN_CLASS} flex'):
#                             cf_top_chart_container = ui.card().classes('w-full h-full flex-1')
                    
#                     # Window details row
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} mt-6'):
#                         # Spacer
#                         spacer = ui.element('div').classes('shrink-0')
#                         spacer.style(f'width: {RESULTS_COLUMN_WIDTH}')
                        
#                         # Window details
#                         with ui.column().classes(CHART_COLUMN_CLASS):
#                             cf_top_window_details = ui.card().classes('w-full')
#                             cf_top_window_details.style('display: none')
#                             with cf_top_window_details:
#                                 cf_top_window_container = ui.column().classes('gap-3')
                
#                 analysis_ui_refs['cf_top'] = {
#                     'chart_container': cf_top_chart_container,
#                     'rl_lbl': cf_top_rl_lbl,
#                     'sf_lbl': cf_top_sf_lbl,
#                     'stress_lbl': cf_top_stress_lbl,
#                     'tension_lbl': cf_top_tension_lbl,
#                     'bending_lbl': cf_top_bending_lbl,
#                     'pressure_lbl': cf_top_pressure_lbl,
#                     'window_details': cf_top_window_details,
#                     'window_container': cf_top_window_container
#                 }

#     def create_chart_if_needed(analysis_type: str):
#         """Create chart when tab is activated."""
#         print(f"DEBUG: create_chart_if_needed called for {analysis_type}")
        
#         if chart_instances[analysis_type] is not None:
#             print(f"DEBUG: Chart already exists for {analysis_type}")
#             return
        
#         refs = analysis_ui_refs[analysis_type]
#         container = refs.get('chart_container')
#         if not container:
#             print(f"ERROR: No container for {analysis_type}")
#             return
        

#         # Get data if available
#         x_data = []
#         y_data = []
#         sensitivity_y_data = []  # For sensitivity series
#         has_sensitivity = False
        
#         if analysis_type in window_results_storage and window_results_storage[analysis_type]:
#             windows = window_results_storage[analysis_type]
#             x_data = [f"{w['position_mm']:.1f}" for w in windows]
#             y_data = [w['remaining_life'] for w in windows]
            
#             # Check for sensitivity data (for CF analyses)
#             if analysis_type in ['cf_bottom', 'cf_top']:
#                 for window in windows:
#                     if window.get('sensitivity'):
#                         sens = window['sensitivity']
#                         # Check if it's a dataclass or dict
#                         if hasattr(sens, 'critical_remaining_life'):  # It's a dataclass
#                             sensitivity_y_data.append(sens.critical_remaining_life)
#                             has_sensitivity = True
#                         elif isinstance(sens, dict) and 'critical_remaining_life' in sens:  # It's a dict
#                             sensitivity_y_data.append(sens['critical_remaining_life'])
#                             has_sensitivity = True
#                         else:
#                             sensitivity_y_data.append(window['remaining_life'])
#                     else:
#                         # If no sensitivity for this window, use base value
#                         sensitivity_y_data.append(window['remaining_life'])
        
#         # Chart configs
#         chart_configs = {
#             'collapse': {'color': '#3b82f6', 'name': 'Collapse Profile'},
#             'burst': {'color': '#ef4444', 'name': 'Burst Profile'},
#             'cf_bottom': {'color': '#10b981', 'name': 'CF Bottom Profile'},
#             'cf_top': {'color': '#f59e0b', 'name': 'CF Top Profile'}
#         }
        
#         config = chart_configs[analysis_type]
        
#         # Create chart in container
#         with container:
#             container.clear()
#             ui.label(config['name']).classes('font-semibold mb-2')
            
#             # Build chart options
#             chart_options = {
#                 'tooltip': {'trigger': 'axis'},
#                 'grid': {'left': 60, 'right': 30, 'top': 60, 'bottom': 60},
#                 'xAxis': {
#                     'type': 'category',
#                     'name': 'Longitudinal Distance (mm)',
#                     'nameLocation': 'middle',
#                     'nameGap': 35,
#                     'data': x_data
#                 },
#                 'yAxis': {
#                     'type': 'value',
#                     'name': 'Remaining Life (years)',
#                     'nameLocation': 'middle',
#                     'nameGap': 40
#                 },
#                 'series': [{
#                     'name': config['name'],
#                     'type': 'line',
#                     'data': y_data,
#                     'itemStyle': {'color': config['color']},
#                     'lineStyle': {'width': 2},
#                     'areaStyle': {'opacity': 0.1}
#                 }]
#             }
            
#             # Add sensitivity series if available
#             if sensitivity_y_data and has_sensitivity:
#                 chart_options['series'].append({
#                     'name': 'Sensitivity (Max RL)',
#                     'type': 'line',
#                     'data': sensitivity_y_data,
#                     'lineStyle': {
#                         'width': 2,
#                         'type': 'dashed',
#                         'color': '#ff6b6b'
#                     },
#                     'itemStyle': {'color': '#ff6b6b'},
#                     'symbol': 'diamond',
#                     'symbolSize': 4
#                 })
                
#                 # Add legend
#                 chart_options['legend'] = {
#                     'data': [config['name'], 'Sensitivity (Max RL)'],
#                     'top': 10
#                 }
                
#                 print(f"DEBUG: Added sensitivity series with {len(sensitivity_y_data)} points")
#                 print(f"  Base RL range: {min(y_data):.1f} - {max(y_data):.1f}")
#                 print(f"  Sens RL range: {min(sensitivity_y_data):.1f} - {max(sensitivity_y_data):.1f}")
            
#             chart = ui.echart(chart_options).classes('w-full h-full')
            
#             # Store instance
#             chart_instances[analysis_type] = chart
#             refs['chart'] = chart
            
#             # Set up click handler
#             def make_click_handler(a_type):
#                 return lambda e: _handle_chart_click(a_type, e.args if hasattr(e, 'args') else e)
            
#             chart.on('series_click', make_click_handler(analysis_type))
            
#             # Set up actual click events after chart is ready
#             def setup_events():
#                 setup_chart_click_events(chart, analysis_type)
            
#             ui.timer(0.5, setup_events, once=True)
            

#     def on_tab_change():
#         """Create chart when tab becomes visible."""
#         current = tabs.value
#         print(f"DEBUG: Tab changed to {current}")
        
#         # Compare to string values, not tab objects
#         if current == 'Collapse':
#             print("DEBUG: Activating Collapse tab")
#             create_chart_if_needed('collapse')
#         elif current == 'Burst':
#             print("DEBUG: Activating Burst tab")
#             create_chart_if_needed('burst')
#         elif current == 'CF Bottom':
#             print("DEBUG: Activating CF Bottom tab")
#             create_chart_if_needed('cf_bottom')
#         elif current == 'CF Top':
#             print("DEBUG: Activating CF Top tab")
#             create_chart_if_needed('cf_top')
#         elif current == 'Overview':
#             print("DEBUG: Overview tab selected")
#         else:
#             print(f"DEBUG: Unknown tab value: {current}")

#     # Register the handler
#     tabs.on('update:model-value', on_tab_change)
    
#     def _update_individual_charts(out: Dict[str, Any]) -> None:
#         """Update charts if they exist, and always update labels."""
        
#         run_analyses = _last_run_analyses.get('analyses', {})
#         if not run_analyses:
#             run_analyses = {'collapse': True, 'burst': True, 'cf_bottom': True, 'cf_top': True}
        
#         # Update each analysis type
#         for analysis_type in ['collapse', 'burst', 'cf_bottom', 'cf_top']:
#             if not run_analyses.get(analysis_type, False):
#                 continue
                
#             refs = analysis_ui_refs.get(analysis_type, {})
#             if not refs:
#                 continue
                
#             # Update chart if it exists
#             if chart_instances[analysis_type] and analysis_type in window_results_storage:
#                 windows = window_results_storage[analysis_type]
#                 if windows:
#                     x_data = [f"{w['position_mm']:.1f}" for w in windows]
#                     y_data = [w['remaining_life'] for w in windows]
                    
#                     chart = chart_instances[analysis_type]
#                     chart.options['xAxis']['data'] = x_data
#                     chart.options['series'][0]['data'] = y_data
#                     chart.update()
            
#             # Update labels
#             if analysis_type in window_results_storage and window_results_storage[analysis_type]:
#                 windows = window_results_storage[analysis_type]
#                 if windows:
#                     min_rl = min(w['remaining_life'] for w in windows)
#                     critical = next(w for w in windows if w['remaining_life'] == min_rl)
                    
#                     # Update labels based on analysis type
#                     if analysis_type == 'collapse':
#                         if 'rl_lbl' in refs and refs['rl_lbl']:
#                             refs['rl_lbl'].set_text(f"{critical['remaining_life']:.1f}")
#                         if 'sf_lbl' in refs and refs['sf_lbl']:
#                             refs['sf_lbl'].set_text(f"{critical.get('safety_factor', 0):.3f}")
#                         if 'mawpr_lbl' in refs and refs['mawpr_lbl']:
#                             refs['mawpr_lbl'].set_text(f"{critical.get('mawpr_psi', 0):.1f} psi")
                    
#                     elif analysis_type == 'burst':
#                         if 'rl_lbl' in refs and refs['rl_lbl']:
#                             refs['rl_lbl'].set_text(f"{critical['remaining_life']:.1f}")
#                         if 'rsf_lbl' in refs and refs['rsf_lbl']:
#                             refs['rsf_lbl'].set_text(f"{critical.get('rsf_min', 0):.3f}")
#                         if 'rsfa_limit_lbl' in refs and refs['rsfa_limit_lbl']:
#                             refs['rsfa_limit_lbl'].set_text(f"{critical.get('rsfa_limit', 0):.3f}")
#                         if 'mawp_lbl' in refs and refs['mawp_lbl']:
#                             refs['mawp_lbl'].set_text(f"{critical.get('mawp_psi', 0):.1f} psi")
                    
#                     elif analysis_type == 'cf_bottom':
#                         if 'rl_lbl' in refs and refs['rl_lbl']:
#                             refs['rl_lbl'].set_text(f"{critical['remaining_life']:.1f}")
#                         if 'sf_lbl' in refs and refs['sf_lbl']:
#                             refs['sf_lbl'].set_text(f"{critical.get('safety_factor', 0):.3f}")
#                         if 'stress_lbl' in refs and refs['stress_lbl']:
#                             refs['stress_lbl'].set_text(f"{critical.get('max_stress_mpa', 0):.1f} MPa")
#                         if 'tension_lbl' in refs and refs['tension_lbl']:
#                             refs['tension_lbl'].set_text(f"{inputs.von_mises_bottom_tension_kips:.1f} kips")
#                         if 'bending_lbl' in refs and refs['bending_lbl']:
#                             refs['bending_lbl'].set_text(f"{inputs.von_mises_bottom_bending_ft_kips:.1f} ft-kips")
#                         if 'pressure_lbl' in refs and refs['pressure_lbl']:
#                             refs['pressure_lbl'].set_text(f"{inputs.von_mises_bottom_pressure_psi:.1f} psi")

#                     elif analysis_type == 'cf_top':
#                         if 'rl_lbl' in refs and refs['rl_lbl']:
#                             refs['rl_lbl'].set_text(f"{critical['remaining_life']:.1f}")
#                         if 'sf_lbl' in refs and refs['sf_lbl']:
#                             refs['sf_lbl'].set_text(f"{critical.get('safety_factor', 0):.3f}")
#                         if 'stress_lbl' in refs and refs['stress_lbl']:
#                             refs['stress_lbl'].set_text(f"{critical.get('max_stress_mpa', 0):.1f} MPa")
#                         if 'tension_lbl' in refs and refs['tension_lbl']:
#                             refs['tension_lbl'].set_text(f"{inputs.von_mises_top_tension_kips:.1f} kips")
#                         if 'bending_lbl' in refs and refs['bending_lbl']:
#                             refs['bending_lbl'].set_text(f"{inputs.von_mises_top_bending_ft_kips:.1f} ft-kips")
#                         if 'pressure_lbl' in refs and refs['pressure_lbl']:
#                             refs['pressure_lbl'].set_text(f"{inputs.von_mises_top_pressure_psi:.1f} psi")
    
#     # Helper functions
#     def filter_grid_by_minimum(grid: list, min_value: Optional[float]) -> tuple[list, int]:
#         """
#         Filter grid values below minimum, replacing with None.
#         Returns: (filtered_grid, count_of_filtered_values)
#         """
#         if min_value is None or min_value <= 0:
#             return grid, 0  # No filtering
        
#         filtered = []
#         filtered_count = 0
        
#         for row in grid:
#             filtered_row = []
#             for val in row:
#                 if val is None:
#                     filtered_row.append(None)
#                 else:
#                     try:
#                         if float(val) < min_value:
#                             filtered_row.append(None)  # Filter out
#                             filtered_count += 1
#                         else:
#                             filtered_row.append(val)
#                     except (TypeError, ValueError):
#                         filtered_row.append(None)  # Invalid values
#                         filtered_count += 1
#             filtered.append(filtered_row)
        
#         return filtered, filtered_count

#     def save_current_inputs():
#         """Save current inputs to session."""
#         data = {k: w.value for k, w in values.items()}
#         data.update(hidden_values)
#         data['analysis_mode'] = 'global' if mode_switch.value else 'local'
#         data['run_cf_sensitivity'] = cf_sensitivity_checkbox.value
#         data['run_collapse'] = analysis_toggles['collapse'].value
#         data['run_burst'] = analysis_toggles['burst'].value
#         data['run_cf_bottom'] = analysis_toggles['cf_bottom'].value
#         data['run_cf_top'] = analysis_toggles['cf_top'].value
        
#         # Ensure start_column is set from the appropriate field based on mode
#         if mode_switch.value and 'global_start_col_points' in values:
#             # In global mode, also save global_start_col_points as start_column
#             data['start_column'] = values['global_start_col_points'].value
#         elif 'start_column' in values:
#             # In local mode, use the start_column field
#             data['start_column'] = values['start_column'].value
            
#         # Add configuration metadata
#         config_metadata = get_configuration_metadata(preset_state, values)
#         data.update(config_metadata)

#         # data['preset_model'] = preset_state.get('selected_model')
#         # data['preset_pipe_type'] = preset_state.get('selected_pipe_type')
#         # data['preset_joint_type'] = preset_state.get('selected_joint_type')

#         # print(f"DEBUG save_current_inputs - saving {len(data)} fields")
#         # print(f"DEBUG preset info being saved:")
#         # print(f"  config_base_model: {data.get('config_base_model')}")
#         # print(f"  config_base_pipe: {data.get('config_base_pipe')}")
#         # print(f"  preset_model: {data.get('preset_model')}")
        
#         # Update session
#         ctx.session_service.update_inputs(session_id, data)

#         # # If from batch, sync back
#         # if is_from_batch and batch_info and inputs_calculated:
#         #     sync_to_batch(data)

#         if is_from_batch and batch_info and not inputs_calculated:
#             # Get current batch item status
#             batch = ctx.batch_service.get_batch_session(batch_info['batch_session_id'])
#             if batch:
#                 item = next((i for i in batch.get('items', []) if i['id'] == session['source_batch_item_id']), None)
#                 if item and item.get('status') == 'complete':
#                     # Mark as pending since inputs changed
#                     ctx.batch_service.update_item_status(
#                         batch_info['batch_session_id'],
#                         session['source_batch_item_id'],
#                         'pending'
#                     )

#         ScreenState.last_saved_values = {k: w.value for k, w in values.items()}
#         ScreenState.is_dirty = False
#         # Clear browser dirty flag
#         ui.run_javascript('window.markClean && window.markClean();')
#         status_lbl.set_text('Inputs saved')
    
#     def sync_to_batch(data):
#         """Sync current inputs back to batch item."""
#         if not is_from_batch or not batch_info:
#             return
        
#         # Create or update preset for this batch item
#         preset_name = f"calc_{session['source_batch_item_id'][:8]}"
#         ctx.batch_service.save_preset(
#             batch_info['batch_session_id'],
#             preset_name,
#             data
#         )
#         ctx.batch_service.update_item_preset(
#             batch_info['batch_session_id'],
#             session['source_batch_item_id'],
#             preset_name
#         )
        
#     # def mark_dirty(*_):
#     #     """Mark form as dirty when inputs change."""
#     #     nonlocal inputs_calculated

#     #     _recompute_derived_inputs()
#     #     _toggle_window_cards()
#     #     status_lbl.set_text('Inputs modified - Calculate to update')
        
#     #     inputs_calculated = False

#     #     # Auto-save inputs after a short delay
#     #     if hasattr(mark_dirty, 'timer'):
#     #         mark_dirty.timer.cancel()
        
#     #     async def delayed_save():
#     #         await asyncio.sleep(2)
#     #         save_current_inputs()
        
#     #     mark_dirty.timer = asyncio.create_task(delayed_save())

#     # def mark_dirty(*_):
#     #     """Mark form as dirty when inputs change."""
#     #     nonlocal inputs_calculated
        
#     #     # CHECK THE FLAG - don't mark dirty during auto-population
#     #     if PopulateState.auto_populating:
#     #         return
        
#     #     _recompute_derived_inputs()
#     #     _toggle_window_cards()
        
#     #     # Update configuration status display
#     #     config_metadata = get_configuration_metadata(preset_state, values)
#     #     if config_metadata['config_display']:
#     #         preset_status.set_text(f'OK Using: {config_metadata["config_display"]}')
        
#     #     status_lbl.set_text('Inputs modified - Calculate to update')
#     #     inputs_calculated = False
        
#     #     # Auto-save after delay
#     #     if hasattr(mark_dirty, 'timer'):
#     #         mark_dirty.timer.cancel()
        
#     #     async def delayed_save():
#     #         await asyncio.sleep(2)
#     #         save_current_inputs()
        
#     #     mark_dirty.timer = asyncio.create_task(delayed_save())

#     def mark_dirty(*_):
#         """Mark form as dirty when inputs change."""
#         nonlocal inputs_calculated
        
#         # Skip during auto-population
#         if ScreenState.is_auto_populating:
#             return
        
#         _recompute_derived_inputs()
#         _toggle_window_cards()
        
#         # Check if actually dirty
#         current_values = {k: w.value for k, w in values.items()}
#         if current_values == ScreenState.last_saved_values:
#             return  # No actual change
        
#         ScreenState.is_dirty = True
#         inputs_calculated = False

        

#         # Update browser dirty flag
#         ui.run_javascript('window.markDirty && window.markDirty();')
        
#         # Update status chip
#         if hasattr(calc_screen, 'update_status'):
#             calc_screen.update_status()

#         # Update configuration status display
#         config_metadata = get_configuration_metadata(preset_state, values)
#         if config_metadata['config_display']:
#             preset_status.set_text(f'OK Using: {config_metadata["config_display"]}')
        
#         status_lbl.set_text('Modified - saving in 2s...')
        
#         # Cancel previous save timer
#         if ScreenState.save_timer:
#             ScreenState.save_timer.cancel()
        
#         # Debounced save
#         async def delayed_save():
#             await asyncio.sleep(2)
#             save_current_inputs()
#             ScreenState.is_dirty = False
#             status_lbl.set_text('All changes saved')
#             ui.run_javascript('window.markClean && window.markClean();')
        
#         ScreenState.save_timer = asyncio.create_task(delayed_save())
    
#     async def on_calculate_async():
#         nonlocal inputs_calculated, grid_changed

#         if not current_grid:
#             ui.notify('No grid data available', type='error')
#             return
        
#         # Gather inputs (keep all this)
        

#         data = {k: w.value for k, w in values.items()}
#         data.update(hidden_values)
#         data['analysis_mode'] = 'global' if mode_switch.value else 'local'
#         data['run_cf_sensitivity'] = cf_sensitivity_checkbox.value
#         data['run_collapse'] = analysis_toggles['collapse'].value
#         data['run_burst'] = analysis_toggles['burst'].value
#         data['run_cf_bottom'] = analysis_toggles['cf_bottom'].value
#         data['run_cf_top'] = analysis_toggles['cf_top'].value

#         # config_metadata = get_configuration_metadata(preset_state, values)
#         # data.update(config_metadata)

#         min_real = values['minimum_real_value_mm'].value
#         filtered_grid, filtered_count = filter_grid_by_minimum(current_grid, min_real)

#         if filtered_count > 0:
#             ui.notify(f'Filtered {filtered_count} values below {min_real:.3f} mm', 
#                     type='info', timeout=3000)
        
#         c_auto = _derive_c_mm(
#             filtered_grid,
#             float(values['external_diameter_in'].value or 0.0),
#             float(values['internal_diameter_in'].value or 0.0),
#             float(values['nominal_wall_in'].value or 0.0)
#         )
        
#         # Add it to the inputs
#         data['c_auto'] = c_auto

#         run_analyses = {
#             'collapse': analysis_toggles['collapse'].value,
#             'burst': analysis_toggles['burst'].value,
#             'cf_bottom': analysis_toggles['cf_bottom'].value,
#             'cf_top': analysis_toggles['cf_top'].value,
#         }
        
#         _last_run_analyses['analyses'] = run_analyses
        
#         # Update UI
#         status_lbl.set_text('Calculating…')
#         calc_btn.disable()
#         pb.set_value(0.02)
        
#         # Progress handling
#         def _progress(frac: float, label: str = '') -> None:
#             try:
#                 prog_q.put_nowait((max(0.0, min(1.0, float(frac))), label or ''))
#             except Exception:
#                 pass
        
#         # Progress monitor (keep this)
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
#             # CALL SERVICE - it does everything
#             analysis_id, out = await asyncio.to_thread(
#                 ctx.analysis_service.run_analysis,
#                 analysis_type='corrosion_lml',
#                 session_id=session_id,
#                 dataset_id=session['dataset_id'],
#                 inputs=data,
#                 grid_data=filtered_grid,
#                 progress_callback=_progress,
#                 run_analyses=run_analyses,
#                 batch_item_id=session.get('source_batch_item_id') 
#             )

#             out['filtered_values_count'] = filtered_count
#             out['minimum_real_value_mm'] = min_real

#             calc_screen.last_analysis_id = analysis_id

#         finally:
#             drain_task.cancel()
        
#         pb.set_value(1.0)
        
#         # ✅ SAVE CHECKPOINT
#         current_dataset_hash = ctx.datasets.get_hash(session['dataset_id'])
#         ctx.session_service.update_session(session_id, {
#             'grid_hash': current_dataset_hash
#         })
#         session['grid_hash'] = current_dataset_hash
        
#         # Display results
#         push_results(out)
#         _update_lml_table_and_chart(out)
        
#         # Store window results
#         if 'windows' in out:
#             window_results_storage.clear()
#             for analysis_type in ['collapse', 'burst', 'cf_bottom', 'cf_top']:
#                 if analysis_type in out['windows']:
#                     window_results_storage[analysis_type] = out['windows'][analysis_type]
        
#         _update_individual_charts(out)
        
#         # Show tabs
#         tabs_container.visible = True
#         tab_refs['overview'].visible = True
#         # for key, toggle in analysis_toggles.items():
#         #     if toggle.value:
#         #         tab_refs[key].visible = True
#         for key, toggle in analysis_toggles.items():
#             tab_refs[key].visible = toggle.value 
        
#         calc_screen.last_output = out
        
#         # Done!
#         status_lbl.set_text('Up to date')
#         if hasattr(calc_screen, 'update_status'):
#             calc_screen.update_status()
#         calc_btn.enable()
#         inputs_calculated = True
#         grid_changed = False
#         ui.notify('Calculation complete', type='positive')
#         ScreenState.is_dirty = False
#         ui.run_javascript('window.markClean && window.markClean();')

#         refreshed_session = ctx.session_service.get_session(session_id)
#         session.update(refreshed_session)  

#         if hasattr(calc_screen, 'update_status'):
#             calc_screen.update_status()

#         # Update batch item if from batch
#         if is_from_batch and batch_info:
#             # Mark as complete
#             ctx.batch_service.update_item_status(
#                 batch_info['batch_session_id'],
#                 session['source_batch_item_id'],
#                 'complete'
#             )
#             # Update results
#             if out:
#                 ctx.batch_service.update_batch_item_results(
#                     session['source_batch_item_id'], 
#                     out
#                 )

#         # if is_from_batch and batch_info and out:
#         #     ctx.batch_service.update_batch_item_results(
#         #         session['source_batch_item_id'], 
#         #         out
#         #     )
#         #     print(f"DEBUG: Updated batch item {session['source_batch_item_id']} with new results")

#     def _derive_c_mm(grid: list[list[float]] | None,
#                     ext_in: float, int_in: float, t_nom_in: float,
#                     default_bins: int = 64) -> float:
#         """Arc length per circumferential bin at the inner wall."""
#         if (int_in or 0) > 0:
#             d_in_mm = float(int_in) * MM_PER_IN
#         else:
#             d_in_mm = max(0.0, (float(ext_in) - 2.0 * float(t_nom_in)) * MM_PER_IN)

#         if grid and len(grid) and len(grid[0]):
#             n_rows, n_cols = len(grid), len(grid[0])
#             N = min(n_rows, n_cols)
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

#     # ---------- layout (two columns) ----------
#     # with ui.element('div').classes('w-full max-w-[1920px] mx-auto'):
#     with ui.element('div').classes(CONTAINER_CLASS):
#         # with ui.row().classes('w-full gap-6 px-3 mt-2 items-start flex-wrap'):
#         with ui.row().classes(f'w-full {COLUMN_GAP_X} items-start'):
            
#             # COL 1: INPUTS
#             # with ui.column().classes('basis-[560px] shrink-0 max-w-full gap-3'):
#             # COL 1: INPUTS (fixed width)
#             input_column = ui.column().classes('w-[35%] shrink-0 gap-3')
#             with input_column:
#                 preset_state = {
#                     'selected_model': None,
#                     'selected_pipe_type': None,
#                     'selected_joint_type': 'Slick'
#                 }

#                 # CARD 0 - Presets (NEW)
#                 with ui.card().classes('w-full'):
#                     ui.label('Configuration Presets').classes('card-title mb-2')
#                     # ui.label('Select manufacturer and configuration to auto-populate fields').classes('text-xs text-gray-500 mb-3')
                    
#                     with ui.row().classes('gap-3 w-full items-end'):
#                         # Manufacturer/Model selection
#                         model_select = ui.select(
#                             get_manufacturers(),
#                             label='Riser Model',
#                             value=None,
#                             clearable=True,
#                             on_change=lambda e: on_model_change(e.value)
#                         ).props('outlined dense').classes('flex-1')
#                         model_select.tooltip('Select manufacturer model to load presets')
                        
#                         # Pipe type selection (hidden initially)
#                         pipe_type_select = ui.select(
#                             get_pipe_types(),
#                             label='Pipe Configuration',
#                             value=None,
#                             clearable=True,
#                             on_change=lambda e: on_pipe_type_change(e.value)
#                         ).props('outlined dense').classes('flex-1')
#                         pipe_type_select.visible = False
                        
#                         # Joint type container (will be populated dynamically)
#                         joint_container = ui.element('div').classes('flex-1')
                        
#                     # Status indicator
#                     preset_status = ui.label('').classes('text-sm text-gray-600 italic mt-2')
                    
#                     # Store references for joint selector
#                     joint_select_ref = {'widget': None}

#                     # Helper functions for presets
#                     def setup_joint_selector():
#                         """Setup the joint type selector for Main Tube."""
#                         joint_container.clear()
                        
#                         if preset_state['selected_pipe_type'] and requires_joint_selection(preset_state['selected_pipe_type']):
#                             with joint_container:
#                                 joint_select = ui.select(
#                                     get_joint_types(),
#                                     label='Joint Type',
#                                     value=preset_state['selected_joint_type'],
#                                     on_change=lambda e: on_joint_type_change(e.value)
#                                 ).props('outlined dense').classes('w-full')
#                                 joint_select_ref['widget'] = joint_select
                    
#                     def on_model_change(model):
#                         """Handle manufacturer model selection."""
#                         preset_state['selected_model'] = model
                        
#                         if not model:
#                             pipe_type_select.visible = False
#                             preset_status.set_text('')
#                             joint_container.clear()
#                             return
                        
#                         # Check if manufacturer has presets
#                         if not has_presets(model):
#                             preset_status.set_text(f'{model} presets not configured yet')
#                             pipe_type_select.visible = False
#                             return
                        
#                         # Show and update pipe type selector
#                         available_types = get_pipe_types(model)
#                         pipe_type_select.set_options(available_types)
#                         pipe_type_select.set_value(None)
#                         pipe_type_select.visible = True
#                         preset_status.set_text('')  # Clear status when changing model
                    
#                     def on_pipe_type_change(pipe_type):
#                         """Handle pipe type selection - auto-populate fields."""
#                         preset_state['selected_pipe_type'] = pipe_type
                        
#                         if not pipe_type:
#                             joint_container.clear()
#                             return

#                         if ScreenState.is_auto_populating:
#                             return
        
#                         if requires_joint_selection(pipe_type):
#                             # For Main Tube, setup joint selector and auto-populate with default Slick
#                             setup_joint_selector()
#                             # Automatically populate with Slick as default
#                             preset_state['selected_joint_type'] = 'Slick'
#                             auto_populate_fields()
#                         else:
#                             # For other pipe types, clear joint and auto-populate immediately
#                             joint_container.clear()
#                             preset_state['selected_joint_type'] = None
#                             auto_populate_fields()
                    
#                     def on_joint_type_change(joint_type):
#                         """Handle joint type selection."""
#                         preset_state['selected_joint_type'] = joint_type
#                         auto_populate_fields()
                    
#                     def auto_populate_fields():
#                         """Populate all fields from selected preset."""
#                         if not preset_state['selected_model'] or not preset_state['selected_pipe_type']:
#                             return
                        
#                         joint_type = preset_state.get('selected_joint_type') if requires_joint_selection(preset_state['selected_pipe_type']) else None
#                         preset_values = get_preset(preset_state['selected_model'], preset_state['selected_pipe_type'], joint_type)
                        
#                         if not preset_values:
#                             preset_status.set_text(f'No preset for {preset_state["selected_model"]} - {preset_state["selected_pipe_type"]}')
#                             return
                        
#                         # SET FLAG TO TRUE BEFORE POPULATING
#                         ScreenState.is_auto_populating = True
                        
#                         try:
#                             # Apply values to all input fields
#                             applied_count = 0
#                             for key, value in preset_values.items():
#                                 if key in values:
#                                     widget = values[key]
#                                     if hasattr(widget, 'set_value'):
#                                         widget.set_value(value)
#                                     elif hasattr(widget, 'value'):
#                                         widget.value = value
#                                     applied_count += 1
                            
#                             # Update pipe_type dropdown
#                             if 'pipe_type' in values and preset_state['selected_pipe_type']:
#                                 values['pipe_type'].set_value(preset_state['selected_pipe_type'])
                            
#                             # Ensure start_column has default
#                             if 'start_column' not in preset_values and 'start_column' in values:
#                                 values['start_column'].value = 10
                        
#                         finally:
#                             # ALWAYS SET FLAG BACK TO FALSE (even if error occurs)
#                             ScreenState.is_auto_populating = False
                        
#                         # Update status - fresh preset, not modified
#                         config_desc = f"{preset_state['selected_model']} - {preset_state['selected_pipe_type']}"
#                         if joint_type:
#                             config_desc += f" ({joint_type})"
#                         preset_status.set_text(f'OK Loaded: {config_desc}')
                        
#                         # Flash effect
#                         ui.run_javascript('''
#                             document.querySelectorAll('.blue-input').forEach(el => {
#                                 el.style.transition = 'background-color 0.3s';
#                                 el.style.backgroundColor = '#e0f2fe';
#                                 setTimeout(() => {
#                                     el.style.backgroundColor = '';
#                                 }, 500);
#                             });
#                         ''')
                        
#                         # Check if we just changed inputs after having results
#                         nonlocal inputs_calculated
#                         if preserved_results or (hasattr(calc_screen, 'last_output') and calc_screen.last_output):
#                             # We had results but just loaded a new preset
#                             inputs_calculated = False
                            
#                             # Update status chip to show recalc needed
#                             if hasattr(calc_screen, 'update_status'):
#                                 calc_screen.update_status()
                            
#                             # Mark batch item as pending if from batch
#                             if is_from_batch and batch_info:
#                                 batch = ctx.batch_service.get_batch_session(batch_info['batch_session_id'])
#                                 if batch:
#                                     item = next((i for i in batch.get('items', []) if i['id'] == session['source_batch_item_id']), None)
#                                     if item and item.get('status') == 'complete':
#                                         ctx.batch_service.update_item_status(
#                                             batch_info['batch_session_id'],
#                                             session['source_batch_item_id'],
#                                             'pending'
#                                         )
                                        
#                         # Save the fresh preset state
#                         save_current_inputs()

#                 # CARD 1 - Pipe Geometry
#                 with ui.card().classes('w-full'):
#                     ui.label('Pipe Geometry').classes('card-title')
#                     with ui.grid(columns=3).classes('gap-2 w-full'):
#                         # values['pipe_type'] = ui.select(
#                         #     options=['Main Tube', 'Choke/Kill Line', 'Booster Line'],
#                         #     value=inputs.pipe_type, label='Pipe Type'
#                         # ).classes(BLUE)
#                         values['pipe_type'] = ui.select(
#                             options=['Main Tube', 'Choke/Kill Line', 'Booster Line'],
#                             value=inputs.pipe_type, 
#                             label='Pipe Type',
#                             on_change=lambda e: on_manual_pipe_type_change(e.value)
#                         ).classes(BLUE)
                        

#                         values['external_diameter_in'] = ui.number(
#                             value=inputs.external_diameter_in, min=0, step=0.001, 
#                             label='External Diameter (in)'
#                         ).classes(BLUE)
                        
#                         values['internal_diameter_in'] = ui.number(
#                             value=inputs.internal_diameter_in, min=0, step=0.001, 
#                             label='Internal Diameter (in)'
#                         ).classes(BLUE)
                        
#                         values['nominal_wall_in'] = ui.number(
#                             value=inputs.nominal_wall_in, min=0, step=0.001, 
#                             label='Nominal Wall Thickness (in)'
#                         ).classes(BLUE)

#                         # Calculated values (read-only)
#                         values['min_req_wt_mm'] = ui.number(
#                             value=0.0, min=0, label='Min Required WT (mm)'
#                         ).props('readonly').classes('gray-input')
                        
#                         values['reference_wall_thickness_mm'] = ui.number(
#                             value=_round3(inputs.nominal_wall_in * MM_PER_IN), min=0,
#                             label='Reference WT (mm)'
#                         ).props('readonly').classes('gray-input')

#                 # CARD 2 - Material & Corrosion
#                 with ui.card().classes('w-full'):
#                     ui.label('Material Properties').classes('card-title')
#                     with ui.grid(columns=3).classes('gap-2 w-full'):
#                         values['yield_capacity_psi'] = ui.number(
#                             value=inputs.yield_capacity_psi, min=0, step=0.001,
#                             label='Yield Capacity (psi)'
#                         ).classes(BLUE)
                        
#                         values['allowable_stress_psi'] = ui.number(
#                             value=inputs.allowable_stress_psi, min=0, step=0.001,
#                             label='Allowable Stress (psi)'
#                         ).classes(BLUE)
                        
#                         values['weld_efficiency_ec'] = ui.number(
#                             value=inputs.weld_efficiency_ec, min=0, max=1, step=0.001,
#                             label='Weld Efficiency Ec'
#                         ).classes(BLUE)
                        
#                         values['corrosion_rate_lml_mm_per_yr'] = ui.number(
#                             value=inputs.corrosion_rate_lml_mm_per_yr, min=0, step=0.001,
#                             label='Corrosion Rate LML (mm/yr)'
#                         ).classes(BLUE)
                        
#                         values['corrosion_rate_gml_mm_per_yr'] = ui.number(
#                             value=_round3(inputs.corrosion_rate_lml_mm_per_yr), min=0,
#                             label='Corrosion Rate GML (mm/yr)'
#                         ).props('readonly').classes('gray-input')
                        
#                         values['years_service'] = ui.number(
#                             value=inputs.years_service, min=0, step=0.001, 
#                             label='Years of Service'
#                         ).classes(BLUE)

#                 # CARD 3 - Grid Spacing
#                 with ui.card().classes('w-full'):
#                     ui.label('Grid Spacing').classes('card-title')
#                     with ui.grid(columns=2).classes('gap-2 w-full'):
#                         values['s_mm'] = ui.number(
#                             value=inputs.s_mm, min=0, step=0.001, 
#                             label='s - Axial Spacing (mm)'
#                         ).classes(BLUE)
                        
#                         values['c_factor'] = ui.number(
#                             value=inputs.c_factor, min=0, step=0.001,
#                             label='c - Circumferential (mm)'
#                         ).props('readonly').classes('gray-input')

#                 # CARD 4 - Design Loads
#                 with ui.card().classes('w-full'):
#                     ui.label('Design Loads').classes('card-title')
#                     with ui.grid(columns=3).classes('gap-2 w-full'):        
#                         values['collapse_pressure_psi'] = ui.number(
#                             value=inputs.collapse_pressure_psi, min=0, step=0.001,
#                             label='Collapse Pressure (psi)'
#                         ).classes(BLUE)
                        
#                         values['axial_tension_kips'] = ui.number(
#                             value=inputs.axial_tension_kips, min=0, step=0.001,
#                             label='Axial Tension (kips)'
#                         ).classes(BLUE)
                        
#                         values['bending_my_ft_kips'] = ui.number(
#                             value=inputs.bending_my_ft_kips, min=0, step=0.001,
#                             label='Bending Moment M(y) (ft-kips)'
#                         ).classes(BLUE)
                        
#                         values['rsfa'] = ui.number(
#                             value=inputs.rsfa, min=0, max=10, step=0.001, 
#                             label='RSFa'
#                         ).classes(BLUE)

#                 # CARD 5 - von Mises Table (for Circumferential Flaw)
#                 with ui.card().classes('w-full'):
#                     ui.label('Von Mises Loads (Circumferential Flaw)').classes('card-title')
#                     with ui.grid(columns=4).classes('gap-2 w-full'):
#                         ui.label('').classes('muted text-xs')
#                         ui.label('Tension (kips)').classes('muted text-xs')
#                         ui.label('Bending (ft-kips)').classes('muted text-xs')
#                         ui.label('Pressure (psi)').classes('muted text-xs')

#                         ui.label('Top').classes('muted')
#                         values['von_mises_top_tension_kips'] = ui.number(
#                             value=inputs.von_mises_top_tension_kips, min=0, step=0.001
#                         ).classes(BLUE)
#                         values['von_mises_top_bending_ft_kips'] = ui.number(
#                             value=inputs.von_mises_top_bending_ft_kips, min=0, step=0.001
#                         ).classes(BLUE)
#                         values['von_mises_top_pressure_psi'] = ui.number(
#                             value=inputs.von_mises_top_pressure_psi, min=0, step=0.001
#                         ).classes(BLUE)

#                         ui.label('Bottom').classes('muted')
#                         values['von_mises_bottom_tension_kips'] = ui.number(
#                             value=inputs.von_mises_bottom_tension_kips, min=0, step=0.001
#                         ).classes(BLUE)
#                         values['von_mises_bottom_bending_ft_kips'] = ui.number(
#                             value=inputs.von_mises_bottom_bending_ft_kips, min=0, step=0.001
#                         ).classes(BLUE)
#                         values['von_mises_bottom_pressure_psi'] = ui.number(
#                             value=inputs.von_mises_bottom_pressure_psi, min=0, step=0.001
#                         ).classes(BLUE)

#                 # CARD 6 - Hydrostatics
#                 with ui.card().classes('w-full'):
#                     ui.label('Hydrostatics').classes('card-title')
#                     with ui.grid(columns=3).classes('gap-2 w-full'):
#                         values['top_internal_pressure_psi'] = ui.number(
#                             value=inputs.top_internal_pressure_psi, min=0, step=0.001,
#                             label='Top Internal Pressure (psi)'
#                         ).classes(BLUE)
#                         values['internal_mud_ppg'] = ui.number(
#                             value=inputs.internal_mud_ppg, min=0, step=0.001,
#                             label='Internal Mud (ppg)'
#                         ).classes(BLUE)
#                         values['water_depth_ft'] = ui.number(
#                             value=inputs.water_depth_ft, min=0, step=0.001,
#                             label='Water Depth (ft)'
#                         ).classes(BLUE)
                        
#                         # Calculated hydrostatic pressures
#                         values['bottom_internal_pressure_psi'] = ui.number(
#                             value=0.0, min=0,
#                             label='Bottom Internal Pressure (psi)'
#                         ).props('readonly').classes('gray-input')
                        
#                         values['bottom_external_pressure_psi'] = ui.number(
#                             value=0.0, min=0,
#                             label='Bottom External Pressure (psi)'
#                         ).props('readonly').classes('gray-input')
                        
#                         values['differential_pressure_psi'] = ui.number(
#                             value=0.0, min=0,
#                             label='Differential Pressure (psi)'
#                         ).props('readonly').classes('gray-input')

#                 # CARD 7 - WT Data Analysis Options
#                 local_card = ui.card().classes('w-full')
#                 with local_card:
#                     ui.label('WT Data - Local (LML) Options').classes('card-title')
#                     with ui.grid(columns=4).classes('gap-2 w-full'):
#                         values['axial_lml_col_size'] = ui.number(value=30, min=1, step=1,
#                                                                  label='Axial Column Size').classes(BLUE)
#                         values['collapse_lml_col_size'] = ui.number(value=30, min=1, step=1,
#                                                                     label='Collapse Column Size').classes(BLUE)
#                         values['von_mises_lml_col_size'] = ui.number(value=30, min=1, step=1,
#                                                                      label='von Mises Column Size').classes(BLUE)
#                         values['burst_lml_col_size'] = ui.number(value=30, min=1, step=1,
#                                                                  label='Burst Column Size').classes(BLUE)
#                         values['start_column'] = ui.number(
#                             value=inputs.start_column, min=1, step=1,
#                             label='Start Column'
#                         ).classes(BLUE)
                        
#                 global_card = ui.card().classes('w-full')
#                 with global_card:
#                     ui.label('WT Data - Global Options').classes('card-title')
#                     with ui.grid(columns=3).classes('gap-2 w-full'):
#                         values['global_window_points'] = ui.number(
#                             value=30, min=0, step=1, label='Window Size (pts)'
#                         ).classes(BLUE)
#                         values['global_window_step_points'] = ui.number(
#                             value=15, min=0, step=1, label='Step Size (pts)'
#                         ).classes(BLUE)
#                         values['global_start_col_points'] = ui.number(
#                             value=10, min=0, step=1, label='Start Column (pts)'
#                         ).classes(BLUE)
#                         values['minimum_real_value_mm'] = ui.number(
#                             value=inputs.minimum_real_value_mm,
#                             min=0,
#                             step=0.001,
#                             label='Min Real Value (mm)'
#                         ).classes(BLUE)
#                         values['minimum_real_value_mm'].tooltip(
#                             'Optional: Filter out grid values below this threshold'
#                         )


#             # COL 2: CHART and TABLE (rest remains same)
#             # with ui.column().classes('w-[620px] grow max-w-full gap-3'):
#             chart_column = ui.column().classes('flex-1 min-w-0 gap-3')
#             with chart_column:
#                 with ui.card().classes('w-full'):
#                     ui.label('LML / Global Remaining Life Results').classes('card-title')
#                     chart = ui.echart({
#                         'tooltip': {'trigger': 'axis'},
#                         'legend': {'top': 6, 'left': 'center'},
#                         'grid': {'left': 64, 'right': 24, 'top': 64, 'bottom': 44},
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
#                         'series': [],
#                     }).classes('w-full h-[400px]')
#                     _lml_chart_ref['chart'] = chart
#                     chart.update()
#                 # with ui.card().classes('w-full'):
#                 #     ui.label('Minimum Remaining Life Table').classes('card-title')
#                 #     columns = [
#                 #         {'name': 'mode', 'label': 'Failure Mode', 'field': 'mode', 'align': 'left'},
#                 #         {'name': 'rl', 'label': 'Remaining Life (years)', 'field': 'rl', 'align': 'right'},
#                 #         {'name': 'pos', 'label': 'Position (mm)', 'field': 'pos', 'align': 'right'},
#                 #     ]
#                 #     tbl = ui.table(columns=columns, rows=[]).classes('text-[13px]')
#                 #     _lml_tbl_ref['tbl'] = tbl
#                 with ui.card().classes(''):
#                     ui.label('Minimum Remaining Life Table').classes('card-title mb-3')
                    
#                     columns = [
#                         {
#                             'name': 'mode', 
#                             'label': 'Analysis Type', 
#                             'field': 'mode', 
#                             'align': 'left',
#                             'sortable': True
#                         },
#                         {
#                             'name': 'rl', 
#                             'label': 'Remaining Life (years)', 
#                             'field': 'rl', 
#                             'align': 'center',
#                             'sortable': True
#                         },
#                         {
#                             'name': 'pos', 
#                             'label': 'Position (mm)', 
#                             'field': 'pos', 
#                             'align': 'center',
#                             'sortable': True
#                         },
#                     ]
                    
#                     tbl = ui.table(
#                         columns=columns,
#                         rows=[],
#                         row_key='mode'
#                     ).classes('').style('min-width: 500px; min-height: 180px')
                    
#                     # Style the table
#                     tbl.props('flat dense')
                    
#                     # Add color coding for remaining life values
#                     tbl.add_slot('body-cell-rl', '''
#                         <q-td :props="props">
#                             <div class="text-center">
#                                 <span v-if="props.value !== null && props.value !== undefined" 
#                                     :class="{
#                                         'text-red-600 font-bold': props.value < 20,
#                                         'text-amber-600 font-semibold': props.value >= 20 && props.value < 50,
#                                         'text-green-600': props.value >= 50
#                                     }">
#                                     {{ typeof props.value === 'number' ? props.value.toFixed(1) : props.value }}
#                                 </span>
#                                 <span v-else class="text-gray-400">-</span>
#                             </div>
#                         </q-td>
#                     ''')
                    
#                     # Style position column
#                     tbl.add_slot('body-cell-pos', '''
#                         <q-td :props="props">
#                             <div class="text-center font-mono text-sm">
#                                 <span v-if="props.value !== null && props.value !== undefined">
#                                     {{ typeof props.value === 'number' ? props.value.toFixed(1) : props.value }}
#                                 </span>
#                                 <span v-else class="text-gray-400">-</span>
#                             </div>
#                         </q-td>
#                     ''')
                    
#                     # Style the mode column with colored badges
#                     tbl.add_slot('body-cell-mode', '''
#                         <q-td :props="props">
#                             <q-badge 
#                                 :color="props.value === 'Collapse' ? 'blue' :
#                                         props.value === 'Burst' ? 'red' :
#                                         props.value === 'CF Bottom' ? 'green' :
#                                         props.value === 'CF Top' ? 'amber' : 'grey'"
#                                 class="px-2 py-1">
#                                 {{ props.value }}
#                             </q-badge>
#                         </q-td>
#                     ''')
                    
#                     _lml_tbl_ref['tbl'] = tbl





#     # ---------- helpers (visibility & derived fields) ----------
#     def on_mode_change(e):
#         """Handle mode switch changes."""
#         is_global = mode_switch.value
#         # Sync start column values between modes
#         if is_global and 'start_column' in values and 'global_start_col_points' in values:
#             # Switching to global - copy local start_column to global_start_col_points
#             values['global_start_col_points'].value = values['start_column'].value
#         elif not is_global and 'global_start_col_points' in values and 'start_column' in values:
#             # Switching to local - copy global_start_col_points to start_column
#             values['start_column'].value = values['global_start_col_points'].value
            
#         # Toggle card visibility
#         _toggle_window_cards()
#         # Mark form as dirty
#         mark_dirty()
#     # ---------- UNIVERSAL CLICK HANDLERS ----------
#     def _handle_chart_click(analysis_type: str, event_data):
#         """Universal handler for all chart clicks."""
#         try:
#             print(f"DEBUG: Chart click for {analysis_type}, data: {event_data}")
            
#             if not event_data or not isinstance(event_data, dict):
#                 return
            
#             if 'dataIndex' not in event_data:
#                 return
            
#             window_idx = event_data['dataIndex']
            
#             if analysis_type not in window_results_storage:
#                 # return
#                 if hasattr(calc_screen, 'last_analysis_id'):
#                     # Get window storage service
#                     window_storage = ctx.analysis_service.window_storage
                    
#                     # Load this specific window type (20-30ms)
#                     windows = window_storage.load_windows(
#                         calc_screen.last_analysis_id, 
#                         analysis_type
#                     )
                    
#                     # Store in memory for this session
#                     window_results_storage[analysis_type] = windows
            
#             windows = window_results_storage[analysis_type]
#             if window_idx >= len(windows):
#                 return
            
#             window = windows[window_idx]
#             _display_window_details(analysis_type, window)
            
#         except Exception as e:
#             print(f"ERROR in click handler: {e}")
#             import traceback
#             traceback.print_exc()


#     def _display_window_details(analysis_type: str, window: dict):
#         """Universal window details display with elegant design."""
#         try:
#             refs = analysis_ui_refs[analysis_type]
#             if 'window_container' not in refs:
#                 return
                
#             container = refs['window_container']
#             container.clear()
            
#             with container:
#                 # Header with window number, position, and CLOSE BUTTON
#                 with ui.row().classes('items-center justify-between mb-4 w-full'):
#                     # Left side: Window info
#                     with ui.row().classes('items-center gap-4'):
#                         # Window number in colored box
#                         window_num = window.get("window_num", "?")
#                         with ui.element('div').classes('bg-blue-500 text-white px-3 py-1 rounded-lg font-bold'):
#                             ui.label(f'Window {window_num}')
                        
#                         # Position with elegant formatting
#                         position_mm = window.get("position_mm", 0)
#                         ui.label(f'Position: {position_mm:.1f} mm').classes('text-lg font-medium text-gray-700')
                    
#                     # Right side: Close button
#                     def hide_details():
#                         if 'window_details' in refs:
#                             # refs['window_details'].style('display: none')
#                             card = refs['window_details']
#                             card.classes(remove='window-details-entering')
#                             card.classes('window-details-hiding')
#                             # Hide after animation completes
#                             ui.timer(0.3, lambda: card.style('display: none'), once=True)
                    
#                     ui.button(icon='close', on_click=hide_details).props('flat round dense').classes('text-gray-500 hover:text-gray-700')
                
#                 # Create tabs (rest stays the same)
#                 with ui.tabs().classes('w-full') as window_tabs:
#                     grid_tab = ui.tab('Grid', icon='dashboard')
#                     tables_tab = ui.tab('Tables', icon='table_rows')
                
#                 with ui.tab_panels(window_tabs, value=grid_tab).classes('w-full'):
                    
#                     # Grid tab - metrics and grid side by side, centered with adjustable gap
#                     with ui.tab_panel(grid_tab):
#                         with ui.row().classes('w-full justify-center'):
#                             # Adjust gap-12 to change distance between columns (gap-4, gap-8, gap-12, gap-16, etc.)
#                             with ui.row().classes('gap-12').style('max-width: 1400px; width: 100%;'):
#                                 # Left: Metrics (fixed width for square cards)
#                                 with ui.column().style('width: 350px;'):
#                                     metrics = _get_analysis_metrics(analysis_type, window)
#                                     with ui.grid(columns=2).classes('gap-3'):
#                                         for label, value, unit in metrics:
#                                             _create_square_metric_card(label, value, unit)
                                
#                                 # Right: Grid (flexible width)
#                                 with ui.column().classes('flex-1'):
#                                     create_grid_visualization(window)
                    
#                     # Tables tab
#                     with ui.tab_panel(tables_tab):
#                         _add_formatted_tables(analysis_type, window)
            
#             # Show the window details card
#             if 'window_details' in refs:
#                 # refs['window_details'].style('display: block')
#                 card = refs['window_details']
#                 card.classes(remove='window-details-hiding')
#                 card.style('display: block')
#                 card.classes('window-details-card window-details-entering')
#                 ui.timer(0.4, lambda: card.classes(remove='window-details-entering'), once=True)
                
#         except Exception as e:
#             print(f"ERROR in display_window_details: {e}")
#             import traceback
#             traceback.print_exc()
            
#     def _create_square_metric_card(label: str, value: str, unit: str):
#         """Create a square metric card."""
#         with ui.card().classes('p-3').style('width: 120px; height: 120px; display: flex; flex-direction: column; justify-content: center; align-items: center;'):
#             ui.label(label).classes('text-sm text-gray-600 text-center').style('margin: 0 0 -6px 0;')
#             ui.label(value).classes('text-base font-bold text-center').style('margin:0 0 -6px 0;')
#             ui.label(unit).classes('text-sm text-gray-500 text-center').style('margin: 0 0 0 0;')

#     def _add_formatted_tables(analysis_type: str, window: dict):
#         """Add formatted tables with auto-width columns in collapsible containers."""
        
#         def format_number(val):
#             """Format numbers to 3 decimal places."""
#             try:
#                 return f'{float(val):.3f}'
#             except:
#                 return str(val)
        
#         # Determine which tables to show based on analysis type
#         tables_to_show = []
        
#         if analysis_type == 'burst':
#             if window.get('subsection_details'):
#                 tables_to_show.append(('Subsection Details', 'subsection_details'))
#             if window.get('year_summaries'):
#                 tables_to_show.append(('Year Summary', 'year_summaries'))
#         elif analysis_type == 'collapse':
#             if window.get('point_details'):
#                 tables_to_show.append(('Point Details', 'point_details'))
#             if window.get('year_progression'):
#                 tables_to_show.append(('Year Progression', 'year_progression'))
#         elif analysis_type in ['cf_bottom', 'cf_top']:
#             if window.get('year_results'):
#                 tables_to_show.append(('Year Results', 'year_results'))

#             if window.get('sensitivity'):
#                 sens = window['sensitivity']
#                 # Check if it's a dataclass with iterations
#                 if isinstance(sens, dict):
#                     # From Parquet - check if iterations key exists and has data
#                     if 'iterations' in sens and sens['iterations']:
#                         tables_to_show.append(('Sensitivity Analysis', 'sensitivity_iterations'))
#                 elif hasattr(sens, 'iterations'):
#                     # From fresh calc - check if iterations attribute exists and has data
#                     if sens.iterations:
#                         tables_to_show.append(('Sensitivity Analysis', 'sensitivity_iterations'))
        
#         # # Center the tables container
#         # with ui.row().classes('w-full justify-center'):
#         #     with ui.column().classes('gap-4').style('max-width: 1200px; width: 100%;'):
#         #         for title, key in tables_to_show:
#         #             data = window.get(key, [])
#         #             if data:
#         #                 # Collapsible expansion for each table
#         #                 with ui.expansion(title, icon='table_chart').classes('w-full'):
#         #                     _create_auto_width_table(data, format_number)

#         # Center the tables container
#         # with ui.row().classes('w-full justify-center'):
#         #     with ui.column().classes('gap-4').style('max-width: 1200px; width: 100%;'):
#         #         for title, key in tables_to_show:
#         #             if key == 'sensitivity_iterations':
#         #                 # Special handling for sensitivity iterations
#         #                 sens = window.get('sensitivity')
#         #                 if hasattr(sens, 'iterations'):
#         #                     data = sens.iterations
#         #                 else:
#         #                     continue
#         #             else:
#         #                 data = window.get(key, [])
                    
#         #             if data:
#         #                 # Collapsible expansion for each table
#         #                 with ui.expansion(title, icon='table_chart').classes('w-full'):
#         #                     if key == 'sensitivity_iterations':
#         #                         # Special formatting for sensitivity table
#         #                         _create_sensitivity_iterations_table(data)
#         #                     else:
#         #                         _create_auto_width_table(data, format_number)
#         with ui.row().classes('w-full justify-center'):
#             with ui.column().classes('gap-4').style('max-width: 1200px; width: 100%;'):
#                 for title, key in tables_to_show:
#                     if key == 'sensitivity_iterations':
#                         # Special handling for sensitivity iterations
#                         sens = window.get('sensitivity')
#                         if sens:
#                             # Get iterations from either dict or dataclass
#                             if isinstance(sens, dict):
#                                 data = sens.get('iterations', [])
#                             else:
#                                 data = sens.iterations if hasattr(sens, 'iterations') else []
                            
#                             if data:
#                                 with ui.expansion(title, icon='table_chart').classes('w-full'):
#                                     _create_sensitivity_iterations_table(data)
#                     else:
#                         data = window.get(key, [])
#                         if data:
#                             with ui.expansion(title, icon='table_chart').classes('w-full'):
#                                 _create_auto_width_table(data, format_number)

#     # def _create_sensitivity_iterations_table(iterations: list):
#     #     """Create a special table for sensitivity iterations grouped by iteration number."""
#     #     if not iterations:
#     #         return
        
#     #     # Group iterations by iteration number
#     #     from collections import defaultdict
#     #     grouped = defaultdict(list)
#     #     for item in iterations:
#     #         if hasattr(item, 'iteration'):
#     #             grouped[item.iteration].append(item)
        
#     #     # Create container with scroll
#     #     with ui.row().classes('w-full justify-center'):
#     #         with ui.element('div').classes('overflow-auto inline-block').style('max-height: 600px'):
#     #             # Create a summary table first
#     #             with ui.element('div').classes('mb-4'):
#     #                 ui.label('Iteration Summary').classes('font-semibold mb-2')
#     #                 with ui.element('table').classes('table-auto mb-4'):
#     #                     with ui.element('thead'):
#     #                         with ui.element('tr').classes('border-b bg-gray-50'):
#     #                             with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
#     #                                 ui.label('Iteration')
#     #                             with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
#     #                                 ui.label('Loss (mm)')
#     #                             with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
#     #                                 ui.label('Remaining Life')
#     #                             with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
#     #                                 ui.label('Max Stress (MPa)')
#     #                             with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
#     #                                 ui.label('Final SF')
                        
#     #                     with ui.element('tbody'):
#     #                         for iter_num in sorted(grouped.keys()):
#     #                             iter_data = grouped[iter_num]
#     #                             if iter_data:
#     #                                 first = iter_data[0]
#     #                                 last = iter_data[-1]  # Last year data
                                    
#     #                                 with ui.element('tr').classes('border-b hover:bg-gray-50'):
#     #                                     with ui.element('td').classes('px-3 py-2 text-sm'):
#     #                                         ui.label(str(iter_num + 1))
#     #                                     with ui.element('td').classes('px-3 py-2 text-sm'):
#     #                                         ui.label(f"{first.loss_mm:.6f}")
#     #                                     with ui.element('td').classes('px-3 py-2 text-sm font-semibold'):
#     #                                         ui.label(f"{first.remaining_life:.0f}")
#     #                                     # Find max stress across all years for this iteration
#     #                                     max_stress = max((d.maximum_stress for d in iter_data), default=0)
#     #                                     with ui.element('td').classes('px-3 py-2 text-sm'):
#     #                                         ui.label(f"{max_stress:.1f}")
#     #                                     with ui.element('td').classes('px-3 py-2 text-sm'):
#     #                                         ui.label(f"{last.safety_factor:.3f}")
                
#     #             # Detailed year-by-year data (collapsible for each iteration)
#     #             ui.label('Detailed Year-by-Year Results').classes('font-semibold mb-2')
#     #             for iter_num in sorted(grouped.keys()):  # Show first 10 iterations expanded
#     #                 iter_data = grouped[iter_num]
#     #                 if iter_data:
#     #                     loss_mm = iter_data[0].loss_mm if iter_data else 0
#     #                     with ui.expansion(f'Iteration {iter_num + 1} (Loss: {loss_mm:.3f} mm)', 
#     #                                     value=(iter_num < 3)).classes('w-full mb-2'):  # Expand first 3
#     #                         _create_iteration_detail_table(iter_data)


#     def _create_sensitivity_iterations_table(iterations: list):
#         """Create a special table for sensitivity iterations grouped by iteration number."""
#         if not iterations:
#             return
        
#         # Group iterations by iteration number
#         from collections import defaultdict
#         grouped = defaultdict(list)
#         for item in iterations:
#             # Handle both dataclass and dict formats
#             if isinstance(item, dict):
#                 grouped[item['iteration']].append(item)
#             elif hasattr(item, 'iteration'):
#                 grouped[item.iteration].append(item)
        
#         # Create container with scroll
#         with ui.row().classes('w-full justify-center'):
#             with ui.element('div').classes('overflow-auto inline-block').style('max-height: 600px'):
#                 # Create a summary table first
#                 with ui.element('div').classes('mb-4'):
#                     ui.label('Iteration Summary').classes('font-semibold mb-2')
#                     with ui.element('table').classes('table-auto mb-4'):
#                         with ui.element('thead'):
#                             with ui.element('tr').classes('border-b bg-gray-50'):
#                                 with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
#                                     ui.label('Iteration')
#                                 with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
#                                     ui.label('Loss (mm)')
#                                 with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
#                                     ui.label('Remaining Life')
#                                 with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
#                                     ui.label('Max Stress (MPa)')
#                                 with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
#                                     ui.label('Final SF')
                        
#                         with ui.element('tbody'):
#                             for iter_num in sorted(grouped.keys()):
#                                 iter_data = grouped[iter_num]
#                                 if iter_data:
#                                     first = iter_data[0]
#                                     last = iter_data[-1]
                                    
#                                     # Extract values handling both formats
#                                     if isinstance(first, dict):
#                                         loss_mm = first['loss_mm']
#                                         remaining_life = first['remaining_life']
#                                         max_stress = max((d['maximum_stress'] for d in iter_data), default=0)
#                                         final_sf = last['safety_factor']
#                                     else:
#                                         loss_mm = first.loss_mm
#                                         remaining_life = first.remaining_life
#                                         max_stress = max((d.maximum_stress for d in iter_data), default=0)
#                                         final_sf = last.safety_factor
                                    
#                                     with ui.element('tr').classes('border-b hover:bg-gray-50'):
#                                         with ui.element('td').classes('px-3 py-2 text-sm'):
#                                             ui.label(str(iter_num + 1))
#                                         with ui.element('td').classes('px-3 py-2 text-sm'):
#                                             ui.label(f"{loss_mm:.6f}")
#                                         with ui.element('td').classes('px-3 py-2 text-sm font-semibold'):
#                                             ui.label(f"{remaining_life:.0f}")
#                                         with ui.element('td').classes('px-3 py-2 text-sm'):
#                                             ui.label(f"{max_stress:.1f}")
#                                         with ui.element('td').classes('px-3 py-2 text-sm'):
#                                             ui.label(f"{final_sf:.3f}")
                
#                 # Detailed year-by-year data (collapsible for each iteration)
#                 ui.label('Detailed Year-by-Year Results').classes('font-semibold mb-2')
#                 for iter_num in sorted(grouped.keys()):
#                     iter_data = grouped[iter_num]
#                     if iter_data:
#                         # Get loss_mm handling both formats
#                         first = iter_data[0]
#                         if isinstance(first, dict):
#                             loss_mm = first['loss_mm']
#                         else:
#                             loss_mm = first.loss_mm
                        
#                         with ui.expansion(f'Iteration {iter_num + 1} (Loss: {loss_mm:.3f} mm)', 
#                                         value=(iter_num < 3)).classes('w-full mb-2'):
#                             _create_iteration_detail_table(iter_data)

#     def _create_iteration_detail_table(iter_data: list):
#         """Create detailed table for a single iteration."""
#         with ui.element('table').classes('table-auto'):
#             with ui.element('thead'):
#                 with ui.element('tr').classes('border-b bg-gray-50 text-xs'):
#                     headers = ['Year', 'FCAml', 'tc', 'Din_corr', 'Df', 'Groove Length', 
#                             'Rt', 'Ai', 'Aio', 'Lambda', 'Max Stress', 'SF']
#                     for header in headers:
#                         with ui.element('th').classes('px-2 py-1 text-left font-medium'):
#                             ui.label(header)
            
#             with ui.element('tbody'):
#                 for row in iter_data:
#                     # Extract values handling both formats
#                     if isinstance(row, dict):
#                         values = [
#                             str(row['year']),
#                             f"{row['fca_ml']:.3f}",
#                             f"{row['tc']:.3f}",
#                             f"{row['din_corr']:.3f}",
#                             f"{row['df']:.3f}",
#                             f"{row['c_groove_length']:.3f}",
#                             f"{row['rt']:.3f}",
#                             f"{row['ai']:.3f}",
#                             f"{row['aio']:.3f}",
#                             f"{row['lamda_i']:.3f}",
#                             f"{row['maximum_stress']:.1f}",
#                             f"{row['safety_factor']:.3f}"
#                         ]
#                     else:
#                         values = [
#                             str(row.year),
#                             f"{row.fca_ml:.3f}",
#                             f"{row.tc:.3f}",
#                             f"{row.din_corr:.3f}",
#                             f"{row.df:.3f}",
#                             f"{row.c_groove_length:.3f}",
#                             f"{row.rt:.3f}",
#                             f"{row.ai:.3f}",
#                             f"{row.aio:.3f}",
#                             f"{row.lamda_i:.3f}",
#                             f"{row.maximum_stress:.1f}",
#                             f"{row.safety_factor:.3f}"
#                         ]
                    
#                     with ui.element('tr').classes('border-b hover:bg-gray-50 text-xs'):
#                         for value in values:
#                             with ui.element('td').classes('px-2 py-1'):
#                                 ui.label(value)
                                
#     # def _create_iteration_detail_table(iter_data: list):
#     #     """Create detailed table for a single iteration."""
#     #     with ui.element('table').classes('table-auto'):
#     #         with ui.element('thead'):
#     #             with ui.element('tr').classes('border-b bg-gray-50 text-xs'):
#     #                 headers = ['Year', 'FCAml', 'tc', 'Din_corr', 'Df', 'Groove Length', 
#     #                         'Rt', 'Ai', 'Aio', 'Lambda', 'Max Stress', 'SF']
#     #                 for header in headers:
#     #                     with ui.element('th').classes('px-2 py-1 text-left font-medium'):
#     #                         ui.label(header)
            
#     #         with ui.element('tbody'):
#     #             for row in iter_data:
#     #                 with ui.element('tr').classes('border-b hover:bg-gray-50 text-xs'):
#     #                     with ui.element('td').classes('px-2 py-1'):
#     #                         ui.label(str(row.year))
#     #                     with ui.element('td').classes('px-2 py-1'):
#     #                         ui.label(f"{row.fca_ml:.3f}")
#     #                     with ui.element('td').classes('px-2 py-1'):
#     #                         ui.label(f"{row.tc:.3f}")
#     #                     with ui.element('td').classes('px-2 py-1'):
#     #                         ui.label(f"{row.din_corr:.3f}")
#     #                     with ui.element('td').classes('px-2 py-1'):
#     #                         ui.label(f"{row.df:.3f}")
#     #                     with ui.element('td').classes('px-2 py-1'):
#     #                         ui.label(f"{row.c_groove_length:.3f}")
#     #                     with ui.element('td').classes('px-2 py-1'):
#     #                         ui.label(f"{row.rt:.3f}")
#     #                     with ui.element('td').classes('px-2 py-1'):
#     #                         ui.label(f"{row.ai:.3f}")
#     #                     with ui.element('td').classes('px-2 py-1'):
#     #                         ui.label(f"{row.aio:.3f}")
#     #                     with ui.element('td').classes('px-2 py-1'):
#     #                         ui.label(f"{row.lamda_i:.3f}")
#     #                     with ui.element('td').classes('px-2 py-1'):
#     #                         ui.label(f"{row.maximum_stress:.1f}")
#     #                     with ui.element('td').classes('px-2 py-1 font-semibold'):
#     #                         ui.label(f"{row.safety_factor:.3f}")
                        
#     def _create_auto_width_table(data: list, format_func):
#         """Create a table with auto-width columns based on content."""
#         if not data:
#             return
        
#         # Get column headers from first row
#         headers = list(data[0].keys()) if data else []
        
#         # Create centered container for table
#         with ui.row().classes('w-full justify-center'):
#             with ui.element('div').classes('overflow-auto inline-block'):
#                 with ui.element('table').classes('table-auto'):
#                     # Header
#                     with ui.element('thead'):
#                         with ui.element('tr').classes('border-b bg-gray-50'):
#                             for header in headers:
#                                 # Format header nicely (convert snake_case to Title Case)
#                                 formatted_header = header.replace('_', ' ').title()
#                                 with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium text-gray-700'):
#                                     ui.label(formatted_header)
                    
#                     # Body - NO LIMIT on rows
#                     with ui.element('tbody'):
#                         for row in data:
#                             with ui.element('tr').classes('border-b hover:bg-gray-50'):
#                                 for header in headers:
#                                     val = row.get(header, '')
#                                     # Format numbers
#                                     if isinstance(val, (int, float)):
#                                         val = format_func(val)
#                                     with ui.element('td').classes('px-3 py-2 text-sm'):
#                                         ui.label(str(val))

#     def _get_analysis_metrics(analysis_type: str, window: dict) -> list:
#         """Get metrics based on analysis type."""
#         base_metrics = [
#             ('Remaining Life', f'{window.get("remaining_life", 0):.1f}', 'years'),
#             ('Loss', f'{window.get("loss", 0):.3f}', 'mm'),
#             ('Est. Corr. Rate', f'{window.get("estimated_corr_rate", 0):.3f}', 'mm/yr'),
#             ('Reference Thickness', f'{window.get("tr", 0):.3f}', 'mm')
#         ]
        
#         if analysis_type == 'collapse':
#             # Only the single allowable external pressure value
#             specific = [
#                 ('Allowable Ext Pressure', f'{window.get("allowable_collapse_psi", 0):.1f}', 'psi')
#             ]
#         elif analysis_type == 'burst':
#             # Only window-specific lambda (not the other metrics that are in year summaries)
#             specific = [
#                 ('Lambda', f'{window.get("lambda", 0):.3f}', '')
#             ]
#         elif analysis_type in ['cf_bottom', 'cf_top']:
#             # No specific metrics for CF - only base metrics
#             specific = []
#         else:
#             specific = []
        
#         return specific + base_metrics


#     def _create_metric_card(label: str, value: str, unit: str):
#         """Create a metric display card."""
#         with ui.card().classes('p-3'):
#             ui.label(label).classes('text-xs text-gray-500')
#             with ui.row().classes('items-baseline gap-1'):
#                 ui.label(value).classes('text-lg font-semibold')
#                 if unit:
#                     ui.label(unit).classes('text-sm text-gray-500')

#     # def _toggle_window_cards():
#     #     is_global = mode_switch.value
#     #     local_card.visible = not is_global
#     #     global_card.visible = is_global
#     def _toggle_window_cards():
#         """Toggle visibility of Local/Global option cards based on mode."""
#         is_global = mode_switch.value
#         local_card.visible = not is_global
#         global_card.visible = is_global

#     def _recompute_derived_inputs():
#         """Compute derived values that are calculated, not input."""
#         try:
#             # Reference WT = nominal * 25.4
#             ref_wt = round(float(values['nominal_wall_in'].value) * MM_PER_IN, 3)
#             values['reference_wall_thickness_mm'].value = ref_wt

#             # GML mirrors LML
#             values['corrosion_rate_gml_mm_per_yr'].value = round(float(values['corrosion_rate_lml_mm_per_yr'].value), 3)

#             top_internal = float(values['top_internal_pressure_psi'].value or 0.0)
#             mud_ppg = float(values['internal_mud_ppg'].value or 0.0)
#             water_depth = float(values['water_depth_ft'].value or 0.0)
            
#             bottom_internal = top_internal + (mud_ppg * PSI_PER_FT_MUD_PER_PPG * water_depth)
#             bottom_external = PSI_PER_FT_WATER * water_depth
#             differential = bottom_internal - bottom_external
            
#             values['bottom_internal_pressure_psi'].value = round(bottom_internal, 3)
#             values['bottom_external_pressure_psi'].value = round(bottom_external, 3)
#             values['differential_pressure_psi'].value = round(differential, 3)

#             # Auto-calculate c from grid/geometry
#             g = getattr(getattr(ctx, 'state', None), 'grid_mm', None)
#             c_auto = _derive_c_mm(
#                 g,
#                 float(values['external_diameter_in'].value or 0.0),
#                 float(values['internal_diameter_in'].value or 0.0),
#                 float(values['nominal_wall_in'].value or 0.0),
#                 default_bins=int(getattr(inputs, 'lml_row_size', 64) or 64),
#             )
#             values['c_factor'].value = round(c_auto, 3)

#         except Exception:
#             pass

#     def on_manual_pipe_type_change(pipe_type):
#         """Handle manual pipe type changes (not from preset)."""
#         # Update the preset state to reflect manual change
#         preset_state['selected_pipe_type'] = pipe_type
#         # Don't auto-populate, just mark dirty
#         mark_dirty()

#     # def _restore_results(results):
#     #     """Restore calculation results to UI."""
#     #     if results:
#     #         push_results(results)
#     #         _update_lml_table_and_chart(results)
            
#     #         run_analyses = preserved_run_analyses or {
#     #             'collapse': True,
#     #             'burst': True, 
#     #             'cf_bottom': True,
#     #             'cf_top': True
#     #         }
            
#     #         _last_run_analyses['analyses'] = run_analyses
#     #         # Show tabs
#     #         tabs_container.visible = True
#     #         tab_refs['overview'].visible = True
#     #         tab_refs['collapse'].visible = run_analyses.get('collapse', False)
#     #         tab_refs['burst'].visible = run_analyses.get('burst', False)
#     #         tab_refs['cf_bottom'].visible = run_analyses.get('cf_bottom', False)
#     #         tab_refs['cf_top'].visible = run_analyses.get('cf_top', False)

#     #         # Restore window results
#     #         # if 'windows' in results:
#     #         #     window_results_storage.clear()
#     #         #     for analysis_type in ['collapse', 'burst', 'cf_bottom', 'cf_top']:
#     #         #         if analysis_type in results['windows']:
#     #         #             window_results_storage[analysis_type] = results['windows'][analysis_type]

#     #         # if 'windows' not in results and 'analysis_id' in results:
#     #         #     # Windows not in results, they're in Parquet
#     #         #     calc_screen.last_analysis_id = results['analysis_id']
#     #         #     # Don't load windows yet - wait for user click
#     #         # elif 'windows' in results:
#     #         #     # Legacy: windows still in results
#     #         #     window_results_storage.clear()
#     #         #     for analysis_type in ['collapse', 'burst', 'cf_bottom', 'cf_top']:
#     #         #         if analysis_type in results['windows']:
#     #         #             window_results_storage[analysis_type] = results['windows'][analysis_type]

#     #         # Get analysis_id
#     #         if is_from_batch and batch_info and batch_info.get('last_analysis_id'):
#     #             calc_screen.last_analysis_id = batch_info['last_analysis_id']
#     #         elif 'analysis_id' in results:
#     #             calc_screen.last_analysis_id = results['analysis_id']
            
#     #         # SIMPLE FIX: Just load all windows immediately if not present
#     #         if 'windows' not in results and hasattr(calc_screen, 'last_analysis_id'):
#     #             # print(f"Loading all windows from Parquet for analysis {calc_screen.last_analysis_id}")
                
#     #             analysis_dir = Path(f"data/analysis_windows/{calc_screen.last_analysis_id}")
#     #             if analysis_dir.exists():
#     #                 print(f"Found window files: {list(analysis_dir.glob('*.parquet'))}")

#     #             window_storage = ctx.analysis_service.window_storage
                
#     #             # Load all window types at once
#     #             all_windows = window_storage.load_windows(calc_screen.last_analysis_id)
                
#     #             # Store in memory
#     #             for analysis_type in ['collapse', 'burst', 'cf_bottom', 'cf_top']:
#     #                 if analysis_type in all_windows:
#     #                     print(f"Loaded {len(all_windows[analysis_type])} windows for {analysis_type}")
#     #                     should_exist = preserved_run_analyses.get(analysis_type, False)
#     #                     if not should_exist:
#     #                         print(f"WARNING: Loaded {analysis_type} but it shouldn't exist!")

#     #                     window_results_storage[analysis_type] = all_windows[analysis_type]
#     #                     print(f"Loaded {len(all_windows[analysis_type])} windows for {analysis_type}")
            
#     #         elif 'windows' in results:
#     #             # Legacy: windows still in results
#     #             window_results_storage.clear()
#     #             for analysis_type in ['collapse', 'burst', 'cf_bottom', 'cf_top']:
#     #                 if analysis_type in results['windows']:
#     #                     window_results_storage[analysis_type] = results['windows'][analysis_type]

                            

#     #         _update_individual_charts(results)

#     def _restore_results(results):
#         """Restore calculation results to UI."""
#         if results:
#             push_results(results)
#             _update_lml_table_and_chart(results)
            
#             run_analyses = preserved_run_analyses or {
#                 'collapse': True,
#                 'burst': True, 
#                 'cf_bottom': True,
#                 'cf_top': True
#             }
            
#             _last_run_analyses['analyses'] = run_analyses
#             # Show tabs
#             tabs_container.visible = True
#             tab_refs['overview'].visible = True
#             tab_refs['collapse'].visible = run_analyses.get('collapse', False)
#             tab_refs['burst'].visible = run_analyses.get('burst', False)
#             tab_refs['cf_bottom'].visible = run_analyses.get('cf_bottom', False)
#             tab_refs['cf_top'].visible = run_analyses.get('cf_top', False)

#             if 'analysis_id' in results:
#                 # Use the analysis_id from current results (this is the RIGHT one)
#                 calc_screen.last_analysis_id = results['analysis_id']
#                 print(f"DEBUG: Using analysis_id from results: {calc_screen.last_analysis_id}")
#             elif is_from_batch and batch_info and batch_info.get('last_analysis_id'):
#                 # Fallback to batch_info (might be outdated)
#                 calc_screen.last_analysis_id = batch_info['last_analysis_id']
#                 print(f"DEBUG: WARNING - Using analysis_id from batch_info (might be outdated): {calc_screen.last_analysis_id}")
            
#             if 'windows' not in results and hasattr(calc_screen, 'last_analysis_id'):
#                 # Only load windows that should exist
#                 window_storage = ctx.analysis_service.window_storage
                
#                 for analysis_type in ['collapse', 'burst', 'cf_bottom', 'cf_top']:
#                     # Only load if this analysis was actually run
#                     if preserved_run_analyses.get(analysis_type, False):
#                         windows = window_storage.load_windows(calc_screen.last_analysis_id, analysis_type)
#                         if windows:
#                             window_results_storage[analysis_type] = windows
#                             print(f"Loaded {len(windows)} windows for {analysis_type}")
#                     else:
#                         print(f"Skipping {analysis_type} - not run in this analysis")
            
#             # elif 'windows' in results:
#             #     # Legacy: windows still in results
#             #     window_results_storage.clear()
#             #     for analysis_type in ['collapse', 'burst', 'cf_bottom', 'cf_top']:
#             #         if analysis_type in results['windows']:
#             #             window_results_storage[analysis_type] = results['windows'][analysis_type]

                            

#             _update_individual_charts(results)

            
#     # Helper functions for batch navigation
#     def navigate_to_batch_item(ctx, batch_session_id, item_id):
#         """Navigate to a batch item."""
#         session_id = ctx.batch_service.open_batch_item_in_session(batch_session_id, item_id)
#         ui.navigate.to(f'/corrosion/lml/session/{session_id}/calc')

#     def save_session(ctx, session_id):
#         """Save current session state."""
#         # Just notify - batch update happens in on_calculate_async
#         ui.notify('Session saved', type='positive')

#     def sync_to_batch_if_needed():
#         """Sync current state to batch item if this session is from a batch."""
#         if not is_from_batch or not batch_info:
#             return
        
#         # Gather current inputs
#         current_inputs = {k: w.value for k, w in values.items()}
#         current_inputs.update(hidden_values)
        
#         # Save as preset for this batch item
#         preset_name = f"updated_{session['source_batch_item_id'][:8]}"
#         ctx.batch_service.save_preset(
#             batch_info['batch_session_id'],
#             preset_name,
#             current_inputs
#         )
#         ctx.batch_service.update_item_preset(
#             batch_info['batch_session_id'],
#             session['source_batch_item_id'],
#             preset_name
#         )
        
#         # # Update results if available
#         # if hasattr(calc_screen, 'last_output') and calc_screen.last_output:
#         #     ctx.batch_service.update_batch_item_results(
#         #         session['source_batch_item_id'], 
#         #         calc_screen.last_output
#         #     )

#     def _update_lml_table_and_chart(out: Dict[str, float]) -> None:
#         # Get the stored run_analyses

#         # run_analyses = _last_run_analyses.get('analyses', {})
#         # if not run_analyses:
#         #     # Fall back to checking all if not stored
#         #     run_analyses = {
#         #         'collapse': True,
#         #         'burst': True,
#         #         'cf_bottom': True,
#         #         'cf_top': True
#         #     }

#         run_analyses = {
#             'collapse': out.get('min_rl_collapse_years') is not None,
#             'burst': out.get('min_rl_burst_years') is not None,
#             'cf_bottom': out.get('min_rl_cf_bottom_years') is not None,
#             'cf_top': out.get('min_rl_cf_top_years') is not None
#         }
        
#         # Update table
#         tbl = _lml_tbl_ref['tbl']
#         if tbl:
#             mode = (out.get('mode') or out.get('analysis_mode') or '').lower()
#             # if mode == 'global' and isinstance(out.get('windows'), dict):
#             if mode == 'global':
#                 rows = []
#                 # Add Collapse row
#                 if run_analyses.get('collapse', False):
#                     rows.append({
#                         'mode': 'Collapse',
#                         'rl': out.get('min_rl_collapse_years'),
#                         'pos': out.get('min_rl_collapse_pos_mm')
#                     })
                
#                 # Add Burst row
#                 if run_analyses.get('burst', False):
#                     rows.append({
#                         'mode': 'Burst',
#                         'rl': out.get('min_rl_burst_years'),
#                         'pos': out.get('min_rl_burst_pos_mm')
#                     })
                
#                 # Add CF Bottom row
#                 if run_analyses.get('cf_bottom', False):
#                     rows.append({
#                         'mode': 'CF Bottom',
#                         'rl': out.get('min_rl_cf_bottom_years'),
#                         'pos': out.get('min_rl_cf_bottom_pos_mm')
#                     })
                
#                 # Add CF Top row
#                 if run_analyses.get('cf_top', False):
#                     rows.append({
#                         'mode': 'CF Top',
#                         'rl': out.get('min_rl_cf_top_years'),
#                         'pos': out.get('min_rl_cf_top_pos_mm')
#                     })
                    
#             else:  # Local mode
#                 rows = []
                
#                 # In local mode, still show all 4 analyses
#                 if run_analyses.get('collapse', False):
#                     rows.append({
#                         'mode': 'Collapse', 
#                         'rl': out.get('ep_remaining_life_years'), 
#                         'pos': None
#                     })
                
#                 if run_analyses.get('burst', False):
#                     rows.append({
#                         'mode': 'Burst', 
#                         'rl': out.get('ip_remaining_life_years'), 
#                         'pos': None
#                     })
                
#                 if run_analyses.get('cf_bottom', False):
#                     rows.append({
#                         'mode': 'CF Bottom',
#                         'rl': out.get('cf_bottom_remaining_life_years') or out.get('cf_remaining_life_years'),
#                         'pos': None
#                     })
                
#                 if run_analyses.get('cf_top', False):
#                     rows.append({
#                         'mode': 'CF Top',
#                         'rl': out.get('cf_top_remaining_life_years') or out.get('cf_remaining_life_years'),
#                         'pos': None
#                     })

#             # Format the values
#             for r in rows:
#                 if isinstance(r.get('rl'), (float, int)):
#                     r['rl'] = round(float(r['rl']), 1)
#                 else:
#                     r['rl'] = None  # Set to None if no value
                    
#                 if isinstance(r.get('pos'), (float, int)):
#                     r['pos'] = round(float(r['pos']), 1)
#                 else:
#                     r['pos'] = None  # Set to None if no value

#             tbl.rows = rows
#             tbl.update()

        
#         # Update chart with extensive debugging
#         ch = _lml_chart_ref['chart']
#         if not ch:
#             print("ERROR: Chart ref is None")
#             return

#         xs = out.get('positions_mm', []) or []
        
#         # Get series data
#         series_data = {
#             'cf_bottom': out.get('series_cf_bottom_years', []),
#             'collapse': out.get('series_collapse_years', []),
#             'cf_top': out.get('series_cf_top_years', []),
#             'burst': out.get('series_burst_years', [])
#         }
        
#         # Build new series
#         new_series = []
#         series_configs = [
#             ('cf_bottom', 'Tension/BM & Int. Pressure (Bottom)', '#10b981'),
#             ('collapse', 'Collapse Pressure (Longitudinal)', '#3b82f6'),
#             ('cf_top', 'Tension (Top)', '#f59e0b'),
#             ('burst', 'Burst Pressure (Longitudinal, Bottom)', '#ef4444')
#         ]
        
#         for key, name, color in series_configs:
#             if run_analyses.get(key, False) and series_data[key]:
#                 new_series.append({
#                     'type': 'line',
#                     'name': name,
#                     'data': series_data[key],
#                     'showSymbol': True,
#                     'symbol': 'circle',
#                     'smooth': False,
#                     'itemStyle': {'color': color},
#                     'lineStyle': {'width': 2}
#                 })
        
#         # APPROACH 1: Direct modification
#         # Update xAxis data
#         if isinstance(ch.options.get('xAxis'), list):
#             ch.options['xAxis'][0]['data'] = xs
#         else:
#             ch.options['xAxis']['data'] = xs
        
#         # Replace series
#         ch.options['series'] = new_series
        
#         # Force update
#         ch.update()
        
#         # If that doesn't work, try forcing a refresh with a small delay
#         import asyncio
#         async def delayed_update():
#             await asyncio.sleep(0.1)
#             ch.update()
        
#         asyncio.create_task(delayed_update())
    
#     # # Restore saved inputs if available
#     # if preserved_inputs:
#     #     for field_name, ui_element in values.items():
#     #         if field_name in preserved_inputs:
#     #             saved_value = preserved_inputs[field_name]
#     #             if saved_value is not None:
#     #                 ui_element.value = saved_value
        
#     #     # Restore mode
#     #     if preserved_inputs.get('analysis_mode'):
#     #         mode_switch.value = (preserved_inputs['analysis_mode'] == 'global')
        
#     #     # Restore analysis toggles
#     #     for key, toggle in analysis_toggles.items():
#     #         if f'run_{key}' in preserved_inputs:
#     #             toggle.value = preserved_inputs[f'run_{key}']
#     #     if 'run_cf_sensitivity' in preserved_inputs:
#     #         cf_sensitivity_checkbox.value = preserved_inputs['run_cf_sensitivity']

#     #     # Restore preset selections if available
#     #     if preserved_inputs.get('riser_model'):
#     #         preset_state['selected_model'] = preserved_inputs['riser_model']
#     #         model_select.set_value(preserved_inputs['riser_model'])
            
#     #         if preserved_inputs.get('pipe_configuration'):
#     #             preset_state['selected_pipe_type'] = preserved_inputs['pipe_configuration']
                
#     #             # Show pipe type selector
#     #             available_types = get_pipe_types(preserved_inputs['riser_model'])
#     #             pipe_type_select.set_options(available_types)
#     #             pipe_type_select.set_value(preserved_inputs['pipe_configuration'])
#     #             pipe_type_select.visible = True
                
#     #             # Setup joint selector if needed
#     #             if requires_joint_selection(preserved_inputs['pipe_configuration']):
#     #                 preset_state['selected_joint_type'] = preserved_inputs.get('joint_type', 'Slick')
#     #                 setup_joint_selector()
#     #                 # Set the joint value on the widget if it exists
#     #                 if joint_select_ref['widget']:
#     #                     joint_select_ref['widget'].set_value(preset_state['selected_joint_type'])
            
#     #         # Update status
#     #         if preserved_inputs.get('configuration'):
#     #             preset_status.set_text(f'OK Using: {preserved_inputs["configuration"]}')
                
#     #     initial_inputs_snapshot = preserved_inputs.copy()
#     #     inputs_calculated = bool(preserved_results and not grid_changed)

#     # Restore saved inputs if available
#     if preserved_inputs:
#         # FIRST: Set a flag to prevent auto-population during restoration
#         # PopulateState.auto_populating = True
#         ScreenState.is_auto_populating = True

#         # Restore all field values FIRST (before setting dropdowns)
#         for field_name, ui_element in values.items():
#             if field_name in preserved_inputs:
#                 saved_value = preserved_inputs[field_name]
#                 if saved_value is not None:
#                     ui_element.value = saved_value
        
#         # Restore mode
#         if preserved_inputs.get('analysis_mode'):
#             mode_switch.value = (preserved_inputs['analysis_mode'] == 'global')
        
#         # Restore analysis toggles
#         for key, toggle in analysis_toggles.items():
#             if f'run_{key}' in preserved_inputs:
#                 toggle.value = preserved_inputs[f'run_{key}']
#         if 'run_cf_sensitivity' in preserved_inputs:
#             cf_sensitivity_checkbox.value = preserved_inputs['run_cf_sensitivity']
        
#         # Restore configuration preset selections
#         # Check MULTIPLE possible keys for the preset info
#         model_to_restore = (preserved_inputs.get('config_base_model') or 
#                         preserved_inputs.get('preset_model') or
#                         preserved_inputs.get('riser_model'))
#         pipe_to_restore = (preserved_inputs.get('config_base_pipe') or
#                         preserved_inputs.get('preset_pipe_type') or
#                         preserved_inputs.get('pipe_configuration'))
#         joint_to_restore = (preserved_inputs.get('config_base_joint') or
#                         preserved_inputs.get('preset_joint_type') or
#                         preserved_inputs.get('joint_type'))
        
#         if model_to_restore:
#             preset_state['selected_model'] = model_to_restore
#             preset_state['selected_pipe_type'] = pipe_to_restore
#             preset_state['selected_joint_type'] = joint_to_restore
            
#             # Set the model dropdown
#             model_select.set_value(model_to_restore)
            
#             if pipe_to_restore:
#                 # Show and populate pipe type selector
#                 available_types = get_pipe_types(model_to_restore)
#                 pipe_type_select.set_options(available_types)
#                 pipe_type_select.set_value(pipe_to_restore)
#                 pipe_type_select.visible = True
                
#                 # Setup joint selector if needed
#                 if requires_joint_selection(pipe_to_restore):
#                     setup_joint_selector()
#                     if joint_select_ref['widget'] and joint_to_restore:
#                         joint_select_ref['widget'].set_value(joint_to_restore)
        
#         # Re-enable after dropdowns are set
#         ScreenState.is_auto_populating = False
        
#         # Show configuration status
#         if preserved_inputs.get('config_display'):
#             preset_status.set_text(f'OK Using: {preserved_inputs["config_display"]}')
#         elif model_to_restore and pipe_to_restore:
#             # Build display if not provided
#             display = f"{model_to_restore} - {pipe_to_restore}"
#             if joint_to_restore and pipe_to_restore == 'Main Tube':
#                 display += f" ({joint_to_restore})"
#             preset_status.set_text(f'OK Using: {display}')
        
#         initial_inputs_snapshot = preserved_inputs.copy()
#         inputs_calculated = bool(preserved_results and not grid_changed)


#     # Restore results if available and grid hasn't changed
#     if preserved_results and not grid_changed:
#         _restore_results(preserved_results)
#         inputs_calculated = True  # We have valid results
#     else:
#         inputs_calculated = False  # Need recalculation
    
#     ScreenState.is_auto_populating = False
#     ScreenState.last_saved_values = {k: w.value for k, w in values.items()}
#     ScreenState.is_dirty = False
#     ui.run_javascript('window.markClean && window.markClean();')

#     ui.run_javascript("""
#         let isDirty = false;
        
#         window.markDirty = function() { 
#             isDirty = true; 
#         };
        
#         window.markClean = function() { 
#             isDirty = false;
#         };
        
#         // Warn on close if dirty
#         window.addEventListener('beforeunload', function(e) {
#             if (isDirty) {
#                 e.preventDefault();
#                 e.returnValue = 'You have unsaved changes. Are you sure?';
#                 return e.returnValue;
#             }
#         });
#     """)
    
#     # Attach handlers
#     for w in values.values():
#         w.on('change', mark_dirty)
#         w.on('blur', _recompute_derived_inputs)
    
#     mode_switch.on('update:model-value', on_mode_change)
#     calc_btn.on('click', on_calculate_async)
    
#     # Initial setup
#     _toggle_window_cards()
#     _recompute_derived_inputs()
















#         # app/screens/calc_screen.py
# from typing import Dict, Optional, List, Tuple, Any
# from nicegui import ui
# from ..screens import screen
# from ..components.nav import nav_header
# from ..components.command_palette import install_command_palette
# from ..services.calc_engine import CalcInputs, CalcEngine, MM_PER_IN, PSI_PER_FT_WATER, PSI_PER_FT_MUD_PER_PPG
# import asyncio
# import queue
# import math
# import json
# from datetime import datetime
# from ..components.grids.window_grid import create_grid_visualization
# from pathlib import Path
# # from app.presets.riser_presets import (
# #     get_manufacturers,
# #     get_preset, 
# #     get_pipe_types, 
# #     requires_joint_selection,
# #     get_joint_types,
# #     has_presets
# # )



# from app.utils.cleanliness import (
#     calculate_cleanliness, 
#     apply_cleanliness_filter,
#     get_filter_view,
#     CleanlinessStats
# )

# from app.screens.corrosion.single.components.cleanliness_card import CleanlinessCard

# BLUE = 'blue-input'
# CONTAINER_CLASS = 'w-full max-w-[1920px] mx-auto px-3'
# COLUMN_GAP_X = 'gap-6'
# COLUMN_GAP_Y = 'gap-6'
# CHART_COLUMN_CLASS = 'flex-1 min-w-0'
# RESULTS_COLUMN_WIDTH = '15%'

# class ScreenState:
#     """Track screen state efficiently."""
#     is_dirty = False
#     is_auto_populating = False
#     last_saved_values = {}
#     save_timer = None

# cleanliness_state = {
#     'stats': None,           # Current CleanlinessStats
#     'view_mode': 'final',    # 'original', 'auto', 'final'
#     'card': None,            # Reference to CleanlinessCard
# }

# @screen('/corrosion/lml/session/{session_id}/calc')
# def calc_screen(ctx, session_id: str):
#     """Calculation screen for analysis session."""
    
#     # Get session
#     session = ctx.session_service.get_session(session_id)
#     if not session:
#         ui.notify('Session not found', type='error')
#         ui.navigate.to('/')
#         return

#     # Check if from batch
#     is_from_batch = bool(session.get('source_batch_item_id'))
#     batch_info = None

#     # class PopulateState:
#     #     """Track whether we're auto-populating to avoid false dirty marking."""
#     #     auto_populating = False

#     if is_from_batch:
#         batch_info = ctx.batch_service.get_batch_info_for_item(session['source_batch_item_id'])
#         if batch_info:
#             # print(f"DEBUG: Found batch_info: {batch_info}")
#             if batch_info.get('last_analysis_id'):
#                 calc_screen.last_analysis_id = batch_info['last_analysis_id']
#                 print(f"DEBUG: Pre-loaded analysis_id from batch: {calc_screen.last_analysis_id}")
#         else:
#             print(f"DEBUG: No batch_info found for item {session['source_batch_item_id']}")
#     else:
#         print(f"DEBUG: Not from batch - source_batch_item_id: {session.get('source_batch_item_id')}")

#     inputs_calculated = False

#     # Check if session has dataset
#     if not session.get('dataset_id'):
#         ui.notify('No grid data loaded. Please load a dataset first.', type='warning')
#         ui.navigate.to(f'/corrosion/lml/session/{session_id}/grid')
#         return
    
#     # Load dataset and current grid
#     dataset = ctx.datasets.get(session['dataset_id'])
#     current_grid = dataset.df.iloc[:, 1:].values.tolist()

#     # ===== ADD DEBUG LINES HERE (after session and dataset are loaded) =====
#     print(f"DEBUG Session ID: {session_id}")
#     print(f"DEBUG Session grid_hash from service: {session.get('grid_hash')}")
#     print(f"DEBUG Dataset grid_hash: {dataset.grid_hash}")
    
#     # Direct DB check
#     with ctx.db.get_connection() as conn:
#         db_session = conn.execute(
#             "SELECT grid_hash FROM sessions WHERE id = ?", 
#             (session_id,)
#         ).fetchone()
#         print(f"DEBUG Direct DB grid_hash: {db_session['grid_hash'] if db_session else 'None'}")
    
#     current_grid_hash = dataset.grid_hash
    
#     stored_grid_hash = session.get('grid_hash')

#     print(f"Grid check - Current hash: {current_grid_hash}, Stored hash: {stored_grid_hash}")

#     grid_changed = False
#     if stored_grid_hash is None:
#         # No checkpoint - if we have results, something's wrong
#         grid_changed = session.get('current_results') is not None
#     elif current_grid_hash != stored_grid_hash:
#         grid_changed = True
        
    
#     # Load saved state
#     # Load saved state
#     preserved_inputs = session.get('current_inputs', {}) or {}  # Ensure it's never None
#     preserved_results = session.get('current_results')

#     needs_recalc_from_db = ctx.session_service._check_needs_recalc(session)
#     print(f"DEBUG needs_recalc_from_db: {needs_recalc_from_db}")
#     print(f"DEBUG session has input_hash: {session.get('inputs_hash')}")
#     print(f"DEBUG session has last_calc_input_hash: {session.get('last_calc_input_hash')}")

#     # If they differ, let's see the actual values
#     if session.get('inputs_hash') != session.get('last_calc_input_hash'):
#         print(f"  Hash mismatch!")
#         print(f"  Current input_hash: {session.get('inputs_hash')}")
#         print(f"  Last calc hash: {session.get('last_calc_input_hash')}")
        
#     # Also check if the batch thinks it's complete
#     if is_from_batch and batch_info:
#         print(f"DEBUG batch item status: {batch_info.get('status')}")

    

#     # Initialize calculation state with clear hierarchy
#     if grid_changed:
#         # Grid change always invalidates results
#         inputs_calculated = False
#     elif is_from_batch and batch_info:
#         # For batch items, trust the batch status
#         inputs_calculated = (batch_info.get('status') == 'complete' and bool(preserved_results))
#     elif preserved_results:
#         # For standalone sessions, check if inputs changed since last calc
#         needs_recalc = ctx.session_service._check_needs_recalc(session)
#         inputs_calculated = not needs_recalc
#     else:
#         # No results = not calculated
#         inputs_calculated = False
        
#     # Extract preserved_run_analyses from preserved_inputs (handle None/empty case)
#     # preserved_run_analyses = {
#     #     'collapse': preserved_inputs.get('run_collapse', True) if preserved_inputs else True,
#     #     'burst': preserved_inputs.get('run_burst', True) if preserved_inputs else True,
#     #     'cf_bottom': preserved_inputs.get('run_cf_bottom', True) if preserved_inputs else True,
#     #     'cf_top': preserved_inputs.get('run_cf_top', True) if preserved_inputs else True
#     # }
#     preserved_run_analyses = {}
#     if preserved_inputs:
#         preserved_run_analyses = {
#             'collapse': preserved_inputs.get('run_collapse', True),
#             'burst': preserved_inputs.get('run_burst', True),
#             'cf_bottom': preserved_inputs.get('run_cf_bottom', True),
#             'cf_top': preserved_inputs.get('run_cf_top', True)
#         }
#     else:
#         # Determine from results what was actually run
#         preserved_run_analyses = {
#             'collapse': 'min_rl_collapse_years' in preserved_results if preserved_results else True,
#             'burst': 'min_rl_burst_years' in preserved_results if preserved_results else True,
#             'cf_bottom': 'min_rl_cf_bottom_years' in preserved_results if preserved_results else True,
#             'cf_top': 'min_rl_cf_top_years' in preserved_results if preserved_results else True
#         }

#     # Navigation header
#     # Pass both session_id and session_name
#     nav_header(active='calc', session_id=session_id, session_name=session.get('name', 'Analysis'))
#     install_command_palette()
    
            
#     def setup_chart_click_events(chart_element, chart_name):
#         """Setup click events for any chart."""
#         js_code = f"""
#             const chartEl = getElement({chart_element.id});
#             if (chartEl && chartEl.chart) {{
#                 chartEl.chart.off('click');
#                 chartEl.chart.on('click', function(params) {{
#                     if (params.componentType === 'series') {{
#                         chartEl.$emit('series_click', {{
#                             chartName: '{chart_name}',
#                             dataIndex: params.dataIndex,
#                             value: params.value,
#                             name: params.name
#                         }});
#                     }}
#                 }});
#             }}
#         """
#         ui.run_javascript(js_code)

#     def get_nominal_mm():
#         '''Get nominal wall thickness in mm from current inputs.'''
#         try:
#             nominal_in = values.get('nominal_wall_in')
#             if nominal_in and nominal_in.value:
#                 return float(nominal_in.value) * 25.4
#         except (ValueError, TypeError, AttributeError):
#             pass
        
#         # Fallback to preserved inputs
#         if preserved_inputs:
#             nominal_in = preserved_inputs.get('nominal_wall_in')
#             if nominal_in:
#                 return float(nominal_in) * 25.4
        
#         return None


#     def get_min_real_mm():
#         '''Get minimum real value filter in mm.'''
#         try:
#             min_real = values.get('minimum_real_value_mm')
#             if min_real and min_real.value:
#                 return float(min_real.value)
#         except (ValueError, TypeError, AttributeError):
#             pass
        
#         # Fallback to preserved inputs
#         if preserved_inputs:
#             min_real = preserved_inputs.get('minimum_real_value_mm')
#             if min_real and min_real > 0:
#                 return float(min_real)
        
#         return None

#     # Add styles
#     ui.add_head_html("""
#     <style>
#     # .sticky-toolbar { 
#     #     position: sticky; 
#     #     top: 56px; 
#     #     z-index: 15; 
#     #     padding-top: 8px;
#     #     padding-bottom: 8px;
#     # }
#     # .sticky-toolbar .toolbar { 
#     #     background:#fff; 
#     #     padding:6px 10px; 
#     #     border-bottom:1px solid #e5e7eb; 
#     # }
                     
#     @media (max-width: 1880px) {
#         .responsive-btn .q-btn__content > span:not(.q-icon) {
#         display: none !important;
#         }
#         .responsive-btn {
#             min-width: auto !important;
#             padding: 0 12px !important;  /* ✅ Even padding */
#         }
#         .responsive-btn .q-btn__content {
#             justify-content: center !important;  /* ✅ Center content */
#         }
#         .responsive-btn .q-icon {
#             margin: 0 !important;  /* ✅ Remove icon margins */
#         }
#     }

#     .q-header {
#         margin-bottom: 0 !important;
#     }

#     .q-page-container {
#         padding-top: 52px !important;  /* Height of header, no extra padding */
#     }

#     .q-page {
#         padding-top: 0 !important;
#         margin-top: 0 !important;
#     }
                                                                    
#     .sticky-toolbar {
#         position: sticky;
#         top: 65px;
#         z-index: 15;
#         background: #fff;  /* ✅ Added back white background */
#         border-bottom: 1px solid #e5e7eb;
#         padding: 0px 16px 0px 16px;
#     }
                                      
#     .sticky-toolbar .toolbar {
#         /* Removed - no longer needed */
#     }                 
#     .session-info { 
#         background: #f3f4f6; 
#         padding: 8px 16px; 
#         border-bottom: 1px solid #e5e7eb; 
#         margin-top: 0 !important;             
#     }
#     .blue-input .q-field__control {
#         background: linear-gradient(to right, #eaf2ff 0%, #f5f9ff 100%) !important;
#         border-radius: 6px;
#         padding: 2px 12px;
#         border: 1px solid #c8dcff;
#         transition: all 0.2s ease;
#     }
#     .blue-input .q-field__control:hover {
#         border-color: #a8c8ff;
#         box-shadow: 0 1px 3px rgba(59, 130, 246, 0.1);
#     }
#     .gray-input .q-field__control {
#         background: #f9fafb !important;
#         border-radius: 6px;
#         padding: 2px 12px;
#         border: 1px solid #e5e7eb;
#     }
#     .blue-input input,
#     .gray-input input {
#         background: transparent !important;
#     }
#     .blue-input.q-field--focused .q-field__control {
#         border-color: #3b82f6 !important;
#         box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1) !important;
#     }
#     .kpi { padding:6px 0; border-bottom:1px dashed #eee; }
#     .kpi:last-child { border-bottom:none; }
#     .muted { color:#6b7280; }
#     .mono { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }
#     .card-title { font-size: 13px; font-weight: 600; color:#4b5563; }
#     /* Window animations */
#     .window-details-card {
#         overflow: hidden;
#         transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
#     }
#     .window-details-entering {
#         animation: slideDown 0.4s ease-out forwards;
#     }
#     .window-details-hiding {
#         animation: slideUp 0.3s ease-in forwards;
#     }
#     @keyframes slideDown {
#         from { opacity: 0; transform: translateY(-20px) scale(0.95); }
#         to { opacity: 1; transform: translateY(0) scale(1); }
#     }
#     @keyframes slideUp {
#         from { opacity: 1; transform: translateY(0) scale(1); }
#         to { opacity: 0; transform: translateY(-20px) scale(0.95); }
#     }
#     </style>
#     """)
#     # if session.get('needs_recalc'):
#     #     with ui.element('div').classes('w-full bg-yellow-50 border-l-4 border-yellow-400 p-4 mb-4'):
#     #         ui.label('! Inputs have been updated from batch. Please recalculate to see new results.').classes('text-yellow-800')
            
#     # with ui.element('div').classes('session-info'):
#     #     with ui.row().classes('items-center justify-between'):
#     #         with ui.row().classes('items-center gap-4'):
#     #             ui.icon('calculate').classes('text-gray-600')
#     #             ui.label(f'Session: {session["name"]}').classes('font-medium')
#     #             if dataset:
#     #                 ui.label(f'• Dataset: {dataset.source_filename or dataset.id}').classes('text-sm text-gray-600')
#     #                 ui.label(f'• Grid: {len(current_grid)}×{len(current_grid[0]) if current_grid else 0}').classes('text-sm text-gray-600')
#     #             if is_from_batch:
#     #                 ui.separator().props('vertical')
#     #                 ui.label(f'File: {batch_info["filename"]}').classes('text-caption text-blue')
#     #                 ui.label(f'Preset: {batch_info.get("preset_name", "default")}').classes('text-caption')

#     with ui.element('div').classes('session-info w-screen').style('margin-left: calc(-50vw + 50%); margin-right: calc(-50vw + 50%);'):
#         # ✅ Add container to match card width
#         with ui.element('div').classes(CONTAINER_CLASS):
#             with ui.row().classes('items-center justify-between px-6'):  # ✅ Added px-2 to match card padding
#                 with ui.row().classes('items-center gap-4'):
#                     ui.icon('calculate').classes('text-gray-600')
#                     ui.label(f'Session: {session["name"]}').classes('font-medium')
#                     if dataset:
#                         ui.label(f'• Dataset: {dataset.source_filename or dataset.id}').classes('text-sm text-gray-600')
#                         ui.label(f'• Grid: {len(current_grid)}×{len(current_grid[0]) if current_grid else 0}').classes('text-sm text-gray-600')
#                     if is_from_batch:
#                         ui.separator().props('vertical')
#                         ui.label(f'File: {batch_info["filename"]}').classes('text-caption text-blue')
#                         ui.label(f'Preset: {batch_info.get("preset_name", "default")}').classes('text-caption')

#                     # Make status reactive
#                     status_container = ui.row().classes('items-center')
            

#             # def update_status_chip():
#             #     status_container.clear()
#             #     with status_container:
#             #         # Check if we have current results (either preserved or just calculated)
#             #         has_results = bool(preserved_results or (hasattr(calc_screen, 'last_output') and calc_screen.last_output))
                    
#             #         if grid_changed:
#             #             ui.chip('Grid Changed - Recalculation Needed', icon='warning', color='orange')
#             #         elif has_results and not inputs_calculated:
#             #             ui.chip('Inputs Changed - Recalculation Needed', icon='warning', color='orange')
#             #         elif has_results and inputs_calculated:
#             #             ui.chip('Calculated', icon='check_circle', color='green')
#             #         elif has_results:
#             #             ui.chip('Has Results', icon='check_circle', color='blue')
#             #         else:
#             #             ui.chip('No Results', icon='pending', color='gray')

#             calc_screen.status_state = 'initial'  # Can be: 'initial', 'calculating', 'complete', 'error'

#             def update_status_chip(state=None):
#                 """Update status chip. State can be: 'calculating', 'complete', 'error', or None (auto-detect)"""
#                 status_container.clear()
                
#                 # ✅ Only set stored state for temporary states
#                 if state in ['calculating', 'error']:
#                     calc_screen.status_state = state
#                 elif state == 'complete':
#                     calc_screen.status_state = None
#                 elif state is None:
#                     # ✅ Explicitly clear error state when called without state (from input change)
#                     calc_screen.status_state = None
                
#                 with status_container:
#                     # Handle temporary states first (calculating/error)
#                     if hasattr(calc_screen, 'status_state') and calc_screen.status_state == 'calculating':
#                         ui.chip('Calculating...', icon='hourglass_empty', color='blue')
#                     elif hasattr(calc_screen, 'status_state') and calc_screen.status_state == 'error':
#                         ui.chip('Error', icon='error', color='red')
#                     else:
#                         # Always auto-detect based on current state
#                         has_results = bool(preserved_results or (hasattr(calc_screen, 'last_output') and calc_screen.last_output))
                        
#                         if grid_changed:
#                             ui.chip('Grid Changed - Recalculation Needed', icon='warning', color='orange')
#                         elif has_results and not inputs_calculated:
#                             ui.chip('Inputs Changed - Recalculation Needed', icon='warning', color='orange')
#                         elif has_results and inputs_calculated:
#                             ui.chip('Calculated', icon='check_circle', color='green')
#                         elif has_results:
#                             ui.chip('Has Results', icon='check_circle', color='blue')
#                         else:
#                             ui.chip('No Results', icon='pending', color='gray')
                            
#             update_status_chip()

#             # Store the update function for later use
#             calc_screen.update_status = update_status_chip

#     # Initialize engine and storage
#     engine = CalcEngine()
#     inputs = CalcInputs()
#     values: Dict[str, ui.number] = {}
#     outputs: Dict[str, ui.label] = {}
    
#     initial_inputs_snapshot = None
#     metric_meta: Dict[str, tuple] = {}
#     _lml_tbl_ref = {'tbl': None}
#     _lml_chart_ref = {'chart': None}
#     _last_run_analyses = {'analyses': None}
    
#     def get_configuration_metadata(preset_state, values):
#         """Generate configuration metadata from current preset state."""
#         metadata = {}
        
#         if preset_state['selected_model'] and preset_state['selected_pipe_type']:
#             metadata['config_base_model'] = preset_state['selected_model']
#             metadata['config_base_pipe'] = preset_state['selected_pipe_type']
#             metadata['config_base_joint'] = preset_state.get('selected_joint_type')
            
#             # Check if modified
#             is_modified = check_if_modified_from_preset(preset_state, values)
#             metadata['config_is_modified'] = is_modified
            
#             # Build display name
#             display = f"{preset_state['selected_model']} - {preset_state['selected_pipe_type']}"
#             if preset_state.get('selected_joint_type') and preset_state['selected_pipe_type'] == 'Main Tube':
#                 display += f" ({preset_state['selected_joint_type']})"
#             if is_modified:
#                 display += " [Modified]"
#             metadata['config_display'] = display
#         else:
#             metadata['config_base_model'] = None
#             metadata['config_base_pipe'] = None
#             metadata['config_base_joint'] = None
#             metadata['config_is_modified'] = False
#             metadata['config_display'] = 'Custom'
        
#         return metadata

#     def check_if_modified_from_preset(preset_state, values):
#         """Check if current values differ from selected preset."""
#         if not preset_state['selected_model'] or not preset_state['selected_pipe_type']:
#             return False
        
#         # joint_type = preset_state.get('selected_joint_type') if preset_state['selected_pipe_type'] == 'Main Tube' else None
#         # preset_values = get_preset(
#         #     preset_state['selected_model'],
#         #     preset_state['selected_pipe_type'],
#         #     joint_type
#         # )
        
#         # if not preset_values:
#         #     return False

#         joint_type = preset_state.get('selected_joint_type') if preset_state['selected_pipe_type'] == 'Main Tube' else None
    
#         preset = ctx.preset_service.get_preset_by_config(
#             preset_state['selected_model'],
#             preset_state['selected_pipe_type'],
#             joint_type
#         )
        
#         if not preset:
#             return False
        
#         preset_values = preset['inputs']
        
#         # Compare relevant fields
#         for key, preset_value in preset_values.items():
#             if key in values:
#                 current_value = values[key].value
#                 if isinstance(preset_value, (int, float)) and isinstance(current_value, (int, float)):
#                     if abs(preset_value - current_value) > 0.001:
#                         return True
#                 elif str(preset_value) != str(current_value):
#                     return True
        
#         return False

#     # Chart and window storage
#     chart_instances = {
#         'collapse': None,
#         'burst': None,
#         'cf_bottom': None,
#         'cf_top': None
#     }
#     window_results_storage = {}
#     analysis_ui_refs = {
#         'collapse': {},
#         'burst': {},
#         'cf_bottom': {},
#         'cf_top': {}
#     }
    
#     # Hidden values
#     hidden_values = {
#         'loss_mm': inputs.loss_mm,
#         'groove_angle_deg': inputs.groove_angle_deg,
#         'groove_depth_mm': inputs.groove_depth_mm,
#         'bending_mx_ft_kips': inputs.bending_mx_ft_kips,
#     }
    
#     # Progress queue
#     prog_q: queue.Queue[tuple[float, str]] = queue.Queue()
    
#     # Toolbar with session context
#     # with ui.element('div').classes('sticky-toolbar'):
#     #     with ui.row().classes('toolbar items-center justify-between py-2'):
#     #         ui.label('Calculation Parameters').classes('text-sm text-gray-600')
#     #         with ui.row().classes('items-center gap-3'):
        
#     #             grid_info = ui.label('-').classes('text-xs muted mono')
#     #             # Mode switch
#     #             ui.label('Local').classes('text-xs text-gray-600')
#     #             mode_switch = ui.switch(value=preserved_inputs.get('analysis_mode') == 'global')
#     #             ui.label('Global').classes('text-xs text-gray-600')
                
#     #             status_lbl = ui.label('Ready').classes('text-xs text-gray-500')
#     #             pb = ui.linear_progress(value=0.0).props('rounded').classes('w-56')
                
#     #             calc_btn = ui.button('Calculate', icon='calculate').props('unelevated color=primary')
                
#     #             def go_to_grid():
#     #                 # Save current inputs before navigating
#     #                 # save_current_inputs()
#     #                 ui.navigate.to(f'/corrosion/lml/session/{session_id}/grid')
                
#     #             ui.button('Back to Grid', icon='grid_on', on_click=go_to_grid).props('outline')

#     #             def check_unsaved_changes(callback):
#     #                 """Check for unsaved changes before navigation."""
#     #                 if ScreenState.is_dirty or (not inputs_calculated and ScreenState.last_saved_values != {k: w.value for k, w in values.items()}):
#     #                     with ui.dialog() as dialog, ui.card():
#     #                         ui.label('You have unsaved changes.')
#     #                         ui.label('Do you want to continue without saving?')
#     #                         with ui.row():
#     #                             ui.button('Save & Continue', on_click=lambda: (save_current_inputs(), dialog.close(), callback()))
#     #                             ui.button('Continue Without Saving', on_click=lambda: (dialog.close(), callback()))
#     #                             ui.button('Cancel', on_click=dialog.close)
#     #                     dialog.open()
#     #                 else:
#     #                     callback()

                
#     #             if is_from_batch and batch_info:
                
#     #                 def go_back_to_batch():
#     #                     nonlocal inputs_calculated
                        
#     #                     # Save if dirty
#     #                     if ScreenState.is_dirty:
#     #                         save_current_inputs()
                        
#     #                     ui.run_javascript('window.markClean && window.markClean();')

#     #                     # Always sync current state back to batch
#     #                     if session.get('source_batch_item_id'):
#     #                         # Get current session inputs (already saved)
#     #                         current_session = ctx.session_service.get_session(session_id)
#     #                         if current_session and current_session.get('current_inputs'):
#     #                             current_inputs = current_session['current_inputs']
            
#     #                             # Ensure preset info is included
#     #                             if not current_inputs.get('config_display') and preset_state['selected_model']:
#     #                                 config_metadata = get_configuration_metadata(preset_state, values)
#     #                                 current_inputs.update(config_metadata)
                                    
#     #                             # Update batch preset
#     #                             preset_name = f"updated_{session['source_batch_item_id'][:8]}"
#     #                             ctx.batch_service.save_preset(
#     #                                 batch_info['batch_session_id'],
#     #                                 preset_name,
#     #                                 current_session['current_inputs']
#     #                             )
#     #                             ctx.batch_service.update_item_preset(
#     #                                 batch_info['batch_session_id'],
#     #                                 session['source_batch_item_id'],
#     #                                 preset_name
#     #                             )
                        
#     #                     # Navigate back with page reload
#     #                     ui.run_javascript(f'window.location.href = "/corrosion/lml/batch/{batch_info["batch_session_id"]}"')


#     #                 # ui.button('Back to Batch', icon='batch_prediction',
#     #                 #     on_click=go_back_to_batch
#     #                 # ).props('outline')
#     #                 ui.button('Back to Batch', icon='batch_prediction',
#     #                     on_click=lambda: check_unsaved_changes(go_back_to_batch)
#     #                 ).props('outline')
                    
#     #             # def save_and_close():
#     #             #     save_current_inputs()
#     #             #     sync_to_batch_if_needed()
#     #             #     ui.navigate.to('/')
#     #             def save_and_close():
#     #                 nonlocal inputs_calculated
                    
#     #                 save_current_inputs()  # Always save to session for later return
                    
#     #                 # Clear dirty flag
#     #                 ui.run_javascript('window.markClean && window.markClean();')

#     #                 # Only sync to batch if calculated
#     #                 if is_from_batch and batch_info and inputs_calculated:
#     #                     # Gather current inputs
#     #                     current_inputs = {k: w.value for k, w in values.items()}
#     #                     current_inputs.update(hidden_values)
#     #                     current_inputs['run_collapse'] = analysis_toggles['collapse'].value
#     #                     current_inputs['run_burst'] = analysis_toggles['burst'].value
#     #                     current_inputs['run_cf_bottom'] = analysis_toggles['cf_bottom'].value
#     #                     current_inputs['run_cf_top'] = analysis_toggles['cf_top'].value
                        
#     #                     config_metadata = get_configuration_metadata(preset_state, values)
#     #                     current_inputs.update(config_metadata)

#     #                     # Save as preset for this batch item
#     #                     preset_name = f"updated_{session['source_batch_item_id'][:8]}"
#     #                     ctx.batch_service.save_preset(
#     #                         batch_info['batch_session_id'],
#     #                         preset_name,
#     #                         current_inputs
#     #                     )
#     #                     ctx.batch_service.update_item_preset(
#     #                         batch_info['batch_session_id'],
#     #                         session['source_batch_item_id'],
#     #                         preset_name
#     #                     )
                        
#     #                     # Update results if available
#     #                     if hasattr(calc_screen, 'last_output') and calc_screen.last_output:
#     #                         ctx.batch_service.update_batch_item_results(
#     #                             session['source_batch_item_id'], 
#     #                             calc_screen.last_output
#     #                         )
                    
#     #                 ui.navigate.to('/')
                
#     #             ui.button('Save & Close', icon='save', on_click=save_and_close).props('outline')

#     #             # Batch navigation at the end with label and spacing
#     #             if is_from_batch and batch_info:
#     #                 # Add some spacing
#     #                 ui.space().classes('w-8')
#     #                 ui.separator().props('vertical')
                    
#     #                 # Label for batch navigation
#     #                 ui.label('Batch Files:').classes('text-xs text-gray-600 font-semibold')
                    
#     #                 prev_item = ctx.batch_service.get_adjacent_batch_item(
#     #                     batch_info['batch_session_id'], 
#     #                     batch_info['id'], 
#     #                     -1
#     #                 )
#     #                 next_item = ctx.batch_service.get_adjacent_batch_item(
#     #                     batch_info['batch_session_id'], 
#     #                     batch_info['id'], 
#     #                     1
#     #                 )
                    
#     #                 # Fix navigation to force page reload
#     #                 def navigate_to_batch_item_reload(batch_session_id, item_id):
#     #                     """Navigate with page reload."""
#     #                     new_session_id = ctx.batch_service.open_batch_item_in_session(batch_session_id, item_id)
#     #                     # Force page reload with JavaScript
#     #                     ui.run_javascript(f'window.location.href = "/corrosion/lml/session/{new_session_id}/calc"')
                    
#     #                 if prev_item:
#     #                     ui.button(icon='navigate_before').props('flat round').tooltip('Previous File').on(
#     #                         'click', lambda: navigate_to_batch_item_reload(
#     #                             batch_info['batch_session_id'], prev_item['id']
#     #                         )
#     #                     )
#     #                 else:
#     #                     # Disabled placeholder
#     #                     ui.button(icon='navigate_before').props('flat round disabled').tooltip('No previous file')
                    
#     #                 # Current file indicator
#     #                 ui.label(batch_info['filename']).classes('text-xs font-medium')
                    
#     #                 if next_item:
#     #                     ui.button(icon='navigate_next').props('flat round').tooltip('Next File').on(
#     #                         'click', lambda: navigate_to_batch_item_reload(
#     #                             batch_info['batch_session_id'], next_item['id']
#     #                         )
#     #                     )
#     #                 else:
#     #                     # Disabled placeholder
#     #                     ui.button(icon='navigate_next').props('flat round disabled').tooltip('No next file')

#     # Toolbar with session context
#     # Toolbar with session context
#     with ui.element('div').classes('sticky-toolbar w-screen').style('margin-left: calc(-50vw + 50%); margin-right: calc(-50vw + 50%);'):
#         # ✅ Single row with justify-between to push items to edges
#         with ui.element('div').classes(CONTAINER_CLASS):
#             with ui.row().classes('items-center gap-3 px-6 py-2').style('flex-wrap: nowrap;'):
            
#                 # ✅ LEFT SIDE: All main controls
#                 ui.label('Calculation Parameters').classes('text-sm text-gray-600')
                
#                 grid_info = ui.label('-').classes('text-xs muted mono')
                
#                 # Mode switch
#                 ui.label('Local').classes('text-xs text-gray-600')
#                 mode_switch = ui.switch(value=preserved_inputs.get('analysis_mode') == 'global')
#                 ui.label('Global').classes('text-xs text-gray-600')
                
#                 status_lbl = ui.label('Ready').classes('text-xs text-gray-500')
#                 pb = ui.linear_progress(value=0.0).props('rounded').classes('w-56')
                
#                 calc_btn = ui.button('Calculate', icon='calculate').props('unelevated color=primary')
                
#                 def go_to_grid():
#                     ui.navigate.to(f'/corrosion/lml/session/{session_id}/grid')
                
#                 ui.button('Back to Grid', icon='grid_on', on_click=go_to_grid).props('outline').classes('responsive-btn') 

#                 def check_unsaved_changes(callback):
#                     """Check for unsaved changes before navigation."""
#                     if ScreenState.is_dirty or (not inputs_calculated and ScreenState.last_saved_values != {k: w.value for k, w in values.items()}):
#                         with ui.dialog() as dialog, ui.card():
#                             ui.label('You have unsaved changes.')
#                             ui.label('Do you want to continue without saving?')
#                             with ui.row():
#                                 ui.button('Save & Continue', on_click=lambda: (save_current_inputs(), dialog.close(), callback()))
#                                 ui.button('Continue Without Saving', on_click=lambda: (dialog.close(), callback()))
#                                 ui.button('Cancel', on_click=dialog.close)
#                         dialog.open()
#                     else:
#                         callback()

#                 if is_from_batch and batch_info:
#                     def go_back_to_batch():
#                         nonlocal inputs_calculated
#                         if ScreenState.is_dirty:
#                             save_current_inputs()
#                         ui.run_javascript('window.markClean && window.markClean();')
#                         # if session.get('source_batch_item_id'):
#                         #     current_session = ctx.session_service.get_session(session_id)
#                         #     if current_session and current_session.get('current_inputs'):
#                         #         current_inputs = current_session['current_inputs']
#                         #         if not current_inputs.get('config_display') and preset_state['selected_model']:
#                         #             config_metadata = get_configuration_metadata(preset_state, values)
#                         #             current_inputs.update(config_metadata)
#                         #         preset_name = f"updated_{session['source_batch_item_id'][:8]}"
#                         #         ctx.batch_service.save_preset(
#                         #             batch_info['batch_session_id'],
#                         #             preset_name,
#                         #             current_session['current_inputs']
#                         #         )
#                         #         ctx.batch_service.update_item_preset(
#                         #             batch_info['batch_session_id'],
#                         #             session['source_batch_item_id'],
#                         #             preset_name
#                         #         )

#                         if session.get('source_batch_item_id'):
#                             current_session = ctx.session_service.get_session(session_id)
#                             if current_session and current_session.get('current_inputs'):
#                                 current_inputs = current_session['current_inputs']
#                                 if not current_inputs.get('config_display') and preset_state['selected_model']:
#                                     config_metadata = get_configuration_metadata(preset_state, values)
#                                     current_inputs.update(config_metadata)
#                                 # Update item's inputs directly
#                                 ctx.batch_service.update_item_inputs(
#                                     batch_info['batch_session_id'],
#                                     session['source_batch_item_id'],
#                                     current_inputs
#                                 )
#                         ui.run_javascript(f'window.location.href = "/corrosion/lml/batch/{batch_info["batch_session_id"]}"')

#                     ui.button('Back to Batch', icon='batch_prediction',
#                         on_click=lambda: check_unsaved_changes(go_back_to_batch)
#                     ).props('outline').classes('responsive-btn') 
                
#                 def save_and_close():
#                     nonlocal inputs_calculated
#                     save_current_inputs()
#                     ui.run_javascript('window.markClean && window.markClean();')
#                     # if is_from_batch and batch_info and inputs_calculated:
#                     #     current_inputs = {k: w.value for k, w in values.items()}
#                     #     current_inputs.update(hidden_values)
#                     #     current_inputs['run_collapse'] = analysis_toggles['collapse'].value
#                     #     current_inputs['run_burst'] = analysis_toggles['burst'].value
#                     #     current_inputs['run_cf_bottom'] = analysis_toggles['cf_bottom'].value
#                     #     current_inputs['run_cf_top'] = analysis_toggles['cf_top'].value
#                     #     config_metadata = get_configuration_metadata(preset_state, values)
#                     #     current_inputs.update(config_metadata)
#                     #     preset_name = f"updated_{session['source_batch_item_id'][:8]}"
#                     #     ctx.batch_service.save_preset(
#                     #         batch_info['batch_session_id'],
#                     #         preset_name,
#                     #         current_inputs
#                     #     )
#                     #     ctx.batch_service.update_item_preset(
#                     #         batch_info['batch_session_id'],
#                     #         session['source_batch_item_id'],
#                     #         preset_name
#                     #     )
#                     #     if hasattr(calc_screen, 'last_output') and calc_screen.last_output:
#                     #         ctx.batch_service.update_batch_item_results(
#                     #             session['source_batch_item_id'], 
#                     #             calc_screen.last_output
#                     #         )


#                     if is_from_batch and batch_info and inputs_calculated:
#                         current_inputs = {k: w.value for k, w in values.items()}
#                         current_inputs.update(hidden_values)
#                         current_inputs['run_collapse'] = analysis_toggles['collapse'].value
#                         current_inputs['run_burst'] = analysis_toggles['burst'].value
#                         current_inputs['run_cf_bottom'] = analysis_toggles['cf_bottom'].value
#                         current_inputs['run_cf_top'] = analysis_toggles['cf_top'].value
#                         config_metadata = get_configuration_metadata(preset_state, values)
#                         current_inputs.update(config_metadata)
#                         # Update item's inputs directly
#                         ctx.batch_service.update_item_inputs(
#                             batch_info['batch_session_id'],
#                             session['source_batch_item_id'],
#                             current_inputs
#                         )
#                     ui.navigate.to('/')
                
#                 ui.button('Save & Close', icon='save', on_click=save_and_close).props('outline').classes('responsive-btn') 

#                 def export_session_package():
#                     try:
#                         from app.services.sharing_service import SharingService
#                         sharing = SharingService(ctx)
#                         zip_path = sharing.export_session(session_id, Path.home() / 'Downloads')
#                         size_kb = zip_path.stat().st_size / 1024
#                         ui.notify(f'Exported: {zip_path.name} ({size_kb:.0f} KB)', type='positive')
#                         import platform, os
#                         if platform.system() == 'Windows':
#                             os.startfile(zip_path.parent)
#                         elif platform.system() == 'Darwin':
#                             os.system(f'open "{zip_path.parent}"')
#                         else:
#                             os.system(f'xdg-open "{zip_path.parent}"')
#                     except Exception as e:
#                         ui.notify(f'Export failed: {e}', type='negative')

#                 ui.button('Export', icon='ios_share',
#                     on_click=export_session_package
#                 ).props('outline').classes('responsive-btn')

#                 # ✅ RIGHT SIDE: Batch navigation (pushed to right by justify-between)
#                 if is_from_batch and batch_info:
#                     ui.separator().props('vertical').classes('mx-2')

#                     ui.label('Batch Files:').classes('text-xs text-gray-600 font-semibold')
                    
#                     prev_item = ctx.batch_service.get_adjacent_batch_item(
#                         batch_info['batch_session_id'], 
#                         batch_info['id'], 
#                         -1
#                     )
#                     next_item = ctx.batch_service.get_adjacent_batch_item(
#                         batch_info['batch_session_id'], 
#                         batch_info['id'], 
#                         1
#                     )
                    
#                     def navigate_to_batch_item_reload(batch_session_id, item_id):
#                         new_session_id = ctx.batch_service.open_batch_item_in_session(batch_session_id, item_id)
#                         ui.run_javascript(f'window.location.href = "/corrosion/lml/session/{new_session_id}/calc"')
                    
#                     if prev_item:
#                         ui.button(icon='navigate_before').props('flat round').tooltip('Previous File').on(
#                             'click', lambda: navigate_to_batch_item_reload(
#                                 batch_info['batch_session_id'], prev_item['id']
#                             )
#                         )
#                     else:
#                         ui.button(icon='navigate_before').props('flat round disabled').tooltip('No previous file')
                    
#                     ui.label(batch_info['filename']).classes('text-xs font-medium')
                    
#                     if next_item:
#                         ui.button(icon='navigate_next').props('flat round').tooltip('Next File').on(
#                             'click', lambda: navigate_to_batch_item_reload(
#                                 batch_info['batch_session_id'], next_item['id']
#                             )
#                         )
#                     else:
#                         ui.button(icon='navigate_next').props('flat round disabled').tooltip('No next file')

#     # Warning if grid changed
#     warning_card = None
#     if grid_changed:
#         with ui.element('div').classes(CONTAINER_CLASS):
#             warning_card = ui.card().classes('w-full mb-3 bg-yellow-50 border-yellow-300')
#             with warning_card:
#                 with ui.row().classes('items-center gap-3'):
#                     ui.icon('warning', size='lg').classes('text-yellow-600')
#                     ui.label(
#                         'Grid data has changed since last calculation. '
#                         'Previous results are shown but may not be accurate. '
#                         'Please run Calculate again.'
#                     ).classes('text-sm')

#     # Store reference for later use
#     calc_screen.warning_card = warning_card
    
#     # Analysis Selection
#     # ---------- Analysis Selection ----------
#     # with ui.card().classes('w-full mx-3 mb-3'):
#     with ui.element('div').classes(CONTAINER_CLASS):
#         with ui.card().classes('w-full mb-3'):
#             with ui.row().classes('items-center justify-between p-2'):
#                 ui.label('Select Analyses to Run').classes('text-sm font-semibold')
#                 with ui.row().classes('gap-4'):
#                     analysis_toggles = {
#                         'collapse': ui.checkbox('Collapse', value=True),
#                         'burst': ui.checkbox('Burst', value=True),
#                         'cf_bottom': ui.checkbox('CF Bottom', value=True),
#                         'cf_top': ui.checkbox('CF Top', value=True),
#                     }

#                     ui.separator().props('vertical')
#                     cf_sensitivity_checkbox = ui.checkbox('Sensitivity (Global CF)', value=False)
        
#     # ---------- Navigation Tabs (5 tabs total) ----------
#     tab_refs = {}
#     tabs_container = ui.element('div').classes('w-full')
#     tabs_container.visible = False  # Initially hidden until calculation

#     with tabs_container:
#         with ui.tabs().classes('w-full') as tabs:
#             tab_overview = ui.tab('Overview', icon='dashboard')
#             tab_refs['overview'] = tab_overview
            
#             tab_collapse = ui.tab('Collapse', icon='compress')
#             tab_refs['collapse'] = tab_collapse
#             tab_collapse.visible = False
            
#             tab_burst = ui.tab('Burst', icon='expand')
#             tab_refs['burst'] = tab_burst
#             tab_burst.visible = False
            
#             tab_cf_bottom = ui.tab('CF Bottom', icon='south')
#             tab_refs['cf_bottom'] = tab_cf_bottom
#             tab_cf_bottom.visible = False
            
#             tab_cf_top = ui.tab('CF Top', icon='north')
#             tab_refs['cf_top'] = tab_cf_top
#             tab_cf_top.visible = False

#         # with ui.tab_panels(tabs, value=tab_overview).classes('w-full'):
#         with ui.tab_panels(tabs, value=tab_overview).classes('w-full') as tab_panels:
            
#             # ---------- OVERVIEW TAB ----------
#             with ui.tab_panel(tab_overview):
#                 # ... existing 3-column layout ...
#                 pass
            
#             # ---------- COLLAPSE TAB ----------
#             with ui.tab_panel(tab_collapse).style('padding: 16px 0'):
#                 # with ui.column().classes('w-full '):
#                 with ui.element('div').classes(CONTAINER_CLASS): 
#                     # Analysis-specific row
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} items-stretch'):
#                         # Results cards column (width based on content)
#                         results_column = ui.column().classes(f'shrink-0 {COLUMN_GAP_X}')
#                         results_column.style(f'width: {RESULTS_COLUMN_WIDTH}') 
#                         with results_column:
#                             with ui.card().classes('w-full'):
#                                 ui.label('Collapse Analysis').classes('font-semibold mb-2')
#                                 with ui.column().classes('w-full'):
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Collapse Pressure:').classes('text-sm')
#                                         collapse_pressure_lbl = ui.label('-').classes('font-mono')
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Axial Tension:').classes('text-sm')
#                                         collapse_tension_lbl = ui.label('-').classes('font-mono')
                            
#                             with ui.card().classes('w-full'):
#                                 ui.label('Results').classes('font-semibold mb-2')
#                                 collapse_rl_lbl = ui.label('-').classes('text-3xl font-bold text-blue-600')
#                                 ui.label('years remaining life').classes('text-sm text-gray-500')
                                
#                                 ui.separator().classes('my-1')
                                
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('Safety Factor:').classes('text-sm')
#                                     collapse_sf_lbl = ui.label('-').classes('font-mono')
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('MAWPr:').classes('text-sm')
#                                     collapse_mawpr_lbl = ui.label('-').classes('font-mono')
                        
#                         # Chart column (flexible width)
#                         with ui.column().classes(f'{CHART_COLUMN_CLASS} flex'):
#                             collapse_chart_container = ui.card().classes('w-full h-full flex-1')
                    
#                     # Window details row (aligned with chart above)
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} mt-6'):
#                         # Spacer to align with cards column
#                         spacer = ui.element('div').classes('shrink-0')
#                         spacer.style(f'width: {RESULTS_COLUMN_WIDTH}')
                        
#                         # Window details (same width as chart)
#                         with ui.column().classes(CHART_COLUMN_CLASS):
#                             collapse_window_details = ui.card().classes('w-full')
#                             collapse_window_details.style('display: none')
#                             with collapse_window_details:
#                                 collapse_window_container = ui.column().classes('gap-3')
                
#                 analysis_ui_refs['collapse'] = {
#                     'chart_container': collapse_chart_container,
#                     'rl_lbl': collapse_rl_lbl,
#                     'sf_lbl': collapse_sf_lbl,
#                     'mawpr_lbl': collapse_mawpr_lbl,
#                     'pressure_lbl': collapse_pressure_lbl,
#                     'tension_lbl': collapse_tension_lbl,
#                     'window_details': collapse_window_details,
#                     'window_container': collapse_window_container
#                 }
            
#             # ---------- BURST TAB ----------
#             # ---------- BURST TAB ----------
#             with ui.tab_panel(tab_burst).style('padding: 16px 0'):
#                 with ui.element('div').classes(CONTAINER_CLASS):
#                     # Analysis-specific row
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} items-stretch'):
#                         # Results cards column - FIXED WIDTH
#                         results_column = ui.column().classes(f'shrink-0 {COLUMN_GAP_X}')
#                         results_column.style(f'width: {RESULTS_COLUMN_WIDTH}') 
#                         with results_column:
#                             with ui.card().classes('w-full'):
#                                 ui.label('Burst Analysis').classes('font-semibold mb-2')
#                                 with ui.column().classes('w-full'):
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Design Pressure:').classes('text-sm')
#                                         burst_pressure_lbl = ui.label('-').classes('font-mono')
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('RSFa:').classes('text-sm')
#                                         burst_rsfa_lbl = ui.label('-').classes('font-mono')
                            
#                             with ui.card().classes('w-full'):
#                                 ui.label('Results').classes('font-semibold mb-2')
#                                 burst_rl_lbl = ui.label('-').classes('text-3xl font-bold text-red-600')
#                                 ui.label('years remaining life').classes('text-sm text-gray-500')
                                
#                                 ui.separator().classes('my-1')
                                
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('RSF min:').classes('text-sm')
#                                     burst_rsf_lbl = ui.label('-').classes('font-mono')
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('RSFa limit:').classes('text-sm')
#                                     burst_rsfa_limit_lbl = ui.label('-').classes('font-mono')
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('MAWP:').classes('text-sm')
#                                     burst_mawp_lbl = ui.label('-').classes('font-mono')
                        
#                         # Chart column
#                         with ui.column().classes(f'{CHART_COLUMN_CLASS} flex'):
#                             burst_chart_container = ui.card().classes('w-full h-full flex-1')
                    
#                     # Window details row
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} mt-6'):
#                         # Spacer
#                         spacer = ui.element('div').classes('shrink-0')
#                         spacer.style(f'width: {RESULTS_COLUMN_WIDTH}')
                        
#                         # Window details
#                         with ui.column().classes(CHART_COLUMN_CLASS):
#                             burst_window_details = ui.card().classes('w-full')
#                             burst_window_details.style('display: none')
#                             with burst_window_details:
#                                 burst_window_container = ui.column().classes('gap-3')
                
#                 analysis_ui_refs['burst'] = {
#                     'chart_container': burst_chart_container,
#                     'rl_lbl': burst_rl_lbl,
#                     'rsf_lbl': burst_rsf_lbl,
#                     'rsfa_limit_lbl': burst_rsfa_limit_lbl,
#                     'mawp_lbl': burst_mawp_lbl,
#                     'pressure_lbl': burst_pressure_lbl,
#                     'rsfa_lbl': burst_rsfa_lbl,
#                     'window_details': burst_window_details,
#                     'window_container': burst_window_container
#                 }

            
#             # ---------- CF BOTTOM TAB ----------
#             with ui.tab_panel(tab_cf_bottom).style('padding: 16px 0'):
#                 with ui.element('div').classes(CONTAINER_CLASS):
#                     # Analysis-specific row
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} items-stretch'):
#                         # Results cards column - FIXED WIDTH
#                         results_column = ui.column().classes(f'shrink-0 {COLUMN_GAP_X}')
#                         results_column.style(f'width: {RESULTS_COLUMN_WIDTH}') 
#                         with results_column:
#                             with ui.card().classes('w-full'):
#                                 ui.label('CF Bottom Analysis').classes('font-semibold mb-2')
#                                 ui.label('von Mises Bottom Loads').classes('text-xs text-gray-500 mb-2')
#                                 with ui.column().classes('w-full'):
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Tension:').classes('text-sm')
#                                         cf_bot_tension_lbl = ui.label('-').classes('font-mono')
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Bending:').classes('text-sm')
#                                         cf_bot_bending_lbl = ui.label('-').classes('font-mono')
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Pressure:').classes('text-sm')
#                                         cf_bot_pressure_lbl = ui.label('-').classes('font-mono')
                            
#                             with ui.card().classes('w-full'):
#                                 ui.label('Results').classes('font-semibold mb-2')
#                                 cf_bot_rl_lbl = ui.label('-').classes('text-3xl font-bold text-green-600')
#                                 ui.label('years remaining life').classes('text-sm text-gray-500')
                                
#                                 ui.separator().classes('my-1')
                                
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('Safety Factor:').classes('text-sm')
#                                     cf_bot_sf_lbl = ui.label('-').classes('font-mono')
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('Max Stress:').classes('text-sm')
#                                     cf_bot_stress_lbl = ui.label('-').classes('font-mono')
                        
#                         # Chart column
#                         with ui.column().classes(f'{CHART_COLUMN_CLASS} flex'):
#                             cf_bot_chart_container = ui.card().classes('w-full h-full flex-1')
                    
#                     # Window details row
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} mt-6'):
#                         # Spacer
#                         spacer = ui.element('div').classes('shrink-0')
#                         spacer.style(f'width: {RESULTS_COLUMN_WIDTH}')
                        
#                         # Window details
#                         with ui.column().classes(CHART_COLUMN_CLASS):
#                             cf_bot_window_details = ui.card().classes('w-full')
#                             cf_bot_window_details.style('display: none')
#                             with cf_bot_window_details:
#                                 cf_bot_window_container = ui.column().classes('gap-3')
                
#                 analysis_ui_refs['cf_bottom'] = {
#                     'chart_container': cf_bot_chart_container,
#                     'rl_lbl': cf_bot_rl_lbl,
#                     'sf_lbl': cf_bot_sf_lbl,
#                     'stress_lbl': cf_bot_stress_lbl,
#                     'tension_lbl': cf_bot_tension_lbl,
#                     'bending_lbl': cf_bot_bending_lbl,
#                     'pressure_lbl': cf_bot_pressure_lbl,
#                     'window_details': cf_bot_window_details,
#                     'window_container': cf_bot_window_container
#                 }

            
#             # ---------- CF TOP TAB ----------
#             with ui.tab_panel(tab_cf_top).style('padding: 16px 0'):
#                 with ui.element('div').classes(CONTAINER_CLASS):
#                     # Analysis-specific row
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} items-stretch'):
#                         # Results cards column - FIXED WIDTH
#                         results_column = ui.column().classes(f'shrink-0 {COLUMN_GAP_X}')
#                         results_column.style(f'width: {RESULTS_COLUMN_WIDTH}') 
#                         with results_column:
#                             with ui.card().classes('w-full'):
#                                 ui.label('CF Top Analysis').classes('font-semibold mb-2')
#                                 ui.label('von Mises Top Loads').classes('text-xs text-gray-500 mb-2')
#                                 with ui.column().classes('w-full'):
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Tension:').classes('text-sm')
#                                         cf_top_tension_lbl = ui.label('-').classes('font-mono')
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Bending:').classes('text-sm')
#                                         cf_top_bending_lbl = ui.label('-').classes('font-mono')
#                                     with ui.row().classes('justify-between'):
#                                         ui.label('Pressure:').classes('text-sm')
#                                         cf_top_pressure_lbl = ui.label('-').classes('font-mono')
                            
#                             with ui.card().classes('w-full'):
#                                 ui.label('Results').classes('font-semibold mb-2')
#                                 cf_top_rl_lbl = ui.label('-').classes('text-3xl font-bold text-amber-600')
#                                 ui.label('years remaining life').classes('text-sm text-gray-500')
                                
#                                 ui.separator().classes('my-1')
                                
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('Safety Factor:').classes('text-sm')
#                                     cf_top_sf_lbl = ui.label('-').classes('font-mono')
#                                 with ui.row().classes('justify-between'):
#                                     ui.label('Max Stress:').classes('text-sm')
#                                     cf_top_stress_lbl = ui.label('-').classes('font-mono')
                        
#                         # Chart column
#                         with ui.column().classes(f'{CHART_COLUMN_CLASS} flex'):
#                             cf_top_chart_container = ui.card().classes('w-full h-full flex-1')
                    
#                     # Window details row
#                     with ui.row().classes(f'w-full {COLUMN_GAP_Y} mt-6'):
#                         # Spacer
#                         spacer = ui.element('div').classes('shrink-0')
#                         spacer.style(f'width: {RESULTS_COLUMN_WIDTH}')
                        
#                         # Window details
#                         with ui.column().classes(CHART_COLUMN_CLASS):
#                             cf_top_window_details = ui.card().classes('w-full')
#                             cf_top_window_details.style('display: none')
#                             with cf_top_window_details:
#                                 cf_top_window_container = ui.column().classes('gap-3')
                
#                 analysis_ui_refs['cf_top'] = {
#                     'chart_container': cf_top_chart_container,
#                     'rl_lbl': cf_top_rl_lbl,
#                     'sf_lbl': cf_top_sf_lbl,
#                     'stress_lbl': cf_top_stress_lbl,
#                     'tension_lbl': cf_top_tension_lbl,
#                     'bending_lbl': cf_top_bending_lbl,
#                     'pressure_lbl': cf_top_pressure_lbl,
#                     'window_details': cf_top_window_details,
#                     'window_container': cf_top_window_container
#                 }

#     def create_chart_if_needed(analysis_type: str):
#         """Create chart when tab is activated."""
#         print(f"DEBUG: create_chart_if_needed called for {analysis_type}")
        
#         if chart_instances[analysis_type] is not None:
#             print(f"DEBUG: Chart already exists for {analysis_type}")
#             return
        
#         refs = analysis_ui_refs[analysis_type]
#         container = refs.get('chart_container')
#         if not container:
#             print(f"ERROR: No container for {analysis_type}")
#             return
        

#         # Get data if available
#         x_data = []
#         y_data = []
#         sensitivity_y_data = []  # For sensitivity series
#         has_sensitivity = False
        
#         if analysis_type in window_results_storage and window_results_storage[analysis_type]:
#             windows = window_results_storage[analysis_type]
#             x_data = [f"{w['position_mm']:.1f}" for w in windows]
#             y_data = [w['remaining_life'] for w in windows]
            
#             # Check for sensitivity data (for CF analyses)
#             if analysis_type in ['cf_bottom', 'cf_top']:
#                 for window in windows:
#                     if window.get('sensitivity'):
#                         sens = window['sensitivity']
#                         # Check if it's a dataclass or dict
#                         if hasattr(sens, 'critical_remaining_life'):  # It's a dataclass
#                             sensitivity_y_data.append(sens.critical_remaining_life)
#                             has_sensitivity = True
#                         elif isinstance(sens, dict) and 'critical_remaining_life' in sens:  # It's a dict
#                             sensitivity_y_data.append(sens['critical_remaining_life'])
#                             has_sensitivity = True
#                         else:
#                             sensitivity_y_data.append(window['remaining_life'])
#                     else:
#                         # If no sensitivity for this window, use base value
#                         sensitivity_y_data.append(window['remaining_life'])
        
#         # Chart configs
#         chart_configs = {
#             'collapse': {'color': '#3b82f6', 'name': 'Collapse Profile'},
#             'burst': {'color': '#ef4444', 'name': 'Burst Profile'},
#             'cf_bottom': {'color': '#10b981', 'name': 'CF Bottom Profile'},
#             'cf_top': {'color': '#f59e0b', 'name': 'CF Top Profile'}
#         }
        
#         config = chart_configs[analysis_type]
        
#         # Create chart in container
#         with container:
#             container.clear()
#             ui.label(config['name']).classes('font-semibold mb-2')
            
#             # Build chart options
#             chart_options = {
#                 'tooltip': {'trigger': 'axis'},
#                 'grid': {'left': 60, 'right': 30, 'top': 60, 'bottom': 60},
#                 'xAxis': {
#                     'type': 'category',
#                     'name': 'Longitudinal Distance (mm)',
#                     'nameLocation': 'middle',
#                     'nameGap': 35,
#                     'data': x_data
#                 },
#                 'yAxis': {
#                     'type': 'value',
#                     'name': 'Remaining Life (years)',
#                     'nameLocation': 'middle',
#                     'nameGap': 40
#                 },
#                 'series': [{
#                     'name': config['name'],
#                     'type': 'line',
#                     'data': y_data,
#                     'itemStyle': {'color': config['color']},
#                     'lineStyle': {'width': 2},
#                     'areaStyle': {'opacity': 0.1}
#                 }]
#             }
            
#             # Add sensitivity series if available
#             if sensitivity_y_data and has_sensitivity:
#                 chart_options['series'].append({
#                     'name': 'Sensitivity (Max RL)',
#                     'type': 'line',
#                     'data': sensitivity_y_data,
#                     'lineStyle': {
#                         'width': 2,
#                         'type': 'dashed',
#                         'color': '#ff6b6b'
#                     },
#                     'itemStyle': {'color': '#ff6b6b'},
#                     'symbol': 'diamond',
#                     'symbolSize': 4
#                 })
                
#                 # Add legend
#                 chart_options['legend'] = {
#                     'data': [config['name'], 'Sensitivity (Max RL)'],
#                     'top': 10
#                 }
                
#                 print(f"DEBUG: Added sensitivity series with {len(sensitivity_y_data)} points")
#                 print(f"  Base RL range: {min(y_data):.1f} - {max(y_data):.1f}")
#                 print(f"  Sens RL range: {min(sensitivity_y_data):.1f} - {max(sensitivity_y_data):.1f}")
            
#             chart = ui.echart(chart_options).classes('w-full h-full')
            
#             # Store instance
#             chart_instances[analysis_type] = chart
#             refs['chart'] = chart
            
#             # Set up click handler
#             def make_click_handler(a_type):
#                 return lambda e: _handle_chart_click(a_type, e.args if hasattr(e, 'args') else e)
            
#             chart.on('series_click', make_click_handler(analysis_type))
            
#             # Set up actual click events after chart is ready
#             def setup_events():
#                 setup_chart_click_events(chart, analysis_type)
            
#             ui.timer(0.5, setup_events, once=True)
            

#     def on_tab_change():
#         """Create chart when tab becomes visible."""
#         current = tabs.value
#         print(f"DEBUG: Tab changed to {current}")
        
#         # Compare to string values, not tab objects
#         if current == 'Collapse':
#             print("DEBUG: Activating Collapse tab")
#             create_chart_if_needed('collapse')
#         elif current == 'Burst':
#             print("DEBUG: Activating Burst tab")
#             create_chart_if_needed('burst')
#         elif current == 'CF Bottom':
#             print("DEBUG: Activating CF Bottom tab")
#             create_chart_if_needed('cf_bottom')
#         elif current == 'CF Top':
#             print("DEBUG: Activating CF Top tab")
#             create_chart_if_needed('cf_top')
#         elif current == 'Overview':
#             print("DEBUG: Overview tab selected")
#         else:
#             print(f"DEBUG: Unknown tab value: {current}")

#     # Register the handler
#     tabs.on('update:model-value', on_tab_change)
    
#     def _update_individual_charts(out: Dict[str, Any]) -> None:
#         """Update charts if they exist, and always update labels."""
        
#         run_analyses = _last_run_analyses.get('analyses', {})
#         if not run_analyses:
#             run_analyses = {'collapse': True, 'burst': True, 'cf_bottom': True, 'cf_top': True}
        
#         # Update each analysis type
#         for analysis_type in ['collapse', 'burst', 'cf_bottom', 'cf_top']:
#             if not run_analyses.get(analysis_type, False):
#                 continue
                
#             refs = analysis_ui_refs.get(analysis_type, {})
#             if not refs:
#                 continue
                
#             # Update chart if it exists
#             if chart_instances[analysis_type] and analysis_type in window_results_storage:
#                 windows = window_results_storage[analysis_type]
#                 if windows:
#                     x_data = [f"{w['position_mm']:.1f}" for w in windows]
#                     y_data = [w['remaining_life'] for w in windows]
                    
#                     chart = chart_instances[analysis_type]


#                     if analysis_type in ['cf_bottom', 'cf_top']:
#                         # Check if we have sensitivity data
#                         sensitivity_y_data = []
#                         has_sensitivity = False
                        
#                         for window in windows:
#                             if window.get('sensitivity'):
#                                 sens = window['sensitivity']
#                                 if hasattr(sens, 'critical_remaining_life'):
#                                     sensitivity_y_data.append(sens.critical_remaining_life)
#                                     has_sensitivity = True
#                                 elif isinstance(sens, dict) and 'critical_remaining_life' in sens:
#                                     sensitivity_y_data.append(sens['critical_remaining_life'])
#                                     has_sensitivity = True
#                                 else:
#                                     sensitivity_y_data.append(window['remaining_life'])
#                             else:
#                                 sensitivity_y_data.append(window['remaining_life'])
                        
#                         # Rebuild series array based on current sensitivity state
#                         chart_configs = {
#                             'cf_bottom': {'color': '#10b981', 'name': 'CF Bottom Profile'},
#                             'cf_top': {'color': '#f59e0b', 'name': 'CF Top Profile'}
#                         }
#                         config = chart_configs[analysis_type]
                        
#                         # Base series
#                         new_series = [{
#                             'name': config['name'],
#                             'type': 'line',
#                             'data': y_data,
#                             'itemStyle': {'color': config['color']},
#                             'lineStyle': {'width': 2},
#                             'areaStyle': {'opacity': 0.1}
#                         }]
                        
#                         # Add sensitivity series if exists
#                         if sensitivity_y_data and has_sensitivity:
#                             new_series.append({
#                                 'name': 'Sensitivity (Max RL)',
#                                 'type': 'line',
#                                 'data': sensitivity_y_data,
#                                 'lineStyle': {
#                                     'width': 2,
#                                     'type': 'dashed',
#                                     'color': '#ff6b6b'
#                                 },
#                                 'itemStyle': {'color': '#ff6b6b'},
#                                 'symbol': 'diamond',
#                                 'symbolSize': 4
#                             })
#                             # Update legend
#                             chart.options['legend'] = {
#                                 'data': [config['name'], 'Sensitivity (Max RL)'],
#                                 'top': 10
#                             }
#                         else:
#                             # Remove legend if no sensitivity
#                             chart.options.pop('legend', None)
                        
#                         # Replace entire series array
#                         chart.options['xAxis']['data'] = x_data
#                         chart.options['series'] = new_series
#                         chart.update()
                        
#                     else:
#                         # For non-CF analyses, just update data as before
#                         chart.options['xAxis']['data'] = x_data
#                         chart.options['series'][0]['data'] = y_data
#                         chart.update()
#                     # chart.options['xAxis']['data'] = x_data
#                     # chart.options['series'][0]['data'] = y_data
#                     # chart.update()
            
#             # Update labels
#             if analysis_type in window_results_storage and window_results_storage[analysis_type]:
#                 windows = window_results_storage[analysis_type]
#                 if windows:
#                     min_rl = min(w['remaining_life'] for w in windows)
#                     critical = next(w for w in windows if w['remaining_life'] == min_rl)
                    
#                     # Update labels based on analysis type
#                     if analysis_type == 'collapse':
#                         if 'rl_lbl' in refs and refs['rl_lbl']:
#                             refs['rl_lbl'].set_text(f"{critical['remaining_life']:.1f}")
#                         if 'sf_lbl' in refs and refs['sf_lbl']:
#                             refs['sf_lbl'].set_text(f"{critical.get('safety_factor', 0):.3f}")
#                         if 'mawpr_lbl' in refs and refs['mawpr_lbl']:
#                             refs['mawpr_lbl'].set_text(f"{critical.get('mawpr_psi', 0):.1f} psi")
                    
#                     elif analysis_type == 'burst':
#                         if 'rl_lbl' in refs and refs['rl_lbl']:
#                             refs['rl_lbl'].set_text(f"{critical['remaining_life']:.1f}")
#                         if 'rsf_lbl' in refs and refs['rsf_lbl']:
#                             refs['rsf_lbl'].set_text(f"{critical.get('rsf_min', 0):.3f}")
#                         if 'rsfa_limit_lbl' in refs and refs['rsfa_limit_lbl']:
#                             refs['rsfa_limit_lbl'].set_text(f"{critical.get('rsfa_limit', 0):.3f}")
#                         if 'mawp_lbl' in refs and refs['mawp_lbl']:
#                             refs['mawp_lbl'].set_text(f"{critical.get('mawp_psi', 0):.1f} psi")
                    
#                     elif analysis_type == 'cf_bottom':
#                         if 'rl_lbl' in refs and refs['rl_lbl']:
#                             refs['rl_lbl'].set_text(f"{critical['remaining_life']:.1f}")
#                         if 'sf_lbl' in refs and refs['sf_lbl']:
#                             refs['sf_lbl'].set_text(f"{critical.get('safety_factor', 0):.3f}")
#                         if 'stress_lbl' in refs and refs['stress_lbl']:
#                             refs['stress_lbl'].set_text(f"{critical.get('max_stress_mpa', 0):.1f} MPa")
#                         if 'tension_lbl' in refs and refs['tension_lbl']:
#                             refs['tension_lbl'].set_text(f"{inputs.von_mises_bottom_tension_kips:.1f} kips")
#                         if 'bending_lbl' in refs and refs['bending_lbl']:
#                             refs['bending_lbl'].set_text(f"{inputs.von_mises_bottom_bending_ft_kips:.1f} ft-kips")
#                         if 'pressure_lbl' in refs and refs['pressure_lbl']:
#                             refs['pressure_lbl'].set_text(f"{inputs.von_mises_bottom_pressure_psi:.1f} psi")

#                     elif analysis_type == 'cf_top':
#                         if 'rl_lbl' in refs and refs['rl_lbl']:
#                             refs['rl_lbl'].set_text(f"{critical['remaining_life']:.1f}")
#                         if 'sf_lbl' in refs and refs['sf_lbl']:
#                             refs['sf_lbl'].set_text(f"{critical.get('safety_factor', 0):.3f}")
#                         if 'stress_lbl' in refs and refs['stress_lbl']:
#                             refs['stress_lbl'].set_text(f"{critical.get('max_stress_mpa', 0):.1f} MPa")
#                         if 'tension_lbl' in refs and refs['tension_lbl']:
#                             refs['tension_lbl'].set_text(f"{inputs.von_mises_top_tension_kips:.1f} kips")
#                         if 'bending_lbl' in refs and refs['bending_lbl']:
#                             refs['bending_lbl'].set_text(f"{inputs.von_mises_top_bending_ft_kips:.1f} ft-kips")
#                         if 'pressure_lbl' in refs and refs['pressure_lbl']:
#                             refs['pressure_lbl'].set_text(f"{inputs.von_mises_top_pressure_psi:.1f} psi")
    
#     # Helper functions
#     def filter_grid_by_minimum(grid: list, min_value: Optional[float]) -> tuple[list, int]:
#         """
#         Filter grid values below minimum, replacing with None.
#         Returns: (filtered_grid, count_of_filtered_values)
#         """
#         if min_value is None or min_value <= 0:
#             return grid, 0  # No filtering
        
#         filtered = []
#         filtered_count = 0
        
#         for row in grid:
#             filtered_row = []
#             for val in row:
#                 if val is None:
#                     filtered_row.append(None)
#                 else:
#                     try:
#                         if float(val) < min_value:
#                             filtered_row.append(None)  # Filter out
#                             filtered_count += 1
#                         else:
#                             filtered_row.append(val)
#                     except (TypeError, ValueError):
#                         filtered_row.append(None)  # Invalid values
#                         filtered_count += 1
#             filtered.append(filtered_row)
        
#         return filtered, filtered_count


#     def auto_calculate_corrosion_rate():
#         """Auto-calculate corrosion rate from grid data."""
#         try:
#             # Validation 1: Check years_service
#             years_service = values['years_service'].value
#             if not years_service or years_service <= 0:
#                 ui.notify('Years of service must be greater than 0', type='warning')
#                 return
            
#             # Validation 2: Check nominal wall
#             nominal_wall_in = values['nominal_wall_in'].value
#             if not nominal_wall_in or nominal_wall_in <= 0:
#                 ui.notify('Nominal wall thickness must be set', type='warning')
#                 return
            
#             nominal_wall_mm = nominal_wall_in * MM_PER_IN
            
#             # Validation 3: Check if we have grid data
#             if not current_grid:
#                 ui.notify('No grid data available', type='warning')
#                 return
            
#             # Get minimum filter if set
#             min_filter = values['minimum_real_value_mm'].value or 0
            
#             # Filter and collect values (same logic as batch)
#             MIN_REALISTIC_THICKNESS = 0.1  # mm
#             MAX_REALISTIC_THICKNESS = 100.0  # mm
            
#             all_values = []
#             sentinel_count = 0
#             below_min_count = 0
#             total_valid_numeric = 0
            
#             for row in current_grid:
#                 for val in row:
#                     # Skip None/NaN
#                     if val is None or (isinstance(val, float) and math.isnan(val)):
#                         continue
                    
#                     try:
#                         float_val = float(val)
#                         total_valid_numeric += 1
                        
#                         # Filter: Must be in realistic range
#                         if float_val < MIN_REALISTIC_THICKNESS or float_val > MAX_REALISTIC_THICKNESS:
#                             sentinel_count += 1
#                             continue
                        
#                         # Apply minimum filter if set
#                         if min_filter > 0 and float_val < min_filter:
#                             below_min_count += 1
#                             continue
                        
#                         # Value passed all filters
#                         all_values.append(float_val)
                        
#                     except (ValueError, TypeError):
#                         continue
            
#             # Validation 4: Check if we have values
#             if not all_values:
#                 ui.notify(
#                     f'No valid grid values found (checked {total_valid_numeric} cells, '
#                     f'filtered {sentinel_count} sentinel + {below_min_count} below minimum)',
#                     type='warning',
#                     timeout=5000
#                 )
#                 return
            
#             # Get minimum measured thickness
#             t_min_measured = min(all_values)
            
#             # Calculate corrosion rate
#             calculated_rate = (nominal_wall_mm - t_min_measured) / years_service
            
#             # Validation 5: Check for negative rate
#             if calculated_rate < 0:
#                 ui.notify(
#                     f'Cannot calculate: Minimum thickness ({t_min_measured:.3f} mm) exceeds nominal ({nominal_wall_mm:.3f} mm)',
#                     type='warning',
#                     timeout=5000
#                 )
#                 return
            
#             # Update the corrosion rate field
#             values['corrosion_rate_lml_mm_per_yr'].value = round(calculated_rate, 3)
            
#             # Show success message with details
#             ui.notify(
#                 f'OK Calculated: {calculated_rate:.3f} mm/yr\n'
#                 f'Min measured: {t_min_measured:.3f} mm | Nominal: {nominal_wall_mm:.3f} mm\n'
#                 f'Valid values: {len(all_values)} / {total_valid_numeric}',
#                 type='positive',
#                 timeout=5000,
#                 multi_line=True
#             )
            
#             # Mark as dirty to trigger save
#             mark_dirty()
            
#         except Exception as e:
#             ui.notify(f'Calculation failed: {str(e)}', type='negative')
#             import traceback
#             traceback.print_exc()

#     def save_current_inputs():
#         """Save current inputs to session."""
#         data = {k: w.value for k, w in values.items()}
#         data.update(hidden_values)
#         data['analysis_mode'] = 'global' if mode_switch.value else 'local'
#         data['run_cf_sensitivity'] = cf_sensitivity_checkbox.value
#         data['run_collapse'] = analysis_toggles['collapse'].value
#         data['run_burst'] = analysis_toggles['burst'].value
#         data['run_cf_bottom'] = analysis_toggles['cf_bottom'].value
#         data['run_cf_top'] = analysis_toggles['cf_top'].value
        
#         # Ensure start_column is set from the appropriate field based on mode
#         if mode_switch.value and 'global_start_col_points' in values:
#             # In global mode, also save global_start_col_points as start_column
#             data['start_column'] = values['global_start_col_points'].value
#         elif 'start_column' in values:
#             # In local mode, use the start_column field
#             data['start_column'] = values['start_column'].value
            
#         # Add configuration metadata
#         config_metadata = get_configuration_metadata(preset_state, values)
#         data.update(config_metadata)
        
#         # Update session
#         ctx.session_service.update_inputs(session_id, data)

#         # # If from batch, sync back
#         # if is_from_batch and batch_info and inputs_calculated:
#         #     sync_to_batch(data)

#         if is_from_batch and batch_info and not inputs_calculated:
#             # Get current batch item status
#             batch = ctx.batch_service.get_batch_session(batch_info['batch_session_id'])
#             if batch:
#                 item = next((i for i in batch.get('items', []) if i['id'] == session['source_batch_item_id']), None)
#                 if item and item.get('status') == 'complete':
#                     # Mark as pending since inputs changed
#                     ctx.batch_service.update_item_status(
#                         batch_info['batch_session_id'],
#                         session['source_batch_item_id'],
#                         'pending'
#                     )

#         ScreenState.last_saved_values = {k: w.value for k, w in values.items()}
#         ScreenState.is_dirty = False
#         # Clear browser dirty flag
#         ui.run_javascript('window.markClean && window.markClean();')
#         status_lbl.set_text('Inputs saved')
        
#     def mark_dirty(*_):
#         """Mark form as dirty when inputs change."""
#         nonlocal inputs_calculated
        
#         # Skip during auto-population
#         if ScreenState.is_auto_populating:
#             return
        
#         _recompute_derived_inputs()
#         _toggle_window_cards()
        
#         # Check if actually dirty
#         current_values = {k: w.value for k, w in values.items()}
#         if current_values == ScreenState.last_saved_values:
#             return  # No actual change
        
#         ScreenState.is_dirty = True
#         inputs_calculated = False

#         # Update browser dirty flag
#         ui.run_javascript('window.markDirty && window.markDirty();')
        
#         # Update status chip
#         if hasattr(calc_screen, 'update_status'):
#             calc_screen.update_status()

#         # Update configuration status display
#         config_metadata = get_configuration_metadata(preset_state, values)
#         if config_metadata['config_display']:
#             preset_status.set_text(f'OK Using: {config_metadata["config_display"]}')
        
#         recalculate_cleanliness()

#         status_lbl.set_text('Modified - saving in 2s...')
        
#         # Cancel previous save timer
#         if ScreenState.save_timer:
#             ScreenState.save_timer.cancel()
        
#         # Debounced save
#         # async def delayed_save():
#         #     await asyncio.sleep(2)
#         #     save_current_inputs()
#         #     ScreenState.is_dirty = False
#         #     status_lbl.set_text('All changes saved')
#         #     ui.run_javascript('window.markClean && window.markClean();')
#         #     recalculate_cleanliness()
        
#         # ScreenState.save_timer = asyncio.create_task(delayed_save())
#         # Debounced save using ui.timer (maintains UI context)
#         def delayed_save():
#             save_current_inputs()
#             ScreenState.is_dirty = False
#             status_lbl.set_text('All changes saved')
#             ui.run_javascript('window.markClean && window.markClean();')
#             # recalculate_cleanliness()
        
#         ScreenState.save_timer = ui.timer(2.0, delayed_save, once=True)

    
    
#     async def on_calculate_async():
#         nonlocal inputs_calculated, grid_changed

#         if not current_grid:
#             ui.notify('No grid data available', type='error')
#             return
        
#         # Gather inputs (keep all this)
        

#         data = {k: w.value for k, w in values.items()}
#         data.update(hidden_values)
#         data['analysis_mode'] = 'global' if mode_switch.value else 'local'
#         data['run_cf_sensitivity'] = cf_sensitivity_checkbox.value
#         data['run_collapse'] = analysis_toggles['collapse'].value
#         data['run_burst'] = analysis_toggles['burst'].value
#         data['run_cf_bottom'] = analysis_toggles['cf_bottom'].value
#         data['run_cf_top'] = analysis_toggles['cf_top'].value

#         config_metadata = get_configuration_metadata(preset_state, values)
#         data.update(config_metadata)

#         # min_real = values['minimum_real_value_mm'].value
#         # filtered_grid, filtered_count = filter_grid_by_minimum(current_grid, min_real)

#         # if filtered_count > 0:
#         #     ui.notify(f'Filtered {filtered_count} values below {min_real:.3f} mm', 
#         #             type='info', timeout=3000)

#         nominal_mm = get_nominal_mm()
#         min_real_mm = get_min_real_mm()

#         filtered_grid, stats = apply_cleanliness_filter(
#             current_grid,
#             nominal_mm=nominal_mm,
#             min_real_mm=min_real_mm
#         )

#         # Update cleanliness state and card
#         cleanliness_state['stats'] = stats
#         if cleanliness_state.get('card'):
#             cleanliness_state['card'].update(stats)

#         # Notify user about filtering
#         if stats.total_filtered > 0:
#             ui.notify(
#                 f'Filtered {stats.total_filtered} values '
#                 f'({stats.negative_values} negative, {stats.above_threshold} above threshold, {stats.below_min_real} below min real)', 
#                 type='info', timeout=4000
#             )
        
#         c_auto = _derive_c_mm(
#             filtered_grid,
#             float(values['external_diameter_in'].value or 0.0),
#             float(values['internal_diameter_in'].value or 0.0),
#             float(values['nominal_wall_in'].value or 0.0)
#         )
        
#         # Add it to the inputs
#         data['c_auto'] = c_auto

#         run_analyses = {
#             'collapse': analysis_toggles['collapse'].value,
#             'burst': analysis_toggles['burst'].value,
#             'cf_bottom': analysis_toggles['cf_bottom'].value,
#             'cf_top': analysis_toggles['cf_top'].value,
#         }
        
#         _last_run_analyses['analyses'] = run_analyses
        
#         # Update UI
#         status_lbl.set_text('Calculating…')
#         calc_btn.disable()
#         pb.set_value(0.02)
        
#         # Progress handling
#         def _progress(frac: float, label: str = '') -> None:
#             try:
#                 prog_q.put_nowait((max(0.0, min(1.0, float(frac))), label or ''))
#             except Exception:
#                 pass
        
#         # Progress monitor (keep this)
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
#             status_lbl.classes(remove='text-red-600')
#             status_lbl.classes(add='text-gray-500')  
#             status_lbl.set_text('Calculating...')
#             calc_screen.update_status('calculating')
#             # CALL SERVICE - it does everything
#             analysis_id, out = await asyncio.to_thread(
#                 ctx.analysis_service.run_analysis,
#                 analysis_type='corrosion_lml',
#                 session_id=session_id,
#                 dataset_id=session['dataset_id'],
#                 inputs=data,
#                 grid_data=filtered_grid,
#                 progress_callback=_progress,
#                 run_analyses=run_analyses,
#                 batch_item_id=session.get('source_batch_item_id') 
#             )

#             status_lbl.classes(remove='text-red-600')
#             status_lbl.classes(add='text-gray-600')  
#             status_lbl.set_text('OK Complete')
#             calc_screen.update_status('complete')

#             # out['filtered_values_count'] = filtered_count
#             # out['minimum_real_value_mm'] = min_real
#             out['filtered_values_count'] = stats.total_filtered
#             out['minimum_real_value_mm'] = min_real_mm
#             out['cleanliness_pct'] = stats.final_cleanliness_pct

#             calc_screen.last_analysis_id = analysis_id
#         except ValueError as e:
#             # User-friendly validation errors
#             ui.notify(str(e), type='negative', timeout=10000)
#             status_lbl.set_text('❌ Calculation failed')  # ✅ Update status
#             status_lbl.classes('text-red-600')  # ✅ Make it red
#             calc_screen.update_status('error')
#             calc_btn.enable()
#             return
#         except Exception as e:
#             # Unexpected errors
#             error_msg = f'Calculation error: {str(e)}'
#             if 'division by zero' in str(e).lower():
#                 error_msg += '\n\nThis indicates extreme wall thinning. Check your grid data for very low thickness values.'
            
#             ui.notify(error_msg, type='negative', timeout=10000)
#             status_lbl.set_text('❌ Error')  # ✅ Update status
#             status_lbl.classes('text-red-600')  # ✅ Make it red
#             calc_screen.update_status('error')
#             calc_btn.enable()
            
#             import traceback
#             print(traceback.format_exc())  # Log full error for debugging
#             return
#         finally:
#             drain_task.cancel()
        
#         pb.set_value(1.0)
        
#         # ✅ SAVE CHECKPOINT
#         current_dataset_hash = ctx.datasets.get_hash(session['dataset_id'])
#         ctx.session_service.update_session(session_id, {
#             'grid_hash': current_dataset_hash
#         })
#         session['grid_hash'] = current_dataset_hash
        
        
        
#         # Store window results
#         if 'windows' in out:
#             window_results_storage.clear()
#             for analysis_type in ['collapse', 'burst', 'cf_bottom', 'cf_top']:
#                 if analysis_type in out['windows']:
#                     window_results_storage[analysis_type] = out['windows'][analysis_type]
        
#         # Display results
#         push_results(out)
#         _update_lml_table_and_chart(out)
#         _update_individual_charts(out)
        
#         # Show tabs
#         tabs_container.visible = True
#         tab_refs['overview'].visible = True
#         # for key, toggle in analysis_toggles.items():
#         #     if toggle.value:
#         #         tab_refs[key].visible = True
#         for key, toggle in analysis_toggles.items():
#             tab_refs[key].visible = toggle.value 
        
#         calc_screen.last_output = out
        
#         # Done!
#         status_lbl.set_text('Up to date')
#         if hasattr(calc_screen, 'update_status'):
#             calc_screen.update_status()
#         calc_btn.enable()
#         inputs_calculated = True
#         grid_changed = False
#         # ✅ Hide warning card if it exists
#         if hasattr(calc_screen, 'warning_card') and calc_screen.warning_card:
#             calc_screen.warning_card.set_visibility(False)

#         if hasattr(calc_screen, 'update_status'):
#             calc_screen.update_status()
            
#         ui.notify('Calculation complete', type='positive')
#         ScreenState.is_dirty = False
#         ui.run_javascript('window.markClean && window.markClean();')

#         refreshed_session = ctx.session_service.get_session(session_id)
#         session.update(refreshed_session)  

#         if hasattr(calc_screen, 'update_status'):
#             calc_screen.update_status()

#         # Update batch item if from batch
#         if is_from_batch and batch_info:
#             # Mark as complete
#             ctx.batch_service.update_item_status(
#                 batch_info['batch_session_id'],
#                 session['source_batch_item_id'],
#                 'complete'
#             )
#             # Update results
#             if out:
#                 ctx.batch_service.update_batch_item_results(
#                     session['source_batch_item_id'], 
#                     out
#                 )

#     def _derive_c_mm(grid: list[list[float]] | None,
#                     ext_in: float, int_in: float, t_nom_in: float,
#                     default_bins: int = 64) -> float:
#         """Arc length per circumferential bin at the inner wall."""
#         if (int_in or 0) > 0:
#             d_in_mm = float(int_in) * MM_PER_IN
#         else:
#             d_in_mm = max(0.0, (float(ext_in) - 2.0 * float(t_nom_in)) * MM_PER_IN)

#         if grid and len(grid) and len(grid[0]):
#             n_rows, n_cols = len(grid), len(grid[0])
#             N = min(n_rows, n_cols)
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

#     def recalculate_cleanliness():
#         '''Recalculate cleanliness stats and update UI.'''
#         # Guard against recursive calls during UI updates
#         if getattr(recalculate_cleanliness, '_running', False):
#             return None
        
#         try:
#             recalculate_cleanliness._running = True
            
#             # Get current parameters
#             nominal_mm = get_nominal_mm()
#             min_real_mm = get_min_real_mm()
            
#             # Get grid data
#             grid_data = ctx.datasets.get_grid(session['dataset_id'])
            
#             # Calculate stats
#             stats = calculate_cleanliness(grid_data, nominal_mm, min_real_mm)
#             cleanliness_state['stats'] = stats
            
#             # Update card if it exists
#             if cleanliness_state.get('card'):
#                 cleanliness_state['card'].update(stats)
            
#             return stats
            
#         except Exception as e:
#             print(f"Error calculating cleanliness: {e}")
#             import traceback
#             traceback.print_exc()
#             return None
#         finally:
#             recalculate_cleanliness._running = False
    
#     def on_cleanliness_view_change(mode: str):
#         '''Handle cleanliness view mode change.'''
#         cleanliness_state['view_mode'] = mode
        
#         # Update grid display if grid_screen integration is done
#         # This will be used later for grid_screen integration
#         print(f"Cleanliness view mode changed to: {mode}")

#     # ---------- layout (two columns) ----------
#     # with ui.element('div').classes('w-full max-w-[1920px] mx-auto'):
#     with ui.element('div').classes(CONTAINER_CLASS):
#         # with ui.row().classes('w-full gap-6 px-3 mt-2 items-start flex-wrap'):
#         with ui.row().classes(f'w-full {COLUMN_GAP_X} items-start'):
            
#             # COL 1: INPUTS
#             # with ui.column().classes('basis-[560px] shrink-0 max-w-full gap-3'):
#             # COL 1: INPUTS (fixed width)
#             input_column = ui.column().classes('w-[35%] shrink-0 gap-3')
#             with input_column:
#                 preset_state = {
#                     'selected_model': None,
#                     'selected_pipe_type': None,
#                     'selected_joint_type': 'Slick'
#                 }

#                 # CARD 0 - Presets (NEW)
#                 with ui.card().classes('w-full'):
#                     ui.label('Configuration Presets').classes('card-title mb-2')
#                     # ui.label('Select manufacturer and configuration to auto-populate fields').classes('text-xs text-gray-500 mb-3')
                    
#                     with ui.row().classes('gap-3 w-full items-end'):
#                         # Manufacturer/Model selection
#                         model_select = ui.select(
#                             # get_manufacturers(),
#                             ctx.preset_service.get_manufacturers(),
#                             label='Riser Model',
#                             value=None,
#                             clearable=True,
#                             on_change=lambda e: on_model_change(e.value)
#                         ).props('outlined dense').classes('flex-1')
#                         model_select.tooltip('Select manufacturer model to load presets')
                        
#                         # Pipe type selection (hidden initially)
#                         pipe_type_select = ui.select(
#                             # get_pipe_types(),
#                             ctx.preset_service.get_pipe_types(),
#                             label='Pipe Configuration',
#                             value=None,
#                             clearable=True,
#                             on_change=lambda e: on_pipe_type_change(e.value)
#                         ).props('outlined dense').classes('flex-1')
#                         pipe_type_select.visible = False
                        
#                         # Joint type container (will be populated dynamically)
#                         joint_container = ui.element('div').classes('flex-1')
                        
#                     # Status indicator
#                     preset_status = ui.label('').classes('text-sm text-gray-600 italic mt-2')
                    
#                     # Store references for joint selector
#                     joint_select_ref = {'widget': None}

#                     # Helper functions for presets
#                     def setup_joint_selector():
#                         """Setup the joint type selector for Main Tube."""
#                         joint_container.clear()
                        
#                         # if preset_state['selected_pipe_type'] and requires_joint_selection(preset_state['selected_pipe_type']):
#                         #     with joint_container:
#                         #         joint_select = ui.select(
#                         #             get_joint_types(),
#                         if preset_state['selected_pipe_type'] and ctx.preset_service.requires_joint_selection(preset_state['selected_pipe_type']):
#                             with joint_container:
#                                 joint_select = ui.select(
#                                     ctx.preset_service.get_joint_types(
#                                         preset_state['selected_model'],
#                                         preset_state['selected_pipe_type']
#                                     ),
#                                     label='Joint Type',
#                                     value=preset_state['selected_joint_type'],
#                                     on_change=lambda e: on_joint_type_change(e.value)
#                                 ).props('outlined dense').classes('w-full')
#                                 joint_select_ref['widget'] = joint_select
                    
#                     def on_model_change(model):
#                         """Handle manufacturer model selection."""
#                         preset_state['selected_model'] = model
                        
#                         if not model:
#                             pipe_type_select.visible = False
#                             preset_status.set_text('')
#                             joint_container.clear()
#                             return
                        
#                         # Check if manufacturer has presets
#                         # if not has_presets(model):
#                         if not ctx.preset_service.has_presets(model):
#                             preset_status.set_text(f'{model} presets not configured yet')
#                             pipe_type_select.visible = False
#                             return
                        
#                         # Show and update pipe type selector
#                         # available_types = get_pipe_types(model)
#                         available_types = ctx.preset_service.get_pipe_types(model)
#                         pipe_type_select.set_options(available_types)
#                         pipe_type_select.set_value(None)
#                         pipe_type_select.visible = True
#                         preset_status.set_text('')  # Clear status when changing model
                    
#                     def on_pipe_type_change(pipe_type):
#                         """Handle pipe type selection - auto-populate fields."""
#                         preset_state['selected_pipe_type'] = pipe_type
                        
#                         if not pipe_type:
#                             joint_container.clear()
#                             return

#                         if ScreenState.is_auto_populating:
#                             return
        
#                         # if requires_joint_selection(pipe_type):
#                         if ctx.preset_service.requires_joint_selection(pipe_type):
#                             # For Main Tube, setup joint selector and auto-populate with default Slick
#                             setup_joint_selector()
#                             # Automatically populate with Slick as default
#                             preset_state['selected_joint_type'] = 'Slick'
#                             auto_populate_fields()
#                         else:
#                             # For other pipe types, clear joint and auto-populate immediately
#                             joint_container.clear()
#                             preset_state['selected_joint_type'] = None
#                             auto_populate_fields()
                    
#                     def on_joint_type_change(joint_type):
#                         """Handle joint type selection."""
#                         preset_state['selected_joint_type'] = joint_type
#                         auto_populate_fields()
                    
#                     def auto_populate_fields():
#                         """Populate all fields from selected preset."""
#                         if not preset_state['selected_model'] or not preset_state['selected_pipe_type']:
#                             return
                        
#                         # joint_type = preset_state.get('selected_joint_type') if requires_joint_selection(preset_state['selected_pipe_type']) else None
#                         # preset_values = get_preset(preset_state['selected_model'], preset_state['selected_pipe_type'], joint_type)
                        
#                         # if not preset_values:
#                         #     preset_status.set_text(f'No preset for {preset_state["selected_model"]} - {preset_state["selected_pipe_type"]}')
#                         #     return

#                         joint_type = preset_state.get('selected_joint_type') if ctx.preset_service.requires_joint_selection(preset_state['selected_pipe_type']) else None

#                         # Get preset from database
#                         preset = ctx.preset_service.get_preset_by_config(
#                             preset_state['selected_model'],
#                             preset_state['selected_pipe_type'],
#                             joint_type
#                         )

#                         if not preset:
#                             preset_status.set_text(f'No preset for {preset_state["selected_model"]} - {preset_state["selected_pipe_type"]}')
#                             return

#                         preset_values = preset['inputs']

#                         # Record usage
#                         ctx.preset_service.record_usage(preset['id'])
                        
#                         # SET FLAG TO TRUE BEFORE POPULATING
#                         ScreenState.is_auto_populating = True
                        
#                         try:
#                             # Apply values to all input fields
#                             applied_count = 0
#                             for key, value in preset_values.items():
#                                 if key in values:
#                                     widget = values[key]
#                                     if hasattr(widget, 'set_value'):
#                                         widget.set_value(value)
#                                     elif hasattr(widget, 'value'):
#                                         widget.value = value
#                                     applied_count += 1
                            
#                             # Update pipe_type dropdown
#                             if 'pipe_type' in values and preset_state['selected_pipe_type']:
#                                 values['pipe_type'].set_value(preset_state['selected_pipe_type'])
                            
#                             # Ensure start_column has default
#                             if 'start_column' not in preset_values and 'start_column' in values:
#                                 values['start_column'].value = 10
                        
#                         finally:
#                             # ALWAYS SET FLAG BACK TO FALSE (even if error occurs)
#                             ScreenState.is_auto_populating = False
                        
#                         # Update status - fresh preset, not modified
#                         config_desc = f"{preset_state['selected_model']} - {preset_state['selected_pipe_type']}"
#                         if joint_type:
#                             config_desc += f" ({joint_type})"
#                         preset_status.set_text(f'OK Loaded: {config_desc}')
                        
#                         # Flash effect
#                         ui.run_javascript('''
#                             document.querySelectorAll('.blue-input').forEach(el => {
#                                 el.style.transition = 'background-color 0.3s';
#                                 el.style.backgroundColor = '#e0f2fe';
#                                 setTimeout(() => {
#                                     el.style.backgroundColor = '';
#                                 }, 500);
#                             });
#                         ''')
                        
#                         # Check if we just changed inputs after having results
#                         nonlocal inputs_calculated
#                         if preserved_results or (hasattr(calc_screen, 'last_output') and calc_screen.last_output):
#                             # We had results but just loaded a new preset
#                             inputs_calculated = False
                            
#                             # Update status chip to show recalc needed
#                             if hasattr(calc_screen, 'update_status'):
#                                 calc_screen.update_status()
                            
#                             # Mark batch item as pending if from batch
#                             if is_from_batch and batch_info:
#                                 batch = ctx.batch_service.get_batch_session(batch_info['batch_session_id'])
#                                 if batch:
#                                     item = next((i for i in batch.get('items', []) if i['id'] == session['source_batch_item_id']), None)
#                                     if item and item.get('status') == 'complete':
#                                         ctx.batch_service.update_item_status(
#                                             batch_info['batch_session_id'],
#                                             session['source_batch_item_id'],
#                                             'pending'
#                                         )
#                         recalculate_cleanliness()                
#                         # Save the fresh preset state
#                         save_current_inputs()

#                 # CARD 1 - Pipe Geometry
#                 with ui.card().classes('w-full'):
#                     ui.label('Pipe Geometry').classes('card-title')
#                     with ui.grid(columns=3).classes('gap-2 w-full'):
#                         # values['pipe_type'] = ui.select(
#                         #     options=['Main Tube', 'Choke/Kill Line', 'Booster Line'],
#                         #     value=inputs.pipe_type, label='Pipe Type'
#                         # ).classes(BLUE)
#                         values['pipe_type'] = ui.select(
#                             options=['Main Tube', 'Choke/Kill Line', 'Booster Line'],
#                             value=inputs.pipe_type, 
#                             label='Pipe Type',
#                             on_change=lambda e: on_manual_pipe_type_change(e.value)
#                         ).classes(BLUE)
                        

#                         values['external_diameter_in'] = ui.number(
#                             value=inputs.external_diameter_in, min=0, step=0.001, 
#                             label='External Diameter (in)'
#                         ).classes(BLUE)
                        
#                         values['internal_diameter_in'] = ui.number(
#                             value=inputs.internal_diameter_in, min=0, step=0.001, 
#                             label='Internal Diameter (in)'
#                         ).classes(BLUE)
                        
#                         values['nominal_wall_in'] = ui.number(
#                             value=inputs.nominal_wall_in, min=0, step=0.001, 
#                             label='Nominal Wall Thickness (in)'
#                         ).classes(BLUE)

#                         # Calculated values (read-only)
#                         values['min_req_wt_mm'] = ui.number(
#                             value=0.0, min=0, label='Min Required WT (mm)'
#                         ).props('readonly').classes('gray-input')
                        
#                         values['reference_wall_thickness_mm'] = ui.number(
#                             value=_round3(inputs.nominal_wall_in * MM_PER_IN), min=0,
#                             label='Reference WT (mm)'
#                         ).props('readonly').classes('gray-input')

#                 # CARD 2 - Material & Corrosion
#                 with ui.card().classes('w-full'):
#                     # ui.label('Material Properties').classes('card-title')
#                     with ui.row().classes('items-center justify-between'):
#                         ui.label('Material Properties').classes('card-title')
#                         # Auto-corrosion button
#                         ui.button(icon='calculate', on_click=auto_calculate_corrosion_rate).props(
#                             'flat dense size=sm'
#                         ).classes('text-blue-600').tooltip(
#                             'Auto-calculate corrosion rate from grid data:\n'
#                             '(Nominal - Min Measured) / Years Service'
#                         )
#                         # ui.label('Auto-Corrosion').classes('text-xs text-blue-600')

#                     with ui.grid(columns=3).classes('gap-2 w-full'):
#                         values['yield_capacity_psi'] = ui.number(
#                             value=inputs.yield_capacity_psi, min=0, step=0.001,
#                             label='Yield Capacity (psi)'
#                         ).classes(BLUE)
                        
#                         values['allowable_stress_psi'] = ui.number(
#                             value=inputs.allowable_stress_psi, min=0, step=0.001,
#                             label='Allowable Stress (psi)'
#                         ).classes(BLUE)
                        
#                         values['weld_efficiency_ec'] = ui.number(
#                             value=inputs.weld_efficiency_ec, min=0, max=1, step=0.001,
#                             label='Weld Efficiency Ec'
#                         ).classes(BLUE)
                        
#                         values['corrosion_rate_lml_mm_per_yr'] = ui.number(
#                             value=inputs.corrosion_rate_lml_mm_per_yr, min=0, step=0.001,
#                             label='Corrosion Rate LML (mm/yr)'
#                         ).classes(BLUE)
                        
#                         values['corrosion_rate_gml_mm_per_yr'] = ui.number(
#                             value=_round3(inputs.corrosion_rate_lml_mm_per_yr), min=0,
#                             label='Corrosion Rate GML (mm/yr)'
#                         ).props('readonly').classes('gray-input')
                        
#                         values['years_service'] = ui.number(
#                             value=inputs.years_service, min=0, step=0.001, 
#                             label='Years of Service'
#                         ).classes(BLUE)

#                 # CARD 3 - Grid Spacing
#                 with ui.card().classes('w-full'):
#                     ui.label('Grid Spacing').classes('card-title')
#                     with ui.grid(columns=2).classes('gap-2 w-full'):
#                         values['s_mm'] = ui.number(
#                             value=inputs.s_mm, min=0, step=0.001, 
#                             label='s - Axial Spacing (mm)'
#                         ).classes(BLUE)
                        
#                         values['c_factor'] = ui.number(
#                             value=inputs.c_factor, min=0, step=0.001,
#                             label='c - Circumferential (mm)'
#                         ).props('readonly').classes('gray-input')

#                 # CARD 4 - Design Loads
#                 with ui.card().classes('w-full'):
#                     ui.label('Design Loads').classes('card-title')
#                     with ui.grid(columns=3).classes('gap-2 w-full'):        
#                         values['collapse_pressure_psi'] = ui.number(
#                             value=inputs.collapse_pressure_psi, min=0, step=0.001,
#                             label='Collapse Pressure (psi)'
#                         ).classes(BLUE)
                        
#                         values['axial_tension_kips'] = ui.number(
#                             value=inputs.axial_tension_kips, min=0, step=0.001,
#                             label='Axial Tension (kips)'
#                         ).classes(BLUE)
                        
#                         values['bending_my_ft_kips'] = ui.number(
#                             value=inputs.bending_my_ft_kips, min=0, step=0.001,
#                             label='Bending Moment M(y) (ft-kips)'
#                         ).classes(BLUE)
                        
#                         values['rsfa'] = ui.number(
#                             value=inputs.rsfa, min=0, max=10, step=0.001, 
#                             label='RSFa'
#                         ).classes(BLUE)

#                 # CARD 5 - von Mises Table (for Circumferential Flaw)
#                 with ui.card().classes('w-full'):
#                     ui.label('Von Mises Loads (Circumferential Flaw)').classes('card-title')
#                     with ui.grid(columns=4).classes('gap-2 w-full'):
#                         ui.label('').classes('muted text-xs')
#                         ui.label('Tension (kips)').classes('muted text-xs')
#                         ui.label('Bending (ft-kips)').classes('muted text-xs')
#                         ui.label('Pressure (psi)').classes('muted text-xs')

#                         ui.label('Top').classes('muted')
#                         values['von_mises_top_tension_kips'] = ui.number(
#                             value=inputs.von_mises_top_tension_kips, min=0, step=0.001
#                         ).classes(BLUE)
#                         values['von_mises_top_bending_ft_kips'] = ui.number(
#                             value=inputs.von_mises_top_bending_ft_kips, min=0, step=0.001
#                         ).classes(BLUE)
#                         values['von_mises_top_pressure_psi'] = ui.number(
#                             value=inputs.von_mises_top_pressure_psi, min=0, step=0.001
#                         ).classes(BLUE)

#                         ui.label('Bottom').classes('muted')
#                         values['von_mises_bottom_tension_kips'] = ui.number(
#                             value=inputs.von_mises_bottom_tension_kips, min=0, step=0.001
#                         ).classes(BLUE)
#                         values['von_mises_bottom_bending_ft_kips'] = ui.number(
#                             value=inputs.von_mises_bottom_bending_ft_kips, min=0, step=0.001
#                         ).classes(BLUE)
#                         values['von_mises_bottom_pressure_psi'] = ui.number(
#                             value=inputs.von_mises_bottom_pressure_psi, min=0, step=0.001
#                         ).classes(BLUE)

#                 # CARD 6 - Hydrostatics
#                 with ui.card().classes('w-full'):
#                     ui.label('Hydrostatics').classes('card-title')
#                     with ui.grid(columns=3).classes('gap-2 w-full'):
#                         values['top_internal_pressure_psi'] = ui.number(
#                             value=inputs.top_internal_pressure_psi, min=0, step=0.001,
#                             label='Top Internal Pressure (psi)'
#                         ).classes(BLUE)
#                         values['internal_mud_ppg'] = ui.number(
#                             value=inputs.internal_mud_ppg, min=0, step=0.001,
#                             label='Internal Mud (ppg)'
#                         ).classes(BLUE)
#                         values['water_depth_ft'] = ui.number(
#                             value=inputs.water_depth_ft, min=0, step=0.001,
#                             label='Water Depth (ft)'
#                         ).classes(BLUE)
                        
#                         # Calculated hydrostatic pressures
#                         values['bottom_internal_pressure_psi'] = ui.number(
#                             value=0.0, min=0,
#                             label='Bottom Internal Pressure (psi)'
#                         ).props('readonly').classes('gray-input')
                        
#                         values['bottom_external_pressure_psi'] = ui.number(
#                             value=0.0, min=0,
#                             label='Bottom External Pressure (psi)'
#                         ).props('readonly').classes('gray-input')
                        
#                         values['differential_pressure_psi'] = ui.number(
#                             value=0.0, min=0,
#                             label='Differential Pressure (psi)'
#                         ).props('readonly').classes('gray-input')

#                 # CARD 7 - WT Data Analysis Options
#                 local_card = ui.card().classes('w-full')
#                 with local_card:
#                     ui.label('WT Data - Local (LML) Options').classes('card-title')
#                     with ui.grid(columns=4).classes('gap-2 w-full'):
#                         values['axial_lml_col_size'] = ui.number(value=30, min=1, step=1,
#                                                                  label='Axial Column Size').classes(BLUE)
#                         values['collapse_lml_col_size'] = ui.number(value=30, min=1, step=1,
#                                                                     label='Collapse Column Size').classes(BLUE)
#                         values['von_mises_lml_col_size'] = ui.number(value=30, min=1, step=1,
#                                                                      label='von Mises Column Size').classes(BLUE)
#                         values['burst_lml_col_size'] = ui.number(value=30, min=1, step=1,
#                                                                  label='Burst Column Size').classes(BLUE)
#                         values['start_column'] = ui.number(
#                             value=inputs.start_column, min=1, step=1,
#                             label='Start Column'
#                         ).classes(BLUE)
                        
#                 global_card = ui.card().classes('w-full')
#                 with global_card:
#                     ui.label('WT Data - Global Options').classes('card-title')
#                     with ui.grid(columns=3).classes('gap-2 w-full'):
#                         values['global_window_points'] = ui.number(
#                             value=30, min=0, step=1, label='Window Size (pts)'
#                         ).classes(BLUE)
#                         values['global_window_step_points'] = ui.number(
#                             value=15, min=0, step=1, label='Step Size (pts)'
#                         ).classes(BLUE)
#                         values['global_start_col_points'] = ui.number(
#                             value=10, min=0, step=1, label='Start Column (pts)'
#                         ).classes(BLUE)
#                         values['minimum_real_value_mm'] = ui.number(
#                             value=inputs.minimum_real_value_mm,
#                             min=0,
#                             step=0.001,
#                             label='Min Real Value (mm)'
#                         ).classes(BLUE)
#                         values['minimum_real_value_mm'].tooltip(
#                             'Optional: Filter out grid values below this threshold'
#                         )


#             # COL 2: CHART and TABLE (rest remains same)
#             # with ui.column().classes('w-[620px] grow max-w-full gap-3'):
#             chart_column = ui.column().classes('flex-1 min-w-0 gap-3')
#             with chart_column:
#                 with ui.card().classes('w-full'):
#                     ui.label('LML / Global Remaining Life Results').classes('card-title')
#                     chart = ui.echart({
#                         'tooltip': {'trigger': 'axis'},
#                         'legend': {'top': 6, 'left': 'center'},
#                         'grid': {'left': 64, 'right': 24, 'top': 64, 'bottom': 44},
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
#                         'series': [],
#                     }).classes('w-full h-[400px]')
#                     _lml_chart_ref['chart'] = chart
#                     chart.update()
                
#                 # with ui.card().classes(''):
#                 #     ui.label('Minimum Remaining Life Table').classes('card-title mb-3')
                    
#                 #     columns = [
#                 #         {
#                 #             'name': 'mode', 
#                 #             'label': 'Analysis Type', 
#                 #             'field': 'mode', 
#                 #             'align': 'left',
#                 #             'sortable': True
#                 #         },
#                 #         {
#                 #             'name': 'rl', 
#                 #             'label': 'Remaining Life (years)', 
#                 #             'field': 'rl', 
#                 #             'align': 'center',
#                 #             'sortable': True
#                 #         },
#                 #         {
#                 #             'name': 'pos', 
#                 #             'label': 'Position (mm)', 
#                 #             'field': 'pos', 
#                 #             'align': 'center',
#                 #             'sortable': True
#                 #         },
#                 #     ]
                    
#                 #     tbl = ui.table(
#                 #         columns=columns,
#                 #         rows=[],
#                 #         row_key='mode'
#                 #     ).classes('').style('min-width: 500px; min-height: 180px')
                    
#                 #     # Style the table
#                 #     tbl.props('flat dense')
                    
#                 #     # Add color coding for remaining life values
#                 #     tbl.add_slot('body-cell-rl', '''
#                 #         <q-td :props="props">
#                 #             <div class="text-center">
#                 #                 <span v-if="props.value !== null && props.value !== undefined" 
#                 #                     :class="{
#                 #                         'text-red-600 font-bold': props.value < 20,
#                 #                         'text-amber-600 font-semibold': props.value >= 20 && props.value < 50,
#                 #                         'text-green-600': props.value >= 50
#                 #                     }">
#                 #                     {{ typeof props.value === 'number' ? props.value.toFixed(1) : props.value }}
#                 #                 </span>
#                 #                 <span v-else class="text-gray-400">-</span>
#                 #             </div>
#                 #         </q-td>
#                 #     ''')
                    
#                 #     # Style position column
#                 #     tbl.add_slot('body-cell-pos', '''
#                 #         <q-td :props="props">
#                 #             <div class="text-center font-mono text-sm">
#                 #                 <span v-if="props.value !== null && props.value !== undefined">
#                 #                     {{ typeof props.value === 'number' ? props.value.toFixed(1) : props.value }}
#                 #                 </span>
#                 #                 <span v-else class="text-gray-400">-</span>
#                 #             </div>
#                 #         </q-td>
#                 #     ''')
                    
#                 #     # Style the mode column with colored badges
#                 #     tbl.add_slot('body-cell-mode', '''
#                 #         <q-td :props="props">
#                 #             <q-badge 
#                 #                 :color="props.value === 'Collapse' ? 'blue' :
#                 #                         props.value === 'Burst' ? 'red' :
#                 #                         props.value === 'CF Bottom' ? 'green' :
#                 #                         props.value === 'CF Top' ? 'amber' : 'grey'"
#                 #                 class="px-2 py-1">
#                 #                 {{ props.value }}
#                 #             </q-badge>
#                 #         </q-td>
#                 #     ''')
                    
#                 #     _lml_tbl_ref['tbl'] = tbl










#                 with ui.row().classes('w-full gap-4 items-start'):
    
#                     # LEFT: Cleanliness Card
#                     with ui.column():
#                         cleanliness_container = ui.element('div').classes('w-full')
#                         cleanliness_state['card'] = CleanlinessCard(
#                             cleanliness_container,
#                             on_view_change=on_cleanliness_view_change
#                         )

#                     # LEFT: Minimum Remaining Life Table
#                     with ui.card().classes('flex-1'):
#                         ui.label('Minimum Remaining Life Table').classes('card-title mb-3')
                        
#                         columns = [
#                             {
#                                 'name': 'mode', 
#                                 'label': 'Analysis Type', 
#                                 'field': 'mode', 
#                                 'align': 'left',
#                                 'sortable': True
#                             },
#                             {
#                                 'name': 'rl', 
#                                 'label': 'Remaining Life (years)', 
#                                 'field': 'rl', 
#                                 'align': 'center',
#                                 'sortable': True
#                             },
#                             {
#                                 'name': 'pos', 
#                                 'label': 'Position (mm)', 
#                                 'field': 'pos', 
#                                 'align': 'center',
#                                 'sortable': True
#                             },
#                         ]
                        
#                         tbl = ui.table(
#                             columns=columns,
#                             rows=[],
#                             row_key='mode'
#                         ).classes('').style('min-width: 500px; min-height: 180px')
                        
#                         # Style the table
#                         tbl.props('flat dense')
                        
#                         # Add color coding for remaining life values
#                         tbl.add_slot('body-cell-rl', '''
#                             <q-td :props="props">
#                                 <div class="text-center">
#                                     <span v-if="props.value !== null && props.value !== undefined" 
#                                         :class="{
#                                             'text-red-600 font-bold': props.value < 20,
#                                             'text-amber-600 font-semibold': props.value >= 20 && props.value < 50,
#                                             'text-green-600': props.value >= 50
#                                         }">
#                                         {{ typeof props.value === 'number' ? props.value.toFixed(1) : props.value }}
#                                     </span>
#                                     <span v-else class="text-gray-400">-</span>
#                                 </div>
#                             </q-td>
#                         ''')
                        
#                         # Style position column
#                         tbl.add_slot('body-cell-pos', '''
#                             <q-td :props="props">
#                                 <div class="text-center font-mono text-sm">
#                                     <span v-if="props.value !== null && props.value !== undefined">
#                                         {{ typeof props.value === 'number' ? props.value.toFixed(1) : props.value }}
#                                     </span>
#                                     <span v-else class="text-gray-400">-</span>
#                                 </div>
#                             </q-td>
#                         ''')
                        
#                         # Style the mode column with colored badges
#                         tbl.add_slot('body-cell-mode', '''
#                             <q-td :props="props">
#                                 <q-badge 
#                                     :color="props.value === 'Collapse' ? 'blue' :
#                                             props.value === 'Burst' ? 'red' :
#                                             props.value === 'CF Bottom' ? 'green' :
#                                             props.value === 'CF Top' ? 'amber' : 'grey'"
#                                     class="px-2 py-1">
#                                     {{ props.value }}
#                                 </q-badge>
#                             </q-td>
#                         ''')
                        
#                         _lml_tbl_ref['tbl'] = tbl

#                 # Side-by-side: Min RL Table + Cleanliness Card
#                 # with ui.row().classes('w-full gap-4 items-start'):
                    
#                 #     # LEFT: Minimum Remaining Life Table
#                 #     with ui.card().classes('flex-1'):
#                 #         ui.label('Minimum Remaining Life Table').classes('card-title mb-3')
                        
#                 #         columns = [
#                 #             {
#                 #                 'name': 'mode', 
#                 #                 'label': 'Analysis Type', 
#                 #                 'field': 'mode', 
#                 #                 'align': 'left',
#                 #                 'sortable': True
#                 #             },
#                 #             {
#                 #                 'name': 'rl', 
#                 #                 'label': 'Remaining Life (years)', 
#                 #                 'field': 'rl', 
#                 #                 'align': 'center',
#                 #                 'sortable': True
#                 #             },
#                 #             {
#                 #                 'name': 'pos', 
#                 #                 'label': 'Position (mm)', 
#                 #                 'field': 'pos', 
#                 #                 'align': 'center',
#                 #                 'sortable': True
#                 #             },
#                 #         ]
                        
#                 #         tbl = ui.table(
#                 #             columns=columns,
#                 #             rows=[],
#                 #             row_key='mode'
#                 #         ).classes('').style('min-width: 400px; min-height: 180px')
                        
#                 #         # Style the table
#                 #         tbl.props('flat dense')
                        
#                 #         # Add color coding for remaining life values
#                 #         tbl.add_slot('body-cell-rl', '''
#                 #             <q-td :props="props">
#                 #                 <div class="text-center">
#                 #                     <span v-if="props.value !== null && props.value !== undefined" 
#                 #                         :class="{
#                 #                             'text-red-600 font-bold': props.value < 20,
#                 #                             'text-amber-600 font-semibold': props.value >= 20 && props.value < 50,
#                 #                             'text-green-600': props.value >= 50
#                 #                         }">
#                 #                         {{ typeof props.value === 'number' ? props.value.toFixed(1) : props.value }}
#                 #                     </span>
#                 #                     <span v-else class="text-gray-400">-</span>
#                 #                 </div>
#                 #             </q-td>
#                 #         ''')
                        
#                 #         # Style position column
#                 #         tbl.add_slot('body-cell-pos', '''
#                 #             <q-td :props="props">
#                 #                 <div class="text-center font-mono text-sm">
#                 #                     <span v-if="props.value !== null && props.value !== undefined">
#                 #                         {{ typeof props.value === 'number' ? props.value.toFixed(1) : props.value }}
#                 #                     </span>
#                 #                     <span v-else class="text-gray-400">-</span>
#                 #                 </div>
#                 #             </q-td>
#                 #         ''')
                        
#                 #         # Style the mode column with colored badges
#                 #         tbl.add_slot('body-cell-mode', '''
#                 #             <q-td :props="props">
#                 #                 <q-badge 
#                 #                     :color="props.value === 'Collapse' ? 'blue' :
#                 #                             props.value === 'Burst' ? 'red' :
#                 #                             props.value === 'CF Bottom' ? 'green' :
#                 #                             props.value === 'CF Top' ? 'amber' : 'grey'"
#                 #                     class="px-2 py-1">
#                 #                     {{ props.value }}
#                 #                 </q-badge>
#                 #             </q-td>
#                 #         ''')
                        
#                 #         _lml_tbl_ref['tbl'] = tbl
                    
#                 #     # RIGHT: Cleanliness Card
#                 #     with ui.column().classes('flex-1'):
#                 #         cleanliness_container = ui.element('div').classes('w-full')
#                 #         cleanliness_state['card'] = CleanlinessCard(
#                 #             cleanliness_container,
#                 #             on_view_change=on_cleanliness_view_change
#                 #         )





#     # ---------- helpers (visibility & derived fields) ----------
#     def on_mode_change(e):
#         """Handle mode switch changes."""
#         is_global = mode_switch.value
#         # Sync start column values between modes
#         if is_global and 'start_column' in values and 'global_start_col_points' in values:
#             # Switching to global - copy local start_column to global_start_col_points
#             values['global_start_col_points'].value = values['start_column'].value
#         elif not is_global and 'global_start_col_points' in values and 'start_column' in values:
#             # Switching to local - copy global_start_col_points to start_column
#             values['start_column'].value = values['global_start_col_points'].value
            
#         # Toggle card visibility
#         _toggle_window_cards()
#         # Mark form as dirty
#         mark_dirty()
#     # ---------- UNIVERSAL CLICK HANDLERS ----------
#     def _handle_chart_click(analysis_type: str, event_data):
#         """Universal handler for all chart clicks."""
#         try:
#             print(f"DEBUG: Chart click for {analysis_type}, data: {event_data}")
            
#             if not event_data or not isinstance(event_data, dict):
#                 return
            
#             if 'dataIndex' not in event_data:
#                 return
            
#             window_idx = event_data['dataIndex']
            
#             if analysis_type not in window_results_storage:
#                 # return
#                 if hasattr(calc_screen, 'last_analysis_id'):
#                     # Get window storage service
#                     window_storage = ctx.analysis_service.window_storage
                    
#                     # Load this specific window type (20-30ms)
#                     windows = window_storage.load_windows(
#                         calc_screen.last_analysis_id, 
#                         analysis_type
#                     )
                    
#                     # Store in memory for this session
#                     window_results_storage[analysis_type] = windows
            
#             windows = window_results_storage[analysis_type]
#             if window_idx >= len(windows):
#                 return
            
#             window = windows[window_idx]
#             _display_window_details(analysis_type, window)
            
#         except Exception as e:
#             print(f"ERROR in click handler: {e}")
#             import traceback
#             traceback.print_exc()


#     def _display_window_details(analysis_type: str, window: dict):
#         """Universal window details display with elegant design."""
#         try:
#             refs = analysis_ui_refs[analysis_type]
#             if 'window_container' not in refs:
#                 return
                
#             container = refs['window_container']
#             container.clear()
            
#             with container:
#                 # Header with window number, position, and CLOSE BUTTON
#                 with ui.row().classes('items-center justify-between mb-4 w-full'):
#                     # Left side: Window info
#                     with ui.row().classes('items-center gap-4'):
#                         # Window number in colored box
#                         window_num = window.get("window_num", "?")
#                         with ui.element('div').classes('bg-blue-500 text-white px-3 py-1 rounded-lg font-bold'):
#                             ui.label(f'Window {window_num}')
                        
#                         # Position with elegant formatting
#                         position_mm = window.get("position_mm", 0)
#                         ui.label(f'Position: {position_mm:.1f} mm').classes('text-lg font-medium text-gray-700')
                    
#                     # Right side: Close button
#                     def hide_details():
#                         if 'window_details' in refs:
#                             # refs['window_details'].style('display: none')
#                             card = refs['window_details']
#                             card.classes(remove='window-details-entering')
#                             card.classes('window-details-hiding')
#                             # Hide after animation completes
#                             ui.timer(0.3, lambda: card.style('display: none'), once=True)
                    
#                     ui.button(icon='close', on_click=hide_details).props('flat round dense').classes('text-gray-500 hover:text-gray-700')
                
#                 # Create tabs (rest stays the same)
#                 with ui.tabs().classes('w-full') as window_tabs:
#                     grid_tab = ui.tab('Grid', icon='dashboard')
#                     tables_tab = ui.tab('Tables', icon='table_rows')
                
#                 with ui.tab_panels(window_tabs, value=grid_tab).classes('w-full'):
                    
#                     # Grid tab - metrics and grid side by side, centered with adjustable gap
#                     with ui.tab_panel(grid_tab):
#                         with ui.row().classes('w-full justify-center'):
#                             # Adjust gap-12 to change distance between columns (gap-4, gap-8, gap-12, gap-16, etc.)
#                             with ui.row().classes('gap-12').style('max-width: 1400px; width: 100%;'):
#                                 # Left: Metrics (fixed width for square cards)
#                                 with ui.column().style('width: 350px;'):
#                                     metrics = _get_analysis_metrics(analysis_type, window)
#                                     with ui.grid(columns=2).classes('gap-3'):
#                                         for label, value, unit in metrics:
#                                             _create_square_metric_card(label, value, unit)
                                
#                                 # Right: Grid (flexible width)
#                                 with ui.column().classes('flex-1'):
#                                     create_grid_visualization(window)
                    
#                     # Tables tab
#                     with ui.tab_panel(tables_tab):
#                         _add_formatted_tables(analysis_type, window)
            
#             # Show the window details card
#             if 'window_details' in refs:
#                 # refs['window_details'].style('display: block')
#                 card = refs['window_details']
#                 card.classes(remove='window-details-hiding')
#                 card.style('display: block')
#                 card.classes('window-details-card window-details-entering')
#                 ui.timer(0.4, lambda: card.classes(remove='window-details-entering'), once=True)
                
#         except Exception as e:
#             print(f"ERROR in display_window_details: {e}")
#             import traceback
#             traceback.print_exc()
            
#     def _create_square_metric_card(label: str, value: str, unit: str):
#         """Create a square metric card."""
#         with ui.card().classes('p-3').style('width: 120px; height: 120px; display: flex; flex-direction: column; justify-content: center; align-items: center;'):
#             ui.label(label).classes('text-sm text-gray-600 text-center').style('margin: 0 0 -6px 0;')
#             ui.label(value).classes('text-base font-bold text-center').style('margin:0 0 -6px 0;')
#             ui.label(unit).classes('text-sm text-gray-500 text-center').style('margin: 0 0 0 0;')

#     def _add_formatted_tables(analysis_type: str, window: dict):
#         """Add formatted tables with auto-width columns in collapsible containers."""
        
#         def format_number(val):
#             """Format numbers to 3 decimal places."""
#             try:
#                 return f'{float(val):.3f}'
#             except:
#                 return str(val)
        
#         # Determine which tables to show based on analysis type
#         tables_to_show = []
        
#         if analysis_type == 'burst':
#             if window.get('subsection_details'):
#                 tables_to_show.append(('Subsection Details', 'subsection_details'))
#             if window.get('year_summaries'):
#                 tables_to_show.append(('Year Summary', 'year_summaries'))
#         elif analysis_type == 'collapse':
#             if window.get('point_details'):
#                 tables_to_show.append(('Point Details', 'point_details'))
#             if window.get('year_progression'):
#                 tables_to_show.append(('Year Progression', 'year_progression'))
#         elif analysis_type in ['cf_bottom', 'cf_top']:
#             if window.get('year_results'):
#                 tables_to_show.append(('Year Results', 'year_results'))

#             if window.get('sensitivity'):
#                 sens = window['sensitivity']
#                 # Check if it's a dataclass with iterations
#                 if isinstance(sens, dict):
#                     # From Parquet - check if iterations key exists and has data
#                     if 'iterations' in sens and sens['iterations']:
#                         tables_to_show.append(('Sensitivity Analysis', 'sensitivity_iterations'))
#                 elif hasattr(sens, 'iterations'):
#                     # From fresh calc - check if iterations attribute exists and has data
#                     if sens.iterations:
#                         tables_to_show.append(('Sensitivity Analysis', 'sensitivity_iterations'))
        
#         with ui.row().classes('w-full justify-center'):
#             with ui.column().classes('gap-4').style('max-width: 1200px; width: 100%;'):
#                 for title, key in tables_to_show:
#                     if key == 'sensitivity_iterations':
#                         # Special handling for sensitivity iterations
#                         sens = window.get('sensitivity')
#                         if sens:
#                             # Get iterations from either dict or dataclass
#                             if isinstance(sens, dict):
#                                 data = sens.get('iterations', [])
#                             else:
#                                 data = sens.iterations if hasattr(sens, 'iterations') else []
                            
#                             if data:
#                                 with ui.expansion(title, icon='table_chart').classes('w-full'):
#                                     _create_sensitivity_iterations_table(data)
#                     else:
#                         data = window.get(key, [])
#                         if data:
#                             with ui.expansion(title, icon='table_chart').classes('w-full'):
#                                 _create_auto_width_table(data, format_number)

#     def _create_sensitivity_iterations_table(iterations: list):
#         """Create a special table for sensitivity iterations grouped by iteration number."""
#         if not iterations:
#             return
        
#         # Group iterations by iteration number
#         from collections import defaultdict
#         grouped = defaultdict(list)
#         for item in iterations:
#             # Handle both dataclass and dict formats
#             if isinstance(item, dict):
#                 grouped[item['iteration']].append(item)
#             elif hasattr(item, 'iteration'):
#                 grouped[item.iteration].append(item)
        
#         # Create container with scroll
#         with ui.row().classes('w-full justify-center'):
#             with ui.element('div').classes('overflow-auto inline-block').style('max-height: 600px'):
#                 # Create a summary table first
#                 with ui.element('div').classes('mb-4'):
#                     ui.label('Iteration Summary').classes('font-semibold mb-2')
#                     with ui.element('table').classes('table-auto mb-4'):
#                         with ui.element('thead'):
#                             with ui.element('tr').classes('border-b bg-gray-50'):
#                                 with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
#                                     ui.label('Iteration')
#                                 with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
#                                     ui.label('Loss (mm)')
#                                 with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
#                                     ui.label('Remaining Life')
#                                 with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
#                                     ui.label('Max Stress (MPa)')
#                                 with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
#                                     ui.label('Final SF')
                        
#                         with ui.element('tbody'):
#                             for iter_num in sorted(grouped.keys()):
#                                 iter_data = grouped[iter_num]
#                                 if iter_data:
#                                     first = iter_data[0]
#                                     last = iter_data[-1]
                                    
#                                     # Extract values handling both formats
#                                     if isinstance(first, dict):
#                                         loss_mm = first['loss_mm']
#                                         remaining_life = first['remaining_life']
#                                         max_stress = max((d['maximum_stress'] for d in iter_data), default=0)
#                                         final_sf = last['safety_factor']
#                                     else:
#                                         loss_mm = first.loss_mm
#                                         remaining_life = first.remaining_life
#                                         max_stress = max((d.maximum_stress for d in iter_data), default=0)
#                                         final_sf = last.safety_factor
                                    
#                                     with ui.element('tr').classes('border-b hover:bg-gray-50'):
#                                         with ui.element('td').classes('px-3 py-2 text-sm'):
#                                             ui.label(str(iter_num + 1))
#                                         with ui.element('td').classes('px-3 py-2 text-sm'):
#                                             ui.label(f"{loss_mm:.6f}")
#                                         with ui.element('td').classes('px-3 py-2 text-sm font-semibold'):
#                                             ui.label(f"{remaining_life:.0f}")
#                                         with ui.element('td').classes('px-3 py-2 text-sm'):
#                                             ui.label(f"{max_stress:.1f}")
#                                         with ui.element('td').classes('px-3 py-2 text-sm'):
#                                             ui.label(f"{final_sf:.3f}")
                
#                 # Detailed year-by-year data (collapsible for each iteration)
#                 ui.label('Detailed Year-by-Year Results').classes('font-semibold mb-2')
#                 for iter_num in sorted(grouped.keys()):
#                     iter_data = grouped[iter_num]
#                     if iter_data:
#                         # Get loss_mm handling both formats
#                         first = iter_data[0]
#                         if isinstance(first, dict):
#                             loss_mm = first['loss_mm']
#                         else:
#                             loss_mm = first.loss_mm
                        
#                         with ui.expansion(f'Iteration {iter_num + 1} (Loss: {loss_mm:.3f} mm)', 
#                                         value=(iter_num < 3)).classes('w-full mb-2'):
#                             _create_iteration_detail_table(iter_data)

#     def _create_iteration_detail_table(iter_data: list):
#         """Create detailed table for a single iteration."""
#         with ui.element('table').classes('table-auto'):
#             with ui.element('thead'):
#                 with ui.element('tr').classes('border-b bg-gray-50 text-xs'):
#                     headers = ['Year', 'FCAml', 'tc', 'Din_corr', 'Df', 'Groove Length', 
#                             'Rt', 'Ai', 'Aio', 'Lambda', 'Max Stress', 'SF']
#                     for header in headers:
#                         with ui.element('th').classes('px-2 py-1 text-left font-medium'):
#                             ui.label(header)
            
#             with ui.element('tbody'):
#                 for row in iter_data:
#                     # Extract values handling both formats
#                     if isinstance(row, dict):
#                         values = [
#                             str(row['year']),
#                             f"{row['fca_ml']:.3f}",
#                             f"{row['tc']:.3f}",
#                             f"{row['din_corr']:.3f}",
#                             f"{row['df']:.3f}",
#                             f"{row['c_groove_length']:.3f}",
#                             f"{row['rt']:.3f}",
#                             f"{row['ai']:.3f}",
#                             f"{row['aio']:.3f}",
#                             f"{row['lamda_i']:.3f}",
#                             f"{row['maximum_stress']:.1f}",
#                             f"{row['safety_factor']:.3f}"
#                         ]
#                     else:
#                         values = [
#                             str(row.year),
#                             f"{row.fca_ml:.3f}",
#                             f"{row.tc:.3f}",
#                             f"{row.din_corr:.3f}",
#                             f"{row.df:.3f}",
#                             f"{row.c_groove_length:.3f}",
#                             f"{row.rt:.3f}",
#                             f"{row.ai:.3f}",
#                             f"{row.aio:.3f}",
#                             f"{row.lamda_i:.3f}",
#                             f"{row.maximum_stress:.1f}",
#                             f"{row.safety_factor:.3f}"
#                         ]
                    
#                     with ui.element('tr').classes('border-b hover:bg-gray-50 text-xs'):
#                         for value in values:
#                             with ui.element('td').classes('px-2 py-1'):
#                                 ui.label(value)
                                
                        
#     def _create_auto_width_table(data: list, format_func):
#         """Create a table with auto-width columns based on content."""
#         if not data:
#             return
        
#         # Get column headers from first row
#         headers = list(data[0].keys()) if data else []
        
#         # Create centered container for table
#         with ui.row().classes('w-full justify-center'):
#             with ui.element('div').classes('overflow-auto inline-block'):
#                 with ui.element('table').classes('table-auto'):
#                     # Header
#                     with ui.element('thead'):
#                         with ui.element('tr').classes('border-b bg-gray-50'):
#                             for header in headers:
#                                 # Format header nicely (convert snake_case to Title Case)
#                                 formatted_header = header.replace('_', ' ').title()
#                                 with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium text-gray-700'):
#                                     ui.label(formatted_header)
                    
#                     # Body - NO LIMIT on rows
#                     with ui.element('tbody'):
#                         for row in data:
#                             with ui.element('tr').classes('border-b hover:bg-gray-50'):
#                                 for header in headers:
#                                     val = row.get(header, '')
#                                     # Format numbers
#                                     if isinstance(val, (int, float)):
#                                         val = format_func(val)
#                                     with ui.element('td').classes('px-3 py-2 text-sm'):
#                                         ui.label(str(val))

#     def _get_analysis_metrics(analysis_type: str, window: dict) -> list:
#         """Get metrics based on analysis type."""
#         base_metrics = [
#             ('Remaining Life', f'{window.get("remaining_life", 0):.1f}', 'years'),
#             ('Loss', f'{window.get("loss", 0):.3f}', 'mm'),
#             ('Est. Corr. Rate', f'{window.get("estimated_corr_rate", 0):.3f}', 'mm/yr'),
#             ('Reference Thickness', f'{window.get("tr", 0):.3f}', 'mm')
#         ]
        
#         if analysis_type == 'collapse':
#             # Only the single allowable external pressure value
#             specific = [
#                 ('Allowable Ext Pressure', f'{window.get("allowable_collapse_psi", 0):.1f}', 'psi')
#             ]
#         elif analysis_type == 'burst':
#             # Only window-specific lambda (not the other metrics that are in year summaries)
#             specific = [
#                 ('Lambda', f'{window.get("lambda", 0):.3f}', '')
#             ]
#         elif analysis_type in ['cf_bottom', 'cf_top']:
#             # No specific metrics for CF - only base metrics
#             specific = []
#         else:
#             specific = []
        
#         return specific + base_metrics


#     def _create_metric_card(label: str, value: str, unit: str):
#         """Create a metric display card."""
#         with ui.card().classes('p-3'):
#             ui.label(label).classes('text-xs text-gray-500')
#             with ui.row().classes('items-baseline gap-1'):
#                 ui.label(value).classes('text-lg font-semibold')
#                 if unit:
#                     ui.label(unit).classes('text-sm text-gray-500')

#     # def _toggle_window_cards():
#     #     is_global = mode_switch.value
#     #     local_card.visible = not is_global
#     #     global_card.visible = is_global
#     def _toggle_window_cards():
#         """Toggle visibility of Local/Global option cards based on mode."""
#         is_global = mode_switch.value
#         local_card.visible = not is_global
#         global_card.visible = is_global
        
#     def _recompute_derived_inputs():
#         """Compute derived values that are calculated, not input."""
#         try:
#             # Reference WT = nominal * 25.4
#             ref_wt = round(float(values['nominal_wall_in'].value) * MM_PER_IN, 3)
#             values['reference_wall_thickness_mm'].value = ref_wt

#             # GML mirrors LML
#             values['corrosion_rate_gml_mm_per_yr'].value = round(float(values['corrosion_rate_lml_mm_per_yr'].value), 3)

#             top_internal = float(values['top_internal_pressure_psi'].value or 0.0)
#             mud_ppg = float(values['internal_mud_ppg'].value or 0.0)
#             water_depth = float(values['water_depth_ft'].value or 0.0)
            
#             bottom_internal = top_internal + (mud_ppg * PSI_PER_FT_MUD_PER_PPG * water_depth)
#             bottom_external = PSI_PER_FT_WATER * water_depth
#             differential = bottom_internal - bottom_external
            
#             values['bottom_internal_pressure_psi'].value = round(bottom_internal, 3)
#             values['bottom_external_pressure_psi'].value = round(bottom_external, 3)
#             values['differential_pressure_psi'].value = round(differential, 3)

#             # Auto-calculate c from grid/geometry
#             g = getattr(getattr(ctx, 'state', None), 'grid_mm', None)
#             c_auto = _derive_c_mm(
#                 g,
#                 float(values['external_diameter_in'].value or 0.0),
#                 float(values['internal_diameter_in'].value or 0.0),
#                 float(values['nominal_wall_in'].value or 0.0),
#                 default_bins=int(getattr(inputs, 'lml_row_size', 64) or 64),
#             )
#             values['c_factor'].value = round(c_auto, 3)

#         except Exception:
#             pass

#     def on_manual_pipe_type_change(pipe_type):
#         """Handle manual pipe type changes (not from preset)."""
#         # Update the preset state to reflect manual change
#         preset_state['selected_pipe_type'] = pipe_type
#         # Don't auto-populate, just mark dirty
#         mark_dirty()


#     def _restore_results(results):
#         """Restore calculation results to UI."""
#         if results:
#             push_results(results)
#             _update_lml_table_and_chart(results)
            
#             run_analyses = preserved_run_analyses or {
#                 'collapse': True,
#                 'burst': True, 
#                 'cf_bottom': True,
#                 'cf_top': True
#             }
            
#             _last_run_analyses['analyses'] = run_analyses
#             # Show tabs
#             tabs_container.visible = True
#             tab_refs['overview'].visible = True
#             tab_refs['collapse'].visible = run_analyses.get('collapse', False)
#             tab_refs['burst'].visible = run_analyses.get('burst', False)
#             tab_refs['cf_bottom'].visible = run_analyses.get('cf_bottom', False)
#             tab_refs['cf_top'].visible = run_analyses.get('cf_top', False)

#             if 'analysis_id' in results:
#                 # Use the analysis_id from current results (this is the RIGHT one)
#                 calc_screen.last_analysis_id = results['analysis_id']
#                 print(f"DEBUG: Using analysis_id from results: {calc_screen.last_analysis_id}")
#             elif is_from_batch and batch_info and batch_info.get('last_analysis_id'):
#                 # Fallback to batch_info (might be outdated)
#                 calc_screen.last_analysis_id = batch_info['last_analysis_id']
#                 print(f"DEBUG: WARNING - Using analysis_id from batch_info (might be outdated): {calc_screen.last_analysis_id}")
            
#             if 'windows' not in results and hasattr(calc_screen, 'last_analysis_id'):
#                 # Only load windows that should exist
#                 window_storage = ctx.analysis_service.window_storage
                
#                 for analysis_type in ['collapse', 'burst', 'cf_bottom', 'cf_top']:
#                     # Only load if this analysis was actually run
#                     if preserved_run_analyses.get(analysis_type, False):
#                         windows = window_storage.load_windows(calc_screen.last_analysis_id, analysis_type)
#                         if windows:
#                             window_results_storage[analysis_type] = windows
#                             print(f"Loaded {len(windows)} windows for {analysis_type}")
#                     else:
#                         print(f"Skipping {analysis_type} - not run in this analysis")
            

#             _update_individual_charts(results)

            
#     # Helper functions for batch navigation
#     def navigate_to_batch_item(ctx, batch_session_id, item_id):
#         """Navigate to a batch item."""
#         session_id = ctx.batch_service.open_batch_item_in_session(batch_session_id, item_id)
#         ui.navigate.to(f'/corrosion/lml/session/{session_id}/calc')

#     def save_session(ctx, session_id):
#         """Save current session state."""
#         # Just notify - batch update happens in on_calculate_async
#         ui.notify('Session saved', type='positive')

#     # def sync_to_batch_if_needed():
#     #     """Sync current state to batch item if this session is from a batch."""
#     #     if not is_from_batch or not batch_info:
#     #         return
        
#     #     # Gather current inputs
#     #     current_inputs = {k: w.value for k, w in values.items()}
#     #     current_inputs.update(hidden_values)
        
#     #     # Save as preset for this batch item
#     #     preset_name = f"updated_{session['source_batch_item_id'][:8]}"
#     #     ctx.batch_service.save_preset(
#     #         batch_info['batch_session_id'],
#     #         preset_name,
#     #         current_inputs
#     #     )
#     #     ctx.batch_service.update_item_preset(
#     #         batch_info['batch_session_id'],
#     #         session['source_batch_item_id'],
#     #         preset_name
#     #     )

#     def sync_to_batch_if_needed():
#         """Sync current state to batch item if this session is from a batch."""
#         if not is_from_batch or not batch_info:
#             return
        
#         # Gather current inputs
#         current_inputs = {k: w.value for k, w in values.items()}
#         current_inputs.update(hidden_values)
        
#         # Update item's inputs directly
#         ctx.batch_service.update_item_inputs(
#             batch_info['batch_session_id'],
#             session['source_batch_item_id'],
#             current_inputs
#         )
        
     

#     def _update_lml_table_and_chart(out: Dict[str, float]) -> None:

#         run_analyses = {
#             'collapse': out.get('min_rl_collapse_years') is not None,
#             'burst': out.get('min_rl_burst_years') is not None,
#             'cf_bottom': out.get('min_rl_cf_bottom_years') is not None,
#             'cf_top': out.get('min_rl_cf_top_years') is not None
#         }
        
#         # Update table
#         tbl = _lml_tbl_ref['tbl']
#         if tbl:
#             mode = (out.get('mode') or out.get('analysis_mode') or '').lower()
#             # if mode == 'global' and isinstance(out.get('windows'), dict):
#             if mode == 'global':
#                 rows = []
#                 # Add Collapse row
#                 if run_analyses.get('collapse', False):
#                     rows.append({
#                         'mode': 'Collapse',
#                         'rl': out.get('min_rl_collapse_years'),
#                         'pos': out.get('min_rl_collapse_pos_mm')
#                     })
                
#                 # Add Burst row
#                 if run_analyses.get('burst', False):
#                     rows.append({
#                         'mode': 'Burst',
#                         'rl': out.get('min_rl_burst_years'),
#                         'pos': out.get('min_rl_burst_pos_mm')
#                     })
                
#                 # Add CF Bottom row
#                 if run_analyses.get('cf_bottom', False):
#                     rows.append({
#                         'mode': 'CF Bottom',
#                         'rl': out.get('min_rl_cf_bottom_years'),
#                         'pos': out.get('min_rl_cf_bottom_pos_mm')
#                     })
                
#                 # Add CF Top row
#                 if run_analyses.get('cf_top', False):
#                     rows.append({
#                         'mode': 'CF Top',
#                         'rl': out.get('min_rl_cf_top_years'),
#                         'pos': out.get('min_rl_cf_top_pos_mm')
#                     })

#                 if run_analyses.get('cf_bottom', False) and out.get('min_rl_cf_bottom_sens_years') is not None:
#                     rows.append({
#                         'mode': 'CF Bottom (Sens)',
#                         'rl': out.get('min_rl_cf_bottom_sens_years'),
#                         'pos': out.get('min_rl_cf_bottom_sens_pos_mm')
#                     })
                
#                 if run_analyses.get('cf_top', False) and out.get('min_rl_cf_top_sens_years') is not None:
#                     rows.append({
#                         'mode': 'CF Top (Sens)',
#                         'rl': out.get('min_rl_cf_top_sens_years'),
#                         'pos': out.get('min_rl_cf_top_sens_pos_mm')
#                     })

#                 # for analysis_type in ['cf_bottom', 'cf_top']:
#                 #     if run_analyses.get(analysis_type, False) and analysis_type in window_results_storage:
#                 #         windows = window_results_storage[analysis_type]
                        
#                 #         # Extract sensitivity remaining life values
#                 #         sens_values = []
#                 #         for window in windows:
#                 #             if window.get('sensitivity'):
#                 #                 sens = window['sensitivity']
#                 #                 if isinstance(sens, dict) and 'critical_remaining_life' in sens:
#                 #                     sens_values.append({
#                 #                         'rl': sens['critical_remaining_life'],
#                 #                         'pos': window.get('position_mm')
#                 #                     })
#                 #                 elif hasattr(sens, 'critical_remaining_life'):
#                 #                     sens_values.append({
#                 #                         'rl': sens.critical_remaining_life,
#                 #                         'pos': window.get('position_mm')
#                 #                     })
                        
#                 #         # If we found sensitivity values, add row with minimum
#                 #         if sens_values:
#                 #             min_sens = min(sens_values, key=lambda x: x['rl'])
#                 #             label = 'CF Bottom (Sens)' if analysis_type == 'cf_bottom' else 'CF Top (Sens)'
#                 #             rows.append({
#                 #                 'mode': label,
#                 #                 'rl': min_sens['rl'],
#                 #                 'pos': min_sens['pos']
#                 #             })    

#             else:  # Local mode
#                 rows = []
                
#                 # In local mode, still show all 4 analyses
#                 if run_analyses.get('collapse', False):
#                     rows.append({
#                         'mode': 'Collapse', 
#                         'rl': out.get('ep_remaining_life_years'), 
#                         'pos': None
#                     })
                
#                 if run_analyses.get('burst', False):
#                     rows.append({
#                         'mode': 'Burst', 
#                         'rl': out.get('ip_remaining_life_years'), 
#                         'pos': None
#                     })
                
#                 if run_analyses.get('cf_bottom', False):
#                     rows.append({
#                         'mode': 'CF Bottom',
#                         'rl': out.get('cf_bottom_remaining_life_years') or out.get('cf_remaining_life_years'),
#                         'pos': None
#                     })
                
#                 if run_analyses.get('cf_top', False):
#                     rows.append({
#                         'mode': 'CF Top',
#                         'rl': out.get('cf_top_remaining_life_years') or out.get('cf_remaining_life_years'),
#                         'pos': None
#                     })

#             # Format the values
#             for r in rows:
#                 if isinstance(r.get('rl'), (float, int)):
#                     r['rl'] = round(float(r['rl']), 1)
#                 else:
#                     r['rl'] = None  # Set to None if no value
                    
#                 if isinstance(r.get('pos'), (float, int)):
#                     r['pos'] = round(float(r['pos']), 1)
#                 else:
#                     r['pos'] = None  # Set to None if no value

#             tbl.rows = rows
#             tbl.update()

        
#         # Update chart with extensive debugging
#         ch = _lml_chart_ref['chart']
#         if not ch:
#             print("ERROR: Chart ref is None")
#             return

#         xs = out.get('positions_mm', []) or []
        
#         # Get series data
#         series_data = {
#             'cf_bottom': out.get('series_cf_bottom_years', []),
#             'collapse': out.get('series_collapse_years', []),
#             'cf_top': out.get('series_cf_top_years', []),
#             'burst': out.get('series_burst_years', [])
#         }
        
#         # Build new series
#         new_series = []
#         series_configs = [
#             ('cf_bottom', 'Tension/BM & Int. Pressure (Bottom)', '#10b981'),
#             ('collapse', 'Collapse Pressure (Longitudinal)', '#3b82f6'),
#             ('cf_top', 'Tension (Top)', '#f59e0b'),
#             ('burst', 'Burst Pressure (Longitudinal, Bottom)', '#ef4444')
#         ]
        
#         for key, name, color in series_configs:
#             if run_analyses.get(key, False) and series_data[key]:
#                 new_series.append({
#                     'type': 'line',
#                     'name': name,
#                     'data': series_data[key],
#                     'showSymbol': True,
#                     'symbol': 'circle',
#                     'smooth': False,
#                     'itemStyle': {'color': color},
#                     'lineStyle': {'width': 2}
#                 })
        
#         # APPROACH 1: Direct modification
#         # Update xAxis data
#         if isinstance(ch.options.get('xAxis'), list):
#             ch.options['xAxis'][0]['data'] = xs
#         else:
#             ch.options['xAxis']['data'] = xs
        
#         # Replace series
#         ch.options['series'] = new_series
        
#         # Force update
#         ch.update()
        
#         # If that doesn't work, try forcing a refresh with a small delay
#         import asyncio
#         async def delayed_update():
#             await asyncio.sleep(0.1)
#             ch.update()
        
#         asyncio.create_task(delayed_update())
    

#     # Restore saved inputs if available
#     if preserved_inputs:
#         # FIRST: Set a flag to prevent auto-population during restoration
#         # PopulateState.auto_populating = True
#         ScreenState.is_auto_populating = True

#         # Restore all field values FIRST (before setting dropdowns)
#         for field_name, ui_element in values.items():
#             if field_name in preserved_inputs:
#                 saved_value = preserved_inputs[field_name]
#                 if saved_value is not None:
#                     ui_element.value = saved_value
        
#         if 'start_column' in preserved_inputs and 'global_start_col_points' in values:
#             values['global_start_col_points'].value = preserved_inputs['start_column']

#         # Restore mode
#         if preserved_inputs.get('analysis_mode'):
#             mode_switch.value = (preserved_inputs['analysis_mode'] == 'global')
        
#         # Restore analysis toggles
#         for key, toggle in analysis_toggles.items():
#             if f'run_{key}' in preserved_inputs:
#                 toggle.value = preserved_inputs[f'run_{key}']
#         if 'run_cf_sensitivity' in preserved_inputs:
#             cf_sensitivity_checkbox.value = preserved_inputs['run_cf_sensitivity']
        
#         # Restore configuration preset selections
#         # Check MULTIPLE possible keys for the preset info
#         model_to_restore = (preserved_inputs.get('config_base_model') or 
#                         preserved_inputs.get('preset_model') or
#                         preserved_inputs.get('riser_model'))
#         pipe_to_restore = (preserved_inputs.get('config_base_pipe') or
#                         preserved_inputs.get('preset_pipe_type') or
#                         preserved_inputs.get('pipe_configuration'))
#         joint_to_restore = (preserved_inputs.get('config_base_joint') or
#                         preserved_inputs.get('preset_joint_type') or
#                         preserved_inputs.get('joint_type'))
        
#         if model_to_restore:
#             preset_state['selected_model'] = model_to_restore
#             preset_state['selected_pipe_type'] = pipe_to_restore
#             preset_state['selected_joint_type'] = joint_to_restore
            
#             # Set the model dropdown
#             model_select.set_value(model_to_restore)
            
#             if pipe_to_restore:
#                 # Show and populate pipe type selector
#                 # available_types = get_pipe_types(model_to_restore)
#                 available_types = ctx.preset_service.get_pipe_types(model_to_restore)
#                 pipe_type_select.set_options(available_types)
#                 pipe_type_select.set_value(pipe_to_restore)
#                 pipe_type_select.visible = True
                
#                 # Setup joint selector if needed
#                 # if requires_joint_selection(pipe_to_restore):
#                 if ctx.preset_service.requires_joint_selection(pipe_to_restore):
#                     setup_joint_selector()
#                     if joint_select_ref['widget'] and joint_to_restore:
#                         joint_select_ref['widget'].set_value(joint_to_restore)
        
#         # Re-enable after dropdowns are set
#         ScreenState.is_auto_populating = False
        
#         # Show configuration status
#         if preserved_inputs.get('config_display'):
#             preset_status.set_text(f'OK Using: {preserved_inputs["config_display"]}')
#         elif model_to_restore and pipe_to_restore:
#             # Build display if not provided
#             display = f"{model_to_restore} - {pipe_to_restore}"
#             if joint_to_restore and pipe_to_restore == 'Main Tube':
#                 display += f" ({joint_to_restore})"
#             preset_status.set_text(f'OK Using: {display}')
        
#         initial_inputs_snapshot = preserved_inputs.copy()
#         inputs_calculated = bool(preserved_results and not grid_changed)


#     # Restore results if available and grid hasn't changed
#     if preserved_results and not grid_changed:
#         _restore_results(preserved_results)
#         inputs_calculated = True  # We have valid results
#     else:
#         inputs_calculated = False  # Need recalculation
    
#     ScreenState.is_auto_populating = False
#     ScreenState.last_saved_values = {k: w.value for k, w in values.items()}
#     ScreenState.is_dirty = False
#     ui.run_javascript('window.markClean && window.markClean();')

#     ui.run_javascript("""
#         let isDirty = false;
        
#         window.markDirty = function() { 
#             isDirty = true; 
#         };
        
#         window.markClean = function() { 
#             isDirty = false;
#         };
        
#         // Warn on close if dirty
#         window.addEventListener('beforeunload', function(e) {
#             if (isDirty) {
#                 e.preventDefault();
#                 e.returnValue = 'You have unsaved changes. Are you sure?';
#                 return e.returnValue;
#             }
#         });
#     """)
    
#     # Attach handlers
#     for w in values.values():
#         w.on('change', mark_dirty)
#         w.on('blur', _recompute_derived_inputs)

#     mode_switch.on('update:model-value', on_mode_change)
#     calc_btn.on('click', on_calculate_async)
    
#     # Initial setup
#     _toggle_window_cards()
#     _recompute_derived_inputs()

#     dataset_id = session['dataset_id']
#     initial_stats = recalculate_cleanliness()
#     if initial_stats and cleanliness_state.get('card'):
#         cleanliness_state['card'].update(initial_stats)






















        # app/screens/calc_screen.py
from typing import Dict, Optional, List, Tuple, Any
from nicegui import ui
from ..screens import screen
from ..components.nav import nav_header
from ..components.command_palette import install_command_palette
from ..services.calc_engine import CalcInputs, CalcEngine, MM_PER_IN, PSI_PER_FT_WATER, PSI_PER_FT_MUD_PER_PPG
import asyncio
import queue
import math
import json
from datetime import datetime
from ..components.grids.window_grid import create_grid_visualization
from pathlib import Path



from app.utils.cleanliness import (
    calculate_cleanliness, 
    apply_cleanliness_filter,
    get_filter_view,
    CleanlinessStats
)

from app.screens.corrosion.single.components.cleanliness_card import CleanlinessCard

BLUE = 'blue-input'
# CONTAINER_CLASS = 'w-full max-w-[1920px] mx-auto px-3'
CONTAINER_CLASS = 'w-full mx-auto px-4 container-calc'
COLUMN_GAP_X = 'gap-6'
COLUMN_GAP_Y = 'gap-6'
CHART_COLUMN_CLASS = 'flex-1 min-w-0'
RESULTS_COLUMN_WIDTH = '15%'

# class ScreenState:
#     """Track screen state efficiently."""
#     is_dirty = False
#     is_auto_populating = False
#     last_saved_values = {}
#     save_timer = None

# cleanliness_state = {
#     'stats': None,           # Current CleanlinessStats
#     'view_mode': 'final',    # 'original', 'auto', 'final'
#     'card': None,            # Reference to CleanlinessCard
# }

@screen('/corrosion/lml/session/{session_id}/calc')
def calc_screen(ctx, session_id: str):
    """Calculation screen for analysis session."""
    
    # All mutable screen state - local to this page load, not shared
    screen_state = {
        # ScreenState fields
        'is_dirty': False,
        'is_auto_populating': False,
        'last_saved_values': {},
        'save_timer': None,
        # calc_screen.* fields
        'status_state': 'initial',
        'last_analysis_id': None,
        'last_output': None,
        'warning_card': None,
        'update_status': None,    # set after update_status_indicator is defined
        'show_progress': None,    # set after show_progress is defined
        # cleanliness_state fields
        'cleanliness_stats': None,
        'cleanliness_view_mode': 'final',
        'cleanliness_card': None,
    }

    # Get session
    session = ctx.session_service.get_session(session_id)
    if not session:
        ui.notify('Session not found', type='error')
        ui.navigate.to('/')
        return

    # Check if from batch
    is_from_batch = bool(session.get('source_batch_item_id'))
    batch_info = None

    # class PopulateState:
    #     """Track whether we're auto-populating to avoid false dirty marking."""
    #     auto_populating = False

    if is_from_batch:
        batch_info = ctx.batch_service.get_batch_info_for_item(session['source_batch_item_id'])
        if batch_info:
            # print(f"DEBUG: Found batch_info: {batch_info}")
            if batch_info.get('last_analysis_id'):
                screen_state['last_analysis_id'] = batch_info['last_analysis_id']
                print(f"DEBUG: Pre-loaded analysis_id from batch: {screen_state['last_analysis_id']}")
        else:
            print(f"DEBUG: No batch_info found for item {session['source_batch_item_id']}")
    else:
        print(f"DEBUG: Not from batch - source_batch_item_id: {session.get('source_batch_item_id')}")

    inputs_calculated = False

    # Check if session has dataset
    if not session.get('dataset_id'):
        ui.notify('No grid data loaded. Please load a dataset first.', type='warning')
        ui.navigate.to(f'/corrosion/lml/session/{session_id}/grid')
        return
    
    # Load dataset and current grid
    dataset = ctx.datasets.get(session['dataset_id'])
    current_grid = dataset.df.iloc[:, 1:].values.tolist()

    # ===== ADD DEBUG LINES HERE (after session and dataset are loaded) =====
    print(f"DEBUG Session ID: {session_id}")
    print(f"DEBUG Session grid_hash from service: {session.get('grid_hash')}")
    print(f"DEBUG Dataset grid_hash: {dataset.grid_hash}")
    
    # Direct DB check
    with ctx.db.get_connection() as conn:
        db_session = conn.execute(
            "SELECT grid_hash FROM sessions WHERE id = ?", 
            (session_id,)
        ).fetchone()
        print(f"DEBUG Direct DB grid_hash: {db_session['grid_hash'] if db_session else 'None'}")
    
    current_grid_hash = dataset.grid_hash
    
    stored_grid_hash = session.get('grid_hash')

    print(f"Grid check - Current hash: {current_grid_hash}, Stored hash: {stored_grid_hash}")

    grid_changed = False
    if stored_grid_hash is None:
        # No checkpoint - if we have results, something's wrong
        grid_changed = session.get('current_results') is not None
    elif current_grid_hash != stored_grid_hash:
        grid_changed = True
        
    if grid_changed and is_from_batch and session.get('source_batch_item_id'):
        batch_item_id = session['source_batch_item_id']
        batch_id = batch_info.get('batch_id') if batch_info else None
        if batch_id:
            ctx.batch_service.update_item_status(batch_id, batch_item_id, 'pending')
    # Load saved state
    # Load saved state
    preserved_inputs = session.get('current_inputs', {}) or {}  # Ensure it's never None
    preserved_results = session.get('current_results')

    needs_recalc_from_db = ctx.session_service._check_needs_recalc_fast(session)
    print(f"DEBUG needs_recalc_from_db: {needs_recalc_from_db}")
    print(f"DEBUG session has input_hash: {session.get('inputs_hash')}")
    print(f"DEBUG session has last_calc_input_hash: {session.get('last_calc_input_hash')}")

    # If they differ, let's see the actual values
    if session.get('inputs_hash') != session.get('last_calc_input_hash'):
        print(f"  Hash mismatch!")
        print(f"  Current input_hash: {session.get('inputs_hash')}")
        print(f"  Last calc hash: {session.get('last_calc_input_hash')}")
        
    # Also check if the batch thinks it's complete
    if is_from_batch and batch_info:
        print(f"DEBUG batch item status: {batch_info.get('status')}")

    

    # Initialize calculation state with clear hierarchy
    if grid_changed:
        # Grid change always invalidates results
        inputs_calculated = False
    elif is_from_batch and batch_info:
        # For batch items, trust the batch status
        inputs_calculated = (batch_info.get('status') == 'complete' and bool(preserved_results))
    elif preserved_results:
        # For standalone sessions, check if inputs changed since last calc
        # needs_recalc = ctx.session_service._check_needs_recalc(session)


        # needs_recalc = ctx.session_service._check_needs_recalc_fast(session)
        # inputs_calculated = not needs_recalc

        inputs_calculated = not needs_recalc_from_db
    else:
        # No results = not calculated
        inputs_calculated = False
        
    
    preserved_run_analyses = {}
    if preserved_inputs:
        preserved_run_analyses = {
            'collapse': preserved_inputs.get('run_collapse', True),
            'burst': preserved_inputs.get('run_burst', True),
            'cf_bottom': preserved_inputs.get('run_cf_bottom', True),
            'cf_top': preserved_inputs.get('run_cf_top', True)
        }
    else:
        # Determine from results what was actually run
        preserved_run_analyses = {
            'collapse': 'min_rl_collapse_years' in preserved_results if preserved_results else True,
            'burst': 'min_rl_burst_years' in preserved_results if preserved_results else True,
            'cf_bottom': 'min_rl_cf_bottom_years' in preserved_results if preserved_results else True,
            'cf_top': 'min_rl_cf_top_years' in preserved_results if preserved_results else True
        }

    # Navigation header
    # Pass both session_id and session_name
    # nav_header(active='calc', session_id=session_id, session_name=session.get('name', 'Analysis'))
    install_command_palette()
    
            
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
            }}
        """
        ui.run_javascript(js_code)

    def get_nominal_mm():
        '''Get nominal wall thickness in mm from current inputs.'''
        try:
            nominal_in = values.get('nominal_wall_in')
            if nominal_in and nominal_in.value:
                return float(nominal_in.value) * 25.4
        except (ValueError, TypeError, AttributeError):
            pass
        
        # Fallback to preserved inputs
        if preserved_inputs:
            nominal_in = preserved_inputs.get('nominal_wall_in')
            if nominal_in:
                return float(nominal_in) * 25.4
        
        return None


    def get_min_real_mm():
        '''Get minimum real value filter in mm.'''
        try:
            min_real = values.get('minimum_real_value_mm')
            if min_real and min_real.value:
                return float(min_real.value)
        except (ValueError, TypeError, AttributeError):
            pass
        
        # Fallback to preserved inputs
        if preserved_inputs:
            min_real = preserved_inputs.get('minimum_real_value_mm')
            if min_real and min_real > 0:
                return float(min_real)
        
        return None


    ui.add_head_html("""
    <script>
        // Screen size indicator for testing - REMOVE AFTER TESTING
        function showScreenSize() {
            let indicator = document.getElementById('screen-indicator');
            if (!indicator) {
                indicator = document.createElement('div');
                indicator.id = 'screen-indicator';
                indicator.style.cssText = 'position: fixed; bottom: 10px; left: 10px; background: rgba(0,0,0,0.8); color: #0f0; padding: 8px 12px; border-radius: 6px; font-family: monospace; font-size: 12px; z-index: 9999;';
                document.body.appendChild(indicator);
            }
            indicator.innerHTML = `${window.innerWidth} × ${window.innerHeight}`;
        }
        window.addEventListener('resize', showScreenSize);
        window.addEventListener('load', showScreenSize);
        showScreenSize();
    </script>
    """)
    
    ui.add_head_html("""
    <style>
    @media (max-width: 2000px) {
        /* Hide button text, show only icons */
        # .toolbar-btn .q-btn__content > span:not(.q-icon) {
        #     display: none !important;
        # }
        # .toolbar-btn {
        #     min-width: auto !important;
        #     padding: 0 10px !important;
        # }
        # .toolbar-btn {
        #     min-width: 36px !important;
        #     padding: 0 8px !important;
        # }
        # .toolbar-btn .q-icon {
        #     margin: 0 !important;
        # }
        # .toolbar-btn .q-btn__content {
        #     gap: 0 !important;
        # }
                     
        .toolbar-session-name {
            max-width: 140px !important;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }
                                  
        .toolbar-spacer {
            flex: 0 !important;  /* Turn off flex-grow, spacer disappears */
            width: 16px !important;  /* Just a small gap instead */
        }
    }

    @media (max-width: 1600px) {
        /* Truncate session/file names more aggressively */
        .toolbar-session-name {
            max-width: 250px !important;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }
        .toolbar-file-name {
            display: none !important;
        }

        /* Also hide the dot separator before file name */
        .toolbar-file-separator {
            display: none !important;
        }

        /* Also hide the file icon */
        .toolbar-file-icon {
            display: none !important;
        }
                     
        .toolbar-spacer {
            flex: 0 !important;  /* Turn off flex-grow, spacer disappears */
            width: 16px !important;  /* Just a small gap instead */
        }
                     
        /* Hide button text, show only icons */
        .toolbar-btn .q-btn__content > span:not(.q-icon) {
            display: none !important;
        }
        .toolbar-btn {
            min-width: auto !important;
            padding: 0 10px !important;
        }
        .toolbar-btn {
            min-width: 36px !important;
            padding: 0 8px !important;
        }
        .toolbar-btn .q-icon {
            margin: 0 !important;
        }
        .toolbar-btn .q-btn__content {
            gap: 0 !important;
        }
                     
    }

    /* Responsive container - percentage based */
    .container-calc {
        max-width: 84% !important;  /* Default: 6% margin each side */
    }
    
    @media (min-width: 2000px) {
        .container-calc {
            max-width: 1920px !important;  /* Cap for very wide viewports */
        }
    }

    @media (max-width: 1600px) {
        .container-calc {
            max-width: 90% !important;  /* Less margin on small screens */
        }
    }
                     
    @media (max-width: 1200px) {
        .container-calc {
            max-width: 95% !important;  /* Less margin on small screens */
        }
    }
                     
    /* Reset Quasar page container - no header now */
    .q-header {
        display: none !important;
    }

    .q-page-container {
        padding-top: 0 !important;
    }

    .q-page {
        padding-top: 0 !important;
        margin-top: 0 !important;
    }

    /* Responsive buttons */
    @media (max-width: 1880px) {
        .responsive-btn .q-btn__content > span:not(.q-icon) {
            display: none !important;
        }
        .responsive-btn {
            min-width: auto !important;
            padding: 0 12px !important;
        }
        .responsive-btn .q-btn__content {
            justify-content: center !important;
        }
        .responsive-btn .q-icon {
            margin: 0 !important;
        }
    }

    /* Input styling */
    .blue-input .q-field__control {
        background: linear-gradient(to right, #eaf2ff 0%, #f5f9ff 100%) !important;
        border-radius: 6px;
        padding: 2px 12px;
        border: 1px solid #c8dcff;
        transition: all 0.2s ease;
    }
    .blue-input .q-field__control:hover {
        border-color: #a8c8ff;
        box-shadow: 0 1px 3px rgba(59, 130, 246, 0.1);
    }
    .gray-input .q-field__control {
        background: #f9fafb !important;
        border-radius: 6px;
        padding: 2px 12px;
        border: 1px solid #e5e7eb;
    }
    .blue-input input,
    .gray-input input {
        background: transparent !important;
    }
    .blue-input.q-field--focused .q-field__control {
        border-color: #3b82f6 !important;
        box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1) !important;
    }

    /* KPI and utility classes */
    .kpi { padding:6px 0; border-bottom:1px dashed #eee; }
    .kpi:last-child { border-bottom:none; }
    .muted { color:#6b7280; }
    .mono { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }
    .card-title { font-size: 13px; font-weight: 600; color:#4b5563; }

    /* Window animations */
    .window-details-card {
        overflow: hidden;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    .window-details-entering {
        animation: slideDown 0.4s ease-out forwards;
    }
    .window-details-hiding {
        animation: slideUp 0.3s ease-in forwards;
    }
    @keyframes slideDown {
        from { opacity: 0; transform: translateY(-20px) scale(0.95); }
        to { opacity: 1; transform: translateY(0) scale(1); }
    }
    @keyframes slideUp {
        from { opacity: 1; transform: translateY(0) scale(1); }
        to { opacity: 0; transform: translateY(-20px) scale(0.95); }
    }
    </style>
    """)
 
    # calc_screen.status_state = 'initial'

    # Initialize engine and storage
    engine = CalcEngine()
    inputs = CalcInputs()
    values: Dict[str, ui.number] = {}
    outputs: Dict[str, ui.label] = {}
    
    initial_inputs_snapshot = None
    metric_meta: Dict[str, tuple] = {}
    _lml_tbl_ref = {'tbl': None}
    _lml_chart_ref = {'chart': None}
    _last_run_analyses = {'analyses': None}
    
    def get_configuration_metadata(preset_state, values):
        """Generate configuration metadata from current preset state."""
        metadata = {}
        
        if preset_state['selected_model'] and preset_state['selected_pipe_type']:
            metadata['config_base_model'] = preset_state['selected_model']
            metadata['config_base_pipe'] = preset_state['selected_pipe_type']
            metadata['config_base_joint'] = preset_state.get('selected_joint_type')
            
            # Check if modified
            is_modified = check_if_modified_from_preset(preset_state, values)
            metadata['config_is_modified'] = is_modified
            
            # Build display name
            display = f"{preset_state['selected_model']} - {preset_state['selected_pipe_type']}"
            if preset_state.get('selected_joint_type') and preset_state['selected_pipe_type'] == 'Main Tube':
                display += f" ({preset_state['selected_joint_type']})"
            if is_modified:
                display += " [Modified]"
            metadata['config_display'] = display
        else:
            metadata['config_base_model'] = None
            metadata['config_base_pipe'] = None
            metadata['config_base_joint'] = None
            metadata['config_is_modified'] = False
            metadata['config_display'] = 'Custom'
        
        return metadata

    def check_if_modified_from_preset(preset_state, values):
        """Check if current values differ from selected preset."""
        if not preset_state['selected_model'] or not preset_state['selected_pipe_type']:
            return False
        

        joint_type = preset_state.get('selected_joint_type') if preset_state['selected_pipe_type'] == 'Main Tube' else None
    
        preset = ctx.preset_service.get_preset_by_config(
            preset_state['selected_model'],
            preset_state['selected_pipe_type'],
            joint_type
        )
        
        if not preset:
            return False
        
        preset_values = preset['inputs']
        
        # Compare relevant fields
        for key, preset_value in preset_values.items():
            if key in values:
                current_value = values[key].value
                if isinstance(preset_value, (int, float)) and isinstance(current_value, (int, float)):
                    if abs(preset_value - current_value) > 0.001:
                        return True
                elif str(preset_value) != str(current_value):
                    return True
        
        return False

    # Chart and window storage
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
    
    # Hidden values
    hidden_values = {
        'loss_mm': inputs.loss_mm,
        'groove_angle_deg': inputs.groove_angle_deg,
        'groove_depth_mm': inputs.groove_depth_mm,
        'bending_mx_ft_kips': inputs.bending_mx_ft_kips,
    }
    
    # Progress queue
    prog_q: queue.Queue[tuple[float, str]] = queue.Queue()
    

    # Unified Toolbar (sticky, same width as content)
    with ui.element('div').classes(f'sticky top-0 z-50 pt-2 pb-2 {CONTAINER_CLASS}'):
        with ui.card().classes('w-full').props('bordered'):
                with ui.row().classes('items-center px-4 py-1.3 gap-4 w-full'):
                    
                    # LEFT SIDE: Navigation + Context + Status + Calculate
                    with ui.row().classes('items-center gap-3'):
                        # Back button
                        # ui.button(icon='arrow_back', on_click=lambda: ui.navigate.to('/')).props('flat round dense').classes('text-gray-600')
                        # ui.button(icon='arrow_back', on_click=lambda: ui.run_javascript('if (history.length > 1) { history.back(); } else { window.location.href = "/"; }')).props('flat round dense').classes('text-gray-600')

                        back_btn = ui.button(icon='arrow_back').props('flat round dense').classes('text-gray-600')
                        # Batch button (if from batch)
                        if is_from_batch and batch_info:
                            def go_back_to_batch():
                                window_results_storage.clear()
                                nonlocal inputs_calculated
                                # if ScreenState.is_dirty:
                                if screen_state['is_dirty']:
                                    save_current_inputs()
                                ui.run_javascript('window.markClean && window.markClean();')
                                
                                if session.get('source_batch_item_id'):
                                    current_session = ctx.session_service.get_session(session_id)
                                    if current_session and current_session.get('current_inputs'):
                                        current_inputs = current_session['current_inputs']
                                        if not current_inputs.get('config_display') and preset_state['selected_model']:
                                            config_metadata = get_configuration_metadata(preset_state, values)
                                            current_inputs.update(config_metadata)
                                        ctx.batch_service.update_item_inputs(
                                            batch_info['batch_session_id'],
                                            session['source_batch_item_id'],
                                            current_inputs
                                        )
                                ui.run_javascript(f'window.location.href = "/corrosion/lml/batch/{batch_info["batch_session_id"]}"')
                            
                            # ui.button('BATCH', icon='list').props('flat dense').classes('text-gray-700').on('click', go_back_to_batch)
                            batch_btn = ui.button('BATCH', icon='list').props('flat dense').classes('text-gray-700')

                        ui.element('div').classes('w-px h-6 bg-gray-300')
                        
                        # Session name (bold)
                        ui.icon('folder', size='20px').classes('text-indigo-500')
                        session_name = session["name"]
                        display_session = session_name if len(session_name) <= 30 else session_name[:27] + '...'
                        # ui.label(display_session).classes('font-semibold text-gray-900 text-sm').tooltip(session_name)
                        ui.label(display_session).classes('font-semibold text-gray-900 text-sm toolbar-session-name').tooltip(session_name)
                        
                        # File name (secondary)
                        # if is_from_batch and batch_info:
                        #     ui.label('•').classes('text-gray-300')
                        #     ui.icon('description', size='18px').classes('text-blue-400')
                        #     filename = batch_info["filename"]
                        #     display_file = filename if len(filename) <= 20 else filename[:17] + '...'
                        #     # ui.label(display_file).classes('text-sm text-gray-500').tooltip(filename)
                        #     ui.label(display_file).classes('text-sm text-gray-500 toolbar-file-name').tooltip(filename)
                        # File name (secondary) - hidden on small screens
                        if is_from_batch and batch_info:
                            ui.label('•').classes('text-gray-300 toolbar-file-separator')
                            ui.icon('description', size='18px').classes('text-blue-400 toolbar-file-icon')
                            filename = batch_info["filename"]
                            display_file = filename if len(filename) <= 20 else filename[:17] + '...'
                            ui.label(display_file).classes('text-sm text-gray-500 toolbar-file-name').tooltip(filename)
                        elif dataset and dataset.source_filename:
                            ui.label('•').classes('text-gray-300')
                            ui.icon('description', size='18px').classes('text-blue-400')
                            ui.label(dataset.source_filename).classes('text-sm text-gray-500')
                        
                        # Grid size
                        if current_grid:
                            ui.label('•').classes('text-gray-300')
                            ui.label(f'{len(current_grid)}×{len(current_grid[0])}').classes('text-sm text-gray-400 font-mono')
                        
                        ui.element('div').classes('w-px h-6 bg-gray-300 mx-1')
                        
                        # Status badge
                        status_container = ui.element('div')
                        
                        # Progress bar (inline after status, only during calculation)
                        progress_container = ui.row().classes('items-center gap-2')
                        progress_container.set_visibility(False)
                        with progress_container:
                            with ui.linear_progress(value=0.0, show_value=False).props('rounded color=primary size=20px').classes('w-40') as pb:
                                progress_label = ui.label('0%').classes('absolute-center text-sm text-white font-medium')
                            
                        # Calculate button (right after status)
                        calc_btn = ui.button('CALCULATE', icon='play_arrow').props('unelevated color=primary')
                    
                    
                    # Hidden elements for compatibility
                    with ui.element('div').style('display: none'):
                        mode_switch = ui.switch(value=True)
                        status_lbl = ui.label('')
                    
                    # MIDDLE: Action buttons
                    def go_to_grid():
                        ui.navigate.to(f'/corrosion/lml/session/{session_id}/grid')

                    # grid_btn = ui.button('GRID', icon='grid_on').props('flat dense').classes('text-gray-700')
                    grid_btn = ui.button('GRID', icon='grid_on').props('flat dense').classes('text-gray-700 toolbar-btn')

                    def export_session_package():
                        try:
                            from app.services.sharing_service import SharingService
                            sharing = SharingService(ctx)
                            zip_path = sharing.export_session(session_id, Path.home() / 'Downloads')
                            size_kb = zip_path.stat().st_size / 1024
                            ui.notify(f'Exported: {zip_path.name} ({size_kb:.0f} KB)', type='positive')
                            import platform, os
                            if platform.system() == 'Windows':
                                os.startfile(zip_path.parent)
                            elif platform.system() == 'Darwin':
                                os.system(f'open "{zip_path.parent}"')
                            else:
                                os.system(f'xdg-open "{zip_path.parent}"')
                        except Exception as e:
                            ui.notify(f'Export failed: {e}', type='negative')

                    # ui.button('EXPORT', icon='download', on_click=export_session_package).props('flat dense').classes('text-gray-700')
                    ui.button('EXPORT', icon='download', on_click=export_session_package).props('flat dense').classes('text-gray-700 toolbar-btn')

                    def save_inputs():
                        nonlocal inputs_calculated
                        save_current_inputs()
                        ui.run_javascript('window.markClean && window.markClean();')

                        # if is_from_batch and batch_info and inputs_calculated:
                        #     current_inputs = {k: w.value for k, w in values.items()}
                        #     current_inputs.update(hidden_values)
                        #     current_inputs['run_collapse'] = analysis_toggles['collapse'].value
                        #     current_inputs['run_burst'] = analysis_toggles['burst'].value
                        #     current_inputs['run_cf_bottom'] = analysis_toggles['cf_bottom'].value
                        #     current_inputs['run_cf_top'] = analysis_toggles['cf_top'].value
                        #     config_metadata = get_configuration_metadata(preset_state, values)
                        #     current_inputs.update(config_metadata)
                        #     ctx.batch_service.update_item_inputs(
                        #         batch_info['batch_session_id'],
                        #         session['source_batch_item_id'],
                        #         current_inputs
                        #     )
                        ui.notify('Saved', type='positive')

                    # ui.button('SAVE', icon='save', on_click=save_inputs).props('flat dense').classes('text-gray-700')
                    ui.button('SAVE', icon='save', on_click=save_inputs).props('flat dense').classes('text-gray-700 toolbar-btn')

                    # Spacer to push far right content to edge
                    # ui.element('div').classes('flex-1')
                    ui.element('div').classes('flex-1 toolbar-spacer')

                    # FAR RIGHT: Batch nav + Menu
                    if is_from_batch and batch_info:
                        ui.element('div').classes('w-px h-6 bg-gray-300')
                        ui.label('Batch files:').classes('text-sm text-gray-700 font-medium')
                        batch_data = ctx.batch_service.get_batch_session(batch_info['batch_session_id'])
                        batch_items = batch_data.get('items', []) if batch_data else []
                        current_index = next((i for i, item in enumerate(batch_items) if item['id'] == batch_info['id']), 0)
                        total_items = len(batch_items)
                        
                        prev_item = ctx.batch_service.get_adjacent_batch_item(
                            batch_info['batch_session_id'], 
                            batch_info['id'], 
                            -1
                        )
                        next_item = ctx.batch_service.get_adjacent_batch_item(
                            batch_info['batch_session_id'], 
                            batch_info['id'], 
                            1
                        )
                        
                        def navigate_to_batch_item_reload(batch_session_id, item_id):
                            window_results_storage.clear()
                            new_session_id = ctx.batch_service.open_batch_item_in_session(batch_session_id, item_id)
                            ui.run_javascript(f'window.location.href = "/corrosion/lml/session/{new_session_id}/calc"')
                        
                        def navigate_to_batch_item_safe(batch_session_id, item_id):
                            save_current_inputs()
                            window_results_storage.clear()
                            new_session_id = ctx.batch_service.open_batch_item_in_session(batch_session_id, item_id)
                            ui.run_javascript(f'window.location.href = "/corrosion/lml/session/{new_session_id}/calc"')

                        with ui.row().classes('items-center gap-0 bg-gray-100 rounded-lg px-1 py-1'):
                            if prev_item:
                                ui.button(icon='chevron_left').props('flat round dense size=sm').tooltip(f'{prev_item["filename"]}').on(
                                    'click', lambda: navigate_to_batch_item_safe(batch_info['batch_session_id'], prev_item['id'])
                                )
                            else:
                                ui.button(icon='chevron_left').props('flat round dense size=sm disabled')
                            
                            ui.label(f'{current_index + 1} / {total_items}').classes('text-sm font-medium text-gray-700 px-2 min-w-[45px] text-center')
                            
                            if next_item:
                                ui.button(icon='chevron_right').props('flat round dense size=sm').tooltip(f'{next_item["filename"]}').on(
                                    'click', lambda: navigate_to_batch_item_safe(batch_info['batch_session_id'], next_item['id'])
                                )
                            else:
                                ui.button(icon='chevron_right').props('flat round dense size=sm disabled')

                    # 3-dot menu (always far right)
                    with ui.button(icon='more_vert').props('flat round dense').classes('text-gray-600'):
                        with ui.menu().classes('min-w-[160px]'):
                            ui.menu_item('View Grid', on_click=go_to_grid).classes('text-sm')
                            ui.menu_item('Export Session', on_click=export_session_package).classes('text-sm')
                            ui.separator()
                            # ui.menu_item('Home', on_click=lambda: ui.navigate.to('/')).classes('text-sm')
                            ui.menu_item('Home', on_click=lambda: check_unsaved_changes(lambda: ui.navigate.to('/'))).classes('text-sm')


        # Status badge update function
        def update_status_indicator(state=None):
            """Update status badge."""
            status_container.clear()
            
            if state in ['calculating', 'error']:
                screen_state['status_state'] = state
            elif state == 'complete':
                screen_state['status_state'] = None
            elif state is None:
                screen_state['status_state'] = None
            
            with status_container:
                # if hasattr(screen_state, 'status_state') and screen_state['status_state'] == 'calculating':
                if screen_state['status_state'] == 'calculating':
                    with ui.row().classes('items-center gap-1 bg-blue-100 text-blue-700 px-3 py-1 rounded-full'):
                        ui.spinner('dots', size='14px', color='primary')
                        ui.label('Calculating').classes('text-sm font-medium')
                # elif hasattr(screen_state, 'status_state') and screen_state['status_state'] == 'error':
                elif screen_state['status_state'] == 'error':
                    with ui.row().classes('items-center gap-1 bg-red-100 text-red-700 px-3 py-1 rounded-full'):
                        ui.icon('error', size='14px')
                        ui.label('Error').classes('text-sm font-medium')
                else:
                    has_results = bool(preserved_results or (screen_state['last_output']))
                    
                    if grid_changed:
                        with ui.row().classes('items-center gap-1 bg-orange-100 text-orange-700 px-3 py-1 rounded-full'):
                            ui.icon('warning', size='14px')
                            ui.label('Grid Changed').classes('text-sm font-medium')
                    elif has_results and not inputs_calculated:
                        with ui.row().classes('items-center gap-1 bg-orange-100 text-orange-700 px-3 py-1 rounded-full'):
                            ui.icon('sync', size='14px')
                            ui.label('Modified').classes('text-sm font-medium')
                    elif has_results and inputs_calculated:
                        with ui.row().classes('items-center gap-1 bg-green-100 text-green-700 px-3 py-1 rounded-full'):
                            ui.icon('check_circle', size='14px')
                            ui.label('Complete').classes('text-sm font-medium')
                    else:
                        with ui.row().classes('items-center gap-1 bg-gray-100 text-gray-600 px-3 py-1 rounded-full'):
                            ui.icon('radio_button_unchecked', size='14px')
                            ui.label('Ready').classes('text-sm font-medium')
        
        update_status_indicator()
        # calc_screen.update_status = update_status_indicator
        screen_state['update_status'] = update_status_indicator
        
        def show_progress(show: bool, value: float = 0.0):
            progress_container.set_visibility(show)
            if show:
                pb.set_value(value)
                progress_label.set_text(f'{int(value * 100)}%')
                
        # calc_screen.show_progress = show_progress
        screen_state['show_progress'] = show_progress

        def check_unsaved_changes(callback):
            """Check for unsaved changes before navigation."""
            if screen_state['is_dirty'] or (not inputs_calculated and screen_state['last_saved_values'] != {k: w.value for k, w in values.items()}):
                with ui.dialog() as dialog, ui.card():
                    ui.label('You have unsaved changes.')
                    ui.label('Do you want to continue without saving?')
                    with ui.row():
                        ui.button('Save & Continue', on_click=lambda: (save_current_inputs(), dialog.close(), callback()))
                        ui.button('Continue Without Saving', on_click=lambda: (dialog.close(), callback()))
                        ui.button('Cancel', on_click=dialog.close)
                dialog.open()
            else:
                callback()

        def go_back():
            if is_from_batch and batch_info:
                go_back_to_batch()
            else:
                ui.run_javascript('if (history.length > 1) { history.back(); } else { window.location.href = "/"; }')
        
        back_btn.on('click', lambda: check_unsaved_changes(go_back))
        
        # Bind navigation buttons with unsaved changes check
        grid_btn.on('click', lambda: check_unsaved_changes(go_to_grid))
        if is_from_batch and batch_info:
            batch_btn.on('click', lambda: check_unsaved_changes(go_back_to_batch))
    

    # Warning if grid changed
    warning_card = None
    if grid_changed:
        with ui.element('div').classes(CONTAINER_CLASS):
            warning_card = ui.card().classes('w-full mb-3 bg-yellow-50 border-yellow-300')
            with warning_card:
                with ui.row().classes('items-center gap-3'):
                    ui.icon('warning', size='lg').classes('text-yellow-600')
                    ui.label(
                        'Grid data has changed since last calculation. '
                        'Previous results are shown but may not be accurate. '
                        'Please run Calculate again.'
                    ).classes('text-sm')

    # Store reference for later use
    screen_state['warning_card'] = warning_card
    
    # Analysis Selection
    # ---------- Analysis Selection ----------
    # with ui.card().classes('w-full mx-3 mb-3'):
    # with ui.element('div').classes(CONTAINER_CLASS):
    #     with ui.card().classes('w-full mb-3'):
    #         with ui.row().classes('items-center justify-between p-2'):
    #             ui.label('Select Analyses to Run').classes('text-sm font-semibold')
    #             with ui.row().classes('gap-4'):
    #                 analysis_toggles = {
    #                     'collapse': ui.checkbox('Collapse', value=True),
    #                     'burst': ui.checkbox('Burst', value=True),
    #                     'cf_bottom': ui.checkbox('CF Bottom', value=True),
    #                     'cf_top': ui.checkbox('CF Top', value=True),
    #                 }

    #                 ui.separator().props('vertical')
    #                 cf_sensitivity_checkbox = ui.checkbox('Sensitivity (Global CF)', value=False)


    with ui.element('div').classes(CONTAINER_CLASS):
        with ui.card().classes('w-full mb-3').props('bordered'):
            with ui.row().classes('items-center justify-between px-4 py-1.5'):
                with ui.row().classes('items-center gap-2'):
                    ui.icon('checklist', size='20px').classes('text-gray-600')
                    ui.label('Select Analyses to Run').classes('text-sm font-semibold text-gray-700')
                
                with ui.row().classes('items-center gap-3'):
                    # Analysis toggles with colors matching chart
                    analysis_toggles = {}
                    
                    with ui.row().classes('items-center gap-1'):
                        analysis_toggles['collapse'] = ui.checkbox('', value=True).props('dense color=blue')
                        ui.label('Collapse').classes('text-sm text-gray-700 cursor-pointer').on('click', lambda: analysis_toggles['collapse'].set_value(not analysis_toggles['collapse'].value))
                    
                    with ui.row().classes('items-center gap-1'):
                        analysis_toggles['burst'] = ui.checkbox('', value=True).props('dense color=red')
                        ui.label('Burst').classes('text-sm text-gray-700 cursor-pointer').on('click', lambda: analysis_toggles['burst'].set_value(not analysis_toggles['burst'].value))
                    
                    with ui.row().classes('items-center gap-1'):
                        analysis_toggles['cf_bottom'] = ui.checkbox('', value=True).props('dense color=green')
                        ui.label('CF Bottom').classes('text-sm text-gray-700 cursor-pointer').on('click', lambda: analysis_toggles['cf_bottom'].set_value(not analysis_toggles['cf_bottom'].value))
                    
                    with ui.row().classes('items-center gap-1'):
                        analysis_toggles['cf_top'] = ui.checkbox('', value=True).props('dense color=amber')
                        ui.label('CF Top').classes('text-sm text-gray-700 cursor-pointer').on('click', lambda: analysis_toggles['cf_top'].set_value(not analysis_toggles['cf_top'].value))
                    
                    ui.element('div').classes('w-px h-5 bg-gray-300 mx-2')
                    
                    with ui.row().classes('items-center gap-1'):
                        cf_sensitivity_checkbox = ui.checkbox('', value=False).props('dense color=pink')
                        ui.label('Sensitivity').classes('text-sm text-gray-700 cursor-pointer').on('click', lambda: cf_sensitivity_checkbox.set_value(not cf_sensitivity_checkbox.value))
                        ui.icon('info', size='14px').classes('text-gray-400 cursor-help').tooltip('Run sensitivity analysis on CF calculations')
        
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
            with ui.tab_panel(tab_collapse).style('padding: 16px 0'):
                # with ui.column().classes('w-full '):
                with ui.element('div').classes(CONTAINER_CLASS): 
                    # Analysis-specific row
                    with ui.row().classes(f'w-full {COLUMN_GAP_Y} items-stretch'):
                        # Results cards column (width based on content)
                        results_column = ui.column().classes(f'shrink-0 {COLUMN_GAP_X}')
                        results_column.style(f'width: {RESULTS_COLUMN_WIDTH}') 
                        with results_column:
                            with ui.card().classes('w-full'):
                                ui.label('Collapse Analysis').classes('font-semibold mb-2')
                                with ui.column().classes('w-full'):
                                    with ui.row().classes('justify-between'):
                                        ui.label('Collapse Pressure:').classes('text-sm')
                                        collapse_pressure_lbl = ui.label('-').classes('font-mono')
                                    with ui.row().classes('justify-between'):
                                        ui.label('Axial Tension:').classes('text-sm')
                                        collapse_tension_lbl = ui.label('-').classes('font-mono')
                            
                            with ui.card().classes('w-full'):
                                ui.label('Results').classes('font-semibold mb-2')
                                collapse_rl_lbl = ui.label('-').classes('text-3xl font-bold text-blue-600')
                                ui.label('years remaining life').classes('text-sm text-gray-500')
                                
                                ui.separator().classes('my-1')
                                
                                with ui.row().classes('justify-between'):
                                    ui.label('Safety Factor:').classes('text-sm')
                                    collapse_sf_lbl = ui.label('-').classes('font-mono')
                                with ui.row().classes('justify-between'):
                                    ui.label('MAWPr:').classes('text-sm')
                                    collapse_mawpr_lbl = ui.label('-').classes('font-mono')
                        
                        # Chart column (flexible width)
                        with ui.column().classes(f'{CHART_COLUMN_CLASS} flex'):
                            collapse_chart_container = ui.card().classes('w-full h-full flex-1')
                    
                    # Window details row (aligned with chart above)
                    with ui.row().classes(f'w-full {COLUMN_GAP_Y} mt-6'):
                        # Spacer to align with cards column
                        spacer = ui.element('div').classes('shrink-0')
                        spacer.style(f'width: {RESULTS_COLUMN_WIDTH}')
                        
                        # Window details (same width as chart)
                        with ui.column().classes(CHART_COLUMN_CLASS):
                            collapse_window_details = ui.card().classes('w-full')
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
            # ---------- BURST TAB ----------
            with ui.tab_panel(tab_burst).style('padding: 16px 0'):
                with ui.element('div').classes(CONTAINER_CLASS):
                    # Analysis-specific row
                    with ui.row().classes(f'w-full {COLUMN_GAP_Y} items-stretch'):
                        # Results cards column - FIXED WIDTH
                        results_column = ui.column().classes(f'shrink-0 {COLUMN_GAP_X}')
                        results_column.style(f'width: {RESULTS_COLUMN_WIDTH}') 
                        with results_column:
                            with ui.card().classes('w-full'):
                                ui.label('Burst Analysis').classes('font-semibold mb-2')
                                with ui.column().classes('w-full'):
                                    with ui.row().classes('justify-between'):
                                        ui.label('Design Pressure:').classes('text-sm')
                                        burst_pressure_lbl = ui.label('-').classes('font-mono')
                                    with ui.row().classes('justify-between'):
                                        ui.label('RSFa:').classes('text-sm')
                                        burst_rsfa_lbl = ui.label('-').classes('font-mono')
                            
                            with ui.card().classes('w-full'):
                                ui.label('Results').classes('font-semibold mb-2')
                                burst_rl_lbl = ui.label('-').classes('text-3xl font-bold text-red-600')
                                ui.label('years remaining life').classes('text-sm text-gray-500')
                                
                                ui.separator().classes('my-1')
                                
                                with ui.row().classes('justify-between'):
                                    ui.label('RSF min:').classes('text-sm')
                                    burst_rsf_lbl = ui.label('-').classes('font-mono')
                                with ui.row().classes('justify-between'):
                                    ui.label('RSFa limit:').classes('text-sm')
                                    burst_rsfa_limit_lbl = ui.label('-').classes('font-mono')
                                with ui.row().classes('justify-between'):
                                    ui.label('MAWP:').classes('text-sm')
                                    burst_mawp_lbl = ui.label('-').classes('font-mono')
                        
                        # Chart column
                        with ui.column().classes(f'{CHART_COLUMN_CLASS} flex'):
                            burst_chart_container = ui.card().classes('w-full h-full flex-1')
                    
                    # Window details row
                    with ui.row().classes(f'w-full {COLUMN_GAP_Y} mt-6'):
                        # Spacer
                        spacer = ui.element('div').classes('shrink-0')
                        spacer.style(f'width: {RESULTS_COLUMN_WIDTH}')
                        
                        # Window details
                        with ui.column().classes(CHART_COLUMN_CLASS):
                            burst_window_details = ui.card().classes('w-full')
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
            with ui.tab_panel(tab_cf_bottom).style('padding: 16px 0'):
                with ui.element('div').classes(CONTAINER_CLASS):
                    # Analysis-specific row
                    with ui.row().classes(f'w-full {COLUMN_GAP_Y} items-stretch'):
                        # Results cards column - FIXED WIDTH
                        results_column = ui.column().classes(f'shrink-0 {COLUMN_GAP_X}')
                        results_column.style(f'width: {RESULTS_COLUMN_WIDTH}') 
                        with results_column:
                            with ui.card().classes('w-full'):
                                ui.label('CF Bottom Analysis').classes('font-semibold mb-2')
                                ui.label('von Mises Bottom Loads').classes('text-xs text-gray-500 mb-2')
                                with ui.column().classes('w-full'):
                                    with ui.row().classes('justify-between'):
                                        ui.label('Tension:').classes('text-sm')
                                        cf_bot_tension_lbl = ui.label('-').classes('font-mono')
                                    with ui.row().classes('justify-between'):
                                        ui.label('Bending:').classes('text-sm')
                                        cf_bot_bending_lbl = ui.label('-').classes('font-mono')
                                    with ui.row().classes('justify-between'):
                                        ui.label('Pressure:').classes('text-sm')
                                        cf_bot_pressure_lbl = ui.label('-').classes('font-mono')
                            
                            with ui.card().classes('w-full'):
                                ui.label('Results').classes('font-semibold mb-2')
                                cf_bot_rl_lbl = ui.label('-').classes('text-3xl font-bold text-green-600')
                                ui.label('years remaining life').classes('text-sm text-gray-500')
                                
                                ui.separator().classes('my-1')
                                
                                with ui.row().classes('justify-between'):
                                    ui.label('Safety Factor:').classes('text-sm')
                                    cf_bot_sf_lbl = ui.label('-').classes('font-mono')
                                with ui.row().classes('justify-between'):
                                    ui.label('Max Stress:').classes('text-sm')
                                    cf_bot_stress_lbl = ui.label('-').classes('font-mono')
                        
                        # Chart column
                        with ui.column().classes(f'{CHART_COLUMN_CLASS} flex'):
                            cf_bot_chart_container = ui.card().classes('w-full h-full flex-1')
                    
                    # Window details row
                    with ui.row().classes(f'w-full {COLUMN_GAP_Y} mt-6'):
                        # Spacer
                        spacer = ui.element('div').classes('shrink-0')
                        spacer.style(f'width: {RESULTS_COLUMN_WIDTH}')
                        
                        # Window details
                        with ui.column().classes(CHART_COLUMN_CLASS):
                            cf_bot_window_details = ui.card().classes('w-full')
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
            with ui.tab_panel(tab_cf_top).style('padding: 16px 0'):
                with ui.element('div').classes(CONTAINER_CLASS):
                    # Analysis-specific row
                    with ui.row().classes(f'w-full {COLUMN_GAP_Y} items-stretch'):
                        # Results cards column - FIXED WIDTH
                        results_column = ui.column().classes(f'shrink-0 {COLUMN_GAP_X}')
                        results_column.style(f'width: {RESULTS_COLUMN_WIDTH}') 
                        with results_column:
                            with ui.card().classes('w-full'):
                                ui.label('CF Top Analysis').classes('font-semibold mb-2')
                                ui.label('von Mises Top Loads').classes('text-xs text-gray-500 mb-2')
                                with ui.column().classes('w-full'):
                                    with ui.row().classes('justify-between'):
                                        ui.label('Tension:').classes('text-sm')
                                        cf_top_tension_lbl = ui.label('-').classes('font-mono')
                                    with ui.row().classes('justify-between'):
                                        ui.label('Bending:').classes('text-sm')
                                        cf_top_bending_lbl = ui.label('-').classes('font-mono')
                                    with ui.row().classes('justify-between'):
                                        ui.label('Pressure:').classes('text-sm')
                                        cf_top_pressure_lbl = ui.label('-').classes('font-mono')
                            
                            with ui.card().classes('w-full'):
                                ui.label('Results').classes('font-semibold mb-2')
                                cf_top_rl_lbl = ui.label('-').classes('text-3xl font-bold text-amber-600')
                                ui.label('years remaining life').classes('text-sm text-gray-500')
                                
                                ui.separator().classes('my-1')
                                
                                with ui.row().classes('justify-between'):
                                    ui.label('Safety Factor:').classes('text-sm')
                                    cf_top_sf_lbl = ui.label('-').classes('font-mono')
                                with ui.row().classes('justify-between'):
                                    ui.label('Max Stress:').classes('text-sm')
                                    cf_top_stress_lbl = ui.label('-').classes('font-mono')
                        
                        # Chart column
                        with ui.column().classes(f'{CHART_COLUMN_CLASS} flex'):
                            cf_top_chart_container = ui.card().classes('w-full h-full flex-1')
                    
                    # Window details row
                    with ui.row().classes(f'w-full {COLUMN_GAP_Y} mt-6'):
                        # Spacer
                        spacer = ui.element('div').classes('shrink-0')
                        spacer.style(f'width: {RESULTS_COLUMN_WIDTH}')
                        
                        # Window details
                        with ui.column().classes(CHART_COLUMN_CLASS):
                            cf_top_window_details = ui.card().classes('w-full')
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
            return
        
        refs = analysis_ui_refs[analysis_type]
        container = refs.get('chart_container')
        if not container:
            print(f"ERROR: No container for {analysis_type}")
            return
        

        # Get data if available
        x_data = []
        y_data = []
        sensitivity_y_data = []  # For sensitivity series
        has_sensitivity = False
        
        if analysis_type in window_results_storage and window_results_storage[analysis_type]:
            windows = window_results_storage[analysis_type]
            x_data = [f"{w['position_mm']:.1f}" for w in windows]
            y_data = [w['remaining_life'] for w in windows]
            
            # Check for sensitivity data (for CF analyses)
            if analysis_type in ['cf_bottom', 'cf_top']:
                for window in windows:
                    if window.get('sensitivity'):
                        sens = window['sensitivity']
                        # Check if it's a dataclass or dict
                        if hasattr(sens, 'critical_remaining_life'):  # It's a dataclass
                            sensitivity_y_data.append(sens.critical_remaining_life)
                            has_sensitivity = True
                        elif isinstance(sens, dict) and 'critical_remaining_life' in sens:  # It's a dict
                            sensitivity_y_data.append(sens['critical_remaining_life'])
                            has_sensitivity = True
                        else:
                            sensitivity_y_data.append(window['remaining_life'])
                    else:
                        # If no sensitivity for this window, use base value
                        sensitivity_y_data.append(window['remaining_life'])
        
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
            
            # Build chart options
            chart_options = {
                'tooltip': {'trigger': 'axis'},
                'grid': {'left': 60, 'right': 30, 'top': 60, 'bottom': 60},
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
                    'areaStyle': {'opacity': 0.1}
                }]
            }
            
            # Add sensitivity series if available
            if sensitivity_y_data and has_sensitivity:
                chart_options['series'].append({
                    'name': 'Sensitivity (Max RL)',
                    'type': 'line',
                    'data': sensitivity_y_data,
                    'lineStyle': {
                        'width': 2,
                        'type': 'dashed',
                        'color': '#ff6b6b'
                    },
                    'itemStyle': {'color': '#ff6b6b'},
                    'symbol': 'diamond',
                    'symbolSize': 4
                })
                
                # Add legend
                chart_options['legend'] = {
                    'data': [config['name'], 'Sensitivity (Max RL)'],
                    'top': 10
                }
                
                print(f"DEBUG: Added sensitivity series with {len(sensitivity_y_data)} points")
                print(f"  Base RL range: {min(y_data):.1f} - {max(y_data):.1f}")
                print(f"  Sens RL range: {min(sensitivity_y_data):.1f} - {max(sensitivity_y_data):.1f}")
            
            chart = ui.echart(chart_options).classes('w-full h-full')
            
            # Store instance
            chart_instances[analysis_type] = chart
            refs['chart'] = chart
            
            # Set up click handler
            def make_click_handler(a_type):
                return lambda e: _handle_chart_click(a_type, e.args if hasattr(e, 'args') else e)
            
            chart.on('series_click', make_click_handler(analysis_type))
            
            # Set up actual click events after chart is ready
            def setup_events():
                setup_chart_click_events(chart, analysis_type)
            
            ui.timer(0.5, setup_events, once=True)
            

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


                    if analysis_type in ['cf_bottom', 'cf_top']:
                        # Check if we have sensitivity data
                        sensitivity_y_data = []
                        has_sensitivity = False
                        
                        for window in windows:
                            if window.get('sensitivity'):
                                sens = window['sensitivity']
                                if hasattr(sens, 'critical_remaining_life'):
                                    sensitivity_y_data.append(sens.critical_remaining_life)
                                    has_sensitivity = True
                                elif isinstance(sens, dict) and 'critical_remaining_life' in sens:
                                    sensitivity_y_data.append(sens['critical_remaining_life'])
                                    has_sensitivity = True
                                else:
                                    sensitivity_y_data.append(window['remaining_life'])
                            else:
                                sensitivity_y_data.append(window['remaining_life'])
                        
                        # Rebuild series array based on current sensitivity state
                        chart_configs = {
                            'cf_bottom': {'color': '#10b981', 'name': 'CF Bottom Profile'},
                            'cf_top': {'color': '#f59e0b', 'name': 'CF Top Profile'}
                        }
                        config = chart_configs[analysis_type]
                        
                        # Base series
                        new_series = [{
                            'name': config['name'],
                            'type': 'line',
                            'data': y_data,
                            'itemStyle': {'color': config['color']},
                            'lineStyle': {'width': 2},
                            'areaStyle': {'opacity': 0.1}
                        }]
                        
                        # Add sensitivity series if exists
                        if sensitivity_y_data and has_sensitivity:
                            new_series.append({
                                'name': 'Sensitivity (Max RL)',
                                'type': 'line',
                                'data': sensitivity_y_data,
                                'lineStyle': {
                                    'width': 2,
                                    'type': 'dashed',
                                    'color': '#ff6b6b'
                                },
                                'itemStyle': {'color': '#ff6b6b'},
                                'symbol': 'diamond',
                                'symbolSize': 4
                            })
                            # Update legend
                            chart.options['legend'] = {
                                'data': [config['name'], 'Sensitivity (Max RL)'],
                                'top': 10
                            }
                        else:
                            # Remove legend if no sensitivity
                            chart.options.pop('legend', None)
                        
                        # Replace entire series array
                        chart.options['xAxis']['data'] = x_data
                        chart.options['series'] = new_series
                        chart.update()
                        
                    else:
                        # For non-CF analyses, just update data as before
                        chart.options['xAxis']['data'] = x_data
                        chart.options['series'][0]['data'] = y_data
                        chart.update()
                    # chart.options['xAxis']['data'] = x_data
                    # chart.options['series'][0]['data'] = y_data
                    # chart.update()
            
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
                    
                    # elif analysis_type == 'cf_bottom':
                    #     if 'rl_lbl' in refs and refs['rl_lbl']:
                    #         refs['rl_lbl'].set_text(f"{critical['remaining_life']:.1f}")
                    #     if 'sf_lbl' in refs and refs['sf_lbl']:
                    #         refs['sf_lbl'].set_text(f"{critical.get('safety_factor', 0):.3f}")
                    #     if 'stress_lbl' in refs and refs['stress_lbl']:
                    #         refs['stress_lbl'].set_text(f"{critical.get('max_stress_mpa', 0):.1f} MPa")
                    #     if 'tension_lbl' in refs and refs['tension_lbl']:
                    #         refs['tension_lbl'].set_text(f"{inputs.von_mises_bottom_tension_kips:.1f} kips")
                    #     if 'bending_lbl' in refs and refs['bending_lbl']:
                    #         refs['bending_lbl'].set_text(f"{inputs.von_mises_bottom_bending_ft_kips:.1f} ft-kips")
                    #     if 'pressure_lbl' in refs and refs['pressure_lbl']:
                    #         refs['pressure_lbl'].set_text(f"{inputs.von_mises_bottom_pressure_psi:.1f} psi")

                    # elif analysis_type == 'cf_top':
                    #     if 'rl_lbl' in refs and refs['rl_lbl']:
                    #         refs['rl_lbl'].set_text(f"{critical['remaining_life']:.1f}")
                    #     if 'sf_lbl' in refs and refs['sf_lbl']:
                    #         refs['sf_lbl'].set_text(f"{critical.get('safety_factor', 0):.3f}")
                    #     if 'stress_lbl' in refs and refs['stress_lbl']:
                    #         refs['stress_lbl'].set_text(f"{critical.get('max_stress_mpa', 0):.1f} MPa")
                    #     if 'tension_lbl' in refs and refs['tension_lbl']:
                    #         refs['tension_lbl'].set_text(f"{inputs.von_mises_top_tension_kips:.1f} kips")
                    #     if 'bending_lbl' in refs and refs['bending_lbl']:
                    #         refs['bending_lbl'].set_text(f"{inputs.von_mises_top_bending_ft_kips:.1f} ft-kips")
                    #     if 'pressure_lbl' in refs and refs['pressure_lbl']:
                    #         refs['pressure_lbl'].set_text(f"{inputs.von_mises_top_pressure_psi:.1f} psi")

                    elif analysis_type == 'cf_bottom':
                        if 'rl_lbl' in refs and refs['rl_lbl']:
                            refs['rl_lbl'].set_text(f"{critical['remaining_life']:.1f}")
                        if 'sf_lbl' in refs and refs['sf_lbl']:
                            refs['sf_lbl'].set_text(f"{critical.get('safety_factor', 0):.3f}")
                        if 'stress_lbl' in refs and refs['stress_lbl']:
                            refs['stress_lbl'].set_text(f"{critical.get('max_stress_mpa', 0):.1f} MPa")
                        if 'tension_lbl' in refs and refs['tension_lbl']:
                            refs['tension_lbl'].set_text(f"{float(values['von_mises_bottom_tension_kips'].value):.1f} kips")
                        if 'bending_lbl' in refs and refs['bending_lbl']:
                            refs['bending_lbl'].set_text(f"{float(values['von_mises_bottom_bending_ft_kips'].value):.1f} ft-kips")
                        if 'pressure_lbl' in refs and refs['pressure_lbl']:
                            refs['pressure_lbl'].set_text(f"{float(values['von_mises_bottom_pressure_psi'].value):.1f} psi")

                    elif analysis_type == 'cf_top':
                        if 'rl_lbl' in refs and refs['rl_lbl']:
                            refs['rl_lbl'].set_text(f"{critical['remaining_life']:.1f}")
                        if 'sf_lbl' in refs and refs['sf_lbl']:
                            refs['sf_lbl'].set_text(f"{critical.get('safety_factor', 0):.3f}")
                        if 'stress_lbl' in refs and refs['stress_lbl']:
                            refs['stress_lbl'].set_text(f"{critical.get('max_stress_mpa', 0):.1f} MPa")
                        if 'tension_lbl' in refs and refs['tension_lbl']:
                            refs['tension_lbl'].set_text(f"{float(values['von_mises_top_tension_kips'].value):.1f} kips")
                        if 'bending_lbl' in refs and refs['bending_lbl']:
                            refs['bending_lbl'].set_text(f"{float(values['von_mises_top_bending_ft_kips'].value):.1f} ft-kips")
                        if 'pressure_lbl' in refs and refs['pressure_lbl']:
                            refs['pressure_lbl'].set_text(f"{float(values['von_mises_top_pressure_psi'].value):.1f} psi")
    
    # Helper functions
    # def filter_grid_by_minimum(grid: list, min_value: Optional[float]) -> tuple[list, int]:
    #     """
    #     Filter grid values below minimum, replacing with None.
    #     Returns: (filtered_grid, count_of_filtered_values)
    #     """
    #     if min_value is None or min_value <= 0:
    #         return grid, 0  # No filtering
        
    #     filtered = []
    #     filtered_count = 0
        
    #     for row in grid:
    #         filtered_row = []
    #         for val in row:
    #             if val is None:
    #                 filtered_row.append(None)
    #             else:
    #                 try:
    #                     if float(val) < min_value:
    #                         filtered_row.append(None)  # Filter out
    #                         filtered_count += 1
    #                     else:
    #                         filtered_row.append(val)
    #                 except (TypeError, ValueError):
    #                     filtered_row.append(None)  # Invalid values
    #                     filtered_count += 1
    #         filtered.append(filtered_row)
        
    #     return filtered, filtered_count


    def auto_calculate_corrosion_rate():
        """Auto-calculate corrosion rate from grid data."""
        try:
            # Validation 1: Check years_service
            years_service = values['years_service'].value
            if not years_service or years_service <= 0:
                ui.notify('Years of service must be greater than 0', type='warning')
                return
            
            # Validation 2: Check nominal wall
            nominal_wall_in = values['nominal_wall_in'].value
            if not nominal_wall_in or nominal_wall_in <= 0:
                ui.notify('Nominal wall thickness must be set', type='warning')
                return
            
            nominal_wall_mm = nominal_wall_in * MM_PER_IN
            
            # Validation 3: Check if we have grid data
            if not current_grid:
                ui.notify('No grid data available', type='warning')
                return
            
            # Get minimum filter if set
            min_filter = values['minimum_real_value_mm'].value or 0
            
            # Filter and collect values (same logic as batch)
            MIN_REALISTIC_THICKNESS = 0.1  # mm
            MAX_REALISTIC_THICKNESS = 100.0  # mm
            
            all_values = []
            sentinel_count = 0
            below_min_count = 0
            total_valid_numeric = 0
            
            for row in current_grid:
                for val in row:
                    # Skip None/NaN
                    if val is None or (isinstance(val, float) and math.isnan(val)):
                        continue
                    
                    try:
                        float_val = float(val)
                        total_valid_numeric += 1
                        
                        # Filter: Must be in realistic range
                        if float_val < MIN_REALISTIC_THICKNESS or float_val > MAX_REALISTIC_THICKNESS:
                            sentinel_count += 1
                            continue
                        
                        # Apply minimum filter if set
                        if min_filter > 0 and float_val < min_filter:
                            below_min_count += 1
                            continue
                        
                        # Value passed all filters
                        all_values.append(float_val)
                        
                    except (ValueError, TypeError):
                        continue
            
            # Validation 4: Check if we have values
            if not all_values:
                ui.notify(
                    f'No valid grid values found (checked {total_valid_numeric} cells, '
                    f'filtered {sentinel_count} sentinel + {below_min_count} below minimum)',
                    type='warning',
                    timeout=5000
                )
                return
            
            # Get minimum measured thickness
            t_min_measured = min(all_values)
            
            # Calculate corrosion rate
            # calculated_rate = (nominal_wall_mm - t_min_measured) / years_service
            
            # # Validation 5: Check for negative rate
            # if calculated_rate < 0:
            #     ui.notify(
            #         f'Cannot calculate: Minimum thickness ({t_min_measured:.3f} mm) exceeds nominal ({nominal_wall_mm:.3f} mm)',
            #         type='warning',
            #         timeout=5000
            #     )
            #     return
            
            # # Update the corrosion rate field
            # values['corrosion_rate_lml_mm_per_yr'].value = round(calculated_rate, 3)
            
            # # Show success message with details
            # ui.notify(
            #     f'OK Calculated: {calculated_rate:.3f} mm/yr\n'
            #     f'Min measured: {t_min_measured:.3f} mm | Nominal: {nominal_wall_mm:.3f} mm\n'
            #     f'Valid values: {len(all_values)} / {total_valid_numeric}',
            #     type='positive',
            #     timeout=5000,
            #     multi_line=True
            # )

            # Calculate corrosion rate
            calculated_rate = (nominal_wall_mm - t_min_measured) / years_service
            
            # Validation 5: Check for negative rate
            if calculated_rate < 0:
                ui.notify(
                    f'Cannot calculate: Minimum thickness ({t_min_measured:.3f} mm) exceeds nominal ({nominal_wall_mm:.3f} mm)',
                    type='warning',
                    timeout=5000
                )
                return
            
            # Apply floor rate based on pipe type
            floor_rates = {
                'Main Tube': 0.201,
                'Choke/Kill Line': 0.231,
                'Booster Line': 0.285,
            }
            pipe_type = values['pipe_type'].value if 'pipe_type' in values else ''
            floor_rate = floor_rates.get(pipe_type, 0)
            final_rate = max(calculated_rate, floor_rate)
            floored = calculated_rate < floor_rate
            
            # Update the corrosion rate field
            values['corrosion_rate_lml_mm_per_yr'].value = round(final_rate, 3)
            
            # Show success message with details
            floor_msg = f'\nFloor applied: {floor_rate:.3f} mm/yr ({pipe_type})' if floored else ''
            ui.notify(
                f'{"Floored" if floored else "OK"}: {final_rate:.3f} mm/yr\n'
                f'Calculated: {calculated_rate:.3f} mm/yr | Min: {t_min_measured:.3f} mm{floor_msg}\n'
                f'Valid values: {len(all_values)} / {total_valid_numeric}',
                type='positive',
                timeout=5000,
                multi_line=True
            )
            
            # Mark as dirty to trigger save
            mark_dirty()
            
        except Exception as e:
            ui.notify(f'Calculation failed: {str(e)}', type='negative')
            import traceback
            traceback.print_exc()

    def save_current_inputs():
        """Save current inputs to session."""
        data = {k: w.value for k, w in values.items()}
        data.update(hidden_values)
        # data['analysis_mode'] = 'global' if mode_switch.value else 'local'
        data['analysis_mode'] = 'global'  # Always global mode
        data['run_cf_sensitivity'] = cf_sensitivity_checkbox.value
        data['run_collapse'] = analysis_toggles['collapse'].value
        data['run_burst'] = analysis_toggles['burst'].value
        data['run_cf_bottom'] = analysis_toggles['cf_bottom'].value
        data['run_cf_top'] = analysis_toggles['cf_top'].value
        
        # Ensure start_column is set from the appropriate field based on mode
        if mode_switch.value and 'global_start_col_points' in values:
            # In global mode, also save global_start_col_points as start_column
            data['start_column'] = values['global_start_col_points'].value
        elif 'start_column' in values:
            # In local mode, use the start_column field
            data['start_column'] = values['start_column'].value
            
        # Add configuration metadata
        config_metadata = get_configuration_metadata(preset_state, values)
        data.update(config_metadata)
        
        # Update session
        ctx.session_service.update_inputs(session_id, data)

        # # If from batch, sync back
        # if is_from_batch and batch_info and inputs_calculated:
        #     sync_to_batch(data)

        # if is_from_batch and batch_info and not inputs_calculated:
        #     # Get current batch item status
        #     batch = ctx.batch_service.get_batch_session(batch_info['batch_session_id'])
        #     if batch:
        #         item = next((i for i in batch.get('items', []) if i['id'] == session['source_batch_item_id']), None)
        #         if item and item.get('status') == 'complete':
        #             # Mark as pending since inputs changed
        #             ctx.batch_service.update_item_status(
        #                 batch_info['batch_session_id'],
        #                 session['source_batch_item_id'],
        #                 'pending'
        #             )


        # Always sync inputs back to batch item
        if is_from_batch and batch_info:
            ctx.batch_service.set_item_inputs(
                batch_info['batch_session_id'],
                session['source_batch_item_id'],
                data
            )
            # Mark as pending if inputs changed after calculation
            if not inputs_calculated:
                ctx.batch_service.update_item_status(
                    batch_info['batch_session_id'],
                    session['source_batch_item_id'],
                    'pending'
                )

        screen_state['last_saved_values'] = {k: w.value for k, w in values.items()}
        screen_state['is_dirty'] = False
        # Clear browser dirty flag
        ui.run_javascript('window.markClean && window.markClean();')
        status_lbl.set_text('Inputs saved')
        
    def mark_dirty(*_):
        """Mark form as dirty when inputs change."""
        nonlocal inputs_calculated
        
        # Skip during auto-population
        if screen_state['is_auto_populating']:
            return
        
        _recompute_derived_inputs()
        _toggle_window_cards()
        
        # Check if actually dirty
        current_values = {k: w.value for k, w in values.items()}
        if current_values == screen_state['last_saved_values']:
            return  # No actual change
        
        screen_state['is_dirty'] = True
        inputs_calculated = False

        # Update browser dirty flag
        ui.run_javascript('window.markDirty && window.markDirty();')
        
        # Update status chip
        # if hasattr(calc_screen, 'update_status'):
        #     calc_screen.update_status()
        screen_state['update_status']()

        # Update configuration status display
        config_metadata = get_configuration_metadata(preset_state, values)
        if config_metadata['config_display']:
            preset_status.set_text(f'OK Using: {config_metadata["config_display"]}')
        
        recalculate_cleanliness()

        status_lbl.set_text('Modified - saving in 2s...')
        
        # Cancel previous save timer
        if screen_state['save_timer']:
            screen_state['save_timer'].cancel()
        
        # Debounced save
        
        # Debounced save using ui.timer (maintains UI context)
        def delayed_save():
            save_current_inputs()
            screen_state['is_dirty'] = False
            status_lbl.set_text('All changes saved')
            ui.run_javascript('window.markClean && window.markClean();')
            # recalculate_cleanliness()
        
        screen_state['save_timer'] = ui.timer(2.0, delayed_save, once=True)

    
    
    async def on_calculate_async():
        nonlocal inputs_calculated, grid_changed

        if not current_grid:
            ui.notify('No grid data available', type='error')
            return
        
        # Gather inputs (keep all this)
        

        data = {k: w.value for k, w in values.items()}
        data.update(hidden_values)
        # data['analysis_mode'] = 'global' if mode_switch.value else 'local'
        data['analysis_mode'] = 'global'  # Always global mode
        data['run_cf_sensitivity'] = cf_sensitivity_checkbox.value
        data['run_collapse'] = analysis_toggles['collapse'].value
        data['run_burst'] = analysis_toggles['burst'].value
        data['run_cf_bottom'] = analysis_toggles['cf_bottom'].value
        data['run_cf_top'] = analysis_toggles['cf_top'].value

        config_metadata = get_configuration_metadata(preset_state, values)
        data.update(config_metadata)

        

        nominal_mm = get_nominal_mm()
        min_real_mm = get_min_real_mm()

        filtered_grid, stats = apply_cleanliness_filter(
            current_grid,
            nominal_mm=nominal_mm,
            min_real_mm=min_real_mm
        )

        # Update cleanliness state and card
        screen_state['cleanliness_stats'] = stats
        if screen_state['cleanliness_card']:
            screen_state['cleanliness_card'].update(stats)

        # Notify user about filtering
        if stats.total_filtered > 0:
            ui.notify(
                f'Filtered {stats.total_filtered} values '
                f'({stats.negative_values} negative, {stats.above_threshold} above threshold, {stats.below_min_real} below min real)', 
                type='info', timeout=4000
            )
        
        c_auto = _derive_c_mm(
            filtered_grid,
            float(values['external_diameter_in'].value or 0.0),
            float(values['internal_diameter_in'].value or 0.0),
            float(values['nominal_wall_in'].value or 0.0)
        )
        
        # Add it to the inputs
        data['c_auto'] = c_auto

        run_analyses = {
            'collapse': analysis_toggles['collapse'].value,
            'burst': analysis_toggles['burst'].value,
            'cf_bottom': analysis_toggles['cf_bottom'].value,
            'cf_top': analysis_toggles['cf_top'].value,
        }
        
        _last_run_analyses['analyses'] = run_analyses
        
        # Update UI
        # status_lbl.set_text('Calculating…')
        # calc_btn.disable()
        # pb.set_value(0.02)

        # calc_screen.show_progress(True)
        # status_lbl.set_text('Calculating…')
        screen_state['show_progress'](True, 0.02)
        calc_btn.disable()
        pb.set_value(0.02)
        
        # Progress handling
        def _progress(frac: float, label: str = '') -> None:
            try:
                prog_q.put_nowait((max(0.0, min(1.0, float(frac))), label or ''))
            except Exception:
                pass
        
        # Progress monitor (keep this)
        # async def progress_drain():
        #     while True:
        #         try:
        #             frac, _ = prog_q.get_nowait()
        #             pb.set_value(frac)
        #             status_lbl.set_text(f'{int(frac * 100)}%')
        #         except Exception:
        #             await asyncio.sleep(0.05)
        #         else:
        #             await asyncio.sleep(0)

        async def progress_drain():
            while True:
                try:
                    frac, _ = prog_q.get_nowait()
                    pb.set_value(frac)
                    progress_label.set_text(f'{int(frac * 100)}%')
                except Exception:
                    await asyncio.sleep(0.05)
                else:
                    await asyncio.sleep(0)
        
        drain_task = asyncio.create_task(progress_drain())
        
        try:
            status_lbl.classes(remove='text-red-600')
            status_lbl.classes(add='text-gray-500')  
            status_lbl.set_text('Calculating...')
            screen_state['update_status']('calculating')
            # CALL SERVICE - it does everything
            analysis_id, out = await asyncio.to_thread(
                ctx.analysis_service.run_analysis,
                analysis_type='corrosion_lml',
                session_id=session_id,
                dataset_id=session['dataset_id'],
                inputs=data,
                grid_data=filtered_grid,
                progress_callback=_progress,
                run_analyses=run_analyses,
                batch_item_id=session.get('source_batch_item_id') 
            )

            status_lbl.classes(remove='text-red-600')
            status_lbl.classes(add='text-gray-600')  
            status_lbl.set_text('OK Complete')
            screen_state['update_status']('complete')

            # out['filtered_values_count'] = filtered_count
            # out['minimum_real_value_mm'] = min_real
            out['filtered_values_count'] = stats.total_filtered
            out['minimum_real_value_mm'] = min_real_mm
            out['cleanliness_pct'] = stats.final_cleanliness_pct

            screen_state['last_analysis_id'] = analysis_id
        except ValueError as e:
            # User-friendly validation errors
            ui.notify(str(e), type='negative', timeout=10000)
            # status_lbl.set_text('❌ Calculation failed')  # ✅ Update status
            screen_state['show_progress'](False)
            status_lbl.classes('text-red-600')  # ✅ Make it red
            screen_state['update_status']('error')
            calc_btn.enable()
            return
        except Exception as e:
            # Unexpected errors
            error_msg = f'Calculation error: {str(e)}'
            if 'division by zero' in str(e).lower():
                error_msg += '\n\nThis indicates extreme wall thinning. Check your grid data for very low thickness values.'
            
            ui.notify(error_msg, type='negative', timeout=10000)
            status_lbl.set_text('❌ Error')  # ✅ Update status
            status_lbl.classes('text-red-600')  # ✅ Make it red
            screen_state['update_status']('error')
            calc_btn.enable()
            
            import traceback
            print(traceback.format_exc())  # Log full error for debugging
            return
        finally:
            drain_task.cancel()
        
        pb.set_value(1.0)
        
        # ✅ SAVE CHECKPOINT
        current_dataset_hash = ctx.datasets.get_hash(session['dataset_id'])
        ctx.session_service.update_session(session_id, {
            'grid_hash': current_dataset_hash
        })
        session['grid_hash'] = current_dataset_hash
        
        
        
        # Store window results
        if 'windows' in out:
            window_results_storage.clear()
            for analysis_type in ['collapse', 'burst', 'cf_bottom', 'cf_top']:
                if analysis_type in out['windows']:
                    window_results_storage[analysis_type] = out['windows'][analysis_type]
        
        # Display results
        push_results(out)
        _update_lml_table_and_chart(out)
        _update_individual_charts(out)
        
        # Show tabs
        tabs_container.visible = True
        tab_refs['overview'].visible = True
        # for key, toggle in analysis_toggles.items():
        #     if toggle.value:
        #         tab_refs[key].visible = True
        for key, toggle in analysis_toggles.items():
            tab_refs[key].visible = toggle.value 
        
        screen_state['last_output'] = out
        
        # Done!
        # status_lbl.set_text('Up to date')
        screen_state['show_progress'](False)
        # if hasattr(screen_state, 'update_status'):
        #     screen_state['update_status']()
        screen_state['update_status']()
        calc_btn.enable()
        inputs_calculated = True
        grid_changed = False
        # ✅ Hide warning card if it exists
        # if hasattr(screen_state, 'warning_card') and screen_state['warning_card']:
        if screen_state['warning_card'] is not None:
            screen_state['warning_card'].set_visibility(False)

        # if hasattr(screen_state, 'update_status'):
        #     screen_state['update_status']()
        screen_state['update_status']()

        ui.notify('Calculation complete', type='positive')
        screen_state['is_dirty'] = False
        ui.run_javascript('window.markClean && window.markClean();')

        refreshed_session = ctx.session_service.get_session(session_id)
        session.update(refreshed_session)  

        # if hasattr(screen_state, 'update_status'):
        #     screen_state['update_status']()
        screen_state['update_status']()

        # Update batch item if from batch
        # if is_from_batch and batch_info:
        #     # Mark as complete
        #     ctx.batch_service.update_item_status(
        #         batch_info['batch_session_id'],
        #         session['source_batch_item_id'],
        #         'complete'
        #     )
        #     # Update results
        #     if out:
        #         ctx.batch_service.update_batch_item_results(
        #             session['source_batch_item_id'], 
        #             out
        #         )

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

    def recalculate_cleanliness():
        '''Recalculate cleanliness stats and update UI.'''
        # Guard against recursive calls during UI updates
        if getattr(recalculate_cleanliness, '_running', False):
            return None
        
        try:
            recalculate_cleanliness._running = True
            
            # Get current parameters
            nominal_mm = get_nominal_mm()
            min_real_mm = get_min_real_mm()
            
            # Get grid data
            grid_data = ctx.datasets.get_grid(session['dataset_id'])
            
            # Calculate stats
            stats = calculate_cleanliness(grid_data, nominal_mm, min_real_mm)
            screen_state['cleanliness_stats'] = stats
            
            # Update card if it exists
            if screen_state['cleanliness_card']:
                screen_state['cleanliness_card'].update(stats)
            
            return stats
            
        except Exception as e:
            print(f"Error calculating cleanliness: {e}")
            import traceback
            traceback.print_exc()
            return None
        finally:
            recalculate_cleanliness._running = False
    
    def on_cleanliness_view_change(mode: str):
        '''Handle cleanliness view mode change.'''
        screen_state['cleanliness_view_mode'] = mode
        
        # Update grid display if grid_screen integration is done
        # This will be used later for grid_screen integration
        print(f"Cleanliness view mode changed to: {mode}")

    # ---------- layout (two columns) ----------
    # with ui.element('div').classes('w-full max-w-[1920px] mx-auto'):
    with ui.element('div').classes(CONTAINER_CLASS):
        # with ui.row().classes('w-full gap-6 px-3 mt-2 items-start flex-wrap'):
        with ui.row().classes(f'w-full {COLUMN_GAP_X} items-start'):
            
            # COL 1: INPUTS
            # with ui.column().classes('basis-[560px] shrink-0 max-w-full gap-3'):
            # COL 1: INPUTS (fixed width)
            input_column = ui.column().classes('w-[35%] shrink-0 gap-3')
            with input_column:
                preset_state = {
                    'selected_model': None,
                    'selected_pipe_type': None,
                    'selected_joint_type': 'Slick'
                }

                # CARD 0 - Presets (NEW)
                with ui.card().classes('w-full'):
                    ui.label('Configuration Presets').classes('card-title mb-2')
                    # ui.label('Select manufacturer and configuration to auto-populate fields').classes('text-xs text-gray-500 mb-3')
                    
                    with ui.row().classes('gap-3 w-full items-end'):
                        # Manufacturer/Model selection
                        model_select = ui.select(
                            # get_manufacturers(),
                            ctx.preset_service.get_manufacturers(),
                            label='Riser Model',
                            value=None,
                            clearable=True,
                            on_change=lambda e: on_model_change(e.value)
                        ).props('outlined dense').classes('flex-1')
                        model_select.tooltip('Select manufacturer model to load presets')
                        
                        # Pipe type selection (hidden initially)
                        pipe_type_select = ui.select(
                            # get_pipe_types(),
                            ctx.preset_service.get_pipe_types(),
                            label='Pipe Configuration',
                            value=None,
                            clearable=True,
                            on_change=lambda e: on_pipe_type_change(e.value)
                        ).props('outlined dense').classes('flex-1')
                        pipe_type_select.visible = False
                        
                        # Joint type container (will be populated dynamically)
                        joint_container = ui.element('div').classes('flex-1')
                        
                    # Status indicator
                    preset_status = ui.label('').classes('text-sm text-gray-600 italic mt-2')
                    
                    # Store references for joint selector
                    joint_select_ref = {'widget': None}

                    # Helper functions for presets
                    def setup_joint_selector():
                        """Setup the joint type selector for Main Tube."""
                        joint_container.clear()
                        
                        # if preset_state['selected_pipe_type'] and requires_joint_selection(preset_state['selected_pipe_type']):
                        #     with joint_container:
                        #         joint_select = ui.select(
                        #             get_joint_types(),
                        if preset_state['selected_pipe_type'] and ctx.preset_service.requires_joint_selection(preset_state['selected_pipe_type']):
                            with joint_container:
                                joint_select = ui.select(
                                    ctx.preset_service.get_joint_types(
                                        preset_state['selected_model'],
                                        preset_state['selected_pipe_type']
                                    ),
                                    label='Joint Type',
                                    value=preset_state['selected_joint_type'],
                                    on_change=lambda e: on_joint_type_change(e.value)
                                ).props('outlined dense').classes('w-full')
                                joint_select_ref['widget'] = joint_select
                    
                    def on_model_change(model):
                        """Handle manufacturer model selection."""
                        preset_state['selected_model'] = model
                        
                        if not model:
                            pipe_type_select.visible = False
                            preset_status.set_text('')
                            joint_container.clear()
                            return
                        
                        # Check if manufacturer has presets
                        # if not has_presets(model):
                        if not ctx.preset_service.has_presets(model):
                            preset_status.set_text(f'{model} presets not configured yet')
                            pipe_type_select.visible = False
                            return
                        
                        # Show and update pipe type selector
                        # available_types = get_pipe_types(model)
                        available_types = ctx.preset_service.get_pipe_types(model)
                        pipe_type_select.set_options(available_types)
                        pipe_type_select.set_value(None)
                        pipe_type_select.visible = True
                        preset_status.set_text('')  # Clear status when changing model
                    
                    def on_pipe_type_change(pipe_type):
                        """Handle pipe type selection - auto-populate fields."""
                        preset_state['selected_pipe_type'] = pipe_type
                        
                        if not pipe_type:
                            joint_container.clear()
                            return

                        if screen_state['is_auto_populating']:
                            return
        
                        # if requires_joint_selection(pipe_type):
                        if ctx.preset_service.requires_joint_selection(pipe_type):
                            # For Main Tube, setup joint selector and auto-populate with default Slick
                            setup_joint_selector()
                            # Automatically populate with Slick as default
                            preset_state['selected_joint_type'] = 'Slick'
                            auto_populate_fields()
                        else:
                            # For other pipe types, clear joint and auto-populate immediately
                            joint_container.clear()
                            preset_state['selected_joint_type'] = None
                            auto_populate_fields()
                    
                    def on_joint_type_change(joint_type):
                        """Handle joint type selection."""
                        preset_state['selected_joint_type'] = joint_type
                        auto_populate_fields()
                    
                    def auto_populate_fields():
                        """Populate all fields from selected preset."""
                        if not preset_state['selected_model'] or not preset_state['selected_pipe_type']:
                            return
                        
            

                        joint_type = preset_state.get('selected_joint_type') if ctx.preset_service.requires_joint_selection(preset_state['selected_pipe_type']) else None

                        # Get preset from database
                        preset = ctx.preset_service.get_preset_by_config(
                            preset_state['selected_model'],
                            preset_state['selected_pipe_type'],
                            joint_type
                        )

                        if not preset:
                            preset_status.set_text(f'No preset for {preset_state["selected_model"]} - {preset_state["selected_pipe_type"]}')
                            return

                        preset_values = preset['inputs']

                        # Record usage
                        ctx.preset_service.record_usage(preset['id'])
                        
                        # SET FLAG TO TRUE BEFORE POPULATING
                        screen_state['is_auto_populating'] = True
                        
                        try:
                            # Apply values to all input fields
                            applied_count = 0
                            for key, value in preset_values.items():
                                if key in values:
                                    widget = values[key]
                                    if hasattr(widget, 'set_value'):
                                        widget.set_value(value)
                                    elif hasattr(widget, 'value'):
                                        widget.value = value
                                    applied_count += 1
                            
                            # Update pipe_type dropdown
                            if 'pipe_type' in values and preset_state['selected_pipe_type']:
                                values['pipe_type'].set_value(preset_state['selected_pipe_type'])
                            
                            # Ensure start_column has default
                            if 'start_column' not in preset_values and 'start_column' in values:
                                values['start_column'].value = 10
                        
                        finally:
                            # ALWAYS SET FLAG BACK TO FALSE (even if error occurs)
                            screen_state['is_auto_populating'] = False
                        
                        # Update status - fresh preset, not modified
                        config_desc = f"{preset_state['selected_model']} - {preset_state['selected_pipe_type']}"
                        if joint_type:
                            config_desc += f" ({joint_type})"
                        preset_status.set_text(f'OK Loaded: {config_desc}')
                        
                        # Flash effect
                        ui.run_javascript('''
                            document.querySelectorAll('.blue-input').forEach(el => {
                                el.style.transition = 'background-color 0.3s';
                                el.style.backgroundColor = '#e0f2fe';
                                setTimeout(() => {
                                    el.style.backgroundColor = '';
                                }, 500);
                            });
                        ''')
                        
                        # Check if we just changed inputs after having results
                        nonlocal inputs_calculated
                        if preserved_results or screen_state['last_output']:
                            # We had results but just loaded a new preset
                            inputs_calculated = False
                            
                            # Update status chip to show recalc needed
                            # if hasattr(calc_screen, 'update_status'):
                            #     calc_screen.update_status()
                            screen_state['update_status']()
                            
                            # Mark batch item as pending if from batch
                            if is_from_batch and batch_info:
                                batch = ctx.batch_service.get_batch_session(batch_info['batch_session_id'])
                                if batch:
                                    item = next((i for i in batch.get('items', []) if i['id'] == session['source_batch_item_id']), None)
                                    if item and item.get('status') == 'complete':
                                        ctx.batch_service.update_item_status(
                                            batch_info['batch_session_id'],
                                            session['source_batch_item_id'],
                                            'pending'
                                        )
                        recalculate_cleanliness()                
                        # Save the fresh preset state
                        save_current_inputs()

                # CARD 1 - Pipe Geometry
                with ui.card().classes('w-full'):
                    ui.label('Pipe Geometry').classes('card-title')
                    with ui.grid(columns=3).classes('gap-2 w-full'):
                        # values['pipe_type'] = ui.select(
                        #     options=['Main Tube', 'Choke/Kill Line', 'Booster Line'],
                        #     value=inputs.pipe_type, label='Pipe Type'
                        # ).classes(BLUE)
                        values['pipe_type'] = ui.select(
                            options=['Main Tube', 'Choke/Kill Line', 'Booster Line'],
                            value=inputs.pipe_type, 
                            label='Pipe Type',
                            on_change=lambda e: on_manual_pipe_type_change(e.value)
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
                    # ui.label('Material Properties').classes('card-title')
                    with ui.row().classes('items-center justify-between'):
                        ui.label('Material Properties').classes('card-title')
                        # Auto-corrosion button
                        ui.button(icon='calculate', on_click=auto_calculate_corrosion_rate).props(
                            'flat dense size=sm'
                        ).classes('text-blue-600').tooltip(
                            'Auto-calculate corrosion rate from grid data:\n'
                            '(Nominal - Min Measured) / Years Service'
                        )
                        # ui.label('Auto-Corrosion').classes('text-xs text-blue-600')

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
                        values['start_column'] = ui.number(
                            value=inputs.start_column, min=1, step=1,
                            label='Start Column'
                        ).classes(BLUE)
                        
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
                            value=10, min=0, step=1, label='Start Column (pts)'
                        ).classes(BLUE)
                        values['minimum_real_value_mm'] = ui.number(
                            value=inputs.minimum_real_value_mm,
                            min=0,
                            step=0.001,
                            label='Min Real Value (mm)'
                        ).classes(BLUE)
                        values['minimum_real_value_mm'].tooltip(
                            'Optional: Filter out grid values below this threshold'
                        )


            # COL 2: CHART and TABLE (rest remains same)
            # with ui.column().classes('w-[620px] grow max-w-full gap-3'):
            chart_column = ui.column().classes('flex-1 min-w-0 gap-3')
            with chart_column:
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
                
                


                with ui.row().classes('w-full gap-4 items-start flex-nowrap'):
    
                    # LEFT: Cleanliness Card
                    with ui.column():
                        cleanliness_container = ui.element('div').classes('w-full')
                        screen_state['cleanliness_card'] = CleanlinessCard(
                            cleanliness_container,
                            on_view_change=on_cleanliness_view_change
                        )

                    # LEFT: Minimum Remaining Life Table
                    with ui.card().classes(''):
                        ui.label('Minimum Remaining Life Table').classes('card-title mb-3')
                        
                        columns = [
                            {
                                'name': 'mode', 
                                'label': 'Analysis Type', 
                                'field': 'mode', 
                                'align': 'left',
                                'sortable': True
                            },
                            {
                                'name': 'rl', 
                                'label': 'Remaining Life (years)', 
                                'field': 'rl', 
                                'align': 'center',
                                'sortable': True
                            },
                            {
                                'name': 'pos', 
                                'label': 'Position (mm)', 
                                'field': 'pos', 
                                'align': 'center',
                                'sortable': True
                            },
                        ]
                        
                        tbl = ui.table(
                            columns=columns,
                            rows=[],
                            row_key='mode'
                        ).classes('').style('min-width: 300px; min-height: 180px')
                        
                        # Style the table
                        tbl.props('flat dense')
                        
                        # Add color coding for remaining life values
                        tbl.add_slot('body-cell-rl', '''
                            <q-td :props="props">
                                <div class="text-center">
                                    <span v-if="props.value !== null && props.value !== undefined" 
                                        :class="{
                                            'text-red-600 font-bold': props.value < 20,
                                            'text-amber-600 font-semibold': props.value >= 20 && props.value < 50,
                                            'text-green-600': props.value >= 50
                                        }">
                                        {{ typeof props.value === 'number' ? props.value.toFixed(1) : props.value }}
                                    </span>
                                    <span v-else class="text-gray-400">-</span>
                                </div>
                            </q-td>
                        ''')
                        
                        # Style position column
                        tbl.add_slot('body-cell-pos', '''
                            <q-td :props="props">
                                <div class="text-center font-mono text-sm">
                                    <span v-if="props.value !== null && props.value !== undefined">
                                        {{ typeof props.value === 'number' ? props.value.toFixed(1) : props.value }}
                                    </span>
                                    <span v-else class="text-gray-400">-</span>
                                </div>
                            </q-td>
                        ''')
                        
                        # Style the mode column with colored badges
                        tbl.add_slot('body-cell-mode', '''
                            <q-td :props="props">
                                <q-badge 
                                    :color="props.value === 'Collapse' ? 'blue' :
                                            props.value === 'Burst' ? 'red' :
                                            props.value === 'CF Bottom' ? 'green' :
                                            props.value === 'CF Top' ? 'amber' : 'grey'"
                                    class="px-2 py-1">
                                    {{ props.value }}
                                </q-badge>
                            </q-td>
                        ''')
                        
                        _lml_tbl_ref['tbl'] = tbl

                # Side-by-side: Min RL Table + Cleanliness Card
                



    # ---------- helpers (visibility & derived fields) ----------
    def on_mode_change(e):
        """Handle mode switch changes."""
        is_global = mode_switch.value
        # Sync start column values between modes
        if is_global and 'start_column' in values and 'global_start_col_points' in values:
            # Switching to global - copy local start_column to global_start_col_points
            values['global_start_col_points'].value = values['start_column'].value
        elif not is_global and 'global_start_col_points' in values and 'start_column' in values:
            # Switching to local - copy global_start_col_points to start_column
            values['start_column'].value = values['global_start_col_points'].value
            
        # Toggle card visibility
        _toggle_window_cards()
        # Mark form as dirty
        mark_dirty()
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
                # return
                if screen_state['last_analysis_id'] is not None:
                    # Get window storage service
                    window_storage = ctx.analysis_service.window_storage
                    
                    # Load this specific window type (20-30ms)
                    windows = window_storage.load_windows(
                        screen_state['last_analysis_id'], 
                        analysis_type
                    )
                    
                    # Store in memory for this session
                    window_results_storage[analysis_type] = windows
            
            windows = window_results_storage[analysis_type]
            if window_idx >= len(windows):
                return
            
            window = windows[window_idx]
            _display_window_details(analysis_type, window)
            
        except Exception as e:
            print(f"ERROR in click handler: {e}")
            import traceback
            traceback.print_exc()


    def _display_window_details(analysis_type: str, window: dict):
        """Universal window details display with elegant design."""
        try:
            refs = analysis_ui_refs[analysis_type]
            if 'window_container' not in refs:
                return
                
            container = refs['window_container']
            container.clear()
            
            with container:
                # Header with window number, position, and CLOSE BUTTON
                with ui.row().classes('items-center justify-between mb-4 w-full'):
                    # Left side: Window info
                    with ui.row().classes('items-center gap-4'):
                        # Window number in colored box
                        window_num = window.get("window_num", "?")
                        with ui.element('div').classes('bg-blue-500 text-white px-3 py-1 rounded-lg font-bold'):
                            ui.label(f'Window {window_num}')
                        
                        # Position with elegant formatting
                        position_mm = window.get("position_mm", 0)
                        ui.label(f'Position: {position_mm:.1f} mm').classes('text-lg font-medium text-gray-700')
                    
                    # Right side: Close button
                    def hide_details():
                        if 'window_details' in refs:
                            # refs['window_details'].style('display: none')
                            card = refs['window_details']
                            card.classes(remove='window-details-entering')
                            card.classes('window-details-hiding')
                            # Hide after animation completes
                            ui.timer(0.3, lambda: card.style('display: none'), once=True)
                    
                    ui.button(icon='close', on_click=hide_details).props('flat round dense').classes('text-gray-500 hover:text-gray-700')
                
                # Create tabs (rest stays the same)
                with ui.tabs().classes('w-full') as window_tabs:
                    grid_tab = ui.tab('Grid', icon='dashboard')
                    tables_tab = ui.tab('Tables', icon='table_rows')
                
                with ui.tab_panels(window_tabs, value=grid_tab).classes('w-full'):
                    
                    # Grid tab - metrics and grid side by side, centered with adjustable gap
                    with ui.tab_panel(grid_tab):
                        with ui.row().classes('w-full justify-center'):
                            # Adjust gap-12 to change distance between columns (gap-4, gap-8, gap-12, gap-16, etc.)
                            with ui.row().classes('gap-12').style('max-width: 1400px; width: 100%;'):
                                # Left: Metrics (fixed width for square cards)
                                with ui.column().style('width: 350px;'):
                                    metrics = _get_analysis_metrics(analysis_type, window)
                                    with ui.grid(columns=2).classes('gap-3'):
                                        for label, value, unit in metrics:
                                            _create_square_metric_card(label, value, unit)
                                
                                # Right: Grid (flexible width)
                                with ui.column().classes('flex-1'):
                                    create_grid_visualization(window)
                    
                    # Tables tab
                    with ui.tab_panel(tables_tab):
                        _add_formatted_tables(analysis_type, window)
            
            # Show the window details card
            if 'window_details' in refs:
                # refs['window_details'].style('display: block')
                card = refs['window_details']
                card.classes(remove='window-details-hiding')
                card.style('display: block')
                card.classes('window-details-card window-details-entering')
                ui.timer(0.4, lambda: card.classes(remove='window-details-entering'), once=True)
                
        except Exception as e:
            print(f"ERROR in display_window_details: {e}")
            import traceback
            traceback.print_exc()
            
    def _create_square_metric_card(label: str, value: str, unit: str):
        """Create a square metric card."""
        with ui.card().classes('p-3').style('width: 120px; height: 120px; display: flex; flex-direction: column; justify-content: center; align-items: center;'):
            ui.label(label).classes('text-sm text-gray-600 text-center').style('margin: 0 0 -6px 0;')
            ui.label(value).classes('text-base font-bold text-center').style('margin:0 0 -6px 0;')
            ui.label(unit).classes('text-sm text-gray-500 text-center').style('margin: 0 0 0 0;')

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

            if window.get('sensitivity'):
                sens = window['sensitivity']
                # Check if it's a dataclass with iterations
                if isinstance(sens, dict):
                    # From Parquet - check if iterations key exists and has data
                    if 'iterations' in sens and sens['iterations']:
                        tables_to_show.append(('Sensitivity Analysis', 'sensitivity_iterations'))
                elif hasattr(sens, 'iterations'):
                    # From fresh calc - check if iterations attribute exists and has data
                    if sens.iterations:
                        tables_to_show.append(('Sensitivity Analysis', 'sensitivity_iterations'))
        
        with ui.row().classes('w-full justify-center'):
            with ui.column().classes('gap-4').style('max-width: 1200px; width: 100%;'):
                for title, key in tables_to_show:
                    if key == 'sensitivity_iterations':
                        # Special handling for sensitivity iterations
                        sens = window.get('sensitivity')
                        if sens:
                            # Get iterations from either dict or dataclass
                            if isinstance(sens, dict):
                                data = sens.get('iterations', [])
                            else:
                                data = sens.iterations if hasattr(sens, 'iterations') else []
                            
                            if data:
                                with ui.expansion(title, icon='table_chart').classes('w-full'):
                                    _create_sensitivity_iterations_table(data)
                    else:
                        data = window.get(key, [])
                        if data:
                            with ui.expansion(title, icon='table_chart').classes('w-full'):
                                _create_auto_width_table(data, format_number)

    def _create_sensitivity_iterations_table(iterations: list):
        """Create a special table for sensitivity iterations grouped by iteration number."""
        if not iterations:
            return
        
        # Group iterations by iteration number
        from collections import defaultdict
        grouped = defaultdict(list)
        for item in iterations:
            # Handle both dataclass and dict formats
            if isinstance(item, dict):
                grouped[item['iteration']].append(item)
            elif hasattr(item, 'iteration'):
                grouped[item.iteration].append(item)
        
        # Create container with scroll
        with ui.row().classes('w-full justify-center'):
            with ui.element('div').classes('overflow-auto inline-block').style('max-height: 600px'):
                # Create a summary table first
                with ui.element('div').classes('mb-4'):
                    ui.label('Iteration Summary').classes('font-semibold mb-2')
                    with ui.element('table').classes('table-auto mb-4'):
                        with ui.element('thead'):
                            with ui.element('tr').classes('border-b bg-gray-50'):
                                with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
                                    ui.label('Iteration')
                                with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
                                    ui.label('Loss (mm)')
                                with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
                                    ui.label('Remaining Life')
                                with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
                                    ui.label('Max Stress (MPa)')
                                with ui.element('th').classes('px-3 py-2 text-left text-sm font-medium'):
                                    ui.label('Final SF')
                        
                        with ui.element('tbody'):
                            for iter_num in sorted(grouped.keys()):
                                iter_data = grouped[iter_num]
                                if iter_data:
                                    first = iter_data[0]
                                    last = iter_data[-1]
                                    
                                    # Extract values handling both formats
                                    if isinstance(first, dict):
                                        loss_mm = first['loss_mm']
                                        remaining_life = first['remaining_life']
                                        max_stress = max((d['maximum_stress'] for d in iter_data), default=0)
                                        final_sf = last['safety_factor']
                                    else:
                                        loss_mm = first.loss_mm
                                        remaining_life = first.remaining_life
                                        max_stress = max((d.maximum_stress for d in iter_data), default=0)
                                        final_sf = last.safety_factor
                                    
                                    with ui.element('tr').classes('border-b hover:bg-gray-50'):
                                        with ui.element('td').classes('px-3 py-2 text-sm'):
                                            ui.label(str(iter_num + 1))
                                        with ui.element('td').classes('px-3 py-2 text-sm'):
                                            ui.label(f"{loss_mm:.6f}")
                                        with ui.element('td').classes('px-3 py-2 text-sm font-semibold'):
                                            ui.label(f"{remaining_life:.0f}")
                                        with ui.element('td').classes('px-3 py-2 text-sm'):
                                            ui.label(f"{max_stress:.1f}")
                                        with ui.element('td').classes('px-3 py-2 text-sm'):
                                            ui.label(f"{final_sf:.3f}")
                
                # Detailed year-by-year data (collapsible for each iteration)
                ui.label('Detailed Year-by-Year Results').classes('font-semibold mb-2')
                for iter_num in sorted(grouped.keys()):
                    iter_data = grouped[iter_num]
                    if iter_data:
                        # Get loss_mm handling both formats
                        first = iter_data[0]
                        if isinstance(first, dict):
                            loss_mm = first['loss_mm']
                        else:
                            loss_mm = first.loss_mm
                        
                        with ui.expansion(f'Iteration {iter_num + 1} (Loss: {loss_mm:.3f} mm)', 
                                        value=(iter_num < 3)).classes('w-full mb-2'):
                            _create_iteration_detail_table(iter_data)

    def _create_iteration_detail_table(iter_data: list):
        """Create detailed table for a single iteration."""
        with ui.element('table').classes('table-auto'):
            with ui.element('thead'):
                with ui.element('tr').classes('border-b bg-gray-50 text-xs'):
                    headers = ['Year', 'FCAml', 'tc', 'Din_corr', 'Df', 'Groove Length', 
                            'Rt', 'Ai', 'Aio', 'Lambda', 'Max Stress', 'SF']
                    for header in headers:
                        with ui.element('th').classes('px-2 py-1 text-left font-medium'):
                            ui.label(header)
            
            with ui.element('tbody'):
                for row in iter_data:
                    # Extract values handling both formats
                    if isinstance(row, dict):
                        values = [
                            str(row['year']),
                            f"{row['fca_ml']:.3f}",
                            f"{row['tc']:.3f}",
                            f"{row['din_corr']:.3f}",
                            f"{row['df']:.3f}",
                            f"{row['c_groove_length']:.3f}",
                            f"{row['rt']:.3f}",
                            f"{row['ai']:.3f}",
                            f"{row['aio']:.3f}",
                            f"{row['lamda_i']:.3f}",
                            f"{row['maximum_stress']:.1f}",
                            f"{row['safety_factor']:.3f}"
                        ]
                    else:
                        values = [
                            str(row.year),
                            f"{row.fca_ml:.3f}",
                            f"{row.tc:.3f}",
                            f"{row.din_corr:.3f}",
                            f"{row.df:.3f}",
                            f"{row.c_groove_length:.3f}",
                            f"{row.rt:.3f}",
                            f"{row.ai:.3f}",
                            f"{row.aio:.3f}",
                            f"{row.lamda_i:.3f}",
                            f"{row.maximum_stress:.1f}",
                            f"{row.safety_factor:.3f}"
                        ]
                    
                    with ui.element('tr').classes('border-b hover:bg-gray-50 text-xs'):
                        for value in values:
                            with ui.element('td').classes('px-2 py-1'):
                                ui.label(value)
                                
                        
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
                    
                    # Body - NO LIMIT on rows
                    with ui.element('tbody'):
                        for row in data:
                            with ui.element('tr').classes('border-b hover:bg-gray-50'):
                                for header in headers:
                                    val = row.get(header, '')
                                    # Format numbers
                                    if isinstance(val, (int, float)):
                                        val = format_func(val)
                                    with ui.element('td').classes('px-3 py-2 text-sm'):
                                        ui.label(str(val))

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
                ('Allowable Ext Pressure', f'{window.get("allowable_collapse_psi", 0):.1f}', 'psi')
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


    # def _create_metric_card(label: str, value: str, unit: str):
    #     """Create a metric display card."""
    #     with ui.card().classes('p-3'):
    #         ui.label(label).classes('text-xs text-gray-500')
    #         with ui.row().classes('items-baseline gap-1'):
    #             ui.label(value).classes('text-lg font-semibold')
    #             if unit:
    #                 ui.label(unit).classes('text-sm text-gray-500')

    # def _toggle_window_cards():
    #     is_global = mode_switch.value
    #     local_card.visible = not is_global
    #     global_card.visible = is_global
    def _toggle_window_cards():
        """Toggle visibility of Local/Global option cards based on mode."""
        is_global = mode_switch.value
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

    def on_manual_pipe_type_change(pipe_type):
        """Handle manual pipe type changes (not from preset)."""
        # Update the preset state to reflect manual change
        preset_state['selected_pipe_type'] = pipe_type
        # Don't auto-populate, just mark dirty
        mark_dirty()


    # def _restore_results(results):
    #     """Restore calculation results to UI."""
    #     if results:
    #         push_results(results)
    #         _update_lml_table_and_chart(results)
            
    #         run_analyses = preserved_run_analyses or {
    #             'collapse': True,
    #             'burst': True, 
    #             'cf_bottom': True,
    #             'cf_top': True
    #         }
            
    #         _last_run_analyses['analyses'] = run_analyses
    #         # Show tabs
    #         tabs_container.visible = True
    #         tab_refs['overview'].visible = True
    #         tab_refs['collapse'].visible = run_analyses.get('collapse', False)
    #         tab_refs['burst'].visible = run_analyses.get('burst', False)
    #         tab_refs['cf_bottom'].visible = run_analyses.get('cf_bottom', False)
    #         tab_refs['cf_top'].visible = run_analyses.get('cf_top', False)

    #         if 'analysis_id' in results:
    #             # Use the analysis_id from current results (this is the RIGHT one)
    #             screen_state['last_analysis_id'] = results['analysis_id']
    #             print(f"DEBUG: Using analysis_id from results: {screen_state['last_analysis_id']}")
    #         elif is_from_batch and batch_info and batch_info.get('last_analysis_id'):
    #             # Fallback to batch_info (might be outdated)
    #             screen_state['last_analysis_id'] = batch_info['last_analysis_id']
    #             print(f"DEBUG: WARNING - Using analysis_id from batch_info (might be outdated): {screen_state['last_analysis_id']}")
            
    #         if 'windows' not in results and screen_state['last_analysis_id'] is not None:
    #             # Only load windows that should exist
    #             window_storage = ctx.analysis_service.window_storage
                
    #             for analysis_type in ['collapse', 'burst', 'cf_bottom', 'cf_top']:
    #                 # Only load if this analysis was actually run
    #                 if preserved_run_analyses.get(analysis_type, False):
    #                     windows = window_storage.load_windows(screen_state['last_analysis_id'], analysis_type)
    #                     if windows:
    #                         window_results_storage[analysis_type] = windows
    #                         print(f"Loaded {len(windows)} windows for {analysis_type}")
    #                 else:
    #                     print(f"Skipping {analysis_type} - not run in this analysis")
            

    #         _update_individual_charts(results)

    def _restore_results(results):
        """Restore calculation results to UI."""
        if results:
            push_results(results)
            _update_lml_table_and_chart(results)
            
            run_analyses = preserved_run_analyses or {
                'collapse': True,
                'burst': True, 
                'cf_bottom': True,
                'cf_top': True
            }
            
            _last_run_analyses['analyses'] = run_analyses
            tabs_container.visible = True
            tab_refs['overview'].visible = True
            tab_refs['collapse'].visible = run_analyses.get('collapse', False)
            tab_refs['burst'].visible = run_analyses.get('burst', False)
            tab_refs['cf_bottom'].visible = run_analyses.get('cf_bottom', False)
            tab_refs['cf_top'].visible = run_analyses.get('cf_top', False)

            if 'analysis_id' in results:
                screen_state['last_analysis_id'] = results['analysis_id']
            elif is_from_batch and batch_info and batch_info.get('last_analysis_id'):
                screen_state['last_analysis_id'] = batch_info['last_analysis_id']

            # Defer window loading so page renders first
            if screen_state['last_analysis_id'] is not None:
                ui.timer(0.1, lambda: asyncio.create_task(_load_windows_async(results)), once=True)

    async def _load_windows_async(results):
        """Load windows in background after page is visible."""
        if 'windows' in results or screen_state['last_analysis_id'] is None:
            return

        window_storage = ctx.analysis_service.window_storage

        def load_all():
            loaded = {}
            for analysis_type in ['collapse', 'burst', 'cf_bottom', 'cf_top']:
                if preserved_run_analyses.get(analysis_type, False):
                    windows = window_storage.load_windows(
                        screen_state['last_analysis_id'], analysis_type
                    )
                    if windows:
                        loaded[analysis_type] = windows
                        print(f"Loaded {len(windows)} windows for {analysis_type}")
            return loaded

        loaded = await asyncio.to_thread(load_all)

        for analysis_type, windows in loaded.items():
            window_results_storage[analysis_type] = windows

        _update_individual_charts(results)

            
    # Helper functions for batch navigation
    def navigate_to_batch_item(ctx, batch_session_id, item_id):
        """Navigate to a batch item."""
        session_id = ctx.batch_service.open_batch_item_in_session(batch_session_id, item_id)
        ui.navigate.to(f'/corrosion/lml/session/{session_id}/calc')

    def save_session(ctx, session_id):
        """Save current session state."""
        # Just notify - batch update happens in on_calculate_async
        ui.notify('Session saved', type='positive')

    
    def sync_to_batch_if_needed():
        """Sync current state to batch item if this session is from a batch."""
        if not is_from_batch or not batch_info:
            return
        
        # Gather current inputs
        current_inputs = {k: w.value for k, w in values.items()}
        current_inputs.update(hidden_values)
        
        # Update item's inputs directly
        ctx.batch_service.update_item_inputs(
            batch_info['batch_session_id'],
            session['source_batch_item_id'],
            current_inputs
        )
        
     

    def _update_lml_table_and_chart(out: Dict[str, float]) -> None:

        run_analyses = {
            'collapse': out.get('min_rl_collapse_years') is not None,
            'burst': out.get('min_rl_burst_years') is not None,
            'cf_bottom': out.get('min_rl_cf_bottom_years') is not None,
            'cf_top': out.get('min_rl_cf_top_years') is not None
        }
        
        # Update table
        tbl = _lml_tbl_ref['tbl']
        if tbl:
            mode = (out.get('mode') or out.get('analysis_mode') or '').lower()
            # if mode == 'global' and isinstance(out.get('windows'), dict):
            if mode == 'global':
                rows = []
                # Add Collapse row
                if run_analyses.get('collapse', False):
                    rows.append({
                        'mode': 'Collapse',
                        'rl': out.get('min_rl_collapse_years'),
                        'pos': out.get('min_rl_collapse_pos_mm')
                    })
                
                # Add Burst row
                if run_analyses.get('burst', False):
                    rows.append({
                        'mode': 'Burst',
                        'rl': out.get('min_rl_burst_years'),
                        'pos': out.get('min_rl_burst_pos_mm')
                    })
                
                # Add CF Bottom row
                if run_analyses.get('cf_bottom', False):
                    rows.append({
                        'mode': 'CF Bottom',
                        'rl': out.get('min_rl_cf_bottom_years'),
                        'pos': out.get('min_rl_cf_bottom_pos_mm')
                    })
                
                # Add CF Top row
                if run_analyses.get('cf_top', False):
                    rows.append({
                        'mode': 'CF Top',
                        'rl': out.get('min_rl_cf_top_years'),
                        'pos': out.get('min_rl_cf_top_pos_mm')
                    })

                if run_analyses.get('cf_bottom', False) and out.get('min_rl_cf_bottom_sens_years') is not None:
                    rows.append({
                        'mode': 'CF Bottom (Sens)',
                        'rl': out.get('min_rl_cf_bottom_sens_years'),
                        'pos': out.get('min_rl_cf_bottom_sens_pos_mm')
                    })
                
                if run_analyses.get('cf_top', False) and out.get('min_rl_cf_top_sens_years') is not None:
                    rows.append({
                        'mode': 'CF Top (Sens)',
                        'rl': out.get('min_rl_cf_top_sens_years'),
                        'pos': out.get('min_rl_cf_top_sens_pos_mm')
                    })

                

            else:  # Local mode
                rows = []
                
                # In local mode, still show all 4 analyses
                if run_analyses.get('collapse', False):
                    rows.append({
                        'mode': 'Collapse', 
                        'rl': out.get('ep_remaining_life_years'), 
                        'pos': None
                    })
                
                if run_analyses.get('burst', False):
                    rows.append({
                        'mode': 'Burst', 
                        'rl': out.get('ip_remaining_life_years'), 
                        'pos': None
                    })
                
                if run_analyses.get('cf_bottom', False):
                    rows.append({
                        'mode': 'CF Bottom',
                        'rl': out.get('cf_bottom_remaining_life_years') or out.get('cf_remaining_life_years'),
                        'pos': None
                    })
                
                if run_analyses.get('cf_top', False):
                    rows.append({
                        'mode': 'CF Top',
                        'rl': out.get('cf_top_remaining_life_years') or out.get('cf_remaining_life_years'),
                        'pos': None
                    })

            # Format the values
            for r in rows:
                if isinstance(r.get('rl'), (float, int)):
                    r['rl'] = round(float(r['rl']), 1)
                else:
                    r['rl'] = None  # Set to None if no value
                    
                if isinstance(r.get('pos'), (float, int)):
                    r['pos'] = round(float(r['pos']), 1)
                else:
                    r['pos'] = None  # Set to None if no value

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
    

    # Restore saved inputs if available
    if preserved_inputs:
        # FIRST: Set a flag to prevent auto-population during restoration
        # PopulateState.auto_populating = True
        screen_state['is_auto_populating'] = True

        # Restore all field values FIRST (before setting dropdowns)
        for field_name, ui_element in values.items():
            if field_name in preserved_inputs:
                saved_value = preserved_inputs[field_name]
                if saved_value is not None:
                    ui_element.value = saved_value
        
        if 'start_column' in preserved_inputs and 'global_start_col_points' in values:
            values['global_start_col_points'].value = preserved_inputs['start_column']

        # Restore mode
        if preserved_inputs.get('analysis_mode'):
            mode_switch.value = (preserved_inputs['analysis_mode'] == 'global')
        
        # Restore analysis toggles
        for key, toggle in analysis_toggles.items():
            if f'run_{key}' in preserved_inputs:
                toggle.value = preserved_inputs[f'run_{key}']
        if 'run_cf_sensitivity' in preserved_inputs:
            cf_sensitivity_checkbox.value = preserved_inputs['run_cf_sensitivity']
        
        # Restore configuration preset selections
        # Check MULTIPLE possible keys for the preset info
        model_to_restore = (preserved_inputs.get('config_base_model') or 
                        preserved_inputs.get('preset_model') or
                        preserved_inputs.get('riser_model'))
        pipe_to_restore = (preserved_inputs.get('config_base_pipe') or
                        preserved_inputs.get('preset_pipe_type') or
                        preserved_inputs.get('pipe_configuration'))
        joint_to_restore = (preserved_inputs.get('config_base_joint') or
                        preserved_inputs.get('preset_joint_type') or
                        preserved_inputs.get('joint_type'))
        
        if model_to_restore:
            preset_state['selected_model'] = model_to_restore
            preset_state['selected_pipe_type'] = pipe_to_restore
            preset_state['selected_joint_type'] = joint_to_restore
            
            # Set the model dropdown
            model_select.set_value(model_to_restore)
            
            if pipe_to_restore:
                # Show and populate pipe type selector
                # available_types = get_pipe_types(model_to_restore)
                available_types = ctx.preset_service.get_pipe_types(model_to_restore)
                pipe_type_select.set_options(available_types)
                pipe_type_select.set_value(pipe_to_restore)
                pipe_type_select.visible = True
                
                # Setup joint selector if needed
                # if requires_joint_selection(pipe_to_restore):
                if ctx.preset_service.requires_joint_selection(pipe_to_restore):
                    setup_joint_selector()
                    if joint_select_ref['widget'] and joint_to_restore:
                        joint_select_ref['widget'].set_value(joint_to_restore)
        
        # Re-enable after dropdowns are set
        screen_state['is_auto_populating'] = False
        
        # Show configuration status
        if preserved_inputs.get('config_display'):
            preset_status.set_text(f'OK Using: {preserved_inputs["config_display"]}')
        elif model_to_restore and pipe_to_restore:
            # Build display if not provided
            display = f"{model_to_restore} - {pipe_to_restore}"
            if joint_to_restore and pipe_to_restore == 'Main Tube':
                display += f" ({joint_to_restore})"
            preset_status.set_text(f'OK Using: {display}')
        
        initial_inputs_snapshot = preserved_inputs.copy()
        inputs_calculated = bool(preserved_results and not grid_changed)


    # Restore results if available and grid hasn't changed
    # if preserved_results and not grid_changed:
    #     _restore_results(preserved_results)
    #     inputs_calculated = True  # We have valid results
    # else:
    #     inputs_calculated = False  # Need recalculation

    if preserved_results:
        _restore_results(preserved_results)
        inputs_calculated = not grid_changed  # True if grid unchanged, False if stale
    else:
        inputs_calculated = False
    
    screen_state['is_auto_populating'] = False
    screen_state['last_saved_values'] = {k: w.value for k, w in values.items()}
    screen_state['is_dirty'] = False
    ui.run_javascript('window.markClean && window.markClean();')

    ui.run_javascript("""
        let isDirty = false;
        
        window.markDirty = function() { 
            isDirty = true; 
        };
        
        window.markClean = function() { 
            isDirty = false;
        };
        
        // Warn on close if dirty
        window.addEventListener('beforeunload', function(e) {
            if (isDirty) {
                e.preventDefault();
                e.returnValue = 'You have unsaved changes. Are you sure?';
                return e.returnValue;
            }
        });
    """)
    
    # Attach handlers
    for w in values.values():
        w.on('change', mark_dirty)
        w.on('blur', _recompute_derived_inputs)

    mode_switch.on('update:model-value', on_mode_change)
    calc_btn.on('click', on_calculate_async)
    
    # Initial setup
    _toggle_window_cards()
    _recompute_derived_inputs()

    dataset_id = session['dataset_id']
    initial_stats = recalculate_cleanliness()
    if initial_stats and screen_state['cleanliness_card']:
        screen_state['cleanliness_card'].update(initial_stats)