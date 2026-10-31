# # app/screens/fatigue/single/components/input_panels/material_panel.py
# """Material properties input panel component."""

# from nicegui import ui
# from typing import TYPE_CHECKING

# if TYPE_CHECKING:
#     from ...state import FatigueSingleState
#     from ...handlers import FatigueSingleHandlers


# class MaterialPanel:
#     """
#     Material properties input panel.
    
#     Two sets of properties:
#     - Pipe-Pipe weld material
#     - Pipe-Flange weld material
    
#     Calculated displays:
#     - Kmat (fracture toughness)
#     - Lr_max (plastic collapse limit)
#     """
    
#     def __init__(self, state: 'FatigueSingleState', handlers: 'FatigueSingleHandlers'):
#         self.state = state
#         self.handlers = handlers
        
#         # Input refs
#         self._inputs = {}
#         self._kmat_labels = {}
#         self._lr_max_labels = {}
#         self.tabs = None
#         self.pp_tab = None
#         self.pf_tab = None
#         self._build()
    
#     def _build(self):
#         """Build the panel UI."""
#         with ui.expansion('Material Properties', icon='science',
#                          value=self.state.expanded_panels.get('material', True)) as exp:
#             exp.on('update:model-value', lambda e: self.handlers.on_panel_expand('material', e.args))
            
#             with ui.tabs().classes('w-full') as self.tabs:
#                 self.pp_tab = ui.tab('Pipe-Pipe', icon='commit')
#                 self.pf_tab = ui.tab('Pipe-Flange', icon='mediation')
            
#             with ui.tab_panels(self.tabs, value=self.pp_tab).classes('w-full'):
#                 # Pipe-Pipe tab
#                 with ui.tab_panel(self.pp_tab):
#                     self._build_material_inputs('pipe_pipe', self.state.config.material_pipe_pipe)
                
#                 # Pipe-Flange tab
#                 with ui.tab_panel(self.pf_tab):
#                     self._build_material_inputs('pipe_flange', self.state.config.material_pipe_flange)
    
#     def _build_material_inputs(self, weld_type: str, material):
#         """Build material inputs for a weld type."""
#         with ui.column().classes('w-full gap-2 p-2'):
#             # Yield strength
#             inp = ui.number(
#                 label='Yield Strength (σy)',
#                 value=material.yield_strength_mpa,
#                 min=100, max=1000, step=1,
#                 suffix='MPa'
#             ).classes('w-full')
#             inp.on('update:model-value',
#                 lambda e, wt=weld_type: self.handlers.on_material_change(wt, 'yield_strength_mpa', e.args))
#             self._inputs[f'{weld_type}_yield'] = inp
            
#             # Ultimate strength
#             inp = ui.number(
#                 label='Ultimate Strength (σu)',
#                 value=material.ultimate_strength_mpa,
#                 min=150, max=1500, step=1,
#                 suffix='MPa'
#             ).classes('w-full')
#             inp.on('update:model-value',
#                 lambda e, wt=weld_type: self.handlers.on_material_change(wt, 'ultimate_strength_mpa', e.args))
#             self._inputs[f'{weld_type}_ultimate'] = inp
            
#             # Elastic modulus
#             inp = ui.number(
#                 label='Elastic Modulus (E)',
#                 value=material.elastic_modulus_mpa,
#                 min=100000, max=250000, step=1000,
#                 suffix='MPa'
#             ).classes('w-full')
#             inp.on('update:model-value',
#                 lambda e, wt=weld_type: self.handlers.on_material_change(wt, 'elastic_modulus_mpa', e.args))
#             self._inputs[f'{weld_type}_modulus'] = inp
            
#             # CTOD
#             inp = ui.number(
#                 label='CTOD (δmat)',
#                 value=material.ctod_mm,
#                 min=0.01, max=2.0, step=0.01,
#                 suffix='mm',
#                 format='%.3f'
#             ).classes('w-full')
#             inp.on('update:model-value',
#                 lambda e, wt=weld_type: self.handlers.on_material_change(wt, 'ctod_mm', e.args))
#             self._inputs[f'{weld_type}_ctod'] = inp
            
#             ui.separator()
            
#             # Calculated values
#             ui.label('Calculated').classes('text-xs text-grey-7 font-bold')
#             with ui.row().classes('w-full gap-4'):
#                 with ui.column().classes('gap-1'):
#                     ui.label('Kmat').classes('text-xs text-grey')
#                     self._kmat_labels[weld_type] = ui.label(
#                         f'{material.kmat_mpa_sqrt_m:.1f} MPa√m'
#                     ).classes('text-sm font-medium')
                
#                 with ui.column().classes('gap-1'):
#                     ui.label('Lr,max').classes('text-xs text-grey')
#                     self._lr_max_labels[weld_type] = ui.label(
#                         f'{material.lr_max:.3f}'
#                     ).classes('text-sm font-medium')
    
#     def update_calculated(self):
#         """Update calculated field displays."""
#         for weld_type, label in self._kmat_labels.items():
#             if weld_type == 'pipe_pipe':
#                 mat = self.state.config.material_pipe_pipe
#             else:
#                 mat = self.state.config.material_pipe_flange
#             label.set_text(f'{mat.kmat_mpa_sqrt_m:.1f} MPa√m')
        
#         for weld_type, label in self._lr_max_labels.items():
#             if weld_type == 'pipe_pipe':
#                 mat = self.state.config.material_pipe_pipe
#             else:
#                 mat = self.state.config.material_pipe_flange
#             label.set_text(f'{mat.lr_max:.3f}')
    
#     def set_active_tab(self, index: int):
#         '''Switch to tab by index (0=PP, 1=PF).'''
#         if self.tabs is None:
#             return
        
#         if index == 0 and self.pp_tab:
#             self.tabs.set_value(self.pp_tab)
#         elif index == 1 and self.pf_tab:
#             self.tabs.set_value(self.pf_tab)
    
#     def set_tab_enabled(self, index: int, enabled: bool):
#         '''Enable/disable a tab by index (0=PP, 1=PF).'''
#         tab = self.pp_tab if index == 0 else self.pf_tab
        
