# """
# List panel component for the corrosion session manager.
# Shows sessions/batches list with tabs, search, and sorting.
# """

# from typing import TYPE_CHECKING, Dict, Any, Callable, List
# from nicegui import ui
# import logging

# from ..helpers import (
#     format_date,
#     get_batch_status,
#     get_session_status,
#     get_remaining_life_from_results,
#     get_pipe_info_from_inputs,
# )
# from ..state import get_filtered_items
# from .skeletons import render_list_skeleton

# if TYPE_CHECKING:
#     from app.app_context import AppContext

# logger = logging.getLogger(__name__)


# def render_list_loading(container) -> None:
#     """Render loading state for list panel."""
#     render_list_skeleton(container)


# def build_list_panel(
#     ctx: 'AppContext',
#     state: Dict[str, Any],
#     on_tab_switch: Callable,
#     on_select: Callable,
#     on_create: Callable,
# ) -> None:
#     """Build the center list panel with tabs."""
#     with ui.column().classes('w-full h-full gap-0 px-4'):
#         # Header with tabs, sort, search
#         _build_header(state, on_tab_switch)
        
#         # List container
#         with ui.scroll_area().classes('w-full flex-grow'):
#             state['list_container'] = ui.column().classes('w-full gap-3 py-2')
#             refresh_list(ctx, state, on_select, on_create)


# def _build_header(state: Dict[str, Any], on_tab_switch: Callable) -> None:
#     """Build the header row with tabs, sort, and search."""
#     with ui.row().classes('w-full items-center justify-between py-3 border-b gap-4 flex-wrap'):
#         # Left side - tabs and count
#         with ui.row().classes('items-center gap-3'):
#             with ui.row().classes('items-center p-1 bg-gray-100 rounded-lg gap-1'):
#                 state['tab_sessions'] = ui.button(
#                     'Sessions', icon='grid_on',
#                     on_click=lambda: on_tab_switch('sessions')
#                 ).props('flat dense').classes(
#                     f'px-4 py-1.5 rounded-md tab-btn {"active" if state["active_tab"] == "sessions" else ""}'
#                 )
                
#                 state['tab_batches'] = ui.button(
#                     'Batches', icon='batch_prediction',
#                     on_click=lambda: on_tab_switch('batches')
#                 ).props('flat dense').classes(
#                     f'px-4 py-1.5 rounded-md tab-btn {"active" if state["active_tab"] == "batches" else ""}'
#                 )
            
#             state['count_badge'] = ui.label('').classes(
#                 'text-xs text-gray-400 bg-gray-100 px-2 py-0.5 rounded-full'
#             )
        
#         # Right side - sort and search
#         with ui.row().classes('items-center gap-2 flex-shrink'):
#             ui.select(
#                 options={
#                     'updated_at': 'Modified',
#                     'created_at': 'Created',
#                     'name': 'Name',
#                 },
#                 value=state['sort_by'],
#                 on_change=lambda e: _on_sort_change(state, e.value)
#             ).classes('w-28').props('outlined dense borderless')
            
#             ui.element('div').classes('w-px h-6 bg-gray-200')
            
#             state['search_input'] = ui.input(placeholder='Search...') \
#                 .classes('w-40').props('outlined dense clearable') \
#                 .on('update:model-value', lambda e: _on_search_input(state, e.args))


# def _on_sort_change(state: Dict[str, Any], value: str) -> None:
#     """Handle sort change."""
#     state['sort_by'] = value
#     # Trigger refresh via state update callback if available
#     if state.get('_refresh_callback'):
#         state['_refresh_callback']()


# def _on_search_input(state: Dict[str, Any], value) -> None:
#     """Handle search input."""
#     state['search_query'] = value if value else ''
#     if state.get('_refresh_callback'):
#         state['_refresh_callback']()


# def refresh_list(
#     ctx: 'AppContext',
#     state: Dict[str, Any],
#     on_select: Callable,
#     on_create: Callable,
# ) -> None:
#     """Refresh the list based on current state."""
#     container = state.get('list_container')
#     if not container:
#         return
    
#     container.clear()
    
#     # Store refresh callback for sort/search
#     state['_refresh_callback'] = lambda: refresh_list(ctx, state, on_select, on_create)
    
