# # app/screens/batch/utils.py
# import asyncio
# from nicegui import ui

# async def run_batch_processing(ctx, state, workers=4):
#     """Run batch processing with progress dialog."""
#     progress_dialog = ui.dialog()
    
#     with progress_dialog, ui.card().classes('w-96'):
#         ui.label('Processing Files').classes('text-xl font-semibold mb-4')
#         # progress_bar = ui.linear_progress(value=0)
#         # progress_label = ui.label('Initializing...')
#         with ui.linear_progress(value=0, show_value=False, size='2em').props('instant-feedback') as progress_bar:
#             percentage_label = ui.label('0%').classes('text-lg text-white font-bold absolute-center')
        
#         progress_label = ui.label('Initializing...')
        
#         async def update_progress(current, total, message):
#             # progress_bar.set_value(current / total if total > 0 else 0)
#             # progress_label.set_text(f'{message} ({current}/{total})')
#             progress_value = current / total if total > 0 else 0
#             progress_bar.set_value(progress_value)
#             percentage_label.set_text(f'{progress_value * 100:.0f}%')  # ✅ Show percentage
#             progress_label.set_text(f'{message} ({current}/{total})')
        
#         progress_dialog.open()
    
#     try:
#         ctx.parallel_executor.max_workers = workers
        
#         results = await ctx.parallel_executor.run_batch_parallel(
#             state.batch_id,
#             progress_callback=update_progress
#         )
        
#         successes = sum(1 for _, _, err in results if err is None)
#         failures = len(results) - successes
        
#         if failures > 0:
#             ui.notify(f'Completed: {successes} succeeded, {failures} failed', type='warning')
#         else:
#             ui.notify(f'All {successes} files processed successfully!', type='positive')
        
#         return results
        
#     finally:
#         progress_dialog.close()

# def handle_file_upload(ctx, state, e):
#     """Handle file upload - just add to batch, no processing."""
#     try:
#         if not state.batch_id:
#             state.batch_id = ctx.batch_service.create_batch_session()
        
#         content = e.content.read()
#         filename = e.name
        
#         # Add file to batch immediately
#         ctx.batch_service.add_files_to_batch(
#             state.batch_id,
#             [(filename, content)]
#         )
        
#         # Simple notification
#         ui.notify(f'Added {filename}', type='positive')
        
#         # Return True to indicate success
#         return True
        
#     except Exception as ex:
#         ui.notify(f'Error uploading {filename}: {str(ex)}', type='negative')
#         return False





# # app/screens/batch/utils.py
# import asyncio
# from nicegui import ui

# async def run_batch_processing(ctx, state):
#     """Run batch processing with auto-tuned parallelism."""
    
#     # Create progress dialog
#     with ui.dialog().props('persistent') as progress_dialog, ui.card().classes('w-96'):
#         ui.label('Processing Files').classes('text-xl font-semibold mb-4')
        
#         with ui.linear_progress(value=0, show_value=False, size='2em').props('instant-feedback') as progress_bar:
#             percentage_label = ui.label('0%').classes('text-lg text-white font-bold absolute-center')
        
#         progress_label = ui.label('Starting...').classes('mt-2 text-gray-600')
#         count_label = ui.label('0 / 0').classes('text-sm text-gray-500')
    
#     progress_dialog.open()
    
#     async def update_progress(completed, total, filename):
#         progress = completed / total if total > 0 else 0
#         progress_bar.set_value(progress)
#         percentage_label.set_text(f'{progress * 100:.0f}%')
#         progress_label.set_text(f'Completed: {filename}')
#         count_label.set_text(f'{completed} / {total}')
    
#     try:
#         results = await ctx.parallel_executor.run_batch_parallel(
#             state.batch_id,
#             progress_callback=update_progress
#         )
        
#         successes = sum(1 for _, _, err in results if err is None)
#         failures = len(results) - successes
        
#         if failures > 0:
#             ui.notify(f'Completed: {successes} succeeded, {failures} failed', type='warning')
#         else:
#             ui.notify(f'All {successes} files processed successfully!', type='positive')
        
#         return results
        
#     except Exception as e:
#         ui.notify(f'Processing failed: {str(e)}', type='negative')
#         raise
        
#     finally:
#         progress_dialog.close()



# async def run_batch_processing(ctx, state):
#     """Run batch processing with cancel support."""
    
#     cancel_requested = False
    
#     with ui.dialog().props('persistent') as progress_dialog, ui.card().classes('w-96'):
#         ui.label('Processing Files').classes('text-xl font-semibold mb-4')
        
#         with ui.linear_progress(value=0, show_value=False, size='2em').props('instant-feedback') as progress_bar:
#             percentage_label = ui.label('0%').classes('text-lg text-white font-bold absolute-center')
        
#         progress_label = ui.label('Starting...').classes('mt-2 text-gray-600')
#         count_label = ui.label('0 / 0').classes('text-sm text-gray-500')
        
#         with ui.row().classes('w-full justify-end mt-4'):
#             def request_cancel():
#                 nonlocal cancel_requested
#                 cancel_requested = True
#                 progress_label.set_text('Cancelling after current items...')
#                 cancel_btn.disable()
            
#             cancel_btn = ui.button('Cancel', on_click=request_cancel).props('flat color=red')
    
#     progress_dialog.open()
    
#     async def update_progress(completed, total, filename):
#         nonlocal cancel_requested
#         progress = completed / total if total > 0 else 0
#         progress_bar.set_value(progress)
#         percentage_label.set_text(f'{progress * 100:.0f}%')
#         progress_label.set_text(f'Completed: {filename}')
#         count_label.set_text(f'{completed} / {total}')
        
#         # Return False to signal cancellation
#         return not cancel_requested
    
