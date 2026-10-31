"""
Corrosion Session Manager - Main Screen with Async Loading.

This is the entry point for the corrosion session manager.
Uses skeleton loading for instant page render, then loads data asynchronously.
"""

import logging
from typing import TYPE_CHECKING, Literal
from nicegui import ui

from .styles import STYLES
from .state import create_initial_state, load_data_async, switch_tab
from .components import (
    build_toolbar,
    build_left_panel,
    render_left_panel_loading,
    build_list_panel,
    render_list_loading,
    update_preview,
    render_preview_loading,
    create_new_dialog,
    confirm_delete_dialog,
    open_import_dialog,
    export_session,
    export_batch,
)

if TYPE_CHECKING:
    from app.app_context import AppContext

logger = logging.getLogger(__name__)


def corrosion_session_manager(ctx: 'AppContext', initial_tab: Literal['sessions', 'batches'] = 'sessions'):
    """
    Build the corrosion session manager screen.
    
    Uses async loading pattern:
    1. Render page immediately with skeleton placeholders
    2. Load data in background
    3. Update UI when data is ready
    """
    
    # Initialize state
    state = create_initial_state(initial_tab)
    
    # Add CSS
    ui.add_head_html(STYLES)
    
    # =======================================================================
    # MAIN LAYOUT
    # =======================================================================
    with ui.column().classes('w-full h-screen bg-white mx-auto').style(
        'max-width: 2200px; '
        'padding-left: max(80px, calc(250px - 7vw)); '
        'padding-right: max(80px, calc(250px - 7vw));'
    ):
        
        # ===================================================================
        # TOOLBAR
        # ===================================================================
        with ui.element('div').classes('w-full pt-4 mb-4'):
            build_toolbar(
                ctx, state,
                on_import=lambda: _handle_import(ctx, state),
                on_create=lambda t: _handle_create(ctx, state, t),
            )
        
        # ===================================================================
        # MAIN CONTENT - 3 columns
        # ===================================================================
        with ui.row().classes('w-full flex-grow overflow-hidden gap-0'):
            
            # ===============================================================
            # LEFT PANEL - Stats & Recent Activity
            # ===============================================================
            with ui.column().classes('h-full border-r panel-container left-panel'):
                state['left_panel'] = ui.column().classes('w-full pb-3 gap-3')
            
            # ===============================================================
            # CENTER - List
            # ===============================================================
            with ui.column().classes('flex-grow h-full overflow-hidden').style('min-width: 0; flex: 1 1 0%;'):
                _build_list_panel_wrapper(ctx, state)
            
            # ===============================================================
            # RIGHT PANEL - Preview
            # ===============================================================
            with ui.column().classes('h-full border-l panel-container right-panel'):
                state['preview_container'] = ui.column().classes('w-full h-full gap-3 py-3')
    
    # =======================================================================
    # INITIAL LOADING STATE
    # =======================================================================
    render_left_panel_loading(state['left_panel'])
    render_preview_loading(state['preview_container'])
    
    # =======================================================================
    # ASYNC DATA LOADING
    # =======================================================================
    # async def load_and_render():
    #     """Load data asynchronously then update UI."""
    #     await load_data_async(ctx, state)
    #     _refresh_all(ctx, state)

    async def load_and_render():
        """Load data asynchronously then update UI."""
        await load_data_async(ctx, state)
        
        # Wire left panel refresh callback so load-more can update stats
        state['_refresh_left_panel'] = lambda: build_left_panel(
            ctx, state,
            on_select=lambda item, item_type: _handle_select(ctx, state, item, item_type),
            on_import=lambda: _handle_import(ctx, state),
        )
        
        _refresh_all(ctx, state)
    
    # Trigger async load after page renders
    ui.timer(0.05, load_and_render, once=True)


