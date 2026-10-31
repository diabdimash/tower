# # # app/screens/batch/components/bulk_edit.py
# # from nicegui import ui
# # from app.presets.riser_presets import (
# #     get_manufacturers,
# #     get_preset, 
# #     get_pipe_types, 
# #     requires_joint_selection,
# #     get_joint_types,
# #     has_presets
# # )

# # class BulkEditPanel:
# #     """Bulk edit panel with auto-populating manufacturer-specific presets."""
    
# #     def __init__(self, ctx, state, container):
# #         self.ctx = ctx
# #         self.state = state
# #         self.container = container
# #         self.inputs = {}
# #         self.selected_model = None
# #         self.selected_pipe_type = None
# #         self.selected_joint_type = 'Slick'

# #     def refresh(self):
# #         """Refresh bulk edit panel with smart pre-population."""
# #         self.container.clear()
# #         if not self.state.selected_items:
# #             self.selected_model = None
# #             self.selected_pipe_type = None
# #             self.selected_joint_type = 'Slick'
# #             return
        
# #         # Get current values if single file selected
# #         current_values = {}
# #         is_single_edit = len(self.state.selected_items) == 1
        
# #         if is_single_edit:
# #             # Get the single selected item's current inputs
# #             batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
# #             item_id = list(self.state.selected_items)[0]
# #             item = next((i for i in batch['items'] if i['id'] == item_id), None)
            
# #             if item and item.get('preset_name'):
# #                 preset = self.ctx.batch_service.get_preset(
# #                     self.state.batch_id, 
# #                     item['preset_name']
# #                 )
# #                 if preset:
# #                     current_values = preset
# #                     # Set configuration from preset
# #                     self.selected_model = preset.get('config_base_model')
# #                     self.selected_pipe_type = preset.get('config_base_pipe')
# #                     self.selected_joint_type = preset.get('config_base_joint', 'Slick')
# #         else:
# #             # Multiple files - reset selections
# #             self.selected_model = None
# #             self.selected_pipe_type = None
# #             self.selected_joint_type = 'Slick'

# #         def num(key, label, suffix=None, step=None, min_val=None):
# #             """Create number input with optional pre-population."""
# #             value = current_values.get(key) if is_single_edit else None
# #             c = ui.number(
# #                 label, 
# #                 value=value,
# #                 suffix=suffix, 
# #                 step=step,
# #                 min=min_val,
# #                 placeholder='-' if not is_single_edit else None
# #             ).props('outlined dense').classes('w-full')
# #             self.inputs[key] = c
# #             return c

# #         def sel(key, options, label, value=None):
# #             """Create select input with optional pre-population."""
# #             default_value = current_values.get(key) if is_single_edit else value
# #             c = ui.select(
# #                 options, 
# #                 label=label, 
# #                 value=default_value,
# #                 clearable=True
# #             ).props('outlined dense').classes('w-full')
# #             self.inputs[key] = c
# #             return c

# #         with self.container:
# #             with ui.card().classes('w-full animate-in fade-in duration-300'):
# #                 # Header
# #                 with ui.element('div').classes('w-full p-4 bg-blue-50 border-b-2 border-blue-200'):
# #                     with ui.row().classes('w-full items-center justify-between'):
# #                         if is_single_edit:
# #                             filename = item.get('filename', 'Unknown') if item else 'Unknown'
# #                             ui.label(f'Edit Configuration - {filename}')\
# #                                 .classes('text-lg font-semibold')
# #                         else:
# #                             ui.label(f'Bulk Edit - {len(self.state.selected_items)} files selected')\
# #                                 .classes('text-lg font-semibold')
                        
# #                         def close_panel():
# #                             self.state.selected_items.clear()
# #                             if hasattr(self.state, 'refresh_callback'):
# #                                 self.state.refresh_callback()

# #                         ui.button(icon='close', on_click=close_panel)\
# #                             .props('flat round dense')

# #                 # Preset Selection Section
# #                 with ui.element('div').classes('w-full px-6 py-4 bg-gradient-to-r from-indigo-50 to-blue-50 border-b'):
# #                     ui.label('Configuration Presets').classes('text-sm font-semibold text-indigo-700 mb-3')
                    
# #                     with ui.row().classes('gap-4 items-end'):
# #                         # Manufacturer/Model selection
# #                         model_select = ui.select(
# #                             get_manufacturers(),
# #                             label='Riser Model',
# #                             value=self.selected_model,
# #                             clearable=True,
# #                             on_change=lambda e: self.on_model_change(e.value)
# #                         ).props('outlined dense').classes('w-48')
                        
# #                         # Pipe type selection
# #                         pipe_options = get_pipe_types(self.selected_model) if self.selected_model else get_pipe_types()
# #                         pipe_type_select = ui.select(
# #                             pipe_options,
# #                             label='Pipe Type',
# #                             value=self.selected_pipe_type,
# #                             clearable=True,
# #                             on_change=lambda e: self.on_pipe_type_change(e.value)
# #                         ).props('outlined dense').classes('w-48')
# #                         pipe_type_select.visible = bool(self.selected_model)
                        
# #                         # Joint type container
# #                         joint_container = ui.element('div').classes('w-32')
                        
# #                         # Status indicator
# #                         status_label = ui.label('').classes('text-sm text-gray-600 italic')
                        
# #                         # Store references
# #                         self.model_select = model_select
# #                         self.pipe_type_select = pipe_type_select
# #                         self.joint_container = joint_container
# #                         self.status_label = status_label
                        
# #                         # Setup joint selector if needed
# #                         self.setup_joint_selector()
                        
# #                         # Show current config if single edit
# #                         if is_single_edit and current_values.get('config_display'):
# #                             status_label.set_text(f"Current: {current_values['config_display']}")

# #                 # Main content area - ALL SECTIONS VISIBLE
# #                 with ui.element('div').classes('w-full p-6 overflow-auto').style('max-height: 65vh'):
# #                     # Row 1: Geometry
# #                     with ui.element('div').classes('mb-6'):
# #                         ui.label('GEOMETRY & MATERIALS').classes('text-xs font-bold text-gray-500 tracking-wide mb-3')
# #                         with ui.row().classes('gap-4 flex-wrap'):
# #                             # Pipe Dimensions
# #                             with ui.card().classes('p-4 flex-1 min-w-[280px]'):
# #                                 ui.label('Pipe Dimensions').classes('font-medium text-gray-700 mb-3')
# #                                 with ui.grid(columns=2).classes('gap-3'):
# #                                     sel('pipe_type', 
# #                                         ['Main Tube', 'Choke/Kill Line', 'Booster Line'],
# #                                         'Pipe Type').classes('col-span-2')
# #                                     num('external_diameter_in', 'External Ø', 'in', 0.125, 0)
# #                                     num('internal_diameter_in', 'Internal Ø', 'in', 0.125, 0)
# #                                     num('nominal_wall_in', 'Nominal Wall', 'in', 0.0625, 0)
# #                                     num('yield_capacity_psi', 'Yield', 'psi', 1000, 0)
                            
# #                             # Corrosion Parameters
# #                             with ui.card().classes('p-4 flex-1 min-w-[280px]'):
# #                                 ui.label('Corrosion Parameters').classes('font-medium text-gray-700 mb-3')
# #                                 with ui.grid(columns=2).classes('gap-3'):
# #                                     num('corrosion_rate_lml_mm_per_yr', 'Corr. Rate', 'mm/yr', 0.001, 0)
# #                                     num('years_service', 'Years Service', 'yr', 0.5, 0)
# #                                     num('s_mm', 'Axial Spacing', 'mm', 0.5, 0)
# #                                     num('start_column', 'Start Column', '', 1, 1)

# #                     ui.separator()

# #                     # Row 2: Loads
# #                     with ui.element('div').classes('mb-6 mt-6'):
# #                         ui.label('DESIGN LOADS').classes('text-xs font-bold text-gray-500 tracking-wide mb-3')
# #                         with ui.row().classes('gap-4 flex-wrap'):
# #                             # Collapse Location
# #                             with ui.card().classes('p-4 flex-1 min-w-[240px]'):
# #                                 ui.label('Collapse Location').classes('font-medium text-gray-700 mb-3')
# #                                 with ui.column().classes('gap-3'):
# #                                     num('axial_tension_kips', 'Axial Tension', 'kips', 10, 0)
# #                                     num('bending_my_ft_kips', 'Bending M(y)', 'ft-kips', 10, 0)
# #                                     num('collapse_pressure_psi', 'Collapse Press.', 'psi', 50, 0)
                            
# #                             # Top Location
# #                             with ui.card().classes('p-4 flex-1 min-w-[240px]'):
# #                                 ui.label('Top (von Mises)').classes('font-medium text-gray-700 mb-3')
# #                                 with ui.column().classes('gap-3'):
# #                                     num('von_mises_top_tension_kips', 'Tension', 'kips', 10, 0)
# #                                     num('von_mises_top_bending_ft_kips', 'Bending', 'ft-kips', 10, 0)
# #                                     num('top_internal_pressure_psi', 'Int. Press.', 'psi', 50, 0)
                            
# #                             # Bottom Location
# #                             with ui.card().classes('p-4 flex-1 min-w-[240px]'):
# #                                 ui.label('Bottom (von Mises)').classes('font-medium text-gray-700 mb-3')
# #                                 with ui.column().classes('gap-3'):
# #                                     num('von_mises_bottom_tension_kips', 'Tension', 'kips', 10, 0)
# #                                     num('von_mises_bottom_bending_ft_kips', 'Bending', 'ft-kips', 10, 0)
# #                                     num('von_mises_bottom_pressure_psi', 'Int. Press.', 'psi', 50, 0)

# #                             # Hydrostatics
# #                             with ui.card().classes('p-4 flex-1 min-w-[240px]'):
# #                                 ui.label('Hydrostatics').classes('font-medium text-gray-700 mb-3')
# #                                 with ui.column().classes('gap-3'):
# #                                     num('internal_mud_ppg', 'Mud Weight', 'ppg', 0.1, 0)
# #                                     num('water_depth_ft', 'Water Depth', 'ft', 10, 0)
# #                                     num('rsfa', 'RSFa', '', 0.1, 0)

# #                     ui.separator()

# #                     # Row 3: Analysis Settings
# #                     with ui.element('div').classes('mt-6'):
# #                         ui.label('ANALYSIS SETTINGS').classes('text-xs font-bold text-gray-500 tracking-wide mb-3')
# #                         with ui.row().classes('gap-4 flex-wrap'):
# #                             # Analysis Selection
# #                             with ui.card().classes('p-4 flex-1 min-w-[280px]'):
# #                                 ui.label('Run Analyses').classes('font-medium text-gray-700 mb-3')
# #                                 with ui.grid(columns=2).classes('gap-2'):
# #                                     self.inputs['run_collapse'] = ui.checkbox(
# #                                         'Collapse', 
# #                                         value=current_values.get('run_collapse', True) if is_single_edit else True
# #                                     )
# #                                     self.inputs['run_burst'] = ui.checkbox(
# #                                         'Burst',
# #                                         value=current_values.get('run_burst', True) if is_single_edit else True
# #                                     )
# #                                     self.inputs['run_cf_bottom'] = ui.checkbox(
# #                                         'CF Bottom',
# #                                         value=current_values.get('run_cf_bottom', True) if is_single_edit else True
# #                                     )
# #                                     self.inputs['run_cf_top'] = ui.checkbox(
# #                                         'CF Top',
# #                                         value=current_values.get('run_cf_top', True) if is_single_edit else True
# #                                     )
# #                                     ui.separator().classes('col-span-2 my-1')
# #                                     self.inputs['run_cf_sensitivity'] = ui.checkbox(
# #                                         'Sensitivity Analysis',
# #                                         value=current_values.get('run_cf_sensitivity', False) if is_single_edit else False
# #                                     ).classes('text-orange-600 col-span-2')

# #                             # Analysis Mode
# #                             with ui.card().classes('p-4 flex-1 min-w-[280px]'):
# #                                 ui.label('Analysis Mode').classes('font-medium text-gray-700 mb-3')
# #                                 mode_value = 'Global' if current_values.get('analysis_mode') == 'global' else 'Local' if is_single_edit else 'Global'
# #                                 self.inputs['mode'] = sel('mode', ['Global', 'Local'], 'Mode', mode_value)
# #                                 ui.label('Affects window processing method').classes('text-xs text-gray-500 mt-2')

# #                 # Footer
# #                 with ui.element('div').classes('w-full px-6 py-4 border-t bg-gray-50'):
# #                     with ui.row().classes('w-full items-center justify-between'):
# #                         with ui.row().classes('gap-2 items-center'):
# #                             if not is_single_edit:
# #                                 ui.icon('info').classes('text-gray-500')
# #                                 ui.label('Only non-empty fields will be updated')\
# #                                     .classes('text-sm text-gray-600')
                        
# #                         with ui.row().classes('gap-2'):
# #                             if is_single_edit:
# #                                 ui.button('Reset to Default', on_click=self.reset_fields).props('flat')
                            
# #                             ui.button('Cancel', on_click=close_panel).props('flat')
                            
# #                             btn_text = 'Apply Changes' if is_single_edit else f'Apply to {len(self.state.selected_items)} Files'
# #                             ui.button(
# #                                 btn_text,
# #                                 icon='save',
# #                                 on_click=self.apply_changes
# #                             ).props('unelevated').classes('bg-indigo-600')

# # app/screens/batch/components/bulk_edit.py
# from nicegui import ui
# from app.screens.components.preset_manager import show_preset_manager
# # from app.presets.riser_presets import (
# #     get_manufacturers,
# #     get_preset, 
# #     get_pipe_types, 
# #     requires_joint_selection,
# #     get_joint_types,
# #     has_presets
# # )

# class BulkEditPanel:
#     """Bulk edit panel with auto-populating manufacturer-specific presets."""
    
#     def __init__(self, ctx, state, container):
#         self.ctx = ctx
#         self.state = state
#         self.container = container
#         self.inputs = {}
#         self.selected_model = None
#         self.selected_pipe_type = None
#         self.selected_joint_type = 'Slick'

#     def refresh(self):
#         """Refresh bulk edit panel with smart pre-population."""
#         self.container.clear()
#         if not self.state.selected_items:
#             return
        
#         # Get current values if single file selected
#         current_values = {}
#         is_single_edit = len(self.state.selected_items) == 1
        
#         # if is_single_edit:
#         #     batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
#         #     item_id = list(self.state.selected_items)[0]
#         #     item = next((i for i in batch['items'] if i['id'] == item_id), None)
            
#         #     if item and item.get('preset_name'):
#         #         preset = self.ctx.batch_service.get_preset(
#         #             self.state.batch_id, 
#         #             item['preset_name']
#         #         )
#         #         if preset:
#         #             current_values = preset
#         #             self.selected_model = preset.get('config_base_model')
#         #             self.selected_pipe_type = preset.get('config_base_pipe')
#         #             self.selected_joint_type = preset.get('config_base_joint', 'Slick')

#         if is_single_edit:
#             batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
#             item_id = list(self.state.selected_items)[0]
#             item = next((i for i in batch['items'] if i['id'] == item_id), None)
            
#             if item:
#                 current_values = self.ctx.batch_service.get_item_inputs(
#                     self.state.batch_id, 
#                     item_id
#                 )
#                 self.selected_model = current_values.get('config_base_model')
#                 self.selected_pipe_type = current_values.get('config_base_pipe')
#                 self.selected_joint_type = current_values.get('config_base_joint', 'Slick')
#         else:
#             self.selected_model = None
#             self.selected_pipe_type = None
#             self.selected_joint_type = 'Slick'

#         def num(key, label, suffix=None, step=None, min_val=None, table_field=False):
#             """Create number input with consistent width."""
#             # value = current_values.get(key) if is_single_edit else None
#             value = None
#             if is_single_edit:
#                 raw_value = current_values.get(key)
#                 # Only accept actual numbers, reject strings like '-'
#                 if isinstance(raw_value, (int, float)):
#                     value = raw_value
#                 elif isinstance(raw_value, str) and raw_value not in ('-', '', '-'):
#                     try:
#                         value = float(raw_value)
#                     except (ValueError, TypeError):
#                         value = None
                        
#             # Table fields get different width
#             width = '100px' if table_field else '160px'
#             c = ui.number(
#                 label, 
#                 value=value,
#                 suffix=suffix, 
#                 step=step,
#                 min=min_val,
#                 placeholder='-' if not is_single_edit else None
#             ).props('outlined dense').style(f'width: {width}')
#             self.inputs[key] = c
#             return c

#         def sel(key, options, label, value=None):
#             """Create select input with consistent width."""
#             default_value = current_values.get(key) if is_single_edit else value
#             c = ui.select(
#                 options, 
#                 label=label, 
#                 value=default_value,
#                 clearable=True
#             ).props('outlined dense').style('width: 160px')
#             self.inputs[key] = c
#             return c

#         # def close_panel():
#         #     self.state.selected_items.clear()
#         #     if hasattr(self.state, 'refresh_callback'):
#         #         self.state.refresh_callback()
#         def close_panel():
#             """Close the panel by clearing selections."""
#             print(f"DEBUG close_panel: Before clear, selected_items = {self.state.selected_items}")
#             self.state.selected_items.clear()
#             self.state.selection_epoch += 1
#             print(f"DEBUG close_panel: After clear, selected_items = {self.state.selected_items}")
#             self.container.clear()
            
#             if hasattr(self.state, 'refresh_callback'):
#                 self.state.refresh_callback()

#         # with self.container:
#         #     with ui.card().classes('w-full').style('padding: 0'):
#         #         # Header
#         #         with ui.element('div').classes('w-full bg-blue-50 border-b py-4'):
#         #             with ui.row().classes('items-center justify-between mx-6'):
#         #                 if is_single_edit:
#         #                     filename = item.get('filename', 'Unknown') if item else 'Unknown'
#         #                     ui.label(f'Edit Configuration - {filename}').classes('text-lg font-semibold')
#         #                 else:
#         #                     ui.label(f'Bulk Edit - {len(self.state.selected_items)} files selected').classes('text-lg font-semibold')
                        
#         #                 ui.button(icon='close', on_click=close_panel).props('flat round dense')

#         #         # Main content
#         #         # with ui.element('div').classes('px-6 py-5'):
#         #         with ui.element('div').classes('flex justify-center py-5'):
#         #             with ui.element('div').style('padding: 0 90px'):
#         #             # Configuration Presets
#         #                 # with ui.element('div').classes('bg-gradient-to-r from-indigo-50 to-blue-50 rounded-lg p-4 mb-5'):
#         #                 #     ui.label('Configuration Presets').classes('text-sm font-bold text-indigo-700 mb-3')
#         #                 with ui.element('div').classes('bg-gradient-to-r from-indigo-50 to-blue-50 rounded-lg p-4 mb-5'):
#         #                     with ui.row().classes('w-full items-center justify-between mb-3'):
#         #                         ui.label('Configuration Presets').classes('text-sm font-bold text-indigo-700')
                                
                                
                            
#         #                     with ui.row().classes('gap-3 items-center'):
#         #                         dropdown_options = self.ctx.preset_service.get_dropdown_options()
#         #                         dropdown_value = None
#         #                         if self.selected_model:
#         #                             dropdown_value = f"mfr:{self.selected_model}"
#         #                             if dropdown_value not in dropdown_options:
#         #                                 # Add current model to options so dropdown doesn't error
#         #                                 dropdown_options[dropdown_value] = self.selected_model

#         #                         model_select = ui.select(
#         #                             dropdown_options,
#         #                             label='Riser Model',
#         #                             value=dropdown_value,
#         #                             clearable=True,
#         #                             on_change=lambda e: self.on_model_change(e.value)
#         #                         ).props('outlined dense').style('width: 180px')
                                
#         #                         # pipe_options = get_pipe_types(self.selected_model) if self.selected_model else []
#         #                         pipe_options = self.ctx.preset_service.get_pipe_types(self.selected_model) if self.selected_model else []
#         #                         pipe_type_select = ui.select(
#         #                             pipe_options,
#         #                             label='Pipe Type',
#         #                             value=self.selected_pipe_type,
#         #                             clearable=True,
#         #                             on_change=lambda e: self.on_pipe_type_change(e.value)
#         #                         ).props('outlined dense').style('width: 180px')
#         #                         pipe_type_select.visible = bool(self.selected_model)
                                
#         #                         joint_container = ui.element('div').style('width: 140px')

#         #                         # Then set its initial visibility based on the current pipe type
#         #                         if self.selected_pipe_type != 'Main Tube':
#         #                             joint_container.style('width: 0px; display: none')
                                
#         #                         # status_label = ui.label('').classes('text-sm text-gray-600 italic')
#         #                         # if is_single_edit and current_values.get('config_display'):
#         #                         #     status_label.set_text(f"Current: {current_values['config_display']}")
                            
#         #                         if is_single_edit and current_values.get('config_display'):
#         #                             with ui.element('div').classes('inline-flex items-center gap-2 bg-white/70 px-3 py-1 rounded-full'):
#         #                                 ui.icon('check_circle', size='sm').classes('text-green-600')
#         #                                 status_label = ui.label(f"Current: {current_values['config_display']}").classes('text-sm text-gray-700')
#         #                         else:
#         #                             status_label = ui.label('').style('display: none')

#         #                         # NEW: Manage Presets button
#         #                         ui.button('Manage Presets', icon='tune', on_click=lambda: self.open_preset_manager()
#         #                         ).props('flat dense size = md')

#         #                     self.model_select = model_select
#         #                     self.pipe_type_select = pipe_type_select
#         #                     self.joint_container = joint_container
#         #                     self.status_label = status_label
#         #                     self.setup_joint_selector()

