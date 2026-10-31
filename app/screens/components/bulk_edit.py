# # app/screens/batch/components/bulk_edit.py
# from nicegui import ui
# from app.presets.riser_presets import (
#     get_manufacturers,
#     get_preset, 
#     get_pipe_types, 
#     requires_joint_selection,
#     get_joint_types,
#     has_presets
# )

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
#             self.selected_model = None
#             self.selected_pipe_type = None
#             self.selected_joint_type = 'Slick'
#             return
        
#         # Get current values if single file selected
#         current_values = {}
#         is_single_edit = len(self.state.selected_items) == 1
        
#         if is_single_edit:
#             # Get the single selected item's current inputs
#             batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
#             item_id = list(self.state.selected_items)[0]
#             item = next((i for i in batch['items'] if i['id'] == item_id), None)
            
#             if item and item.get('preset_name'):
#                 preset = self.ctx.batch_service.get_preset(
#                     self.state.batch_id, 
#                     item['preset_name']
#                 )
#                 if preset:
#                     current_values = preset
#                     # Set configuration from preset
#                     self.selected_model = preset.get('config_base_model')
#                     self.selected_pipe_type = preset.get('config_base_pipe')
#                     self.selected_joint_type = preset.get('config_base_joint', 'Slick')
#         else:
#             # Multiple files - reset selections
#             self.selected_model = None
#             self.selected_pipe_type = None
#             self.selected_joint_type = 'Slick'

#         def num(key, label, suffix=None, step=None, min_val=None):
#             """Create number input with optional pre-population."""
#             value = current_values.get(key) if is_single_edit else None
#             c = ui.number(
#                 label, 
#                 value=value,
#                 suffix=suffix, 
#                 step=step,
#                 min=min_val,
#                 placeholder='-' if not is_single_edit else None
#             ).props('outlined dense').classes('w-full')
#             self.inputs[key] = c
#             return c

#         def sel(key, options, label, value=None):
#             """Create select input with optional pre-population."""
#             default_value = current_values.get(key) if is_single_edit else value
#             c = ui.select(
#                 options, 
#                 label=label, 
#                 value=default_value,
#                 clearable=True
#             ).props('outlined dense').classes('w-full')
#             self.inputs[key] = c
#             return c

#         with self.container:
#             with ui.card().classes('w-full animate-in fade-in duration-300'):
#                 # Header
#                 with ui.element('div').classes('w-full p-4 bg-blue-50 border-b-2 border-blue-200'):
#                     with ui.row().classes('w-full items-center justify-between'):
#                         if is_single_edit:
#                             filename = item.get('filename', 'Unknown') if item else 'Unknown'
#                             ui.label(f'Edit Configuration - {filename}')\
#                                 .classes('text-lg font-semibold')
#                         else:
#                             ui.label(f'Bulk Edit - {len(self.state.selected_items)} files selected')\
#                                 .classes('text-lg font-semibold')
                        
#                         def close_panel():
#                             self.state.selected_items.clear()
#                             if hasattr(self.state, 'refresh_callback'):
#                                 self.state.refresh_callback()

#                         ui.button(icon='close', on_click=close_panel)\
#                             .props('flat round dense')

#                 # Preset Selection Section
#                 with ui.element('div').classes('w-full px-6 py-4 bg-gradient-to-r from-indigo-50 to-blue-50 border-b'):
#                     ui.label('Configuration Presets').classes('text-sm font-semibold text-indigo-700 mb-3')
                    
#                     with ui.row().classes('gap-4 items-end'):
#                         # Manufacturer/Model selection
#                         model_select = ui.select(
#                             get_manufacturers(),
#                             label='Riser Model',
#                             value=self.selected_model,
#                             clearable=True,
#                             on_change=lambda e: self.on_model_change(e.value)
#                         ).props('outlined dense').classes('w-48')
                        
#                         # Pipe type selection
#                         pipe_options = get_pipe_types(self.selected_model) if self.selected_model else get_pipe_types()
#                         pipe_type_select = ui.select(
#                             pipe_options,
#                             label='Pipe Type',
#                             value=self.selected_pipe_type,
#                             clearable=True,
#                             on_change=lambda e: self.on_pipe_type_change(e.value)
#                         ).props('outlined dense').classes('w-48')
#                         pipe_type_select.visible = bool(self.selected_model)
                        
#                         # Joint type container
#                         joint_container = ui.element('div').classes('w-32')
                        
#                         # Status indicator
#                         status_label = ui.label('').classes('text-sm text-gray-600 italic')
                        
#                         # Store references
#                         self.model_select = model_select
#                         self.pipe_type_select = pipe_type_select
#                         self.joint_container = joint_container
#                         self.status_label = status_label
                        
#                         # Setup joint selector if needed
#                         self.setup_joint_selector()
                        
#                         # Show current config if single edit
#                         if is_single_edit and current_values.get('config_display'):
#                             status_label.set_text(f"Current: {current_values['config_display']}")

