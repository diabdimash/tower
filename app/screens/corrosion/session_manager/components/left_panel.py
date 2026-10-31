# """
# Left panel component for the corrosion session manager.
# Shows stats summary, recent activity, and quick actions.
# """

# from typing import TYPE_CHECKING, Dict, Any, Callable
# from nicegui import ui

# from ..helpers import format_relative_date, get_batch_status
# from .skeletons import render_stats_skeleton

# if TYPE_CHECKING:
#     from app.app_context import AppContext


# def render_left_panel_loading(container) -> None:
#     """Render loading state for left panel."""
#     render_stats_skeleton(container)


# def build_left_panel(
#     ctx: 'AppContext',
#     state: Dict[str, Any],
#     on_select: Callable,
#     on_import: Callable,
# ) -> None:
#     """Build the left stats panel."""
#     container = state.get('left_panel')
#     if not container:
#         return
    
#     container.clear()
    
#     is_sessions = state['active_tab'] == 'sessions'
#     items = state['sessions'] if is_sessions else state['batches']
    
#     with container:
#         # Stats summary card
#         _build_stats_card(items, is_sessions)
        
#         ui.separator()
        
#         # Recent activity card
#         _build_recent_activity(items, is_sessions, state, on_select)
        
#         ui.separator()
        
#         # Quick actions
#         _build_quick_actions(is_sessions, on_import)


# def _build_stats_card(items: list, is_sessions: bool) -> None:
#     """Build the stats summary card."""
#     with ui.card().classes('w-full').props('flat bordered'):
#         with ui.column().classes('w-full p-3 gap-2'):
#             ui.label('Overview').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
            
#             # Total count
#             with ui.row().classes('w-full justify-between items-center'):
#                 ui.label('Total').classes('text-sm text-gray-600')
#                 ui.label(str(len(items))).classes('text-sm font-semibold text-gray-800')
            
#             ui.separator().classes('my-1')
            
#             if is_sessions:
#                 _build_session_stats(items)
#             else:
#                 _build_batch_stats(items)


# def _build_session_stats(items: list) -> None:
#     """Build session-specific stats."""
#     with_results = sum(1 for s in items if s.get('current_results'))
#     needs_recalc = sum(1 for s in items if s.get('needs_recalc'))
#     from_batch = sum(1 for s in items if s.get('source_batch_item_id'))
#     pending = len(items) - with_results
    
#     stats = [
#         ('bg-green-500', 'Calculated', with_results),
#         ('bg-amber-500', 'Needs Recalc', needs_recalc),
#         ('bg-gray-300', 'Pending', pending),
#     ]
    
#     for dot_color, label, value in stats:
#         with ui.row().classes('w-full justify-between items-center'):
#             with ui.row().classes('items-center gap-1'):
#                 ui.element('div').classes(f'w-2 h-2 rounded-full {dot_color}')
#                 ui.label(label).classes('text-xs text-gray-500')
#             ui.label(str(value)).classes('text-xs font-medium text-gray-700')
    
#     ui.separator().classes('my-1')
    
#     with ui.row().classes('w-full justify-between items-center'):
#         with ui.row().classes('items-center gap-1'):
#             ui.element('div').classes('w-2 h-2 rounded-full bg-purple-500')
#             ui.label('From Batch').classes('text-xs text-gray-500')
#         ui.label(str(from_batch)).classes('text-xs font-medium text-gray-700')


# def _build_batch_stats(items: list) -> None:
#     """Build batch-specific stats."""
#     complete = sum(1 for b in items if get_batch_status(b) == 'complete')
#     in_progress = sum(1 for b in items if get_batch_status(b) == 'in_progress')
#     pending = len(items) - complete - in_progress
    
#     total_files = sum(b.get('total_files', 0) for b in items)
#     completed_files = sum(b.get('completed', 0) for b in items)
    
#     stats = [
#         ('bg-green-500', 'Complete', complete),
#         ('bg-amber-500', 'In Progress', in_progress),
#         ('bg-gray-300', 'Pending', pending),
#     ]
    