#         #                 # All fields in one row with increased spacing
#         #                 with ui.row().classes('gap-6 items-start'):
#         #                     # Pipe Dimensions
#         #                     with ui.column().classes('gap-4'):
#         #                         ui.label('Pipe Dimensions').classes('text-sm font-semibold text-gray-700 mb-1')
#         #                         sel('pipe_type', ['Main Tube', 'Choke/Kill Line', 'Booster Line'], 'Pipe Type')
#         #                         num('external_diameter_in', 'External Ø', 'in', 0.125, 0)
#         #                         num('internal_diameter_in', 'Internal Ø', 'in', 0.125, 0)
#         #                         num('nominal_wall_in', 'Wall', 'in', 0.0625, 0)
                            
#         #                     # Corrosion Parameters
#         #                     with ui.column().classes('gap-4'):
#         #                         ui.label('Corrosion Parameters').classes('text-sm font-semibold text-gray-700 mb-1')
#         #                         num('corrosion_rate_lml_mm_per_yr', 'Corr. Rate', 'mm/yr', 0.001, 0)
#         #                         num('years_service', 'Years', 'yr', 0.5, 0)
#         #                         num('s_mm', 'Spacing (s)', 'mm', 0.5, 0)
#         #                         num('start_column', 'Start Col', '', 1, 1)
                            
#         #                     # Collapse Location
#         #                     with ui.column().classes('gap-4'):
#         #                         ui.label('Collapse Location').classes('text-sm font-semibold text-gray-700 mb-1')
#         #                         num('axial_tension_kips', 'Axial Tension', 'kips', 10, 0)
#         #                         num('bending_my_ft_kips', 'Bending M(y)', 'ft-kips', 10, 0)
#         #                         num('collapse_pressure_psi', 'Collapse Press.', 'psi', 50, 0)
#         #                         num('minimum_real_value_mm', 'Min Real Value', 'mm', 0, 0)
#         #                         # ui.element('div').style('height: 38px')  # Spacer for alignment
                            
#         #                     # Von Mises Table - 
#         #                     with ui.element('div'):
#         #                         ui.label('Von Mises Loads').classes('text-sm font-semibold text-gray-700 mb-1')
#         #                         # Add spacing to align with first input field
#         #                         with ui.element('div').style('margin-top: 18px'):
#         #                             with ui.element('div').classes('border border-gray-200 rounded-lg overflow-hidden').style('width: fit-content'):
#         #                                 # Header row with Top/Bottom - increased height
#         #                                 with ui.row().classes('bg-gray-50 px-2 py-2 gap-2 items-center').style('height: 40px'):
#         #                                     ui.label('Location').classes('text-xs font-medium text-gray-600').style('width: 80px')
#         #                                     ui.label('Top').classes('text-xs font-medium text-gray-600 text-center').style('width: 120px')
#         #                                     ui.label('Bottom').classes('text-xs font-medium text-gray-600 text-center').style('width: 120px')
                                        
#         #                                 # Tension row
#         #                                 with ui.row().classes('px-2 py-2 border-t items-center gap-2'):
#         #                                     ui.label('Tension').classes('text-sm text-gray-700').style('width: 80px')
#         #                                     with ui.element('div').style('width: 120px'):
#         #                                         num('von_mises_top_tension_kips', '', 'kips', 10, 0, table_field=True).style('width: 120px !important')
#         #                                     with ui.element('div').style('width: 120px'):
#         #                                         num('von_mises_bottom_tension_kips', '', 'kips', 10, 0, table_field=True).style('width: 120px !important')
                                        
#         #                                 # Bending row
#         #                                 with ui.row().classes('px-2 py-2 border-t items-center gap-2'):
#         #                                     ui.label('Bending').classes('text-sm text-gray-700').style('width: 80px')
#         #                                     with ui.element('div').style('width: 120px'):
#         #                                         num('von_mises_top_bending_ft_kips', '', 'ft-kips', 10, 0, table_field=True).style('width: 120px !important')
#         #                                     with ui.element('div').style('width: 120px'):
#         #                                         num('von_mises_bottom_bending_ft_kips', '', 'ft-kips', 10, 0, table_field=True).style('width: 120px !important')
                                        
#         #                                 # Int. Press. row
#         #                                 with ui.row().classes('px-2 py-2 border-t items-center gap-2'):
#         #                                     ui.label('Int. Press.').classes('text-sm text-gray-700').style('width: 80px')
#         #                                     with ui.element('div').style('width: 120px'):
#         #                                         num('top_internal_pressure_psi', '', 'psi', 50, 0, table_field=True).style('width: 120px !important')
#         #                                     with ui.element('div').style('width: 120px'):
#         #                                         num('von_mises_bottom_pressure_psi', '', 'psi', 50, 0, table_field=True).style('width: 120px !important')

#         #                     # Analysis Settings
#         #                     with ui.column().classes('gap-2'):
#         #                         ui.label('Analysis Settings').classes('text-sm font-semibold text-gray-700 mb-1')
                                
#         #                         # Container with background for better grouping
#         #                         with ui.element('div').classes('border border-gray-200 bg-gray-50 rounded-lg p-3').style('width: 260px; margin-top: 5px'):
#         #                             # Run Analyses section
                                    
#         #                             with ui.element('div').classes('grid grid-cols-2 gap-x-4 gap-y-1 mb-3'):
#         #                                 self.inputs['run_collapse'] = ui.checkbox(
#         #                                     'Collapse', 
#         #                                     value=current_values.get('run_collapse', True) if is_single_edit else True
#         #                                 )
#         #                                 self.inputs['run_burst'] = ui.checkbox(
#         #                                     'Burst',
#         #                                     value=current_values.get('run_burst', True) if is_single_edit else True
#         #                                 )
#         #                                 self.inputs['run_cf_bottom'] = ui.checkbox(
#         #                                     'CF Bottom',
#         #                                     value=current_values.get('run_cf_bottom', True) if is_single_edit else True
#         #                                 )
#         #                                 self.inputs['run_cf_top'] = ui.checkbox(
#         #                                     'CF Top',
#         #                                     value=current_values.get('run_cf_top', True) if is_single_edit else True
#         #                                 )
                                    
#         #                             ui.separator().classes('mb-1')
                                    
#         #                             # Sensitivity checkbox centered
#         #                             with ui.element('div').classes(' mt-1 mb-1'):
#         #                                 self.inputs['run_cf_sensitivity'] = ui.checkbox(
#         #                                     'Sensitivity Analysis',
#         #                                     value=current_values.get('run_cf_sensitivity', False) if is_single_edit else False
#         #                                 ).classes('text-orange-600')
                                    
                                    
#         #                             # Create a disabled select that's always Global
#         #                             self.inputs['mode'] = ui.select(
#         #                                 ['Global'], 
#         #                                 label='Analysis Mode',
#         #                                 value='Global'
#         #                             ).props('outlined dense disable').style('width: 160px; margin-left: 10px; margin-bottom: 3px')
                                                          
#         #                 # Hidden fields
#         #                 with ui.element('div').style('display: none'):
#         #                     num('yield_capacity_psi', 'Yield', 'psi', 1000, 0)
#         #                     num('internal_mud_ppg', 'Mud', 'ppg', 0.1, 0)
#         #                     num('water_depth_ft', 'Depth', 'ft', 10, 0)
#         #                     num('rsfa', 'RSFa', '', 0.1, 0)

#         #         # Footer
#         #         with ui.element('div').classes('w-full bg-gray-50 border-t py-4'):
#         #             with ui.row().classes('items-center justify-between mx-6'):
#         #                 # Left side
#         #                 if is_single_edit:
#         #                     ui.button('RESET TO DEFAULT', on_click=self.reset_fields).props('flat color=gray')
#         #                 else:
#         #                     ui.element('div')  # Empty for alignment
                        
#         #                 # Right side  
#         #                 with ui.row().classes('gap-3'):
#         #                     ui.button('CANCEL', on_click=close_panel).props('flat')
#         #                     ui.button('APPLY CHANGES', icon='save_alt', on_click=self.apply_changes)\
#         #                         .props('unelevated color=primary')


#         with self.container:
#             # Card - clean bordered style matching toolbar/stats
#             with ui.element('div').classes(
#                 'w-full bg-white border border-slate-200 rounded-md overflow-hidden'
#             ):
#                 # Header
#                 with ui.element('div').classes('w-full border-b border-slate-100 px-6 py-4'):
#                     with ui.row().classes('items-center justify-between'):
#                         with ui.row().classes('items-center gap-3'):
#                             with ui.element('div').classes(
#                                 'w-10 h-10 rounded-lg flex items-center justify-center'
#                             ).style('background: #e0f2fe;'):
#                                 ui.icon('edit_note', size='24px').style('color: #0284c7;')
                            
#                             with ui.column().classes('gap-0'):
#                                 if is_single_edit:
#                                     filename = item.get('filename', 'Unknown') if item else 'Unknown'
#                                     ui.label('Edit Configuration').classes('text-base font-semibold text-slate-800')
#                                     ui.label(filename).classes('text-sm text-slate-500')
#                                 else:
#                                     ui.label('Bulk Edit').classes('text-base font-semibold text-slate-800')
#                                     ui.label(f'{len(self.state.selected_items)} files selected').classes('text-sm text-slate-500')
                        
#                         ui.button(icon='close', on_click=close_panel).props('flat round dense').classes('text-slate-400')

#                 # Main content
#                 with ui.element('div').classes('flex justify-center py-5'):
#                     with ui.element('div').style('padding: 0 90px'):
                        
#                         # Configuration Presets - cleaner style
#                         with ui.element('div').classes(
#                             'bg-slate-50 border border-slate-200 rounded-lg p-4 mb-5'
#                         ):
#                             with ui.row().classes('w-full items-center justify-between mb-3'):
#                                 with ui.row().classes('items-center gap-2'):
#                                     ui.icon('tune', size='18px').classes('text-slate-500')
#                                     ui.label('Configuration Presets').classes('text-sm font-semibold text-slate-700')
                            
#                             with ui.row().classes('gap-3 items-center'):
#                                 dropdown_options = self.ctx.preset_service.get_dropdown_options()
#                                 print(f"DEBUG DROPDOWN: {dropdown_options}")
#                                 print(f"DEBUG PRESET SERVICE: {self.ctx.preset_service}")
#                                 dropdown_value = None
#                                 if self.selected_model:
#                                     dropdown_value = f"mfr:{self.selected_model}"
#                                     if dropdown_value not in dropdown_options:
#                                         dropdown_options[dropdown_value] = self.selected_model

#                                 model_select = ui.select(
#                                     dropdown_options,
#                                     label='Riser Model',
#                                     value=dropdown_value,
#                                     clearable=True,
#                                     on_change=lambda e: self.on_model_change(e.value)
#                                 ).props('outlined dense').style('width: 180px')
                                
#                                 pipe_options = self.ctx.preset_service.get_pipe_types(self.selected_model) if self.selected_model else []
#                                 pipe_type_select = ui.select(
#                                     pipe_options,
#                                     label='Pipe Type',
#                                     value=self.selected_pipe_type,
#                                     clearable=True,
#                                     on_change=lambda e: self.on_pipe_type_change(e.value)
#                                 ).props('outlined dense').style('width: 180px')
#                                 pipe_type_select.visible = bool(self.selected_model)
                                
#                                 joint_container = ui.element('div').style('width: 140px')

#                                 if self.selected_pipe_type != 'Main Tube':
#                                     joint_container.style('width: 0px; display: none')
                            
#                                 # Status badge
#                                 if is_single_edit and current_values.get('config_display'):
#                                     with ui.element('div').classes(
#                                         'inline-flex items-center gap-2 px-3 py-1.5 rounded-md'
#                                     ).style('background: #dcfce7;'):
#                                         ui.icon('check_circle', size='16px').style('color: #16a34a;')
#                                         status_label = ui.label(current_values['config_display']).classes(
#                                             'text-sm font-medium'
#                                         ).style('color: #15803d;')
#                                 else:
#                                     status_label = ui.label('').style('display: none')

#                                 # Manage Presets button
#                                 ui.button('Manage', icon='settings', on_click=lambda: self.open_preset_manager()
#                                 ).props('flat dense no-caps').classes('text-slate-500')

#                             self.model_select = model_select
#                             self.pipe_type_select = pipe_type_select
#                             self.joint_container = joint_container
#                             self.status_label = status_label
#                             self.setup_joint_selector()

#                         # =======================================================
#                         # ALL INPUT FIELDS BELOW - KEEP UNCHANGED
#                         # =======================================================
                        
#                         # All fields in one row with increased spacing
#                         with ui.row().classes('gap-6 items-start'):
#                             # Pipe Dimensions
#                             with ui.column().classes('gap-4'):
#                                 ui.label('Pipe Dimensions').classes('text-sm font-semibold text-gray-700 mb-1')
#                                 sel('pipe_type', ['Main Tube', 'Choke/Kill Line', 'Booster Line'], 'Pipe Type')
#                                 num('external_diameter_in', 'External Ø', 'in', 0.125, 0)
#                                 num('internal_diameter_in', 'Internal Ø', 'in', 0.125, 0)
#                                 num('nominal_wall_in', 'Wall', 'in', 0.0625, 0)
                            
#                             # Corrosion Parameters
#                             with ui.column().classes('gap-4'):
#                                 ui.label('Corrosion Parameters').classes('text-sm font-semibold text-gray-700 mb-1')
#                                 num('corrosion_rate_lml_mm_per_yr', 'Corr. Rate', 'mm/yr', 0.001, 0)
#                                 num('years_service', 'Years', 'yr', 0.5, 0)
#                                 num('s_mm', 'Spacing (s)', 'mm', 0.5, 0)
#                                 num('start_column', 'Start Col', '', 1, 1)
                            
#                             # Collapse Location
#                             with ui.column().classes('gap-4'):
#                                 ui.label('Collapse Location').classes('text-sm font-semibold text-gray-700 mb-1')
#                                 num('axial_tension_kips', 'Axial Tension', 'kips', 10, 0)
#                                 num('bending_my_ft_kips', 'Bending M(y)', 'ft-kips', 10, 0)
#                                 num('collapse_pressure_psi', 'Collapse Press.', 'psi', 50, 0)
#                                 num('minimum_real_value_mm', 'Min Real Value', 'mm', 0, 0)
                            
#                             # Von Mises Table
#                             with ui.element('div'):
#                                 ui.label('Von Mises Loads').classes('text-sm font-semibold text-gray-700 mb-1')
#                                 with ui.element('div').style('margin-top: 18px'):
#                                     with ui.element('div').classes('border border-gray-200 rounded-lg overflow-hidden').style('width: fit-content'):
#                                         with ui.row().classes('bg-gray-50 px-2 py-2 gap-2 items-center').style('height: 40px'):
#                                             ui.label('Location').classes('text-xs font-medium text-gray-600').style('width: 80px')
#                                             ui.label('Top').classes('text-xs font-medium text-gray-600 text-center').style('width: 120px')
#                                             ui.label('Bottom').classes('text-xs font-medium text-gray-600 text-center').style('width: 120px')
                                        
#                                         with ui.row().classes('px-2 py-2 border-t items-center gap-2'):
#                                             ui.label('Tension').classes('text-sm text-gray-700').style('width: 80px')
#                                             with ui.element('div').style('width: 120px'):
#                                                 num('von_mises_top_tension_kips', '', 'kips', 10, 0, table_field=True).style('width: 120px !important')
#                                             with ui.element('div').style('width: 120px'):
#                                                 num('von_mises_bottom_tension_kips', '', 'kips', 10, 0, table_field=True).style('width: 120px !important')
                                        
#                                         with ui.row().classes('px-2 py-2 border-t items-center gap-2'):
#                                             ui.label('Bending').classes('text-sm text-gray-700').style('width: 80px')
#                                             with ui.element('div').style('width: 120px'):
#                                                 num('von_mises_top_bending_ft_kips', '', 'ft-kips', 10, 0, table_field=True).style('width: 120px !important')
#                                             with ui.element('div').style('width: 120px'):
#                                                 num('von_mises_bottom_bending_ft_kips', '', 'ft-kips', 10, 0, table_field=True).style('width: 120px !important')
                                        
#                                         with ui.row().classes('px-2 py-2 border-t items-center gap-2'):
#                                             ui.label('Int. Press.').classes('text-sm text-gray-700').style('width: 80px')
#                                             with ui.element('div').style('width: 120px'):
#                                                 num('top_internal_pressure_psi', '', 'psi', 50, 0, table_field=True).style('width: 120px !important')
#                                             with ui.element('div').style('width: 120px'):
#                                                 num('von_mises_bottom_pressure_psi', '', 'psi', 50, 0, table_field=True).style('width: 120px !important')

#                             # Analysis Settings
#                             with ui.column().classes('gap-2'):
#                                 ui.label('Analysis Settings').classes('text-sm font-semibold text-gray-700 mb-1')
                                
#                                 with ui.element('div').classes('border border-gray-200 bg-gray-50 rounded-lg p-3').style('width: 260px; margin-top: 5px'):
#                                     with ui.element('div').classes('grid grid-cols-2 gap-x-4 gap-y-1 mb-3'):
#                                         self.inputs['run_collapse'] = ui.checkbox(
#                                             'Collapse', 
#                                             value=current_values.get('run_collapse', True) if is_single_edit else True
#                                         )
#                                         self.inputs['run_burst'] = ui.checkbox(
#                                             'Burst',
#                                             value=current_values.get('run_burst', True) if is_single_edit else True
#                                         )
#                                         self.inputs['run_cf_bottom'] = ui.checkbox(
#                                             'CF Bottom',
#                                             value=current_values.get('run_cf_bottom', True) if is_single_edit else True
#                                         )
#                                         self.inputs['run_cf_top'] = ui.checkbox(
#                                             'CF Top',
#                                             value=current_values.get('run_cf_top', True) if is_single_edit else True
#                                         )
                                    
#                                     ui.separator().classes('mb-1')
                                    
#                                     with ui.element('div').classes('mt-1 mb-1'):
#                                         self.inputs['run_cf_sensitivity'] = ui.checkbox(
#                                             'Sensitivity Analysis',
#                                             value=current_values.get('run_cf_sensitivity', False) if is_single_edit else False
#                                         ).classes('text-orange-600')
                                    
#                                     self.inputs['mode'] = ui.select(
#                                         ['Global'], 
#                                         label='Analysis Mode',
#                                         value='Global'
#                                     ).props('outlined dense disable').style('width: 160px; margin-left: 10px; margin-bottom: 3px')
                                                
#                         # Hidden fields
#                         with ui.element('div').style('display: none'):
#                             num('yield_capacity_psi', 'Yield', 'psi', 1000, 0)
#                             num('internal_mud_ppg', 'Mud', 'ppg', 0.1, 0)
#                             num('water_depth_ft', 'Depth', 'ft', 10, 0)
#                             num('rsfa', 'RSFa', '', 0.1, 0)

#                 # Footer - cleaner style
#                 with ui.element('div').classes('w-full border-t border-slate-100 px-6 py-4'):
#                     with ui.row().classes('items-center justify-between'):
#                         # Left side
#                         if is_single_edit:
#                             ui.button('Reset', icon='refresh', on_click=self.reset_fields).props(
#                                 'flat no-caps'
#                             ).classes('text-slate-500')
#                         else:
#                             ui.element('div')
                        
#                         # Right side
#                         with ui.row().classes('gap-4'):
#                             ui.button('Cancel', on_click=close_panel).props(
#                                 'flat no-caps'
#                             ).classes('text-slate-500')
                            
#                             ui.button('Apply Changes', icon='check', on_click=self.apply_changes).props(
#                                 'unelevated no-caps'
#                             ).classes('bg-blue-600 text-white px-5')
    
#     def open_preset_manager(self):
#         """Example: Open preset manager from BulkEditPanel."""
#         from app.screens.components.preset_manager import show_preset_manager
        
#         def apply_preset_to_form(preset):
#             """Apply preset to bulk edit form fields."""
#             preset_values = preset['inputs']
            
#             # Update dropdowns
#             if preset.get('manufacturer'):
#                 self.selected_model = preset['manufacturer']
#                 self.model_select.set_value(preset['manufacturer'])
            
#             if preset.get('pipe_type'):
#                 self.selected_pipe_type = preset['pipe_type']
#                 self.pipe_type_select.set_value(preset['pipe_type'])
#                 self.pipe_type_select.set_visibility(True)
            
#             if preset.get('joint_type'):
#                 self.selected_joint_type = preset['joint_type']
#                 self.setup_joint_selector()
            
#             # Apply values to input fields
#             for key, value in preset_values.items():
#                 if key in self.inputs:
#                     widget = self.inputs[key]
#                     if hasattr(widget, 'set_value'):
#                         widget.set_value(value)
            
#             # Update status
#             config_desc = f"{preset.get('manufacturer', '')} - {preset.get('pipe_type', '')}"
#             if preset.get('joint_type'):
#                 config_desc += f" ({preset['joint_type']})"
#             self.status_label.set_text(f'OK Loaded: {config_desc}')
        
#         def get_current_form_values():
#             """Collect current form values."""
#             values = {}
#             for key, widget in self.inputs.items():
#                 if hasattr(widget, 'value') and widget.value is not None:
#                     values[key] = widget.value
#             return values
        
#         show_preset_manager(
#             ctx=self.ctx,
#             on_apply=apply_preset_to_form,
#             current_inputs=get_current_form_values(),
#             batch_context={
#                 'batch_id': self.state.batch_id,
#                 'selected_items': self.state.selected_items
#             }
#         )

#     def setup_joint_selector(self):
#         """Setup the joint type selector, only visible for Main Tube."""
#         self.joint_container.clear()
        
