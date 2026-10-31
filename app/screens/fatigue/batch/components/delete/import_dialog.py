# app/screens/fatigue/batch/components/import_dialog.py
"""Import dialog component."""

from nicegui import ui
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..state import FatigueBatchState
    from ..handlers import FatigueBatchHandlers


class ImportDialog:
    """Dialog for importing joints from Excel."""
    
    def __init__(self, state: 'FatigueBatchState', handlers: 'FatigueBatchHandlers'):
        self.state = state
        self.handlers = handlers
        self._dialog = None
        self._build()
    
    def _build(self):
        with ui.dialog() as self._dialog, ui.card().classes('w-96'):
            ui.label('Import Joints').classes('text-xl font-bold')
            
            ui.separator()
            
            # Upload area
            with ui.column().classes('w-full items-center gap-4 py-4'):
                ui.upload(
                    label='Drop Excel file here or click to browse',
                    on_upload=self.handlers.on_upload_file,
                    auto_upload=True
                ).classes('w-full').props('accept=".xlsx,.xls"')
                
                ui.label('or').classes('text-grey')
                
                # Manual path input
                with ui.row().classes('w-full gap-2'):
                    path_input = ui.input(placeholder='Enter file path...').classes('flex-grow')
                    ui.button('Import', 
                             on_click=lambda: self.handlers.on_import_excel(path_input.value)
                    ).props('flat')
            
            ui.separator()
            
            # Options
            with ui.row().classes('w-full items-center'):
                ui.checkbox('Validate against geometry', value=True)
            
            # Template download
            with ui.row().classes('w-full justify-between pt-2'):
                ui.button('Download Template', icon='download',
                         on_click=self.handlers.on_download_template).props('flat')
                ui.button('Close', on_click=self._dialog.close).props('flat')
    
    def open(self):
        self._dialog.open()
    
    def close(self):
        self._dialog.close()