#     try:
#         results = await ctx.parallel_executor.run_batch_parallel(
#             state.batch_id,
#             progress_callback=update_progress
#         )
        
#         successes = sum(1 for _, _, err in results if err is None)
#         failures = sum(1 for _, _, err in results if err is not None)
#         cancelled_count = 0
        
#         # Check if cancelled mid-way
#         if cancel_requested:
#             batch = ctx.batch_service.get_batch_session(state.batch_id)
#             cancelled_count = sum(1 for item in batch.get('items', []) 
#                                   if item.get('status') == 'pending')
#             ui.notify(f'Cancelled. Processed: {successes}, Remaining: {cancelled_count}', type='warning')
#         elif failures > 0:
#             ui.notify(f'Completed: {successes} succeeded, {failures} failed', type='warning')
#             # Show error details
#             await show_error_details(results, ctx, state)
#         else:
#             ui.notify(f'All {successes} files processed successfully!', type='positive')
        
#         return results
        
#     except Exception as e:
#         ui.notify(f'Processing failed: {str(e)}', type='negative')
#         raise
        
#     finally:
#         progress_dialog.close()

# async def run_batch_processing(ctx, state):
#     """Run batch processing with cancel support."""
    
#     cancel_requested = False
    
#     with ui.dialog().props('persistent') as progress_dialog, ui.card().classes('w-96'):
#         ui.label('Processing Files').classes('text-xl font-semibold mb-4')
        
#         with ui.linear_progress(value=0, show_value=False, size='2em').props('instant-feedback') as progress_bar:
#             percentage_label = ui.label('0%').classes('text-lg text-white font-bold absolute-center')
        
#         progress_label = ui.label('Starting...').classes('mt-2 text-gray-600')
#         count_label = ui.label('0 / 0').classes('text-sm text-gray-500')
        
#         # Cancel button container - so we can update it
#         with ui.row().classes('w-full justify-end mt-4') as cancel_row:
#             def request_cancel():
#                 nonlocal cancel_requested
#                 cancel_requested = True
#                 cancel_row.clear()
#                 with cancel_row:
#                     ui.spinner('dots', size='sm').classes('mr-2')
#                     ui.label('Cancelling... finishing running tasks').classes('text-orange-600')
            
#             cancel_btn = ui.button('Cancel', on_click=request_cancel).props('flat color=red')
    
#     progress_dialog.open()
    
#     async def update_progress(completed, total, filename):
#         nonlocal cancel_requested
#         progress = completed / total if total > 0 else 0
#         progress_bar.set_value(progress)
#         percentage_label.set_text(f'{progress * 100:.0f}%')
#         progress_label.set_text(f'Completed: {filename}')
#         count_label.set_text(f'{completed} / {total}')
#         return not cancel_requested
    
#     try:
#         results = await ctx.parallel_executor.run_batch_parallel(
#             state.batch_id,
#             progress_callback=update_progress
#         )
        
#         successes = sum(1 for _, _, err in results if err is None)
#         failures = sum(1 for _, _, err in results if err is not None)
        
#         if cancel_requested:
#             batch = ctx.batch_service.get_batch_session(state.batch_id)
#             remaining = sum(1 for item in batch.get('items', []) 
#                           if item.get('status') == 'pending')
#             ui.notify(f'Cancelled. Completed: {successes}, Remaining: {remaining}', type='warning')
#         elif failures > 0:
#             ui.notify(f'Completed: {successes} succeeded, {failures} failed', type='warning')
#             await show_error_details(results, ctx, state)
#         else:
#             ui.notify(f'All {successes} files processed successfully!', type='positive')
        
#         return results
        
#     except Exception as e:
#         ui.notify(f'Processing failed: {str(e)}', type='negative')
#         raise
        
#     finally:
#         progress_dialog.close()


# async def show_error_details(results, ctx, state):
#     """Show dialog with error details."""
#     failures = [(r[0], r[2]) for r in results if r[2] is not None]
#     if not failures:
#         return
    
#     # Get batch for filename lookup
#     batch = ctx.batch_service.get_batch_session(state.batch_id)
#     item_lookup = {item['id']: item for item in batch.get('items', [])}
    
#     with ui.dialog() as error_dialog, ui.card().classes('w-[500px]'):
#         ui.label('Processing Errors').classes('text-lg font-semibold text-red-600 mb-4')
        
#         with ui.column().classes('max-h-[300px] overflow-y-auto gap-2 w-full'):
#             for item_id, error in failures:
#                 item = item_lookup.get(item_id, {})
#                 filename = item.get('filename', str(item_id)[:8] if item_id else 'Unknown')
#                 with ui.card().classes('w-full p-3 bg-red-50'):
#                     ui.label(filename).classes('font-medium')
#                     ui.label(str(error)).classes('text-sm text-red-700 break-all')
        
#         ui.button('Close', on_click=error_dialog.close).props('outline').classes('mt-4')
    
#     error_dialog.open()


# def handle_file_upload(ctx, state, e):
#     """Handle file upload - add to batch."""
#     try:
#         if not state.batch_id:
#             state.batch_id = ctx.batch_service.create_batch_session()
        
#         content = e.content.read()
#         filename = e.name
        
#         ctx.batch_service.add_files_to_batch(
#             state.batch_id,
#             [(filename, content)]
#         )
        
#         ui.notify(f'Added {filename}', type='positive')
#         return True
        
#     except Exception as ex:
#         ui.notify(f'Error uploading {filename}: {str(ex)}', type='negative')
#         return False

























# app/screens/batch/utils.py
import asyncio
from nicegui import ui


# async def run_batch_processing(ctx, state):
#     """Run batch processing with cancel support."""
    