#         # Check if current pipe type requires joint selection
#         # if self.selected_pipe_type and requires_joint_selection(self.selected_pipe_type):
#         #     with self.joint_container:
#         #         self.joint_select = ui.select(
#         #             get_joint_types(),
#         if self.selected_pipe_type and self.ctx.preset_service.requires_joint_selection(self.selected_pipe_type):
#             with self.joint_container:
#                 self.joint_select = ui.select(
#                     self.ctx.preset_service.get_joint_types(
#                         self.selected_model,
#                         self.selected_pipe_type
#                     ),
#                     label='Joint Type',
#                     value=self.selected_joint_type,
#                     on_change=lambda e: self.on_joint_type_change(e.value)
#                 ).props('outlined dense').classes('w-full')
#         else:
#             self.joint_select = None

#     # def on_model_change(self, model):
#     #     """Handle manufacturer model selection - auto-populate if possible."""
#     #     # Always update the selected model, even if it's the same
#     #     self.selected_model = model
#     #     self.pipe_type_select.visible = bool(model)
#     #     # Check if this manufacturer has presets
#     #     # if not has_presets(model):
#     #     if not self.ctx.preset_service.has_presets(model):
#     #         self.status_label.set_text(f'{model} presets not configured yet')
#     #         return
        
#     #     # Update available pipe types for this manufacturer
#     #     # available_types = get_pipe_types(model)
#     #     available_types = self.ctx.preset_service.get_pipe_types(model)
#     #     if available_types:
#     #         self.pipe_type_select.set_options(available_types)
#     #         # Reset pipe type selection to trigger fresh population
#     #         # Don't keep old selection when changing models
#     #         self.selected_pipe_type = None
#     #         self.pipe_type_select.set_value(None)
        
#     #     # Clear status since we're changing models
#     #     self.status_label.set_text('')

#     def on_model_change(self, value):
#         """Handle manufacturer model or favorite preset selection."""
#         if not value:
#             self.selected_model = None
#             self.selected_pipe_type = None
#             self.pipe_type_select.visible = False
#             self.joint_container.style('width: 0px; display: none')
#             self.status_label.set_text('')
#             return
        
#         # Handle favorite preset selection
#         if value.startswith('fav:'):
#             preset_id = value[4:]
#             preset = self.ctx.preset_service.get_preset(preset_id)
#             if not preset:
#                 return
            
#             # Set selections from preset
#             self.selected_model = preset.get('manufacturer')
#             self.selected_pipe_type = preset.get('pipe_type')
#             self.selected_joint_type = preset.get('joint_type') or 'Slick'
            
#             # Update pipe type dropdown
#             pipe_options = self.ctx.preset_service.get_pipe_types(self.selected_model)
#             if pipe_options:
#                 self.pipe_type_select.set_options(pipe_options)
#                 self.pipe_type_select.set_value(self.selected_pipe_type)
#             self.pipe_type_select.visible = True
            
#             # Update joint visibility
#             if self.selected_pipe_type == 'Main Tube':
#                 self.joint_container.style('width: 140px; display: block')
#                 self.setup_joint_selector()
#             else:
#                 self.joint_container.style('width: 0px; display: none')
            
#             # Reuse existing auto_populate - it does the rest
#             self.auto_populate_fields()
#             return
        
#         # Handle manufacturer selection (strip mfr: prefix if present)
#         model = value[4:] if value.startswith('mfr:') else value
#         self.selected_model = model
#         self.pipe_type_select.visible = True
        
#         if not self.ctx.preset_service.has_presets(model):
#             self.status_label.set_text(f'{model} presets not configured yet')
#             return
        
#         available_types = self.ctx.preset_service.get_pipe_types(model)
#         if available_types:
#             self.pipe_type_select.set_options(available_types)
#             self.selected_pipe_type = None
#             self.pipe_type_select.set_value(None)
        
#         self.joint_container.style('width: 0px; display: none')
#         self.status_label.set_text('')

#     def on_pipe_type_change(self, pipe_type):
#         """Handle pipe type selection change - auto-populate immediately."""
#         self.selected_pipe_type = pipe_type
#         # Update joint container visibility based on pipe type
#         if pipe_type == 'Main Tube':
#             self.joint_container.style('width: 140px; display: block')
#         else:
#             self.joint_container.style('width: 0px; display: none')
            
#         self.setup_joint_selector()
#         self.auto_populate_fields()

#     def on_joint_type_change(self, joint_type):
#         """Handle joint type selection - auto-populate immediately."""
#         self.selected_joint_type = joint_type
#         self.auto_populate_fields()

#     def auto_populate_fields(self):
#         """Automatically populate fields based on current selections."""
#         if not self.selected_model or not self.selected_pipe_type:
#             return
        
#         # Get joint type if needed
#         # joint_type = self.selected_joint_type if requires_joint_selection(self.selected_pipe_type) else None
#         # joint_type = self.selected_joint_type if self.ctx.preset_service.requires_joint_selection(self.selected_pipe_type) else None
        
#         # # Get preset values
#         # preset_values = get_preset(self.selected_model, self.selected_pipe_type, joint_type)
        
#         # if not preset_values:
#         #     self.status_label.set_text(f'No preset for {self.selected_model} - {self.selected_pipe_type}')
#         #     return

#         joint_type = self.selected_joint_type if self.ctx.preset_service.requires_joint_selection(self.selected_pipe_type) else None

#         # Get preset from database
#         preset = self.ctx.preset_service.get_preset_by_config(
#             self.selected_model, 
#             self.selected_pipe_type, 
#             joint_type
#         )

#         if not preset:
#             self.status_label.set_text(f'No preset for {self.selected_model} - {self.selected_pipe_type}')
#             return

#         preset_values = preset['inputs']

#         # Record usage
#         self.ctx.preset_service.record_usage(preset['id'])
        
#         # Store the pipe type directly - no more mapping needed
#         preset_values['pipe_type'] = self.selected_pipe_type  
#         if joint_type:
#             preset_values['joint_type'] = joint_type
        
#         # Apply values to all input fields
#         applied_count = 0
#         for key, value in preset_values.items():
#             if key in self.inputs:
#                 widget = self.inputs[key]
#                 if hasattr(widget, 'set_value'):
#                     widget.set_value(value)
#                 elif hasattr(widget, 'value'):
#                     widget.value = value
#                 applied_count += 1
        
#         # Update status
#         config_desc = f"{self.selected_model} - {self.selected_pipe_type}"
#         if joint_type:
#             config_desc += f" ({joint_type})"
#         self.status_label.set_text(f'OK Loaded: {config_desc}')
        
#         # Flash effect on fields to show they've been updated
#         ui.run_javascript('''
#             document.querySelectorAll('.q-field--outlined').forEach(el => {
#                 el.style.transition = 'background-color 0.3s';
#                 el.style.backgroundColor = '#e0f2fe';
#                 setTimeout(() => {
#                     el.style.backgroundColor = '';
#                 }, 500);
#             });
#         ''')

#     def reset_fields(self):
#         """Reset all fields to empty/default values."""
#         for key, widget in self.inputs.items():
#             if hasattr(widget, 'set_value'):
#                 widget.set_value(None)
#             elif hasattr(widget, 'value'):
#                 if isinstance(widget.value, bool):
#                     widget.value = True if 'run_' in key and 'sensitivity' not in key else False
#                 else:
#                     widget.value = None
        
#         self.status_label.set_text('Fields reset')


    
#     def apply_changes(self):
#         """Apply bulk changes to selected items."""
#         updates = {}
        
#         # Collect all changed values
#         for key, widget in self.inputs.items():
#             if hasattr(widget, 'value') and widget.value is not None and widget.value != '':
#                 updates[key] = widget.value
        
#         if not updates:
#             ui.notify('No changes to apply', type='warning')
#             return
        
#         # Add configuration metadata
#         # if self.selected_model and self.selected_pipe_type:
#         #     updates['config_base_model'] = self.selected_model
#         #     updates['config_base_pipe'] = self.selected_pipe_type
#         #     updates['config_base_joint'] = self.selected_joint_type if self.selected_pipe_type == 'Main Tube' else None
#         #     updates['config_is_modified'] = False  # Fresh from preset in bulk edit
            
#         #     config_display = f"{self.selected_model} - {self.selected_pipe_type}"
#         #     if self.selected_joint_type and self.selected_pipe_type == 'Main Tube':
#         #         config_display += f" ({self.selected_joint_type})"
#         #     updates['config_display'] = config_display
#         if self.selected_model and self.selected_pipe_type:
#             # ✅ Check if values differ from original preset
#             # joint_type = self.selected_joint_type if self.selected_pipe_type == 'Main Tube' else None
#             # original_preset = get_preset(self.selected_model, self.selected_pipe_type, joint_type)

#             joint_type = self.selected_joint_type if self.selected_pipe_type == 'Main Tube' else None

#             # Get original preset from database for comparison
#             original_preset_record = self.ctx.preset_service.get_preset_by_config(
#                 self.selected_model, 
#                 self.selected_pipe_type, 
#                 joint_type
#             )
#             original_preset = original_preset_record['inputs'] if original_preset_record else None
            
#             # Compare updates with original preset to detect modifications
#             is_modified = False
#             if original_preset:
#                 for key, new_value in updates.items():
#                     original_value = original_preset.get(key)
#                     if original_value is not None:
#                         # Compare values (handle floats with tolerance)
#                         if isinstance(original_value, (int, float)) and isinstance(new_value, (int, float)):
#                             if abs(original_value - new_value) > 0.001:
#                                 is_modified = True
#                                 break
#                         elif original_value != new_value:
#                             is_modified = True
#                             break
            
#             updates['config_base_model'] = self.selected_model
#             updates['config_base_pipe'] = self.selected_pipe_type
#             updates['config_base_joint'] = joint_type
#             updates['config_is_modified'] = is_modified  # ✅ Now correctly set
            
#             config_display = f"{self.selected_model} - {self.selected_pipe_type}"
#             if joint_type and self.selected_pipe_type == 'Main Tube':
#                 config_display += f" ({joint_type})"
#             if is_modified:
#                 config_display += " [Modified]"
#             updates['config_display'] = config_display
        
#         # batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
#         # modified_count = 0
        
#         # for item_id in self.state.selected_items:
#         #     item = next((i for i in batch['items'] if i['id'] == item_id), None)
#         #     if item:
#         #         preset_name = item.get('preset_name', 'default')
#         #         current_preset = self.ctx.batch_service.get_preset(self.state.batch_id, preset_name) or {}
                
#         #         # If no configuration selected in bulk edit, preserve existing config metadata
#         #         if not self.selected_model and current_preset.get('config_base_model'):
#         #             # Preserve config but mark as modified since we're changing values
#         #             updates['config_base_model'] = current_preset['config_base_model']
#         #             updates['config_base_pipe'] = current_preset['config_base_pipe']
#         #             updates['config_base_joint'] = current_preset.get('config_base_joint')
#         #             updates['config_is_modified'] = True
#         #             base_display = current_preset.get('config_display', 'Custom').replace(' [Modified]', '')
#         #             updates['config_display'] = f"{base_display} [Modified]"
                
#         #         # Check if values actually changed
#         #         has_changes = any(current_preset.get(k) != v for k, v in updates.items())
                
#         #         if has_changes:
#         #             # Merge with existing preset
#         #             new_preset = {**current_preset, **updates}
                    
#         #             # Save as unique preset
#         #             custom_preset_name = f"bulk_{item_id[:8]}"
#         #             self.ctx.batch_service.save_preset(self.state.batch_id, custom_preset_name, new_preset)
#         #             self.ctx.batch_service.update_item_preset(self.state.batch_id, item_id, custom_preset_name)
                    
#         #             # Reset status to pending
#         #             if item['status'] in ['complete', 'error']:
#         #                 self.ctx.batch_service.update_item_status(self.state.batch_id, item_id, 'pending')
                    
#         #             modified_count += 1

#         batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
#         modified_count = 0
        
#         for item_id in self.state.selected_items:
#             item = next((i for i in batch['items'] if i['id'] == item_id), None)
#             if item:
#                 # Get item's current inputs
#                 current_inputs = self.ctx.batch_service.get_item_inputs(self.state.batch_id, item_id)
                
#                 # Build item-specific updates (copy to avoid mutating shared dict)
#                 item_updates = dict(updates)
                
#                 # If no configuration selected in bulk edit, preserve existing config metadata
#                 if not self.selected_model and current_inputs.get('config_base_model'):
#                     item_updates['config_base_model'] = current_inputs['config_base_model']
#                     item_updates['config_base_pipe'] = current_inputs['config_base_pipe']
#                     item_updates['config_base_joint'] = current_inputs.get('config_base_joint')
#                     item_updates['config_is_modified'] = True
#                     base_display = current_inputs.get('config_display', 'Custom').replace(' [Modified]', '')
#                     item_updates['config_display'] = f"{base_display} [Modified]"
                
#                 # Check if values actually changed
#                 has_changes = any(current_inputs.get(k) != v for k, v in item_updates.items())
                
#                 if has_changes:
#                     # Update item's inputs directly
#                     self.ctx.batch_service.update_item_inputs(
#                         self.state.batch_id, item_id, item_updates
#                     )
                    
#                     # Reset status to pending
#                     if item['status'] in ['complete', 'error']:
#                         self.ctx.batch_service.update_item_status(self.state.batch_id, item_id, 'pending')
                    
#                     modified_count += 1
        
#         if modified_count > 0:
#             ui.notify(f'Updated {modified_count} files - marked for reprocessing', type='positive')
#         else:
#             ui.notify('No changes were needed', type='info')
        
#         # Clear selection and refresh
#         print(f"DEBUG apply_changes: Before clear, selected_items = {self.state.selected_items}")
#         self.state.selected_items.clear()
#         self.state.selection_epoch += 1
#         print(f"DEBUG apply_changes: After clear, selected_items = {self.state.selected_items}")
#         self.container.clear()
        
#         if hasattr(self.state, 'refresh_callback'):
#             self.state.refresh_callback()







            
# # # app/screens/batch/components/bulk_edit.py
# # from nicegui import ui
# # from app.presets.riser_presets import (
# #     get_manufacturers,
# #     get_preset, 
# #     get_pipe_types, 
# #     requires_joint_selection,
# #     get_joint_types,
# #     has_presets
# # )

# # class BulkEditPanel:
# #     """Bulk edit panel with auto-populating manufacturer-specific presets."""
    
# #     def __init__(self, ctx, state, container):
# #         self.ctx = ctx
# #         self.state = state
# #         self.container = container
# #         self.inputs = {}
# #         self.selected_model = None
# #         self.selected_pipe_type = None
# #         self.selected_joint_type = 'Slick'  # Default

# #     def refresh(self):
# #         """Refresh bulk edit panel with auto-populating presets."""
# #         self.container.clear()
# #         if not self.state.selected_items:
# #             # Reset selections when panel is closed
# #             self.selected_model = None
# #             self.selected_pipe_type = None
# #             self.selected_joint_type = 'Slick'
# #             return
        
# #         # Reset selections when opening with new selection
# #         # This ensures dropdowns start fresh
# #         self.selected_model = None
# #         self.selected_pipe_type = None
# #         self.selected_joint_type = 'Slick'

# #         def num(key, label, suffix=None, step=None, min_val=None):
# #             """Create number input that connects to calc engine."""
# #             c = ui.number(
# #                 label, 
# #                 suffix=suffix, 
# #                 step=step,
# #                 min=min_val
# #             ).props('outlined dense').classes('w-full')
# #             self.inputs[key] = c
# #             return c

# #         def sel(key, options, label, value=None):
# #             """Create select input that connects to calc engine."""
# #             c = ui.select(options, label=label, value=value).props('outlined dense').classes('w-full')
# #             self.inputs[key] = c
# #             return c

# #         with self.container:
# #             # Main card container
# #             with ui.card().classes('w-full animate-in fade-in duration-300'):
# #                 # Header
# #                 with ui.element('div').classes('w-full p-4 bg-blue-50 border-b-2 border-blue-200'):
# #                     with ui.row().classes('w-full items-center justify-between'):
# #                         ui.label(f'Bulk Edit - {len(self.state.selected_items)} files selected')\
# #                             .classes('text-lg font-semibold')
                        
# #                         def close_panel():
# #                             self.state.selected_items.clear()
# #                             if hasattr(self.state, 'refresh_callback'):
# #                                 self.state.refresh_callback()

# #                         ui.button(icon='close', on_click=close_panel)\
# #                             .props('flat round dense')

# #                 # Preset Selection Section
# #                 with ui.element('div').classes('w-full px-6 py-4 bg-gradient-to-r from-indigo-50 to-blue-50 border-b'):
# #                     ui.label('Configuration Presets (Auto-populates fields below)').classes('text-sm font-semibold text-indigo-700 mb-3')
                    
# #                     with ui.row().classes('gap-4 items-end'):
# #                         # Manufacturer/Model selection
# #                         model_select = ui.select(
# #                             get_manufacturers(),
# #                             label='Riser Model',
# #                             value=None,  # Start with no selection
# #                             clearable=True,  # Allow clearing the selection
# #                             on_change=lambda e: self.on_model_change(e.value)
# #                         ).props('outlined dense').classes('w-48')
# #                         model_select.tooltip('Select manufacturer model')
                        
# #                         # Pipe type selection
# #                         pipe_type_select = ui.select(
# #                             get_pipe_types(),
# #                             label='Pipe Type',
# #                             value=None,  # Start with no selection
# #                             clearable=True,  # Allow clearing the selection
# #                             on_change=lambda e: self.on_pipe_type_change(e.value)
# #                         ).props('outlined dense').classes('w-48')
                        
# #                         # Joint type container (dynamically shown/hidden)
# #                         joint_container = ui.element('div').classes('w-32')
                        
# #                         # Status indicator
# #                         status_label = ui.label('').classes('text-sm text-gray-600 italic')
                        
# #                         # Store references
# #                         self.model_select = model_select
# #                         self.pipe_type_select = pipe_type_select
# #                         self.joint_container = joint_container
# #                         self.status_label = status_label
                        
# #                         # Setup joint type selector
# #                         self.setup_joint_selector()

# #                 # Main content area with tabs
# #                 with ui.element('div').classes('w-full'):
# #                     tabs = ui.tabs().classes('w-full')
# #                     with tabs:
# #                         geometry_tab = ui.tab('Geometry', icon='straighten')
# #                         loads_tab = ui.tab('Loads', icon='fitness_center')
# #                         analysis_tab = ui.tab('Analysis', icon='analytics')
                    
# #                     with ui.tab_panels(tabs, value=geometry_tab).classes('w-full'):
# #                         # Geometry Tab
# #                         with ui.tab_panel(geometry_tab).classes('w-full'):
# #                             with ui.element('div').classes('w-full p-6'):
# #                                 with ui.element('div').classes('flex justify-center'):
# #                                     with ui.element('div').classes('flex gap-6'):
# #                                         # Pipe Dimensions
# #                                         with ui.card().classes('p-4 w-72 max-w-72'):  # Add max-w-72 to prevent expansion
# #                                             ui.label('Pipe Dimensions').classes('font-medium text-gray-700 mb-3')
# #                                             with ui.column().classes('gap-3 w-full'):  # Add w-full to column
# #                                                 self.inputs['pipe_type'] = sel(
# #                                                     'pipe_type',
# #                                                     ['Main Tube', 'Choke/Kill Line', 'Booster Line'],
# #                                                     'Pipe Type'
# #                                                 )
# #                                                 num('external_diameter_in', 'External Diameter', 'in', step=0.125, min_val=0)
# #                                                 num('internal_diameter_in', 'Internal Diameter', 'in', step=0.125, min_val=0)
# #                                                 num('nominal_wall_in', 'Nominal Wall', 'in', step=0.0625, min_val=0)
                                        
# #                                         # Corrosion Parameters
# #                                         with ui.card().classes('p-4 w-72 max-w-72'):  # Add max-w-72 to prevent expansion
# #                                             ui.label('Corrosion Parameters').classes('font-medium text-gray-700 mb-3')
# #                                             with ui.column().classes('gap-3 w-full'):  # Add w-full to column
# #                                                 num('corrosion_rate_lml_mm_per_yr', 'Corrosion Rate (LML)', 'mm/yr', step=0.001, min_val=0)
# #                                                 num('years_service', 'Years in Service', 'years', step=0.5, min_val=0)
# #                                                 num('s_mm', 'Axial Spacing (s)', 'mm', step=0.5, min_val=0)
# #                                                 num('start_column', 'Start Column', '-', step=1, min_val=1)
                        
# #                         # Loads Tab
# #                         with ui.tab_panel(loads_tab).classes('w-full'):
# #                             with ui.element('div').classes('w-full p-6'):
# #                                 with ui.element('div').classes('flex justify-center'):
# #                                     with ui.element('div').classes('flex gap-4'):
# #                                         # Collapse Location
# #                                         with ui.card().classes('p-4 w-70 max-w-70 h-64'):  # Add max-w-72
# #                                             ui.label('Collapse Location').classes('font-medium text-gray-700 mb-3')
# #                                             with ui.column().classes('gap-3 w-full'):  # Add w-full
# #                                                 num('axial_tension_kips', 'Axial Tension', 'kips', step=10, min_val=0)
# #                                                 num('bending_my_ft_kips', 'Bending M(y)', 'ft-kips', step=10, min_val=0)
# #                                                 num('collapse_pressure_psi', 'Collapse Pressure', 'psi', step=50, min_val=0)
                                        
# #                                         # Top Location
# #                                         with ui.card().classes('p-4 w-70 max-w-70 h-64'):  # Add max-w-72
# #                                             ui.label('Top Location (Von Mises)').classes('font-medium text-gray-700 mb-3')
# #                                             with ui.column().classes('gap-3 w-full'):  # Add w-full
# #                                                 num('von_mises_top_tension_kips', 'Tension', 'kips', step=10, min_val=0)
# #                                                 num('von_mises_top_bending_ft_kips', 'Bending', 'ft-kips', step=10, min_val=0)
# #                                                 num('top_internal_pressure_psi', 'Internal Pressure', 'psi', step=50, min_val=0)
                                        
