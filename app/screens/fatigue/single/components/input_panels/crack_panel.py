


# # app/screens/fatigue/single/components/input_panels/crack_panel.py
# """Crack definition input panel component."""

# from nicegui import ui
# from typing import TYPE_CHECKING

# from app.services.fatigue.types import CrackLocation, WeldType, Zone

# if TYPE_CHECKING:
#     from ...state import FatigueSingleState
#     from ...handlers import FatigueSingleHandlers


# class CrackPanel:
#     """
#     Initial crack definition panel.
    
#     Shows which material/SCF/refPm is active based on weld type selection.
#     Embedment field is only visible for embedded crack locations.
#     """
    
#     def __init__(self, state: 'FatigueSingleState', handlers: 'FatigueSingleHandlers'):
#         self.state = state
#         self.handlers = handlers
        
#         self._inputs = {}
#         self._a_over_B_label = None
#         self._a_over_2c_label = None
#         self._embedment_row = None
#         self._active_props_card = None
        
#         self._build()
    
#     def _build(self):
#         """Build the panel UI."""
#         with ui.expansion('Initial Crack & Weld', icon='crisis_alert',
#                          value=self.state.expanded_panels.get('crack', True)) as exp:
#             exp.on('update:model-value', lambda e: self.handlers.on_panel_expand('crack', e.args))
            
#             with ui.column().classes('w-full gap-2 p-2'):
#                 session = self.state.session
#                 crack = session.get_initial_crack()  # Returns InitialCrack
#                 geometry = session.get_geometry()    # Returns PipeGeometry
#                 weld_type = WeldType.from_string(session.weld_type)
#                 location = CrackLocation.from_string(session.crack_location)
#                 zone = Zone.from_string(session.zone)
                
#                 # ===========================================================
#                 # WELD TYPE SELECTION (prominent - affects material/SCF)
#                 # ===========================================================
#                 ui.label('Weld Connection').classes('text-xs text-grey-7 font-bold')
                
#                 self._inputs['weld_type'] = ui.select(
#                     label='Weld Type',
#                     options={
#                         'B': 'Pipe-Pipe (B)',
#                         'A': 'Box End (A) -> Pipe-Flange',
#                         'C': 'Pin End (C) -> Pipe-Flange',
#                     },
#                     value=weld_type.value
#                 ).classes('w-full')
#                 self._inputs['weld_type'].on('update:model-value',
#                     lambda e: self._on_weld_type_change(e.sender.value))
                
#                 # Active properties summary card
#                 with ui.card().classes('w-full bg-blue-50 p-2') as self._active_props_card:
#                     self._build_active_props_display()
                
#                 ui.separator()
                
#                 # ===========================================================
#                 # CRACK DIMENSIONS
#                 # ===========================================================
#                 ui.label('Crack Dimensions').classes('text-xs text-grey-7 font-bold')
                
#                 # Crack depth
#                 self._inputs['depth'] = ui.number(
#                     label='Crack Depth (a)',
#                     value=crack.depth_mm,
#                     min=0.1, max=50, step=0.1,
#                     suffix='mm',
#                     format='%.2f'
#                 ).classes('w-full')
#                 self._inputs['depth'].on('update:model-value',
#                     lambda e: self.handlers.on_crack_change('depth_mm', e.args))
                
#                 # Crack length (2c)
#                 self._inputs['length'] = ui.number(
#                     label='Crack Length (2c)',
#                     value=crack.length_mm,
#                     min=0.2, max=200, step=0.1,
#                     suffix='mm',
#                     format='%.2f'
#                 ).classes('w-full')
#                 self._inputs['length'].on('update:model-value',
#                     lambda e: self.handlers.on_crack_change('two_c_mm', e.args))
                
#                 # Embedment depth (conditional - only for embedded flaws)
#                 with ui.row().classes('w-full items-center') as self._embedment_row:
#                     self._inputs['embedment'] = ui.number(
#                         label='Embedment (p)',
#                         value=crack.embedment_mm,
#                         min=0, max=50, step=0.1,
#                         suffix='mm',
#                         format='%.2f'
#                     ).classes('flex-grow')
#                     self._inputs['embedment'].on('update:model-value',
#                         lambda e: self.handlers.on_crack_change('embedment_mm', e.args))
                
#                 self._update_embedment_visibility()
                
#                 ui.separator()
                
#                 # ===========================================================
#                 # CRACK LOCATION & ZONE
#                 # ===========================================================
#                 ui.label('Crack Location').classes('text-xs text-grey-7 font-bold')
                
