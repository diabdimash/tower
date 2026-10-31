
# # app/screens/fatigue/single/components/input_panels/environment_panel.py
# """Environment settings input panel component."""

# from nicegui import ui
# from typing import TYPE_CHECKING

# from app.services.fatigue.types import Environment, CathodicProtection

# if TYPE_CHECKING:
#     from ...state import FatigueSingleState
#     from ...handlers import FatigueSingleHandlers


# class EnvironmentPanel:
#     """
#     Environment settings panel for Paris law selection.
    
#     Cathodic protection is ONLY visible when Environment = MARINE.
#     """
    
#     def __init__(self, state: 'FatigueSingleState', handlers: 'FatigueSingleHandlers'):
#         self.state = state
#         self.handlers = handlers
        
#         self._inputs = {}
#         self._paris_display = None
#         self._cathodic_container = None
        
#         self._build()
    
#     def _build(self):
#         """Build the panel UI."""
#         with ui.expansion('Environment', icon='waves',
#                          value=self.state.expanded_panels.get('environment', False)) as exp:
#             exp.on('update:model-value', lambda e: self.handlers.on_panel_expand('environment', e.args))
            
#             with ui.column().classes('w-full gap-2 p-2'):
#                 session = self.state.session
#                 environment = Environment.from_string(session.environment)
#                 cathodic = CathodicProtection.from_string(session.cathodic_protection)
                
#                 # Environment type
#                 self._inputs['environment'] = ui.select(
#                     label='Environment',
#                     options={'AIR': 'Air', 'MARINE': 'Marine'},
#                     value=environment.value
#                 ).classes('w-full')
#                 self._inputs['environment'].on('update:model-value',
#                     lambda e: self._on_environment_change(e.args))
                
#                 # In weld (always visible)
#                 self._inputs['in_weld'] = ui.switch(
#                     'Crack in Weld HAZ',
#                     value=session.in_weld
#                 )
#                 self._inputs['in_weld'].on('update:model-value',
#                     lambda e: self._on_in_weld_change(e.args))
                
#                 # Cathodic protection - CONDITIONAL visibility
#                 with ui.column().classes('w-full') as self._cathodic_container:
#                     self._inputs['cathodic'] = ui.select(
#                         label='Cathodic Protection',
#                         options={
#                             'FREE': 'Free Corrosion',
#                             '-850': '-850 mV',
#                             '-1100': '-1100 mV',
#                         },
#                         value=cathodic.value
#                     ).classes('w-full')
#                     self._inputs['cathodic'].on('update:model-value',
#                         lambda e: self._on_cathodic_change(e.args))
                
#                 # Set initial visibility
#                 self._update_cathodic_visibility()
                
#                 ui.separator()
                
#                 # Paris law parameters display
#                 ui.label('Paris Law Parameters').classes('text-xs text-grey-7 font-bold')
                
#                 with ui.column().classes('w-full gap-1 bg-grey-2 p-2 rounded') as self._paris_display:
#                     self._build_paris_display()
    
#     def _on_environment_change(self, value: str):
#         """Handle environment change."""
#         self.handlers.on_environment_change('environment', value)
#         self._update_cathodic_visibility()
#         self._update_paris_display()
    
#     def _on_in_weld_change(self, value: bool):
#         """Handle in_weld change."""
#         self.handlers.on_environment_change('in_weld', value)
#         self._update_paris_display()
    
#     def _on_cathodic_change(self, value: str):
#         """Handle cathodic protection change."""
#         self.handlers.on_environment_change('cathodic_protection', value)
#         self._update_paris_display()
    
#     def _update_cathodic_visibility(self):
#         """Show/hide cathodic protection based on environment."""
#         if self._cathodic_container:
#             session = self.state.session
#             if session is None:
#                 return
#             environment = Environment.from_string(session.environment)
#             is_marine = environment.needs_cathodic_protection
#             self._cathodic_container.set_visibility(is_marine)
    
#     def set_cathodic_enabled(self, enabled: bool):
#         """
#         Enable/disable cathodic protection based on environment.
        
#         Uses readonly prop to prevent editing without triggering events.
#         Called by handlers when environment changes.
#         """
#         if 'cathodic' not in self._inputs:
#             return
        
#         cat_input = self._inputs['cathodic']
        
#         if enabled:
#             cat_input.props(remove='readonly')
#             cat_input.classes(remove='opacity-50 bg-gray-100')
#             if self._cathodic_container:
#                 self._cathodic_container.set_visibility(True)
#         else:
#             cat_input.props('readonly')
#             cat_input.classes(add='opacity-50 bg-gray-100')
#             if self._cathodic_container:
#                 self._cathodic_container.set_visibility(False)

#     def _build_paris_display(self):
#         """Build Paris law parameter display."""
#         session = self.state.session
#         if session is None:
#             return
        
#         paris = session.get_paris_law()  # Returns ParisLawParams
        
#         # Stage 1
#         ui.label(f'Stage 1: C = {paris.C1:.2e}, m = {paris.m1:.2f}').classes('text-sm font-mono')
        
#         # Stage 2 (if two-stage)
#         if paris.is_two_stage:
#             ui.label(f'Stage 2: C = {paris.C2:.2e}, m = {paris.m2:.2f}').classes('text-sm font-mono')
#             ui.label(f'ΔK transition = {paris.delta_K_transition:.0f} MPa√m').classes('text-sm font-mono')
        
