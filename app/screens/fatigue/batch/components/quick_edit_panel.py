# # app/screens/fatigue/batch/components/quick_edit_panel.py
# """Quick edit panel for focused session."""

# from nicegui import ui
# from typing import TYPE_CHECKING

# if TYPE_CHECKING:
#     from ..state import FatigueBatchState
#     from ..handlers import FatigueBatchHandlers


# class QuickEditPanel:
#     """
#     Panel for quickly editing the focused session.
    
#     Shows session details and allows inline editing of key fields.
#     """
    
#     def __init__(self, state: 'FatigueBatchState', handlers: 'FatigueBatchHandlers'):
#         self.state = state
#         self.handlers = handlers
#         self._container = None
#         self._inputs = {}
#         self._build()
    
#     def _build(self):
#         self._container = ui.column().classes('w-full')
#         self._rebuild()
    
#     def _rebuild(self):
#         self._container.clear()
#         self._inputs.clear()
        
#         with self._container:
#             item = self.state.get_focused_session()
            
#             if not item:
#                 # No session focused
#                 with ui.column().classes('w-full items-center py-8'):
#                     ui.icon('touch_app', size='2rem', color='grey')
#                     ui.label('Click a row to edit').classes('text-gray-400')
#                 return
            
#             session = item.session
#             analysis = item.analysis
            
#             # ===============================================================
#             # HEADER
#             # ===============================================================
#             with ui.row().classes('w-full items-center justify-between mb-2'):
#                 ui.label(session.name).classes('font-bold text-lg truncate')
                
#                 # Status badge
#                 if analysis is None:
#                     ui.badge('Pending', color='grey').props('outline')
#                 elif item.needs_recalc:
#                     ui.badge('Stale', color='orange').props('outline')
#                 else:
#                     ui.badge('Complete', color='green').props('outline')
            
#             # Save status indicator
#             save_status = self.state.session_save_status.get(session.id, 'idle')
#             if save_status == 'saving':
#                 with ui.row().classes('items-center gap-1 mb-2'):
#                     ui.spinner(size='xs')
#                     ui.label('Saving...').classes('text-xs text-gray-400')
#             elif save_status == 'saved':
#                 with ui.row().classes('items-center gap-1 mb-2'):
#                     ui.icon('check', size='xs', color='positive')
#                     ui.label('Saved').classes('text-xs text-green-600')
            
#             ui.separator()
            
#             # ===============================================================
#             # CRACK PARAMETERS (main editable section)
#             # ===============================================================
#             ui.label('Crack Parameters').classes('text-xs font-bold text-gray-500 uppercase mt-2')
            
#             with ui.row().classes('w-full gap-2'):
#                 self._inputs['weld_type'] = ui.select(
#                     label='Weld Type',
#                     options={'B': 'Pipe-Pipe', 'A': 'Box', 'C': 'Pin'},
#                     value=session.weld_type
#                 ).classes('flex-grow').props('dense')
#                 self._inputs['weld_type'].on(
#                     'update:model-value',
#                     lambda e: self._on_change('weld_type', e.args)
#                 )
                
#                 self._inputs['zone'] = ui.select(
#                     label='Zone',
#                     options={'A': 'A', 'B': 'B', 'C': 'C', 'D': 'D', 'E': 'E'},
#                     value=session.zone
#                 ).classes('w-16').props('dense')
#                 self._inputs['zone'].on(
#                     'update:model-value',
#                     lambda e: self._on_change('zone', e.args)
#                 )
            
#             self._inputs['crack_location'] = ui.select(
#                 label='Crack Location',
#                 options={
#                     'EXT': 'External',
#                     'INT': 'Internal',
#                     'EMB': 'Embedded',
#                     'PLT': 'Plate',
#                     'EPL': 'Emb. Plate'
#                 },
#                 value=session.crack_location
#             ).classes('w-full').props('dense')
#             self._inputs['crack_location'].on(
#                 'update:model-value',
#                 lambda e: self._on_change('crack_location', e.args)
#             )
            
#             with ui.row().classes('w-full gap-2'):
#                 self._inputs['initial_a'] = ui.number(
#                     label='a (mm)',
#                     value=session.initial_a_mm,
#                     format='%.3f',
#                     step=0.1
#                 ).classes('flex-grow').props('dense')
#                 self._inputs['initial_a'].on(
#                     'update:model-value',
#                     lambda e: self._on_change('initial_a_mm', e.args)
#                 )
                
#                 self._inputs['initial_2c'] = ui.number(
#                     label='2c (mm)',
#                     value=session.initial_2c_mm,
#                     format='%.3f',
#                     step=0.1
#                 ).classes('flex-grow').props('dense')
#                 self._inputs['initial_2c'].on(
#                     'update:model-value',
#                     lambda e: self._on_change('initial_2c_mm', e.args)
#                 )
            
#             # Embedment (for embedded cracks)
#             if session.crack_location in ('EMB', 'EPL'):
#                 self._inputs['embedment'] = ui.number(
#                     label='Embedment p (mm)',
#                     value=session.embedment_p_mm,
#                     format='%.3f',
#                     step=0.1
#                 ).classes('w-full').props('dense')
#                 self._inputs['embedment'].on(
#                     'update:model-value',
#                     lambda e: self._on_change('embedment_p_mm', e.args)
#                 )
            
#             ui.separator()
            
#             # ===============================================================
#             # RESULTS (if available)
#             # ===============================================================
#             if analysis:
#                 ui.label('Results').classes('text-xs font-bold text-gray-500 uppercase mt-2')
                
#                 # Life with color coding
#                 life = analysis.remaining_life_years
#                 life_color = 'text-red-600' if life < 10 else 'text-orange-600' if life < 25 else 'text-green-600'
                
#                 with ui.row().classes('w-full items-baseline gap-1'):
#                     ui.label(f'{life:.1f}').classes(f'text-2xl font-bold {life_color}')
#                     ui.label('years').classes('text-gray-500')
                
#                 # Failure mode
#                 with ui.row().classes('w-full gap-4 mt-2'):
#                     with ui.column().classes('gap-0'):
#                         ui.label('Failure Mode').classes('text-xs text-gray-400')
#                         ui.label(analysis.failure_mode).classes('font-mono')
                    
#                     with ui.column().classes('gap-0'):
#                         ui.label('Cycles').classes('text-xs text-gray-400')
#                         ui.label(f'{analysis.cycles_to_failure:,}').classes('font-mono')
                
#                 # Final crack size
#                 with ui.row().classes('w-full gap-4 mt-2'):
#                     with ui.column().classes('gap-0'):
#                         ui.label('Final a').classes('text-xs text-gray-400')
#                         ui.label(f'{analysis.final_a_mm:.2f} mm').classes('font-mono')
                    
#                     with ui.column().classes('gap-0'):
#                         ui.label('Final 2c').classes('text-xs text-gray-400')
#                         ui.label(f'{analysis.final_2c_mm:.2f} mm').classes('font-mono')
                
#                 # FAD position
#                 with ui.row().classes('w-full gap-4 mt-2'):
#                     with ui.column().classes('gap-0'):
#                         ui.label('Kr').classes('text-xs text-gray-400')
#                         ui.label(f'{analysis.final_Kr:.3f}').classes('font-mono')
                    
#                     with ui.column().classes('gap-0'):
#                         ui.label('Lr').classes('text-xs text-gray-400')
#                         ui.label(f'{analysis.final_Lr:.3f}').classes('font-mono')
                    
#                     with ui.column().classes('gap-0'):
#                         ui.label('a/WT').classes('text-xs text-gray-400')
#                         ui.label(f'{analysis.a_over_B:.1%}').classes('font-mono')
                
#                 if item.needs_recalc:
#                     ui.label('! Results may be outdated').classes(
#                         'text-xs text-orange-600 mt-2'
#                     )
            
#             ui.separator()
            
#             # ===============================================================
#             # ACTIONS
#             # ===============================================================
#             with ui.row().classes('w-full justify-between mt-2'):
#                 ui.button('Run', icon='play_arrow',
#                          on_click=lambda: self._run_session(session.id)
#                 ).props('flat dense color=primary')
                
#                 ui.button('Open Details', icon='open_in_new',
#                          on_click=lambda: self.handlers.on_open_session_detail(session.id)
#                 ).props('flat dense')
    
#     def _on_change(self, field: str, value):
#         """Handle field change."""
#         if isinstance(value, (list, tuple)):
#             value = value[0] if value else None
        
#         item = self.state.get_focused_session()
#         if item:
#             self.handlers.on_session_field_change(item.session.id, field, value)
    