#                 # Crack location
#                 self._inputs['location'] = ui.select(
#                     label='Location Type',
#                     options={
#                         'EXT': 'External Surface',
#                         'INT': 'Internal Surface',
#                         'EMB': 'Embedded',
#                         'PLT': 'Plate Surface',
#                         'EPL': 'Plate Embedded',
#                     },
#                     value=location.value
#                 ).classes('w-full')
#                 self._inputs['location'].on('update:model-value',
#                     lambda e: self._on_location_change(e.sender.value))
                
#                 # Zone
#                 self._inputs['zone'] = ui.select(
#                     label='Fatigue Zone (Histogram)',
#                     options={z.value: f'Zone {z.value}' for z in Zone},
#                     value=zone.value
#                 ).classes('w-full')
#                 self._inputs['zone'].on('update:model-value',
#                     lambda e: self.handlers.on_crack_change('zone', e.sender.value))
                
#                 ui.separator()
                
#                 # ===========================================================
#                 # GEOMETRY RATIOS
#                 # ===========================================================
#                 ui.label('Geometry Ratios').classes('text-xs text-grey-7 font-bold')
#                 with ui.row().classes('w-full gap-4'):
#                     a_over_B = crack.depth_mm / geometry.wall_thickness_mm if geometry.wall_thickness_mm > 0 else 0
#                     a_over_2c = crack.a_over_2c
                    
#                     with ui.column().classes('gap-1'):
#                         ui.label('a/B').classes('text-xs text-grey')
#                         self._a_over_B_label = ui.label(f'{a_over_B:.3f}').classes('text-sm font-medium')
#                         if a_over_B > 0.8:
#                             self._a_over_B_label.classes(add='text-red')
#                         elif a_over_B > 0.6:
#                             self._a_over_B_label.classes(add='text-orange')
                    
#                     with ui.column().classes('gap-1'):
#                         ui.label('a/2c').classes('text-xs text-grey')
#                         self._a_over_2c_label = ui.label(f'{a_over_2c:.3f}').classes('text-sm font-medium')
    
#     def _build_active_props_display(self):
#         """Build display showing which material/SCF/refPm is active."""
#         session = self.state.session
#         if session is None:
#             return
        
#         weld_type = WeldType.from_string(session.weld_type)
#         mat = session.get_material()  # Returns MaterialProperties for current weld_type
#         scf = session.get_scf()       # Returns SCFValues for current weld_type
#         ref_pm = session.get_ref_membrane_ratio()  # Returns float for current weld_type
        
#         # Which property set
#         prop_set = weld_type.property_set_name
        
#         ui.label(f'Using: {prop_set} properties').classes('text-xs font-bold text-blue-700')
        
#         with ui.row().classes('w-full gap-3 text-xs'):
#             ui.label(f'σy={mat.yield_strength_mpa:.0f}')
#             ui.label(f'σu={mat.ultimate_strength_mpa:.0f}')
#             ui.label(f'Kmat={mat.kmat_mpa_sqrt_m:.0f} MPa√m')  # Computed property!
        
#         with ui.row().classes('w-full gap-3 text-xs'):
#             ui.label(f'ktm={scf.ktm:.2f}')
#             ui.label(f'ktb={scf.ktb:.2f}')
#             ui.label(f'ksr={scf.ksr:.2f}')
        
#         with ui.row().classes('w-full gap-3 text-xs'):
#             ui.label(f'refPm={ref_pm:.2f}')
#             Pm0 = ref_pm * mat.yield_strength_mpa
#             ui.label(f'-> Pm₀={Pm0:.0f} MPa')
    
#     def _on_weld_type_change(self, value):
#         """Handle weld type change - update active properties display."""
#         if isinstance(value, (list, tuple)):
#             value = value[0] if value else None
        
#         if isinstance(value, dict):
#             value = value.get('value') or value.get('VALUE')
        
#         if value is None:
#             return
        
#         self.handlers.on_crack_change('weld_type', value)
#         self._update_active_props_display()
    
#     def _update_active_props_display(self):
#         """Refresh the active properties card."""
#         if self._active_props_card:
#             self._active_props_card.clear()
#             with self._active_props_card:
#                 self._build_active_props_display()
    
#     def _on_location_change(self, value):
#         """Handle crack location change."""
#         if isinstance(value, (list, tuple)):
#             value = value[0] if value else None
        
#         if isinstance(value, dict):
#             value = value.get('value') or value.get('VALUE')
        
#         if value is None:
#             return
        
#         self.handlers.on_crack_change('crack_location', value)
#         self._update_embedment_visibility()
        
#     def _update_embedment_visibility(self):
#         """Show/hide embedment input based on crack location."""
#         if self._embedment_row:
#             session = self.state.session
#             if session is None:
#                 return
#             location = CrackLocation.from_string(session.crack_location)
#             self._embedment_row.set_visibility(location.is_embedded)
    