#     is_sessions = state['active_tab'] == 'sessions'
#     items = get_filtered_items(state)
    
#     # Update count badge
#     tab_label = 'sessions' if is_sessions else 'batches'
#     if state.get('count_badge'):
#         state['count_badge'].text = f'{len(items)} {tab_label}'
    
#     with container:
#         if state.get('loading'):
#             render_list_skeleton(container)
#         elif not items:
#             _build_empty_state(state, on_create)
#         else:
#             for item in items:
#                 if is_sessions:
#                     build_session_row(ctx, state, item, on_select)
#                 else:
#                     build_batch_row(ctx, state, item, on_select)


# def _build_empty_state(state: Dict[str, Any], on_create: Callable) -> None:
#     """Build empty state when no items found."""
#     is_sessions = state['active_tab'] == 'sessions'
    
#     with ui.column().classes('w-full items-center py-12 gap-3'):
#         ui.icon('inbox', size='xl').classes('text-gray-300')
#         ui.label(f'No {"sessions" if is_sessions else "batches"} found').classes('text-gray-500')
        
#         if state.get('search_query'):
#             def clear_search():
#                 state['search_query'] = ''
#                 if state.get('search_input'):
#                     state['search_input'].value = ''
#                 if state.get('_refresh_callback'):
#                     state['_refresh_callback']()
            
#             ui.button('Clear search', on_click=clear_search).props('flat dense')
#         else:
#             entity = 'session' if is_sessions else 'batch'
#             ui.button(
#                 f'Create {entity.capitalize()}', icon='add',
#                 on_click=lambda: on_create(entity)
#             ).props('outline dense color=primary')


# def build_session_row(
#     ctx: 'AppContext',
#     state: Dict[str, Any],
#     item: dict,
#     on_select: Callable,
#     is_sub_item: bool = False,
# ) -> None:
#     """Build a session row."""
#     item_id = item.get('id')
#     name = item.get('name') or 'Unnamed'
#     created = item.get('created_at')
#     from_batch = bool(item.get('source_batch_item_id'))
    
#     # Get status
#     status, status_label, dot_color, text_color = get_session_status(item)
    
#     # Get remaining life
#     remaining_life = get_remaining_life_from_results(item.get('current_results'))
    
#     # Get pipe info
#     pipe_type, tube_type = get_pipe_info_from_inputs(item.get('current_inputs'))
    
#     # Check if selected
#     selected = state.get('selected_item')
#     selected_type = state.get('selected_type')
#     is_selected = selected and selected.get('id') == item_id and selected_type == 'session'
    
#     row_class = 'sub-session-row' if is_sub_item else 'session-row'
    
#     with ui.card().classes(
#         f'w-full {row_class} cursor-pointer p-0 {"selected" if is_selected else ""}'
#     ).props('flat bordered').on('click', lambda i=item: on_select(i, 'session')):
        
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
#                         ui.label(format_date(created))
#                     if pipe_type:
#                         if tube_type:
#                             ui.label(f'• {pipe_type} ({tube_type.capitalize()})').classes('text-indigo-500')
#                         else:
#                             ui.label(f'• {pipe_type}').classes('text-indigo-500')
#                     if from_batch and not is_sub_item:
#                         ui.label('• From Batch').classes('text-purple-500')
            
#             # Remaining life or status label
#             if remaining_life is not None:
#                 ui.label(f'{remaining_life:.0f}y').classes('text-sm font-semibold text-green-600 flex-shrink-0')
#             elif status_label:
#                 ui.label(status_label).classes(f'text-xs font-medium {text_color} flex-shrink-0')
            
#             # Open button
#             ui.button(
#                 icon='arrow_forward',
#                 on_click=lambda i=item: ui.navigate.to(f'/corrosion/lml/session/{i.get("id")}/calc')
#             ).props('flat round dense size=xs stop-propagation').classes('text-gray-400 hover:text-primary flex-shrink-0')


# def build_batch_row(
#     ctx: 'AppContext',
#     state: Dict[str, Any],
#     item: dict,
#     on_select: Callable,
# ) -> None:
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
    