#         # Threshold
#         if paris.delta_K_th > 0:
#             ui.label(f'ΔK threshold = {paris.delta_K_th:.0f} MPa√m').classes('text-sm font-mono')
#         else:
#             ui.label('No threshold (ΔK_th = 0)').classes('text-sm font-mono text-grey-6')
    
#     def _update_paris_display(self):
#         """Refresh Paris law display."""
#         if self._paris_display:
#             self._paris_display.clear()
#             with self._paris_display:
#                 self._build_paris_display()
    
#     def refresh(self):
#         """Refresh inputs from state."""
#         session = self.state.session
#         if session is None:
#             return
        
#         environment = Environment.from_string(session.environment)
#         cathodic = CathodicProtection.from_string(session.cathodic_protection)
        
#         if 'environment' in self._inputs:
#             self._inputs['environment'].value = environment.value
#         if 'in_weld' in self._inputs:
#             self._inputs['in_weld'].value = session.in_weld
#         if 'cathodic' in self._inputs:
#             self._inputs['cathodic'].value = cathodic.value
        
#         self._update_cathodic_visibility()
#         self._update_paris_display()










# #Latest version:
# # app/screens/fatigue/single/components/input_panels/environment_panel.py
# """Environment settings input panel component."""

# from nicegui import ui
# from typing import TYPE_CHECKING
# import math

# from app.services.fatigue.types import Environment, CathodicProtection

# if TYPE_CHECKING:
#     from ...state import FatigueSingleState
#     from ...handlers import FatigueSingleHandlers


# # Unit conversion: MPa√mm -> MPa√m
# SQRT_1000 = math.sqrt(1000)  # ≈ 31.62


# class EnvironmentPanel:
#     """
#     Environment settings panel for Paris law selection.
    
#     Cathodic protection is ONLY visible when Environment = MARINE.
    
#     MATLAB PARITY NOTES:
#     - Paris law thresholds are in MPa√mm (NOT MPa√m)
#     - MATLAB getCrackGrowthParam.m: dK values like 63, 170, 405 are MPa√mm
#     """
    
#     def __init__(self, state: 'FatigueSingleState', handlers: 'FatigueSingleHandlers'):
#         self.state = state
#         self.handlers = handlers
        
#         self._inputs = {}
#         self._paris_display = None
#         self._cathodic_container = None
        
#         self._build()
    
#     def _build(self):
#         """Build the panel UI."""
#         with ui.expansion('Environment', icon='waves',
#                          value=self.state.expanded_panels.get('environment', False)) as exp:
#             exp.on('update:model-value', lambda e: self.handlers.on_panel_expand('environment', e.args))
            
#             with ui.column().classes('w-full gap-2 p-2'):
#                 session = self.state.session
#                 environment = Environment.from_string(session.environment)
#                 cathodic = CathodicProtection.from_string(session.cathodic_protection)
                
#                 # Environment type
#                 self._inputs['environment'] = ui.select(
#                     label='Environment',
#                     options={'AIR': 'Air', 'MARINE': 'Marine'},
#                     value=environment.value
#                 ).classes('w-full')
#                 self._inputs['environment'].on('update:model-value',
#                     lambda e: self._on_environment_change(e.args))
                
#                 # In weld (always visible)
#                 self._inputs['in_weld'] = ui.switch(
#                     'Crack in Weld HAZ',
#                     value=session.in_weld
#                 )
#                 self._inputs['in_weld'].on('update:model-value',
#                     lambda e: self._on_in_weld_change(e.args))
                
#                 # Cathodic protection - CONDITIONAL visibility
#                 with ui.column().classes('w-full') as self._cathodic_container:
#                     self._inputs['cathodic'] = ui.select(
#                         label='Cathodic Protection',
#                         options={
#                             'FREE': 'Free Corrosion',
#                             '-850': '-850 mV',
#                             '-1100': '-1100 mV',
#                         },
#                         value=cathodic.value
#                     ).classes('w-full')
#                     self._inputs['cathodic'].on('update:model-value',
#                         lambda e: self._on_cathodic_change(e.args))
                
#                 # Set initial visibility
#                 self._update_cathodic_visibility()
                
#                 ui.separator()
                
#                 # Paris law parameters display
#                 ui.label('Paris Law Parameters').classes('text-xs text-grey-7 font-bold')
                
#                 # Unit note
#                 with ui.row().classes('w-full items-center gap-1'):
#                     ui.icon('info', size='xs').classes('text-blue-500')
#                     ui.label('ΔK units: MPa√mm (per MATLAB)').classes('text-xs text-grey-6 italic')
                
#                 with ui.column().classes('w-full gap-1 bg-grey-2 p-2 rounded') as self._paris_display:
#                     self._build_paris_display()
    
#     def _on_environment_change(self, value: str):
#         """Handle environment change."""
#         self.handlers.on_environment_change('environment', value)
#         self._update_cathodic_visibility()
#         self._update_paris_display()
    
#     def _on_in_weld_change(self, value: bool):
#         """Handle in_weld change."""
#         self.handlers.on_environment_change('in_weld', value)
#         self._update_paris_display()
    
#     def _on_cathodic_change(self, value: str):
#         """Handle cathodic protection change."""
#         self.handlers.on_environment_change('cathodic_protection', value)
#         self._update_paris_display()
    
#     def _update_cathodic_visibility(self):
#         """Show/hide cathodic protection based on environment."""
#         if self._cathodic_container:
#             session = self.state.session
#             if session is None:
#                 return
#             environment = Environment.from_string(session.environment)
#             is_marine = environment.needs_cathodic_protection
#             self._cathodic_container.set_visibility(is_marine)
    