# #                                         # Bottom Location
# #                                         with ui.card().classes('p-4 w-70 max-w-70 h-64'):  # Add max-w-72
# #                                             ui.label('Bottom Location (Von Mises)').classes('font-medium text-gray-700 mb-3')
# #                                             with ui.column().classes('gap-3 w-full'):  # Add w-full
# #                                                 num('von_mises_bottom_tension_kips', 'Tension', 'kips', step=10, min_val=0)
# #                                                 num('von_mises_bottom_bending_ft_kips', 'Bending', 'ft-kips', step=10, min_val=0)
# #                                                 num('von_mises_bottom_pressure_psi', 'Internal Pressure', 'psi', step=50, min_val=0)
                        
# #                         # Analysis Tab
# #                         with ui.tab_panel(analysis_tab).classes('w-full'):
# #                             with ui.element('div').classes('w-full p-6'):
# #                                 with ui.element('div').classes('flex justify-center'):
# #                                     with ui.element('div').classes('flex gap-6'):
# #                                         # Analysis Mode
# #                                         with ui.card().classes('p-4 w-72'):
# #                                             ui.label('Analysis Mode').classes('font-medium text-gray-700 mb-3')
# #                                             sel('mode', ['Global', 'Local'], 'Analysis Mode', value='Global')
# #                                             ui.label('Mode affects window processing').classes('text-xs text-gray-500 mt-1')
                                        
# #                                         # Analysis Selection
# #                                         with ui.card().classes('p-4 w-72'):
# #                                             ui.label('Run Analyses').classes('font-medium text-gray-700 mb-3')
# #                                             with ui.column().classes('gap-2'):
# #                                                 self.inputs['run_burst'] = ui.checkbox('Burst Analysis', value=True)
# #                                                 self.inputs['run_collapse'] = ui.checkbox('Collapse Analysis', value=True)
# #                                                 self.inputs['run_cf_bottom'] = ui.checkbox('CF Bottom Analysis', value=True)
# #                                                 self.inputs['run_cf_top'] = ui.checkbox('CF Top Analysis', value=True)
# #                                                 ui.separator().classes('my-1')
# #                                                 self.inputs['run_cf_sensitivity'] = ui.checkbox('Run Sensitivity Analysis', value=False)\
# #                                                     .classes('text-orange-600')

# #                 # Footer
# #                 with ui.element('div').classes('w-full px-6 py-4 border-t bg-gray-50'):
# #                     with ui.row().classes('w-full items-center justify-between'):
# #                         with ui.row().classes('gap-2 items-center'):
# #                             ui.icon('info').classes('text-gray-500')
# #                             ui.label('Changes will mark files as pending for reprocessing')\
# #                                 .classes('text-sm text-gray-600')
                        
# #                         with ui.row().classes('gap-2'):
# #                             ui.button('Reset to Default', 
# #                                      on_click=self.reset_fields).props('flat')
# #                             ui.button('Cancel', on_click=close_panel).props('flat')
# #                             ui.button(
# #                                 'Apply to Selected Files', 
# #                                 icon='save',
# #                                 on_click=self.apply_changes
# #                             ).props('unelevated').classes('bg-indigo-600')

# #     def setup_joint_selector(self):
# #         """Setup the joint type selector, only visible for Main Tube."""
# #         self.joint_container.clear()
        
# #         # Check if current pipe type requires joint selection
# #         if self.selected_pipe_type and requires_joint_selection(self.selected_pipe_type):
# #             with self.joint_container:
# #                 self.joint_select = ui.select(
# #                     get_joint_types(),
# #                     label='Joint Type',
# #                     value=self.selected_joint_type,
# #                     on_change=lambda e: self.on_joint_type_change(e.value)
# #                 ).props('outlined dense').classes('w-full')
# #         else:
# #             self.joint_select = None

# #     def on_model_change(self, model):
# #         """Handle manufacturer model selection - auto-populate if possible."""
# #         # Always update the selected model, even if it's the same
# #         self.selected_model = model
        
# #         # Check if this manufacturer has presets
# #         if not has_presets(model):
# #             self.status_label.set_text(f'{model} presets not configured yet')
# #             return
        
# #         # Update available pipe types for this manufacturer
# #         available_types = get_pipe_types(model)
# #         if available_types:
# #             self.pipe_type_select.set_options(available_types)
# #             # Reset pipe type selection to trigger fresh population
# #             # Don't keep old selection when changing models
# #             self.selected_pipe_type = None
# #             self.pipe_type_select.set_value(None)
        
# #         # Clear status since we're changing models
# #         self.status_label.set_text('')

# #     def on_pipe_type_change(self, pipe_type):
# #         """Handle pipe type selection change - auto-populate immediately."""
# #         self.selected_pipe_type = pipe_type
# #         self.setup_joint_selector()
# #         self.auto_populate_fields()

# #     def on_joint_type_change(self, joint_type):
# #         """Handle joint type selection - auto-populate immediately."""
# #         self.selected_joint_type = joint_type
# #         self.auto_populate_fields()

# #     def auto_populate_fields(self):
# #         """Automatically populate fields based on current selections."""
# #         if not self.selected_model or not self.selected_pipe_type:
# #             return
        
# #         # Get joint type if needed
# #         joint_type = self.selected_joint_type if requires_joint_selection(self.selected_pipe_type) else None
        
# #         # Get preset values
# #         preset_values = get_preset(self.selected_model, self.selected_pipe_type, joint_type)
        
# #         if not preset_values:
# #             self.status_label.set_text(f'No preset for {self.selected_model} - {self.selected_pipe_type}')
# #             return
        
# #         # Store the pipe type directly - no more mapping needed
# #         preset_values['pipe_type'] = self.selected_pipe_type  
# #         if joint_type:
# #             preset_values['joint_type'] = joint_type
        
# #         # Apply values to all input fields
# #         applied_count = 0
# #         for key, value in preset_values.items():
# #             if key in self.inputs:
# #                 widget = self.inputs[key]
# #                 if hasattr(widget, 'set_value'):
# #                     widget.set_value(value)
# #                 elif hasattr(widget, 'value'):
# #                     widget.value = value
# #                 applied_count += 1
        
# #         # Update status
# #         config_desc = f"{self.selected_model} - {self.selected_pipe_type}"
# #         if joint_type:
# #             config_desc += f" ({joint_type})"
# #         self.status_label.set_text(f'OK Loaded: {config_desc}')
        
# #         # Flash effect on fields to show they've been updated
# #         ui.run_javascript('''
# #             document.querySelectorAll('.q-field--outlined').forEach(el => {
# #                 el.style.transition = 'background-color 0.3s';
# #                 el.style.backgroundColor = '#e0f2fe';
# #                 setTimeout(() => {
# #                     el.style.backgroundColor = '';
# #                 }, 500);
# #             });
# #         ''')

# #     def reset_fields(self):
# #         """Reset all fields to empty/default values."""
# #         for key, widget in self.inputs.items():
# #             if hasattr(widget, 'set_value'):
# #                 widget.set_value(None)
# #             elif hasattr(widget, 'value'):
# #                 if isinstance(widget.value, bool):
# #                     widget.value = True if 'run_' in key and 'sensitivity' not in key else False
# #                 else:
# #                     widget.value = None
        
# #         self.status_label.set_text('Fields reset')


    
# #     def apply_changes(self):
# #         """Apply bulk changes to selected items."""
# #         updates = {}
        
# #         # Collect all changed values
# #         for key, widget in self.inputs.items():
# #             if hasattr(widget, 'value') and widget.value is not None and widget.value != '':
# #                 updates[key] = widget.value
        
# #         if not updates:
# #             ui.notify('No changes to apply', type='warning')
# #             return
        
# #         # Add configuration metadata
# #         if self.selected_model and self.selected_pipe_type:
# #             updates['config_base_model'] = self.selected_model
# #             updates['config_base_pipe'] = self.selected_pipe_type
# #             updates['config_base_joint'] = self.selected_joint_type if self.selected_pipe_type == 'Main Tube' else None
# #             updates['config_is_modified'] = False  # Fresh from preset in bulk edit
            
# #             config_display = f"{self.selected_model} - {self.selected_pipe_type}"
# #             if self.selected_joint_type and self.selected_pipe_type == 'Main Tube':
# #                 config_display += f" ({self.selected_joint_type})"
# #             updates['config_display'] = config_display
        
# #         batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
# #         modified_count = 0
        
# #         for item_id in self.state.selected_items:
# #             item = next((i for i in batch['items'] if i['id'] == item_id), None)
# #             if item:
# #                 preset_name = item.get('preset_name', 'default')
# #                 current_preset = self.ctx.batch_service.get_preset(self.state.batch_id, preset_name) or {}
                
# #                 # If no configuration selected in bulk edit, preserve existing config metadata
# #                 if not self.selected_model and current_preset.get('config_base_model'):
# #                     # Preserve config but mark as modified since we're changing values
# #                     updates['config_base_model'] = current_preset['config_base_model']
# #                     updates['config_base_pipe'] = current_preset['config_base_pipe']
# #                     updates['config_base_joint'] = current_preset.get('config_base_joint')
# #                     updates['config_is_modified'] = True
# #                     base_display = current_preset.get('config_display', 'Custom').replace(' [Modified]', '')
# #                     updates['config_display'] = f"{base_display} [Modified]"
                
# #                 # Check if values actually changed
# #                 has_changes = any(current_preset.get(k) != v for k, v in updates.items())
                
# #                 if has_changes:
# #                     # Merge with existing preset
# #                     new_preset = {**current_preset, **updates}
                    
# #                     # Save as unique preset
# #                     custom_preset_name = f"bulk_{item_id[:8]}"
# #                     self.ctx.batch_service.save_preset(self.state.batch_id, custom_preset_name, new_preset)
# #                     self.ctx.batch_service.update_item_preset(self.state.batch_id, item_id, custom_preset_name)
                    
# #                     # Reset status to pending
# #                     if item['status'] in ['complete', 'error']:
# #                         self.ctx.batch_service.update_item_status(self.state.batch_id, item_id, 'pending')
                    
# #                     modified_count += 1
        
# #         if modified_count > 0:
# #             ui.notify(f'Updated {modified_count} files - marked for reprocessing', type='positive')
# #         else:
# #             ui.notify('No changes were needed', type='info')
        
# #         # Clear selection and refresh
# #         self.state.selected_items.clear()
        
# #         if hasattr(self.state, 'refresh_callback'):
# #             self.state.refresh_callback()


















#     # def apply_changes(self):
#     #     """Apply bulk changes to selected items."""
#     #     updates = {}
        
#     #     # Collect all changed values
#     #     for key, widget in self.inputs.items():
#     #         if hasattr(widget, 'value') and widget.value is not None and widget.value != '':
#     #             updates[key] = widget.value
        
#     #     if not updates:
#     #         ui.notify('No changes to apply', type='warning')
#     #         return
        
#     #     # Add metadata for tracking
#     #     if self.selected_model:
#     #         updates['riser_model'] = self.selected_model
            
#     #     if self.selected_pipe_type:
#     #         # Store actual pipe configuration for display
#     #         updates['pipe_configuration'] = self.selected_pipe_type
            
#     #         # Also store joint type if applicable
#     #         if self.selected_joint_type and self.selected_pipe_type == 'Main Tube':
#     #             updates['joint_type'] = self.selected_joint_type
            
#     #         # Build configuration description
#     #         updates['configuration'] = f"{self.selected_model or 'Custom'} - {self.selected_pipe_type}"
#     #         if self.selected_joint_type and self.selected_pipe_type == 'Main Tube':
#     #             updates['configuration'] += f" ({self.selected_joint_type})"
        
#     #     batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
#     #     modified_count = 0
        
#     #     for item_id in self.state.selected_items:
#     #         item = next((i for i in batch['items'] if i['id'] == item_id), None)
#     #         if item:
#     #             preset_name = item.get('preset_name', 'default')
#     #             current_preset = self.ctx.batch_service.get_preset(self.state.batch_id, preset_name) or {}
                
#     #             # Check if values actually changed
#     #             has_changes = any(
#     #                 current_preset.get(k) != v 
#     #                 for k, v in updates.items()
#     #             )
                
#     #             if has_changes:
#     #                 # Merge with existing preset
#     #                 new_preset = {**current_preset, **updates}
                    
#     #                 # Save as unique preset
#     #                 custom_preset_name = f"custom_{item_id[:8]}"
#     #                 self.ctx.batch_service.save_preset(self.state.batch_id, custom_preset_name, new_preset)
#     #                 self.ctx.batch_service.update_item_preset(self.state.batch_id, item_id, custom_preset_name)
                    
#     #                 # Reset status to pending
#     #                 if item['status'] in ['complete', 'error']:
#     #                     self.ctx.batch_service.update_item_status(self.state.batch_id, item_id, 'pending')
                    
#     #                 modified_count += 1
        
#     #     if modified_count > 0:
#     #         ui.notify(f'Updated {modified_count} files - marked for reprocessing', type='positive')
#     #     else:
#     #         ui.notify('No changes were needed', type='info')
        
#     #     # Clear selection and refresh
#     #     self.state.selected_items.clear()
        
#     #     if hasattr(self.state, 'refresh_callback'):
#     #         self.state.refresh_callback()


































# # # app/screens/batch/components/bulk_edit.py
# # from nicegui import ui
# # from app.presets.riser_presets import (
# #     get_manufacturers,
# #     get_preset, 
# #     get_pipe_types, 
# #     requires_joint_selection,
# #     get_joint_types,
# #     has_presets
# # )

# # class BulkEditPanel:
# #     """Bulk edit panel with auto-populating manufacturer-specific presets."""
    
# #     def __init__(self, ctx, state, container):
# #         self.ctx = ctx
# #         self.state = state
# #         self.container = container
# #         self.inputs = {}
# #         self.selected_model = None
# #         self.selected_pipe_type = None
# #         self.selected_joint_type = 'Slick'  # Default

# #     def refresh(self):
# #         """Refresh bulk edit panel with auto-populating presets."""
# #         self.container.clear()
# #         if not self.state.selected_items:
# #             return

# #         def num(key, label, suffix=None, step=None, min_val=None):
# #             """Create number input that connects to calc engine."""
# #             c = ui.number(
# #                 label, 
# #                 suffix=suffix, 
# #                 step=step,
# #                 min=min_val
# #             ).props('outlined dense').classes('w-full')
# #             self.inputs[key] = c
# #             return c

# #         def sel(key, options, label, value=None):
# #             """Create select input that connects to calc engine."""
# #             c = ui.select(options, label=label, value=value).props('outlined dense').classes('w-full')
# #             self.inputs[key] = c
# #             return c

# #         with self.container:
# #             # Main card container
# #             with ui.card().classes('w-full animate-in fade-in duration-300'):
# #                 # Header
# #                 with ui.element('div').classes('w-full p-4 bg-blue-50 border-b-2 border-blue-200'):
# #                     with ui.row().classes('w-full items-center justify-between'):
# #                         ui.label(f'Bulk Edit - {len(self.state.selected_items)} files selected')\
# #                             .classes('text-lg font-semibold')
                        
# #                         def close_panel():
# #                             self.state.selected_items.clear()
# #                             if hasattr(self.state, 'refresh_callback'):
# #                                 self.state.refresh_callback()

# #                         ui.button(icon='close', on_click=close_panel)\
# #                             .props('flat round dense')

# #                 # Preset Selection Section
# #                 with ui.element('div').classes('w-full px-6 py-4 bg-gradient-to-r from-indigo-50 to-blue-50 border-b'):
# #                     ui.label('Configuration Presets (Auto-populates fields below)').classes('text-sm font-semibold text-indigo-700 mb-3')
                    
# #                     with ui.row().classes('gap-4 items-end'):
# #                         # Manufacturer/Model selection
# #                         model_select = ui.select(
# #                             get_manufacturers(),
# #                             label='Riser Model',
# #                             value=self.selected_model,
# #                             on_change=lambda e: self.on_model_change(e.value)
# #                         ).props('outlined dense').classes('w-48')
# #                         model_select.tooltip('Select manufacturer model')
                        
# #                         # Pipe type selection
# #                         pipe_type_select = ui.select(
# #                             get_pipe_types(),
# #                             label='Pipe Type',
# #                             value=self.selected_pipe_type,
# #                             on_change=lambda e: self.on_pipe_type_change(e.value)
# #                         ).props('outlined dense').classes('w-48')
                        
# #                         # Joint type container (dynamically shown/hidden)
# #                         joint_container = ui.element('div').classes('w-32')
                        
# #                         # Status indicator
# #                         status_label = ui.label('').classes('text-sm text-gray-600 italic')
                        
# #                         # Store references
# #                         self.model_select = model_select
# #                         self.pipe_type_select = pipe_type_select
# #                         self.joint_container = joint_container
# #                         self.status_label = status_label
                        
# #                         # Setup joint type selector
# #                         self.setup_joint_selector()

# #                 # Main content area with tabs
# #                 with ui.element('div').classes('w-full'):
# #                     tabs = ui.tabs().classes('w-full')
# #                     with tabs:
# #                         geometry_tab = ui.tab('Geometry', icon='straighten')
# #                         loads_tab = ui.tab('Loads', icon='fitness_center')
# #                         analysis_tab = ui.tab('Analysis', icon='analytics')
                    
# #                     with ui.tab_panels(tabs, value=geometry_tab).classes('w-full'):
# #                         # Geometry Tab
# #                         with ui.tab_panel(geometry_tab):
# #                             with ui.element('div').classes('p-6'):
# #                                 with ui.row().classes('gap-6'):
# #                                     # Pipe Dimensions
# #                                     with ui.card().classes('p-4 flex-1'):
# #                                         ui.label('Pipe Dimensions').classes('font-medium text-gray-700 mb-3')
# #                                         with ui.column().classes('gap-3'):
# #                                             # Pipe type for calc engine
# #                                             self.inputs['pipe_type'] = sel(
# #                                                 'pipe_type',
# #                                                 ['Main Pipe', 'Auxiliary Line'],
# #                                                 'Pipe Type Category'
# #                                             )
# #                                             num('external_diameter_in', 'External Diameter', 'in', step=0.125, min_val=0)
# #                                             num('internal_diameter_in', 'Internal Diameter', 'in', step=0.125, min_val=0)
# #                                             num('nominal_wall_in', 'Nominal Wall', 'in', step=0.0625, min_val=0)
                                    
# #                                     # Corrosion Parameters
# #                                     with ui.card().classes('p-4 flex-1'):
# #                                         ui.label('Corrosion Parameters').classes('font-medium text-gray-700 mb-3')
# #                                         with ui.column().classes('gap-3'):
# #                                             num('corrosion_rate_lml_mm_per_yr', 'Corrosion Rate (LML)', 'mm/yr', step=0.001, min_val=0)
# #                                             num('years_service', 'Years in Service', 'years', step=0.5, min_val=0)
# #                                             num('s_mm', 'Axial Spacing (s)', 'mm', step=0.5, min_val=0)
# #                                             num('start_column', 'Start Column', '-', step=1, min_val=1)
                        
# #                         # Loads Tab
# #                         with ui.tab_panel(loads_tab):
# #                             with ui.element('div').classes('p-6'):
# #                                 # Collapse Location
# #                                 with ui.card().classes('mb-4 p-4'):
# #                                     ui.label('Collapse Location Loads').classes('font-medium text-gray-700 mb-3')
# #                                     with ui.row().classes('gap-4'):
# #                                         num('axial_tension_kips', 'Axial Tension', 'kips', step=10, min_val=0)
# #                                         num('bending_my_ft_kips', 'Bending Moment M(y)', 'ft-kips', step=10, min_val=0)
                                
# #                                 # Von Mises Table
# #                                 with ui.row().classes('gap-4'):
# #                                     # Top Location
# #                                     with ui.card().classes('flex-1 p-4'):
# #                                         ui.label('Top Location (Von Mises)').classes('font-medium text-gray-700 mb-3')
# #                                         with ui.column().classes('gap-3'):
# #                                             num('von_mises_top_tension_kips', 'Tension', 'kips', step=10, min_val=0)
# #                                             num('von_mises_top_bending_ft_kips', 'Bending', 'ft-kips', step=10, min_val=0)
# #                                             num('top_internal_pressure_psi', 'Internal Pressure', 'psi', step=50, min_val=0)
                                    
# #                                     # Bottom Location
# #                                     with ui.card().classes('flex-1 p-4'):
# #                                         ui.label('Bottom Location (Von Mises)').classes('font-medium text-gray-700 mb-3')
# #                                         with ui.column().classes('gap-3'):
# #                                             num('von_mises_bottom_tension_kips', 'Tension', 'kips', step=10, min_val=0)
# #                                             num('von_mises_bottom_bending_ft_kips', 'Bending', 'ft-kips', step=10, min_val=0)
# #                                             num('von_mises_bottom_pressure_psi', 'Internal Pressure', 'psi', step=50, min_val=0)
                        
# #                         # Analysis Tab
# #                         with ui.tab_panel(analysis_tab):
# #                             with ui.element('div').classes('p-6'):
# #                                 with ui.row().classes('gap-6'):
# #                                     # Analysis Mode
# #                                     with ui.card().classes('p-4 flex-1 max-w-sm'):
# #                                         ui.label('Analysis Mode').classes('font-medium text-gray-700 mb-3')
# #                                         sel('mode', ['Global', 'Local'], 'Analysis Mode', value='Global')
# #                                         ui.label('Mode affects window processing').classes('text-xs text-gray-500 mt-1')
                                    
