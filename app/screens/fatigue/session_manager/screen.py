# app/screens/fatigue/session_manager/screen.py
"""
Fatigue Session Manager - Tabs to switch between Sessions and Batches.
"""

import logging
from typing import TYPE_CHECKING, Optional, List, Dict, Any, Literal
from nicegui import ui
from datetime import datetime

if TYPE_CHECKING:
    from app.app_context import AppContext

logger = logging.getLogger(__name__)


def fatigue_session_manager(ctx: 'AppContext', initial_tab: Literal['sessions', 'batches'] = 'sessions'):
    """Build the session manager screen."""
    
    # State
    state = {
        'sessions': [],
        'batches': [],
        'batch_sessions': {},  # batch_id -> list of sessions
        'expanded_batches': set(),  # set of expanded batch IDs
        'active_tab': initial_tab,
        'sort_by': 'updated_at',
        'sort_order': 'desc',
        'search_query': '',
        'selected_item': None,
        'selected_type': None,  # 'session' or 'batch'
    }
    
    # Load data
    try:
        state['sessions'] = ctx.fatigue_service.list_sessions_with_status() or []
        state['batches'] = ctx.fatigue_service.list_batches_with_status() or []
    except Exception as e:
        logger.error(f"Error loading data: {e}")
    
    # =======================================================================
    # CSS
    # =======================================================================
    ui.add_head_html('''
    <style>
    .panel-container {
        overflow-y: auto !important;
        overflow-x: hidden !important;
        scrollbar-width: none;
        -ms-overflow-style: none;
    }
    .panel-container::-webkit-scrollbar {
        display: none;
    }
                     
    /* Left panel - responsive */
    .left-panel {
        width: 280px;
        min-width: 220px;
        flex-shrink: 0;
        padding-right: 16px;
    }

    /* Right panel - responsive */
    .right-panel {
        width: 320px;
        min-width: 260px;
        flex-shrink: 0;
        padding-left: 16px;
    }

    /* Main container - responsive */
    .main-container {
        max-width: 2200px;
        padding-left: 80px;
        padding-right: 80px;
    }

    /* For 1920px and below */
    @media (max-width: 1920px) {
        .left-panel {
            width: 240px;
            min-width: 200px;
        }
        .right-panel {
            width: 280px;
            min-width: 220px;
        }
        .main-container {
            padding-left: 40px;
            padding-right: 40px;
        }
    }

    /* For 1600px and below */
    @media (max-width: 1600px) {
        .left-panel {
            width: 250px;
            min-width: 250px;
        }
        .right-panel {
            width: 250px;
            min-width: 250px;
        }
        .main-container {
            padding-left: 24px;
            padding-right: 24px;
        }
    }

    /* For 1366px and below */
    @media (max-width: 1366px) {
        .left-panel {
            width: 180px;
            min-width: 160px;
        }
        .right-panel {
            width: 220px;
            min-width: 180px;
        }
        .main-container {
            padding-left: 16px;
            padding-right: 16px;
        }
    }
    .session-row {
        transition: all 0.15s ease;
    }
    .session-row:hover {
        background-color: #f8fafc;
    }
    .session-row.selected {
        background-color: #eff6ff !important;
        border-color: #3b82f6 !important;
    }
    .tab-btn {
        transition: all 0.2s ease;
    }
    .tab-btn.active {
        background-color: white !important;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }
    .sub-session-row {
        transition: all 0.15s ease;
        border-left: 2px solid #e5e7eb;
        border-radius: 0 !important;
    }
    .sub-session-row:hover {
        background-color: #f8fafc;
    }
    .sub-session-row.selected {
        background-color: #eff6ff !important;
        border-left-color: #3b82f6 !important;
    }
    .expand-btn {
        transition: transform 0.2s ease;
    }
    .expand-btn.expanded {
        transform: rotate(90deg);
    }
    </style>
    ''')
    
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
            _build_toolbar(ctx, state)
        
        # ===================================================================
        # MAIN CONTENT - 3 columns
        # ===================================================================
        with ui.row().classes('w-full flex-grow overflow-hidden gap-0'):
            
            # ===============================================================
            # LEFT PANEL - Stats & Recent Activity
            # ===============================================================
            with ui.column().classes('h-full border-r panel-container left-panel'):
                state['left_panel'] = ui.column().classes('w-full pb-3 gap-3')
                _build_left_panel(ctx, state)
            
            # ===============================================================
            # CENTER - List
            # ===============================================================
            with ui.column().classes('flex-grow h-full overflow-hidden').style('min-width: 0;'):
                _build_list_panel(ctx, state)
            
            # ===============================================================
            # RIGHT PANEL - Preview
            # ===============================================================
            with ui.column().classes('h-full border-l panel-container right-panel'):
                state['preview_container'] = ui.column().classes('w-full h-full gap-3 py-3')
                _update_preview(ctx, state)