#     def set_cathodic_enabled(self, enabled: bool):
#         """
#         Enable/disable cathodic protection based on environment.
#         """
#         if 'cathodic' not in self._inputs:
#             return
        
#         cat_input = self._inputs['cathodic']
        
#         if enabled:
#             cat_input.props(remove='readonly')
#             cat_input.classes(remove='opacity-50 bg-gray-100')
#             if self._cathodic_container:
#                 self._cathodic_container.set_visibility(True)
#         else:
#             cat_input.props('readonly')
#             cat_input.classes(add='opacity-50 bg-gray-100')
#             if self._cathodic_container:
#                 self._cathodic_container.set_visibility(False)

#     def _build_paris_display(self):
#         """
#         Build Paris law parameter display.
        
#         CRITICAL: All ΔK values are in MPa√mm (per MATLAB getCrackGrowthParam.m)
#         Show both units for clarity.
#         """
#         session = self.state.session
#         if session is None:
#             return
        
#         paris = session.get_paris_law()  # Returns ParisLawParams
        
#         # Stage 1
#         ui.label(f'Stage 1: C₁ = {paris.C1:.2e}, m₁ = {paris.m1:.2f}').classes('text-sm font-mono')
        
#         # Stage 2 (if two-stage)
#         if paris.is_two_stage:
#             ui.label(f'Stage 2: C₂ = {paris.C2:.2e}, m₂ = {paris.m2:.2f}').classes('text-sm font-mono')
            
#             # Transition - show both units
#             trans_sqrt_m = paris.delta_K_transition / SQRT_1000
#             ui.label(
#                 f'ΔK transition = {paris.delta_K_transition:.0f} MPa√mm '
#                 f'({trans_sqrt_m:.1f} MPa√m)'
#             ).classes('text-sm font-mono')
        
#         # Threshold - show both units
#         if paris.delta_K_th > 0:
#             th_sqrt_m = paris.delta_K_th / SQRT_1000
#             ui.label(
#                 f'ΔK threshold = {paris.delta_K_th:.0f} MPa√mm '
#                 f'({th_sqrt_m:.1f} MPa√m)'
#             ).classes('text-sm font-mono')
#         else:
#             ui.label('No threshold (ΔK_th = 0)').classes('text-sm font-mono text-grey-6')
        
#         # Source info
#         source_parts = []
#         if paris.environment:
#             source_parts.append(paris.environment)
#         if paris.in_weld is not None:
#             source_parts.append('in weld' if paris.in_weld else 'base metal')
#         if paris.cathodic:
#             source_parts.append(paris.cathodic)
        
#         if source_parts:
#             ui.label(f'Source: {" / ".join(source_parts)}').classes('text-xs text-grey-6 mt-1')
    
#     def _update_paris_display(self):
#         """Refresh Paris law display."""
#         if self._paris_display:
#             self._paris_display.clear()
#             with self._paris_display:
#                 self._build_paris_display()
    
#     def refresh(self):
#         """Refresh inputs from state."""
#         session = self.state.session
#         if session is None:
#             return
        
#         environment = Environment.from_string(session.environment)
#         cathodic = CathodicProtection.from_string(session.cathodic_protection)
        
#         if 'environment' in self._inputs:
#             self._inputs['environment'].value = environment.value
#         if 'in_weld' in self._inputs:
#             self._inputs['in_weld'].value = session.in_weld
#         if 'cathodic' in self._inputs:
#             self._inputs['cathodic'].value = cathodic.value
        
#         self._update_cathodic_visibility()
#         self._update_paris_display()







# # app/screens/fatigue/single/components/input_panels/environment_panel.py
# """Environment settings input panel component."""

# from nicegui import ui
# from typing import TYPE_CHECKING
# import math

# from app.services.fatigue.types import Environment, CathodicProtection
# from app.screens.fatigue.shared.collapsible_card import CollapsibleCard

# if TYPE_CHECKING:
#     from ...state import FatigueSingleState
#     from ...handlers import FatigueSingleHandlers


# # Unit conversion: MPa√mm -> MPa√m
# SQRT_1000 = math.sqrt(1000)  # ≈ 31.62


# class EnvironmentPanel:
#     """
#     Environment settings panel for Paris law selection.
    
#     Cathodic protection is ONLY visible when Environment = MARINE.
    
#     MATLAB PARITY NOTES:
#     - Paris law thresholds are in MPa√mm (NOT MPa√m)
#     - MATLAB getCrackGrowthParam.m: dK values like 63, 170, 405 are MPa√mm
#     """
    
#     def __init__(self, state: 'FatigueSingleState', handlers: 'FatigueSingleHandlers'):
#         self.state = state
#         self.handlers = handlers
        
#         self._inputs = {}
#         self._paris_display = None
#         self._cathodic_col = None
#         self._card = None
        
#         self._build()
    
#     def _build(self):
#         """Build the panel UI."""
#         session = self.state.session
#         environment = Environment.from_string(session.environment)
#         cathodic = CathodicProtection.from_string(session.cathodic_protection)
        
#         print(f"DEBUG _build:")
#         print(f"  session.environment = {repr(session.environment)}")
#         print(f"  session.cathodic_protection = {repr(session.cathodic_protection)}")
#         print(f"  environment = {environment}, environment.value = {repr(environment.value)}")
#         print(f"  cathodic = {cathodic}, cathodic.value = {repr(cathodic.value)}")
#         print(f"  Environment.ui_options() = {Environment.ui_options()}")
#         print(f"  CathodicProtection.ui_options() = {CathodicProtection.ui_options()}")
        