#     def set_embedment_enabled(self, enabled: bool):
#         """Enable/disable embedment field based on crack location."""
#         if 'embedment' not in self._inputs:
#             return
        
#         emb_input = self._inputs['embedment']
        
#         if enabled:
#             emb_input.props(remove='readonly')
#             emb_input.classes(remove='opacity-50 bg-gray-100')
#             if self._embedment_row:
#                 self._embedment_row.set_visibility(True)
#         else:
#             emb_input.props('readonly')
#             emb_input.classes(add='opacity-50 bg-gray-100')
#             if self._embedment_row:
#                 self._embedment_row.set_visibility(False)
                
#     def update_calculated(self):
#         """Update calculated ratio displays."""
#         session = self.state.session
#         if session is None:
#             return
        
#         crack = session.get_initial_crack()
#         geometry = session.get_geometry()
        
#         a_over_B = crack.depth_mm / geometry.wall_thickness_mm if geometry.wall_thickness_mm > 0 else 0
#         a_over_2c = crack.a_over_2c
        
#         if self._a_over_B_label:
#             self._a_over_B_label.set_text(f'{a_over_B:.3f}')
#             self._a_over_B_label.classes(remove='text-red text-orange')
#             if a_over_B > 0.8:
#                 self._a_over_B_label.classes(add='text-red')
#             elif a_over_B > 0.6:
#                 self._a_over_B_label.classes(add='text-orange')
        
#         if self._a_over_2c_label:
#             self._a_over_2c_label.set_text(f'{a_over_2c:.3f}')
    
#     def refresh(self):
#         """Refresh inputs from state."""
#         session = self.state.session
#         if session is None:
#             return
        
#         crack = session.get_initial_crack()
#         weld_type = WeldType.from_string(session.weld_type)
#         location = CrackLocation.from_string(session.crack_location)
#         zone = Zone.from_string(session.zone)
        
#         if 'depth' in self._inputs:
#             self._inputs['depth'].value = crack.depth_mm
#         if 'length' in self._inputs:
#             self._inputs['length'].value = crack.length_mm
#         if 'embedment' in self._inputs:
#             self._inputs['embedment'].value = crack.embedment_mm
#         if 'location' in self._inputs:
#             self._inputs['location'].value = location.value
#         if 'weld_type' in self._inputs:
#             self._inputs['weld_type'].value = weld_type.value
#         if 'zone' in self._inputs:
#             self._inputs['zone'].value = zone.value
        
#         self._update_embedment_visibility()
#         self._update_active_props_display()
#         self.update_calculated()



# #Latest Version
# # app/screens/fatigue/single/components/input_panels/crack_panel.py
# """Crack definition input panel component."""

# from nicegui import ui
# from typing import TYPE_CHECKING

# from app.services.fatigue.types import CrackLocation, WeldType, Zone
# from app.screens.fatigue.shared.ui_rules import PM0_HARDCODED, PB0_HARDCODED

# if TYPE_CHECKING:
#     from ...state import FatigueSingleState
#     from ...handlers import FatigueSingleHandlers


# class CrackPanel:
#     """
#     Initial crack definition panel.
    
#     Shows which material/SCF is active based on weld type selection.
#     Embedment field is only visible for embedded crack locations.
    
#     MATLAB PARITY NOTES:
#     - Pm0 = 444 MPa ALWAYS (regardless of weld type)
#     - Embedment (p) only for EMBEDDED and EMBEDDED_PLATE
#     """
    
#     def __init__(self, state: 'FatigueSingleState', handlers: 'FatigueSingleHandlers'):
#         self.state = state
#         self.handlers = handlers
        
#         self._inputs = {}
#         self._a_over_B_label = None
#         self._a_over_2c_label = None
#         self._embedment_row = None
#         self._active_props_card = None
        
#         self._build()
    
#     def _build(self):
#         """Build the panel UI."""
#         with ui.expansion('Initial Crack & Weld', icon='crisis_alert',
#                          value=self.state.expanded_panels.get('crack', True)) as exp:
#             exp.on('update:model-value', lambda e: self.handlers.on_panel_expand('crack', e.args))
            
#             with ui.column().classes('w-full gap-2 p-2'):
#                 session = self.state.session
#                 crack = session.get_initial_crack()
#                 geometry = session.get_geometry()
#                 weld_type = WeldType.from_string(session.weld_type)
#                 location = CrackLocation.from_string(session.crack_location)
#                 zone = Zone.from_string(session.zone)
                
#                 # ===========================================================
#                 # WELD TYPE SELECTION (prominent - affects material/SCF)
#                 # ===========================================================
#                 ui.label('Weld Connection').classes('text-xs text-grey-7 font-bold')
                
