# # app/screens/batch/components/batch_table.py
# from nicegui import ui
# import json

# class BatchTable:
#     """Batch table component with complete field lists."""
    
#     def __init__(self, ctx, state, container):
#         self.ctx = ctx
#         self.state = state
#         self.container = container
#         self.table = None
#         self.on_data_change = None
        
#     # app/screens/batch/components/batch_table.py
#     def get_columns(self):
#         """Get columns based on view mode - ONLY required fields."""
#         if self.state.view_mode == 'inputs':
#             return [
#                 {'name': 'select', 'label': '', 'field': 'select', 'align': 'center'},
#                 {'name': 'status', 'label': 'Status', 'field': 'status', 'align': 'center'},
#                 {'name': 'file', 'label': 'File', 'field': 'filename', 'align': 'left'},
#                 {'name': 'pipe_type', 'label': 'Pipe Type', 'field': 'pipe_type', 'align': 'center'},
#                 {'name': 'od', 'label': 'OD (in)', 'field': 'external_diameter_in', 'align': 'center'},
#                 {'name': 'id', 'label': 'ID (in)', 'field': 'internal_diameter_in', 'align': 'center'},
#                 {'name': 'wall', 'label': 'Wall (in)', 'field': 'nominal_wall_in', 'align': 'center'},
#                 {'name': 'corr_rate', 'label': 'Corr Rate (mm per year)', 'field': 'corrosion_rate_lml_mm_per_yr', 'align': 'center'},
#                 {'name': 'years', 'label': 'Years', 'field': 'years_service', 'align': 'center'},
#                 {'name': 's_mm', 'label': 'S (mm)', 'field': 's_mm', 'align': 'center'},
#                 {'name': 'mode', 'label': 'Mode', 'field': 'mode', 'align': 'center'},
#                 {'name': 'action', 'label': '', 'field': 'action', 'align': 'center'}
#             ]
#         else:  # results view
#             return [
#                 {'name': 'select', 'label': '', 'field': 'select', 'align': 'center'},
#                 {'name': 'status', 'label': 'Status', 'field': 'status', 'align': 'center'},
#                 {'name': 'file', 'label': 'File', 'field': 'filename', 'align': 'left'},
#                 {'name': 'collapse_rl', 'label': 'Collapse RL', 'field': 'collapse_rl', 'align': 'center'},
#                 {'name': 'burst_rl', 'label': 'Burst RL', 'field': 'burst_rl', 'align': 'center'},
#                 {'name': 'cf_bottom_rl', 'label': 'CF Bottom RL', 'field': 'cf_bottom_rl', 'align': 'center'},
#                 {'name': 'cf_top_rl', 'label': 'CF Top RL', 'field': 'cf_top_rl', 'align': 'center'},
#                 {'name': 'sensitivity', 'label': 'Sensitivity', 'field': 'sensitivity', 'align': 'center'},
#                 {'name': 'min_rl', 'label': 'Min RL', 'field': 'min_rl', 'align': 'center'},
#                 {'name': 'action', 'label': '', 'field': 'action', 'align': 'center'}
#             ]

#     def build_rows(self):
#         """Build table rows with ONLY required fields."""
#         batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
#         if not batch:
#             return []
        
#         rows = []
#         for item in batch.get('items', []):
#             preset_name = item.get('preset_name', 'default')
#             preset = self.ctx.batch_service.get_preset(self.state.batch_id, preset_name) or {}
            
#             row = {
#                 'id': item['id'],
#                 'select': item['id'] in self.state.selected_items,
#                 'status': item['status'],
#                 'filename': item['filename'][:40],
#                 'action': item['id']
#             }
            
#             if self.state.view_mode == 'inputs':
#                 # Add ONLY the required input fields
#                 row.update({
#                     'pipe_type': preset.get('pipe_type', 'Standard'),
#                     'external_diameter_in': preset.get('external_diameter_in', '-'),
#                     'internal_diameter_in': preset.get('internal_diameter_in', '-'),
#                     'nominal_wall_in': preset.get('nominal_wall_in', '-'),
#                     'corrosion_rate_lml_mm_per_yr': preset.get('corrosion_rate_lml_mm_per_yr', '-'),
#                     'years_service': preset.get('years_service', '-'),
#                     's_mm': preset.get('s_mm', '-'),
#                     'mode': preset.get('mode', 'Global')
#                 })
#             else:
#                 # Results fields
#                 if item.get('results_summary'):
#                     summary = json.loads(item['results_summary']) if isinstance(item['results_summary'], str) else item['results_summary']
#                     row.update({
#                         'collapse_rl': f"{summary.get('collapse_rl', 0):.1f}" if summary.get('collapse_rl') is not None else '-',
#                         'burst_rl': f"{summary.get('burst_rl', 0):.1f}" if summary.get('burst_rl') is not None else '-',
#                         'cf_bottom_rl': f"{summary.get('cf_bottom_rl', 0):.1f}" if summary.get('cf_bottom_rl') is not None else '-',
#                         'cf_top_rl': f"{summary.get('cf_top_rl', 0):.1f}" if summary.get('cf_top_rl') is not None else '-',
#                         'sensitivity': 'Yes' if summary.get('sensitivity_complete') else 'No',
#                         'min_rl': f"{summary.get('min_rl', 0):.1f}" if summary.get('min_rl') is not None else '-'
#                     })
#                 else:
#                     row.update({
#                         'collapse_rl': '-',
#                         'burst_rl': '-',
#                         'cf_bottom_rl': '-',
#                         'cf_top_rl': '-',
#                         'sensitivity': '-',
#                         'min_rl': '-'
#                     })
            
#             rows.append(row)
        
#         return rows
    
#     def _format_rl(self, value):
#         """Format remaining life value."""
#         if value is None:
#             return '-'
#         try:
#             return f"{float(value):.1f}"
#         except:
#             return '-'
    
#     def _format_analyses(self, preset):
#         """Format which analyses are enabled."""
#         analyses = []
#         if preset.get('run_collapse', True):
#             analyses.append('C')
#         if preset.get('run_burst', True):
#             analyses.append('B')
#         if preset.get('run_cf', True):
#             analyses.append('CF')
#         if preset.get('run_sensitivity', False):
#             analyses.append('S')
#         return ','.join(analyses) if analyses else 'None'
    
#     def refresh(self, on_selection_change=None):
#         """Optimized refresh that reuses existing table if possible."""
    
#         # Don't clear if we can update in place
#         if self.table and self.state.view_mode == getattr(self, 'last_view_mode', None):
#             # Just update rows without rebuilding entire table
#             new_rows = self.build_rows()
#             self.table.update_rows(new_rows)
#             return
        
#         # Full rebuild only when view mode changes
#         self.container.clear()
#         self.last_view_mode = self.state.view_mode
        
#         columns = self.get_columns()
#         rows = self.build_rows()
        
#         with self.container:
#             self.table = ui.table(columns=columns, rows=rows).classes('w-full')
            
#             # Checkbox column
#             self.table.add_slot('body-cell-select', '''
#                 <q-td :props="props">
#                     <q-checkbox 
#                         v-model="props.row.select"
#                         @update:model-value="$parent.$emit('toggle', props.row.id)" 
#                     />
#                 </q-td>
#             ''')
            
#             # Status column
#             self.table.add_slot('body-cell-status', '''
#                 <q-td :props="props">
#                     <q-chip :color="props.row.status === 'complete' ? 'green' : 
#                                    props.row.status === 'error' ? 'red' : 'grey'" 
#                             size="sm">{{ props.row.status }}</q-chip>
#                 </q-td>
#             ''')
            
#             # Action column
#             # self.table.add_slot('body-cell-action', '''
#             #     <q-td :props="props">
#             #         <q-btn icon="visibility" flat dense round 
#             #             @click="$parent.$emit('view', props.row.action)" />
#             #         <q-btn icon="delete" flat dense round 
#             #             @click="$parent.$emit('delete', props.row.action)" 
#             #             color="red" />
#             #     </q-td>
#             # ''')
#             self.table.add_slot('body-cell-action', '''
#                 <q-td :props="props">
#                     <q-btn icon="visibility" flat dense round 
#                         @click="$parent.$emit('view', props.row.action)" 
#                         color="primary">
#                         <q-tooltip>View/Edit</q-tooltip>
#                     </q-btn>
#                     <q-btn icon="delete" flat dense round 
#                         @click="$parent.$emit('delete', props.row.action)" 
#                         color="red"
#                         class="q-ml-sm">
#                         <q-tooltip>Remove from batch</q-tooltip>
#                     </q-btn>
#                 </q-td>
#             ''')
                        
#             # Event handlers
#             if on_selection_change:
#                 self.table.on('toggle', lambda e: on_selection_change(e.args))
            
#             self.table.on('view', lambda e: self.view_item(e.args))
#             self.table.on('delete', lambda e: self.delete_item(e.args)) 
    
#     def view_item(self, item_id):
#         """Open item in detailed view."""
#         session_id = self.ctx.batch_service.open_batch_item_in_session(
#             self.state.batch_id, item_id
#         )
#         ui.navigate.to(f'/corrosion/lml/session/{session_id}/calc')

#     def delete_item(self, item_id):
#         """Handle deletion of a batch item."""
#         batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
#         item = next((i for i in batch.get('items', []) if i['id'] == item_id), None)
        
#         if not item:
#             return
        
#         # Create confirmation dialog
#         with ui.dialog() as dialog, ui.card():
#             ui.label(f'Remove "{item["filename"]}" from batch?').classes('text-lg')
#             ui.label('This action cannot be undone.').classes('text-sm text-gray-600')
            
#             with ui.row().classes('gap-2 mt-4'):
#                 ui.button('Cancel', on_click=dialog.close).props('flat')
#                 ui.button(
#                     'Remove', 
#                     on_click=lambda: self.confirm_delete(item_id, dialog)
#                 ).props('color=red')
        
#         dialog.open()

#     def confirm_delete(self, item_id, dialog):
#         """Confirm and execute deletion."""
#         try:
#             self.ctx.batch_service.remove_batch_item(self.state.batch_id, item_id)
            
#             # Remove from selected items if it was selected
#             if item_id in self.state.selected_items:
#                 self.state.selected_items.remove(item_id)
            
#             dialog.close()
#             ui.notify('File removed from batch', type='positive')
            
#             if self.on_data_change:
#                 self.on_data_change()  # This will call refresh_all()
#             else:
#                 # Fallback to just refreshing the table
#                 self.refresh()

#         except Exception as e:
#             ui.notify(f'Error removing file: {str(e)}', type='negative')

























# # app/screens/batch/components/batch_table.py
# from nicegui import ui
# import json

# class BatchTable:
#     """Enhanced batch table with preset display and tooltips."""
    
#     def __init__(self, ctx, state, container):
#         self.ctx = ctx
#         self.state = state
#         self.container = container
#         self.table = None
#         self.on_data_change = None
        
#     def get_columns(self):
#         """Get columns based on view mode with configuration display."""
#         if self.state.view_mode == 'inputs':
#             return [
#                 {'name': 'select', 'label': '', 'field': 'select', 'align': 'center'},
#                 {'name': 'status', 'label': 'Status', 'field': 'status', 'align': 'center'},
#                 {'name': 'file', 'label': 'File', 'field': 'filename', 'align': 'left'},
#                 {'name': 'config', 'label': 'Configuration', 'field': 'configuration', 'align': 'left'},  # NEW
#                 {'name': 'pipe_config', 'label': 'Pipe Type', 'field': 'pipe_configuration', 'align': 'center'},  # NEW - actual pipe type
#                 {'name': 'od', 'label': 'OD (in)', 'field': 'external_diameter_in', 'align': 'center'},
#                 {'name': 'wall', 'label': 'Wall (in)', 'field': 'nominal_wall_in', 'align': 'center'},
#                 {'name': 'corr_rate', 'label': 'Corr Rate', 'field': 'corrosion_rate_lml_mm_per_yr', 'align': 'center'},
#                 {'name': 'tension', 'label': 'Tension (kips)', 'field': 'axial_tension_kips', 'align': 'center'},  # NEW
#                 {'name': 'years', 'label': 'Years', 'field': 'years_service', 'align': 'center'},
#                 {'name': 'mode', 'label': 'Mode', 'field': 'mode', 'align': 'center'},
#                 {'name': 'action', 'label': '', 'field': 'action', 'align': 'center'}
#             ]
#         else:  # results view
#             return [
#                 {'name': 'select', 'label': '', 'field': 'select', 'align': 'center'},
#                 {'name': 'status', 'label': 'Status', 'field': 'status', 'align': 'center'},
#                 {'name': 'file', 'label': 'File', 'field': 'filename', 'align': 'left'},
#                 {'name': 'config', 'label': 'Configuration', 'field': 'configuration', 'align': 'left'},  # NEW
#                 {'name': 'collapse_rl', 'label': 'Collapse RL', 'field': 'collapse_rl', 'align': 'center'},
#                 {'name': 'burst_rl', 'label': 'Burst RL', 'field': 'burst_rl', 'align': 'center'},
#                 {'name': 'cf_bottom_rl', 'label': 'CF Bottom RL', 'field': 'cf_bottom_rl', 'align': 'center'},
#                 {'name': 'cf_top_rl', 'label': 'CF Top RL', 'field': 'cf_top_rl', 'align': 'center'},
#                 {'name': 'sensitivity', 'label': 'Sensitivity', 'field': 'sensitivity', 'align': 'center'},
#                 {'name': 'min_rl', 'label': 'Min RL', 'field': 'min_rl', 'align': 'center'},
#                 {'name': 'action', 'label': '', 'field': 'action', 'align': 'center'}
#             ]

#     def build_rows(self):
#         """Build table rows with configuration display."""
#         batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
#         if not batch:
#             return []
        
#         rows = []
#         for item in batch.get('items', []):
#             preset_name = item.get('preset_name', 'default')
#             preset = self.ctx.batch_service.get_preset(self.state.batch_id, preset_name) or {}
            
#             row = {
#                 'id': item['id'],
#                 'select': item['id'] in self.state.selected_items,
#                 'status': item['status'],
#                 'filename': item['filename'][:30],  # Shortened to make room
#                 'action': item['id'],
#                 'preset_data': preset  # Store full preset for tooltip
#             }
            
#             # Add configuration display
#             if preset.get('riser_model'):
#                 config = preset.get('riser_model', '')
#                 if preset.get('pipe_configuration'):
#                     config += f" - {preset['pipe_configuration']}"
#                 if preset.get('joint_type'):
#                     config += f" ({preset['joint_type']})"
#                 row['configuration'] = config[:25]  # Truncate if too long
#             else:
#                 row['configuration'] = 'Default'
            
#             # Show actual pipe configuration, not calc engine type
#             row['pipe_configuration'] = preset.get('pipe_configuration', preset.get('pipe_type', '-'))
            
#             if self.state.view_mode == 'inputs':
#                 # Add input fields
#                 row.update({
#                     'external_diameter_in': f"{preset.get('external_diameter_in', '-'):.2f}" if isinstance(preset.get('external_diameter_in'), (int, float)) else '-',
#                     'nominal_wall_in': f"{preset.get('nominal_wall_in', '-'):.3f}" if isinstance(preset.get('nominal_wall_in'), (int, float)) else '-',
#                     'corrosion_rate_lml_mm_per_yr': f"{preset.get('corrosion_rate_lml_mm_per_yr', '-'):.3f}" if isinstance(preset.get('corrosion_rate_lml_mm_per_yr'), (int, float)) else '-',
#                     'axial_tension_kips': f"{preset.get('axial_tension_kips', '-'):.0f}" if isinstance(preset.get('axial_tension_kips'), (int, float)) else '-',
#                     'years_service': f"{preset.get('years_service', '-'):.1f}" if isinstance(preset.get('years_service'), (int, float)) else '-',
#                     's_mm': preset.get('s_mm', '-'),
#                     'mode': preset.get('mode', 'Global')
#                 })
#             else:
#                 # Results fields
#                 if item.get('results_summary'):
#                     summary = json.loads(item['results_summary']) if isinstance(item['results_summary'], str) else item['results_summary']
#                     row.update({
#                         'collapse_rl': f"{summary.get('collapse_rl', 0):.1f}" if summary.get('collapse_rl') is not None else '-',
#                         'burst_rl': f"{summary.get('burst_rl', 0):.1f}" if summary.get('burst_rl') is not None else '-',
#                         'cf_bottom_rl': f"{summary.get('cf_bottom_rl', 0):.1f}" if summary.get('cf_bottom_rl') is not None else '-',
#                         'cf_top_rl': f"{summary.get('cf_top_rl', 0):.1f}" if summary.get('cf_top_rl') is not None else '-',
#                         'sensitivity': 'Yes' if summary.get('sensitivity_complete') else 'No',
#                         'min_rl': f"{summary.get('min_rl', 0):.1f}" if summary.get('min_rl') is not None else '-'
#                     })
#                 else:
#                     row.update({
#                         'collapse_rl': '-',
#                         'burst_rl': '-',
#                         'cf_bottom_rl': '-',
#                         'cf_top_rl': '-',
#                         'sensitivity': '-',
#                         'min_rl': '-'
#                     })
            
#             rows.append(row)
        
#         return rows
    
#     def refresh(self, on_selection_change=None):
#         """Refresh table with enhanced display."""
#         # Don't clear if we can update in place
#         if self.table and self.state.view_mode == getattr(self, 'last_view_mode', None):
#             new_rows = self.build_rows()
#             self.table.update_rows(new_rows)
#             return
        
#         # Full rebuild only when view mode changes
#         self.container.clear()
#         self.last_view_mode = self.state.view_mode
        
#         columns = self.get_columns()
#         rows = self.build_rows()
        
#         with self.container:
#             self.table = ui.table(columns=columns, rows=rows).classes('w-full')
            
#             # Checkbox column
#             self.table.add_slot('body-cell-select', '''
#                 <q-td :props="props">
#                     <q-checkbox 
#                         v-model="props.row.select"
#                         @update:model-value="$parent.$emit('toggle', props.row.id)" 
#                     />
#                 </q-td>
#             ''')
            
#             # Status column with color coding
#             self.table.add_slot('body-cell-status', '''
#                 <q-td :props="props">
#                     <q-chip :color="props.row.status === 'complete' ? 'green' : 
#                                    props.row.status === 'error' ? 'red' : 
#                                    props.row.status === 'processing' ? 'blue' : 'grey'" 
#                             size="sm">{{ props.row.status }}</q-chip>
#                 </q-td>
#             ''')
            
#             # Configuration column with tooltip showing all values
#             self.table.add_slot('body-cell-config', '''
#                 <q-td :props="props">
#                     <div>
#                         {{ props.row.configuration }}
#                         <q-tooltip v-if="props.row.configuration !== 'Default'" 
#                                    class="bg-indigo-8" 
#                                    anchor="center left" 
#                                    self="center right"
#                                    :offset="[10, 0]"
#                                    max-width="400px">
#                             <div class="text-xs">
#                                 <div v-if="props.row.preset_data" class="q-gutter-xs">
#                                     <div class="text-weight-bold q-mb-sm">Applied Configuration:</div>
#                                     <div v-if="props.row.preset_data.riser_model">
#                                         Model: {{ props.row.preset_data.riser_model }}
#                                     </div>
#                                     <div v-if="props.row.preset_data.pipe_configuration">
#                                         Pipe: {{ props.row.preset_data.pipe_configuration }}
#                                     </div>
#                                     <div v-if="props.row.preset_data.joint_type">
#                                         Joint: {{ props.row.preset_data.joint_type }}
#                                     </div>
#                                     <q-separator class="q-my-xs" dark />
#                                     <div>OD: {{ props.row.preset_data.external_diameter_in || '-' }} in</div>
#                                     <div>ID: {{ props.row.preset_data.internal_diameter_in || '-' }} in</div>
#                                     <div>Wall: {{ props.row.preset_data.nominal_wall_in || '-' }} in</div>
#                                     <div>Corr Rate: {{ props.row.preset_data.corrosion_rate_lml_mm_per_yr || '-' }} mm/yr</div>
#                                     <div>Axial Tension: {{ props.row.preset_data.axial_tension_kips || '-' }} kips</div>
#                                     <div>Top Pressure: {{ props.row.preset_data.top_internal_pressure_psi || '-' }} psi</div>
#                                     <q-separator class="q-my-xs" dark />
#                                     <div class="text-caption">Hover over values to see more details</div>
#                                 </div>
#                             </div>
#                         </q-tooltip>
#                     </div>
#                 </q-td>
#             ''')
            
#             # Action column with view/delete
#             self.table.add_slot('body-cell-action', '''
#                 <q-td :props="props">
#                     <q-btn icon="visibility" flat dense round 
#                         @click="$parent.$emit('view', props.row.action)" 
#                         color="primary">
#                         <q-tooltip>View/Edit Details</q-tooltip>
#                     </q-btn>
#                     <q-btn icon="info" flat dense round 
#                         @click="$parent.$emit('info', props.row.action)" 
#                         color="indigo"
#                         class="q-ml-sm">
#                         <q-tooltip>Show All Parameters</q-tooltip>
#                     </q-btn>
#                     <q-btn icon="delete" flat dense round 
#                         @click="$parent.$emit('delete', props.row.action)" 
#                         color="red"
#                         class="q-ml-sm">
#                         <q-tooltip>Remove from batch</q-tooltip>
#                     </q-btn>
#                 </q-td>
#             ''')
            
#             # Event handlers
#             if on_selection_change:
#                 self.table.on('toggle', lambda e: on_selection_change(e.args))
            
#             self.table.on('view', lambda e: self.view_item(e.args))
#             self.table.on('delete', lambda e: self.delete_item(e.args))
#             self.table.on('info', lambda e: self.show_item_details(e.args))
    
#     def show_item_details(self, item_id):
#         """Show detailed preset information in a dialog."""
#         batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
#         item = next((i for i in batch.get('items', []) if i['id'] == item_id), None)
        
#         if not item:
#             return
        
#         preset_name = item.get('preset_name', 'default')
#         preset = self.ctx.batch_service.get_preset(self.state.batch_id, preset_name) or {}
        
#         with ui.dialog() as dialog, ui.card().classes('w-[600px]'):
#             with ui.row().classes('items-center justify-between mb-4 w-full'):
#                 ui.label(f'Parameters: {item["filename"]}').classes('text-lg font-semibold')
#                 ui.button(icon='close', on_click=dialog.close).props('flat round dense')
            
#             # Configuration header
#             if preset.get('configuration'):
#                 ui.chip(preset['configuration'], color='indigo').props('outline')
            