#         if tab:
#             if enabled:
#                 tab.classes(remove='opacity-50')
#                 tab.props(remove='disable')
#             else:
#                 tab.classes(add='opacity-50')
#                 tab.props('disable')

#     def refresh(self):
#         """Refresh inputs from state."""
#         # Update pipe-pipe inputs
#         pp = self.state.config.material_pipe_pipe
#         if f'pipe_pipe_yield' in self._inputs:
#             self._inputs['pipe_pipe_yield'].value = pp.yield_strength_mpa
#             self._inputs['pipe_pipe_ultimate'].value = pp.ultimate_strength_mpa
#             self._inputs['pipe_pipe_modulus'].value = pp.elastic_modulus_mpa
#             self._inputs['pipe_pipe_ctod'].value = pp.ctod_mm
        
#         # Update pipe-flange inputs
#         pf = self.state.config.material_pipe_flange
#         if f'pipe_flange_yield' in self._inputs:
#             self._inputs['pipe_flange_yield'].value = pf.yield_strength_mpa
#             self._inputs['pipe_flange_ultimate'].value = pf.ultimate_strength_mpa
#             self._inputs['pipe_flange_modulus'].value = pf.elastic_modulus_mpa
#             self._inputs['pipe_flange_ctod'].value = pf.ctod_mm
        
#         self.update_calculated()


# ===========================================================================
# DISABLE FIELDS INSIDE TABS - Not the tabs themselves
# ===========================================================================
#
# Strategy: 
# - Keep tabs clickable (user can view both)
# - Disable all INPUT FIELDS inside the inactive tab
# - Add visual indicator showing which tab is "active" for calculation
#
# This avoids tab-switch events entirely.
# ===========================================================================


# -----------------------------------------------------------------------------
# MATERIAL PANEL - Full replacement
# File: app/screens/fatigue/single/components/input_panels/material_panel.py
# -----------------------------------------------------------------------------

# """Material properties input panel component."""

# from nicegui import ui
# from typing import TYPE_CHECKING, Dict, List

# if TYPE_CHECKING:
#     from ...state import FatigueSingleState
#     from ...handlers import FatigueSingleHandlers


# class MaterialPanel:
#     """
#     Material properties input panel.
    
#     Two sets of properties:
#     - Pipe-Pipe weld material
#     - Pipe-Flange weld material
    
#     Fields in the inactive tab are disabled.
#     """
    
#     def __init__(self, state: 'FatigueSingleState', handlers: 'FatigueSingleHandlers'):
#         self.state = state
#         self.handlers = handlers
        
#         # Input refs by weld type
#         self._inputs: Dict[str, ui.number] = {}
#         self._kmat_labels = {}
#         self._lr_max_labels = {}
        
#         # For disabling fields
#         self._pp_inputs: List[ui.number] = []
#         self._pf_inputs: List[ui.number] = []
        
#         # Tab indicators
#         self._pp_status = None
#         self._pf_status = None
        
#         self._build()
    
#     def _build(self):
#         """Build the panel UI."""
#         with ui.expansion('Material Properties', icon='science',
#                          value=self.state.expanded_panels.get('material', True)) as exp:
#             exp.on('update:model-value', lambda e: self.handlers.on_panel_expand('material', e.args))
            
#             with ui.tabs().classes('w-full') as tabs:
#                 pp_tab = ui.tab('Pipe-Pipe', icon='commit')
#                 pf_tab = ui.tab('Pipe-Flange', icon='mediation')
            
#             with ui.tab_panels(tabs, value=pp_tab).classes('w-full'):
#                 # Pipe-Pipe tab
#                 with ui.tab_panel(pp_tab):
#                     # Status indicator
#                     self._pp_status = ui.label('OK Active').classes(
#                         'text-xs px-2 py-1 rounded bg-green-100 text-green-700 mb-2'
#                     )
#                     self._build_material_inputs('pipe_pipe', self.state.config.material_pipe_pipe)
                
#                 # Pipe-Flange tab
#                 with ui.tab_panel(pf_tab):
#                     # Status indicator
#                     self._pf_status = ui.label('Not used for current weld type').classes(
#                         'text-xs px-2 py-1 rounded bg-gray-100 text-gray-500 mb-2'
#                     )
#                     self._build_material_inputs('pipe_flange', self.state.config.material_pipe_flange)
    
#     def _build_material_inputs(self, weld_type: str, material):
#         """Build material inputs for a weld type."""
#         inputs_list = self._pp_inputs if weld_type == 'pipe_pipe' else self._pf_inputs
        
#         with ui.column().classes('w-full gap-2 p-2'):
#             # Yield strength
#             inp = ui.number(
#                 label='Yield Strength (σy)',
#                 value=material.yield_strength_mpa,
#                 min=100, max=1000, step=1,
#                 suffix='MPa'
#             ).classes('w-full')
#             inp.on('blur',
#                 lambda e, wt=weld_type: self.handlers.on_material_change(wt, 'yield_strength_mpa', e.sender.value))
#             self._inputs[f'{weld_type}_yield'] = inp
#             inputs_list.append(inp)
            
#             # Ultimate strength
#             inp = ui.number(
#                 label='Ultimate Strength (σu)',
#                 value=material.ultimate_strength_mpa,
#                 min=150, max=1500, step=1,
#                 suffix='MPa'
#             ).classes('w-full')
#             inp.on('blur',
#                 lambda e, wt=weld_type: self.handlers.on_material_change(wt, 'ultimate_strength_mpa', e.sender.value))
#             self._inputs[f'{weld_type}_ultimate'] = inp
#             inputs_list.append(inp)
            
#             # Elastic modulus
#             inp = ui.number(
#                 label='Elastic Modulus (E)',
#                 value=material.elastic_modulus_mpa,
#                 min=100000, max=250000, step=1000,
#                 suffix='MPa'
#             ).classes('w-full')
#             inp.on('blur',
#                 lambda e, wt=weld_type: self.handlers.on_material_change(wt, 'elastic_modulus_mpa', e.sender.value))
#             self._inputs[f'{weld_type}_modulus'] = inp
#             inputs_list.append(inp)
            