#     def _run_session(self, session_id: str):
#         """Run single session."""
#         import asyncio
#         asyncio.create_task(self.handlers.on_run_single(session_id))
    
#     def refresh(self):
#         """Refresh panel."""
#         self._rebuild()






# # app/screens/fatigue/batch/components/quick_edit_panel.py
# """Quick edit panel for focused session or bulk editing selected sessions."""

# from nicegui import ui
# from typing import TYPE_CHECKING

# if TYPE_CHECKING:
#     from ..state import FatigueBatchState
#     from ..handlers import FatigueBatchHandlers


# class QuickEditPanel:
#     """
#     Panel for quickly editing sessions.
    
#     Modes:
#     - No selection: "Click a row to edit"
#     - 1 session: Show session details with edit fields
#     - 2+ sessions: Show bulk edit panel for shared settings
#     """
    
#     def __init__(self, state: 'FatigueBatchState', handlers: 'FatigueBatchHandlers'):
#         self.state = state
#         self.handlers = handlers
#         self._container = None
#         self._inputs = {}
#         self._build()
    
#     def _build(self):
#         self._container = ui.column().classes('w-full')
#         self._rebuild()
    
#     def _rebuild(self):
#         self._container.clear()
#         self._inputs.clear()
        
#         with self._container:
#             selected_count = len(self.state.selected_session_ids)
            
#             if selected_count > 1:
#                 # BULK EDIT MODE - multiple selected
#                 self._build_bulk_edit_panel(selected_count)
#             elif selected_count == 1 or self.state.focused_session_id:
#                 # SINGLE EDIT MODE
#                 self._build_single_edit_panel()
#             else:
#                 # NO SELECTION
#                 self._build_empty_state()
    
#     def _build_empty_state(self):
#         """Show empty state when nothing selected."""
#         with ui.column().classes('w-full items-center py-8'):
#             ui.icon('touch_app', size='2rem', color='grey')
#             ui.label('Click a row to edit').classes('text-gray-400')
#             ui.label('or select multiple for bulk edit').classes('text-xs text-gray-400')
    
#     def _build_bulk_edit_panel(self, count: int):
#         """Build bulk edit panel for multiple selected sessions."""
        
#         # Header
#         with ui.row().classes('w-full items-center justify-between mb-3'):
#             with ui.row().classes('items-center gap-2'):
#                 ui.icon('edit_note', color='primary')
#                 ui.label('Bulk Edit').classes('font-bold text-lg')
#             ui.badge(f'{count} selected', color='primary')
        
#         ui.label('Changes apply to all selected sessions').classes('text-xs text-gray-500 mb-3')
        
#         ui.separator()
        
#         # ===============================================================
#         # APPLY PRESET
#         # ===============================================================
#         presets = self.handlers.get_presets()
#         if presets:
#             with ui.row().classes('w-full items-end gap-2 mb-2'):
#                 preset_options = {p['id']: p['name'] for p in presets}
#                 preset_select = ui.select(
#                     label='Apply Preset',
#                     options=preset_options
#                 ).classes('flex-grow').props('dense')
                
#                 ui.button('Apply', icon='check',
#                          on_click=lambda: self._apply_preset_to_selected(preset_select.value)
#                 ).props('flat dense color=primary')
        
#         ui.separator()

#         # ===============================================================
#         # GEOMETRY (shared)
#         # ===============================================================
#         ui.label('Geometry').classes('text-xs font-bold text-gray-500 uppercase mt-3')
        
#         with ui.row().classes('w-full gap-2'):
#             self._inputs['outer_diameter_mm'] = ui.number(
#                 label='OD (mm)',
#                 value=self.state.shared_defaults.get('outer_diameter_mm', 323.85),
#                 format='%.2f'
#             ).classes('flex-grow').props('dense')
            
#             self._inputs['wall_thickness_mm'] = ui.number(
#                 label='WT (mm)',
#                 value=self.state.shared_defaults.get('wall_thickness_mm', 31.75),
#                 format='%.2f'
#             ).classes('flex-grow').props('dense')
        
#         ui.separator()
        
#         # ===============================================================
#         # CRACK PARAMETERS (can bulk edit)
#         # ===============================================================
#         ui.label('Crack Parameters').classes('text-xs font-bold text-gray-500 uppercase mt-2')
        
#         with ui.row().classes('w-full gap-2'):
#             self._inputs['weld_type'] = ui.select(
#                 label='Weld Type',
#                 options={'': '(keep)', 'B': 'Pipe-Pipe', 'A': 'Box', 'C': 'Pin'},
#                 value=''
#             ).classes('flex-grow').props('dense')
            
#             self._inputs['zone'] = ui.select(
#                 label='Zone',
#                 options={'': '(keep)', 'A': 'A', 'B': 'B', 'C': 'C', 'D': 'D', 'E': 'E'},
#                 value=''
#             ).classes('w-20').props('dense')
        
#         self._inputs['crack_location'] = ui.select(
#             label='Crack Location',
#             options={
#                 '': '(keep)',
#                 'EXT': 'External',
#                 'INT': 'Internal',
#                 'EMB': 'Embedded',
#             },
#             value=''
#         ).classes('w-full').props('dense')
        
#         with ui.row().classes('w-full gap-2'):
#             self._inputs['initial_a_mm'] = ui.number(
#                 label='a (mm)',
#                 value=None,
#                 format='%.3f',
#                 step=0.1
#             ).classes('flex-grow').props('dense clearable')
            
#             self._inputs['initial_2c_mm'] = ui.number(
#                 label='2c (mm)',
#                 value=None,
#                 format='%.3f',
#                 step=0.1
#             ).classes('flex-grow').props('dense clearable')
        
#         ui.separator()
        
#         # # ===============================================================
#         # # ENVIRONMENT (shared)
#         # # ===============================================================
#         # ui.label('Environment').classes('text-xs font-bold text-gray-500 uppercase mt-2')
        
#         # with ui.row().classes('w-full gap-2'):
#         #     self._inputs['environment'] = ui.select(
#         #         label='Environment',
#         #         options={'AIR': 'Air', 'MARINE': 'Marine'},
#         #         value=self.state.shared_defaults.get('environment', 'MARINE')
#         #     ).classes('flex-grow').props('dense')
            
#         #     self._inputs['cathodic_protection'] = ui.select(
#         #         label='CP',
#         #         options={'FREE': 'Free', '-850': '-850mV', '-1100': '-1100mV'},
#         #         value=self.state.shared_defaults.get('cathodic_protection', '-850')
#         #     ).classes('flex-grow').props('dense')
        
#         # ui.separator()
        
#         # # ===============================================================
#         # # ANALYSIS (shared)
#         # # ===============================================================
#         # ui.label('Analysis').classes('text-xs font-bold text-gray-500 uppercase mt-2')
        
#         # with ui.row().classes('w-full gap-2'):
#         #     self._inputs['max_years'] = ui.number(
#         #         label='Max Years',
#         #         value=self.state.shared_defaults.get('max_years', 60),
#         #         min=1, max=200
#         #     ).classes('flex-grow').props('dense')
        

#         # ===============================================================
#         # ENVIRONMENT (collapsible)
#         # ===============================================================
#         with ui.expansion('Environment', icon='water_drop', value=False).classes('w-full'):
#             with ui.column().classes('w-full gap-2 p-1'):
#                 with ui.row().classes('w-full gap-2'):
#                     self._inputs['environment'] = ui.select(
#                         label='Environment',
#                         options={'AIR': 'Air', 'MARINE': 'Marine'},
#                         value=self.state.shared_defaults.get('environment', 'MARINE')
#                     ).classes('flex-grow').props('dense')
                    
#                     self._inputs['cathodic_protection'] = ui.select(
#                         label='CP Level',
#                         options={'FREE': 'Free Corrosion', '-850': '-850mV', '-1100': '-1100mV'},
#                         value=self.state.shared_defaults.get('cathodic_protection', '-850')
#                     ).classes('flex-grow').props('dense')
                
#                 self._inputs['water_depth_ft'] = ui.number(
#                     label='Water Depth (ft)',
#                     value=self.state.shared_defaults.get('water_depth_ft', 5000),
#                     min=0, step=100
#                 ).classes('w-full').props('dense')
        
#         # ===============================================================
#         # ANALYSIS (collapsible)
#         # ===============================================================
#         with ui.expansion('Analysis', icon='settings', value=False).classes('w-full'):
#             with ui.column().classes('w-full gap-2 p-1'):
#                 self._inputs['max_years'] = ui.number(
#                     label='Maximum Years',
#                     value=self.state.shared_defaults.get('max_years', 60),
#                     min=1, max=200
#                 ).classes('w-full').props('dense')
                
