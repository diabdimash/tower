# app/screens/fatigue/batch/components/session_config_panel.py
"""Session configuration panel for batch screen."""

from nicegui import ui
from typing import TYPE_CHECKING

from app.services.fatigue.types import Environment, CathodicProtection

if TYPE_CHECKING:
    from ..state import FatigueBatchState
    from ..handlers import FatigueBatchHandlers


class SessionConfigPanel:
    """Collapsible session configuration panel."""
    
    def __init__(self, state: 'FatigueBatchState', handlers: 'FatigueBatchHandlers'):
        self.state = state
        self.handlers = handlers
        self._inputs = {}
        self._build()
    
    def _browse_folder(self):
        """Open folder browser."""
        import tkinter as tk
        from tkinter import filedialog
        
        root = tk.Tk()
        root.withdraw()
        root.attributes('-topmost', True)
        
        folder = filedialog.askdirectory(
            title='Select Histogram Dataset Folder',
            initialdir=self.state.config.histogram_dataset_id or '.'
        )
        
        root.destroy()
        
        if folder:
            self._inputs['hist_path'].value = folder
            self._on_path_change(folder)

    def _on_path_change(self, path: str):
        """Handle histogram path change."""
        self.state.config.histogram_dataset_id = path
        
        if path:
            from pathlib import Path
            p = Path(path)
            if p.exists() and p.is_dir():
                depths = self.handlers.ctx.fatigue_engine._histogram_loader.get_available_depths(p)
                if depths:
                    self._status_label.text = f'OK Found: {", ".join(map(str, depths))} ft'
                    self._status_label.classes(replace='text-xs text-green-600')
                else:
                    self._status_label.text = '! No depth folders found'
                    self._status_label.classes(replace='text-xs text-orange-600')
            else:
                self._status_label.text = 'X Invalid path'
                self._status_label.classes(replace='text-xs text-red-600')
        else:
            self._status_label.text = ''
            
    def _build(self):
        with ui.expansion('Session Configuration', icon='settings',
                         value=self.state.show_config_panel).classes('w-full'):
            with ui.row().classes('w-full gap-4 p-2'):
                # Geometry column
                with ui.column().classes('gap-2'):
                    ui.label('Geometry').classes('font-bold text-sm')
                    
                    self._inputs['od'] = ui.number(
                        label='OD (mm)',
                        value=self.state.config.geometry.outer_diameter_mm,
                        format='%.1f'
                    ).classes('w-32')
                    self._inputs['od'].on('update:model-value',
                        lambda e: self.handlers.on_config_change('geometry', 'outer_diameter_mm', e.args))
                    
                    self._inputs['wt'] = ui.number(
                        label='WT (mm)',
                        value=self.state.config.geometry.wall_thickness_mm,
                        format='%.2f'
                    ).classes('w-32')
                    self._inputs['wt'].on('update:model-value',
                        lambda e: self.handlers.on_config_change('geometry', 'wall_thickness_mm', e.args))
                
                # Environment column
                with ui.column().classes('gap-2'):
                    ui.label('Environment').classes('font-bold text-sm')
                    
                    self._inputs['env'] = ui.select(
                        label='Environment',
                        options={'AIR': 'Air', 'MARINE': 'Marine'},
                        value=self.state.config.environment.value
                    ).classes('w-32')
                    self._inputs['env'].on('update:model-value',
                        lambda e: self.handlers.on_config_change('environment', 'environment', e.args))
                    
                    self._inputs['cp'] = ui.select(
                        label='Cathodic Prot.',
                        options={'FREE': 'Free', '-850': '-850mV', '-1100': '-1100mV'},
                        value=self.state.config.cathodic_protection.value
                    ).classes('w-32')
                    self._inputs['cp'].on('update:model-value',
                        lambda e: self.handlers.on_config_change('environment', 'cathodic_protection', e.args))
                    
                    self._inputs['depth'] = ui.number(
                        label='Water Depth (ft)',
                        value=self.state.config.water_depth_ft,
                    ).classes('w-32')
                    self._inputs['depth'].on('update:model-value',
                        lambda e: self.handlers.on_config_change('environment', 'water_depth_ft', e.args))
                
                # Control column
                with ui.column().classes('gap-2'):
                    ui.label('Control').classes('font-bold text-sm')
                    
                    self._inputs['max_years'] = ui.number(
                        label='Max Years',
                        value=self.state.config.analysis_control.max_years,
                    ).classes('w-32')
                    self._inputs['max_years'].on('update:model-value',
                        lambda e: self.handlers.on_config_change('control', 'max_years', e.args))
                    
                    self._inputs['version'] = ui.select(
                        label='BS7910 Version',
                        options={2015: '2015', 2005: '2005'},
                        value=self.state.config.analysis_control.bs7910_version.value
                    ).classes('w-32')
                    self._inputs['version'].on('update:model-value',
                        lambda e: self.handlers.on_config_change('control', 'bs7910_version', e.args))
                
                # Histogram column
                with ui.column().classes('gap-2'):
                    ui.label('Histogram').classes('font-bold text-sm')
                    
                    self._inputs['hist_path'] = ui.input(
                        label='Dataset Path',
                        value=self.state.config.histogram_dataset_id or '',
                        on_change=lambda e: self._on_path_change(e.value)
                    ).classes('w-48')
                    
                    ui.button('Browse', icon='folder_open', on_click=self._browse_folder).props('flat dense')
                    
                    self._status_label = ui.label('').classes('text-xs')
                
                # Save button
                with ui.column().classes('justify-end'):
                    ui.button('Save Config', icon='save',
                             on_click=self.handlers.on_save_config).props('flat')
    
    def refresh(self):
        config = self.state.config
        if 'od' in self._inputs:
            self._inputs['od'].value = config.geometry.outer_diameter_mm
        if 'wt' in self._inputs:
            self._inputs['wt'].value = config.geometry.wall_thickness_mm