#             # CTOD
#             inp = ui.number(
#                 label='CTOD (δmat)',
#                 value=material.ctod_mm,
#                 min=0.01, max=2.0, step=0.01,
#                 suffix='mm',
#                 format='%.3f'
#             ).classes('w-full')
#             inp.on('blur',
#                 lambda e, wt=weld_type: self.handlers.on_material_change(wt, 'ctod_mm', e.sender.value))
#             self._inputs[f'{weld_type}_ctod'] = inp
#             inputs_list.append(inp)
            
#             ui.separator()
            
#             # Calculated values
#             ui.label('Calculated').classes('text-xs text-grey-7 font-bold')
#             with ui.row().classes('w-full gap-4'):
#                 with ui.column().classes('gap-1'):
#                     ui.label('Kmat').classes('text-xs text-grey')
#                     self._kmat_labels[weld_type] = ui.label(
#                         f'{material.kmat_mpa_sqrt_m:.1f} MPa√m'
#                     ).classes('text-sm font-medium')
                
#                 with ui.column().classes('gap-1'):
#                     ui.label('Lr,max').classes('text-xs text-grey')
#                     self._lr_max_labels[weld_type] = ui.label(
#                         f'{material.lr_max:.3f}'
#                     ).classes('text-sm font-medium')
    
#     def set_active_weld_type(self, is_pipe_pipe: bool):
#         """Make fields readonly based on weld type."""
#         # PP fields
#         for inp in self._pp_inputs:
#             if is_pipe_pipe:
#                 inp.props(remove='readonly')
#                 inp.classes(remove='opacity-50 bg-gray-100')
#             else:
#                 inp.props('readonly')
#                 inp.classes(add='opacity-50 bg-gray-100')
        
#         # PF fields
#         for inp in self._pf_inputs:
#             if is_pipe_pipe:
#                 inp.props('readonly')
#                 inp.classes(add='opacity-50 bg-gray-100')
#             else:
#                 inp.props(remove='readonly')
#                 inp.classes(remove='opacity-50 bg-gray-100')
        
#         # Update status indicators
#         if self._pp_status:
#             if is_pipe_pipe:
#                 self._pp_status.set_text('OK Active - values used in calculation')
#                 self._pp_status.classes(remove='bg-gray-100 text-gray-500')
#                 self._pp_status.classes(add='bg-green-100 text-green-700')
#             else:
#                 self._pp_status.set_text('Not used for current weld type')
#                 self._pp_status.classes(remove='bg-green-100 text-green-700')
#                 self._pp_status.classes(add='bg-gray-100 text-gray-500')
        
#         if self._pf_status:
#             if is_pipe_pipe:
#                 self._pf_status.set_text('Not used for current weld type')
#                 self._pf_status.classes(remove='bg-green-100 text-green-700')
#                 self._pf_status.classes(add='bg-gray-100 text-gray-500')
#             else:
#                 self._pf_status.set_text('OK Active - values used in calculation')
#                 self._pf_status.classes(remove='bg-gray-100 text-gray-500')
#                 self._pf_status.classes(add='bg-green-100 text-green-700')
    
#     def update_calculated(self):
#         """Update calculated field displays."""
#         for weld_type, label in self._kmat_labels.items():
#             if weld_type == 'pipe_pipe':
#                 mat = self.state.config.material_pipe_pipe
#             else:
#                 mat = self.state.config.material_pipe_flange
#             label.set_text(f'{mat.kmat_mpa_sqrt_m:.1f} MPa√m')
        
#         for weld_type, label in self._lr_max_labels.items():
#             if weld_type == 'pipe_pipe':
#                 mat = self.state.config.material_pipe_pipe
#             else:
#                 mat = self.state.config.material_pipe_flange
#             label.set_text(f'{mat.lr_max:.3f}')
    
#     def refresh(self):
#         """Refresh inputs from state."""
#         pp = self.state.config.material_pipe_pipe
#         if 'pipe_pipe_yield' in self._inputs:
#             self._inputs['pipe_pipe_yield'].value = pp.yield_strength_mpa
#             self._inputs['pipe_pipe_ultimate'].value = pp.ultimate_strength_mpa
#             self._inputs['pipe_pipe_modulus'].value = pp.elastic_modulus_mpa
#             self._inputs['pipe_pipe_ctod'].value = pp.ctod_mm
        
#         pf = self.state.config.material_pipe_flange
#         if 'pipe_flange_yield' in self._inputs:
#             self._inputs['pipe_flange_yield'].value = pf.yield_strength_mpa
#             self._inputs['pipe_flange_ultimate'].value = pf.ultimate_strength_mpa
#             self._inputs['pipe_flange_modulus'].value = pf.elastic_modulus_mpa
#             self._inputs['pipe_flange_ctod'].value = pf.ctod_mm
        
#         self.update_calculated()


# # app/screens/fatigue/single/components/input_panels/material_panel.py
# """Material properties input panel component."""

# from nicegui import ui
# from typing import TYPE_CHECKING, Dict, List

# if TYPE_CHECKING:
#     from ...state import FatigueSingleState
#     from ...handlers import FatigueSingleHandlers


# class MaterialPanel:
#     """
#     Material properties input panel.
    
#     Two sets of properties:
#     - Pipe-Pipe weld material (for weld type B)
#     - Pipe-Flange weld material (for weld types A and C)
    
#     Fields in the inactive tab are marked readonly with visual indication.
#     """
    
#     def __init__(self, state: 'FatigueSingleState', handlers: 'FatigueSingleHandlers'):
#         self.state = state
#         self.handlers = handlers
        
#         # Input refs by weld type
#         self._inputs: Dict[str, ui.number] = {}
#         self._kmat_labels = {}
#         self._lr_max_labels = {}
        
#         # For readonly control
#         self._pp_inputs: List[ui.number] = []
#         self._pf_inputs: List[ui.number] = []
        