#                 with ui.row().classes('w-full gap-2'):
#                     self._inputs['n_increments'] = ui.number(  # FIXED
#                         label='Increments/Bin',
#                         value=self.state.shared_defaults.get('n_increments', 50),
#                         min=1, max=500
#                     ).classes('flex-grow').props('dense')
                    
#                     self._inputs['n_blocks'] = ui.number(  # FIXED
#                         label='Blocks/Year',
#                         value=self.state.shared_defaults.get('n_blocks', 1),
#                         min=1, max=100
#                     ).classes('flex-grow').props('dense')

#         ui.separator()
        
#         # ===============================================================
#         # APPLY BUTTON
#         # ===============================================================
#         with ui.row().classes('w-full justify-between mt-4'):
#             ui.button('Clear Selection', icon='close',
#                      on_click=lambda: self._clear_selection()
#             ).props('flat dense color=grey')
            
#             ui.button(f'Apply to {count}', icon='check',
#                      on_click=lambda: self._apply_bulk_changes()
#             ).props('unelevated dense color=primary')
    
#     def _clear_selection(self):
#         """Clear all selections."""
#         self.state.deselect_all()
#         self.handlers._refresh_table()
#         self.handlers._refresh_toolbar()
#         self.refresh()
    
#     async def _apply_bulk_changes(self):
#         """Apply changes to all selected sessions."""
#         # Collect non-empty values
#         changes = {}
        
#         for field, input_widget in self._inputs.items():
#             value = input_widget.value
            
#             # Skip empty values (means "keep current")
#             if value is None or value == '':
#                 continue
            
#             changes[field] = value
        
#         if not changes:
#             ui.notify('No changes to apply', type='info')
#             return
        
#         # Apply to all selected
#         count = 0
#         for session_id in self.state.selected_session_ids:
#             try:
#                 self.handlers._service.update_session(session_id, **changes)
#                 count += 1
#             except Exception as e:
#                 ui.notify(f'Error updating session: {e}', type='warning')
        
#         ui.notify(f'Applied changes to {count} sessions', type='positive')

#         # Refresh
#         self.handlers._refresh_sessions_from_db()
#         self.handlers._refresh_all()
    
#     def _build_single_edit_panel(self):
#         """Build single session edit panel."""
#         # Get the session to edit
#         if len(self.state.selected_session_ids) == 1:
#             session_id = list(self.state.selected_session_ids)[0]
#             item = self.state.get_session(session_id)
#         else:
#             item = self.state.get_focused_session()
        
#         if not item:
#             self._build_empty_state()
#             return
        
#         session = item.session
#         analysis = item.analysis
        
#         # ===============================================================
#         # HEADER
#         # ===============================================================
#         with ui.row().classes('w-full items-center justify-between mb-2'):
#             ui.label(session.name).classes('font-bold text-lg truncate')
            
#             # Status badge
#             if analysis is None:
#                 ui.badge('Pending', color='grey').props('outline')
#             elif item.needs_recalc:
#                 ui.badge('Stale', color='orange').props('outline')
#             else:
#                 ui.badge('Complete', color='green').props('outline')
        
#         # # Save status indicator
#         # save_status = self.state.session_save_status.get(session.id, 'idle')
#         # if save_status == 'saving':
#         #     with ui.row().classes('items-center gap-1 mb-2'):
#         #         ui.spinner(size='xs')
#         #         ui.label('Saving...').classes('text-xs text-gray-400')
#         # elif save_status == 'saved':
#         #     with ui.row().classes('items-center gap-1 mb-2'):
#         #         ui.icon('check', size='xs', color='positive')
#         #         ui.label('Saved').classes('text-xs text-green-600')
        
#         # ===============================================================
#         # SAVE STATUS (refreshable)
#         # ===============================================================
#         current_session_id = session.id  # Capture for closure
        
#         @ui.refreshable
#         def save_status():
#             status = self.state.session_save_status.get(current_session_id, 'idle')
#             with ui.row().classes('items-center gap-1 h-6'):
#                 if status == 'saving':
#                     ui.spinner(size='xs')
#                     ui.label('Saving...').classes('text-xs text-gray-400')
#                 elif status == 'saved':
#                     ui.icon('check', size='xs', color='positive')
#                     ui.label('Saved').classes('text-xs text-green-600')
#                 elif status == 'error':
#                     ui.icon('error', size='xs', color='negative')
#                     ui.label('Error').classes('text-xs text-red-600')
#                 # idle = show nothing
        
#         save_status()
        
#         # Store refresh function for handlers to call
#         self.state.components['save_status_refresh'] = save_status.refresh

#         ui.separator()
        
#         # ===============================================================
#         # APPLY PRESET
#         # ===============================================================
#         presets = self.handlers.get_presets()
#         if presets:
#             with ui.row().classes('w-full items-end gap-2'):
#                 preset_options = {p['id']: p['name'] for p in presets}
#                 preset_select = ui.select(
#                     label='Apply Preset',
#                     options=preset_options
#                 ).classes('flex-grow').props('dense')
                
#                 ui.button('Apply', icon='check',
#                          on_click=lambda: self._apply_preset_to_single(preset_select.value, session.id)
#                 ).props('flat dense color=primary')
        
#         ui.separator()

#         # ===============================================================
#         # CRACK PARAMETERS
#         # ===============================================================
#         ui.label('Crack Parameters').classes('text-xs font-bold text-gray-500 uppercase mt-2')
        
#         with ui.row().classes('w-full gap-2'):
#             self._inputs['weld_type'] = ui.select(
#                 label='Weld Type',
#                 options={'B': 'Pipe-Pipe', 'A': 'Box', 'C': 'Pin'},
#                 value=session.weld_type
#             ).classes('flex-grow').props('dense')
#             self._inputs['weld_type'].on(
#                 'update:model-value',
#                 lambda e: self._on_change(session.id, 'weld_type', e.args)
#             )
            
#             self._inputs['zone'] = ui.select(
#                 label='Zone',
#                 options={'A': 'A', 'B': 'B', 'C': 'C', 'D': 'D', 'E': 'E'},
#                 value=session.zone
#             ).classes('w-16').props('dense')
#             self._inputs['zone'].on(
#                 'update:model-value',
#                 lambda e: self._on_change(session.id, 'zone', e.args)
#             )
        
#         self._inputs['crack_location'] = ui.select(
#             label='Crack Location',
#             options={
#                 'EXT': 'External',
#                 'INT': 'Internal',
#                 'EMB': 'Embedded',
#                 'PLT': 'Plate',
#                 'EPL': 'Emb. Plate'
#             },
#             value=session.crack_location
#         ).classes('w-full').props('dense')
#         self._inputs['crack_location'].on(
#             'update:model-value',
#             lambda e: self._on_change(session.id, 'crack_location', e.args)
#         )
        
#         with ui.row().classes('w-full gap-2'):
#             self._inputs['initial_a'] = ui.number(
#                 label='a (mm)',
#                 value=session.initial_a_mm,
#                 format='%.3f',
#                 step=0.1
#             ).classes('flex-grow').props('dense')
#             self._inputs['initial_a'].on(
#                 'update:model-value',
#                 lambda e: self._on_change(session.id, 'initial_a_mm', e.args)
#             )
            
#             self._inputs['initial_2c'] = ui.number(
#                 label='2c (mm)',
#                 value=session.initial_2c_mm,
#                 format='%.3f',
#                 step=0.1
#             ).classes('flex-grow').props('dense')
#             self._inputs['initial_2c'].on(
#                 'update:model-value',
#                 lambda e: self._on_change(session.id, 'initial_2c_mm', e.args)
#             )
        
#         # Embedment (for embedded cracks)
#         if session.crack_location in ('EMB', 'EPL'):
#             self._inputs['embedment'] = ui.number(
#                 label='Embedment p (mm)',
#                 value=session.embedment_p_mm,
#                 format='%.3f',
#                 step=0.1
#             ).classes('w-full').props('dense')
#             self._inputs['embedment'].on(
#                 'update:model-value',
#                 lambda e: self._on_change(session.id, 'embedment_p_mm', e.args)
#             )
        
#         ui.separator()
        
#         # ===============================================================
#         # RESULTS (if available)
#         # ===============================================================
#         if analysis:
#             ui.label('Results').classes('text-xs font-bold text-gray-500 uppercase mt-2')
            