#     # Get status
#     status = get_batch_status(item)
#     status_colors = {
#         'complete': ('bg-green-500', 'text-green-600', 'Complete'),
#         'in_progress': ('bg-amber-500', 'text-amber-600', 'In Progress'),
#         'pending': ('bg-gray-300', 'text-gray-500', None),
#     }
#     dot_color, text_color, status_label = status_colors.get(status, status_colors['pending'])
    
#     def toggle_expand():
#         expanded = state.get('expanded_batches', set())
#         if item_id in expanded:
#             expanded.discard(item_id)
#         else:
#             expanded.add(item_id)
#         state['expanded_batches'] = expanded
#         if state.get('_refresh_callback'):
#             state['_refresh_callback']()
    
#     # Batch row
#     with ui.card().classes(
#         f'w-full session-row cursor-pointer p-0 {"selected" if is_selected else ""}'
#     ).props('flat bordered').on('click', lambda i=item: on_select(i, 'batch')):
        
#         with ui.row().classes('w-full items-center px-3 py-4 gap-2'):
#             # Expand button
#             if total > 0:
#                 ui.button(
#                     icon='chevron_right',
#                     on_click=toggle_expand
#                 ).props('flat round dense size=xs stop-propagation').classes(
#                     f'text-gray-400 expand-btn {"expanded" if is_expanded else ""}'
#                 )
#             else:
#                 ui.element('div').classes('w-6')
            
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
#                         ui.label(format_date(created))
#                     if total > 0:
#                         ui.label(f'• {completed}/{total} files')
            
#             # Progress
#             if total > 0:
#                 pct = int((completed / total) * 100)
#                 ui.label(f'{pct}%').classes('text-xs font-medium text-gray-500 flex-shrink-0')
#             elif status_label:
#                 ui.label(status_label).classes(f'text-[10px] font-medium {text_color} flex-shrink-0')
            
#             # Open button
#             ui.button(
#                 icon='arrow_forward',
#                 on_click=lambda i=item: ui.navigate.to(f'/corrosion/lml/batch/{i.get("id")}')
#             ).props('flat round dense size=xs stop-propagation').classes('text-gray-400 hover:text-primary flex-shrink-0')
    
#     # Expanded batch items
#     if is_expanded:
#         _build_batch_items(ctx, state, item_id, on_select)


# def _build_batch_items(
#     ctx: 'AppContext',
#     state: Dict[str, Any],
#     batch_id: str,
#     on_select: Callable,
# ) -> None:
#     """Build expanded batch items."""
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
    
#     # Pagination
#     show_key = f'show_count_{batch_id}'
#     if show_key not in state:
#         state[show_key] = 10
    
#     show_count = state[show_key]
#     visible_items = items[:show_count]
#     remaining = len(items) - show_count
    
#     with ui.column().classes('w-full gap-2 py-2 pl-8'):
#         for item in visible_items:
#             _build_batch_item_row(ctx, state, item, batch_id, on_select)
        
#         # Show more buttons
#         if remaining > 0:
#             with ui.row().classes('w-full justify-center gap-2 pt-2'):
#                 def show_more():
#                     state[show_key] = state[show_key] + 10
#                     if state.get('_refresh_callback'):
#                         state['_refresh_callback']()
                
#                 def show_all():
#                     state[show_key] = len(items)
#                     if state.get('_refresh_callback'):
#                         state['_refresh_callback']()
                
#                 ui.button('Show 10 more', icon='expand_more', on_click=show_more) \
#                     .props('flat dense size=sm').classes('text-gray-500')
#                 ui.button(f'Show all ({remaining} remaining)', icon='unfold_more', on_click=show_all) \
#                     .props('flat dense size=sm').classes('text-gray-500')


# def _build_batch_item_row(
#     ctx: 'AppContext',
#     state: Dict[str, Any],
#     item: dict,
#     batch_id: str,
#     on_select: Callable,
# ) -> None:
#     """Build a single batch item row."""
#     from ..helpers import parse_json_field
    
#     item_id = item.get('id')
#     filename = item.get('filename', 'Unknown')
#     status = item.get('status', 'pending')
#     created = item.get('created_at')
    
#     # Check if selected
#     selected = state.get('selected_item')
#     selected_type = state.get('selected_type')
#     is_selected = selected and selected.get('id') == item_id and selected_type == 'batch_item'
    