#                 self._inputs['weld_type'] = ui.select(
#                     label='Weld Type',
#                     options={
#                         'B': 'Pipe-Pipe (B)',
#                         'A': 'Box End (A) -> Pipe-Flange',
#                         'C': 'Pin End (C) -> Pipe-Flange',
#                     },
#                     value=weld_type.value
#                 ).classes('w-full')
#                 self._inputs['weld_type'].on('update:model-value',
#                     lambda e: self._on_weld_type_change(e.sender.value))
                
#                 # Active properties summary card
#                 with ui.card().classes('w-full bg-blue-50 p-2') as self._active_props_card:
#                     self._build_active_props_display()
                
#                 ui.separator()
                
#                 # ===========================================================
#                 # CRACK DIMENSIONS
#                 # ===========================================================
#                 ui.label('Crack Dimensions').classes('text-xs text-grey-7 font-bold')
                
#                 # Crack depth
#                 self._inputs['depth'] = ui.number(
#                     label='Crack Depth (a)',
#                     value=crack.depth_mm,
#                     min=0.1, max=50, step=0.1,
#                     suffix='mm',
#                     format='%.2f'
#                 ).classes('w-full')
#                 self._inputs['depth'].on('update:model-value',
#                     lambda e: self.handlers.on_crack_change('depth_mm', e.args))
                
#                 # Crack length (2c)
#                 self._inputs['length'] = ui.number(
#                     label='Crack Length (2c)',
#                     value=crack.length_mm,
#                     min=0.2, max=200, step=0.1,
#                     suffix='mm',
#                     format='%.2f'
#                 ).classes('w-full')
#                 self._inputs['length'].on('update:model-value',
#                     lambda e: self.handlers.on_crack_change('two_c_mm', e.args))
                
#                 # Embedment depth (conditional - only for embedded flaws)
#                 with ui.row().classes('w-full items-center') as self._embedment_row:
#                     self._inputs['embedment'] = ui.number(
#                         label='Embedment (p)',
#                         value=crack.embedment_mm,
#                         min=0, max=50, step=0.1,
#                         suffix='mm',
#                         format='%.2f'
#                     ).classes('flex-grow')
#                     self._inputs['embedment'].on('update:model-value',
#                         lambda e: self.handlers.on_crack_change('embedment_mm', e.args))
                
#                 self._update_embedment_visibility()
                
#                 ui.separator()
                
#                 # ===========================================================
#                 # CRACK LOCATION & ZONE
#                 # ===========================================================
#                 ui.label('Crack Location').classes('text-xs text-grey-7 font-bold')
                
#                 # Crack location
#                 self._inputs['location'] = ui.select(
#                     label='Location Type',
#                     options={
#                         'EXT': 'External Surface',
#                         'INT': 'Internal Surface',
#                         'EMB': 'Embedded',
#                         'PLT': 'Plate Surface',
#                         'EPL': 'Plate Embedded',
#                     },
#                     value=location.value
#                 ).classes('w-full')
#                 self._inputs['location'].on('update:model-value',
#                     lambda e: self._on_location_change(e.sender.value))
                
#                 # Zone
#                 self._inputs['zone'] = ui.select(
#                     label='Fatigue Zone (Histogram)',
#                     options={z.value: f'Zone {z.value}' for z in Zone},
#                     value=zone.value
#                 ).classes('w-full')
#                 self._inputs['zone'].on('update:model-value',
#                     lambda e: self.handlers.on_crack_change('zone', e.sender.value))
                
#                 ui.separator()
                
#                 # ===========================================================
#                 # GEOMETRY RATIOS
#                 # ===========================================================
#                 ui.label('Geometry Ratios').classes('text-xs text-grey-7 font-bold')
#                 with ui.row().classes('w-full gap-4'):
#                     a_over_B = crack.depth_mm / geometry.wall_thickness_mm if geometry.wall_thickness_mm > 0 else 0
#                     a_over_2c = crack.a_over_2c
                    
#                     with ui.column().classes('gap-1'):
#                         ui.label('a/B').classes('text-xs text-grey')
#                         self._a_over_B_label = ui.label(f'{a_over_B:.3f}').classes('text-sm font-medium')
#                         if a_over_B > 0.8:
#                             self._a_over_B_label.classes(add='text-red')
#                         elif a_over_B > 0.6:
#                             self._a_over_B_label.classes(add='text-orange')
                    
#                     with ui.column().classes('gap-1'):
#                         ui.label('a/2c').classes('text-xs text-grey')
#                         self._a_over_2c_label = ui.label(f'{a_over_2c:.3f}').classes('text-sm font-medium')
    
#     def _build_active_props_display(self):
#         """
#         Build display showing which material/SCF is active.
        