#                 # Main content area - ALL SECTIONS VISIBLE
#                 with ui.element('div').classes('w-full p-6 overflow-auto').style('max-height: 65vh'):
#                     # Row 1: Geometry
#                     with ui.element('div').classes('mb-6'):
#                         ui.label('GEOMETRY & MATERIALS').classes('text-xs font-bold text-gray-500 tracking-wide mb-3')
#                         with ui.row().classes('gap-4 flex-wrap'):
#                             # Pipe Dimensions
#                             with ui.card().classes('p-4 flex-1 min-w-[280px]'):
#                                 ui.label('Pipe Dimensions').classes('font-medium text-gray-700 mb-3')
#                                 with ui.grid(columns=2).classes('gap-3'):
#                                     sel('pipe_type', 
#                                         ['Main Tube', 'Choke/Kill Line', 'Booster Line'],
#                                         'Pipe Type').classes('col-span-2')
#                                     num('external_diameter_in', 'External Ø', 'in', 0.125, 0)
#                                     num('internal_diameter_in', 'Internal Ø', 'in', 0.125, 0)
#                                     num('nominal_wall_in', 'Nominal Wall', 'in', 0.0625, 0)
#                                     num('yield_capacity_psi', 'Yield', 'psi', 1000, 0)
                            
#                             # Corrosion Parameters
#                             with ui.card().classes('p-4 flex-1 min-w-[280px]'):
#                                 ui.label('Corrosion Parameters').classes('font-medium text-gray-700 mb-3')
#                                 with ui.grid(columns=2).classes('gap-3'):
#                                     num('corrosion_rate_lml_mm_per_yr', 'Corr. Rate', 'mm/yr', 0.001, 0)
#                                     num('years_service', 'Years Service', 'yr', 0.5, 0)
#                                     num('s_mm', 'Axial Spacing', 'mm', 0.5, 0)
#                                     num('start_column', 'Start Column', '', 1, 1)

#                     ui.separator()

#                     # Row 2: Loads
#                     with ui.element('div').classes('mb-6 mt-6'):
#                         ui.label('DESIGN LOADS').classes('text-xs font-bold text-gray-500 tracking-wide mb-3')
#                         with ui.row().classes('gap-4 flex-wrap'):
#                             # Collapse Location
#                             with ui.card().classes('p-4 flex-1 min-w-[240px]'):
#                                 ui.label('Collapse Location').classes('font-medium text-gray-700 mb-3')
#                                 with ui.column().classes('gap-3'):
#                                     num('axial_tension_kips', 'Axial Tension', 'kips', 10, 0)
#                                     num('bending_my_ft_kips', 'Bending M(y)', 'ft-kips', 10, 0)
#                                     num('collapse_pressure_psi', 'Collapse Press.', 'psi', 50, 0)
                            
#                             # Top Location
#                             with ui.card().classes('p-4 flex-1 min-w-[240px]'):
#                                 ui.label('Top (von Mises)').classes('font-medium text-gray-700 mb-3')
#                                 with ui.column().classes('gap-3'):
#                                     num('von_mises_top_tension_kips', 'Tension', 'kips', 10, 0)
#                                     num('von_mises_top_bending_ft_kips', 'Bending', 'ft-kips', 10, 0)
#                                     num('top_internal_pressure_psi', 'Int. Press.', 'psi', 50, 0)
                            
#                             # Bottom Location
#                             with ui.card().classes('p-4 flex-1 min-w-[240px]'):
#                                 ui.label('Bottom (von Mises)').classes('font-medium text-gray-700 mb-3')
#                                 with ui.column().classes('gap-3'):
#                                     num('von_mises_bottom_tension_kips', 'Tension', 'kips', 10, 0)
#                                     num('von_mises_bottom_bending_ft_kips', 'Bending', 'ft-kips', 10, 0)
#                                     num('von_mises_bottom_pressure_psi', 'Int. Press.', 'psi', 50, 0)

#                             # Hydrostatics
#                             with ui.card().classes('p-4 flex-1 min-w-[240px]'):
#                                 ui.label('Hydrostatics').classes('font-medium text-gray-700 mb-3')
#                                 with ui.column().classes('gap-3'):
#                                     num('internal_mud_ppg', 'Mud Weight', 'ppg', 0.1, 0)
#                                     num('water_depth_ft', 'Water Depth', 'ft', 10, 0)
#                                     num('rsfa', 'RSFa', '', 0.1, 0)

#                     ui.separator()

#                     # Row 3: Analysis Settings
#                     with ui.element('div').classes('mt-6'):
#                         ui.label('ANALYSIS SETTINGS').classes('text-xs font-bold text-gray-500 tracking-wide mb-3')
#                         with ui.row().classes('gap-4 flex-wrap'):
#                             # Analysis Selection
#                             with ui.card().classes('p-4 flex-1 min-w-[280px]'):
#                                 ui.label('Run Analyses').classes('font-medium text-gray-700 mb-3')
#                                 with ui.grid(columns=2).classes('gap-2'):
#                                     self.inputs['run_collapse'] = ui.checkbox(
#                                         'Collapse', 
#                                         value=current_values.get('run_collapse', True) if is_single_edit else True
#                                     )
#                                     self.inputs['run_burst'] = ui.checkbox(
#                                         'Burst',
#                                         value=current_values.get('run_burst', True) if is_single_edit else True
#                                     )
#                                     self.inputs['run_cf_bottom'] = ui.checkbox(
#                                         'CF Bottom',
#                                         value=current_values.get('run_cf_bottom', True) if is_single_edit else True
#                                     )
#                                     self.inputs['run_cf_top'] = ui.checkbox(
#                                         'CF Top',
#                                         value=current_values.get('run_cf_top', True) if is_single_edit else True
#                                     )
#                                     ui.separator().classes('col-span-2 my-1')
#                                     self.inputs['run_cf_sensitivity'] = ui.checkbox(
#                                         'Sensitivity Analysis',
#                                         value=current_values.get('run_cf_sensitivity', False) if is_single_edit else False
#                                     ).classes('text-orange-600 col-span-2')