#     # Get remaining life
#     remaining_life = None
#     results_summary = parse_json_field(item.get('results_summary'))
#     if results_summary:
#         remaining_life = results_summary.get('min_rl')
    
#     if remaining_life is None:
#         analysis_summary = parse_json_field(item.get('analysis_summary'))
#         if analysis_summary:
#             remaining_life = analysis_summary.get('min_remaining_life')
    
#     # Status configuration
#     status_config = {
#         'complete': ('bg-green-500', 'text-green-600'),
#         'error': ('bg-red-500', 'text-red-600'),
#         'processing': ('bg-blue-500', 'text-blue-600'),
#         'pending': ('bg-gray-300', 'text-gray-500'),
#     }
#     dot_color, text_color = status_config.get(status, status_config['pending'])
    
#     def select_item():
#         item['_batch_id'] = batch_id
#         on_select(item, 'batch_item')
    
#     with ui.card().classes(
#         f'w-full sub-session-row cursor-pointer p-0 {"selected" if is_selected else ""}'
#     ).props('flat bordered').on('click', select_item):
        
#         with ui.row().classes('w-full items-center px-3 py-4 gap-2'):
#             # Status dot
#             ui.element('div').classes(f'w-1.5 h-5 rounded-full {dot_color} flex-shrink-0')
            
#             # File icon
#             with ui.element('div').classes('w-6 h-6 rounded flex items-center justify-center bg-indigo-50 flex-shrink-0'):
#                 ui.icon('description', size='xs').classes('text-indigo-600')
            
#             # Content
#             with ui.column().classes('flex-grow gap-0 min-w-0'):
#                 ui.label(filename).classes('text-sm font-medium text-gray-800 truncate leading-tight')
#                 if created:
#                     ui.label(format_date(created)).classes('text-[11px] text-gray-500')
            
#             # Remaining life or status
#             if remaining_life is not None:
#                 ui.label(f'{remaining_life:.0f}y').classes('text-sm font-semibold text-green-600 flex-shrink-0')
#             elif status in ['complete', 'error', 'processing']:
#                 ui.label(status.capitalize()).classes(f'text-xs font-medium {text_color} flex-shrink-0')
            
#             # Arrow button
#             def open_item():
#                 try:
#                     session_id = ctx.batch_service.open_batch_item_in_session(batch_id, item_id)
#                     ui.navigate.to(f'/corrosion/lml/session/{session_id}/calc')
#                 except Exception as e:
#                     ui.notify(f'Failed to open item: {e}', type='negative')
            
#             ui.button(icon='arrow_forward', on_click=open_item) \
#                 .props('flat round dense size=xs stop-propagation').classes('text-gray-400 hover:text-primary flex-shrink-0')



"""
List panel component for the corrosion session manager.
Shows sessions/batches list with tabs, search, sorting, and load-more pagination.
"""

from typing import TYPE_CHECKING, Dict, Any, Callable, List
from nicegui import ui
import logging

from ..helpers import (
    format_date,
    get_batch_status,
    get_session_status,
    get_remaining_life_from_results,
    get_pipe_info_from_inputs,
)
from ..state import get_filtered_items, has_more, load_more_async, PAGE_SIZE
from .skeletons import render_list_skeleton

if TYPE_CHECKING:
    from app.app_context import AppContext

logger = logging.getLogger(__name__)


def render_list_loading(container) -> None:
    """Render loading state for list panel."""
    render_list_skeleton(container)


def build_list_panel(
    ctx: 'AppContext',
    state: Dict[str, Any],
    on_tab_switch: Callable,
    on_select: Callable,
    on_create: Callable,
) -> None:
    """Build the center list panel with tabs."""
    with ui.column().classes('w-full h-full gap-0 px-4'):
        # Header with tabs, sort, search
        _build_header(state, on_tab_switch)

        # List container
        with ui.scroll_area().classes('w-full flex-grow'):
            state['list_container'] = ui.column().classes('w-full gap-3 py-2')
            refresh_list(ctx, state, on_select, on_create)