#     cancel_requested = False
    
#     with ui.dialog().props('persistent') as progress_dialog, ui.card().classes('w-96'):
#         ui.label('Processing Files').classes('text-xl font-semibold mb-4')
        
#         with ui.linear_progress(value=0, show_value=False, size='2em').props('instant-feedback') as progress_bar:
#             percentage_label = ui.label('0%').classes('text-lg text-white font-bold absolute-center')
        
#         progress_label = ui.label('Starting...').classes('mt-2 text-gray-600')
#         count_label = ui.label('0 / 0').classes('text-sm text-gray-500')
        
#         with ui.row().classes('w-full justify-end mt-4') as cancel_row:
#             def request_cancel():
#                 nonlocal cancel_requested
#                 cancel_requested = True
#                 cancel_row.clear()
#                 with cancel_row:
#                     ui.spinner('dots', size='sm').classes('mr-2')
#                     ui.label('Cancelling... finishing running tasks').classes('text-orange-600')
            
#             cancel_btn = ui.button('Cancel', on_click=request_cancel).props('flat color=red')
    
#     progress_dialog.open()
    
#     async def update_progress(completed, total, filename):
#         nonlocal cancel_requested
#         progress = completed / total if total > 0 else 0
#         progress_bar.set_value(progress)
#         percentage_label.set_text(f'{progress * 100:.0f}%')
#         progress_label.set_text(f'Completed: {filename}')
#         count_label.set_text(f'{completed} / {total}')
#         return not cancel_requested
    
#     try:
#         results = await ctx.parallel_executor.run_batch_parallel(
#             state.batch_id,
#             progress_callback=update_progress
#         )
        
#         successes = sum(1 for _, _, err in results if err is None)
#         failures = sum(1 for _, _, err in results if err is not None)
        
#         if cancel_requested:
#             batch = ctx.batch_service.get_batch_session(state.batch_id)
#             remaining = sum(1 for item in batch.get('items', []) 
#                           if item.get('status') == 'pending')
#             ui.notify(f'Cancelled. Completed: {successes}, Remaining: {remaining}', type='warning')
#         elif failures > 0:
#             ui.notify(f'Completed: {successes} succeeded, {failures} failed', type='warning')
#             await show_error_details(results, ctx, state)
#         else:
#             ui.notify(f'All {successes} files processed successfully!', type='positive')
        
#         return results
        
#     except Exception as e:
#         ui.notify(f'Processing failed: {str(e)}', type='negative')
#         raise
        
#     finally:
#         progress_dialog.close()


# async def show_error_details(results, ctx, state):
#     """Show dialog with error details."""
#     failures = [(r[0], r[2]) for r in results if r[2] is not None]
#     if not failures:
#         return
    
#     batch = ctx.batch_service.get_batch_session(state.batch_id)
#     item_lookup = {item['id']: item for item in batch.get('items', [])}
    
#     with ui.dialog() as error_dialog, ui.card().classes('w-[500px]'):
#         ui.label('Processing Errors').classes('text-lg font-semibold text-red-600 mb-4')
        
#         with ui.column().classes('max-h-[300px] overflow-y-auto gap-2 w-full'):
#             for item_id, error in failures:
#                 item = item_lookup.get(item_id, {})
#                 filename = item.get('filename', str(item_id)[:8] if item_id else 'Unknown')
#                 with ui.card().classes('w-full p-3 bg-red-50'):
#                     ui.label(filename).classes('font-medium')
#                     ui.label(str(error)).classes('text-sm text-red-700 break-all')
        
#         ui.button('Close', on_click=error_dialog.close).props('outline').classes('mt-4')
    
#     error_dialog.open()


async def run_batch_processing(ctx, state, client, item_ids = None):
    """Run batch processing with cancel support."""
    
    cancel_requested = False
    
    with client:  # <- Wrap UI creation
        with ui.dialog().props('persistent') as progress_dialog, ui.card().classes('w-96'):
            ui.label('Processing Files').classes('text-xl font-semibold mb-4')
            
            with ui.linear_progress(value=0, show_value=False, size='2em').props('instant-feedback') as progress_bar:
                percentage_label = ui.label('0%').classes('text-lg text-white font-bold absolute-center')
            
            progress_label = ui.label('Starting...').classes('mt-2 text-gray-600')
            count_label = ui.label('0 / 0').classes('text-sm text-gray-500')
            
            with ui.row().classes('w-full justify-end mt-4') as cancel_row:
                def request_cancel():
                    nonlocal cancel_requested
                    cancel_requested = True
                    cancel_row.clear()
                    with cancel_row:
                        ui.spinner('dots', size='sm').classes('mr-2')
                        ui.label('Cancelling... finishing running tasks').classes('text-orange-600')
                
                cancel_btn = ui.button('Cancel', on_click=request_cancel).props('flat color=red')
    
    progress_dialog.open()
    
    async def update_progress(completed, total, filename):
        nonlocal cancel_requested
        with client:  # <- Wrap UI updates
            progress = completed / total if total > 0 else 0
            progress_bar.set_value(progress)
            percentage_label.set_text(f'{progress * 100:.0f}%')
            progress_label.set_text(f'Completed: {filename}')
            count_label.set_text(f'{completed} / {total}')
        return not cancel_requested
    
    try:
        results = await ctx.parallel_executor.run_batch_parallel(
            state.batch_id,
            progress_callback=update_progress,
            item_ids=item_ids
        )
        
        successes = sum(1 for _, _, err in results if err is None)
        failures = sum(1 for _, _, err in results if err is not None)
        
        with client:  # <- Wrap UI
            if cancel_requested:
                batch = ctx.batch_service.get_batch_session(state.batch_id)
                remaining = sum(1 for item in batch.get('items', []) 
                              if item.get('status') == 'pending')
                ui.notify(f'Cancelled. Completed: {successes}, Remaining: {remaining}', type='warning')
            elif failures > 0:
                ui.notify(f'Completed: {successes} succeeded, {failures} failed', type='warning')
                await show_error_details(results, ctx, state, client)  # <- Pass client
            else:
                ui.notify(f'All {successes} files processed successfully!', type='positive')
        
        return results
        
    except Exception as e:
        with client:
            ui.notify(f'Processing failed: {str(e)}', type='negative')
        raise
        
    finally:
        with client:
            progress_dialog.close()