#         with CollapsibleCard(
#             'Environment',
#             icon='waves',
#             expanded=self.state.expanded_panels.get('environment', False),
#             on_toggle=lambda e: self.handlers.on_panel_expand('environment', e)
#         ) as self._card:
            
#             # ===========================================================
#             # ENVIRONMENT SETTINGS
#             # ===========================================================
#             ui.label('SETTINGS').classes('text-xs font-medium text-gray-400 tracking-wide')
            
#             # Environment type
#             with ui.column().classes('w-full gap-1'):
#                 ui.label('Environment').classes('text-sm font-medium text-gray-600')
#                 # self._inputs['environment'] = ui.select(
#                 #     options=Environment.ui_options(),
#                 #     value=environment.value
#                 # ).classes('w-full').props('outlined dense')
#                 # self._inputs['environment'].on('update:model-value',
#                 #     lambda e: self._on_environment_change(e.args))
#                 self._inputs['environment'] = ui.select(
#                     options=Environment.ui_options(),
#                     value=environment.value,
#                     on_change=lambda e: self._on_environment_change(e.value),
#                 ).classes('w-full').props('outlined dense')
            
#             # In weld switch
#             with ui.row().classes('w-full items-center justify-between py-1'):
#                 ui.label('Crack in Weld HAZ').classes('text-sm font-medium text-gray-600')
#                 # self._inputs['in_weld'] = ui.switch(
#                 #     value=session.in_weld
#                 # ).props('dense')
#                 # self._inputs['in_weld'].on('update:model-value',
#                 #     lambda e: self._on_in_weld_change(e.args))
#                 self._inputs['in_weld'] = ui.switch(
#                     value=bool(session.in_weld),
#                     on_change=lambda e: self._on_in_weld_change(e.value),
#                 ).props('dense')
            
#             # Cathodic protection - CONDITIONAL visibility
#             with ui.column().classes('w-full gap-1') as self._cathodic_col:
#                 ui.label('Cathodic Protection').classes('text-sm font-medium text-gray-600')
#                 # self._inputs['cathodic'] = ui.select(
#                 #     options=CathodicProtection.ui_options(),
#                 #     value=cathodic.value
#                 # ).classes('w-full').props('outlined dense')
#                 # self._inputs['cathodic'].on('update:model-value',
#                 #     lambda e: self._on_cathodic_change(e.args))
#                 self._inputs['cathodic'] = ui.select(
#                     options=CathodicProtection.ui_options(),
#                     value=cathodic.value,
#                     on_change=lambda e: self._on_cathodic_change(e.value),
#                 ).classes('w-full').props('outlined dense')
            
#             # Set initial visibility
#             self._update_cathodic_visibility()
            
#             # Divider
#             ui.element('div').classes('w-full h-px bg-gray-100 my-2')
            
#             # ===========================================================
#             # PARIS LAW PARAMETERS
#             # ===========================================================
#             with ui.row().classes('w-full items-center justify-between'):
#                 ui.label('PARIS LAW').classes('text-xs font-medium text-gray-400 tracking-wide')
#                 with ui.row().classes('items-center gap-1'):
#                     ui.icon('info', size='xs').classes('text-blue-400')
#                     ui.label('MPa√mm').classes('text-[10px] text-gray-400 italic')
            
#             with ui.card().classes('w-full bg-gray-50 border border-gray-100 mt-1').props('flat') as self._paris_display:
#                 with ui.column().classes('w-full gap-1').style('padding: 8px 10px;'):
#                     self._build_paris_display()
    
    
#     def _on_environment_change(self, value):
#         # """Handle environment change."""
#         # if isinstance(value, (list, tuple)):
#         #     value = value[0] if value else None
        
#         # Let the enum handle all parsing
#         env = Environment.from_string(value)
        
#         self.handlers.on_environment_change('environment', env.value)
#         self._update_cathodic_visibility()
#         self._update_paris_display()


#     def _on_in_weld_change(self, value):
#         # """Handle in_weld change."""
#         # if isinstance(value, (list, tuple)):
#         #     value = value[0] if value else None
        
#         # Convert to bool then to int for DB
#         value = bool(value)
        
#         self.handlers.on_environment_change('in_weld', value)
#         self._update_paris_display()


#     def _on_cathodic_change(self, value):
#         # """Handle cathodic protection change."""
#         # if isinstance(value, (list, tuple)):
#         #     value = value[0] if value else None
        
#         # Let the enum handle all parsing
#         cathodic = CathodicProtection.from_string(value)
        
#         self.handlers.on_environment_change('cathodic_protection', cathodic.value)
#         self._update_paris_display()
        
#     def _update_cathodic_visibility(self):
#         """Show/hide cathodic protection based on environment."""
#         if self._cathodic_col:
#             session = self.state.session
#             if session is None:
#                 return
#             environment = Environment.from_string(session.environment)
#             is_marine = environment.needs_cathodic_protection
#             self._cathodic_col.set_visibility(is_marine)
    
#     def set_cathodic_enabled(self, enabled: bool):
#         """Enable/disable cathodic protection based on environment."""
#         if 'cathodic' not in self._inputs:
#             return
        
#         cat_input = self._inputs['cathodic']
        
#         if enabled:
#             cat_input.props(remove='readonly')
#             cat_input.classes(remove='opacity-50')
#             if self._cathodic_col:
#                 self._cathodic_col.set_visibility(True)
#         else:
#             cat_input.props('readonly')
#             cat_input.classes(add='opacity-50')
#             if self._cathodic_col:
#                 self._cathodic_col.set_visibility(False)