#             # Life with color coding
#             life = analysis.remaining_life_years
#             life_color = 'text-red-600' if life < 10 else 'text-orange-600' if life < 25 else 'text-green-600'
            
#             with ui.row().classes('w-full items-baseline gap-1'):
#                 ui.label(f'{life:.1f}').classes(f'text-2xl font-bold {life_color}')
#                 ui.label('years').classes('text-gray-500')
            
#             # Failure mode
#             with ui.row().classes('w-full gap-4 mt-2'):
#                 with ui.column().classes('gap-0'):
#                     ui.label('Failure Mode').classes('text-xs text-gray-400')
#                     ui.label(analysis.failure_mode).classes('font-mono')
                
#                 with ui.column().classes('gap-0'):
#                     ui.label('Cycles').classes('text-xs text-gray-400')
#                     ui.label(f'{analysis.cycles_to_failure:,}').classes('font-mono')
            
#             # Final crack size
#             with ui.row().classes('w-full gap-4 mt-2'):
#                 with ui.column().classes('gap-0'):
#                     ui.label('Final a').classes('text-xs text-gray-400')
#                     ui.label(f'{analysis.final_a_mm:.2f} mm').classes('font-mono')
                
#                 with ui.column().classes('gap-0'):
#                     ui.label('Final 2c').classes('text-xs text-gray-400')
#                     ui.label(f'{analysis.final_2c_mm:.2f} mm').classes('font-mono')
            
#             # FAD position
#             with ui.row().classes('w-full gap-4 mt-2'):
#                 with ui.column().classes('gap-0'):
#                     ui.label('Kr').classes('text-xs text-gray-400')
#                     ui.label(f'{analysis.final_Kr:.3f}').classes('font-mono')
                
#                 with ui.column().classes('gap-0'):
#                     ui.label('Lr').classes('text-xs text-gray-400')
#                     ui.label(f'{analysis.final_Lr:.3f}').classes('font-mono')
                
#                 with ui.column().classes('gap-0'):
#                     ui.label('a/WT').classes('text-xs text-gray-400')
#                     ui.label(f'{analysis.a_over_B:.1%}').classes('font-mono')
            
#             if item.needs_recalc:
#                 ui.label('! Results may be outdated').classes(
#                     'text-xs text-orange-600 mt-2'
#                 )
        
#         ui.separator()
        
#         # ===============================================================
#         # ENVIRONMENT (collapsible)
#         # ===============================================================
#         with ui.expansion('Environment', icon='water_drop', value=False).classes('w-full'):
#             with ui.column().classes('w-full gap-2 p-1'):
#                 with ui.row().classes('w-full gap-2'):
#                     self._inputs['environment'] = ui.select(
#                         label='Environment',
#                         options={'AIR': 'Air', 'MARINE': 'Marine'},
#                         value=getattr(session, 'environment', 'MARINE')
#                     ).classes('flex-grow').props('dense')
#                     self._inputs['environment'].on(
#                         'update:model-value',
#                         lambda e: self._on_change(session.id, 'environment', e.args)
#                     )
                    
#                     self._inputs['cathodic_protection'] = ui.select(
#                         label='CP Level',
#                         options={'FREE': 'Free Corrosion', '-850': '-850mV', '-1100': '-1100mV'},
#                         value=getattr(session, 'cathodic_protection', '-850')
#                     ).classes('flex-grow').props('dense')
#                     self._inputs['cathodic_protection'].on(
#                         'update:model-value',
#                         lambda e: self._on_change(session.id, 'cathodic_protection', e.args)
#                     )
                
#                 self._inputs['water_depth_ft'] = ui.number(
#                     label='Water Depth (ft)',
#                     value=getattr(session, 'water_depth_ft', 5000),
#                     min=0, step=100
#                 ).classes('w-full').props('dense')
#                 self._inputs['water_depth_ft'].on(
#                     'update:model-value',
#                     lambda e: self._on_change(session.id, 'water_depth_ft', e.args)
#                 )
        
#         # ===============================================================
#         # ANALYSIS (collapsible)
#         # ===============================================================
#         with ui.expansion('Analysis', icon='settings', value=False).classes('w-full'):
#             with ui.column().classes('w-full gap-2 p-1'):
#                 self._inputs['max_years'] = ui.number(
#                     label='Maximum Years',
#                     value=getattr(session, 'max_years', 60),
#                     min=1, max=200
#                 ).classes('w-full').props('dense')
#                 self._inputs['max_years'].on(
#                     'update:model-value',
#                     lambda e: self._on_change(session.id, 'max_years', e.args)
#                 )
                
#                 with ui.row().classes('w-full gap-2'):
#                     self._inputs['n_increments'] = ui.number(
#                         label='Increments/Bin',
#                         value=getattr(session, 'n_increments', 50),
#                         min=1, max=500
#                     ).classes('flex-grow').props('dense')
#                     self._inputs['n_increments'].on(
#                         'update:model-value',
#                         lambda e: self._on_change(session.id, 'n_increments', e.args)
#                     )
                    
#                     self._inputs['n_blocks'] = ui.number(
#                         label='Blocks/Year',
#                         value=getattr(session, 'n_blocks', 1),
#                         min=1, max=100
#                     ).classes('flex-grow').props('dense')
#                     self._inputs['n_blocks'].on(
#                         'update:model-value',
#                         lambda e: self._on_change(session.id, 'n_blocks', e.args)
#                     )

#         # ===============================================================
#         # ACTIONS
#         # ===============================================================
#         # with ui.row().classes('w-full justify-between mt-2'):
#         #     ui.button('Run', icon='play_arrow',
#         #              on_click=lambda: self._run_session(session.id)
#         #     ).props('flat dense color=primary')
            
#         #     ui.button('Open Details', icon='open_in_new',
#         #              on_click=lambda: self.handlers.on_open_session_detail(session.id)
#         #     ).props('flat dense')

#         with ui.row().classes('w-full justify-between mt-2'):
#             # Capture session.id with default argument to avoid closure issue
#             ui.button('Run', icon='play_arrow',
#                     on_click=lambda e, sid=session.id: self._run_session(sid)
#             ).props('flat dense color=primary')
            
#             ui.button('Open Details', icon='open_in_new',
#                     on_click=lambda e, sid=session.id: self.handlers.on_open_session_detail(sid)
#             ).props('flat dense')
    
#     def _on_change(self, session_id: str, field: str, value):
#         """Handle field change."""
#         if isinstance(value, (list, tuple)):
#             value = value[0] if value else None
        
#         self.handlers.on_session_field_change(session_id, field, value)
    
#     # def _run_session(self, session_id: str):
#     #     """Run single session."""
#     #     import asyncio
#     #     asyncio.create_task(self.handlers.on_run_single(session_id))
#     async def _run_session(self, session_id: str):
#         """Run single session."""
#         await self.handlers.on_run_single(session_id)
    
#     # def _apply_preset_to_selected(self, preset_id: str):
#     #     """Apply preset to all selected sessions."""
#     #     if not preset_id:
#     #         ui.notify('Select a preset first', type='warning')
#     #         return
        
#     #     import asyncio
#     #     asyncio.create_task(
#     #         self.handlers.on_apply_preset_to_sessions(
#     #             preset_id,
#     #             list(self.state.selected_session_ids)
#     #         )
#     #     )

#     # def _apply_preset_to_single(self, preset_id: str, session_id: str):
#     #     """Apply preset to single session."""
#     #     if not preset_id:
#     #         ui.notify('Select a preset first', type='warning')
#     #         return
        
#     #     import asyncio
#     #     asyncio.create_task(
#     #         self.handlers.on_apply_preset_to_sessions(preset_id, [session_id])
#     #     )

#     async def _apply_preset_to_selected(self, preset_id: str):
#         """Apply preset to all selected sessions."""
#         if not preset_id:
#             ui.notify('Select a preset first', type='warning')
#             return
        
#         await self.handlers.on_apply_preset_to_sessions(
#             preset_id,
#             list(self.state.selected_session_ids)
#         )

#     async def _apply_preset_to_single(self, preset_id: str, session_id: str):
#         """Apply preset to single session."""
#         if not preset_id:
#             ui.notify('Select a preset first', type='warning')
#             return
        
#         await self.handlers.on_apply_preset_to_sessions(preset_id, [session_id])

#     def refresh(self):
#         """Refresh panel."""
#         self._rebuild()





















# app/screens/fatigue/batch/components/quick_edit_panel.py
"""Quick edit panel for focused session or bulk editing selected sessions."""