def _build_header(state: Dict[str, Any], on_tab_switch: Callable) -> None:
    """Build the header row with tabs, sort, and search."""
    with ui.row().classes('w-full items-center justify-between py-3 border-b gap-4 flex-wrap'):
        # Left side - tabs and count
        with ui.row().classes('items-center gap-3'):
            with ui.row().classes('items-center p-1 bg-gray-100 rounded-lg gap-1'):
                state['tab_sessions'] = ui.button(
                    'Sessions', icon='grid_on',
                    on_click=lambda: on_tab_switch('sessions')
                ).props('flat dense').classes(
                    f'px-4 py-1.5 rounded-md tab-btn {"active" if state["active_tab"] == "sessions" else ""}'
                )

                state['tab_batches'] = ui.button(
                    'Batches', icon='batch_prediction',
                    on_click=lambda: on_tab_switch('batches')
                ).props('flat dense').classes(
                    f'px-4 py-1.5 rounded-md tab-btn {"active" if state["active_tab"] == "batches" else ""}'
                )

            state['count_badge'] = ui.label('').classes(
                'text-xs text-gray-400 bg-gray-100 px-2 py-0.5 rounded-full'
            )

        # Right side - sort and search
        with ui.row().classes('items-center gap-2 flex-shrink'):
            ui.select(
                options={
                    'updated_at': 'Modified',
                    'created_at': 'Created',
                    'name': 'Name',
                },
                value=state['sort_by'],
                on_change=lambda e: _on_sort_change(state, e.value)
            ).classes('w-28').props('outlined dense borderless')

            ui.element('div').classes('w-px h-6 bg-gray-200')

            state['search_input'] = ui.input(placeholder='Search...') \
                .classes('w-40').props('outlined dense clearable') \
                .on('update:model-value', lambda e: _on_search_input(state, e.args))


def _on_sort_change(state: Dict[str, Any], value: str) -> None:
    """Handle sort change."""
    state['sort_by'] = value
    if state.get('_refresh_callback'):
        state['_refresh_callback']()


def _on_search_input(state: Dict[str, Any], value) -> None:
    """Handle search input."""
    state['search_query'] = value if value else ''
    if state.get('_refresh_callback'):
        state['_refresh_callback']()


def refresh_list(
    ctx: 'AppContext',
    state: Dict[str, Any],
    on_select: Callable,
    on_create: Callable,
) -> None:
    """Refresh the list based on current state."""
    container = state.get('list_container')
    if not container:
        return

    container.clear()

    # Store refresh callback for sort/search/load-more
    state['_refresh_callback'] = lambda: refresh_list(ctx, state, on_select, on_create)

    is_sessions = state['active_tab'] == 'sessions'
    tab = 'sessions' if is_sessions else 'batches'
    items = get_filtered_items(state)

    # Count badge - show loaded vs total when not all are loaded
    total_count = (
        state.get('total_sessions_count', len(state['sessions']))
        if is_sessions
        else state.get('total_batches_count', len(state['batches']))
    )
    loaded_count = len(state['sessions'] if is_sessions else state['batches'])
    tab_label = 'sessions' if is_sessions else 'batches'

    if state.get('count_badge'):
        if loaded_count < total_count:
            state['count_badge'].text = f'{loaded_count} of {total_count} {tab_label}'
        else:
            state['count_badge'].text = f'{total_count} {tab_label}'

    with container:
        if state.get('loading'):
            render_list_skeleton(container)
        elif not items:
            _build_empty_state(state, on_create)
        else:
            for item in items:
                if is_sessions:
                    build_session_row(ctx, state, item, on_select)
                else:
                    build_batch_row(ctx, state, item, on_select)

            # Load more button - only shown when search is not active
            # (search filters loaded items; loading more wouldn't help without server-side search)
            if not state.get('search_query') and has_more(state, tab):
                _build_load_more_button(ctx, state, tab, on_select, on_create)


