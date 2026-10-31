# # app/screens/fatigue/single/components/input_panels/geometry_panel.py
# """Geometry input panel component."""

# from nicegui import ui
# from typing import TYPE_CHECKING

# if TYPE_CHECKING:
#     from ...state import FatigueSingleState
#     from ...handlers import FatigueSingleHandlers


# class GeometryPanel:
#     """
#     Pipe geometry input panel.
    
#     Inputs:
#     - Outer diameter (mm or inches)
#     - Wall thickness (mm or inches)
    
#     Calculated displays:
#     - Inner diameter
#     - Inner/outer radius
#     - Mean circumference
#     """
    
#     def __init__(self, state: 'FatigueSingleState', handlers: 'FatigueSingleHandlers'):
#         self.state = state
#         self.handlers = handlers
        
#         # Input references
#         self._od_input = None
#         self._wt_input = None
        
#         # Calculated display references
#         self._id_label = None
#         self._ri_label = None
#         self._ro_label = None
        
#         self._build()
    
#     def _build(self):
#         """Build the panel UI."""
#         with ui.expansion('Pipe Geometry', icon='panorama_horizontal', 
#                          value=self.state.expanded_panels.get('geometry', True)) as exp:
#             exp.on('update:model-value', lambda e: self.handlers.on_panel_expand('geometry', e.args))
            
#             with ui.column().classes('w-full gap-2 p-2'):
#                 # Outer diameter
#                 with ui.row().classes('w-full items-center'):
#                     ui.label('OD').classes('w-20 text-sm')
#                     self._od_input = ui.number(
#                         label='Outer Diameter',
#                         value=self.state.config.geometry.outer_diameter_mm,
#                         min=10, max=2000, step=0.1,
#                         suffix='mm',
#                         format='%.1f'
#                     ).classes('flex-grow')
#                     self._od_input.on('blur', 
#                         lambda e: self.handlers.on_geometry_change('outer_diameter_mm', e.sender.value))
                
#                 # Wall thickness
#                 with ui.row().classes('w-full items-center'):
#                     ui.label('WT').classes('w-20 text-sm')
#                     self._wt_input = ui.number(
#                         label='Wall Thickness',
#                         value=self.state.config.geometry.wall_thickness_mm,
#                         min=1, max=100, step=0.1,
#                         suffix='mm',
#                         format='%.2f'
#                     ).classes('flex-grow')
#                     self._wt_input.on('blur',
#                         lambda e: self.handlers.on_geometry_change('wall_thickness_mm', e.sender.value))
                
#                 ui.separator()
                
#                 # Calculated values
#                 ui.label('Calculated').classes('text-xs text-grey-7 font-bold')
                
#                 geom = self.state.config.geometry
#                 with ui.row().classes('w-full gap-4'):
#                     with ui.column().classes('gap-1'):
#                         ui.label('ID').classes('text-xs text-grey')
#                         self._id_label = ui.label(f'{geom.inner_diameter_mm:.1f} mm').classes('text-sm font-medium')
                    
#                     with ui.column().classes('gap-1'):
#                         ui.label('Ri').classes('text-xs text-grey')
#                         self._ri_label = ui.label(f'{geom.inner_radius_mm:.1f} mm').classes('text-sm font-medium')
                    
#                     with ui.column().classes('gap-1'):
#                         ui.label('Ro').classes('text-xs text-grey')
#                         self._ro_label = ui.label(f'{geom.outer_radius_mm:.1f} mm').classes('text-sm font-medium')
    
#     def update_calculated(self):
#         """Update calculated field displays."""
#         geom = self.state.config.geometry
#         if self._id_label:
#             self._id_label.set_text(f'{geom.inner_diameter_mm:.1f} mm')
#         if self._ri_label:
#             self._ri_label.set_text(f'{geom.inner_radius_mm:.1f} mm')
#         if self._ro_label:
#             self._ro_label.set_text(f'{geom.outer_radius_mm:.1f} mm')
    
