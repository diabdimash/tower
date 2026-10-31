# # app/screens/fatigue/batch/components/progress_panel.py
# """Progress panel component."""

# from nicegui import ui
# from typing import TYPE_CHECKING

# if TYPE_CHECKING:
#     from ..state import FatigueBatchState
#     from ..handlers import FatigueBatchHandlers


# class ProgressPanel:
#     """Progress display during batch execution."""
    
#     def __init__(self, state: 'FatigueBatchState', handlers: 'FatigueBatchHandlers'):
#         self.state = state
#         self.handlers = handlers
#         self._progress_bar = None
#         self._label = None
#         self._current_label = None
#         self._container = None
#         self._build()
    
#     def _build(self):
#         self._container = ui.column().classes('w-full')
#         self._rebuild()
    
#     def _rebuild(self):
#         self._container.clear()
        
#         with self._container:
#             if not self.state.is_running:
#                 return
            
#             with ui.card().classes('w-full'):
#                 ui.label('Batch Progress').classes('font-bold')
                
#                 self._progress_bar = ui.linear_progress(
#                     value=self.state.progress_percent,
#                     show_value=False
#                 ).classes('w-full')
                
#                 with ui.row().classes('w-full justify-between'):
#                     self._label = ui.label(
#                         f'{self.state.progress_current} / {self.state.progress_total}'
#                     ).classes('text-sm')
                    
#                     self._current_label = ui.label(
#                         f'Processing: {self.state.current_joint_id or "..."}'
#                     ).classes('text-sm text-grey')
                
#                 ui.button('Cancel', icon='stop',
#                          on_click=self.handlers.on_cancel_batch).props('flat color=red')
    
#     def update(self):
#         if self._progress_bar:
#             self._progress_bar.set_value(self.state.progress_percent)
#         if self._label:
#             self._label.set_text(f'{self.state.progress_current} / {self.state.progress_total}')
#         if self._current_label:
#             self._current_label.set_text(f'Processing: {self.state.current_joint_id or "..."}')
    
#     def refresh(self):
#         self._rebuild()




# app/screens/fatigue/batch/components/progress_panel.py
"""Progress panel for batch execution."""

from nicegui import ui
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..state import FatigueBatchState
    from ..handlers import FatigueBatchHandlers


class ProgressPanel:
    """Progress display during batch execution."""
    
    def __init__(self, state: 'FatigueBatchState', handlers: 'FatigueBatchHandlers'):
        self.state = state
        self.handlers = handlers
        self._container = None
        self._progress_bar = None
        self._label = None
        self._current_label = None
        self._build()
    
    def _build(self):
        self._container = ui.column().classes('w-full')
        self._rebuild()
    
    def _rebuild(self):
        self._container.clear()
        
        if not self.state.is_running:
            self._container.classes(add='hidden')
            return
        
        self._container.classes(remove='hidden')
        
        with self._container:
            # if not self.state.is_running:
            #     # Show nothing when not running
            #     return
            
            with ui.card().classes('w-full mb-2').props('flat bordered'):
                with ui.row().classes('w-full items-center justify-between'):
                    ui.label('Batch Progress').classes('font-bold text-sm')
                    
                    # Cancel button
                    ui.button('Cancel', icon='stop',
                             on_click=self.handlers.on_cancel_batch
                    ).props('flat dense color=negative size=sm')
                
                # Progress bar
                self._progress_bar = ui.linear_progress(
                    value=self.state.run_progress,
                    show_value=False
                ).classes('w-full mt-2')
                
                # Progress text
                with ui.row().classes('w-full justify-between mt-1'):
                    self._label = ui.label(
                        f'{self.state.run_current} / {self.state.run_total}'
                    ).classes('text-sm text-gray-600')
                    
                    percent = int(self.state.run_progress * 100)
                    ui.label(f'{percent}%').classes('text-sm text-gray-600')
                
                # Current session
                self._current_label = ui.label(
                    f'Processing: {self.state.run_current_name or "..."}'
                ).classes('text-xs text-gray-400 truncate mt-1')
                
                # Errors count (if any)
                if self.state.run_errors:
                    ui.label(
                        f'! {len(self.state.run_errors)} error(s)'
                    ).classes('text-xs text-red-600 mt-1')
    
    def update(self):
        """Update progress display without full rebuild."""
        if not self.state.is_running:
            self._rebuild()
            return
        
        if self._progress_bar:
            self._progress_bar.set_value(self.state.run_progress)
        
        if self._label:
            self._label.set_text(f'{self.state.run_current} / {self.state.run_total}')
        
        if self._current_label:
            self._current_label.set_text(f'Processing: {self.state.run_current_name or "..."}')
    
    def refresh(self):
        """Full refresh."""
        self._rebuild()