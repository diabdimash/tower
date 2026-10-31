# # app/screens/fatigue/single/components/histogram_selector.py
# """Histogram folder selector component."""

# from pathlib import Path
# from typing import Optional, Callable, TYPE_CHECKING
# from nicegui import ui
# import logging

# if TYPE_CHECKING:
#     from app.services.fatigue import HistogramLoader

# logger = logging.getLogger(__name__)


# class HistogramSelector:
#     """
#     Component for selecting histogram data folder.
    
#     Allows user to browse for folder or enter path manually.
#     Validates the folder structure matches MATLAB format.
#     """
    
#     def __init__(
#         self,
#         histogram_loader: 'HistogramLoader',
#         initial_path: Optional[str] = None,
#         on_path_change: Optional[Callable[[str], None]] = None,
#         on_validation: Optional[Callable[[bool, list], None]] = None,
#     ):
#         self.histogram_loader = histogram_loader
#         self.on_path_change = on_path_change
#         self.on_validation = on_validation
        
#         self._path_input: Optional[ui.input] = None
#         self._status_icon: Optional[ui.icon] = None
#         self._status_label: Optional[ui.label] = None
#         self._depths_label: Optional[ui.label] = None
#         self._container: Optional[ui.card] = None
        
#         self._build_ui(initial_path)
    
#     def _build_ui(self, initial_path: Optional[str]):
#         """Build the component UI."""
#         with ui.card().classes('w-full') as self._container:
#             ui.label('Histogram Data').classes('font-medium text-sm')
            
#             with ui.row().classes('w-full items-center gap-2'):
#                 self._path_input = ui.input(
#                     placeholder='Select histogram folder...',
#                     value=initial_path or ''
#                 ).classes('flex-grow').props('dense outlined')
                
#                 self._path_input.on('blur', lambda: self._validate_path())
#                 self._path_input.on('keydown.enter', lambda: self._validate_path())
                
#                 ui.button(
#                     icon='folder_open',
#                     on_click=self._browse_folder
#                 ).props('flat dense').tooltip('Browse for folder')
            
#             # Status row
#             with ui.row().classes('items-center gap-2 mt-1'):
#                 self._status_icon = ui.icon('help_outline', color='grey').classes('text-sm')
#                 self._status_label = ui.label('No folder selected').classes('text-xs text-gray-500')
            
#             # Available depths display
#             self._depths_label = ui.label('').classes('text-xs text-gray-400 mt-1')
            
#             # Validation on initial load
#             if initial_path:
#                 self._validate_path()
    
#     async def _browse_folder(self):
#         """Open native folder browser dialog."""
#         try:
#             import tkinter as tk
#             from tkinter import filedialog
            
#             # Create hidden root window
#             root = tk.Tk()
#             root.withdraw()
#             root.attributes('-topmost', True)
            
#             # Get initial directory
#             initial_dir = None
#             if self._path_input.value:
#                 path = Path(self._path_input.value)
#                 if path.exists():
#                     initial_dir = str(path)
            
#             # Open folder selection dialog
#             folder_path = filedialog.askdirectory(
#                 title='Select Histogram Data Folder',
#                 initialdir=initial_dir,
#                 mustexist=True
#             )
            
#             root.destroy()
            
#             if folder_path:
#                 self._path_input.value = folder_path
#                 self._validate_path()
                
#         except Exception as e:
#             logger.error(f"Error opening folder dialog: {e}")
#             ui.notify(f'Error: {e}', type='negative')
    
#     def _validate_path(self):
#         """Validate the selected folder."""
#         path_str = self._path_input.value.strip()
        
#         if not path_str:
#             self._update_status('help_outline', 'grey', 'No folder selected')
#             self._depths_label.text = ''
#             return
        
#         path = Path(path_str)
        
#         if not path.exists():
#             self._update_status('error', 'red', 'Folder does not exist')
#             self._depths_label.text = ''
#             if self.on_validation:
#                 self.on_validation(False, ['Folder does not exist'])
#             return
        
#         if not path.is_dir():
#             self._update_status('error', 'red', 'Path is not a folder')
#             self._depths_label.text = ''
#             if self.on_validation:
#                 self.on_validation(False, ['Path is not a folder'])
#             return
        
#         # Validate structure
#         is_valid, issues = self.histogram_loader.validate_dataset(path)
        
#         if is_valid:
#             depths = self.histogram_loader.get_available_depths(path)
#             self._update_status('check_circle', 'green', f'Valid histogram folder')
#             self._depths_label.text = f"Available depths: {', '.join(f'{d}ft' for d in depths)}"
            
