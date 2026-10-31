# # app/screens/fatigue/single/components/toolbar.py
# """Toolbar for fatigue single mode."""

# from typing import TYPE_CHECKING, Optional
# from nicegui import ui

# if TYPE_CHECKING:
#     from ..state import FatigueSingleState
#     from ..handlers import FatigueSingleHandlers


# class FatigueToolbar:
#     """Toolbar with navigation, status, and actions."""
    
#     def __init__(self, state: 'FatigueSingleState', handlers: 'FatigueSingleHandlers'):
#         self.state = state
#         self.handlers = handlers
#         self._calc_button: Optional[ui.button] = None
#         self._status_chip = None
#         self._build_ui()
    
#     def _build_ui(self):
#         with ui.row().classes('w-full items-center p-3 bg-white border-b shadow-sm gap-4'):
#             # Back button
#             ui.button(icon='arrow_back', on_click=lambda: ui.navigate.to('/fatigue')).props('flat round')
            
#             # Icon and title
#             ui.icon('analytics', size='sm').classes('text-orange-600')
#             ui.label('Fatigue Analysis').classes('text-lg font-bold')
            
#             # Session name (editable display)
#             ui.label('•').classes('text-gray-400')
#             self._session_label = ui.label(self.state.session_name).classes('text-gray-600')
            
#             # Spacer
#             ui.space()
            
#             # Status chip
#             self._status_chip = ui.chip(
#                 self.state.status_text,
#                 color=self.state.status_color
#             ).props('outline')
            
#             # New Session button - navigates to selector
#             ui.button(
#                 'New',
#                 icon='add',
#                 on_click=lambda: ui.navigate.to('/fatigue')
#             ).props('flat')
            
#             # Save button
#             ui.button(
#                 'Save',
#                 icon='save',
#                 on_click=self._save_session
#             ).props('flat')
            
#             # Export button
#             ui.button(
#                 'Export',
#                 icon='download',
#                 on_click=self.handlers.on_export_results
#             ).props('flat')
            
#             # Calculate button
#             self._calc_button = ui.button(
#                 'Calculate',
#                 icon='play_arrow',
#                 on_click=self.handlers.on_calculate,
#                 color='primary'
#             )
#             self._update_calc_button()
    
#     def _save_session(self):
#         """Save current session config."""
#         try:
#             self.handlers.ctx.fatigue_engine.service.update_session_config(
#                 self.state.session_id,
#                 self.state.config
#             )
#             ui.notify('Session saved', type='positive')
#         except Exception as e:
#             ui.notify(f'Save failed: {e}', type='negative')
    
#     def _update_calc_button(self):
#         """Update calculate button enabled state."""
#         if self._calc_button:
#             if self.state.can_calculate:
#                 self._calc_button.enable()
#             else:
#                 self._calc_button.disable()
    
#     def refresh(self):
#         """Refresh toolbar state."""
#         self._update_calc_button()
#         self.update_status()
#         if self._session_label:
#             self._session_label.text = self.state.session_name
    
#     def update_status(self):
#         """Update status chip."""
#         if self._status_chip:
#             self._status_chip.text = self.state.status_text
#             self._status_chip._props['color'] = self.state.status_color
#             self._status_chip.update()




# # app/screens/fatigue/single/components/toolbar.py
# """Toolbar for fatigue single mode."""

# from typing import TYPE_CHECKING, Optional
# from nicegui import ui

# if TYPE_CHECKING:
#     from ..state import FatigueSingleState
#     from ..handlers import FatigueSingleHandlers


# class FatigueToolbar:
#     """Toolbar with navigation, status, and actions."""
    
#     def __init__(self, state: 'FatigueSingleState', handlers: 'FatigueSingleHandlers'):
#         self.state = state
#         self.handlers = handlers
#         self._calc_button: Optional[ui.button] = None
#         self._status_chip = None
#         self._build_ui()
    