#         CRITICAL: Pm0 = 444 MPa ALWAYS (per MATLAB), not dependent on weld type!
#         """
#         session = self.state.session
#         if session is None:
#             return
        
#         weld_type = WeldType.from_string(session.weld_type)
#         mat = session.get_material()  # Returns MaterialProperties for current weld_type
#         scf = session.get_scf()       # Returns SCFValues for current weld_type
#         ref_pm = session.get_ref_membrane_ratio()  # Returns float for current weld_type
        
#         # Which property set
#         prop_set = weld_type.property_set_name
        
#         ui.label(f'Using: {prop_set} properties').classes('text-xs font-bold text-blue-700')
        
#         with ui.row().classes('w-full gap-3 text-xs'):
#             ui.label(f'σy={mat.yield_strength_mpa:.0f}')
#             ui.label(f'σu={mat.ultimate_strength_mpa:.0f}')
#             ui.label(f'Kmat={mat.kmat_mpa_sqrt_m:.0f} MPa√m')
        
#         with ui.row().classes('w-full gap-3 text-xs'):
#             ui.label(f'ktm={scf.ktm:.2f}')
#             ui.label(f'ktb={scf.ktb:.2f}')
#             ui.label(f'ksr={scf.ksr:.2f}')
        
#         # ===================================================================
#         # CRITICAL: Pm0 is ALWAYS 444 MPa per MATLAB
#         # Show refPm for reference, but clarify Pm0 is fixed
#         # ===================================================================
#         with ui.row().classes('w-full gap-3 text-xs items-center'):
#             ui.label(f'refPm={ref_pm:.2f}').classes('text-grey-6')
#             ui.label('|').classes('text-grey-4')
#             ui.label(f'Pm₀={PM0_HARDCODED:.0f} MPa').classes('font-bold text-blue-700')
#             with ui.element('span').classes('text-grey-5 italic'):
#                 ui.tooltip('Pm₀ is fixed at 444 MPa (0.8 × 555) per MATLAB, regardless of weld type')
#                 ui.icon('info', size='xs')
    
#     def _on_weld_type_change(self, value):
#         """Handle weld type change - update active properties display."""
#         if isinstance(value, (list, tuple)):
#             value = value[0] if value else None
        
#         if isinstance(value, dict):
#             value = value.get('value') or value.get('VALUE')
        
#         if value is None:
#             return
        
#         self.handlers.on_crack_change('weld_type', value)
#         self._update_active_props_display()
    
#     def _update_active_props_display(self):
#         """Refresh the active properties card."""
#         if self._active_props_card:
#             self._active_props_card.clear()
#             with self._active_props_card:
#                 self._build_active_props_display()
    
#     def _on_location_change(self, value):
#         """Handle crack location change."""
#         if isinstance(value, (list, tuple)):
#             value = value[0] if value else None
        
#         if isinstance(value, dict):
#             value = value.get('value') or value.get('VALUE')
        
#         if value is None:
#             return
        
#         self.handlers.on_crack_change('crack_location', value)
#         self._update_embedment_visibility()
        
#     def _update_embedment_visibility(self):
#         """Show/hide embedment input based on crack location."""
#         if self._embedment_row:
#             session = self.state.session
#             if session is None:
#                 return
#             location = CrackLocation.from_string(session.crack_location)
#             self._embedment_row.set_visibility(location.is_embedded)
    
#     def set_embedment_enabled(self, enabled: bool):
#         """Enable/disable embedment field based on crack location."""
#         if 'embedment' not in self._inputs:
#             return
        
#         emb_input = self._inputs['embedment']
        
#         if enabled:
#             emb_input.props(remove='readonly')
#             emb_input.classes(remove='opacity-50 bg-gray-100')
#             if self._embedment_row:
#                 self._embedment_row.set_visibility(True)
#         else:
#             emb_input.props('readonly')
#             emb_input.classes(add='opacity-50 bg-gray-100')
#             if self._embedment_row:
#                 self._embedment_row.set_visibility(False)
                
#     def update_calculated(self):
#         """Update calculated ratio displays."""
#         session = self.state.session
#         if session is None:
#             return
        
#         crack = session.get_initial_crack()
#         geometry = session.get_geometry()
        
#         a_over_B = crack.depth_mm / geometry.wall_thickness_mm if geometry.wall_thickness_mm > 0 else 0
#         a_over_2c = crack.a_over_2c
        
#         if self._a_over_B_label:
#             self._a_over_B_label.set_text(f'{a_over_B:.3f}')
#             self._a_over_B_label.classes(remove='text-red text-orange')
#             if a_over_B > 0.8:
#                 self._a_over_B_label.classes(add='text-red')
#             elif a_over_B > 0.6:
#                 self._a_over_B_label.classes(add='text-orange')
        