def _build_toolbar(ctx: 'AppContext', state: dict):
    """Build toolbar with context-aware create button."""
    with ui.row().classes(
        'w-full items-center justify-between bg-white rounded-lg border'
    ).style('padding: 12px 16px;'):
        
        # LEFT - Navigation and title
        with ui.row().classes('items-center gap-3'):
            ui.button(icon='arrow_back', on_click=lambda: ui.navigate.to('/')) \
                .props('flat round dense').classes('text-gray-600')
            
            with ui.row().classes('items-center gap-2'):
                ui.icon('engineering', size='sm').classes('text-orange-600')
                ui.label('Fatigue Analysis').classes('text-lg font-bold text-gray-800')
        
        # RIGHT - Context-aware create button
        state['create_btn_container'] = ui.row().classes('items-center gap-2')
        _update_create_button(ctx, state)


def _update_create_button(ctx: 'AppContext', state: dict):
    """Update create button based on active tab."""
    container = state.get('create_btn_container')
    if not container:
        return
    
    container.clear()
    
    with container:
        if state['active_tab'] == 'sessions':
            ui.button('New Session', icon='add', on_click=lambda: _create_new(ctx, state, 'session')) \
                .props('unelevated color=primary')
        else:
            ui.button('New Batch', icon='library_add', on_click=lambda: _create_new(ctx, state, 'batch')) \
                .props('unelevated color=primary')


def _build_left_panel(ctx: 'AppContext', state: dict):
    """Build left stats panel."""
    container = state.get('left_panel')
    if not container:
        return
    
    container.clear()
    
    is_sessions = state['active_tab'] == 'sessions'
    items = state['sessions'] if is_sessions else state['batches']
    
    with container:
        # ===============================================================
        # STATS SUMMARY
        # ===============================================================
        with ui.card().classes('w-full').props('flat bordered'):
            with ui.column().classes('w-full p-3 gap-2'):
                ui.label('Overview').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
                
                with ui.row().classes('w-full justify-between items-center'):
                    ui.label('Total').classes('text-sm text-gray-600')
                    ui.label(str(len(items))).classes('text-sm font-semibold text-gray-800')
                
                ui.separator().classes('my-1')
                
                if is_sessions:
                    complete = sum(1 for s in items if _get_status(s) == 'complete')
                    stale = sum(1 for s in items if _get_status(s) == 'stale')
                    pending = len(items) - complete - stale
                    
                    with ui.row().classes('w-full justify-between items-center'):
                        with ui.row().classes('items-center gap-1'):
                            ui.element('div').classes('w-2 h-2 rounded-full bg-green-500')
                            ui.label('Complete').classes('text-xs text-gray-500')
                        ui.label(str(complete)).classes('text-xs font-medium text-gray-700')
                    
                    with ui.row().classes('w-full justify-between items-center'):
                        with ui.row().classes('items-center gap-1'):
                            ui.element('div').classes('w-2 h-2 rounded-full bg-amber-500')
                            ui.label('Stale').classes('text-xs text-gray-500')
                        ui.label(str(stale)).classes('text-xs font-medium text-gray-700')
                    
                    with ui.row().classes('w-full justify-between items-center'):
                        with ui.row().classes('items-center gap-1'):
                            ui.element('div').classes('w-2 h-2 rounded-full bg-gray-300')
                            ui.label('Pending').classes('text-xs text-gray-500')
                        ui.label(str(pending)).classes('text-xs font-medium text-gray-700')
                else:
                    complete = sum(1 for b in items if _get_batch_status(b) == 'complete')
                    in_progress = sum(1 for b in items if _get_batch_status(b) == 'in_progress')
                    pending = len(items) - complete - in_progress
                    
                    total_sessions = sum(_get_field(b, 'total_items') or 0 for b in items)
                    completed_sessions = sum(_get_field(b, 'completed_items') or 0 for b in items)
                    
                    with ui.row().classes('w-full justify-between items-center'):
                        with ui.row().classes('items-center gap-1'):
                            ui.element('div').classes('w-2 h-2 rounded-full bg-green-500')
                            ui.label('Complete').classes('text-xs text-gray-500')
                        ui.label(str(complete)).classes('text-xs font-medium text-gray-700')
                    
                    with ui.row().classes('w-full justify-between items-center'):
                        with ui.row().classes('items-center gap-1'):
                            ui.element('div').classes('w-2 h-2 rounded-full bg-amber-500')
                            ui.label('In Progress').classes('text-xs text-gray-500')
                        ui.label(str(in_progress)).classes('text-xs font-medium text-gray-700')
                    
                    with ui.row().classes('w-full justify-between items-center'):
                        with ui.row().classes('items-center gap-1'):
                            ui.element('div').classes('w-2 h-2 rounded-full bg-gray-300')
                            ui.label('Pending').classes('text-xs text-gray-500')
                        ui.label(str(pending)).classes('text-xs font-medium text-gray-700')
                    
                    ui.separator().classes('my-1')
                    
                    with ui.row().classes('w-full justify-between items-center'):
                        ui.label('Total Sessions').classes('text-xs text-gray-500')
                        ui.label(f'{completed_sessions}/{total_sessions}').classes('text-xs font-medium text-gray-700')
        
        ui.separator()
        
        # ===============================================================
        # RECENT ACTIVITY
        # ===============================================================
        with ui.card().classes('w-full').props('flat bordered'):
            with ui.column().classes('w-full p-3 gap-2'):
                ui.label('Recent Activity').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
                
                recent = sorted(items, key=lambda x: _get_date(x, 'updated_at') or '', reverse=True)[:5]
                
                if not recent:
                    ui.label(f'No recent {"sessions" if is_sessions else "batches"}').classes('text-xs text-gray-400 italic py-2')
                else:
                    with ui.column().classes('w-full gap-1'):
                        for item in recent:
                            _build_recent_item(ctx, state, item)
        
        ui.separator()
        
        # ===============================================================
        # QUICK ACTIONS
        # ===============================================================
        with ui.expansion('Quick Actions', icon='bolt', value=False).classes('w-full'):
            with ui.column().classes('w-full gap-2 p-2'):
                if is_sessions:
                    ui.button('Export Results', icon='download',
                             on_click=lambda: ui.notify('Export not implemented', type='info')) \
                        .props('flat dense').classes('w-full justify-start text-gray-600')
                else:
                    ui.button('Import from Excel', icon='upload_file', 
                             on_click=lambda: ui.notify('Import not implemented', type='info')) \
                        .props('flat dense').classes('w-full justify-start text-gray-600')
                    
                    ui.button('Run All Pending', icon='play_arrow',
                             on_click=lambda: ui.notify('Run all not implemented', type='info')) \
                        .props('flat dense').classes('w-full justify-start text-gray-600')