#         # Status indicators
#         self._pp_status = None
#         self._pf_status = None
        
#         self._build()
    
#     def _build(self):
#         """Build the panel UI."""
#         with ui.expansion('Material Properties', icon='science',
#                          value=self.state.expanded_panels.get('material', True)) as exp:
#             exp.on('update:model-value', lambda e: self.handlers.on_panel_expand('material', e.args))
            
#             with ui.tabs().classes('w-full') as tabs:
#                 pp_tab = ui.tab('Pipe-Pipe', icon='commit')
#                 pf_tab = ui.tab('Pipe-Flange', icon='mediation')
            
#             with ui.tab_panels(tabs, value=pp_tab).classes('w-full'):
#                 # Pipe-Pipe tab
#                 with ui.tab_panel(pp_tab):
#                     self._pp_status = ui.label('OK Active').classes(
#                         'text-xs px-2 py-1 rounded bg-green-100 text-green-700 mb-2'
#                     )
#                     self._build_material_inputs('pipe_pipe', self.state.config.material_pipe_pipe)
                
#                 # Pipe-Flange tab
#                 with ui.tab_panel(pf_tab):
#                     self._pf_status = ui.label('Not used for current weld type').classes(
#                         'text-xs px-2 py-1 rounded bg-gray-100 text-gray-500 mb-2'
#                     )
#                     self._build_material_inputs('pipe_flange', self.state.config.material_pipe_flange)
    
#     def _build_material_inputs(self, weld_type: str, material):
#         """Build material inputs for a weld type."""
#         inputs_list = self._pp_inputs if weld_type == 'pipe_pipe' else self._pf_inputs
        
#         with ui.column().classes('w-full gap-2 p-2'):
#             # Yield strength
#             inp = ui.number(
#                 label='Yield Strength (σy)',
#                 value=material.yield_strength_mpa,
#                 min=100, max=1000, step=1,
#                 suffix='MPa'
#             ).classes('w-full')
#             inp.on('update:model-value',
#                 lambda e, wt=weld_type: self.handlers.on_material_change(wt, 'yield_strength_mpa', e.args))
#             self._inputs[f'{weld_type}_yield'] = inp
#             inputs_list.append(inp)
            
#             # Ultimate strength
#             inp = ui.number(
#                 label='Ultimate Strength (σu)',
#                 value=material.ultimate_strength_mpa,
#                 min=150, max=1500, step=1,
#                 suffix='MPa'
#             ).classes('w-full')
#             inp.on('update:model-value',
#                 lambda e, wt=weld_type: self.handlers.on_material_change(wt, 'ultimate_strength_mpa', e.args))
#             self._inputs[f'{weld_type}_ultimate'] = inp
#             inputs_list.append(inp)
            
#             # Elastic modulus
#             inp = ui.number(
#                 label='Elastic Modulus (E)',
#                 value=material.elastic_modulus_mpa,
#                 min=100000, max=250000, step=1000,
#                 suffix='MPa'
#             ).classes('w-full')
#             inp.on('update:model-value',
#                 lambda e, wt=weld_type: self.handlers.on_material_change(wt, 'elastic_modulus_mpa', e.args))
#             self._inputs[f'{weld_type}_modulus'] = inp
#             inputs_list.append(inp)
            
#             # CTOD
#             inp = ui.number(
#                 label='CTOD (δmat)',
#                 value=material.ctod_mm,
#                 min=0.01, max=2.0, step=0.01,
#                 suffix='mm',
#                 format='%.3f'
#             ).classes('w-full')
#             inp.on('update:model-value',
#                 lambda e, wt=weld_type: self.handlers.on_material_change(wt, 'ctod_mm', e.args))
#             self._inputs[f'{weld_type}_ctod'] = inp
#             inputs_list.append(inp)
            
#             ui.separator()
            
#             # Calculated values
#             ui.label('Calculated').classes('text-xs text-grey-7 font-bold')
#             with ui.row().classes('w-full gap-4'):
#                 with ui.column().classes('gap-1'):
#                     ui.label('Kmat').classes('text-xs text-grey')
#                     self._kmat_labels[weld_type] = ui.label(
#                         f'{material.kmat_mpa_sqrt_m:.1f} MPa√m'
#                     ).classes('text-sm font-medium')
                
#                 with ui.column().classes('gap-1'):
#                     ui.label('Lr,max').classes('text-xs text-grey')
#                     self._lr_max_labels[weld_type] = ui.label(
#                         f'{material.lr_max:.3f}'
#                     ).classes('text-sm font-medium')
    
#     def set_active_weld_type(self, is_pipe_pipe: bool):
#         """
#         Set fields readonly based on which weld type is active.
        
#         Args:
#             is_pipe_pipe: True if Pipe-Pipe (weld B), False if Pipe-Flange (weld A/C)
#         """
#         # PP fields: editable if is_pipe_pipe, readonly otherwise
#         for inp in self._pp_inputs:
#             if is_pipe_pipe:
#                 inp.props(remove='readonly')
#                 inp.classes(remove='opacity-50 bg-gray-100')
#             else:
#                 inp.props('readonly')
#                 inp.classes(add='opacity-50 bg-gray-100')
        
#         # PF fields: editable if NOT is_pipe_pipe, readonly otherwise
#         for inp in self._pf_inputs:
#             if is_pipe_pipe:
#                 inp.props('readonly')
#                 inp.classes(add='opacity-50 bg-gray-100')
#             else:
#                 inp.props(remove='readonly')
#                 inp.classes(remove='opacity-50 bg-gray-100')
        
#         # Update status indicators
#         if self._pp_status:
#             if is_pipe_pipe:
#                 self._pp_status.set_text('OK Active - values used in calculation')
#                 self._pp_status.classes(remove='bg-gray-100 text-gray-500')
#                 self._pp_status.classes(add='bg-green-100 text-green-700')
#             else:
#                 self._pp_status.set_text('Not used for current weld type')
#                 self._pp_status.classes(remove='bg-green-100 text-green-700')
#                 self._pp_status.classes(add='bg-gray-100 text-gray-500')
        