#             # Trigger callback
#             if self.on_path_change:
#                 self.on_path_change(path_str)
#             if self.on_validation:
#                 self.on_validation(True, [])
#         else:
#             # Show first few issues
#             issue_text = issues[0] if issues else 'Invalid structure'
#             self._update_status('warning', 'orange', issue_text)
#             self._depths_label.text = f"{len(issues)} issues found" if len(issues) > 1 else ''
            
#             if self.on_validation:
#                 self.on_validation(False, issues)
    
#     def _update_status(self, icon: str, color: str, text: str):
#         """Update status display."""
#         self._status_icon._props['name'] = icon
#         self._status_icon._props['color'] = color
#         self._status_icon.update()
#         self._status_label.text = text
    
#     def set_path(self, path: str):
#         """Set the path programmatically."""
#         self._path_input.value = path
#         self._validate_path()
    
#     def get_path(self) -> Optional[str]:
#         """Get the current path."""
#         path_str = self._path_input.value.strip()
#         return path_str if path_str else None
    
#     def refresh(self):
#         """Refresh validation."""
#         self._validate_path()



# app/screens/fatigue/single/components/histogram_selector.py
"""Histogram folder selector component with water depth."""

from pathlib import Path
from typing import Optional, Callable, List, TYPE_CHECKING
from nicegui import ui
import logging

from app.screens.fatigue.shared.collapsible_card import CollapsibleCard

if TYPE_CHECKING:
    from app.services.fatigue import HistogramLoader

logger = logging.getLogger(__name__)