def _build_recent_item(ctx: 'AppContext', state: dict, item):
    """Build a single recent activity item."""
    name = _get_field(item, 'name') or 'Unnamed'
    date = _format_relative_date(_get_date(item, 'updated_at'))
    is_batch = state['active_tab'] == 'batches'
    
    with ui.row().classes(
        'w-full items-center gap-2 p-2 rounded cursor-pointer hover:bg-gray-50'
    ).on('click', lambda i=item: _select_item(ctx, state, i, 'batch' if is_batch else 'session')):
        with ui.element('div').classes(
            f'w-6 h-6 rounded flex items-center justify-center flex-shrink-0 '
            f'{"bg-blue-50" if is_batch else "bg-orange-50"}'
        ):
            ui.icon(
                'view_list' if is_batch else 'analytics',
                size='xs'
            ).classes(f'{"text-blue-600" if is_batch else "text-orange-600"}')
        
        ui.label(name).classes('text-xs text-gray-700 truncate flex-grow min-w-0')
        ui.label(date).classes('text-[10px] text-gray-400 flex-shrink-0')


def _build_list_panel(ctx: 'AppContext', state: dict):
    """Build center list panel with tabs."""
    with ui.column().classes('w-full h-full gap-0 px-4'):
        
        # ===============================================================
        # HEADER ROW - Tabs + Sort + Search
        # ===============================================================
        with ui.row().classes('w-full items-center justify-between py-3 border-b gap-4'):
            with ui.row().classes('items-center gap-3'):
                with ui.row().classes('items-center p-1 bg-gray-100 rounded-lg gap-1'):
                    state['tab_sessions'] = ui.button(
                        'Sessions',
                        icon='analytics',
                        on_click=lambda: _switch_tab(ctx, state, 'sessions')
                    ).props('flat dense').classes(
                        f'px-4 py-1.5 rounded-md tab-btn {"active" if state["active_tab"] == "sessions" else ""}'
                    )
                    
                    state['tab_batches'] = ui.button(
                        'Batches',
                        icon='view_list',
                        on_click=lambda: _switch_tab(ctx, state, 'batches')
                    ).props('flat dense').classes(
                        f'px-4 py-1.5 rounded-md tab-btn {"active" if state["active_tab"] == "batches" else ""}'
                    )
                
                state['count_badge'] = ui.label('').classes(
                    'text-xs text-gray-400 bg-gray-100 px-2 py-0.5 rounded-full'
                )
            
            with ui.row().classes('items-center gap-3'):
                ui.select(
                    options={
                        'updated_at': 'Modified',
                        'created_at': 'Created',
                        'name': 'Name',
                    },
                    value=state['sort_by'],
                    on_change=lambda e: _set_sort(ctx, state, e.value)
                ).classes('w-28').props('outlined dense borderless')
                
                ui.element('div').classes('w-px h-6 bg-gray-200')
                
                state['search_input'] = ui.input(placeholder='Search...') \
                    .classes('w-40').props('outlined dense clearable') \
                    .on('update:model-value', lambda e: _on_search_input(ctx, state, e.args))
        
        # ===============================================================
        # LIST CONTAINER
        # ===============================================================
        with ui.scroll_area().classes('w-full flex-grow'):
            state['list_container'] = ui.column().classes('w-full gap-3 py-2')
            _refresh_list(ctx, state)