#     def refresh(self):
#         """Refresh inputs from state."""
#         if self._od_input:
#             self._od_input.value = self.state.config.geometry.outer_diameter_mm
#         if self._wt_input:
#             self._wt_input.value = self.state.config.geometry.wall_thickness_mm
#         self.update_calculated()



# # app/screens/fatigue/single/components/input_panels/geometry_panel.py
# """Geometry input panel component."""

# from nicegui import ui
# from typing import TYPE_CHECKING

# if TYPE_CHECKING:
#     from ...state import FatigueSingleState
#     from ...handlers import FatigueSingleHandlers


# class GeometryPanel:
#     """
#     Pipe geometry input panel.
    
#     Inputs:
#     - Outer diameter (mm)
#     - Wall thickness (mm)
    
#     Calculated displays:
#     - Inner diameter
#     - Inner/outer radius
#     """
    
#     def __init__(self, state: 'FatigueSingleState', handlers: 'FatigueSingleHandlers'):
#         self.state = state
#         self.handlers = handlers
        
#         # Input references
#         self._od_input = None
#         self._wt_input = None
        
#         # Calculated display references
#         self._id_label = None
#         self._ri_label = None
#         self._ro_label = None
        
#         self._build()
    
#     def _build(self):
#         """Build the panel UI."""
#         with ui.expansion('Pipe Geometry', icon='panorama_horizontal', 
#                          value=self.state.expanded_panels.get('geometry', True)) as exp:
#             exp.on('update:model-value', lambda e: self.handlers.on_panel_expand('geometry', e.args))
            
#             with ui.column().classes('w-full gap-2 p-2'):
#                 # Outer diameter
#                 with ui.row().classes('w-full items-center'):
#                     ui.label('OD').classes('w-20 text-sm')
#                     self._od_input = ui.number(
#                         label='Outer Diameter',
#                         value=self.state.config.geometry.outer_diameter_mm,
#                         min=10, max=2000, step=0.1,
#                         suffix='mm',
#                         format='%.1f'
#                     ).classes('flex-grow')
#                     self._od_input.on('update:model-value', 
#                         lambda e: self.handlers.on_geometry_change('outer_diameter_mm', e.args))
                
#                 # Wall thickness
#                 with ui.row().classes('w-full items-center'):
#                     ui.label('WT').classes('w-20 text-sm')
#                     self._wt_input = ui.number(
#                         label='Wall Thickness',
#                         value=self.state.config.geometry.wall_thickness_mm,
#                         min=1, max=100, step=0.1,
#                         suffix='mm',
#                         format='%.2f'
#                     ).classes('flex-grow')
#                     self._wt_input.on('update:model-value',
#                         lambda e: self.handlers.on_geometry_change('wall_thickness_mm', e.args))
                
#                 ui.separator()
                
#                 # Calculated values
#                 ui.label('Calculated').classes('text-xs text-grey-7 font-bold')
                
#                 geom = self.state.config.geometry
#                 with ui.row().classes('w-full gap-4'):
#                     with ui.column().classes('gap-1'):
#                         ui.label('ID').classes('text-xs text-grey')
#                         self._id_label = ui.label(f'{geom.inner_diameter_mm:.1f} mm').classes('text-sm font-medium')
                    
#                     with ui.column().classes('gap-1'):
#                         ui.label('Ri').classes('text-xs text-grey')
#                         self._ri_label = ui.label(f'{geom.inner_radius_mm:.1f} mm').classes('text-sm font-medium')
                    
#                     with ui.column().classes('gap-1'):
#                         ui.label('Ro').classes('text-xs text-grey')
#                         self._ro_label = ui.label(f'{geom.outer_radius_mm:.1f} mm').classes('text-sm font-medium')
    