class HistogramSelector:
    """
    Component for selecting histogram data folder and water depth.
    
    Combines:
    - Histogram folder path selection with validation
    - Water depth selection (populated from available depths)
    """
    
    def __init__(
        self,
        histogram_loader: 'HistogramLoader',
        initial_path: Optional[str] = None,
        initial_depth: Optional[int] = None,
        expanded: bool = True,
        on_path_change: Optional[Callable[[str], None]] = None,
        on_depth_change: Optional[Callable[[int], None]] = None,
        on_validation: Optional[Callable[[bool, list], None]] = None,
        on_toggle: Optional[Callable[[bool], None]] = None,
    ):
        self.histogram_loader = histogram_loader
        self.on_path_change = on_path_change
        self.on_depth_change = on_depth_change
        self.on_validation = on_validation
        self.on_toggle = on_toggle
        
        self._initial_path = initial_path
        self._initial_depth = initial_depth or 5000
        self._expanded = expanded
        
        self._card = None
        self._path_input: Optional[ui.input] = None
        self._depth_select: Optional[ui.select] = None
        self._status_icon: Optional[ui.icon] = None
        self._status_label: Optional[ui.label] = None
        
        self._build_ui()
    
    def _build_ui(self):
        """Build the component UI."""
        with CollapsibleCard(
            'Histogram Data',
            icon='bar_chart',
            expanded=self._expanded,
            on_toggle=self.on_toggle
        ) as self._card:
            
            # ===========================================================
            # PATH SELECTION
            # ===========================================================
            with ui.column().classes('w-full gap-1'):
                ui.label('Dataset Path').classes('text-sm font-medium text-gray-600')
                
                with ui.row().classes('w-full items-center gap-1'):
                    self._path_input = ui.input(
                        placeholder='Select folder...',
                        value=self._initial_path or ''
                    ).classes('flex-grow').props('dense outlined')
                    
                    self._path_input.on('blur', lambda: self._validate_path())
                    self._path_input.on('keydown.enter', lambda: self._validate_path())
                    
                    ui.button(
                        icon='folder_open',
                        on_click=self._browse_folder
                    ).props('flat dense color=primary').tooltip('Browse for folder')
            
            # Status row
            with ui.row().classes('w-full items-center gap-1'):
                self._status_icon = ui.icon('help_outline', size='xs').classes('text-gray-400')
                self._status_label = ui.label('No folder selected').classes('text-xs text-gray-400')
            
            # Divider
            ui.element('div').classes('w-full h-px bg-gray-100 my-2')
            
            # ===========================================================
            # WATER DEPTH
            # ===========================================================
            with ui.column().classes('w-full gap-1'):
                ui.label('Water Depth').classes('text-sm font-medium text-gray-600')
                
                # Get initial depths
                initial_depths = self._get_available_depths()
                
                self._depth_select = ui.select(
                    options=initial_depths,
                    value=self._initial_depth if self._initial_depth in initial_depths else (initial_depths[0] if initial_depths else 5000)
                ).classes('w-full').props('dense outlined suffix=ft')
                
                self._depth_select.on('update:model-value', 
                    lambda e: self._on_depth_selected(e.args))
            
            # Validate on initial load
            if self._initial_path:
                self._validate_path()
    
    def _get_available_depths(self) -> List[int]:
        """Get available depths from current path or defaults."""
        if self._initial_path:
            try:
                path = Path(self._initial_path)
                if path.exists():
                    depths = self.histogram_loader.get_available_depths(path)
                    if depths:
                        return depths
            except Exception:
                pass
        return [1000, 3000, 5000, 7000]
    
    def _on_depth_selected(self, value):
        """Handle depth selection."""
        if isinstance(value, (list, tuple)):
            value = value[0] if value else None
        if value is not None and self.on_depth_change:
            self.on_depth_change(int(value))
    
    async def _browse_folder(self):
        """Open native folder browser dialog."""
        try:
            import tkinter as tk
            from tkinter import filedialog
            
            # Create hidden root window
            root = tk.Tk()
            root.withdraw()
            root.attributes('-topmost', True)
            
            # Get initial directory
            initial_dir = None
            if self._path_input.value:
                path = Path(self._path_input.value)
                if path.exists():
                    initial_dir = str(path)
            
            # Open folder selection dialog
            folder_path = filedialog.askdirectory(
                title='Select Histogram Data Folder',
                initialdir=initial_dir,
                mustexist=True
            )
            
            root.destroy()
            
            if folder_path:
                self._path_input.value = folder_path
                self._validate_path()
                
        except Exception as e:
            logger.error(f"Error opening folder dialog: {e}")
            ui.notify(f'Error: {e}', type='negative')
    
    def _validate_path(self):
        """Validate the selected folder."""
        path_str = self._path_input.value.strip()
        
        if not path_str:
            self._update_status('help_outline', 'text-gray-400', 'No folder selected')
            return
        
        path = Path(path_str)
        
        if not path.exists():
            self._update_status('error', 'text-red-500', 'Folder does not exist')
            if self.on_validation:
                self.on_validation(False, ['Folder does not exist'])
            return
        
        if not path.is_dir():
            self._update_status('error', 'text-red-500', 'Path is not a folder')
            if self.on_validation:
                self.on_validation(False, ['Path is not a folder'])
            return
        
        # Validate structure
        is_valid, issues = self.histogram_loader.validate_dataset(path)
        
        if is_valid:
            depths = self.histogram_loader.get_available_depths(path)
            self._update_status('check_circle', 'text-green-500', f'Valid · {len(depths)} depths')
            
            # Update depth selector options
            if self._depth_select and depths:
                self._depth_select.options = depths
                current = self._depth_select.value
                if current not in depths:
                    self._depth_select.value = depths[0]
                    if self.on_depth_change:
                        self.on_depth_change(depths[0])
            
            # Trigger callbacks
            if self.on_path_change:
                self.on_path_change(path_str)
            if self.on_validation:
                self.on_validation(True, [])
        else:
            issue_text = issues[0] if issues else 'Invalid structure'
            self._update_status('warning', 'text-orange-500', issue_text)
            
            if self.on_validation:
                self.on_validation(False, issues)
    
    def _update_status(self, icon: str, color_class: str, text: str):
        """Update status display."""
        if self._status_icon:
            self._status_icon._props['name'] = icon
            self._status_icon.classes(remove='text-gray-400 text-green-500 text-red-500 text-orange-500')
            self._status_icon.classes(add=color_class)
            self._status_icon.update()
        if self._status_label:
            self._status_label.text = text
            self._status_label.classes(remove='text-gray-400 text-green-500 text-red-500 text-orange-500')
            self._status_label.classes(add=color_class)
    
    def set_path(self, path: str):
        """Set the path programmatically."""
        if self._path_input:
            self._path_input.value = path
            self._validate_path()
    
    def get_path(self) -> Optional[str]:
        """Get the current path."""
        if self._path_input:
            path_str = self._path_input.value.strip()
            return path_str if path_str else None
        return None
    
    def get_depth(self) -> Optional[int]:
        """Get the current depth."""
        if self._depth_select:
            return int(self._depth_select.value) if self._depth_select.value else None
        return None
    
    @property
    def depth_select(self) -> Optional[ui.select]:
        """Expose depth select for external access."""
        return self._depth_select
    
    def refresh(self):
        """Refresh validation."""
        self._validate_path()