def _switch_tab(ctx: 'AppContext', state: dict, tab: str):
    """Switch between sessions and batches."""
    state['active_tab'] = tab
    state['selected_item'] = None
    state['selected_type'] = None
    state['search_query'] = ''
    state['expanded_batches'] = set()
    
    if state.get('search_input'):
        state['search_input'].value = ''
    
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
    
    _update_create_button(ctx, state)
    _build_left_panel(ctx, state)
    _refresh_list(ctx, state)
    _update_preview(ctx, state)


def _refresh_list(ctx: 'AppContext', state: dict):
    """Refresh the list based on active tab."""
    container = state.get('list_container')
    if not container:
        return
    
    container.clear()
    
    is_sessions = state['active_tab'] == 'sessions'
    items = state['sessions'] if is_sessions else state['batches']
    
    # Filter by search
    query = state.get('search_query', '').lower()
    if query:
        items = [i for i in items if query in (_get_field(i, 'name') or '').lower()]
    
    # Sort
    sort_by = state.get('sort_by', 'updated_at')
    reverse = state.get('sort_order', 'desc') == 'desc'
    if sort_by == 'name':
        items = sorted(items, key=lambda x: (_get_field(x, 'name') or '').lower(), reverse=reverse)
    else:
        items = sorted(items, key=lambda x: _get_date(x, sort_by) or '', reverse=reverse)
    
    tab_label = 'sessions' if is_sessions else 'batches'
    if state.get('count_badge'):
        state['count_badge'].text = f'{len(items)} {tab_label}'
    
    with container:
        if not items:
            _build_empty_state(ctx, state)
        else:
            for item in items:
                if is_sessions:
                    _build_session_row(ctx, state, item)
                else:
                    _build_batch_row(ctx, state, item)


def _build_empty_state(ctx: 'AppContext', state: dict):
    """Build empty state."""
    is_sessions = state['active_tab'] == 'sessions'
    
    with ui.column().classes('w-full items-center py-12 gap-3'):
        ui.icon('inbox', size='xl').classes('text-gray-300')
        ui.label(f'No {"sessions" if is_sessions else "batches"} found').classes('text-gray-500')
        
        if state.get('search_query'):
            ui.button('Clear search', on_click=lambda: _clear_search(ctx, state)) \
                .props('flat dense')
        else:
            ui.button(
                f'Create {"Session" if is_sessions else "Batch"}',
                icon='add',
                on_click=lambda: _create_new(ctx, state, 'session' if is_sessions else 'batch')
            ).props('outline dense color=primary')


def _build_session_row(ctx: 'AppContext', state: dict, item, is_sub_item: bool = False):
    """Build a session row."""
    item_id = _get_field(item, 'id')
    name = _get_field(item, 'name') or 'Unnamed'
    status = _get_status(item)
    created = _get_date(item, 'created_at')
    life_years = _get_field(item, 'remaining_life_years')
    batch_id = _get_field(item, 'batch_id')
    
    # Check if selected
    selected = state.get('selected_item')
    selected_type = state.get('selected_type')
    is_selected = selected and _get_field(selected, 'id') == item_id and selected_type == 'session'
    
    # Status colors
    status_colors = {
        'complete': ('bg-green-500', 'text-green-600', 'Complete'),
        'stale': ('bg-amber-500', 'text-amber-600', 'Stale'),
        'pending': ('bg-gray-300', 'text-gray-500', None),
    }
    dot_color, text_color, status_label = status_colors.get(status, status_colors['pending'])
    
    row_class = 'sub-session-row' if is_sub_item else 'session-row'
    
    with ui.card().classes(
        f'w-full {row_class} cursor-pointer p-0 {"selected" if is_selected else ""}'
    ).props('flat bordered').on('click', lambda i=item: _select_item(ctx, state, i, 'session')):
        
        with ui.row().classes('w-full items-center px-3 py-4 gap-2'):
            # Status dot
            ui.element('div').classes(f'w-1.5 h-5 rounded-full {dot_color} flex-shrink-0')
            
            # Icon
            with ui.element('div').classes('w-6 h-6 rounded flex items-center justify-center bg-orange-50 flex-shrink-0'):
                ui.icon('analytics', size='xs').classes('text-orange-600')
            
            # Content
            with ui.column().classes('flex-grow gap-0 min-w-0'):
                ui.label(name).classes('text-sm font-medium text-gray-800 truncate leading-tight')
                
                with ui.row().classes('items-center gap-2 text-[11px] text-gray-500'):
                    if created:
                        ui.label(_format_date(created))
                    if batch_id and not is_sub_item:
                        ui.label('• In Batch').classes('text-blue-500')
            
            # Life years
            if life_years is not None:
                ui.label(f'{life_years:.0f}y').classes('text-xs font-semibold text-green-600 flex-shrink-0')
            elif status_label:
                ui.label(status_label).classes(f'text-[10px] font-medium {text_color} flex-shrink-0')
            
            # Open button
            ui.button(icon='arrow_forward', on_click=lambda i=item: _open_session(ctx, i)) \
                .props('flat round dense size=xs stop-propagation').classes('text-gray-400 hover:text-primary flex-shrink-0')