#             # Organized parameter display
#             with ui.tabs().classes('w-full') as tabs:
#                 geometry_tab = ui.tab('Geometry')
#                 loads_tab = ui.tab('Loads')
#                 analysis_tab = ui.tab('Analysis')
            
#             with ui.tab_panels(tabs, value=geometry_tab).classes('w-full'):
#                 with ui.tab_panel(geometry_tab):
#                     with ui.grid(columns=2).classes('gap-4 p-4'):
#                         ui.label('External Diameter:').classes('font-medium')
#                         ui.label(f"{preset.get('external_diameter_in', '-')} in")
                        
#                         ui.label('Internal Diameter:').classes('font-medium')
#                         ui.label(f"{preset.get('internal_diameter_in', '-')} in")
                        
#                         ui.label('Wall Thickness:').classes('font-medium')
#                         ui.label(f"{preset.get('nominal_wall_in', '-')} in")
                        
#                         ui.label('Corrosion Rate:').classes('font-medium')
#                         ui.label(f"{preset.get('corrosion_rate_lml_mm_per_yr', '-')} mm/yr")
                        
#                         ui.label('Years in Service:').classes('font-medium')
#                         ui.label(f"{preset.get('years_service', '-')} years")
                        
#                         ui.label('Spacing (s):').classes('font-medium')
#                         ui.label(f"{preset.get('s_mm', '-')} mm")
                
#                 with ui.tab_panel(loads_tab):
#                     with ui.column().classes('p-4 gap-4'):
#                         ui.label('Collapse Location').classes('font-semibold')
#                         with ui.grid(columns=2).classes('gap-4'):
#                             ui.label('Axial Tension:').classes('font-medium')
#                             ui.label(f"{preset.get('axial_tension_kips', '-')} kips")
                            
#                             ui.label('Bending M(y):').classes('font-medium')
#                             ui.label(f"{preset.get('bending_my_ft_kips', '-')} ft-kips")
                        
#                         ui.separator()
                        
#                         ui.label('Top Location (Von Mises)').classes('font-semibold')
#                         with ui.grid(columns=2).classes('gap-4'):
#                             ui.label('Tension:').classes('font-medium')
#                             ui.label(f"{preset.get('von_mises_top_tension_kips', '-')} kips")
                            
#                             ui.label('Bending:').classes('font-medium')
#                             ui.label(f"{preset.get('von_mises_top_bending_ft_kips', '-')} ft-kips")
                            
#                             ui.label('Pressure:').classes('font-medium')
#                             ui.label(f"{preset.get('top_internal_pressure_psi', '-')} psi")
                        
#                         ui.separator()
                        
#                         ui.label('Bottom Location (Von Mises)').classes('font-semibold')
#                         with ui.grid(columns=2).classes('gap-4'):
#                             ui.label('Tension:').classes('font-medium')
#                             ui.label(f"{preset.get('von_mises_bottom_tension_kips', '-')} kips")
                            
#                             ui.label('Bending:').classes('font-medium')
#                             ui.label(f"{preset.get('von_mises_bottom_bending_ft_kips', '-')} ft-kips")
                            
#                             ui.label('Pressure:').classes('font-medium')
#                             ui.label(f"{preset.get('von_mises_bottom_pressure_psi', '-')} psi")
                
#                 with ui.tab_panel(analysis_tab):
#                     with ui.grid(columns=2).classes('gap-4 p-4'):
#                         ui.label('Analysis Mode:').classes('font-medium')
#                         ui.label(preset.get('mode', 'Global'))
                        
#                         ui.label('Run Burst:').classes('font-medium')
#                         ui.icon('check' if preset.get('run_burst', True) else 'close').classes('text-green' if preset.get('run_burst', True) else 'text-gray')
                        
#                         ui.label('Run Collapse:').classes('font-medium')
#                         ui.icon('check' if preset.get('run_collapse', True) else 'close').classes('text-green' if preset.get('run_collapse', True) else 'text-gray')
                        
#                         ui.label('Run CF Bottom:').classes('font-medium')
#                         ui.icon('check' if preset.get('run_cf_bottom', True) else 'close').classes('text-green' if preset.get('run_cf_bottom', True) else 'text-gray')
                        
#                         ui.label('Run CF Top:').classes('font-medium')
#                         ui.icon('check' if preset.get('run_cf_top', True) else 'close').classes('text-green' if preset.get('run_cf_top', True) else 'text-gray')
                        
#                         ui.label('Sensitivity Analysis:').classes('font-medium')
#                         ui.icon('check' if preset.get('run_cf_sensitivity', False) else 'close').classes('text-green' if preset.get('run_cf_sensitivity', False) else 'text-gray')
        
#         dialog.open()
    
#     def view_item(self, item_id):
#         """Open item in detailed view."""
#         session_id = self.ctx.batch_service.open_batch_item_in_session(
#             self.state.batch_id, item_id
#         )
#         ui.navigate.to(f'/corrosion/lml/session/{session_id}/calc')

#     def delete_item(self, item_id):
#         """Handle deletion of a batch item."""
#         batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
#         item = next((i for i in batch.get('items', []) if i['id'] == item_id), None)
        
#         if not item:
#             return
        
#         with ui.dialog() as dialog, ui.card():
#             ui.label(f'Remove "{item["filename"]}" from batch?').classes('text-lg')
#             ui.label('This action cannot be undone.').classes('text-sm text-gray-600')
            
#             with ui.row().classes('gap-2 mt-4'):
#                 ui.button('Cancel', on_click=dialog.close).props('flat')
#                 ui.button(
#                     'Remove', 
#                     on_click=lambda: self.confirm_delete(item_id, dialog)
#                 ).props('color=red')
        
#         dialog.open()

#     def confirm_delete(self, item_id, dialog):
#         """Confirm and execute deletion."""
#         try:
#             self.ctx.batch_service.remove_batch_item(self.state.batch_id, item_id)
            
#             if item_id in self.state.selected_items:
#                 self.state.selected_items.remove(item_id)
            
#             dialog.close()
#             ui.notify('File removed from batch', type='positive')
            
#             if self.on_data_change:
#                 self.on_data_change()
#             else:
#                 self.refresh()

#         except Exception as e:
#             ui.notify(f'Error removing file: {str(e)}', type='negative')











# # app/screens/batch/components/batch_table.py
# from nicegui import ui
# import json

# class BatchTable:
#     """Enhanced batch table with preset display and tooltips."""
    
#     def __init__(self, ctx, state, container):
#         self.ctx = ctx
#         self.state = state
#         self.container = container
#         self.table = None
#         self.on_data_change = None
#         self.on_selection_change = None

#     def get_columns(self):
#         """Get columns based on view mode - simplified column set."""
#         if self.state.view_mode == 'inputs':
#             return [
#                 {'name': 'select', 'label': '', 'field': 'select', 'align': 'center'},
#                 {'name': 'status', 'label': 'Status', 'field': 'status', 'align': 'center'},
#                 {'name': 'file', 'label': 'File', 'field': 'filename', 'align': 'left'},
#                 {'name': 'config', 'label': 'Configuration', 'field': 'configuration', 'align': 'left'},
#                 {'name': 'id', 'label': 'ID (in)', 'field': 'internal_diameter_in', 'align': 'center'},
#                 {'name': 'od', 'label': 'OD (in)', 'field': 'external_diameter_in', 'align': 'center'},
#                 {'name': 'thickness', 'label': 'Thickness (in)', 'field': 'nominal_wall_in', 'align': 'center'},
#                 {'name': 'corr_rate', 'label': 'Corr Rate', 'field': 'corrosion_rate_lml_mm_per_yr', 'align': 'center'},
#                 {'name': 'min_real', 'label': 'Min Real (mm)', 'field': 'minimum_real_value_mm', 'align': 'center'},
#                 {'name': 'start_col', 'label': 'Start Col', 'field': 'start_column', 'align': 'center'},
#                 # {'name': 'mode', 'label': 'Mode', 'field': 'mode', 'align': 'center'},
#                 {'name': 's_mm', 'label': 's (mm)', 'field': 's_mm', 'align': 'center'},
#                 {'name': 'action', 'label': '', 'field': 'action', 'align': 'center'}
#             ]
#         else:  # results view
#             return [
#                 {'name': 'select', 'label': '', 'field': 'select', 'align': 'center'},
#                 {'name': 'status', 'label': 'Status', 'field': 'status', 'align': 'center'},
#                 {'name': 'file', 'label': 'File', 'field': 'filename', 'align': 'left'},
#                 {'name': 'config', 'label': 'Configuration', 'field': 'configuration', 'align': 'left'},
#                 {'name': 'collapse_rl', 'label': 'Collapse RL', 'field': 'collapse_rl', 'align': 'center'},
#                 {'name': 'burst_rl', 'label': 'Burst RL', 'field': 'burst_rl', 'align': 'center'},
#                 {'name': 'cf_bottom_rl', 'label': 'CF Bottom RL', 'field': 'cf_bottom_rl', 'align': 'center'},
#                 {'name': 'cf_top_rl', 'label': 'CF Top RL', 'field': 'cf_top_rl', 'align': 'center'},
#                 {'name': 'sensitivity', 'label': 'Sensitivity', 'field': 'sensitivity', 'align': 'center'},
#                 {'name': 'min_rl', 'label': 'Min RL', 'field': 'min_rl', 'align': 'center'},
#                 {'name': 'action', 'label': '', 'field': 'action', 'align': 'center'}
#             ]

#     def build_rows(self):
#         """Build table rows with configuration display."""
#         batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
#         if not batch:
#             return []
        
#         rows = []
#         for item in batch.get('items', []):
#             preset_name = item.get('preset_name', 'default')
#             preset = self.ctx.batch_service.get_preset(self.state.batch_id, preset_name) or {}
            
#             row = {
#                 'id': item['id'],
#                 'select': item['id'] in self.state.selected_items,
#                 'status': item['status'],
#                 'filename': item['filename'][:30],  # Shortened to make room
#                 'action': item['id'],
#                 'preset_data': preset  # Store full preset for tooltip
#             }
            
#             # Add configuration display
#             # if preset.get('riser_model'):
#             #     config = preset.get('riser_model', '')
#             #     if preset.get('pipe_type'):
#             #         config += f" - {preset['pipe_type']}"
#             #     if preset.get('joint_type'):
#             #         config += f" ({preset['joint_type']})"
#             #     row['configuration'] = config[:30]  # Truncate if too long
#             # else:
#             #     row['configuration'] = 'Default'
#             row['configuration'] = preset.get('config_display', 'Custom')[:30]
            
#             if self.state.view_mode == 'inputs':
#                 # Add input fields with the ones specified
#                 # Handle corrosion rate as a string to avoid the int conversion issue
#                 corr_rate = preset.get('corrosion_rate_lml_mm_per_yr', '-')
#                 if isinstance(corr_rate, (int, float)):
#                     row['corrosion_rate_lml_mm_per_yr'] = f"{corr_rate:.3f}"
#                 else:
#                     row['corrosion_rate_lml_mm_per_yr'] = str(corr_rate)
                    
#                 row.update({
#                     'internal_diameter_in': f"{preset.get('internal_diameter_in', '-'):.2f}" if isinstance(preset.get('internal_diameter_in'), (int, float)) else '-',
#                     'external_diameter_in': f"{preset.get('external_diameter_in', '-'):.2f}" if isinstance(preset.get('external_diameter_in'), (int, float)) else '-',
#                     'nominal_wall_in': f"{preset.get('nominal_wall_in', '-'):.3f}" if isinstance(preset.get('nominal_wall_in'), (int, float)) else '-',
#                     # 'corrosion_rate_lml_mm_per_yr': f"{preset.get('corrosion_rate_lml_mm_per_yr', '-'):.3f}" if isinstance(preset.get('corrosion_rate_lml_mm_per_yr'), (int, float)) else '-',
#                     'start_column': str(preset.get('start_column', '-')),
#                     # 'mode': preset.get('mode', 'Global'),
#                     'minimum_real_value_mm': f"{preset.get('minimum_real_value_mm', '-'):.3f}" if isinstance(preset.get('minimum_real_value_mm'), (int, float)) else '-',
#                     's_mm': f"{preset.get('s_mm', '-'):.1f}" if isinstance(preset.get('s_mm'), (int, float)) else '-',
#                 })
#             else:
#                 # Results fields
#                 if item.get('results_summary'):
#                     summary = json.loads(item['results_summary']) if isinstance(item['results_summary'], str) else item['results_summary']
#                     row.update({
#                         'collapse_rl': f"{summary.get('collapse_rl', 0):.1f}" if summary.get('collapse_rl') is not None else '-',
#                         'burst_rl': f"{summary.get('burst_rl', 0):.1f}" if summary.get('burst_rl') is not None else '-',
#                         'cf_bottom_rl': f"{summary.get('cf_bottom_rl', 0):.1f}" if summary.get('cf_bottom_rl') is not None else '-',
#                         'cf_top_rl': f"{summary.get('cf_top_rl', 0):.1f}" if summary.get('cf_top_rl') is not None else '-',
#                         'sensitivity': 'Yes' if summary.get('sensitivity_complete') else 'No',
#                         'min_rl': f"{summary.get('min_rl', 0):.1f}" if summary.get('min_rl') is not None else '-'
#                     })
#                 else:
#                     row.update({
#                         'collapse_rl': '-',
#                         'burst_rl': '-',
#                         'cf_bottom_rl': '-',
#                         'cf_top_rl': '-',
#                         'sensitivity': '-',
#                         'min_rl': '-'
#                     })
            
#             rows.append(row)
        
#         return rows
    
#     # def refresh(self, on_selection_change=None):
#     #     """Refresh table with enhanced display."""
#     #     # # Don't clear if we can update in place
#     #     # if self.table and self.state.view_mode == getattr(self, 'last_view_mode', None):
#     #     #     new_rows = self.build_rows()
#     #     #     self.table.update_rows(new_rows)
#     #     #     return
        
#     #     # # Full rebuild only when view mode changes
#     #     # self.container.clear()
#     #     # self.last_view_mode = self.state.view_mode
        
#     #     columns = self.get_columns()
#     #     rows = self.build_rows()
        
#     #     # Calculate selection state for header checkbox
#     #     selected_count = sum(1 for row in rows if row.get('select'))
#     #     total_count = len(rows)

#     #     # Add selection state to the select column
#     #     for col in columns:
#     #         if col['name'] == 'select':
#     #             col['all_selected'] = selected_count == total_count and total_count > 0
#     #             col['some_selected'] = 0 < selected_count < total_count
                
#     #     if self.table and self.state.view_mode == getattr(self, 'last_view_mode', None):
#     #         # Update rows only - for selections we need full rebuild
#     #         # So just update the columns list and rows
#     #         self.table.columns = columns
#     #         self.table.update_rows(rows)
#     #         self.table.update()  # Force UI update
#     #         return
        
#     #     # Full rebuild when view mode changes
#     #     self.container.clear()
#     #     self.last_view_mode = self.state.view_mode
        
#     #     with self.container:
#     #         self.table = ui.table(columns=columns, rows=rows).classes('w-full')
            
#     #         # Checkbox column
#     #         # self.table.add_slot('body-cell-select', '''
#     #         #     <q-td :props="props">
#     #         #         <q-checkbox 
#     #         #             v-model="props.row.select"
#     #         #             @update:model-value="$parent.$emit('toggle', props.row.id)" 
#     #         #         />
#     #         #     </q-td>
#     #         # ''')
#     #         # Header checkbox with tri-state
#     #         # self.table.add_slot('header-cell-select', '''
#     #         #     <q-th :props="props" auto-width>
#     #         #         <q-checkbox 
#     #         #             :model-value="(() => {
#     #         #                 const selected = props.rows.filter(r => r.select).length;
#     #         #                 const total = props.rows.length;
#     #         #                 if (selected === 0) return false;
#     #         #                 if (selected === total) return true;
#     #         #                 return null;
#     #         #             })()"
#     #         #             :indeterminate-value="null"
#     #         #             @update:model-value="$parent.$emit('select-all', $event)"
#     #         #         />
#     #         #     </q-th>
#     #         # ''')
            
#     #         # Add header checkbox with proper state management
#     #         self.table.add_slot('header-cell-select', '''
#     #             <q-th :props="props" auto-width>
#     #                 <q-checkbox
#     #                     :model-value="props.col.all_selected"
#     #                     :indeterminate="props.col.some_selected"
#     #                     @update:model-value="$parent.$emit('select-all', $event)"
#     #                 />
#     #             </q-th>
#     #         ''')
            
#     #         self.table.add_slot('body-cell-select', '''
#     #             <q-td :props="props">
#     #                 <q-checkbox 
#     #                     v-model="props.row.select"
#     #                     @update:model-value="$parent.$emit('toggle', props.row.id)" 
#     #                 />
#     #             </q-td>
#     #         ''')


                        
#     #         # # Status column with color coding
#     #         # self.table.add_slot('body-cell-status', '''
#     #         #     <q-td :props="props">
#     #         #         <q-chip :color="props.row.status === 'complete' ? 'green' : 
#     #         #                        props.row.status === 'error' ? 'red' : 
#     #         #                        props.row.status === 'processing' ? 'blue' : 'grey'" 
#     #         #                 size="sm">{{ props.row.status }}</q-chip>
#     #         #     </q-td>
#     #         # ''')

#     #         # Enhanced status column with icons and better styling
#     #         self.table.add_slot('body-cell-status', '''
#     #             <q-td :props="props">
#     #                 <q-chip 
#     #                     :color="props.row.status === 'complete' ? 'green' : 
#     #                         props.row.status === 'error' ? 'red' : 
#     #                         props.row.status === 'processing' ? 'blue' : 
#     #                         props.row.status === 'pending' ? 'orange' : 'grey'" 
#     #                     text-color="white"
#     #                     size="sm"
#     #                     class="font-medium">
#     #                     {{ props.row.status.toUpperCase() }}
#     #                 </q-chip>
#     #             </q-td>
#     #         ''')
            
#     #         self.table.add_slot('body-cell-corr_rate', '''
#     #             <q-td :props="props" class="cursor-pointer">
#     #                 <div v-if="!props.row.editing_corr" 
#     #                     @click="props.row.editing_corr = true"
#     #                     class="hover:bg-blue-50 px-2 py-1 rounded transition-colors">
#     #                     {{ props.row.corrosion_rate_lml_mm_per_yr }}
#     #                     <q-icon name="edit" size="14px" class="q-ml-xs text-grey-6" />
#     #                     <q-tooltip>Click to edit</q-tooltip>
#     #                 </div>
#     #                 <q-input 
#     #                     v-else
#     #                     v-model.number="props.row.corrosion_rate_lml_mm_per_yr"
#     #                     dense
#     #                     outlined
#     #                     type="number"
#     #                     step="0.001"
#     #                     suffix="mm/yr"
#     #                     @blur="$parent.$emit('update-corr', {id: props.row.id, value: props.row.corrosion_rate_lml_mm_per_yr}); props.row.editing_corr = false"
#     #                     @keyup.enter="$parent.$emit('update-corr', {id: props.row.id, value: props.row.corrosion_rate_lml_mm_per_yr}); props.row.editing_corr = false"
#     #                     @keyup.escape="props.row.editing_corr = false"
#     #                     autofocus
#     #                     input-class="text-center"
#     #                     style="width: 150px; min-width: 150px"
#     #                 >
#     #                 </q-input>
#     #             </q-td>
#     #         ''')
            
#     #         # Configuration column with tooltip showing all values
#     #         self.table.add_slot('body-cell-config', '''
#     #             <q-td :props="props">
#     #                 <div>
#     #                     {{ props.row.configuration }}
#     #                     <q-tooltip v-if="props.row.configuration !== 'Default'" 
#     #                                class="bg-indigo-8" 
#     #                                anchor="center left" 
#     #                                self="center right"
#     #                                :offset="[10, 0]"
#     #                                max-width="400px">
#     #                         <div class="text-xs">
#     #                             <div v-if="props.row.preset_data" class="q-gutter-xs">
#     #                                 <div class="text-weight-bold q-mb-sm">Applied Configuration:</div>
#     #                                 <div v-if="props.row.preset_data.riser_model">
#     #                                     Model: {{ props.row.preset_data.riser_model }}
#     #                                 </div>
#     #                                 <div v-if="props.row.preset_data.pipe_type">
#     #                                     Pipe: {{ props.row.preset_data.pipe_type }}
#     #                                 </div>
#     #                                 <div v-if="props.row.preset_data.joint_type">
#     #                                     Joint: {{ props.row.preset_data.joint_type }}
#     #                                 </div>
#     #                                 <q-separator class="q-my-xs" dark />
#     #                                 <div>OD: {{ props.row.preset_data.external_diameter_in || '-' }} in</div>
#     #                                 <div>ID: {{ props.row.preset_data.internal_diameter_in || '-' }} in</div>
#     #                                 <div>Wall: {{ props.row.preset_data.nominal_wall_in || '-' }} in</div>
#     #                                 <div>Corr Rate: {{ props.row.preset_data.corrosion_rate_lml_mm_per_yr || '-' }} mm/yr</div>
#     #                                 <div>Axial Tension: {{ props.row.preset_data.axial_tension_kips || '-' }} kips</div>
#     #                                 <div>Top Pressure: {{ props.row.preset_data.top_internal_pressure_psi || '-' }} psi</div>
#     #                                 <q-separator class="q-my-xs" dark />
#     #                                 <div class="text-caption">Hover over values to see more details</div>
#     #                             </div>
#     #                         </div>
#     #                     </q-tooltip>
#     #                 </div>
#     #             </q-td>
#     #         ''')
            
#     #         # Action column with view/delete
#     #         self.table.add_slot('body-cell-action', '''
#     #             <q-td :props="props">
#     #                 <q-btn icon="visibility" flat dense round 
#     #                     @click="$parent.$emit('view', props.row.action)" 
#     #                     color="primary">
#     #                     <q-tooltip>View/Edit Details</q-tooltip>
#     #                 </q-btn>
#     #                 <q-btn icon="info" flat dense round 
#     #                     @click="$parent.$emit('info', props.row.action)" 
#     #                     color="indigo"
#     #                     class="q-ml-sm">
#     #                     <q-tooltip>Show All Parameters</q-tooltip>
#     #                 </q-btn>
#     #                 <q-btn icon="delete" flat dense round 
#     #                     @click="$parent.$emit('delete', props.row.action)" 
#     #                     color="red"
#     #                     class="q-ml-sm">
#     #                     <q-tooltip>Remove from batch</q-tooltip>
#     #                 </q-btn>
#     #             </q-td>
#     #         ''')
            