#         if self._pf_status:
#             if is_pipe_pipe:
#                 self._pf_status.set_text('Not used for current weld type')
#                 self._pf_status.classes(remove='bg-green-100 text-green-700')
#                 self._pf_status.classes(add='bg-gray-100 text-gray-500')
#             else:
#                 self._pf_status.set_text('OK Active - values used in calculation')
#                 self._pf_status.classes(remove='bg-gray-100 text-gray-500')
#                 self._pf_status.classes(add='bg-green-100 text-green-700')
    
#     def update_calculated(self):
#         """Update calculated field displays."""
#         for weld_type, label in self._kmat_labels.items():
#             if weld_type == 'pipe_pipe':
#                 mat = self.state.config.material_pipe_pipe
#             else:
#                 mat = self.state.config.material_pipe_flange
#             label.set_text(f'{mat.kmat_mpa_sqrt_m:.1f} MPa√m')
        
#         for weld_type, label in self._lr_max_labels.items():
#             if weld_type == 'pipe_pipe':
#                 mat = self.state.config.material_pipe_pipe
#             else:
#                 mat = self.state.config.material_pipe_flange
#             label.set_text(f'{mat.lr_max:.3f}')
    
#     def refresh(self):
#         """Refresh inputs from state."""
#         pp = self.state.config.material_pipe_pipe
#         if 'pipe_pipe_yield' in self._inputs:
#             self._inputs['pipe_pipe_yield'].value = pp.yield_strength_mpa
#             self._inputs['pipe_pipe_ultimate'].value = pp.ultimate_strength_mpa
#             self._inputs['pipe_pipe_modulus'].value = pp.elastic_modulus_mpa
#             self._inputs['pipe_pipe_ctod'].value = pp.ctod_mm
        
#         pf = self.state.config.material_pipe_flange
#         if 'pipe_flange_yield' in self._inputs:
#             self._inputs['pipe_flange_yield'].value = pf.yield_strength_mpa
#             self._inputs['pipe_flange_ultimate'].value = pf.ultimate_strength_mpa
#             self._inputs['pipe_flange_modulus'].value = pf.elastic_modulus_mpa
#             self._inputs['pipe_flange_ctod'].value = pf.ctod_mm
        
#         self.update_calculated()










# #Lateast version:
# # app/screens/fatigue/single/components/input_panels/material_panel.py
# """Material properties input panel component."""

# from nicegui import ui
# from typing import TYPE_CHECKING, Dict, List

# if TYPE_CHECKING:
#     from ...state import FatigueSingleState
#     from ...handlers import FatigueSingleHandlers


# class MaterialPanel:
#     """
#     Material properties input panel.
    
#     Two sets of properties:
#     - Pipe-Pipe weld material (for weld type B)
#     - Pipe-Flange weld material (for weld types A and C)
    
#     Fields in the inactive tab are marked readonly with visual indication.
#     """
    
#     def __init__(self, state: 'FatigueSingleState', handlers: 'FatigueSingleHandlers'):
#         self.state = state
#         self.handlers = handlers
        
#         # Input refs by weld type
#         self._inputs: Dict[str, ui.number] = {}
#         self._kmat_labels = {}
#         self._lr_max_labels = {}
        
#         # For readonly control
#         self._pp_inputs: List[ui.number] = []
#         self._pf_inputs: List[ui.number] = []
        
#         # Status indicators
#         self._pp_status = None
#         self._pf_status = None
        
#         self._build()
    
#     def _build(self):
#         """Build the panel UI."""
#         with ui.expansion('Material Properties', icon='science',
#                          value=self.state.expanded_panels.get('material', True)) as exp:
#             exp.on('update:model-value', lambda e: self.handlers.on_panel_expand('material', e.args))
            
#             session = self.state.session
#             mat_pp = session.get_material_pp()  # Returns MaterialProperties
#             mat_pf = session.get_material_pf()  # Returns MaterialProperties
            
#             with ui.tabs().classes('w-full') as tabs:
#                 pp_tab = ui.tab('Pipe-Pipe', icon='commit')
#                 pf_tab = ui.tab('Pipe-Flange', icon='mediation')
            
#             with ui.tab_panels(tabs, value=pp_tab).classes('w-full'):
#                 # Pipe-Pipe tab
#                 with ui.tab_panel(pp_tab):
#                     self._pp_status = ui.label('OK Active').classes(
#                         'text-xs px-2 py-1 rounded bg-green-100 text-green-700 mb-2'
#                     )
#                     self._build_material_inputs('pipe_pipe', mat_pp)
                
#                 # Pipe-Flange tab
#                 with ui.tab_panel(pf_tab):
#                     self._pf_status = ui.label('Not used for current weld type').classes(
#                         'text-xs px-2 py-1 rounded bg-gray-100 text-gray-500 mb-2'
#                     )
#                     self._build_material_inputs('pipe_flange', mat_pf)
    
#     def _build_material_inputs(self, weld_type: str, material):
#         """Build material inputs for a weld type."""
#         inputs_list = self._pp_inputs if weld_type == 'pipe_pipe' else self._pf_inputs
        
#         with ui.column().classes('w-full gap-2 p-2'):
#             # Yield strength
#             inp = ui.number(
#                 label='Yield Strength (σy)',
#                 value=material.yield_strength_mpa,
#                 min=100, max=1000, step=1,
#                 suffix='MPa'
#             ).classes('w-full')
#             inp.on('update:model-value',
#                 lambda e, wt=weld_type: self.handlers.on_material_change(wt, 'yield_strength_mpa', e.args))
#             self._inputs[f'{weld_type}_yield'] = inp
#             inputs_list.append(inp)
            
#             # Ultimate strength
#             inp = ui.number(
#                 label='Ultimate Strength (σu)',
#                 value=material.ultimate_strength_mpa,
#                 min=150, max=1500, step=1,
#                 suffix='MPa'
#             ).classes('w-full')
#             inp.on('update:model-value',
#                 lambda e, wt=weld_type: self.handlers.on_material_change(wt, 'ultimate_strength_mpa', e.args))
#             self._inputs[f'{weld_type}_ultimate'] = inp
#             inputs_list.append(inp)
            