def _build_batch_row(ctx: 'AppContext', state: dict, item):
    """Build a batch row with expandable sessions."""
    item_id = _get_field(item, 'id')
    name = _get_field(item, 'name') or 'Unnamed'
    created = _get_date(item, 'created_at')
    total = _get_field(item, 'total_items') or 0
    completed = _get_field(item, 'completed_items') or 0
    
    # Check if selected
    selected = state.get('selected_item')
    selected_type = state.get('selected_type')
    is_selected = selected and _get_field(selected, 'id') == item_id and selected_type == 'batch'
    
    # Check if expanded
    is_expanded = item_id in state.get('expanded_batches', set())
    
    # Status
    status = _get_batch_status(item)
    status_colors = {
        'complete': ('bg-green-500', 'text-green-600', 'Complete'),
        'in_progress': ('bg-amber-500', 'text-amber-600', 'In Progress'),
        'pending': ('bg-gray-300', 'text-gray-500', None),
    }
    dot_color, text_color, status_label = status_colors.get(status, status_colors['pending'])
    
    # Batch row
    with ui.card().classes(
        f'w-full session-row cursor-pointer p-0 {"selected" if is_selected else ""}'
    ).props('flat bordered').on('click', lambda i=item: _select_item(ctx, state, i, 'batch')):
        
        with ui.row().classes('w-full items-center px-3 py-4 gap-2'):
            # Expand button
            if total > 0:
                expand_btn = ui.button(
                    icon='chevron_right',
                    on_click=lambda bid=item_id: _toggle_batch_expand(ctx, state, bid)
                ).props('flat round dense size=xs stop-propagation').classes(
                    f'text-gray-400 expand-btn {"expanded" if is_expanded else ""}'
                )
            else:
                ui.element('div').classes('w-6')  # Spacer
            
            # Status dot
            ui.element('div').classes(f'w-1.5 h-5 rounded-full {dot_color} flex-shrink-0')
            
            # Icon
            with ui.element('div').classes('w-6 h-6 rounded flex items-center justify-center bg-blue-50 flex-shrink-0'):
                ui.icon('view_list', size='xs').classes('text-blue-600')
            
            # Content
            with ui.column().classes('flex-grow gap-0 min-w-0'):
                ui.label(name).classes('text-sm font-medium text-gray-800 truncate leading-tight')
                
                with ui.row().classes('items-center gap-2 text-[11px] text-gray-500'):
                    if created:
                        ui.label(_format_date(created))
                    if total > 0:
                        ui.label(f'• {completed}/{total} sessions')
            
            # Progress
            if total > 0:
                pct = int((completed / total) * 100)
                ui.label(f'{pct}%').classes('text-xs font-medium text-gray-500 flex-shrink-0')
            elif status_label:
                ui.label(status_label).classes(f'text-[10px] font-medium {text_color} flex-shrink-0')
            
            # Open button
            ui.button(icon='arrow_forward', on_click=lambda i=item: _open_batch(ctx, i)) \
                .props('flat round dense size=xs stop-propagation').classes('text-gray-400 hover:text-primary flex-shrink-0')
    
    # Expanded sessions
    if is_expanded:
        _build_batch_sessions(ctx, state, item_id)


def _build_batch_sessions(ctx: 'AppContext', state: dict, batch_id: str):
    """Build session sub-items for an expanded batch."""
    # Load sessions if not cached
    if batch_id not in state.get('batch_sessions', {}):
        try:
            sessions = ctx.fatigue_service.list_sessions_with_status(batch_id=batch_id) or []
            state['batch_sessions'][batch_id] = sessions
        except Exception as e:
            logger.error(f"Error loading batch sessions: {e}")
            state['batch_sessions'][batch_id] = []
    
    sessions = state['batch_sessions'].get(batch_id, [])
    
    if not sessions:
        with ui.element('div').classes('ml-8 py-2 px-3 text-xs text-gray-400 italic'):
            ui.label('No sessions in this batch')
    else:
        with ui.column().classes('w-full gap-2 py-1 pl-10'):
            for session in sessions:
                _build_session_row(ctx, state, session, is_sub_item=True)


def _toggle_batch_expand(ctx: 'AppContext', state: dict, batch_id: str):
    """Toggle batch expansion."""
    expanded = state.get('expanded_batches', set())
    
    if batch_id in expanded:
        expanded.discard(batch_id)
    else:
        expanded.add(batch_id)
    
    state['expanded_batches'] = expanded
    _refresh_list(ctx, state)


def _update_preview(ctx: 'AppContext', state: dict):
    """Update preview panel."""
    container = state.get('preview_container')
    if not container:
        return
    
    container.clear()
    item = state.get('selected_item')
    selected_type = state.get('selected_type')
    is_sessions_tab = state['active_tab'] == 'sessions'
    
    with container:
        if not item:
            # Empty state
            with ui.card().classes('w-full').props('flat bordered'):
                with ui.column().classes('w-full items-center py-8 gap-2'):
                    ui.label('Preview').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide mb-4')
                    ui.icon('touch_app', size='md').classes('text-gray-300')
                    ui.label(f'Select a {"session" if is_sessions_tab else "batch or session"}').classes('text-sm text-gray-500')
                    ui.label('to see details').classes('text-xs text-gray-400')
        else:
            if selected_type == 'session':
                _build_session_preview(ctx, state, item)
            else:
                _build_batch_preview(ctx, state, item)