#     #         # Event handlers
#     #         if on_selection_change:
#     #             self.table.on('toggle', lambda e: on_selection_change(e.args))
#     #             self.table.on('select-all', lambda e: self.handle_select_all(e.args))
            
#     #         self.table.on('update-corr', lambda e: self.update_corr_rate(e.args))
#     #         self.table.on('view', lambda e: self.view_item(e.args))
#     #         self.table.on('delete', lambda e: self.delete_item(e.args))
#     #         self.table.on('info', lambda e: self.show_item_details(e.args))

#     def refresh(self, on_selection_change=None):
#         """Refresh table with enhanced display."""
#         # Store the callback if provided
#         if on_selection_change is not None:
#             self.on_selection_change = on_selection_change
        
#         # ALWAYS do a full rebuild
#         self.container.clear()
#         self.last_view_mode = self.state.view_mode
        
#         columns = self.get_columns()
#         rows = self.build_rows()
        
#         # Calculate selection state for header checkbox
#         selected_count = sum(1 for row in rows if row.get('select'))
#         total_count = len(rows)
        
#         # Update the select column with current state
#         for col in columns:
#             if col['name'] == 'select':
#                 col['all_selected'] = selected_count == total_count and total_count > 0
#                 col['some_selected'] = 0 < selected_count < total_count
        
#         with self.container:
#             self.table = ui.table(columns=columns, rows=rows).classes('w-full')
            
#             # Header checkbox with tri-state
#             self.table.add_slot('header-cell-select', '''
#                 <q-th :props="props" auto-width>
#                     <q-checkbox
#                         :model-value="props.col.all_selected"
#                         :indeterminate="props.col.some_selected"
#                         @update:model-value="$parent.$emit('select-all', $event)"
#                     />
#                 </q-th>
#             ''')
            
#             # Body checkbox
#             self.table.add_slot('body-cell-select', '''
#                 <q-td :props="props">
#                     <q-checkbox 
#                         v-model="props.row.select"
#                         @update:model-value="$parent.$emit('toggle', props.row.id)" 
#                     />
#                 </q-td>
#             ''')
            
#             # Status column
#             self.table.add_slot('body-cell-status', '''
#                 <q-td :props="props">
#                     <q-chip 
#                         :color="props.row.status === 'complete' ? 'green' : 
#                             props.row.status === 'error' ? 'red' : 
#                             props.row.status === 'processing' ? 'blue' : 
#                             props.row.status === 'pending' ? 'orange' : 'grey'" 
#                         text-color="white"
#                         size="sm"
#                         class="font-medium">
#                         {{ props.row.status.toUpperCase() }}
#                     </q-chip>
#                 </q-td>
#             ''')
            
#             # Corrosion rate editable field
#             self.table.add_slot('body-cell-corr_rate', '''
#                 <q-td :props="props" class="cursor-pointer">
#                     <div v-if="!props.row.editing_corr" 
#                         @click="props.row.editing_corr = true"
#                         class="hover:bg-blue-50 px-2 py-1 rounded transition-colors">
#                         {{ props.row.corrosion_rate_lml_mm_per_yr }}
#                         <q-icon name="edit" size="14px" class="q-ml-xs text-grey-6" />
#                         <q-tooltip>Click to edit</q-tooltip>
#                     </div>
#                     <div v-else class="row items-center no-wrap">
#                         <q-input 
#                             v-model.number="props.row.corrosion_rate_lml_mm_per_yr"
#                             dense
#                             outlined
#                             type="number"
#                             step="0.001"
#                             @blur="$parent.$emit('update-corr', {id: props.row.id, value: props.row.corrosion_rate_lml_mm_per_yr}); props.row.editing_corr = false"
#                             @keyup.enter="$parent.$emit('update-corr', {id: props.row.id, value: props.row.corrosion_rate_lml_mm_per_yr}); props.row.editing_corr = false"
#                             @keyup.escape="props.row.editing_corr = false"
#                             autofocus
#                             input-class="text-right"
#                             style="width: 80px"
#                         />
#                         <span class="q-ml-xs text-caption text-grey-7" style="white-space: nowrap">mm/yr</span>
#                     </div>
#                 </q-td>
#             ''')
            
#             # Min Real Value editable field
#             self.table.add_slot('body-cell-min_real', '''
#                 <q-td :props="props" class="cursor-pointer">
#                     <div v-if="!props.row.editing_min_real" 
#                         @click="props.row.editing_min_real = true"
#                         class="hover:bg-blue-50 px-2 py-1 rounded transition-colors">
#                         {{ props.row.minimum_real_value_mm }}
#                         <q-icon name="edit" size="14px" class="q-ml-xs text-grey-6" />
#                         <q-tooltip>Click to edit</q-tooltip>
#                     </div>
#                     <div v-else class="row items-center no-wrap">
#                         <q-input 
#                             v-model.number="props.row.minimum_real_value_mm"
#                             dense
#                             outlined
#                             type="number"
#                             step="0.001"
#                             @blur="$parent.$emit('update-min-real', {id: props.row.id, value: props.row.minimum_real_value_mm}); props.row.editing_min_real = false"
#                             @keyup.enter="$parent.$emit('update-min-real', {id: props.row.id, value: props.row.minimum_real_value_mm}); props.row.editing_min_real = false"
#                             @keyup.escape="props.row.editing_min_real = false"
#                             autofocus
#                             input-class="text-right"
#                             style="width: 110px"
#                         />
#                         <span class="q-ml-xs text-caption text-grey-7" style="white-space: nowrap">mm</span>
#                     </div>
#                 </q-td>
#             ''')


#             # Configuration column with tooltip
#             self.table.add_slot('body-cell-config', '''
#                 <q-td :props="props">
#                     <div>
#                         {{ props.row.configuration }}
#                         <q-tooltip v-if="props.row.configuration !== 'Default'" 
#                                 class="bg-indigo-8" 
#                                 anchor="center left" 
#                                 self="center right"
#                                 :offset="[10, 0]"
#                                 max-width="400px">
#                             <div class="text-xs">
#                                 <div v-if="props.row.preset_data" class="q-gutter-xs">
#                                     <div class="text-weight-bold q-mb-sm">Applied Configuration:</div>
#                                     <div v-if="props.row.preset_data.riser_model">
#                                         Model: {{ props.row.preset_data.riser_model }}
#                                     </div>
#                                     <div v-if="props.row.preset_data.pipe_type">
#                                         Pipe: {{ props.row.preset_data.pipe_type }}
#                                     </div>
#                                     <div v-if="props.row.preset_data.joint_type">
#                                         Joint: {{ props.row.preset_data.joint_type }}
#                                     </div>
#                                     <q-separator class="q-my-xs" dark />
#                                     <div>OD: {{ props.row.preset_data.external_diameter_in || '-' }} in</div>
#                                     <div>ID: {{ props.row.preset_data.internal_diameter_in || '-' }} in</div>
#                                     <div>Wall: {{ props.row.preset_data.nominal_wall_in || '-' }} in</div>
#                                     <div>Corr Rate: {{ props.row.preset_data.corrosion_rate_lml_mm_per_yr || '-' }} mm/yr</div>
#                                     <div>Axial Tension: {{ props.row.preset_data.axial_tension_kips || '-' }} kips</div>
#                                     <div>Top Pressure: {{ props.row.preset_data.top_internal_pressure_psi || '-' }} psi</div>
#                                     <q-separator class="q-my-xs" dark />
#                                     <div class="text-caption">Hover over values to see more details</div>
#                                 </div>
#                             </div>
#                         </q-tooltip>
#                     </div>
#                 </q-td>
#             ''')
            
#             # Action column
#             self.table.add_slot('body-cell-action', '''
#                 <q-td :props="props">
#                     <q-btn icon="visibility" flat dense round 
#                         @click="$parent.$emit('view', props.row.action)" 
#                         color="primary">
#                         <q-tooltip>View/Edit Details</q-tooltip>
#                     </q-btn>
#                     <q-btn icon="info" flat dense round 
#                         @click="$parent.$emit('info', props.row.action)" 
#                         color="indigo"
#                         class="q-ml-sm">
#                         <q-tooltip>Show All Parameters</q-tooltip>
#                     </q-btn>
#                     <q-btn icon="delete" flat dense round 
#                         @click="$parent.$emit('delete', props.row.action)" 
#                         color="red"
#                         class="q-ml-sm">
#                         <q-tooltip>Remove from batch</q-tooltip>
#                     </q-btn>
#                 </q-td>
#             ''')
            
#             # Event handlers - use stored callback
#             if self.on_selection_change:
#                 self.table.on('toggle', lambda e: self.handle_row_toggle(e.args))
#                 self.table.on('select-all', lambda e: self.handle_select_all_toggle(e.args))
            
#             self.table.on('update-corr', lambda e: self.update_corr_rate(e.args))
#             self.table.on('update-min-real', lambda e: self.update_min_real_value(e.args))
#             self.table.on('view', lambda e: self.view_item(e.args))
#             self.table.on('delete', lambda e: self.delete_item(e.args))
#             self.table.on('info', lambda e: self.show_item_details(e.args))

#     def handle_row_toggle(self, item_id):
#         """Handle individual row selection toggle."""
#         print(f"DEBUG: Toggle called for item_id: {item_id}")
#         print(f"DEBUG: Before toggle, selected_items: {self.state.selected_items}")
        
#         # Update state through the stored callback
#         if self.on_selection_change:
#             self.on_selection_change(item_id)
#         else:
#             self.state.toggle_selection(item_id)
        
#         print(f"DEBUG: After toggle, selected_items: {self.state.selected_items}")
        
#         # Full refresh to update everything
#         self.refresh()

#     def handle_select_all_toggle(self, checked):
#         """Handle select all/clear all toggle."""
#         batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
        
#         if checked:  # Select all
#             self.state.selected_items = set(item['id'] for item in batch.get('items', []))
#         else:  # Clear all
#             self.state.selected_items = set()
        
#         # Refresh table to update header checkbox
#         self.refresh()
        
#         # Also refresh bulk edit panel
#         if self.on_data_change:
#             self.on_data_change()
    
#     def show_item_details(self, item_id):
#         """Show detailed preset information in a simple dialog layout."""
#         batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
#         item = next((i for i in batch.get('items', []) if i['id'] == item_id), None)
        
#         if not item:
#             return
        
#         preset_name = item.get('preset_name', 'default')
#         preset = self.ctx.batch_service.get_preset(self.state.batch_id, preset_name) or {}
        
#         with ui.dialog() as dialog, ui.card().classes('w-[700px]'):
#             with ui.row().classes('items-center justify-between mb-4 w-full'):
#                 ui.label(f'Parameters: {item["filename"]}').classes('text-lg font-semibold')
#                 ui.button(icon='close', on_click=dialog.close).props('flat round dense')
            
#             # Configuration header
#             if preset.get('configuration'):
#                 ui.chip(preset['configuration'], color='indigo').props('outline')
            
#             # Simple tabbed parameter display without cards
#             with ui.tabs().classes('w-full') as tabs:
#                 geometry_tab = ui.tab('Geometry')
#                 loads_tab = ui.tab('Loads')
#                 analysis_tab = ui.tab('Analysis')
            
#             with ui.tab_panels(tabs, value=geometry_tab).classes('w-full'):
#                 # Geometry Tab - simple grid layout
#                 with ui.tab_panel(geometry_tab):
#                     with ui.column().classes('p-4 gap-4'):
#                         ui.label('Pipe Dimensions').classes('font-semibold text-gray-700')
#                         with ui.grid(columns=2).classes('gap-x-8 gap-y-2 ml-4'):
#                             ui.label('Pipe Type:').classes('text-sm text-gray-600')
#                             ui.label(preset.get('pipe_type', '-')).classes('font-medium')
                            
#                             ui.label('External Diameter:').classes('text-sm text-gray-600')
#                             ui.label(f"{preset.get('external_diameter_in', '-')} in").classes('font-medium')
                            
#                             ui.label('Internal Diameter:').classes('text-sm text-gray-600')
#                             ui.label(f"{preset.get('internal_diameter_in', '-')} in").classes('font-medium')
                            
#                             ui.label('Wall Thickness:').classes('text-sm text-gray-600')
#                             ui.label(f"{preset.get('nominal_wall_in', '-')} in").classes('font-medium')
                        
#                         ui.separator()
                        
#                         ui.label('Corrosion Parameters').classes('font-semibold text-gray-700')
#                         with ui.grid(columns=2).classes('gap-x-8 gap-y-2 ml-4'):
#                             ui.label('Corrosion Rate:').classes('text-sm text-gray-600')
#                             ui.label(f"{preset.get('corrosion_rate_lml_mm_per_yr', '-')} mm/yr").classes('font-medium')
                            
#                             ui.label('Years in Service:').classes('text-sm text-gray-600')
#                             ui.label(f"{preset.get('years_service', '-')} years").classes('font-medium')
                            
#                             ui.label('Spacing (s):').classes('text-sm text-gray-600')
#                             ui.label(f"{preset.get('s_mm', '-')} mm").classes('font-medium')
                            
#                             ui.label('Start Column:').classes('text-sm text-gray-600')
#                             ui.label(str(preset.get('start_column', '-'))).classes('font-medium')
                
#                 # Loads Tab - simple sections
#                 with ui.tab_panel(loads_tab):
#                     with ui.column().classes('p-4 gap-4'):
#                         ui.label('Collapse Location').classes('font-semibold text-gray-700')
#                         with ui.grid(columns=2).classes('gap-x-8 gap-y-2 ml-4'):
#                             ui.label('Axial Tension:').classes('text-sm text-gray-600')
#                             ui.label(f"{preset.get('axial_tension_kips', '-')} kips").classes('font-medium')
                            
#                             ui.label('Bending M(y):').classes('text-sm text-gray-600')
#                             ui.label(f"{preset.get('bending_my_ft_kips', '-')} ft-kips").classes('font-medium')
                            
#                             ui.label('Collapse Pressure:').classes('text-sm text-gray-600')
#                             ui.label(f"{preset.get('collapse_pressure_psi', '-')} psi").classes('font-medium')
                        
#                         ui.separator()
                        
#                         ui.label('Top Location (Von Mises)').classes('font-semibold text-gray-700')
#                         with ui.grid(columns=2).classes('gap-x-8 gap-y-2 ml-4'):
#                             ui.label('Tension:').classes('text-sm text-gray-600')
#                             ui.label(f"{preset.get('von_mises_top_tension_kips', '-')} kips").classes('font-medium')
                            
#                             ui.label('Bending:').classes('text-sm text-gray-600')
#                             ui.label(f"{preset.get('von_mises_top_bending_ft_kips', '-')} ft-kips").classes('font-medium')
                            
#                             ui.label('Internal Pressure:').classes('text-sm text-gray-600')
#                             ui.label(f"{preset.get('top_internal_pressure_psi', '-')} psi").classes('font-medium')
                        
#                         ui.separator()
                        
#                         ui.label('Bottom Location (Von Mises)').classes('font-semibold text-gray-700')
#                         with ui.grid(columns=2).classes('gap-x-8 gap-y-2 ml-4'):
#                             ui.label('Tension:').classes('text-sm text-gray-600')
#                             ui.label(f"{preset.get('von_mises_bottom_tension_kips', '-')} kips").classes('font-medium')
                            
#                             ui.label('Bending:').classes('text-sm text-gray-600')
#                             ui.label(f"{preset.get('von_mises_bottom_bending_ft_kips', '-')} ft-kips").classes('font-medium')
                            
#                             ui.label('Internal Pressure:').classes('text-sm text-gray-600')
#                             ui.label(f"{preset.get('von_mises_bottom_pressure_psi', '-')} psi").classes('font-medium')
                
#                 # Analysis Tab - simple list
#                 with ui.tab_panel(analysis_tab):
#                     with ui.column().classes('p-4 gap-4'):
#                         ui.label('Analysis Settings').classes('font-semibold text-gray-700')
#                         with ui.grid(columns=2).classes('gap-x-8 gap-y-2 ml-4'):
#                             ui.label('Analysis Mode:').classes('text-sm text-gray-600')
#                             ui.label(preset.get('mode', 'Global')).classes('font-medium')
                            
#                             ui.label('Run Burst:').classes('text-sm text-gray-600')
#                             ui.icon('check' if preset.get('run_burst', True) else 'close')\
#                                 .classes('text-green' if preset.get('run_burst', True) else 'text-gray')
                            
#                             ui.label('Run Collapse:').classes('text-sm text-gray-600')
#                             ui.icon('check' if preset.get('run_collapse', True) else 'close')\
#                                 .classes('text-green' if preset.get('run_collapse', True) else 'text-gray')
                            
#                             ui.label('Run CF Bottom:').classes('text-sm text-gray-600')
#                             ui.icon('check' if preset.get('run_cf_bottom', True) else 'close')\
#                                 .classes('text-green' if preset.get('run_cf_bottom', True) else 'text-gray')
                            
#                             ui.label('Run CF Top:').classes('text-sm text-gray-600')
#                             ui.icon('check' if preset.get('run_cf_top', True) else 'close')\
#                                 .classes('text-green' if preset.get('run_cf_top', True) else 'text-gray')
                            
#                             ui.label('Sensitivity Analysis:').classes('text-sm text-gray-600')
#                             ui.icon('check' if preset.get('run_cf_sensitivity', False) else 'close')\
#                                 .classes('text-orange' if preset.get('run_cf_sensitivity', False) else 'text-gray')
                        
#                         if preset.get('riser_model') or preset.get('joint_type'):
#                             ui.separator()
#                             ui.label('Configuration Info').classes('font-semibold text-gray-700')
#                             with ui.grid(columns=2).classes('gap-x-8 gap-y-2 ml-4'):
#                                 if preset.get('riser_model'):
#                                     ui.label('Riser Model:').classes('text-sm text-gray-600')
#                                     ui.label(preset.get('riser_model', '-')).classes('font-medium')
                                
#                                 if preset.get('joint_type'):
#                                     ui.label('Joint Type:').classes('text-sm text-gray-600')
#                                     ui.label(preset.get('joint_type', '-')).classes('font-medium')
        
#         dialog.open()
    
#     def view_item(self, item_id):
#         """Open item in detailed view."""
#         session_id = self.ctx.batch_service.open_batch_item_in_session(
#             self.state.batch_id, item_id
#         )
#         ui.navigate.to(f'/corrosion/lml/session/{session_id}/calc')

#     def delete_item(self, item_id):
#         """Handle deletion of a batch item."""
#         batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
#         item = next((i for i in batch.get('items', []) if i['id'] == item_id), None)
        
#         if not item:
#             return
        
#         with ui.dialog() as dialog, ui.card():
#             ui.label(f'Remove "{item["filename"]}" from batch?').classes('text-lg')
#             ui.label('This action cannot be undone.').classes('text-sm text-gray-600')
            
#             with ui.row().classes('gap-2 mt-4'):
#                 ui.button('Cancel', on_click=dialog.close).props('flat')
#                 ui.button(
#                     'Remove', 
#                     on_click=lambda: self.confirm_delete(item_id, dialog)
#                 ).props('color=red')
        
#         dialog.open()

#     def confirm_delete(self, item_id, dialog):
#         """Confirm and execute deletion."""
#         try:
#             self.ctx.batch_service.remove_batch_item(self.state.batch_id, item_id)
            
#             if item_id in self.state.selected_items:
#                 self.state.selected_items.remove(item_id)
            
#             dialog.close()
#             ui.notify('File removed from batch', type='positive')
            
#             if self.on_data_change:
#                 self.on_data_change()
#             else:
#                 self.refresh()

#         except Exception as e:
#             ui.notify(f'Error removing file: {str(e)}', type='negative')

#     def update_corr_rate(self, data):
#         """Update corrosion rate for an item."""
#         item_id = data['id']
#         new_value = float(data['value'])
        
#         # Get the item's preset and update it
#         batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
#         item = next((i for i in batch.get('items', []) if i['id'] == item_id), None)
        
#         if item:
#             preset_name = item.get('preset_name', 'default')
#             preset = self.ctx.batch_service.get_preset(self.state.batch_id, preset_name) or {}
            
#             # Update the value
#             preset['corrosion_rate_lml_mm_per_yr'] = new_value
            
#             # Mark configuration as modified if it was from a preset
#             if preset.get('config_base_model'):
#                 preset['config_is_modified'] = True
#                 base_display = preset.get('config_display', 'Custom').replace(' [Modified]', '')
#                 preset['config_display'] = f"{base_display} [Modified]"
            
#             # Save the updated preset
#             self.ctx.batch_service.save_preset(self.state.batch_id, preset_name, preset)
            
#             # Reset status to pending if needed
#             if item['status'] in ['complete', 'error']:
#                 self.ctx.batch_service.update_item_status(self.state.batch_id, item_id, 'pending')
            
#             #ui.notify(f'Corrosion rate updated to {new_value:.3f} mm/yr', type='positive')
            
#             # Refresh if needed
#             if self.on_data_change:
#                 self.on_data_change()

#     def update_min_real_value(self, data):
#         """Update minimum real value for an item."""
#         item_id = data['id']
#         new_value = float(data['value']) if data['value'] is not None else None
        
#         # Get the item's preset and update it
#         batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
#         item = next((i for i in batch.get('items', []) if i['id'] == item_id), None)
        
#         if item:
#             preset_name = item.get('preset_name', 'default')
#             preset = self.ctx.batch_service.get_preset(self.state.batch_id, preset_name) or {}
            
#             # Update the value
#             preset['minimum_real_value_mm'] = new_value
            
#             # Mark configuration as modified if it was from a preset
#             if preset.get('config_base_model'):
#                 preset['config_is_modified'] = True
#                 base_display = preset.get('config_display', 'Custom').replace(' [Modified]', '')
#                 preset['config_display'] = f"{base_display} [Modified]"
            
#             # Save the updated preset
#             self.ctx.batch_service.save_preset(self.state.batch_id, preset_name, preset)
            
#             # Reset status to pending if needed
#             if item['status'] in ['complete', 'error']:
#                 self.ctx.batch_service.update_item_status(self.state.batch_id, item_id, 'pending')
            
#             if new_value is not None:
#                 ui.notify(f'Min real value updated to {new_value:.3f} mm', type='positive')
#             else:
#                 ui.notify('Min real value cleared', type='positive')
            
#             # Refresh if needed
#             if self.on_data_change:
#                 self.on_data_change()
                
#     def handle_select_all(self, checked):
#         """Handle select all/clear all."""
#         batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
        
#         if checked:  # Select all
#             self.state.selected_items = set(item['id'] for item in batch.get('items', []))
#         else:  # Clear all
#             self.state.selected_items = set()
        