#     def _build_paris_display(self):
#         """
#         Build Paris law parameter display.
        
#         CRITICAL: All ΔK values are in MPa√mm (per MATLAB getCrackGrowthParam.m)
#         """
#         session = self.state.session
#         if session is None:
#             return
        
#         paris = session.get_paris_law()
        
#         # Stage 1 - all on one row
#         with ui.row().classes('w-full items-center gap-2 text-xs'):
#             ui.label('Stage 1:').classes('text-gray-500')
#             ui.label(f'C₁={paris.C1:.2e}').classes('font-mono text-gray-700')
#             ui.label(f'm₁={paris.m1:.2f}').classes('font-mono text-gray-700')
        
#         # Stage 2 (if two-stage) - all on one row
#         if paris.is_two_stage:
#             with ui.row().classes('w-full items-center gap-2 text-xs'):
#                 ui.label('Stage 2:').classes('text-gray-500')
#                 ui.label(f'C₂={paris.C2:.2e}').classes('font-mono text-gray-700')
#                 ui.label(f'm₂={paris.m2:.2f}').classes('font-mono text-gray-700')
            
#             # Transition
#             trans_sqrt_m = paris.delta_K_transition / SQRT_1000
#             with ui.row().classes('w-full items-center gap-1 text-xs'):
#                 ui.label('ΔK trans:').classes('text-gray-500')
#                 ui.label(f'{paris.delta_K_transition:.0f}').classes('font-mono text-gray-700')
#                 ui.label(f'({trans_sqrt_m:.1f} MPa√m)').classes('text-gray-400')
        
#         # Threshold
#         if paris.delta_K_th > 0:
#             th_sqrt_m = paris.delta_K_th / SQRT_1000
#             with ui.row().classes('w-full items-center gap-1 text-xs'):
#                 ui.label('ΔK th:').classes('text-gray-500')
#                 ui.label(f'{paris.delta_K_th:.0f}').classes('font-mono text-gray-700')
#                 ui.label(f'({th_sqrt_m:.1f} MPa√m)').classes('text-gray-400')
#         else:
#             ui.label('No threshold').classes('text-xs text-gray-400 italic')
        
#         # Source info
#         source_parts = []
#         if paris.environment:
#             source_parts.append(paris.environment)
#         if paris.in_weld is not None:
#             source_parts.append('weld' if paris.in_weld else 'base')
#         if paris.cathodic:
#             source_parts.append(paris.cathodic)
        
#         if source_parts:
#             ui.element('div').classes('w-full h-px bg-gray-200 my-1')
#             ui.label(f'{" / ".join(source_parts)}').classes('text-[10px] text-gray-400')

    
#     def _update_paris_display(self):
#         """Refresh Paris law display."""
#         if self._paris_display:
#             self._paris_display.clear()
#             with self._paris_display:
#                 with ui.column().classes('w-full gap-1').style('padding: 8px 10px;'):
#                     self._build_paris_display()
    
#     def refresh(self):
#         """Refresh inputs from state."""
#         session = self.state.session
#         if session is None:
#             return
        
#         environment = Environment.from_string(session.environment)
#         cathodic = CathodicProtection.from_string(session.cathodic_protection)
        
#         if 'environment' in self._inputs:
#             self._inputs['environment'].value = environment.value
#         if 'in_weld' in self._inputs:
#             self._inputs['in_weld'].value = session.in_weld
#         if 'cathodic' in self._inputs:
#             self._inputs['cathodic'].value = cathodic.value
        
#         self._update_cathodic_visibility()
#         self._update_paris_display()








# app/screens/fatigue/single/components/input_panels/environment_panel.py
"""
Environment settings input panel component.

UPDATED: Paris law parameters are now EDITABLE.

Features:
- Environment, In-weld, Cathodic selections -> auto-populate Paris params
- User can override any Paris value at any time
- "Reset to Standard" button appears when values differ from standard
- Visual indicator when using custom values
- All ΔK values in MPa√mm (matching MATLAB)
"""

import math
from nicegui import ui
from typing import TYPE_CHECKING

from app.services.fatigue.types import (
    Environment, CathodicProtection, ParisLawParams
)
from app.screens.fatigue.shared.collapsible_card import CollapsibleCard

if TYPE_CHECKING:
    from ...state import FatigueSingleState
    from ...handlers import FatigueSingleHandlers

# For unit conversion display
SQRT_1000 = math.sqrt(1000)  # ~31.62, converts MPa√mm to MPa√m