def _build_session_preview(ctx: 'AppContext', state: dict, item):
    """Build session preview."""
    name = _get_field(item, 'name') or 'Unnamed'
    status = _get_status(item)
    created = _get_date(item, 'created_at')
    updated = _get_date(item, 'updated_at')
    life_years = _get_field(item, 'remaining_life_years')
    failure_mode = _get_field(item, 'failure_mode')
    final_a = _get_field(item, 'final_a_mm')
    final_2c = _get_field(item, 'final_2c_mm')
    batch_id = _get_field(item, 'batch_id')
    
    status_config = {
        'complete': ('bg-green-100', 'text-green-700', 'Complete'),
        'stale': ('bg-amber-100', 'text-amber-700', 'Stale'),
        'pending': ('bg-gray-100', 'text-gray-600', 'Pending'),
    }
    status_bg, status_text, status_label = status_config.get(status, status_config['pending'])
    
    with ui.card().classes('w-full').props('flat bordered'):
        with ui.column().classes('w-full p-3 gap-3'):
            ui.label('Preview').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
            
            # Header
            with ui.row().classes('w-full items-start gap-3'):
                with ui.element('div').classes('w-10 h-10 rounded-lg flex items-center justify-center bg-orange-100 flex-shrink-0'):
                    ui.icon('analytics', size='sm').classes('text-orange-600')
                
                with ui.column().classes('flex-grow gap-0 min-w-0'):
                    ui.label(name).classes('font-semibold text-gray-800 truncate')
                    ui.label('Session').classes('text-xs text-gray-500')
            
            # Status
            ui.label(status_label).classes(f'text-xs font-medium px-2 py-1 rounded-full {status_bg} {status_text}')
            
            # Results
            if life_years is not None:
                ui.separator()
                
                with ui.column().classes('w-full gap-2'):
                    ui.label('Results').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
                    
                    with ui.row().classes('w-full items-baseline gap-1'):
                        ui.label(f'{life_years:.1f}').classes('text-2xl font-bold text-primary')
                        ui.label('years').classes('text-sm text-gray-500')
                    
                    if failure_mode:
                        fm = _format_failure_mode(failure_mode)
                        with ui.row().classes('w-full items-center justify-between'):
                            ui.label('Outcome').classes('text-xs text-gray-500')
                            ui.label(fm['label']).classes(f'text-xs font-medium px-2 py-0.5 rounded {fm["bg"]} {fm["text"]}')
                    
                    if final_a is not None:
                        with ui.row().classes('w-full items-center justify-between'):
                            ui.label('Final Crack').classes('text-xs text-gray-500')
                            ui.label(f'a={final_a:.2f} mm').classes('text-xs text-gray-700')
            
            # Stale warning
            if status == 'stale':
                with ui.row().classes('w-full items-center gap-2 p-2 bg-amber-50 rounded'):
                    ui.icon('warning', size='xs').classes('text-amber-600')
                    ui.label('Inputs changed').classes('text-xs text-amber-700')
            
            ui.separator()
            
            # Details
            with ui.column().classes('w-full gap-1'):
                with ui.row().classes('w-full items-center justify-between'):
                    ui.label('Created').classes('text-xs text-gray-500')
                    ui.label(_format_date(created) or '-').classes('text-xs text-gray-700')
                
                with ui.row().classes('w-full items-center justify-between'):
                    ui.label('Modified').classes('text-xs text-gray-500')
                    ui.label(_format_relative_date(updated) or '-').classes('text-xs text-gray-700')
                
                if batch_id:
                    with ui.row().classes('w-full items-center justify-between'):
                        ui.label('In Batch').classes('text-xs text-gray-500')
                        ui.label('Yes').classes('text-xs text-blue-600')
    
    # Actions
    with ui.row().classes('w-full gap-2 mt-3'):
        ui.button('Open', icon='open_in_new', on_click=lambda: _open_session(ctx, item)) \
            .props('unelevated color=primary').classes('flex-grow')
        
        ui.button(icon='delete', on_click=lambda: _confirm_delete(ctx, state, item, 'session')) \
            .props('outline color=negative')


