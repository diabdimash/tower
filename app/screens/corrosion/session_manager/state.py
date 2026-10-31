"""
State management for the corrosion session manager.
"""

from typing import TYPE_CHECKING, Literal, Dict, Any, Set, Optional, List
from dataclasses import dataclass, field
import asyncio
from concurrent.futures import ThreadPoolExecutor
import logging

if TYPE_CHECKING:
    from app.app_context import AppContext

logger = logging.getLogger(__name__)

_executor = ThreadPoolExecutor(max_workers=2)

PAGE_SIZE = 50  # How many items to load per page


def create_initial_state(initial_tab: Literal['sessions', 'batches'] = 'sessions') -> Dict[str, Any]:
    """Create initial state dictionary."""
    return {
        # Loaded data (grows as user loads more)
        'sessions': [],
        'batches': [],
        'batch_items': {},

        # Real total counts from DB (independent of how many are loaded)
        'total_sessions_count': 0,
        'total_batches_count': 0,

        # How many are currently loaded (tracks offset for next page)
        'sessions_loaded': 0,
        'batches_loaded': 0,

        # UI state
        'expanded_batches': set(),
        'loading': True,
        'loading_more': False,
        'active_tab': initial_tab,
        'sort_by': 'updated_at',
        'sort_order': 'desc',
        'search_query': '',
        'selected_item': None,
        'selected_type': None,
    }


def _load_data_blocking(ctx: 'AppContext', state: Dict[str, Any]) -> None:
    """Load first page of data + total counts. Runs in background thread."""

    # --- Sessions ---
    try:
        sessions = ctx.session_service.get_recent(limit=PAGE_SIZE, offset=0) or []
        state['sessions'] = sessions
        state['sessions_loaded'] = len(sessions)
    except Exception as e:
        logger.error(f"Error loading sessions: {e}")
        state['sessions'] = []
        state['sessions_loaded'] = 0

    try:
        result = ctx.session_service.db.execute_one(
            "SELECT COUNT(*) as c FROM sessions WHERE status = 'active' AND type = 'single'"
        )
        state['total_sessions_count'] = result['c'] if result else len(state['sessions'])
    except Exception as e:
        logger.error(f"Error counting sessions: {e}")
        state['total_sessions_count'] = len(state['sessions'])

    # --- Batches ---
    try:
        batches = ctx.batch_service.list_batch_sessions(limit=PAGE_SIZE, offset=0) or []
        state['batches'] = batches
        state['batches_loaded'] = len(batches)
    except Exception as e:
        logger.error(f"Error loading batches: {e}")
        state['batches'] = []
        state['batches_loaded'] = 0

    try:
        result = ctx.batch_service.db.execute_one(
            "SELECT COUNT(*) as c FROM batch_sessions"
        )
        state['total_batches_count'] = result['c'] if result else len(state['batches'])
    except Exception as e:
        logger.error(f"Error counting batches: {e}")
        state['total_batches_count'] = len(state['batches'])

    state['loading'] = False


def _load_more_blocking(ctx: 'AppContext', state: Dict[str, Any], tab: str) -> None:
    """Load next page for the given tab. Runs in background thread."""
    if tab == 'sessions':
        offset = state['sessions_loaded']
        try:
            more = ctx.session_service.get_recent(limit=PAGE_SIZE, offset=offset) or []
            state['sessions'] = state['sessions'] + more
            state['sessions_loaded'] += len(more)
        except Exception as e:
            logger.error(f"Error loading more sessions: {e}")
    else:
        offset = state['batches_loaded']
        try:
            more = ctx.batch_service.list_batch_sessions(limit=PAGE_SIZE, offset=offset) or []
            state['batches'] = state['batches'] + more
            state['batches_loaded'] += len(more)
        except Exception as e:
            logger.error(f"Error loading more batches: {e}")

    state['loading_more'] = False


async def load_data_async(ctx: 'AppContext', state: Dict[str, Any]) -> None:
    """Load first page in background thread (truly non-blocking)."""
    loop = asyncio.get_event_loop()
    await loop.run_in_executor(_executor, _load_data_blocking, ctx, state)


async def load_more_async(ctx: 'AppContext', state: Dict[str, Any], tab: str) -> None:
    """Load next page in background thread."""
    state['loading_more'] = True
    loop = asyncio.get_event_loop()
    await loop.run_in_executor(_executor, _load_more_blocking, ctx, state, tab)


def has_more(state: Dict[str, Any], tab: str) -> bool:
    """Whether there are more items to load for the given tab."""
    if tab == 'sessions':
        return state['sessions_loaded'] < state['total_sessions_count']
    else:
        return state['batches_loaded'] < state['total_batches_count']


def get_filtered_items(state: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Get filtered and sorted items based on current state."""
    is_sessions = state['active_tab'] == 'sessions'
    items = state['sessions'] if is_sessions else state['batches']

    # Filter by search
    query = state.get('search_query', '').lower()
    if query:
        items = [i for i in items if query in (i.get('name') or '').lower()]

    # Sort
    sort_by = state.get('sort_by', 'updated_at')
    reverse = state.get('sort_order', 'desc') == 'desc'

    if sort_by == 'name':
        items = sorted(items, key=lambda x: (x.get('name') or '').lower(), reverse=reverse)
    else:
        items = sorted(items, key=lambda x: x.get(sort_by) or '', reverse=reverse)

    return items


def select_item(state: Dict[str, Any], item: Dict[str, Any], item_type: str) -> None:
    """Select an item."""
    state['selected_item'] = item
    state['selected_type'] = item_type


def clear_selection(state: Dict[str, Any]) -> None:
    """Clear current selection."""
    state['selected_item'] = None
    state['selected_type'] = None


def toggle_batch_expand(state: Dict[str, Any], batch_id: str) -> None:
    """Toggle batch expansion."""
    expanded = state.get('expanded_batches', set())
    if batch_id in expanded:
        expanded.discard(batch_id)
    else:
        expanded.add(batch_id)
    state['expanded_batches'] = expanded


def switch_tab(state: Dict[str, Any], tab: str) -> None:
    """Switch between sessions and batches tabs."""
    state['active_tab'] = tab
    state['selected_item'] = None
    state['selected_type'] = None
    state['search_query'] = ''
    state['expanded_batches'] = set()