#     for dot_color, label, value in stats:
#         with ui.row().classes('w-full justify-between items-center'):
#             with ui.row().classes('items-center gap-1'):
#                 ui.element('div').classes(f'w-2 h-2 rounded-full {dot_color}')
#                 ui.label(label).classes('text-xs text-gray-500')
#             ui.label(str(value)).classes('text-xs font-medium text-gray-700')
    
#     ui.separator().classes('my-1')
    
#     with ui.row().classes('w-full justify-between items-center'):
#         ui.label('Total Files').classes('text-xs text-gray-500')
#         ui.label(f'{completed_files}/{total_files}').classes('text-xs font-medium text-gray-700')


# def _build_recent_activity(
#     items: list,
#     is_sessions: bool,
#     state: Dict[str, Any],
#     on_select: Callable,
# ) -> None:
#     """Build the recent activity card."""
#     with ui.card().classes('w-full').props('flat bordered'):
#         with ui.column().classes('w-full p-3 gap-2'):
#             ui.label('Recent Activity').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
            
#             # Sort by created_at
#             recent = sorted(items, key=lambda x: x.get('created_at', ''), reverse=True)[:5]
            
#             if not recent:
#                 entity = 'sessions' if is_sessions else 'batches'
#                 ui.label(f'No recent {entity}').classes('text-xs text-gray-400 italic py-2')
#             else:
#                 with ui.column().classes('w-full gap-1'):
#                     for item in recent:
#                         _build_recent_item(item, is_sessions, state, on_select)


# def _build_recent_item(
#     item: dict,
#     is_batch: bool,
#     state: Dict[str, Any],
#     on_select: Callable,
# ) -> None:
#     """Build a single recent activity item."""
#     name = item.get('name', 'Unnamed')
#     date = format_relative_date(item.get('created_at'))
#     item_type = 'batch' if is_batch else 'session'
    
#     with ui.row().classes(
#         'w-full items-start gap-2 p-2 rounded cursor-pointer hover:bg-gray-50'
#     ).style('flex-wrap: nowrap;').on('click', lambda i=item: on_select(i, item_type)):
#         # Icon
#         icon_bg = 'bg-green-50' if is_batch else 'bg-indigo-50'
#         icon_color = 'text-green-600' if is_batch else 'text-indigo-600'
#         icon_name = 'batch_prediction' if is_batch else 'grid_on'
        
#         with ui.element('div').classes(f'w-5 h-5 rounded flex items-center justify-center flex-shrink-0 mt-0.5 {icon_bg}'):
#             ui.icon(icon_name, size='xs').classes(icon_color)
        
#         # Name and date
#         with ui.column().classes('flex-grow gap-0 min-w-0 overflow-hidden'):
#             ui.label(name).classes('text-xs text-gray-700 truncate w-full').tooltip(name)
#             ui.label(date).classes('text-[10px] text-gray-400')


# def _build_quick_actions(is_sessions: bool, on_import: Callable) -> None:
#     """Build quick actions expansion panel."""
#     with ui.expansion('Quick Actions', icon='bolt', value=False).classes('w-full'):
#         with ui.column().classes('w-full gap-2 p-2'):
#             if is_sessions:
#                 ui.button(
#                     'Export Results', icon='download',
#                     on_click=lambda: ui.notify('Export not implemented', type='info')
#                 ).props('flat dense').classes('w-full justify-start text-gray-600')
                
#                 ui.button(
#                     'Import Package', icon='upload_file',
#                     on_click=on_import
#                 ).props('flat dense').classes('w-full justify-start text-gray-600')
#             else:
#                 ui.button(
#                     'Import Package', icon='upload_file',
#                     on_click=on_import
#                 ).props('flat dense').classes('w-full justify-start text-gray-600')
                
#                 ui.button(
#                     'Run All Pending', icon='play_arrow',
#                     on_click=lambda: ui.notify('Run all not implemented', type='info')
#                 ).props('flat dense').classes('w-full justify-start text-gray-600')