def _build_load_more_button(
    ctx: 'AppContext',
    state: Dict[str, Any],
    tab: str,
    on_select: Callable,
    on_create: Callable,
) -> None:
    """Build the Load more button at the bottom of the list."""
    is_sessions = tab == 'sessions'
    total_count = (
        state.get('total_sessions_count', 0)
        if is_sessions
        else state.get('total_batches_count', 0)
    )
    loaded_count = len(state['sessions'] if is_sessions else state['batches'])
    remaining = total_count - loaded_count
    load_next = min(PAGE_SIZE, remaining)

    async def on_load_more():
        btn.props('loading')
        await load_more_async(ctx, state, tab)
        refresh_list(ctx, state, on_select, on_create)
        # Refresh left panel stats too
        if state.get('_refresh_left_panel'):
            state['_refresh_left_panel']()

    with ui.row().classes('w-full items-center gap-3 py-2 px-1'):
        ui.element('div').classes('flex-grow h-px bg-gray-200')
        btn = ui.button(
            f'Load {load_next} more',
            icon='expand_more',
            on_click=on_load_more,
        ).props('flat dense size=md').classes('text-gray-400 text-md')
        ui.label(f'{remaining} remaining').classes('text-[16px] text-gray-300')
        ui.element('div').classes('flex-grow h-px bg-gray-200')


def _build_empty_state(state: Dict[str, Any], on_create: Callable) -> None:
    """Build empty state when no items found."""
    is_sessions = state['active_tab'] == 'sessions'

    with ui.column().classes('w-full items-center py-12 gap-3'):
        ui.icon('inbox', size='xl').classes('text-gray-300')
        ui.label(f'No {"sessions" if is_sessions else "batches"} found').classes('text-gray-500')

        if state.get('search_query'):
            def clear_search():
                state['search_query'] = ''
                if state.get('search_input'):
                    state['search_input'].value = ''
                if state.get('_refresh_callback'):
                    state['_refresh_callback']()

            ui.button('Clear search', on_click=clear_search).props('flat dense')
        else:
            entity = 'session' if is_sessions else 'batch'
            ui.button(
                f'Create {entity.capitalize()}', icon='add',
                on_click=lambda: on_create(entity)
            ).props('outline dense color=primary')


def build_session_row(
    ctx: 'AppContext',
    state: Dict[str, Any],
    item: dict,
    on_select: Callable,
    is_sub_item: bool = False,
) -> None:
    """Build a session row."""
    item_id = item.get('id')
    name = item.get('name') or 'Unnamed'
    created = item.get('created_at')
    from_batch = bool(item.get('source_batch_item_id'))

    status, status_label, dot_color, text_color = get_session_status(item)
    remaining_life = get_remaining_life_from_results(item.get('current_results'))
    pipe_type, tube_type = get_pipe_info_from_inputs(item.get('current_inputs'))

    selected = state.get('selected_item')
    selected_type = state.get('selected_type')
    is_selected = selected and selected.get('id') == item_id and selected_type == 'session'

    row_class = 'sub-session-row' if is_sub_item else 'session-row'

    with ui.card().classes(
        f'w-full {row_class} cursor-pointer p-0 {"selected" if is_selected else ""}'
    ).props('flat bordered').on('click', lambda i=item: on_select(i, 'session')):

        with ui.row().classes('w-full items-center px-3 py-4 gap-2'):
            ui.element('div').classes(f'w-1.5 h-5 rounded-full {dot_color} flex-shrink-0')

            with ui.element('div').classes('w-6 h-6 rounded flex items-center justify-center bg-indigo-50 flex-shrink-0'):
                ui.icon('grid_on', size='xs').classes('text-indigo-600')

            with ui.column().classes('flex-grow gap-0 min-w-0'):
                ui.label(name).classes('text-sm font-medium text-gray-800 truncate leading-tight')

                with ui.row().classes('items-center gap-2 text-[11px] text-gray-500'):
                    if created:
                        ui.label(format_date(created))
                    if pipe_type:
                        if tube_type:
                            ui.label(f'• {pipe_type} ({tube_type.capitalize()})').classes('text-indigo-500')
                        else:
                            ui.label(f'• {pipe_type}').classes('text-indigo-500')
                    if from_batch and not is_sub_item:
                        ui.label('• From Batch').classes('text-purple-500')

            if remaining_life is not None:
                ui.label(f'{remaining_life:.0f}y').classes('text-sm font-semibold text-green-600 flex-shrink-0')
            elif status_label:
                ui.label(status_label).classes(f'text-xs font-medium {text_color} flex-shrink-0')

            ui.button(
                icon='arrow_forward',
                on_click=lambda i=item: ui.navigate.to(f'/corrosion/lml/session/{i.get("id")}/calc')
            ).props('flat round dense size=xs stop-propagation').classes('text-gray-400 hover:text-primary flex-shrink-0')


