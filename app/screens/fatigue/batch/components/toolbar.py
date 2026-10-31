# # app/screens/fatigue/batch/components/toolbar.py
# """Toolbar component for batch fatigue screen."""

# from nicegui import ui
# from typing import TYPE_CHECKING

# if TYPE_CHECKING:
#     from ..state import FatigueBatchState
#     from ..handlers import FatigueBatchHandlers


# class BatchToolbar:
#     """Top toolbar with actions and status."""
    
#     def __init__(self, state: 'FatigueBatchState', handlers: 'FatigueBatchHandlers'):
#         self.state = state
#         self.handlers = handlers
#         self._status_label = None
#         self._run_button = None
#         self._build()
    
#     def _build(self):
#         with ui.row().classes('w-full items-center justify-between p-2 bg-grey-2 border-b'):
#             # Left - navigation and title
#             with ui.row().classes('items-center gap-2'):
#                 ui.button(icon='arrow_back', on_click=self.handlers.on_go_back).props('flat round')
#                 ui.label('Fatigue Batch Analysis').classes('text-xl font-bold')
                
#                 if self.state.session_name:
#                     ui.label(f'- {self.state.session_name}').classes('text-grey-7')
            
#             # Center - status
#             with ui.row().classes('items-center gap-2'):
#                 self._status_label = ui.label(self.state.status_text).classes('text-sm')
                
#                 if self.state.is_running:
#                     ui.spinner(size='sm')
            
#             # Right - actions
#             with ui.row().classes('items-center gap-2'):
#                 # Workers selector
#                 self._workers = ui.select(
#                     options=[2, 4, 6, 8],
#                     value=4,
#                     label='Workers'
#                 ).classes('w-20').props('dense')
                
#                 # Cancel button (when running)
#                 if self.state.is_running:
#                     ui.button('Cancel', icon='stop', 
#                              on_click=self.handlers.on_cancel_batch,
#                              color='red').props('outline')
#                 else:
#                     # Run button
#                     self._run_button = ui.button(
#                         'Run Batch', icon='play_arrow',
#                         on_click=lambda: self.handlers.on_run_batch(self._workers.value),
#                         color='primary'
#                     )
#                     if not self.state.can_run:
#                         self._run_button.disable()
                
#                 # Export
#                 ui.button(icon='download', on_click=self.handlers.on_export_results).props('flat round').tooltip('Export Results')
    
#     def refresh(self):
#         if self._status_label:
#             self._status_label.set_text(self.state.status_text)
        
#         # ADD: Update run button state
#         if self._run_button:
#             if self.state.can_run:
#                 self._run_button.enable()
#             else:
#                 self._run_button.disable()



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
    
    # def _build(self):
    #     self._container = ui.row().classes(
    #         'w-full items-center justify-between px-4 py-2 bg-white border-b shadow-sm'
    #     )
    #     self._rebuild()

    def _build(self):
        self._container = ui.row().classes(
            'w-full items-center justify-between px-4 py-2 bg-white border rounded-md shadow-sm'
        )
        self._create_delete_batch_dialog()
        self._rebuild()
    
    def _rebuild(self):
        self._container.clear()
        # self._create_delete_batch_dialog()
        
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
            
            # # Center - status
            # with ui.row().classes('items-center gap-2'):
            #     # Status badge
            #     ui.badge(
            #         self.state.status_text,
            #         color=self.state.status_color
            #     ).props('outline')
                
            #     # Spinner during run
            #     if self.state.is_running:
            #         ui.spinner(size='sm', color='primary')
            
            # Right - actions
            with ui.row().classes('items-center gap-2'):
                # # Selection info
                # if self.state.has_selection:
                #     ui.label(f'{self.state.selection_count} selected').classes(
                #         'text-sm text-gray-500 mr-2'
                #     )
                    
                #     # Apply settings to selected
                #     ui.button('Apply Settings', icon='settings',
                #              on_click=self.handlers.on_apply_to_selected
                #     ).props('flat dense').tooltip('Apply shared settings to selected')
                    
                #     # Run selected
                #     ui.button('Run Selected', icon='play_arrow',
                #              on_click=self.handlers.on_run_selected
                #     ).props('flat dense color=primary').tooltip('Run selected sessions')
                    
                #     # Delete selected
                #     ui.button(icon='delete',
                #              on_click=lambda: self._confirm_delete_selected()
                #     ).props('flat round dense color=negative').tooltip('Delete selected')
                    
                #     ui.separator().props('vertical').classes('h-6')
                
                # # Run batch button
                # if self.state.is_running:
                #     ui.button('Cancel', icon='stop',
                #              on_click=self.handlers.on_cancel_batch
                #     ).props('outline color=negative')
                # else:
                #     run_btn = ui.button('Run Batch', icon='play_arrow',
                #              on_click=lambda: self.handlers.on_run_batch()
                #     ).props('color=primary')
                    
                #     if not self.state.can_run:
                #         run_btn.disable()
                #         if not self.state.histogram_path:
                #             run_btn.tooltip('Set histogram path first')
                #         elif self.state.total_count == 0:
                #             run_btn.tooltip('Import sessions first')
                #         elif self.state.needs_calc_count == 0:
                #             run_btn.tooltip('All sessions already calculated')
                
                # Export
                ui.button(icon='download',
                         on_click=lambda: self.handlers.on_export_results()
                ).props('flat round dense').tooltip('Export Results')
                
                # More menu
                # with ui.button(icon='more_vert').props('flat round dense'):
                #     with ui.menu():
                #         ui.menu_item('Apply to All', on_click=self.handlers.on_apply_to_all)
                #         ui.separator()
                #         ui.menu_item('Delete Batch...', on_click=self._show_delete_batch_dialog)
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
    
    # def _show_delete_batch_dialog(self):
    #     """Show dialog to delete entire batch."""
    #     with ui.dialog() as dialog, ui.card().classes('w-96'):
    #         ui.label('Delete Batch?').classes('text-lg font-bold text-red-600')
            
    #         ui.label(
    #             f'Are you sure you want to delete "{self.state.batch_name}"?'
    #         ).classes('text-gray-600')
            
    #         delete_sessions = ui.checkbox(
    #             'Also delete all sessions (otherwise they become standalone)'
    #         ).classes('mt-2')
            
    #         with ui.row().classes('w-full justify-end gap-2 mt-4'):
    #             ui.button('Cancel', on_click=dialog.close).props('flat')
                
    #             async def confirm():
    #                 await self.handlers.on_delete_batch(delete_sessions=delete_sessions.value)
    #                 dialog.close()
                
    #             ui.button('Delete Batch', on_click=confirm, color='negative')
        
    #     dialog.open()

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