#         self.refresh()















# # app/screens/batch/components/batch_table.py
# from nicegui import ui
# import json
# from app.utils.cleanliness import calculate_cleanliness

# class BatchTable:
#     """Enhanced batch table with preset display and tooltips."""
    
#     def __init__(self, ctx, state, container):
#         self.ctx = ctx
#         self.state = state
#         self.container = container
#         self.table = None
#         self.on_data_change = None
#         self.on_selection_change = None

#     # def get_columns(self):
#     #     """Get columns based on view mode - simplified column set."""
#     #     if self.state.view_mode == 'inputs':
#     #         return [
#     #             {'name': 'select', 'label': '', 'field': 'select', 'align': 'center'},
#     #             {'name': 'status', 'label': 'Status', 'field': 'status', 'align': 'center', 'sortable': True},
#     #             {'name': 'file', 'label': 'File', 'field': 'filename', 'align': 'left', 'sortable': True},
#     #             {'name': 'config', 'label': 'Configuration', 'field': 'configuration', 'align': 'left'},
#     #             {'name': 'id', 'label': 'ID (in)', 'field': 'internal_diameter_in', 'align': 'center'},
#     #             {'name': 'od', 'label': 'OD (in)', 'field': 'external_diameter_in', 'align': 'center'},
#     #             {'name': 'thickness', 'label': 'Thickness (in)', 'field': 'nominal_wall_in', 'align': 'center'},
#     #             {'name': 'corr_rate', 'label': 'Corr Rate', 'field': 'corrosion_rate_lml_mm_per_yr', 'align': 'center', 'sortable': True},
#     #             {'name': 'min_real', 'label': 'Min Real (mm)', 'field': 'minimum_real_value_mm', 'align': 'center', 'sortable': True},
#     #             {'name': 'start_col', 'label': 'Start Col', 'field': 'start_column', 'align': 'center'},
#     #             # {'name': 'mode', 'label': 'Mode', 'field': 'mode', 'align': 'center'},
#     #             {'name': 's_mm', 'label': 's (mm)', 'field': 's_mm', 'align': 'center'},
#     #             {'name': 'action', 'label': '', 'field': 'action', 'align': 'center'}
#     #         ]
#     #     else:  # results view
#     #         return [
#     #             {'name': 'select', 'label': '', 'field': 'select', 'align': 'center'},
#     #             {'name': 'status', 'label': 'Status', 'field': 'status', 'align': 'center', 'sortable': True},
#     #             {'name': 'file', 'label': 'File', 'field': 'filename', 'align': 'left', 'sortable': True},
#     #             {'name': 'config', 'label': 'Configuration', 'field': 'configuration', 'align': 'left'},
#     #             {'name': 'collapse_rl', 'label': 'Collapse RL', 'field': 'collapse_rl', 'align': 'center', 'sortable': True},
#     #             {'name': 'burst_rl', 'label': 'Burst RL', 'field': 'burst_rl', 'align': 'center', 'sortable': True},
#     #             {'name': 'cf_bottom_rl', 'label': 'CF Bottom RL', 'field': 'cf_bottom_rl', 'align': 'center', 'sortable': True},
#     #             {'name': 'cf_top_rl', 'label': 'CF Top RL', 'field': 'cf_top_rl', 'align': 'center', 'sortable': True},
#     #             # {'name': 'sensitivity', 'label': 'Sensitivity', 'field': 'sensitivity', 'align': 'center'},
#     #             {'name': 'cf_bottom_sens_rl', 'label': 'CF Bottom (S)', 'field': 'cf_bottom_sens_rl', 'align': 'center', 'sortable': True},
#     #             {'name': 'cf_top_sens_rl', 'label': 'CF Top (S)', 'field': 'cf_top_sens_rl', 'align': 'center', 'sortable': True},
#     #             {'name': 'min_rl', 'label': 'Min RL', 'field': 'min_rl', 'align': 'center', 'sortable': True},
#     #             {'name': 'action', 'label': '', 'field': 'action', 'align': 'center'}
#     #         ]

#     def get_columns(self):
#         """Get columns based on view mode."""
#         if self.state.view_mode == 'inputs':
#             return [
#                 {'name': 'select', 'label': '', 'field': 'select', 'align': 'center'},
#                 {'name': 'status', 'label': 'Status', 'field': 'status', 'align': 'center', 'sortable': True},
#                 {'name': 'file', 'label': 'File', 'field': 'filename', 'align': 'left', 'sortable': True},
#                 {'name': 'config', 'label': 'Configuration', 'field': 'configuration', 'align': 'left'},
#                 {'name': 'id', 'label': 'ID (in)', 'field': 'internal_diameter_in', 'align': 'center'},
#                 {'name': 'od', 'label': 'OD (in)', 'field': 'external_diameter_in', 'align': 'center'},
#                 {'name': 'thickness', 'label': 'Thickness (in)', 'field': 'nominal_wall_in', 'align': 'center'},
#                 {'name': 'corr_rate', 'label': 'Corr Rate', 'field': 'corrosion_rate_lml_mm_per_yr', 'align': 'center', 'sortable': True},
#                 {'name': 'min_real', 'label': 'Min Real (mm)', 'field': 'minimum_real_value_mm', 'align': 'center', 'sortable': True},
#                 {'name': 'start_col', 'label': 'Start Col', 'field': 'start_column', 'align': 'center'},
#                 {'name': 's_mm', 'label': 's (mm)', 'field': 's_mm', 'align': 'center'},
#                 {'name': 'action', 'label': '', 'field': 'action', 'align': 'center'}
#             ]
#         elif self.state.view_mode == 'results':
#             return [
#                 {'name': 'select', 'label': '', 'field': 'select', 'align': 'center'},
#                 {'name': 'status', 'label': 'Status', 'field': 'status', 'align': 'center', 'sortable': True},
#                 {'name': 'file', 'label': 'File', 'field': 'filename', 'align': 'left', 'sortable': True},
#                 {'name': 'config', 'label': 'Configuration', 'field': 'configuration', 'align': 'left'},
#                 {'name': 'collapse_rl', 'label': 'Collapse RL', 'field': 'collapse_rl', 'align': 'center', 'sortable': True},
#                 {'name': 'burst_rl', 'label': 'Burst RL', 'field': 'burst_rl', 'align': 'center', 'sortable': True},
#                 {'name': 'cf_bottom_rl', 'label': 'CF Bottom RL', 'field': 'cf_bottom_rl', 'align': 'center', 'sortable': True},
#                 {'name': 'cf_top_rl', 'label': 'CF Top RL', 'field': 'cf_top_rl', 'align': 'center', 'sortable': True},
#                 {'name': 'cf_bottom_sens_rl', 'label': 'CF Bottom (S)', 'field': 'cf_bottom_sens_rl', 'align': 'center', 'sortable': True},
#                 {'name': 'cf_top_sens_rl', 'label': 'CF Top (S)', 'field': 'cf_top_sens_rl', 'align': 'center', 'sortable': True},
#                 {'name': 'min_rl', 'label': 'Min RL', 'field': 'min_rl', 'align': 'center', 'sortable': True},
#                 {'name': 'action', 'label': '', 'field': 'action', 'align': 'center'}
#             ]
#         else:  # cleanliness view
#             return [
#                 {'name': 'select', 'label': '', 'field': 'select', 'align': 'center'},
#                 {'name': 'status', 'label': 'Status', 'field': 'status', 'align': 'center', 'sortable': True},
#                 {'name': 'file', 'label': 'File', 'field': 'filename', 'align': 'left', 'sortable': True},
#                 {'name': 'cleanliness', 'label': 'Cleanliness', 'field': 'cleanliness_pct', 'align': 'center', 'sortable': True},
#                 {'name': 'total_cells', 'label': 'Total Cells', 'field': 'total_cells', 'align': 'center', 'sortable': True},
#                 {'name': 'empty_cells', 'label': 'Empty', 'field': 'empty_cells', 'align': 'center', 'sortable': True},
#                 {'name': 'negative_cells', 'label': 'Negative', 'field': 'negative_cells', 'align': 'center', 'sortable': True},
#                 {'name': 'above_threshold', 'label': 'Above Thresh', 'field': 'above_threshold', 'align': 'center', 'sortable': True},
#                 {'name': 'below_min', 'label': 'Below Min', 'field': 'below_min', 'align': 'center', 'sortable': True},
#                 {'name': 'valid_cells', 'label': 'Valid', 'field': 'valid_cells', 'align': 'center', 'sortable': True},
#                 {'name': 'action', 'label': '', 'field': 'action', 'align': 'center'}
#             ]

#     # def build_rows(self):
#     #     """Build table rows with configuration display."""
#     #     batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
#     #     if not batch:
#     #         return []
        
#     #     rows = []
#     #     for item in batch.get('items', []):
#     #         if self.state.view_mode == 'results':
#     #             print(f"DEBUG build_rows: item {item['filename']}")
#     #             print(f"  has results_summary: {bool(item.get('results_summary'))}")
#     #             if item.get('results_summary'):
#     #                 summary = json.loads(item['results_summary']) if isinstance(item['results_summary'], str) else item['results_summary']
#     #                 print(f"  summary keys: {summary.keys()}")
#     #                 print(f"  cf_bottom_sens_rl: {summary.get('cf_bottom_sens_rl')}")
#     #                 print(f"  cf_top_sens_rl: {summary.get('cf_top_sens_rl')}")
                    

#     #         preset_name = item.get('preset_name', 'default')
#     #         preset = self.ctx.batch_service.get_preset(self.state.batch_id, preset_name) or {}
            
#     #         row = {
#     #             'id': item['id'],
#     #             'select': item['id'] in self.state.selected_items,
#     #             'status': item['status'],
#     #             'filename': item['filename'][:30],  # Shortened to make room
#     #             'action': item['id'],
#     #             'preset_data': preset,  # Store full preset for tooltip
#     #             'epoch': self.state.selection_epoch,
#     #         }
            
#     #         row['is_compressed'] = item.get('is_compressed', 0)
#     #         row['original_grid_size'] = item.get('original_grid_size', '')
#     #         row['compressed_grid_size'] = item.get('compressed_grid_size', '')

#     #         # Add configuration display
#     #         # if preset.get('riser_model'):
#     #         #     config = preset.get('riser_model', '')
#     #         #     if preset.get('pipe_type'):
#     #         #         config += f" - {preset['pipe_type']}"
#     #         #     if preset.get('joint_type'):
#     #         #         config += f" ({preset['joint_type']})"
#     #         #     row['configuration'] = config[:30]  # Truncate if too long
#     #         # else:
#     #         #     row['configuration'] = 'Default'
#     #         row['configuration'] = preset.get('config_display', 'Custom')[:30]
            
#     #         if self.state.view_mode == 'inputs':
#     #             # Add input fields with the ones specified
#     #             # Handle corrosion rate as a string to avoid the int conversion issue
#     #             corr_rate = preset.get('corrosion_rate_lml_mm_per_yr', '-')
#     #             if isinstance(corr_rate, (int, float)):
#     #                 row['corrosion_rate_lml_mm_per_yr'] = f"{corr_rate:.3f}"
#     #             else:
#     #                 row['corrosion_rate_lml_mm_per_yr'] = str(corr_rate)
                    
#     #             row.update({
#     #                 'internal_diameter_in': f"{preset.get('internal_diameter_in', '-'):.2f}" if isinstance(preset.get('internal_diameter_in'), (int, float)) else '-',
#     #                 'external_diameter_in': f"{preset.get('external_diameter_in', '-'):.2f}" if isinstance(preset.get('external_diameter_in'), (int, float)) else '-',
#     #                 'nominal_wall_in': f"{preset.get('nominal_wall_in', '-'):.3f}" if isinstance(preset.get('nominal_wall_in'), (int, float)) else '-',
#     #                 # 'corrosion_rate_lml_mm_per_yr': f"{preset.get('corrosion_rate_lml_mm_per_yr', '-'):.3f}" if isinstance(preset.get('corrosion_rate_lml_mm_per_yr'), (int, float)) else '-',
#     #                 'start_column': str(preset.get('start_column', '-')),
#     #                 # 'mode': preset.get('mode', 'Global'),
#     #                 'minimum_real_value_mm': f"{preset.get('minimum_real_value_mm', '-'):.3f}" if isinstance(preset.get('minimum_real_value_mm'), (int, float)) else '-',
#     #                 's_mm': f"{preset.get('s_mm', '-'):.1f}" if isinstance(preset.get('s_mm'), (int, float)) else '-',
#     #             })
#     #         else:
#     #             # Results fields
#     #             if item.get('results_summary'):
#     #                 summary = json.loads(item['results_summary']) if isinstance(item['results_summary'], str) else item['results_summary']
#     #                 row.update({
#     #                     'collapse_rl': f"{summary.get('collapse_rl', 0):.1f}" if summary.get('collapse_rl') is not None else '-',
#     #                     'burst_rl': f"{summary.get('burst_rl', 0):.1f}" if summary.get('burst_rl') is not None else '-',
#     #                     'cf_bottom_rl': f"{summary.get('cf_bottom_rl', 0):.1f}" if summary.get('cf_bottom_rl') is not None else '-',
#     #                     'cf_top_rl': f"{summary.get('cf_top_rl', 0):.1f}" if summary.get('cf_top_rl') is not None else '-',
#     #                     'cf_bottom_sens_rl': f"{summary.get('cf_bottom_sens_rl', 0):.1f}" if summary.get('cf_bottom_sens_rl') is not None else '-',
#     #                     'cf_top_sens_rl': f"{summary.get('cf_top_sens_rl', 0):.1f}" if summary.get('cf_top_sens_rl') is not None else '-',
#     #                     # 'sensitivity': 'Yes' if summary.get('sensitivity_complete') else 'No',
#     #                     'min_rl': f"{summary.get('min_rl', 0):.1f}" if summary.get('min_rl') is not None else '-'
#     #                 })
#     #             else:
#     #                 row.update({
#     #                     'collapse_rl': '-',
#     #                     'burst_rl': '-',
#     #                     'cf_bottom_rl': '-',
#     #                     'cf_top_rl': '-',
#     #                     # 'sensitivity': '-',
#     #                     'cf_bottom_sens_rl': '-',  
#     #                     'cf_top_sens_rl': '-',     
#     #                     'min_rl': '-'
#     #                 })
            
#     #         rows.append(row)
        
#     #     return rows

#     def build_rows(self):
#         """Build table rows with configuration display."""
#         batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
#         if not batch:
#             return []
        
#         rows = []
#         for item in batch.get('items', []):
#             preset_name = item.get('preset_name', 'default')
#             preset = self.ctx.batch_service.get_preset(self.state.batch_id, preset_name) or {}
            
#             row = {
#                 'id': item['id'],
#                 'select': item['id'] in self.state.selected_items,
#                 'status': item['status'],
#                 'filename': item['filename'][:30],
#                 'action': item['id'],
#                 'preset_data': preset,
#                 'epoch': self.state.selection_epoch,
#                 'is_compressed': item.get('is_compressed', 0),
#                 'original_grid_size': item.get('original_grid_size', ''),
#                 'compressed_grid_size': item.get('compressed_grid_size', ''),
#             }
            
#             row['configuration'] = preset.get('config_display', 'Custom')[:30]
            
#             if self.state.view_mode == 'inputs':
#                 # ... existing inputs code ...
#                 corr_rate = preset.get('corrosion_rate_lml_mm_per_yr', '-')
#                 if isinstance(corr_rate, (int, float)):
#                     row['corrosion_rate_lml_mm_per_yr'] = f"{corr_rate:.3f}"
#                 else:
#                     row['corrosion_rate_lml_mm_per_yr'] = str(corr_rate)
                    
#                 row.update({
#                     'internal_diameter_in': f"{preset.get('internal_diameter_in', '-'):.2f}" if isinstance(preset.get('internal_diameter_in'), (int, float)) else '-',
#                     'external_diameter_in': f"{preset.get('external_diameter_in', '-'):.2f}" if isinstance(preset.get('external_diameter_in'), (int, float)) else '-',
#                     'nominal_wall_in': f"{preset.get('nominal_wall_in', '-'):.3f}" if isinstance(preset.get('nominal_wall_in'), (int, float)) else '-',
#                     'start_column': str(preset.get('start_column', '-')),
#                     'minimum_real_value_mm': f"{preset.get('minimum_real_value_mm', '-'):.3f}" if isinstance(preset.get('minimum_real_value_mm'), (int, float)) else '-',
#                     's_mm': f"{preset.get('s_mm', '-'):.1f}" if isinstance(preset.get('s_mm'), (int, float)) else '-',
#                 })
                
#             elif self.state.view_mode == 'results':
#                 # ... existing results code ...
#                 if item.get('results_summary'):
#                     summary = json.loads(item['results_summary']) if isinstance(item['results_summary'], str) else item['results_summary']
#                     row.update({
#                         'collapse_rl': f"{summary.get('collapse_rl', 0):.1f}" if summary.get('collapse_rl') is not None else '-',
#                         'burst_rl': f"{summary.get('burst_rl', 0):.1f}" if summary.get('burst_rl') is not None else '-',
#                         'cf_bottom_rl': f"{summary.get('cf_bottom_rl', 0):.1f}" if summary.get('cf_bottom_rl') is not None else '-',
#                         'cf_top_rl': f"{summary.get('cf_top_rl', 0):.1f}" if summary.get('cf_top_rl') is not None else '-',
#                         'cf_bottom_sens_rl': f"{summary.get('cf_bottom_sens_rl', 0):.1f}" if summary.get('cf_bottom_sens_rl') is not None else '-',
#                         'cf_top_sens_rl': f"{summary.get('cf_top_sens_rl', 0):.1f}" if summary.get('cf_top_sens_rl') is not None else '-',
#                         'min_rl': f"{summary.get('min_rl', 0):.1f}" if summary.get('min_rl') is not None else '-'
#                     })
#                 else:
#                     row.update({
#                         'collapse_rl': '-', 'burst_rl': '-', 'cf_bottom_rl': '-', 'cf_top_rl': '-',
#                         'cf_bottom_sens_rl': '-', 'cf_top_sens_rl': '-', 'min_rl': '-'
#                     })
                    
#             else:  # cleanliness view
#                 # Calculate cleanliness on-demand
#                 cleanliness_data = self._get_item_cleanliness(item, preset)
#                 row.update(cleanliness_data)
            
#             rows.append(row)
        
#         return rows

#     def _get_item_cleanliness(self, item, preset):
#         """Get cleanliness for a single item using cache."""
#         try:
#             dataset_id = item.get('dataset_id')
#             if not dataset_id:
#                 raise ValueError("No dataset_id")
            
#             # Use the centralized cache
#             stats = self.ctx.cleanliness_cache.get_stats(dataset_id, preset)
            
#             if stats is None:
#                 raise ValueError("Calculation failed")
            
#             return {
#                 'cleanliness_pct': stats.final_cleanliness_pct,
#                 'cleanliness_color': self._get_cleanliness_color(stats.final_cleanliness_pct),
#                 'total_cells': stats.total_cells,
#                 'empty_cells': stats.original_empty,
#                 'negative_cells': stats.negative_values,
#                 'above_threshold': stats.above_threshold,
#                 'below_min': stats.below_min_real,
#                 'valid_cells': stats.valid_cells,
#                 'filtered_total': stats.total_filtered,
#             }
#         except Exception as e:
#             print(f"Error getting cleanliness for {item.get('filename', 'unknown')}: {e}")
#             return {
#                 'cleanliness_pct': None,
#                 'cleanliness_color': 'grey',
#                 'total_cells': '-',
#                 'empty_cells': '-',
#                 'negative_cells': '-',
#                 'above_threshold': '-',
#                 'below_min': '-',
#                 'valid_cells': '-',
#                 'filtered_total': '-',
#             }

#     def _get_cleanliness_color(self, pct):
#         """Get color based on cleanliness percentage."""
#         if pct is None:
#             return 'grey'
#         if pct >= 90:
#             return 'green'
#         elif pct >= 70:
#             return 'light-green'
#         elif pct >= 50:
#             return 'orange'
#         else:
#             return 'red'
    

#     def refresh(self, on_selection_change=None):
#         """Refresh table with enhanced display."""
#         # Store the callback if provided
#         if on_selection_change is not None:
#             self.on_selection_change = on_selection_change
        
#         # ALWAYS do a full rebuild
#         self.container.clear()
#         self.last_view_mode = self.state.view_mode
        
#         columns = self.get_columns()
#         rows = self.build_rows()
        
#         # Calculate selection state for header checkbox
#         selected_count = sum(1 for row in rows if row.get('select'))
#         total_count = len(rows)
        
#         # Update the select column with current state
#         for col in columns:
#             if col['name'] == 'select':
#                 col['all_selected'] = selected_count == total_count and total_count > 0
#                 col['some_selected'] = 0 < selected_count < total_count
#                 col['epoch'] = self.state.selection_epoch
        
#         with self.container:
#             self.table = ui.table(columns=columns, rows=rows).classes('w-full')
            
#             # Header checkbox with tri-state
#             self.table.add_slot('header-cell-select', '''
#                 <q-th :props="props" auto-width>
#                     <q-checkbox
#                         :model-value="props.col.all_selected"
#                         :indeterminate="props.col.some_selected"
#                         @update:model-value="$parent.$emit('select-all', $event)"
#                     />
#                 </q-th>
#             ''')
            
#             # Body checkbox
#             # self.table.add_slot('body-cell-select', '''
#             #     <q-td :props="props">
#             #         <q-checkbox 
#             #             v-model="props.row.select"
#             #             @update:model-value="$parent.$emit('toggle', props.row.id)" 
#             #         />
#             #     </q-td>
#             # ''')
#             # Body checkbox with key that changes based on state
#             # self.table.add_slot('body-cell-select', '''
#             #     <q-td :props="props">
#             #         <q-checkbox 
#             #             :key="`checkbox-${props.row.id}-${props.row.select}`"
#             #             :model-value="props.row.select"
#             #             @update:model-value="$parent.$emit('toggle', props.row.id)" 
#             #         />
#             #     </q-td>
#             # ''')
#             self.table.add_slot('body-cell-select', '''
#                 <q-td :props="props">
#                     <q-checkbox 
#                         :key="`checkbox-${props.row.id}-${props.row.select}-${props.row.epoch}`"
#                         :model-value="props.row.select"
#                         @update:model-value="$parent.$emit('toggle', props.row.id)" 
#                     />
#                 </q-td>
#             ''')
            