# #                                     # Analysis Selection
# #                                     with ui.card().classes('p-4 flex-1 max-w-sm'):
# #                                         ui.label('Run Analyses').classes('font-medium text-gray-700 mb-3')
# #                                         with ui.column().classes('gap-2'):
# #                                             self.inputs['run_burst'] = ui.checkbox('Burst Analysis', value=True)
# #                                             self.inputs['run_collapse'] = ui.checkbox('Collapse Analysis', value=True)
# #                                             self.inputs['run_cf_bottom'] = ui.checkbox('CF Bottom Analysis', value=True)
# #                                             self.inputs['run_cf_top'] = ui.checkbox('CF Top Analysis', value=True)
# #                                             ui.separator().classes('my-1')
# #                                             self.inputs['run_cf_sensitivity'] = ui.checkbox('Run Sensitivity Analysis', value=False)\
# #                                                 .classes('text-orange-600')

# #                 # Footer
# #                 with ui.element('div').classes('w-full px-6 py-4 border-t bg-gray-50'):
# #                     with ui.row().classes('w-full items-center justify-between'):
# #                         with ui.row().classes('gap-2 items-center'):
# #                             ui.icon('info').classes('text-gray-500')
# #                             ui.label('Changes will mark files as pending for reprocessing')\
# #                                 .classes('text-sm text-gray-600')
                        
# #                         with ui.row().classes('gap-2'):
# #                             ui.button('Reset to Default', 
# #                                      on_click=self.reset_fields).props('flat')
# #                             ui.button('Cancel', on_click=close_panel).props('flat')
# #                             ui.button(
# #                                 'Apply to Selected Files', 
# #                                 icon='save',
# #                                 on_click=self.apply_changes
# #                             ).props('unelevated').classes('bg-indigo-600')

# #     def setup_joint_selector(self):
# #         """Setup the joint type selector, only visible for Main Tube."""
# #         self.joint_container.clear()
        
# #         # Check if current pipe type requires joint selection
# #         if self.selected_pipe_type and requires_joint_selection(self.selected_pipe_type):
# #             with self.joint_container:
# #                 self.joint_select = ui.select(
# #                     get_joint_types(),
# #                     label='Joint Type',
# #                     value=self.selected_joint_type,
# #                     on_change=lambda e: self.on_joint_type_change(e.value)
# #                 ).props('outlined dense').classes('w-full')
# #         else:
# #             self.joint_select = None

# #     def on_model_change(self, model):
# #         """Handle manufacturer model selection - auto-populate if possible."""
# #         self.selected_model = model
        
# #         # Check if this manufacturer has presets
# #         if not has_presets(model):
# #             self.status_label.set_text(f'{model} presets not configured yet')
# #             return
        
# #         # Update available pipe types for this manufacturer
# #         available_types = get_pipe_types(model)
# #         if available_types:
# #             self.pipe_type_select.set_options(available_types)
# #             # If current selection is valid, keep it, otherwise select first
# #             if self.selected_pipe_type not in available_types:
# #                 self.selected_pipe_type = available_types[0] if available_types else None
# #                 self.pipe_type_select.set_value(self.selected_pipe_type)
        
# #         # Auto-populate if we have all needed info
# #         self.auto_populate_fields()

# #     def on_pipe_type_change(self, pipe_type):
# #         """Handle pipe type selection change - auto-populate immediately."""
# #         self.selected_pipe_type = pipe_type
# #         self.setup_joint_selector()
# #         self.auto_populate_fields()

# #     def on_joint_type_change(self, joint_type):
# #         """Handle joint type selection - auto-populate immediately."""
# #         self.selected_joint_type = joint_type
# #         self.auto_populate_fields()

# #     def auto_populate_fields(self):
# #         """Automatically populate fields based on current selections."""
# #         if not self.selected_model or not self.selected_pipe_type:
# #             return
        
# #         # Get joint type if needed
# #         joint_type = self.selected_joint_type if requires_joint_selection(self.selected_pipe_type) else None
        
# #         # Get preset values
# #         preset_values = get_preset(self.selected_model, self.selected_pipe_type, joint_type)
        
# #         if not preset_values:
# #             self.status_label.set_text(f'No preset for {self.selected_model} - {self.selected_pipe_type}')
# #             return
        
# #         # Store the actual pipe configuration for display
# #         preset_values['pipe_configuration'] = self.selected_pipe_type  # Store actual type
# #         if joint_type:
# #             preset_values['joint_type'] = joint_type
        
# #         # Map pipe configuration to calc engine pipe_type field
# #         if self.selected_pipe_type == 'Main Tube':
# #             preset_values['pipe_type'] = 'Main Pipe'
# #         else:
# #             preset_values['pipe_type'] = 'Auxiliary Line'
        
# #         # Apply values to all input fields
# #         applied_count = 0
# #         for key, value in preset_values.items():
# #             if key in self.inputs:
# #                 widget = self.inputs[key]
# #                 if hasattr(widget, 'set_value'):
# #                     widget.set_value(value)
# #                 elif hasattr(widget, 'value'):
# #                     widget.value = value
# #                 applied_count += 1
        
# #         # Update status
# #         config_desc = f"{self.selected_model} - {self.selected_pipe_type}"
# #         if joint_type:
# #             config_desc += f" ({joint_type})"
# #         self.status_label.set_text(f'OK Loaded: {config_desc}')
        
# #         # Flash effect on fields to show they've been updated
# #         ui.run_javascript('''
# #             document.querySelectorAll('.q-field--outlined').forEach(el => {
# #                 el.style.transition = 'background-color 0.3s';
# #                 el.style.backgroundColor = '#e0f2fe';
# #                 setTimeout(() => {
# #                     el.style.backgroundColor = '';
# #                 }, 500);
# #             });
# #         ''')

# #     def reset_fields(self):
# #         """Reset all fields to empty/default values."""
# #         for key, widget in self.inputs.items():
# #             if hasattr(widget, 'set_value'):
# #                 widget.set_value(None)
# #             elif hasattr(widget, 'value'):
# #                 if isinstance(widget.value, bool):
# #                     widget.value = True if 'run_' in key and 'sensitivity' not in key else False
# #                 else:
# #                     widget.value = None
        
# #         self.status_label.set_text('Fields reset')

# #     def apply_changes(self):
# #         """Apply bulk changes to selected items."""
# #         updates = {}
        
# #         # Collect all changed values
# #         for key, widget in self.inputs.items():
# #             if hasattr(widget, 'value') and widget.value is not None and widget.value != '':
# #                 updates[key] = widget.value
        
# #         if not updates:
# #             ui.notify('No changes to apply', type='warning')
# #             return
        
# #         # Add metadata for tracking
# #         if self.selected_model:
# #             updates['riser_model'] = self.selected_model
            
# #         if self.selected_pipe_type:
# #             # Store actual pipe configuration for display
# #             updates['pipe_configuration'] = self.selected_pipe_type
            
# #             # Also store joint type if applicable
# #             if self.selected_joint_type and self.selected_pipe_type == 'Main Tube':
# #                 updates['joint_type'] = self.selected_joint_type
            
# #             # Build configuration description
# #             updates['configuration'] = f"{self.selected_model or 'Custom'} - {self.selected_pipe_type}"
# #             if self.selected_joint_type and self.selected_pipe_type == 'Main Tube':
# #                 updates['configuration'] += f" ({self.selected_joint_type})"
        
# #         batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
# #         modified_count = 0
        
# #         for item_id in self.state.selected_items:
# #             item = next((i for i in batch['items'] if i['id'] == item_id), None)
# #             if item:
# #                 preset_name = item.get('preset_name', 'default')
# #                 current_preset = self.ctx.batch_service.get_preset(self.state.batch_id, preset_name) or {}
                
# #                 # Check if values actually changed
# #                 has_changes = any(
# #                     current_preset.get(k) != v 
# #                     for k, v in updates.items()
# #                 )
                
# #                 if has_changes:
# #                     # Merge with existing preset
# #                     new_preset = {**current_preset, **updates}
                    
# #                     # Save as unique preset
# #                     custom_preset_name = f"custom_{item_id[:8]}"
# #                     self.ctx.batch_service.save_preset(self.state.batch_id, custom_preset_name, new_preset)
# #                     self.ctx.batch_service.update_item_preset(self.state.batch_id, item_id, custom_preset_name)
                    
# #                     # Reset status to pending
# #                     if item['status'] in ['complete', 'error']:
# #                         self.ctx.batch_service.update_item_status(self.state.batch_id, item_id, 'pending')
                    
# #                     modified_count += 1
        
# #         if modified_count > 0:
# #             ui.notify(f'Updated {modified_count} files - marked for reprocessing', type='positive')
# #         else:
# #             ui.notify('No changes were needed', type='info')
        
# #         # Clear selection and refresh
# #         self.state.selected_items.clear()
        
# #         if hasattr(self.state, 'refresh_callback'):
# #             self.state.refresh_callback()










# # # app/screens/batch/components/bulk_edit.py
# # from nicegui import ui

# # class BulkEditPanel:
# #     """Bulk edit panel with ONLY the required fields."""
    
# #     def __init__(self, ctx, state, container):
# #         self.ctx = ctx
# #         self.state = state
# #         self.container = container
# #         self.inputs = {}

# #     def refresh(self):
# #         """Refresh bulk edit panel with properly sized header and footer."""
# #         self.container.clear()
# #         if not self.state.selected_items:
# #             return

# #         def num(key, label, suffix=None):
# #             c = ui.number(label, suffix=suffix).props('outlined dense').classes('w-full')
# #             self.inputs[key] = c
# #             return c

# #         def sel(key, options, label, value=None):
# #             c = ui.select(options, label=label, value=value).props('outlined dense').classes('w-full')
# #             self.inputs[key] = c
# #             return c

# #         with self.container:
# #             # Main background card with full width
# #             with ui.card().classes('w-full animate-in fade-in duration-300'):
# #                 # Header - full width within card
# #                 with ui.element('div').classes('w-full p-4 bg-blue-50 border-b-2 border-blue-200'):
# #                     with ui.row().classes('w-full items-center justify-between'):
# #                         ui.label(f'Bulk Edit - {len(self.state.selected_items)} files selected')\
# #                             .classes('text-lg font-semibold')
                        
# #                         def close_panel():
# #                             self.state.selected_items.clear()
# #                             if hasattr(self.state, 'refresh_callback'):
# #                                 self.state.refresh_callback()

# #                         # ui.button(icon='close', on_click=lambda: self.state.selected_items.clear())\
# #                         #     .props('flat round dense')
# #                         ui.button(icon='close', on_click=close_panel)\
# #                             .props('flat round dense')

# #                 # Body with centered cards
# #                 with ui.element('div').classes('w-full p-6'):
# #                     with ui.element('div').classes('flex justify-center w-full'):
# #                         with ui.row().classes('gap-6'):
# #                             # Pipe Dimensions
# #                             with ui.card().classes('p-4 w-64 h-[420px]'):
# #                                 with ui.row().classes('items-center gap-2 mb-3'):
# #                                     ui.icon('straighten').classes('text-gray-600')
# #                                     ui.label('Pipe Dimensions').classes('font-medium')
# #                                 with ui.column().classes('gap-3'):
# #                                     sel('pipe_type', ['Main Pipe', 'Auxiliary Line'], 'Pipe Type')
# #                                     num('external_diameter_in', 'External Diameter', 'in')
# #                                     num('internal_diameter_in', 'Internal Diameter', 'in')
# #                                     num('nominal_wall_in', 'Wall Thickness', 'in')

# #                             # Corrosion Parameters
# #                             with ui.card().classes('p-4 w-64 h-[420px]'):
# #                                 with ui.row().classes('items-center gap-2 mb-3'):
# #                                     ui.icon('water_damage').classes('text-gray-600')
# #                                     ui.label('Corrosion Parameters').classes('font-medium')
# #                                 with ui.column().classes('gap-3'):
# #                                     num('corrosion_rate_lml_mm_per_yr', 'Corrosion Rate', 'mm/yr')
# #                                     num('years_service', 'Years in Service', 'years')
# #                                     num('s_mm', 'Axial Spacing (S)', 'mm')

# #                             # Analysis Settings
# #                             with ui.card().classes('p-4 w-64 h-[420px]'):
# #                                 with ui.row().classes('items-center gap-2 mb-3'):
# #                                     ui.icon('settings').classes('text-gray-600')
# #                                     ui.label('Analysis Settings').classes('font-medium')
# #                                 with ui.column().classes('gap-3'):
# #                                     sel('mode', ['Global', 'Local'], 'Analysis Mode', value='Global')
# #                                     ui.separator().classes('my-1')
# #                                     ui.label('Run Analyses').classes('text-sm text-gray-600')
# #                                     with ui.column().classes('gap-1'):
# #                                         self.inputs['run_burst'] = ui.checkbox('Burst', value=True).classes('text-sm')
# #                                         self.inputs['run_collapse'] = ui.checkbox('Collapse', value=True).classes('text-sm')
# #                                         self.inputs['run_cf_bottom'] = ui.checkbox('CF Bottom', value=True).classes('text-sm')
# #                                         self.inputs['run_cf_top'] = ui.checkbox('CF Top', value=True).classes('text-sm')
# #                                         ui.element('div').classes('h-2')
# #                                         self.inputs['run_cf_sensitivity'] = ui.checkbox('Sensitivity Analysis', value=False).classes('text-sm')

# #                 # Footer - full width within card
# #                 with ui.element('div').classes('w-full px-6 py-4 border-t bg-gray-50'):
# #                     with ui.row().classes('w-full items-center justify-between'):
# #                         ui.label('Changes will mark files as pending for reprocessing')\
# #                             .classes('text-sm text-gray-600 italic')
# #                         with ui.row().classes('gap-2'):
# #                             # ui.button('Clear Selection', on_click=lambda: self.state.selected_items.clear())\
# #                             #     .props('flat')
# #                             ui.button('Clear Selection', on_click=close_panel)\
# #                                 .props('flat')
# #                             ui.button('Apply to Selected', icon='save', on_click=self.apply_changes)\
# #                                 .props('unelevated').classes('bg-indigo-600')

# #     def apply_changes(self):
# #         """Apply bulk changes and reset status for rerun."""
# #         updates = {}
# #         for key, widget in self.inputs.items():
# #             if hasattr(widget, 'value') and widget.value is not None and widget.value != '':
# #                 updates[key] = widget.value
        
# #         if not updates:
# #             ui.notify('No changes to apply', type='warning')
# #             return
        
# #         batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
        
# #         for item_id in self.state.selected_items:
# #             item = next((i for i in batch['items'] if i['id'] == item_id), None)
# #             if item:
# #                 preset_name = item.get('preset_name', 'default')
# #                 current_preset = self.ctx.batch_service.get_preset(self.state.batch_id, preset_name) or {}
                
# #                 # Check if values actually changed
# #                 has_changes = any(
# #                     current_preset.get(k) != v 
# #                     for k, v in updates.items()
# #                 )
                
# #                 if has_changes:
# #                     # Merge updates
# #                     new_preset = {**current_preset, **updates}
                    
# #                     # Create unique preset for this item
# #                     custom_preset_name = f"custom_{item_id[:8]}"
# #                     self.ctx.batch_service.save_preset(self.state.batch_id, custom_preset_name, new_preset)
# #                     self.ctx.batch_service.update_item_preset(self.state.batch_id, item_id, custom_preset_name)
                    
# #                     # Reset status to pending if it was complete
# #                     if item['status'] == 'complete':
# #                         self.ctx.batch_service.update_item_status(self.state.batch_id, item_id, 'pending')
        
# #         ui.notify(f'Updated {len(self.state.selected_items)} files - marked for rerun')
        
# #         # Clear selection BEFORE refresh
# #         self.state.selected_items.clear()
        
# #         # TRIGGER REFRESH - this is the key part
# #         if hasattr(self.state, 'refresh_callback'):
# #             self.state.refresh_callback()




















#  # def refresh(self):
#     #     """Refresh bulk edit panel."""
#     #     self.container.clear()
        
#     #     if not self.state.selected_items:
#     #         return
        
#     #     with self.container:
#     #         with ui.element('div').classes('p-4 bg-blue-50 border-2 border-blue-300 rounded'):
#     #             ui.label(f'Bulk Edit - {len(self.state.selected_items)} files selected').classes('font-bold mb-3')
                
#     #             with ui.row().classes('gap-4 flex-wrap'):
#     #                 # Pipe dimensions
#     #                 with ui.column().classes('gap-2'):
#     #                     ui.label('Pipe Dimensions').classes('text-sm font-medium text-gray-700')
#     #                     self.inputs['pipe_type'] = ui.select(
#     #                         ['Main Pipe', 'Auxiliary Line'],
#     #                         label='Pipe Type'
#     #                     ).props('dense outlined')
#     #                     self.inputs['external_diameter_in'] = ui.number('External Diameter (in)').props('dense outlined')
#     #                     self.inputs['internal_diameter_in'] = ui.number('Internal Diameter (in)').props('dense outlined')
#     #                     self.inputs['nominal_wall_in'] = ui.number('Nominal Wall Thickness (in)').props('dense outlined')
                    
#     #                 # Corrosion parameters
#     #                 with ui.column().classes('gap-2'):
#     #                     ui.label('Corrosion Parameters').classes('text-sm font-medium text-gray-700')
#     #                     self.inputs['corrosion_rate_lml_mm_per_yr'] = ui.number('Corrosion Rate (mm/ per year)').props('dense outlined')
#     #                     self.inputs['years_service'] = ui.number('Years in Service').props('dense outlined')
#     #                     self.inputs['s_mm'] = ui.number('Axial Spacing S (mm)').props('dense outlined')
                    
#     #                 # Analysis settings
#     #                 with ui.column().classes('gap-2'):
#     #                     ui.label('Analysis Settings').classes('text-sm font-medium text-gray-700')
#     #                     self.inputs['mode'] = ui.select(
#     #                         ['Global', 'Local'],
#     #                         label='Analysis Mode',
#     #                         value='Global'
#     #                     ).props('dense outlined')
                        
#     #                     ui.label('Analyses to Run:').classes('text-xs mt-2')
#     #                     self.inputs['run_burst'] = ui.checkbox('Burst Analysis', value=True)
#     #                     self.inputs['run_collapse'] = ui.checkbox('Collapse Analysis', value=True)
#     #                     self.inputs['run_cf_bottom'] = ui.checkbox('CF Bottom', value=True)
#     #                     self.inputs['run_cf_top'] = ui.checkbox('CF Top', value=True)
#     #                     self.inputs['run_cf_sensitivity'] = ui.checkbox('Sensitivity Analysis', value=False)
                
#     #             with ui.row().classes('gap-2 mt-4'):
#     #                 ui.button('Apply Changes', icon='save', on_click=self.apply_changes).props('unelevated').classes('bg-indigo-600')
#     #                 # ui.button('Clear Selection', on_click=self.clear_selection).props('flat')
#     #                 ui.button('Clear Selection', on_click=lambda: self.state.selected_items.clear()).props('flat')

#     # def refresh(self):
#     #     """Refresh bulk edit panel with fixed positioning."""
#     #     self.container.clear()
        
#     #     if not self.state.selected_items:
#     #         return
        
#     #     with self.container:
#     #         with ui.card().classes('w-full relative'):
#     #             # Header with close button in actual corner
#     #             with ui.element('div').classes('p-4 border-b'):
#     #                 ui.label(f'Bulk Edit - {len(self.state.selected_items)} files selected').classes('text-lg')
#     #                 # Close button absolutely positioned in corner
#     #                 ui.button(icon='close', on_click=lambda: self.state.selected_items.clear()).props('flat round dense').classes('absolute top-2 right-2')
                
#     #             # Main content - properly centered cards
#     #             with ui.element('div').classes('p-6'):
#     #                 with ui.element('div').classes('flex justify-center w-full'):
#     #                     with ui.row().classes('gap-6'):
                            
#     #                         # Pipe Dimensions Card
#     #                         with ui.card().classes('p-4 w-72'):
#     #                             with ui.row().classes('items-center gap-2 mb-3'):
#     #                                 ui.icon('straighten').classes('text-gray-600')
#     #                                 ui.label('Pipe Dimensions').classes('font-medium')
                                
#     #                             with ui.column().classes('gap-3'):
#     #                                 self.inputs['pipe_type'] = ui.select(
#     #                                     ['Main Pipe', 'Auxiliary Line'],
#     #                                     label='Pipe Type'
#     #                                 ).props('outlined dense').classes('w-full')
                                    
#     #                                 self.inputs['external_diameter_in'] = ui.number(
#     #                                     'External Diameter',
#     #                                     suffix='in'
#     #                                 ).props('outlined dense').classes('w-full')
                                    
#     #                                 self.inputs['internal_diameter_in'] = ui.number(
#     #                                     'Internal Diameter',
#     #                                     suffix='in'
#     #                                 ).props('outlined dense').classes('w-full')
                                    
#     #                                 self.inputs['nominal_wall_in'] = ui.number(
#     #                                     'Wall Thickness',
#     #                                     suffix='in'
#     #                                 ).props('outlined dense').classes('w-full')
                            
#     #                         # Corrosion Parameters Card
#     #                         with ui.card().classes('p-4 w-72'):
#     #                             with ui.row().classes('items-center gap-2 mb-3'):
#     #                                 ui.icon('water_damage').classes('text-gray-600')
#     #                                 ui.label('Corrosion Parameters').classes('font-medium')
                                
#     #                             with ui.column().classes('gap-3'):
#     #                                 self.inputs['corrosion_rate_lml_mm_per_yr'] = ui.number(
#     #                                     'Corrosion Rate',
#     #                                     suffix='mm/yr'
#     #                                 ).props('outlined dense').classes('w-full')
                                    
#     #                                 self.inputs['years_service'] = ui.number(
#     #                                     'Years in Service',
#     #                                     suffix='years'
#     #                                 ).props('outlined dense').classes('w-full')
                                    
#     #                                 self.inputs['s_mm'] = ui.number(
#     #                                     'Axial Spacing (S)',
#     #                                     suffix='mm'
#     #                                 ).props('outlined dense').classes('w-full')
                            
