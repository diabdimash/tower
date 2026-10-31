# # app/screens/fatigue/single/components/input_panels/control_panel.py
# """Analysis control input panel component."""

# from nicegui import ui
# from typing import TYPE_CHECKING

# from app.services.fatigue.types import BS7910Version
# from app.screens.fatigue.shared.ui_rules import PM0_HARDCODED, PB0_HARDCODED
# from app.screens.fatigue.shared.collapsible_card import CollapsibleCard

# if TYPE_CHECKING:
#     from ...state import FatigueSingleState
#     from ...handlers import FatigueSingleHandlers


# class ControlPanel:
#     """
#     Analysis control parameters panel.
    
#     MATLAB PARITY NOTES:
#     - Pm0 = 444 MPa ALWAYS (hardcoded, not dependent on refPm ratios)
#     - refPm ratios [0.8, 0.67] are for refLoad, not Pm0
#     - Nblock and Nincrement from MATLAB
#     """
    
#     def __init__(self, state: 'FatigueSingleState', handlers: 'FatigueSingleHandlers'):
#         self.state = state
#         self.handlers = handlers
#         self._inputs = {}
#         self._card = None
#         self._build()
    
#     def _build(self):
#         """Build the panel UI."""
#         session = self.state.session
#         control = session.get_analysis_control()
#         loading = session.get_loading()
        
#         with CollapsibleCard(
#             'Analysis Control',
#             icon='tune',
#             expanded=self.state.expanded_panels.get('control', False),
#             on_toggle=lambda e: self.handlers.on_panel_expand('control', e)
#         ) as self._card:
            
#             # ===========================================================
#             # GENERAL SETTINGS
#             # ===========================================================
#             ui.label('GENERAL').classes('text-xs font-medium text-gray-400 tracking-wide')
            
#             # Max years
#             with ui.column().classes('w-full gap-1'):
#                 ui.label('Maximum Years').classes('text-sm font-medium text-gray-600')
#                 self._inputs['max_years'] = ui.number(
#                     value=control.max_years,
#                     min=1, max=100, step=1,
#                     suffix='years'
#                 ).classes('w-full').props('outlined dense')
#                 self._inputs['max_years'].on('blur',
#                     lambda e: self.handlers.on_control_change('max_years', e.sender.value))

#             # BS7910 version
#             with ui.column().classes('w-full gap-1'):
#                 ui.label('BS7910 Version').classes('text-sm font-medium text-gray-600')
#                 self._inputs['version'] = ui.select(
#                     options={2005: '2005', 2015: '2015'},
#                     value=control.bs7910_version.value
#                 ).classes('w-full').props('outlined dense')
#                 self._inputs['version'].on('update:model-value',
#                     lambda e: self.handlers.on_control_change('bs7910_version', e.args))
            
#             # Divider
#             ui.element('div').classes('w-full h-px bg-gray-100 my-2')
            
#             # ===========================================================
#             # STATIC FAD LOADS (Pm0, Pb0) - HARDCODED
#             # ===========================================================
#             ui.label('STATIC FAD LOADS').classes('text-xs font-medium text-gray-400 tracking-wide')

#             with ui.card().classes('w-full bg-gray-50 border border-gray-100 mt-1').props('flat'):
#                 with ui.column().classes('w-full gap-1').style('padding: 8px 10px;'):
#                     with ui.row().classes('w-full items-center gap-4'):
#                         ui.label(f'Pm₀ = {PM0_HARDCODED:.0f} MPa').classes('text-sm font-mono font-medium text-gray-700')
#                         ui.label(f'Pb₀ = {PB0_HARDCODED:.0f} MPa').classes('text-sm font-mono font-medium text-gray-700')
                    
#                     with ui.row().classes('w-full items-center gap-1'):
#                         ui.icon('lock', size='xs').classes('text-gray-400')
#                         ui.label('Fixed per MATLAB (0.8 × 555 MPa)').classes('text-[10px] text-gray-400')
            
#             # Divider
#             ui.element('div').classes('w-full h-px bg-gray-100 my-2')
            
#             # ===========================================================
#             # REFERENCE LOAD RATIOS
#             # ===========================================================
#             with ui.row().classes('w-full items-center justify-between'):
#                 ui.label('REF LOAD RATIOS').classes('text-xs font-medium text-gray-400 tracking-wide')
#                 ui.icon('info', size='xs').classes('text-gray-400').tooltip(
#                     'For refLoad calculation (not Pm₀)'
#                 )
            