def build_batch_row(
    ctx: 'AppContext',
    state: Dict[str, Any],
    item: dict,
    on_select: Callable,
) -> None:
    """Build a batch row with expandable items."""
    item_id = item.get('id')
    name = item.get('name') or 'Unnamed'
    created = item.get('created_at')
    total = item.get('total_files', 0)
    completed = item.get('completed', 0)

    selected = state.get('selected_item')
    selected_type = state.get('selected_type')
    is_selected = selected and selected.get('id') == item_id and selected_type == 'batch'
    is_expanded = item_id in state.get('expanded_batches', set())

    status = get_batch_status(item)
    status_colors = {
        'complete': ('bg-green-500', 'text-green-600', 'Complete'),
        'in_progress': ('bg-amber-500', 'text-amber-600', 'In Progress'),
        'pending': ('bg-gray-300', 'text-gray-500', None),
    }
    dot_color, text_color, status_label = status_colors.get(status, status_colors['pending'])

    def toggle_expand():
        expanded = state.get('expanded_batches', set())
        if item_id in expanded:
            expanded.discard(item_id)
        else:
            expanded.add(item_id)
        state['expanded_batches'] = expanded
        if state.get('_refresh_callback'):
            state['_refresh_callback']()

    with ui.card().classes(
        f'w-full session-row cursor-pointer p-0 {"selected" if is_selected else ""}'
    ).props('flat bordered').on('click', lambda i=item: on_select(i, 'batch')):

        with ui.row().classes('w-full items-center px-3 py-4 gap-2'):
            if total > 0:
                ui.button(
                    icon='chevron_right',
                    on_click=toggle_expand
                ).props('flat round dense size=xs stop-propagation').classes(
                    f'text-gray-400 expand-btn {"expanded" if is_expanded else ""}'
                )
            else:
                ui.element('div').classes('w-6')

            ui.element('div').classes(f'w-1.5 h-5 rounded-full {dot_color} flex-shrink-0')

            with ui.element('div').classes('w-6 h-6 rounded flex items-center justify-center bg-green-50 flex-shrink-0'):
                ui.icon('batch_prediction', size='xs').classes('text-green-600')

            with ui.column().classes('flex-grow gap-0 min-w-0'):
                ui.label(name).classes('text-sm font-medium text-gray-800 truncate leading-tight')

                with ui.row().classes('items-center gap-2 text-[11px] text-gray-500'):
                    if created:
                        ui.label(format_date(created))
                    if total > 0:
                        ui.label(f'• {completed}/{total} files')

            if total > 0:
                pct = int((completed / total) * 100)
                ui.label(f'{pct}%').classes('text-xs font-medium text-gray-500 flex-shrink-0')
            elif status_label:
                ui.label(status_label).classes(f'text-[10px] font-medium {text_color} flex-shrink-0')

            ui.button(
                icon='arrow_forward',
                on_click=lambda i=item: ui.navigate.to(f'/corrosion/lml/batch/{i.get("id")}')
            ).props('flat round dense size=xs stop-propagation').classes('text-gray-400 hover:text-primary flex-shrink-0')

    if is_expanded:
        _build_batch_items(ctx, state, item_id, on_select)


