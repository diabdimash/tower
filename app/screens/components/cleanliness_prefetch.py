# # app/screens/batch/components/cleanliness_prefetch.py
# """
# Background pre-calculation component for cleanliness data.

# Shows a progress dialog while calculating cleanliness for all batch items.
# Used when switching to the cleanliness tab for the first time.
# """

# from nicegui import ui
# import asyncio
# from typing import Callable, Optional


# class CleanlinessPrefetch:
#     """
#     Handles background pre-calculation of cleanliness for batch items.
    
#     Usage:
#         prefetch = CleanlinessPrefetch(ctx, batch_id)
#         await prefetch.run(on_complete=refresh_table)
#     """
    
#     def __init__(self, ctx, batch_id: str):
#         self.ctx = ctx
#         self.batch_id = batch_id
#         self.dialog = None
#         self.progress_bar = None
#         self.status_label = None
#         self.cancel_requested = False
    
#     async def run(self, on_complete: Optional[Callable] = None) -> dict:
#         """
#         Run prefetch with progress dialog.
        
#         Args:
#             on_complete: Callback to run when prefetch completes
            
#         Returns:
#             dict with 'total', 'cached', 'calculated', 'errors'
#         """
#         batch = self.ctx.batch_service.get_batch_session(self.batch_id)
#         if not batch:
#             return {'total': 0, 'cached': 0, 'calculated': 0, 'errors': 0}
        
#         items = batch.get('items', [])
#         total = len(items)
        
#         if total == 0:
#             if on_complete:
#                 on_complete()
#             return {'total': 0, 'cached': 0, 'calculated': 0, 'errors': 0}
        
#         # Check how many are already cached
#         cache = self.ctx.cleanliness_cache
#         cache_stats_before = cache.get_cache_stats()
        
#         # Quick check: if all items likely cached, skip dialog
#         items_needing_calc = self._count_uncached(items)
        
#         if items_needing_calc == 0:
#             # All cached, just trigger callback
#             if on_complete:
#                 on_complete()
#             return {'total': total, 'cached': total, 'calculated': 0, 'errors': 0}
        
#         # Show progress dialog
#         self._show_dialog(total)
        
#         # Run calculations
#         results = await self._calculate_all(items)
        
#         # Close dialog
#         if self.dialog:
#             self.dialog.close()
        
#         # Trigger callback
#         if on_complete and not self.cancel_requested:
#             on_complete()
        
#         return results
    
#     def _count_uncached(self, items: list) -> int:
#         """Count items that need calculation (not in cache or params changed)."""
#         count = 0
#         cache = self.ctx.cleanliness_cache
        
#         for item in items:
#             dataset_id = item.get('dataset_id')
#             if not dataset_id:
#                 continue
            
#             # preset_name = item.get('preset_name', 'default')
#             # preset = self.ctx.batch_service.get_preset(self.batch_id, preset_name) or {}
#             preset = self.ctx.batch_service.get_item_inputs(self.batch_id, item.get('id'))
            
#             # Check if we'd get a cache hit
#             nominal_in = preset.get('nominal_wall_in')
#             nominal_mm = nominal_in * 25.4 if nominal_in else None
#             min_real_mm = preset.get('minimum_real_value_mm')
            
#             try:
#                 dataset = self.ctx.datasets.get(dataset_id)
#                 if dataset is None:
#                     count += 1
#                     continue
                    
#                 current_hash = dataset.grid_hash
                
#                 # Check cache manually
#                 if dataset_id in cache._cache:
#                     entry = cache._cache[dataset_id]
#                     if cache._is_valid(entry, current_hash, nominal_mm, min_real_mm):
#                         continue  # Cache hit
                
#                 count += 1  # Cache miss
#             except Exception:
#                 count += 1
        
#         return count
    
#     def _show_dialog(self, total: int):
#         """Show progress dialog."""
#         with ui.dialog() as self.dialog, ui.card().classes('w-96'):
#             with ui.column().classes('w-full gap-4 p-4'):
#                 ui.label('Calculating Cleanliness').classes('text-lg font-semibold')
                
#                 self.status_label = ui.label(f'Processing 0 of {total} files...')
                
#                 self.progress_bar = ui.linear_progress(value=0, show_value=False).classes('w-full')
                
#                 with ui.row().classes('w-full justify-end'):
#                     ui.button('Cancel', on_click=self._cancel).props('flat')
        
#         self.dialog.open()
    
#     def _cancel(self):
#         """Handle cancel button."""
#         self.cancel_requested = True
#         if self.dialog:
#             self.dialog.close()
    
#     async def _calculate_all(self, items: list) -> dict:
#         """Calculate cleanliness for all items with progress updates."""
#         total = len(items)
#         calculated = 0
#         cached = 0
#         errors = 0
        