#     def update_calculated(self):
#         """Update calculated field displays."""
#         geom = self.state.config.geometry
#         if self._id_label:
#             self._id_label.set_text(f'{geom.inner_diameter_mm:.1f} mm')
#         if self._ri_label:
#             self._ri_label.set_text(f'{geom.inner_radius_mm:.1f} mm')
#         if self._ro_label:
#             self._ro_label.set_text(f'{geom.outer_radius_mm:.1f} mm')
    
#     def refresh(self):
#         """Refresh inputs from state."""
#         if self._od_input:
#             self._od_input.value = self.state.config.geometry.outer_diameter_mm
#         if self._wt_input:
#             self._wt_input.value = self.state.config.geometry.wall_thickness_mm
#         self.update_calculated()















# #LAst Actual Code:
# # app/screens/fatigue/single/components/input_panels/geometry_panel.py
# """Geometry input panel component."""

# from nicegui import ui
# from typing import TYPE_CHECKING

# if TYPE_CHECKING:
#     from ...state import FatigueSingleState
#     from ...handlers import FatigueSingleHandlers


# class GeometryPanel:
#     """
#     Pipe geometry input panel.
    
#     Inputs:
#     - Outer diameter (mm)
#     - Wall thickness (mm)
    
#     Calculated displays:
#     - Inner diameter
#     - Inner/outer radius
#     """
    
#     def __init__(self, state: 'FatigueSingleState', handlers: 'FatigueSingleHandlers'):
#         self.state = state
#         self.handlers = handlers
        
#         # Input references
#         self._od_input = None
#         self._wt_input = None
        
#         # Calculated display references
#         self._id_label = None
#         self._ri_label = None
#         self._ro_label = None
        
#         self._build()
    
#     def _build(self):
#         """Build the panel UI."""
#         with ui.expansion('Pipe Geometry', icon='panorama_horizontal', 
#                          value=self.state.expanded_panels.get('geometry', True)) as exp:
#             exp.on('update:model-value', lambda e: self.handlers.on_panel_expand('geometry', e.args))
            
#             with ui.column().classes('w-full gap-2 p-2'):
#                 session = self.state.session
#                 geometry = session.get_geometry()  # Returns PipeGeometry
                
#                 # Outer diameter
#                 with ui.row().classes('w-full items-center'):
#                     ui.label('OD').classes('w-20 text-sm')
#                     self._od_input = ui.number(
#                         label='Outer Diameter',
#                         value=geometry.outer_diameter_mm,
#                         min=10, max=2000, step=0.1,
#                         suffix='mm',
#                         format='%.1f'
#                     ).classes('flex-grow')
#                     self._od_input.on('update:model-value', 
#                         lambda e: self.handlers.on_geometry_change('outer_diameter_mm', e.args))
                
#                 # Wall thickness
#                 with ui.row().classes('w-full items-center'):
#                     ui.label('WT').classes('w-20 text-sm')
#                     self._wt_input = ui.number(
#                         label='Wall Thickness',
#                         value=geometry.wall_thickness_mm,
#                         min=1, max=100, step=0.1,
#                         suffix='mm',
#                         format='%.2f'
#                     ).classes('flex-grow')
#                     self._wt_input.on('update:model-value',
#                         lambda e: self.handlers.on_geometry_change('wall_thickness_mm', e.args))
                
#                 ui.separator()
                
#                 # Calculated values (use PipeGeometry computed properties)
#                 ui.label('Calculated').classes('text-xs text-grey-7 font-bold')
                
#                 with ui.row().classes('w-full gap-4'):
#                     with ui.column().classes('gap-1'):
#                         ui.label('ID').classes('text-xs text-grey')
#                         self._id_label = ui.label(f'{geometry.inner_diameter_mm:.1f} mm').classes('text-sm font-medium')
                    
#                     with ui.column().classes('gap-1'):
#                         ui.label('Ri').classes('text-xs text-grey')
#                         self._ri_label = ui.label(f'{geometry.inner_radius_mm:.1f} mm').classes('text-sm font-medium')
                    