"""
Left panel component for the corrosion session manager.
Shows stats summary, recent activity, and quick actions.
"""

from typing import TYPE_CHECKING, Dict, Any, Callable
from nicegui import ui

from ..helpers import format_relative_date, get_batch_status
from .skeletons import render_stats_skeleton

if TYPE_CHECKING:
    from app.app_context import AppContext


def render_left_panel_loading(container) -> None:
    """Render loading state for left panel."""
    render_stats_skeleton(container)


def build_left_panel(
    ctx: 'AppContext',
    state: Dict[str, Any],
    on_select: Callable,
    on_import: Callable,
) -> None:
    """Build the left stats panel."""
    container = state.get('left_panel')
    if not container:
        return

    container.clear()

    is_sessions = state['active_tab'] == 'sessions'
    items = state['sessions'] if is_sessions else state['batches']

    # Real total from DB - accurate regardless of how many are loaded
    total_count = (
        state.get('total_sessions_count', len(items))
        if is_sessions
        else state.get('total_batches_count', len(items))
    )

    with container:
        # Stats summary card
        _build_stats_card(items, is_sessions, total_count)

        ui.separator()

        # Recent activity card
        _build_recent_activity(items, is_sessions, state, on_select)

        ui.separator()

        # Quick actions
        _build_quick_actions(is_sessions, on_import)


def _build_stats_card(items: list, is_sessions: bool, total_count: int) -> None:
    """Build the stats summary card."""
    with ui.card().classes('w-full').props('flat bordered'):
        with ui.column().classes('w-full p-3 gap-2'):
            ui.label('Overview').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')

            # Total - always the real DB count
            with ui.row().classes('w-full justify-between items-center'):
                ui.label('Total').classes('text-sm text-gray-600')
                ui.label(str(total_count)).classes('text-sm font-semibold text-gray-800')

            ui.separator().classes('my-1')

            if is_sessions:
                _build_session_stats(items, total_count)
            else:
                _build_batch_stats(items)


def _build_session_stats(items: list, total_count: int) -> None:
    """Build session-specific stats."""
    loaded = len(items)
    with_results = sum(1 for s in items if s.get('current_results'))
    needs_recalc = sum(1 for s in items if s.get('needs_recalc'))
    from_batch = sum(1 for s in items if s.get('source_batch_item_id'))
    pending = loaded - with_results

    stats = [
        ('bg-green-500', 'Calculated', with_results),
        ('bg-amber-500', 'Needs Recalc', needs_recalc),
        ('bg-gray-300', 'Pending', pending),
    ]

    for dot_color, label, value in stats:
        with ui.row().classes('w-full justify-between items-center'):
            with ui.row().classes('items-center gap-1'):
                ui.element('div').classes(f'w-2 h-2 rounded-full {dot_color}')
                ui.label(label).classes('text-xs text-gray-500')
            ui.label(str(value)).classes('text-xs font-medium text-gray-700')

    ui.separator().classes('my-1')

    with ui.row().classes('w-full justify-between items-center'):
        with ui.row().classes('items-center gap-1'):
            ui.element('div').classes('w-2 h-2 rounded-full bg-purple-500')
            ui.label('From Batch').classes('text-xs text-gray-500')
        ui.label(str(from_batch)).classes('text-xs font-medium text-gray-700')

    # Note if not all sessions are loaded yet
    if loaded < total_count:
        ui.label(f'Based on {loaded} of {total_count} loaded').classes(
            'text-[10px] text-gray-400 italic mt-1'
        )