#             # Elastic modulus
#             inp = ui.number(
#                 label='Elastic Modulus (E)',
#                 value=material.elastic_modulus_mpa,
#                 min=100000, max=250000, step=1000,
#                 suffix='MPa'
#             ).classes('w-full')
#             inp.on('update:model-value',
#                 lambda e, wt=weld_type: self.handlers.on_material_change(wt, 'elastic_modulus_mpa', e.args))
#             self._inputs[f'{weld_type}_modulus'] = inp
#             inputs_list.append(inp)
            
#             # Poisson ratio
#             inp = ui.number(
#                 label="Poisson's Ratio (ν)",
#                 value=material.poisson_ratio,
#                 min=0.1, max=0.49, step=0.01,
#                 format='%.2f'
#             ).classes('w-full')
#             inp.on('update:model-value',
#                 lambda e, wt=weld_type: self.handlers.on_material_change(wt, 'poisson_ratio', e.args))
#             self._inputs[f'{weld_type}_poisson'] = inp
#             inputs_list.append(inp)
            
#             # CTOD
#             inp = ui.number(
#                 label='CTOD (δmat)',
#                 value=material.ctod_mm,
#                 min=0.01, max=2.0, step=0.01,
#                 suffix='mm',
#                 format='%.3f'
#             ).classes('w-full')
#             inp.on('update:model-value',
#                 lambda e, wt=weld_type: self.handlers.on_material_change(wt, 'ctod_mm', e.args))
#             self._inputs[f'{weld_type}_ctod'] = inp
#             inputs_list.append(inp)
            
#             ui.separator()
            
#             # Calculated values (use MaterialProperties computed properties)
#             ui.label('Calculated').classes('text-xs text-grey-7 font-bold')
#             with ui.row().classes('w-full gap-4'):
#                 with ui.column().classes('gap-1'):
#                     ui.label('Kmat').classes('text-xs text-grey')
#                     self._kmat_labels[weld_type] = ui.label(
#                         f'{material.kmat_mpa_sqrt_m:.1f} MPa√m'
#                     ).classes('text-sm font-medium')
                
#                 with ui.column().classes('gap-1'):
#                     ui.label('Lr,max').classes('text-xs text-grey')
#                     self._lr_max_labels[weld_type] = ui.label(
#                         f'{material.lr_max:.3f}'
#                     ).classes('text-sm font-medium')
    
#     def set_active_weld_type(self, is_pipe_pipe: bool):
#         """
#         Set fields readonly based on which weld type is active.
        
#         Args:
#             is_pipe_pipe: True if Pipe-Pipe (weld B), False if Pipe-Flange (weld A/C)
#         """
#         # PP fields: editable if is_pipe_pipe, readonly otherwise
#         for inp in self._pp_inputs:
#             if is_pipe_pipe:
#                 inp.props(remove='readonly')
#                 inp.classes(remove='opacity-50 bg-gray-100')
#             else:
#                 inp.props('readonly')
#                 inp.classes(add='opacity-50 bg-gray-100')
        
#         # PF fields: editable if NOT is_pipe_pipe, readonly otherwise
#         for inp in self._pf_inputs:
#             if is_pipe_pipe:
#                 inp.props('readonly')
#                 inp.classes(add='opacity-50 bg-gray-100')
#             else:
#                 inp.props(remove='readonly')
#                 inp.classes(remove='opacity-50 bg-gray-100')
        
#         # Update status indicators
#         if self._pp_status:
#             if is_pipe_pipe:
#                 self._pp_status.set_text('OK Active - values used in calculation')
#                 self._pp_status.classes(remove='bg-gray-100 text-gray-500')
#                 self._pp_status.classes(add='bg-green-100 text-green-700')
#             else:
#                 self._pp_status.set_text('Not used for current weld type')
#                 self._pp_status.classes(remove='bg-green-100 text-green-700')
#                 self._pp_status.classes(add='bg-gray-100 text-gray-500')
        
#         if self._pf_status:
#             if is_pipe_pipe:
#                 self._pf_status.set_text('Not used for current weld type')
#                 self._pf_status.classes(remove='bg-green-100 text-green-700')
#                 self._pf_status.classes(add='bg-gray-100 text-gray-500')
#             else:
#                 self._pf_status.set_text('OK Active - values used in calculation')
#                 self._pf_status.classes(remove='bg-gray-100 text-gray-500')
#                 self._pf_status.classes(add='bg-green-100 text-green-700')
    
#     def update_calculated(self):
#         """Update calculated field displays."""
#         session = self.state.session
#         if session is None:
#             return
        
#         mat_pp = session.get_material_pp()
#         mat_pf = session.get_material_pf()
        
#         if 'pipe_pipe' in self._kmat_labels:
#             self._kmat_labels['pipe_pipe'].set_text(f'{mat_pp.kmat_mpa_sqrt_m:.1f} MPa√m')
#         if 'pipe_flange' in self._kmat_labels:
#             self._kmat_labels['pipe_flange'].set_text(f'{mat_pf.kmat_mpa_sqrt_m:.1f} MPa√m')
        
#         if 'pipe_pipe' in self._lr_max_labels:
#             self._lr_max_labels['pipe_pipe'].set_text(f'{mat_pp.lr_max:.3f}')
#         if 'pipe_flange' in self._lr_max_labels:
#             self._lr_max_labels['pipe_flange'].set_text(f'{mat_pf.lr_max:.3f}')
    
#     def refresh(self):
#         """Refresh inputs from state."""
#         session = self.state.session
#         if session is None:
#             return
        
#         mat_pp = session.get_material_pp()
#         mat_pf = session.get_material_pf()
        
