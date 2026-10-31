# app/screens/components/preset_manager.py
"""
Preset Manager - Define and manage riser model presets
Uses right panel for all forms, no dialogs
"""

from nicegui import ui
from typing import Callable, Optional, Dict


def show_preset_manager(ctx, on_apply: Callable[[Dict], None] = None,
                        batch_context: Optional[Dict] = None,
                        current_inputs: Optional[Dict] = None):
    """Show the preset manager dialog."""
    PresetManager(ctx, on_apply, batch_context, current_inputs).show()


class PresetManager:
    """Two-panel preset manager."""
    
    def __init__(self, ctx, on_apply=None, batch_context=None, current_inputs=None):
        self.ctx = ctx
        self.on_apply = on_apply
        self.batch_context = batch_context
        self.current_inputs = current_inputs
        
        self.dialog = None
        self.list_container = None
        self.detail_container = None
        self.selected_preset = None
        self.fields = {}
        
        # Mode: 'empty', 'edit', 'new_model', 'new_config'
        self.mode = 'empty'
        self.new_config_manufacturer = None
    
    def show(self):
        """Show dialog."""
        with ui.dialog() as self.dialog:
            with ui.card().style('width: 1050px; max-width: 95vw; height: 650px; padding: 0;'):
                # Simple header
                with ui.row().classes('w-full items-center justify-between px-6 py-4 border-b'):
                    ui.label('Preset Manager').classes('text-lg font-semibold')
                    with ui.row().classes('gap-2'):
                        ui.button('Add Riser Model', icon='add',
                            on_click=self._show_new_model_form
                        ).props('outline')
                        ui.button(icon='close', on_click=self.dialog.close
                        ).props('flat round dense')
                
                # Two-panel layout
                with ui.row().classes('w-full').style('height: calc(100% - 65px);'):
                    # Left panel
                    with ui.column().classes('h-full border-r').style('width: 280px; flex-shrink: 0;'):
                        self._build_left_panel()
                    
                    # Right panel
                    self.detail_container = ui.column().classes('flex-1 h-full')
                    self._show_empty_state()
        
        self.dialog.open()
    
    def _build_left_panel(self):
        """Build left panel."""
        with ui.scroll_area().classes('w-full h-full'):
            self.list_container = ui.column().classes('w-full p-2 gap-1')
            self._refresh_list()
    
    def _refresh_list(self):
        """Refresh riser model list."""
        self.list_container.clear()
        
        presets = self.ctx.preset_service.list_presets()
        
        grouped = {}
        for p in presets:
            model = p.get('manufacturer')
            if model:
                grouped.setdefault(model, []).append(p)
        
        with self.list_container:
            if not grouped:
                with ui.column().classes('items-center py-8'):
                    ui.icon('folder_open', size='48px').classes('text-gray-300')
                    ui.label('No riser models').classes('text-gray-400 text-sm')
                return
            
            order = ['MR-6', 'HMF', 'FT-H']
            for model in order:
                if model in grouped:
                    self._render_riser_model(model, grouped[model])
            
            for model in sorted(grouped.keys()):
                if model not in order:
                    self._render_riser_model(model, grouped[model], is_custom=True)
    
    def _render_riser_model(self, name: str, presets: list, is_custom: bool = False):
        """Render a riser model."""
        is_fav = self.ctx.preset_service.is_manufacturer_favorite(name)
        
        with ui.card().classes('w-full mb-2').props('flat bordered'):
            with ui.row().classes('w-full items-center px-3 py-2 bg-gray-50'):
                ui.icon('precision_manufacturing', size='18px').classes('text-gray-500')
                ui.label(name).classes('font-medium flex-1 text-sm')
                
                ui.button(
                    icon='star' if is_fav else 'star_border',
                    on_click=lambda m=name: self._toggle_star(m)
                ).props('flat round dense size=xs').classes(
                    'text-yellow-500' if is_fav else 'text-gray-300'
                )
                
                if is_custom:
                    ui.button(icon='delete_outline',
                        on_click=lambda m=name: self._delete_riser_model(m)
                    ).props('flat round dense size=xs').classes('text-gray-400')
            
            with ui.column().classes('w-full'):
                sorted_presets = sorted(presets, key=lambda p: (
                    0 if p.get('pipe_type') == 'Main Tube' else 1,
                    p.get('joint_type', '') or ''
                ))
                
                for preset in sorted_presets:
                    self._render_config_row(preset)
                
                if is_custom:
                    # Check if can add more configs
                    existing = {(p.get('pipe_type'), p.get('joint_type')) for p in presets}
                    all_configs = [
                        ('Main Tube', 'Slick'), ('Main Tube', 'Buoyant'),
                        ('Choke/Kill Line', None), ('Booster Line', None),
                    ]
                    if any(c not in existing for c in all_configs):
                        with ui.row().classes('w-full px-3 py-2 border-t'):
                            ui.button('Add Configuration', icon='add',
                                on_click=lambda m=name: self._show_new_config_form(m)
                            ).props('flat dense size=sm').classes('text-primary')
    
    def _render_config_row(self, preset: Dict):
        """Render config row."""
        is_selected = self.selected_preset and self.selected_preset['id'] == preset['id']
        bg_class = 'bg-blue-50' if is_selected else 'hover:bg-gray-50'
        
        with ui.row().classes(
            f'w-full px-3 py-2 items-center cursor-pointer border-t {bg_class}'
        ).on('click', lambda p=preset: self._select_preset(p)):
            with ui.column().classes('flex-1 gap-0'):
                ui.label(preset.get('pipe_type', '-')).classes(
                    f'text-sm {"font-medium text-blue-700" if is_selected else ""}'
                )
                if preset.get('joint_type'):
                    ui.label(preset['joint_type']).classes('text-xs text-gray-500')
            
            inputs = preset.get('inputs', {})
            wall = inputs.get('nominal_wall_in')
            if wall:
                ui.label(f'{wall:.3f}"').classes('text-xs text-gray-400')
            
            ui.icon('chevron_right', size='18px').classes(
                'text-blue-500' if is_selected else 'text-gray-300'
            )
    
    def _toggle_star(self, manufacturer: str):
        """Toggle favorite."""
        self.ctx.preset_service.toggle_manufacturer_favorite(manufacturer)
        self._refresh_list()
    
    def _select_preset(self, preset: Dict):
        """Select preset for editing."""
        self.selected_preset = preset
        self.mode = 'edit'
        self._refresh_list()
        self._show_edit_form()
    
    # ===============================================================
    # RIGHT PANEL VIEWS
    # ===============================================================
    
    def _show_empty_state(self):
        """Empty state."""
        self.detail_container.clear()
        self.mode = 'empty'
        self.selected_preset = None
        
        with self.detail_container:
            with ui.column().classes('items-center justify-center h-full'):
                ui.icon('touch_app', size='64px').classes('text-gray-200')
                ui.label('Select a configuration').classes('text-lg text-gray-400 mt-4')
                ui.label('Click on a configuration to view and edit').classes('text-sm text-gray-300')
    
    def _show_edit_form(self):
        """Show edit form for selected preset."""
        self.detail_container.clear()
        self.fields = {}
        
        preset = self.selected_preset
        inputs = preset.get('inputs', {})
        
        with self.detail_container:
            # Header
            with ui.row().classes('w-full items-center px-6 py-4 border-b'):
                ui.label(preset.get('manufacturer', '')).classes('text-lg font-semibold')
                ui.badge(preset.get('pipe_type', ''), color='primary').props('outline').classes('ml-3')
                if preset.get('joint_type'):
                    ui.badge(preset['joint_type'], color='grey').props('outline')
            
            # Fields
            with ui.scroll_area().classes('flex-1'):
                with ui.column().classes('p-6'):
                    self._build_fields(inputs)
            
            # Footer
            with ui.row().classes('w-full items-center justify-between px-6 py-3 border-t'):
                if not preset.get('is_system'):
                    ui.button('Delete', icon='delete',
                        on_click=self._delete_selected
                    ).props('flat color=negative size=md')
                else:
                    ui.element('div')
                
                ui.button('Save Changes', icon='save',
                    on_click=self._save_edit
                ).props('unelevated color=primary size=md')
    
    def _show_new_model_form(self):
        """Show form to create new riser model."""
        self.detail_container.clear()
        self.fields = {}
        self.mode = 'new_model'
        self.selected_preset = None
        self._refresh_list()
        
        with self.detail_container:
            # Header
            with ui.row().classes('w-full items-center px-6 py-4 border-b'):
                ui.label('New Riser Model').classes('text-lg font-semibold')
            
            with ui.scroll_area().classes('flex-1'):
                with ui.column().classes('p-6 gap-6'):
                    # Name input
                    self.fields['model_name'] = ui.input(
                        'Riser Model Name',
                        placeholder='e.g., Cameron DL'
                    ).props('outlined dense').style('width: 300px')
                    
                    # Config selector
                    ui.label('Configuration').classes('text-sm font-semibold text-gray-700 mt-2')
                    self.fields['config_type'] = ui.select(
                        {
                            'mt_slick': 'Main Tube - Slick',
                            'mt_buoyant': 'Main Tube - Buoyant',
                            'ck': 'Choke/Kill Line',
                            'booster': 'Booster Line',
                        },
                        label='Start with',
                        value='mt_slick'
                    ).props('outlined dense').style('width: 300px')
                    
                    ui.label('You can add more configurations later.').classes('text-xs text-gray-400 -mt-2')
                    
                    ui.separator()
                    
                    # Fields
                    self._build_fields({})
            
            # Footer
            with ui.row().classes('w-full items-center justify-between px-6 py-3 border-t'):
                ui.button('Cancel', on_click=self._show_empty_state).props('flat size=md')
                ui.button('Create Riser Model', icon='check',
                    on_click=self._save_new_model
                ).props('unelevated color=primary size=md')
    
    def _show_new_config_form(self, manufacturer: str):
        """Show form to add config to existing riser model."""
        self.detail_container.clear()
        self.fields = {}
        self.mode = 'new_config'
        self.new_config_manufacturer = manufacturer
        self.selected_preset = None
        self._refresh_list()
        
        # Get available configs
        existing = self.ctx.preset_service.list_presets(manufacturer=manufacturer)
        existing_configs = {(p.get('pipe_type'), p.get('joint_type')) for p in existing}
        
        all_configs = [
            ('Main Tube', 'Slick', 'mt_slick'),
            ('Main Tube', 'Buoyant', 'mt_buoyant'),
            ('Choke/Kill Line', None, 'ck'),
            ('Booster Line', None, 'booster'),
        ]
        available = [(p, j, k) for p, j, k in all_configs if (p, j) not in existing_configs]
        
        with self.detail_container:
            # Header
            with ui.row().classes('w-full items-center px-6 py-4 border-b'):
                ui.label(f'Add Configuration - {manufacturer}').classes('text-lg font-semibold')
            
            with ui.scroll_area().classes('flex-1'):
                with ui.column().classes('p-6 gap-6'):
                    # Config selector
                    options = {}
                    for pipe, joint, key in available:
                        label = pipe + (f" - {joint}" if joint else "")
                        options[key] = label
                    
                    self.fields['config_type'] = ui.select(
                        options,
                        label='Configuration',
                        value=list(options.keys())[0] if options else None
                    ).props('outlined dense').style('width: 300px')
                    
                    ui.separator()
                    
                    # Fields
                    self._build_fields({})
            
            # Footer
            with ui.row().classes('w-full items-center justify-between px-6 py-3 border-t'):
                ui.button('Cancel', on_click=self._show_empty_state).props('flat size=md')
                ui.button('Add Configuration', icon='check',
                    on_click=self._save_new_config
                ).props('unelevated color=primary size=md')
    
    def _build_fields(self, inputs: dict):
        """Build input fields matching bulk_edit layout."""
        with ui.row().classes('gap-6 items-start'):
            # Pipe Dimensions
            with ui.column().classes('gap-3'):
                ui.label('Pipe Dimensions').classes('text-sm font-semibold text-gray-700')
                self.fields['external_diameter_in'] = ui.number(
                    'External Ø', suffix='in', value=inputs.get('external_diameter_in')
                ).props('outlined dense').style('width: 160px')
                self.fields['internal_diameter_in'] = ui.number(
                    'Internal Ø', suffix='in', value=inputs.get('internal_diameter_in')
                ).props('outlined dense').style('width: 160px')
                self.fields['nominal_wall_in'] = ui.number(
                    'Wall', suffix='in', value=inputs.get('nominal_wall_in')
                ).props('outlined dense').style('width: 160px')
            
            # Corrosion Parameters
            with ui.column().classes('gap-3'):
                ui.label('Corrosion Parameters').classes('text-sm font-semibold text-gray-700')
                self.fields['corrosion_rate_lml_mm_per_yr'] = ui.number(
                    'Corr. Rate', suffix='mm/yr', value=inputs.get('corrosion_rate_lml_mm_per_yr')
                ).props('outlined dense').style('width: 160px')
                self.fields['years_service'] = ui.number(
                    'Years', suffix='yr', value=inputs.get('years_service')
                ).props('outlined dense').style('width: 160px')
                self.fields['s_mm'] = ui.number(
                    'Spacing (s)', suffix='mm', value=inputs.get('s_mm')
                ).props('outlined dense').style('width: 160px')
                self.fields['start_column'] = ui.number(
                    'Start Col', value=inputs.get('start_column')
                ).props('outlined dense').style('width: 160px')
            
            # Collapse Location
            with ui.column().classes('gap-3'):
                ui.label('Collapse Location').classes('text-sm font-semibold text-gray-700')
                self.fields['axial_tension_kips'] = ui.number(
                    'Axial Tension', suffix='kips', value=inputs.get('axial_tension_kips')
                ).props('outlined dense').style('width: 160px')
                self.fields['bending_my_ft_kips'] = ui.number(
                    'Bending M(y)', suffix='ft-kips', value=inputs.get('bending_my_ft_kips')
                ).props('outlined dense').style('width: 160px')
                self.fields['collapse_pressure_psi'] = ui.number(
                    'Collapse Press.', suffix='psi', value=inputs.get('collapse_pressure_psi')
                ).props('outlined dense').style('width: 160px')
                self.fields['minimum_real_value_mm'] = ui.number(
                    'Min Real Value', suffix='mm', value=inputs.get('minimum_real_value_mm')
                ).props('outlined dense').style('width: 160px')
                self.fields['upper_reading_limit'] = ui.number(
                    'Upper Reading Limit', suffix='x nominal', value=inputs.get('upper_reading_limit', 1.2),
                    min=1.0, step=0.05
                ).props('outlined dense').style('width: 160px')
        
        # Von Mises Table
        ui.label('Von Mises Loads').classes('text-sm font-semibold text-gray-700 mt-6')
        with ui.element('div').classes('border rounded-lg overflow-hidden').style('width: fit-content'):
            # Header
            with ui.row().classes('bg-gray-50 px-3 py-2 gap-4'):
                ui.label('Location').classes('text-xs font-medium text-gray-500').style('width: 80px')
                ui.label('Top').classes('text-xs font-medium text-gray-500').style('width: 140px')
                ui.label('Bottom').classes('text-xs font-medium text-gray-500').style('width: 140px')
            
            # Tension
            with ui.row().classes('px-3 py-2 border-t items-center gap-4'):
                ui.label('Tension').classes('text-sm text-gray-600').style('width: 80px')
                self.fields['von_mises_top_tension_kips'] = ui.number(
                    '', suffix='kips', value=inputs.get('von_mises_top_tension_kips')
                ).props('outlined dense').style('width: 140px')
                self.fields['von_mises_bottom_tension_kips'] = ui.number(
                    '', suffix='kips', value=inputs.get('von_mises_bottom_tension_kips')
                ).props('outlined dense').style('width: 140px')
            
            # Bending
            with ui.row().classes('px-3 py-2 border-t items-center gap-4'):
                ui.label('Bending').classes('text-sm text-gray-600').style('width: 80px')
                self.fields['von_mises_top_bending_ft_kips'] = ui.number(
                    '', suffix='ft-kips', value=inputs.get('von_mises_top_bending_ft_kips')
                ).props('outlined dense').style('width: 140px')
                self.fields['von_mises_bottom_bending_ft_kips'] = ui.number(
                    '', suffix='ft-kips', value=inputs.get('von_mises_bottom_bending_ft_kips')
                ).props('outlined dense').style('width: 140px')
            
            # Int. Press.
            with ui.row().classes('px-3 py-2 border-t items-center gap-4'):
                ui.label('Int. Press.').classes('text-sm text-gray-600').style('width: 80px')
                self.fields['von_mises_top_pressure_psi'] = ui.number(
                    '', suffix='psi', value=inputs.get('von_mises_top_pressure_psi')
                ).props('outlined dense').style('width: 140px')
                self.fields['von_mises_bottom_pressure_psi'] = ui.number(
                    '', suffix='psi', value=inputs.get('von_mises_bottom_pressure_psi')
                ).props('outlined dense').style('width: 140px')
    
    def _collect_inputs(self) -> dict:
        """Collect input values from fields."""
        input_keys = [
            'external_diameter_in', 'internal_diameter_in', 'nominal_wall_in',
            'corrosion_rate_lml_mm_per_yr', 'years_service', 's_mm', 'start_column',
            'axial_tension_kips', 'bending_my_ft_kips', 'collapse_pressure_psi', 'minimum_real_value_mm', 'upper_reading_limit',
            'von_mises_top_tension_kips', 'von_mises_bottom_tension_kips',
            'von_mises_top_bending_ft_kips', 'von_mises_bottom_bending_ft_kips',
            'von_mises_top_pressure_psi', 'von_mises_bottom_pressure_psi',
        ]
        inputs = {}
        for key in input_keys:
            if key in self.fields and self.fields[key].value is not None:
                inputs[key] = self.fields[key].value
        return inputs
    
    # ===============================================================
    # SAVE ACTIONS
    # ===============================================================
    
    def _save_edit(self):
        """Save edits to existing preset."""
        if not self.selected_preset:
            return
        
        inputs = self._collect_inputs()
        self.ctx.preset_service.update_preset(self.selected_preset['id'], {'inputs': inputs})
        ui.notify('Saved', type='positive')
        
        self.selected_preset = self.ctx.preset_service.get_preset(self.selected_preset['id'])
        self._refresh_list()
    
    def _save_new_model(self):
        """Save new riser model."""
        name = self.fields.get('model_name')
        if not name or not name.value or not name.value.strip():
            ui.notify('Enter a name', type='warning')
            return
        
        name = name.value.strip()
        
        if self.ctx.preset_service.has_presets(name):
            ui.notify(f'{name} already exists', type='warning')
            return
        
        config_key = self.fields['config_type'].value
        config_map = {
            'mt_slick': ('Main Tube', 'Slick'),
            'mt_buoyant': ('Main Tube', 'Buoyant'),
            'ck': ('Choke/Kill Line', None),
            'booster': ('Booster Line', None),
        }
        pipe_type, joint_type = config_map[config_key]
        
        inputs = self._collect_inputs()
        if not inputs:
            ui.notify('Enter at least one value', type='warning')
            return
        
        preset_name = f"{name} - {pipe_type}"
        if joint_type:
            preset_name += f" ({joint_type})"
        
        self.ctx.preset_service.create_preset(
            name=preset_name,
            inputs=inputs,
            category='Custom',
            manufacturer=name,
            pipe_type=pipe_type,
            joint_type=joint_type
        )
        
        ui.notify(f'Created {name}', type='positive')
        self._refresh_list()
        self._show_empty_state()
    
    def _save_new_config(self):
        """Save new configuration."""
        config_key = self.fields['config_type'].value
        if not config_key:
            ui.notify('Select a configuration', type='warning')
            return
        
        config_map = {
            'mt_slick': ('Main Tube', 'Slick'),
            'mt_buoyant': ('Main Tube', 'Buoyant'),
            'ck': ('Choke/Kill Line', None),
            'booster': ('Booster Line', None),
        }
        pipe_type, joint_type = config_map[config_key]
        
        inputs = self._collect_inputs()
        
        name = f"{self.new_config_manufacturer} - {pipe_type}"
        if joint_type:
            name += f" ({joint_type})"
        
        self.ctx.preset_service.create_preset(
            name=name,
            inputs=inputs,
            category='Custom',
            manufacturer=self.new_config_manufacturer,
            pipe_type=pipe_type,
            joint_type=joint_type
        )
        
        ui.notify(f'Added {pipe_type}', type='positive')
        self._refresh_list()
        self._show_empty_state()
    
    # ===============================================================
    # DELETE ACTIONS
    # ===============================================================
    
    def _delete_selected(self):
        """Delete selected preset."""
        if not self.selected_preset:
            return
        
        with ui.dialog() as dlg, ui.card().classes('p-4'):
            ui.label('Delete this configuration?').classes('font-semibold')
            ui.label('This cannot be undone.').classes('text-sm text-gray-500')
            
            with ui.row().classes('gap-2 mt-4 justify-end'):
                ui.button('Cancel', on_click=dlg.close).props('flat')
                
                def do_delete():
                    self.ctx.preset_service.delete_preset(self.selected_preset['id'])
                    dlg.close()
                    self.selected_preset = None
                    self._refresh_list()
                    self._show_empty_state()
                    ui.notify('Deleted', type='positive')
                
                ui.button('Delete', on_click=do_delete).props('unelevated color=negative')
        dlg.open()
    
    def _delete_riser_model(self, manufacturer: str):
        """Delete riser model."""
        with ui.dialog() as dlg, ui.card().classes('p-4'):
            ui.label(f'Delete "{manufacturer}"?').classes('font-semibold')
            ui.label('All configurations will be deleted.').classes('text-sm text-gray-500')
            
            with ui.row().classes('gap-2 mt-4 justify-end'):
                ui.button('Cancel', on_click=dlg.close).props('flat')
                
                def do_delete():
                    presets = self.ctx.preset_service.list_presets(manufacturer=manufacturer)
                    for p in presets:
                        self.ctx.preset_service.delete_preset(p['id'])
                    dlg.close()
                    self.selected_preset = None
                    self._refresh_list()
                    self._show_empty_state()
                    ui.notify(f'Deleted {manufacturer}', type='positive')
                
                ui.button('Delete All', on_click=do_delete).props('unelevated color=negative')
        dlg.open()