from nicegui import ui
from typing import TYPE_CHECKING
from app.services.fatigue.types import CrackLocation, WeldType, Zone

if TYPE_CHECKING:
    from ..state import FatigueBatchState
    from ..handlers import FatigueBatchHandlers
    from app.services.fatigue.fatigue_service import FatigueSession

class QuickEditPanel:
    """
    Panel for quickly editing sessions.
    
    Modes:
    - No selection: "Click a row to edit"
    - 1 session: Show session details with edit fields
    - 2+ sessions: Show bulk edit panel for shared settings
    """
    
    def __init__(self, state: 'FatigueBatchState', handlers: 'FatigueBatchHandlers'):
        self.state = state
        self.handlers = handlers
        self._container = None
        self._inputs = {}
        self._build()
    
    def _build(self):
        self._container = ui.column().classes('w-full gap-3')
        self._rebuild()
    
    def _rebuild(self):
        self._container.clear()
        self._inputs.clear()
        
        with self._container:
            selected_count = len(self.state.selected_session_ids)
            
            if selected_count > 1:
                # BULK EDIT MODE - multiple selected
                self._build_bulk_edit_panel(selected_count)
            elif selected_count == 1 or self.state.focused_session_id:
                # SINGLE EDIT MODE
                self._build_single_edit_panel()
            else:
                # NO SELECTION
                self._build_empty_state()
    
    def _build_empty_state(self):
        """Show empty state when nothing selected."""
        with ui.column().classes('w-full items-center py-8'):
            ui.icon('touch_app', size='2rem', color='grey')
            ui.label('Click a row to edit').classes('text-gray-400')
            ui.label('or select multiple for bulk edit').classes('text-xs text-gray-400')
    
    def _build_bulk_edit_panel(self, count: int):
        """Build bulk edit panel for multiple selected sessions."""
        
        # ===============================================================
        # HEADER CARD
        # ===============================================================
        with ui.card().classes('w-full').props('flat bordered'):
            with ui.row().classes('w-full items-center justify-between'):
                with ui.row().classes('items-center gap-2'):
                    ui.icon('edit_note', color='primary')
                    ui.label('Bulk Edit').classes('font-bold')
                ui.badge(f'{count} selected', color='primary')
            
            ui.label('Changes apply to all selected sessions').classes('text-xs text-gray-500 mt-1')
        
        # ===============================================================
        # APPLY PRESET CARD
        # ===============================================================
        presets = self.handlers.get_presets()
        if presets:
            with ui.card().classes('w-full').props('flat bordered'):
                ui.label('Apply Preset').classes('text-xs font-bold text-gray-500 uppercase')
                
                with ui.row().classes('w-full items-end gap-2 mt-2'):
                    preset_options = {p['id']: p['name'] for p in presets}
                    preset_select = ui.select(
                        options=preset_options,
                        label='Select Preset'
                    ).classes('flex-grow').props('dense outlined')
                    
                    ui.button('Apply', icon='check',
                             on_click=lambda: self._apply_preset_to_selected(preset_select.value)
                    ).props('flat dense color=primary')
        
        # ===============================================================
        # GEOMETRY CARD
        # ===============================================================
        with ui.card().classes('w-full').props('flat bordered'):
            ui.label('Geometry').classes('text-xs font-bold text-gray-500 uppercase')
            
            with ui.row().classes('w-full gap-2 mt-2'):
                # self._inputs['outer_diameter_mm'] = ui.number(
                #     label='OD (mm)',
                #     value=self.state.shared_defaults.get('outer_diameter_mm', 546.1),
                #     format='%.2f'
                # ).classes('flex-grow').props('dense outlined')
                
                # self._inputs['wall_thickness_mm'] = ui.number(
                #     label='WT (mm)',
                #     value=self.state.shared_defaults.get('wall_thickness_mm', 25.4),
                #     format='%.2f'
                # ).classes('flex-grow').props('dense outlined')
                self._inputs['outer_diameter_mm'] = ui.number(
                    label='OD (mm)',
                    value=None,
                    format='%.2f'
                ).classes('flex-grow').props('dense outlined clearable')

                self._inputs['wall_thickness_mm'] = ui.number(
                    label='WT (mm)',
                    value=None,
                    format='%.2f'
                ).classes('flex-grow').props('dense outlined clearable')
        
        # ===============================================================
        # CRACK PARAMETERS CARD
        # ===============================================================
        with ui.card().classes('w-full').props('flat bordered'):
            ui.label('Crack Parameters').classes('text-xs font-bold text-gray-500 uppercase')
            
            with ui.column().classes('w-full gap-2 mt-2'):
                # with ui.row().classes('w-full gap-2'):
                #     self._inputs['weld_type'] = ui.select(
                #         label='Weld Type',
                #         options={'': '(keep)', 'B': 'Pipe-Pipe', 'A': 'Box', 'C': 'Pin'},
                #         value=''
                #     ).classes('flex-grow').props('dense outlined')
                    
                #     self._inputs['zone'] = ui.select(
                #         label='Zone',
                #         options={'': '(keep)', 'A': 'A', 'B': 'B', 'C': 'C', 'D': 'D', 'E': 'E'},
                #         value=''
                #     ).classes('w-20').props('dense outlined')
                
                # self._inputs['crack_location'] = ui.select(
                #     label='Crack Location',
                #     options={
                #         '': '(keep)',
                #         'EXT': 'External',
                #         'INT': 'Internal',
                #         'EMB': 'Embedded',
                #     },
                #     value=''
                # ).classes('w-full').props('dense outlined')

                with ui.row().classes('w-full gap-2'):
                    weld_type_options = {'': '(keep)'}
                    weld_type_options.update({wt.value: wt.display_name for wt in WeldType})
                    self._inputs['weld_type'] = ui.select(
                        label='Weld Type',
                        options=weld_type_options,
                        value=''
                    ).classes('flex-grow').props('dense outlined')
                    
                    zone_options = {'': '(keep)'}
                    zone_options.update({z.value: f'{z.value}' for z in Zone})
                    self._inputs['zone'] = ui.select(
                        label='Zone',
                        options=zone_options,
                        value=''
                    ).classes('w-20').props('dense outlined')

                location_options = {'': '(keep)'}
                location_options.update({loc.value: loc.display_name for loc in CrackLocation})
                self._inputs['crack_location'] = ui.select(
                    label='Crack Location',
                    options=location_options,
                    value=''
                ).classes('w-full').props('dense outlined')
                
                # Embedment field with dynamic visibility
                embedment_row = ui.row().classes('w-full')
                embedment_row.set_visibility(False)  # Hidden by default in bulk mode
                with embedment_row:
                    self._inputs['embedment_p_mm'] = ui.number(
                        label='Embedment p (mm)',
                        value=None,
                        format='%.3f',
                        step=0.1
                    ).classes('w-full').props('dense outlined clearable')
                
                # Toggle visibility when location changes
                def on_bulk_location_change(e):
                    loc_value = self._inputs['crack_location'].value
                    embedment_row.set_visibility(loc_value in ('EMB', 'EPL'))
                self._inputs['crack_location'].on('update:model-value', on_bulk_location_change)

                with ui.row().classes('w-full gap-2'):
                    self._inputs['initial_a_mm'] = ui.number(
                        label='a (mm)',
                        value=None,
                        format='%.3f',
                        step=0.1
                    ).classes('flex-grow').props('dense outlined clearable')
                    
                    self._inputs['initial_2c_mm'] = ui.number(
                        label='2c (mm)',
                        value=None,
                        format='%.3f',
                        step=0.1
                    ).classes('flex-grow').props('dense outlined clearable')
        
        # ===============================================================
        # ENVIRONMENT CARD (collapsible)
        # ===============================================================
        with ui.card().classes('w-full').props('flat bordered'):
            with ui.expansion('Environment', icon='water_drop', value=False).classes('w-full'):
                with ui.column().classes('w-full gap-2'):
                    with ui.row().classes('w-full gap-2'):
                        # self._inputs['environment'] = ui.select(
                        #     label='Environment',
                        #     options={'AIR': 'Air', 'MARINE': 'Marine'},
                        #     value=self.state.shared_defaults.get('environment', 'MARINE')
                        # ).classes('flex-grow').props('dense outlined')
                        
                        # self._inputs['cathodic_protection'] = ui.select(
                        #     label='CP Level',
                        #     options={'FREE': 'Free Corrosion', '-850': '-850mV', '-1100': '-1100mV'},
                        #     value=self.state.shared_defaults.get('cathodic_protection', '-850')
                        # ).classes('flex-grow').props('dense outlined')
                        env_options = {'': '(keep)'}
                        env_options.update({'AIR': 'Air', 'MARINE': 'Marine'})
                        self._inputs['environment'] = ui.select(
                            label='Environment',
                            options=env_options,
                            value=''
                        ).classes('flex-grow').props('dense outlined')

                        cp_options = {'': '(keep)'}
                        cp_options.update({'FREE': 'Free Corrosion', '-850': '-850mV', '-1100': '-1100mV'})
                        self._inputs['cathodic_protection'] = ui.select(
                            label='CP Level',
                            options=cp_options,
                            value=''
                        ).classes('flex-grow').props('dense outlined')
                    
                    # self._inputs['water_depth_ft'] = ui.number(
                    #     label='Water Depth (ft)',
                    #     value=self.state.shared_defaults.get('water_depth_ft', 5000),
                    #     min=0, step=100
                    # ).classes('w-full').props('dense outlined')
        
        # ===============================================================
        # ANALYSIS CARD (collapsible)
        # ===============================================================
        with ui.card().classes('w-full').props('flat bordered'):
            with ui.expansion('Analysis', icon='settings', value=False).classes('w-full'):
                with ui.column().classes('w-full gap-2'):
                    # self._inputs['max_years'] = ui.number(
                    #     label='Maximum Years',
                    #     value=self.state.shared_defaults.get('max_years', 60),
                    #     min=1, max=200
                    # ).classes('w-full').props('dense outlined')
                    
                    # with ui.row().classes('w-full gap-2'):
                    #     self._inputs['n_increments'] = ui.number(
                    #         label='Increments/Bin',
                    #         value=self.state.shared_defaults.get('n_increments', 1),
                    #         min=1, max=500
                    #     ).classes('flex-grow').props('dense outlined')
                        
                    #     self._inputs['n_blocks'] = ui.number(
                    #         label='Blocks/Year',
                    #         value=self.state.shared_defaults.get('n_blocks', 1),
                    #         min=1, max=100
                    #     ).classes('flex-grow').props('dense outlined')
                    self._inputs['max_years'] = ui.number(
                        label='Maximum Years',
                        value=None,
                        min=1, max=200
                    ).classes('w-full').props('dense outlined clearable')

                    with ui.row().classes('w-full gap-2'):
                        self._inputs['n_increments'] = ui.number(
                            label='Increments/Bin',
                            value=None,
                            min=1, max=500
                        ).classes('flex-grow').props('dense outlined clearable')
                        
                        self._inputs['n_blocks'] = ui.number(
                            label='Blocks/Year',
                            value=None,
                            min=1, max=100
                        ).classes('flex-grow').props('dense outlined clearable')
        
        # ===============================================================
        # ACTIONS CARD
        # ===============================================================
        with ui.card().classes('w-full').props('flat bordered'):
            with ui.row().classes('w-full justify-between'):
                ui.button('Clear Selection', icon='close',
                         on_click=lambda: self._clear_selection()
                ).props('flat dense color=grey')
                
                ui.button(f'Apply to {count}', icon='check',
                         on_click=lambda: self._apply_bulk_changes()
                ).props('unelevated dense color=primary')
    
    def _build_single_edit_panel(self):
        """Build single session edit panel."""
        # Get the session to edit
        if len(self.state.selected_session_ids) == 1:
            session_id = list(self.state.selected_session_ids)[0]
            item = self.state.get_session(session_id)
        else:
            item = self.state.get_focused_session()
        
        if not item:
            self._build_empty_state()
            return
        
        session = item.session
        analysis = item.analysis
        
        @ui.refreshable
        def preset_info_section():
            self._build_preset_info_section(session)
        
        preset_info_section()
        
        # Store refresh function for later use
        self._preset_info_refresh = preset_info_section.refresh
        

        # ===============================================================
        # HEADER CARD
        # ===============================================================
        with ui.card().classes('w-full').props('flat bordered'):
            # Top row - name and status
            with ui.row().classes('w-full items-center justify-between'):
                with ui.row().classes('items-center gap-2'):
                    ui.icon('description', color='primary').classes('text-lg')
                    ui.label(session.name).classes('text-lg font-bold')
                
                # Status badge
                # Status badge
                if analysis is None:
                    ui.badge('Pending', color='grey').props('outline').classes('q-px-sm q-py-xs')
                elif item.needs_recalc:
                    ui.badge('Stale', color='orange').props('outline').classes('q-px-sm q-py-xs')
                else:
                    ui.badge('Complete', color='green').props('outline').classes('q-px-sm q-py-xs')
            
            # Subtitle - weld details
            ui.label(
                f'{session.weld_type} • Zone {session.zone} • {session.crack_location}'
            ).classes('text-sm text-gray-500 mt-1')
            
            # Save status (only show when not idle)
            current_session_id = session.id
            
            @ui.refreshable
            def save_status():
                status = self.state.session_save_status.get(current_session_id, 'idle')
                if status == 'saving':
                    with ui.row().classes('items-center gap-1 mt-2'):
                        ui.spinner(size='xs')
                        ui.label('Saving...').classes('text-xs text-gray-400')
                elif status == 'saved':
                    with ui.row().classes('items-center gap-1 mt-2'):
                        ui.icon('check', size='xs', color='positive')
                        ui.label('Saved').classes('text-xs text-green-600')
                elif status == 'error':
                    with ui.row().classes('items-center gap-1 mt-2'):
                        ui.icon('error', size='xs', color='negative')
                        ui.label('Error').classes('text-xs text-red-600')
            
            save_status()
            self.state.components['save_status_refresh'] = save_status.refresh
        
        # ===============================================================
        # APPLY PRESET CARD
        # ===============================================================
        presets = self.handlers.get_presets()
        if presets:
            with ui.card().classes('w-full').props('flat bordered'):
                with ui.row().classes('w-full items-end gap-2'):
                    preset_options = {p['id']: p['name'] for p in presets}
                    preset_select = ui.select(
                        label='Apply Preset',
                        options=preset_options
                    ).classes('flex-grow').props('dense outlined')
                    
                    # ui.button('Apply', icon='check',
                    #          on_click=lambda: self._apply_preset_to_single(preset_select.value, session.id)
                    # ).props('flat dense color=primary')
                    ui.button('Apply', icon='check',
                            on_click=lambda sid=session.id: self._apply_preset_to_single(preset_select.value, sid)
                    ).props('flat dense color=primary')
        
        # ===============================================================
        # CRACK PARAMETERS CARD
        # ===============================================================
        with ui.card().classes('w-full').props('flat bordered'):
            ui.label('Crack Parameters').classes('text-xs font-bold text-gray-500 uppercase')
            
            with ui.column().classes('w-full gap-2 mt-2'):
                with ui.row().classes('w-full gap-2'):
                    self._inputs['weld_type'] = ui.select(
                        label='Weld Type',
                        options={wt.value: wt.display_name for wt in WeldType},
                        value=session.weld_type
                    ).classes('flex-grow').props('dense outlined')
                    self._inputs['weld_type'].on(
                        'update:model-value',
                        # lambda e: self._on_change(session.id, 'weld_type', e.args)
                        lambda e, sid=session.id: self._on_change(sid, 'weld_type', e.args)
                    )
                    
                    self._inputs['zone'] = ui.select(
                        label='Zone',
                        options={z.value: f'{z.value}' for z in Zone},
                        value=session.zone
                    ).classes('w-16').props('dense outlined')
                    self._inputs['zone'].on(
                        'update:model-value',
                        # lambda e: self._on_change(session.id, 'zone', e.args)
                        lambda e, sid=session.id: self._on_change(sid, 'zone', e.args)
                    )
                
                self._inputs['crack_location'] = ui.select(
                    label='Crack Location',
                    options={loc.value: loc.display_name for loc in CrackLocation},
                    value=session.crack_location
                ).classes('w-full').props('dense outlined')
                self._inputs['crack_location'].on(
                    'update:model-value',
                    # lambda e: self._on_change(session.id, 'crack_location', e.args)
                    lambda e, sid=session.id: self._on_change(sid, 'crack_location', e.args)
                )
                
                with ui.row().classes('w-full gap-2'):
                    self._inputs['initial_a'] = ui.number(
                        label='a (mm)',
                        value=session.initial_a_mm,
                        format='%.3f',
                        step=0.1
                    ).classes('flex-grow').props('dense outlined')
                    self._inputs['initial_a'].on(
                        'update:model-value',
                        lambda e, sid=session.id: self._on_change(sid, 'initial_a_mm', e.args)
                    )
                    
                    self._inputs['initial_2c'] = ui.number(
                        label='2c (mm)',
                        value=session.initial_2c_mm,
                        format='%.3f',
                        step=0.1
                    ).classes('flex-grow').props('dense outlined')
                    self._inputs['initial_2c'].on(
                        'update:model-value',
                        lambda e, sid=session.id: self._on_change(sid, 'initial_2c_mm', e.args)
                    )
                
                # Embedment (for embedded cracks)
                # if session.crack_location in ('EMB', 'EPL'):
                #     self._inputs['embedment'] = ui.number(
                #         label='Embedment p (mm)',
                #         value=session.embedment_p_mm,
                #         format='%.3f',
                #         step=0.1
                #     ).classes('w-full').props('dense outlined')
                #     self._inputs['embedment'].on(
                #         'update:model-value',
                #         lambda e: self._on_change(session.id, 'embedment_p_mm', e.args)
                #     )
                embedment_row = ui.row().classes('w-full')
                embedment_row.set_visibility(session.crack_location in ('EMB', 'EPL'))
                with embedment_row:
                    self._inputs['embedment'] = ui.number(
                        label='Embedment p (mm)',
                        value=session.embedment_p_mm,
                        format='%.3f',
                        step=0.1
                    ).classes('w-full').props('dense outlined')
                    self._inputs['embedment'].on(
                        'update:model-value',
                        lambda e, sid=session.id: self._on_change(sid, 'embedment_p_mm', e.args)
                    )

                def on_location_change(e):
                    loc_value = self._inputs['crack_location'].value
                    embedment_row.set_visibility(loc_value in ('EMB', 'EPL'))
                self._inputs['crack_location'].on('update:model-value', on_location_change)
        # ===============================================================
        # RESULTS CARD (if available)
        # ===============================================================
        if analysis:
            with ui.card().classes('w-full').props('flat bordered'):
                ui.label('Results').classes('text-xs font-bold text-gray-500 uppercase')
                
                # Life with color coding
                life = analysis.remaining_life_years
                life_color = 'text-red-600' if life < 10 else 'text-orange-600' if life < 25 else 'text-green-600'
                
                with ui.row().classes('w-full items-baseline gap-1 mt-2'):
                    ui.label(f'{life:.1f}').classes(f'text-2xl font-bold {life_color}')
                    ui.label('years').classes('text-gray-500')
                
                # Failure mode & cycles
                with ui.row().classes('w-full gap-4 mt-2'):
                    with ui.column().classes('gap-0'):
                        ui.label('Failure Mode').classes('text-xs text-gray-400')
                        ui.label(analysis.failure_mode).classes('font-mono text-sm')
                    
                    with ui.column().classes('gap-0'):
                        ui.label('Cycles').classes('text-xs text-gray-400')
                        ui.label(f'{analysis.cycles_to_failure:,}').classes('font-mono text-sm')
                
                # Final crack size
                with ui.row().classes('w-full gap-4 mt-2'):
                    with ui.column().classes('gap-0'):
                        ui.label('Final a').classes('text-xs text-gray-400')
                        ui.label(f'{analysis.final_a_mm:.2f} mm').classes('font-mono text-sm')
                    
                    with ui.column().classes('gap-0'):
                        ui.label('Final 2c').classes('text-xs text-gray-400')
                        ui.label(f'{analysis.final_2c_mm:.2f} mm').classes('font-mono text-sm')
                
                # FAD position
                with ui.row().classes('w-full gap-4 mt-2'):
                    with ui.column().classes('gap-0'):
                        ui.label('Kr').classes('text-xs text-gray-400')
                        ui.label(f'{analysis.final_Kr:.3f}').classes('font-mono text-sm')
                    
                    with ui.column().classes('gap-0'):
                        ui.label('Lr').classes('text-xs text-gray-400')
                        ui.label(f'{analysis.final_Lr:.3f}').classes('font-mono text-sm')
                    
                    with ui.column().classes('gap-0'):
                        ui.label('a/WT').classes('text-xs text-gray-400')
                        ui.label(f'{analysis.a_over_B:.1%}').classes('font-mono text-sm')
                
                if item.needs_recalc:
                    ui.label('! Results may be outdated').classes('text-xs text-orange-600 mt-2')
        
        # ===============================================================
        # ENVIRONMENT CARD (collapsible)
        # ===============================================================
        with ui.card().classes('w-full').props('flat bordered'):
            with ui.expansion('Environment', icon='water_drop', value=False).classes('w-full'):
                with ui.column().classes('w-full gap-2'):
                    with ui.row().classes('w-full gap-2'):
                        self._inputs['environment'] = ui.select(
                            label='Environment',
                            options={'AIR': 'Air', 'MARINE': 'Marine'},
                            value=getattr(session, 'environment', 'MARINE')
                        ).classes('flex-grow').props('dense outlined')
                        self._inputs['environment'].on(
                            'update:model-value',
                            # lambda e: self._on_change(session.id, 'environment', e.args)
                            lambda e, sid=session.id: self._on_change(sid, 'environment', e.args)
                        )
                        
                        self._inputs['cathodic_protection'] = ui.select(
                            label='CP Level',
                            options={'FREE': 'Free Corrosion', '-850': '-850mV', '-1100': '-1100mV'},
                            value=getattr(session, 'cathodic_protection', '-850')
                        ).classes('flex-grow').props('dense outlined')
                        self._inputs['cathodic_protection'].on(
                            'update:model-value',
                            lambda e, sid=session.id: self._on_change(sid, 'cathodic_protection', e.args)
                        )
                    
                    # self._inputs['water_depth_ft'] = ui.number(
                    #     label='Water Depth (ft)',
                    #     value=getattr(session, 'water_depth_ft', 5000),
                    #     min=0, step=100
                    # ).classes('w-full').props('dense outlined')
                    # self._inputs['water_depth_ft'].on(
                    #     'update:model-value',
                    #     lambda e, sid=session.id: self._on_change(sid, 'water_depth_ft', e.args)
                    # )
        
        # ===============================================================
        # ANALYSIS CARD (collapsible)
        # ===============================================================
        with ui.card().classes('w-full').props('flat bordered'):
            with ui.expansion('Analysis', icon='settings', value=False).classes('w-full'):
                with ui.column().classes('w-full gap-2'):
                    self._inputs['max_years'] = ui.number(
                        label='Maximum Years',
                        value=getattr(session, 'max_years', 60),
                        min=1, max=200
                    ).classes('w-full').props('dense outlined')
                    self._inputs['max_years'].on(
                        'update:model-value',
                        # lambda e: self._on_change(session.id, 'max_years', e.args)
                        lambda e, sid=session.id: self._on_change(sid, 'max_years', e.args)
                    )
                    
                    with ui.row().classes('w-full gap-2'):
                        self._inputs['n_increments'] = ui.number(
                            label='Increments/Bin',
                            value=getattr(session, 'n_increments', 1),
                            min=1, max=500
                        ).classes('flex-grow').props('dense outlined')
                        self._inputs['n_increments'].on(
                            'update:model-value',
                            # lambda e: self._on_change(session.id, 'n_increments', e.args)
                            lambda e, sid=session.id: self._on_change(sid, 'n_increments', e.args)
                        )
                        
                        self._inputs['n_blocks'] = ui.number(
                            label='Blocks/Year',
                            value=getattr(session, 'n_blocks', 1),
                            min=1, max=100
                        ).classes('flex-grow').props('dense outlined')
                        self._inputs['n_blocks'].on(
                            'update:model-value',
                            lambda e, sid=session.id: self._on_change(sid, 'n_blocks', e.args)
                        )
        
        # ===============================================================
        # ACTIONS CARD
        # ===============================================================
        with ui.card().classes('w-full').props('flat bordered'):
            with ui.row().classes('w-full justify-between'):
                ui.button('Run', icon='play_arrow',
                        on_click=lambda e, sid=session.id: self._run_session(sid)
                ).props('flat dense color=primary')
                
                ui.button('Open Details', icon='open_in_new',
                        on_click=lambda e, sid=session.id: self.handlers.on_open_session_detail(sid)
                ).props('flat dense')
    
    def _clear_selection(self):
        """Clear all selections."""
        self.state.deselect_all()
        self.handlers._refresh_table()
        self.handlers._refresh_toolbar()
        self.refresh()
    
    async def _apply_bulk_changes(self):
        """Apply changes to all selected sessions."""
        # Collect non-empty values
        changes = {}
        
        for field, input_widget in self._inputs.items():
            value = input_widget.value
            
            # Skip empty values (means "keep current")
            if value is None or value == '':
                continue
            
            changes[field] = value
        
        if not changes:
            ui.notify('No changes to apply', type='info')
            return
        
        # Apply to all selected
        count = 0
        for session_id in self.state.selected_session_ids:
            try:
                self.handlers._service.update_session(session_id, **changes)
                count += 1
            except Exception as e:
                ui.notify(f'Error updating session: {e}', type='warning')
        
        ui.notify(f'Applied changes to {count} sessions', type='positive')

        # Refresh
        self.handlers._refresh_sessions_from_db()
        self.handlers._refresh_all()
    
    # def _on_change(self, session_id: str, field: str, value):
    #     """Handle field change."""
    #     if isinstance(value, (list, tuple)):
    #         value = value[0] if value else None
        
    #     self.handlers.on_session_field_change(session_id, field, value)

    def _on_change(self, session_id: str, field: str, value):
        """Handle field change."""
        # Handle different event argument types
        if isinstance(value, dict):
            # For select widgets, read from the input directly
            if field in self._inputs:
                value = self._inputs[field].value
            else:
                value = value.get('value')
        elif isinstance(value, (list, tuple)):
            value = value[0] if value else None
        
        self.handlers.on_session_field_change(session_id, field, value)

        # ====================================================================
        # REFRESH PRESET INFO AFTER FIELD CHANGE
        # ====================================================================
        if hasattr(self, '_preset_info_refresh'):
            try:
                self._preset_info_refresh()
            except Exception:
                pass  # May fail if panel was rebuilt
    
    async def _run_session(self, session_id: str):
        """Run single session."""
        await self.handlers.on_run_single(session_id)
    
    # async def _apply_preset_to_selected(self, preset_id: str):
    #     """Apply preset to all selected sessions."""
    #     if not preset_id:
    #         ui.notify('Select a preset first', type='warning')
    #         return
        
    #     await self.handlers.on_apply_preset_to_sessions(
    #         preset_id,
    #         list(self.state.selected_session_ids)
    #     )

    # async def _apply_preset_to_single(self, preset_id: str, session_id: str):
    #     """Apply preset to single session."""
    #     if not preset_id:
    #         ui.notify('Select a preset first', type='warning')
    #         return
        
    #     await self.handlers.on_apply_preset_to_sessions(preset_id, [session_id])

    async def _apply_preset_to_selected(self, preset_id: str):
        """Apply preset to all selected sessions."""
        if not preset_id:
            ui.notify('Select a preset first', type='warning')
            return
        
        await self.handlers.apply_preset_to_selected(preset_id)  # NEW method with tracking

    async def _apply_preset_to_single(self, preset_id: str, session_id: str):
        """Apply preset to single session."""
        if not preset_id:
            ui.notify('Select a preset first', type='warning')
            return
        
        # Use service directly for single session with tracking
        success = self.handlers._service.apply_preset_to_session(
            session_id, 
            preset_id,
            track_reference=True
        )
        if success:
            ui.notify('Applied preset', type='positive')
            self.handlers._refresh_sessions_from_db()
            self.handlers._refresh_all()
        else:
            ui.notify('Failed to apply preset', type='negative')

    def refresh(self):
        """Refresh panel."""
        self._rebuild()

    #New methods for preset info section

    def _build_preset_info_section(self, session: 'FatigueSession') -> None:
        """
        Build preset tracking info display.
        
        Shows (only if a preset was applied):
        - Preset name with bookmark icon
        - "Modified" badge with tooltip (if values changed)
        - "Reset to Preset" button (if modified)
        - "Detach" button (always available)
        
        Edge cases handled:
        - No preset applied -> nothing shown
        - Preset deleted -> shows "(deleted)" 
        - Values match preset -> no "Modified" badge
        
        Args:
            session: FatigueSession to show info for
        """
        # Skip if no preset applied
        # if not session.applied_preset_id:
        #     return
        if not getattr(session, 'applied_preset_id', None):
            return
        
        # Get preset info (may be None if deleted)
        preset = self.handlers.get_preset_info(session.applied_preset_id)
        
        # Check if modified (False if preset deleted - graceful handling)
        is_modified = self.handlers.check_modified_from_preset(session)
        
        # Get modification summary for tooltip
        modification_summary = None
        if is_modified:
            modification_summary = self.handlers.get_preset_modification_summary(session)
        
        # Build the preset info card
        with ui.card().classes('w-full mb-3').props('flat bordered'):
            with ui.row().classes('w-full items-center justify-between p-2'):
                
                # -------------------------------------------------------------
                # LEFT SIDE: Icon + Name + Modified Badge
                # -------------------------------------------------------------
                with ui.row().classes('items-center gap-2 flex-grow'):
                    # Bookmark icon
                    ui.icon('bookmark', size='sm').classes('text-primary')
                    
                    # Preset name (or deleted indicator)
                    if preset:
                        ui.label(f'Preset: {preset["name"]}').classes(
                            'text-sm font-medium'
                        )
                    else:
                        # Preset was deleted - show graceful indicator
                        with ui.row().classes('items-center gap-1'):
                            ui.label('Preset:').classes('text-sm font-medium')
                            ui.label('(deleted)').classes(
                                'text-sm text-gray-400 italic'
                            )
                    
                    # Modified badge with tooltip
                    if is_modified:
                        with ui.row().classes('items-center gap-1'):
                            badge = ui.badge('Modified', color='orange').props('outline')
                            
                            # Info icon with tooltip showing details
                            if modification_summary:
                                ui.icon('info', size='xs').classes(
                                    'text-gray-400 cursor-help'
                                ).tooltip(modification_summary)
                
                # -------------------------------------------------------------
                # RIGHT SIDE: Action Buttons
                # -------------------------------------------------------------
                with ui.row().classes('items-center gap-1'):
                    # Reset button (only if modified AND preset still exists)
                    if is_modified and preset:
                        ui.button(
                            'Reset',
                            icon='refresh',
                            on_click=lambda s=session: self._on_reset_to_preset(s.id)
                        ).props('flat dense size=sm color=primary').tooltip(
                            'Reset all values to match preset'
                        )
                    
                    # Detach button (always available if preset reference exists)
                    ui.button(
                        icon='link_off',
                        on_click=lambda s=session: self._on_detach_from_preset(s.id)
                    ).props('flat dense size=sm color=grey').tooltip(
                        'Detach from preset (keep current values)'
                    )

    async def _on_reset_to_preset(self, session_id: str) -> None:
        """
        Handle Reset to Preset button click.
        
        Args:
            session_id: Session to reset
        """
        await self.handlers.reset_session_to_preset(session_id)

    async def _on_detach_from_preset(self, session_id: str) -> None:
        """
        Handle Detach from Preset button click.
        
        Args:
            session_id: Session to detach
        """
        await self.handlers.clear_preset_from_session(session_id)

    async def _show_modification_details_dialog(self, session: 'FatigueSession') -> None:
        """
        Show dialog with detailed modification list.
        
        Displays all fields that differ from the preset with
        before/after values.
        """
        preset = self.handlers.get_preset_info(session.applied_preset_id)
        if not preset:
            ui.notify('Preset not found', type='warning')
            return
        
        details = self.handlers.get_modification_details(session)
        if not details:
            ui.notify('No modifications detected', type='info')
            return
        
        with ui.dialog() as dialog, ui.card().classes('min-w-96'):
            # Header
            with ui.row().classes('w-full items-center justify-between mb-4'):
                ui.label('Modifications from Preset').classes('text-lg font-bold')
                ui.button(icon='close', on_click=dialog.close).props('flat round dense')
            
            # Preset name
            ui.label(f'Preset: {preset["name"]}').classes('text-sm text-gray-500 mb-2')
            
            ui.separator()
            
            # Modification list
            with ui.column().classes('w-full gap-1 my-2'):
                for detail in details:
                    with ui.row().classes('w-full items-center gap-2'):
                        ui.icon('edit', size='xs').classes('text-orange-500')
                        ui.label(detail).classes('text-sm font-mono')
            
            ui.separator()
            
            # Actions
            with ui.row().classes('w-full justify-end gap-2 mt-2'):
                ui.button(
                    'Reset All',
                    icon='refresh',
                    on_click=lambda: self._reset_and_close(session.id, dialog)
                ).props('color=primary')
                ui.button('Close', on_click=dialog.close).props('flat')
        
        dialog.open()
    
    async def _reset_and_close(self, session_id: str, dialog) -> None:
        """Reset to preset and close dialog."""
        await self.handlers.reset_session_to_preset(session_id)
        dialog.close()