#     def _build_ui(self):
#         with ui.row().classes('w-full items-center p-3 bg-white border-b shadow-sm gap-4'):
#             # Back button
#             ui.button(icon='arrow_back', on_click=lambda: ui.navigate.to('/fatigue')).props('flat round')
            
#             # Icon and title
#             ui.icon('analytics', size='sm').classes('text-orange-600')
#             ui.label('Fatigue Analysis').classes('text-lg font-bold')
            
#             # Session name
#             ui.label('•').classes('text-gray-400')
#             self._session_label = ui.label(self.state.session_name).classes('text-gray-600')
            
#             # Save status indicator (inline with session name)
#             with ui.row().classes('items-center'):
#                 self._build_save_indicator()
            
#             # Spacer
#             ui.space()
            
#             # Status chip (analysis status)
#             self._status_chip = ui.chip(
#                 self.state.status_text,
#                 color=self.state.status_color
#             ).props('outline')
            
#             # New Session button
#             ui.button(
#                 'New',
#                 icon='add',
#                 on_click=lambda: ui.navigate.to('/fatigue')
#             ).props('flat')
            
#             # Export button
#             ui.button(
#                 'Export',
#                 icon='download',
#                 on_click=self.handlers.on_export_results
#             ).props('flat')
            
#             # Calculate button
#             self._calc_button = ui.button(
#                 'Calculate',
#                 icon='play_arrow',
#                 on_click=self.handlers.on_calculate,
#                 color='primary'
#             )
#             self._update_calc_button()
    
#     @ui.refreshable
#     def _build_save_indicator(self):
#         """Build save status indicator."""
#         status = self.state.save_status
        
#         if status == 'saving':
#             with ui.row().classes('items-center gap-1 ml-2'):
#                 ui.spinner(size='xs').classes('text-blue-500')
#                 ui.label('Saving...').classes('text-xs text-blue-500')
        
#         elif status == 'saved':
#             with ui.row().classes('items-center gap-1 ml-2'):
#                 ui.icon('check_circle', size='xs').classes('text-green-500')
#                 ui.label('Saved').classes('text-xs text-green-500')
        
#         elif status == 'error':
#             with ui.row().classes('items-center gap-1 ml-2 cursor-pointer').on('click', self.handlers.retry_save):
#                 ui.icon('error', size='xs').classes('text-red-500')
#                 ui.label('Save failed').classes('text-xs text-red-500')
#                 ui.tooltip(f'Click to retry. Error: {self.state.save_error}')
        
#         else:  # 'idle'
#             if self.state.is_dirty:
#                 with ui.row().classes('items-center ml-2'):
#                     ui.label('•').classes('text-orange-400 text-lg')
#                     ui.tooltip('Unsaved changes')
    
#     def _update_calc_button(self):
#         """Update calculate button enabled state."""
#         if self._calc_button:
#             if self.state.can_calculate:
#                 self._calc_button.enable()
#             else:
#                 self._calc_button.disable()
    
#     def refresh(self):
#         """Refresh toolbar state."""
#         self._update_calc_button()
#         self.update_status()
#         self._build_save_indicator.refresh()
#         if self._session_label:
#             self._session_label.text = self.state.session_name
    
#     def update_status(self):
#         """Update status chip."""
#         if self._status_chip:
#             self._status_chip.text = self.state.status_text
#             self._status_chip._props['color'] = self.state.status_color
#             self._status_chip.update()



# # app/screens/fatigue/single/components/toolbar.py
# """Toolbar for fatigue single mode."""

# from typing import TYPE_CHECKING, Optional
# from nicegui import ui

# if TYPE_CHECKING:
#     from ..state import FatigueSingleState
#     from ..handlers import FatigueSingleHandlers


# class FatigueToolbar:
#     """Toolbar with navigation, status, and actions - matches batch design."""
    
#     def __init__(self, state: 'FatigueSingleState', handlers: 'FatigueSingleHandlers'):
#         self.state = state
#         self.handlers = handlers
#         self._container = None
#         self._calc_button: Optional[ui.button] = None
#         self._status_badge = None
#         self._session_label = None
#         self._build()
    