async def show_error_details(results, ctx, state, client):
    """Show dialog with error details."""
    failures = [(r[0], r[2]) for r in results if r[2] is not None]
    if not failures:
        return
    
    batch = ctx.batch_service.get_batch_session(state.batch_id)
    item_lookup = {item['id']: item for item in batch.get('items', [])}
    
    with client:  # <- Wrap UI
        with ui.dialog() as error_dialog, ui.card().classes('w-[500px]'):
            ui.label('Processing Errors').classes('text-lg font-semibold text-red-600 mb-4')
            
            with ui.column().classes('max-h-[300px] overflow-y-auto gap-2 w-full'):
                for item_id, error in failures:
                    item = item_lookup.get(item_id, {})
                    filename = item.get('filename', str(item_id)[:8] if item_id else 'Unknown')
                    with ui.card().classes('w-full p-3 bg-red-50'):
                        ui.label(filename).classes('font-medium')
                        ui.label(str(error)).classes('text-sm text-red-700 break-all')
            
            ui.button('Close', on_click=error_dialog.close).props('outline').classes('mt-4')
        
        error_dialog.open()


# async def run_auto_corrosion(ctx, state, components, client):
#     """
#     Run auto-corrosion calculation with progress UI.
    
#     This is the UI orchestration layer - business logic is in CorrosionCalculator.
#     """
#     from app.services.corrosion_calculator import CorrosionCalculator
    
#     if not state.selected_items:
#         ui.notify('Please select files first', type='warning')
#         return
    
#     total = len(state.selected_items)
#     calculator = CorrosionCalculator(ctx.batch_service, ctx.datasets)
    
#     # Create progress dialog
#     with client:
#         with ui.dialog().props('persistent') as progress_dialog, ui.card().classes('w-96'):
#             ui.label('Calculating Corrosion Rates').classes('text-xl font-semibold mb-4')
            
#             with ui.linear_progress(value=0, show_value=False, size='2em').props('instant-feedback') as progress_bar:
#                 percentage_label = ui.label('0%').classes('text-lg text-white font-bold absolute-center')
            
#             progress_label = ui.label('Starting...').classes('mt-2 text-gray-600')
#             count_label = ui.label(f'0 / {total}').classes('text-sm text-gray-500')
    
#     progress_dialog.open()
    
#     # Progress tracking for async updates
#     progress_state = {'completed': 0, 'current_file': ''}
    
#     def sync_progress_callback(completed: int, total: int, filename: str):
#         """Sync callback from calculator - stores state for async UI update."""
#         progress_state['completed'] = completed
#         progress_state['current_file'] = filename
    
#     async def update_ui_periodically():
#         """Async task to update UI from progress state."""
#         while progress_state['completed'] < total:
#             completed = progress_state['completed']
#             filename = progress_state['current_file']
            
#             if completed > 0:
#                 progress = completed / total
#                 progress_bar.set_value(progress)
#                 percentage_label.set_text(f'{progress * 100:.0f}%')
#                 progress_label.set_text(f'Processing: {filename}')
#                 count_label.set_text(f'{completed} / {total}')
            
#             await asyncio.sleep(0.1)
    
#     try:
#         # Start UI updater
#         ui_task = asyncio.create_task(update_ui_periodically())
        
#         # Run calculation in thread pool (non-blocking)
#         summary = await asyncio.to_thread(
#             calculator.calculate_for_items,
#             state.batch_id,
#             list(state.selected_items),
#             sync_progress_callback
#         )
        
#         # Cancel UI updater
#         ui_task.cancel()
#         try:
#             await ui_task
#         except asyncio.CancelledError:
#             pass
        
#         # Final UI update
#         progress_bar.set_value(1.0)
#         percentage_label.set_text('100%')
#         progress_label.set_text('Complete!')
#         await asyncio.sleep(0.3)
        
#     finally:
#         progress_dialog.close()
    
#     # Show results summary
#     show_corrosion_summary(summary.to_dict(), client)
    
#     # Refresh table
#     components['table'].refresh()


# def show_corrosion_summary(results: dict, client):
#     """Show summary dialog of auto-calculation results."""
#     success_count = len(results['success'])
#     skip_count = len(results['skipped'])
#     error_count = len(results['errors'])
    
#     with client:
#         with ui.dialog() as dialog, ui.card().classes('w-[650px]'):
#             # Header with close button
#             with ui.row().classes('items-center justify-between w-full mb-4'):
#                 ui.label('Auto-Calculation Results').classes('text-xl font-semibold')
#                 ui.button(icon='close', on_click=dialog.close).props('flat round dense')
            
#             # Summary statistics row
#             with ui.row().classes('justify-center gap-4 mb-6 w-full'):
#                 if success_count > 0:
#                     with ui.card().classes('p-4 bg-green-50 border border-green-200 min-w-[120px]'):
#                         with ui.column().classes('items-center gap-1'):
#                             ui.icon('check_circle', size='32px').classes('text-green-600')
#                             ui.label(str(success_count)).classes('text-2xl font-bold text-green-700')
#                             ui.label('Updated').classes('text-sm text-green-600')
                