#             # Pipe-Pipe reference membrane ratio
#             with ui.row().classes('w-full items-center gap-2'):
#                 ui.label('Pipe-Pipe').classes('text-sm font-medium text-gray-600 w-24')
#                 self._inputs['ref_membrane_pp'] = ui.number(
#                     value=loading.ref_membrane_ratio_pp,
#                     min=0, max=1.0, step=0.01,
#                     format='%.2f'
#                 ).classes('flex-grow').props('outlined dense')
#                 self._inputs['ref_membrane_pp'].on('blur',
#                     lambda e: self.handlers.on_loading_change('ref_membrane_ratio_pp', e.sender.value))
            
#             # Pipe-Flange reference membrane ratio
#             with ui.row().classes('w-full items-center gap-2'):
#                 ui.label('Pipe-Flange').classes('text-sm font-medium text-gray-600 w-24')
#                 self._inputs['ref_membrane_pf'] = ui.number(
#                     value=loading.ref_membrane_ratio_pf,
#                     min=0, max=1.0, step=0.01,
#                     format='%.2f'
#                 ).classes('flex-grow').props('outlined dense')
#                 self._inputs['ref_membrane_pf'].on('blur',
#                     lambda e: self.handlers.on_loading_change('ref_membrane_ratio_pf', e.sender.value))
            
#             # Reference bending ratio
#             with ui.column().classes('w-full gap-1'):
#                 ui.label('Pb/σy Ratio (all welds)').classes('text-sm font-medium text-gray-600')
#                 self._inputs['ref_bending'] = ui.number(
#                     value=loading.ref_bending_ratio,
#                     min=0, max=1.0, step=0.01,
#                     format='%.2f'
#                 ).classes('w-full').props('outlined dense')
#                 self._inputs['ref_bending'].on('blur',
#                     lambda e: self.handlers.on_loading_change('ref_bending_ratio', e.sender.value))
            
#             # Divider
#             ui.element('div').classes('w-full h-px bg-gray-100 my-2')
            
#             # ===========================================================
#             # NUMERICAL CONTROL
#             # ===========================================================
#             ui.label('NUMERICAL').classes('text-xs font-medium text-gray-400 tracking-wide')
            
#             # Two inputs side by side
#             with ui.row().classes('w-full gap-2'):
#                 with ui.column().classes('flex-1 gap-1'):
#                     ui.label('Increments/Bin').classes('text-sm font-medium text-gray-600')
#                     self._inputs['increments'] = ui.number(
#                         value=control.n_increments,
#                         min=1, max=1000, step=1
#                     ).classes('w-full').props('outlined dense')
#                     self._inputs['increments'].on('blur',
#                         lambda e: self.handlers.on_control_change('n_increments', e.sender.value))
                
#                 with ui.column().classes('flex-1 gap-1'):
#                     ui.label('Blocks/Year').classes('text-sm font-medium text-gray-600')
#                     self._inputs['blocks'] = ui.number(
#                         value=control.n_blocks,
#                         min=1, max=12, step=1
#                     ).classes('w-full').props('outlined dense')
#                     self._inputs['blocks'].on('blur',
#                         lambda e: self.handlers.on_control_change('n_blocks', e.sender.value))
    
#     def refresh(self):
#         """Refresh inputs from state."""
#         session = self.state.session
#         if session is None:
#             return
        
#         control = session.get_analysis_control()
#         loading = session.get_loading()
        
#         if 'max_years' in self._inputs:
#             self._inputs['max_years'].value = control.max_years
#         if 'version' in self._inputs:
#             self._inputs['version'].value = control.bs7910_version.value
#         if 'ref_membrane_pp' in self._inputs:
#             self._inputs['ref_membrane_pp'].value = loading.ref_membrane_ratio_pp
#         if 'ref_membrane_pf' in self._inputs:
#             self._inputs['ref_membrane_pf'].value = loading.ref_membrane_ratio_pf
#         if 'ref_bending' in self._inputs:
#             self._inputs['ref_bending'].value = loading.ref_bending_ratio
#         if 'increments' in self._inputs:
#             self._inputs['increments'].value = control.n_increments
#         if 'blocks' in self._inputs:
#             self._inputs['blocks'].value = control.n_blocks