#     #                         # Analysis Settings Card
#     #                         with ui.card().classes('p-4 w-72'):
#     #                             with ui.row().classes('items-center gap-2 mb-3'):
#     #                                 ui.icon('settings').classes('text-gray-600')
#     #                                 ui.label('Analysis Settings').classes('font-medium')
                                
#     #                             with ui.column().classes('gap-2'):
#     #                                 self.inputs['mode'] = ui.select(
#     #                                     ['Global', 'Local'],
#     #                                     label='Analysis Mode',
#     #                                     value='Global'
#     #                                 ).props('outlined dense').classes('w-full')
                                    
#     #                                 ui.label('Run Analyses:').classes('text-sm mt-1 mb-1')
#     #                                 # Tighter spacing for checkboxes
#     #                                 with ui.column().classes('gap-0.5'):
#     #                                     self.inputs['run_burst'] = ui.checkbox('Burst', value=True).classes('text-sm')
#     #                                     self.inputs['run_collapse'] = ui.checkbox('Collapse', value=True).classes('text-sm')
#     #                                     self.inputs['run_cf_bottom'] = ui.checkbox('CF Bottom', value=True).classes('text-sm')
#     #                                     self.inputs['run_cf_top'] = ui.checkbox('CF Top', value=True).classes('text-sm')
#     #                                     ui.element('div').classes('h-2')  # Small spacer
#     #                                     self.inputs['run_cf_sensitivity'] = ui.checkbox('Sensitivity Analysis', value=False).classes('text-sm')
                    
#     #                 # Action buttons
#     #                 with ui.row().classes('justify-between items-center mt-4'):
#     #                     ui.label('Changes will mark files as pending for reprocessing').classes('text-sm text-gray-500 italic')
#     #                     with ui.row().classes('gap-2'):
#     #                         ui.button('Clear Selection', on_click=lambda: self.state.selected_items.clear()).props('flat')
#     #                         ui.button('Apply to Selected', icon='save', on_click=self.apply_changes).props('unelevated').classes('bg-indigo-600')

#     # def refresh(self):
#     #     """Refresh bulk edit panel with centered, aligned layout."""
#     #     self.container.clear()
#     #     if not self.state.selected_items:
#     #         return

#     #     def num(key, label, suffix=None):
#     #         c = ui.number(label, suffix=suffix).props('outlined dense').classes('w-full')
#     #         self.inputs[key] = c
#     #         return c

#     #     def sel(key, options, label, value=None):
#     #         c = ui.select(options, label=label, value=value).props('outlined dense').classes('w-full')
#     #         self.inputs[key] = c
#     #         return c

#     #     with self.container:
            
#     #             # HEADER - aligned paddings with table
#     #             with ui.element('div').classes('p-4 bg-blue-50 border-2 border-blue-300 rounded'):
#     #                 ui.label(f'Bulk Edit - {len(self.state.selected_items)} files selected')\
#     #                 .classes('text-lg font-semibold')
#     #                 ui.button(icon='close', on_click=lambda: self.state.selected_items.clear())\
#     #                 .props('flat round dense').classes('hover:bg-gray-100')

#     #             # BODY - 12-col grid => no extra right gap; stretch cards equally
#     #             with ui.element('div').classes('px-6 py-6'):
#     #                 with ui.element('div').classes(
#     #                     'grid grid-cols-12 gap-6 items-stretch'
#     #                 ):
#     #                     # Pipe Dimensions
#     #                     with ui.card().classes('col-span-12 md:col-span-4 p-4 rounded-xl border h-full'):
#     #                         with ui.row().classes('items-center gap-2 mb-2'):
#     #                             ui.icon('straighten').classes('text-gray-600')
#     #                             ui.label('Pipe Dimensions').classes('font-medium')
#     #                         with ui.column().classes('gap-3'):
#     #                             sel('pipe_type', ['Main Pipe', 'Auxiliary Line'], 'Pipe Type')
#     #                             num('external_diameter_in', 'External Diameter', 'in')
#     #                             num('internal_diameter_in', 'Internal Diameter', 'in')
#     #                             num('nominal_wall_in', 'Wall Thickness', 'in')

#     #                     # Corrosion Parameters
#     #                     with ui.card().classes('col-span-12 md:col-span-4 p-4 rounded-xl border h-full'):
#     #                         with ui.row().classes('items-center gap-2 mb-2'):
#     #                             ui.icon('water_damage').classes('text-gray-600')
#     #                             ui.label('Corrosion Parameters').classes('font-medium')
#     #                         with ui.column().classes('gap-3'):
#     #                             num('corrosion_rate_lml_mm_per_yr', 'Corrosion Rate', 'mm/yr')
#     #                             num('years_service', 'Years in Service', 'years')
#     #                             num('s_mm', 'Axial Spacing (S)', 'mm')

#     #                     # Analysis Settings
#     #                     with ui.card().classes('col-span-12 md:col-span-4 p-4 rounded-xl border h-full'):
#     #                         with ui.row().classes('items-center gap-2 mb-2'):
#     #                             ui.icon('settings').classes('text-gray-600')
#     #                             ui.label('Analysis Settings').classes('font-medium')
#     #                         with ui.column().classes('gap-3'):
#     #                             sel('mode', ['Global', 'Local'], 'Analysis Mode', value='Global')
#     #                             ui.separator().classes('my-1')
#     #                             ui.label('Run Analyses').classes('text-sm text-gray-600')
#     #                             with ui.column().classes('gap-1'):
#     #                                 self.inputs['run_burst'] = ui.checkbox('Burst', value=True).classes('text-sm')
#     #                                 self.inputs['run_collapse'] = ui.checkbox('Collapse', value=True).classes('text-sm')
#     #                                 self.inputs['run_cf_bottom'] = ui.checkbox('CF Bottom', value=True).classes('text-sm')
#     #                                 self.inputs['run_cf_top'] = ui.checkbox('CF Top', value=True).classes('text-sm')
#     #                                 ui.element('div').classes('h-2')
#     #                                 self.inputs['run_cf_sensitivity'] = ui.checkbox('Sensitivity Analysis', value=False).classes('text-sm')

#     #             # FOOTER - same horizontal padding as header/body
#     #             with ui.element('div').classes(
#     #                 'flex flex-col md:flex-row md:items-center md:justify-between '
#     #                 'gap-3 px-6 py-4 border-t bg-gray-50 rounded-b-2xl'
#     #             ):
#     #                 ui.label('Changes will mark files as pending for reprocessing')\
#     #                 .classes('text-sm text-gray-600 italic')
#     #                 with ui.row().classes('gap-2'):
#     #                     ui.button('Clear Selection', on_click=lambda: self.state.selected_items.clear())\
#     #                     .props('flat').classes('text-gray-700')
#     #                     ui.button('Apply to Selected', icon='save', on_click=self.apply_changes)\
#     #                     .props('unelevated').classes('bg-indigo-600 text-white')



# # # app/screens/batch/components/bulk_edit.py
# # from nicegui import ui
# # from app.presets.riser_presets import (
# #     get_manufacturers,
# #     get_preset, 
# #     get_pipe_types, 
# #     requires_joint_selection,
# #     get_joint_types,
# #     has_presets
# # )

# # class BulkEditPanel:
# #     """Bulk edit panel with auto-populating manufacturer-specific presets."""
    
# #     def __init__(self, ctx, state, container):
# #         self.ctx = ctx
# #         self.state = state
# #         self.container = container
# #         self.inputs = {}
# #         self.selected_model = None
# #         self.selected_pipe_type = None
# #         self.selected_joint_type = 'Slick'  # Default

# #     def refresh(self):
# #         """Refresh bulk edit panel with auto-populating presets."""
# #         self.container.clear()
# #         if not self.state.selected_items:
# #             # Reset selections when panel is closed
# #             self.selected_model = None
# #             self.selected_pipe_type = None
# #             self.selected_joint_type = 'Slick'
# #             return
        
# #         # Reset selections when opening with new selection
# #         # This ensures dropdowns start fresh
# #         # self.selected_model = None
# #         # self.selected_pipe_type = None
# #         # self.selected_joint_type = 'Slick'

# #         def num(key, label, suffix=None, step=None, min_val=None):
# #             """Create number input that connects to calc engine."""
# #             c = ui.number(
# #                 label, 
# #                 suffix=suffix, 
# #                 step=step,
# #                 min=min_val
# #             ).props('outlined dense').classes('w-full')
# #             self.inputs[key] = c
# #             return c

# #         def sel(key, options, label, value=None):
# #             """Create select input that connects to calc engine."""
# #             c = ui.select(options, label=label, value=value).props('outlined dense').classes('w-full')
# #             self.inputs[key] = c
# #             return c

# #         with self.container:
# #             # Main card container
# #             with ui.card().classes('w-full animate-in fade-in duration-300'):
# #                 # Header
# #                 with ui.element('div').classes('w-full p-4 bg-blue-50 border-b-2 border-blue-200'):
# #                     with ui.row().classes('w-full items-center justify-between'):
# #                         ui.label(f'Bulk Edit - {len(self.state.selected_items)} files selected')\
# #                             .classes('text-lg font-semibold')
                        
# #                         def close_panel():
# #                             self.state.selected_items.clear()
# #                             if hasattr(self.state, 'refresh_callback'):
# #                                 self.state.refresh_callback()

# #                         ui.button(icon='close', on_click=close_panel)\
# #                             .props('flat round dense')

# #                 # Preset Selection Section
# #                 with ui.element('div').classes('w-full px-6 py-4 bg-gradient-to-r from-indigo-50 to-blue-50 border-b'):
# #                     ui.label('Configuration Presets (Auto-populates fields below)').classes('text-sm font-semibold text-indigo-700 mb-3')
                    
# #                     with ui.row().classes('gap-4 items-end'):
# #                         # Manufacturer/Model selection
# #                         model_select = ui.select(
# #                             get_manufacturers(),
# #                             label='Riser Model',
# #                             value=None,  # Start with no selection
# #                             clearable=True,  # Allow clearing the selection
# #                             on_change=lambda e: self.on_model_change(e.value)
# #                         ).props('outlined dense').classes('w-48')
# #                         model_select.tooltip('Select manufacturer model')
                        
# #                         # Pipe type selection
# #                         pipe_type_select = ui.select(
# #                             get_pipe_types(),
# #                             label='Pipe Type',
# #                             value=None,  # Start with no selection
# #                             clearable=True,  # Allow clearing the selection
# #                             on_change=lambda e: self.on_pipe_type_change(e.value)
# #                         ).props('outlined dense').classes('w-48')
                        
# #                         # Joint type container (dynamically shown/hidden)
# #                         joint_container = ui.element('div').classes('w-32')
                        
# #                         # Status indicator
# #                         status_label = ui.label('').classes('text-sm text-gray-600 italic')
                        
# #                         # Store references
# #                         self.model_select = model_select
# #                         self.pipe_type_select = pipe_type_select
# #                         self.joint_container = joint_container
# #                         self.status_label = status_label
                        
# #                         # Setup joint type selector
# #                         self.setup_joint_selector()

# #                 # Main content area with tabs
# #                 with ui.element('div').classes('w-full'):
# #                     tabs = ui.tabs().classes('w-full')
# #                     with tabs:
# #                         geometry_tab = ui.tab('Geometry', icon='straighten')
# #                         loads_tab = ui.tab('Loads', icon='fitness_center')
# #                         analysis_tab = ui.tab('Analysis', icon='analytics')
                    
# #                     with ui.tab_panels(tabs, value=geometry_tab).classes('w-full'):
# #                         # Geometry Tab
# #                         with ui.tab_panel(geometry_tab).classes('w-full'):
# #                             with ui.element('div').classes('w-full p-6'):
# #                                 with ui.element('div').classes('flex justify-center'):
# #                                     with ui.element('div').classes('flex gap-6'):
# #                                         # Pipe Dimensions
# #                                         with ui.card().classes('p-4 w-72 max-w-72'):  # Add max-w-72 to prevent expansion
# #                                             ui.label('Pipe Dimensions').classes('font-medium text-gray-700 mb-3')
# #                                             with ui.column().classes('gap-3 w-full'):  # Add w-full to column
# #                                                 self.inputs['pipe_type'] = sel(
# #                                                     'pipe_type',
# #                                                     ['Main Tube', 'Choke/Kill Line', 'Booster Line'],
# #                                                     'Pipe Type'
# #                                                 )
# #                                                 num('external_diameter_in', 'External Diameter', 'in', step=0.125, min_val=0)
# #                                                 num('internal_diameter_in', 'Internal Diameter', 'in', step=0.125, min_val=0)
# #                                                 num('nominal_wall_in', 'Nominal Wall', 'in', step=0.0625, min_val=0)
                                        
# #                                         # Corrosion Parameters
# #                                         with ui.card().classes('p-4 w-72 max-w-72'):  # Add max-w-72 to prevent expansion
# #                                             ui.label('Corrosion Parameters').classes('font-medium text-gray-700 mb-3')
# #                                             with ui.column().classes('gap-3 w-full'):  # Add w-full to column
# #                                                 num('corrosion_rate_lml_mm_per_yr', 'Corrosion Rate (LML)', 'mm/yr', step=0.001, min_val=0)
# #                                                 num('years_service', 'Years in Service', 'years', step=0.5, min_val=0)
# #                                                 num('s_mm', 'Axial Spacing (s)', 'mm', step=0.5, min_val=0)
# #                                                 num('start_column', 'Start Column', '-', step=1, min_val=1)
                        
# #                         # Loads Tab
# #                         with ui.tab_panel(loads_tab).classes('w-full'):
# #                             with ui.element('div').classes('w-full p-6'):
# #                                 with ui.element('div').classes('flex justify-center'):
# #                                     with ui.element('div').classes('flex gap-4'):
# #                                         # Collapse Location
# #                                         with ui.card().classes('p-4 w-70 max-w-70 h-64'):  # Add max-w-72
# #                                             ui.label('Collapse Location').classes('font-medium text-gray-700 mb-3')
# #                                             with ui.column().classes('gap-3 w-full'):  # Add w-full
# #                                                 num('axial_tension_kips', 'Axial Tension', 'kips', step=10, min_val=0)
# #                                                 num('bending_my_ft_kips', 'Bending M(y)', 'ft-kips', step=10, min_val=0)
# #                                                 num('collapse_pressure_psi', 'Collapse Pressure', 'psi', step=50, min_val=0)
                                        
# #                                         # Top Location
# #                                         with ui.card().classes('p-4 w-70 max-w-70 h-64'):  # Add max-w-72
# #                                             ui.label('Top Location (Von Mises)').classes('font-medium text-gray-700 mb-3')
# #                                             with ui.column().classes('gap-3 w-full'):  # Add w-full
# #                                                 num('von_mises_top_tension_kips', 'Tension', 'kips', step=10, min_val=0)
# #                                                 num('von_mises_top_bending_ft_kips', 'Bending', 'ft-kips', step=10, min_val=0)
# #                                                 num('top_internal_pressure_psi', 'Internal Pressure', 'psi', step=50, min_val=0)
                                        
# #                                         # Bottom Location
# #                                         with ui.card().classes('p-4 w-70 max-w-70 h-64'):  # Add max-w-72
# #                                             ui.label('Bottom Location (Von Mises)').classes('font-medium text-gray-700 mb-3')
# #                                             with ui.column().classes('gap-3 w-full'):  # Add w-full
# #                                                 num('von_mises_bottom_tension_kips', 'Tension', 'kips', step=10, min_val=0)
# #                                                 num('von_mises_bottom_bending_ft_kips', 'Bending', 'ft-kips', step=10, min_val=0)
# #                                                 num('von_mises_bottom_pressure_psi', 'Internal Pressure', 'psi', step=50, min_val=0)
                        
# #                         # Analysis Tab
# #                         with ui.tab_panel(analysis_tab).classes('w-full'):
# #                             with ui.element('div').classes('w-full p-6'):
# #                                 with ui.element('div').classes('flex justify-center'):
# #                                     with ui.element('div').classes('flex gap-6'):
# #                                         # Analysis Mode
# #                                         with ui.card().classes('p-4 w-72'):
# #                                             ui.label('Analysis Mode').classes('font-medium text-gray-700 mb-3')
# #                                             sel('mode', ['Global', 'Local'], 'Analysis Mode', value='Global')
# #                                             ui.label('Mode affects window processing').classes('text-xs text-gray-500 mt-1')
                                        
# #                                         # Analysis Selection
# #                                         with ui.card().classes('p-4 w-72'):
# #                                             ui.label('Run Analyses').classes('font-medium text-gray-700 mb-3')
# #                                             with ui.column().classes('gap-2'):
# #                                                 self.inputs['run_burst'] = ui.checkbox('Burst Analysis', value=True)
# #                                                 self.inputs['run_collapse'] = ui.checkbox('Collapse Analysis', value=True)
# #                                                 self.inputs['run_cf_bottom'] = ui.checkbox('CF Bottom Analysis', value=True)
# #                                                 self.inputs['run_cf_top'] = ui.checkbox('CF Top Analysis', value=True)
# #                                                 ui.separator().classes('my-1')
# #                                                 self.inputs['run_cf_sensitivity'] = ui.checkbox('Run Sensitivity Analysis', value=False)\
# #                                                     .classes('text-orange-600')

# #                 # Footer
# #                 with ui.element('div').classes('w-full px-6 py-4 border-t bg-gray-50'):
# #                     with ui.row().classes('w-full items-center justify-between'):
# #                         with ui.row().classes('gap-2 items-center'):
# #                             ui.icon('info').classes('text-gray-500')
# #                             ui.label('Changes will mark files as pending for reprocessing')\
# #                                 .classes('text-sm text-gray-600')
                        
# #                         with ui.row().classes('gap-2'):
# #                             ui.button('Reset to Default', 
# #                                      on_click=self.reset_fields).props('flat')
# #                             ui.button('Cancel', on_click=close_panel).props('flat')
# #                             ui.button(
# #                                 'Apply to Selected Files', 
# #                                 icon='save',
# #                                 on_click=self.apply_changes
# #                             ).props('unelevated').classes('bg-indigo-600')
                
# #                 for key, widget in self.inputs.items():
# #                     if hasattr(widget, 'on'):
# #                         widget.on('update:model-value', self.on_manual_field_change)

# #     def setup_joint_selector(self):
# #         """Setup the joint type selector, only visible for Main Tube."""
# #         self.joint_container.clear()
        
# #         # Check if current pipe type requires joint selection
# #         if self.selected_pipe_type and requires_joint_selection(self.selected_pipe_type):
# #             with self.joint_container:
# #                 self.joint_select = ui.select(
# #                     get_joint_types(),
# #                     label='Joint Type',
# #                     value=self.selected_joint_type,
# #                     on_change=lambda e: self.on_joint_type_change(e.value)
# #                 ).props('outlined dense').classes('w-full')
# #         else:
# #             self.joint_select = None

# #     def on_manual_field_change(self, e):
# #         """Mark configuration as custom when fields are manually edited."""
# #         # Only act if we're not currently auto-populating
# #         if not getattr(self, '_auto_populating', False):
# #             if self.selected_model and self.selected_pipe_type:
# #                 # Keep the preset selections visible but update status
# #                 config_desc = f"{self.selected_model} - {self.selected_pipe_type}"
# #                 if self.selected_joint_type and self.selected_pipe_type == 'Main Tube':
# #                     config_desc += f" ({self.selected_joint_type})"
                
# #                 self.status_label.set_text(f'! Modified: {config_desc} (Custom)')
                
# #     def on_model_change(self, model):
# #         """Handle manufacturer model selection - auto-populate if possible."""
# #         # Always update the selected model, even if it's the same
# #         self.selected_model = model
        
# #         # Check if this manufacturer has presets
# #         if not has_presets(model):
# #             self.status_label.set_text(f'{model} presets not configured yet')
# #             return
        
# #         # Update available pipe types for this manufacturer
# #         available_types = get_pipe_types(model)
# #         if available_types:
# #             self.pipe_type_select.set_options(available_types)
# #             # Reset pipe type selection to trigger fresh population
# #             # Don't keep old selection when changing models
# #             self.selected_pipe_type = None
# #             self.pipe_type_select.set_value(None)
        
# #         # Clear status since we're changing models
# #         self.status_label.set_text('')

# #     def on_pipe_type_change(self, pipe_type):
# #         """Handle pipe type selection change - auto-populate immediately."""
# #         self.selected_pipe_type = pipe_type
# #         self.setup_joint_selector()
# #         self.auto_populate_fields()

# #     def on_joint_type_change(self, joint_type):
# #         """Handle joint type selection - auto-populate immediately."""
# #         self.selected_joint_type = joint_type
# #         self.auto_populate_fields()

# #     # def auto_populate_fields(self):
# #     #     """Automatically populate fields based on current selections."""
# #     #     if not self.selected_model or not self.selected_pipe_type:
# #     #         return
        
# #     #     # Get joint type if needed
# #     #     joint_type = self.selected_joint_type if requires_joint_selection(self.selected_pipe_type) else None
        
# #     #     # Get preset values
# #     #     preset_values = get_preset(self.selected_model, self.selected_pipe_type, joint_type)
        
# #     #     if not preset_values:
# #     #         self.status_label.set_text(f'No preset for {self.selected_model} - {self.selected_pipe_type}')
# #     #         return
        
# #     #     # Store the pipe type directly - no more mapping needed
# #     #     preset_values['pipe_type'] = self.selected_pipe_type  
# #     #     if joint_type:
# #     #         preset_values['joint_type'] = joint_type
        
# #     #     # Apply values to all input fields
# #     #     applied_count = 0
# #     #     for key, value in preset_values.items():
# #     #         if key in self.inputs:
# #     #             widget = self.inputs[key]
# #     #             if hasattr(widget, 'set_value'):
# #     #                 widget.set_value(value)
# #     #             elif hasattr(widget, 'value'):
# #     #                 widget.value = value
# #     #             applied_count += 1
        