def _build_batch_preview(ctx: 'AppContext', state: dict, item):
    """Build batch preview."""
    name = _get_field(item, 'name') or 'Unnamed'
    created = _get_date(item, 'created_at')
    updated = _get_date(item, 'updated_at')
    total = _get_field(item, 'total_items') or 0
    completed = _get_field(item, 'completed_items') or 0
    
    status = _get_batch_status(item)
    status_config = {
        'complete': ('bg-green-100', 'text-green-700', 'Complete'),
        'in_progress': ('bg-amber-100', 'text-amber-700', 'In Progress'),
        'pending': ('bg-gray-100', 'text-gray-600', 'Pending'),
    }
    status_bg, status_text, status_label = status_config.get(status, status_config['pending'])
    
    with ui.card().classes('w-full').props('flat bordered'):
        with ui.column().classes('w-full p-3 gap-3'):
            ui.label('Preview').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
            
            # Header
            with ui.row().classes('w-full items-start gap-3'):
                with ui.element('div').classes('w-10 h-10 rounded-lg flex items-center justify-center bg-blue-100 flex-shrink-0'):
                    ui.icon('view_list', size='sm').classes('text-blue-600')
                
                with ui.column().classes('flex-grow gap-0 min-w-0'):
                    ui.label(name).classes('font-semibold text-gray-800 truncate')
                    ui.label('Batch').classes('text-xs text-gray-500')
            
            # Status
            ui.label(status_label).classes(f'text-xs font-medium px-2 py-1 rounded-full {status_bg} {status_text}')
            
            ui.separator()
            
            # Progress
            with ui.column().classes('w-full gap-2'):
                ui.label('Progress').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
                
                with ui.row().classes('w-full items-baseline gap-1'):
                    ui.label(f'{completed}').classes('text-2xl font-bold text-primary')
                    ui.label(f'/ {total} sessions').classes('text-sm text-gray-500')
                
                if total > 0:
                    pct = int((completed / total) * 100)
                    with ui.column().classes('w-full gap-1'):
                        with ui.element('div').classes('w-full h-2 bg-gray-200 rounded-full overflow-hidden'):
                            ui.element('div').classes('h-full bg-primary rounded-full').style(f'width: {pct}%;')
                        ui.label(f'{pct}% complete').classes('text-xs text-gray-500')
            
            ui.separator()
            
            # Details
            with ui.column().classes('w-full gap-1'):
                with ui.row().classes('w-full items-center justify-between'):
                    ui.label('Created').classes('text-xs text-gray-500')
                    ui.label(_format_date(created) or '-').classes('text-xs text-gray-700')
                
                with ui.row().classes('w-full items-center justify-between'):
                    ui.label('Modified').classes('text-xs text-gray-500')
                    ui.label(_format_relative_date(updated) or '-').classes('text-xs text-gray-700')
    
    # Actions
    with ui.row().classes('w-full gap-2 mt-3'):
        ui.button('Open', icon='open_in_new', on_click=lambda: _open_batch(ctx, item)) \
            .props('unelevated color=primary').classes('flex-grow')
        
        ui.button(icon='delete', on_click=lambda: _confirm_delete(ctx, state, item, 'batch')) \
            .props('outline color=negative')


# ===============================================================================
# HELPER FUNCTIONS
# ===============================================================================

def _get_field(item, field: str):
    if hasattr(item, field):
        return getattr(item, field)
    elif isinstance(item, dict):
        return item.get(field)
    return None


def _get_date(item, field: str):
    value = _get_field(item, field)
    if isinstance(value, str):
        return value
    elif hasattr(value, 'isoformat'):
        return value.isoformat()
    return value


def _get_status(item) -> str:
    """Get session status."""
    status = _get_field(item, 'status')
    if status:
        return status
    if _get_field(item, 'last_analysis_id'):
        return 'complete'
    return 'pending'


def _get_batch_status(item) -> str:
    """Get batch status."""
    total = _get_field(item, 'total_items') or 0
    completed = _get_field(item, 'completed_items') or 0
    if total > 0:
        if completed == total:
            return 'complete'
        elif completed > 0:
            return 'in_progress'
    return 'pending'


def _format_date(date) -> str:
    if not date:
        return ''
    if isinstance(date, str):
        return date[:10]
    if hasattr(date, 'strftime'):
        return date.strftime('%Y-%m-%d')
    return str(date)[:10]


def _format_relative_date(date) -> str:
    if not date:
        return ''
    try:
        if isinstance(date, str):
            date = datetime.fromisoformat(date.replace('Z', '+00:00'))
        now = datetime.now()
        if hasattr(date, 'replace'):
            date = date.replace(tzinfo=None)
        diff = now - date
        if diff.days == 0:
            return 'Today'
        elif diff.days == 1:
            return 'Yesterday'
        elif diff.days < 7:
            return f'{diff.days}d ago'
        else:
            return date.strftime('%b %d')
    except:
        return _format_date(date)


def _format_failure_mode(failure_mode: str) -> Dict[str, str]:
    modes = {
        'wall_penetration': {'label': 'Wall Penetration', 'bg': 'bg-red-100', 'text': 'text-red-700'},
        'fad_failure': {'label': 'FAD Failure', 'bg': 'bg-red-100', 'text': 'text-red-700'},
        'max_years': {'label': 'Max Years', 'bg': 'bg-green-100', 'text': 'text-green-700'},
        'stable': {'label': 'Stable', 'bg': 'bg-green-100', 'text': 'text-green-700'},
    }
    return modes.get(failure_mode.lower() if failure_mode else '', {
        'label': (failure_mode or '').replace('_', ' ').title(),
        'bg': 'bg-gray-100',
        'text': 'text-gray-700',
    })