# app/screens/fatigue/single/components/input_panels/control_panel.py
"""
Analysis control input panel component.

UPDATED: FAD constants (Pm0, Pb0, km) are now EDITABLE.

Features:
- Pm0, Pb0, km inputs with MATLAB defaults shown
- Visual indication of non-default values
- "Reset to Default" functionality

Architecture:
- FAD constants come from LoadingCondition via session.get_loading()
- UI displays values from LoadingCondition (membrane_stress_mpa, bending_stress_mpa, km_misalignment)
- Changes saved to session fields (primary_membrane_mpa, primary_bending_mpa, km_misalignment)
"""

from nicegui import ui
from typing import TYPE_CHECKING

from app.services.fatigue.types import BS7910Version
from app.screens.fatigue.shared.collapsible_card import CollapsibleCard
from app.services.fatigue.fad_constants import (
    PM0_DEFAULT, PB0_DEFAULT, KM_DEFAULT, 
    DESIGN_YIELD_MPA, PM0_FACTOR
)

if TYPE_CHECKING:
    from ...state import FatigueSingleState
    from ...handlers import FatigueSingleHandlers


class ControlPanel:
    """
    Analysis control parameters panel.
    
    Contains:
    - General settings (max years, BS7910 version)
    - FAD constants (Pm0, Pb0, km) - NOW EDITABLE
    - Reference load ratios
    - Numerical control (increments, blocks)
    """
    
    def __init__(self, state: 'FatigueSingleState', handlers: 'FatigueSingleHandlers'):
        self.state = state
        self.handlers = handlers
        self._inputs = {}
        self._fad_modified_badge = None
        self._fad_reset_btn = None
        self._card = None
        self._pm0_display = None
        self._build()
    
    def _build(self):
        """Build the panel UI."""
        session = self.state.session
        control = session.get_analysis_control()
        loading = session.get_loading()
        
        with CollapsibleCard(
            'Analysis Control',
            icon='tune',
            expanded=self.state.expanded_panels.get('control', False),
            on_toggle=lambda e: self.handlers.on_panel_expand('control', e)
        ) as self._card:
            
            # ===========================================================
            # GENERAL SETTINGS
            # ===========================================================
            ui.label('GENERAL').classes('text-xs font-medium text-gray-400 tracking-wide')
            
            # Max years
            with ui.column().classes('w-full gap-1'):
                ui.label('Maximum Years').classes('text-sm font-medium text-gray-600')
                self._inputs['max_years'] = ui.number(
                    value=control.max_years,
                    min=1, max=1000, step=1,
                    suffix='years'
                ).classes('w-full').props('outlined dense')
                self._inputs['max_years'].on('blur',
                    lambda e: self.handlers.on_control_change('max_years', e.sender.value))

            # BS7910 version
            with ui.column().classes('w-full gap-1'):
                ui.label('BS7910 Version').classes('text-sm font-medium text-gray-600')
                self._inputs['version'] = ui.select(
                    options={2005: '2005', 2015: '2015'},
                    value=control.bs7910_version.value
                ).classes('w-full').props('outlined dense')
                self._inputs['version'].on('update:model-value',
                    lambda e: self.handlers.on_control_change('bs7910_version', e.args))
            
            # Divider
            ui.element('div').classes('w-full h-px bg-gray-100 my-2')
            
            # ===========================================================
            # FAD ASSESSMENT CONSTANTS
            # ===========================================================
            with ui.row().classes('w-full items-center justify-between'):
                with ui.row().classes('items-center gap-2'):
                    ui.label('FAD CONSTANTS').classes('text-xs font-medium text-gray-400 tracking-wide')
                    self._fad_modified_badge = ui.badge('Modified', color='orange').props('outline')
                    self._fad_modified_badge.set_visibility(False)
                
                with ui.row().classes('items-center gap-1'):
                    self._fad_reset_btn = ui.button(
                        icon='refresh',
                        on_click=self._on_fad_reset
                    ).props('flat dense size=sm').classes('text-gray-500')
                    self._fad_reset_btn.tooltip('Reset to defaults')
                    self._fad_reset_btn.set_visibility(False)
                    
                    ui.icon('info', size='xs').classes('text-blue-400').tooltip(
                        'Static design stresses for FAD limit check ONLY. '
                        'These do NOT affect crack growth rates.'
                    )
            
            # Get current values
            design_yield = session.primary_membrane_mpa if session.primary_membrane_mpa is not None else DESIGN_YIELD_MPA
            
            # Design Yield Stress (editable)
            with ui.column().classes('w-full gap-1'):
                ui.label('Design Yield Stress (σ_y)').classes('text-sm font-medium text-gray-600')
                self._inputs['design_yield'] = ui.number(
                    value=design_yield,
                    format='%.1f',
                    min=0,
                    suffix='MPa',
                    on_change=lambda e: self._on_design_yield_change(e.value),
                ).classes('w-full').props('outlined dense')
            
            # Pm0 (read-only, calculated)
            with ui.column().classes('w-full gap-1'):
                with ui.row().classes('items-center gap-1'):
                    ui.label('Pm₀ (membrane)').classes('text-sm font-medium text-gray-600')
                    ui.label(f'= {PM0_FACTOR} × σ_y').classes('text-xs text-gray-400')
                self._pm0_display = ui.number(
                    value=PM0_FACTOR * design_yield,
                    format='%.1f',
                    suffix='MPa',
                ).classes('w-full bg-gray-50').props('outlined dense readonly')
            
            # Pb0 (editable)
            with ui.column().classes('w-full gap-1'):
                ui.label('Pb₀ (bending)').classes('text-sm font-medium text-gray-600')
                self._inputs['primary_bending_mpa'] = ui.number(
                    value=session.primary_bending_mpa if session.primary_bending_mpa is not None else PB0_DEFAULT,
                    format='%.1f',
                    min=0,
                    suffix='MPa',
                    on_change=lambda e: self._on_fad_change('primary_bending_mpa', e.value),
                ).classes('w-full').props('outlined dense')
            
            # km (editable)
            with ui.column().classes('w-full gap-1'):
                ui.label('km (misalignment)').classes('text-sm font-medium text-gray-600')
                self._inputs['km_misalignment'] = ui.number(
                    value=session.km_misalignment if session.km_misalignment is not None else KM_DEFAULT,
                    format='%.2f',
                    min=1.0, max=2.0, step=0.01,
                    on_change=lambda e: self._on_fad_change('km_misalignment', e.value),
                ).classes('w-full').props('outlined dense')
            
            # Divider
            ui.element('div').classes('w-full h-px bg-gray-100 my-2')
            
            # ===========================================================
            # REFERENCE LOAD RATIOS
            # ===========================================================
            with ui.row().classes('w-full items-center justify-between'):
                ui.label('REF LOAD RATIOS').classes('text-xs font-medium text-gray-400 tracking-wide')
                ui.icon('info', size='xs').classes('text-gray-400').tooltip(
                    'For refLoad calculation (not Pm₀)'
                )
            
            # Pipe-Pipe reference membrane ratio
            with ui.row().classes('w-full items-center gap-2'):
                ui.label('Pipe-Pipe').classes('text-sm font-medium text-gray-600 w-24')
                self._inputs['ref_membrane_pp'] = ui.number(
                    value=loading.ref_membrane_ratio_pp,
                    min=0, max=1.0, step=0.01,
                    format='%.2f'
                ).classes('flex-grow').props('outlined dense')
                self._inputs['ref_membrane_pp'].on('blur',
                    lambda e: self.handlers.on_loading_change('ref_membrane_ratio_pp', e.sender.value))
            
            # Pipe-Flange reference membrane ratio
            with ui.row().classes('w-full items-center gap-2'):
                ui.label('Pipe-Flange').classes('text-sm font-medium text-gray-600 w-24')
                self._inputs['ref_membrane_pf'] = ui.number(
                    value=loading.ref_membrane_ratio_pf,
                    min=0, max=1.0, step=0.01,
                    format='%.2f'
                ).classes('flex-grow').props('outlined dense')
                self._inputs['ref_membrane_pf'].on('blur',
                    lambda e: self.handlers.on_loading_change('ref_membrane_ratio_pf', e.sender.value))
            
            # Reference bending ratio
            with ui.column().classes('w-full gap-1'):
                ui.label('Pb/σy Ratio (all welds)').classes('text-sm font-medium text-gray-600')
                self._inputs['ref_bending'] = ui.number(
                    value=loading.ref_bending_ratio,
                    min=0, max=1.0, step=0.01,
                    format='%.2f'
                ).classes('w-full').props('outlined dense')
                self._inputs['ref_bending'].on('blur',
                    lambda e: self.handlers.on_loading_change('ref_bending_ratio', e.sender.value))
            
            # Divider
            ui.element('div').classes('w-full h-px bg-gray-100 my-2')
            
            # ===========================================================
            # NUMERICAL CONTROL
            # ===========================================================
            ui.label('NUMERICAL').classes('text-xs font-medium text-gray-400 tracking-wide')
            
            # Two inputs side by side
            with ui.row().classes('w-full gap-2'):
                with ui.column().classes('flex-1 gap-1'):
                    ui.label('Increments/Bin').classes('text-sm font-medium text-gray-600')
                    self._inputs['increments'] = ui.number(
                        value=control.n_increments,
                        min=1, max=1000, step=1
                    ).classes('w-full').props('outlined dense')
                    self._inputs['increments'].on('blur',
                        lambda e: self.handlers.on_control_change('n_increments', e.sender.value))
                
                with ui.column().classes('flex-1 gap-1'):
                    ui.label('Blocks/Year').classes('text-sm font-medium text-gray-600')
                    self._inputs['blocks'] = ui.number(
                        value=control.n_blocks,
                        min=1, max=12, step=1
                    ).classes('w-full').props('outlined dense')
                    self._inputs['blocks'].on('blur',
                        lambda e: self.handlers.on_control_change('n_blocks', e.sender.value))
        
        # Initial check for modified indicator
        self.update_fad_modified_indicator()
    
    def _on_design_yield_change(self, value):
        """Pass to handler - also updates Pm0 display."""
        if value is None:
            return
        try:
            value = float(value)
        except (TypeError, ValueError):
            return
        
        self.handlers.on_constants_change('primary_membrane_mpa', value)
        
        # Update Pm0 display locally (immediate feedback)
        if self._pm0_display:
            self._pm0_display.value = PM0_FACTOR * value


    def _on_fad_change(self, field: str, value):
        """Pass to handler - no business logic here."""
        if value is None:
            return
        try:
            value = float(value)
        except (TypeError, ValueError):
            return
        self.handlers.on_constants_change(field, value)


    def _on_fad_reset(self):
        """Pass to handler - no business logic here."""
        self.handlers.on_constants_reset()
    
    def update_fad_modified_indicator(self):
        """Update modified badge visibility. Called by handler."""
        session = self.state.session
        if session is None:
            return
        
        design_yield = session.primary_membrane_mpa if session.primary_membrane_mpa is not None else DESIGN_YIELD_MPA
        pb0 = session.primary_bending_mpa if session.primary_bending_mpa is not None else PB0_DEFAULT
        km = session.km_misalignment if session.km_misalignment is not None else KM_DEFAULT
        
        is_modified = (
            abs(design_yield - DESIGN_YIELD_MPA) > 0.1 or
            abs(pb0 - PB0_DEFAULT) > 0.1 or
            abs(km - KM_DEFAULT) > 0.001
        )
        
        if self._fad_modified_badge:
            self._fad_modified_badge.set_visibility(is_modified)
        if self._fad_reset_btn:
            self._fad_reset_btn.set_visibility(is_modified)
    
    def refresh(self):
        """Refresh all UI from state. Called by handler."""
        session = self.state.session
        if session is None:
            return
        
        control = session.get_analysis_control()
        loading = session.get_loading()
        
        # General
        if 'max_years' in self._inputs:
            self._inputs['max_years'].value = control.max_years
        if 'version' in self._inputs:
            self._inputs['version'].value = control.bs7910_version.value
        
        # FAD constants
        design_yield = session.primary_membrane_mpa if session.primary_membrane_mpa is not None else DESIGN_YIELD_MPA
        if 'design_yield' in self._inputs:
            self._inputs['design_yield'].value = design_yield
        if self._pm0_display:
            self._pm0_display.value = PM0_FACTOR * design_yield
        if 'primary_bending_mpa' in self._inputs:
            self._inputs['primary_bending_mpa'].value = session.primary_bending_mpa if session.primary_bending_mpa is not None else PB0_DEFAULT
        if 'km_misalignment' in self._inputs:
            self._inputs['km_misalignment'].value = session.km_misalignment if session.km_misalignment is not None else KM_DEFAULT
        
        # Reference load ratios
        if 'ref_membrane_pp' in self._inputs:
            self._inputs['ref_membrane_pp'].value = loading.ref_membrane_ratio_pp
        if 'ref_membrane_pf' in self._inputs:
            self._inputs['ref_membrane_pf'].value = loading.ref_membrane_ratio_pf
        if 'ref_bending' in self._inputs:
            self._inputs['ref_bending'].value = loading.ref_bending_ratio
        
        # Numerical
        if 'increments' in self._inputs:
            self._inputs['increments'].value = control.n_increments
        if 'blocks' in self._inputs:
            self._inputs['blocks'].value = control.n_blocks
        
        self.update_fad_modified_indicator()