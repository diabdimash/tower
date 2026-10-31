# app/screens/components/cleanliness_prefetch.py
"""
Non-blocking cleanliness calculation.
Shows table immediately with loading spinners, calculates in background.
"""

import asyncio
from typing import Callable, Optional


async def prefetch_cleanliness_if_needed(
    ctx, 
    batch_id: str, 
    client,
    state,  # Add state to check current view mode
    on_complete: Callable = None,
    table_refresh: Callable = None
):
    """
    Non-blocking cleanliness prefetch.
    
    Continues calculating even if user switches tabs (to populate cache).
    Only refreshes table when user is on cleanliness tab.
    
    Args:
        ctx: App context
        batch_id: Batch session ID
        client: NiceGUI client
        state: BatchScreenState to check current view mode
        on_complete: Callback when all done
        table_refresh: Function to refresh table for progressive updates
    """
    batch = ctx.batch_service.get_batch_session(batch_id)
    if not batch:
        if on_complete and state.view_mode == 'cleanliness':
            on_complete()
        return
    
    items = batch.get('items', [])
    if not items:
        if on_complete and state.view_mode == 'cleanliness':
            on_complete()
        return
    
    # Get all inputs at once
    all_inputs = ctx.batch_service.get_all_item_inputs(batch_id)
    
    # Find items that need calculation
    items_to_calculate = []
    for item in items:
        dataset_id = item.get('dataset_id')
        if not dataset_id:
            continue
        
        preset = all_inputs.get(item['id'], {})
        if not ctx.cleanliness_cache.is_cached(dataset_id, preset):
            items_to_calculate.append((item, preset))
    
    # If all cached, just call complete
    if not items_to_calculate:
        if on_complete and state.view_mode == 'cleanliness':
            on_complete()
        return
    
    # Calculate in batches of 10
    batch_size = 10
    total = len(items_to_calculate)
    
    for i in range(0, total, batch_size):
        batch_items = items_to_calculate[i:i + batch_size]
        
        # Always calculate (populates cache for later)
        await asyncio.to_thread(
            _calculate_batch,
            ctx,
            batch_items
        )
        
        # Only refresh table if user is viewing cleanliness tab
        if state.view_mode == 'cleanliness' and table_refresh and client:
            try:
                with client:
                    table_refresh()
            except Exception:
                pass  # Client disconnected
        
        # Small yield to keep UI responsive
        await asyncio.sleep(0.02)
    
    # Final callback only if still on cleanliness tab
    if state.view_mode == 'cleanliness' and on_complete and client:
        try:
            with client:
                on_complete()
        except Exception:
            pass


def _calculate_batch(ctx, items_with_presets: list):
    """Synchronous batch calculation (runs in thread pool)."""
    for item, preset in items_with_presets:
        dataset_id = item.get('dataset_id')
        if dataset_id:
            try:
                ctx.cleanliness_cache.get_stats(dataset_id, preset)
            except Exception as e:
                print(f"Cleanliness calc error for {item.get('filename', 'unknown')}: {e}")
