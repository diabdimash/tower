# app/screens/corrosion_session_manager.py
"""
Corrosion Session Manager - Unified browser for Sessions and Batches.
Based on the fatigue session manager design pattern.
"""

import logging
from typing import TYPE_CHECKING, Optional, List, Dict, Any, Literal
from nicegui import ui
from datetime import datetime, timedelta

if TYPE_CHECKING:
    from app.app_context import AppContext

logger = logging.getLogger(__name__)


def corrosion_session_manager(ctx: 'AppContext', initial_tab: Literal['sessions', 'batches'] = 'sessions'):
    """Build the corrosion session manager screen."""
    
    # State
    state = {
        'sessions': [],
        'batches': [],
        'batch_items': {},  # batch_id -> list of items
        'expanded_batches': set(),
        'active_tab': initial_tab,
        'sort_by': 'updated_at',
        'sort_order': 'desc',
        'search_query': '',
        'selected_item': None,
        'selected_type': None,  # 'session' or 'batch'
    }
    
    # Load data
    try:
        state['sessions'] = ctx.session_service.get_recent(limit=100) or []
        state['batches'] = ctx.batch_service.list_batch_sessions(limit=100) or []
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
            width: 200px;
            min-width: 180px;
        }
        .right-panel {
            width: 240px;
            min-width: 200px;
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
    # with ui.column().classes('w-full h-screen bg-white mx-auto').style(
    #     'max-width: 2200px; '
    #     'padding-left: max(80px, calc(250px - 7vw)); '
    #     'padding-right: max(80px, calc(250px - 7vw));'
    # ):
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
            with ui.column().classes('flex-grow h-full overflow-hidden').style('min-width: 0; flex: 1 1 0%;'):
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
                ui.icon('grid_on', size='sm').classes('text-indigo-600')
                ui.label('Corrosion Analysis').classes('text-lg font-bold text-gray-800')
        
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
        # Import button
        ui.button('Import', icon='upload_file', on_click=lambda: _open_import_dialog(ctx, state)) \
            .props('outline')
        
        # Create button (context-aware)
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
                    # Session stats
                    with_results = sum(1 for s in items if s.get('current_results'))
                    needs_recalc = sum(1 for s in items if s.get('needs_recalc'))
                    from_batch = sum(1 for s in items if s.get('source_batch_item_id'))
                    pending = len(items) - with_results
                    
                    with ui.row().classes('w-full justify-between items-center'):
                        with ui.row().classes('items-center gap-1'):
                            ui.element('div').classes('w-2 h-2 rounded-full bg-green-500')
                            ui.label('Calculated').classes('text-xs text-gray-500')
                        ui.label(str(with_results)).classes('text-xs font-medium text-gray-700')
                    
                    with ui.row().classes('w-full justify-between items-center'):
                        with ui.row().classes('items-center gap-1'):
                            ui.element('div').classes('w-2 h-2 rounded-full bg-amber-500')
                            ui.label('Needs Recalc').classes('text-xs text-gray-500')
                        ui.label(str(needs_recalc)).classes('text-xs font-medium text-gray-700')
                    
                    with ui.row().classes('w-full justify-between items-center'):
                        with ui.row().classes('items-center gap-1'):
                            ui.element('div').classes('w-2 h-2 rounded-full bg-gray-300')
                            ui.label('Pending').classes('text-xs text-gray-500')
                        ui.label(str(pending)).classes('text-xs font-medium text-gray-700')
                    
                    ui.separator().classes('my-1')
                    
                    with ui.row().classes('w-full justify-between items-center'):
                        with ui.row().classes('items-center gap-1'):
                            ui.element('div').classes('w-2 h-2 rounded-full bg-purple-500')
                            ui.label('From Batch').classes('text-xs text-gray-500')
                        ui.label(str(from_batch)).classes('text-xs font-medium text-gray-700')
                else:
                    # Batch stats
                    complete = sum(1 for b in items if _get_batch_status(b) == 'complete')
                    in_progress = sum(1 for b in items if _get_batch_status(b) == 'in_progress')
                    pending = len(items) - complete - in_progress
                    
                    total_files = sum(b.get('total_files', 0) for b in items)
                    completed_files = sum(b.get('completed', 0) for b in items)
                    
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
                        ui.label('Total Files').classes('text-xs text-gray-500')
                        ui.label(f'{completed_files}/{total_files}').classes('text-xs font-medium text-gray-700')
        
        ui.separator()
        
        # ===============================================================
        # RECENT ACTIVITY
        # ===============================================================
        with ui.card().classes('w-full').props('flat bordered'):
            with ui.column().classes('w-full p-3 gap-2'):
                ui.label('Recent Activity').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
                
                # Sort by created_at or updated_at
                if is_sessions:
                    recent = sorted(items, key=lambda x: x.get('created_at', ''), reverse=True)[:5]
                else:
                    recent = sorted(items, key=lambda x: x.get('created_at', ''), reverse=True)[:5]
                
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
                    
                    ui.button('Import Package', icon='upload_file',
                             on_click=lambda: _open_import_dialog(ctx, state)) \
                        .props('flat dense').classes('w-full justify-start text-gray-600')
                else:
                    ui.button('Import Package', icon='upload_file', 
                             on_click=lambda: _open_import_dialog(ctx, state)) \
                        .props('flat dense').classes('w-full justify-start text-gray-600')
                    
                    ui.button('Run All Pending', icon='play_arrow',
                             on_click=lambda: ui.notify('Run all not implemented', type='info')) \
                        .props('flat dense').classes('w-full justify-start text-gray-600')


def _build_recent_item(ctx: 'AppContext', state: dict, item):
    """Build a single recent activity item."""
    is_batch = state['active_tab'] == 'batches'
    name = item.get('name', 'Unnamed')
    date = _format_relative_date(item.get('created_at'))
    
    with ui.row().classes(
        'w-full items-start gap-2 p-2 rounded cursor-pointer hover:bg-gray-50'
    ).style('flex-wrap: nowrap;').on('click', lambda i=item: _select_item(ctx, state, i, 'batch' if is_batch else 'session')):
        # Icon - fixed size, no shrink
        with ui.element('div').classes(
            f'w-5 h-5 rounded flex items-center justify-center flex-shrink-0 mt-0.5 '
            f'{"bg-green-50" if is_batch else "bg-indigo-50"}'
        ):
            ui.icon(
                'batch_prediction' if is_batch else 'grid_on',
                size='xs'
            ).classes(f'{"text-green-600" if is_batch else "text-indigo-600"}')
        
        # Name and date - must truncate
        with ui.column().classes('flex-grow gap-0 min-w-0 overflow-hidden'):
            ui.label(name).classes('text-xs text-gray-700 truncate w-full').tooltip(name)
            ui.label(date).classes('text-[10px] text-gray-400')


def _build_list_panel(ctx: 'AppContext', state: dict):
    """Build center list panel with tabs."""
    with ui.column().classes('w-full h-full gap-0 px-4'):
        
        # ===============================================================
        # HEADER ROW - Tabs + Sort + Search
        # ===============================================================
        # with ui.row().classes('w-full items-center justify-between py-3 border-b gap-4'):
        with ui.row().classes('w-full items-center justify-between py-3 border-b gap-4 flex-wrap'):
            with ui.row().classes('items-center gap-3'):
                with ui.row().classes('items-center p-1 bg-gray-100 rounded-lg gap-1'):
                    state['tab_sessions'] = ui.button(
                        'Sessions',
                        icon='grid_on',
                        on_click=lambda: _switch_tab(ctx, state, 'sessions')
                    ).props('flat dense').classes(
                        f'px-4 py-1.5 rounded-md tab-btn {"active" if state["active_tab"] == "sessions" else ""}'
                    )
                    
                    state['tab_batches'] = ui.button(
                        'Batches',
                        icon='batch_prediction',
                        on_click=lambda: _switch_tab(ctx, state, 'batches')
                    ).props('flat dense').classes(
                        f'px-4 py-1.5 rounded-md tab-btn {"active" if state["active_tab"] == "batches" else ""}'
                    )
                
                state['count_badge'] = ui.label('').classes(
                    'text-xs text-gray-400 bg-gray-100 px-2 py-0.5 rounded-full'
                )
            
            # with ui.row().classes('items-center gap-3'):
            with ui.row().classes('items-center gap-2 flex-shrink'):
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
        items = [i for i in items if query in (i.get('name') or '').lower()]
    
    # Sort
    sort_by = state.get('sort_by', 'created_at')
    reverse = state.get('sort_order', 'desc') == 'desc'
    if sort_by == 'name':
        items = sorted(items, key=lambda x: (x.get('name') or '').lower(), reverse=reverse)
    else:
        items = sorted(items, key=lambda x: x.get(sort_by) or '', reverse=reverse)
    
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
    import json
    
    item_id = item.get('id')
    name = item.get('name') or 'Unnamed'
    created = item.get('created_at')
    has_results = bool(item.get('current_results'))
    needs_recalc = item.get('needs_recalc', False)
    from_batch = bool(item.get('source_batch_item_id'))
    
    # Get pipe type and tube type from inputs
    pipe_type = None
    tube_type = None
    inputs_data = item.get('current_inputs')
    if inputs_data:
        if isinstance(inputs_data, str):
            try:
                inputs_data = json.loads(inputs_data)
            except:
                inputs_data = {}
        if isinstance(inputs_data, dict):
            pipe_type = inputs_data.get('pipe_type')
            # Only show tube type if pipe_type is Main Tube
            if pipe_type and 'main' in pipe_type.lower():
                # print("INputs Debug:", inputs_data)
                tube_type = inputs_data.get('config_base_joint')
    
    # Get remaining life from results
    remaining_life = None
    results_data = item.get('current_results')
    if results_data:
        if isinstance(results_data, str):
            try:
                results_data = json.loads(results_data)
            except:
                results_data = {}
        if isinstance(results_data, dict):
            # Try various paths
            summary = results_data.get('summary', {})
            if isinstance(summary, dict):
                remaining_life = summary.get('min_remaining_life') or summary.get('min_rl')
            if remaining_life is None:
                remaining_life = results_data.get('min_remaining_life') or results_data.get('min_rl')
            # Try direct fields from analysis results
            if remaining_life is None:
                # Find minimum from all analysis types
                values = []
                for key in ['ep_remaining_life_years', 'ip_remaining_life_years', 
                           'min_rl_cf_bottom_years', 'min_rl_cf_top_years',
                           'min_rl_cf_bottom_sens_years', 'min_rl_cf_top_sens_years']:
                    val = results_data.get(key)
                    if val is not None and isinstance(val, (int, float)):
                        values.append(val)
                if values:
                    remaining_life = min(values)
    
    # Check if selected
    selected = state.get('selected_item')
    selected_type = state.get('selected_type')
    is_selected = selected and selected.get('id') == item_id and selected_type == 'session'
    
    # Status
    if has_results and not needs_recalc:
        status = 'complete'
        status_label = 'Calculated'
    elif needs_recalc:
        status = 'stale'
        status_label = 'Needs Recalc'
    else:
        status = 'pending'
        status_label = None
    
    status_colors = {
        'complete': ('bg-green-500', 'text-green-600'),
        'stale': ('bg-amber-500', 'text-amber-600'),
        'pending': ('bg-gray-300', 'text-gray-500'),
    }
    dot_color, text_color = status_colors.get(status, status_colors['pending'])
    
    row_class = 'sub-session-row' if is_sub_item else 'session-row'
    
    with ui.card().classes(
        f'w-full {row_class} cursor-pointer p-0 {"selected" if is_selected else ""}'
    ).props('flat bordered').on('click', lambda i=item: _select_item(ctx, state, i, 'session')):
        
        with ui.row().classes('w-full items-center px-3 py-4 gap-2'):
            # Status dot
            ui.element('div').classes(f'w-1.5 h-5 rounded-full {dot_color} flex-shrink-0')
            
            # Icon
            with ui.element('div').classes('w-6 h-6 rounded flex items-center justify-center bg-indigo-50 flex-shrink-0'):
                ui.icon('grid_on', size='xs').classes('text-indigo-600')
            
            # Content
            with ui.column().classes('flex-grow gap-0 min-w-0'):
                ui.label(name).classes('text-sm font-medium text-gray-800 truncate leading-tight')
                
                with ui.row().classes('items-center gap-2 text-[11px] text-gray-500'):
                    if created:
                        ui.label(_format_date(created))
                    if pipe_type:
                        # Show pipe type with tube type if Main Tube
                        if tube_type:
                            ui.label(f'• {pipe_type} ({tube_type.capitalize()})').classes('text-indigo-500')
                        else:
                            ui.label(f'• {pipe_type}').classes('text-indigo-500')
                    if from_batch and not is_sub_item:
                        ui.label('• From Batch').classes('text-purple-500')
            
            # Remaining life years OR status label
            if remaining_life is not None:
                ui.label(f'{remaining_life:.0f}y').classes('text-sm font-semibold text-green-600 flex-shrink-0')
            elif status_label:
                ui.label(status_label).classes(f'text-xs font-medium {text_color} flex-shrink-0')
            
            # Open button
            ui.button(icon='arrow_forward', on_click=lambda i=item: _open_session(ctx, i)) \
                .props('flat round dense size=xs stop-propagation').classes('text-gray-400 hover:text-primary flex-shrink-0')

def _build_batch_row(ctx: 'AppContext', state: dict, item):
    """Build a batch row with expandable items."""
    item_id = item.get('id')
    name = item.get('name') or 'Unnamed'
    created = item.get('created_at')
    total = item.get('total_files', 0)
    completed = item.get('completed', 0)
    
    # Check if selected
    selected = state.get('selected_item')
    selected_type = state.get('selected_type')
    is_selected = selected and selected.get('id') == item_id and selected_type == 'batch'
    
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
            with ui.element('div').classes('w-6 h-6 rounded flex items-center justify-center bg-green-50 flex-shrink-0'):
                ui.icon('batch_prediction', size='xs').classes('text-green-600')
            
            # Content
            with ui.column().classes('flex-grow gap-0 min-w-0'):
                ui.label(name).classes('text-sm font-medium text-gray-800 truncate leading-tight')
                
                with ui.row().classes('items-center gap-2 text-[11px] text-gray-500'):
                    if created:
                        ui.label(_format_date(created))
                    if total > 0:
                        ui.label(f'• {completed}/{total} files')
            
            # Progress
            if total > 0:
                pct = int((completed / total) * 100)
                ui.label(f'{pct}%').classes('text-xs font-medium text-gray-500 flex-shrink-0')
            elif status_label:
                ui.label(status_label).classes(f'text-[10px] font-medium {text_color} flex-shrink-0')
            
            # Open button
            ui.button(icon='arrow_forward', on_click=lambda i=item: _open_batch(ctx, i)) \
                .props('flat round dense size=xs stop-propagation').classes('text-gray-400 hover:text-primary flex-shrink-0')
    
    # Expanded batch items
    if is_expanded:
        _build_batch_items(ctx, state, item_id)

def _build_batch_items(ctx: 'AppContext', state: dict, batch_id: str):
    """Build item sub-rows for an expanded batch."""
    # Load items if not cached
    if batch_id not in state.get('batch_items', {}):
        try:
            batch = ctx.batch_service.get_batch_session(batch_id)
            items = batch.get('items', []) if batch else []
            state['batch_items'][batch_id] = items
        except Exception as e:
            logger.error(f"Error loading batch items: {e}")
            state['batch_items'][batch_id] = []
    
    items = state['batch_items'].get(batch_id, [])
    
    if not items:
        with ui.element('div').classes('ml-8 py-2 px-3 text-xs text-gray-400 italic'):
            ui.label('No files in this batch')
        return
    
    # Track how many to show (default 10, can expand)
    show_key = f'show_count_{batch_id}'
    if show_key not in state:
        state[show_key] = 10
    
    show_count = state[show_key]
    visible_items = items[:show_count]
    remaining = len(items) - show_count
    
    with ui.column().classes('w-full gap-2 py-2 pl-8'):
        for item in visible_items:
            _build_batch_item_row(ctx, state, item, batch_id)
        
        # Show more / Show all buttons
        if remaining > 0:
            with ui.row().classes('w-full justify-center gap-2 pt-2'):
                def show_more(bid=batch_id, key=show_key):
                    state[key] = state[key] + 10
                    _refresh_list(ctx, state)
                
                def show_all(bid=batch_id, key=show_key, total=len(items)):
                    state[key] = total
                    _refresh_list(ctx, state)
                
                ui.button(f'Show 10 more', icon='expand_more', on_click=show_more) \
                    .props('flat dense size=sm').classes('text-gray-500')
                ui.button(f'Show all ({remaining} remaining)', icon='unfold_more', on_click=show_all) \
                    .props('flat dense size=sm').classes('text-gray-500')


def _build_batch_item_row(ctx: 'AppContext', state: dict, item: dict, batch_id: str):
    """Build a single batch item row as a card (matching fatigue design exactly)."""
    import json
    
    item_id = item.get('id')
    filename = item.get('filename', 'Unknown')
    status = item.get('status', 'pending')
    created = item.get('created_at')
    
    # Check if selected
    selected = state.get('selected_item')
    selected_type = state.get('selected_type')
    is_selected = selected and selected.get('id') == item_id and selected_type == 'batch_item'
    
    # Get remaining life from results_summary or analysis_summary
    remaining_life = None
    
    results_summary = item.get('results_summary')
    if results_summary:
        if isinstance(results_summary, str):
            try:
                results_summary = json.loads(results_summary)
            except:
                results_summary = {}
        if isinstance(results_summary, dict):
            remaining_life = results_summary.get('min_rl')
    
    if remaining_life is None:
        analysis_summary = item.get('analysis_summary')
        if analysis_summary:
            if isinstance(analysis_summary, str):
                try:
                    analysis_summary = json.loads(analysis_summary)
                except:
                    analysis_summary = {}
            if isinstance(analysis_summary, dict):
                remaining_life = analysis_summary.get('min_remaining_life')
    
    # Status configuration
    status_config = {
        'complete': ('bg-green-500', 'text-green-600'),
        'error': ('bg-red-500', 'text-red-600'),
        'processing': ('bg-blue-500', 'text-blue-600'),
        'pending': ('bg-gray-300', 'text-gray-500'),
    }
    dot_color, text_color = status_config.get(status, status_config['pending'])
    
    # Card with proper selection highlighting
    with ui.card().classes(
        f'w-full sub-session-row cursor-pointer p-0 {"selected" if is_selected else ""}'
    ).props('flat bordered').on('click', lambda i=item: _select_batch_item(ctx, state, i, batch_id)):
            
        with ui.row().classes('w-full items-center px-3 py-4 gap-2'):
            # Status dot (matches fatigue)
            ui.element('div').classes(f'w-1.5 h-5 rounded-full {dot_color} flex-shrink-0')
            
            # File icon (matches fatigue orange icon style)
            with ui.element('div').classes('w-6 h-6 rounded flex items-center justify-center bg-indigo-50 flex-shrink-0'):
                ui.icon('description', size='xs').classes('text-indigo-600')
            
            # Content - filename and date
            with ui.column().classes('flex-grow gap-0 min-w-0'):
                ui.label(filename).classes('text-sm font-medium text-gray-800 truncate leading-tight')
                if created:
                    ui.label(_format_date(created)).classes('text-[11px] text-gray-500')
            
            # Remaining life (like fatigue shows "11y", "59y" in green)
            if remaining_life is not None:
                ui.label(f'{remaining_life:.0f}y').classes('text-sm font-semibold text-green-600 flex-shrink-0')
            elif status == 'complete':
                ui.label('Complete').classes(f'text-xs font-medium {text_color} flex-shrink-0')
            elif status == 'error':
                ui.label('Error').classes(f'text-xs font-medium {text_color} flex-shrink-0')
            elif status == 'processing':
                ui.label('Processing').classes(f'text-xs font-medium {text_color} flex-shrink-0')
            
            # Arrow button
            ui.button(
                icon='arrow_forward',
                on_click=lambda bid=batch_id, iid=item_id: _open_batch_item(ctx, bid, iid)
            ).props('flat round dense size=xs stop-propagation').classes('text-gray-400 hover:text-primary flex-shrink-0')


def _open_batch_item(ctx: 'AppContext', batch_id: str, item_id: str):
    """Open a batch item by creating/reusing a session."""
    try:
        session_id = ctx.batch_service.open_batch_item_in_session(batch_id, item_id)
        ui.navigate.to(f'/corrosion/lml/session/{session_id}/calc')
    except Exception as e:
        ui.notify(f'Failed to open item: {e}', type='negative')


def _select_batch_item(ctx: 'AppContext', state: dict, item: dict, batch_id: str):
    """Select a batch item."""
    item['_batch_id'] = batch_id
    state['selected_item'] = item
    state['selected_type'] = 'batch_item'
    _update_preview(ctx, state)
    _refresh_list(ctx, state)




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
                    ui.label(f'Select a {"session" if is_sessions_tab else "batch or item"}').classes('text-sm text-gray-500')
                    ui.label('to see details').classes('text-xs text-gray-400')
        else:
            if selected_type == 'session':
                _build_session_preview(ctx, state, item)
            elif selected_type == 'batch_item':
                _build_batch_item_preview(ctx, state, item)
            else:
                _build_batch_preview(ctx, state, item)



def _build_session_preview(ctx: 'AppContext', state: dict, item):
    """Build session preview - identical to batch item preview."""
    import json
    
    name = item.get('name') or 'Unnamed'
    item_id = item.get('id')
    created = item.get('created_at')
    has_results = bool(item.get('current_results'))
    needs_recalc = item.get('needs_recalc', False)
    from_batch = bool(item.get('source_batch_item_id'))
    dataset_id = item.get('dataset_id')
    
    # Get pipe type and tube type from inputs
    pipe_type = None
    tube_type = None
    inputs_data = item.get('current_inputs')
    if inputs_data:
        if isinstance(inputs_data, str):
            try:
                inputs_data = json.loads(inputs_data)
            except:
                inputs_data = {}
        if isinstance(inputs_data, dict):
            pipe_type = inputs_data.get('pipe_type')
            # Only show tube type if pipe_type is Main Tube
            if pipe_type and 'main' in pipe_type.lower():
                tube_type = inputs_data.get('config_base_joint')
    
    # Get grid info and filename
    grid_info = None
    filename = None
    if dataset_id:
        try:
            dataset = ctx.datasets.get(dataset_id)
            if dataset:
                if hasattr(dataset, 'df'):
                    rows, cols = dataset.df.shape
                    grid_info = f'{rows} × {cols}'
                if hasattr(dataset, 'source_filename'):
                    filename = dataset.source_filename
        except:
            pass
    
    # Get remaining life and breakdown from results
    remaining_life = None
    results_breakdown = {}
    has_sensitivity = False
    
    results_data = item.get('current_results')
    if results_data:
        if isinstance(results_data, str):
            try:
                results_data = json.loads(results_data)
            except:
                results_data = {}
        if isinstance(results_data, dict):
            # Get individual analysis results
            collapse_rl = results_data.get('ep_remaining_life_years')
            burst_rl = results_data.get('ip_remaining_life_years')
            cf_bottom_rl = results_data.get('min_rl_cf_bottom_years')
            cf_top_rl = results_data.get('min_rl_cf_top_years')
            cf_bottom_sens_rl = results_data.get('min_rl_cf_bottom_sens_years')
            cf_top_sens_rl = results_data.get('min_rl_cf_top_sens_years')
            
            # Check for sensitivity
            has_sensitivity = cf_bottom_sens_rl is not None or cf_top_sens_rl is not None
            
            # Build breakdown
            results_breakdown = {
                'Collapse': collapse_rl,
                'Burst': burst_rl,
                'CF Bottom': cf_bottom_rl,
                'CF Top': cf_top_rl,
            }
            
            if has_sensitivity:
                results_breakdown['CF Bottom (Sens)'] = cf_bottom_sens_rl
                results_breakdown['CF Top (Sens)'] = cf_top_sens_rl
            
            # Calculate min remaining life
            all_values = [v for v in [collapse_rl, burst_rl, cf_bottom_rl, cf_top_rl, 
                                       cf_bottom_sens_rl, cf_top_sens_rl] 
                         if v is not None and isinstance(v, (int, float))]
            if all_values:
                remaining_life = min(all_values)
            
            # Fallback to summary if available
            if remaining_life is None:
                summary = results_data.get('summary', {})
                if isinstance(summary, dict):
                    remaining_life = summary.get('min_remaining_life') or summary.get('min_rl')
    
    # Status
    if has_results and not needs_recalc:
        status = 'complete'
        status_label = 'Calculated'
    elif needs_recalc:
        status = 'stale'
        status_label = 'Needs Recalc'
    else:
        status = 'pending'
        status_label = 'Pending'
    
    status_config = {
        'complete': ('bg-green-100', 'text-green-700'),
        'stale': ('bg-amber-100', 'text-amber-700'),
        'pending': ('bg-gray-100', 'text-gray-600'),
    }
    status_bg, status_text = status_config.get(status, status_config['pending'])
    
    with ui.card().classes('w-full').props('flat bordered'):
        with ui.column().classes('w-full p-3 gap-3'):
            ui.label('Preview').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
            
            # Header
            with ui.row().classes('w-full items-start gap-3 flex-nowrap'):
                with ui.element('div').classes('w-10 h-10 rounded-lg flex items-center justify-center bg-indigo-100 flex-shrink-0'):
                    ui.icon('grid_on', size='sm').classes('text-indigo-600')
                
                with ui.column().classes('flex-grow gap-0 min-w-0 overflow-hidden'):
                    ui.label(name).classes('font-semibold text-gray-800 truncate').tooltip(name)
                    ui.label('Session').classes('text-xs text-gray-500')
            
            # Status + Sensitivity badge
            with ui.row().classes('items-center gap-2'):
                ui.label(status_label).classes(f'text-xs font-medium px-2 py-1 rounded-full {status_bg} {status_text}')
                if has_sensitivity:
                    ui.label('+ Sensitivity').classes('text-xs font-medium px-2 py-1 rounded-full bg-purple-100 text-purple-700')
            
            # Pipe type and tube type
            if pipe_type:
                with ui.row().classes('w-full items-center gap-2'):
                    ui.icon('settings', size='xs').classes('text-gray-400')
                    if tube_type:
                        ui.label(f'{pipe_type} ({tube_type.capitalize()})').classes('text-sm text-gray-700 font-medium')
                    else:
                        ui.label(pipe_type).classes('text-sm text-gray-700 font-medium')
            
            # Grid info
            if grid_info:
                ui.separator()
                with ui.column().classes('w-full gap-2'):
                    ui.label('Grid Data').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
                    with ui.row().classes('w-full items-baseline gap-1'):
                        ui.label(grid_info).classes('text-xl font-bold text-indigo-600')
                        ui.label('grid').classes('text-sm text-gray-500')
                    
                    if filename:
                        with ui.row().classes('w-full items-center gap-2'):
                            ui.icon('insert_drive_file', size='xs').classes('text-gray-400')
                            ui.label(filename).classes('text-xs text-gray-600 truncate')
            
            # Results (if complete)
            if status == 'complete' and remaining_life is not None:
                ui.separator()
                with ui.column().classes('w-full gap-2'):
                    ui.label('Results').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
                    
                    # Main remaining life
                    with ui.row().classes('w-full items-baseline gap-1'):
                        ui.label(f'{remaining_life:.1f}').classes('text-2xl font-bold text-green-600')
                        ui.label('years min').classes('text-sm text-gray-500')
                    
                    # Breakdown - all results including sensitivity
                    with ui.column().classes('w-full gap-1 mt-2'):
                        for label, value in results_breakdown.items():
                            if value is not None:
                                is_sens = 'Sens' in label
                                with ui.row().classes('w-full items-center justify-between'):
                                    ui.label(label).classes(f'text-xs {"text-purple-600" if is_sens else "text-gray-500"}')
                                    ui.label(f'{value:.0f}y').classes(f'text-xs font-medium {"text-purple-700" if is_sens else "text-gray-700"}')
            
            # Stale warning
            if status == 'stale':
                with ui.row().classes('w-full items-center gap-2 p-2 bg-amber-50 rounded'):
                    ui.icon('warning', size='xs').classes('text-amber-600')
                    ui.label('Inputs changed since calculation').classes('text-xs text-amber-700')
            
            ui.separator()
            
            # Details
            with ui.column().classes('w-full gap-1'):
                with ui.row().classes('w-full items-center justify-between'):
                    ui.label('Created').classes('text-xs text-gray-500')
                    ui.label(_format_date(created) or '-').classes('text-xs text-gray-700')
                
                if from_batch:
                    with ui.row().classes('w-full items-center justify-between'):
                        ui.label('Source').classes('text-xs text-gray-500')
                        ui.label('From Batch').classes('text-xs text-purple-600')
    
    # Actions - same as batch item
    with ui.row().classes('w-full gap-2 mt-3'):
        ui.button('Open', icon='open_in_new', on_click=lambda: _open_session(ctx, item)) \
            .props('unelevated color=primary').classes('flex-grow')
        
        ui.button(icon='download', on_click=lambda: _export_session(ctx, item)) \
            .props('outline').tooltip('Export Session')
        
        ui.button(icon='delete', on_click=lambda: _confirm_delete(ctx, state, item, 'session')) \
            .props('outline color=negative')

def _build_batch_preview(ctx: 'AppContext', state: dict, item):
    """Build batch preview."""
    name = item.get('name') or 'Unnamed'
    created = item.get('created_at')
    
    # Get counts from the correct fields
    total = item.get('total_files', 0)
    completed = item.get('completed', 0)  # This is the correct field from list_batch_sessions
    errors = item.get('errors', 0)
    pending = item.get('pending', 0)
    
    # Fallback: if completed is 0 but we have complete_files, use that
    if completed == 0:
        completed = item.get('complete_files', 0)
    if errors == 0:
        errors = item.get('error_files', 0)
    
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
            with ui.row().classes('w-full items-start gap-3 flex-nowrap'):
                with ui.element('div').classes('w-10 h-10 rounded-lg flex items-center justify-center bg-green-100 flex-shrink-0'):
                    ui.icon('batch_prediction', size='sm').classes('text-green-600')
                
                with ui.column().classes('flex-grow gap-0 min-w-0'):
                    ui.label(name).classes('font-semibold text-gray-800 truncate').tooltip(name)
                    ui.label('Batch').classes('text-xs text-gray-500')
            
            # Status
            ui.label(status_label).classes(f'text-xs font-medium px-2 py-1 rounded-full {status_bg} {status_text}')
            
            ui.separator()
            
            # Progress
            with ui.column().classes('w-full gap-2'):
                ui.label('Progress').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
                
                with ui.row().classes('w-full items-baseline gap-1'):
                    ui.label(f'{completed}').classes('text-2xl font-bold text-primary')
                    ui.label(f'/ {total} files').classes('text-sm text-gray-500')
                
                if total > 0:
                    pct = int((completed / total) * 100)
                    with ui.column().classes('w-full gap-1'):
                        with ui.element('div').classes('w-full h-2 bg-gray-200 rounded-full overflow-hidden'):
                            ui.element('div').classes('h-full bg-primary rounded-full').style(f'width: {pct}%;')
                        ui.label(f'{pct}% complete').classes('text-xs text-gray-500')
                
                # Show breakdown
                with ui.row().classes('w-full gap-4 mt-2'):
                    with ui.row().classes('items-center gap-1'):
                        ui.element('div').classes('w-2 h-2 rounded-full bg-green-500')
                        ui.label(f'{completed} complete').classes('text-xs text-gray-600')
                    
                    if pending > 0:
                        with ui.row().classes('items-center gap-1'):
                            ui.element('div').classes('w-2 h-2 rounded-full bg-gray-300')
                            ui.label(f'{pending} pending').classes('text-xs text-gray-600')
                    
                    if errors > 0:
                        with ui.row().classes('items-center gap-1'):
                            ui.element('div').classes('w-2 h-2 rounded-full bg-red-500')
                            ui.label(f'{errors} errors').classes('text-xs text-red-600')
            
            ui.separator()
            
            # Details
            with ui.column().classes('w-full gap-1'):
                with ui.row().classes('w-full items-center justify-between'):
                    ui.label('Created').classes('text-xs text-gray-500')
                    ui.label(_format_date(created) or '-').classes('text-xs text-gray-700')
    
    # Actions
    with ui.row().classes('w-full gap-2 mt-3'):
        ui.button('Open', icon='open_in_new', on_click=lambda: _open_batch(ctx, item)) \
            .props('unelevated color=primary').classes('flex-grow')
        
        ui.button(icon='download', on_click=lambda: _export_batch(ctx, item)) \
            .props('outline').tooltip('Export Batch')
        
        ui.button(icon='delete', on_click=lambda: _confirm_delete(ctx, state, item, 'batch')) \
            .props('outline color=negative')


def _build_batch_item_preview(ctx: 'AppContext', state: dict, item: dict):
    """Build batch item preview with full details."""
    import json
    
    filename = item.get('filename', 'Unknown')
    status = item.get('status', 'pending')
    batch_id = item.get('_batch_id')
    item_id = item.get('id')
    error_msg = item.get('error_message')
    created = item.get('created_at')
    completed = item.get('completed_at')
    dataset_id = item.get('dataset_id')
    
    # Get pipe type from inputs
    pipe_type = None
    inputs_data = item.get('inputs')
    if inputs_data:
        if isinstance(inputs_data, str):
            try:
                inputs_data = json.loads(inputs_data)
            except:
                inputs_data = {}
        if isinstance(inputs_data, dict):
            pipe_type = inputs_data.get('pipe_type')
    
    # Get grid info
    grid_info = None
    if dataset_id:
        try:
            dataset = ctx.datasets.get(dataset_id)
            if dataset and hasattr(dataset, 'df'):
                rows, cols = dataset.df.shape
                grid_info = f'{rows} × {cols}'
        except:
            pass
    
    # Get remaining life and breakdown from results_summary
    remaining_life = None
    results_breakdown = {}
    has_sensitivity = False
    
    results_summary = item.get('results_summary')
    if results_summary:
        if isinstance(results_summary, str):
            try:
                results_summary = json.loads(results_summary)
            except:
                results_summary = {}
        if isinstance(results_summary, dict):
            remaining_life = results_summary.get('min_rl')
            
            # Check if sensitivity results exist
            cf_bottom_sens = results_summary.get('cf_bottom_sens_rl')
            cf_top_sens = results_summary.get('cf_top_sens_rl')
            has_sensitivity = cf_bottom_sens is not None or cf_top_sens is not None
            
            results_breakdown = {
                'Collapse': results_summary.get('collapse_rl'),
                'Burst': results_summary.get('burst_rl'),
                'CF Bottom': results_summary.get('cf_bottom_rl'),
                'CF Top': results_summary.get('cf_top_rl'),
            }
            
            # Add sensitivity results if available
            if has_sensitivity:
                results_breakdown['CF Bottom (Sens)'] = cf_bottom_sens
                results_breakdown['CF Top (Sens)'] = cf_top_sens
    
    status_config = {
        'complete': ('bg-green-100', 'text-green-700', 'Complete'),
        'error': ('bg-red-100', 'text-red-700', 'Error'),
        'processing': ('bg-blue-100', 'text-blue-700', 'Processing'),
        'pending': ('bg-gray-100', 'text-gray-600', 'Pending'),
    }
    status_bg, status_text, status_label = status_config.get(status, status_config['pending'])
    
    with ui.card().classes('w-full').props('flat bordered'):
        with ui.column().classes('w-full p-3 gap-3'):
            ui.label('Preview').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
            
            # Header
            with ui.row().classes('w-full items-start gap-3 flex-nowrap'):
                with ui.element('div').classes('w-10 h-10 rounded-lg flex items-center justify-center bg-indigo-100 flex-shrink-0'):
                    ui.icon('description', size='sm').classes('text-indigo-600')
                
                with ui.column().classes('flex-grow gap-0 min-w-0 overflow-hidden'):
                    ui.label(filename).classes('font-semibold text-gray-800 truncate').tooltip(filename)
                    ui.label('Batch Item').classes('text-xs text-gray-500')
                    
            # Status + Sensitivity badge
            with ui.row().classes('items-center gap-2'):
                ui.label(status_label).classes(f'text-xs font-medium px-2 py-1 rounded-full {status_bg} {status_text}')
                if has_sensitivity:
                    ui.label('+ Sensitivity').classes('text-xs font-medium px-2 py-1 rounded-full bg-purple-100 text-purple-700')
            
            # Pipe type
            if pipe_type:
                with ui.row().classes('w-full items-center gap-2'):
                    ui.icon('settings', size='xs').classes('text-gray-400')
                    ui.label(pipe_type).classes('text-sm text-gray-700 font-medium')
            
            # Grid info
            if grid_info:
                ui.separator()
                with ui.column().classes('w-full gap-2'):
                    ui.label('Grid Data').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
                    with ui.row().classes('w-full items-baseline gap-1'):
                        ui.label(grid_info).classes('text-xl font-bold text-indigo-600')
                        ui.label('grid').classes('text-sm text-gray-500')
            
            # Results (if complete)
            if status == 'complete' and remaining_life is not None:
                ui.separator()
                with ui.column().classes('w-full gap-2'):
                    ui.label('Results').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
                    
                    # Main remaining life
                    with ui.row().classes('w-full items-baseline gap-1'):
                        ui.label(f'{remaining_life:.1f}').classes('text-2xl font-bold text-green-600')
                        ui.label('years min').classes('text-sm text-gray-500')
                    
                    # Breakdown - regular results
                    with ui.column().classes('w-full gap-1 mt-2'):
                        for name, value in results_breakdown.items():
                            if value is not None:
                                # Highlight sensitivity rows
                                is_sens = 'Sens' in name
                                with ui.row().classes('w-full items-center justify-between'):
                                    ui.label(name).classes(f'text-xs {"text-purple-600" if is_sens else "text-gray-500"}')
                                    ui.label(f'{value:.0f}y').classes(f'text-xs font-medium {"text-purple-700" if is_sens else "text-gray-700"}')
            
            # Error message
            if status == 'error' and error_msg:
                ui.separator()
                with ui.row().classes('w-full items-start gap-2 p-2 bg-red-50 rounded'):
                    ui.icon('error', size='xs').classes('text-red-600 mt-0.5')
                    ui.label(error_msg).classes('text-xs text-red-700')
            
            ui.separator()
            
            # Details
            with ui.column().classes('w-full gap-1'):
                with ui.row().classes('w-full items-center justify-between'):
                    ui.label('Created').classes('text-xs text-gray-500')
                    ui.label(_format_date(created) or '-').classes('text-xs text-gray-700')
                
                if completed:
                    with ui.row().classes('w-full items-center justify-between'):
                        ui.label('Completed').classes('text-xs text-gray-500')
                        ui.label(_format_date(completed) or '-').classes('text-xs text-gray-700')
    
    # Actions - Open, Export, Delete
    with ui.row().classes('w-full gap-2 mt-3'):
        ui.button('Open', icon='open_in_new', 
                 on_click=lambda: _open_batch_item(ctx, batch_id, item_id)) \
            .props('unelevated color=primary').classes('flex-grow')
        
        ui.button(icon='download', on_click=lambda: _export_batch_item(ctx, batch_id, item_id)) \
            .props('outline').tooltip('Export Item')
        
        ui.button(icon='delete', on_click=lambda: _confirm_delete_batch_item(ctx, state, item, batch_id)) \
            .props('outline color=negative').tooltip('Remove from Batch')

# ===============================================================================
# HELPER FUNCTIONS
# ===============================================================================


def _build_results_section(results_data):
    """Build results section for preview."""
    import json
    
    # Parse JSON string if needed
    if isinstance(results_data, str):
        try:
            results_data = json.loads(results_data)
        except:
            results_data = {}
    
    if not isinstance(results_data, dict):
        ui.label('Results available').classes('text-xs text-green-600')
        return
    
    with ui.column().classes('w-full gap-2'):
        ui.label('Results').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
        
        # Try to find remaining life in various places
        min_rl = None
        
        # Check summary
        summary = results_data.get('summary', {})
        if isinstance(summary, dict):
            min_rl = summary.get('min_remaining_life') or summary.get('minimum_remaining_life') or summary.get('min_rl')
        
        # Check direct fields
        if min_rl is None:
            min_rl = results_data.get('min_remaining_life') or results_data.get('minimum_remaining_life') or results_data.get('min_rl')
        
        # Check remaining_life_results
        if min_rl is None:
            rl_results = results_data.get('remaining_life_results', {})
            if isinstance(rl_results, dict):
                for load_data in rl_results.values():
                    if isinstance(load_data, dict):
                        rl_value = load_data.get('remaining_life')
                        if rl_value is not None:
                            if min_rl is None or rl_value < min_rl:
                                min_rl = rl_value
        
        # Display remaining life
        if min_rl is not None:
            with ui.row().classes('w-full items-baseline gap-1'):
                ui.label(f'{min_rl:.1f}').classes('text-2xl font-bold text-green-600')
                ui.label('years').classes('text-sm text-gray-500')
        else:
            ui.label('Results available').classes('text-xs text-green-600')

def _get_batch_status(item) -> str:
    """Get batch status."""
    total = item.get('total_files', 0)
    completed = item.get('completed', 0) or item.get('complete_files', 0)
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
    item_id = item.get('id')
    ui.navigate.to(f'/corrosion/lml/session/{item_id}/calc')


def _open_batch(ctx: 'AppContext', item):
    """Open a batch."""
    item_id = item.get('id')
    ui.navigate.to(f'/corrosion/lml/batch/{item_id}')


def _create_new(ctx: 'AppContext', state: dict, item_type: str):
    """Create new session or batch with dialog."""
    is_batch = item_type == 'batch'
    entity_name = 'Batch' if is_batch else 'Session'
    
    with ui.dialog() as dialog, ui.card().classes('w-96'):
        with ui.column().classes('w-full gap-4'):
            with ui.row().classes('items-center gap-2'):
                with ui.element('div').classes(
                    f'w-8 h-8 rounded-lg flex items-center justify-center '
                    f'{"bg-green-100" if is_batch else "bg-indigo-100"}'
                ):
                    ui.icon(
                        'batch_prediction' if is_batch else 'grid_on',
                        size='xs'
                    ).classes(f'{"text-green-600" if is_batch else "text-indigo-600"}')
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
                            entity_id = ctx.batch_service.create_batch_session(name=name)
                            dialog.close()
                            ui.navigate.to(f'/corrosion/lml/batch/{entity_id}')
                        else:
                            entity_id = ctx.session_service.create_session(
                                session_type='single',
                                name=name
                            )
                            dialog.close()
                            ui.navigate.to(f'/corrosion/lml/session/{entity_id}/grid')
                    except Exception as e:
                        ui.notify(f'Error: {e}', type='negative')
                
                ui.button('Create', on_click=do_create).props('unelevated color=primary')
    
    dialog.open()


def _confirm_delete(ctx: 'AppContext', state: dict, item, item_type: str):
    """Confirm and delete session or batch."""
    name = item.get('name') or 'Unnamed'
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
                        item_id = item.get('id')
                        if is_batch:
                            ctx.batch_service.delete_batch_session(item_id)
                            state['batches'] = ctx.batch_service.list_batch_sessions(limit=100) or []
                            state['batch_items'].pop(item_id, None)
                        else:
                            ctx.session_service.delete_session(item_id)
                            state['sessions'] = ctx.session_service.get_recent(limit=100) or []
                        
                        if state.get('selected_item') and state['selected_item'].get('id') == item_id:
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


def _open_import_dialog(ctx: 'AppContext', state: dict):
    """Open import dialog for .corr packages."""
    from app.services.sharing_service import SharingService
    import tempfile
    from pathlib import Path

    async def handle_import(e):
        try:
            content = e.content.read() if hasattr(e.content, 'read') else e.content
            tmp = Path(tempfile.mktemp(suffix='.corr'))
            tmp.write_bytes(content)
            sharing = SharingService(ctx)
            result = sharing.import_package(tmp)
            tmp.unlink(missing_ok=True)
            dialog.close()
            ui.notify(f"Imported: {result['name']}", type='positive')
            
            # Navigate based on import type
            if result.get('type') == 'session':
                ui.navigate.to(f'/corrosion/lml/session/{result["session_id"]}/calc')
            elif result.get('type') == 'batch':
                ui.navigate.to(f'/corrosion/lml/batch/{result["batch_id"]}')
            else:
                # Refresh lists
                state['sessions'] = ctx.session_service.get_recent(limit=100) or []
                state['batches'] = ctx.batch_service.list_batch_sessions(limit=100) or []
                _build_left_panel(ctx, state)
                _refresh_list(ctx, state)
        except Exception as ex:
            ui.notify(f'Import failed: {ex}', type='negative')

    with ui.dialog() as dialog, ui.card().classes('w-96'):
        ui.label('Import Package').classes('text-lg font-semibold mb-3')
        ui.label('Supports sessions and batch packages (.corr)').classes('text-sm text-gray-500 mb-3')
        ui.upload(
            label='Select .corr file',
            auto_upload=True,
            on_upload=handle_import,
            max_files=1
        ).props('accept=".corr,.zip"').classes('w-full')
        ui.button('Cancel', on_click=dialog.close).props('flat').classes('mt-3')
    
    dialog.open()


def _export_session(ctx: 'AppContext', item):
    """Export a session as .corr package."""
    try:
        from app.services.sharing_service import SharingService
        from pathlib import Path
        
        session_id = item.get('id')
        sharing = SharingService(ctx)
        
        # Export to Downloads folder
        downloads = Path.home() / 'Downloads'
        zip_path = sharing.export_session(session_id, downloads)
        
        size_kb = zip_path.stat().st_size / 1024
        ui.notify(f'Exported: {zip_path.name} ({size_kb:.0f} KB)', type='positive')
        
        # Open folder
        import platform, os
        if platform.system() == 'Windows':
            os.startfile(zip_path.parent)
        elif platform.system() == 'Darwin':
            os.system(f'open "{zip_path.parent}"')
        else:
            os.system(f'xdg-open "{zip_path.parent}"')
            
    except Exception as e:
        ui.notify(f'Export failed: {e}', type='negative')


def _export_batch(ctx: 'AppContext', item):
    """Export a batch as .corr package."""
    try:
        from app.services.sharing_service import SharingService
        from pathlib import Path
        
        batch_id = item.get('id')
        sharing = SharingService(ctx)
        
        # Export to Downloads folder
        downloads = Path.home() / 'Downloads'
        zip_path = sharing.export_batch(batch_id, downloads)
        
        size_kb = zip_path.stat().st_size / 1024
        ui.notify(f'Exported: {zip_path.name} ({size_kb:.0f} KB)', type='positive')
        
        # Open folder
        import platform, os
        if platform.system() == 'Windows':
            os.startfile(zip_path.parent)
        elif platform.system() == 'Darwin':
            os.system(f'open "{zip_path.parent}"')
        else:
            os.system(f'xdg-open "{zip_path.parent}"')
            
    except Exception as e:
        ui.notify(f'Export failed: {e}', type='negative')


def _export_batch_item(ctx: 'AppContext', batch_id: str, item_id: str):
    """Export a batch item by opening it as session first."""
    try:
        # Create session and export it
        session_id = ctx.batch_service.open_batch_item_in_session(batch_id, item_id)
        
        from app.services.sharing_service import SharingService
        from pathlib import Path
        
        sharing = SharingService(ctx)
        downloads = Path.home() / 'Downloads'
        zip_path = sharing.export_session(session_id, downloads)
        
        size_kb = zip_path.stat().st_size / 1024
        ui.notify(f'Exported: {zip_path.name} ({size_kb:.0f} KB)', type='positive')
        
        import platform, os
        if platform.system() == 'Windows':
            os.startfile(zip_path.parent)
        elif platform.system() == 'Darwin':
            os.system(f'open "{zip_path.parent}"')
        else:
            os.system(f'xdg-open "{zip_path.parent}"')
            
    except Exception as e:
        ui.notify(f'Export failed: {e}', type='negative')


def _confirm_delete_batch_item(ctx: 'AppContext', state: dict, item: dict, batch_id: str):
    """Confirm and delete a batch item."""
    filename = item.get('filename', 'Unknown')
    item_id = item.get('id')
    
    with ui.dialog() as dialog, ui.card().classes('w-80'):
        with ui.column().classes('w-full gap-4'):
            with ui.row().classes('items-center gap-2'):
                ui.icon('warning', color='negative')
                ui.label('Remove from batch?').classes('font-semibold')
            
            ui.label(f'"{filename}"').classes('text-gray-600')
            ui.label('This will remove the file from the batch.').classes('text-sm text-gray-500')
            
            with ui.row().classes('w-full justify-end gap-2'):
                ui.button('Cancel', on_click=dialog.close).props('flat')
                
                def do_delete():
                    try:
                        ctx.batch_service.remove_batch_item(batch_id, item_id)
                        
                        # Clear from cache
                        if batch_id in state.get('batch_items', {}):
                            state['batch_items'][batch_id] = [
                                i for i in state['batch_items'][batch_id] 
                                if i.get('id') != item_id
                            ]
                        
                        # Clear selection if this item was selected
                        if state.get('selected_item') and state['selected_item'].get('id') == item_id:
                            state['selected_item'] = None
                            state['selected_type'] = None
                        
                        # Reload batches for updated counts
                        state['batches'] = ctx.batch_service.list_batch_sessions(limit=100) or []
                        
                        dialog.close()
                        ui.notify(f'Removed: {filename}', type='info')
                        _build_left_panel(ctx, state)
                        _refresh_list(ctx, state)
                        _update_preview(ctx, state)
                    except Exception as e:
                        ui.notify(f'Error: {e}', type='negative')
                
                ui.button('Remove', on_click=do_delete).props('unelevated color=negative')
    
    dialog.open()
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
# # app/screens/corrosion_session_manager.py
# """
# Corrosion Session Manager - Unified browser for Sessions and Batches.
# Based on the fatigue session manager design pattern.
# """

# import logging
# from typing import TYPE_CHECKING, Optional, List, Dict, Any, Literal
# from nicegui import ui
# from datetime import datetime, timedelta

# if TYPE_CHECKING:
#     from app.app_context import AppContext

# logger = logging.getLogger(__name__)


# def corrosion_session_manager(ctx: 'AppContext', initial_tab: Literal['sessions', 'batches'] = 'sessions'):
#     """Build the corrosion session manager screen."""
    
#     # State
#     state = {
#         'sessions': [],
#         'batches': [],
#         'batch_items': {},  # batch_id -> list of items
#         'expanded_batches': set(),
#         'active_tab': initial_tab,
#         'sort_by': 'updated_at',
#         'sort_order': 'desc',
#         'search_query': '',
#         'selected_item': None,
#         'selected_type': None,  # 'session' or 'batch'
#     }
    
#     # Load data
#     try:
#         state['sessions'] = ctx.session_service.get_recent(limit=100) or []
#         state['batches'] = ctx.batch_service.list_batch_sessions(limit=100) or []
#     except Exception as e:
#         logger.error(f"Error loading data: {e}")
    
#     # =======================================================================
#     # CSS
#     # =======================================================================
#     ui.add_head_html('''
#     <style>
#     .panel-container {
#         overflow-y: auto !important;
#         overflow-x: hidden !important;
#         scrollbar-width: none;
#         -ms-overflow-style: none;
#     }
#     .panel-container::-webkit-scrollbar {
#         display: none;
#     }
                     
#     /* Left panel - responsive */
#     .left-panel {
#         width: 280px;
#         min-width: 220px;
#         flex-shrink: 0;
#         padding-right: 16px;
#     }

#     /* Right panel - responsive */
#     .right-panel {
#         width: 320px;
#         min-width: 260px;
#         flex-shrink: 0;
#         padding-left: 16px;
#     }

#     /* Main container - responsive */
#     .main-container {
#         max-width: 2200px;
#         padding-left: 80px;
#         padding-right: 80px;
#     }

#     /* For 1920px and below */
#     @media (max-width: 1920px) {
#         .left-panel {
#             width: 240px;
#             min-width: 200px;
#         }
#         .right-panel {
#             width: 280px;
#             min-width: 220px;
#         }
#         .main-container {
#             padding-left: 40px;
#             padding-right: 40px;
#         }
#     }

#     /* For 1600px and below */
#     @media (max-width: 1600px) {
#         .left-panel {
#             width: 250px;
#             min-width: 250px;
#         }
#         .right-panel {
#             width: 250px;
#             min-width: 250px;
#         }
#         .main-container {
#             padding-left: 24px;
#             padding-right: 24px;
#         }
#     }

#     /* For 1366px and below */
#     @media (max-width: 1366px) {
#         .left-panel {
#             width: 180px;
#             min-width: 160px;
#         }
#         .right-panel {
#             width: 220px;
#             min-width: 180px;
#         }
#         .main-container {
#             padding-left: 16px;
#             padding-right: 16px;
#         }
#     }
    
#     .session-row {
#         transition: all 0.15s ease;
#     }
#     .session-row:hover {
#         background-color: #f8fafc;
#     }
#     .session-row.selected {
#         background-color: #eff6ff !important;
#         border-color: #3b82f6 !important;
#     }
#     .tab-btn {
#         transition: all 0.2s ease;
#     }
#     .tab-btn.active {
#         background-color: white !important;
#         box-shadow: 0 1px 3px rgba(0,0,0,0.1);
#     }
#     .sub-session-row {
#         transition: all 0.15s ease;
#         border-left: 2px solid #e5e7eb;
#         border-radius: 0 !important;
#     }
#     .sub-session-row:hover {
#         background-color: #f8fafc;
#     }
#     .sub-session-row.selected {
#         background-color: #eff6ff !important;
#         border-left-color: #3b82f6 !important;
#     }
#     .expand-btn {
#         transition: transform 0.2s ease;
#     }
#     .expand-btn.expanded {
#         transform: rotate(90deg);
#     }
#     </style>
#     ''')
    
#     # =======================================================================
#     # MAIN LAYOUT
#     # =======================================================================
#     with ui.column().classes('w-full h-screen bg-white mx-auto').style(
#         'max-width: 2200px; '
#         'padding-left: max(80px, calc(250px - 7vw)); '
#         'padding-right: max(80px, calc(250px - 7vw));'
#     ):
        
#         # ===================================================================
#         # TOOLBAR
#         # ===================================================================
#         with ui.element('div').classes('w-full pt-4 mb-4'):
#             _build_toolbar(ctx, state)
        
#         # ===================================================================
#         # MAIN CONTENT - 3 columns
#         # ===================================================================
#         with ui.row().classes('w-full flex-grow overflow-hidden gap-0'):
            
#             # ===============================================================
#             # LEFT PANEL - Stats & Recent Activity
#             # ===============================================================
#             with ui.column().classes('h-full border-r panel-container left-panel'):
#                 state['left_panel'] = ui.column().classes('w-full pb-3 gap-3')
#                 _build_left_panel(ctx, state)
            
#             # ===============================================================
#             # CENTER - List
#             # ===============================================================
#             with ui.column().classes('flex-grow h-full overflow-hidden').style('min-width: 0;'):
#                 _build_list_panel(ctx, state)
            
#             # ===============================================================
#             # RIGHT PANEL - Preview
#             # ===============================================================
#             with ui.column().classes('h-full border-l panel-container right-panel'):
#                 state['preview_container'] = ui.column().classes('w-full h-full gap-3 py-3')
#                 _update_preview(ctx, state)


# def _build_toolbar(ctx: 'AppContext', state: dict):
#     """Build toolbar with context-aware create button."""
#     with ui.row().classes(
#         'w-full items-center justify-between bg-white rounded-lg border'
#     ).style('padding: 12px 16px;'):
        
#         # LEFT - Navigation and title
#         with ui.row().classes('items-center gap-3'):
#             ui.button(icon='arrow_back', on_click=lambda: ui.navigate.to('/')) \
#                 .props('flat round dense').classes('text-gray-600')
            
#             with ui.row().classes('items-center gap-2'):
#                 ui.icon('grid_on', size='sm').classes('text-indigo-600')
#                 ui.label('Corrosion Analysis').classes('text-lg font-bold text-gray-800')
        
#         # RIGHT - Context-aware create button
#         state['create_btn_container'] = ui.row().classes('items-center gap-2')
#         _update_create_button(ctx, state)


# def _update_create_button(ctx: 'AppContext', state: dict):
#     """Update create button based on active tab."""
#     container = state.get('create_btn_container')
#     if not container:
#         return
    
#     container.clear()
    
#     with container:
#         # Import button
#         ui.button('Import', icon='upload_file', on_click=lambda: _open_import_dialog(ctx, state)) \
#             .props('outline')
        
#         # Create button (context-aware)
#         if state['active_tab'] == 'sessions':
#             ui.button('New Session', icon='add', on_click=lambda: _create_new(ctx, state, 'session')) \
#                 .props('unelevated color=primary')
#         else:
#             ui.button('New Batch', icon='library_add', on_click=lambda: _create_new(ctx, state, 'batch')) \
#                 .props('unelevated color=primary')


# def _build_left_panel(ctx: 'AppContext', state: dict):
#     """Build left stats panel."""
#     container = state.get('left_panel')
#     if not container:
#         return
    
#     container.clear()
    
#     is_sessions = state['active_tab'] == 'sessions'
#     items = state['sessions'] if is_sessions else state['batches']
    
#     with container:
#         # ===============================================================
#         # STATS SUMMARY
#         # ===============================================================
#         with ui.card().classes('w-full').props('flat bordered'):
#             with ui.column().classes('w-full p-3 gap-2'):
#                 ui.label('Overview').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
                
#                 with ui.row().classes('w-full justify-between items-center'):
#                     ui.label('Total').classes('text-sm text-gray-600')
#                     ui.label(str(len(items))).classes('text-sm font-semibold text-gray-800')
                
#                 ui.separator().classes('my-1')
                
#                 if is_sessions:
#                     # Session stats
#                     with_results = sum(1 for s in items if s.get('current_results'))
#                     needs_recalc = sum(1 for s in items if s.get('needs_recalc'))
#                     from_batch = sum(1 for s in items if s.get('source_batch_item_id'))
#                     pending = len(items) - with_results
                    
#                     with ui.row().classes('w-full justify-between items-center'):
#                         with ui.row().classes('items-center gap-1'):
#                             ui.element('div').classes('w-2 h-2 rounded-full bg-green-500')
#                             ui.label('Calculated').classes('text-xs text-gray-500')
#                         ui.label(str(with_results)).classes('text-xs font-medium text-gray-700')
                    
#                     with ui.row().classes('w-full justify-between items-center'):
#                         with ui.row().classes('items-center gap-1'):
#                             ui.element('div').classes('w-2 h-2 rounded-full bg-amber-500')
#                             ui.label('Needs Recalc').classes('text-xs text-gray-500')
#                         ui.label(str(needs_recalc)).classes('text-xs font-medium text-gray-700')
                    
#                     with ui.row().classes('w-full justify-between items-center'):
#                         with ui.row().classes('items-center gap-1'):
#                             ui.element('div').classes('w-2 h-2 rounded-full bg-gray-300')
#                             ui.label('Pending').classes('text-xs text-gray-500')
#                         ui.label(str(pending)).classes('text-xs font-medium text-gray-700')
                    
#                     ui.separator().classes('my-1')
                    
#                     with ui.row().classes('w-full justify-between items-center'):
#                         with ui.row().classes('items-center gap-1'):
#                             ui.element('div').classes('w-2 h-2 rounded-full bg-purple-500')
#                             ui.label('From Batch').classes('text-xs text-gray-500')
#                         ui.label(str(from_batch)).classes('text-xs font-medium text-gray-700')
#                 else:
#                     # Batch stats
#                     complete = sum(1 for b in items if _get_batch_status(b) == 'complete')
#                     in_progress = sum(1 for b in items if _get_batch_status(b) == 'in_progress')
#                     pending = len(items) - complete - in_progress
                    
#                     total_files = sum(b.get('total_files', 0) for b in items)
#                     completed_files = sum(b.get('completed', 0) for b in items)
                    
#                     with ui.row().classes('w-full justify-between items-center'):
#                         with ui.row().classes('items-center gap-1'):
#                             ui.element('div').classes('w-2 h-2 rounded-full bg-green-500')
#                             ui.label('Complete').classes('text-xs text-gray-500')
#                         ui.label(str(complete)).classes('text-xs font-medium text-gray-700')
                    
#                     with ui.row().classes('w-full justify-between items-center'):
#                         with ui.row().classes('items-center gap-1'):
#                             ui.element('div').classes('w-2 h-2 rounded-full bg-amber-500')
#                             ui.label('In Progress').classes('text-xs text-gray-500')
#                         ui.label(str(in_progress)).classes('text-xs font-medium text-gray-700')
                    
#                     with ui.row().classes('w-full justify-between items-center'):
#                         with ui.row().classes('items-center gap-1'):
#                             ui.element('div').classes('w-2 h-2 rounded-full bg-gray-300')
#                             ui.label('Pending').classes('text-xs text-gray-500')
#                         ui.label(str(pending)).classes('text-xs font-medium text-gray-700')
                    
#                     ui.separator().classes('my-1')
                    
#                     with ui.row().classes('w-full justify-between items-center'):
#                         ui.label('Total Files').classes('text-xs text-gray-500')
#                         ui.label(f'{completed_files}/{total_files}').classes('text-xs font-medium text-gray-700')
        
#         ui.separator()
        
#         # ===============================================================
#         # RECENT ACTIVITY
#         # ===============================================================
#         with ui.card().classes('w-full').props('flat bordered'):
#             with ui.column().classes('w-full p-3 gap-2'):
#                 ui.label('Recent Activity').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
                
#                 # Sort by created_at or updated_at
#                 if is_sessions:
#                     recent = sorted(items, key=lambda x: x.get('created_at', ''), reverse=True)[:5]
#                 else:
#                     recent = sorted(items, key=lambda x: x.get('created_at', ''), reverse=True)[:5]
                
#                 if not recent:
#                     ui.label(f'No recent {"sessions" if is_sessions else "batches"}').classes('text-xs text-gray-400 italic py-2')
#                 else:
#                     with ui.column().classes('w-full gap-1'):
#                         for item in recent:
#                             _build_recent_item(ctx, state, item)
        
#         ui.separator()
        
#         # ===============================================================
#         # QUICK ACTIONS
#         # ===============================================================
#         with ui.expansion('Quick Actions', icon='bolt', value=False).classes('w-full'):
#             with ui.column().classes('w-full gap-2 p-2'):
#                 if is_sessions:
#                     ui.button('Export Results', icon='download',
#                              on_click=lambda: ui.notify('Export not implemented', type='info')) \
#                         .props('flat dense').classes('w-full justify-start text-gray-600')
                    
#                     ui.button('Import Package', icon='upload_file',
#                              on_click=lambda: _open_import_dialog(ctx, state)) \
#                         .props('flat dense').classes('w-full justify-start text-gray-600')
#                 else:
#                     ui.button('Import Package', icon='upload_file', 
#                              on_click=lambda: _open_import_dialog(ctx, state)) \
#                         .props('flat dense').classes('w-full justify-start text-gray-600')
                    
#                     ui.button('Run All Pending', icon='play_arrow',
#                              on_click=lambda: ui.notify('Run all not implemented', type='info')) \
#                         .props('flat dense').classes('w-full justify-start text-gray-600')


# # def _build_recent_item(ctx: 'AppContext', state: dict, item):
# #     """Build a single recent activity item."""
# #     is_batch = state['active_tab'] == 'batches'
# #     name = item.get('name', 'Unnamed')
# #     date = _format_relative_date(item.get('created_at'))
    
# #     with ui.row().classes(
# #         'w-full items-center gap-2 p-2 rounded cursor-pointer hover:bg-gray-50'
# #     ).on('click', lambda i=item: _select_item(ctx, state, i, 'batch' if is_batch else 'session')):
# #         with ui.element('div').classes(
# #             f'w-6 h-6 rounded flex items-center justify-center flex-shrink-0 '
# #             f'{"bg-green-50" if is_batch else "bg-indigo-50"}'
# #         ):
# #             ui.icon(
# #                 'batch_prediction' if is_batch else 'grid_on',
# #                 size='xs'
# #             ).classes(f'{"text-green-600" if is_batch else "text-indigo-600"}')
        
# #         ui.label(name).classes('text-xs text-gray-700 truncate flex-grow min-w-0')
# #         ui.label(date).classes('text-[10px] text-gray-400 flex-shrink-0')

# def _build_recent_item(ctx: 'AppContext', state: dict, item):
#     """Build a single recent activity item."""
#     is_batch = state['active_tab'] == 'batches'
#     name = item.get('name', 'Unnamed')
#     date = _format_relative_date(item.get('created_at'))
    
#     with ui.row().classes(
#         'w-full items-start gap-2 p-2 rounded cursor-pointer hover:bg-gray-50'
#     ).style('flex-wrap: nowrap;').on('click', lambda i=item: _select_item(ctx, state, i, 'batch' if is_batch else 'session')):
#         # Icon - fixed size, no shrink
#         with ui.element('div').classes(
#             f'w-5 h-5 rounded flex items-center justify-center flex-shrink-0 mt-0.5 '
#             f'{"bg-green-50" if is_batch else "bg-indigo-50"}'
#         ):
#             ui.icon(
#                 'batch_prediction' if is_batch else 'grid_on',
#                 size='xs'
#             ).classes(f'{"text-green-600" if is_batch else "text-indigo-600"}')
        
#         # Name and date - must truncate
#         with ui.column().classes('flex-grow gap-0 min-w-0 overflow-hidden'):
#             ui.label(name).classes('text-xs text-gray-700 truncate w-full').tooltip(name)
#             ui.label(date).classes('text-[10px] text-gray-400')


# def _build_list_panel(ctx: 'AppContext', state: dict):
#     """Build center list panel with tabs."""
#     with ui.column().classes('w-full h-full gap-0 px-4'):
        
#         # ===============================================================
#         # HEADER ROW - Tabs + Sort + Search
#         # ===============================================================
#         with ui.row().classes('w-full items-center justify-between py-3 border-b gap-4'):
#             with ui.row().classes('items-center gap-3'):
#                 with ui.row().classes('items-center p-1 bg-gray-100 rounded-lg gap-1'):
#                     state['tab_sessions'] = ui.button(
#                         'Sessions',
#                         icon='grid_on',
#                         on_click=lambda: _switch_tab(ctx, state, 'sessions')
#                     ).props('flat dense').classes(
#                         f'px-4 py-1.5 rounded-md tab-btn {"active" if state["active_tab"] == "sessions" else ""}'
#                     )
                    
#                     state['tab_batches'] = ui.button(
#                         'Batches',
#                         icon='batch_prediction',
#                         on_click=lambda: _switch_tab(ctx, state, 'batches')
#                     ).props('flat dense').classes(
#                         f'px-4 py-1.5 rounded-md tab-btn {"active" if state["active_tab"] == "batches" else ""}'
#                     )
                
#                 state['count_badge'] = ui.label('').classes(
#                     'text-xs text-gray-400 bg-gray-100 px-2 py-0.5 rounded-full'
#                 )
            
#             with ui.row().classes('items-center gap-3'):
#                 ui.select(
#                     options={
#                         'updated_at': 'Modified',
#                         'created_at': 'Created',
#                         'name': 'Name',
#                     },
#                     value=state['sort_by'],
#                     on_change=lambda e: _set_sort(ctx, state, e.value)
#                 ).classes('w-28').props('outlined dense borderless')
                
#                 ui.element('div').classes('w-px h-6 bg-gray-200')
                
#                 state['search_input'] = ui.input(placeholder='Search...') \
#                     .classes('w-40').props('outlined dense clearable') \
#                     .on('update:model-value', lambda e: _on_search_input(ctx, state, e.args))
        
#         # ===============================================================
#         # LIST CONTAINER
#         # ===============================================================
#         with ui.scroll_area().classes('w-full flex-grow'):
#             state['list_container'] = ui.column().classes('w-full gap-3 py-2')
#             _refresh_list(ctx, state)


# def _switch_tab(ctx: 'AppContext', state: dict, tab: str):
#     """Switch between sessions and batches."""
#     state['active_tab'] = tab
#     state['selected_item'] = None
#     state['selected_type'] = None
#     state['search_query'] = ''
#     state['expanded_batches'] = set()
    
#     if state.get('search_input'):
#         state['search_input'].value = ''
    
#     if state.get('tab_sessions'):
#         if tab == 'sessions':
#             state['tab_sessions'].classes(add='active')
#         else:
#             state['tab_sessions'].classes(remove='active')
    
#     if state.get('tab_batches'):
#         if tab == 'batches':
#             state['tab_batches'].classes(add='active')
#         else:
#             state['tab_batches'].classes(remove='active')
    
#     _update_create_button(ctx, state)
#     _build_left_panel(ctx, state)
#     _refresh_list(ctx, state)
#     _update_preview(ctx, state)


# def _refresh_list(ctx: 'AppContext', state: dict):
#     """Refresh the list based on active tab."""
#     container = state.get('list_container')
#     if not container:
#         return
    
#     container.clear()
    
#     is_sessions = state['active_tab'] == 'sessions'
#     items = state['sessions'] if is_sessions else state['batches']
    
#     # Filter by search
#     query = state.get('search_query', '').lower()
#     if query:
#         items = [i for i in items if query in (i.get('name') or '').lower()]
    
#     # Sort
#     sort_by = state.get('sort_by', 'created_at')
#     reverse = state.get('sort_order', 'desc') == 'desc'
#     if sort_by == 'name':
#         items = sorted(items, key=lambda x: (x.get('name') or '').lower(), reverse=reverse)
#     else:
#         items = sorted(items, key=lambda x: x.get(sort_by) or '', reverse=reverse)
    
#     tab_label = 'sessions' if is_sessions else 'batches'
#     if state.get('count_badge'):
#         state['count_badge'].text = f'{len(items)} {tab_label}'
    
#     with container:
#         if not items:
#             _build_empty_state(ctx, state)
#         else:
#             for item in items:
#                 if is_sessions:
#                     _build_session_row(ctx, state, item)
#                 else:
#                     _build_batch_row(ctx, state, item)


# def _build_empty_state(ctx: 'AppContext', state: dict):
#     """Build empty state."""
#     is_sessions = state['active_tab'] == 'sessions'
    
#     with ui.column().classes('w-full items-center py-12 gap-3'):
#         ui.icon('inbox', size='xl').classes('text-gray-300')
#         ui.label(f'No {"sessions" if is_sessions else "batches"} found').classes('text-gray-500')
        
#         if state.get('search_query'):
#             ui.button('Clear search', on_click=lambda: _clear_search(ctx, state)) \
#                 .props('flat dense')
#         else:
#             ui.button(
#                 f'Create {"Session" if is_sessions else "Batch"}',
#                 icon='add',
#                 on_click=lambda: _create_new(ctx, state, 'session' if is_sessions else 'batch')
#             ).props('outline dense color=primary')


# # def _build_session_row(ctx: 'AppContext', state: dict, item, is_sub_item: bool = False):
# #     """Build a session row."""
# #     item_id = item.get('id')
# #     name = item.get('name') or 'Unnamed'
# #     created = item.get('created_at')
# #     has_results = bool(item.get('current_results'))
# #     needs_recalc = item.get('needs_recalc', False)
# #     from_batch = bool(item.get('source_batch_item_id'))
    
# #     # Get grid info
# #     grid_info = None
# #     dataset_id = item.get('dataset_id')
# #     if dataset_id:
# #         try:
# #             dataset = ctx.datasets.get(dataset_id)
# #             if dataset and hasattr(dataset, 'df'):
# #                 rows, cols = dataset.df.shape
# #                 grid_info = f'{rows}×{cols}'
# #         except:
# #             pass
    
# #     # Check if selected
# #     selected = state.get('selected_item')
# #     selected_type = state.get('selected_type')
# #     is_selected = selected and selected.get('id') == item_id and selected_type == 'session'
    
# #     # Status
# #     if has_results and not needs_recalc:
# #         status = 'complete'
# #     elif needs_recalc:
# #         status = 'stale'
# #     else:
# #         status = 'pending'
    
# #     status_colors = {
# #         'complete': ('bg-green-500', 'text-green-600', 'Calculated'),
# #         'stale': ('bg-amber-500', 'text-amber-600', 'Needs Recalc'),
# #         'pending': ('bg-gray-300', 'text-gray-500', None),
# #     }
# #     dot_color, text_color, status_label = status_colors.get(status, status_colors['pending'])
    
# #     row_class = 'sub-session-row' if is_sub_item else 'session-row'
    
# #     with ui.card().classes(
# #         f'w-full {row_class} cursor-pointer p-0 {"selected" if is_selected else ""}'
# #     ).props('flat bordered').on('click', lambda i=item: _select_item(ctx, state, i, 'session')):
        
# #         with ui.row().classes('w-full items-center px-3 py-4 gap-2'):
# #             # Status dot
# #             ui.element('div').classes(f'w-1.5 h-5 rounded-full {dot_color} flex-shrink-0')
            
# #             # Icon
# #             with ui.element('div').classes('w-6 h-6 rounded flex items-center justify-center bg-indigo-50 flex-shrink-0'):
# #                 ui.icon('grid_on', size='xs').classes('text-indigo-600')
            
# #             # Content
# #             with ui.column().classes('flex-grow gap-0 min-w-0'):
# #                 ui.label(name).classes('text-sm font-medium text-gray-800 truncate leading-tight')
                
# #                 with ui.row().classes('items-center gap-2 text-[11px] text-gray-500'):
# #                     if created:
# #                         ui.label(_format_date(created))
# #                     if grid_info:
# #                         ui.label(f'• {grid_info}').classes('text-indigo-500')
# #                     if from_batch and not is_sub_item:
# #                         ui.label('• From Batch').classes('text-purple-500')
            
# #             # Status label or grid size
# #             if status_label:
# #                 ui.label(status_label).classes(f'text-[10px] font-medium {text_color} flex-shrink-0')
            
# #             # Open button
# #             ui.button(icon='arrow_forward', on_click=lambda i=item: _open_session(ctx, i)) \
# #                 .props('flat round dense size=xs stop-propagation').classes('text-gray-400 hover:text-primary flex-shrink-0')

# def _build_session_row(ctx: 'AppContext', state: dict, item, is_sub_item: bool = False):
#     """Build a session row."""
#     import json
    
#     item_id = item.get('id')
#     name = item.get('name') or 'Unnamed'
#     created = item.get('created_at')
#     has_results = bool(item.get('current_results'))
#     needs_recalc = item.get('needs_recalc', False)
#     from_batch = bool(item.get('source_batch_item_id'))
    
#     # Get pipe type and tube type from inputs
#     pipe_type = None
#     tube_type = None
#     inputs_data = item.get('current_inputs')
#     if inputs_data:
#         if isinstance(inputs_data, str):
#             try:
#                 inputs_data = json.loads(inputs_data)
#             except:
#                 inputs_data = {}
#         if isinstance(inputs_data, dict):
#             pipe_type = inputs_data.get('pipe_type')
#             # Only show tube type if pipe_type is Main Tube
#             if pipe_type and 'main' in pipe_type.lower():
#                 # print("INputs Debug:", inputs_data)
#                 tube_type = inputs_data.get('config_base_joint')
    
#     # Get remaining life from results
#     remaining_life = None
#     results_data = item.get('current_results')
#     if results_data:
#         if isinstance(results_data, str):
#             try:
#                 results_data = json.loads(results_data)
#             except:
#                 results_data = {}
#         if isinstance(results_data, dict):
#             # Try various paths
#             summary = results_data.get('summary', {})
#             if isinstance(summary, dict):
#                 remaining_life = summary.get('min_remaining_life') or summary.get('min_rl')
#             if remaining_life is None:
#                 remaining_life = results_data.get('min_remaining_life') or results_data.get('min_rl')
#             # Try direct fields from analysis results
#             if remaining_life is None:
#                 # Find minimum from all analysis types
#                 values = []
#                 for key in ['ep_remaining_life_years', 'ip_remaining_life_years', 
#                            'min_rl_cf_bottom_years', 'min_rl_cf_top_years',
#                            'min_rl_cf_bottom_sens_years', 'min_rl_cf_top_sens_years']:
#                     val = results_data.get(key)
#                     if val is not None and isinstance(val, (int, float)):
#                         values.append(val)
#                 if values:
#                     remaining_life = min(values)
    
#     # Check if selected
#     selected = state.get('selected_item')
#     selected_type = state.get('selected_type')
#     is_selected = selected and selected.get('id') == item_id and selected_type == 'session'
    
#     # Status
#     if has_results and not needs_recalc:
#         status = 'complete'
#         status_label = 'Calculated'
#     elif needs_recalc:
#         status = 'stale'
#         status_label = 'Needs Recalc'
#     else:
#         status = 'pending'
#         status_label = None
    
#     status_colors = {
#         'complete': ('bg-green-500', 'text-green-600'),
#         'stale': ('bg-amber-500', 'text-amber-600'),
#         'pending': ('bg-gray-300', 'text-gray-500'),
#     }
#     dot_color, text_color = status_colors.get(status, status_colors['pending'])
    
#     row_class = 'sub-session-row' if is_sub_item else 'session-row'
    
#     with ui.card().classes(
#         f'w-full {row_class} cursor-pointer p-0 {"selected" if is_selected else ""}'
#     ).props('flat bordered').on('click', lambda i=item: _select_item(ctx, state, i, 'session')):
        
#         with ui.row().classes('w-full items-center px-3 py-4 gap-2'):
#             # Status dot
#             ui.element('div').classes(f'w-1.5 h-5 rounded-full {dot_color} flex-shrink-0')
            
#             # Icon
#             with ui.element('div').classes('w-6 h-6 rounded flex items-center justify-center bg-indigo-50 flex-shrink-0'):
#                 ui.icon('grid_on', size='xs').classes('text-indigo-600')
            
#             # Content
#             with ui.column().classes('flex-grow gap-0 min-w-0'):
#                 ui.label(name).classes('text-sm font-medium text-gray-800 truncate leading-tight')
                
#                 with ui.row().classes('items-center gap-2 text-[11px] text-gray-500'):
#                     if created:
#                         ui.label(_format_date(created))
#                     if pipe_type:
#                         # Show pipe type with tube type if Main Tube
#                         if tube_type:
#                             ui.label(f'• {pipe_type} ({tube_type.capitalize()})').classes('text-indigo-500')
#                         else:
#                             ui.label(f'• {pipe_type}').classes('text-indigo-500')
#                     if from_batch and not is_sub_item:
#                         ui.label('• From Batch').classes('text-purple-500')
            
#             # Remaining life years OR status label
#             if remaining_life is not None:
#                 ui.label(f'{remaining_life:.0f}y').classes('text-sm font-semibold text-green-600 flex-shrink-0')
#             elif status_label:
#                 ui.label(status_label).classes(f'text-xs font-medium {text_color} flex-shrink-0')
            
#             # Open button
#             ui.button(icon='arrow_forward', on_click=lambda i=item: _open_session(ctx, i)) \
#                 .props('flat round dense size=xs stop-propagation').classes('text-gray-400 hover:text-primary flex-shrink-0')

# def _build_batch_row(ctx: 'AppContext', state: dict, item):
#     """Build a batch row with expandable items."""
#     item_id = item.get('id')
#     name = item.get('name') or 'Unnamed'
#     created = item.get('created_at')
#     total = item.get('total_files', 0)
#     completed = item.get('completed', 0)
    
#     # Check if selected
#     selected = state.get('selected_item')
#     selected_type = state.get('selected_type')
#     is_selected = selected and selected.get('id') == item_id and selected_type == 'batch'
    
#     # Check if expanded
#     is_expanded = item_id in state.get('expanded_batches', set())
    
#     # Status
#     status = _get_batch_status(item)
#     status_colors = {
#         'complete': ('bg-green-500', 'text-green-600', 'Complete'),
#         'in_progress': ('bg-amber-500', 'text-amber-600', 'In Progress'),
#         'pending': ('bg-gray-300', 'text-gray-500', None),
#     }
#     dot_color, text_color, status_label = status_colors.get(status, status_colors['pending'])
    
#     # Batch row
#     with ui.card().classes(
#         f'w-full session-row cursor-pointer p-0 {"selected" if is_selected else ""}'
#     ).props('flat bordered').on('click', lambda i=item: _select_item(ctx, state, i, 'batch')):
        
#         with ui.row().classes('w-full items-center px-3 py-4 gap-2'):
#             # Expand button
#             if total > 0:
#                 expand_btn = ui.button(
#                     icon='chevron_right',
#                     on_click=lambda bid=item_id: _toggle_batch_expand(ctx, state, bid)
#                 ).props('flat round dense size=xs stop-propagation').classes(
#                     f'text-gray-400 expand-btn {"expanded" if is_expanded else ""}'
#                 )
#             else:
#                 ui.element('div').classes('w-6')  # Spacer
            
#             # Status dot
#             ui.element('div').classes(f'w-1.5 h-5 rounded-full {dot_color} flex-shrink-0')
            
#             # Icon
#             with ui.element('div').classes('w-6 h-6 rounded flex items-center justify-center bg-green-50 flex-shrink-0'):
#                 ui.icon('batch_prediction', size='xs').classes('text-green-600')
            
#             # Content
#             with ui.column().classes('flex-grow gap-0 min-w-0'):
#                 ui.label(name).classes('text-sm font-medium text-gray-800 truncate leading-tight')
                
#                 with ui.row().classes('items-center gap-2 text-[11px] text-gray-500'):
#                     if created:
#                         ui.label(_format_date(created))
#                     if total > 0:
#                         ui.label(f'• {completed}/{total} files')
            
#             # Progress
#             if total > 0:
#                 pct = int((completed / total) * 100)
#                 ui.label(f'{pct}%').classes('text-xs font-medium text-gray-500 flex-shrink-0')
#             elif status_label:
#                 ui.label(status_label).classes(f'text-[10px] font-medium {text_color} flex-shrink-0')
            
#             # Open button
#             ui.button(icon='arrow_forward', on_click=lambda i=item: _open_batch(ctx, i)) \
#                 .props('flat round dense size=xs stop-propagation').classes('text-gray-400 hover:text-primary flex-shrink-0')
    
#     # Expanded batch items
#     if is_expanded:
#         _build_batch_items(ctx, state, item_id)

# def _build_batch_items(ctx: 'AppContext', state: dict, batch_id: str):
#     """Build item sub-rows for an expanded batch."""
#     # Load items if not cached
#     if batch_id not in state.get('batch_items', {}):
#         try:
#             batch = ctx.batch_service.get_batch_session(batch_id)
#             items = batch.get('items', []) if batch else []
#             state['batch_items'][batch_id] = items
#         except Exception as e:
#             logger.error(f"Error loading batch items: {e}")
#             state['batch_items'][batch_id] = []
    
#     items = state['batch_items'].get(batch_id, [])
    
#     if not items:
#         with ui.element('div').classes('ml-8 py-2 px-3 text-xs text-gray-400 italic'):
#             ui.label('No files in this batch')
#         return
    
#     # Track how many to show (default 10, can expand)
#     show_key = f'show_count_{batch_id}'
#     if show_key not in state:
#         state[show_key] = 10
    
#     show_count = state[show_key]
#     visible_items = items[:show_count]
#     remaining = len(items) - show_count
    
#     with ui.column().classes('w-full gap-2 py-2 pl-8'):
#         for item in visible_items:
#             _build_batch_item_row(ctx, state, item, batch_id)
        
#         # Show more / Show all buttons
#         if remaining > 0:
#             with ui.row().classes('w-full justify-center gap-2 pt-2'):
#                 def show_more(bid=batch_id, key=show_key):
#                     state[key] = state[key] + 10
#                     _refresh_list(ctx, state)
                
#                 def show_all(bid=batch_id, key=show_key, total=len(items)):
#                     state[key] = total
#                     _refresh_list(ctx, state)
                
#                 ui.button(f'Show 10 more', icon='expand_more', on_click=show_more) \
#                     .props('flat dense size=sm').classes('text-gray-500')
#                 ui.button(f'Show all ({remaining} remaining)', icon='unfold_more', on_click=show_all) \
#                     .props('flat dense size=sm').classes('text-gray-500')


# def _build_batch_item_row(ctx: 'AppContext', state: dict, item: dict, batch_id: str):
#     """Build a single batch item row as a card (matching fatigue design exactly)."""
#     import json
    
#     item_id = item.get('id')
#     filename = item.get('filename', 'Unknown')
#     status = item.get('status', 'pending')
#     created = item.get('created_at')
    
#     # Check if selected
#     selected = state.get('selected_item')
#     selected_type = state.get('selected_type')
#     is_selected = selected and selected.get('id') == item_id and selected_type == 'batch_item'
    
#     # Get remaining life from results_summary or analysis_summary
#     remaining_life = None
    
#     results_summary = item.get('results_summary')
#     if results_summary:
#         if isinstance(results_summary, str):
#             try:
#                 results_summary = json.loads(results_summary)
#             except:
#                 results_summary = {}
#         if isinstance(results_summary, dict):
#             remaining_life = results_summary.get('min_rl')
    
#     if remaining_life is None:
#         analysis_summary = item.get('analysis_summary')
#         if analysis_summary:
#             if isinstance(analysis_summary, str):
#                 try:
#                     analysis_summary = json.loads(analysis_summary)
#                 except:
#                     analysis_summary = {}
#             if isinstance(analysis_summary, dict):
#                 remaining_life = analysis_summary.get('min_remaining_life')
    
#     # Status configuration
#     status_config = {
#         'complete': ('bg-green-500', 'text-green-600'),
#         'error': ('bg-red-500', 'text-red-600'),
#         'processing': ('bg-blue-500', 'text-blue-600'),
#         'pending': ('bg-gray-300', 'text-gray-500'),
#     }
#     dot_color, text_color = status_config.get(status, status_config['pending'])
    
#     # Card with proper selection highlighting
#     with ui.card().classes(
#         f'w-full sub-session-row cursor-pointer p-0 {"selected" if is_selected else ""}'
#     ).props('flat bordered').on('click', lambda i=item: _select_batch_item(ctx, state, i, batch_id)):
            
#         with ui.row().classes('w-full items-center px-3 py-4 gap-2'):
#             # Status dot (matches fatigue)
#             ui.element('div').classes(f'w-1.5 h-5 rounded-full {dot_color} flex-shrink-0')
            
#             # File icon (matches fatigue orange icon style)
#             with ui.element('div').classes('w-6 h-6 rounded flex items-center justify-center bg-indigo-50 flex-shrink-0'):
#                 ui.icon('description', size='xs').classes('text-indigo-600')
            
#             # Content - filename and date
#             with ui.column().classes('flex-grow gap-0 min-w-0'):
#                 ui.label(filename).classes('text-sm font-medium text-gray-800 truncate leading-tight')
#                 if created:
#                     ui.label(_format_date(created)).classes('text-[11px] text-gray-500')
            
#             # Remaining life (like fatigue shows "11y", "59y" in green)
#             if remaining_life is not None:
#                 ui.label(f'{remaining_life:.0f}y').classes('text-sm font-semibold text-green-600 flex-shrink-0')
#             elif status == 'complete':
#                 ui.label('Complete').classes(f'text-xs font-medium {text_color} flex-shrink-0')
#             elif status == 'error':
#                 ui.label('Error').classes(f'text-xs font-medium {text_color} flex-shrink-0')
#             elif status == 'processing':
#                 ui.label('Processing').classes(f'text-xs font-medium {text_color} flex-shrink-0')
            
#             # Arrow button
#             ui.button(
#                 icon='arrow_forward',
#                 on_click=lambda bid=batch_id, iid=item_id: _open_batch_item(ctx, bid, iid)
#             ).props('flat round dense size=xs stop-propagation').classes('text-gray-400 hover:text-primary flex-shrink-0')


# def _open_batch_item(ctx: 'AppContext', batch_id: str, item_id: str):
#     """Open a batch item by creating/reusing a session."""
#     try:
#         session_id = ctx.batch_service.open_batch_item_in_session(batch_id, item_id)
#         ui.navigate.to(f'/corrosion/lml/session/{session_id}/calc')
#     except Exception as e:
#         ui.notify(f'Failed to open item: {e}', type='negative')


# def _select_batch_item(ctx: 'AppContext', state: dict, item: dict, batch_id: str):
#     """Select a batch item."""
#     item['_batch_id'] = batch_id
#     state['selected_item'] = item
#     state['selected_type'] = 'batch_item'
#     _update_preview(ctx, state)
#     _refresh_list(ctx, state)




# def _toggle_batch_expand(ctx: 'AppContext', state: dict, batch_id: str):
#     """Toggle batch expansion."""
#     expanded = state.get('expanded_batches', set())
    
#     if batch_id in expanded:
#         expanded.discard(batch_id)
#     else:
#         expanded.add(batch_id)
    
#     state['expanded_batches'] = expanded
#     _refresh_list(ctx, state)


# def _update_preview(ctx: 'AppContext', state: dict):
#     """Update preview panel."""
#     container = state.get('preview_container')
#     if not container:
#         return
    
#     container.clear()
#     item = state.get('selected_item')
#     selected_type = state.get('selected_type')
#     is_sessions_tab = state['active_tab'] == 'sessions'
    
#     # with container:
#     #     if not item:
#     #         # Empty state
#     #         with ui.card().classes('w-full').props('flat bordered'):
#     #             with ui.column().classes('w-full items-center py-8 gap-2'):
#     #                 ui.label('Preview').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide mb-4')
#     #                 ui.icon('touch_app', size='md').classes('text-gray-300')
#     #                 ui.label(f'Select a {"session" if is_sessions_tab else "batch or item"}').classes('text-sm text-gray-500')
#     #                 ui.label('to see details').classes('text-xs text-gray-400')
#     #     else:
#     #         if selected_type == 'session':
#     #             _build_session_preview(ctx, state, item)
#     #         else:
#     #             _build_batch_preview(ctx, state, item)

#     with container:
#         if not item:
#             # Empty state
#             with ui.card().classes('w-full').props('flat bordered'):
#                 with ui.column().classes('w-full items-center py-8 gap-2'):
#                     ui.label('Preview').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide mb-4')
#                     ui.icon('touch_app', size='md').classes('text-gray-300')
#                     ui.label(f'Select a {"session" if is_sessions_tab else "batch or item"}').classes('text-sm text-gray-500')
#                     ui.label('to see details').classes('text-xs text-gray-400')
#         else:
#             if selected_type == 'session':
#                 _build_session_preview(ctx, state, item)
#             elif selected_type == 'batch_item':
#                 _build_batch_item_preview(ctx, state, item)
#             else:
#                 _build_batch_preview(ctx, state, item)


# # def _build_session_preview(ctx: 'AppContext', state: dict, item):
# #     """Build session preview."""
# #     name = item.get('name') or 'Unnamed'
# #     created = item.get('created_at')
# #     has_results = bool(item.get('current_results'))
# #     needs_recalc = item.get('needs_recalc', False)
# #     from_batch = bool(item.get('source_batch_item_id'))
# #     dataset_id = item.get('dataset_id')
    
# #     # Get grid and file info
# #     grid_info = None
# #     filename = None
# #     if dataset_id:
# #         try:
# #             dataset = ctx.datasets.get(dataset_id)
# #             if dataset:
# #                 if hasattr(dataset, 'df'):
# #                     rows, cols = dataset.df.shape
# #                     grid_info = f'{rows} × {cols}'
# #                 if hasattr(dataset, 'source_filename'):
# #                     filename = dataset.source_filename
# #         except:
# #             pass
    
# #     # Status
# #     if has_results and not needs_recalc:
# #         status = 'complete'
# #     elif needs_recalc:
# #         status = 'stale'
# #     else:
# #         status = 'pending'
    
# #     status_config = {
# #         'complete': ('bg-green-100', 'text-green-700', 'Calculated'),
# #         'stale': ('bg-amber-100', 'text-amber-700', 'Needs Recalc'),
# #         'pending': ('bg-gray-100', 'text-gray-600', 'Pending'),
# #     }
# #     status_bg, status_text, status_label = status_config.get(status, status_config['pending'])
    
# #     with ui.card().classes('w-full').props('flat bordered'):
# #         with ui.column().classes('w-full p-3 gap-3'):
# #             ui.label('Preview').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
            
# #             # Header
# #             with ui.row().classes('w-full items-start gap-3'):
# #                 with ui.element('div').classes('w-10 h-10 rounded-lg flex items-center justify-center bg-indigo-100 flex-shrink-0'):
# #                     ui.icon('grid_on', size='sm').classes('text-indigo-600')
                
# #                 with ui.column().classes('flex-grow gap-0 min-w-0'):
# #                     ui.label(name).classes('font-semibold text-gray-800 truncate')
# #                     ui.label('Session').classes('text-xs text-gray-500')
            
# #             # Status
# #             ui.label(status_label).classes(f'text-xs font-medium px-2 py-1 rounded-full {status_bg} {status_text}')
            
# #             # Grid info
# #             if grid_info or filename:
# #                 ui.separator()
                
# #                 with ui.column().classes('w-full gap-2'):
# #                     ui.label('Grid Data').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
                    
# #                     if grid_info:
# #                         with ui.row().classes('w-full items-baseline gap-1'):
# #                             ui.label(grid_info).classes('text-2xl font-bold text-indigo-600')
# #                             ui.label('grid').classes('text-sm text-gray-500')
                    
# #                     if filename:
# #                         with ui.row().classes('w-full items-center gap-2'):
# #                             ui.icon('insert_drive_file', size='xs').classes('text-gray-400')
# #                             ui.label(filename).classes('text-xs text-gray-600 truncate')
            
# #             # Results summary (if calculated)
# #             if has_results:
# #                 ui.separator()
# #                 _build_results_section(item.get('current_results'))
# #             # if has_results:
# #             #     ui.separator()
                
# #             #     with ui.column().classes('w-full gap-2'):
# #             #         ui.label('Results').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
                    
# #             #         results = item.get('current_results', {})
                    
# #             #         # Parse JSON string if needed
# #             #         if isinstance(results, str):
# #             #             try:
# #             #                 import json
# #             #                 results = json.loads(results)
# #             #             except:
# #             #                 results = {}
                    
                    
# #             #         # Show minimum remaining life if available
# #             #         # min_rl = results.get('summary', {}).get('min_remaining_life')
# #             #         min_rl = results.get('summary', {}).get('min_remaining_life') if isinstance(results, dict) else None
# #             #         if min_rl is not None:
# #             #             with ui.row().classes('w-full items-baseline gap-1'):
# #             #                 ui.label(f'{min_rl:.1f}').classes('text-2xl font-bold text-green-600')
# #             #                 ui.label('years min').classes('text-sm text-gray-500')
# #             #         else:
# #             #             ui.label('Results available').classes('text-xs text-green-600')
            
# #             # Stale warning
# #             if status == 'stale':
# #                 with ui.row().classes('w-full items-center gap-2 p-2 bg-amber-50 rounded'):
# #                     ui.icon('warning', size='xs').classes('text-amber-600')
# #                     ui.label('Inputs changed since calculation').classes('text-xs text-amber-700')
            
# #             ui.separator()
            
# #             # Details
# #             with ui.column().classes('w-full gap-1'):
# #                 with ui.row().classes('w-full items-center justify-between'):
# #                     ui.label('Created').classes('text-xs text-gray-500')
# #                     ui.label(_format_date(created) or '-').classes('text-xs text-gray-700')
                
# #                 if from_batch:
# #                     with ui.row().classes('w-full items-center justify-between'):
# #                         ui.label('Source').classes('text-xs text-gray-500')
# #                         ui.label('From Batch').classes('text-xs text-purple-600')
    
# #     # Actions
# #     with ui.row().classes('w-full gap-2 mt-3'):
# #         ui.button('Open', icon='open_in_new', on_click=lambda: _open_session(ctx, item)) \
# #             .props('unelevated color=primary').classes('flex-grow')
        
# #         ui.button(icon='download', on_click=lambda: _export_session(ctx, item)) \
# #             .props('outline').tooltip('Export Session')
        
# #         ui.button(icon='delete', on_click=lambda: _confirm_delete(ctx, state, item, 'session')) \
# #             .props('outline color=negative')


# def _build_session_preview(ctx: 'AppContext', state: dict, item):
#     """Build session preview - identical to batch item preview."""
#     import json
    
#     name = item.get('name') or 'Unnamed'
#     item_id = item.get('id')
#     created = item.get('created_at')
#     has_results = bool(item.get('current_results'))
#     needs_recalc = item.get('needs_recalc', False)
#     from_batch = bool(item.get('source_batch_item_id'))
#     dataset_id = item.get('dataset_id')
    
#     # Get pipe type and tube type from inputs
#     pipe_type = None
#     tube_type = None
#     inputs_data = item.get('current_inputs')
#     if inputs_data:
#         if isinstance(inputs_data, str):
#             try:
#                 inputs_data = json.loads(inputs_data)
#             except:
#                 inputs_data = {}
#         if isinstance(inputs_data, dict):
#             pipe_type = inputs_data.get('pipe_type')
#             # Only show tube type if pipe_type is Main Tube
#             if pipe_type and 'main' in pipe_type.lower():
#                 tube_type = inputs_data.get('config_base_joint')
    
#     # Get grid info and filename
#     grid_info = None
#     filename = None
#     if dataset_id:
#         try:
#             dataset = ctx.datasets.get(dataset_id)
#             if dataset:
#                 if hasattr(dataset, 'df'):
#                     rows, cols = dataset.df.shape
#                     grid_info = f'{rows} × {cols}'
#                 if hasattr(dataset, 'source_filename'):
#                     filename = dataset.source_filename
#         except:
#             pass
    
#     # Get remaining life and breakdown from results
#     remaining_life = None
#     results_breakdown = {}
#     has_sensitivity = False
    
#     results_data = item.get('current_results')
#     if results_data:
#         if isinstance(results_data, str):
#             try:
#                 results_data = json.loads(results_data)
#             except:
#                 results_data = {}
#         if isinstance(results_data, dict):
#             # Get individual analysis results
#             collapse_rl = results_data.get('ep_remaining_life_years')
#             burst_rl = results_data.get('ip_remaining_life_years')
#             cf_bottom_rl = results_data.get('min_rl_cf_bottom_years')
#             cf_top_rl = results_data.get('min_rl_cf_top_years')
#             cf_bottom_sens_rl = results_data.get('min_rl_cf_bottom_sens_years')
#             cf_top_sens_rl = results_data.get('min_rl_cf_top_sens_years')
            
#             # Check for sensitivity
#             has_sensitivity = cf_bottom_sens_rl is not None or cf_top_sens_rl is not None
            
#             # Build breakdown
#             results_breakdown = {
#                 'Collapse': collapse_rl,
#                 'Burst': burst_rl,
#                 'CF Bottom': cf_bottom_rl,
#                 'CF Top': cf_top_rl,
#             }
            
#             if has_sensitivity:
#                 results_breakdown['CF Bottom (Sens)'] = cf_bottom_sens_rl
#                 results_breakdown['CF Top (Sens)'] = cf_top_sens_rl
            
#             # Calculate min remaining life
#             all_values = [v for v in [collapse_rl, burst_rl, cf_bottom_rl, cf_top_rl, 
#                                        cf_bottom_sens_rl, cf_top_sens_rl] 
#                          if v is not None and isinstance(v, (int, float))]
#             if all_values:
#                 remaining_life = min(all_values)
            
#             # Fallback to summary if available
#             if remaining_life is None:
#                 summary = results_data.get('summary', {})
#                 if isinstance(summary, dict):
#                     remaining_life = summary.get('min_remaining_life') or summary.get('min_rl')
    
#     # Status
#     if has_results and not needs_recalc:
#         status = 'complete'
#         status_label = 'Calculated'
#     elif needs_recalc:
#         status = 'stale'
#         status_label = 'Needs Recalc'
#     else:
#         status = 'pending'
#         status_label = 'Pending'
    
#     status_config = {
#         'complete': ('bg-green-100', 'text-green-700'),
#         'stale': ('bg-amber-100', 'text-amber-700'),
#         'pending': ('bg-gray-100', 'text-gray-600'),
#     }
#     status_bg, status_text = status_config.get(status, status_config['pending'])
    
#     with ui.card().classes('w-full').props('flat bordered'):
#         with ui.column().classes('w-full p-3 gap-3'):
#             ui.label('Preview').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
            
#             # Header
#             with ui.row().classes('w-full items-start gap-3 flex-nowrap'):
#                 with ui.element('div').classes('w-10 h-10 rounded-lg flex items-center justify-center bg-indigo-100 flex-shrink-0'):
#                     ui.icon('grid_on', size='sm').classes('text-indigo-600')
                
#                 with ui.column().classes('flex-grow gap-0 min-w-0 overflow-hidden'):
#                     ui.label(name).classes('font-semibold text-gray-800 truncate').tooltip(name)
#                     ui.label('Session').classes('text-xs text-gray-500')
            
#             # Status + Sensitivity badge
#             with ui.row().classes('items-center gap-2'):
#                 ui.label(status_label).classes(f'text-xs font-medium px-2 py-1 rounded-full {status_bg} {status_text}')
#                 if has_sensitivity:
#                     ui.label('+ Sensitivity').classes('text-xs font-medium px-2 py-1 rounded-full bg-purple-100 text-purple-700')
            
#             # Pipe type and tube type
#             if pipe_type:
#                 with ui.row().classes('w-full items-center gap-2'):
#                     ui.icon('settings', size='xs').classes('text-gray-400')
#                     if tube_type:
#                         ui.label(f'{pipe_type} ({tube_type.capitalize()})').classes('text-sm text-gray-700 font-medium')
#                     else:
#                         ui.label(pipe_type).classes('text-sm text-gray-700 font-medium')
            
#             # Grid info
#             if grid_info:
#                 ui.separator()
#                 with ui.column().classes('w-full gap-2'):
#                     ui.label('Grid Data').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
#                     with ui.row().classes('w-full items-baseline gap-1'):
#                         ui.label(grid_info).classes('text-xl font-bold text-indigo-600')
#                         ui.label('grid').classes('text-sm text-gray-500')
                    
#                     if filename:
#                         with ui.row().classes('w-full items-center gap-2'):
#                             ui.icon('insert_drive_file', size='xs').classes('text-gray-400')
#                             ui.label(filename).classes('text-xs text-gray-600 truncate')
            
#             # Results (if complete)
#             if status == 'complete' and remaining_life is not None:
#                 ui.separator()
#                 with ui.column().classes('w-full gap-2'):
#                     ui.label('Results').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
                    
#                     # Main remaining life
#                     with ui.row().classes('w-full items-baseline gap-1'):
#                         ui.label(f'{remaining_life:.1f}').classes('text-2xl font-bold text-green-600')
#                         ui.label('years min').classes('text-sm text-gray-500')
                    
#                     # Breakdown - all results including sensitivity
#                     with ui.column().classes('w-full gap-1 mt-2'):
#                         for label, value in results_breakdown.items():
#                             if value is not None:
#                                 is_sens = 'Sens' in label
#                                 with ui.row().classes('w-full items-center justify-between'):
#                                     ui.label(label).classes(f'text-xs {"text-purple-600" if is_sens else "text-gray-500"}')
#                                     ui.label(f'{value:.0f}y').classes(f'text-xs font-medium {"text-purple-700" if is_sens else "text-gray-700"}')
            
#             # Stale warning
#             if status == 'stale':
#                 with ui.row().classes('w-full items-center gap-2 p-2 bg-amber-50 rounded'):
#                     ui.icon('warning', size='xs').classes('text-amber-600')
#                     ui.label('Inputs changed since calculation').classes('text-xs text-amber-700')
            
#             ui.separator()
            
#             # Details
#             with ui.column().classes('w-full gap-1'):
#                 with ui.row().classes('w-full items-center justify-between'):
#                     ui.label('Created').classes('text-xs text-gray-500')
#                     ui.label(_format_date(created) or '-').classes('text-xs text-gray-700')
                
#                 if from_batch:
#                     with ui.row().classes('w-full items-center justify-between'):
#                         ui.label('Source').classes('text-xs text-gray-500')
#                         ui.label('From Batch').classes('text-xs text-purple-600')
    
#     # Actions - same as batch item
#     with ui.row().classes('w-full gap-2 mt-3'):
#         ui.button('Open', icon='open_in_new', on_click=lambda: _open_session(ctx, item)) \
#             .props('unelevated color=primary').classes('flex-grow')
        
#         ui.button(icon='download', on_click=lambda: _export_session(ctx, item)) \
#             .props('outline').tooltip('Export Session')
        
#         ui.button(icon='delete', on_click=lambda: _confirm_delete(ctx, state, item, 'session')) \
#             .props('outline color=negative')

# def _build_batch_preview(ctx: 'AppContext', state: dict, item):
#     """Build batch preview."""
#     name = item.get('name') or 'Unnamed'
#     created = item.get('created_at')
    
#     # Get counts from the correct fields
#     total = item.get('total_files', 0)
#     completed = item.get('completed', 0)  # This is the correct field from list_batch_sessions
#     errors = item.get('errors', 0)
#     pending = item.get('pending', 0)
    
#     # Fallback: if completed is 0 but we have complete_files, use that
#     if completed == 0:
#         completed = item.get('complete_files', 0)
#     if errors == 0:
#         errors = item.get('error_files', 0)
    
#     status = _get_batch_status(item)
#     status_config = {
#         'complete': ('bg-green-100', 'text-green-700', 'Complete'),
#         'in_progress': ('bg-amber-100', 'text-amber-700', 'In Progress'),
#         'pending': ('bg-gray-100', 'text-gray-600', 'Pending'),
#     }
#     status_bg, status_text, status_label = status_config.get(status, status_config['pending'])
    
#     with ui.card().classes('w-full').props('flat bordered'):
#         with ui.column().classes('w-full p-3 gap-3'):
#             ui.label('Preview').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
            
#             # Header
#             with ui.row().classes('w-full items-start gap-3 flex-nowrap'):
#                 with ui.element('div').classes('w-10 h-10 rounded-lg flex items-center justify-center bg-green-100 flex-shrink-0'):
#                     ui.icon('batch_prediction', size='sm').classes('text-green-600')
                
#                 with ui.column().classes('flex-grow gap-0 min-w-0'):
#                     ui.label(name).classes('font-semibold text-gray-800 truncate').tooltip(name)
#                     ui.label('Batch').classes('text-xs text-gray-500')
            
#             # Status
#             ui.label(status_label).classes(f'text-xs font-medium px-2 py-1 rounded-full {status_bg} {status_text}')
            
#             ui.separator()
            
#             # Progress
#             with ui.column().classes('w-full gap-2'):
#                 ui.label('Progress').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
                
#                 with ui.row().classes('w-full items-baseline gap-1'):
#                     ui.label(f'{completed}').classes('text-2xl font-bold text-primary')
#                     ui.label(f'/ {total} files').classes('text-sm text-gray-500')
                
#                 if total > 0:
#                     pct = int((completed / total) * 100)
#                     with ui.column().classes('w-full gap-1'):
#                         with ui.element('div').classes('w-full h-2 bg-gray-200 rounded-full overflow-hidden'):
#                             ui.element('div').classes('h-full bg-primary rounded-full').style(f'width: {pct}%;')
#                         ui.label(f'{pct}% complete').classes('text-xs text-gray-500')
                
#                 # Show breakdown
#                 with ui.row().classes('w-full gap-4 mt-2'):
#                     with ui.row().classes('items-center gap-1'):
#                         ui.element('div').classes('w-2 h-2 rounded-full bg-green-500')
#                         ui.label(f'{completed} complete').classes('text-xs text-gray-600')
                    
#                     if pending > 0:
#                         with ui.row().classes('items-center gap-1'):
#                             ui.element('div').classes('w-2 h-2 rounded-full bg-gray-300')
#                             ui.label(f'{pending} pending').classes('text-xs text-gray-600')
                    
#                     if errors > 0:
#                         with ui.row().classes('items-center gap-1'):
#                             ui.element('div').classes('w-2 h-2 rounded-full bg-red-500')
#                             ui.label(f'{errors} errors').classes('text-xs text-red-600')
            
#             ui.separator()
            
#             # Details
#             with ui.column().classes('w-full gap-1'):
#                 with ui.row().classes('w-full items-center justify-between'):
#                     ui.label('Created').classes('text-xs text-gray-500')
#                     ui.label(_format_date(created) or '-').classes('text-xs text-gray-700')
    
#     # Actions
#     with ui.row().classes('w-full gap-2 mt-3'):
#         ui.button('Open', icon='open_in_new', on_click=lambda: _open_batch(ctx, item)) \
#             .props('unelevated color=primary').classes('flex-grow')
        
#         ui.button(icon='download', on_click=lambda: _export_batch(ctx, item)) \
#             .props('outline').tooltip('Export Batch')
        
#         ui.button(icon='delete', on_click=lambda: _confirm_delete(ctx, state, item, 'batch')) \
#             .props('outline color=negative')


# def _build_batch_item_preview(ctx: 'AppContext', state: dict, item: dict):
#     """Build batch item preview with full details."""
#     import json
    
#     filename = item.get('filename', 'Unknown')
#     status = item.get('status', 'pending')
#     batch_id = item.get('_batch_id')
#     item_id = item.get('id')
#     error_msg = item.get('error_message')
#     created = item.get('created_at')
#     completed = item.get('completed_at')
#     dataset_id = item.get('dataset_id')
    
#     # Get pipe type from inputs
#     pipe_type = None
#     inputs_data = item.get('inputs')
#     if inputs_data:
#         if isinstance(inputs_data, str):
#             try:
#                 inputs_data = json.loads(inputs_data)
#             except:
#                 inputs_data = {}
#         if isinstance(inputs_data, dict):
#             pipe_type = inputs_data.get('pipe_type')
    
#     # Get grid info
#     grid_info = None
#     if dataset_id:
#         try:
#             dataset = ctx.datasets.get(dataset_id)
#             if dataset and hasattr(dataset, 'df'):
#                 rows, cols = dataset.df.shape
#                 grid_info = f'{rows} × {cols}'
#         except:
#             pass
    
#     # Get remaining life and breakdown from results_summary
#     remaining_life = None
#     results_breakdown = {}
#     has_sensitivity = False
    
#     results_summary = item.get('results_summary')
#     if results_summary:
#         if isinstance(results_summary, str):
#             try:
#                 results_summary = json.loads(results_summary)
#             except:
#                 results_summary = {}
#         if isinstance(results_summary, dict):
#             remaining_life = results_summary.get('min_rl')
            
#             # Check if sensitivity results exist
#             cf_bottom_sens = results_summary.get('cf_bottom_sens_rl')
#             cf_top_sens = results_summary.get('cf_top_sens_rl')
#             has_sensitivity = cf_bottom_sens is not None or cf_top_sens is not None
            
#             results_breakdown = {
#                 'Collapse': results_summary.get('collapse_rl'),
#                 'Burst': results_summary.get('burst_rl'),
#                 'CF Bottom': results_summary.get('cf_bottom_rl'),
#                 'CF Top': results_summary.get('cf_top_rl'),
#             }
            
#             # Add sensitivity results if available
#             if has_sensitivity:
#                 results_breakdown['CF Bottom (Sens)'] = cf_bottom_sens
#                 results_breakdown['CF Top (Sens)'] = cf_top_sens
    
#     status_config = {
#         'complete': ('bg-green-100', 'text-green-700', 'Complete'),
#         'error': ('bg-red-100', 'text-red-700', 'Error'),
#         'processing': ('bg-blue-100', 'text-blue-700', 'Processing'),
#         'pending': ('bg-gray-100', 'text-gray-600', 'Pending'),
#     }
#     status_bg, status_text, status_label = status_config.get(status, status_config['pending'])
    
#     with ui.card().classes('w-full').props('flat bordered'):
#         with ui.column().classes('w-full p-3 gap-3'):
#             ui.label('Preview').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
            
#             # Header
#             with ui.row().classes('w-full items-start gap-3 flex-nowrap'):
#                 with ui.element('div').classes('w-10 h-10 rounded-lg flex items-center justify-center bg-indigo-100 flex-shrink-0'):
#                     ui.icon('description', size='sm').classes('text-indigo-600')
                
#                 with ui.column().classes('flex-grow gap-0 min-w-0 overflow-hidden'):
#                     ui.label(filename).classes('font-semibold text-gray-800 truncate').tooltip(filename)
#                     ui.label('Batch Item').classes('text-xs text-gray-500')
                    
#             # Status + Sensitivity badge
#             with ui.row().classes('items-center gap-2'):
#                 ui.label(status_label).classes(f'text-xs font-medium px-2 py-1 rounded-full {status_bg} {status_text}')
#                 if has_sensitivity:
#                     ui.label('+ Sensitivity').classes('text-xs font-medium px-2 py-1 rounded-full bg-purple-100 text-purple-700')
            
#             # Pipe type
#             if pipe_type:
#                 with ui.row().classes('w-full items-center gap-2'):
#                     ui.icon('settings', size='xs').classes('text-gray-400')
#                     ui.label(pipe_type).classes('text-sm text-gray-700 font-medium')
            
#             # Grid info
#             if grid_info:
#                 ui.separator()
#                 with ui.column().classes('w-full gap-2'):
#                     ui.label('Grid Data').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
#                     with ui.row().classes('w-full items-baseline gap-1'):
#                         ui.label(grid_info).classes('text-xl font-bold text-indigo-600')
#                         ui.label('grid').classes('text-sm text-gray-500')
            
#             # Results (if complete)
#             if status == 'complete' and remaining_life is not None:
#                 ui.separator()
#                 with ui.column().classes('w-full gap-2'):
#                     ui.label('Results').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
                    
#                     # Main remaining life
#                     with ui.row().classes('w-full items-baseline gap-1'):
#                         ui.label(f'{remaining_life:.1f}').classes('text-2xl font-bold text-green-600')
#                         ui.label('years min').classes('text-sm text-gray-500')
                    
#                     # Breakdown - regular results
#                     with ui.column().classes('w-full gap-1 mt-2'):
#                         for name, value in results_breakdown.items():
#                             if value is not None:
#                                 # Highlight sensitivity rows
#                                 is_sens = 'Sens' in name
#                                 with ui.row().classes('w-full items-center justify-between'):
#                                     ui.label(name).classes(f'text-xs {"text-purple-600" if is_sens else "text-gray-500"}')
#                                     ui.label(f'{value:.0f}y').classes(f'text-xs font-medium {"text-purple-700" if is_sens else "text-gray-700"}')
            
#             # Error message
#             if status == 'error' and error_msg:
#                 ui.separator()
#                 with ui.row().classes('w-full items-start gap-2 p-2 bg-red-50 rounded'):
#                     ui.icon('error', size='xs').classes('text-red-600 mt-0.5')
#                     ui.label(error_msg).classes('text-xs text-red-700')
            
#             ui.separator()
            
#             # Details
#             with ui.column().classes('w-full gap-1'):
#                 with ui.row().classes('w-full items-center justify-between'):
#                     ui.label('Created').classes('text-xs text-gray-500')
#                     ui.label(_format_date(created) or '-').classes('text-xs text-gray-700')
                
#                 if completed:
#                     with ui.row().classes('w-full items-center justify-between'):
#                         ui.label('Completed').classes('text-xs text-gray-500')
#                         ui.label(_format_date(completed) or '-').classes('text-xs text-gray-700')
    
#     # Actions - Open, Export, Delete
#     with ui.row().classes('w-full gap-2 mt-3'):
#         ui.button('Open', icon='open_in_new', 
#                  on_click=lambda: _open_batch_item(ctx, batch_id, item_id)) \
#             .props('unelevated color=primary').classes('flex-grow')
        
#         ui.button(icon='download', on_click=lambda: _export_batch_item(ctx, batch_id, item_id)) \
#             .props('outline').tooltip('Export Item')
        
#         ui.button(icon='delete', on_click=lambda: _confirm_delete_batch_item(ctx, state, item, batch_id)) \
#             .props('outline color=negative').tooltip('Remove from Batch')

# # ===============================================================================
# # HELPER FUNCTIONS
# # ===============================================================================

# # def _build_results_section(results_data):
# #     """Build results section for preview."""
# #     import json
    
# #     # Parse JSON string if needed
# #     if isinstance(results_data, str):
# #         try:
# #             results_data = json.loads(results_data)
# #         except:
# #             results_data = {}
    
# #     if not isinstance(results_data, dict):
# #         ui.label('Results available').classes('text-xs text-green-600')
# #         return
    
# #     with ui.column().classes('w-full gap-2'):
# #         ui.label('Results').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
        
# #         # Try to find remaining life in various places
# #         min_rl = None
        
# #         # Check summary
# #         summary = results_data.get('summary', {})
# #         if isinstance(summary, dict):
# #             min_rl = summary.get('min_remaining_life') or summary.get('minimum_remaining_life')
        
# #         # Check direct fields
# #         if min_rl is None:
# #             min_rl = results_data.get('min_remaining_life') or results_data.get('minimum_remaining_life')
        
# #         # Check remaining_life_results
# #         rl_results = results_data.get('remaining_life_results', {})
# #         if isinstance(rl_results, dict) and min_rl is None:
# #             # Find minimum from all load cases
# #             for load_key, load_data in rl_results.items():
# #                 if isinstance(load_data, dict):
# #                     rl_value = load_data.get('remaining_life')
# #                     if rl_value is not None:
# #                         if min_rl is None or rl_value < min_rl:
# #                             min_rl = rl_value
        
# #         # Display remaining life
# #         if min_rl is not None:
# #             with ui.row().classes('w-full items-baseline gap-1'):
# #                 ui.label(f'{min_rl:.1f}').classes('text-2xl font-bold text-green-600')
# #                 ui.label('years').classes('text-sm text-gray-500')
# #         else:
# #             ui.label('Results available').classes('text-xs text-green-600')



# def _build_results_section(results_data):
#     """Build results section for preview."""
#     import json
    
#     # Parse JSON string if needed
#     if isinstance(results_data, str):
#         try:
#             results_data = json.loads(results_data)
#         except:
#             results_data = {}
    
#     if not isinstance(results_data, dict):
#         ui.label('Results available').classes('text-xs text-green-600')
#         return
    
#     with ui.column().classes('w-full gap-2'):
#         ui.label('Results').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
        
#         # Try to find remaining life in various places
#         min_rl = None
        
#         # Check summary
#         summary = results_data.get('summary', {})
#         if isinstance(summary, dict):
#             min_rl = summary.get('min_remaining_life') or summary.get('minimum_remaining_life') or summary.get('min_rl')
        
#         # Check direct fields
#         if min_rl is None:
#             min_rl = results_data.get('min_remaining_life') or results_data.get('minimum_remaining_life') or results_data.get('min_rl')
        
#         # Check remaining_life_results
#         if min_rl is None:
#             rl_results = results_data.get('remaining_life_results', {})
#             if isinstance(rl_results, dict):
#                 for load_data in rl_results.values():
#                     if isinstance(load_data, dict):
#                         rl_value = load_data.get('remaining_life')
#                         if rl_value is not None:
#                             if min_rl is None or rl_value < min_rl:
#                                 min_rl = rl_value
        
#         # Display remaining life
#         if min_rl is not None:
#             with ui.row().classes('w-full items-baseline gap-1'):
#                 ui.label(f'{min_rl:.1f}').classes('text-2xl font-bold text-green-600')
#                 ui.label('years').classes('text-sm text-gray-500')
#         else:
#             ui.label('Results available').classes('text-xs text-green-600')

# def _get_batch_status(item) -> str:
#     """Get batch status."""
#     total = item.get('total_files', 0)
#     completed = item.get('completed', 0) or item.get('complete_files', 0)
#     if total > 0:
#         if completed == total:
#             return 'complete'
#         elif completed > 0:
#             return 'in_progress'
#     return 'pending'

# def _format_date(date) -> str:
#     if not date:
#         return ''
#     if isinstance(date, str):
#         return date[:10]
#     if hasattr(date, 'strftime'):
#         return date.strftime('%Y-%m-%d')
#     return str(date)[:10]


# def _format_relative_date(date) -> str:
#     if not date:
#         return ''
#     try:
#         if isinstance(date, str):
#             date = datetime.fromisoformat(date.replace('Z', '+00:00'))
#         now = datetime.now()
#         if hasattr(date, 'replace'):
#             date = date.replace(tzinfo=None)
#         diff = now - date
#         if diff.days == 0:
#             return 'Today'
#         elif diff.days == 1:
#             return 'Yesterday'
#         elif diff.days < 7:
#             return f'{diff.days}d ago'
#         else:
#             return date.strftime('%b %d')
#     except:
#         return _format_date(date)


# def _select_item(ctx: 'AppContext', state: dict, item, item_type: str):
#     """Select an item (session or batch)."""
#     state['selected_item'] = item
#     state['selected_type'] = item_type
#     _update_preview(ctx, state)
#     _refresh_list(ctx, state)


# def _set_sort(ctx: 'AppContext', state: dict, sort_by: str):
#     state['sort_by'] = sort_by
#     _refresh_list(ctx, state)


# def _on_search_input(ctx: 'AppContext', state: dict, value):
#     state['search_query'] = value if value else ''
#     _refresh_list(ctx, state)


# def _clear_search(ctx: 'AppContext', state: dict):
#     state['search_query'] = ''
#     if state.get('search_input'):
#         state['search_input'].value = ''
#     _refresh_list(ctx, state)


# def _open_session(ctx: 'AppContext', item):
#     """Open a session."""
#     item_id = item.get('id')
#     ui.navigate.to(f'/corrosion/lml/session/{item_id}/calc')


# def _open_batch(ctx: 'AppContext', item):
#     """Open a batch."""
#     item_id = item.get('id')
#     ui.navigate.to(f'/corrosion/lml/batch/{item_id}')


# def _create_new(ctx: 'AppContext', state: dict, item_type: str):
#     """Create new session or batch with dialog."""
#     is_batch = item_type == 'batch'
#     entity_name = 'Batch' if is_batch else 'Session'
    
#     with ui.dialog() as dialog, ui.card().classes('w-96'):
#         with ui.column().classes('w-full gap-4'):
#             with ui.row().classes('items-center gap-2'):
#                 with ui.element('div').classes(
#                     f'w-8 h-8 rounded-lg flex items-center justify-center '
#                     f'{"bg-green-100" if is_batch else "bg-indigo-100"}'
#                 ):
#                     ui.icon(
#                         'batch_prediction' if is_batch else 'grid_on',
#                         size='xs'
#                     ).classes(f'{"text-green-600" if is_batch else "text-indigo-600"}')
#                 ui.label(f'New {entity_name}').classes('text-lg font-semibold')
            
#             name_input = ui.input(
#                 label=f'{entity_name} Name',
#                 value=f"{entity_name} {datetime.now().strftime('%Y-%m-%d %H:%M')}"
#             ).classes('w-full')
            
#             with ui.row().classes('w-full justify-end gap-2'):
#                 ui.button('Cancel', on_click=dialog.close).props('flat')
                
#                 def do_create():
#                     name = name_input.value.strip()
#                     if not name:
#                         name = f"{entity_name} {datetime.now().strftime('%Y-%m-%d %H:%M')}"
#                     try:
#                         if is_batch:
#                             entity_id = ctx.batch_service.create_batch_session(name=name)
#                             dialog.close()
#                             ui.navigate.to(f'/corrosion/lml/batch/{entity_id}')
#                         else:
#                             entity_id = ctx.session_service.create_session(
#                                 session_type='single',
#                                 name=name
#                             )
#                             dialog.close()
#                             ui.navigate.to(f'/corrosion/lml/session/{entity_id}/grid')
#                     except Exception as e:
#                         ui.notify(f'Error: {e}', type='negative')
                
#                 ui.button('Create', on_click=do_create).props('unelevated color=primary')
    
#     dialog.open()


# def _confirm_delete(ctx: 'AppContext', state: dict, item, item_type: str):
#     """Confirm and delete session or batch."""
#     name = item.get('name') or 'Unnamed'
#     is_batch = item_type == 'batch'
#     entity_name = 'batch' if is_batch else 'session'
    
#     with ui.dialog() as dialog, ui.card().classes('w-80'):
#         with ui.column().classes('w-full gap-4'):
#             with ui.row().classes('items-center gap-2'):
#                 ui.icon('warning', color='negative')
#                 ui.label(f'Delete {entity_name}?').classes('font-semibold')
            
#             ui.label(f'"{name}"').classes('text-gray-600')
#             ui.label('This cannot be undone.').classes('text-sm text-gray-500')
            
#             with ui.row().classes('w-full justify-end gap-2'):
#                 ui.button('Cancel', on_click=dialog.close).props('flat')
                
#                 def do_delete():
#                     try:
#                         item_id = item.get('id')
#                         if is_batch:
#                             ctx.batch_service.delete_batch_session(item_id)
#                             state['batches'] = ctx.batch_service.list_batch_sessions(limit=100) or []
#                             state['batch_items'].pop(item_id, None)
#                         else:
#                             ctx.session_service.delete_session(item_id)
#                             state['sessions'] = ctx.session_service.get_recent(limit=100) or []
                        
#                         if state.get('selected_item') and state['selected_item'].get('id') == item_id:
#                             state['selected_item'] = None
#                             state['selected_type'] = None
                        
#                         dialog.close()
#                         ui.notify(f'Deleted: {name}', type='info')
#                         _build_left_panel(ctx, state)
#                         _refresh_list(ctx, state)
#                         _update_preview(ctx, state)
#                     except Exception as e:
#                         ui.notify(f'Error: {e}', type='negative')
                
#                 ui.button('Delete', on_click=do_delete).props('unelevated color=negative')
    
#     dialog.open()


# def _open_import_dialog(ctx: 'AppContext', state: dict):
#     """Open import dialog for .corr packages."""
#     from app.services.sharing_service import SharingService
#     import tempfile
#     from pathlib import Path

#     async def handle_import(e):
#         try:
#             content = e.content.read() if hasattr(e.content, 'read') else e.content
#             tmp = Path(tempfile.mktemp(suffix='.corr'))
#             tmp.write_bytes(content)
#             sharing = SharingService(ctx)
#             result = sharing.import_package(tmp)
#             tmp.unlink(missing_ok=True)
#             dialog.close()
#             ui.notify(f"Imported: {result['name']}", type='positive')
            
#             # Navigate based on import type
#             if result.get('type') == 'session':
#                 ui.navigate.to(f'/corrosion/lml/session/{result["session_id"]}/calc')
#             elif result.get('type') == 'batch':
#                 ui.navigate.to(f'/corrosion/lml/batch/{result["batch_id"]}')
#             else:
#                 # Refresh lists
#                 state['sessions'] = ctx.session_service.get_recent(limit=100) or []
#                 state['batches'] = ctx.batch_service.list_batch_sessions(limit=100) or []
#                 _build_left_panel(ctx, state)
#                 _refresh_list(ctx, state)
#         except Exception as ex:
#             ui.notify(f'Import failed: {ex}', type='negative')

#     with ui.dialog() as dialog, ui.card().classes('w-96'):
#         ui.label('Import Package').classes('text-lg font-semibold mb-3')
#         ui.label('Supports sessions and batch packages (.corr)').classes('text-sm text-gray-500 mb-3')
#         ui.upload(
#             label='Select .corr file',
#             auto_upload=True,
#             on_upload=handle_import,
#             max_files=1
#         ).props('accept=".corr,.zip"').classes('w-full')
#         ui.button('Cancel', on_click=dialog.close).props('flat').classes('mt-3')
    
#     dialog.open()


# def _export_session(ctx: 'AppContext', item):
#     """Export a session as .corr package."""
#     try:
#         from app.services.sharing_service import SharingService
#         from pathlib import Path
        
#         session_id = item.get('id')
#         sharing = SharingService(ctx)
        
#         # Export to Downloads folder
#         downloads = Path.home() / 'Downloads'
#         zip_path = sharing.export_session(session_id, downloads)
        
#         size_kb = zip_path.stat().st_size / 1024
#         ui.notify(f'Exported: {zip_path.name} ({size_kb:.0f} KB)', type='positive')
        
#         # Open folder
#         import platform, os
#         if platform.system() == 'Windows':
#             os.startfile(zip_path.parent)
#         elif platform.system() == 'Darwin':
#             os.system(f'open "{zip_path.parent}"')
#         else:
#             os.system(f'xdg-open "{zip_path.parent}"')
            
#     except Exception as e:
#         ui.notify(f'Export failed: {e}', type='negative')


# def _export_batch(ctx: 'AppContext', item):
#     """Export a batch as .corr package."""
#     try:
#         from app.services.sharing_service import SharingService
#         from pathlib import Path
        
#         batch_id = item.get('id')
#         sharing = SharingService(ctx)
        
#         # Export to Downloads folder
#         downloads = Path.home() / 'Downloads'
#         zip_path = sharing.export_batch(batch_id, downloads)
        
#         size_kb = zip_path.stat().st_size / 1024
#         ui.notify(f'Exported: {zip_path.name} ({size_kb:.0f} KB)', type='positive')
        
#         # Open folder
#         import platform, os
#         if platform.system() == 'Windows':
#             os.startfile(zip_path.parent)
#         elif platform.system() == 'Darwin':
#             os.system(f'open "{zip_path.parent}"')
#         else:
#             os.system(f'xdg-open "{zip_path.parent}"')
            
#     except Exception as e:
#         ui.notify(f'Export failed: {e}', type='negative')


# def _export_batch_item(ctx: 'AppContext', batch_id: str, item_id: str):
#     """Export a batch item by opening it as session first."""
#     try:
#         # Create session and export it
#         session_id = ctx.batch_service.open_batch_item_in_session(batch_id, item_id)
        
#         from app.services.sharing_service import SharingService
#         from pathlib import Path
        
#         sharing = SharingService(ctx)
#         downloads = Path.home() / 'Downloads'
#         zip_path = sharing.export_session(session_id, downloads)
        
#         size_kb = zip_path.stat().st_size / 1024
#         ui.notify(f'Exported: {zip_path.name} ({size_kb:.0f} KB)', type='positive')
        
#         import platform, os
#         if platform.system() == 'Windows':
#             os.startfile(zip_path.parent)
#         elif platform.system() == 'Darwin':
#             os.system(f'open "{zip_path.parent}"')
#         else:
#             os.system(f'xdg-open "{zip_path.parent}"')
            
#     except Exception as e:
#         ui.notify(f'Export failed: {e}', type='negative')


# def _confirm_delete_batch_item(ctx: 'AppContext', state: dict, item: dict, batch_id: str):
#     """Confirm and delete a batch item."""
#     filename = item.get('filename', 'Unknown')
#     item_id = item.get('id')
    
#     with ui.dialog() as dialog, ui.card().classes('w-80'):
#         with ui.column().classes('w-full gap-4'):
#             with ui.row().classes('items-center gap-2'):
#                 ui.icon('warning', color='negative')
#                 ui.label('Remove from batch?').classes('font-semibold')
            
#             ui.label(f'"{filename}"').classes('text-gray-600')
#             ui.label('This will remove the file from the batch.').classes('text-sm text-gray-500')
            
#             with ui.row().classes('w-full justify-end gap-2'):
#                 ui.button('Cancel', on_click=dialog.close).props('flat')
                
#                 def do_delete():
#                     try:
#                         ctx.batch_service.remove_batch_item(batch_id, item_id)
                        
#                         # Clear from cache
#                         if batch_id in state.get('batch_items', {}):
#                             state['batch_items'][batch_id] = [
#                                 i for i in state['batch_items'][batch_id] 
#                                 if i.get('id') != item_id
#                             ]
                        
#                         # Clear selection if this item was selected
#                         if state.get('selected_item') and state['selected_item'].get('id') == item_id:
#                             state['selected_item'] = None
#                             state['selected_type'] = None
                        
#                         # Reload batches for updated counts
#                         state['batches'] = ctx.batch_service.list_batch_sessions(limit=100) or []
                        
#                         dialog.close()
#                         ui.notify(f'Removed: {filename}', type='info')
#                         _build_left_panel(ctx, state)
#                         _refresh_list(ctx, state)
#                         _update_preview(ctx, state)
#                     except Exception as e:
#                         ui.notify(f'Error: {e}', type='negative')
                
#                 ui.button('Remove', on_click=do_delete).props('unelevated color=negative')
    
#     dialog.open()