#                 if skip_count > 0:
#                     with ui.card().classes('p-4 bg-orange-50 border border-orange-200 min-w-[120px]'):
#                         with ui.column().classes('items-center gap-1'):
#                             ui.icon('warning', size='32px').classes('text-orange-600')
#                             ui.label(str(skip_count)).classes('text-2xl font-bold text-orange-700')
#                             ui.label('Skipped').classes('text-sm text-orange-600')
                
#                 if error_count > 0:
#                     with ui.card().classes('p-4 bg-red-50 border border-red-200 min-w-[120px]'):
#                         with ui.column().classes('items-center gap-1'):
#                             ui.icon('error', size='32px').classes('text-red-600')
#                             ui.label(str(error_count)).classes('text-2xl font-bold text-red-700')
#                             ui.label('Errors').classes('text-sm text-red-600')
            
#             ui.separator().classes('mb-4')
            
#             # Tabs
#             with ui.tabs().classes('w-full bg-gray-50 rounded-lg') as tabs:
#                 success_tab = ui.tab('Success', icon='check_circle')
#                 skipped_tab = ui.tab('Skipped', icon='warning')
#                 errors_tab = ui.tab('Errors', icon='error')
            
#             with ui.tab_panels(tabs, value=success_tab).classes('w-full min-h-[280px]'):
#                 # Success panel
#                 with ui.tab_panel(success_tab).classes('p-2'):
#                     if results['success']:
#                         with ui.scroll_area().classes('h-[280px] w-full'):
#                             with ui.column().classes('gap-3 w-full pr-2'):
#                                 for item in results['success']:
#                                     with ui.card().classes('w-full p-4 bg-white border border-green-200 hover:shadow-md transition-shadow'):
#                                         with ui.row().classes('items-center justify-between w-full'):
#                                             # Left - file info
#                                             with ui.row().classes('items-center gap-3'):
#                                                 ui.icon('check_circle', size='24px').classes('text-green-600')
#                                                 with ui.column().classes('gap-0'):
#                                                     ui.label(item['file']).classes('font-semibold text-gray-800')
#                                                     ui.label(f"Rate: {item['rate']:.3f} mm/yr").classes('text-sm text-green-700 font-medium')
                                            
#                                             # Right - measurements
#                                             with ui.column().classes('items-end gap-0'):
#                                                 ui.label(f"Min: {item['t_min']:.2f} mm").classes('text-xs text-gray-600')
#                                                 ui.label(f"Nominal: {item['nominal']:.2f} mm").classes('text-xs text-gray-500')
#                     else:
#                         with ui.column().classes('items-center justify-center h-[200px] w-full'):
#                             ui.icon('check_circle_outline', size='48px').classes('text-gray-300 mb-2')
#                             ui.label('No files were updated').classes('text-gray-500')
                
#                 # Skipped panel
#                 with ui.tab_panel(skipped_tab).classes('p-2'):
#                     if results['skipped']:
#                         with ui.scroll_area().classes('h-[280px] w-full'):
#                             with ui.column().classes('gap-3 w-full pr-2'):
#                                 for item in results['skipped']:
#                                     with ui.card().classes('w-full p-4 bg-white border border-orange-200'):
#                                         with ui.row().classes('items-start gap-3'):
#                                             ui.icon('warning', size='24px').classes('text-orange-500 mt-0.5')
#                                             with ui.column().classes('gap-1 flex-grow'):
#                                                 ui.label(item['file']).classes('font-semibold text-gray-800')
#                                                 with ui.card().classes('bg-orange-50 p-2 mt-1 border-l-4 border-orange-400'):
#                                                     ui.label(item['reason']).classes('text-sm text-orange-700')
#                     else:
#                         with ui.column().classes('items-center justify-center h-[200px] w-full'):
#                             ui.icon('done_all', size='48px').classes('text-gray-300 mb-2')
#                             ui.label('No files were skipped').classes('text-gray-500')
                
#                 # Errors panel
#                 with ui.tab_panel(errors_tab).classes('p-2'):
#                     if results['errors']:
#                         with ui.scroll_area().classes('h-[280px] w-full'):
#                             with ui.column().classes('gap-3 w-full pr-2'):
#                                 for item in results['errors']:
#                                     with ui.card().classes('w-full p-4 bg-white border border-red-200'):
#                                         with ui.row().classes('items-start gap-3'):
#                                             ui.icon('error', size='24px').classes('text-red-500 mt-0.5')
#                                             with ui.column().classes('gap-1 flex-grow'):
#                                                 ui.label(item['file']).classes('font-semibold text-gray-800')
#                                                 with ui.card().classes('bg-red-50 p-2 mt-1 border-l-4 border-red-400'):
#                                                     ui.label(item['error']).classes('text-sm text-red-700 font-mono')
#                     else:
#                         with ui.column().classes('items-center justify-center h-[200px] w-full'):
#                             ui.icon('check_circle', size='48px').classes('text-gray-300 mb-2')
#                             ui.label('No errors occurred').classes('text-gray-500')
        
#         dialog.open()