#         if 'pipe_pipe_yield' in self._inputs:
#             self._inputs['pipe_pipe_yield'].value = mat_pp.yield_strength_mpa
#             self._inputs['pipe_pipe_ultimate'].value = mat_pp.ultimate_strength_mpa
#             self._inputs['pipe_pipe_modulus'].value = mat_pp.elastic_modulus_mpa
#             self._inputs['pipe_pipe_poisson'].value = mat_pp.poisson_ratio
#             self._inputs['pipe_pipe_ctod'].value = mat_pp.ctod_mm
        
#         if 'pipe_flange_yield' in self._inputs:
#             self._inputs['pipe_flange_yield'].value = mat_pf.yield_strength_mpa
#             self._inputs['pipe_flange_ultimate'].value = mat_pf.ultimate_strength_mpa
#             self._inputs['pipe_flange_modulus'].value = mat_pf.elastic_modulus_mpa
#             self._inputs['pipe_flange_poisson'].value = mat_pf.poisson_ratio
#             self._inputs['pipe_flange_ctod'].value = mat_pf.ctod_mm
        
#         self.update_calculated()


















# app/screens/fatigue/single/components/input_panels/material_panel.py
"""Material properties input panel component."""

from nicegui import ui
from typing import TYPE_CHECKING, Dict, List

from app.screens.fatigue.shared.collapsible_card import CollapsibleCard

if TYPE_CHECKING:
    from ...state import FatigueSingleState
    from ...handlers import FatigueSingleHandlers