#     def _build(self):
#         """Build the toolbar container."""
#         self._container = ui.row().classes(
#             'w-full items-center justify-between bg-white rounded-lg border'
#         ).style('padding: 12px 16px;')
#         self._rebuild()
    
#     def _rebuild(self):
#         """Rebuild toolbar content."""
#         self._container.clear()
        
#         with self._container:
#             # ===============================================================
#             # LEFT - Navigation and title
#             # ===============================================================
#             with ui.row().classes('items-center gap-3'):
#                 # Back button
#                 ui.button(
#                     icon='arrow_back',
#                     on_click=lambda: ui.navigate.to('/fatigue'),
#                     color='primary'
#                 ).props('flat round dense').tooltip('Back to Sessions')
                
#                 # Title with icon
#                 with ui.row().classes('items-center gap-2'):
#                     ui.icon('analytics', size='sm').classes('text-orange-600')
#                     ui.label('Fatigue Analysis').classes('text-lg font-bold text-gray-800')
                
#                 # Separator
#                 ui.label('•').classes('text-gray-300')
                
#                 # Session name with edit button
#                 self._session_label = ui.label(self.state.session_name).classes('text-sm text-gray-500')
#                 ui.button(
#                     icon='edit',
#                     on_click=self._show_rename_dialog
#                 ).props('flat round dense size=xs').tooltip('Rename Session')
                
#                 # Save status indicator
#                 self._build_save_indicator()
    
#             # ===============================================================
#             # RIGHT - Status and actions
#             # ===============================================================
#             with ui.row().classes('items-center gap-2'):
#                 # # Status badge
#                 # self._status_badge = ui.badge(
#                 #     self.state.status_text,
#                 #     color=self.state.status_color
#                 # ).props('outline')
#                 # Status badge - clear and visible
#                 status = self.state.status_text or 'Pending'
#                 color = self.state.status_color or 'grey'
                
#                 # Map colors to Tailwind classes for better visibility
#                 color_map = {
#                     'green': ('bg-green-50', 'text-green-700', 'border-green-200'),
#                     'orange': ('bg-orange-50', 'text-orange-700', 'border-orange-200'),
#                     'red': ('bg-red-50', 'text-red-700', 'border-red-200'),
#                     'blue': ('bg-blue-50', 'text-blue-700', 'border-blue-200'),
#                     'grey': ('bg-gray-50', 'text-gray-600', 'border-gray-200'),
#                     'gray': ('bg-gray-50', 'text-gray-600', 'border-gray-200'),
#                 }
#                 bg, text, border = color_map.get(color, color_map['grey'])
                
#                 with ui.row().classes(f'items-center gap-1.5 px-3 py-1 rounded-full border {bg} {text} {border}'):
#                     # Icon based on status
#                     if status.lower() == 'complete':
#                         ui.icon('check_circle', size='xs')
#                     elif status.lower() == 'running':
#                         ui.spinner(size='xs')
#                     elif status.lower() == 'failed':
#                         ui.icon('error', size='xs')
#                     else:  # Pending
#                         ui.icon('schedule', size='xs')
                    
#                     ui.label(status).classes('text-sm font-medium')
                
#                 # New Session button
#                 ui.button(
#                     'New',
#                     icon='add',
#                     on_click=lambda: ui.navigate.to('/fatigue')
#                 ).props('flat')
                
#                 # Export button
#                 ui.button(
#                     'Export',
#                     icon='download',
#                     on_click=self.handlers.on_export_results
#                 ).props('flat')
                
#                 # Calculate button
#                 self._calc_button = ui.button(
#                     'Calculate',
#                     icon='play_arrow',
#                     on_click=self.handlers.on_calculate
#                 ).props('color=primary')
                
#                 if not self.state.can_calculate:
#                     self._calc_button.disable()
                