def _build_batch_items(
    ctx: 'AppContext',
    state: Dict[str, Any],
    batch_id: str,
    on_select: Callable,
) -> None:
    """Build expanded batch items."""
    # if batch_id not in state.get('batch_items', {}):
    #     try:
    #         batch = ctx.batch_service.get_batch_session(batch_id)
    #         items = batch.get('items', []) if batch else []
    #         state['batch_items'][batch_id] = items
    #     except Exception as e:
    #         logger.error(f"Error loading batch items: {e}")
    #         state['batch_items'][batch_id] = []

    try:
        batch = ctx.batch_service.get_batch_session(batch_id)
        items = batch.get('items', []) if batch else []
        state['batch_items'][batch_id] = items
    except Exception as e:
        logger.error(f"Error loading batch items: {e}")
        if batch_id not in state.get('batch_items', {}):
            state['batch_items'][batch_id] = []

    items = state['batch_items'].get(batch_id, [])

    if not items:
        with ui.element('div').classes('ml-8 py-2 px-3 text-xs text-gray-400 italic'):
            ui.label('No files in this batch')
        return

    show_key = f'show_count_{batch_id}'
    if show_key not in state:
        state[show_key] = 10

    show_count = state[show_key]
    visible_items = items[:show_count]
    remaining = len(items) - show_count

    with ui.column().classes('w-full gap-2 py-2 pl-8'):
        for item in visible_items:
            _build_batch_item_row(ctx, state, item, batch_id, on_select)

        if remaining > 0:
            with ui.row().classes('w-full justify-center gap-2 pt-2'):
                def show_more():
                    state[show_key] = state[show_key] + 10
                    if state.get('_refresh_callback'):
                        state['_refresh_callback']()

                def show_all():
                    state[show_key] = len(items)
                    if state.get('_refresh_callback'):
                        state['_refresh_callback']()

                ui.button('Show 10 more', icon='expand_more', on_click=show_more) \
                    .props('flat dense size=sm').classes('text-gray-500')
                ui.button(f'Show all ({remaining} remaining)', icon='unfold_more', on_click=show_all) \
                    .props('flat dense size=sm').classes('text-gray-500')


def _build_batch_item_row(
    ctx: 'AppContext',
    state: Dict[str, Any],
    item: dict,
    batch_id: str,
    on_select: Callable,
) -> None:
    """Build a single batch item row."""
    from ..helpers import parse_json_field

    item_id = item.get('id')
    filename = item.get('filename', 'Unknown')
    status = item.get('status', 'pending')
    created = item.get('created_at')

    selected = state.get('selected_item')
    selected_type = state.get('selected_type')
    is_selected = selected and selected.get('id') == item_id and selected_type == 'batch_item'

    remaining_life = None
    results_summary = parse_json_field(item.get('results_summary'))
    if results_summary:
        remaining_life = results_summary.get('min_rl')

    if remaining_life is None:
        analysis_summary = parse_json_field(item.get('analysis_summary'))
        if analysis_summary:
            remaining_life = analysis_summary.get('min_remaining_life')

    status_config = {
        'complete': ('bg-green-500', 'text-green-600'),
        'error': ('bg-red-500', 'text-red-600'),
        'processing': ('bg-blue-500', 'text-blue-600'),
        'pending': ('bg-gray-300', 'text-gray-500'),
    }
    dot_color, text_color = status_config.get(status, status_config['pending'])

    def select_item():
        # item['_batch_id'] = batch_id
        # on_select(item, 'batch_item')
        selected = {**item, '_batch_id': batch_id}
        on_select(selected, 'batch_item')

    with ui.card().classes(
        f'w-full sub-session-row cursor-pointer p-0 {"selected" if is_selected else ""}'
    ).props('flat bordered').on('click', select_item):

        with ui.row().classes('w-full items-center px-3 py-4 gap-2'):
            ui.element('div').classes(f'w-1.5 h-5 rounded-full {dot_color} flex-shrink-0')

            with ui.element('div').classes('w-6 h-6 rounded flex items-center justify-center bg-indigo-50 flex-shrink-0'):
                ui.icon('description', size='xs').classes('text-indigo-600')

            with ui.column().classes('flex-grow gap-0 min-w-0'):
                ui.label(filename).classes('text-sm font-medium text-gray-800 truncate leading-tight')
                if created:
                    ui.label(format_date(created)).classes('text-[11px] text-gray-500')

            if remaining_life is not None:
                ui.label(f'{remaining_life:.0f}y').classes('text-sm font-semibold text-green-600 flex-shrink-0')
            elif status in ['complete', 'error', 'processing']:
                ui.label(status.capitalize()).classes(f'text-xs font-medium {text_color} flex-shrink-0')

            def open_item():
                try:
                    session_id = ctx.batch_service.open_batch_item_in_session(batch_id, item_id)
                    ui.navigate.to(f'/corrosion/lml/session/{session_id}/calc')
                except Exception as e:
                    ui.notify(f'Failed to open item: {e}', type='negative')

            ui.button(icon='arrow_forward', on_click=open_item) \
                .props('flat round dense size=xs stop-propagation').classes('text-gray-400 hover:text-primary flex-shrink-0')