#             # Status column
#             # self.table.add_slot('body-cell-status', '''
#             #     <q-td :props="props">
#             #         <q-chip 
#             #             :color="props.row.status === 'complete' ? 'green' : 
#             #                 props.row.status === 'error' ? 'red' : 
#             #                 props.row.status === 'processing' ? 'blue' : 
#             #                 props.row.status === 'pending' ? 'orange' : 'grey'" 
#             #             text-color="white"
#             #             size="sm"
#             #             class="font-medium">
#             #             {{ props.row.status.toUpperCase() }}
#             #         </q-chip>
#             #     </q-td>
#             # ''')

#             self.table.add_slot('body-cell-status', '''
#                 <q-td :props="props">
#                     <div class="row items-center gap-1 no-wrap">
#                         <q-chip 
#                             :color="props.row.status === 'complete' ? 'green' : 
#                                 props.row.status === 'error' ? 'red' : 
#                                 props.row.status === 'processing' ? 'blue' : 
#                                 props.row.status === 'pending' ? 'orange' : 'grey'" 
#                             text-color="white"
#                             size="sm"
#                             class="font-medium">
#                             {{ props.row.status.toUpperCase() }}
#                         </q-chip>
                        
#                         <q-btn 
#                             v-if="props.row.is_compressed"
#                             icon="compress"
#                             round
#                             flat
#                             dense
#                             color="orange"
#                             size="sm">
#                             <q-tooltip v-if="props.row.original_grid_size && props.row.compressed_grid_size">
#                                 {{ props.row.original_grid_size }} -> {{ props.row.compressed_grid_size }}
#                             </q-tooltip>
#                         </q-btn>
#                     </div>
#                 </q-td>
#             ''')
            
#             # Corrosion rate editable field
#             self.table.add_slot('body-cell-corr_rate', '''
#                 <q-td :props="props" class="cursor-pointer">
#                     <div v-if="!props.row.editing_corr" 
#                         @click="props.row.editing_corr = true"
#                         class="hover:bg-blue-50 px-2 py-1 rounded transition-colors">
#                         {{ props.row.corrosion_rate_lml_mm_per_yr }}
#                         <q-icon name="edit" size="14px" class="q-ml-xs text-grey-6" />
#                         <q-tooltip>Click to edit</q-tooltip>
#                     </div>
#                     <div v-else class="row items-center no-wrap">
#                         <q-input 
#                             v-model.number="props.row.corrosion_rate_lml_mm_per_yr"
#                             dense
#                             outlined
#                             type="number"
#                             step="0.001"
#                             @blur="$parent.$emit('update-corr', {id: props.row.id, value: props.row.corrosion_rate_lml_mm_per_yr}); props.row.editing_corr = false"
#                             @keyup.enter="$parent.$emit('update-corr', {id: props.row.id, value: props.row.corrosion_rate_lml_mm_per_yr}); props.row.editing_corr = false"
#                             @keyup.escape="props.row.editing_corr = false"
#                             autofocus
#                             input-class="text-right"
#                             style="width: 80px"
#                         />
#                         <span class="q-ml-xs text-caption text-grey-7" style="white-space: nowrap">mm/yr</span>
#                     </div>
#                 </q-td>
#             ''')
            
#             # Min Real Value editable field
#             self.table.add_slot('body-cell-min_real', '''
#                 <q-td :props="props" class="cursor-pointer">
#                     <div v-if="!props.row.editing_min_real" 
#                         @click="props.row.editing_min_real = true"
#                         class="hover:bg-blue-50 px-2 py-1 rounded transition-colors">
#                         {{ props.row.minimum_real_value_mm }}
#                         <q-icon name="edit" size="14px" class="q-ml-xs text-grey-6" />
#                         <q-tooltip>Click to edit</q-tooltip>
#                     </div>
#                     <div v-else class="row items-center no-wrap">
#                         <q-input 
#                             v-model.number="props.row.minimum_real_value_mm"
#                             dense
#                             outlined
#                             type="number"
#                             step="0.001"
#                             @blur="$parent.$emit('update-min-real', {id: props.row.id, value: props.row.minimum_real_value_mm}); props.row.editing_min_real = false"
#                             @keyup.enter="$parent.$emit('update-min-real', {id: props.row.id, value: props.row.minimum_real_value_mm}); props.row.editing_min_real = false"
#                             @keyup.escape="props.row.editing_min_real = false"
#                             autofocus
#                             input-class="text-right"
#                             style="width: 110px"
#                         />
#                         <span class="q-ml-xs text-caption text-grey-7" style="white-space: nowrap">mm</span>
#                     </div>
#                 </q-td>
#             ''')


#             # Configuration column with tooltip
#             self.table.add_slot('body-cell-config', '''
#                 <q-td :props="props">
#                     <div>
#                         {{ props.row.configuration }}
#                         <q-tooltip v-if="props.row.configuration !== 'Default'" 
#                                 class="bg-indigo-8" 
#                                 anchor="center left" 
#                                 self="center right"
#                                 :offset="[10, 0]"
#                                 max-width="400px">
#                             <div class="text-xs">
#                                 <div v-if="props.row.preset_data" class="q-gutter-xs">
#                                     <div class="text-weight-bold q-mb-sm">Applied Configuration:</div>
#                                     <div v-if="props.row.preset_data.riser_model">
#                                         Model: {{ props.row.preset_data.riser_model }}
#                                     </div>
#                                     <div v-if="props.row.preset_data.pipe_type">
#                                         Pipe: {{ props.row.preset_data.pipe_type }}
#                                     </div>
#                                     <div v-if="props.row.preset_data.joint_type">
#                                         Joint: {{ props.row.preset_data.joint_type }}
#                                     </div>
#                                     <q-separator class="q-my-xs" dark />
#                                     <div>OD: {{ props.row.preset_data.external_diameter_in || '-' }} in</div>
#                                     <div>ID: {{ props.row.preset_data.internal_diameter_in || '-' }} in</div>
#                                     <div>Wall: {{ props.row.preset_data.nominal_wall_in || '-' }} in</div>
#                                     <div>Corr Rate: {{ props.row.preset_data.corrosion_rate_lml_mm_per_yr || '-' }} mm/yr</div>
#                                     <div>Axial Tension: {{ props.row.preset_data.axial_tension_kips || '-' }} kips</div>
#                                     <div>Top Pressure: {{ props.row.preset_data.top_internal_pressure_psi || '-' }} psi</div>
#                                     <q-separator class="q-my-xs" dark />
#                                     <div class="text-caption">Hover over values to see more details</div>
#                                 </div>
#                             </div>
#                         </q-tooltip>
#                     </div>
#                 </q-td>
#             ''')
            
#             # Action column
#             self.table.add_slot('body-cell-action', '''
#                 <q-td :props="props">
#                     <q-btn icon="visibility" flat dense round 
#                         @click="$parent.$emit('view', props.row.action)" 
#                         color="primary">
#                         <q-tooltip>View/Edit Details</q-tooltip>
#                     </q-btn>
#                     <q-btn icon="info" flat dense round 
#                         @click="$parent.$emit('info', props.row.action)" 
#                         color="indigo"
#                         class="q-ml-sm">
#                         <q-tooltip>Show All Parameters</q-tooltip>
#                     </q-btn>
#                     <q-btn icon="delete" flat dense round 
#                         @click="$parent.$emit('delete', props.row.action)" 
#                         color="red"
#                         class="q-ml-sm">
#                         <q-tooltip>Remove from batch</q-tooltip>
#                     </q-btn>
#                 </q-td>
#             ''')
            

#             # Cleanliness column with colored badge
#             self.table.add_slot('body-cell-cleanliness', '''
#                 <q-td :props="props">
#                     <q-chip 
#                         v-if="props.row.cleanliness_pct !== null"
#                         :color="props.row.cleanliness_color"
#                         text-color="white"
#                         size="md"
#                         class="font-bold">
#                         {{ props.row.cleanliness_pct.toFixed(1) }}%
#                     </q-chip>
#                     <span v-else class="text-grey">-</span>
#                 </q-td>
#             ''')

#             # Valid cells with highlight
#             self.table.add_slot('body-cell-valid_cells', '''
#                 <q-td :props="props">
#                     <span class="font-semibold text-green-700">
#                         {{ props.row.valid_cells }}
#                     </span>
#                 </q-td>
#             ''')

#             # Filtered cells (negative, above, below) - show in orange if > 0
#             self.table.add_slot('body-cell-negative_cells', '''
#                 <q-td :props="props">
#                     <span :class="props.row.negative_cells > 0 ? 'text-orange-600 font-medium' : 'text-grey-5'">
#                         {{ props.row.negative_cells }}
#                     </span>
#                 </q-td>
#             ''')

#             self.table.add_slot('body-cell-above_threshold', '''
#                 <q-td :props="props">
#                     <span :class="props.row.above_threshold > 0 ? 'text-orange-600 font-medium' : 'text-grey-5'">
#                         {{ props.row.above_threshold }}
#                     </span>
#                 </q-td>
#             ''')

#             self.table.add_slot('body-cell-below_min', '''
#                 <q-td :props="props">
#                     <span :class="props.row.below_min > 0 ? 'text-orange-600 font-medium' : 'text-grey-5'">
#                         {{ props.row.below_min }}
#                     </span>
#                 </q-td>
#             ''')

#             # Event handlers - use stored callback
#             if self.on_selection_change:
#                 self.table.on('toggle', lambda e: self.handle_row_toggle(e.args))
#                 self.table.on('select-all', lambda e: self.handle_select_all_toggle(e.args))
            
#             self.table.on('update-corr', lambda e: self.update_corr_rate(e.args))
#             self.table.on('update-min-real', lambda e: self.update_min_real_value(e.args))
#             self.table.on('view', lambda e: self.view_item(e.args))
#             self.table.on('delete', lambda e: self.delete_item(e.args))
#             self.table.on('info', lambda e: self.show_item_details(e.args))

#     def handle_row_toggle(self, item_id):
#         """Handle individual row selection toggle."""
#         print(f"DEBUG: Toggle called for item_id: {item_id}")
#         print(f"DEBUG: Before toggle, selected_items: {self.state.selected_items}")
        
#         # Update state through the stored callback
#         if self.on_selection_change:
#             self.on_selection_change(item_id)
#         else:
#             self.state.toggle_selection(item_id)
        
#         print(f"DEBUG: After toggle, selected_items: {self.state.selected_items}")
        
#         # Full refresh to update everything
#         self.refresh()

#     def handle_select_all_toggle(self, checked):
#         """Handle select all/clear all toggle."""
#         batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
        
#         if checked:  # Select all
#             self.state.selected_items = set(item['id'] for item in batch.get('items', []))
#         else:  # Clear all
#             self.state.selected_items = set()
        
#         # Refresh table to update header checkbox
#         self.refresh()
        
#         # Also refresh bulk edit panel
#         if self.on_data_change:
#             self.on_data_change()
    
#     def show_item_details(self, item_id):
#         """Show detailed preset information in a simple dialog layout."""
#         batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
#         item = next((i for i in batch.get('items', []) if i['id'] == item_id), None)
        
#         if not item:
#             return
        
#         preset_name = item.get('preset_name', 'default')
#         preset = self.ctx.batch_service.get_preset(self.state.batch_id, preset_name) or {}
        
#         with ui.dialog() as dialog, ui.card().classes('w-[700px]'):
#             with ui.row().classes('items-center justify-between mb-4 w-full'):
#                 ui.label(f'Parameters: {item["filename"]}').classes('text-lg font-semibold')
#                 ui.button(icon='close', on_click=dialog.close).props('flat round dense')
            
#             # Configuration header
#             if preset.get('configuration'):
#                 ui.chip(preset['configuration'], color='indigo').props('outline')
            
#             # Simple tabbed parameter display without cards
#             with ui.tabs().classes('w-full') as tabs:
#                 geometry_tab = ui.tab('Geometry')
#                 loads_tab = ui.tab('Loads')
#                 analysis_tab = ui.tab('Analysis')
            
#             with ui.tab_panels(tabs, value=geometry_tab).classes('w-full'):
#                 # Geometry Tab - simple grid layout
#                 with ui.tab_panel(geometry_tab):
#                     with ui.column().classes('p-4 gap-4'):
#                         ui.label('Pipe Dimensions').classes('font-semibold text-gray-700')
#                         with ui.grid(columns=2).classes('gap-x-8 gap-y-2 ml-4'):
#                             ui.label('Pipe Type:').classes('text-sm text-gray-600')
#                             ui.label(preset.get('pipe_type', '-')).classes('font-medium')
                            
#                             ui.label('External Diameter:').classes('text-sm text-gray-600')
#                             ui.label(f"{preset.get('external_diameter_in', '-')} in").classes('font-medium')
                            
#                             ui.label('Internal Diameter:').classes('text-sm text-gray-600')
#                             ui.label(f"{preset.get('internal_diameter_in', '-')} in").classes('font-medium')
                            
#                             ui.label('Wall Thickness:').classes('text-sm text-gray-600')
#                             ui.label(f"{preset.get('nominal_wall_in', '-')} in").classes('font-medium')
                        
#                         ui.separator()
                        
#                         ui.label('Corrosion Parameters').classes('font-semibold text-gray-700')
#                         with ui.grid(columns=2).classes('gap-x-8 gap-y-2 ml-4'):
#                             ui.label('Corrosion Rate:').classes('text-sm text-gray-600')
#                             ui.label(f"{preset.get('corrosion_rate_lml_mm_per_yr', '-')} mm/yr").classes('font-medium')
                            
#                             ui.label('Years in Service:').classes('text-sm text-gray-600')
#                             ui.label(f"{preset.get('years_service', '-')} years").classes('font-medium')
                            
#                             ui.label('Spacing (s):').classes('text-sm text-gray-600')
#                             ui.label(f"{preset.get('s_mm', '-')} mm").classes('font-medium')
                            
#                             ui.label('Start Column:').classes('text-sm text-gray-600')
#                             ui.label(str(preset.get('start_column', '-'))).classes('font-medium')
                
#                 # Loads Tab - simple sections
#                 with ui.tab_panel(loads_tab):
#                     with ui.column().classes('p-4 gap-4'):
#                         ui.label('Collapse Location').classes('font-semibold text-gray-700')
#                         with ui.grid(columns=2).classes('gap-x-8 gap-y-2 ml-4'):
#                             ui.label('Axial Tension:').classes('text-sm text-gray-600')
#                             ui.label(f"{preset.get('axial_tension_kips', '-')} kips").classes('font-medium')
                            
#                             ui.label('Bending M(y):').classes('text-sm text-gray-600')
#                             ui.label(f"{preset.get('bending_my_ft_kips', '-')} ft-kips").classes('font-medium')
                            
#                             ui.label('Collapse Pressure:').classes('text-sm text-gray-600')
#                             ui.label(f"{preset.get('collapse_pressure_psi', '-')} psi").classes('font-medium')
                        
#                         ui.separator()
                        
#                         ui.label('Top Location (Von Mises)').classes('font-semibold text-gray-700')
#                         with ui.grid(columns=2).classes('gap-x-8 gap-y-2 ml-4'):
#                             ui.label('Tension:').classes('text-sm text-gray-600')
#                             ui.label(f"{preset.get('von_mises_top_tension_kips', '-')} kips").classes('font-medium')
                            
#                             ui.label('Bending:').classes('text-sm text-gray-600')
#                             ui.label(f"{preset.get('von_mises_top_bending_ft_kips', '-')} ft-kips").classes('font-medium')
                            
#                             ui.label('Internal Pressure:').classes('text-sm text-gray-600')
#                             ui.label(f"{preset.get('top_internal_pressure_psi', '-')} psi").classes('font-medium')
                        
#                         ui.separator()
                        
#                         ui.label('Bottom Location (Von Mises)').classes('font-semibold text-gray-700')
#                         with ui.grid(columns=2).classes('gap-x-8 gap-y-2 ml-4'):
#                             ui.label('Tension:').classes('text-sm text-gray-600')
#                             ui.label(f"{preset.get('von_mises_bottom_tension_kips', '-')} kips").classes('font-medium')
                            
#                             ui.label('Bending:').classes('text-sm text-gray-600')
#                             ui.label(f"{preset.get('von_mises_bottom_bending_ft_kips', '-')} ft-kips").classes('font-medium')
                            
#                             ui.label('Internal Pressure:').classes('text-sm text-gray-600')
#                             ui.label(f"{preset.get('von_mises_bottom_pressure_psi', '-')} psi").classes('font-medium')
                
#                 # Analysis Tab - simple list
#                 with ui.tab_panel(analysis_tab):
#                     with ui.column().classes('p-4 gap-4'):
#                         ui.label('Analysis Settings').classes('font-semibold text-gray-700')
#                         with ui.grid(columns=2).classes('gap-x-8 gap-y-2 ml-4'):
#                             ui.label('Analysis Mode:').classes('text-sm text-gray-600')
#                             ui.label(preset.get('mode', 'Global')).classes('font-medium')
                            
#                             ui.label('Run Burst:').classes('text-sm text-gray-600')
#                             ui.icon('check' if preset.get('run_burst', True) else 'close')\
#                                 .classes('text-green' if preset.get('run_burst', True) else 'text-gray')
                            
#                             ui.label('Run Collapse:').classes('text-sm text-gray-600')
#                             ui.icon('check' if preset.get('run_collapse', True) else 'close')\
#                                 .classes('text-green' if preset.get('run_collapse', True) else 'text-gray')
                            
#                             ui.label('Run CF Bottom:').classes('text-sm text-gray-600')
#                             ui.icon('check' if preset.get('run_cf_bottom', True) else 'close')\
#                                 .classes('text-green' if preset.get('run_cf_bottom', True) else 'text-gray')
                            
#                             ui.label('Run CF Top:').classes('text-sm text-gray-600')
#                             ui.icon('check' if preset.get('run_cf_top', True) else 'close')\
#                                 .classes('text-green' if preset.get('run_cf_top', True) else 'text-gray')
                            
#                             ui.label('Sensitivity Analysis:').classes('text-sm text-gray-600')
#                             ui.icon('check' if preset.get('run_cf_sensitivity', False) else 'close')\
#                                 .classes('text-orange' if preset.get('run_cf_sensitivity', False) else 'text-gray')
                        
#                         if preset.get('riser_model') or preset.get('joint_type'):
#                             ui.separator()
#                             ui.label('Configuration Info').classes('font-semibold text-gray-700')
#                             with ui.grid(columns=2).classes('gap-x-8 gap-y-2 ml-4'):
#                                 if preset.get('riser_model'):
#                                     ui.label('Riser Model:').classes('text-sm text-gray-600')
#                                     ui.label(preset.get('riser_model', '-')).classes('font-medium')
                                
#                                 if preset.get('joint_type'):
#                                     ui.label('Joint Type:').classes('text-sm text-gray-600')
#                                     ui.label(preset.get('joint_type', '-')).classes('font-medium')
        
#         dialog.open()
    
#     def view_item(self, item_id):
#         """Open item in detailed view."""
#         session_id = self.ctx.batch_service.open_batch_item_in_session(
#             self.state.batch_id, item_id
#         )
#         ui.navigate.to(f'/corrosion/lml/session/{session_id}/calc')

#     def delete_item(self, item_id):
#         """Handle deletion of a batch item."""
#         batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
#         item = next((i for i in batch.get('items', []) if i['id'] == item_id), None)
        
#         if not item:
#             return
        
#         with ui.dialog() as dialog, ui.card():
#             ui.label(f'Remove "{item["filename"]}" from batch?').classes('text-lg')
#             ui.label('This action cannot be undone.').classes('text-sm text-gray-600')
            
#             with ui.row().classes('gap-2 mt-4'):
#                 ui.button('Cancel', on_click=dialog.close).props('flat')
#                 ui.button(
#                     'Remove', 
#                     on_click=lambda: self.confirm_delete(item_id, dialog)
#                 ).props('color=red')
        
#         dialog.open()

#     def confirm_delete(self, item_id, dialog):
#         """Confirm and execute deletion."""
#         try:
#             # Get dataset_id before deleting
#             batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
#             item = next((i for i in batch.get('items', []) if i['id'] == item_id), None)
#             dataset_id = item.get('dataset_id') if item else None
            
#             # Remove from batch
#             self.ctx.batch_service.remove_batch_item(self.state.batch_id, item_id)
            
#             # Clean up cleanliness cache
#             if dataset_id:
#                 self.ctx.cleanliness_cache.invalidate(dataset_id)

#     # def confirm_delete(self, item_id, dialog):
#     #     """Confirm and execute deletion."""
#     #     try:
#     #         self.ctx.batch_service.remove_batch_item(self.state.batch_id, item_id)
            
#             if item_id in self.state.selected_items:
#                 self.state.selected_items.remove(item_id)
            
#             dialog.close()
#             ui.notify('File removed from batch', type='positive')
            
#             if self.on_data_change:
#                 self.on_data_change()
#             else:
#                 self.refresh()

#         except Exception as e:
#             ui.notify(f'Error removing file: {str(e)}', type='negative')

#     def update_corr_rate(self, data):
#         """Update corrosion rate for an item."""
#         item_id = data['id']
#         new_value = float(data['value'])
        
#         # Get the item's preset and update it
#         batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
#         item = next((i for i in batch.get('items', []) if i['id'] == item_id), None)
        
#         if item:
#             preset_name = item.get('preset_name', 'default')
#             preset = self.ctx.batch_service.get_preset(self.state.batch_id, preset_name) or {}
            
#             # Update the value
#             preset['corrosion_rate_lml_mm_per_yr'] = new_value
            
#             # Mark configuration as modified if it was from a preset
#             if preset.get('config_base_model'):
#                 preset['config_is_modified'] = True
#                 base_display = preset.get('config_display', 'Custom').replace(' [Modified]', '')
#                 preset['config_display'] = f"{base_display} [Modified]"
            
#             # Save the updated preset
#             self.ctx.batch_service.save_preset(self.state.batch_id, preset_name, preset)
            
#             # Reset status to pending if needed
#             if item['status'] in ['complete', 'error']:
#                 self.ctx.batch_service.update_item_status(self.state.batch_id, item_id, 'pending')
            
#             #ui.notify(f'Corrosion rate updated to {new_value:.3f} mm/yr', type='positive')
            
#             # Refresh if needed
#             if self.on_data_change:
#                 self.on_data_change()

#     def update_min_real_value(self, data):
#         """Update minimum real value for an item."""
#         item_id = data['id']
#         new_value = float(data['value']) if data['value'] is not None else None
        
#         # Get the item's preset and update it
#         batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
#         item = next((i for i in batch.get('items', []) if i['id'] == item_id), None)
        
#         if item:
#             preset_name = item.get('preset_name', 'default')
#             preset = self.ctx.batch_service.get_preset(self.state.batch_id, preset_name) or {}
            