#                 # More menu
#                 with ui.button(icon='more_vert').props('flat round dense'):
#                     with ui.menu():
#                         ui.menu_item('Duplicate Session', on_click=self._duplicate_session)
#                         ui.separator()
#                         ui.menu_item('Delete Session...', on_click=self._show_delete_dialog)
    
#     def _build_save_indicator(self):
#         """Build inline save status indicator."""
#         status = self.state.save_status
        
#         if status == 'saving':
#             ui.spinner(size='xs').classes('text-blue-500 ml-2')
#         elif status == 'saved':
#             ui.icon('check_circle', size='xs').classes('text-green-500 ml-2')
#         elif status == 'error':
#             ui.icon('error', size='xs').classes('text-red-500 ml-2 cursor-pointer').on(
#                 'click', self.handlers.retry_save
#             ).tooltip(f'Save failed. Click to retry.')
#         elif self.state.is_dirty:
#             ui.label('•').classes('text-orange-400 text-lg ml-1').tooltip('Unsaved changes')
    
#     def _show_rename_dialog(self):
#         """Show dialog to rename session."""
#         with ui.dialog() as dialog, ui.card().classes('w-80'):
#             ui.label('Rename Session').classes('text-lg font-bold')
            
#             name_input = ui.input(
#                 label='Session Name',
#                 value=self.state.session_name
#             ).classes('w-full')
            
#             with ui.row().classes('w-full justify-end gap-2 mt-4'):
#                 ui.button('Cancel', on_click=dialog.close).props('flat')
                
#                 async def save():
#                     if name_input.value:
#                         await self.handlers.on_rename_session(name_input.value)
#                         dialog.close()
#                         self.refresh()
                
#                 ui.button('Save', on_click=save).props('color=primary')
        
#         dialog.open()
    
#     def _show_delete_dialog(self):
#         """Show dialog to delete session."""
#         with ui.dialog() as dialog, ui.card().classes('w-80'):
#             ui.label('Delete Session?').classes('text-lg font-bold text-red-600')
#             ui.label(
#                 f'Are you sure you want to delete "{self.state.session_name}"? This cannot be undone.'
#             ).classes('text-gray-600')
            
#             with ui.row().classes('w-full justify-end gap-2 mt-4'):
#                 ui.button('Cancel', on_click=dialog.close).props('flat')
                
#                 async def confirm():
#                     await self.handlers.on_delete_session()
#                     dialog.close()
#                     ui.navigate.to('/fatigue')
                
#                 ui.button('Delete', on_click=confirm).props('color=negative')
        
#         dialog.open()
    
#     def _duplicate_session(self):
#         """Duplicate current session."""
#         if hasattr(self.handlers, 'on_duplicate_session'):
#             self.handlers.on_duplicate_session()
#         else:
#             ui.notify('Duplicate not implemented yet', type='warning')
    
#     def refresh(self):
#         """Refresh toolbar state."""
#         self._rebuild()
    
#     def update_status(self):
#         """Update status badge."""
#         if self._status_badge:
#             self._status_badge.text = self.state.status_text
#             self._status_badge._props['color'] = self.state.status_color
#             self._status_badge.update()


# app/screens/fatigue/single/components/toolbar.py
"""Toolbar for fatigue single mode."""

from typing import TYPE_CHECKING, Optional
from nicegui import ui

if TYPE_CHECKING:
    from ..state import FatigueSingleState
    from ..handlers import FatigueSingleHandlers