#                             # Analysis Mode
#                             with ui.card().classes('p-4 flex-1 min-w-[280px]'):
#                                 ui.label('Analysis Mode').classes('font-medium text-gray-700 mb-3')
#                                 mode_value = 'Global' if current_values.get('analysis_mode') == 'global' else 'Local' if is_single_edit else 'Global'
#                                 self.inputs['mode'] = sel('mode', ['Global', 'Local'], 'Mode', mode_value)
#                                 ui.label('Affects window processing method').classes('text-xs text-gray-500 mt-2')

#                 # Footer
#                 with ui.element('div').classes('w-full px-6 py-4 border-t bg-gray-50'):
#                     with ui.row().classes('w-full items-center justify-between'):
#                         with ui.row().classes('gap-2 items-center'):
#                             if not is_single_edit:
#                                 ui.icon('info').classes('text-gray-500')
#                                 ui.label('Only non-empty fields will be updated')\
#                                     .classes('text-sm text-gray-600')
                        
#                         with ui.row().classes('gap-2'):
#                             if is_single_edit:
#                                 ui.button('Reset to Default', on_click=self.reset_fields).props('flat')
                            
#                             ui.button('Cancel', on_click=close_panel).props('flat')
                            
#                             btn_text = 'Apply Changes' if is_single_edit else f'Apply to {len(self.state.selected_items)} Files'
#                             ui.button(
#                                 btn_text,
#                                 icon='save',
#                                 on_click=self.apply_changes
#                             ).props('unelevated').classes('bg-indigo-600')

# app/screens/batch/components/bulk_edit.py
from nicegui import ui
from app.screens.components.preset_manager import show_preset_manager