#         if self._a_over_2c_label:
#             self._a_over_2c_label.set_text(f'{a_over_2c:.3f}')
    
#     def refresh(self):
#         """Refresh inputs from state."""
#         session = self.state.session
#         if session is None:
#             return
        
#         crack = session.get_initial_crack()
#         weld_type = WeldType.from_string(session.weld_type)
#         location = CrackLocation.from_string(session.crack_location)
#         zone = Zone.from_string(session.zone)
        
#         if 'depth' in self._inputs:
#             self._inputs['depth'].value = crack.depth_mm
#         if 'length' in self._inputs:
#             self._inputs['length'].value = crack.length_mm
#         if 'embedment' in self._inputs:
#             self._inputs['embedment'].value = crack.embedment_mm
#         if 'location' in self._inputs:
#             self._inputs['location'].value = location.value
#         if 'weld_type' in self._inputs:
#             self._inputs['weld_type'].value = weld_type.value
#         if 'zone' in self._inputs:
#             self._inputs['zone'].value = zone.value
        
#         self._update_embedment_visibility()
#         self._update_active_props_display()
#         self.update_calculated()





# app/screens/fatigue/single/components/input_panels/crack_panel.py
"""Crack definition input panel component."""

from nicegui import ui
from typing import TYPE_CHECKING

from app.services.fatigue.types import CrackLocation, WeldType, Zone
from app.screens.fatigue.shared.ui_rules import PM0_HARDCODED, PB0_HARDCODED
from app.screens.fatigue.shared.collapsible_card import CollapsibleCard

if TYPE_CHECKING:
    from ...state import FatigueSingleState
    from ...handlers import FatigueSingleHandlers