#                     with ui.column().classes('gap-1'):
#                         ui.label('Ro').classes('text-xs text-grey')
#                         self._ro_label = ui.label(f'{geometry.outer_radius_mm:.1f} mm').classes('text-sm font-medium')
    
#     def update_calculated(self):
#         """Update calculated field displays."""
#         session = self.state.session
#         if session is None:
#             return
        
#         geometry = session.get_geometry()
        
#         if self._id_label:
#             self._id_label.set_text(f'{geometry.inner_diameter_mm:.1f} mm')
#         if self._ri_label:
#             self._ri_label.set_text(f'{geometry.inner_radius_mm:.1f} mm')
#         if self._ro_label:
#             self._ro_label.set_text(f'{geometry.outer_radius_mm:.1f} mm')
    
#     def refresh(self):
#         """Refresh inputs from state."""
#         session = self.state.session
#         if session is None:
#             return
        
#         geometry = session.get_geometry()
        
#         if self._od_input:
#             self._od_input.value = geometry.outer_diameter_mm
#         if self._wt_input:
#             self._wt_input.value = geometry.wall_thickness_mm
        
#         self.update_calculated()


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
    
    # def _build(self):
    #     """Build the panel UI."""
    #     session = self.state.session
    #     geometry = session.get_geometry()
        
    #     with CollapsibleCard(
    #         'Pipe Geometry',
    #         icon='panorama_horizontal',
    #         expanded=self.state.expanded_panels.get('geometry', True),
    #         on_toggle=lambda e: self.handlers.on_panel_expand('geometry', e)
    #     ) as self._card:
            
    #         # Outer diameter
    #         self._inputs['od'] = ui.number(
    #             label='Outer Diameter (OD)',
    #             value=geometry.outer_diameter_mm,
    #             min=10, max=2000, step=0.1,
    #             suffix='mm',
    #             format='%.1f'
    #         ).classes('w-full').props('outlined dense')
    #         self._inputs['od'].on('update:model-value',
    #             lambda e: self.handlers.on_geometry_change('outer_diameter_mm', e.args))
            
    #         # Wall thickness
    #         self._inputs['wt'] = ui.number(
    #             label='Wall Thickness (WT)',
    #             value=geometry.wall_thickness_mm,
    #             min=1, max=100, step=0.1,
    #             suffix='mm',
    #             format='%.2f'
    #         ).classes('w-full').props('outlined dense')
    #         self._inputs['wt'].on('update:model-value',
    #             lambda e: self.handlers.on_geometry_change('wall_thickness_mm', e.args))
            
    #         # Divider before calculated
    #         ui.element('div').classes('w-full h-px bg-gray-100 my-1')
            
    #         # Calculated header
    #         ui.label('CALCULATED').classes('text-xs font-medium text-gray-400 tracking-wide')
            
    #         # All 3 values in single row
    #         with ui.row().classes('w-full justify-between'):
    #             with ui.column().classes('gap-0'):
    #                 ui.label('ID').classes('text-xs text-gray-400')
    #                 self._calc_labels['id'] = ui.label(
    #                     f'{geometry.inner_diameter_mm:.1f} mm'
    #                 ).classes('text-sm font-medium text-gray-700')
                
    #             with ui.column().classes('gap-0'):
    #                 ui.label('Ri').classes('text-xs text-gray-400')
    #                 self._calc_labels['ri'] = ui.label(
    #                     f'{geometry.inner_radius_mm:.1f} mm'
    #                 ).classes('text-sm font-medium text-gray-700')
                
    #             with ui.column().classes('gap-0'):
    #                 ui.label('Ro').classes('text-xs text-gray-400')
    #                 self._calc_labels['ro'] = ui.label(
    #                     f'{geometry.outer_radius_mm:.1f} mm'
    #                 ).classes('text-sm font-medium text-gray-700')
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