"""
Toolbar component for the corrosion session manager.
"""

from typing import TYPE_CHECKING, Dict, Any, Callable
from nicegui import ui

if TYPE_CHECKING:
    from app.app_context import AppContext


def build_toolbar(
    ctx: 'AppContext',
    state: Dict[str, Any],
    on_import: Callable,
    on_create: Callable,
) -> None:
    """Build the toolbar with navigation and action buttons."""
    with ui.row().classes(
        'w-full items-center justify-between bg-white rounded-lg border'
    ).style('padding: 12px 16px;'):
        
        # LEFT - Navigation and title
        with ui.row().classes('items-center gap-3'):
            ui.button(icon='arrow_back', on_click=lambda: ui.navigate.to('/')) \
                .props('flat round dense').classes('text-gray-600')
            
            with ui.row().classes('items-center gap-2'):
                ui.icon('grid_on', size='sm').classes('text-indigo-600')
                ui.label('Corrosion Analysis').classes('text-lg font-bold text-gray-800')
        
        # RIGHT - Action buttons container
        state['create_btn_container'] = ui.row().classes('items-center gap-2')
        _render_action_buttons(state, on_import, on_create)


def _render_action_buttons(
    state: Dict[str, Any],
    on_import: Callable,
    on_create: Callable,
) -> None:
    """Render action buttons based on active tab."""
    container = state.get('create_btn_container')
    if not container:
        return
    
    container.clear()
    
    with container:
        # Import button
        ui.button('Import', icon='upload_file', on_click=on_import).props('outline')
        
        # Create button (context-aware)
        if state['active_tab'] == 'sessions':
            ui.button('New Session', icon='add', on_click=lambda: on_create('session')) \
                .props('unelevated color=primary')
        else:
            ui.button('New Batch', icon='library_add', on_click=lambda: on_create('batch')) \
                .props('unelevated color=primary')


def update_action_buttons(
    state: Dict[str, Any],
    on_import: Callable,
    on_create: Callable,
) -> None:
    """Update action buttons when tab changes."""
    _render_action_buttons(state, on_import, on_create)