# #     #     # Update status
# #     #     config_desc = f"{self.selected_model} - {self.selected_pipe_type}"
# #     #     if joint_type:
# #     #         config_desc += f" ({joint_type})"
# #     #     self.status_label.set_text(f'OK Loaded: {config_desc}')
        
# #     #     # Flash effect on fields to show they've been updated
# #     #     ui.run_javascript('''
# #     #         document.querySelectorAll('.q-field--outlined').forEach(el => {
# #     #             el.style.transition = 'background-color 0.3s';
# #     #             el.style.backgroundColor = '#e0f2fe';
# #     #             setTimeout(() => {
# #     #                 el.style.backgroundColor = '';
# #     #             }, 500);
# #     #         });
# #     #     ''')

# #     def auto_populate_fields(self):
# #         """Automatically populate fields based on current selections."""
# #         if not self.selected_model or not self.selected_pipe_type:
# #             return
        
# #         # Get joint type if needed
# #         joint_type = self.selected_joint_type if requires_joint_selection(self.selected_pipe_type) else None
        
# #         # Get preset values
# #         preset_values = get_preset(self.selected_model, self.selected_pipe_type, joint_type)
        
# #         if not preset_values:
# #             self.status_label.set_text(f'No preset for {self.selected_model} - {self.selected_pipe_type}')
# #             return
        
# #         # Store the pipe type directly - no more mapping needed
# #         preset_values['pipe_type'] = self.selected_pipe_type  
# #         if joint_type:
# #             preset_values['joint_type'] = joint_type
        
# #         # Set flag to prevent change handlers from clearing preset
# #         self._auto_populating = True
        
# #         try:
# #             # Apply values to all input fields
# #             applied_count = 0
# #             for key, value in preset_values.items():
# #                 if key in self.inputs:
# #                     widget = self.inputs[key]
# #                     if hasattr(widget, 'set_value'):
# #                         widget.set_value(value)
# #                     elif hasattr(widget, 'value'):
# #                         widget.value = value
# #                     applied_count += 1
            
# #             # Update status
# #             config_desc = f"{self.selected_model} - {self.selected_pipe_type}"
# #             if joint_type:
# #                 config_desc += f" ({joint_type})"
# #             self.status_label.set_text(f'OK Loaded: {config_desc}')
            
# #             # Flash effect on fields to show they've been updated
# #             ui.run_javascript('''
# #                 document.querySelectorAll('.q-field--outlined').forEach(el => {
# #                     el.style.transition = 'background-color 0.3s';
# #                     el.style.backgroundColor = '#e0f2fe';
# #                     setTimeout(() => {
# #                         el.style.backgroundColor = '';
# #                     }, 500);
# #                 });
# #             ''')
# #         finally:
# #             self._auto_populating = False  # Always reset flag


# #     def reset_fields(self):
# #         """Reset all fields to empty/default values."""
# #         for key, widget in self.inputs.items():
# #             if hasattr(widget, 'set_value'):
# #                 widget.set_value(None)
# #             elif hasattr(widget, 'value'):
# #                 if isinstance(widget.value, bool):
# #                     widget.value = True if 'run_' in key and 'sensitivity' not in key else False
# #                 else:
# #                     widget.value = None
        
# #         self.status_label.set_text('Fields reset')

# #     def apply_changes(self):
# #         """Apply bulk changes to selected items."""
# #         updates = {}
        
# #         # Collect all changed values
# #         for key, widget in self.inputs.items():
# #             if hasattr(widget, 'value') and widget.value is not None and widget.value != '':
# #                 updates[key] = widget.value
        
# #         if not updates:
# #             ui.notify('No changes to apply', type='warning')
# #             return
        
# #         # Add metadata for tracking
# #         if self.selected_model:
# #             updates['riser_model'] = self.selected_model
            
# #         if self.selected_pipe_type:
# #             # Store actual pipe configuration for display
# #             updates['pipe_configuration'] = self.selected_pipe_type
            
# #             # Also store joint type if applicable
# #             if self.selected_joint_type and self.selected_pipe_type == 'Main Tube':
# #                 updates['joint_type'] = self.selected_joint_type
            
# #             config = f"{self.selected_model or 'Custom'} - {self.selected_pipe_type}"
# #             if self.selected_joint_type and self.selected_pipe_type == 'Main Tube':
# #                 config += f" ({self.selected_joint_type})"
                
# #             # Build configuration description
# #             # updates['configuration'] = f"{self.selected_model or 'Custom'} - {self.selected_pipe_type}"
# #             # if self.selected_joint_type and self.selected_pipe_type == 'Main Tube':
# #             #     updates['configuration'] += f" ({self.selected_joint_type})"

# #             if 'Modified:' in self.status_label.text or 'Custom' in self.status_label.text:
# #                 config += " (Custom)"
            
# #             updates['configuration'] = config
        
# #         batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
# #         modified_count = 0
        
# #         for item_id in self.state.selected_items:
# #             item = next((i for i in batch['items'] if i['id'] == item_id), None)
# #             if item:
# #                 preset_name = item.get('preset_name', 'default')
# #                 current_preset = self.ctx.batch_service.get_preset(self.state.batch_id, preset_name) or {}
                
# #                 # Check if values actually changed
# #                 has_changes = any(
# #                     current_preset.get(k) != v 
# #                     for k, v in updates.items()
# #                 )
                
# #                 if has_changes:
# #                     # Merge with existing preset
# #                     new_preset = {**current_preset, **updates}
                    
# #                     # Save as unique preset
# #                     custom_preset_name = f"custom_{item_id[:8]}"
# #                     self.ctx.batch_service.save_preset(self.state.batch_id, custom_preset_name, new_preset)
# #                     self.ctx.batch_service.update_item_preset(self.state.batch_id, item_id, custom_preset_name)
                    
# #                     # Reset status to pending
# #                     if item['status'] in ['complete', 'error']:
# #                         self.ctx.batch_service.update_item_status(self.state.batch_id, item_id, 'pending')
                    
# #                     modified_count += 1
        
# #         if modified_count > 0:
# #             ui.notify(f'Updated {modified_count} files - marked for reprocessing', type='positive')
# #         else:
# #             ui.notify('No changes were needed', type='info')
        
# #         # Clear selection and refresh
# #         self.state.selected_items.clear()
        
# #         if hasattr(self.state, 'refresh_callback'):
# #             self.state.refresh_callback()









# # # app/screens/batch/components/bulk_edit.py
# # from nicegui import ui
# # from app.presets.riser_presets import (
# #     get_manufacturers,
# #     get_preset, 
# #     get_pipe_types, 
# #     requires_joint_selection,
# #     get_joint_types,
# #     has_presets
# # )

# # class BulkEditPanel:
# #     """Bulk edit panel with auto-populating manufacturer-specific presets."""
    
# #     def __init__(self, ctx, state, container):
# #         self.ctx = ctx
# #         self.state = state
# #         self.container = container
# #         self.inputs = {}
# #         self.selected_model = None
# #         self.selected_pipe_type = None
# #         self.selected_joint_type = 'Slick'  # Default

# #     def refresh(self):
# #         """Refresh bulk edit panel with auto-populating presets."""
# #         self.container.clear()
# #         if not self.state.selected_items:
# #             return

# #         def num(key, label, suffix=None, step=None, min_val=None):
# #             """Create number input that connects to calc engine."""
# #             c = ui.number(
# #                 label, 
# #                 suffix=suffix, 
# #                 step=step,
# #                 min=min_val
# #             ).props('outlined dense').classes('w-full')
# #             self.inputs[key] = c
# #             return c

# #         def sel(key, options, label, value=None):
# #             """Create select input that connects to calc engine."""
# #             c = ui.select(options, label=label, value=value).props('outlined dense').classes('w-full')
# #             self.inputs[key] = c
# #             return c

# #         with self.container:
# #             # Main card container
# #             with ui.card().classes('w-full animate-in fade-in duration-300'):
# #                 # Header
# #                 with ui.element('div').classes('w-full p-4 bg-blue-50 border-b-2 border-blue-200'):
# #                     with ui.row().classes('w-full items-center justify-between'):
# #                         ui.label(f'Bulk Edit - {len(self.state.selected_items)} files selected')\
# #                             .classes('text-lg font-semibold')
                        
# #                         def close_panel():
# #                             self.state.selected_items.clear()
# #                             if hasattr(self.state, 'refresh_callback'):
# #                                 self.state.refresh_callback()

# #                         ui.button(icon='close', on_click=close_panel)\
# #                             .props('flat round dense')

# #                 # Preset Selection Section
# #                 with ui.element('div').classes('w-full px-6 py-4 bg-gradient-to-r from-indigo-50 to-blue-50 border-b'):
# #                     ui.label('Configuration Presets (Auto-populates fields below)').classes('text-sm font-semibold text-indigo-700 mb-3')
                    
# #                     with ui.row().classes('gap-4 items-end'):
# #                         # Manufacturer/Model selection
# #                         model_select = ui.select(
# #                             get_manufacturers(),
# #                             label='Riser Model',
# #                             value=self.selected_model,
# #                             on_change=lambda e: self.on_model_change(e.value)
# #                         ).props('outlined dense').classes('w-48')
# #                         model_select.tooltip('Select manufacturer model')
                        
# #                         # Pipe type selection
# #                         pipe_type_select = ui.select(
# #                             get_pipe_types(),
# #                             label='Pipe Type',
# #                             value=self.selected_pipe_type,
# #                             on_change=lambda e: self.on_pipe_type_change(e.value)
# #                         ).props('outlined dense').classes('w-48')
                        
# #                         # Joint type container (dynamically shown/hidden)
# #                         joint_container = ui.element('div').classes('w-32')
                        
# #                         # Status indicator
# #                         status_label = ui.label('').classes('text-sm text-gray-600 italic')
                        
# #                         # Store references
# #                         self.model_select = model_select
# #                         self.pipe_type_select = pipe_type_select
# #                         self.joint_container = joint_container
# #                         self.status_label = status_label
                        
# #                         # Setup joint type selector
# #                         self.setup_joint_selector()

# #                 # Main content area with tabs
# #                 with ui.element('div').classes('w-full'):
# #                     tabs = ui.tabs().classes('w-full')
# #                     with tabs:
# #                         geometry_tab = ui.tab('Geometry', icon='straighten')
# #                         loads_tab = ui.tab('Loads', icon='fitness_center')
# #                         analysis_tab = ui.tab('Analysis', icon='analytics')
                    
# #                     with ui.tab_panels(tabs, value=geometry_tab).classes('w-full'):
# #                         # Geometry Tab
# #                         with ui.tab_panel(geometry_tab):
# #                             with ui.element('div').classes('p-6'):
# #                                 with ui.row().classes('gap-6'):
# #                                     # Pipe Dimensions
# #                                     with ui.card().classes('p-4 flex-1'):
# #                                         ui.label('Pipe Dimensions').classes('font-medium text-gray-700 mb-3')
# #                                         with ui.column().classes('gap-3'):
# #                                             # Pipe type for calc engine
# #                                             self.inputs['pipe_type'] = sel(
# #                                                 'pipe_type',
# #                                                 ['Main Pipe', 'Auxiliary Line'],
# #                                                 'Pipe Type Category'
# #                                             )
# #                                             num('external_diameter_in', 'External Diameter', 'in', step=0.125, min_val=0)
# #                                             num('internal_diameter_in', 'Internal Diameter', 'in', step=0.125, min_val=0)
# #                                             num('nominal_wall_in', 'Nominal Wall', 'in', step=0.0625, min_val=0)
                                    
# #                                     # Corrosion Parameters
# #                                     with ui.card().classes('p-4 flex-1'):
# #                                         ui.label('Corrosion Parameters').classes('font-medium text-gray-700 mb-3')
# #                                         with ui.column().classes('gap-3'):
# #                                             num('corrosion_rate_lml_mm_per_yr', 'Corrosion Rate (LML)', 'mm/yr', step=0.001, min_val=0)
# #                                             num('years_service', 'Years in Service', 'years', step=0.5, min_val=0)
# #                                             num('s_mm', 'Axial Spacing (s)', 'mm', step=0.5, min_val=0)
# #                                             num('start_column', 'Start Column', '-', step=1, min_val=1)
                        
# #                         # Loads Tab
# #                         with ui.tab_panel(loads_tab):
# #                             with ui.element('div').classes('p-6'):
# #                                 # Collapse Location
# #                                 with ui.card().classes('mb-4 p-4'):
# #                                     ui.label('Collapse Location Loads').classes('font-medium text-gray-700 mb-3')
# #                                     with ui.row().classes('gap-4'):
# #                                         num('axial_tension_kips', 'Axial Tension', 'kips', step=10, min_val=0)
# #                                         num('bending_my_ft_kips', 'Bending Moment M(y)', 'ft-kips', step=10, min_val=0)
                                
# #                                 # Von Mises Table
# #                                 with ui.row().classes('gap-4'):
# #                                     # Top Location
# #                                     with ui.card().classes('flex-1 p-4'):
# #                                         ui.label('Top Location (Von Mises)').classes('font-medium text-gray-700 mb-3')
# #                                         with ui.column().classes('gap-3'):
# #                                             num('von_mises_top_tension_kips', 'Tension', 'kips', step=10, min_val=0)
# #                                             num('von_mises_top_bending_ft_kips', 'Bending', 'ft-kips', step=10, min_val=0)
# #                                             num('top_internal_pressure_psi', 'Internal Pressure', 'psi', step=50, min_val=0)
                                    
# #                                     # Bottom Location
# #                                     with ui.card().classes('flex-1 p-4'):
# #                                         ui.label('Bottom Location (Von Mises)').classes('font-medium text-gray-700 mb-3')
# #                                         with ui.column().classes('gap-3'):
# #                                             num('von_mises_bottom_tension_kips', 'Tension', 'kips', step=10, min_val=0)
# #                                             num('von_mises_bottom_bending_ft_kips', 'Bending', 'ft-kips', step=10, min_val=0)
# #                                             num('von_mises_bottom_pressure_psi', 'Internal Pressure', 'psi', step=50, min_val=0)
                        
# #                         # Analysis Tab
# #                         with ui.tab_panel(analysis_tab):
# #                             with ui.element('div').classes('p-6'):
# #                                 with ui.row().classes('gap-6'):
# #                                     # Analysis Mode
# #                                     with ui.card().classes('p-4 flex-1 max-w-sm'):
# #                                         ui.label('Analysis Mode').classes('font-medium text-gray-700 mb-3')
# #                                         sel('mode', ['Global', 'Local'], 'Analysis Mode', value='Global')
# #                                         ui.label('Mode affects window processing').classes('text-xs text-gray-500 mt-1')
                                    
# #                                     # Analysis Selection
# #                                     with ui.card().classes('p-4 flex-1 max-w-sm'):
# #                                         ui.label('Run Analyses').classes('font-medium text-gray-700 mb-3')
# #                                         with ui.column().classes('gap-2'):
# #                                             self.inputs['run_burst'] = ui.checkbox('Burst Analysis', value=True)
# #                                             self.inputs['run_collapse'] = ui.checkbox('Collapse Analysis', value=True)
# #                                             self.inputs['run_cf_bottom'] = ui.checkbox('CF Bottom Analysis', value=True)
# #                                             self.inputs['run_cf_top'] = ui.checkbox('CF Top Analysis', value=True)
# #                                             ui.separator().classes('my-1')
# #                                             self.inputs['run_cf_sensitivity'] = ui.checkbox('Run Sensitivity Analysis', value=False)\
# #                                                 .classes('text-orange-600')

# #                 # Footer
# #                 with ui.element('div').classes('w-full px-6 py-4 border-t bg-gray-50'):
# #                     with ui.row().classes('w-full items-center justify-between'):
# #                         with ui.row().classes('gap-2 items-center'):
# #                             ui.icon('info').classes('text-gray-500')
# #                             ui.label('Changes will mark files as pending for reprocessing')\
# #                                 .classes('text-sm text-gray-600')
                        
# #                         with ui.row().classes('gap-2'):
# #                             ui.button('Reset to Default', 
# #                                      on_click=self.reset_fields).props('flat')
# #                             ui.button('Cancel', on_click=close_panel).props('flat')
# #                             ui.button(
# #                                 'Apply to Selected Files', 
# #                                 icon='save',
# #                                 on_click=self.apply_changes
# #                             ).props('unelevated').classes('bg-indigo-600')

# #     def setup_joint_selector(self):
# #         """Setup the joint type selector, only visible for Main Tube."""
# #         self.joint_container.clear()
        
# #         # Check if current pipe type requires joint selection
# #         if self.selected_pipe_type and requires_joint_selection(self.selected_pipe_type):
# #             with self.joint_container:
# #                 self.joint_select = ui.select(
# #                     get_joint_types(),
# #                     label='Joint Type',
# #                     value=self.selected_joint_type,
# #                     on_change=lambda e: self.on_joint_type_change(e.value)
# #                 ).props('outlined dense').classes('w-full')
# #         else:
# #             self.joint_select = None

# #     def on_model_change(self, model):
# #         """Handle manufacturer model selection - auto-populate if possible."""
# #         self.selected_model = model
        
# #         # Check if this manufacturer has presets
# #         if not has_presets(model):
# #             self.status_label.set_text(f'{model} presets not configured yet')
# #             return
        
# #         # Update available pipe types for this manufacturer
# #         available_types = get_pipe_types(model)
# #         if available_types:
# #             self.pipe_type_select.set_options(available_types)
# #             # If current selection is valid, keep it, otherwise select first
# #             if self.selected_pipe_type not in available_types:
# #                 self.selected_pipe_type = available_types[0] if available_types else None
# #                 self.pipe_type_select.set_value(self.selected_pipe_type)
        
# #         # Auto-populate if we have all needed info
# #         self.auto_populate_fields()

# #     def on_pipe_type_change(self, pipe_type):
# #         """Handle pipe type selection change - auto-populate immediately."""
# #         self.selected_pipe_type = pipe_type
# #         self.setup_joint_selector()
# #         self.auto_populate_fields()

# #     def on_joint_type_change(self, joint_type):
# #         """Handle joint type selection - auto-populate immediately."""
# #         self.selected_joint_type = joint_type
# #         self.auto_populate_fields()

# #     def auto_populate_fields(self):
# #         """Automatically populate fields based on current selections."""
# #         if not self.selected_model or not self.selected_pipe_type:
# #             return
        
# #         # Get joint type if needed
# #         joint_type = self.selected_joint_type if requires_joint_selection(self.selected_pipe_type) else None
        
# #         # Get preset values
# #         preset_values = get_preset(self.selected_model, self.selected_pipe_type, joint_type)
        
# #         if not preset_values:
# #             self.status_label.set_text(f'No preset for {self.selected_model} - {self.selected_pipe_type}')
# #             return
        
# #         # Store the actual pipe configuration for display
# #         preset_values['pipe_configuration'] = self.selected_pipe_type  # Store actual type
# #         if joint_type:
# #             preset_values['joint_type'] = joint_type
        
# #         # Map pipe configuration to calc engine pipe_type field
# #         if self.selected_pipe_type == 'Main Tube':
# #             preset_values['pipe_type'] = 'Main Pipe'
# #         else:
# #             preset_values['pipe_type'] = 'Auxiliary Line'
        
# #         # Apply values to all input fields
# #         applied_count = 0
# #         for key, value in preset_values.items():
# #             if key in self.inputs:
# #                 widget = self.inputs[key]
# #                 if hasattr(widget, 'set_value'):
# #                     widget.set_value(value)
# #                 elif hasattr(widget, 'value'):
# #                     widget.value = value
# #                 applied_count += 1
        
# #         # Update status
# #         config_desc = f"{self.selected_model} - {self.selected_pipe_type}"
# #         if joint_type:
# #             config_desc += f" ({joint_type})"
# #         self.status_label.set_text(f'OK Loaded: {config_desc}')
        
# #         # Flash effect on fields to show they've been updated
# #         ui.run_javascript('''
# #             document.querySelectorAll('.q-field--outlined').forEach(el => {
# #                 el.style.transition = 'background-color 0.3s';
# #                 el.style.backgroundColor = '#e0f2fe';
# #                 setTimeout(() => {
# #                     el.style.backgroundColor = '';
# #                 }, 500);
# #             });
# #         ''')

# #     def reset_fields(self):
# #         """Reset all fields to empty/default values."""
# #         for key, widget in self.inputs.items():
# #             if hasattr(widget, 'set_value'):
# #                 widget.set_value(None)
# #             elif hasattr(widget, 'value'):
# #                 if isinstance(widget.value, bool):
# #                     widget.value = True if 'run_' in key and 'sensitivity' not in key else False
# #                 else:
# #                     widget.value = None
        
# #         self.status_label.set_text('Fields reset')

# #     def apply_changes(self):
# #         """Apply bulk changes to selected items."""
# #         updates = {}
        
# #         # Collect all changed values
# #         for key, widget in self.inputs.items():
# #             if hasattr(widget, 'value') and widget.value is not None and widget.value != '':
# #                 updates[key] = widget.value
        
# #         if not updates:
# #             ui.notify('No changes to apply', type='warning')
# #             return
        
# #         # Add metadata for tracking
# #         if self.selected_model:
# #             updates['riser_model'] = self.selected_model
            
# #         if self.selected_pipe_type:
# #             # Store actual pipe configuration for display
# #             updates['pipe_configuration'] = self.selected_pipe_type
            
# #             # Also store joint type if applicable
# #             if self.selected_joint_type and self.selected_pipe_type == 'Main Tube':
# #                 updates['joint_type'] = self.selected_joint_type
            