async def run_auto_corrosion(ctx, state, components, client):
    """
    Run auto-corrosion calculation with progress UI.
    """
    from app.services.corrosion_calculator import CorrosionCalculator
    
    if not state.selected_items:
        ui.notify('Please select files first', type='warning')
        return
    
    total = len(state.selected_items)
    calculator = CorrosionCalculator(ctx.batch_service, ctx.datasets)
    
    with client:
        with ui.dialog().props('persistent') as progress_dialog:
            with ui.card().style(
                'width: 380px; max-width: 380px; padding: 0 !important; '
                'overflow: hidden; border-radius: 12px;'
            ).props('flat bordered'):
                # Header
                with ui.element('div').style(
                    'padding: 18px 20px; border-bottom: 1px solid #e2e8f0; '
                    'display: flex; align-items: center; gap: 12px; '
                    'width: 100%; box-sizing: border-box;'
                ):
                    with ui.element('div').style(
                        'width: 34px; height: 34px; background: #eef2ff; border-radius: 8px; '
                        'display: flex; align-items: center; justify-content: center; flex-shrink: 0;'
                    ):
                        ui.icon('speed', size='18px').style('color: #6366f1;')
                    with ui.column().classes('gap-0'):
                        ui.label('Auto-Corrosion Rate').style(
                            'font-size: 0.9rem; font-weight: 600; color: #1e293b;'
                        )
                        ui.label(f'Processing {total} file{"s" if total != 1 else ""}').style(
                            'font-size: 0.75rem; color: #94a3b8;'
                        )
                
                # Progress content
                with ui.element('div').style(
                    'padding: 20px; width: 100%; box-sizing: border-box;'
                ):
                    with ui.element('div').style(
                        'width: 100%; height: 32px; background: #f1f5f9; border-radius: 6px; '
                        'position: relative; overflow: hidden;'
                    ):
                        progress_fill = ui.element('div').style(
                            'width: 0%; height: 100%; background: #6366f1; '
                            'border-radius: 6px; transition: width 0.3s ease;'
                        )
                        percentage_label = ui.label('0%').style(
                            'position: absolute; top: 50%; left: 50%; '
                            'transform: translate(-50%, -50%); '
                            'font-size: 0.75rem; font-weight: 700; color: #334155;'
                        )
                    
                    progress_label = ui.label('Starting...').style(
                        'font-size: 0.75rem; color: #64748b; margin-top: 10px;'
                    )
                    count_label = ui.label(f'0 / {total}').style(
                        'font-size: 0.7rem; color: #94a3b8; margin-top: 2px;'
                    )
    
    progress_dialog.open()
    
    progress_state = {'completed': 0, 'current_file': ''}
    
    def sync_progress_callback(completed, total, filename):
        progress_state['completed'] = completed
        progress_state['current_file'] = filename
    
    async def update_ui_periodically():
        while progress_state['completed'] < total:
            completed = progress_state['completed']
            filename = progress_state['current_file']
            if completed > 0:
                pct = completed / total
                progress_fill.style(
                    f'width: {pct * 100:.0f}%; height: 100%; background: #6366f1; '
                    'border-radius: 6px; transition: width 0.3s ease;'
                )
                percentage_label.set_text(f'{pct * 100:.0f}%')
                if pct > 0.5:
                    percentage_label.style(
                        'position: absolute; top: 50%; left: 50%; '
                        'transform: translate(-50%, -50%); '
                        'font-size: 0.85rem; font-weight: 700; color: white;'
                    )
                name = filename if len(filename) <= 35 else filename[:32] + '...'
                progress_label.set_text(name)
                count_label.set_text(f'{completed} / {total}')
            await asyncio.sleep(0.1)
    
    try:
        ui_task = asyncio.create_task(update_ui_periodically())
        summary = await asyncio.to_thread(
            calculator.calculate_for_items,
            state.batch_id,
            list(state.selected_items),
            sync_progress_callback
        )
        ui_task.cancel()
        try:
            await ui_task
        except asyncio.CancelledError:
            pass
        
        progress_fill.style(
            'width: 100%; height: 100%; background: #22c55e; '
            'border-radius: 6px; transition: width 0.3s ease, background 0.3s ease;'
        )
        percentage_label.set_text('Done')
        percentage_label.style(
            'position: absolute; top: 50%; left: 50%; '
            'transform: translate(-50%, -50%); '
            'font-size: 0.85rem; font-weight: 700; color: white;'
        )
        progress_label.set_text('Complete')
        await asyncio.sleep(0.5)
    finally:
        progress_dialog.close()
    
    show_corrosion_summary(summary.to_dict(), client)
    components['table'].refresh()


