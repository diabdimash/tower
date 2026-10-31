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
            

            with ui.column().classes('w-full gap-2 mt-1'):
                self._build_paris_inputs(paris)
            
            # Source info display
            with ui.row().classes('w-full items-center gap-1 mt-1'):
                ui.icon('label', size='xs').classes('text-gray-400')
                self._source_label = ui.label('').classes('text-[10px] text-gray-400')
            
            self._update_source_label()
            self.update_modified_indicator()
    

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
