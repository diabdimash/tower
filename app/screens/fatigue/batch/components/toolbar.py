# app/screens/fatigue/batch/components/toolbar.py
"""Top toolbar for batch fatigue screen."""

from nicegui import ui
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..state import FatigueBatchState
    from ..handlers import FatigueBatchHandlers


class BatchToolbar:
    """Top toolbar with navigation, status, and actions."""
    
    def __init__(self, state: 'FatigueBatchState', handlers: 'FatigueBatchHandlers'):
        self.state = state
        self.handlers = handlers
        self._container = None
        self._build()
    

    def _build(self):
        self._container = ui.row().classes(
            'w-full items-center justify-between px-4 py-2 bg-white border rounded-md shadow-sm'
        )
        self._create_delete_batch_dialog()
        self._rebuild()
    
    def _rebuild(self):
        self._container.clear()
        
        with self._container:
            # Left - navigation and title
            with ui.row().classes('items-center gap-3'):
                ui.button(icon='arrow_back', on_click=self.handlers.on_go_back).props(
                    'flat round dense'
                ).tooltip('Back to Dashboard')
                
                with ui.column().classes('gap-0'):
                    ui.label('Batch Analysis').classes('text-lg font-bold text-gray-800')
                    
                    # Editable batch name
                    with ui.row().classes('items-center gap-1'):
                        ui.label(self.state.batch_name).classes('text-sm text-gray-500')
                        ui.button(icon='edit', on_click=self._show_rename_dialog).props(
                            'flat round dense size=xs'
                        ).tooltip('Rename')
            
            
            # Right - actions
            with ui.row().classes('items-center gap-2'):
                
                # Export
                ui.button(icon='download',
                         on_click=lambda: self.handlers.on_export_results()
                ).props('flat round dense').tooltip('Export Results')
                
                with ui.button(icon='more_vert').props('flat round dense'):
                    with ui.menu():
                        ui.menu_item('Apply to All', on_click=self.handlers.on_apply_to_all)
                        ui.separator()
                        ui.menu_item('Delete Batch...', on_click=lambda: self._delete_batch_dialog.open())
    
    def _show_rename_dialog(self):
        """Show dialog to rename batch."""
        with ui.dialog() as dialog, ui.card().classes('w-80'):
            ui.label('Rename Batch').classes('text-lg font-bold')
            
            name_input = ui.input(
                label='Batch Name',
                value=self.state.batch_name
            ).classes('w-full')
            
            with ui.row().classes('w-full justify-end gap-2 mt-4'):
                ui.button('Cancel', on_click=dialog.close).props('flat')
                
                async def save():
                    if name_input.value:
                        await self.handlers.on_rename_batch(name_input.value)
                        dialog.close()
                        self.refresh()
                
                ui.button('Save', on_click=save, color='primary')
        
        dialog.open()
    
    def _confirm_delete_selected(self):
        """Confirm deletion of selected sessions."""
        count = self.state.selection_count
        
        with ui.dialog() as dialog, ui.card().classes('w-80'):
            ui.label('Delete Sessions?').classes('text-lg font-bold')
            ui.label(f'Delete {count} selected session(s)? This cannot be undone.').classes(
                'text-gray-600'
            )
            
            with ui.row().classes('w-full justify-end gap-2 mt-4'):
                ui.button('Cancel', on_click=dialog.close).props('flat')
                
                async def confirm():
                    await self.handlers.on_delete_selected()
                    dialog.close()
                
                ui.button('Delete', on_click=confirm, color='negative')
        
        dialog.open()
    

    def _create_delete_batch_dialog(self):
        """Pre-create delete batch dialog."""
        self._delete_batch_dialog = ui.dialog()
        with self._delete_batch_dialog, ui.card().classes('w-96'):
            ui.label('Delete Batch?').classes('text-lg font-bold text-red-600')
            
            ui.label(
                f'Are you sure you want to delete "{self.state.batch_name}"?'
            ).classes('text-gray-600')
            
            self._delete_sessions_checkbox = ui.checkbox(
                'Also delete all sessions (otherwise they become standalone)'
            ).classes('mt-2')
            
            with ui.row().classes('w-full justify-end gap-2 mt-4'):
                ui.button('Cancel', on_click=self._delete_batch_dialog.close).props('flat')
                
                async def confirm():
                    await self.handlers.on_delete_batch(
                        delete_sessions=self._delete_sessions_checkbox.value
                    )
                    self._delete_batch_dialog.close()
                
                ui.button('Delete Batch', on_click=confirm, color='negative')
    
    def refresh(self):
        """Refresh toolbar."""
        self._rebuild()