def _select_item(ctx: 'AppContext', state: dict, item, item_type: str):
    """Select an item (session or batch)."""
    state['selected_item'] = item
    state['selected_type'] = item_type
    _update_preview(ctx, state)
    _refresh_list(ctx, state)


def _set_sort(ctx: 'AppContext', state: dict, sort_by: str):
    state['sort_by'] = sort_by
    _refresh_list(ctx, state)


def _on_search_input(ctx: 'AppContext', state: dict, value):
    state['search_query'] = value if value else ''
    _refresh_list(ctx, state)


def _clear_search(ctx: 'AppContext', state: dict):
    state['search_query'] = ''
    if state.get('search_input'):
        state['search_input'].value = ''
    _refresh_list(ctx, state)


def _open_session(ctx: 'AppContext', item):
    """Open a session."""
    item_id = _get_field(item, 'id')
    ui.navigate.to(f'/fatigue/session/{item_id}')


def _open_batch(ctx: 'AppContext', item):
    """Open a batch."""
    item_id = _get_field(item, 'id')
    ui.navigate.to(f'/fatigue/batch/{item_id}')


def _create_new(ctx: 'AppContext', state: dict, item_type: str):
    is_batch = item_type == 'batch'
    entity_name = 'Batch' if is_batch else 'Session'
    
    with ui.dialog() as dialog, ui.card().classes('w-96'):
        with ui.column().classes('w-full gap-4'):
            with ui.row().classes('items-center gap-2'):
                with ui.element('div').classes(
                    f'w-8 h-8 rounded-lg flex items-center justify-center '
                    f'{"bg-blue-100" if is_batch else "bg-orange-100"}'
                ):
                    ui.icon(
                        'view_list' if is_batch else 'analytics',
                        size='xs'
                    ).classes(f'{"text-blue-600" if is_batch else "text-orange-600"}')
                ui.label(f'New {entity_name}').classes('text-lg font-semibold')
            
            name_input = ui.input(
                label=f'{entity_name} Name',
                value=f"{entity_name} {datetime.now().strftime('%Y-%m-%d %H:%M')}"
            ).classes('w-full')
            
            with ui.row().classes('w-full justify-end gap-2'):
                ui.button('Cancel', on_click=dialog.close).props('flat')
                
                def do_create():
                    name = name_input.value.strip()
                    if not name:
                        name = f"{entity_name} {datetime.now().strftime('%Y-%m-%d %H:%M')}"
                    try:
                        if is_batch:
                            entity_id = ctx.fatigue_service.create_batch(name)
                            ui.navigate.to(f'/fatigue/batch/{entity_id}')
                        else:
                            entity_id = ctx.fatigue_service.create_session(name)
                            ui.navigate.to(f'/fatigue/session/{entity_id}')
                        dialog.close()
                    except Exception as e:
                        ui.notify(f'Error: {e}', type='negative')
                
                ui.button('Create', on_click=do_create).props('unelevated color=primary')
    
    dialog.open()


def _confirm_delete(ctx: 'AppContext', state: dict, item, item_type: str):
    name = _get_field(item, 'name') or 'Unnamed'
    is_batch = item_type == 'batch'
    entity_name = 'batch' if is_batch else 'session'
    
    with ui.dialog() as dialog, ui.card().classes('w-80'):
        with ui.column().classes('w-full gap-4'):
            with ui.row().classes('items-center gap-2'):
                ui.icon('warning', color='negative')
                ui.label(f'Delete {entity_name}?').classes('font-semibold')
            
            ui.label(f'"{name}"').classes('text-gray-600')
            ui.label('This cannot be undone.').classes('text-sm text-gray-500')
            
            with ui.row().classes('w-full justify-end gap-2'):
                ui.button('Cancel', on_click=dialog.close).props('flat')
                
                def do_delete():
                    try:
                        item_id = _get_field(item, 'id')
                        if is_batch:
                            ctx.fatigue_service.delete_batch(item_id)
                            state['batches'] = ctx.fatigue_service.list_batches_with_status() or []
                            # Clear cached sessions for this batch
                            state['batch_sessions'].pop(item_id, None)
                        else:
                            ctx.fatigue_service.delete_session(item_id)
                            state['sessions'] = ctx.fatigue_service.list_sessions_with_status() or []
                            # Clear cached batch sessions
                            state['batch_sessions'] = {}
                        
                        if state.get('selected_item') and _get_field(state['selected_item'], 'id') == item_id:
                            state['selected_item'] = None
                            state['selected_type'] = None
                        
                        dialog.close()
                        ui.notify(f'Deleted: {name}', type='info')
                        _build_left_panel(ctx, state)
                        _refresh_list(ctx, state)
                        _update_preview(ctx, state)
                    except Exception as e:
                        ui.notify(f'Error: {e}', type='negative')
                
                ui.button('Delete', on_click=do_delete).props('unelevated color=negative')
    
    dialog.open()