def _build_list_panel_wrapper(ctx: 'AppContext', state: dict):
    """Build list panel with proper callbacks."""
    from .components.list_panel import build_list_panel
    
    build_list_panel(
        ctx, state,
        on_tab_switch=lambda tab: _handle_tab_switch(ctx, state, tab),
        on_select=lambda item, item_type: _handle_select(ctx, state, item, item_type),
        on_create=lambda item_type: _handle_create(ctx, state, item_type),
    )


def _refresh_all(ctx: 'AppContext', state: dict):
    """Refresh all panels."""
    build_left_panel(
        ctx, state,
        on_select=lambda item, item_type: _handle_select(ctx, state, item, item_type),
        on_import=lambda: _handle_import(ctx, state),
    )
    
    _refresh_list(ctx, state)
    
    update_preview(
        ctx, state,
        on_delete=lambda item, item_type: _handle_delete(ctx, state, item, item_type),
        on_export=lambda item, item_type: _handle_export(ctx, state, item, item_type),
    )


def _refresh_list(ctx: 'AppContext', state: dict):
    """Refresh just the list panel."""
    from .components.list_panel import refresh_list
    
    refresh_list(
        ctx, state,
        on_select=lambda item, item_type: _handle_select(ctx, state, item, item_type),
        on_create=lambda item_type: _handle_create(ctx, state, item_type),
    )


def _handle_tab_switch(ctx: 'AppContext', state: dict, tab: str):
    """Handle tab switch between sessions and batches."""
    switch_tab(state, tab)
    
    # Update tab button styles
    if state.get('tab_sessions'):
        if tab == 'sessions':
            state['tab_sessions'].classes(add='active')
        else:
            state['tab_sessions'].classes(remove='active')
    
    if state.get('tab_batches'):
        if tab == 'batches':
            state['tab_batches'].classes(add='active')
        else:
            state['tab_batches'].classes(remove='active')
    
    # Clear search input
    if state.get('search_input'):
        state['search_input'].value = ''
    
    # Update toolbar buttons
    from .components.toolbar import update_action_buttons
    update_action_buttons(
        state,
        on_import=lambda: _handle_import(ctx, state),
        on_create=lambda t: _handle_create(ctx, state, t),
    )
    
    # Refresh all panels
    _refresh_all(ctx, state)


def _handle_select(ctx: 'AppContext', state: dict, item: dict, item_type: str):
    """Handle item selection."""
    state['selected_item'] = item
    state['selected_type'] = item_type
    
    update_preview(
        ctx, state,
        on_delete=lambda i, t: _handle_delete(ctx, state, i, t),
        on_export=lambda i, t: _handle_export(ctx, state, i, t),
    )
    
    _refresh_list(ctx, state)


def _handle_create(ctx: 'AppContext', state: dict, item_type: str):
    """Handle create new session/batch."""
    create_new_dialog(
        ctx, state, item_type,
        on_refresh=lambda: _refresh_all(ctx, state),
    )


def _handle_delete(ctx: 'AppContext', state: dict, item: dict, item_type: str):
    """Handle delete session/batch."""
    if item_type == 'batch_item':
        from .components.dialogs import confirm_delete_batch_item_dialog
        batch_id = item.get('_batch_id')
        confirm_delete_batch_item_dialog(
            ctx, state, item, batch_id,
            on_refresh=lambda: _refresh_all(ctx, state),
        )
    else:
        confirm_delete_dialog(
            ctx, state, item, item_type,
            on_refresh=lambda: _refresh_all(ctx, state),
        )


def _handle_export(ctx: 'AppContext', state: dict, item: dict, item_type: str):
    """Handle export session/batch/item."""
    if item_type == 'session':
        export_session(ctx, item)
    elif item_type == 'batch':
        export_batch(ctx, item)
    elif item_type == 'batch_item':
        from .components.dialogs import export_batch_item
        batch_id = item.get('_batch_id')
        item_id = item.get('id')
        export_batch_item(ctx, batch_id, item_id)


def _handle_import(ctx: 'AppContext', state: dict):
    """Handle import package."""
    open_import_dialog(
        ctx, state,
        on_refresh=lambda: _refresh_all(ctx, state),
    )