class MaterialPanel:
    """
    Material properties input panel.
    
    Two sets of properties:
    - Pipe-Pipe weld material (for weld type B)
    - Pipe-Flange weld material (for weld types A and C)
    
    Fields in the inactive tab are marked readonly with visual indication.
    """
    
    def __init__(self, state: 'FatigueSingleState', handlers: 'FatigueSingleHandlers'):
        self.state = state
        self.handlers = handlers
        
        # Input refs by weld type
        self._inputs: Dict[str, ui.number] = {}
        self._kmat_labels = {}
        self._lr_max_labels = {}
        
        # For readonly control
        self._pp_inputs: List[ui.number] = []
        self._pf_inputs: List[ui.number] = []
        
        # Status indicators
        self._pp_status = None
        self._pf_status = None
        
        self._card = None
        self._build()
    
    def _build(self):
        """Build the panel UI."""
        session = self.state.session
        mat_pp = session.get_material_pp()
        mat_pf = session.get_material_pf()
        
        # Determine initial active weld type for badge
        is_pipe_pipe = session.weld_type == 'B'
        badge = 'Pipe-Pipe' if is_pipe_pipe else 'Pipe-Flange'
        
        with CollapsibleCard(
            'Material Properties',
            icon='science',
            expanded=self.state.expanded_panels.get('material', True),
            badge=badge,
            on_toggle=lambda e: self.handlers.on_panel_expand('material', e)
        ) as self._card:
            
            # Tabs
            with ui.tabs().classes('w-full').props('dense') as tabs:
                pp_tab = ui.tab('Pipe-Pipe', icon='commit')
                pf_tab = ui.tab('Pipe-Flange', icon='mediation')
            
            with ui.tab_panels(tabs, value=pp_tab).classes('w-full'):
                # Pipe-Pipe tab
                with ui.tab_panel(pp_tab).classes('p-0 pt-2'):
                    self._pp_status = ui.label('OK Active - values used in calculation').classes(
                        'text-xs px-2 py-1 rounded bg-green-50 text-green-700 mb-2'
                    )
                    self._build_material_inputs('pipe_pipe', mat_pp)
                
                # Pipe-Flange tab
                with ui.tab_panel(pf_tab).classes('p-0 pt-2'):
                    self._pf_status = ui.label('Not used for current weld type').classes(
                        'text-xs px-2 py-1 rounded bg-gray-100 text-gray-500 mb-2'
                    )
                    self._build_material_inputs('pipe_flange', mat_pf)
    
    def _build_material_inputs(self, weld_type: str, material):
        """Build material inputs for a weld type."""
        inputs_list = self._pp_inputs if weld_type == 'pipe_pipe' else self._pf_inputs
        
        with ui.column().classes('w-full gap-2'):
            # Yield strength
            with ui.column().classes('w-full gap-1'):
                ui.label('Yield Strength (σy)').classes('text-sm font-medium text-gray-600')
                inp = ui.number(
                    value=material.yield_strength_mpa,
                    min=100, max=1000, step=1,
                    suffix='MPa'
                ).classes('w-full').props('outlined dense')
                inp.on('update:model-value',
                    lambda e, wt=weld_type: self.handlers.on_material_change(wt, 'yield_strength_mpa', e.args))
                self._inputs[f'{weld_type}_yield'] = inp
                inputs_list.append(inp)
            
            # Ultimate strength
            with ui.column().classes('w-full gap-1'):
                ui.label('Ultimate Strength (σu)').classes('text-sm font-medium text-gray-600')
                inp = ui.number(
                    value=material.ultimate_strength_mpa,
                    min=150, max=1500, step=1,
                    suffix='MPa'
                ).classes('w-full').props('outlined dense')
                inp.on('update:model-value',
                    lambda e, wt=weld_type: self.handlers.on_material_change(wt, 'ultimate_strength_mpa', e.args))
                self._inputs[f'{weld_type}_ultimate'] = inp
                inputs_list.append(inp)
            
            # Elastic modulus
            with ui.column().classes('w-full gap-1'):
                ui.label('Elastic Modulus (E)').classes('text-sm font-medium text-gray-600')
                inp = ui.number(
                    value=material.elastic_modulus_mpa,
                    min=100000, max=250000, step=1000,
                    suffix='MPa'
                ).classes('w-full').props('outlined dense')
                inp.on('update:model-value',
                    lambda e, wt=weld_type: self.handlers.on_material_change(wt, 'elastic_modulus_mpa', e.args))
                self._inputs[f'{weld_type}_modulus'] = inp
                inputs_list.append(inp)
            
            # Poisson ratio
            with ui.column().classes('w-full gap-1'):
                ui.label("Poisson's Ratio (ν)").classes('text-sm font-medium text-gray-600')
                inp = ui.number(
                    value=material.poisson_ratio,
                    min=0.1, max=0.49, step=0.01,
                    format='%.2f'
                ).classes('w-full').props('outlined dense')
                inp.on('update:model-value',
                    lambda e, wt=weld_type: self.handlers.on_material_change(wt, 'poisson_ratio', e.args))
                self._inputs[f'{weld_type}_poisson'] = inp
                inputs_list.append(inp)
            
            # CTOD
            with ui.column().classes('w-full gap-1'):
                ui.label('CTOD (δmat)').classes('text-sm font-medium text-gray-600')
                inp = ui.number(
                    value=material.ctod_mm,
                    min=0.01, max=2.0, step=0.01,
                    suffix='mm',
                    format='%.3f'
                ).classes('w-full').props('outlined dense')
                inp.on('update:model-value',
                    lambda e, wt=weld_type: self.handlers.on_material_change(wt, 'ctod_mm', e.args))
                self._inputs[f'{weld_type}_ctod'] = inp
                inputs_list.append(inp)
            
            # Divider
            ui.element('div').classes('w-full h-px bg-gray-100 my-1')
            
            # Calculated header
            ui.label('CALCULATED').classes('text-xs font-medium text-gray-400 tracking-wide')
            
            # Calculated values in row
            with ui.row().classes('w-full gap-6'):
                with ui.column().classes('gap-0'):
                    ui.label('Kmat').classes('text-xs text-gray-400')
                    self._kmat_labels[weld_type] = ui.label(
                        f'{material.kmat_mpa_sqrt_m:.1f} MPa√m'
                    ).classes('text-sm font-medium text-gray-700')
                
                with ui.column().classes('gap-0'):
                    ui.label('Lr,max').classes('text-xs text-gray-400')
                    self._lr_max_labels[weld_type] = ui.label(
                        f'{material.lr_max:.3f}'
                    ).classes('text-sm font-medium text-gray-700')
    
    def set_active_weld_type(self, is_pipe_pipe: bool):
        """
        Set fields readonly based on which weld type is active.
        
        Args:
            is_pipe_pipe: True if Pipe-Pipe (weld B), False if Pipe-Flange (weld A/C)
        """
        # Update badge
        if self._card:
            self._card.set_badge('Pipe-Pipe' if is_pipe_pipe else 'Pipe-Flange')
        
        # PP fields: editable if is_pipe_pipe, readonly otherwise
        for inp in self._pp_inputs:
            if is_pipe_pipe:
                inp.props(remove='readonly')
                inp.classes(remove='opacity-50')
            else:
                inp.props('readonly')
                inp.classes(add='opacity-50')
        
        # PF fields: editable if NOT is_pipe_pipe, readonly otherwise
        for inp in self._pf_inputs:
            if is_pipe_pipe:
                inp.props('readonly')
                inp.classes(add='opacity-50')
            else:
                inp.props(remove='readonly')
                inp.classes(remove='opacity-50')
        
        # Update status indicators
        if self._pp_status:
            if is_pipe_pipe:
                self._pp_status.text = 'OK Active - values used in calculation'
                self._pp_status.classes(remove='bg-gray-100 text-gray-500', add='bg-green-50 text-green-700')
            else:
                self._pp_status.text = 'Not used for current weld type'
                self._pp_status.classes(remove='bg-green-50 text-green-700', add='bg-gray-100 text-gray-500')
        
        if self._pf_status:
            if is_pipe_pipe:
                self._pf_status.text = 'Not used for current weld type'
                self._pf_status.classes(remove='bg-green-50 text-green-700', add='bg-gray-100 text-gray-500')
            else:
                self._pf_status.text = 'OK Active - values used in calculation'
                self._pf_status.classes(remove='bg-gray-100 text-gray-500', add='bg-green-50 text-green-700')
    
    def update_calculated(self):
        """Update calculated field displays."""
        session = self.state.session
        if session is None:
            return
        
        mat_pp = session.get_material_pp()
        mat_pf = session.get_material_pf()
        
        if 'pipe_pipe' in self._kmat_labels:
            self._kmat_labels['pipe_pipe'].text = f'{mat_pp.kmat_mpa_sqrt_m:.1f} MPa√m'
        if 'pipe_flange' in self._kmat_labels:
            self._kmat_labels['pipe_flange'].text = f'{mat_pf.kmat_mpa_sqrt_m:.1f} MPa√m'
        
        if 'pipe_pipe' in self._lr_max_labels:
            self._lr_max_labels['pipe_pipe'].text = f'{mat_pp.lr_max:.3f}'
        if 'pipe_flange' in self._lr_max_labels:
            self._lr_max_labels['pipe_flange'].text = f'{mat_pf.lr_max:.3f}'
    
    def refresh(self):
        """Refresh inputs from state."""
        session = self.state.session
        if session is None:
            return
        
        mat_pp = session.get_material_pp()
        mat_pf = session.get_material_pf()
        
        if 'pipe_pipe_yield' in self._inputs:
            self._inputs['pipe_pipe_yield'].value = mat_pp.yield_strength_mpa
            self._inputs['pipe_pipe_ultimate'].value = mat_pp.ultimate_strength_mpa
            self._inputs['pipe_pipe_modulus'].value = mat_pp.elastic_modulus_mpa
            self._inputs['pipe_pipe_poisson'].value = mat_pp.poisson_ratio
            self._inputs['pipe_pipe_ctod'].value = mat_pp.ctod_mm
        
        if 'pipe_flange_yield' in self._inputs:
            self._inputs['pipe_flange_yield'].value = mat_pf.yield_strength_mpa
            self._inputs['pipe_flange_ultimate'].value = mat_pf.ultimate_strength_mpa
            self._inputs['pipe_flange_modulus'].value = mat_pf.elastic_modulus_mpa
            self._inputs['pipe_flange_poisson'].value = mat_pf.poisson_ratio
            self._inputs['pipe_flange_ctod'].value = mat_pf.ctod_mm
        
        self.update_calculated()