class CrackPanel:
    """
    Initial crack definition panel.
    
    Shows which material/SCF is active based on weld type selection.
    Embedment field is only visible for embedded crack locations.
    
    MATLAB PARITY NOTES:
    - Pm0 = 444 MPa ALWAYS (regardless of weld type)
    - Embedment (p) only for EMBEDDED and EMBEDDED_PLATE
    """
    
    def __init__(self, state: 'FatigueSingleState', handlers: 'FatigueSingleHandlers'):
        self.state = state
        self.handlers = handlers
        
        self._inputs = {}
        self._a_over_B_label = None
        self._a_over_2c_label = None
        self._embedment_col = None
        self._active_props_card = None
        self._card = None
        
        self._build()
    
    def _build(self):
        """Build the panel UI."""
        session = self.state.session
        crack = session.get_initial_crack()
        geometry = session.get_geometry()
        weld_type = WeldType.from_string(session.weld_type)
        location = CrackLocation.from_string(session.crack_location)
        zone = Zone.from_string(session.zone)
        
        with CollapsibleCard(
            'Initial Crack & Weld',
            icon='crisis_alert',
            expanded=self.state.expanded_panels.get('crack', True),
            on_toggle=lambda e: self.handlers.on_panel_expand('crack', e)
        ) as self._card:
            
            # ===========================================================
            # WELD TYPE SELECTION
            # ===========================================================
            ui.label('WELD CONNECTION').classes('text-xs font-medium text-gray-400 tracking-wide')
            
            with ui.column().classes('w-full gap-1'):
                ui.label('Weld Type').classes('text-sm font-medium text-gray-600')
                self._inputs['weld_type'] = ui.select(
                    options={
                        'B': 'Pipe-Pipe (B)',
                        'A': 'Box End (A) -> Pipe-Flange',
                        'C': 'Pin End (C) -> Pipe-Flange',
                    },
                    value=weld_type.value
                ).classes('w-full').props('outlined dense')
                self._inputs['weld_type'].on('update:model-value',
                    lambda e: self._on_weld_type_change(e.sender.value))
            
            # Active properties summary card
            with ui.card().classes('w-full bg-blue-50 border border-blue-100 mt-1').props('flat') as self._active_props_card:
                with ui.column().classes('w-full gap-1').style('padding: 8px 10px;'):
                    self._build_active_props_display()
            
            # Divider
            ui.element('div').classes('w-full h-px bg-gray-100 my-2')
            
            # ===========================================================
            # CRACK DIMENSIONS
            # ===========================================================
            ui.label('CRACK DIMENSIONS').classes('text-xs font-medium text-gray-400 tracking-wide')
            
            # Crack depth
            with ui.column().classes('w-full gap-1'):
                ui.label('Crack Depth (a)').classes('text-sm font-medium text-gray-600')
                self._inputs['depth'] = ui.number(
                    value=crack.depth_mm,
                    min=0.1, max=50, step=0.1,
                    suffix='mm',
                    format='%.2f'
                ).classes('w-full').props('outlined dense')
                self._inputs['depth'].on('update:model-value',
                    lambda e: self.handlers.on_crack_change('depth_mm', e.args))
            
            # Crack length (2c)
            with ui.column().classes('w-full gap-1'):
                ui.label('Crack Length (2c)').classes('text-sm font-medium text-gray-600')
                self._inputs['length'] = ui.number(
                    value=crack.length_mm,
                    min=0.2, max=200, step=0.1,
                    suffix='mm',
                    format='%.2f'
                ).classes('w-full').props('outlined dense')
                self._inputs['length'].on('update:model-value',
                    lambda e: self.handlers.on_crack_change('two_c_mm', e.args))
            
            # Embedment depth (conditional - only for embedded flaws)
            with ui.column().classes('w-full gap-1') as self._embedment_col:
                ui.label('Embedment (p)').classes('text-sm font-medium text-gray-600')
                self._inputs['embedment'] = ui.number(
                    value=crack.embedment_mm,
                    min=0, max=50, step=0.1,
                    suffix='mm',
                    format='%.2f'
                ).classes('w-full').props('outlined dense')
                self._inputs['embedment'].on('update:model-value',
                    lambda e: self.handlers.on_crack_change('embedment_mm', e.args))
            
            self._update_embedment_visibility()
            
            # Divider
            ui.element('div').classes('w-full h-px bg-gray-100 my-2')
            
            # ===========================================================
            # CRACK LOCATION & ZONE
            # ===========================================================
            ui.label('CRACK LOCATION').classes('text-xs font-medium text-gray-400 tracking-wide')
            
            # Crack location
            with ui.column().classes('w-full gap-1'):
                ui.label('Location Type').classes('text-sm font-medium text-gray-600')
                self._inputs['location'] = ui.select(
                    options={
                        'EXT': 'External Surface',
                        'INT': 'Internal Surface',
                        'EMB': 'Embedded',
                        'PLT': 'Plate Surface',
                        'EPL': 'Plate Embedded',
                    },
                    value=location.value
                ).classes('w-full').props('outlined dense')
                self._inputs['location'].on('update:model-value',
                    lambda e: self._on_location_change(e.sender.value))
            
            # Zone
            with ui.column().classes('w-full gap-1'):
                ui.label('Fatigue Zone (Histogram)').classes('text-sm font-medium text-gray-600')
                self._inputs['zone'] = ui.select(
                    options={z.value: f'Zone {z.value}' for z in Zone},
                    value=zone.value
                ).classes('w-full').props('outlined dense')
                self._inputs['zone'].on('update:model-value',
                    lambda e: self.handlers.on_crack_change('zone', e.sender.value))
            
            # Divider
            ui.element('div').classes('w-full h-px bg-gray-100 my-1')
            
            # ===========================================================
            # GEOMETRY RATIOS (CALCULATED)
            # ===========================================================
            ui.label('CALCULATED').classes('text-xs font-medium text-gray-400 tracking-wide')
            
            a_over_B = crack.depth_mm / geometry.wall_thickness_mm if geometry.wall_thickness_mm > 0 else 0
            a_over_2c = crack.a_over_2c
            
            with ui.row().classes('w-full gap-6'):
                with ui.column().classes('gap-0'):
                    ui.label('a/B').classes('text-xs text-gray-400')
                    self._a_over_B_label = ui.label(f'{a_over_B:.3f}').classes('text-sm font-medium text-gray-700')
                    if a_over_B > 0.8:
                        self._a_over_B_label.classes(add='text-red-600')
                    elif a_over_B > 0.6:
                        self._a_over_B_label.classes(add='text-orange-500')
                
                with ui.column().classes('gap-0'):
                    ui.label('a/2c').classes('text-xs text-gray-400')
                    self._a_over_2c_label = ui.label(f'{a_over_2c:.3f}').classes('text-sm font-medium text-gray-700')
    
    def _build_active_props_display(self):
        """
        Build display showing which material/SCF is active.
        
        CRITICAL: Pm0 = 444 MPa ALWAYS (per MATLAB), not dependent on weld type!
        """
        session = self.state.session
        if session is None:
            return
        
        weld_type = WeldType.from_string(session.weld_type)
        mat = session.get_material()
        scf = session.get_scf()
        ref_pm = session.get_ref_membrane_ratio()
        
        # Which property set
        prop_set = weld_type.property_set_name
        
        ui.label(f'Using: {prop_set} properties').classes('text-xs font-semibold text-blue-700')
        
        with ui.row().classes('w-full gap-3 text-xs text-gray-600'):
            ui.label(f'σy={mat.yield_strength_mpa:.0f}')
            ui.label(f'σu={mat.ultimate_strength_mpa:.0f}')
            ui.label(f'Kmat={mat.kmat_mpa_sqrt_m:.0f} MPa√m')
        
        with ui.row().classes('w-full gap-3 text-xs text-gray-600'):
            ui.label(f'ktm={scf.ktm:.2f}')
            ui.label(f'ktb={scf.ktb:.2f}')
            ui.label(f'ksr={scf.ksr:.2f}')
        
        with ui.row().classes('w-full gap-2 text-xs items-center'):
            ui.label(f'refPm={ref_pm:.2f}').classes('text-gray-500')
            ui.label('|').classes('text-gray-300')
            ui.label(f'Pm₀={PM0_HARDCODED:.0f} MPa').classes('font-semibold text-blue-700')
            ui.icon('info', size='xs').classes('text-gray-400').tooltip(
                'Pm₀ is fixed at 444 MPa (0.8 × 555) per MATLAB, regardless of weld type'
            )
    
    def _on_weld_type_change(self, value):
        """Handle weld type change - update active properties display."""
        if isinstance(value, (list, tuple)):
            value = value[0] if value else None
        
        if isinstance(value, dict):
            value = value.get('value') or value.get('VALUE')
        
        if value is None:
            return
        
        self.handlers.on_crack_change('weld_type', value)
        self._update_active_props_display()
    
    def _update_active_props_display(self):
        """Refresh the active properties card."""
        if self._active_props_card:
            self._active_props_card.clear()
            with self._active_props_card:
                with ui.column().classes('w-full gap-1').style('padding: 8px 10px;'):
                    self._build_active_props_display()
    
    def _on_location_change(self, value):
        """Handle crack location change."""
        if isinstance(value, (list, tuple)):
            value = value[0] if value else None
        
        if isinstance(value, dict):
            value = value.get('value') or value.get('VALUE')
        
        if value is None:
            return
        
        self.handlers.on_crack_change('crack_location', value)
        self._update_embedment_visibility()
        
    def _update_embedment_visibility(self):
        """Show/hide embedment input based on crack location."""
        if self._embedment_col:
            session = self.state.session
            if session is None:
                return
            location = CrackLocation.from_string(session.crack_location)
            self._embedment_col.set_visibility(location.is_embedded)
    
    def set_embedment_enabled(self, enabled: bool):
        """Enable/disable embedment field based on crack location."""
        if 'embedment' not in self._inputs:
            return
        
        emb_input = self._inputs['embedment']
        
        if enabled:
            emb_input.props(remove='readonly')
            emb_input.classes(remove='opacity-50')
            if self._embedment_col:
                self._embedment_col.set_visibility(True)
        else:
            emb_input.props('readonly')
            emb_input.classes(add='opacity-50')
            if self._embedment_col:
                self._embedment_col.set_visibility(False)
                
    def update_calculated(self):
        """Update calculated ratio displays."""
        session = self.state.session
        if session is None:
            return
        
        crack = session.get_initial_crack()
        geometry = session.get_geometry()
        
        a_over_B = crack.depth_mm / geometry.wall_thickness_mm if geometry.wall_thickness_mm > 0 else 0
        a_over_2c = crack.a_over_2c
        
        if self._a_over_B_label:
            self._a_over_B_label.text = f'{a_over_B:.3f}'
            self._a_over_B_label.classes(remove='text-red-600 text-orange-500')
            if a_over_B > 0.8:
                self._a_over_B_label.classes(add='text-red-600')
            elif a_over_B > 0.6:
                self._a_over_B_label.classes(add='text-orange-500')
        
        if self._a_over_2c_label:
            self._a_over_2c_label.text = f'{a_over_2c:.3f}'
    
    def refresh(self):
        """Refresh inputs from state."""
        session = self.state.session
        if session is None:
            return
        
        crack = session.get_initial_crack()
        weld_type = WeldType.from_string(session.weld_type)
        location = CrackLocation.from_string(session.crack_location)
        zone = Zone.from_string(session.zone)
        
        if 'depth' in self._inputs:
            self._inputs['depth'].value = crack.depth_mm
        if 'length' in self._inputs:
            self._inputs['length'].value = crack.length_mm
        if 'embedment' in self._inputs:
            self._inputs['embedment'].value = crack.embedment_mm
        if 'location' in self._inputs:
            self._inputs['location'].value = location.value
        if 'weld_type' in self._inputs:
            self._inputs['weld_type'].value = weld_type.value
        if 'zone' in self._inputs:
            self._inputs['zone'].value = zone.value
        
        self._update_embedment_visibility()
        self._update_active_props_display()
        self.update_calculated()