# app/screens/fatigue/single/components/input_panels/geometry_panel.py
"""Geometry input panel component."""

from nicegui import ui
from typing import TYPE_CHECKING

from app.screens.fatigue.shared.collapsible_card import CollapsibleCard

if TYPE_CHECKING:
    from ...state import FatigueSingleState
    from ...handlers import FatigueSingleHandlers


class GeometryPanel:
    """Pipe geometry input panel."""
    
    def __init__(self, state: 'FatigueSingleState', handlers: 'FatigueSingleHandlers'):
        self.state = state
        self.handlers = handlers
        self._inputs = {}
        self._calc_labels = {}
        self._card = None
        self._build()
    
    def _build(self):
        """Build the panel UI."""
        session = self.state.session
        geometry = session.get_geometry()
        
        with CollapsibleCard(
            'Pipe Geometry',
            icon='panorama_horizontal',
            expanded=self.state.expanded_panels.get('geometry', True),
            on_toggle=lambda e: self.handlers.on_panel_expand('geometry', e)
        ) as self._card:
            
            # Outer diameter
            with ui.column().classes('w-full gap-1'):
                ui.label('Outer Diameter (OD)').classes('text-sm font-medium text-gray-600')
                self._inputs['od'] = ui.number(
                    value=geometry.outer_diameter_mm,
                    min=10, max=2000, step=0.1,
                    suffix='mm',
                    format='%.1f'
                ).classes('w-full').props('outlined dense')
                self._inputs['od'].on('update:model-value',
                    lambda e: self.handlers.on_geometry_change('outer_diameter_mm', e.args))
            
            # Wall thickness
            with ui.column().classes('w-full gap-1'):
                ui.label('Wall Thickness (WT)').classes('text-sm font-medium text-gray-600')
                self._inputs['wt'] = ui.number(
                    value=geometry.wall_thickness_mm,
                    min=1, max=100, step=0.1,
                    suffix='mm',
                    format='%.2f'
                ).classes('w-full').props('outlined dense')
                self._inputs['wt'].on('update:model-value',
                    lambda e: self.handlers.on_geometry_change('wall_thickness_mm', e.args))
            
            # Divider
            ui.element('div').classes('w-full h-px bg-gray-100 my-1')
            
            # Calculated header
            ui.label('CALCULATED').classes('text-xs font-medium text-gray-400 tracking-wide')
            
            # All 3 values in single row
            with ui.row().classes('w-full justify-between'):
                with ui.column().classes('gap-0'):
                    ui.label('ID').classes('text-xs text-gray-400')
                    self._calc_labels['id'] = ui.label(
                        f'{geometry.inner_diameter_mm:.1f} mm'
                    ).classes('text-sm font-medium text-gray-700')
                
                with ui.column().classes('gap-0'):
                    ui.label('Ri').classes('text-xs text-gray-400')
                    self._calc_labels['ri'] = ui.label(
                        f'{geometry.inner_radius_mm:.1f} mm'
                    ).classes('text-sm font-medium text-gray-700')
                
                with ui.column().classes('gap-0'):
                    ui.label('Ro').classes('text-xs text-gray-400')
                    self._calc_labels['ro'] = ui.label(
                        f'{geometry.outer_radius_mm:.1f} mm'
                    ).classes('text-sm font-medium text-gray-700')
    
    def update_calculated(self):
        """Update calculated field displays."""
        session = self.state.session
        if session is None:
            return
        
        geometry = session.get_geometry()
        
        if 'id' in self._calc_labels:
            self._calc_labels['id'].text = f'{geometry.inner_diameter_mm:.1f} mm'
        if 'ri' in self._calc_labels:
            self._calc_labels['ri'].text = f'{geometry.inner_radius_mm:.1f} mm'
        if 'ro' in self._calc_labels:
            self._calc_labels['ro'].text = f'{geometry.outer_radius_mm:.1f} mm'
    
    def refresh(self):
        """Refresh inputs from state."""
        session = self.state.session
        if session is None:
            return
        
        geometry = session.get_geometry()
        
        if 'od' in self._inputs:
            self._inputs['od'].value = geometry.outer_diameter_mm
        if 'wt' in self._inputs:
            self._inputs['wt'].value = geometry.wall_thickness_mm
        
        self.update_calculated()