#             # Update the value
#             preset['minimum_real_value_mm'] = new_value
            
#             # Mark configuration as modified if it was from a preset
#             if preset.get('config_base_model'):
#                 preset['config_is_modified'] = True
#                 base_display = preset.get('config_display', 'Custom').replace(' [Modified]', '')
#                 preset['config_display'] = f"{base_display} [Modified]"
            
#             # Save the updated preset
#             self.ctx.batch_service.save_preset(self.state.batch_id, preset_name, preset)
            
#             # Reset status to pending if needed
#             if item['status'] in ['complete', 'error']:
#                 self.ctx.batch_service.update_item_status(self.state.batch_id, item_id, 'pending')
            
#             if new_value is not None:
#                 ui.notify(f'Min real value updated to {new_value:.3f} mm', type='positive')
#             else:
#                 ui.notify('Min real value cleared', type='positive')
            
#             # Refresh if needed
#             if self.on_data_change:
#                 self.on_data_change()
                
#     def handle_select_all(self, checked):
#         """Handle select all/clear all."""
#         batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
        
#         if checked:  # Select all
#             self.state.selected_items = set(item['id'] for item in batch.get('items', []))
#         else:  # Clear all
#             self.state.selected_items = set()
        
#         self.refresh()















# app/screens/batch/components/batch_table.py
from nicegui import ui
import json
from app.utils.cleanliness import calculate_cleanliness
from .filter_bar import FilterBar, SearchFilter, SelectFilter, RangeFilter, ThresholdFilter