class EnvironmentPanel:
    """
    Environment settings panel with EDITABLE Paris law parameters.
    
    Architecture:
    - Environment selection drives Paris law defaults
    - Paris inputs always editable
    - "Modified" badge + Reset button when custom values used
    - All ΔK values in MPa√mm (matching MATLAB)
    """
    
    def __init__(self, state: 'FatigueSingleState', handlers: 'FatigueSingleHandlers'):
        self.state = state
        self.handlers = handlers
        
        self._inputs = {}
        self._cathodic_col = None
        self._paris_container = None
        self._modified_badge = None
        self._reset_btn = None
        self._threshold_warning = None
        self._th_conversion_label = None
        self._source_label = None
        self._card = None
        
        self._build()
    
    def _build(self):
        """Build the panel UI."""
        session = self.state.session
        environment = Environment.from_string(session.environment)
        cathodic = CathodicProtection.from_string(session.cathodic_protection)
        paris = session.get_paris_law()
        
        with CollapsibleCard(
            'Environment',
            icon='waves',
            expanded=self.state.expanded_panels.get('environment', False),
            on_toggle=lambda e: self.handlers.on_panel_expand('environment', e)
        ) as self._card:
            
            # ===========================================================
            # ENVIRONMENT SELECTION
            # ===========================================================
            ui.label('ENVIRONMENT').classes('text-xs font-medium text-gray-400 tracking-wide')
            
            # Environment type
            with ui.column().classes('w-full gap-1'):
                ui.label('Type').classes('text-sm font-medium text-gray-600')
                self._inputs['environment'] = ui.select(
                    options=Environment.ui_options(),
                    value=environment.value,
                    on_change=lambda e: self._on_environment_change(e.value),
                ).classes('w-full').props('outlined dense')
            
            # In weld HAZ
            with ui.row().classes('w-full items-center justify-between py-1'):
                ui.label('Crack in Weld HAZ').classes('text-sm font-medium text-gray-600')
                self._inputs['in_weld'] = ui.switch(
                    value=bool(session.in_weld),
                    on_change=lambda e: self._on_in_weld_change(e.value),
                ).props('dense')
            
            # Cathodic protection - CONDITIONAL visibility
            with ui.column().classes('w-full gap-1') as self._cathodic_col:
                ui.label('Cathodic Protection').classes('text-sm font-medium text-gray-600')
                self._inputs['cathodic'] = ui.select(
                    options=CathodicProtection.ui_options(),
                    value=cathodic.value,
                    on_change=lambda e: self._on_cathodic_change(e.value),
                ).classes('w-full').props('outlined dense')
            
            # Set initial visibility
            self._update_cathodic_visibility()
            
            # Divider
            ui.element('div').classes('w-full h-px bg-gray-100 my-2')
            
            # ===========================================================
            # PARIS LAW PARAMETERS (EDITABLE)
            # ===========================================================
            with ui.row().classes('w-full items-center justify-between'):
                with ui.row().classes('items-center gap-2'):
                    ui.label('PARIS LAW').classes('text-xs font-medium text-gray-400 tracking-wide')
                    # Modified badge (initially hidden)
                    self._modified_badge = ui.badge('Modified', color='orange').props('outline')
                    self._modified_badge.set_visibility(False)
                
                with ui.row().classes('items-center gap-1'):
                    # Reset button (initially hidden)
                    self._reset_btn = ui.button(
                        icon='refresh',
                        on_click=self._on_paris_reset
                    ).props('flat dense size=sm').classes('text-gray-500')
                    self._reset_btn.tooltip('Reset to standard values')
                    self._reset_btn.set_visibility(False)
                    
                    ui.icon('info', size='xs').classes('text-blue-400').tooltip(
                        'All ΔK values in MPa√mm. C produces da/dN in m/cycle.'
                    )
            
            # Paris law inputs
            # with ui.card().classes('w-full bg-gray-50 border border-gray-100 mt-1').props('flat') as self._paris_container:
            #     with ui.column().classes('w-full gap-2').style('padding: 10px;'):
            #         self._build_paris_inputs(paris)

            with ui.column().classes('w-full gap-2 mt-1'):
                self._build_paris_inputs(paris)
            
            # Source info display
            with ui.row().classes('w-full items-center gap-1 mt-1'):
                ui.icon('label', size='xs').classes('text-gray-400')
                self._source_label = ui.label('').classes('text-[10px] text-gray-400')
            
            self._update_source_label()
            self.update_modified_indicator()
    
    # def _build_paris_inputs(self, paris: ParisLawParams):
    #     """Build the editable Paris law input fields - compact inline style."""
        
    #     # Stage 1 - compact inline row
    #     with ui.row().classes('w-full items-center gap-2 text-xs'):
    #         ui.label('Stage 1:').classes('text-gray-500 w-14')
    #         ui.label('C₁=').classes('text-gray-500')
    #         self._inputs['paris_C1'] = ui.number(
    #             value=paris.C1,
    #             format='%.2e',
    #             on_change=lambda e: self._on_paris_change('paris_C1', e.value),
    #         ).classes('w-24').props('dense borderless input-class="text-xs font-mono text-center"')
    #         ui.label('m₁=').classes('text-gray-500')
    #         self._inputs['paris_m1'] = ui.number(
    #             value=paris.m1,
    #             format='%.2f',
    #             step=0.01,
    #             on_change=lambda e: self._on_paris_change('paris_m1', e.value),
    #         ).classes('w-14').props('dense borderless input-class="text-xs font-mono text-center"')
        
    #     # Stage 2 - compact inline row
    #     with ui.row().classes('w-full items-center gap-2 text-xs'):
    #         ui.label('Stage 2:').classes('text-gray-500 w-14')
    #         ui.label('C₂=').classes('text-gray-500')
    #         self._inputs['paris_C2'] = ui.number(
    #             value=paris.C2 if paris.C2 is not None else paris.C1,
    #             format='%.2e',
    #             on_change=lambda e: self._on_paris_change('paris_C2', e.value),
    #         ).classes('w-24').props('dense borderless input-class="text-xs font-mono text-center"')
    #         ui.label('m₂=').classes('text-gray-500')
    #         self._inputs['paris_m2'] = ui.number(
    #             value=paris.m2 if paris.m2 is not None else paris.m1,
    #             format='%.2f',
    #             step=0.01,
    #             on_change=lambda e: self._on_paris_change('paris_m2', e.value),
    #         ).classes('w-14').props('dense borderless input-class="text-xs font-mono text-center"')
        
    #     # ΔK transition - compact inline row
    #     trans_sqrt_m = paris.delta_K_transition / SQRT_1000
    #     with ui.row().classes('w-full items-center gap-1 text-xs'):
    #         ui.label('ΔK trans:').classes('text-gray-500 w-14')
    #         self._inputs['paris_delta_K_trans'] = ui.number(
    #             value=paris.delta_K_transition,
    #             format='%.0f',
    #             min=0,
    #             on_change=lambda e: self._on_paris_change('paris_delta_K_trans', e.value),
    #         ).classes('w-16').props('dense borderless input-class="text-xs font-mono text-center"')
    #         ui.label(f'({trans_sqrt_m:.1f} MPa√m)').classes('text-gray-400')
        
    #     # ΔK threshold - compact inline row
    #     th_sqrt_m = paris.delta_K_th / SQRT_1000 if paris.delta_K_th > 0 else 0
    #     with ui.row().classes('w-full items-center gap-1 text-xs'):
    #         ui.label('ΔK th:').classes('text-gray-500 w-14')
    #         self._inputs['paris_delta_K_th'] = ui.number(
    #             value=paris.delta_K_th,
    #             format='%.0f',
    #             min=0,
    #             on_change=lambda e: self._on_paris_change('paris_delta_K_th', e.value),
    #         ).classes('w-16').props('dense borderless input-class="text-xs font-mono text-center"')
    #         self._th_conversion_label = ui.label(f'({th_sqrt_m:.1f} MPa√m)').classes('text-gray-400')
        
    #     # Warning for zero threshold
    #     self._threshold_warning = ui.label(
    #         '! No threshold'
    #     ).classes('text-[10px] text-orange-600 italic')
    #     self._threshold_warning.set_visibility(paris.delta_K_th == 0)

    def _build_paris_inputs(self, paris: ParisLawParams):
        """Build the editable Paris law input fields - matching panel style."""
        
        # C₁ (Stage 1 coefficient)
        with ui.column().classes('w-full gap-1'):
            ui.label('C₁ (Stage 1 coefficient)').classes('text-sm font-medium text-gray-600')
            self._inputs['paris_C1'] = ui.number(
                value=paris.C1,
                format='%.2e',
                on_change=lambda e: self._on_paris_change('paris_C1', e.value),
            ).classes('w-full').props('outlined dense')
        
        # m₁ (Stage 1 exponent)
        with ui.column().classes('w-full gap-1'):
            ui.label('m₁ (Stage 1 exponent)').classes('text-sm font-medium text-gray-600')
            self._inputs['paris_m1'] = ui.number(
                value=paris.m1,
                format='%.2f',
                step=0.01,
                on_change=lambda e: self._on_paris_change('paris_m1', e.value),
            ).classes('w-full').props('outlined dense')
        
        # C₂ (Stage 2 coefficient)
        with ui.column().classes('w-full gap-1'):
            ui.label('C₂ (Stage 2 coefficient)').classes('text-sm font-medium text-gray-600')
            self._inputs['paris_C2'] = ui.number(
                value=paris.C2 if paris.C2 is not None else paris.C1,
                format='%.2e',
                on_change=lambda e: self._on_paris_change('paris_C2', e.value),
            ).classes('w-full').props('outlined dense')
        
        # m₂ (Stage 2 exponent)
        with ui.column().classes('w-full gap-1'):
            ui.label('m₂ (Stage 2 exponent)').classes('text-sm font-medium text-gray-600')
            self._inputs['paris_m2'] = ui.number(
                value=paris.m2 if paris.m2 is not None else paris.m1,
                format='%.2f',
                step=0.01,
                on_change=lambda e: self._on_paris_change('paris_m2', e.value),
            ).classes('w-full').props('outlined dense')
        
        # ΔK transition
        trans_sqrt_m = paris.delta_K_transition / SQRT_1000
        with ui.column().classes('w-full gap-1'):
            with ui.row().classes('items-center gap-1'):
                ui.label('ΔK transition').classes('text-sm font-medium text-gray-600')
                ui.label(f'({trans_sqrt_m:.1f} MPa√m)').classes('text-xs text-gray-400')
            self._inputs['paris_delta_K_trans'] = ui.number(
                value=paris.delta_K_transition,
                format='%.1f',
                min=0,
                suffix='MPa√mm',
                on_change=lambda e: self._on_paris_change('paris_delta_K_trans', e.value),
            ).classes('w-full').props('outlined dense')
        
        # ΔK threshold
        th_sqrt_m = paris.delta_K_th / SQRT_1000 if paris.delta_K_th > 0 else 0
        with ui.column().classes('w-full gap-1'):
            with ui.row().classes('items-center gap-1'):
                ui.label('ΔK threshold').classes('text-sm font-medium text-gray-600')
                self._th_conversion_label = ui.label(f'({th_sqrt_m:.1f} MPa√m)').classes('text-xs text-gray-400')
            self._inputs['paris_delta_K_th'] = ui.number(
                value=paris.delta_K_th,
                format='%.1f',
                min=0,
                suffix='MPa√mm',
                on_change=lambda e: self._on_paris_change('paris_delta_K_th', e.value),
            ).classes('w-full').props('outlined dense')
        
        # Warning for zero threshold
        self._threshold_warning = ui.label(
            '! No threshold - crack always grows'
        ).classes('text-xs text-orange-600 italic')
        self._threshold_warning.set_visibility(paris.delta_K_th == 0)
    
    def _on_environment_change(self, value):
        """Pass to handler - no business logic here."""
        env = Environment.from_string(value)
        self.handlers.on_environment_change('environment', env.value)
    
    def _on_in_weld_change(self, value):
        """Pass to handler - no business logic here."""
        self.handlers.on_environment_change('in_weld', bool(value))
    
    def _on_cathodic_change(self, value):
        """Pass to handler - no business logic here."""
        cathodic = CathodicProtection.from_string(value)
        self.handlers.on_environment_change('cathodic_protection', cathodic.value)
    
    # def _on_paris_change(self, field: str, value):
    #     """Pass to handler - no business logic here."""
    #     if value is None:
    #         return
    #     try:
    #         value = float(value)
    #     except (TypeError, ValueError):
    #         return
    #     self.handlers.on_paris_change(field, value)

    def _on_paris_change(self, field: str, value):
        """Pass to handler - no business logic here."""
        if value is None:
            return
        try:
            value = float(value)
        except (TypeError, ValueError):
            return
        self.handlers.on_paris_change(field, value)
        
        # Update threshold conversion label
        if field == 'paris_delta_K_th' and self._th_conversion_label:
            th_sqrt_m = value / SQRT_1000 if value > 0 else 0
            self._th_conversion_label.text = f'({th_sqrt_m:.1f} MPa√m)'
    
    def _on_paris_reset(self):
        """Pass to handler - no business logic here."""
        self.handlers.on_paris_reset()
    
    
    def update_modified_indicator(self):
        """Update modified badge visibility. Called by handler."""
        session = self.state.session
        if session is None:
            return
        
        is_modified = any([
            getattr(session, 'paris_C1', None) is not None,
            getattr(session, 'paris_m1', None) is not None,
            getattr(session, 'paris_C2', None) is not None,
            getattr(session, 'paris_m2', None) is not None,
            getattr(session, 'paris_delta_K_th', None) is not None,
            getattr(session, 'paris_delta_K_trans', None) is not None,
        ])
        
        if self._modified_badge:
            self._modified_badge.set_visibility(is_modified)
        if self._reset_btn:
            self._reset_btn.set_visibility(is_modified)
    
    def _update_source_label(self):
        """Update the source info label."""
        session = self.state.session
        if session is None or self._source_label is None:
            return
        
        paris = session.get_paris_law()
        
        source_parts = []
        if paris.environment:
            env_str = paris.environment if isinstance(paris.environment, str) else paris.environment.value
            source_parts.append(env_str)
        if paris.in_weld is not None:
            source_parts.append('HAZ' if paris.in_weld else 'Base')
        if paris.cathodic:
            cat_str = paris.cathodic if isinstance(paris.cathodic, str) else paris.cathodic.value
            source_parts.append(cat_str)
        
        if getattr(paris, 'is_custom', False):
            source_parts.append('(custom)')
        
        self._source_label.text = ' / '.join(source_parts) if source_parts else 'Standard'
    
    def _update_cathodic_visibility(self):
        """Show/hide cathodic protection based on environment."""
        if self._cathodic_col:
            session = self.state.session
            if session is None:
                return
            environment = Environment.from_string(session.environment)
            is_marine = environment.needs_cathodic_protection
            self._cathodic_col.set_visibility(is_marine)
    
    def set_cathodic_enabled(self, enabled: bool):
        """Enable/disable cathodic protection based on environment."""
        if 'cathodic' not in self._inputs:
            return
        
        cat_input = self._inputs['cathodic']
        
        if enabled:
            cat_input.props(remove='readonly')
            cat_input.classes(remove='opacity-50')
            if self._cathodic_col:
                self._cathodic_col.set_visibility(True)
        else:
            cat_input.props('readonly')
            cat_input.classes(add='opacity-50')
            if self._cathodic_col:
                self._cathodic_col.set_visibility(False)
    
    def refresh(self):
        """Refresh all UI from state. Called by handler."""
        session = self.state.session
        if session is None:
            return
        
        environment = Environment.from_string(session.environment)
        cathodic = CathodicProtection.from_string(session.cathodic_protection)
        paris = session.get_paris_law()
        
        # Environment inputs
        if 'environment' in self._inputs:
            self._inputs['environment'].value = environment.value
        if 'in_weld' in self._inputs:
            self._inputs['in_weld'].value = bool(session.in_weld)
        if 'cathodic' in self._inputs:
            self._inputs['cathodic'].value = cathodic.value
        
        # Paris inputs
        if 'paris_C1' in self._inputs:
            self._inputs['paris_C1'].value = paris.C1
        if 'paris_m1' in self._inputs:
            self._inputs['paris_m1'].value = paris.m1
        if 'paris_C2' in self._inputs:
            self._inputs['paris_C2'].value = paris.C2 if paris.C2 is not None else paris.C1
        if 'paris_m2' in self._inputs:
            self._inputs['paris_m2'].value = paris.m2 if paris.m2 is not None else paris.m1
        if 'paris_delta_K_th' in self._inputs:
            self._inputs['paris_delta_K_th'].value = paris.delta_K_th
        if 'paris_delta_K_trans' in self._inputs:
            self._inputs['paris_delta_K_trans'].value = paris.delta_K_transition
        
        self._update_cathodic_visibility()
        self.update_modified_indicator()
        self._update_source_label()
        
        # Threshold warning
        if self._threshold_warning:
            self._threshold_warning.set_visibility(paris.delta_K_th == 0)