#         cache = self.ctx.cleanliness_cache
        
#         for idx, item in enumerate(items):
#             if self.cancel_requested:
#                 break
            
#             # Update progress
#             progress = (idx + 1) / total
#             if self.progress_bar:
#                 self.progress_bar.value = progress
#             if self.status_label:
#                 self.status_label.text = f'Processing {idx + 1} of {total} files...'
            
#             # Allow UI to update
#             await asyncio.sleep(0)
            
#             # Get stats (will use cache or calculate)
#             dataset_id = item.get('dataset_id')
#             if not dataset_id:
#                 errors += 1
#                 continue
            
#             # preset_name = item.get('preset_name', 'default')
#             # preset = self.ctx.batch_service.get_preset(self.batch_id, preset_name) or {}
#             preset = self.ctx.batch_service.get_item_inputs(self.batch_id, item.get('id'))
            
#             # Track if this was a cache hit or miss
#             hits_before = cache._hit_count
            
#             stats = cache.get_stats(dataset_id, preset)
            
#             if stats is None:
#                 errors += 1
#             elif cache._hit_count > hits_before:
#                 cached += 1
#             else:
#                 calculated += 1
        
#         return {
#             'total': total,
#             'cached': cached,
#             'calculated': calculated,
#             'errors': errors
#         }


# async def prefetch_cleanliness_if_needed(ctx, batch_id: str, on_complete: Callable = None):
#     """
#     Convenience function to run prefetch.
    
#     Usage in batch_screen.py:
#         async def on_view_mode_change(mode):
#             if mode == 'cleanliness':
#                 await prefetch_cleanliness_if_needed(ctx, batch_id, table.refresh)
#     """
#     prefetch = CleanlinessPrefetch(ctx, batch_id)
#     return await prefetch.run(on_complete=on_complete)




# # app/screens/components/cleanliness_prefetch.py
# """
# Non-blocking cleanliness calculation.
# Shows table immediately with loading spinners, calculates in background.
# """

# import asyncio
# from typing import Callable, Optional


# async def prefetch_cleanliness_if_needed(
#     ctx, 
#     batch_id: str, 
#     client,  # Pass client from caller
#     on_complete: Callable = None,
#     table_refresh: Callable = None
# ):
#     """
#     Non-blocking cleanliness prefetch.
    
#     1. Table shows immediately (with loading spinners)
#     2. Calculates in background batches
#     3. Refreshes table progressively as values are ready
    
#     Args:
#         ctx: App context
#         batch_id: Batch session ID
#         client: NiceGUI client (from context.client in caller)
#         on_complete: Callback when all done
#         table_refresh: Function to refresh table for progressive updates
#     """
#     batch = ctx.batch_service.get_batch_session(batch_id)
#     if not batch:
#         if on_complete:
#             on_complete()
#         return
    
#     items = batch.get('items', [])
#     if not items:
#         if on_complete:
#             on_complete()
#         return
    
#     # Get all inputs at once
#     all_inputs = ctx.batch_service.get_all_item_inputs(batch_id)
    
#     # Find items that need calculation
#     items_to_calculate = []
#     for item in items:
#         dataset_id = item.get('dataset_id')
#         if not dataset_id:
#             continue
        
#         preset = all_inputs.get(item['id'], {})
#         if not ctx.cleanliness_cache.is_cached(dataset_id, preset):
#             items_to_calculate.append((item, preset))
    
#     # If all cached, just call complete
#     if not items_to_calculate:
#         if on_complete:
#             on_complete()
#         return
    
#     # Calculate in batches of 10
#     batch_size = 10
#     total = len(items_to_calculate)
    
#     for i in range(0, total, batch_size):
#         batch_items = items_to_calculate[i:i + batch_size]
        
#         # Calculate batch in thread pool (non-blocking)
#         await asyncio.to_thread(
#             _calculate_batch,
#             ctx,
#             batch_items
#         )
        
#         # Refresh table to show newly calculated values
#         if table_refresh and client:
#             try:
#                 with client:
#                     table_refresh()
#             except Exception:
#                 pass  # Client disconnected
        
#         # Small yield to keep UI responsive
#         await asyncio.sleep(0.02)
    
#     # Final callback
#     if on_complete and client:
#         try:
#             with client:
#                 on_complete()
#         except Exception:
#             pass


# def _calculate_batch(ctx, items_with_presets: list):
#     """Synchronous batch calculation (runs in thread pool)."""
#     for item, preset in items_with_presets:
#         dataset_id = item.get('dataset_id')
#         if dataset_id:
#             try:
#                 ctx.cleanliness_cache.get_stats(dataset_id, preset)
#             except Exception as e:
#                 print(f"Cleanliness calc error for {item.get('filename', 'unknown')}: {e}")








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