class BatchTable:
    """Enhanced batch table with preset display and tooltips."""
    
    def __init__(self, ctx, state, container):
        self.ctx = ctx
        self.state = state
        self.container = container
        self.table = None
        self.on_data_change = None
        self.on_selection_change = None
        self.on_bulk_edit_refresh = None
        self._selection_task = None
        self._sort_by = None
        self._sort_desc = False
        self._count_label_ref = None
        self._clear_btn_ref = None
        self._init_filters()

    def _init_filters(self):
        """Initialize filter bars per view mode."""
        
        def pipe_match(row, value):
            if value == 'Custom':
                return not row.get('pipe_badge')
            return row.get('pipe_badge') == value
        
        # Common filters shared across all views
        common = [
            SearchFilter(fields=['filename', 'configuration', 'model_name']),
            SelectFilter('status', 'Status', ['pending', 'complete', 'error'], row_field='status'),
            SelectFilter('pipe', 'Pipe', ['MT-S', 'MT-B', 'CK', 'BL', 'Custom'], custom_match=pipe_match),
        ]
        
        self._filter_bars = {
            'inputs': FilterBar(
                filters=common + [],
                on_change=self._apply_filter_to_table
            ),
            'results': FilterBar(
                filters=common + [
                    RangeFilter('min_rl', 'Min RL', row_field='min_rl', unit='yr', width='220px'),
                ],
                on_change=self._apply_filter_to_table
            ),
            'cleanliness': FilterBar(
                filters=common + [
                    RangeFilter('quality', 'Quality', row_field='cleanliness_pct', unit='%', width='200px'),
                ],
                on_change=self._apply_filter_to_table
            ),
        }
        
        self._all_rows = []
        self._count_label_ref = None
        self._clear_btn_ref = None
        self._filters_visible = False
    
    @property
    def filter_bar(self):
        """Get filter bar for current view mode."""
        return self._filter_bars.get(self.state.view_mode, self._filter_bars['inputs'])

    def _sync_common_filters(self, from_view: str, to_view: str):
        """Copy common filter values when switching views."""
        common_keys = ['search', 'status', 'pipe']
        from_bar = self._filter_bars.get(from_view)
        to_bar = self._filter_bars.get(to_view)
        if from_bar and to_bar:
            for key in common_keys:
                if key in from_bar.values and key in to_bar.values:
                    to_bar.values[key] = from_bar.values[key]
    
    def _apply_filter_to_table(self):
        """Lightweight filter — updates table rows without rebuilding filter bar."""
        if not self.table or not self._all_rows:
            return
        filtered = self.filter_bar.apply(self._all_rows)
        self.table.rows = filtered
        self.table.update()
        
        has_active = self.filter_bar.active_count > 0
        if self._count_label_ref:
            if has_active:
                self._count_label_ref.set_text(f'{len(filtered)} of {len(self._all_rows)}')
                self._count_label_ref.set_visibility(True)
            else:
                self._count_label_ref.set_visibility(False)
        
        if self._clear_btn_ref:
            self._clear_btn_ref.set_visibility(has_active)

    def _clear_filters(self):
        """Clear all filters and full rebuild to reset UI widgets."""
        self.filter_bar.clear_all_values()
        self.refresh()

    def get_display_status(self, item: dict) -> str:
        """Get display status - checks in-memory processing state first."""
        # Check in-memory state (real-time accurate)
        if self.ctx.parallel_executor.is_item_processing(item['id']):
            return 'processing'
        
        # Fall back to database status
        return item.get('status', 'pending')

    def get_columns(self):
        """Get columns based on view mode."""
        if self.state.view_mode == 'inputs':
            return [
                {'name': 'select', 'label': '', 'field': 'select', 'align': 'center'},
                {'name': 'status', 'label': 'Status', 'field': 'status', 'align': 'center', 'sortable': True},
                {'name': 'file', 'label': 'File', 'field': 'filename', 'align': 'left', 'sortable': True},
                {'name': 'config', 'label': 'Configuration', 'field': 'configuration', 'align': 'left','sortable': True},
                {'name': 'id', 'label': 'ID (in)', 'field': 'internal_diameter_in', 'align': 'center'},
                {'name': 'od', 'label': 'OD (in)', 'field': 'external_diameter_in', 'align': 'center'},
                {'name': 'thickness', 'label': 'Thickness (in)', 'field': 'nominal_wall_in', 'align': 'center'},
                {'name': 'corr_rate', 'label': 'Corr Rate', 'field': 'corrosion_rate_lml_mm_per_yr', 'align': 'center', 'sortable': True},
                {'name': 'min_real', 'label': 'Min Real (mm)', 'field': 'minimum_real_value_mm', 'align': 'center', 'sortable': True},
                # {'name': 'start_col', 'label': 'Start Col', 'field': 'start_column', 'align': 'center'},
                {'name': 'years', 'label': 'Years', 'field': 'years_service', 'align': 'center'},
                {'name': 's_mm', 'label': 's (mm)', 'field': 's_mm', 'align': 'center'},
                # {'name': 'action', 'label': '', 'field': 'action', 'align': 'center'}
                {'name': 'action', 'label': '', 'field': 'action', 'align': 'center', 'selected_count': len(self.state.selected_items)}
            ]
        elif self.state.view_mode == 'results':
            return [
                {'name': 'select', 'label': '', 'field': 'select', 'align': 'center'},
                {'name': 'status', 'label': 'Status', 'field': 'status', 'align': 'center', 'sortable': True},
                {'name': 'file', 'label': 'File', 'field': 'filename', 'align': 'left', 'sortable': True},
                {'name': 'config', 'label': 'Configuration', 'field': 'configuration', 'align': 'left'},
                {'name': 'collapse_rl', 'label': 'Collapse RL', 'field': 'collapse_rl', 'align': 'center', 'sortable': True},
                {'name': 'burst_rl', 'label': 'Burst RL', 'field': 'burst_rl', 'align': 'center', 'sortable': True},
                {'name': 'cf_bottom_rl', 'label': 'CF Bottom RL', 'field': 'cf_bottom_rl', 'align': 'center', 'sortable': True},
                {'name': 'cf_top_rl', 'label': 'CF Top RL', 'field': 'cf_top_rl', 'align': 'center', 'sortable': True},
                {'name': 'cf_bottom_sens_rl', 'label': 'CF Bottom (S)', 'field': 'cf_bottom_sens_rl', 'align': 'center', 'sortable': True},
                {'name': 'cf_top_sens_rl', 'label': 'CF Top (S)', 'field': 'cf_top_sens_rl', 'align': 'center', 'sortable': True},
                {'name': 'min_rl', 'label': 'Min RL', 'field': 'min_rl', 'align': 'center', 'sortable': True},
                # {'name': 'action', 'label': '', 'field': 'action', 'align': 'center'}
                {'name': 'action', 'label': '', 'field': 'action', 'align': 'center', 'selected_count': len(self.state.selected_items)}
            ]
        else:  # cleanliness view
            return [
                {'name': 'select', 'label': '', 'field': 'select', 'align': 'center'},
                {'name': 'status', 'label': 'Status', 'field': 'status', 'align': 'center', 'sortable': True},
                {'name': 'file', 'label': 'File', 'field': 'filename', 'align': 'left', 'sortable': True},
                {'name': 'cleanliness', 'label': 'Cleanliness', 'field': 'cleanliness_pct', 'align': 'center', 'sortable': True},
                {'name': 'total_cells', 'label': 'Total Cells', 'field': 'total_cells', 'align': 'center', 'sortable': True},
                {'name': 'empty_cells', 'label': 'Empty', 'field': 'empty_cells', 'align': 'center', 'sortable': True},
                {'name': 'negative_cells', 'label': 'Negative', 'field': 'negative_cells', 'align': 'center', 'sortable': True},
                {'name': 'above_threshold', 'label': 'Above Thresh', 'field': 'above_threshold', 'align': 'center', 'sortable': True},
                {'name': 'below_min', 'label': 'Below Min', 'field': 'below_min', 'align': 'center', 'sortable': True},
                {'name': 'valid_cells', 'label': 'Valid', 'field': 'valid_cells', 'align': 'center', 'sortable': True},
                # {'name': 'action', 'label': '', 'field': 'action', 'align': 'center'}
                {'name': 'action', 'label': '', 'field': 'action', 'align': 'center', 'selected_count': len(self.state.selected_items)}
            ]


    def build_rows(self):
        """Build table rows with configuration display."""
        batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
        if not batch:
            return []
        
        rows = []
        all_inputs = self.ctx.batch_service.get_all_item_inputs(self.state.batch_id)

        for item in batch.get('items', []):
            preset = all_inputs.get(item['id'], {})
        # for item in batch.get('items', []):
        #     # preset_name = item.get('preset_name', 'default')
        #     # preset = self.ctx.batch_service.get_preset(self.state.batch_id, preset_name) or {}
        #     preset = self.ctx.batch_service.get_item_inputs(self.state.batch_id, item['id'])
            
            row = {
                'id': item['id'],
                'select': item['id'] in self.state.selected_items,
                'status': self.get_display_status(item),
                'filename': item['filename'][:30],
                'action': item['id'],
                'preset_data': preset,
                'epoch': self.state.selection_epoch,
                'is_compressed': item.get('is_compressed', 0),
                'original_grid_size': item.get('original_grid_size', ''),
                'compressed_grid_size': item.get('compressed_grid_size', ''),
            }
            
            row['configuration'] = preset.get('config_display', 'Custom')[:30]
            
            # Badge data for configuration column
            pipe_type = preset.get('pipe_type', '')
            joint_type = preset.get('config_base_joint') or preset.get('joint_type', '')
            
            if pipe_type == 'Main Tube' and joint_type == 'Buoyant':
                row['pipe_badge'] = 'MT-B'
                row['pipe_label'] = 'Main Tube · Buoyant'
            elif pipe_type == 'Main Tube':
                row['pipe_badge'] = 'MT-S'
                row['pipe_label'] = 'Main Tube · Slick'
            elif pipe_type == 'Choke/Kill Line':
                row['pipe_badge'] = 'CK'
                row['pipe_label'] = 'Choke/Kill'
            elif pipe_type == 'Booster Line':
                row['pipe_badge'] = 'BL'
                row['pipe_label'] = 'Booster'
            else:
                row['pipe_badge'] = None
                row['pipe_label'] = None
            
            row['model_name'] = preset.get('config_base_model', '')
            row['config_modified'] = preset.get('config_is_modified', False)


            if self.state.view_mode == 'inputs':
                # ... existing inputs code ...
                corr_rate = preset.get('corrosion_rate_lml_mm_per_yr', '-')
                if isinstance(corr_rate, (int, float)):
                    row['corrosion_rate_lml_mm_per_yr'] = f"{corr_rate:.3f}"
                else:
                    row['corrosion_rate_lml_mm_per_yr'] = str(corr_rate)
                    
                row.update({
                    'internal_diameter_in': f"{preset.get('internal_diameter_in', '-'):.2f}" if isinstance(preset.get('internal_diameter_in'), (int, float)) else '-',
                    'external_diameter_in': f"{preset.get('external_diameter_in', '-'):.2f}" if isinstance(preset.get('external_diameter_in'), (int, float)) else '-',
                    'nominal_wall_in': f"{preset.get('nominal_wall_in', '-'):.3f}" if isinstance(preset.get('nominal_wall_in'), (int, float)) else '-',
                    'start_column': str(preset.get('start_column', '-')),
                    'years_service': f"{preset.get('years_service', '-'):.1f}" if isinstance(preset.get('years_service'), (int, float)) else '-',
                    'minimum_real_value_mm': f"{preset.get('minimum_real_value_mm', '-'):.3f}" if isinstance(preset.get('minimum_real_value_mm'), (int, float)) else '-',
                    's_mm': f"{preset.get('s_mm', '-'):.1f}" if isinstance(preset.get('s_mm'), (int, float)) else '-',
                })
                
            elif self.state.view_mode == 'results':
                # ... existing results code ...
                if item.get('results_summary'):
                    summary = json.loads(item['results_summary']) if isinstance(item['results_summary'], str) else item['results_summary']
                    row.update({
                        'collapse_rl': f"{summary.get('collapse_rl', 0):.1f}" if summary.get('collapse_rl') is not None else '-',
                        'burst_rl': f"{summary.get('burst_rl', 0):.1f}" if summary.get('burst_rl') is not None else '-',
                        'cf_bottom_rl': f"{summary.get('cf_bottom_rl', 0):.1f}" if summary.get('cf_bottom_rl') is not None else '-',
                        'cf_top_rl': f"{summary.get('cf_top_rl', 0):.1f}" if summary.get('cf_top_rl') is not None else '-',
                        'cf_bottom_sens_rl': f"{summary.get('cf_bottom_sens_rl', 0):.1f}" if summary.get('cf_bottom_sens_rl') is not None else '-',
                        'cf_top_sens_rl': f"{summary.get('cf_top_sens_rl', 0):.1f}" if summary.get('cf_top_sens_rl') is not None else '-',
                        'min_rl': f"{summary.get('min_rl', 0):.1f}" if summary.get('min_rl') is not None else '-'
                    })
                else:
                    row.update({
                        'collapse_rl': '-', 'burst_rl': '-', 'cf_bottom_rl': '-', 'cf_top_rl': '-',
                        'cf_bottom_sens_rl': '-', 'cf_top_sens_rl': '-', 'min_rl': '-'
                    })
                    
            else:  # cleanliness view
                # Calculate cleanliness on-demand
                cleanliness_data = self._get_item_cleanliness(item, preset)
                row.update(cleanliness_data)
            
            rows.append(row)
        
        return rows

    # def _get_item_cleanliness(self, item, preset):
    #     """Get cleanliness for a single item using cache."""
    #     try:
    #         dataset_id = item.get('dataset_id')
    #         if not dataset_id:
    #             raise ValueError("No dataset_id")
            
    #         # Use the centralized cache
    #         stats = self.ctx.cleanliness_cache.get_stats(dataset_id, preset)
            
    #         if stats is None:
    #             raise ValueError("Calculation failed")
            
    #         return {
    #             'cleanliness_pct': stats.final_cleanliness_pct,
    #             'cleanliness_color': self._get_cleanliness_color(stats.final_cleanliness_pct),
    #             'total_cells': stats.total_cells,
    #             'empty_cells': stats.original_empty,
    #             'negative_cells': stats.negative_values,
    #             'above_threshold': stats.above_threshold,
    #             'below_min': stats.below_min_real,
    #             'valid_cells': stats.valid_cells,
    #             'filtered_total': stats.total_filtered,
    #         }
    #     except Exception as e:
    #         print(f"Error getting cleanliness for {item.get('filename', 'unknown')}: {e}")
    #         return {
    #             'cleanliness_pct': None,
    #             'cleanliness_color': 'grey',
    #             'total_cells': '-',
    #             'empty_cells': '-',
    #             'negative_cells': '-',
    #             'above_threshold': '-',
    #             'below_min': '-',
    #             'valid_cells': '-',
    #             'filtered_total': '-',
    #         }

    def _get_item_cleanliness(self, item, preset):
        """Get cleanliness - returns loading state if not cached."""
        try:
            dataset_id = item.get('dataset_id')
            if not dataset_id:
                return self._empty_cleanliness_row(loading=False)
            
            # Check if cached WITHOUT calculating
            if not self.ctx.cleanliness_cache.is_cached(dataset_id, preset):
                # Not in cache - return loading state
                return self._empty_cleanliness_row(loading=True)
            
            # Get cached stats
            stats = self.ctx.cleanliness_cache.get_stats(dataset_id, preset)
            
            if stats is None:
                return self._empty_cleanliness_row(loading=False)
            
            return {
                'cleanliness_pct': stats.final_cleanliness_pct,
                'cleanliness_loading': False,
                'cleanliness_color': self._get_cleanliness_color(stats.final_cleanliness_pct),
                'total_cells': stats.total_cells,
                'empty_cells': stats.original_empty,
                'negative_cells': stats.negative_values,
                'above_threshold': stats.above_threshold,
                'below_min': stats.below_min_real,
                'valid_cells': stats.valid_cells,
                'filtered_total': stats.total_filtered,
            }
        except Exception as e:
            print(f"Error getting cleanliness for {item.get('filename', 'unknown')}: {e}")
            return self._empty_cleanliness_row(loading=False)

    def _empty_cleanliness_row(self, loading: bool = False):
        """Return empty/loading cleanliness row data."""
        return {
            'cleanliness_pct': None,
            'cleanliness_loading': loading,
            'cleanliness_color': 'grey',
            'total_cells': '-',
            'empty_cells': '-',
            'negative_cells': '-',
            'above_threshold': '-',
            'below_min': '-',
            'valid_cells': '-',
            'filtered_total': '-',
        }

    def _get_cleanliness_color(self, pct):
        """Get color based on cleanliness percentage."""
        if pct is None:
            return 'grey'
        if pct >= 90:
            return 'green'
        elif pct >= 70:
            return 'light-green'
        elif pct >= 50:
            return 'orange'
        else:
            return 'red'
    

    def refresh(self, on_selection_change=None):
        """Refresh table with enhanced display."""
        # Store the callback if provided
        if on_selection_change is not None:
            self.on_selection_change = on_selection_change
        
        # ALWAYS do a full rebuild
        self.container.clear()
        if hasattr(self, 'last_view_mode') and self.last_view_mode != self.state.view_mode:
            self._sync_common_filters(self.last_view_mode, self.state.view_mode)
        self.last_view_mode = self.state.view_mode
        
        columns = self.get_columns()
        rows = self.build_rows()
        
        # Calculate selection state for header checkbox
        selected_count = sum(1 for row in rows if row.get('select'))
        total_count = len(rows)
        
        # Update the select column with current state
        for col in columns:
            if col['name'] == 'select':
                col['all_selected'] = selected_count == total_count and total_count > 0
                col['some_selected'] = 0 < selected_count < total_count
                col['epoch'] = self.state.selection_epoch
        
        

        # with self.container:
        #     self._all_rows = rows
        #     filtered_rows = self.filter_bar.apply(rows)
            
        #     # Filter bar — with persistent count label
        #     with ui.row().classes('items-center gap-3 mb-2').style('flex-wrap: nowrap;'):
        #         self.filter_bar.render_inputs()
                
        #         # Count label — updated in-place by _apply_filter_to_table
        #         self._count_label_ref = ui.label(
        #             f'{len(filtered_rows)} of {len(rows)}'
        #         ).style('font-size: 11px; color: #64748b; font-weight: 500;')
        #         self._count_label_ref.set_visibility(self.filter_bar.active_count > 0)
                
        #         ui.button(icon='filter_alt_off', on_click=self._clear_filters).props(
        #             'flat round dense size=xs'
        #         ).style('color: #94a3b8;').tooltip('Clear all filters').set_visibility(
        #             self.filter_bar.active_count > 0
        #         )

        with self.container:
            self._all_rows = rows
            filtered_rows = self.filter_bar.apply(rows)
            
            # Filter toggle + count
            with ui.row().classes('items-center gap-2 mb-1'):
                def toggle_filters():
                    self._filters_visible = not self._filters_visible
                    filter_row.set_visibility(self._filters_visible)
                
                ui.button(
                    icon='filter_list' if not self._filters_visible else 'filter_list_off',
                    on_click=toggle_filters
                ).props('flat round dense size=sm').style('color: #64748b;').tooltip(
                    'Hide filters' if self._filters_visible else 'Show filters'
                )
                
                ui.label('Filters').style('font-size: 12px; color: #64748b; font-weight: 500;')
                
                # Count + clear
                self._count_label_ref = ui.label(
                    f'{len(filtered_rows)} of {len(rows)}'
                ).style('font-size: 11px; color: #64748b; font-weight: 500;')
                self._count_label_ref.set_visibility(self.filter_bar.active_count > 0)
                
                self._clear_btn_ref = ui.button(
                    icon='filter_alt_off', on_click=self._clear_filters
                ).props('flat round dense size=xs').style('color: #94a3b8;').tooltip('Clear all filters')
                self._clear_btn_ref.set_visibility(self.filter_bar.active_count > 0)
            
            # Collapsible filter inputs
            filter_row = ui.row().classes('items-center gap-3 mb-2').style('flex-wrap: nowrap;')
            filter_row.set_visibility(self._filters_visible)
            with filter_row:
                self.filter_bar.render_inputs()

            # Build pagination with stored sort
            pagination = {'rowsPerPage': 0, 'sortBy': self._sort_by, 'descending': self._sort_desc}
            # self.table = ui.table(columns=columns, rows=rows, pagination=pagination).props('dense flat')
            self.table = ui.table(columns=columns, rows=filtered_rows, pagination=pagination).props('dense flat')
            
            # Track sort changes
            def on_sort_change(e):
                if isinstance(e.args, dict):
                    self._sort_by = e.args.get('sortBy')
                    self._sort_desc = e.args.get('descending', False)
                elif isinstance(e.args, list) and len(e.args) > 0:
                    p = e.args[0] if isinstance(e.args[0], dict) else e.args
                    if isinstance(p, dict):
                        self._sort_by = p.get('sortBy')
                        self._sort_desc = p.get('descending', False)
            
            self.table.on('update:pagination', on_sort_change)
            
            # Header checkbox with tri-state
            self.table.add_slot('header-cell-select', '''
                <q-th :props="props" auto-width>
                    <q-checkbox
                        :model-value="props.col.all_selected"
                        :indeterminate="props.col.some_selected"
                        @update:model-value="$parent.$emit('select-all', $event)"
                    />
                </q-th>
            ''')
            
            # self.table.add_slot('body-cell-select', '''
            #     <q-td :props="props">
            #         <q-checkbox 
            #             :key="`checkbox-${props.row.id}-${props.row.select}-${props.row.epoch}`"
            #             :model-value="props.row.select"
            #             @update:model-value="$parent.$emit('toggle', props.row.id)" 
            #         />
            #     </q-td>
            # ''')

            self.table.add_slot('body-cell-select', '''
                <q-td :props="props">
                    <q-checkbox 
                        :model-value="props.row.select"
                        @update:model-value="props.row.select = $event; $parent.$emit('toggle', props.row.id)" 
                    />
                </q-td>
            ''')
            
            # Header for action column - shows bulk delete when items selected
            # self.table.add_slot('header-cell-action', f'''
            #     <q-th :props="props" auto-width>
            #         <q-btn 
            #             v-if="{len(self.state.selected_items)} > 0"
            #             icon="delete_sweep" 
            #             flat 
            #             dense
            #             round
            #             size="sm"
            #             style="color: #dc2626;"
            #             @click="$parent.$emit('bulk-delete')">
            #             <q-tooltip>Delete {len(self.state.selected_items)} selected</q-tooltip>
            #         </q-btn>
            #     </q-th>
            # ''')


            self.table.add_slot('header-cell-action', '''
                <q-th :props="props" auto-width>
                    <q-btn 
                        v-if="props.col.selected_count > 0"
                        icon="delete_sweep" 
                        flat 
                        dense
                        round
                        size="sm"
                        style="color: #dc2626;"
                        @click="$parent.$emit('bulk-delete')">
                        <q-tooltip>Delete {{ props.col.selected_count }} selected</q-tooltip>
                    </q-btn>
                </q-th>
            ''')

            # self.table.add_slot('body-cell-status', '''
            #     <q-td :props="props">
            #         <div class="row items-center gap-1 no-wrap">
            #             <q-chip 
            #                 :color="props.row.status === 'complete' ? 'green' : 
            #                     props.row.status === 'error' ? 'red' : 
            #                     props.row.status === 'processing' ? 'blue' : 
            #                     props.row.status === 'pending' ? 'orange' : 'grey'" 
            #                 text-color="white"
            #                 size="sm"
            #                 class="font-medium">
            #                 {{ props.row.status.toUpperCase() }}
            #             </q-chip>
                        
            #             <q-btn 
            #                 v-if="props.row.is_compressed"
            #                 icon="compress"
            #                 round
            #                 flat
            #                 dense
            #                 color="orange"
            #                 size="sm">
            #                 <q-tooltip v-if="props.row.original_grid_size && props.row.compressed_grid_size">
            #                     {{ props.row.original_grid_size }} -> {{ props.row.compressed_grid_size }}
            #                 </q-tooltip>
            #             </q-btn>
            #         </div>
            #     </q-td>
            # ''')

            self.table.add_slot('body-cell-status', '''
                <q-td :props="props">
                    <div class="row items-center gap-2 no-wrap">
                        <span 
                            :style="{
                                display: 'inline-block',
                                width: '80px',
                                textAlign: 'center',
                                fontSize: '10px',
                                fontWeight: 600,
                                padding: '5px 0',
                                borderRadius: '4px',
                                textTransform: 'uppercase',
                                letterSpacing: '0.5px',
                                background: props.row.status === 'complete' ? '#dcfce7' : 
                                        props.row.status === 'error' ? '#fee2e2' : 
                                        props.row.status === 'processing' ? '#dbeafe' : 
                                        props.row.status === 'pending' ? '#fed7aa' : '#f1f5f9',
                                color: props.row.status === 'complete' ? '#15803d' : 
                                    props.row.status === 'error' ? '#b91c1c' : 
                                    props.row.status === 'processing' ? '#1d4ed8' : 
                                    props.row.status === 'pending' ? '#c2410c' : '#475569'
                            }">
                            {{ props.row.status }}
                        </span>
                        
                        <q-icon 
                            v-if="props.row.is_compressed"
                            name="compress"
                            size="16px"
                            style="color: #f97316;">
                            <q-tooltip>{{ props.row.original_grid_size }} -> {{ props.row.compressed_grid_size }}</q-tooltip>
                        </q-icon>
                    </div>
                </q-td>
            ''')
            
            # Corrosion rate editable field
            self.table.add_slot('body-cell-corr_rate', '''
                <q-td :props="props" class="cursor-pointer">
                    <div v-if="!props.row.editing_corr" 
                        @click="props.row.editing_corr = true"
                        class="hover:bg-blue-50 px-2 py-1 rounded transition-colors">
                        {{ props.row.corrosion_rate_lml_mm_per_yr }}
                        <q-icon name="edit" size="14px" class="q-ml-xs text-grey-6" />
                        <q-tooltip>Click to edit</q-tooltip>
                    </div>
                    <div v-else class="row items-center no-wrap">
                        <q-input 
                            v-model.number="props.row.corrosion_rate_lml_mm_per_yr"
                            dense
                            outlined
                            type="number"
                            step="0.001"
                            @blur="$parent.$emit('update-corr', {id: props.row.id, value: props.row.corrosion_rate_lml_mm_per_yr}); props.row.editing_corr = false"
                            @keyup.enter="$parent.$emit('update-corr', {id: props.row.id, value: props.row.corrosion_rate_lml_mm_per_yr}); props.row.editing_corr = false"
                            @keyup.escape="props.row.editing_corr = false"
                            autofocus
                            input-class="text-right"
                            style="width: 80px"
                        />
                        <span class="q-ml-xs text-caption text-grey-7" style="white-space: nowrap">mm/yr</span>
                    </div>
                </q-td>
            ''')
            
            # Min Real Value editable field
            self.table.add_slot('body-cell-min_real', '''
                <q-td :props="props" class="cursor-pointer">
                    <div v-if="!props.row.editing_min_real" 
                        @click="props.row.editing_min_real = true"
                        class="hover:bg-blue-50 px-2 py-1 rounded transition-colors">
                        {{ props.row.minimum_real_value_mm }}
                        <q-icon name="edit" size="14px" class="q-ml-xs text-grey-6" />
                        <q-tooltip>Click to edit</q-tooltip>
                    </div>
                    <div v-else class="row items-center no-wrap">
                        <q-input 
                            v-model.number="props.row.minimum_real_value_mm"
                            dense
                            outlined
                            type="number"
                            step="0.001"
                            @blur="$parent.$emit('update-min-real', {id: props.row.id, value: props.row.minimum_real_value_mm}); props.row.editing_min_real = false"
                            @keyup.enter="$parent.$emit('update-min-real', {id: props.row.id, value: props.row.minimum_real_value_mm}); props.row.editing_min_real = false"
                            @keyup.escape="props.row.editing_min_real = false"
                            autofocus
                            input-class="text-right"
                            style="width: 110px"
                        />
                        <span class="q-ml-xs text-caption text-grey-7" style="white-space: nowrap">mm</span>
                    </div>
                </q-td>
            ''')


            # # Configuration column with tooltip
            # self.table.add_slot('body-cell-config', '''
            #     <q-td :props="props">
            #         <div>
            #             {{ props.row.configuration }}
            #             <q-tooltip v-if="props.row.configuration !== 'Default'" 
            #                     class="bg-indigo-8" 
            #                     anchor="center left" 
            #                     self="center right"
            #                     :offset="[10, 0]"
            #                     max-width="400px">
            #                 <div class="text-xs">
            #                     <div v-if="props.row.preset_data" class="q-gutter-xs">
            #                         <div class="text-weight-bold q-mb-sm">Applied Configuration:</div>
            #                         <div v-if="props.row.preset_data.riser_model">
            #                             Model: {{ props.row.preset_data.riser_model }}
            #                         </div>
            #                         <div v-if="props.row.preset_data.pipe_type">
            #                             Pipe: {{ props.row.preset_data.pipe_type }}
            #                         </div>
            #                         <div v-if="props.row.preset_data.joint_type">
            #                             Joint: {{ props.row.preset_data.joint_type }}
            #                         </div>
            #                         <q-separator class="q-my-xs" dark />
            #                         <div>OD: {{ props.row.preset_data.external_diameter_in || '-' }} in</div>
            #                         <div>ID: {{ props.row.preset_data.internal_diameter_in || '-' }} in</div>
            #                         <div>Wall: {{ props.row.preset_data.nominal_wall_in || '-' }} in</div>
            #                         <div>Corr Rate: {{ props.row.preset_data.corrosion_rate_lml_mm_per_yr || '-' }} mm/yr</div>
            #                         <div>Axial Tension: {{ props.row.preset_data.axial_tension_kips || '-' }} kips</div>
            #                         <div>Top Pressure: {{ props.row.preset_data.top_internal_pressure_psi || '-' }} psi</div>
            #                         <q-separator class="q-my-xs" dark />
            #                         <div class="text-caption">Hover over values to see more details</div>
            #                     </div>
            #                 </div>
            #             </q-tooltip>
            #         </div>
            #     </q-td>
            # ''')


            # Configuration column with badges
            self.table.add_slot('body-cell-config', '''
                <q-td :props="props">
                    <div v-if="props.row.pipe_badge" class="row items-center no-wrap" style="gap: 6px;">
                        <span :style="{
                                display: 'inline-flex',
                                alignItems: 'center',
                                gap: '5px',
                                fontSize: '11px',
                                fontWeight: 600,
                                padding: '4px 10px',
                                borderRadius: '4px',
                                whiteSpace: 'nowrap',
                                letterSpacing: '0.3px',
                                border: '1px solid',
                                borderColor: props.row.pipe_badge === 'MT-B' ? '#93c5fd' :
                                             props.row.pipe_badge === 'MT-S' ? '#a5b4fc' :
                                             props.row.pipe_badge === 'CK' ? '#fcd34d' :
                                             props.row.pipe_badge === 'BL' ? '#6ee7b7' : '#cbd5e1',
                                background: props.row.pipe_badge === 'MT-B' ? '#eff6ff' :
                                            props.row.pipe_badge === 'MT-S' ? '#eef2ff' :
                                            props.row.pipe_badge === 'CK' ? '#fffbeb' :
                                            props.row.pipe_badge === 'BL' ? '#ecfdf5' : '#f8fafc',
                                color: props.row.pipe_badge === 'MT-B' ? '#1e40af' :
                                       props.row.pipe_badge === 'MT-S' ? '#3730a3' :
                                       props.row.pipe_badge === 'CK' ? '#92400e' :
                                       props.row.pipe_badge === 'BL' ? '#065f46' : '#475569'
                            }">
                            {{ props.row.pipe_label }}
                        </span>
                        <span v-if="props.row.model_name"
                            style="font-size: 11px; color: #475569; font-weight: 500; max-width: 110px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">
                            {{ props.row.model_name }}
                        </span>
                        <span v-if="props.row.config_modified"
                            style="display: inline-block; width: 6px; height: 6px; border-radius: 50%; background: #f59e0b; flex-shrink: 0;">
                            <q-tooltip>Modified from preset</q-tooltip>
                        </span>
                        <q-tooltip class="bg-indigo-8" anchor="center left" self="center right" :offset="[10, 0]" max-width="400px">
                            <div class="text-xs q-gutter-xs">
                                <div class="text-weight-bold q-mb-sm">{{ props.row.configuration }}</div>
                                <div>OD: {{ props.row.preset_data.external_diameter_in || '-' }} in</div>
                                <div>ID: {{ props.row.preset_data.internal_diameter_in || '-' }} in</div>
                                <div>Wall: {{ props.row.preset_data.nominal_wall_in || '-' }} in</div>
                                <div>Corr Rate: {{ props.row.preset_data.corrosion_rate_lml_mm_per_yr || '-' }} mm/yr</div>
                            </div>
                        </q-tooltip>
                    </div>
                    <div v-else style="display: inline-flex; align-items: center; gap: 5px; font-size: 11px; font-weight: 600; padding: 4px 10px; border-radius: 4px; background: #f1f5f9; color: #94a3b8; border: 1px solid #e2e8f0;">
                        Custom
                    </div>
                </q-td>
            ''')
            
            # Action column
            # self.table.add_slot('body-cell-action', '''
            #     <q-td :props="props">
            #         <q-btn icon="visibility" flat dense round 
            #             @click="$parent.$emit('view', props.row.action)" 
            #             color="primary">
            #             <q-tooltip>View/Edit Details</q-tooltip>
            #         </q-btn>
            #         <q-btn icon="info" flat dense round 
            #             @click="$parent.$emit('info', props.row.action)" 
            #             color="indigo"
            #             class="q-ml-sm">
            #             <q-tooltip>Show All Parameters</q-tooltip>
            #         </q-btn>
            #         <q-btn icon="delete" flat dense round 
            #             @click="$parent.$emit('delete', props.row.action)" 
            #             color="red"
            #             class="q-ml-sm">
            #             <q-tooltip>Remove from batch</q-tooltip>
            #         </q-btn>
            #     </q-td>
            # ''')
            
            self.table.add_slot('body-cell-action', '''
                <q-td :props="props">
                    <div class="row items-center no-wrap" style="gap: 4px;">
                        <q-btn 
                            icon="open_in_new" 
                            flat 
                            dense 
                            round
                            size="sm"
                            @click="$parent.$emit('view', props.row.action)"
                            style="color: #94a3b8;"
                            class="action-btn-view">
                            <q-tooltip>View Details</q-tooltip>
                        </q-btn>
                        <q-btn 
                            icon="info_outline" 
                            flat 
                            dense 
                            round
                            size="sm"
                            @click="$parent.$emit('info', props.row.action)"
                            style="color: #94a3b8;"
                            class="action-btn-info">
                            <q-tooltip>Parameters</q-tooltip>
                        </q-btn>
                        <q-btn 
                            icon="delete_outline" 
                            flat 
                            dense 
                            round
                            size="sm"
                            @click="$parent.$emit('delete', props.row.action)"
                            style="color: #cbd5e1;"
                            class="action-btn-delete">
                            <q-tooltip>Remove</q-tooltip>
                        </q-btn>
                    </div>
                </q-td>
            ''')


            # Cleanliness column with colored badge
            # self.table.add_slot('body-cell-cleanliness', '''
            #     <q-td :props="props">
            #         <q-spinner-dots 
            #             v-if="props.row.cleanliness_loading"
            #             color="primary"
            #             size="24px"
            #         />
            #         <q-chip 
            #             v-else-if="props.row.cleanliness_pct !== null"
            #             :color="props.row.cleanliness_color"
            #             text-color="white"
            #             size="md"
            #             class="font-bold">
            #             {{ props.row.cleanliness_pct.toFixed(1) }}%
            #         </q-chip>
            #         <span v-else class="text-grey">-</span>
            #     </q-td>
            # ''')

            self.table.add_slot('body-cell-cleanliness', '''
                <q-td :props="props">
                    <q-spinner-dots 
                        v-if="props.row.cleanliness_loading"
                        color="primary"
                        size="20px"
                    />
                    <span 
                        v-else-if="props.row.cleanliness_pct !== null"
                        :style="{
                            display: 'inline-block',
                            width: '64px',
                            textAlign: 'center',
                            fontSize: '11px',
                            fontWeight: 700,
                            padding: '5px 0',
                            borderRadius: '4px',
                            background: props.row.cleanliness_pct >= 90 ? '#dcfce7' : 
                                    props.row.cleanliness_pct >= 70 ? '#fef3c7' : 
                                    props.row.cleanliness_pct >= 60 ? '#fed7aa' : '#fecaca',
                            color: props.row.cleanliness_pct >= 90 ? '#15803d' : 
                                props.row.cleanliness_pct >= 70 ? '#b45309' : 
                                props.row.cleanliness_pct >= 60 ? '#c2410c' : '#b91c1c'
                        }">
                        {{ props.row.cleanliness_pct.toFixed(1) }}%
                    </span>
                    <span v-else style="color: #94a3b8;">-</span>
                </q-td>
            ''')

            # # Valid cells with highlight
            # self.table.add_slot('body-cell-valid_cells', '''
            #     <q-td :props="props">
            #         <span class="font-semibold text-green-700">
            #             {{ props.row.valid_cells }}
            #         </span>
            #     </q-td>
            # ''')

            # # Filtered cells (negative, above, below) - show in orange if > 0
            # self.table.add_slot('body-cell-negative_cells', '''
            #     <q-td :props="props">
            #         <span :class="props.row.negative_cells > 0 ? 'text-orange-600 font-medium' : 'text-grey-5'">
            #             {{ props.row.negative_cells }}
            #         </span>
            #     </q-td>
            # ''')

            # self.table.add_slot('body-cell-above_threshold', '''
            #     <q-td :props="props">
            #         <span :class="props.row.above_threshold > 0 ? 'text-orange-600 font-medium' : 'text-grey-5'">
            #             {{ props.row.above_threshold }}
            #         </span>
            #     </q-td>
            # ''')

            # self.table.add_slot('body-cell-below_min', '''
            #     <q-td :props="props">
            #         <span :class="props.row.below_min > 0 ? 'text-orange-600 font-medium' : 'text-grey-5'">
            #             {{ props.row.below_min }}
            #         </span>
            #     </q-td>
            # ''')

            # FIND AND REPLACE body-cell-valid_cells:
            self.table.add_slot('body-cell-valid_cells', '''
                <q-td :props="props">
                    <q-spinner-dots v-if="props.row.cleanliness_loading" color="grey" size="16px" />
                    <span v-else class="font-semibold text-green-700">
                        {{ props.row.valid_cells }}
                    </span>
                </q-td>
            ''')

            # FIND AND REPLACE body-cell-negative_cells:
            self.table.add_slot('body-cell-negative_cells', '''
                <q-td :props="props">
                    <q-spinner-dots v-if="props.row.cleanliness_loading" color="grey" size="16px" />
                    <span v-else :class="props.row.negative_cells > 0 ? 'text-orange-600 font-medium' : 'text-grey-5'">
                        {{ props.row.negative_cells }}
                    </span>
                </q-td>
            ''')

            # FIND AND REPLACE body-cell-above_threshold:
            self.table.add_slot('body-cell-above_threshold', '''
                <q-td :props="props">
                    <q-spinner-dots v-if="props.row.cleanliness_loading" color="grey" size="16px" />
                    <span v-else :class="props.row.above_threshold > 0 ? 'text-orange-600 font-medium' : 'text-grey-5'">
                        {{ props.row.above_threshold }}
                    </span>
                </q-td>
            ''')

            # FIND AND REPLACE body-cell-below_min:
            self.table.add_slot('body-cell-below_min', '''
                <q-td :props="props">
                    <q-spinner-dots v-if="props.row.cleanliness_loading" color="grey" size="16px" />
                    <span v-else :class="props.row.below_min > 0 ? 'text-orange-600 font-medium' : 'text-grey-5'">
                        {{ props.row.below_min }}
                    </span>
                </q-td>
            ''')
            
            # ADD these after the other cleanliness slots:
            self.table.add_slot('body-cell-total_cells', '''
                <q-td :props="props">
                    <q-spinner-dots v-if="props.row.cleanliness_loading" color="grey" size="16px" />
                    <span v-else>{{ props.row.total_cells }}</span>
                </q-td>
            ''')

            self.table.add_slot('body-cell-empty_cells', '''
                <q-td :props="props">
                    <q-spinner-dots v-if="props.row.cleanliness_loading" color="grey" size="16px" />
                    <span v-else>{{ props.row.empty_cells }}</span>
                </q-td>
            ''')

            self.table.add_slot('bottom', '''
                
            ''')
    
            # Event handlers - use stored callback
            if self.on_selection_change:
                self.table.on('toggle', lambda e: self.handle_row_toggle(e.args))
                self.table.on('select-all', lambda e: self.handle_select_all_toggle(e.args))
            
            self.table.on('update-corr', lambda e: self.update_corr_rate(e.args))
            self.table.on('update-min-real', lambda e: self.update_min_real_value(e.args))
            self.table.on('view', lambda e: self.view_item(e.args))
            self.table.on('delete', lambda e: self.delete_item(e.args))
            self.table.on('info', lambda e: self.show_item_details(e.args))
            self.table.on('bulk-delete', lambda: self._handle_bulk_delete())

    # def handle_row_toggle(self, item_id):
    #     """Handle individual row selection toggle."""
    #     print(f"DEBUG: Toggle called for item_id: {item_id}")
    #     print(f"DEBUG: Before toggle, selected_items: {self.state.selected_items}")
        
    #     # Update state through the stored callback
    #     if self.on_selection_change:
    #         self.on_selection_change(item_id)
    #     else:
    #         self.state.toggle_selection(item_id)
        
    #     print(f"DEBUG: After toggle, selected_items: {self.state.selected_items}")
        
    #     # Full refresh to update everything
    #     self.refresh()

    def handle_row_toggle(self, item_id):
        """Handle individual row selection toggle — returns instantly."""
        import asyncio
        
        self.state.toggle_selection(item_id)
        self.state.selection_epoch += 1
        
        # Update Python-side row data only (no table.update, no bulk edit)
        if self.table:
            for row in self.table.rows:
                if row['id'] == item_id:
                    row['select'] = item_id in self.state.selected_items
                    break
        
        # Cancel previous deferred task
        if self._selection_task and not self._selection_task.done():
            self._selection_task.cancel()
        
        # Defer ALL heavy work to a background task
        self._selection_task = asyncio.create_task(self._deferred_selection_work())
    
    async def _deferred_selection_work(self):
        """Runs after handler returns — browser is free during the sleep."""
        import asyncio
        try:
            await asyncio.sleep(0.3)
        except asyncio.CancelledError:
            return
        
        # Now push header updates
        if self.table:
            selected_count = sum(1 for r in self.table.rows if r.get('select'))
            total = len(self.table.rows)
            
            for col in self.table.columns:
                if col['name'] == 'select':
                    col['all_selected'] = selected_count == total and total > 0
                    col['some_selected'] = 0 < selected_count < total
                    col['epoch'] = self.state.selection_epoch
                elif col['name'] == 'action':
                    col['selected_count'] = selected_count
            
            self.table.update()
        
        # Now refresh bulk edit
        if self.on_bulk_edit_refresh:
            self.on_bulk_edit_refresh()

    # def handle_select_all_toggle(self, checked):
    #     """Handle select all/clear all toggle."""
    #     batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
        
    #     if checked:  # Select all
    #         self.state.selected_items = set(item['id'] for item in batch.get('items', []))
    #     else:  # Clear all
    #         self.state.selected_items = set()
        
    #     # Refresh table to update header checkbox
    #     self.refresh()
        
    #     # Also refresh bulk edit panel
    #     if self.on_data_change:
    #         self.on_data_change()

    # def handle_select_all_toggle(self, checked):
    #     """Handle select all/clear all toggle — no table rebuild."""
    #     if checked:
    #         # Use existing row data instead of DB query
    #         if self.table:
    #             self.state.selected_items = set(row['id'] for row in self.table.rows)
    #         else:
    #             batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
    #             self.state.selected_items = set(item['id'] for item in batch.get('items', []))
    #     else:
    #         self.state.selected_items = set()
        
    #     self.state.selection_epoch += 1
        
    #     # Update all rows in-place
    #     if self.table:
    #         selected_count = len(self.state.selected_items)
    #         for row in self.table.rows:
    #             row['select'] = row['id'] in self.state.selected_items
    #             row['epoch'] = self.state.selection_epoch
            
    #         for col in self.table.columns:
    #             if col['name'] == 'select':
    #                 col['all_selected'] = checked
    #                 col['some_selected'] = False
    #                 col['epoch'] = self.state.selection_epoch
    #             elif col['name'] == 'action':
    #                 col['selected_count'] = selected_count
            
    #         self.table.update()
        
    #     # Refresh bulk edit panel
    #     if self.on_bulk_edit_refresh:
    #         self.on_bulk_edit_refresh()


    def handle_select_all_toggle(self, checked):
        """Handle select all/clear all toggle — no table rebuild."""
        import asyncio
        
        if checked:
            if self.table:
                self.state.selected_items = set(row['id'] for row in self.table.rows)
            else:
                batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
                self.state.selected_items = set(item['id'] for item in batch.get('items', []))
        else:
            self.state.selected_items = set()
        
        self.state.selection_epoch += 1
        
        # Update all rows in-place
        if self.table:
            for row in self.table.rows:
                row['select'] = row['id'] in self.state.selected_items
        
        # Cancel pending task from individual toggles
        if self._selection_task and not self._selection_task.done():
            self._selection_task.cancel()
        
        self._selection_task = asyncio.create_task(self._deferred_selection_work())
    
    def show_item_details(self, item_id):
        """Show detailed preset information in a simple dialog layout."""
        batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
        item = next((i for i in batch.get('items', []) if i['id'] == item_id), None)
        
        if not item:
            return
        
        # preset_name = item.get('preset_name', 'default')
        # preset = self.ctx.batch_service.get_preset(self.state.batch_id, preset_name) or {}
        preset = self.ctx.batch_service.get_item_inputs(self.state.batch_id, item['id'])
        
        with ui.dialog() as dialog, ui.card().classes('w-[700px]'):
            with ui.row().classes('items-center justify-between mb-4 w-full'):
                ui.label(f'Parameters: {item["filename"]}').classes('text-lg font-semibold')
                ui.button(icon='close', on_click=dialog.close).props('flat round dense')
            
            # Configuration header
            if preset.get('configuration'):
                ui.chip(preset['configuration'], color='indigo').props('outline')
            
            # Simple tabbed parameter display without cards
            with ui.tabs().classes('w-full') as tabs:
                geometry_tab = ui.tab('Geometry')
                loads_tab = ui.tab('Loads')
                analysis_tab = ui.tab('Analysis')
            
            with ui.tab_panels(tabs, value=geometry_tab).classes('w-full'):
                # Geometry Tab - simple grid layout
                with ui.tab_panel(geometry_tab):
                    with ui.column().classes('p-4 gap-4'):
                        ui.label('Pipe Dimensions').classes('font-semibold text-gray-700')
                        with ui.grid(columns=2).classes('gap-x-8 gap-y-2 ml-4'):
                            ui.label('Pipe Type:').classes('text-sm text-gray-600')
                            ui.label(preset.get('pipe_type', '-')).classes('font-medium')
                            
                            ui.label('External Diameter:').classes('text-sm text-gray-600')
                            ui.label(f"{preset.get('external_diameter_in', '-')} in").classes('font-medium')
                            
                            ui.label('Internal Diameter:').classes('text-sm text-gray-600')
                            ui.label(f"{preset.get('internal_diameter_in', '-')} in").classes('font-medium')
                            
                            ui.label('Wall Thickness:').classes('text-sm text-gray-600')
                            ui.label(f"{preset.get('nominal_wall_in', '-')} in").classes('font-medium')
                        
                        ui.separator()
                        
                        ui.label('Corrosion Parameters').classes('font-semibold text-gray-700')
                        with ui.grid(columns=2).classes('gap-x-8 gap-y-2 ml-4'):
                            ui.label('Corrosion Rate:').classes('text-sm text-gray-600')
                            ui.label(f"{preset.get('corrosion_rate_lml_mm_per_yr', '-')} mm/yr").classes('font-medium')
                            
                            ui.label('Years in Service:').classes('text-sm text-gray-600')
                            ui.label(f"{preset.get('years_service', '-')} years").classes('font-medium')
                            
                            ui.label('Spacing (s):').classes('text-sm text-gray-600')
                            ui.label(f"{preset.get('s_mm', '-')} mm").classes('font-medium')
                            
                            ui.label('Start Column:').classes('text-sm text-gray-600')
                            ui.label(str(preset.get('start_column', '-'))).classes('font-medium')
                
                # Loads Tab - simple sections
                with ui.tab_panel(loads_tab):
                    with ui.column().classes('p-4 gap-4'):
                        ui.label('Collapse Location').classes('font-semibold text-gray-700')
                        with ui.grid(columns=2).classes('gap-x-8 gap-y-2 ml-4'):
                            ui.label('Axial Tension:').classes('text-sm text-gray-600')
                            ui.label(f"{preset.get('axial_tension_kips', '-')} kips").classes('font-medium')
                            
                            ui.label('Bending M(y):').classes('text-sm text-gray-600')
                            ui.label(f"{preset.get('bending_my_ft_kips', '-')} ft-kips").classes('font-medium')
                            
                            ui.label('Collapse Pressure:').classes('text-sm text-gray-600')
                            ui.label(f"{preset.get('collapse_pressure_psi', '-')} psi").classes('font-medium')
                        
                        ui.separator()
                        
                        ui.label('Top Location (Von Mises)').classes('font-semibold text-gray-700')
                        with ui.grid(columns=2).classes('gap-x-8 gap-y-2 ml-4'):
                            ui.label('Tension:').classes('text-sm text-gray-600')
                            ui.label(f"{preset.get('von_mises_top_tension_kips', '-')} kips").classes('font-medium')
                            
                            ui.label('Bending:').classes('text-sm text-gray-600')
                            ui.label(f"{preset.get('von_mises_top_bending_ft_kips', '-')} ft-kips").classes('font-medium')
                            
                            ui.label('Internal Pressure:').classes('text-sm text-gray-600')
                            ui.label(f"{preset.get('top_internal_pressure_psi', '-')} psi").classes('font-medium')
                        
                        ui.separator()
                        
                        ui.label('Bottom Location (Von Mises)').classes('font-semibold text-gray-700')
                        with ui.grid(columns=2).classes('gap-x-8 gap-y-2 ml-4'):
                            ui.label('Tension:').classes('text-sm text-gray-600')
                            ui.label(f"{preset.get('von_mises_bottom_tension_kips', '-')} kips").classes('font-medium')
                            
                            ui.label('Bending:').classes('text-sm text-gray-600')
                            ui.label(f"{preset.get('von_mises_bottom_bending_ft_kips', '-')} ft-kips").classes('font-medium')
                            
                            ui.label('Internal Pressure:').classes('text-sm text-gray-600')
                            ui.label(f"{preset.get('von_mises_bottom_pressure_psi', '-')} psi").classes('font-medium')
                
                # Analysis Tab - simple list
                with ui.tab_panel(analysis_tab):
                    with ui.column().classes('p-4 gap-4'):
                        ui.label('Analysis Settings').classes('font-semibold text-gray-700')
                        with ui.grid(columns=2).classes('gap-x-8 gap-y-2 ml-4'):
                            ui.label('Analysis Mode:').classes('text-sm text-gray-600')
                            ui.label(preset.get('mode', 'Global')).classes('font-medium')
                            
                            ui.label('Run Burst:').classes('text-sm text-gray-600')
                            ui.icon('check' if preset.get('run_burst', True) else 'close')\
                                .classes('text-green' if preset.get('run_burst', True) else 'text-gray')
                            
                            ui.label('Run Collapse:').classes('text-sm text-gray-600')
                            ui.icon('check' if preset.get('run_collapse', True) else 'close')\
                                .classes('text-green' if preset.get('run_collapse', True) else 'text-gray')
                            
                            ui.label('Run CF Bottom:').classes('text-sm text-gray-600')
                            ui.icon('check' if preset.get('run_cf_bottom', True) else 'close')\
                                .classes('text-green' if preset.get('run_cf_bottom', True) else 'text-gray')
                            
                            ui.label('Run CF Top:').classes('text-sm text-gray-600')
                            ui.icon('check' if preset.get('run_cf_top', True) else 'close')\
                                .classes('text-green' if preset.get('run_cf_top', True) else 'text-gray')
                            
                            ui.label('Sensitivity Analysis:').classes('text-sm text-gray-600')
                            ui.icon('check' if preset.get('run_cf_sensitivity', False) else 'close')\
                                .classes('text-orange' if preset.get('run_cf_sensitivity', False) else 'text-gray')
                        
                        if preset.get('riser_model') or preset.get('joint_type'):
                            ui.separator()
                            ui.label('Configuration Info').classes('font-semibold text-gray-700')
                            with ui.grid(columns=2).classes('gap-x-8 gap-y-2 ml-4'):
                                if preset.get('riser_model'):
                                    ui.label('Riser Model:').classes('text-sm text-gray-600')
                                    ui.label(preset.get('riser_model', '-')).classes('font-medium')
                                
                                if preset.get('joint_type'):
                                    ui.label('Joint Type:').classes('text-sm text-gray-600')
                                    ui.label(preset.get('joint_type', '-')).classes('font-medium')
        
        dialog.open()
    
    def view_item(self, item_id):
        """Open item in detailed view."""
        session_id = self.ctx.batch_service.open_batch_item_in_session(
            self.state.batch_id, item_id
        )
        ui.navigate.to(f'/corrosion/lml/session/{session_id}/calc')

    # def delete_item(self, item_id):
    #     """Handle deletion of a batch item."""
    #     batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
    #     item = next((i for i in batch.get('items', []) if i['id'] == item_id), None)
        
    #     if not item:
    #         return
        
    #     with ui.dialog() as dialog, ui.card():
    #         ui.label(f'Remove "{item["filename"]}" from batch?').classes('text-lg')
    #         ui.label('This action cannot be undone.').classes('text-sm text-gray-600')
            
    #         with ui.row().classes('gap-2 mt-4'):
    #             ui.button('Cancel', on_click=dialog.close).props('flat')
    #             ui.button(
    #                 'Remove', 
    #                 on_click=lambda: self.confirm_delete(item_id, dialog)
    #             ).props('color=red')
        
    #     dialog.open()

    def delete_item(self, item_id):
        """Handle deletion of a batch item."""
        batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
        item = next((i for i in batch.get('items', []) if i['id'] == item_id), None)
        
        if not item:
            return
        
        with ui.dialog() as dialog, ui.card().style('width: 360px; padding: 0; overflow: hidden;'):
            # Header
            with ui.element('div').classes('w-full p-5 border-b border-slate-100'):
                with ui.row().classes('items-center gap-4'):
                    with ui.element('div').classes(
                        'w-11 h-11 rounded-xl flex items-center justify-center'
                    ).style('background: #fef2f2;'):
                        ui.icon('delete_outline', size='24px').style('color: #dc2626;')
                    
                    with ui.column().classes('gap-0.5'):
                        ui.label('Remove file?').classes(
                            'text-base font-semibold text-slate-800'
                        )
                        ui.label('This action cannot be undone').classes(
                            'text-sm text-slate-500'
                        )
            
            # File preview
            with ui.element('div').classes('w-full px-5 py-3').style('background: #f8fafc;'):
                with ui.row().classes('items-center gap-2'):
                    ui.icon('description', size='16px').classes('text-slate-400')
                    ui.label(item['filename'][:45]).classes('text-sm text-slate-600')
            
            # Actions
            with ui.row().classes('w-full justify-end gap-4 px-5 py-4'):
                ui.button('Cancel', on_click=dialog.close).props(
                    'flat no-caps'
                ).classes('text-slate-500')
                
                ui.button('Remove', on_click=lambda: self.confirm_delete(item_id, dialog)).props(
                    'unelevated no-caps'
                ).classes('bg-red-600 text-white px-5')
        
        dialog.open()

    def confirm_delete(self, item_id, dialog):
        """Confirm and execute deletion."""
        try:
            # Get dataset_id before deleting
            batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
            item = next((i for i in batch.get('items', []) if i['id'] == item_id), None)
            dataset_id = item.get('dataset_id') if item else None
            
            # Remove from batch
            self.ctx.batch_service.remove_batch_item(self.state.batch_id, item_id)
            
            # Clean up cleanliness cache
            if dataset_id:
                self.ctx.cleanliness_cache.invalidate(dataset_id)

    # def confirm_delete(self, item_id, dialog):
    #     """Confirm and execute deletion."""
    #     try:
    #         self.ctx.batch_service.remove_batch_item(self.state.batch_id, item_id)
            
            if item_id in self.state.selected_items:
                self.state.selected_items.remove(item_id)
            
            dialog.close()
            ui.notify('File removed from batch', type='positive')
            
            if self.on_data_change:
                self.on_data_change()
            else:
                self.refresh()

        except Exception as e:
            ui.notify(f'Error removing file: {str(e)}', type='negative')

    # def _ensure_unique_preset(self, batch, item):
    #     """Clone shared preset into a per-item preset if needed."""
    #     preset_name = item.get('preset_name', 'default')
    #     preset = self.ctx.batch_service.get_preset(self.state.batch_id, preset_name) or {}

    #     other_items = [i for i in batch.get('items', [])
    #                 if i['id'] != item['id'] and i.get('preset_name') == preset_name]

    #     if other_items:
    #         new_name = f"inline_{item['id'][:8]}"
    #         self.ctx.batch_service.save_preset(self.state.batch_id, new_name, dict(preset))
    #         self.ctx.batch_service.update_item_preset(self.state.batch_id, item['id'], new_name)
    #         return new_name, preset

    #     return preset_name, preset

    # def update_corr_rate(self, data):
    #     """Update corrosion rate for an item."""
    #     item_id = data['id']
    #     new_value = float(data['value'])
        
    #     # Get the item's preset and update it
    #     batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
    #     item = next((i for i in batch.get('items', []) if i['id'] == item_id), None)
        
    #     if item:
    #         # preset_name = item.get('preset_name', 'default')
    #         # preset = self.ctx.batch_service.get_preset(self.state.batch_id, preset_name) or {}
    #         preset_name, preset = self._ensure_unique_preset(batch, item)
            
    #         # Update the value
    #         preset['corrosion_rate_lml_mm_per_yr'] = new_value
            
    #         # Mark configuration as modified if it was from a preset
    #         if preset.get('config_base_model'):
    #             preset['config_is_modified'] = True
    #             base_display = preset.get('config_display', 'Custom').replace(' [Modified]', '')
    #             preset['config_display'] = f"{base_display} [Modified]"
            
    #         # Save the updated preset
    #         self.ctx.batch_service.save_preset(self.state.batch_id, preset_name, preset)
            
    #         # Reset status to pending if needed
    #         if item['status'] in ['complete', 'error']:
    #             self.ctx.batch_service.update_item_status(self.state.batch_id, item_id, 'pending')
            
    #         #ui.notify(f'Corrosion rate updated to {new_value:.3f} mm/yr', type='positive')
            
    #         # Refresh if needed
    #         if self.on_data_change:
    #             self.on_data_change()

    def update_corr_rate(self, data):
        """Update corrosion rate for an item."""
        item_id = data['id']
        new_value = float(data['value'])
        
        batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
        item = next((i for i in batch.get('items', []) if i['id'] == item_id), None)
        if not item:
            return

        # Update item's own inputs
        self.ctx.batch_service.update_item_inputs(
            self.state.batch_id, item_id,
            {'corrosion_rate_lml_mm_per_yr': new_value}
        )

        # Reset status to pending if needed
        if item['status'] in ['complete', 'error']:
            self.ctx.batch_service.update_item_status(self.state.batch_id, item_id, 'pending')

        if self.on_data_change:
            self.on_data_change()

    # def update_min_real_value(self, data):
    #     """Update minimum real value for an item."""
    #     item_id = data['id']
    #     new_value = float(data['value']) if data['value'] is not None else None
        
    #     # Get the item's preset and update it
    #     batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
    #     item = next((i for i in batch.get('items', []) if i['id'] == item_id), None)
        
    #     if item:
    #         # preset_name = item.get('preset_name', 'default')
    #         # preset = self.ctx.batch_service.get_preset(self.state.batch_id, preset_name) or {}
    #         preset_name, preset = self._ensure_unique_preset(batch, item)
            
    #         # Update the value
    #         preset['minimum_real_value_mm'] = new_value
            
    #         # Mark configuration as modified if it was from a preset
    #         if preset.get('config_base_model'):
    #             preset['config_is_modified'] = True
    #             base_display = preset.get('config_display', 'Custom').replace(' [Modified]', '')
    #             preset['config_display'] = f"{base_display} [Modified]"
            
    #         # Save the updated preset
    #         self.ctx.batch_service.save_preset(self.state.batch_id, preset_name, preset)
            
    #         # Reset status to pending if needed
    #         if item['status'] in ['complete', 'error']:
    #             self.ctx.batch_service.update_item_status(self.state.batch_id, item_id, 'pending')
            
    #         if new_value is not None:
    #             ui.notify(f'Min real value updated to {new_value:.3f} mm', type='positive')
    #         else:
    #             ui.notify('Min real value cleared', type='positive')
            
    #         # Refresh if needed
    #         if self.on_data_change:
    #             self.on_data_change()
    def update_min_real_value(self, data):
        """Update minimum real value for an item."""
        item_id = data['id']
        new_value = float(data['value']) if data['value'] is not None else None
        
        batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
        item = next((i for i in batch.get('items', []) if i['id'] == item_id), None)
        if not item:
            return

        # Update item's own inputs
        self.ctx.batch_service.update_item_inputs(
            self.state.batch_id, item_id,
            {'minimum_real_value_mm': new_value}
        )

        # Reset status to pending if needed
        if item['status'] in ['complete', 'error']:
            self.ctx.batch_service.update_item_status(self.state.batch_id, item_id, 'pending')

        if new_value is not None:
            ui.notify(f'Min real value updated to {new_value:.3f} mm', type='positive')
        else:
            ui.notify('Min real value cleared', type='positive')

        if self.on_data_change:
            self.on_data_change()
                
    def handle_select_all(self, checked):
        """Handle select all/clear all."""
        batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
        
        if checked:  # Select all
            self.state.selected_items = set(item['id'] for item in batch.get('items', []))
        else:  # Clear all
            self.state.selected_items = set()
        
        self.refresh()


    def _handle_bulk_delete(self):
        """Handle bulk delete with proper cleanup."""
        if not self.state.selected_items:
            return
        
        count = len(self.state.selected_items)
        
        with ui.dialog() as dialog, ui.card().style('width: 360px; padding: 0; overflow: hidden;'):
            # Header - row layout
            with ui.element('div').classes('w-full p-5 border-b border-slate-100'):
                with ui.row().classes('items-center gap-4'):
                    with ui.element('div').classes(
                        'w-11 h-11 rounded-xl flex items-center justify-center'
                    ).style('background: #fef2f2;'):
                        ui.icon('delete_sweep', size='24px').style('color: #dc2626;')
                    
                    with ui.column().classes('gap-0.5'):
                        ui.label(f'Delete {count} file{"s" if count > 1 else ""}?').classes(
                            'text-base font-semibold text-slate-800'
                        )
                        ui.label('This action cannot be undone').classes(
                            'text-sm text-slate-500'
                        )
            
            # File list preview
            with ui.element('div').classes('w-full px-5 py-3').style('background: #f8fafc;'):
                batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
                items = [i for i in batch.get('items', []) if i['id'] in self.state.selected_items]
                
                for item in items[:3]:
                    with ui.row().classes('items-center gap-2 py-1'):
                        ui.icon('description', size='16px').classes('text-slate-400')
                        ui.label(item['filename'][:40]).classes('text-sm text-slate-600')
                
                if count > 3:
                    ui.label(f'... and {count - 3} more').classes('text-xs text-slate-400 mt-1')
            
            # Actions - spread apart
            with ui.row().classes('w-full justify-end gap-4 px-5 py-4'):
                ui.button('Cancel', on_click=dialog.close).props(
                    'flat no-caps'
                ).classes('text-slate-500')
                
                def confirm_delete():
                    deleted = 0
                    
                    for item_id in list(self.state.selected_items):
                        try:
                            batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
                            item = next((i for i in batch.get('items', []) if i['id'] == item_id), None)
                            
                            if not item:
                                continue
                            
                            dataset_id = item.get('dataset_id')
                            
                            # Remove from batch
                            self.ctx.batch_service.remove_batch_item(self.state.batch_id, item_id)
                            
                            # Invalidate cleanliness cache
                            if dataset_id and hasattr(self.ctx, 'cleanliness_cache'):
                                self.ctx.cleanliness_cache.invalidate(dataset_id)
                            
                            # Remove dataset from memory
                            if dataset_id and hasattr(self.ctx, 'datasets'):
                                try:
                                    self.ctx.datasets.remove(dataset_id)
                                except:
                                    pass
                            
                            deleted += 1
                            
                        except Exception as e:
                            print(f"Failed to delete {item_id}: {e}")
                    
                    self.state.selected_items.clear()
                    self.state.selection_epoch += 1
                    dialog.close()
                    ui.notify(f'Deleted {deleted} files', type='positive')
                    
                    if self.on_data_change:
                        self.on_data_change()
                
                ui.button('Delete', on_click=confirm_delete).props(
                    'unelevated no-caps'
                ).classes('bg-red-600 text-white px-5')
        
        dialog.open()