def show_corrosion_summary(results: dict, client):
    """Show summary dialog of auto-calculation results."""
    success_count = len(results['success'])
    skip_count = len(results['skipped'])
    error_count = len(results['errors'])
    total = success_count + skip_count + error_count
    
    with client:
        # Kill Quasar's default tab panel padding
        ui.add_head_html('''<style>
        .corrosion-summary .q-card__section { padding: 0 !important; }
        .corrosion-summary .q-tab-panel { padding: 2px 0 0 0 !important; }
        .corrosion-summary .q-tab-panels { padding: 0 !important; margin: 0 !important; }
        .corrosion-summary .q-tab-panels--vertical { margin: 0 !important; }
        </style>''')
        
        with ui.dialog() as dialog:
            with ui.card().classes('corrosion-summary').style(
                'width: 480px; max-width: 480px; max-height: 85vh; padding: 0 !important; '
                'overflow: hidden; display: flex; flex-direction: column; border-radius: 12px;'
            ).props('flat bordered'):
                
                # Header
                with ui.element('div').style(
                    'padding: 18px 20px; border-bottom: 1px solid #e2e8f0; flex-shrink: 0; '
                    'display: flex; align-items: center; justify-content: space-between; '
                    'width: 100%; box-sizing: border-box;'
                ):
                    with ui.element('div').style('display: flex; align-items: center; gap: 12px;'):
                        with ui.element('div').style(
                            'width: 34px; height: 34px; background: #f0fdf4; border-radius: 8px; '
                            'display: flex; align-items: center; justify-content: center; flex-shrink: 0;'
                        ):
                            ui.icon('check_circle', size='18px').style('color: #22c55e;')
                        with ui.column().classes('gap-0'):
                            ui.label('Calculation Complete').style(
                                'font-size: 1.2rem; font-weight: 600; color: #1e293b;'
                            )
                            ui.label(f'{total} file{"s" if total != 1 else ""} processed').style(
                                'font-size: 0.85rem; color: #94a3b8;'
                            )
                    
                    ui.button(icon='close', on_click=dialog.close).props(
                        'flat round dense'
                    ).style('color: #94a3b8;')
                
                # Stats
                with ui.element('div').style(
                    'display: flex; gap: 8px; padding: 14px 20px; border-bottom: 1px solid #f1f5f9; '
                    'flex-shrink: 0; width: 100%; box-sizing: border-box;'
                ):
                    if success_count > 0:
                        _stat_card(str(success_count), 'Updated', '#f0fdf4', '#bbf7d0', '#166534', '#15803d')
                    if skip_count > 0:
                        _stat_card(str(skip_count), 'Skipped', '#fff7ed', '#fed7aa', '#9a3412', '#c2410c')
                    if error_count > 0:
                        _stat_card(str(error_count), 'Errors', '#fef2f2', '#fecaca', '#991b1b', '#dc2626')
                
                # Tabs
                with ui.element('div').style(
                    'padding: 10px 20px 0; width: 100%; box-sizing: border-box; flex-shrink: 0;'
                ):
                    ui.add_head_html('''<style>
                    .corrosion-tabs .q-tab { min-height: 36px; padding: 0 12px; font-size: 0.75rem; text-transform: none; }
                    .corrosion-tabs .q-tab__icon { font-size: 16px; }
                    .corrosion-tabs .q-tabs__content { border: 1px solid #e2e8f0; border-radius: 8px; }
                    </style>''')
                    with ui.tabs().classes('w-full corrosion-tabs').props('dense no-caps') as tabs:
                        success_tab = ui.tab('Updated', icon='check_circle')
                        skipped_tab = ui.tab('Skipped', icon='warning')
                        errors_tab = ui.tab('Errors', icon='error')
                
                # Tab content
                with ui.element('div').style(
                    'max-height: 320px; overflow-y: auto; min-height: 0; '
                    'padding: 0 20px; width: 100%; box-sizing: border-box;'
                ):
                    with ui.tab_panels(tabs, value=success_tab).classes('w-full'):
                        
                        with ui.tab_panel(success_tab):
                            if results['success']:
                                for item in results['success']:
                                    _success_row(item)
                            else:
                                _empty_state('check_circle_outline', 'No files were updated')
                        
                        with ui.tab_panel(skipped_tab):
                            if results['skipped']:
                                for item in results['skipped']:
                                    _skipped_row(item)
                            else:
                                _empty_state('done_all', 'No files were skipped')
                        
                        with ui.tab_panel(errors_tab):
                            if results['errors']:
                                for item in results['errors']:
                                    _error_row(item)
                            else:
                                _empty_state('check_circle', 'No errors occurred')
                
                # Footer
                with ui.element('div').style(
                    'padding: 12px 20px; border-top: 1px solid #e2e8f0; flex-shrink: 0; '
                    'display: flex; justify-content: flex-end; width: 100%; box-sizing: border-box;'
                ):
                    ui.button('Close', on_click=dialog.close).props('flat dense').style(
                        'color: #64748b; font-weight: 500; font-size: 0.8rem;'
                    )
        
        dialog.open()


# def _success_row(item):
#     with ui.element('div').style(
#         'display: flex; align-items: center; justify-content: space-between; '
#         'padding: 10px 12px; border: 1px solid #e2e8f0; border-radius: 8px; '
#         'margin-bottom: 2px; width: 100%; box-sizing: border-box;'
#     ):
#         with ui.element('div').style(
#             'display: flex; align-items: center; gap: 10px; min-width: 0; flex: 1;'
#         ):
#             ui.icon('check_circle', size='18px').style('color: #22c55e; flex-shrink: 0;')
#             ui.label(item['file']).style(
#                 'font-size: 0.875rem; font-weight: 600; color: #1e293b; '
#                 'overflow: hidden; text-overflow: ellipsis; white-space: nowrap;'
#             )
#         with ui.element('div').style(
#             'display: flex; align-items: center; gap: 16px; flex-shrink: 0; margin-left: 12px;'
#         ):
#             ui.label(f"{item['rate']:.3f} mm/yr").style(
#                 'font-size: 0.825rem; color: #16a34a; font-weight: 600; white-space: nowrap;'
#             )
#             with ui.column().style('align-items: flex-end; gap: 0;'):
#                 ui.label(f"Min: {item['t_min']:.2f}").style(
#                     'font-size: 0.725rem; color: #64748b; white-space: nowrap;'
#                 )
#                 ui.label(f"Nom: {item['nominal']:.2f}").style(
#                     'font-size: 0.725rem; color: #94a3b8; white-space: nowrap;'
#                 )