# #             # Build configuration description
# #             updates['configuration'] = f"{self.selected_model or 'Custom'} - {self.selected_pipe_type}"
# #             if self.selected_joint_type and self.selected_pipe_type == 'Main Tube':
# #                 updates['configuration'] += f" ({self.selected_joint_type})"
        
# #         batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
# #         modified_count = 0
        
# #         for item_id in self.state.selected_items:
# #             item = next((i for i in batch['items'] if i['id'] == item_id), None)
# #             if item:
# #                 preset_name = item.get('preset_name', 'default')
# #                 current_preset = self.ctx.batch_service.get_preset(self.state.batch_id, preset_name) or {}
                
# #                 # Check if values actually changed
# #                 has_changes = any(
# #                     current_preset.get(k) != v 
# #                     for k, v in updates.items()
# #                 )
                
# #                 if has_changes:
# #                     # Merge with existing preset
# #                     new_preset = {**current_preset, **updates}
                    
# #                     # Save as unique preset
# #                     custom_preset_name = f"custom_{item_id[:8]}"
# #                     self.ctx.batch_service.save_preset(self.state.batch_id, custom_preset_name, new_preset)
# #                     self.ctx.batch_service.update_item_preset(self.state.batch_id, item_id, custom_preset_name)
                    
# #                     # Reset status to pending
# #                     if item['status'] in ['complete', 'error']:
# #                         self.ctx.batch_service.update_item_status(self.state.batch_id, item_id, 'pending')
                    
# #                     modified_count += 1
        
# #         if modified_count > 0:
# #             ui.notify(f'Updated {modified_count} files - marked for reprocessing', type='positive')
# #         else:
# #             ui.notify('No changes were needed', type='info')
        
# #         # Clear selection and refresh
# #         self.state.selected_items.clear()
        
# #         if hasattr(self.state, 'refresh_callback'):
# #             self.state.refresh_callback()










# # # app/screens/batch/components/bulk_edit.py
# # from nicegui import ui

# # class BulkEditPanel:
# #     """Bulk edit panel with ONLY the required fields."""
    
# #     def __init__(self, ctx, state, container):
# #         self.ctx = ctx
# #         self.state = state
# #         self.container = container
# #         self.inputs = {}

# #     def refresh(self):
# #         """Refresh bulk edit panel with properly sized header and footer."""
# #         self.container.clear()
# #         if not self.state.selected_items:
# #             return

# #         def num(key, label, suffix=None):
# #             c = ui.number(label, suffix=suffix).props('outlined dense').classes('w-full')
# #             self.inputs[key] = c
# #             return c

# #         def sel(key, options, label, value=None):
# #             c = ui.select(options, label=label, value=value).props('outlined dense').classes('w-full')
# #             self.inputs[key] = c
# #             return c

# #         with self.container:
# #             # Main background card with full width
# #             with ui.card().classes('w-full animate-in fade-in duration-300'):
# #                 # Header - full width within card
# #                 with ui.element('div').classes('w-full p-4 bg-blue-50 border-b-2 border-blue-200'):
# #                     with ui.row().classes('w-full items-center justify-between'):
# #                         ui.label(f'Bulk Edit - {len(self.state.selected_items)} files selected')\
# #                             .classes('text-lg font-semibold')
                        
# #                         def close_panel():
# #                             self.state.selected_items.clear()
# #                             if hasattr(self.state, 'refresh_callback'):
# #                                 self.state.refresh_callback()

# #                         # ui.button(icon='close', on_click=lambda: self.state.selected_items.clear())\
# #                         #     .props('flat round dense')
# #                         ui.button(icon='close', on_click=close_panel)\
# #                             .props('flat round dense')

# #                 # Body with centered cards
# #                 with ui.element('div').classes('w-full p-6'):
# #                     with ui.element('div').classes('flex justify-center w-full'):
# #                         with ui.row().classes('gap-6'):
# #                             # Pipe Dimensions
# #                             with ui.card().classes('p-4 w-64 h-[420px]'):
# #                                 with ui.row().classes('items-center gap-2 mb-3'):
# #                                     ui.icon('straighten').classes('text-gray-600')
# #                                     ui.label('Pipe Dimensions').classes('font-medium')
# #                                 with ui.column().classes('gap-3'):
# #                                     sel('pipe_type', ['Main Pipe', 'Auxiliary Line'], 'Pipe Type')
# #                                     num('external_diameter_in', 'External Diameter', 'in')
# #                                     num('internal_diameter_in', 'Internal Diameter', 'in')
# #                                     num('nominal_wall_in', 'Wall Thickness', 'in')

# #                             # Corrosion Parameters
# #                             with ui.card().classes('p-4 w-64 h-[420px]'):
# #                                 with ui.row().classes('items-center gap-2 mb-3'):
# #                                     ui.icon('water_damage').classes('text-gray-600')
# #                                     ui.label('Corrosion Parameters').classes('font-medium')
# #                                 with ui.column().classes('gap-3'):
# #                                     num('corrosion_rate_lml_mm_per_yr', 'Corrosion Rate', 'mm/yr')
# #                                     num('years_service', 'Years in Service', 'years')
# #                                     num('s_mm', 'Axial Spacing (S)', 'mm')

# #                             # Analysis Settings
# #                             with ui.card().classes('p-4 w-64 h-[420px]'):
# #                                 with ui.row().classes('items-center gap-2 mb-3'):
# #                                     ui.icon('settings').classes('text-gray-600')
# #                                     ui.label('Analysis Settings').classes('font-medium')
# #                                 with ui.column().classes('gap-3'):
# #                                     sel('mode', ['Global', 'Local'], 'Analysis Mode', value='Global')
# #                                     ui.separator().classes('my-1')
# #                                     ui.label('Run Analyses').classes('text-sm text-gray-600')
# #                                     with ui.column().classes('gap-1'):
# #                                         self.inputs['run_burst'] = ui.checkbox('Burst', value=True).classes('text-sm')
# #                                         self.inputs['run_collapse'] = ui.checkbox('Collapse', value=True).classes('text-sm')
# #                                         self.inputs['run_cf_bottom'] = ui.checkbox('CF Bottom', value=True).classes('text-sm')
# #                                         self.inputs['run_cf_top'] = ui.checkbox('CF Top', value=True).classes('text-sm')
# #                                         ui.element('div').classes('h-2')
# #                                         self.inputs['run_cf_sensitivity'] = ui.checkbox('Sensitivity Analysis', value=False).classes('text-sm')

# #                 # Footer - full width within card
# #                 with ui.element('div').classes('w-full px-6 py-4 border-t bg-gray-50'):
# #                     with ui.row().classes('w-full items-center justify-between'):
# #                         ui.label('Changes will mark files as pending for reprocessing')\
# #                             .classes('text-sm text-gray-600 italic')
# #                         with ui.row().classes('gap-2'):
# #                             # ui.button('Clear Selection', on_click=lambda: self.state.selected_items.clear())\
# #                             #     .props('flat')
# #                             ui.button('Clear Selection', on_click=close_panel)\
# #                                 .props('flat')
# #                             ui.button('Apply to Selected', icon='save', on_click=self.apply_changes)\
# #                                 .props('unelevated').classes('bg-indigo-600')

# #     def apply_changes(self):
# #         """Apply bulk changes and reset status for rerun."""
# #         updates = {}
# #         for key, widget in self.inputs.items():
# #             if hasattr(widget, 'value') and widget.value is not None and widget.value != '':
# #                 updates[key] = widget.value
        
# #         if not updates:
# #             ui.notify('No changes to apply', type='warning')
# #             return
        
# #         batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
        
# #         for item_id in self.state.selected_items:
# #             item = next((i for i in batch['items'] if i['id'] == item_id), None)
# #             if item:
# #                 preset_name = item.get('preset_name', 'default')
# #                 current_preset = self.ctx.batch_service.get_preset(self.state.batch_id, preset_name) or {}
                
# #                 # Check if values actually changed
# #                 has_changes = any(
# #                     current_preset.get(k) != v 
# #                     for k, v in updates.items()
# #                 )
                
# #                 if has_changes:
# #                     # Merge updates
# #                     new_preset = {**current_preset, **updates}
                    
# #                     # Create unique preset for this item
# #                     custom_preset_name = f"custom_{item_id[:8]}"
# #                     self.ctx.batch_service.save_preset(self.state.batch_id, custom_preset_name, new_preset)
# #                     self.ctx.batch_service.update_item_preset(self.state.batch_id, item_id, custom_preset_name)
                    
# #                     # Reset status to pending if it was complete
# #                     if item['status'] == 'complete':
# #                         self.ctx.batch_service.update_item_status(self.state.batch_id, item_id, 'pending')
        
# #         ui.notify(f'Updated {len(self.state.selected_items)} files - marked for rerun')
        
# #         # Clear selection BEFORE refresh
# #         self.state.selected_items.clear()
        
# #         # TRIGGER REFRESH - this is the key part
# #         if hasattr(self.state, 'refresh_callback'):
# #             self.state.refresh_callback()




















#  # def refresh(self):
#     #     """Refresh bulk edit panel."""
#     #     self.container.clear()
        
#     #     if not self.state.selected_items:
#     #         return
        
#     #     with self.container:
#     #         with ui.element('div').classes('p-4 bg-blue-50 border-2 border-blue-300 rounded'):
#     #             ui.label(f'Bulk Edit - {len(self.state.selected_items)} files selected').classes('font-bold mb-3')
                
#     #             with ui.row().classes('gap-4 flex-wrap'):
#     #                 # Pipe dimensions
#     #                 with ui.column().classes('gap-2'):
#     #                     ui.label('Pipe Dimensions').classes('text-sm font-medium text-gray-700')
#     #                     self.inputs['pipe_type'] = ui.select(
#     #                         ['Main Pipe', 'Auxiliary Line'],
#     #                         label='Pipe Type'
#     #                     ).props('dense outlined')
#     #                     self.inputs['external_diameter_in'] = ui.number('External Diameter (in)').props('dense outlined')
#     #                     self.inputs['internal_diameter_in'] = ui.number('Internal Diameter (in)').props('dense outlined')
#     #                     self.inputs['nominal_wall_in'] = ui.number('Nominal Wall Thickness (in)').props('dense outlined')
                    
#     #                 # Corrosion parameters
#     #                 with ui.column().classes('gap-2'):
#     #                     ui.label('Corrosion Parameters').classes('text-sm font-medium text-gray-700')
#     #                     self.inputs['corrosion_rate_lml_mm_per_yr'] = ui.number('Corrosion Rate (mm/ per year)').props('dense outlined')
#     #                     self.inputs['years_service'] = ui.number('Years in Service').props('dense outlined')
#     #                     self.inputs['s_mm'] = ui.number('Axial Spacing S (mm)').props('dense outlined')
                    
#     #                 # Analysis settings
#     #                 with ui.column().classes('gap-2'):
#     #                     ui.label('Analysis Settings').classes('text-sm font-medium text-gray-700')
#     #                     self.inputs['mode'] = ui.select(
#     #                         ['Global', 'Local'],
#     #                         label='Analysis Mode',
#     #                         value='Global'
#     #                     ).props('dense outlined')
                        
#     #                     ui.label('Analyses to Run:').classes('text-xs mt-2')
#     #                     self.inputs['run_burst'] = ui.checkbox('Burst Analysis', value=True)
#     #                     self.inputs['run_collapse'] = ui.checkbox('Collapse Analysis', value=True)
#     #                     self.inputs['run_cf_bottom'] = ui.checkbox('CF Bottom', value=True)
#     #                     self.inputs['run_cf_top'] = ui.checkbox('CF Top', value=True)
#     #                     self.inputs['run_cf_sensitivity'] = ui.checkbox('Sensitivity Analysis', value=False)
                
#     #             with ui.row().classes('gap-2 mt-4'):
#     #                 ui.button('Apply Changes', icon='save', on_click=self.apply_changes).props('unelevated').classes('bg-indigo-600')
#     #                 # ui.button('Clear Selection', on_click=self.clear_selection).props('flat')
#     #                 ui.button('Clear Selection', on_click=lambda: self.state.selected_items.clear()).props('flat')

#     # def refresh(self):
#     #     """Refresh bulk edit panel with fixed positioning."""
#     #     self.container.clear()
        
#     #     if not self.state.selected_items:
#     #         return
        
#     #     with self.container:
#     #         with ui.card().classes('w-full relative'):
#     #             # Header with close button in actual corner
#     #             with ui.element('div').classes('p-4 border-b'):
#     #                 ui.label(f'Bulk Edit - {len(self.state.selected_items)} files selected').classes('text-lg')
#     #                 # Close button absolutely positioned in corner
#     #                 ui.button(icon='close', on_click=lambda: self.state.selected_items.clear()).props('flat round dense').classes('absolute top-2 right-2')
                
#     #             # Main content - properly centered cards
#     #             with ui.element('div').classes('p-6'):
#     #                 with ui.element('div').classes('flex justify-center w-full'):
#     #                     with ui.row().classes('gap-6'):
                            
#     #                         # Pipe Dimensions Card
#     #                         with ui.card().classes('p-4 w-72'):
#     #                             with ui.row().classes('items-center gap-2 mb-3'):
#     #                                 ui.icon('straighten').classes('text-gray-600')
#     #                                 ui.label('Pipe Dimensions').classes('font-medium')
                                
#     #                             with ui.column().classes('gap-3'):
#     #                                 self.inputs['pipe_type'] = ui.select(
#     #                                     ['Main Pipe', 'Auxiliary Line'],
#     #                                     label='Pipe Type'
#     #                                 ).props('outlined dense').classes('w-full')
                                    
#     #                                 self.inputs['external_diameter_in'] = ui.number(
#     #                                     'External Diameter',
#     #                                     suffix='in'
#     #                                 ).props('outlined dense').classes('w-full')
                                    
#     #                                 self.inputs['internal_diameter_in'] = ui.number(
#     #                                     'Internal Diameter',
#     #                                     suffix='in'
#     #                                 ).props('outlined dense').classes('w-full')
                                    
#     #                                 self.inputs['nominal_wall_in'] = ui.number(
#     #                                     'Wall Thickness',
#     #                                     suffix='in'
#     #                                 ).props('outlined dense').classes('w-full')
                            
#     #                         # Corrosion Parameters Card
#     #                         with ui.card().classes('p-4 w-72'):
#     #                             with ui.row().classes('items-center gap-2 mb-3'):
#     #                                 ui.icon('water_damage').classes('text-gray-600')
#     #                                 ui.label('Corrosion Parameters').classes('font-medium')
                                
#     #                             with ui.column().classes('gap-3'):
#     #                                 self.inputs['corrosion_rate_lml_mm_per_yr'] = ui.number(
#     #                                     'Corrosion Rate',
#     #                                     suffix='mm/yr'
#     #                                 ).props('outlined dense').classes('w-full')
                                    
#     #                                 self.inputs['years_service'] = ui.number(
#     #                                     'Years in Service',
#     #                                     suffix='years'
#     #                                 ).props('outlined dense').classes('w-full')
                                    
#     #                                 self.inputs['s_mm'] = ui.number(
#     #                                     'Axial Spacing (S)',
#     #                                     suffix='mm'
#     #                                 ).props('outlined dense').classes('w-full')
                            
#     #                         # Analysis Settings Card
#     #                         with ui.card().classes('p-4 w-72'):
#     #                             with ui.row().classes('items-center gap-2 mb-3'):
#     #                                 ui.icon('settings').classes('text-gray-600')
#     #                                 ui.label('Analysis Settings').classes('font-medium')
                                
#     #                             with ui.column().classes('gap-2'):
#     #                                 self.inputs['mode'] = ui.select(
#     #                                     ['Global', 'Local'],
#     #                                     label='Analysis Mode',
#     #                                     value='Global'
#     #                                 ).props('outlined dense').classes('w-full')
                                    
#     #                                 ui.label('Run Analyses:').classes('text-sm mt-1 mb-1')
#     #                                 # Tighter spacing for checkboxes
#     #                                 with ui.column().classes('gap-0.5'):
#     #                                     self.inputs['run_burst'] = ui.checkbox('Burst', value=True).classes('text-sm')
#     #                                     self.inputs['run_collapse'] = ui.checkbox('Collapse', value=True).classes('text-sm')
#     #                                     self.inputs['run_cf_bottom'] = ui.checkbox('CF Bottom', value=True).classes('text-sm')
#     #                                     self.inputs['run_cf_top'] = ui.checkbox('CF Top', value=True).classes('text-sm')
#     #                                     ui.element('div').classes('h-2')  # Small spacer
#     #                                     self.inputs['run_cf_sensitivity'] = ui.checkbox('Sensitivity Analysis', value=False).classes('text-sm')
                    
#     #                 # Action buttons
#     #                 with ui.row().classes('justify-between items-center mt-4'):
#     #                     ui.label('Changes will mark files as pending for reprocessing').classes('text-sm text-gray-500 italic')
#     #                     with ui.row().classes('gap-2'):
#     #                         ui.button('Clear Selection', on_click=lambda: self.state.selected_items.clear()).props('flat')
#     #                         ui.button('Apply to Selected', icon='save', on_click=self.apply_changes).props('unelevated').classes('bg-indigo-600')

#     # def refresh(self):
#     #     """Refresh bulk edit panel with centered, aligned layout."""
#     #     self.container.clear()
#     #     if not self.state.selected_items:
#     #         return

#     #     def num(key, label, suffix=None):
#     #         c = ui.number(label, suffix=suffix).props('outlined dense').classes('w-full')
#     #         self.inputs[key] = c
#     #         return c

#     #     def sel(key, options, label, value=None):
#     #         c = ui.select(options, label=label, value=value).props('outlined dense').classes('w-full')
#     #         self.inputs[key] = c
#     #         return c

#     #     with self.container:
            
#     #             # HEADER - aligned paddings with table
#     #             with ui.element('div').classes('p-4 bg-blue-50 border-2 border-blue-300 rounded'):
#     #                 ui.label(f'Bulk Edit - {len(self.state.selected_items)} files selected')\
#     #                 .classes('text-lg font-semibold')
#     #                 ui.button(icon='close', on_click=lambda: self.state.selected_items.clear())\
#     #                 .props('flat round dense').classes('hover:bg-gray-100')

#     #             # BODY - 12-col grid => no extra right gap; stretch cards equally
#     #             with ui.element('div').classes('px-6 py-6'):
#     #                 with ui.element('div').classes(
#     #                     'grid grid-cols-12 gap-6 items-stretch'
#     #                 ):
#     #                     # Pipe Dimensions
#     #                     with ui.card().classes('col-span-12 md:col-span-4 p-4 rounded-xl border h-full'):
#     #                         with ui.row().classes('items-center gap-2 mb-2'):
#     #                             ui.icon('straighten').classes('text-gray-600')
#     #                             ui.label('Pipe Dimensions').classes('font-medium')
#     #                         with ui.column().classes('gap-3'):
#     #                             sel('pipe_type', ['Main Pipe', 'Auxiliary Line'], 'Pipe Type')
#     #                             num('external_diameter_in', 'External Diameter', 'in')
#     #                             num('internal_diameter_in', 'Internal Diameter', 'in')
#     #                             num('nominal_wall_in', 'Wall Thickness', 'in')

#     #                     # Corrosion Parameters
#     #                     with ui.card().classes('col-span-12 md:col-span-4 p-4 rounded-xl border h-full'):
#     #                         with ui.row().classes('items-center gap-2 mb-2'):
#     #                             ui.icon('water_damage').classes('text-gray-600')
#     #                             ui.label('Corrosion Parameters').classes('font-medium')
#     #                         with ui.column().classes('gap-3'):
#     #                             num('corrosion_rate_lml_mm_per_yr', 'Corrosion Rate', 'mm/yr')
#     #                             num('years_service', 'Years in Service', 'years')
#     #                             num('s_mm', 'Axial Spacing (S)', 'mm')

#     #                     # Analysis Settings
#     #                     with ui.card().classes('col-span-12 md:col-span-4 p-4 rounded-xl border h-full'):
#     #                         with ui.row().classes('items-center gap-2 mb-2'):
#     #                             ui.icon('settings').classes('text-gray-600')
#     #                             ui.label('Analysis Settings').classes('font-medium')
#     #                         with ui.column().classes('gap-3'):
#     #                             sel('mode', ['Global', 'Local'], 'Analysis Mode', value='Global')
#     #                             ui.separator().classes('my-1')
#     #                             ui.label('Run Analyses').classes('text-sm text-gray-600')
#     #                             with ui.column().classes('gap-1'):
#     #                                 self.inputs['run_burst'] = ui.checkbox('Burst', value=True).classes('text-sm')
#     #                                 self.inputs['run_collapse'] = ui.checkbox('Collapse', value=True).classes('text-sm')
#     #                                 self.inputs['run_cf_bottom'] = ui.checkbox('CF Bottom', value=True).classes('text-sm')
#     #                                 self.inputs['run_cf_top'] = ui.checkbox('CF Top', value=True).classes('text-sm')
#     #                                 ui.element('div').classes('h-2')
#     #                                 self.inputs['run_cf_sensitivity'] = ui.checkbox('Sensitivity Analysis', value=False).classes('text-sm')

#     #             # FOOTER - same horizontal padding as header/body
#     #             with ui.element('div').classes(
#     #                 'flex flex-col md:flex-row md:items-center md:justify-between '
#     #                 'gap-3 px-6 py-4 border-t bg-gray-50 rounded-b-2xl'
#     #             ):
#     #                 ui.label('Changes will mark files as pending for reprocessing')\
#     #                 .classes('text-sm text-gray-600 italic')
#     #                 with ui.row().classes('gap-2'):
#     #                     ui.button('Clear Selection', on_click=lambda: self.state.selected_items.clear())\
#     #                     .props('flat').classes('text-gray-700')
#     #                     ui.button('Apply to Selected', icon='save', on_click=self.apply_changes)\
#     #                     .props('unelevated').classes('bg-indigo-600 text-white')