class FatigueToolbar:
    """Toolbar with navigation, status, and actions - matches batch design."""
    
    def __init__(self, state: 'FatigueSingleState', handlers: 'FatigueSingleHandlers'):
        self.state = state
        self.handlers = handlers
        self._container = None
        self._calc_button: Optional[ui.button] = None
        self._session_label = None
        self._status_container = None
        self._calc_container = None
        self._save_indicator_container = None
        self._build()
    
    def _build(self):
        """Build the toolbar container."""
        self._container = ui.row().classes(
            'w-full items-center justify-between bg-white rounded-lg border mb-4'
        ).style('padding: 12px 16px;')
        self._build_content()
    
    def _build_content(self):
        """Build toolbar content."""
        with self._container:
            # ===============================================================
            # LEFT - Navigation and title
            # ===============================================================
            with ui.row().classes('items-center gap-3'):
                # Back button
                ui.button(
                    icon='arrow_back',
                    on_click=lambda: ui.navigate.to('/fatigue'),
                    color='primary'
                ).props('flat round dense').tooltip('Back to Sessions')
                
                # Return to Batch button (only if session belongs to a batch)
                if self.state.session and self.state.session.batch_id:
                    ui.button(
                        'Batch',
                        icon='view_list',
                        on_click=lambda: ui.navigate.to(f'/fatigue/batch/{self.state.session.batch_id}')
                    ).props('flat dense color=primary').tooltip('Return to Batch')
                    
                    # Visual separator
                    ui.element('div').classes('w-px h-6 bg-gray-300')
                    
                # Title with icon
                with ui.row().classes('items-center gap-2'):
                    ui.icon('analytics', size='sm').classes('text-orange-600')
                    ui.label('Fatigue Analysis').classes('text-lg font-bold text-gray-800')
                
                # Separator
                ui.label('•').classes('text-gray-300')
                
                # Session name with edit button
                self._session_label = ui.label(self.state.session_name).classes('text-sm text-gray-500')
                ui.button(
                    icon='edit',
                    on_click=self._show_rename_dialog
                ).props('flat round dense size=xs').tooltip('Rename Session')
                
                # Save status indicator container
                self._save_indicator_container = ui.row().classes('items-center')
                with self._save_indicator_container:
                    self._build_save_indicator()

            # ===============================================================
            # RIGHT - Status and actions
            # ===============================================================
            with ui.row().classes('items-center gap-2'):
                # Status badge container
                self._status_container = ui.row().classes('items-center')
                with self._status_container:
                    self._build_status_badge()
                
                # New Session button
                ui.button(
                    'New',
                    icon='add',
                    on_click=lambda: ui.navigate.to('/fatigue')
                ).props('flat')
                
                # Export button
                ui.button(
                    'Export',
                    icon='download',
                    on_click=self.handlers.on_export_results
                ).props('flat')
                
                # Calculate button container
                self._calc_container = ui.row().classes('items-center')
                with self._calc_container:
                    self._build_calc_button()
                
                # More menu
                with ui.button(icon='more_vert').props('flat round dense'):
                    with ui.menu():
                        ui.menu_item('Duplicate Session', on_click=self._duplicate_session)
                        ui.separator()
                        ui.menu_item('Delete Session...', on_click=self._show_delete_dialog)

    def _build_status_badge(self):
        """Build status badge."""
        status = self.state.status_text or 'Pending'
        color = self.state.status_color or 'grey'
        
        # Map Quasar colors AND standard colors to Tailwind classes
        color_map = {
            # Quasar colors
            'positive': ('bg-green-50', 'text-green-700', 'border-green-200'),
            'negative': ('bg-red-50', 'text-red-700', 'border-red-200'),
            'warning': ('bg-orange-50', 'text-orange-700', 'border-orange-200'),
            'info': ('bg-blue-50', 'text-blue-700', 'border-blue-200'),
            'primary': ('bg-blue-50', 'text-blue-700', 'border-blue-200'),
            # Standard colors
            'green': ('bg-green-50', 'text-green-700', 'border-green-200'),
            'orange': ('bg-orange-50', 'text-orange-700', 'border-orange-200'),
            'red': ('bg-red-50', 'text-red-700', 'border-red-200'),
            'blue': ('bg-blue-50', 'text-blue-700', 'border-blue-200'),
            'grey': ('bg-gray-50', 'text-gray-600', 'border-gray-200'),
            'gray': ('bg-gray-50', 'text-gray-600', 'border-gray-200'),
        }
        bg, text, border = color_map.get(color, color_map['grey'])
        
        # Determine icon based on status text
        status_lower = status.lower()
        
        with ui.row().classes(f'items-center gap-1.5 px-3 py-1 rounded-full border {bg} {text} {border}'):
            if status_lower == 'complete':
                ui.icon('check_circle', size='xs')
            elif status_lower == 'running' or status_lower == 'calculating':
                ui.spinner(size='xs')
            elif status_lower == 'failed' or status_lower == 'error':
                ui.icon('error', size='xs')
            elif status_lower == 'needs recalc' or 'recalc' in status_lower:
                ui.icon('refresh', size='xs')
            else:  # Pending
                ui.icon('schedule', size='xs')
            
            ui.label(status).classes('text-sm font-medium')

    def _build_calc_button(self):
        """Build calculate button."""
        self._calc_button = ui.button(
            'Calculate',
            icon='play_arrow',
            on_click=self.handlers.on_calculate
        ).props('color=primary')
        
        if not self.state.can_calculate:
            self._calc_button.disable()

    def _build_save_indicator(self):
        """Build inline save status indicator."""
        status = self.state.save_status
        
        if status == 'saving':
            ui.spinner(size='xs').classes('text-blue-500 ml-2')
        elif status == 'saved':
            ui.icon('check_circle', size='xs').classes('text-green-500 ml-2')
        elif status == 'error':
            ui.icon('error', size='xs').classes('text-red-500 ml-2 cursor-pointer').on(
                'click', self.handlers.retry_save
            ).tooltip('Save failed. Click to retry.')
        elif self.state.is_dirty:
            ui.label('•').classes('text-orange-400 text-lg ml-1').tooltip('Unsaved changes')
    
    def _show_rename_dialog(self):
        """Show dialog to rename session."""
        with ui.dialog() as dialog, ui.card().classes('w-80'):
            ui.label('Rename Session').classes('text-lg font-bold')
            
            name_input = ui.input(
                label='Session Name',
                value=self.state.session_name
            ).classes('w-full')
            
            with ui.row().classes('w-full justify-end gap-2 mt-4'):
                ui.button('Cancel', on_click=dialog.close).props('flat')
                
                async def save():
                    if name_input.value:
                        await self.handlers.on_rename_session(name_input.value)
                        dialog.close()
                        self.refresh()
                
                ui.button('Save', on_click=save).props('color=primary')
        
        dialog.open()
    
    def _show_delete_dialog(self):
        """Show dialog to delete session."""
        with ui.dialog() as dialog, ui.card().classes('w-80'):
            ui.label('Delete Session?').classes('text-lg font-bold text-red-600')
            ui.label(
                f'Are you sure you want to delete "{self.state.session_name}"? This cannot be undone.'
            ).classes('text-gray-600')
            
            with ui.row().classes('w-full justify-end gap-2 mt-4'):
                ui.button('Cancel', on_click=dialog.close).props('flat')
                
                async def confirm():
                    await self.handlers.on_delete_session()
                    dialog.close()
                    ui.navigate.to('/fatigue')
                
                ui.button('Delete', on_click=confirm).props('color=negative')
        
        dialog.open()
    
    def _duplicate_session(self):
        """Duplicate current session."""
        if hasattr(self.handlers, 'on_duplicate_session'):
            self.handlers.on_duplicate_session()
        else:
            ui.notify('Duplicate not implemented yet', type='warning')
    
    def refresh(self):
        """Refresh toolbar - only update dynamic parts."""
        # Update session name
        if self._session_label:
            self._session_label.text = self.state.session_name
        
        # Update status badge
        if self._status_container:
            self._status_container.clear()
            with self._status_container:
                self._build_status_badge()
        
        # Update calc button
        if self._calc_container:
            self._calc_container.clear()
            with self._calc_container:
                self._build_calc_button()
        
        # Update save indicator
        if self._save_indicator_container:
            self._save_indicator_container.clear()
            with self._save_indicator_container:
                self._build_save_indicator()
    
    def update_status(self):
        """Update just the status badge."""
        if self._status_container:
            self._status_container.clear()
            with self._status_container:
                self._build_status_badge()