class BulkEditPanel:
    """Bulk edit panel with auto-populating manufacturer-specific presets."""
    
    def __init__(self, ctx, state, container):
        self.ctx = ctx
        self.state = state
        self.container = container
        self.inputs = {}
        self.selected_model = None
        self.selected_pipe_type = None
        self.selected_joint_type = 'Slick'
        self._last_mode = None
        self._count_label = None

    # def refresh(self):
    #     """Refresh bulk edit panel with smart pre-population."""
    #     self.container.clear()
    #     if not self.state.selected_items:
    #         return
        
    #     # Get current values if single file selected
    #     current_values = {}
    #     is_single_edit = len(self.state.selected_items) == 1
        
     
    #     if is_single_edit:
    #         batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
    #         item_id = list(self.state.selected_items)[0]
    #         item = next((i for i in batch['items'] if i['id'] == item_id), None)
            
    #         if item:
    #             current_values = self.ctx.batch_service.get_item_inputs(
    #                 self.state.batch_id, 
    #                 item_id
    #             )
    #             self.selected_model = current_values.get('config_base_model')
    #             self.selected_pipe_type = current_values.get('config_base_pipe')
    #             self.selected_joint_type = current_values.get('config_base_joint', 'Slick')
    #     else:
    #         self.selected_model = None
    #         self.selected_pipe_type = None
    #         self.selected_joint_type = 'Slick'


    def refresh(self):
        """Refresh bulk edit panel with smart pre-population."""
        count = len(self.state.selected_items)
        
        if count == 0:
            current_mode = 'none'
        elif count == 1:
            current_mode = 'single'
        else:
            current_mode = 'multi'
        
        # Staying in multi-select — just update count, skip full rebuild
        if current_mode == 'multi' and self._last_mode == 'multi' and self._count_label:
            self._count_label.set_text(f'{count} files selected')
            self._last_mode = current_mode
            return
        
        self._last_mode = current_mode
        self._count_label = None
        
        self.container.clear()
        if not self.state.selected_items:
            return
        
        current_values = {}
        is_single_edit = count == 1
        item = None
        
        if is_single_edit:
            item_id = list(self.state.selected_items)[0]
            item = self.ctx.batch_service.get_batch_item(self.state.batch_id, item_id)
            
            if item:
                current_values = self.ctx.batch_service.get_item_inputs(
                    self.state.batch_id, 
                    item_id
                )
                self.selected_model = current_values.get('config_base_model')
                self.selected_pipe_type = current_values.get('config_base_pipe')
                self.selected_joint_type = current_values.get('config_base_joint', 'Slick')
        else:
            self.selected_model = None
            self.selected_pipe_type = None
            self.selected_joint_type = 'Slick'

        def num(key, label, suffix=None, step=None, min_val=None, table_field=False):
            """Create number input with consistent width."""
            # value = current_values.get(key) if is_single_edit else None
            value = None
            if is_single_edit:
                raw_value = current_values.get(key)
                # Only accept actual numbers, reject strings like '-'
                if isinstance(raw_value, (int, float)):
                    value = raw_value
                elif isinstance(raw_value, str) and raw_value not in ('-', '', '-'):
                    try:
                        value = float(raw_value)
                    except (ValueError, TypeError):
                        value = None
                        
            # Table fields get different width
            width = '100px' if table_field else '160px'
            c = ui.number(
                label, 
                value=value,
                suffix=suffix, 
                step=step,
                min=min_val,
                placeholder='-' if not is_single_edit else None
            ).props('outlined dense').style(f'width: {width}')
            self.inputs[key] = c
            return c

        def sel(key, options, label, value=None):
            """Create select input with consistent width."""
            default_value = current_values.get(key) if is_single_edit else value
            c = ui.select(
                options, 
                label=label, 
                value=default_value,
                clearable=True
            ).props('outlined dense').style('width: 160px')
            self.inputs[key] = c
            return c


        def close_panel():
            """Close the panel by clearing selections."""
            print(f"DEBUG close_panel: Before clear, selected_items = {self.state.selected_items}")
            self.state.selected_items.clear()
            self.state.selection_epoch += 1
            print(f"DEBUG close_panel: After clear, selected_items = {self.state.selected_items}")
            self.container.clear()
            
            if hasattr(self.state, 'refresh_callback'):
                self.state.refresh_callback()

     

        with self.container:
            # Card - clean bordered style matching toolbar/stats
            with ui.element('div').classes(
                'w-full bg-white border border-slate-200 rounded-md overflow-hidden'
            ):
                # Header
                with ui.element('div').classes('w-full border-b border-slate-100 px-6 py-4'):
                    with ui.row().classes('items-center justify-between'):
                        with ui.row().classes('items-center gap-3'):
                            with ui.element('div').classes(
                                'w-10 h-10 rounded-lg flex items-center justify-center'
                            ).style('background: #e0f2fe;'):
                                ui.icon('edit_note', size='24px').style('color: #0284c7;')
                            
                            with ui.column().classes('gap-0'):
                                if is_single_edit:
                                    filename = item.get('filename', 'Unknown') if item else 'Unknown'
                                    ui.label('Edit Configuration').classes('text-base font-semibold text-slate-800')
                                    ui.label(filename).classes('text-sm text-slate-500')
                                # else:
                                #     ui.label('Bulk Edit').classes('text-base font-semibold text-slate-800')
                                #     ui.label(f'{len(self.state.selected_items)} files selected').classes('text-sm text-slate-500')

                                else:
                                    ui.label('Bulk Edit').classes('text-base font-semibold text-slate-800')
                                    self._count_label = ui.label(f'{len(self.state.selected_items)} files selected').classes('text-sm text-slate-500')
                        
                        ui.button(icon='close', on_click=close_panel).props('flat round dense').classes('text-slate-400')

                # Main content
                with ui.element('div').classes('flex justify-center py-5'):
                    with ui.element('div').style('padding: 0 90px'):
                        
                        # Configuration Presets - cleaner style
                        with ui.element('div').classes(
                            'bg-slate-50 border border-slate-200 rounded-lg p-4 mb-5'
                        ):
                            with ui.row().classes('w-full items-center justify-between mb-3'):
                                with ui.row().classes('items-center gap-2'):
                                    ui.icon('tune', size='18px').classes('text-slate-500')
                                    ui.label('Configuration Presets').classes('text-sm font-semibold text-slate-700')
                            
                            with ui.row().classes('gap-3 items-center'):
                                dropdown_options = self.ctx.preset_service.get_dropdown_options()
                                print(f"DEBUG DROPDOWN: {dropdown_options}")
                                print(f"DEBUG PRESET SERVICE: {self.ctx.preset_service}")
                                dropdown_value = None
                                if self.selected_model:
                                    dropdown_value = f"mfr:{self.selected_model}"
                                    if dropdown_value not in dropdown_options:
                                        dropdown_options[dropdown_value] = self.selected_model

                                model_select = ui.select(
                                    dropdown_options,
                                    label='Riser Model',
                                    value=dropdown_value,
                                    clearable=True,
                                    on_change=lambda e: self.on_model_change(e.value)
                                ).props('outlined dense').style('width: 180px')
                                
                                pipe_options = self.ctx.preset_service.get_pipe_types(self.selected_model) if self.selected_model else []
                                pipe_type_select = ui.select(
                                    pipe_options,
                                    label='Pipe Type',
                                    value=self.selected_pipe_type,
                                    clearable=True,
                                    on_change=lambda e: self.on_pipe_type_change(e.value)
                                ).props('outlined dense').style('width: 180px')
                                pipe_type_select.visible = bool(self.selected_model)
                                
                                joint_container = ui.element('div').style('width: 140px')

                                if self.selected_pipe_type != 'Main Tube':
                                    joint_container.style('width: 0px; display: none')
                            
                                # Status badge
                                if is_single_edit and current_values.get('config_display'):
                                    with ui.element('div').classes(
                                        'inline-flex items-center gap-2 px-3 py-1.5 rounded-md'
                                    ).style('background: #dcfce7;'):
                                        ui.icon('check_circle', size='16px').style('color: #16a34a;')
                                        status_label = ui.label(current_values['config_display']).classes(
                                            'text-sm font-medium'
                                        ).style('color: #15803d;')
                                else:
                                    status_label = ui.label('').style('display: none')

                                # Manage Presets button
                                ui.button('Manage', icon='settings', on_click=lambda: self.open_preset_manager()
                                ).props('flat dense no-caps').classes('text-slate-500')

                            self.model_select = model_select
                            self.pipe_type_select = pipe_type_select
                            self.joint_container = joint_container
                            self.status_label = status_label
                            self.setup_joint_selector()

                        # =======================================================
                        # ALL INPUT FIELDS BELOW - KEEP UNCHANGED
                        # =======================================================
                        
                        # All fields in one row with increased spacing
                        with ui.row().classes('gap-6 items-start'):
                            # Pipe Dimensions
                            with ui.column().classes('gap-4'):
                                ui.label('Pipe Dimensions').classes('text-sm font-semibold text-gray-700 mb-1')
                                sel('pipe_type', ['Main Tube', 'Choke/Kill Line', 'Booster Line'], 'Pipe Type')
                                num('external_diameter_in', 'External Ø', 'in', 0.125, 0)
                                num('internal_diameter_in', 'Internal Ø', 'in', 0.125, 0)
                                num('nominal_wall_in', 'Wall', 'in', 0.0625, 0)
                            
                            # Corrosion Parameters
                            with ui.column().classes('gap-4'):
                                ui.label('Corrosion Parameters').classes('text-sm font-semibold text-gray-700 mb-1')
                                num('corrosion_rate_lml_mm_per_yr', 'Corr. Rate', 'mm/yr', 0.001, 0)
                                num('years_service', 'Years', 'yr', 0.5, 0)
                                num('s_mm', 'Spacing (s)', 'mm', 0.5, 0)
                                num('start_column', 'Start Col', '', 1, 1)
                            
                            # Collapse Location
                            with ui.column().classes('gap-4'):
                                ui.label('Collapse Location').classes('text-sm font-semibold text-gray-700 mb-1')
                                num('axial_tension_kips', 'Axial Tension', 'kips', 10, 0)
                                num('bending_my_ft_kips', 'Bending M(y)', 'ft-kips', 10, 0)
                                num('collapse_pressure_psi', 'Collapse Press.', 'psi', 50, 0)
                                num('minimum_real_value_mm', 'Min Real Value', 'mm', 0, 0)
                            
                            # Von Mises Table
                            with ui.element('div'):
                                ui.label('Von Mises Loads').classes('text-sm font-semibold text-gray-700 mb-1')
                                with ui.element('div').style('margin-top: 18px'):
                                    with ui.element('div').classes('border border-gray-200 rounded-lg overflow-hidden').style('width: fit-content'):
                                        with ui.row().classes('bg-gray-50 px-2 py-2 gap-2 items-center').style('height: 40px'):
                                            ui.label('Location').classes('text-xs font-medium text-gray-600').style('width: 80px')
                                            ui.label('Top').classes('text-xs font-medium text-gray-600 text-center').style('width: 120px')
                                            ui.label('Bottom').classes('text-xs font-medium text-gray-600 text-center').style('width: 120px')
                                        
                                        with ui.row().classes('px-2 py-2 border-t items-center gap-2'):
                                            ui.label('Tension').classes('text-sm text-gray-700').style('width: 80px')
                                            with ui.element('div').style('width: 120px'):
                                                num('von_mises_top_tension_kips', '', 'kips', 10, 0, table_field=True).style('width: 120px !important')
                                            with ui.element('div').style('width: 120px'):
                                                num('von_mises_bottom_tension_kips', '', 'kips', 10, 0, table_field=True).style('width: 120px !important')
                                        
                                        with ui.row().classes('px-2 py-2 border-t items-center gap-2'):
                                            ui.label('Bending').classes('text-sm text-gray-700').style('width: 80px')
                                            with ui.element('div').style('width: 120px'):
                                                num('von_mises_top_bending_ft_kips', '', 'ft-kips', 10, 0, table_field=True).style('width: 120px !important')
                                            with ui.element('div').style('width: 120px'):
                                                num('von_mises_bottom_bending_ft_kips', '', 'ft-kips', 10, 0, table_field=True).style('width: 120px !important')
                                        
                                        # with ui.row().classes('px-2 py-2 border-t items-center gap-2'):
                                        #     ui.label('Int. Press.').classes('text-sm text-gray-700').style('width: 80px')
                                        #     with ui.element('div').style('width: 120px'):
                                        #         num('top_internal_pressure_psi', '', 'psi', 50, 0, table_field=True).style('width: 120px !important')
                                        #     with ui.element('div').style('width: 120px'):
                                        #         num('von_mises_bottom_pressure_psi', '', 'psi', 50, 0, table_field=True).style('width: 120px !important')
                                        with ui.row().classes('px-2 py-2 border-t items-center gap-2'):
                                            ui.label('Int. Press.').classes('text-sm text-gray-700').style('width: 80px')
                                            with ui.element('div').style('width: 120px'):
                                                num('von_mises_top_pressure_psi', '', 'psi', 50, 0, table_field=True).style('width: 120px !important')
                                            with ui.element('div').style('width: 120px'):
                                                num('von_mises_bottom_pressure_psi', '', 'psi', 50, 0, table_field=True).style('width: 120px !important')

                            # Analysis Settings
                            with ui.column().classes('gap-2'):
                                ui.label('Analysis Settings').classes('text-sm font-semibold text-gray-700 mb-1')
                                
                                with ui.element('div').classes('border border-gray-200 bg-gray-50 rounded-lg p-3').style('width: 260px; margin-top: 5px'):
                                    with ui.element('div').classes('grid grid-cols-2 gap-x-4 gap-y-1 mb-3'):
                                        self.inputs['run_collapse'] = ui.checkbox(
                                            'Collapse', 
                                            value=current_values.get('run_collapse', True) if is_single_edit else True
                                        )
                                        self.inputs['run_burst'] = ui.checkbox(
                                            'Burst',
                                            value=current_values.get('run_burst', True) if is_single_edit else True
                                        )
                                        self.inputs['run_cf_bottom'] = ui.checkbox(
                                            'CF Bottom',
                                            value=current_values.get('run_cf_bottom', True) if is_single_edit else True
                                        )
                                        self.inputs['run_cf_top'] = ui.checkbox(
                                            'CF Top',
                                            value=current_values.get('run_cf_top', True) if is_single_edit else True
                                        )
                                    
                                    ui.separator().classes('mb-1')
                                    
                                    with ui.element('div').classes('mt-1 mb-1'):
                                        self.inputs['run_cf_sensitivity'] = ui.checkbox(
                                            'Sensitivity Analysis',
                                            value=current_values.get('run_cf_sensitivity', False) if is_single_edit else False
                                        ).classes('text-orange-600')
                                    
                                    self.inputs['mode'] = ui.select(
                                        ['Global'], 
                                        label='Analysis Mode',
                                        value='Global'
                                    ).props('outlined dense disable').style('width: 160px; margin-left: 10px; margin-bottom: 3px')
                                                
                        # Hidden fields
                        with ui.element('div').style('display: none'):
                            num('yield_capacity_psi', 'Yield', 'psi', 1000, 0)
                            num('internal_mud_ppg', 'Mud', 'ppg', 0.1, 0)
                            num('water_depth_ft', 'Depth', 'ft', 10, 0)
                            num('rsfa', 'RSFa', '', 0.1, 0)
                        # with ui.element('div').style('display: none'):
                        #     num('yield_capacity_psi', 'Yield', 'psi', 1000, 0)
                        #     num('allowable_stress_psi', 'Allowable', 'psi', 1000, 0)
                        #     num('weld_efficiency_ec', 'Weld Eff', '', 0.01, 0)
                        #     num('internal_mud_ppg', 'Mud', 'ppg', 0.1, 0)
                        #     num('water_depth_ft', 'Depth', 'ft', 10, 0)
                        #     num('top_internal_pressure_psi', 'Top Int Press', 'psi', 50, 0)
                        #     num('rsfa', 'RSFa', '', 0.1, 0)

                # Footer - cleaner style
                with ui.element('div').classes('w-full border-t border-slate-100 px-6 py-4'):
                    with ui.row().classes('items-center justify-between'):
                        # Left side
                        if is_single_edit:
                            ui.button('Reset', icon='refresh', on_click=self.reset_fields).props(
                                'flat no-caps'
                            ).classes('text-slate-500')
                        else:
                            ui.element('div')
                        
                        # Right side
                        with ui.row().classes('gap-4'):
                            ui.button('Cancel', on_click=close_panel).props(
                                'flat no-caps'
                            ).classes('text-slate-500')
                            
                            ui.button('Apply Changes', icon='check', on_click=self.apply_changes).props(
                                'unelevated no-caps'
                            ).classes('bg-blue-600 text-white px-5')
    
    def open_preset_manager(self):
        """Example: Open preset manager from BulkEditPanel."""
        from app.screens.components.preset_manager import show_preset_manager
        
        def apply_preset_to_form(preset):
            """Apply preset to bulk edit form fields."""
            preset_values = preset['inputs']
            
            # Update dropdowns
            if preset.get('manufacturer'):
                self.selected_model = preset['manufacturer']
                self.model_select.set_value(preset['manufacturer'])
            
            if preset.get('pipe_type'):
                self.selected_pipe_type = preset['pipe_type']
                self.pipe_type_select.set_value(preset['pipe_type'])
                self.pipe_type_select.set_visibility(True)
            
            if preset.get('joint_type'):
                self.selected_joint_type = preset['joint_type']
                self.setup_joint_selector()
            
            # Apply values to input fields
            for key, value in preset_values.items():
                if key in self.inputs:
                    widget = self.inputs[key]
                    if hasattr(widget, 'set_value'):
                        widget.set_value(value)
            
            # Update status
            config_desc = f"{preset.get('manufacturer', '')} - {preset.get('pipe_type', '')}"
            if preset.get('joint_type'):
                config_desc += f" ({preset['joint_type']})"
            self.status_label.set_text(f'OK Loaded: {config_desc}')
        
        def get_current_form_values():
            """Collect current form values."""
            values = {}
            for key, widget in self.inputs.items():
                if hasattr(widget, 'value') and widget.value is not None:
                    values[key] = widget.value
            return values
        
        show_preset_manager(
            ctx=self.ctx,
            on_apply=apply_preset_to_form,
            current_inputs=get_current_form_values(),
            batch_context={
                'batch_id': self.state.batch_id,
                'selected_items': self.state.selected_items
            }
        )

    def setup_joint_selector(self):
        """Setup the joint type selector, only visible for Main Tube."""
        self.joint_container.clear()
        
        # Check if current pipe type requires joint selection
        # if self.selected_pipe_type and requires_joint_selection(self.selected_pipe_type):
        #     with self.joint_container:
        #         self.joint_select = ui.select(
        #             get_joint_types(),
        if self.selected_pipe_type and self.ctx.preset_service.requires_joint_selection(self.selected_pipe_type):
            with self.joint_container:
                self.joint_select = ui.select(
                    self.ctx.preset_service.get_joint_types(
                        self.selected_model,
                        self.selected_pipe_type
                    ),
                    label='Joint Type',
                    value=self.selected_joint_type,
                    on_change=lambda e: self.on_joint_type_change(e.value)
                ).props('outlined dense').classes('w-full')
        else:
            self.joint_select = None


    def on_model_change(self, value):
        """Handle manufacturer model or favorite preset selection."""
        if not value:
            self.selected_model = None
            self.selected_pipe_type = None
            self.pipe_type_select.visible = False
            self.joint_container.style('width: 0px; display: none')
            self.status_label.set_text('')
            return
        
        # Handle favorite preset selection
        if value.startswith('fav:'):
            preset_id = value[4:]
            preset = self.ctx.preset_service.get_preset(preset_id)
            if not preset:
                return
            
            # Set selections from preset
            self.selected_model = preset.get('manufacturer')
            self.selected_pipe_type = preset.get('pipe_type')
            self.selected_joint_type = preset.get('joint_type') or 'Slick'
            
            # Update pipe type dropdown
            pipe_options = self.ctx.preset_service.get_pipe_types(self.selected_model)
            if pipe_options:
                self.pipe_type_select.set_options(pipe_options)
                self.pipe_type_select.set_value(self.selected_pipe_type)
            self.pipe_type_select.visible = True
            
            # Update joint visibility
            if self.selected_pipe_type == 'Main Tube':
                self.joint_container.style('width: 140px; display: block')
                self.setup_joint_selector()
            else:
                self.joint_container.style('width: 0px; display: none')
            
            # Reuse existing auto_populate - it does the rest
            self.auto_populate_fields()
            return
        
        # Handle manufacturer selection (strip mfr: prefix if present)
        model = value[4:] if value.startswith('mfr:') else value
        self.selected_model = model
        self.pipe_type_select.visible = True
        
        if not self.ctx.preset_service.has_presets(model):
            self.status_label.set_text(f'{model} presets not configured yet')
            return
        
        available_types = self.ctx.preset_service.get_pipe_types(model)
        if available_types:
            self.pipe_type_select.set_options(available_types)
            self.selected_pipe_type = None
            self.pipe_type_select.set_value(None)
        
        self.joint_container.style('width: 0px; display: none')
        self.status_label.set_text('')

    def on_pipe_type_change(self, pipe_type):
        """Handle pipe type selection change - auto-populate immediately."""
        self.selected_pipe_type = pipe_type
        # Update joint container visibility based on pipe type
        if pipe_type == 'Main Tube':
            self.joint_container.style('width: 140px; display: block')
        else:
            self.joint_container.style('width: 0px; display: none')
            
        self.setup_joint_selector()
        self.auto_populate_fields()

    def on_joint_type_change(self, joint_type):
        """Handle joint type selection - auto-populate immediately."""
        self.selected_joint_type = joint_type
        self.auto_populate_fields()

    def auto_populate_fields(self):
        """Automatically populate fields based on current selections."""
        if not self.selected_model or not self.selected_pipe_type:
            return
        
        # Get joint type if needed
        

        joint_type = self.selected_joint_type if self.ctx.preset_service.requires_joint_selection(self.selected_pipe_type) else None

        # Get preset from database
        preset = self.ctx.preset_service.get_preset_by_config(
            self.selected_model, 
            self.selected_pipe_type, 
            joint_type
        )

        if not preset:
            self.status_label.set_text(f'No preset for {self.selected_model} - {self.selected_pipe_type}')
            return

        preset_values = preset['inputs']

        # Record usage
        self.ctx.preset_service.record_usage(preset['id'])
        
        # Store the pipe type directly - no more mapping needed
        preset_values['pipe_type'] = self.selected_pipe_type  
        if joint_type:
            preset_values['joint_type'] = joint_type
        
        # Apply values to all input fields
        applied_count = 0
        for key, value in preset_values.items():
            if key in self.inputs:
                widget = self.inputs[key]
                if hasattr(widget, 'set_value'):
                    widget.set_value(value)
                elif hasattr(widget, 'value'):
                    widget.value = value
                applied_count += 1
        
        # Update status
        config_desc = f"{self.selected_model} - {self.selected_pipe_type}"
        if joint_type:
            config_desc += f" ({joint_type})"
        self.status_label.set_text(f'OK Loaded: {config_desc}')
        
        # Flash effect on fields to show they've been updated
        ui.run_javascript('''
            document.querySelectorAll('.q-field--outlined').forEach(el => {
                el.style.transition = 'background-color 0.3s';
                el.style.backgroundColor = '#e0f2fe';
                setTimeout(() => {
                    el.style.backgroundColor = '';
                }, 500);
            });
        ''')

    def reset_fields(self):
        """Reset all fields to empty/default values."""
        for key, widget in self.inputs.items():
            if hasattr(widget, 'set_value'):
                widget.set_value(None)
            elif hasattr(widget, 'value'):
                if isinstance(widget.value, bool):
                    widget.value = True if 'run_' in key and 'sensitivity' not in key else False
                else:
                    widget.value = None
        
        self.status_label.set_text('Fields reset')


    
    def apply_changes(self):
        """Apply bulk changes to selected items."""
        updates = {}
        
        # Collect all changed values
        for key, widget in self.inputs.items():
            if hasattr(widget, 'value') and widget.value is not None and widget.value != '':
                updates[key] = widget.value
        
        if not updates:
            ui.notify('No changes to apply', type='warning')
            return
        
        # Add configuration metadata
        
        if self.selected_model and self.selected_pipe_type:
            # ✅ Check if values differ from original preset
            # joint_type = self.selected_joint_type if self.selected_pipe_type == 'Main Tube' else None
            # original_preset = get_preset(self.selected_model, self.selected_pipe_type, joint_type)

            joint_type = self.selected_joint_type if self.selected_pipe_type == 'Main Tube' else None

            # Get original preset from database for comparison
            original_preset_record = self.ctx.preset_service.get_preset_by_config(
                self.selected_model, 
                self.selected_pipe_type, 
                joint_type
            )
            original_preset = original_preset_record['inputs'] if original_preset_record else None
            
            # Compare updates with original preset to detect modifications
            is_modified = False
            if original_preset:
                for key, new_value in updates.items():
                    original_value = original_preset.get(key)
                    if original_value is not None:
                        # Compare values (handle floats with tolerance)
                        if isinstance(original_value, (int, float)) and isinstance(new_value, (int, float)):
                            if abs(original_value - new_value) > 0.001:
                                is_modified = True
                                break
                        elif original_value != new_value:
                            is_modified = True
                            break
            
            updates['config_base_model'] = self.selected_model
            updates['config_base_pipe'] = self.selected_pipe_type
            updates['config_base_joint'] = joint_type
            updates['config_is_modified'] = is_modified  # ✅ Now correctly set
            
            config_display = f"{self.selected_model} - {self.selected_pipe_type}"
            if joint_type and self.selected_pipe_type == 'Main Tube':
                config_display += f" ({joint_type})"
            if is_modified:
                config_display += " [Modified]"
            updates['config_display'] = config_display
        
    

        batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
        modified_count = 0
        
        for item_id in self.state.selected_items:
            item = next((i for i in batch['items'] if i['id'] == item_id), None)
            if item:
                # Get item's current inputs
                current_inputs = self.ctx.batch_service.get_item_inputs(self.state.batch_id, item_id)
                
                # Build item-specific updates (copy to avoid mutating shared dict)
                item_updates = dict(updates)
                
                # If no configuration selected in bulk edit, preserve existing config metadata
                if not self.selected_model and current_inputs.get('config_base_model'):
                    item_updates['config_base_model'] = current_inputs['config_base_model']
                    item_updates['config_base_pipe'] = current_inputs['config_base_pipe']
                    item_updates['config_base_joint'] = current_inputs.get('config_base_joint')
                    item_updates['config_is_modified'] = True
                    base_display = current_inputs.get('config_display', 'Custom').replace(' [Modified]', '')
                    item_updates['config_display'] = f"{base_display} [Modified]"
                
                # Check if values actually changed
                has_changes = any(current_inputs.get(k) != v for k, v in item_updates.items())
                
                if has_changes:
                    # Update item's inputs directly
                    self.ctx.batch_service.update_item_inputs(
                        self.state.batch_id, item_id, item_updates
                    )
                    
                    # Reset status to pending
                    if item['status'] in ['complete', 'error']:
                        self.ctx.batch_service.update_item_status(self.state.batch_id, item_id, 'pending')
                    
                    modified_count += 1
        
        if modified_count > 0:
            ui.notify(f'Updated {modified_count} files - marked for reprocessing', type='positive')
        else:
            ui.notify('No changes were needed', type='info')
        
        # Clear selection and refresh
        print(f"DEBUG apply_changes: Before clear, selected_items = {self.state.selected_items}")
        self.state.selected_items.clear()
        self.state.selection_epoch += 1
        print(f"DEBUG apply_changes: After clear, selected_items = {self.state.selected_items}")
        self.container.clear()
        
        if hasattr(self.state, 'refresh_callback'):
            self.state.refresh_callback()