def _build_batch_stats(items: list) -> None:
    """Build batch-specific stats."""
    complete = sum(1 for b in items if get_batch_status(b) == 'complete')
    in_progress = sum(1 for b in items if get_batch_status(b) == 'in_progress')
    pending = len(items) - complete - in_progress

    total_files = sum(b.get('total_files', 0) for b in items)
    completed_files = sum(b.get('completed', 0) for b in items)

    stats = [
        ('bg-green-500', 'Complete', complete),
        ('bg-amber-500', 'In Progress', in_progress),
        ('bg-gray-300', 'Pending', pending),
    ]

    for dot_color, label, value in stats:
        with ui.row().classes('w-full justify-between items-center'):
            with ui.row().classes('items-center gap-1'):
                ui.element('div').classes(f'w-2 h-2 rounded-full {dot_color}')
                ui.label(label).classes('text-xs text-gray-500')
            ui.label(str(value)).classes('text-xs font-medium text-gray-700')

    ui.separator().classes('my-1')

    with ui.row().classes('w-full justify-between items-center'):
        ui.label('Total Files').classes('text-xs text-gray-500')
        ui.label(f'{completed_files}/{total_files}').classes('text-xs font-medium text-gray-700')


def _build_recent_activity(
    items: list,
    is_sessions: bool,
    state: Dict[str, Any],
    on_select: Callable,
) -> None:
    """Build the recent activity card."""
    with ui.card().classes('w-full').props('flat bordered'):
        with ui.column().classes('w-full p-3 gap-2'):
            ui.label('Recent Activity').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')

            # Sort by created_at - already loaded items only, which is fine for recent activity
            recent = sorted(items, key=lambda x: x.get('created_at', ''), reverse=True)[:5]

            if not recent:
                entity = 'sessions' if is_sessions else 'batches'
                ui.label(f'No recent {entity}').classes('text-xs text-gray-400 italic py-2')
            else:
                with ui.column().classes('w-full gap-1'):
                    for item in recent:
                        _build_recent_item(item, is_sessions, state, on_select)


def _build_recent_item(
    item: dict,
    is_batch: bool,
    state: Dict[str, Any],
    on_select: Callable,
) -> None:
    """Build a single recent activity item."""
    name = item.get('name', 'Unnamed')
    date = format_relative_date(item.get('created_at'))
    item_type = 'batch' if is_batch else 'session'

    with ui.row().classes(
        'w-full items-start gap-2 p-2 rounded cursor-pointer hover:bg-gray-50'
    ).style('flex-wrap: nowrap;').on('click', lambda i=item: on_select(i, item_type)):
        icon_bg = 'bg-green-50' if is_batch else 'bg-indigo-50'
        icon_color = 'text-green-600' if is_batch else 'text-indigo-600'
        icon_name = 'batch_prediction' if is_batch else 'grid_on'

        with ui.element('div').classes(f'w-5 h-5 rounded flex items-center justify-center flex-shrink-0 mt-0.5 {icon_bg}'):
            ui.icon(icon_name, size='xs').classes(icon_color)

        with ui.column().classes('flex-grow gap-0 min-w-0 overflow-hidden'):
            ui.label(name).classes('text-xs text-gray-700 truncate w-full').tooltip(name)
            ui.label(date).classes('text-[10px] text-gray-400')


def _build_quick_actions(is_sessions: bool, on_import: Callable) -> None:
    """Build quick actions expansion panel."""
    with ui.expansion('Quick Actions', icon='bolt', value=False).classes('w-full'):
        with ui.column().classes('w-full gap-2 p-2'):
            if is_sessions:
                ui.button(
                    'Export Results', icon='download',
                    on_click=lambda: ui.notify('Export not implemented', type='info')
                ).props('flat dense').classes('w-full justify-start text-gray-600')

                ui.button(
                    'Import Package', icon='upload_file',
                    on_click=on_import
                ).props('flat dense').classes('w-full justify-start text-gray-600')
            else:
                ui.button(
                    'Import Package', icon='upload_file',
                    on_click=on_import
                ).props('flat dense').classes('w-full justify-start text-gray-600')

                ui.button(
                    'Run All Pending', icon='play_arrow',
                    on_click=lambda: ui.notify('Run all not implemented', type='info')
                ).props('flat dense').classes('w-full justify-start text-gray-600')