def _success_row(item):
    floored = item.get('floored', False)
    with ui.element('div').style(
        'display: flex; align-items: center; justify-content: space-between; '
        f'padding: 10px 12px; border: 1px solid {"#fcd34d" if floored else "#e2e8f0"}; border-radius: 8px; '
        f'margin-bottom: 2px; width: 100%; box-sizing: border-box; '
        f'background: {"#fffbeb" if floored else "transparent"};'
    ):
        with ui.element('div').style(
            'display: flex; align-items: center; gap: 10px; min-width: 0; flex: 1;'
        ):
            ui.icon(
                'vertical_align_bottom' if floored else 'check_circle', 
                size='18px'
            ).style(f'color: {"#f59e0b" if floored else "#22c55e"}; flex-shrink: 0;')
            ui.label(item['file']).style(
                'font-size: 0.875rem; font-weight: 600; color: #1e293b; '
                'overflow: hidden; text-overflow: ellipsis; white-space: nowrap;'
            )
        with ui.element('div').style(
            'display: flex; align-items: center; gap: 16px; flex-shrink: 0; margin-left: 12px;'
        ):
            with ui.column().style('align-items: flex-end; gap: 1px;'):
                ui.label(f"{item['rate']:.3f} mm/yr").style(
                    f'font-size: 0.825rem; color: {"#b45309" if floored else "#16a34a"}; '
                    'font-weight: 600; white-space: nowrap;'
                )
                if floored:
                    ui.label(f"calc: {item['calculated_rate']:.3f} · floor: {item['floor_rate']:.3f}").style(
                        'font-size: 0.65rem; color: #92400e; white-space: nowrap;'
                    )
            with ui.column().style('align-items: flex-end; gap: 0;'):
                ui.label(f"Min: {item['t_min']:.2f}").style(
                    'font-size: 0.725rem; color: #64748b; white-space: nowrap;'
                )
                ui.label(f"Nom: {item['nominal']:.2f}").style(
                    'font-size: 0.725rem; color: #94a3b8; white-space: nowrap;'
                )

def _skipped_row(item):
    with ui.element('div').style(
        'padding: 10px 12px; border: 1px solid #e2e8f0; border-radius: 8px; '
        'margin-bottom: 2px; width: 100%; box-sizing: border-box;'
    ):
        with ui.element('div').style('display: flex; align-items: flex-start; gap: 10px;'):
            ui.icon('warning', size='18px').style(
                'color: #f59e0b; flex-shrink: 0; margin-top: 2px;'
            )
            with ui.column().classes('gap-1').style('min-width: 0; flex: 1;'):
                ui.label(item['file']).style(
                    'font-size: 0.875rem; font-weight: 600; color: #1e293b;'
                )
                ui.label(item['reason']).style(
                    'font-size: 0.8rem; color: #92400e; background: #fffbeb; '
                    'padding: 4px 8px; border-radius: 4px; border-left: 3px solid #f59e0b; '
                    'width: 100%; box-sizing: border-box;'
                )


def _error_row(item):
    with ui.element('div').style(
        'padding: 10px 12px; border: 1px solid #e2e8f0; border-radius: 8px; '
        'margin-bottom: 2px; width: 100%; box-sizing: border-box;'
    ):
        with ui.element('div').style('display: flex; align-items: flex-start; gap: 10px;'):
            ui.icon('error', size='18px').style(
                'color: #ef4444; flex-shrink: 0; margin-top: 2px;'
            )
            with ui.column().classes('gap-1').style('min-width: 0; flex: 1;'):
                ui.label(item['file']).style(
                    'font-size: 0.875rem; font-weight: 600; color: #1e293b;'
                )
                ui.label(item['error']).style(
                    'font-size: 0.8rem; color: #991b1b; background: #fef2f2; '
                    'padding: 4px 8px; border-radius: 4px; border-left: 3px solid #ef4444; '
                    'font-family: monospace; width: 100%; box-sizing: border-box;'
                )

def _stat_card(value, label, bg, border, value_color, label_color):
    with ui.element('div').style(
        f'flex: 1; padding: 12px; background: {bg}; border: 1px solid {border}; '
        'border-radius: 8px; display: flex; flex-direction: column; align-items: center; gap: 2px;'
    ):
        ui.label(value).style(
            f'font-size: 1.25rem; font-weight: 800; color: {value_color}; line-height: 1;'
        )
        ui.label(label).style(f'font-size: 0.85rem; color: {label_color}; font-weight: 500;')


def _empty_state(icon_name, text):
    with ui.element('div').style(
        'display: flex; flex-direction: column; align-items: center; '
        'justify-content: center; padding: 40px 0; gap: 8px; width: 100%;'
    ):
        ui.icon(icon_name, size='36px').style('color: #cbd5e1;')
        ui.label(text).style('font-size: 0.8rem; color: #94a3b8;')


# def _stat_card(value: str, label: str, bg: str, border: str, value_color: str, label_color: str):
#     """Render a statistics card."""
#     with ui.element('div').style(
#         f'flex: 1; padding: 14px; background: {bg}; border: 1px solid {border}; '
#         'border-radius: 8px; display: flex; flex-direction: column; align-items: center; gap: 2px;'
#     ):
#         ui.label(value).style(
#             f'font-size: 1.5rem; font-weight: 800; color: {value_color}; line-height: 1;'
#         )
#         ui.label(label).style(f'font-size: 0.7rem; color: {label_color}; font-weight: 500;')


# def _empty_state(icon_name: str, text: str):
#     """Render an empty state placeholder."""
#     with ui.element('div').style(
#         'display: flex; flex-direction: column; align-items: center; '
#         'justify-content: center; height: 180px; gap: 8px;'
#     ):
#         ui.icon(icon_name, size='40px').style('color: #cbd5e1;')
#         ui.label(text).style('font-size: 0.825rem; color: #94a3b8;')


def handle_file_upload(ctx, state, e):
    """Handle file upload - add to batch."""
    try:
        if not state.batch_id:
            state.batch_id = ctx.batch_service.create_batch_session()
        
        content = e.content.read()
        filename = e.name
        
        ctx.batch_service.add_files_to_batch(
            state.batch_id,
            [(filename, content)]
        )
        
        ui.notify(f'Added {filename}', type='positive')
        return True
        
    except Exception as ex:
        ui.notify(f'Error uploading {filename}: {str(ex)}', type='negative')
        return False