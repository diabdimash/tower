

# # app/screens/batch/batch_screen.py
# import asyncio
# from nicegui import ui
# from .state import BatchScreenState
# from .components import (
#     BatchTable, BulkEditPanel, StatsPanel,
#     show_batch_browser, create_new_batch_dialog
# )
# from .utils import run_batch_processing, handle_file_upload
# from app.services.export_service import ExportService
# from datetime import datetime
# import json 

# # class BatchUploadManager:
# #     def __init__(self, ctx, state, components):
# #         self.ctx = ctx
# #         self.state = state
# #         self.components = components
# #         self.pending_files = []
# #         self.process_timer = None
    
# #     def handle_upload(self, e):
# #         """Queue files for processing."""
# #         try:
# #             if e:
# #                 # NiceGUI passes single file with 'content' and 'name' attributes
# #                 self.pending_files.append({
# #                     'name': e.name,
# #                     'content': e.content.read() if hasattr(e.content, 'read') else e.content
# #                 })
                
# #                 # Start/restart processing timer
# #                 self._schedule_processing()
# #         except RuntimeError:
# #             # Client disconnected, but files are queued
# #             pass
# #         except Exception as ex:
# #             print(f"Upload error: {ex}")
    
# #     def _schedule_processing(self):
# #         """Process files after uploads stop."""
# #         if self.process_timer:
# #             self.process_timer.cancel()
        
# #         async def process_batch():
# #             await asyncio.sleep(1.0)  # Wait for more files
            
# #             if self.pending_files and self.state.batch_id:
# #                 # Process all files
# #                 files_to_add = [(f['name'], f['content']) for f in self.pending_files]
                
# #                 try:
# #                     item_ids = self.ctx.batch_service.add_files_to_batch(
# #                         self.state.batch_id, 
# #                         files_to_add
# #                     )
                    
# #                     # Clear queue
# #                     self.pending_files.clear()
                    
# #                     # Try to refresh UI if client still exists
# #                     try:
# #                         self.components['stats'].refresh()
# #                         self.components['table'].refresh()
# #                         self.components['bulk_edit'].refresh()
# #                         ui.notify(f'Added {len(files_to_add)} files', type='positive')
# #                     except:
# #                         pass  # Client gone, but files were processed
                        
# #                 except Exception as e:
# #                     print(f"Batch processing error: {e}")
        
# #         self.process_timer = asyncio.create_task(process_batch())

# class BatchUploadManager:
#     def __init__(self, ctx, state, components):
#         self.ctx = ctx
#         self.state = state
#         self.components = components
#         self.pending_files = []
#         self.process_timer = None
    
#     def handle_upload(self, e):
#         """Queue files for processing."""
#         try:
#             if e:
#                 # NiceGUI passes single file with 'content' and 'name' attributes
#                 self.pending_files.append({
#                     'name': e.name,
#                     'content': e.content.read() if hasattr(e.content, 'read') else e.content
#                 })
                
#                 # Show immediate feedback
#                 ui.notify(f'Uploading {e.name}...', type='info', timeout=1)
                
#                 # Start/restart processing timer
#                 self._schedule_processing()
#         except Exception as ex:
#             print(f"Upload error: {ex}")
#             ui.notify(f'Upload failed: {str(ex)}', type='negative')
    
#     def _schedule_processing(self):
#         """Process files after uploads stop."""
#         if self.process_timer:
#             self.process_timer.cancel()
        
#         async def process_batch():
#             await asyncio.sleep(0.5)  # Reduced wait time
            
#             if self.pending_files and self.state.batch_id:
#                 files_to_add = [(f['name'], f['content']) for f in self.pending_files]
                
#                 try:
#                     # Process files
#                     item_ids = self.ctx.batch_service.add_files_to_batch(
#                         self.state.batch_id, 
#                         files_to_add
#                     )
                    
#                     # Get file count before clearing
#                     file_count = len(self.pending_files)
                    
#                     # Clear queue
#                     self.pending_files.clear()
                    
#                     # Refresh UI components
#                     try:
#                         self.components['stats'].refresh()
#                         self.components['table'].refresh()
#                         self.components['bulk_edit'].refresh()
#                     except:
#                         pass  # Client might be gone
                    
#                     # Show success notification - this should work if UI context is still valid
#                     ui.notify(
#                         f'Successfully added {file_count} file{"s" if file_count > 1 else ""}', 
#                         type='positive',
#                         position='top',
#                         close_button=True
#                     )
                        
#                 except Exception as e:
#                     print(f"Batch processing error: {e}")
#                     # Try to show error notification
#                     try:
#                         ui.notify(f'Failed to add files: {str(e)}', type='negative')
#                     except:
#                         pass
        
#         self.process_timer = asyncio.create_task(process_batch())

# def batch_screen(ctx, batch_id=None):
#     """Main batch processing screen - organized and optimized."""
    
#     # Add styles
#     ui.add_head_html('''
#     <style>
#     .batch-container {
#         max-width: 1400px;
#         margin: 0 auto;
#     }

#     @keyframes fadeIn {
#     from { opacity: 0; transform: translateY(-10px); }
#     to { opacity: 1; transform: translateY(0); }
#     }
#     @keyframes fadeOut {
#         from { opacity: 1; transform: translateY(0); }
#         to { opacity: 0; transform: translateY(-10px); }
#     }
#     .animate-in { animation: fadeIn 0.3s ease-out; }
#     .animate-out { animation: fadeOut 0.3s ease-out; }
#     .fade-in { animation: fadeIn 0.3s ease-out; }
#     .fade-out { animation: fadeOut 0.3s ease-out; }
                        
#     </style>
#     ''')
    
#     # Initialize or update state
#     if not hasattr(batch_screen, 'state'):
#         batch_screen.state = BatchScreenState()
    
#     if batch_id != batch_screen.state.batch_id:
#         batch_screen.state.reset(batch_id)
    
#     # Load batch data
#     batch = None
#     if batch_screen.state.batch_id:
#         batch = ctx.batch_service.get_batch_session(batch_screen.state.batch_id)
    
#     # Create component references
#     components = {}
    
#     # Build UI
#     create_header(ctx, batch)
    
#     # Main content area
#     with ui.column().classes('w-full min-h-screen bg-gray-50'):
#         with ui.element('div').classes('batch-container py-6 px-4'):
            
#             # Check for empty state
#             if not batch_screen.state.batch_id:
#                 show_empty_state(ctx)
#                 return
            
#             # Stats panel
#             stats_container = ui.row().classes('gap-4 mb-6 w-full')
#             components['stats'] = StatsPanel(ctx, batch_screen.state, stats_container)
#             components['stats'].refresh()
            
#             # Main table card
#             with ui.card().classes('w-full mb-6 p-4'):
#                 with ui.row().classes('items-center justify-between mb-4'):
#                     ui.label('Batch Files').classes('text-lg font-semibold text-gray-900')
                    
#                     with ui.row().classes('gap-3 items-center'):
#                         # Select all button
#                         select_all_btn = ui.button('Select All', icon='check_box').props('flat')
#                         clear_selection_btn = ui.button('Clear', icon='check_box_outline_blank').props('flat')
                        
#                         # Refresh button
#                         ui.button(icon='refresh').props('flat round').on(
#                             'click', lambda: refresh_all(components)
#                         ).tooltip('Refresh')
                        
#                         # View toggle
#                         toggle = ui.toggle(
#                             ['inputs', 'results'], 
#                             value=batch_screen.state.view_mode
#                         ).props('dense')
                
#                 # Table container
#                 table_container = ui.element('div')
            
#             # Bulk edit panel
#             bulk_edit_container = ui.element('div').classes('mb-6')
#             components['bulk_edit'] = BulkEditPanel(ctx, batch_screen.state, bulk_edit_container)
            
#             # Initialize table
#             components['table'] = BatchTable(ctx, batch_screen.state, table_container)
#             components['table'].on_data_change = lambda: refresh_all(components)
#             # Setup event handlers
#             setup_event_handlers(ctx, batch_screen.state, components, toggle, select_all_btn, clear_selection_btn)
            
#             # Initial refresh
#             refresh_all(components)
            
#             # Processing controls
#             create_control_panels(ctx, batch_screen.state, components)
            
#             # Smart refresh timer - only when processing
#             setup_smart_refresh(ctx, batch_screen.state, components)

# def create_header(ctx, batch):
#     """Create header section."""
#     with ui.header().classes('bg-white shadow-sm border-b'):
#         with ui.row().classes('w-full items-center justify-between px-6'):
#             with ui.row().classes('items-center gap-3'):
#                 ui.button(icon='arrow_back', on_click=lambda: ui.navigate.to('/')).props('flat round')
#                 ui.icon('batch_prediction').classes('text-2xl text-indigo-600')
#                 ui.label('Batch Processing').classes('text-xl font-bold text-gray-900')
#                 if batch:
#                     ui.label(f'- {batch["name"]}').classes('text-xl text-indigo-600')
            
#             with ui.row().classes('gap-2'):
#                 # ui.button('Browse', icon='folder_open',
#                 #     on_click=lambda: show_batch_browser(
#                 #         ctx, 
#                 #         lambda bid: ui.navigate.to(f'/corrosion/lml/batch/{bid}')
#                 #     )
#                 # ).props('flat')
#                 ui.button('Browse', icon='folder_open',
#                     on_click=lambda: show_batch_browser(
#                         ctx, 
#                         lambda bid: ui.navigate.to(f'/corrosion/lml/batch/{bid}'),
#                         current_batch_id=batch_screen.state.batch_id  # Pass current batch
#                     )
#                 ).props('flat')
                
#                 ui.button('New Batch', icon='add_circle',
#                     on_click=lambda: create_new_batch_dialog(
#                         ctx,
#                         lambda bid: ui.navigate.to(f'/corrosion/lml/batch/{bid}')
#                     )
#                 ).props('unelevated').classes('bg-indigo-600')

# def show_empty_state(ctx):
#     """Show empty state when no batch selected."""
#     with ui.column().classes('items-center justify-center py-24'):
#         ui.icon('batch_prediction').classes('text-6xl text-gray-300 mb-4')
#         ui.label('No Batch Session Active').classes('text-2xl text-gray-600 mb-2')
#         ui.label('Create a new batch or browse existing ones').classes('text-gray-500 mb-6')
        
#         with ui.row().classes('gap-3'):
#             ui.button('Create New Batch', icon='add',
#                 on_click=lambda: create_new_batch_dialog(
#                     ctx,
#                     lambda bid: ui.navigate.to(f'/corrosion/lml/batch/{bid}')
#                 )
#             ).props('unelevated').classes('bg-indigo-600')
            
#             ui.button('Browse Existing', icon='folder_open',
#                 on_click=lambda: show_batch_browser(
#                     ctx,
#                     lambda bid: ui.navigate.to(f'/corrosion/lml/batch/{bid}')
#                 )
#             ).props('outline')

# # def setup_event_handlers(ctx, state, components, toggle):
# #     """Setup all event handlers."""
    
# #     def on_view_change(e):
# #         # Extract value from toggle event
# #         if isinstance(e.args, list) and len(e.args) > 1:
# #             value = e.args[1]['label']
# #         else:
# #             value = e.args
        
# #         state.view_mode = value
# #         components['table'].refresh(on_selection_change=on_selection_change)
    
# #     def on_selection_change(item_id):
# #         # Toggle selection without refreshing table
# #         state.toggle_selection(item_id)
# #         components['bulk_edit'].refresh()
    
# #     toggle.on('update:model-value', on_view_change)
    
# #     # Set initial table handlers
# #     components['table'].refresh(on_selection_change=on_selection_change)
# def setup_event_handlers(ctx, state, components, toggle, select_all_btn, clear_selection_btn):
#     """Setup all event handlers with proper initialization."""
    
#     def on_view_change(e):
#         # Extract value from toggle event
#         if isinstance(e.args, list) and len(e.args) > 1:
#             value = e.args[1]['label']
#         else:
#             value = e.args
        
#         state.view_mode = value
#         components['table'].refresh(on_selection_change=on_selection_change)
    
#     def on_selection_change(item_id):
#         # Toggle selection
#         state.toggle_selection(item_id)
#         # Always refresh bulk edit panel
#         components['bulk_edit'].refresh()
    
#     # Select all/clear functions now have access to on_selection_change
#     def select_all():
#         batch = ctx.batch_service.get_batch_session(state.batch_id)
#         if batch:
#             items = batch.get('items', [])
#             state.selected_items = {item['id'] for item in items}
#             components['table'].refresh(on_selection_change=on_selection_change)
#             components['bulk_edit'].refresh()

#     def clear_selection():
#         state.selected_items.clear()
#         components['table'].refresh(on_selection_change=on_selection_change)
#         components['bulk_edit'].refresh()
    
#     # Bind button handlers
#     select_all_btn.on('click', select_all)
#     clear_selection_btn.on('click', clear_selection)
    
#     # Store refresh callback in state for bulk edit to use
#     state.refresh_callback = lambda: refresh_all(components)
    
#     # Bind toggle handler
#     toggle.on('update:model-value', on_view_change)
    
#     # Initial table setup with selection handler
#     components['table'].refresh(on_selection_change=on_selection_change)
    
#     # Initial bulk edit refresh to ensure it's ready
#     components['bulk_edit'].refresh()

# def create_control_panels(ctx, state, components):
#     """Create upload and processing control panels."""
    
#     # Track uploads to refresh only after all complete
#     # upload_counter = {'count': 0, 'timer': None}
    
#     # def handle_upload_with_refresh(e):
#     #     """Handle upload and refresh after batch completes."""
#     #     upload_counter['count'] += 1
        
#     #     # Upload the file
#     #     success = handle_file_upload(ctx, state, e)
        
#     #     # Cancel previous timer if exists
#     #     if upload_counter['timer']:
#     #         upload_counter['timer'].cancel()
        
#     #     # Set new timer to refresh after uploads stop coming
#     #     async def delayed_refresh():
#     #         await asyncio.sleep(1.0)  # Wait 1 second after last upload
#     #         upload_counter['count'] = 0
#     #         refresh_all(components)
        
#     #     upload_counter['timer'] = asyncio.create_task(delayed_refresh())
#     upload_manager = BatchUploadManager(ctx, state, components)
    
#     with ui.row().classes('gap-4 w-full'):
#         # Export section
#         with ui.card().classes('flex-1 p-4'):
#             ui.label('Export Results').classes('font-semibold mb-3')
            
#             def export_to_excel():
#                 if not state.batch_id:
#                     ui.notify('No batch session', type='warning')
#                     return
                
#                 try:
#                     # DEBUG: Check what's actually in the results
#                     batch = ctx.batch_service.get_batch_session(state.batch_id)
#                     print("\n=== DEBUG BATCH EXPORT ===")
#                     print(f"Batch has {len(batch.get('items', []))} items")
                    
#                     # Check first complete item
#                     for item in batch.get('items', []):
#                         if item.get('status') == 'complete':
#                             print(f"\nItem: {item['filename']}")
#                             print(f"Status: {item['status']}")
                            
#                             # Check results_summary
#                             if item.get('results_summary'):
#                                 print(f"Results summary type: {type(item['results_summary'])}")
#                                 if isinstance(item['results_summary'], str):
#                                     # It might be JSON string
#                                     try:
#                                         summary = json.loads(item['results_summary'])
#                                         print(f"Parsed JSON keys: {summary.keys()}")
#                                         print(f"Sample values: {json.dumps(summary, indent=2)[:500]}")
#                                     except:
#                                         print(f"Results summary string: {item['results_summary'][:200]}")
#                                 elif isinstance(item['results_summary'], dict):
#                                     print(f"Results summary keys: {item['results_summary'].keys()}")
#                                     print(f"Results summary: {json.dumps(item['results_summary'], indent=2)}")
#                             else:
#                                 print("No results_summary found!")
#                             break
#                     print("=== END DEBUG ===\n")
                    
#                     # Now do the actual export
#                     from app.services.export_service import ExportService
#                     export_service = ExportService(ctx.batch_service)
                    
#                     from datetime import datetime
#                     from pathlib import Path
                    
#                     downloads = Path.home() / 'Downloads'
#                     output_path = export_service.export_batch_to_excel(
#                         state.batch_id,
#                         downloads / f"batch_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
#                     )
                    
#                     ui.notify(f'Exported to {output_path.name}', type='positive')
                    
#                     # Open file location (Windows)
#                     import os
#                     os.startfile(output_path.parent)
                    
#                 except Exception as e:
#                     print(f"Export error: {e}")
#                     import traceback
#                     traceback.print_exc()
#                     ui.notify(f'Export failed: {str(e)}', type='negative')
            
#             ui.button('Export to Excel', icon='download',
#                 on_click=export_to_excel
#             ).props('unelevated').classes('w-full bg-green-600')
            
#             # Export options
#             with ui.column().classes('gap-2 mt-3'):
#                 export_complete_only = ui.checkbox('Complete files only', value=True)
#                 include_details = ui.checkbox('Include detailed results', value=False)

#         # Upload section
#         with ui.card().classes('flex-1 p-4'):
#             ui.label('Add Files').classes('font-semibold mb-3')
            
#             # ui.upload(
#             #     on_upload=handle_upload_with_refresh,
#             #     multiple=True,
#             #     auto_upload=True
#             # ).props('accept=".xlsx,.xls,.csv"').classes('w-full')
#             ui.upload(
#                 on_upload=upload_manager.handle_upload,  # Use manager's handler
#                 multiple=True,
#                 auto_upload=True
#             ).props('accept=".xlsx,.xls,.csv"').classes('w-full')

#         # Processing section
#         with ui.card().classes('flex-1 p-4'):
#             ui.label('Processing Settings').classes('font-semibold mb-3')
            
#             workers_slider = ui.slider(
#                 min=1, max=8, value=8, step=1
#             ).props('label-always')
#             ui.label('Parallel Workers').classes('text-sm text-gray-600 mb-3')
            
#             # async def run_processing():
#             #     if not state.batch_id:
#             #         ui.notify('No batch session', type='warning')
#             #         return
                
#             #     results = await run_batch_processing(
#             #         ctx, state, workers_slider.value
#             #     )
#             #     refresh_all(components)
            
#             # ui.button('Run All Pending', icon='play_arrow',
#             #     on_click=run_processing
#             # ).props('unelevated').classes('w-full bg-green-600')

#             async def run_all_pending():
#                 if not state.batch_id:
#                     ui.notify('No batch session', type='warning')
#                     return
                
#                 results = await run_batch_processing(
#                     ctx, state, workers_slider.value
#                 )
#                 refresh_all(components)
            
#             async def run_selected():
#                 if not state.selected_items:
#                     ui.notify('No files selected', type='warning')
#                     return
                
#                 # Mark selected items as pending
#                 for item_id in state.selected_items:
#                     ctx.batch_service.update_item_status(state.batch_id, item_id, 'pending')
                
#                 # Run processing
#                 results = await run_batch_processing(
#                     ctx, state, workers_slider.value
#                 )
                
#                 # Clear selection after processing
#                 state.selected_items.clear()
#                 refresh_all(components)
            
#             with ui.row().classes('gap-2 w-full'):
#                 ui.button('Run All Pending', icon='play_arrow',
#                     on_click=run_all_pending
#                 ).props('unelevated').classes('w-full bg-green-600')
                
#                 ui.button('Run Selected', icon='play_circle_outline',
#                     on_click=run_selected
#                 ).props('unelevated').classes('w-full bg-blue-600')


# def refresh_all(components):
#     """Refresh all components safely."""
#     try:
#         components['stats'].refresh()
#         components['table'].refresh()
#         components['bulk_edit'].refresh()
#     except RuntimeError:
#         pass  # Ignore client deleted errors

# def setup_smart_refresh(ctx, state, components):
#     """Only refresh during active processing."""
    
#     def check_and_refresh():
#         try:
#             batch = ctx.batch_service.get_batch_session(state.batch_id)
#             if batch:
#                 items = batch.get('items', [])
#                 # Only refresh if actively processing
#                 if any(i['status'] == 'processing' for i in items):
#                     refresh_all(components)
#         except RuntimeError:
#             pass  # Ignore client errors
    
#     # Check every 3 seconds only for processing status
#     ui.timer(3.0, check_and_refresh)





























































































# # app/screens/batch/batch_screen.py
# import asyncio
# from nicegui import ui, context
# from .state import BatchScreenState
# from .components import (
#     BatchTable, BulkEditPanel, StatsPanel,
#     show_batch_browser, create_new_batch_dialog
# )
# from .utils import run_batch_processing, handle_file_upload
# from app.services.export_service import ExportService
# from datetime import datetime
# import json 
# import traceback
# import numpy as np

# class BatchUploadManager:
#     """Simplified upload manager that processes files immediately."""
    
#     def __init__(self, ctx, state, components):
#         self.ctx = ctx
#         self.state = state
#         self.components = components
#         # self.upload_queue = asyncio.Queue()
#         # self.processing = False
#         # # Start background processor
#         # asyncio.create_task(self._process_uploads())
#         self.active_uploads = set()  # Track in-progress uploads
#         self.failed_uploads = []     # Track failures for retry
#         self.db_semaphore = asyncio.Semaphore(5)
#         self.locked_batch_id = None
#         self.upload_lock = asyncio.Lock()

#     async def _process_uploads(self):
#         """Background task to process uploads sequentially."""
#         while True:
#             try:
#                 # Wait for next upload
#                 file_data = await self.upload_queue.get()
                
#                 if file_data and self.state.batch_id:
#                     await self._add_single_file(file_data)
                    
#             except Exception as e:
#                 print(f"Upload processor error: {e}")
#                 traceback.print_exc()
    
#     async def _add_single_file(self, file_data):
#         """Add a single file to the batch."""
#         try:
#             filename = file_data['name']
#             content = file_data['content']
            
#             # Log what we're adding
#             print(f"Adding file: {filename}, content size: {len(content) if content else 0} bytes")
            
#             # Add single file - NOT as a list
#             try:
#                 # Try adding as a single file first
#                 item_id = self.ctx.batch_service.add_file_to_batch(
#                     self.state.batch_id, 
#                     filename,
#                     content
#                 )
#                 print(f"Successfully added {filename} with ID: {item_id}")
#             except AttributeError:
#                 # Fallback to list method if single method doesn't exist
#                 item_ids = self.ctx.batch_service.add_files_to_batch(
#                     self.state.batch_id, 
#                     [(filename, content)]  # Single item list
#                 )
#                 print(f"Successfully added {filename} with IDs: {item_ids}")
            
#             # Refresh UI - wrapped in try/except for disconnected clients
#             try:
#                 await asyncio.sleep(0.1)  # Small delay for UI update
#                 self.components['stats'].refresh()
#                 self.components['table'].refresh()
#                 self.components['bulk_edit'].refresh()
#                 ui.notify(f'Added {filename}', type='positive', timeout=2)
#             except RuntimeError:
#                 pass  # Client disconnected
                
#         except Exception as e:
#             error_msg = f"Failed to add {file_data.get('name', 'file')}: {str(e)}"
#             print(error_msg)
#             traceback.print_exc()
            
#             # Try to show error in UI
#             try:
#                 ui.notify(error_msg, type='negative', timeout=5)
#             except:
#                 pass
    
#     # def handle_upload(self, e):
#     #     """Queue file for processing."""
#     #     try:
#     #         if not e:
#     #             return
                
#     #         if not self.state.batch_id:
#     #             ui.notify('No batch session active', type='warning')
#     #             return
            
#     #         # Read content immediately
#     #         if hasattr(e.content, 'read'):
#     #             content = e.content.read()
#     #         else:
#     #             content = e.content
            
#     #         # Validate content
#     #         if not content:
#     #             ui.notify(f'Empty file: {e.name}', type='warning')
#     #             return
            
#     #         # Queue for processing
#     #         file_data = {
#     #             'name': e.name,
#     #             'content': content
#     #         }
            
#     #         # Add to queue (non-blocking)
#     #         asyncio.create_task(self.upload_queue.put(file_data))
            
#     #         # Immediate feedback
#     #         ui.notify(f'Processing {e.name}...', type='info', timeout=1)
            
#     #     except Exception as ex:
#     #         error_msg = f"Upload error for {e.name if e else 'file'}: {str(ex)}"
#     #         print(error_msg)
#     #         traceback.print_exc()
#     #         ui.notify(error_msg, type='negative')

#     def handle_upload(self, e):
#         """Handle upload immediately - with batch ID validation."""
#         try:
#             if not e:
#                 return
            
#             # ✅ CRITICAL: Lock batch ID on first upload
#             if self.locked_batch_id is None:
#                 self.locked_batch_id = self.state.batch_id
#                 print(f"🔒 LOCKED batch ID: {self.locked_batch_id}")
            
#             # ✅ Validate we're still on the same batch
#             if self.state.batch_id != self.locked_batch_id:
#                 print(f"! WARNING: Batch ID changed from {self.locked_batch_id} to {self.state.batch_id}")
#                 ui.notify(
#                     f'Batch changed during upload! Files may go to wrong batch.',
#                     type='warning',
#                     timeout=5000
#                 )
#                 # Use the locked batch ID
#                 target_batch_id = self.locked_batch_id
#             else:
#                 target_batch_id = self.locked_batch_id
            
#             # Read content immediately
#             try:
#                 content = e.content.read() if hasattr(e.content, 'read') else e.content
#             except Exception as read_error:
#                 print(f"Failed to read file {e.name}: {read_error}")
#                 return
            
#             filename = e.name
            
#             if not content:
#                 print(f"Empty file skipped: {filename}")
#                 return
            
#             upload_id = f"{filename}_{id(content)}"
#             if upload_id in self.active_uploads:
#                 return
            
#             self.active_uploads.add(upload_id)
            
#             # ✅ Pass the LOCKED batch ID to background task
#             asyncio.create_task(
#                 self._process_file_background(filename, content, upload_id, target_batch_id)
#             )
            
#             print(f"OK Queued for processing: {filename} -> batch {target_batch_id}")
            
#         except Exception as ex:
#             print(f"Upload handler error for {e.name if e else 'unknown'}: {ex}")
#             traceback.print_exc()
    
#     def handle_upload_from_staged(self, file_data: dict):
#         """Handle upload from staged file data (no NiceGUI event object)."""
#         try:
#             # Lock batch on first upload
#             if self.locked_batch_id is None:
#                 self.locked_batch_id = self.state.batch_id
#                 print(f"🔒 LOCKED batch ID: {self.locked_batch_id}")
            
#             filename = file_data['name']
#             content = file_data['content']
            
#             if not content:
#                 print(f"Empty file skipped: {filename}")
#                 return
            
#             upload_id = f"{filename}_{id(content)}"
#             if upload_id in self.active_uploads:
#                 return
            
#             self.active_uploads.add(upload_id)
            
#             # Process in background
#             asyncio.create_task(
#                 self._process_file_background(filename, content, upload_id, self.locked_batch_id)
#             )
            
#             print(f"OK Queued for processing: {filename} -> batch {self.locked_batch_id}")
            
#         except Exception as ex:
#             print(f"Upload handler error for {file_data.get('name', 'unknown')}: {ex}")
#             traceback.print_exc()

#     async def _process_file_background(self, filename: str, content: bytes, upload_id: str, batch_id: str):
#         """
#         Process file with EXPLICIT batch_id parameter.
#         This prevents using wrong batch if state changes.
#         """
#         max_retries = 3
#         retry_delay = 1.0
        
#         # ✅ Validate batch still exists
#         batch = self.ctx.batch_service.get_batch_session(batch_id)
#         if not batch:
#             print(f"❌ ERROR: Batch {batch_id} not found! Cannot add {filename}")
#             ui.notify(f'Batch {batch_id} not found - cannot add {filename}', type='negative')
#             self.active_uploads.discard(upload_id)
#             return
        
#         print(f"Processing {filename} for batch {batch_id} (name: {batch.get('name', 'unknown')})")
        
#         for attempt in range(max_retries):
#             try:
#                 print(f"Processing {filename} (attempt {attempt + 1}/{max_retries}) -> batch {batch_id}")
                
#                 async with self.db_semaphore:
#                     # ✅ Use explicit batch_id, not self.state.batch_id
#                     item_ids = await asyncio.to_thread(
#                         self._add_file_sync,
#                         batch_id,  # ✅ Pass locked batch_id
#                         filename,
#                         content
#                     )
                
#                 if item_ids and len(item_ids) > 0:
#                     print(f"OK Successfully added {filename} with ID: {item_ids[0]} to batch {batch_id}")
                    
#                     # Only refresh if still on same batch
#                     try:
#                         if self.state.batch_id == batch_id:
#                             self.components['stats'].refresh()
#                             self.components['table'].refresh()
#                             self.components['bulk_edit'].refresh()
#                             ui.notify(f'OK {filename}', type='positive', timeout=1)
#                         else:
#                             print(f"! Skipping UI refresh - user switched batches")
#                     except RuntimeError:
#                         print(f"Note: UI refresh failed for {filename} but file was added")
                    
#                     self.active_uploads.discard(upload_id)
                    
#                     # ✅ Unlock when all uploads complete
#                     if len(self.active_uploads) == 0:
#                         print(f"🔓 UNLOCKED batch ID (all uploads complete)")
#                         self.locked_batch_id = None
                    
#                     return
#                 else:
#                     raise Exception("add_files_to_batch returned empty list")
                
#             except Exception as e:
#                 error_msg = str(e)
#                 print(f"Attempt {attempt + 1} failed for {filename}: {error_msg}")
                
#                 if attempt < max_retries - 1:
#                     if "FOREIGN KEY" in error_msg:
#                         await asyncio.sleep(3.0)
#                     else:
#                         await asyncio.sleep(retry_delay * (2 ** attempt))
#                 else:
#                     print(f"❌ FAILED after {max_retries} attempts: {filename}")
#                     self.failed_uploads.append({
#                         'filename': filename,
#                         'error': error_msg,
#                         'content': content,
#                         'batch_id': batch_id  # ✅ Store which batch this should go to
#                     })
                    
#                     try:
#                         ui.notify(f'Failed: {filename}', type='negative', timeout=5)
#                     except:
#                         pass
        
#         self.active_uploads.discard(upload_id)
        
#         # ✅ Unlock when all uploads complete
#         if len(self.active_uploads) == 0:
#             print(f"🔓 UNLOCKED batch ID (all uploads complete)")
#             self.locked_batch_id = None
    
#     def _add_file_sync(self, batch_id: str, filename: str, content: bytes) -> list:
#         """
#         Synchronous file addition with EXPLICIT batch_id.
#         """
#         try:
#             # ✅ Double-check batch exists before adding
#             batch = self.ctx.batch_service.get_batch_session(batch_id)
#             if not batch:
#                 raise ValueError(f"Batch {batch_id} does not exist!")
            
#             result = self.ctx.batch_service.add_files_to_batch(
#                 batch_id,  # ✅ Use explicit parameter
#                 [(filename, content)]
#             )
            
#             return result if result else []
                
#         except Exception as e:
#             print(f"_add_file_sync error for {filename} -> batch {batch_id}: {e}")
#             traceback.print_exc()
#             raise
    
#     def get_status(self):
#         """Get current upload status."""
#         return {
#             'active': len(self.active_uploads),
#             'failed': len(self.failed_uploads),
#             'locked_batch_id': self.locked_batch_id  # ✅ Expose locked batch
#         }
    
#     async def retry_failed(self, client):
#         """Retry all failed uploads to their original batch."""
#         if not self.failed_uploads:
#             try:
#                 with client:
#                     ui.notify('No failed uploads to retry', type='info')
#             except:
#                 pass
#             return
        
#         failed_copy = self.failed_uploads.copy()
#         self.failed_uploads.clear()
        
#         try:
#             with client:
#                 ui.notify(f'Retrying {len(failed_copy)} failed uploads...', type='info')
#         except:
#             pass
        
#         for item in failed_copy:
#             upload_id = f"{item['filename']}_retry"
#             self.active_uploads.add(upload_id)
            
#             # ✅ Use the original batch_id from failed upload
#             original_batch_id = item.get('batch_id', self.state.batch_id)
            
#             asyncio.create_task(
#                 self._process_file_background(
#                     item['filename'],
#                     item['content'],
#                     upload_id,
#                     original_batch_id  # ✅ Retry to correct batch
#                 )
#             )

# def batch_screen(ctx, batch_id=None):
#     """Main batch processing screen - organized and optimized."""
    
#     # Add styles
#     ui.add_head_html('''
#     <style>
#     .batch-container {
#         # max-width: 1600px;
#         min-width: 1330px;
#         margin: 0 auto;
#     }

#     @keyframes fadeIn {
#     from { opacity: 0; transform: translateY(-10px); }
#     to { opacity: 1; transform: translateY(0); }
#     }
#     @keyframes fadeOut {
#         from { opacity: 1; transform: translateY(0); }
#         to { opacity: 0; transform: translateY(-10px); }
#     }
#     .animate-in { animation: fadeIn 0.3s ease-out; }
#     .animate-out { animation: fadeOut 0.3s ease-out; }
#     .fade-in { animation: fadeIn 0.3s ease-out; }
#     .fade-out { animation: fadeOut 0.3s ease-out; }
                        
#     </style>
#     ''')
    
#     ui.add_head_html("""
#         <script src="https://unpkg.com/gsap@3.12.5/dist/gsap.min.js"></script>
#         <script src="https://unpkg.com/gsap@3.12.5/dist/Draggable.min.js"></script>
#     """)

#     ui.add_body_html("""
#         <script>
#             function initDraggableClass() {
#                 Draggable.create(".draggable", {
#                     type: "x,y",
#                     dragClickables: false,
#                     allowEventDefault: true,
#                     bounds: "body"
#                 });
#             };
#             window.addEventListener("DOMContentLoaded", (event) => {
#                 gsap.registerPlugin(Draggable);
#                 initDraggableClass();
#             });
#         </script>
#     """)

#     # Initialize or update state
#     if not hasattr(batch_screen, 'state'):
#         batch_screen.state = BatchScreenState()
    
#     if batch_id != batch_screen.state.batch_id:
#         batch_screen.state.reset(batch_id)
    
#     # Load batch data
#     batch = None
#     if batch_screen.state.batch_id:
#         batch = ctx.batch_service.get_batch_session(batch_screen.state.batch_id)
    
#     # Create component references
#     components = {}
    
#     def auto_calculate_corrosion_rates():
#         """Auto-calculate corrosion rates for selected files."""
#         if not batch_screen.state.selected_items:  # <- Fixed: batch_screen.state
#             ui.notify('Please select files first', type='warning')
#             return
        
#         batch = ctx.batch_service.get_batch_session(batch_screen.state.batch_id)  # <- Fixed
#         if not batch:
#             return
        
#         results = {
#             'success': [],
#             'skipped': [],
#             'errors': []
#         }
        
#         for item_id in batch_screen.state.selected_items:  # <- Fixed
#             item = next((i for i in batch.get('items', []) if i['id'] == item_id), None)
#             if not item:
#                 continue
            
#             filename = item['filename']
            
#             try:
#                 # Get preset data
#                 preset_name = item.get('preset_name', 'default')
#                 preset = ctx.batch_service.get_preset(batch_screen.state.batch_id, preset_name) or {}  # <- Fixed
                
#                 # Validation 1: Check years_service
#                 years_service = preset.get('years_service', 0)
#                 if not years_service or years_service <= 0:
#                     results['skipped'].append({
#                         'file': filename,
#                         'reason': 'Years in service is 0 or not set'
#                     })
#                     continue
                
#                 # Get nominal wall in mm
#                 nominal_wall_in = preset.get('nominal_wall_in', 0)
#                 if not nominal_wall_in or nominal_wall_in <= 0:
#                     results['skipped'].append({
#                         'file': filename,
#                         'reason': 'Nominal wall thickness not set'
#                     })
#                     continue
                
#                 nominal_wall_mm = nominal_wall_in * 25.4  # Convert to mm
                
#                 # Load grid data
#                 dataset_id = item.get('dataset_id')
#                 if not dataset_id:
#                     results['skipped'].append({
#                         'file': filename,
#                         'reason': 'No grid data found'
#                     })
#                     continue
                
#                 dataset = ctx.datasets.get(dataset_id)
#                 if not dataset or dataset.df is None:
#                     results['skipped'].append({
#                         'file': filename,
#                         'reason': 'Could not load grid data'
#                     })
#                     continue
                
#                 print(f"\nAuto-corrosion for {filename}:")
#                 print(f"  Dataset shape: {dataset.df.shape}")
#                 print(f"  Is compressed: {item.get('is_compressed', False)}")

#                 # ✅ Check what's actually IN the dataframe
#                 print(f"  First 5 rows, first 5 data columns:")
#                 print(dataset.df.iloc[:5, 1:6])  # Show actual data
#                 print(f"  Data column names: {dataset.df.columns[1:6].tolist()}")

#                 # Get grid values (skip first column which is typically labels)
#                 grid = dataset.df.iloc[:, 1:].values.tolist()
                
#                 # Apply minimum_real_value_mm filter if specified
#                 min_filter = preset.get('minimum_real_value_mm', 0)
                

                
#                 # Flatten grid and filter
#                 all_values = []
#                 sentinel_count  = 0
#                 below_min_count = 0
#                 total_valid_numeric = 0

#                 # for row in grid:
#                 #     for val in row:
#                 #         if val is not None:
#                 #             try:
#                 #                 float_val = float(val)
#                 #                 # Apply filter if specified
#                 #                 if float_val > max_realistic_thickness:
#                 #                     invalid_count += 1
#                 #                     continue

#                 #                 if min_filter > 0:
#                 #                     if float_val >= min_filter:
#                 #                         all_values.append(float_val)
#                 #                 else:
#                 #                     all_values.append(float_val)
#                 #             except (ValueError, TypeError):
#                 #                 continue
                
#                 # print(f"  Filtered out {invalid_count} sentinel values (>{max_realistic_thickness}mm)")
#                 # print(f"  Valid values after filter: {len(all_values)}")
                
#                 MIN_REALISTIC_THICKNESS = 0.1  # mm - anything below this is noise/missing data
#                 MAX_REALISTIC_THICKNESS = 100.0  # mm - anything above this is sentinel/error

#                 for row in grid:
#                     for val in row:
#                         # Skip None/NaN
#                         if val is None or (isinstance(val, float) and np.isnan(val)):
#                             continue
                        
#                         try:
#                             float_val = float(val)
#                             total_valid_numeric += 1
                            
#                             # ✅ Filter: Must be in realistic range (0.1mm to 100mm)
#                             if float_val < MIN_REALISTIC_THICKNESS or float_val > MAX_REALISTIC_THICKNESS:
#                                 sentinel_count += 1
#                                 continue
                            
#                             # Apply minimum filter if set
#                             if min_filter is not None and min_filter > 0:
#                                 if float_val < min_filter:
#                                     below_min_count += 1
#                                     continue
                            
#                             # Value passed all filters
#                             all_values.append(float_val)
                            
#                         except (ValueError, TypeError):
#                             continue
                
#                 print(f"  Total numeric values: {total_valid_numeric}")
#                 print(f"  Filtered out {sentinel_count} sentinel/invalid values (>100mm or <0)")
#                 print(f"  Filtered out {below_min_count} values below minimum filter")
#                 print(f"  Valid values remaining: {len(all_values)}")
                
#                 if all_values:
#                     print(f"  Value range: {min(all_values):.3f} - {max(all_values):.3f} mm")
                
                

#                 # Validation 2: Check if we have values
#                 if not all_values:
#                     results['skipped'].append({
#                         'file': filename,
#                         'reason': f'No valid grid values (checked {total_valid_numeric} cells, filtered {sentinel_count} sentinel + {below_min_count} below minimum)'
#                     })
#                     continue
                
#                 # Get minimum measured thickness
#                 t_min_measured = min(all_values)
                
#                 # Calculate corrosion rate
#                 calculated_rate = (nominal_wall_mm - t_min_measured) / years_service
                
#                 # Validation 3: Check for negative rate
#                 if calculated_rate < 0:
#                     results['skipped'].append({
#                         'file': filename,
#                         'reason': f'Negative corrosion rate (min thickness {t_min_measured:.3f} > nominal {nominal_wall_mm:.3f})'
#                     })
#                     continue
                
#                 # Update preset with calculated rate
#                 preset['corrosion_rate_lml_mm_per_yr'] = round(calculated_rate, 3)
                
#                 # Mark as modified if it was from a preset
#                 if preset.get('config_base_model'):
#                     preset['config_is_modified'] = True
#                     base_display = preset.get('config_display', 'Custom').replace(' [Modified]', '')
#                     preset['config_display'] = f"{base_display} [Modified]"
                
#                 # Save preset
#                 ctx.batch_service.save_preset(batch_screen.state.batch_id, preset_name, preset)  # <- Fixed
                
#                 # Mark as pending if was complete
#                 if item['status'] in ['complete', 'error']:
#                     ctx.batch_service.update_item_status(batch_screen.state.batch_id, item_id, 'pending')
                
#                 results['success'].append({
#                     'file': filename,
#                     'rate': calculated_rate,
#                     't_min': t_min_measured,
#                     'nominal': nominal_wall_mm
#                 })
                
#             except Exception as e:
#                 results['errors'].append({
#                     'file': filename,
#                     'error': str(e)
#                 })
        
#         # Show summary
#         show_calculation_summary(results, context.client)
        
#         # Refresh table
#         components['table'].refresh()

    
#     # def compress_selected_grids(ctx, components):
#     #     """Compress grids for all selected files."""
#     #     state = batch_screen.state
        
#     #     if not state.selected_items:
#     #         ui.notify('No files selected', type='warning')
#     #         return
        
#     #     batch = ctx.batch_service.get_batch_session(state.batch_id)
#     #     if not batch:
#     #         return
        
#     #     results = {
#     #         'success': [],
#     #         'skipped_not_csv': [],
#     #         'skipped_compressed': [],
#     #         'errors': []
#     #     }
        
#     #     for item_id in state.selected_items:
#     #         item = next((i for i in batch['items'] if i['id'] == item_id), None)
#     #         if not item:
#     #             continue
            
#     #         filename = item['filename']
            
#     #         try:
#     #             # Check if CSV
#     #             if not filename.lower().endswith('.csv'):
#     #                 results['skipped_not_csv'].append({
#     #                     'file': filename,
#     #                     'reason': 'Not a CSV file'
#     #                 })
#     #                 continue
                
#     #             # Check if already compressed
#     #             if ctx.batch_service.is_item_compressed(state.batch_id, item_id):
#     #                 results['skipped_compressed'].append({
#     #                     'file': filename,
#     #                     'reason': 'Already compressed'
#     #                 })
#     #                 continue
                
#     #             dataset_id = item['dataset_id']
                
#     #             # Get original size
#     #             dataset = ctx.datasets.get(dataset_id)
#     #             original_size = f"{dataset.df.shape[0]}×{dataset.df.shape[1]}"
                
#     #             # Compress the dataset
#     #             new_hash, pipe_type = ctx.datasets.compress_dataset(dataset_id)
                
#     #             # Get compressed size
#     #             dataset = ctx.datasets.get(dataset_id)
#     #             compressed_size = f"{dataset.df.shape[0]}×{dataset.df.shape[1]}"
                
#     #             # Mark as compressed in batch
#     #             ctx.batch_service.mark_item_compressed(
#     #                 state.batch_id, 
#     #                 item_id,
#     #                 original_size,
#     #                 compressed_size
#     #             )
                
#     #             # Mark as pending if was complete (needs recalculation)
#     #             if item['status'] in ['complete', 'error']:
#     #                 ctx.batch_service.update_item_status(state.batch_id, item_id, 'pending')
                
#     #             results['success'].append({
#     #                 'file': filename,
#     #                 'pipe_type': pipe_type,
#     #                 'original': original_size,
#     #                 'compressed': compressed_size
#     #             })
                
#     #         except Exception as e:
#     #             results['errors'].append({
#     #                 'file': filename,
#     #                 'error': str(e)
#     #             })
#     #             traceback.print_exc()
        
#     #     # Show summary
#     #     show_compression_summary(results)
        
#     #     # Refresh display
#     #     refresh_all(components)

#     async def compress_selected_grids(ctx, components, client):  # ✅ Add client parameter
#         """Compress grids for all selected files - with operation lock."""
#         state = batch_screen.state
        
#         if not state.selected_items:
#             ui.notify('No files selected', type='warning')
#             return
        
#         # Check if already running
#         if hasattr(state, 'compression_running') and state.compression_running:
#             ui.notify('Compression already in progress', type='warning')
#             return
        
#         batch = ctx.batch_service.get_batch_session(state.batch_id)
#         if not batch:
#             return
        
#         results = {
#             'success': [],
#             'skipped_not_csv': [],
#             'skipped_compressed': [],
#             'errors': []
#         }
        
#         # Set lock flag
#         state.compression_running = True
        
#         # ✅ Use the captured client context
#         with client:
#             with ui.dialog().props('persistent') as progress_dialog, ui.card():
#                 ui.label('Compressing Grids...').classes('text-lg font-semibold mb-4')
#                 progress_label = ui.label('Preparing...')

#                 with ui.linear_progress(value=0, show_value=False, size='2em').props('instant-feedback') as progress_bar:
#                     percentage_label = ui.label('0%').classes('text-lg text-white font-bold absolute-center')
                
#                 with ui.row().classes('items-center gap-2 mt-2'):
#                     ui.icon('lock', size='sm').classes('text-orange-600')
#                     ui.label('Operation in progress - please wait').classes('text-sm text-gray-600')
                
#                 count_label = ui.label('0 / 0').classes('text-sm text-gray-500 mt-2')
        
#         progress_dialog.open()
        
#         try:
#             total = len(state.selected_items)
#             processed = 0
            
#             for item_id in state.selected_items:
#                 item = next((i for i in batch['items'] if i['id'] == item_id), None)
#                 if not item:
#                     continue
                
#                 filename = item['filename']
#                 processed += 1
                
#                 # Update progress
#                 progress_value = processed / total
#                 progress_bar.set_value(progress_value)
#                 percentage_label.set_text(f'{progress_value * 100:.0f}%')  # Shows "33%" inside the bar
#                 count_label.set_text(f'{processed} / {total}')

#                 progress_label.set_text(f'Processing: {filename}')
#                 # progress_bar.set_value((processed / total) * 100) 
#                 # count_label.set_text(f'{processed} / {total}')
#                 # count_label.set_text(f'{processed} / {total}')
#                 # progress_bar.set_value(processed / total)
#                 await asyncio.sleep(0.1)
                
#                 try:
#                     if not filename.lower().endswith('.csv'):
#                         results['skipped_not_csv'].append({
#                             'file': filename,
#                             'reason': 'Not a CSV file'
#                         })
#                         continue
                    
#                     if ctx.batch_service.is_item_compressed(state.batch_id, item_id):
#                         results['skipped_compressed'].append({
#                             'file': filename,
#                             'reason': 'Already compressed'
#                         })
#                         continue
                    
#                     dataset_id = item['dataset_id']
#                     dataset = ctx.datasets.get(dataset_id)
#                     original_size = f"{dataset.df.shape[0]}×{dataset.df.shape[1]}"
                    
#                     # Run compression in background thread
#                     new_hash, pipe_type = await asyncio.to_thread(
#                         ctx.datasets.compress_dataset,
#                         dataset_id
#                     )
                    
#                     dataset = ctx.datasets.get(dataset_id)
#                     compressed_size = f"{dataset.df.shape[0]}×{dataset.df.shape[1]}"
                    
#                     ctx.batch_service.mark_item_compressed(
#                         state.batch_id, 
#                         item_id,
#                         original_size,
#                         compressed_size
#                     )
                    
#                     if item['status'] in ['complete', 'error']:
#                         ctx.batch_service.update_item_status(state.batch_id, item_id, 'pending')
                    
#                     results['success'].append({
#                         'file': filename,
#                         'pipe_type': pipe_type,
#                         'original': original_size,
#                         'compressed': compressed_size
#                     })
                    
#                 except Exception as e:
#                     results['errors'].append({
#                         'file': filename,
#                         'error': str(e)
#                     })
#                     traceback.print_exc()
            
#             progress_label.set_text('Compression complete!')
#             progress_bar.set_value(1.0)
#             await asyncio.sleep(0.5)
            
#         finally:
#             state.compression_running = False
#             progress_dialog.close()
        
#         show_compression_summary(results, client)
#         refresh_all(components)


#     def show_compression_summary(results,client):
#         """Show summary dialog with professional centered design."""
#         success_count = len(results['success'])
#         skip_csv_count = len(results['skipped_not_csv'])
#         skip_compressed_count = len(results['skipped_compressed'])
#         error_count = len(results['errors'])

#         with client:
#             with ui.dialog() as dialog, ui.card().classes('w-[700px]'):
#                 # Header with close button
#                 with ui.row().classes('items-center justify-between w-full mb-6'):
#                     ui.label('Compression Results').classes('text-xl font-semibold')
#                     ui.button(icon='close', on_click=dialog.close).props('flat round dense')
                
#                 # ✅ Centered summary statistics in a ROW (not grid)
#                 with ui.row().classes('justify-center gap-4 mb-6 w-full'):
#                     if success_count > 0:
#                         with ui.card().classes('p-4 bg-green-50 border border-green-200 min-w-[140px]'):
#                             with ui.column().classes('items-center gap-2'):
#                                 ui.icon('check_circle', size='40px').classes('text-green-600')
#                                 ui.label(str(success_count)).classes('text-3xl font-bold text-green-700')
#                                 ui.label('Compressed').classes('text-sm text-green-600 font-medium')
                    
#                     if skip_csv_count > 0:
#                         with ui.card().classes('p-4 bg-blue-50 border border-blue-200 min-w-[140px]'):
#                             with ui.column().classes('items-center gap-2'):
#                                 ui.icon('description', size='40px').classes('text-blue-600')
#                                 ui.label(str(skip_csv_count)).classes('text-3xl font-bold text-blue-700')
#                                 ui.label('Non-CSV').classes('text-sm text-blue-600 font-medium')
                    
#                     if skip_compressed_count > 0:
#                         with ui.card().classes('p-4 bg-gray-50 border border-gray-200 min-w-[140px]'):
#                             with ui.column().classes('items-center gap-2'):
#                                 ui.icon('done_all', size='40px').classes('text-gray-600')
#                                 ui.label(str(skip_compressed_count)).classes('text-3xl font-bold text-gray-700')
#                                 ui.label('Already Done').classes('text-sm text-gray-600 font-medium')
                    
#                     if error_count > 0:
#                         with ui.card().classes('p-4 bg-red-50 border border-red-200 min-w-[140px]'):
#                             with ui.column().classes('items-center gap-2'):
#                                 ui.icon('error', size='40px').classes('text-red-600')
#                                 ui.label(str(error_count)).classes('text-3xl font-bold text-red-700')
#                                 ui.label('Errors').classes('text-sm text-red-600 font-medium')
                
#                 ui.separator().classes('mb-4')
                
#                 # Tabs with better styling
#                 with ui.tabs().classes('w-full bg-gray-50 rounded-lg') as tabs:
#                     success_tab = ui.tab('Compressed', icon='check_circle')
#                     skipped_tab = ui.tab('Skipped', icon='info')
#                     errors_tab = ui.tab('Errors', icon='error')
                
#                 with ui.tab_panels(tabs, value=success_tab).classes('w-full min-h-[300px]'):
#                     # ✅ Success panel with better layout
#                     with ui.tab_panel(success_tab).classes('p-4'):
#                         if results['success']:
#                             with ui.column().classes('gap-3 max-h-[350px] overflow-y-auto'):
#                                 for item in results['success']:
#                                     with ui.card().classes('w-full p-4 bg-white border border-green-200 hover:shadow-md transition-shadow'):
#                                         with ui.row().classes('items-center justify-between w-full gap-4'):
#                                             # Left side - file info
#                                             with ui.row().classes('items-center gap-3 flex-grow'):
#                                                 ui.icon('check_circle', size='24px').classes('text-green-600')
#                                                 with ui.column().classes('gap-0.5'):
#                                                     ui.label(item['file']).classes('font-semibold text-gray-800')
#                                                     ui.label(f"Type: {item['pipe_type']}").classes('text-xs text-gray-500')
                                            
#                                             # Right side - compression info
#                                             with ui.column().classes('items-end gap-1'):
#                                                 with ui.row().classes('items-center gap-2 bg-green-50 px-3 py-1 rounded'):
#                                                     ui.label(item['original']).classes('text-sm font-mono text-gray-700')
#                                                     ui.icon('arrow_forward', size='16px').classes('text-green-600')
#                                                     ui.label(item['compressed']).classes('text-sm font-mono text-green-700 font-bold')
                                                
#                                                 # Reduction percentage
#                                                 try:
#                                                     orig_rows, orig_cols = map(int, item['original'].split('×'))
#                                                     comp_rows, comp_cols = map(int, item['compressed'].split('×'))
#                                                     reduction = (1 - (comp_rows * comp_cols) / (orig_rows * orig_cols)) * 100
#                                                     ui.label(f'↓ {reduction:.0f}% smaller').classes('text-xs text-green-600 font-medium')
#                                                 except:
#                                                     pass
#                         else:
#                             # ✅ Better empty state
#                             with ui.column().classes('items-center justify-center py-16 w-full'):
#                                 ui.icon('check_circle_outline', size='64px').classes('text-gray-300 mb-3')
#                                 ui.label('No files were compressed').classes('text-lg text-gray-500')
#                                 ui.label('All selected files were already compressed or skipped').classes('text-sm text-gray-400 mt-1')
                    
#                     # ✅ Skipped panel
#                     with ui.tab_panel(skipped_tab).classes('p-4'):
#                         all_skipped = results['skipped_not_csv'] + results['skipped_compressed']
#                         if all_skipped:
#                             with ui.column().classes('gap-3 max-h-[350px] overflow-y-auto'):
#                                 for item in all_skipped:
#                                     with ui.card().classes('w-full p-4 bg-white border border-gray-200'):
#                                         with ui.row().classes('items-center gap-3'):
#                                             ui.icon('info', size='24px').classes('text-gray-600')
#                                             with ui.column().classes('gap-0.5 flex-grow'):
#                                                 ui.label(item['file']).classes('font-semibold text-gray-800')
#                                                 ui.label(item['reason']).classes('text-sm text-gray-600')
#                         else:
#                             with ui.column().classes('items-center justify-center py-16 w-full'):
#                                 ui.icon('done_all', size='64px').classes('text-gray-300 mb-3')
#                                 ui.label('No files were skipped').classes('text-lg text-gray-500')
                    
#                     # ✅ Errors panel
#                     with ui.tab_panel(errors_tab).classes('p-4'):
#                         if results['errors']:
#                             with ui.column().classes('gap-3 max-h-[350px] overflow-y-auto'):
#                                 for item in results['errors']:
#                                     with ui.card().classes('w-full p-4 bg-white border border-red-200'):
#                                         with ui.row().classes('items-start gap-3'):
#                                             ui.icon('error', size='24px').classes('text-red-600 mt-0.5')
#                                             with ui.column().classes('gap-1 flex-grow'):
#                                                 ui.label(item['file']).classes('font-semibold text-gray-800')
#                                                 with ui.card().classes('bg-red-50 p-2 mt-1 border-l-4 border-red-400'):
#                                                     ui.label(item['error']).classes('text-sm text-red-700 font-mono')
#                         else:
#                             with ui.column().classes('items-center justify-center py-16 w-full'):
#                                 ui.icon('check_circle', size='64px').classes('text-gray-300 mb-3')
#                                 ui.label('No errors occurred').classes('text-lg text-gray-500')
#                                 ui.label('All operations completed successfully').classes('text-sm text-gray-400 mt-1')
            
#             dialog.open()
            
#     def show_calculation_summary(results,client):
#         """Show summary dialog of auto-calculation results."""
#         success_count = len(results['success'])
#         skip_count = len(results['skipped'])
#         error_count = len(results['errors'])
        
#         with client:
#             with ui.dialog() as dialog, ui.card().classes('w-[600px]'):
#                 ui.label('Auto-Calculation Results').classes('text-lg font-semibold mb-4')
                
#                 # Summary chips
#                 with ui.row().classes('gap-2 mb-4'):
#                     if success_count > 0:
#                         ui.chip(f'{success_count} Updated', icon='check_circle', color='green')
#                     if skip_count > 0:
#                         ui.chip(f'{skip_count} Skipped', icon='warning', color='orange')
#                     if error_count > 0:
#                         ui.chip(f'{error_count} Errors', icon='error', color='red')
                
#                 # Detailed results in tabs
#                 with ui.tabs().classes('w-full') as tabs:
#                     success_tab = ui.tab('Success', icon='check_circle')
#                     skipped_tab = ui.tab('Skipped', icon='warning') 
#                     errors_tab = ui.tab('Errors', icon='error')
                
#                 with ui.tab_panels(tabs, value=success_tab).classes('w-full'):
#                     with ui.tab_panel(success_tab):
#                         if results['success']:
#                             with ui.column().classes('gap-2 max-h-[400px] overflow-y-auto'):
#                                 for item in results['success']:
#                                     with ui.card().classes('w-full bg-green-50'):
#                                         ui.label(item['file']).classes('font-medium')
#                                         ui.label(f"Calculated rate: {item['rate']:.3f} mm/yr").classes('text-sm text-gray-700')
#                                         ui.label(f"Min measured: {item['t_min']:.3f} mm | Nominal: {item['nominal']:.3f} mm").classes('text-xs text-gray-500')
#                         else:
#                             ui.label('No files were successfully updated').classes('text-gray-500')
                    
#                     with ui.tab_panel(skipped_tab):
#                         if results['skipped']:
#                             with ui.column().classes('gap-2 max-h-[400px] overflow-y-auto'):
#                                 for item in results['skipped']:
#                                     with ui.card().classes('w-full bg-orange-50'):
#                                         ui.label(item['file']).classes('font-medium')
#                                         ui.label(f"Reason: {item['reason']}").classes('text-sm text-gray-700')
#                         else:
#                             ui.label('No files were skipped').classes('text-gray-500')
                    
#                     with ui.tab_panel(errors_tab):
#                         if results['errors']:
#                             with ui.column().classes('gap-2 max-h-[400px] overflow-y-auto'):
#                                 for item in results['errors']:
#                                     with ui.card().classes('w-full bg-red-50'):
#                                         ui.label(item['file']).classes('font-medium')
#                                         ui.label(f"Error: {item['error']}").classes('text-sm text-gray-700')
#                         else:
#                             ui.label('No errors occurred').classes('text-gray-500')
                
#                 ui.button('Close', on_click=dialog.close).props('outline').classes('mt-4')
            
#             dialog.open()

#     async def run_all_pending():
#         """Run all pending files with selected worker count."""
#         if not batch_screen.state.batch_id:
#             ui.notify('No batch session', type='warning')
#             return
        
#         try:
#             batch = ctx.batch_service.get_batch_session(batch_screen.state.batch_id)
#             pending_count = sum(1 for item in batch.get('items', []) 
#                             if item.get('status') == 'pending')
            
#             if pending_count == 0:
#                 ui.notify('No pending files to process', type='info')
#                 return
            
#             ui.notify(f'Processing {pending_count} files with {workers_knob.value} workers...', type='info')
            
#             results = await run_batch_processing(
#                 ctx, batch_screen.state, int(workers_knob.value)
#             )
            
#             refresh_all(components)
            
#             success_count = sum(1 for r in results if r[2] is None)
#             error_count = sum(1 for r in results if r[2] is not None)
            
#             if error_count > 0:
#                 ui.notify(f'Processed: {success_count} successful, {error_count} errors', 
#                         type='warning', timeout=5)
#             else:
#                 ui.notify(f'OK Successfully processed {success_count} files', 
#                         type='positive', timeout=5)
                
#         except Exception as e:
#             print(f"Processing error: {e}")
#             import traceback
#             traceback.print_exc()
#             ui.notify(f'Processing failed: {str(e)}', type='negative')

#     async def run_selected():
#         """Run selected files with selected worker count."""
#         if not batch_screen.state.selected_items:
#             ui.notify('No files selected', type='warning')
#             return
        
#         try:
#             # Mark selected as pending
#             for item_id in batch_screen.state.selected_items:
#                 ctx.batch_service.update_item_status(batch_screen.state.batch_id, item_id, 'pending')
            
#             ui.notify(f'Processing {len(batch_screen.state.selected_items)} files with {workers_knob.value} workers...', type='info')
            
#             results = await run_batch_processing(
#                 ctx, batch_screen.state, int(workers_knob.value)
#             )
            
#             batch_screen.state.selected_items.clear()
#             refresh_all(components)
            
#             success_count = sum(1 for r in results if r[2] is None)
#             if success_count > 0:
#                 ui.notify(f'OK Successfully processed {success_count} files', type='positive')
                
#         except Exception as e:
#             print(f"Selected processing error: {e}")
#             ui.notify(f'Processing failed: {str(e)}', type='negative')
            
#     # Build UI
#     create_header(ctx, batch)
    
#     # Main content area
#     with ui.column().classes('w-full min-h-screen bg-gray-50'):
#         with ui.element('div').classes('batch-container py-6 px-4'):
            
#             # Check for empty state
#             if not batch_screen.state.batch_id:
#                 show_empty_state(ctx)
#                 return
            
#             # Stats panel
#             stats_container = ui.row().classes('gap-4 mb-6 w-full')
#             components['stats'] = StatsPanel(ctx, batch_screen.state, stats_container)
#             components['stats'].refresh()
            
#             # with ui.column().classes('w-full').style(' max-width: 1600px; margin: 0 auto'):

#             # Main table card
#             # with ui.card().classes('w-full mb-6 p-4'):
#             with ui.element('div').classes('w-full mb-6 '):
#                 # with ui.row().classes('items-center justify-between mb-4'):
#                 #     ui.label('Batch Files').classes('text-lg font-semibold text-gray-900')
                    
#                 #     with ui.row().classes('gap-3 items-center'):
#                 #         # Select all button
#                 #         # select_all_btn = ui.button('Select All', icon='check_box').props('flat')
#                 #         # clear_selection_btn = ui.button('Clear', icon='check_box_outline_blank').props('flat')
                        
#                 #         # Refresh button
#                 #         ui.button(icon='refresh').props('flat round').on(
#                 #             'click', lambda: refresh_all(components)
#                 #         ).tooltip('Refresh')
                        
#                 #         # View toggle
#                 #         toggle = ui.toggle(
#                 #             ['inputs', 'results'], 
#                 #             value=batch_screen.state.view_mode
#                 #         ).props('dense')
#                 # Header bar with subtle background

#                 # # Main table section - single unified card
#                 # with ui.card().classes('w-full mb-4 p-4'):
#                 #     with ui.row().classes('items-center gap-4 w-full'):
#                 #         ui.label('Batch Files').classes('text-lg font-semibold text-gray-900')
                        
#                 #         # Refresh button
#                 #         ui.button(icon='refresh').props('flat round dense').on(
#                 #             'click', lambda: refresh_all(components)
#                 #         ).tooltip('Refresh')
                        
#                 #         ui.button(icon='calculate').props('flat dense').tooltip(
#                 #             'Auto-calculate corrosion rate from grid data'
#                 #         ).on('click', auto_calculate_corrosion_rates)
#                 #         ui.label('Auto-Corrosion').classes('text-sm text-gray-600')
                        
#                 #         ui.button(icon='compress').props('flat dense color=orange').tooltip(
#                 #             'Compress selected file grid (MT: 164->64, CK: 60->45, BR: 53->45)'
#                 #         ).on('click', lambda: compress_selected_grids(ctx, components))  
#                 #         ui.label('Compress').classes('text-sm text-orange-600')
                        
#                 #         ui.separator().props('vertical')

#                 #         # View toggle
#                 #         toggle = ui.toggle(
#                 #             ['inputs', 'results'], 
#                 #             value=batch_screen.state.view_mode
#                 #         ).props('dense')

#                 # with ui.card().classes('w-full mb-4 p-4'):
#                 #     with ui.row().classes('items-center gap-4 w-full justify-between'):  # ✅ Added justify-between
#                 #         # Left side - controls
#                 #         with ui.row().classes('items-center gap-4'):
#                 #             ui.label('Batch Files').classes('text-lg font-semibold text-gray-900')
                            
#                 #             # Refresh button
#                 #             ui.button(icon='refresh').props('flat round dense').on(
#                 #                 'click', lambda: refresh_all(components)
#                 #             ).tooltip('Refresh')
                            
#                 #             ui.button(icon='calculate').props('flat dense').tooltip(
#                 #                 'Auto-calculate corrosion rate from grid data'
#                 #             ).on('click', auto_calculate_corrosion_rates)
#                 #             ui.label('Auto-Corrosion').classes('text-sm text-gray-600')
                            
#                 #             ui.button(icon='compress').props('flat dense color=orange').tooltip(
#                 #                 'Compress selected file grid (MT: 164->64, CK: 60->45, BR: 53->45)'
#                 #             ).on('click', lambda: compress_selected_grids(ctx, components))  
#                 #             ui.label('Compress').classes('text-sm text-orange-600')
                            
#                 #             ui.separator().props('vertical')

#                 #             # View toggle
#                 #             toggle = ui.toggle(
#                 #                 ['inputs', 'results'], 
#                 #                 value=batch_screen.state.view_mode
#                 #             ).props('dense')
                        
#                 #         # ✅ Right side - Export button
#                 #         with ui.row().classes('items-center gap-2'):
#                 #             def export_to_excel():
#                 #                 if not batch_screen.state.batch_id:
#                 #                     ui.notify('No batch session', type='warning')
#                 #                     return
                                
#                 #                 try:
#                 #                     from app.services.export_service import ExportService
#                 #                     from datetime import datetime
#                 #                     from pathlib import Path
                                    
#                 #                     export_service = ExportService(ctx.batch_service)
#                 #                     downloads = Path.home() / 'Downloads'
                                    
#                 #                     batch = ctx.batch_service.get_batch_session(batch_screen.state.batch_id)
#                 #                     batch_name = batch.get('name', 'batch') if batch else 'batch'
#                 #                     safe_name = "".join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in batch_name)
                                    
#                 #                     output_path = export_service.export_batch_to_excel(
#                 #                         batch_screen.state.batch_id,
#                 #                         downloads / f"{safe_name}_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
#                 #                     )
                                    
#                 #                     ui.notify(f'OK Exported to {output_path.name}', type='positive', timeout=5)
                                    
#                 #                     # Open file location
#                 #                     import os
#                 #                     import platform
#                 #                     if platform.system() == 'Windows':
#                 #                         os.startfile(output_path.parent)
#                 #                     elif platform.system() == 'Darwin':
#                 #                         os.system(f'open "{output_path.parent}"')
#                 #                     else:
#                 #                         os.system(f'xdg-open "{output_path.parent}"')
                                    
#                 #                 except Exception as e:
#                 #                     print(f"Export error: {e}")
#                 #                     import traceback
#                 #                     traceback.print_exc()
#                 #                     ui.notify(f'Export failed: {str(e)}', type='negative')
                            
#                 #             ui.button('Export to Excel', icon='download', on_click=export_to_excel).props('outline color=green')

#                 # Main table section - single unified card
#                 with ui.card().classes('w-full mb-4 p-4'):
#                     with ui.row().classes('items-center gap-4 w-full justify-between'):
#                         # Left side - main controls
#                         with ui.row().classes('items-center gap-4'):
#                             ui.label('Batch Files').classes('text-lg font-semibold text-gray-900')
                            
#                             # Refresh button
#                             ui.button(icon='refresh').props('flat round dense').on(
#                                 'click', lambda: refresh_all(components)
#                             ).tooltip('Refresh')
                            
#                             ui.button(icon='calculate').props('flat dense').tooltip(
#                                 'Auto-calculate corrosion rate from grid data'
#                             ).on('click', auto_calculate_corrosion_rates)
#                             ui.label('Auto-Corrosion').classes('text-sm text-gray-600')
                            
#                             # ui.button(icon='compress').props('flat dense color=orange').tooltip(
#                             #     'Compress selected file grid (MT: 164->64, CK: 60->45, BR: 53->45)'
#                             # ).on('click', lambda: compress_selected_grids(ctx, components))  
#                             # ui.label('Compress').classes('text-sm text-orange-600')
#                             # Store button reference
#                             compress_btn = ui.button(icon='compress').props('flat dense color=orange').tooltip(
#                                 'Compress selected file grid (MT: 164->64, CK: 60->45, BR: 53->45)'
#                             ).on('click', lambda: asyncio.create_task(
#                                 compress_selected_grids(ctx, components, context.client)  # ✅ Pass client
#                             ))

#                             ui.label('Compress').classes('text-sm text-orange-600')

#                             # Timer for button state
#                             def update_compress_button():
#                                 if hasattr(batch_screen.state, 'compression_running') and batch_screen.state.compression_running:
#                                     compress_btn.disable()
#                                 else:
#                                     compress_btn.enable()

#                             ui.timer(0.5, update_compress_button)
                                                        
#                             ui.separator().props('vertical')

#                             # View toggle
#                             toggle = ui.toggle(
#                                 ['inputs', 'results'], 
#                                 value=batch_screen.state.view_mode
#                             ).props('dense')
                            
#                             # ui.separator().props('vertical')
                            
#                             # # ✅ Processing controls - compact version
#                             # with ui.row().classes('items-center gap-3'):
#                             #     # Workers knob
#                             #     workers_knob = ui.knob(
#                             #         value=4, 
#                             #         min=1, 
#                             #         max=8, 
#                             #         step=1,
#                             #         show_value=True
#                             #     ).props('size="30px" color="primary"').classes('q-mr-xs').tooltip('Parallel Workers')
                                
#                             #     # Processing FAB
#                             #     with ui.fab('play_arrow', color='green', direction='right'):
#                             #         ui.fab_action('play_circle_outline', on_click=run_selected).tooltip('Run Selected')
#                             #         ui.fab_action('playlist_play', on_click=run_all_pending).tooltip('Run All Pending')
                                
#                             #     ui.label('Process').classes('text-sm text-green-600 font-medium')
                        
#                         # Right side - Export button
#                         with ui.row().classes('items-center gap-2'):
#                             def export_to_excel():
#                                 if not batch_screen.state.batch_id:
#                                     ui.notify('No batch session', type='warning')
#                                     return
                                
#                                 try:
#                                     from app.services.export_service import ExportService
#                                     from datetime import datetime
#                                     from pathlib import Path
                                    
#                                     export_service = ExportService(ctx.batch_service)
#                                     downloads = Path.home() / 'Downloads'
                                    
#                                     batch = ctx.batch_service.get_batch_session(batch_screen.state.batch_id)
#                                     batch_name = batch.get('name', 'batch') if batch else 'batch'
#                                     safe_name = "".join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in batch_name)
                                    
#                                     output_path = export_service.export_batch_to_excel(
#                                         batch_screen.state.batch_id,
#                                         downloads / f"{safe_name}_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
#                                     )
                                    
#                                     ui.notify(f'OK Exported to {output_path.name}', type='positive', timeout=5)
                                    
#                                     # Open file location
#                                     import os
#                                     import platform
#                                     if platform.system() == 'Windows':
#                                         os.startfile(output_path.parent)
#                                     elif platform.system() == 'Darwin':
#                                         os.system(f'open "{output_path.parent}"')
#                                     else:
#                                         os.system(f'xdg-open "{output_path.parent}"')
                                    
#                                 except Exception as e:
#                                     print(f"Export error: {e}")
#                                     import traceback
#                                     traceback.print_exc()
#                                     ui.notify(f'Export failed: {str(e)}', type='negative')
                            
#                             ui.button('Export to Excel', icon='download', on_click=export_to_excel).props('outline color=green')
                    
#                     # # Table container
#                     # table_container = ui.element('div')
                        
#                 # Table container
#                 table_container = ui.element('div')

#                 with ui.element('div').classes('fixed bottom-6 right-6 z-50 draggable'):  # <- Added 'draggable' class
#                     with ui.card().classes('shadow-2xl p-3'):
#                         with ui.column().classes('items-center gap-2'):
#                             # Drag handle
#                             with ui.row().classes('items-center justify-center gap-2 w-full'):
#                                 ui.icon('drag_indicator', size='sm').classes('text-gray-400')
                            
#                             # Workers knob
#                             workers_knob = ui.knob(
#                                 value=4, 
#                                 min=1, 
#                                 max=8, 
#                                 step=1,
#                                 show_value=True,
#                                 color='primary'
#                             ).props('size="60px"').tooltip('Parallel Workers')
                            
#                             ui.label('Workers').classes('text-xs text-gray-600')
                            
#                             # FAB
#                             with ui.fab('play_arrow', color='green', direction='down'):
#                                 ui.fab_action('playlist_play', on_click=run_all_pending).props('label="Pending"')
#                                 ui.fab_action('play_circle_outline', on_click=run_selected).props('label="Selected"')

#                 # Reinitialize draggable after a short delay to ensure element is rendered
#                 ui.timer(0.5, lambda: ui.run_javascript('initDraggableClass();'), once=True)
                
#                 # with ui.element('div').classes('fixed bottom-6 right-6 z-50'):
#                 #     with ui.card().classes('fixed bottom-6 right-6 z-50 shadow-2xl p-4').props('draggable'):
#                 #         with ui.column().classes('items-center gap-2'):
#                 #             # Workers knob on top
#                 #             workers_knob = ui.knob(
#                 #                 value=4, 
#                 #                 min=1, 
#                 #                 max=8, 
#                 #                 step=1,
#                 #                 show_value=True,
#                 #                 color='primary'
#                 #             ).props('size="60px"').tooltip('Parallel Workers')
                            
#                 #             ui.label('Workers').classes('text-xs text-gray-600')
                            
#                 #             # FAB below
#                 #             with ui.fab('play_arrow', color='green', direction='up'):
#                 #                 ui.fab_action('playlist_play', on_click=run_all_pending)
#                 #                 ui.fab_action('play_circle_outline', on_click=run_selected)
 
                                
#             # Bulk edit panel
#             # bulk_edit_container = ui.element('div').classes('mb-6')
#             bulk_edit_container = ui.element('div').classes('mb-6 w-full')
#             components['bulk_edit'] = BulkEditPanel(ctx, batch_screen.state, bulk_edit_container)
            
#             # Initialize table
#             components['table'] = BatchTable(ctx, batch_screen.state, table_container)
#             components['table'].on_data_change = lambda: refresh_all(components)
#             # Setup event handlers
#             setup_event_handlers(ctx, batch_screen.state, components, toggle)
            
#             # Initial refresh
#             refresh_all(components)
            
#             # Processing controls
#             create_control_panels(ctx, batch_screen.state, components)
            
#             # Smart refresh timer - only when processing
#             setup_smart_refresh(ctx, batch_screen.state, components)

            


# def create_header(ctx, batch):
#     """Create header section."""
#     with ui.header().classes('bg-white shadow-sm border-b'):
#         with ui.row().classes('w-full items-center justify-between px-6'):
#             with ui.row().classes('items-center gap-3'):
#                 ui.button(icon='arrow_back', on_click=lambda: ui.navigate.to('/')).props('flat round')
#                 ui.icon('batch_prediction').classes('text-2xl text-indigo-600')
#                 ui.label('Batch Processing').classes('text-xl font-bold text-gray-900')
#                 if batch:
#                     ui.label(f'- {batch["name"]}').classes('text-xl text-indigo-600')
            
#             with ui.row().classes('gap-2'):
               
#                 ui.button('Browse', icon='folder_open',
#                     on_click=lambda: show_batch_browser(
#                         ctx, 
#                         lambda bid: ui.navigate.to(f'/corrosion/lml/batch/{bid}'),
#                         current_batch_id=batch_screen.state.batch_id  # Pass current batch
#                     )
#                 ).props('flat')
                
#                 ui.button('New Batch', icon='add_circle',
#                     on_click=lambda: create_new_batch_dialog(
#                         ctx,
#                         lambda bid: ui.navigate.to(f'/corrosion/lml/batch/{bid}')
#                     )
#                 ).props('unelevated').classes('bg-indigo-600')

# def show_empty_state(ctx):
#     """Show empty state when no batch selected."""
#     with ui.column().classes('items-center justify-center py-24'):
#         ui.icon('batch_prediction').classes('text-6xl text-gray-300 mb-4')
#         ui.label('No Batch Session Active').classes('text-2xl text-gray-600 mb-2')
#         ui.label('Create a new batch or browse existing ones').classes('text-gray-500 mb-6')
        
#         with ui.row().classes('gap-3'):
#             ui.button('Create New Batch', icon='add',
#                 on_click=lambda: create_new_batch_dialog(
#                     ctx,
#                     lambda bid: ui.navigate.to(f'/corrosion/lml/batch/{bid}')
#                 )
#             ).props('unelevated').classes('bg-indigo-600')
            
#             ui.button('Browse Existing', icon='folder_open',
#                 on_click=lambda: show_batch_browser(
#                     ctx,
#                     lambda bid: ui.navigate.to(f'/corrosion/lml/batch/{bid}')
#                 )
#             ).props('outline')


# # def setup_event_handlers(ctx, state, components, toggle, select_all_btn, clear_selection_btn):
# def setup_event_handlers(ctx, state, components, toggle):
#     """Setup all event handlers with proper initialization."""
    
#     def on_view_change(e):
#         # Extract value from toggle event
#         if isinstance(e.args, list) and len(e.args) > 1:
#             value = e.args[1]['label']
#         else:
#             value = e.args
        
#         state.view_mode = value
#         components['table'].refresh(on_selection_change=on_selection_change)
    
#     def on_selection_change(item_id):
#         # Toggle selection
#         state.toggle_selection(item_id)
#         # Always refresh bulk edit panel
#         components['bulk_edit'].refresh()
    
#     # # Select all/clear functions now have access to on_selection_change
#     # def select_all():
#     #     batch = ctx.batch_service.get_batch_session(state.batch_id)
#     #     if batch:
#     #         items = batch.get('items', [])
#     #         state.selected_items = {item['id'] for item in items}
#     #         components['table'].refresh(on_selection_change=on_selection_change)
#     #         components['bulk_edit'].refresh()

#     # def clear_selection():
#     #     state.selected_items.clear()
#     #     components['table'].refresh(on_selection_change=on_selection_change)
#     #     components['bulk_edit'].refresh()
    
#     # # Bind button handlers
#     # select_all_btn.on('click', select_all)
#     # clear_selection_btn.on('click', clear_selection)
    
#     # Store refresh callback in state for bulk edit to use
#     state.refresh_callback = lambda: refresh_all(components)
    
#     # Bind toggle handler
#     toggle.on('update:model-value', on_view_change)
    
#     # Initial table setup with selection handler
#     components['table'].refresh(on_selection_change=on_selection_change)
    
#     # Initial bulk edit refresh to ensure it's ready
#     components['bulk_edit'].refresh()

# # def create_control_panels(ctx, state, components):
# #     """Create upload and processing control panels."""
    
# #     upload_manager = BatchUploadManager(ctx, state, components)
    
# #     with ui.row().classes('gap-4 w-full'):
# #         # Export section
# #         with ui.card().classes('flex-1 p-4'):
# #             ui.label('Export Results').classes('font-semibold mb-3')
            
# #             def export_to_excel():
# #                 if not state.batch_id:
# #                     ui.notify('No batch session', type='warning')
# #                     return
                
# #                 try:
# #                     # DEBUG: Check what's actually in the results
# #                     batch = ctx.batch_service.get_batch_session(state.batch_id)
# #                     print("\n=== DEBUG BATCH EXPORT ===")
# #                     print(f"Batch has {len(batch.get('items', []))} items")
                    
# #                     # Check first complete item
# #                     for item in batch.get('items', []):
# #                         if item.get('status') == 'complete':
# #                             print(f"\nItem: {item['filename']}")
# #                             print(f"Status: {item['status']}")
                            
# #                             # Check results_summary
# #                             if item.get('results_summary'):
# #                                 print(f"Results summary type: {type(item['results_summary'])}")
# #                                 if isinstance(item['results_summary'], str):
# #                                     # It might be JSON string
# #                                     try:
# #                                         summary = json.loads(item['results_summary'])
# #                                         print(f"Parsed JSON keys: {summary.keys()}")
# #                                         print(f"Sample values: {json.dumps(summary, indent=2)[:500]}")
# #                                     except:
# #                                         print(f"Results summary string: {item['results_summary'][:200]}")
# #                                 elif isinstance(item['results_summary'], dict):
# #                                     print(f"Results summary keys: {item['results_summary'].keys()}")
# #                                     print(f"Results summary: {json.dumps(item['results_summary'], indent=2)}")
# #                             else:
# #                                 print("No results_summary found!")
# #                             break
# #                     print("=== END DEBUG ===\n")
                    
# #                     # Now do the actual export
# #                     from app.services.export_service import ExportService
# #                     export_service = ExportService(ctx.batch_service)
                    
# #                     from datetime import datetime
# #                     from pathlib import Path
                    
# #                     downloads = Path.home() / 'Downloads'
# #                     output_path = export_service.export_batch_to_excel(
# #                         state.batch_id,
# #                         downloads / f"batch_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
# #                     )
                    
# #                     ui.notify(f'Exported to {output_path.name}', type='positive')
                    
# #                     # Open file location (Windows)
# #                     import os
# #                     os.startfile(output_path.parent)
                    
# #                 except Exception as e:
# #                     print(f"Export error: {e}")
# #                     import traceback
# #                     traceback.print_exc()
# #                     ui.notify(f'Export failed: {str(e)}', type='negative')
            
# #             ui.button('Export to Excel', icon='download',
# #                 on_click=export_to_excel
# #             ).props('unelevated').classes('w-full bg-green-600')
            
# #             # Export options
# #             with ui.column().classes('gap-2 mt-3'):
# #                 export_complete_only = ui.checkbox('Complete files only', value=True)
# #                 include_details = ui.checkbox('Include detailed results', value=False)

# #         # Upload section
# #         with ui.card().classes('flex-1 p-4'):
# #             ui.label('Add Files').classes('font-semibold mb-3')
            
# #             # ui.upload(
# #             #     on_upload=handle_upload_with_refresh,
# #             #     multiple=True,
# #             #     auto_upload=True
# #             # ).props('accept=".xlsx,.xls,.csv"').classes('w-full')
# #             ui.upload(
# #                 on_upload=upload_manager.handle_upload,  # Use manager's handler
# #                 multiple=True,
# #                 auto_upload=True
# #             ).props('accept=".xlsx,.xls,.csv"').classes('w-full')

# #         # Processing section
# #         with ui.card().classes('flex-1 p-4'):
# #             ui.label('Processing Settings').classes('font-semibold mb-3')
            
# #             workers_slider = ui.slider(
# #                 min=1, max=8, value=8, step=1
# #             ).props('label-always')
# #             ui.label('Parallel Workers').classes('text-sm text-gray-600 mb-3')
          

# #             async def run_all_pending():
# #                 if not state.batch_id:
# #                     ui.notify('No batch session', type='warning')
# #                     return
                
# #                 results = await run_batch_processing(
# #                     ctx, state, workers_slider.value
# #                 )
# #                 refresh_all(components)
            
# #             async def run_selected():
# #                 if not state.selected_items:
# #                     ui.notify('No files selected', type='warning')
# #                     return
                
# #                 # Mark selected items as pending
# #                 for item_id in state.selected_items:
# #                     ctx.batch_service.update_item_status(state.batch_id, item_id, 'pending')
                
# #                 # Run processing
# #                 results = await run_batch_processing(
# #                     ctx, state, workers_slider.value
# #                 )
                
# #                 # Clear selection after processing
# #                 state.selected_items.clear()
# #                 refresh_all(components)
            
# #             with ui.row().classes('gap-2 w-full'):
# #                 ui.button('Run All Pending', icon='play_arrow',
# #                     on_click=run_all_pending
# #                 ).props('unelevated').classes('w-full bg-green-600')
                
# #                 ui.button('Run Selected', icon='play_circle_outline',
# #                     on_click=run_selected
# #                 ).props('unelevated').classes('w-full bg-blue-600')





# def create_control_panels(ctx, state, components):
#     """Create upload with guaranteed file capture."""
    
#     upload_manager = BatchUploadManager(ctx, state, components)
    
#     # ✅ File staging area (not tied to client after selection)
#     staged_files = []
    
#     with ui.row().classes('gap-4 w-full'):
#         with ui.card().classes('flex-1 p-4'):
#             ui.label('Add Files').classes('font-semibold text-lg mb-2')
            
#             # ✅ Batch lock indicator
#             lock_label = ui.label('').classes('text-xs text-orange-600 mb-2')
            
#             # ✅ Upload with auto_upload=False (captures ALL files before client can disconnect)
#             def on_upload(e):
#                 """Capture file content immediately into staging."""
#                 try:
#                     content = e.content.read() if hasattr(e.content, 'read') else e.content
#                     if content:
#                         staged_files.append({'name': e.name, 'content': content})
#                         file_list_label.set_text(f'{len(staged_files)} files selected')
#                         upload_btn.set_text(f'Upload {len(staged_files)} Files')
#                         upload_btn.enable()
#                 except Exception as ex:
#                     print(f"Failed to stage {e.name}: {ex}")
            
#             upload_widget = ui.upload(
#                 on_upload=on_upload,
#                 multiple=True,
#                 auto_upload=False  # ✅ Critical: Capture all files first
#             ).props('accept=".xlsx,.xls,.csv" color="primary"').classes('w-full')
            
#             file_list_label = ui.label('No files selected').classes('text-sm text-gray-500 mt-2')
            
#             # ✅ Upload button processes all staged files
#             async def start_upload():
#                 if not staged_files:
#                     ui.notify('No files selected', type='warning')
#                     return
                
#                 total = len(staged_files)
#                 upload_btn.disable()
#                 upload_btn.set_text(f'Uploading {total} files...')
                
#                 # Lock batch and process all files
#                 for file_data in staged_files:
#                     upload_manager.handle_upload_from_staged(file_data)
                
#                 # Clear staging
#                 staged_files.clear()
#                 file_list_label.set_text('Upload in progress...')
                
#                 ui.notify(f'Queued all {total} files', type='positive')
            
#             with ui.row().classes('gap-2 mt-3 w-full'):
#                 upload_btn = ui.button('Upload Files', icon='upload',
#                     on_click=start_upload
#                 ).props('color=primary').classes('flex-1')
#                 upload_btn.disable()
                
#                 def clear_staged():
#                     staged_files.clear()
#                     file_list_label.set_text('No files selected')
#                     upload_btn.set_text('Upload Files')
#                     upload_btn.disable()
                
#                 ui.button('Clear', icon='clear', on_click=clear_staged).props('outline')
            
#             # Status monitor
#             status_label = ui.label('Ready').classes('text-sm mt-2')
            
#             def update_status():
#                 try:
#                     status = upload_manager.get_status()
#                     locked = status.get('locked_batch_id')
                    
#                     if locked:
#                         batch = ctx.batch_service.get_batch_session(locked)
#                         if batch:
#                             lock_label.set_text(f'🔒 Uploading to: {batch.get("name", "unknown")}')
#                             lock_label.set_visibility(True)
#                     else:
#                         lock_label.set_visibility(False)
                    
#                     active = status['active']
#                     failed = status['failed']
                    
#                     batch = ctx.batch_service.get_batch_session(state.batch_id)
#                     count = len(batch.get('items', [])) if batch else 0
                    
#                     if active > 0:
#                         status_label.set_text(f'⏳ Processing {active} files... ({count} added)')
#                         upload_btn.set_text(f'Processing {active}...')
#                     elif failed > 0:
#                         status_label.set_text(f'! {count} added, {failed} failed')
#                         upload_btn.set_text('Upload Files')
#                         upload_btn.enable()
#                     else:
#                         status_label.set_text(f'OK {count} files in batch')
#                         upload_btn.set_text('Upload Files')
#                         upload_btn.enable()
#                 except:
#                     pass
            
#             ui.timer(1.0, update_status)


# # In create_control_panels function, add status display:

# # def create_control_panels(ctx, state, components):
# #     """Create upload and processing control panels."""
    
# #     upload_manager = BatchUploadManager(ctx, state, components)
    
# #     with ui.row().classes('gap-4 w-full'):
# #         # Upload section with status
# #         with ui.card().classes('flex-1 p-4'):
# #             with ui.row().classes('items-center justify-between mb-3'):
# #                 ui.label('Add Files').classes('font-semibold')
                
# #                 # ✅ Status indicator
# #                 status_label = ui.label('Ready').classes('text-sm text-gray-600')
            
# #             # Upload widget
# #             upload_widget = ui.upload(
# #                 on_upload=upload_manager.handle_upload,
# #                 multiple=True,
# #                 auto_upload=True,
# #                 label='Drop files here or click to browse'
# #             ).props('accept=".xlsx,.xls,.csv" color="primary"').classes('w-full')
            
# #             # ✅ Status monitor
# #             def update_status():
# #                 try:
# #                     status = upload_manager.get_status()
# #                     active = status['active']
# #                     failed = status['failed']
                    
# #                     if active > 0:
# #                         status_label.set_text(f'Processing {active} files...')
# #                         status_label.classes('text-blue-600 font-medium', remove='text-gray-600 text-red-600 text-green-600')
# #                     elif failed > 0:
# #                         status_label.set_text(f'{failed} failed - click retry')
# #                         status_label.classes('text-red-600 font-medium', remove='text-gray-600 text-blue-600 text-green-600')
# #                     else:
# #                         batch = ctx.batch_service.get_batch_session(state.batch_id)
# #                         count = len(batch.get('items', [])) if batch else 0
# #                         status_label.set_text(f'{count} files in batch')
# #                         status_label.classes('text-green-600', remove='text-gray-600 text-blue-600 text-red-600')
# #                 except:
# #                     pass
            
# #             ui.timer(1.0, update_status)  # Update every second
            
# #             # ✅ Retry button
# #             with ui.row().classes('mt-2 gap-2'):
# #                 ui.button('Retry Failed', icon='refresh',
# #                     on_click=lambda: asyncio.create_task(
# #                         upload_manager.retry_failed(context.client)  # ✅ Pass client
# #                     )
# #                 ).props('flat dense color=red').bind_visibility_from(
# #                     upload_manager, 'failed_uploads', lambda x: len(x) > 0
# #                 )

# # def create_control_panels(ctx, state, components):
# #     """Create upload and processing control panels with fixed upload handling."""
    
# #     # Create upload manager
# #     upload_manager = BatchUploadManager(ctx, state, components)
    
# #     with ui.row().classes('gap-4 w-full'):
# #         # # Export section
# #         # with ui.card().classes('flex-1 p-4'):
# #         #     ui.label('Export Results').classes('font-semibold mb-3')
            
# #         #     def export_to_excel():
# #         #         if not state.batch_id:
# #         #             ui.notify('No batch session', type='warning')
# #         #             return
                
# #         #         try:
# #         #             from app.services.export_service import ExportService
# #         #             from datetime import datetime
# #         #             from pathlib import Path
                    
# #         #             export_service = ExportService(ctx.batch_service)
# #         #             downloads = Path.home() / 'Downloads'
                    
# #         #             # Create filename with batch name if available
# #         #             batch = ctx.batch_service.get_batch_session(state.batch_id)
# #         #             batch_name = batch.get('name', 'batch') if batch else 'batch'
# #         #             safe_name = "".join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in batch_name)
                    
# #         #             output_path = export_service.export_batch_to_excel(
# #         #                 state.batch_id,
# #         #                 downloads / f"{safe_name}_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
# #         #             )
                    
# #         #             ui.notify(f'Exported to {output_path.name}', type='positive', timeout=5)
                    
# #         #             # Try to open file location
# #         #             import os
# #         #             import platform
# #         #             if platform.system() == 'Windows':
# #         #                 os.startfile(output_path.parent)
# #         #             elif platform.system() == 'Darwin':  # macOS
# #         #                 os.system(f'open "{output_path.parent}"')
# #         #             else:  # Linux
# #         #                 os.system(f'xdg-open "{output_path.parent}"')
                    
# #         #         except Exception as e:
# #         #             print(f"Export error: {e}")
# #         #             traceback.print_exc()
# #         #             ui.notify(f'Export failed: {str(e)}', type='negative')
            
# #         #     ui.button('Export to Excel', icon='download',
# #         #         on_click=export_to_excel
# #         #     ).props('unelevated').classes('w-full bg-green-600')
            
# #         #     # Export options
# #         #     with ui.column().classes('gap-2 mt-3'):
# #         #         export_complete_only = ui.checkbox('Complete files only', value=True)
# #         #         include_details = ui.checkbox('Include detailed results', value=False)

# #         # Upload section with improved UI
# #         with ui.card().classes('flex-1 p-4'):
# #             ui.label('Add Files').classes('font-semibold mb-3')
            
# #             # Main upload widget
# #             upload_widget = ui.upload(
# #                 on_upload=upload_manager.handle_upload,
# #                 multiple=True,
# #                 auto_upload=True,
# #                 label='Drop files here or click to browse'
# #             ).props('accept=".xlsx,.xls,.csv" color="primary"').classes('w-full')
            
# #             # File counter
# #             with ui.row().classes('mt-2 items-center gap-2'):
# #                 ui.icon('description').classes('text-gray-500')
# #                 file_count_label = ui.label('0 files in batch').classes('text-sm text-gray-600')
            
# #             # Update file count periodically
# #             def update_file_count():
# #                 try:
# #                     batch = ctx.batch_service.get_batch_session(state.batch_id)
# #                     if batch:
# #                         count = len(batch.get('items', []))
# #                         file_count_label.set_text(f'{count} file{"s" if count != 1 else ""} in batch')
# #                 except:
# #                     pass
            
# #             ui.timer(2.0, update_file_count)











#         # # Processing section
#         # with ui.card().classes('flex-1 p-4'):
#         #     ui.label('Processing Settings').classes('font-semibold mb-3')
            
#         #     workers_slider = ui.slider(
#         #         min=1, max=8, value=4, step=1
#         #     ).props('label-always')
#         #     ui.label('Parallel Workers').classes('text-sm text-gray-600 mb-3')
            
#         #     async def run_all_pending():
#         #         if not state.batch_id:
#         #             ui.notify('No batch session', type='warning')
#         #             return
                
#         #         try:
#         #             # Get pending count
#         #             batch = ctx.batch_service.get_batch_session(state.batch_id)
#         #             pending_count = sum(1 for item in batch.get('items', []) 
#         #                               if item.get('status') == 'pending')
                    
#         #             if pending_count == 0:
#         #                 ui.notify('No pending files to process', type='info')
#         #                 return
                    
#         #             ui.notify(f'Processing {pending_count} files...', type='info')
                    
#         #             results = await run_batch_processing(
#         #                 ctx, state, workers_slider.value
#         #             )
                    
#         #             print(f"DEBUG: Results type: {type(results)}")
#         #             if results:
#         #                 print(f"DEBUG: First result: {results[0]}")
#         #                 print(f"DEBUG: First result type: {type(results[0])}")

#         #             # Refresh all components
#         #             refresh_all(components)
                    
#         #             # Show results
#         #             # success_count = sum(1 for r in results if r.get('status') == 'complete')
#         #             # error_count = sum(1 for r in results if r.get('status') == 'error')
#         #             success_count = sum(1 for r in results if r[2] is None)  # error is None = success
#         #             error_count = sum(1 for r in results if r[2] is not None)  # error exists = failure
                    
#         #             if error_count > 0:
#         #                 ui.notify(f'Processed: {success_count} successful, {error_count} errors', 
#         #                         type='warning', timeout=5)
#         #             else:
#         #                 ui.notify(f'Successfully processed {success_count} files', 
#         #                         type='positive', timeout=5)
                        
#         #         except Exception as e:
#         #             print(f"Processing error: {e}")
#         #             traceback.print_exc()
#         #             ui.notify(f'Processing failed: {str(e)}', type='negative')
            
#         #     async def run_selected():
#         #         if not state.selected_items:
#         #             ui.notify('No files selected', type='warning')
#         #             return
                
#         #         try:
#         #             # Mark selected items as pending
#         #             for item_id in state.selected_items:
#         #                 ctx.batch_service.update_item_status(state.batch_id, item_id, 'pending')
                    
#         #             ui.notify(f'Processing {len(state.selected_items)} selected files...', type='info')
                    
#         #             # Run processing
#         #             results = await run_batch_processing(
#         #                 ctx, state, workers_slider.value
#         #             )
                    
#         #             # Clear selection after processing
#         #             state.selected_items.clear()
#         #             refresh_all(components)
                    
#         #             # Show results
#         #             success_count = sum(1 for r in results if r.get('status') == 'complete')
#         #             if success_count > 0:
#         #                 ui.notify(f'Successfully processed {success_count} files', type='positive')
                        
#         #         except Exception as e:
#         #             print(f"Selected processing error: {e}")
#         #             ui.notify(f'Processing failed: {str(e)}', type='negative')
            
#         #     with ui.row().classes('gap-2 w-full'):
#         #         ui.button('Run All Pending', icon='play_arrow',
#         #             on_click=run_all_pending
#         #         ).props('unelevated').classes('w-full bg-green-600')
                
#         #         ui.button('Run Selected', icon='play_circle_outline',
#         #             on_click=run_selected
#         #         ).props('unelevated').classes('w-full bg-blue-600')


# def refresh_all(components):
#     """Refresh all components safely."""
#     try:
#         components['stats'].refresh()
#         components['table'].refresh()
#         components['bulk_edit'].refresh()
#     except RuntimeError:
#         pass  # Ignore client deleted errors

# def setup_smart_refresh(ctx, state, components):
#     """Only refresh during active processing."""
    
#     def check_and_refresh():
#         try:
#             batch = ctx.batch_service.get_batch_session(state.batch_id)
#             if batch:
#                 items = batch.get('items', [])
#                 # Only refresh if actively processing
#                 if any(i['status'] == 'processing' for i in items):
#                     refresh_all(components)
#         except RuntimeError:
#             pass  # Ignore client errors
    
#     # Check every 3 seconds only for processing status
#     ui.timer(3.0, check_and_refresh)





































































































# # app/screens/batch/batch_screen.py
# import asyncio
# from nicegui import ui, context, app
# from .state import BatchScreenState
# from .components import (
#     BatchTable, BulkEditPanel, StatsPanel,
#     show_batch_browser, create_new_batch_dialog
# )
# from .utils import run_batch_processing, handle_file_upload
# from app.services.export_service import ExportService
# from datetime import datetime
# import json 
# import traceback
# import numpy as np
# from app.screens.components.cleanliness_prefetch import prefetch_cleanliness_if_needed
# import tempfile
# from pathlib import Path
# from app.screens.utils import run_auto_corrosion

# class BatchUploadManager:
#     """Simplified upload manager that processes files immediately."""
    
#     def __init__(self, ctx, state, components):
#         self.ctx = ctx
#         self.state = state
#         self.components = components
#         # self.upload_queue = asyncio.Queue()
#         # self.processing = False
#         # # Start background processor
#         # asyncio.create_task(self._process_uploads())
#         self.active_uploads = set()  # Track in-progress uploads
#         self.failed_uploads = []     # Track failures for retry
#         self.db_semaphore = asyncio.Semaphore(5)
#         # self.client_id = context.client.id if context.client else None
#         # self.locked_batch_id = None
#         self.client = context.client  # Store entire client object
#         self.client_id = context.client.id if context.client else None
#         self.locked_batch_id = None

#         # Add refresh debouncing
#         # self._refresh_scheduled = False
#         # self._last_refresh_time = 0

#     # def _schedule_refresh(self):
#     #     """Schedule a debounced UI refresh."""
#     #     if self._refresh_scheduled:
#     #         return  # Already scheduled
        
#     #     self._refresh_scheduled = True
        
#     #     async def do_refresh():
#     #         await asyncio.sleep(0.5)  # Wait for more files to complete
#     #         self._refresh_scheduled = False
            
#     #         if self._is_client_valid():
#     #             try:
#     #                 with self.client:
#     #                     self.components['stats'].refresh()
#     #                     self.components['table'].refresh()
#     #                     self.components['bulk_edit'].refresh()
#     #             except Exception as e:
#     #                 print(f"Debounced refresh failed: {e}")
        
#     #     asyncio.create_task(do_refresh())
            
#     def _is_client_valid(self):
#         """Check if client is still valid without triggering warnings."""
#         try:
#             # Check if client exists and is not deleted
#             if not self.client:
#                 return False
            
#             # Check internal deleted flag (NiceGUI sets this)
#             if hasattr(self.client, '_deleted') and self.client._deleted:
#                 return False
            
#             # Check if client is still in the global clients
#             from nicegui import core
#             if hasattr(core, 'clients'):
#                 return self.client in core.clients.values()
            
#             return True
#         except:
#             return False
    
#     async def _process_uploads(self):
#         """Background task to process uploads sequentially."""
#         while True:
#             try:
#                 # Wait for next upload
#                 file_data = await self.upload_queue.get()
                
#                 if file_data and self.state.batch_id:
#                     await self._add_single_file(file_data)
                    
#             except Exception as e:
#                 print(f"Upload processor error: {e}")
#                 traceback.print_exc()
    
#     async def _add_single_file(self, file_data):
#         """Add a single file to the batch."""
#         try:
#             filename = file_data['name']
#             content = file_data['content']
            
#             # Log what we're adding
#             print(f"Adding file: {filename}, content size: {len(content) if content else 0} bytes")
            
#             # Add single file - NOT as a list
#             try:
#                 # Try adding as a single file first
#                 item_id = self.ctx.batch_service.add_file_to_batch(
#                     self.state.batch_id, 
#                     filename,
#                     content
#                 )
#                 print(f"Successfully added {filename} with ID: {item_id}")
#             except AttributeError:
#                 # Fallback to list method if single method doesn't exist
#                 item_ids = self.ctx.batch_service.add_files_to_batch(
#                     self.state.batch_id, 
#                     [(filename, content)]  # Single item list
#                 )
#                 print(f"Successfully added {filename} with IDs: {item_ids}")
            
#             # Refresh UI - wrapped in try/except for disconnected clients
#             try:
#                 await asyncio.sleep(0.1)  # Small delay for UI update
#                 self.components['stats'].refresh()
#                 self.components['table'].refresh()
#                 self.components['bulk_edit'].refresh()
#                 ui.notify(f'Added {filename}', type='positive', timeout=2)
#             except RuntimeError:
#                 pass  # Client disconnected
                
#         except Exception as e:
#             error_msg = f"Failed to add {file_data.get('name', 'file')}: {str(e)}"
#             print(error_msg)
#             traceback.print_exc()
            
#             # Try to show error in UI
#             try:
#                 ui.notify(error_msg, type='negative', timeout=5)
#             except:
#                 pass
    
    

#     def handle_upload(self, e):
#         """Handle upload immediately - with batch ID validation."""
#         try:
#             if not e:
#                 return
            
#             # ✅ Lock in client storage
#             lock_key = f'upload_lock_{self.client_id}'
            
#             if lock_key not in app.storage.client or app.storage.client[lock_key] is None:
#                 current_batch = app.storage.client.get('current_batch_id', self.state.batch_id)
#                 app.storage.client[lock_key] = current_batch
#                 self.locked_batch_id = current_batch
#                 print(f" LOCKED batch ID: {self.locked_batch_id} (client: {self.client_id})")
#             else:
#                 self.locked_batch_id = app.storage.client[lock_key]
            
#             # ✅ Validate we're still on the same batch
#             if self.state.batch_id != self.locked_batch_id:
#                 print(f" WARNING: Batch ID changed from {self.locked_batch_id} to {self.state.batch_id}")
#                 ui.notify(
#                     f'Batch changed during upload! Files may go to wrong batch.',
#                     type='warning',
#                     timeout=5000
#                 )
#                 # Use the locked batch ID
#                 target_batch_id = self.locked_batch_id
#             else:
#                 target_batch_id = self.locked_batch_id
            
#             # Read content immediately
#             try:
#                 content = e.content.read() if hasattr(e.content, 'read') else e.content
#             except Exception as read_error:
#                 print(f"Failed to read file {e.name}: {read_error}")
#                 return
            
#             filename = e.name
            
#             if not content:
#                 print(f"Empty file skipped: {filename}")
#                 return
            
#             upload_id = f"{filename}_{id(content)}"
#             if upload_id in self.active_uploads:
#                 return
            
#             self.active_uploads.add(upload_id)
            
#             # ✅ Pass the LOCKED batch ID to background task
#             asyncio.create_task(
#                 self._process_file_background(filename, content, upload_id, target_batch_id)
#             )
            
#             print(f"OK Queued for processing: {filename} -> batch {target_batch_id}")
            
#         except Exception as ex:
#             print(f"Upload handler error for {e.name if e else 'unknown'}: {ex}")
#             traceback.print_exc()
    
#     def handle_upload_from_staged(self, file_data: dict):
#         """Handle upload from staged file data (no NiceGUI event object)."""
#         try:
#             if self.locked_batch_id is None:
#                 self.locked_batch_id = self.state.batch_id
#                 print(f" LOCKED batch ID: {self.locked_batch_id} (client: {self.client_id})")

#             # # Lock batch on first upload
#             # if self.locked_batch_id is None:
#             #     self.locked_batch_id = self.state.batch_id
#             #     print(f" LOCKED batch ID: {self.locked_batch_id}")
            
#             filename = file_data['name']
#             content = file_data['content']
            
#             if not content:
#                 print(f"Empty file skipped: {filename}")
#                 return
            
#             upload_id = f"{filename}_{id(content)}"
#             if upload_id in self.active_uploads:
#                 return
            
#             self.active_uploads.add(upload_id)
            
#             # Process in background
#             asyncio.create_task(
#                 self._process_file_background(filename, content, upload_id, self.locked_batch_id)
#             )
            
#             print(f"OK Queued for processing: {filename} -> batch {self.locked_batch_id}")
            
#         except Exception as ex:
#             print(f"Upload handler error for {file_data.get('name', 'unknown')}: {ex}")
#             traceback.print_exc()

#     async def _process_file_background(self, filename: str, content: bytes, upload_id: str, batch_id: str):
#         """
#         Process file with EXPLICIT batch_id parameter.
#         This prevents using wrong batch if state changes.
#         """
#         max_retries = 3
#         retry_delay = 1.0
        
#         # ✅ Validate batch still exists
#         batch = self.ctx.batch_service.get_batch_session(batch_id)
#         if not batch:
#             print(f" ERROR: Batch {batch_id} not found! Cannot add {filename}")
#             ui.notify(f'Batch {batch_id} not found - cannot add {filename}', type='negative')
#             self.active_uploads.discard(upload_id)
#             return
        
#         print(f"Processing {filename} for batch {batch_id} (name: {batch.get('name', 'unknown')})")
        
#         for attempt in range(max_retries):
#             try:
#                 print(f"Processing {filename} (attempt {attempt + 1}/{max_retries}) -> batch {batch_id}")
                
#                 async with self.db_semaphore:
#                     # ✅ Use explicit batch_id, not self.state.batch_id
#                     item_ids = await asyncio.to_thread(
#                         self._add_file_sync,
#                         batch_id,  # ✅ Pass locked batch_id
#                         filename,
#                         content
#                     )
                
#                 if item_ids and len(item_ids) > 0:
#                     print(f" Successfully added {filename} with ID: {item_ids[0]} to batch {batch_id}")
                    
#                     # Only refresh if still on same batch
#                     # try:
#                     #     if self.client and self.state.batch_id == batch_id:
#                     #         with self.client:
#                     #             self.components['stats'].refresh()
#                     #             self.components['table'].refresh()
#                     #             self.components['bulk_edit'].refresh()
#                     #             ui.notify(f'OK {filename}', type='positive', timeout=1)
#                     #     elif self.state.batch_id != batch_id:
#                     #         print(f"! Skipping UI refresh - user switched batches")
#                     if self._is_client_valid() and self.state.batch_id == batch_id:
#                         try:
#                             with self.client:
#                                 self.components['stats'].refresh()
#                                 self.components['table'].refresh()
#                                 self.components['bulk_edit'].refresh()
#                                 ui.notify(f' {filename}', type='positive', timeout=1)
#                         except Exception as e:
#                             print(f"Note: UI refresh failed for {filename} (but file was added)")
#                     elif not self._is_client_valid():
#                         print(f"Note: Skipping UI refresh for {filename} - client no longer valid")
                    
#                     self.active_uploads.discard(upload_id)
                    
#                     # ✅ Unlock when all uploads complete
#                     if len(self.active_uploads) == 0:
#                         self.locked_batch_id = None
#                         print(f" UNLOCKED batch ID (all uploads complete)")
                        
#                         # ✅ Final refresh - only if client still valid
#                         if self._is_client_valid():
#                             try:
#                                 with self.client:
#                                     self.components['stats'].refresh()
#                                     self.components['table'].refresh()
#                                     self.components['bulk_edit'].refresh()
#                             except Exception:
#                                 pass
                    
#                     return
#                 else:
#                     raise Exception("add_files_to_batch returned empty list")
                
#             except Exception as e:
#                 error_msg = str(e)
#                 print(f"Attempt {attempt + 1} failed for {filename}: {error_msg}")
                
#                 if attempt < max_retries - 1:
#                     if "FOREIGN KEY" in error_msg:
#                         await asyncio.sleep(3.0)
#                     else:
#                         await asyncio.sleep(retry_delay * (2 ** attempt))
#                 else:
#                     print(f" FAILED after {max_retries} attempts: {filename}")
#                     self.failed_uploads.append({
#                         'filename': filename,
#                         'error': error_msg,
#                         'content': content,
#                         'batch_id': batch_id  # ✅ Store which batch this should go to
#                     })
                    
#                     try:
#                         ui.notify(f'Failed: {filename}', type='negative', timeout=5)
#                     except:
#                         pass
        
#         self.active_uploads.discard(upload_id)
        
#         # ✅ Unlock when all uploads complete
#         if len(self.active_uploads) == 0:
#             self.locked_batch_id = None
#             print(f" UNLOCKED batch ID (all uploads complete)")
    
#     def _add_file_sync(self, batch_id: str, filename: str, content: bytes) -> list:
#         """
#         Synchronous file addition with EXPLICIT batch_id.
#         """
#         try:
#             # ✅ Double-check batch exists before adding
#             batch = self.ctx.batch_service.get_batch_session(batch_id)
#             if not batch:
#                 raise ValueError(f"Batch {batch_id} does not exist!")
            
#             result = self.ctx.batch_service.add_files_to_batch(
#                 batch_id,  # ✅ Use explicit parameter
#                 [(filename, content)]
#             )
            
#             return result if result else []
                
#         except Exception as e:
#             print(f"_add_file_sync error for {filename} -> batch {batch_id}: {e}")
#             traceback.print_exc()
#             raise
    
#     def get_status(self):
#         """Get current upload status."""
#         from nicegui import app
        
#         lock_key = f'upload_lock_{self.client_id}'
#         locked = app.storage.client.get(lock_key) if lock_key in app.storage.client else None
        
#         return {
#             'active': len(self.active_uploads),
#             'failed': len(self.failed_uploads),
#             'locked_batch_id': locked or self.locked_batch_id
#         }
    
#     async def retry_failed(self, client):
#         """Retry all failed uploads to their original batch."""
#         if not self.failed_uploads:
#             try:
#                 with client:
#                     ui.notify('No failed uploads to retry', type='info')
#             except:
#                 pass
#             return
        
#         failed_copy = self.failed_uploads.copy()
#         self.failed_uploads.clear()
        
#         try:
#             with client:
#                 ui.notify(f'Retrying {len(failed_copy)} failed uploads...', type='info')
#         except:
#             pass
        
#         for item in failed_copy:
#             upload_id = f"{item['filename']}_retry"
#             self.active_uploads.add(upload_id)
            
#             # ✅ Use the original batch_id from failed upload
#             original_batch_id = item.get('batch_id', self.state.batch_id)
            
#             asyncio.create_task(
#                 self._process_file_background(
#                     item['filename'],
#                     item['content'],
#                     upload_id,
#                     original_batch_id  #  Retry to correct batch
#                 )
#             )

# def batch_screen(ctx, batch_id=None):
#     """Main batch processing screen - organized and optimized."""
    
#     # # Add styles
#     # ui.add_head_html('''
#     # <style>
#     # .batch-container {
#     #     # max-width: 1600px;
#     #     min-width: 1330px;
#     #     margin: 0 auto;
#     # }

#     # @keyframes fadeIn {
#     # from { opacity: 0; transform: translateY(-10px); }
#     # to { opacity: 1; transform: translateY(0); }
#     # }
#     # @keyframes fadeOut {
#     #     from { opacity: 1; transform: translateY(0); }
#     #     to { opacity: 0; transform: translateY(-10px); }
#     # }
#     # .animate-in { animation: fadeIn 0.3s ease-out; }
#     # .animate-out { animation: fadeOut 0.3s ease-out; }
#     # .fade-in { animation: fadeIn 0.3s ease-out; }
#     # .fade-out { animation: fadeOut 0.3s ease-out; }
                        
#     # </style>
#     # ''')

#     ui.add_head_html('''
#     <style>
#     /* Reset body/html margins */
#     html, body {
#         margin: 0 !important;
#         padding: 0 !important;
#     }

#     /* NiceGUI main container reset */
#     .nicegui-content {
#         padding: 0 !important;
#         margin: 0 !important;
#     }

#     .q-page {
#         padding: 0 !important;
#     }

#     html, body, 
#     .q-layout, 
#     .q-page-container, 
#     .q-page,
#     .nicegui-content,
#     .q-drawer-container,
#     .q-layout__section--marginal {
#         overflow: visible !important;
#         overflow-x: clip !important;
#     }

#     /* Make the specific card sticky */
#     .batch-sticky-toolbar {
#         position: sticky !important;
#         top: 64px !important;  /* Below header */
#         z-index: 100 !important;
#         background: white !important;
#     }

#     .batch-container {
#         min-width: 1330px;
#         margin: 0 auto;
#     }

#     /* Fixed width table container */
#     .batch-table-container {
#         min-height: 400px;
#         width: 1400px;
#     }

#     /* Compact cells */
#     .batch-table-container .q-table th,
#     .batch-table-container .q-table td {
#         padding: 6px 10px !important;
#     }

#     /* Fade animation */
#     @keyframes fadeIn {
#         from { opacity: 0; }
#         to { opacity: 1; }
#     }

#     .fade-in {
#         animation: fadeIn 0.15s ease-out;
#     }

#     /* Dashboard-matching toolbar styles */
#     .batch-toolbar {
#         background: white;
#         border: 1px solid #e2e8f0;
#         border-radius: 12px;
#         padding: 0.75rem 1.25rem;
#     }

#     .batch-toolbar-btn {
#         display: inline-flex;
#         align-items: center;
#         justify-content: center;
#         gap: 6px;
#         padding: 8px 16px;
#         border-radius: 8px;
#         font-size: 0.8125rem;
#         font-weight: 500;
#         cursor: pointer;
#         transition: all 0.15s ease;
#         border: none;
#         background: transparent;
#         color: #64748b;
#     }

#     .batch-toolbar-btn:hover {
#         background: #f1f5f9;
#         color: #0f172a;
#     }

#     .batch-toolbar-btn.primary {
#         background: #0f172a;
#         color: white;
#     }

#     .batch-toolbar-btn.primary:hover {
#         background: #1e293b;
#     }

#     .batch-toolbar-btn.danger {
#         color: #ef4444;
#     }

#     .batch-toolbar-btn.danger:hover {
#         background: #fef2f2;
#     }

#     .batch-toolbar-icon-btn {
#         display: flex;
#         align-items: center;
#         justify-content: center;
#         width: 36px;
#         height: 36px;
#         color: #64748b;
#         background: transparent;
#         border: none;
#         border-radius: 8px;
#         cursor: pointer;
#         transition: all 0.15s;
#     }

#     .batch-toolbar-icon-btn:hover {
#         background: #f1f5f9;
#         color: #0f172a;
#     }

#     .batch-toolbar-icon-btn.orange:hover {
#         background: #fff7ed;
#         color: #f97316;
#     }

#     .batch-toolbar-icon-btn.red:hover {
#         background: #fef2f2;
#         color: #ef4444;
#     }

#     .batch-toolbar-divider {
#         width: 1px;
#         height: 24px;
#         background: #e2e8f0;
#         margin: 0 4px;
#     }

#     /* Status pills - softer than chips */
#     .status-pill {
#         display: inline-flex;
#         align-items: center;
#         padding: 4px 10px;
#         border-radius: 6px;
#         font-size: 0.6875rem;
#         font-weight: 600;
#         text-transform: uppercase;
#         letter-spacing: 0.025em;
#     }

#     .status-pill.complete {
#         background: #dcfce7;
#         color: #166534;
#     }

#     .status-pill.processing {
#         background: #dbeafe;
#         color: #1d4ed8;
#     }

#     .status-pill.pending {
#         background: #ffedd5;
#         color: #c2410c;
#     }

#     .status-pill.error {
#         background: #fee2e2;
#         color: #dc2626;
#     }

#     /* Action buttons - subtle */
#     .action-btn {
#         display: flex;
#         align-items: center;
#         justify-content: center;
#         width: 32px;
#         height: 32px;
#         border-radius: 6px;
#         color: #94a3b8;
#         background: transparent;
#         border: none;
#         cursor: pointer;
#         transition: all 0.15s;
#     }

#     .action-btn:hover {
#         background: #f1f5f9;
#         color: #475569;
#     }

#     .action-btn.view:hover {
#         background: #eef2ff;
#         color: #6366f1;
#     }

#     .action-btn.info:hover {
#         background: #f0f9ff;
#         color: #0ea5e9;
#     }

#     .action-btn.delete:hover {
#         background: #fef2f2;
#         color: #ef4444;
#     }

#     </style>
#     ''')
    
#     ui.add_head_html("""
#         <script src="https://unpkg.com/gsap@3.12.5/dist/gsap.min.js"></script>
#         <script src="https://unpkg.com/gsap@3.12.5/dist/Draggable.min.js"></script>
#     """)

#     ui.add_body_html("""
#         <script>
#             function initDraggableClass() {
#                 Draggable.create(".draggable", {
#                     type: "x,y",
#                     dragClickables: false,
#                     allowEventDefault: true,
#                     bounds: "body"
#                 });
#             };
#             window.addEventListener("DOMContentLoaded", (event) => {
#                 gsap.registerPlugin(Draggable);
#                 initDraggableClass();
#             });
#         </script>
#     """)

#     # # Initialize or update state
    
#     if 'batch_screen_state' not in app.storage.client:
#         app.storage.client['batch_screen_state'] = BatchScreenState()

#     state = app.storage.client['batch_screen_state']

#     # Initialize/update batch_id for this tab
#     if batch_id and batch_id != state.batch_id:
#         state.reset(batch_id)
#         app.storage.client['current_batch_id'] = batch_id
#     elif batch_id is None and 'current_batch_id' in app.storage.client:
#         # Restore from client storage
#         state.batch_id = app.storage.client['current_batch_id']

#     # Load batch data
#     batch = None
#     if state.batch_id:
#         batch = ctx.batch_service.get_batch_session(state.batch_id)
    
            
#     # Create component references
#     components = {}
   
#     async def compress_selected_grids(ctx, components, client):  #  Add client parameter
#         """Compress grids for all selected files - with operation lock."""
        
#         if not state.selected_items:
#             ui.notify('No files selected', type='warning')
#             return
        
#         # Check if already running
#         if hasattr(state, 'compression_running') and state.compression_running:
#             ui.notify('Compression already in progress', type='warning')
#             return
        
#         batch = ctx.batch_service.get_batch_session(state.batch_id)
#         if not batch:
#             return
        
#         results = {
#             'success': [],
#             'skipped_not_csv': [],
#             'skipped_compressed': [],
#             'errors': []
#         }
        
#         # Set lock flag
#         state.compression_running = True
        
#         # ✅ Use the captured client context
#         with client:
#             with ui.dialog().props('persistent') as progress_dialog, ui.card():
#                 ui.label('Compressing Grids...').classes('text-lg font-semibold mb-4')
#                 progress_label = ui.label('Preparing...')

#                 with ui.linear_progress(value=0, show_value=False, size='2em').props('instant-feedback') as progress_bar:
#                     percentage_label = ui.label('0%').classes('text-lg text-white font-bold absolute-center')
                
#                 with ui.row().classes('items-center gap-2 mt-2'):
#                     ui.icon('lock', size='sm').classes('text-orange-600')
#                     ui.label('Operation in progress - please wait').classes('text-sm text-gray-600')
                
#                 count_label = ui.label('0 / 0').classes('text-sm text-gray-500 mt-2')
        
#         progress_dialog.open()
        
#         try:
#             total = len(state.selected_items)
#             processed = 0
            
#             for item_id in state.selected_items:
#                 item = next((i for i in batch['items'] if i['id'] == item_id), None)
#                 if not item:
#                     continue
                
#                 filename = item['filename']
#                 processed += 1
                
#                 # Update progress
#                 progress_value = processed / total
#                 progress_bar.set_value(progress_value)
#                 percentage_label.set_text(f'{progress_value * 100:.0f}%')  # Shows "33%" inside the bar
#                 count_label.set_text(f'{processed} / {total}')

#                 progress_label.set_text(f'Processing: {filename}')
#                 # progress_bar.set_value((processed / total) * 100) 
#                 # count_label.set_text(f'{processed} / {total}')
#                 # count_label.set_text(f'{processed} / {total}')
#                 # progress_bar.set_value(processed / total)
#                 await asyncio.sleep(0.1)
                
#                 try:
#                     if not filename.lower().endswith('.csv'):
#                         results['skipped_not_csv'].append({
#                             'file': filename,
#                             'reason': 'Not a CSV file'
#                         })
#                         continue
                    
#                     if ctx.batch_service.is_item_compressed(state.batch_id, item_id):
#                         results['skipped_compressed'].append({
#                             'file': filename,
#                             'reason': 'Already compressed'
#                         })
#                         continue
                    
#                     dataset_id = item['dataset_id']
#                     dataset = ctx.datasets.get(dataset_id)
#                     original_size = f"{dataset.df.shape[0]}×{dataset.df.shape[1]}"
                    
#                     # Run compression in background thread
#                     new_hash, pipe_type = await asyncio.to_thread(
#                         ctx.datasets.compress_dataset,
#                         dataset_id
#                     )
                    
#                     dataset = ctx.datasets.get(dataset_id)
#                     compressed_size = f"{dataset.df.shape[0]}×{dataset.df.shape[1]}"
                    
#                     ctx.batch_service.mark_item_compressed(
#                         state.batch_id, 
#                         item_id,
#                         original_size,
#                         compressed_size
#                     )
                    
#                     if item['status'] in ['complete', 'error']:
#                         ctx.batch_service.update_item_status(state.batch_id, item_id, 'pending')
                    
#                     results['success'].append({
#                         'file': filename,
#                         'pipe_type': pipe_type,
#                         'original': original_size,
#                         'compressed': compressed_size
#                     })
                    
#                 except Exception as e:
#                     results['errors'].append({
#                         'file': filename,
#                         'error': str(e)
#                     })
#                     traceback.print_exc()
            
#             progress_label.set_text('Compression complete!')
#             progress_bar.set_value(1.0)
#             await asyncio.sleep(0.5)
            
#         finally:
#             state.compression_running = False
#             progress_dialog.close()
        
#         show_compression_summary(results, client)
#         refresh_all(components)


#     def show_compression_summary(results,client):
#         """Show summary dialog with professional centered design."""
#         success_count = len(results['success'])
#         skip_csv_count = len(results['skipped_not_csv'])
#         skip_compressed_count = len(results['skipped_compressed'])
#         error_count = len(results['errors'])

#         with client:
#             with ui.dialog() as dialog, ui.card().classes('w-[700px]'):
#                 # Header with close button
#                 with ui.row().classes('items-center justify-between w-full mb-6'):
#                     ui.label('Compression Results').classes('text-xl font-semibold')
#                     ui.button(icon='close', on_click=dialog.close).props('flat round dense')
                
#                 # ✅ Centered summary statistics in a ROW (not grid)
#                 with ui.row().classes('justify-center gap-4 mb-6 w-full'):
#                     if success_count > 0:
#                         with ui.card().classes('p-4 bg-green-50 border border-green-200 min-w-[140px]'):
#                             with ui.column().classes('items-center gap-2'):
#                                 ui.icon('check_circle', size='40px').classes('text-green-600')
#                                 ui.label(str(success_count)).classes('text-3xl font-bold text-green-700')
#                                 ui.label('Compressed').classes('text-sm text-green-600 font-medium')
                    
#                     if skip_csv_count > 0:
#                         with ui.card().classes('p-4 bg-blue-50 border border-blue-200 min-w-[140px]'):
#                             with ui.column().classes('items-center gap-2'):
#                                 ui.icon('description', size='40px').classes('text-blue-600')
#                                 ui.label(str(skip_csv_count)).classes('text-3xl font-bold text-blue-700')
#                                 ui.label('Non-CSV').classes('text-sm text-blue-600 font-medium')
                    
#                     if skip_compressed_count > 0:
#                         with ui.card().classes('p-4 bg-gray-50 border border-gray-200 min-w-[140px]'):
#                             with ui.column().classes('items-center gap-2'):
#                                 ui.icon('done_all', size='40px').classes('text-gray-600')
#                                 ui.label(str(skip_compressed_count)).classes('text-3xl font-bold text-gray-700')
#                                 ui.label('Already Done').classes('text-sm text-gray-600 font-medium')
                    
#                     if error_count > 0:
#                         with ui.card().classes('p-4 bg-red-50 border border-red-200 min-w-[140px]'):
#                             with ui.column().classes('items-center gap-2'):
#                                 ui.icon('error', size='40px').classes('text-red-600')
#                                 ui.label(str(error_count)).classes('text-3xl font-bold text-red-700')
#                                 ui.label('Errors').classes('text-sm text-red-600 font-medium')
                
#                 ui.separator().classes('mb-4')
                
#                 # Tabs with better styling
#                 with ui.tabs().classes('w-full bg-gray-50 rounded-lg') as tabs:
#                     success_tab = ui.tab('Compressed', icon='check_circle')
#                     skipped_tab = ui.tab('Skipped', icon='info')
#                     errors_tab = ui.tab('Errors', icon='error')
                
#                 with ui.tab_panels(tabs, value=success_tab).classes('w-full min-h-[300px]'):
#                     # ✅ Success panel with better layout
#                     with ui.tab_panel(success_tab).classes('p-4'):
#                         if results['success']:
#                             with ui.column().classes('gap-3 max-h-[350px] overflow-y-auto'):
#                                 for item in results['success']:
#                                     with ui.card().classes('w-full p-4 bg-white border border-green-200 hover:shadow-md transition-shadow'):
#                                         with ui.row().classes('items-center justify-between w-full gap-4'):
#                                             # Left side - file info
#                                             with ui.row().classes('items-center gap-3 flex-grow'):
#                                                 ui.icon('check_circle', size='24px').classes('text-green-600')
#                                                 with ui.column().classes('gap-0.5'):
#                                                     ui.label(item['file']).classes('font-semibold text-gray-800')
#                                                     ui.label(f"Type: {item['pipe_type']}").classes('text-xs text-gray-500')
                                            
#                                             # Right side - compression info
#                                             with ui.column().classes('items-end gap-1'):
#                                                 with ui.row().classes('items-center gap-2 bg-green-50 px-3 py-1 rounded'):
#                                                     ui.label(item['original']).classes('text-sm font-mono text-gray-700')
#                                                     ui.icon('arrow_forward', size='16px').classes('text-green-600')
#                                                     ui.label(item['compressed']).classes('text-sm font-mono text-green-700 font-bold')
                                                
#                                                 # Reduction percentage
#                                                 try:
#                                                     orig_rows, orig_cols = map(int, item['original'].split('×'))
#                                                     comp_rows, comp_cols = map(int, item['compressed'].split('×'))
#                                                     reduction = (1 - (comp_rows * comp_cols) / (orig_rows * orig_cols)) * 100
#                                                     ui.label(f'↓ {reduction:.0f}% smaller').classes('text-xs text-green-600 font-medium')
#                                                 except:
#                                                     pass
#                         else:
#                             # ✅ Better empty state
#                             with ui.column().classes('items-center justify-center py-16 w-full'):
#                                 ui.icon('check_circle_outline', size='64px').classes('text-gray-300 mb-3')
#                                 ui.label('No files were compressed').classes('text-lg text-gray-500')
#                                 ui.label('All selected files were already compressed or skipped').classes('text-sm text-gray-400 mt-1')
                    
#                     # ✅ Skipped panel
#                     with ui.tab_panel(skipped_tab).classes('p-4'):
#                         all_skipped = results['skipped_not_csv'] + results['skipped_compressed']
#                         if all_skipped:
#                             with ui.column().classes('gap-3 max-h-[350px] overflow-y-auto'):
#                                 for item in all_skipped:
#                                     with ui.card().classes('w-full p-4 bg-white border border-gray-200'):
#                                         with ui.row().classes('items-center gap-3'):
#                                             ui.icon('info', size='24px').classes('text-gray-600')
#                                             with ui.column().classes('gap-0.5 flex-grow'):
#                                                 ui.label(item['file']).classes('font-semibold text-gray-800')
#                                                 ui.label(item['reason']).classes('text-sm text-gray-600')
#                         else:
#                             with ui.column().classes('items-center justify-center py-16 w-full'):
#                                 ui.icon('done_all', size='64px').classes('text-gray-300 mb-3')
#                                 ui.label('No files were skipped').classes('text-lg text-gray-500')
                    
#                     # ✅ Errors panel
#                     with ui.tab_panel(errors_tab).classes('p-4'):
#                         if results['errors']:
#                             with ui.column().classes('gap-3 max-h-[350px] overflow-y-auto'):
#                                 for item in results['errors']:
#                                     with ui.card().classes('w-full p-4 bg-white border border-red-200'):
#                                         with ui.row().classes('items-start gap-3'):
#                                             ui.icon('error', size='24px').classes('text-red-600 mt-0.5')
#                                             with ui.column().classes('gap-1 flex-grow'):
#                                                 ui.label(item['file']).classes('font-semibold text-gray-800')
#                                                 with ui.card().classes('bg-red-50 p-2 mt-1 border-l-4 border-red-400'):
#                                                     ui.label(item['error']).classes('text-sm text-red-700 font-mono')
#                         else:
#                             with ui.column().classes('items-center justify-center py-16 w-full'):
#                                 ui.icon('check_circle', size='64px').classes('text-gray-300 mb-3')
#                                 ui.label('No errors occurred').classes('text-lg text-gray-500')
#                                 ui.label('All operations completed successfully').classes('text-sm text-gray-400 mt-1')
            
#             dialog.open()
            

#     async def run_all_pending():
#         """Run all pending files."""
#         if not state.batch_id:
#             ui.notify('No batch session', type='warning')
#             return
        
#         try:
#             batch = ctx.batch_service.get_batch_session(state.batch_id)
#             pending_count = sum(1 for item in batch.get('items', []) 
#                             if item.get('status') == 'pending')
            
#             if pending_count == 0:
#                 ui.notify('No pending files to process', type='info')
#                 return
            
#             # No workers param - auto-tuned
#             results = await run_batch_processing(ctx, state)
            
#             refresh_all(components)
            
#             success_count = sum(1 for r in results if r[2] is None)
#             error_count = sum(1 for r in results if r[2] is not None)
            
#             if error_count > 0:
#                 ui.notify(f'Processed: {success_count} successful, {error_count} errors', 
#                         type='warning', timeout=5)
#             else:
#                 ui.notify(f'OK Successfully processed {success_count} files', 
#                         type='positive', timeout=5)
                
#         except Exception as e:
#             print(f"Processing error: {e}")
#             traceback.print_exc()
#             ui.notify(f'Processing failed: {str(e)}', type='negative')

#     async def run_selected():
#         """Run selected files."""
#         if not state.selected_items:
#             ui.notify('No files selected', type='warning')
#             return
        
#         try:
#             for item_id in state.selected_items:
#                 ctx.batch_service.update_item_status(state.batch_id, item_id, 'pending')
            
#             # No workers param - auto-tuned  
#             results = await run_batch_processing(ctx, state)
            
#             state.selected_items.clear()
#             refresh_all(components)
            
#             success_count = sum(1 for r in results if r[2] is None)
#             if success_count > 0:
#                 ui.notify(f'OK Successfully processed {success_count} files', type='positive')
                
#         except Exception as e:
#             print(f"Selected processing error: {e}")
#             ui.notify(f'Processing failed: {str(e)}', type='negative')

#     def delete_selected_items():
#         """Delete multiple selected items."""
#         if not state.selected_items:
#             ui.notify('No files selected', type='warning')
#             return
        
#         count = len(state.selected_items)
        
#         with ui.dialog() as dialog, ui.card().classes('w-[350px]'):
#             with ui.column().classes('gap-4 p-2'):
#                 with ui.row().classes('items-center gap-3'):
#                     ui.icon('warning', size='24px').classes('text-red-500')
#                     ui.label(f'Delete {count} files?').classes('text-lg font-semibold')
                
#                 ui.label('This action cannot be undone.').classes('text-sm text-gray-600')
                
#                 with ui.row().classes('justify-end gap-2 mt-2 w-full'):
#                     ui.button('Cancel', on_click=dialog.close).props('flat')
                    
#                     def confirm_delete():
#                         deleted = 0
#                         for item_id in list(state.selected_items):
#                             try:
#                                 batch = ctx.batch_service.get_batch_session(state.batch_id)
#                                 item = next((i for i in batch.get('items', []) if i['id'] == item_id), None)
#                                 dataset_id = item.get('dataset_id') if item else None
                                
#                                 ctx.batch_service.remove_batch_item(state.batch_id, item_id)
                                
#                                 if dataset_id:
#                                     ctx.cleanliness_cache.invalidate(dataset_id)
                                
#                                 deleted += 1
#                             except Exception as e:
#                                 print(f"Failed to delete {item_id}: {e}")
                        
#                         state.selected_items.clear()
#                         state.selection_epoch += 1
#                         dialog.close()
#                         ui.notify(f'Deleted {deleted} files', type='positive')
#                         refresh_all(components)
                    
#                     ui.button('Delete', icon='delete', on_click=confirm_delete).props(
#                         'unelevated color=red'
#                     )
        
#         dialog.open()
                
#     # Build UI
#     # create_header(ctx, batch, state)
#     import_dialog = create_header(ctx, batch, state)
    
#     # Main content area
#     with ui.column().classes('w-full min-h-screen bg-gray-50'):
#         with ui.element('div').classes('batch-container py-6 px-4'):
            
#             # Check for empty state
#             if not state.batch_id:
#                 # show_empty_state(ctx)
#                 show_empty_state(ctx, import_dialog)
#                 return
            
#             # Stats panel
#             stats_container = ui.row().classes('gap-4 mb-6 w-full')
#             components['stats'] = StatsPanel(ctx, state, stats_container)
#             components['stats'].refresh()
            
#             # with ui.column().classes('w-full').style(' max-width: 1600px; margin: 0 auto'):

#             # Main table card
#             # with ui.card().classes('w-full mb-6 p-4'):
#             with ui.element('div').classes('w-full mb-6 '):
                
#                 # Main table section - single unified card
#                 with ui.card().classes('w-full mb-4 p-4 batch-sticky-toolbar'):
#                     with ui.row().classes('items-center gap-4 w-full justify-between'):
#                         # Left side - main controls
#                         with ui.row().classes('items-center gap-4'):
#                             ui.label('Batch Files').classes('text-lg font-semibold text-gray-900')
                            
#                             # Refresh button
#                             ui.button(icon='refresh').props('flat round dense').on(
#                                 'click', lambda: refresh_all(components)
#                             ).tooltip('Refresh')
                            
#                             ui.separator().props('vertical')
            
#                             # ADD FILES - New button that opens dialog
#                             add_files_btn = ui.button('Add Files', icon='add').props(
#                                 'flat dense color=primary'
#                             ).tooltip('Add files to batch')
                            
#                             ui.separator().props('vertical')

#                             ui.button(icon='calculate').props('flat dense').tooltip(
#                                 'Auto-calculate corrosion rate from grid data'
#                             ).on('click', lambda: asyncio.create_task(
#                                 run_auto_corrosion(ctx, state, components, context.client)
#                             ))
#                             ui.label('Auto-Corrosion').classes('text-sm text-gray-600')

                            
#                             # Store button reference
#                             compress_btn = ui.button(icon='compress').props('flat dense color=orange').tooltip(
#                                 'Compress selected file grid (MT: 164->64, CK: 60->45, BR: 53->45)'
#                             ).on('click', lambda: asyncio.create_task(
#                                 compress_selected_grids(ctx, components, context.client)  # ✅ Pass client
#                             ))

#                             ui.label('Compress').classes('text-sm text-orange-600')

#                             # Timer for button state
#                             def update_compress_button():
#                                 if hasattr(state, 'compression_running') and state.compression_running:
#                                     compress_btn.disable()
#                                 else:
#                                     compress_btn.enable()

#                             ui.timer(0.5, update_compress_button)
                                                        
#                             ui.separator().props('vertical')

#                             # View toggle
#                             # toggle = ui.toggle(
#                             #     ['inputs', 'results', 'cleanliness'], 
#                             #     value=state.view_mode
#                             # ).props('dense')
#                             toggle = ui.toggle(
#                                 {
#                                     'inputs': ' Inputs',
#                                     'results': ' Results', 
#                                     'cleanliness': ' Quality'
#                                 },
#                                 value=state.view_mode
#                             ).props('spread no-caps dense ').classes('w-80')
                            
                           
                        
#                         # Right side - Export button
#                         with ui.row().classes('items-center gap-2'):
#                             def export_to_excel():
#                                 if not state.batch_id:
#                                     ui.notify('No batch session', type='warning')
#                                     return
                                
#                                 try:
#                                     from app.services.export_service import ExportService
#                                     from datetime import datetime
#                                     from pathlib import Path
                                    
#                                     # export_service = ExportService(ctx.batch_service)
#                                     export_service = ExportService(ctx.batch_service, ctx.datasets, ctx.cleanliness_cache)
#                                     downloads = Path.home() / 'Downloads'
                                    
#                                     batch = ctx.batch_service.get_batch_session(state.batch_id)
#                                     batch_name = batch.get('name', 'batch') if batch else 'batch'
#                                     safe_name = "".join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in batch_name)
                                    
#                                     output_path = export_service.export_batch_to_excel(
#                                         state.batch_id,
#                                         downloads / f"{safe_name}_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
#                                     )
                                    
#                                     ui.notify(f'OK Exported to {output_path.name}', type='positive', timeout=5)
                                    
#                                     # Open file location
#                                     import os
#                                     import platform
#                                     if platform.system() == 'Windows':
#                                         os.startfile(output_path.parent)
#                                     elif platform.system() == 'Darwin':
#                                         os.system(f'open "{output_path.parent}"')
#                                     else:
#                                         os.system(f'xdg-open "{output_path.parent}"')
                                    
#                                 except Exception as e:
#                                     print(f"Export error: {e}")
#                                     import traceback
#                                     traceback.print_exc()
#                                     ui.notify(f'Export failed: {str(e)}', type='negative')
                            
#                             ui.button('Export to Excel', icon='download', on_click=export_to_excel).props('outline color=green')
#                             # ui.button('Share Package', icon='ios_share', on_click=export_package).props('outline color=indigo')
#                     # # Table container
#                     # table_container = ui.element('div')
                        
#                 # Table container
#                 # table_container = ui.element('div')
#                 table_container = ui.element('div').classes('batch-table-container')

#                 # with ui.element('div').classes('fixed bottom-6 right-6 z-50 draggable'):  # <- Added 'draggable' class
#                 #     with ui.card().classes('shadow-2xl p-3'):
#                 #         with ui.column().classes('items-center gap-2'):
#                 #             # Drag handle
#                 #             with ui.row().classes('items-center justify-center gap-2 w-full'):
#                 #                 ui.icon('drag_indicator', size='sm').classes('text-gray-400')
                            
#                 #             # Workers knob
#                 #             workers_knob = ui.knob(
#                 #                 value=4, 
#                 #                 min=1, 
#                 #                 max=8, 
#                 #                 step=1,
#                 #                 show_value=True,
#                 #                 color='primary'
#                 #             ).props('size="60px"').tooltip('Parallel Workers')
                            
#                 #             ui.label('Workers').classes('text-xs text-gray-600')
                            
#                 #             # FAB
#                 #             with ui.fab('play_arrow', color='green', direction='down'):
#                 #                 ui.fab_action('playlist_play', on_click=run_all_pending).props('label="Pending"')
#                 #                 ui.fab_action('play_circle_outline', on_click=run_selected).props('label="Selected"')

#                 # with ui.element('div').classes('fixed bottom-6 right-6 z-50'):
#                 #     with ui.column().classes('items-center gap-2'):
#                 #         with ui.fab('play_arrow', color='green'):
#                 #             ui.fab_action('playlist_play', on_click=run_all_pending).props('label="All Pending"')
#                 #             ui.fab_action('check_circle', on_click=run_selected).props('label="Selected Only"')

#                 # with ui.element('div').classes('fixed bottom-6 right-6 z-50 draggable'):  # <- Added 'draggable' class
#                 with ui.element('div').classes('fixed z-50 draggable').style('top: 25.5%; right: 18.5%'):
#                     with ui.card().classes('shadow-2xl p-3'):
#                         with ui.column().classes('items-center gap-2'):
#                             # Drag handle
#                             with ui.row().classes('items-center justify-center gap-2 w-full'):
#                                 ui.icon('drag_indicator', size='sm').classes('text-gray-400')
                            
#                             import multiprocessing
#                             max_possible_workers = max(2, multiprocessing.cpu_count() - 1)

#                             # Workers knob
#                             workers_knob = ui.knob(
#                                 value=0, 
#                                 min=0, 
#                                 max=max_possible_workers, 
#                                 step=1,
#                                 show_value=True,
#                                 color='primary'
#                             ).props('size="60px" readonly').tooltip(f'Active Workers (max: {max_possible_workers})')
                            
#                             ui.label('Workers').classes('text-xs text-gray-600')
                            
#                             # FAB
#                             with ui.fab('play_arrow', color='green', direction='down'):
#                                 ui.fab_action('playlist_play', on_click=run_all_pending).props('label="Pending"')
#                                 ui.fab_action('play_circle_outline', on_click=run_selected).props('label="Selected"')

#                         def update_worker_display():
#                             try:
#                                 active_count = ctx.parallel_executor.get_active_worker_count()
#                                 workers_knob.set_value(active_count)
                                
#                                 if active_count > 0:
#                                     workers_knob.props('color=green')
#                                 else:
#                                     workers_knob.props('color=grey')
#                             except Exception:
#                                 workers_knob.set_value(0)
#                                 workers_knob.props('color=grey')
                        
#                         ui.timer(0.5, update_worker_display)

#                 # Reinitialize draggable after a short delay to ensure element is rendered
#                 ui.timer(0.5, lambda: ui.run_javascript('initDraggableClass();'), once=True)
                
            
                                
#             # Bulk edit panel
#             # bulk_edit_container = ui.element('div').classes('mb-6')
#             bulk_edit_container = ui.element('div').classes('mb-6 batch-table-container')
#             components['bulk_edit'] = BulkEditPanel(ctx, state, bulk_edit_container)
            
#             # Initialize table
#             components['table'] = BatchTable(ctx, state, table_container)
#             components['table'].on_data_change = lambda: refresh_all(components)
#             components['add_files_btn'] = add_files_btn
#             # Setup event handlers
#             setup_event_handlers(ctx, state, components, toggle)
            
#             # Initial refresh
#             refresh_all(components)
            
#             # Processing controls
#             create_control_panels(ctx, state, components)
            
#             # Smart refresh timer - only when processing
#             setup_smart_refresh(ctx, state, components)


# def create_header(ctx, batch, state):
#     """Create header section."""
#     async def handle_import(e):
#         from app.services.sharing_service import SharingService
#         try:
#             content = e.content.read() if hasattr(e.content, 'read') else e.content
#             tmp = Path(tempfile.mktemp(suffix='.corr'))
#             tmp.write_bytes(content)
#             sharing = SharingService(ctx)
#             result = sharing.import_package(tmp)
#             tmp.unlink(missing_ok=True)
#             import_dialog.close()
#             ui.notify(f"Imported: {result['name']} ({result.get('items_imported', 0)} items)", type='positive')
#             ui.navigate.to(f'/corrosion/lml/batch/{result["batch_id"]}')
#         except Exception as ex:
#             ui.notify(f'Import failed: {ex}', type='negative')    

#     def export_package():
#         if not state.batch_id:
#             ui.notify('No batch loaded', type='warning')
#             return
#         try:
#             from app.services.sharing_service import SharingService
#             sharing = SharingService(ctx)
#             zip_path = sharing.export_batch(state.batch_id, Path.home() / 'Downloads')
#             size_kb = zip_path.stat().st_size / 1024
#             ui.notify(f'Exported: {zip_path.name} ({size_kb:.0f} KB)', type='positive')
#             import platform, os
#             if platform.system() == 'Windows':
#                 os.startfile(zip_path.parent)
#             elif platform.system() == 'Darwin':
#                 os.system(f'open "{zip_path.parent}"')
#             else:
#                 os.system(f'xdg-open "{zip_path.parent}"')
#         except Exception as e:
#             ui.notify(f'Export failed: {e}', type='negative')
            
#     with ui.header().classes('bg-white shadow-sm border-b'):
#         with ui.row().classes('w-full items-center justify-between px-6'):
#             with ui.row().classes('items-center gap-3'):
#                 ui.button(icon='arrow_back', on_click=lambda: ui.navigate.to('/')).props('flat round')
#                 ui.icon('batch_prediction').classes('text-2xl text-indigo-600')
#                 ui.label('Batch Processing').classes('text-xl font-bold text-gray-900')
#                 if batch:
#                     ui.label(f'- {batch["name"]}').classes('text-xl text-indigo-600')
            
#             with ui.row().classes('gap-2'):
                

#                 with ui.dialog() as import_dialog, ui.card().classes('w-96 p-6'):
#                     with ui.column().classes('w-full items-center gap-4'):
#                         # ui.icon('file_upload', size='2rem').classes('text-indigo-500')
#                         ui.label('Import Batch Package').classes('text-lg font-semibold')
#                         ui.upload(
#                             label='Select .corr file',
#                             auto_upload=True,
#                             on_upload=handle_import,
#                             max_files=1,
#                         ).props('accept=".corr,.zip" flat bordered').classes('w-full')
#                         ui.button('Cancel', on_click=import_dialog.close).props('flat color=grey')

#                 ui.button('Browse', icon='folder_open',
#                     on_click=lambda: show_batch_browser(
#                         ctx,
#                         lambda bid: ui.navigate.to(f'/corrosion/lml/batch/{bid}'),
#                         current_batch_id=state.batch_id
#                     )
#                 ).props('flat')

#                 ui.button('New Batch', icon='add_circle',
#                     on_click=lambda: create_new_batch_dialog(
#                         ctx,
#                         lambda bid: ui.navigate.to(f'/corrosion/lml/batch/{bid}')
#                     )
#                 ).props('unelevated').classes('bg-indigo-600')

#                 with ui.button(icon='more_vert').props('flat round dense'):
#                     with ui.menu():
#                         ui.menu_item('Import Package', on_click=import_dialog.open)
#                         if state.batch_id:
#                             ui.menu_item('Export Package', on_click=export_package)

#     return import_dialog


# def show_empty_state(ctx,import_dialog):
#     """Show empty state when no batch selected."""
#     with ui.column().classes('items-center justify-center py-24'):
#         ui.icon('batch_prediction').classes('text-6xl text-gray-300 mb-4')
#         ui.label('No Batch Session Active').classes('text-2xl text-gray-600 mb-2')
#         ui.label('Create a new batch or browse existing ones').classes('text-gray-500 mb-6')
        
#         with ui.row().classes('gap-3'):
#             ui.button('Create New Batch', icon='add',
#                 on_click=lambda: create_new_batch_dialog(
#                     ctx,
#                     lambda bid: ui.navigate.to(f'/corrosion/lml/batch/{bid}')
#                 )
#             ).props('unelevated').classes('bg-indigo-600')
            
#             ui.button('Browse Existing', icon='folder_open',
#                 on_click=lambda: show_batch_browser(
#                     ctx,
#                     lambda bid: ui.navigate.to(f'/corrosion/lml/batch/{bid}')
#                 )
#             ).props('outline')

#             ui.button('Import Package', icon='file_upload',
#                 on_click=import_dialog.open
#             ).props('outline')


# # def setup_event_handlers(ctx, state, components, toggle, select_all_btn, clear_selection_btn):
# def setup_event_handlers(ctx, state, components, toggle):
#     """Setup all event handlers with proper initialization."""
    

#     client = context.client

#     async def on_view_change(e):
#         # Format with dict: e.args = ['results', {'value': 'results', 'label': ' Results'}]
#         # Format with list: e.args = [1, {'value': 1, 'label': 'results'}]
        
#         if isinstance(e.args, list) and len(e.args) >= 2 and isinstance(e.args[1], dict):
#             # Use 'value' (the key) not 'label' (the display text)
#             value = e.args[1].get('value')
            
#             # If value is an index (list toggle), convert to string
#             if isinstance(value, int):
#                 modes = ['inputs', 'results', 'cleanliness']
#                 value = modes[value] if value < len(modes) else None
#         else:
#             value = e.args
        
#         # Validate it's a valid view mode
#         valid_modes = ['inputs', 'results', 'cleanliness']
#         if value not in valid_modes:
#             print(f"WARNING: Invalid view mode '{value}', ignoring")
#             return
        
#         state.view_mode = value
        
#         # Refresh table for the new view mode
#         components['table'].refresh(on_selection_change=on_selection_change)
        
#         # If cleanliness view, start background calculation
#         if value == 'cleanliness':
#             from app.screens.components.cleanliness_prefetch import prefetch_cleanliness_if_needed
            
#             def refresh_table():
#                 if state.view_mode == 'cleanliness':
#                     components['table'].refresh(on_selection_change=on_selection_change)
            
#             asyncio.create_task(
#                 prefetch_cleanliness_if_needed(
#                     ctx, 
#                     state.batch_id,
#                     client,
#                     state,
#                     on_complete=refresh_table,
#                     table_refresh=refresh_table
#                 )
#             )
    
#     def on_selection_change(item_id):
#         # Toggle selection
#         state.toggle_selection(item_id)
#         # Always refresh bulk edit panel
#         components['bulk_edit'].refresh()
    
    
#     # Store refresh callback in state for bulk edit to use
#     state.refresh_callback = lambda: refresh_all(components)
    
#     # Bind toggle handler
#     toggle.on('update:model-value', on_view_change)
    
#     # Initial table setup with selection handler
#     components['table'].refresh(on_selection_change=on_selection_change)
    
#     # Initial bulk edit refresh to ensure it's ready
#     components['bulk_edit'].refresh()



# # def create_control_panels(ctx, state, components):
# #     """Create upload with non-blocking file capture."""
    
# #     from nicegui import app, context
    
# #     upload_manager = BatchUploadManager(ctx, state, components)
# #     staged_files = []
# #     upload_timer = None  # ✅ Debounce timer
    
# #     # ✅ Store client reference at creation time
# #     client = context.client
    
# #     with ui.row().classes('gap-4 w-full'):
# #         with ui.card().classes('flex-1 p-4'):
# #             ui.label('Add Files').classes('font-semibold text-lg mb-2')
            
# #             # Batch lock indicator
# #             lock_label = ui.label('').classes('text-xs text-orange-600 mb-2')
# #             lock_label.set_visibility(False)
            
# #             # File counter
# #             file_list_label = ui.label('No files selected').classes('text-sm text-gray-500 mt-2')
            
# #             # Progress indicator
# #             with ui.row().classes('items-center gap-2 w-full').style('display: none') as progress_row:
# #                 ui.spinner(size='sm', color='primary')
# #                 progress_label = ui.label('')
            
# #             # ✅ Upload ALL staged files (called after debounce delay)
# #             async def start_all_uploads():
# #                 """Upload all staged files in one batch."""
# #                 nonlocal upload_timer
                
# #                 try:
# #                     with client:
# #                         progress_row.style('display: none')
                        
# #                         if not staged_files:
# #                             file_list_label.set_text('No files selected')
# #                             return
                        
# #                         total = len(staged_files)
# #                         file_list_label.set_text(f'Uploading {total} files...')
                    
# #                     print(f"Starting upload of {total} files...")
                    
# #                     # Queue ALL files for upload at once
# #                     for file_data in staged_files:
# #                         upload_manager.handle_upload_from_staged(file_data)
                    
# #                     # Clear staging
# #                     staged_files.clear()
# #                     upload_timer = None
                    
# #                     # Notify
# #                     with client:
# #                         ui.notify(f'OK Queued {total} files for upload', type='positive')
                        
# #                 except Exception as ex:
# #                     print(f"start_all_uploads error: {ex}")
# #                     import traceback
# #                     traceback.print_exc()
            
# #             # ✅ Async file staging with debounce timer
# #             async def on_upload(e):
# #                 """Async file staging - prevents UI freeze."""
# #                 nonlocal upload_timer
                
# #                 try:
# #                     with client:
# #                         # Show progress
# #                         if len(staged_files) == 0:
# #                             progress_row.style('display: flex')
                    
# #                     # Read file content
# #                     content = e.content.read() if hasattr(e.content, 'read') else e.content
                    
# #                     if content:
# #                         staged_files.append({'name': e.name, 'content': content})
                        
# #                         # Update UI
# #                         with client:
# #                             progress_label.set_text(f'Reading files...')
# #                             file_list_label.set_text(f'{len(staged_files)} files read')
                        
# #                         # ✅ Cancel existing timer and start new one
# #                         # This creates a "debounce" - we wait 1 second after the LAST file
# #                         if upload_timer:
# #                             upload_timer.cancel()
                        
# #                         # Start new timer - if no more files come in 1 second, upload everything
# #                         upload_timer = asyncio.create_task(debounce_upload())
                        
# #                         # Yield control to UI thread
# #                         await asyncio.sleep(0)
                        
# #                 except Exception as ex:
# #                     print(f"Failed to stage {e.name}: {ex}")
# #                     try:
# #                         with client:
# #                             ui.notify(f'Failed to read {e.name}', type='warning')
# #                     except:
# #                         pass
            
# #             # ✅ Debounce helper - wait 1 second after last file
# #             async def debounce_upload():
# #                 """Wait 1 second, then upload if no more files arrive."""
# #                 await asyncio.sleep(1.0)  # Wait 1 second
# #                 print(f"Debounce timer expired, uploading {len(staged_files)} files")
# #                 await start_all_uploads()
            
# #             # ✅ Upload widget
# #             upload_widget = ui.upload(
# #                 on_upload=on_upload,
# #                 multiple=True,
# #                 auto_upload=True,
# #                 on_rejected=lambda: ui.notify('Some files were rejected', type='warning')
# #             ).props('accept=".xlsx,.xls,.csv"').style('display: none')
            
# #             # ✅ SINGLE BUTTON
# #             with ui.row().classes('gap-2 mt-3 w-full'):
# #                 def trigger_file_picker():
# #                     nonlocal upload_timer
# #                     staged_files.clear()
# #                     if upload_timer:
# #                         upload_timer.cancel()
# #                         upload_timer = None
# #                     with client:
# #                         progress_row.style('display: none')
# #                         file_list_label.set_text('Opening file picker...')
# #                     upload_widget.reset()
# #                     # Trigger the native file picker
# #                     ui.run_javascript(f'''
# #                         document.querySelector('input[type="file"][accept*=".csv"]').click();
# #                     ''')
                
# #                 ui.button(
# #                     'Select & Upload Files', 
# #                     icon='upload_file',
# #                     on_click=trigger_file_picker
# #                 ).props('color=primary size=lg').classes('flex-1')
            
# #             # Status panel
# #             with ui.card().classes('w-full p-3 bg-gray-50 mt-3'):
# #                 status_label = ui.label('Ready').classes('text-sm font-medium mb-2')
                
# #                 with ui.column().classes('w-full gap-1').style('display: none') as progress_container:
# #                     with ui.row().classes('items-center gap-2 w-full'):
# #                         with ui.linear_progress(value=0, show_value=False, size='1.5em').props('instant-feedback') as progress_bar:
# #                             progress_bar.classes('flex-1')
# #                         progress_text = ui.label('0%').classes('text-xs font-bold min-w-[3rem] text-right')
# #                     detail_label = ui.label('').classes('text-xs text-gray-600')
            
# #             def update_status():
# #                 try:
# #                     status = upload_manager.get_status()
# #                     locked = status.get('locked_batch_id')
                    
# #                     if locked:
# #                         batch = ctx.batch_service.get_batch_session(locked)
# #                         if batch:
# #                             lock_label.set_text(f' Uploading to: {batch.get("name", "unknown")}')
# #                             lock_label.set_visibility(True)
# #                     else:
# #                         lock_label.set_visibility(False)
                    
# #                     active = status['active']
# #                     failed = status['failed']
                    
# #                     batch = ctx.batch_service.get_batch_session(state.batch_id)
# #                     count = len(batch.get('items', [])) if batch else 0
                    
# #                     if active > 0:
# #                         if not hasattr(update_status, 'peak_active'):
# #                             update_status.peak_active = active
# #                             update_status.completed = 0
                        
# #                         if active > update_status.peak_active:
# #                             update_status.peak_active = active
                        
# #                         current_completed = update_status.peak_active - active
# #                         if current_completed > update_status.completed:
# #                             update_status.completed = current_completed
                        
# #                         total_files = update_status.peak_active
# #                         progress = update_status.completed / total_files if total_files > 0 else 0
                        
# #                         progress_container.style('display: flex')
# #                         progress_bar.set_value(progress)
# #                         progress_text.set_text(f'{int(progress * 100)}%')
                        
# #                         status_label.set_text(f' Upload in Progress')
# #                         detail_label.set_text(
# #                             f'{update_status.completed}/{total_files} files added  •  '
# #                             f'{active} processing  •  '
# #                             f'{count} total in batch'
# #                         )
# #                     else:
# #                         progress_container.style('display: none')
                        
# #                         if hasattr(update_status, 'peak_active'):
# #                             del update_status.peak_active
# #                             del update_status.completed
                        
# #                         if failed > 0:
# #                             status_label.set_text(f'! Upload Complete with Errors')
# #                             detail_label.set_text(f'{count} files in batch  •  {failed} failed')
# #                             detail_label.classes('text-orange-600', remove='text-gray-600')
# #                             progress_container.style('display: flex')
# #                         else:
# #                             status_label.set_text(f'OK Ready')
# #                             detail_label.set_text(f'{count} files in batch')
# #                             detail_label.classes('text-gray-600', remove='text-orange-600')
# #                 except Exception as e:
# #                     print(f"Status update error: {e}")
            
# #             ui.timer(0.5, update_status)


# # def create_control_panels(ctx, state, components):
# #     """Upload dialog with full upload logic preserved."""
    
# #     from nicegui import app, context
    
# #     upload_manager = BatchUploadManager(ctx, state, components)
# #     staged_files = []
# #     upload_timer = None
# #     client = context.client
# #     is_uploading = False
    
# #     # async def start_all_uploads():
# #     #     """Upload all staged files in one batch."""
# #     #     nonlocal upload_timer, is_uploading
        
# #     #     try:
# #     #         if not staged_files:
# #     #             is_uploading = False
# #     #             return
            
# #     #         total = len(staged_files)
            
# #     #         with client:
# #     #             progress_label.set_text(f'Adding {total} files to batch...')
            
# #     #         print(f"Starting upload of {total} files...")
            
# #     #         # Queue ALL files for upload
# #     #         for file_data in staged_files:
# #     #             upload_manager.handle_upload_from_staged(file_data)
            
# #     #         # Clear staging
# #     #         staged_files.clear()
# #     #         upload_timer = None
# #     #         is_uploading = False
            
# #     #         with client:
# #     #             ui.notify(f'OK {total} files added to batch', type='positive')
# #     #             # Auto-close dialog
# #     #             upload_dialog.close()
                
# #     #     except Exception as ex:
# #     #         print(f"start_all_uploads error: {ex}")
# #     #         import traceback
# #     #         traceback.print_exc()
# #     #         is_uploading = False
# #     #         with client:
# #     #             show_idle_state()
# #     #             ui.notify('Upload failed', type='negative')

# #     async def start_all_uploads():
# #         """Upload all staged files in one batch."""
# #         nonlocal upload_timer, is_uploading
        
# #         try:
# #             if not staged_files:
# #                 is_uploading = False
# #                 return
            
# #             total = len(staged_files)
            
# #             with client:
# #                 progress_label.set_text(f'Adding {total} files to batch...')
            
# #             print(f"Starting upload of {total} files...")
            
# #             # Queue ALL files for upload
# #             for file_data in staged_files:
# #                 upload_manager.handle_upload_from_staged(file_data)
            
# #             # Clear staging
# #             staged_files.clear()
# #             upload_timer = None
# #             is_uploading = False
            
# #             with client:
# #                 progress_label.set_text(f'OK {total} files queued!')
# #                 ui.notify(f'OK {total} files added to batch', type='positive')
# #                 # Use timer to close - runs in proper UI context
# #                 ui.timer(0.3, lambda: upload_dialog.close(), once=True)
                
# #         except Exception as ex:
# #             print(f"start_all_uploads error: {ex}")
# #             import traceback
# #             traceback.print_exc()
# #             is_uploading = False
# #             try:
# #                 with client:
# #                     show_idle_state()
# #                     ui.notify('Upload failed', type='negative')
# #             except Exception:
# #                 pass
    
# #     async def on_upload(e):
# #         """Async file staging - prevents UI freeze."""
# #         nonlocal upload_timer, is_uploading
        
# #         try:
# #             # Show loading state on first file
# #             if not is_uploading:
# #                 is_uploading = True
# #                 with client:
# #                     show_loading_state()
            
# #             content = e.content.read() if hasattr(e.content, 'read') else e.content
            
# #             if content:
# #                 staged_files.append({'name': e.name, 'content': content})
                
# #                 with client:
# #                     progress_label.set_text(f'Reading {len(staged_files)} files...')
                
# #                 if upload_timer:
# #                     upload_timer.cancel()
                
# #                 upload_timer = asyncio.create_task(debounce_upload())
# #                 await asyncio.sleep(0)
                
# #         except Exception as ex:
# #             print(f"Failed to stage {e.name}: {ex}")
# #             try:
# #                 with client:
# #                     ui.notify(f'Failed to read {e.name}', type='warning')
# #             except:
# #                 pass
    
# #     async def debounce_upload():
# #         """Wait for files to finish streaming, then upload."""
# #         await asyncio.sleep(1.5)
# #         print(f"Debounce timer expired, uploading {len(staged_files)} files")
# #         await start_all_uploads()
    
# #     def show_idle_state():
# #         """Show the drop zone (idle state)."""
# #         idle_container.set_visibility(True)
# #         loading_container.set_visibility(False)
    
# #     def show_loading_state():
# #         """Show the loading spinner (uploading state)."""
# #         idle_container.set_visibility(False)
# #         loading_container.set_visibility(True)
    
# #     def reset_dialog():
# #         """Reset dialog state when reopening."""
# #         nonlocal is_uploading
# #         staged_files.clear()
# #         if upload_timer:
# #             upload_timer.cancel()
# #         is_uploading = False
# #         show_idle_state()
# #         progress_label.set_text('Reading files...')
    
# #     def try_close():
# #         """Attempt to close - blocked if uploading."""
# #         if is_uploading:
# #             ui.notify('Please wait...', type='warning', position='top')
# #             return
# #         upload_dialog.close()
    
# #     # Upload Dialog
# #     with ui.dialog() as upload_dialog, ui.card().classes('w-[450px]'):
# #         with ui.row().classes('items-center justify-between w-full mb-4'):
# #             ui.label('Add Files to Batch').classes('text-lg font-semibold')
# #             ui.button(icon='close', on_click=try_close).props('flat round dense')
        
# #         # Batch name indicator
# #         batch = ctx.batch_service.get_batch_session(state.batch_id)
# #         if batch:
# #             with ui.row().classes('items-center gap-2 mb-4'):
# #                 ui.icon('folder', size='sm').classes('text-indigo-500')
# #                 ui.label(f'{batch.get("name", "Batch")}').classes('text-sm text-gray-600')
        
# #         # === IDLE STATE: Drop zone ===
# #         with ui.element('div') as idle_container:
# #             with ui.upload(
# #                 on_upload=on_upload,
# #                 multiple=True,
# #                 auto_upload=True,
# #             ).props('accept=".xlsx,.xls,.csv" flat bordered').classes('w-full'):
# #                 with ui.column().classes('items-center justify-center py-10 w-full'):
# #                     ui.icon('cloud_upload', size='56px').classes('text-gray-300 mb-2')
# #                     ui.label('Drop files here').classes('text-lg text-gray-600')
# #                     ui.label('or click to browse').classes('text-sm text-gray-400')
# #                     ui.label('.csv, .xlsx, .xls').classes('text-xs text-gray-400 mt-2')
        
# #         # === LOADING STATE: Spinner + progress ===
# #         with ui.element('div') as loading_container:
# #             loading_container.set_visibility(False)
# #             with ui.column().classes('items-center justify-center py-12 w-full'):
# #                 ui.spinner('dots', size='48px', color='primary').classes('mb-4')
# #                 progress_label = ui.label('Reading files...').classes('text-gray-600')
# #                 ui.label('Please wait').classes('text-xs text-gray-400 mt-2')
    
# #     # Prevent closing by clicking outside
# #     upload_dialog.props('persistent')
    
# #     # Reset dialog when opened
# #     upload_dialog.on('show', reset_dialog)
    
# #     # Bind the button from toolbar
# #     if 'add_files_btn' in components:
# #         components['add_files_btn'].on('click', upload_dialog.open)
    
# #     # Background status indicator for when files are being processed
# #     def update_status():
# #         try:
# #             status = upload_manager.get_status()
# #             active = status['active']
# #             failed = status['failed']
            
# #             if active == 0 and hasattr(update_status, 'was_active') and update_status.was_active:
# #                 update_status.was_active = False
# #                 if failed > 0:
# #                     ui.notify(f'Upload complete with {failed} errors', type='warning')
            
# #             if active > 0:
# #                 update_status.was_active = True
                    
# #         except Exception as e:
# #             print(f"Status update error: {e}")
    
# #     ui.timer(0.5, update_status)


# def create_control_panels(ctx, state, components):
#     """Upload dialog with full upload logic preserved."""
    
#     from nicegui import app, context
    
#     upload_manager = BatchUploadManager(ctx, state, components)
#     staged_files = []
#     upload_timer = None
#     client = context.client
#     is_uploading = False
    
#     async def start_all_uploads():
#         """Upload all staged files in one batch."""
#         nonlocal upload_timer, is_uploading
        
#         try:
#             if not staged_files:
#                 is_uploading = False
#                 return
            
#             total = len(staged_files)
            
#             with client:
#                 progress_label.set_text(f'Adding {total} files to batch...')
            
#             print(f"Starting upload of {total} files...")
            
#             for file_data in staged_files:
#                 upload_manager.handle_upload_from_staged(file_data)
            
#             staged_files.clear()
#             upload_timer = None
#             is_uploading = False
            
#             with client:
#                 progress_label.set_text(f'OK {total} files queued!')
#                 ui.notify(f'OK {total} files added to batch', type='positive')
#                 ui.timer(0.3, lambda: upload_dialog.close(), once=True)
            
#         except Exception as ex:
#             print(f"start_all_uploads error: {ex}")
#             import traceback
#             traceback.print_exc()
#             is_uploading = False
#             try:
#                 with client:
#                     show_idle_state()
#                     ui.notify('Upload failed', type='negative')
#             except Exception:
#                 pass
    
#     async def on_upload(e):
#         """Async file staging - prevents UI freeze."""
#         nonlocal upload_timer, is_uploading
        
#         try:
#             if not is_uploading:
#                 is_uploading = True
#                 with client:
#                     show_loading_state()
            
#             content = e.content.read() if hasattr(e.content, 'read') else e.content
            
#             if content:
#                 staged_files.append({'name': e.name, 'content': content})
                
#                 with client:
#                     progress_label.set_text(f'Reading {len(staged_files)} files...')
                
#                 if upload_timer:
#                     upload_timer.cancel()
                
#                 upload_timer = asyncio.create_task(debounce_upload())
#                 await asyncio.sleep(0)
                
#         except Exception as ex:
#             print(f"Failed to stage {e.name}: {ex}")
#             try:
#                 with client:
#                     ui.notify(f'Failed to read {e.name}', type='warning')
#             except:
#                 pass
    
#     async def debounce_upload():
#         """Wait for files to finish streaming, then upload."""
#         await asyncio.sleep(1.5)
#         print(f"Debounce timer expired, uploading {len(staged_files)} files")
#         await start_all_uploads()
    
#     def show_idle_state():
#         """Show the drop zone (idle state)."""
#         idle_container.set_visibility(True)
#         loading_container.set_visibility(False)
    
#     def show_loading_state():
#         """Show the loading spinner (uploading state)."""
#         idle_container.set_visibility(False)
#         loading_container.set_visibility(True)
    
#     def reset_dialog():
#         """Reset dialog state when reopening."""
#         nonlocal is_uploading
#         staged_files.clear()
#         if upload_timer:
#             upload_timer.cancel()
#         is_uploading = False
#         show_idle_state()
#         progress_label.set_text('Reading files...')
    
#     def try_close():
#         """Attempt to close - blocked if uploading."""
#         if is_uploading:
#             ui.notify('Please wait...', type='warning', position='top')
#             return
#         upload_dialog.close()
    
#     # Upload Dialog
#     with ui.dialog() as upload_dialog, ui.card().classes('w-[450px] p-6'):
#         with ui.row().classes('items-center justify-between w-full mb-4'):
#             ui.label('Add Files to Batch').classes('text-lg font-semibold')
#             ui.button(icon='close', on_click=try_close).props('flat round dense')
        
#         # Batch name indicator
#         batch = ctx.batch_service.get_batch_session(state.batch_id)
#         if batch:
#             with ui.row().classes('items-center gap-2 mb-4'):
#                 ui.icon('folder', size='sm').classes('text-indigo-500')
#                 ui.label(f'{batch.get("name", "Batch")}').classes('text-sm text-gray-600')
        
#         # === IDLE STATE: Drop zone ===
#         with ui.column().classes('w-full') as idle_container:
#             with ui.element('div').classes(
#                 'w-full border-2 border-dashed border-gray-300 rounded-lg '
#                 'hover:border-primary hover:bg-blue-50 transition-colors cursor-pointer'
#             ):
#                 with ui.upload(
#                     on_upload=on_upload,
#                     multiple=True,
#                     auto_upload=True,
#                 ).props('accept=".xlsx,.xls,.csv" flat borderless').classes('w-full'):
#                     with ui.column().classes('items-center justify-center py-10 w-full'):
#                         ui.icon('cloud_upload', size='56px').classes('text-gray-300 mb-2')
#                         ui.label('Drop files here').classes('text-lg text-gray-600')
#                         ui.label('or click to browse').classes('text-sm text-gray-400')
#                         ui.label('.csv, .xlsx, .xls').classes('text-xs text-gray-400 mt-2')
        
#         # === LOADING STATE: Spinner + progress ===
#         with ui.column().classes('w-full items-center justify-center py-12') as loading_container:
#             loading_container.set_visibility(False)
#             ui.spinner('dots', size='48px', color='primary').classes('mb-4')
#             progress_label = ui.label('Reading files...').classes('text-gray-600')
#             ui.label('Please wait').classes('text-xs text-gray-400 mt-2')
    
#     # Prevent closing by clicking outside
#     upload_dialog.props('persistent')
    
#     # Reset dialog when opened
#     upload_dialog.on('show', reset_dialog)
    
#     # Bind the button from toolbar
#     if 'add_files_btn' in components:
#         components['add_files_btn'].on('click', upload_dialog.open)
    
#     # Background status indicator
#     def update_status():
#         try:
#             status = upload_manager.get_status()
#             active = status['active']
#             failed = status['failed']
            
#             if active == 0 and hasattr(update_status, 'was_active') and update_status.was_active:
#                 update_status.was_active = False
#                 if failed > 0:
#                     ui.notify(f'Upload complete with {failed} errors', type='warning')
            
#             if active > 0:
#                 update_status.was_active = True
                    
#         except Exception as e:
#             print(f"Status update error: {e}")
    
#     ui.timer(0.5, update_status)


# def refresh_all(components):
#     """Refresh all components safely."""
#     try:
#         components['stats'].refresh()
#         components['table'].refresh()
#         components['bulk_edit'].refresh()
#     except (RuntimeError, AttributeError):
#         # Client deleted - normal when user navigates away
#         pass
#     except Exception as e:
#         print(f"Refresh error: {e}")


# def setup_smart_refresh(ctx, state, components):
#     """Only refresh during active processing."""
    
#     def check_and_refresh():
#         try:
#             batch = ctx.batch_service.get_batch_session(state.batch_id)
#             if batch:
#                 items = batch.get('items', [])
#                 # Only refresh if actively processing
#                 if any(i['status'] == 'processing' for i in items):
#                     refresh_all(components)
#         except (RuntimeError, AttributeError):
#             # Client deleted - stop trying to refresh
#             pass
#         except Exception as e:
#             print(f"Smart refresh error: {e}")
    
#     # Check every 3 seconds only for processing status
#     ui.timer(3.0, check_and_refresh)






















# app/screens/batch/batch_screen.py
import asyncio
from nicegui import ui, context, app
from .state import BatchScreenState
from .components import (
    BatchTable, BulkEditPanel, StatsPanel,
    show_batch_browser, create_new_batch_dialog
)
from .utils import run_batch_processing, handle_file_upload
from app.services.export_service import ExportService
from datetime import datetime
import json 
import traceback
import numpy as np
from app.screens.components.cleanliness_prefetch import prefetch_cleanliness_if_needed
import tempfile
from pathlib import Path
from app.screens.utils import run_auto_corrosion

class BatchUploadManager:
    """Simplified upload manager that processes files immediately."""
    
    def __init__(self, ctx, state, components):
        self.ctx = ctx
        self.state = state
        self.components = components
        # self.upload_queue = asyncio.Queue()
        # self.processing = False
        # # Start background processor
        # asyncio.create_task(self._process_uploads())
        self.active_uploads = set()  # Track in-progress uploads
        self.failed_uploads = []     # Track failures for retry
        self.db_semaphore = asyncio.Semaphore(5)
        # self.client_id = context.client.id if context.client else None
        # self.locked_batch_id = None
        self.client = context.client  # Store entire client object
        self.client_id = context.client.id if context.client else None
        self.locked_batch_id = None

        # Add refresh debouncing
        # self._refresh_scheduled = False
        # self._last_refresh_time = 0

    
            
    def _is_client_valid(self):
        """Check if client is still valid without triggering warnings."""
        try:
            # Check if client exists and is not deleted
            if not self.client:
                return False
            
            # Check internal deleted flag (NiceGUI sets this)
            if hasattr(self.client, '_deleted') and self.client._deleted:
                return False
            
            # Check if client is still in the global clients
            from nicegui import core
            if hasattr(core, 'clients'):
                return self.client in core.clients.values()
            
            return True
        except:
            return False
    
    async def _process_uploads(self):
        """Background task to process uploads sequentially."""
        while True:
            try:
                # Wait for next upload
                file_data = await self.upload_queue.get()
                
                if file_data and self.state.batch_id:
                    await self._add_single_file(file_data)
                    
            except Exception as e:
                print(f"Upload processor error: {e}")
                traceback.print_exc()
    
    async def _add_single_file(self, file_data):
        """Add a single file to the batch."""
        try:
            filename = file_data['name']
            content = file_data['content']
            
            # Log what we're adding
            print(f"Adding file: {filename}, content size: {len(content) if content else 0} bytes")
            
            # Add single file - NOT as a list
            try:
                # Try adding as a single file first
                item_id = self.ctx.batch_service.add_file_to_batch(
                    self.state.batch_id, 
                    filename,
                    content
                )
                print(f"Successfully added {filename} with ID: {item_id}")
            except AttributeError:
                # Fallback to list method if single method doesn't exist
                item_ids = self.ctx.batch_service.add_files_to_batch(
                    self.state.batch_id, 
                    [(filename, content)]  # Single item list
                )
                print(f"Successfully added {filename} with IDs: {item_ids}")
            
            # Refresh UI - wrapped in try/except for disconnected clients
            try:
                await asyncio.sleep(0.1)  # Small delay for UI update
                self.components['stats'].refresh()
                self.components['table'].refresh()
                self.components['bulk_edit'].refresh()
                ui.notify(f'Added {filename}', type='positive', timeout=2)
            except RuntimeError:
                pass  # Client disconnected
                
        except Exception as e:
            error_msg = f"Failed to add {file_data.get('name', 'file')}: {str(e)}"
            print(error_msg)
            traceback.print_exc()
            
            # Try to show error in UI
            try:
                ui.notify(error_msg, type='negative', timeout=5)
            except:
                pass
    
    

    def handle_upload(self, e):
        """Handle upload immediately - with batch ID validation."""
        try:
            if not e:
                return
            
            # ✅ Lock in client storage
            lock_key = f'upload_lock_{self.client_id}'
            
            if lock_key not in app.storage.client or app.storage.client[lock_key] is None:
                current_batch = app.storage.client.get('current_batch_id', self.state.batch_id)
                app.storage.client[lock_key] = current_batch
                self.locked_batch_id = current_batch
                print(f" LOCKED batch ID: {self.locked_batch_id} (client: {self.client_id})")
            else:
                self.locked_batch_id = app.storage.client[lock_key]
            
            # ✅ Validate we're still on the same batch
            if self.state.batch_id != self.locked_batch_id:
                print(f" WARNING: Batch ID changed from {self.locked_batch_id} to {self.state.batch_id}")
                ui.notify(
                    f'Batch changed during upload! Files may go to wrong batch.',
                    type='warning',
                    timeout=5000
                )
                # Use the locked batch ID
                target_batch_id = self.locked_batch_id
            else:
                target_batch_id = self.locked_batch_id
            
            # Read content immediately
            try:
                content = e.content.read() if hasattr(e.content, 'read') else e.content
            except Exception as read_error:
                print(f"Failed to read file {e.name}: {read_error}")
                return
            
            filename = e.name
            
            if not content:
                print(f"Empty file skipped: {filename}")
                return
            
            upload_id = f"{filename}_{id(content)}"
            if upload_id in self.active_uploads:
                return
            
            self.active_uploads.add(upload_id)
            
            # ✅ Pass the LOCKED batch ID to background task
            asyncio.create_task(
                self._process_file_background(filename, content, upload_id, target_batch_id)
            )
            
            print(f"OK Queued for processing: {filename} -> batch {target_batch_id}")
            
        except Exception as ex:
            print(f"Upload handler error for {e.name if e else 'unknown'}: {ex}")
            traceback.print_exc()
    
    def handle_upload_from_staged(self, file_data: dict):
        """Handle upload from staged file data (no NiceGUI event object)."""
        try:
            import logging
            log = logging.getLogger('batch_upload')
            log.info(f"handle_upload_from_staged: {file_data['name']}")

            if self.locked_batch_id is None:
                self.locked_batch_id = self.state.batch_id
                print(f" LOCKED batch ID: {self.locked_batch_id} (client: {self.client_id})")

            # # Lock batch on first upload
            # if self.locked_batch_id is None:
            #     self.locked_batch_id = self.state.batch_id
            #     print(f" LOCKED batch ID: {self.locked_batch_id}")
            
            filename = file_data['name']
            content = file_data['content']
            
            if not content:
                print(f"Empty file skipped: {filename}")
                return
            
            upload_id = f"{filename}_{id(content)}"
            if upload_id in self.active_uploads:
                return
            
            self.active_uploads.add(upload_id)
            
            # Process in background
            asyncio.create_task(
                self._process_file_background(filename, content, upload_id, self.locked_batch_id)
            )
            
            print(f"OK Queued for processing: {filename} -> batch {self.locked_batch_id}")
            
        except Exception as ex:
            print(f"Upload handler error for {file_data.get('name', 'unknown')}: {ex}")
            traceback.print_exc()

    async def _process_file_background(self, filename: str, content: bytes, upload_id: str, batch_id: str):
        """
        Process file with EXPLICIT batch_id parameter.
        This prevents using wrong batch if state changes.
        """
        import logging
        log = logging.getLogger('batch_upload')
        log.info(f"_process_file_background START: {filename} -> batch {batch_id}")

        max_retries = 3
        retry_delay = 1.0
        
        # ✅ Validate batch still exists
        batch = self.ctx.batch_service.get_batch_session(batch_id)
        if not batch:
            log.error(f"Batch {batch_id} not found for {filename}")
            print(f" ERROR: Batch {batch_id} not found! Cannot add {filename}")
            ui.notify(f'Batch {batch_id} not found - cannot add {filename}', type='negative')
            self.active_uploads.discard(upload_id)
            return
        
        log.info(f"Batch found: {batch.get('name', 'unknown')}")

        print(f"Processing {filename} for batch {batch_id} (name: {batch.get('name', 'unknown')})")
        
        for attempt in range(max_retries):
            try:
                log.info(f"Attempt {attempt + 1}/{max_retries} for {filename}")
                print(f"Processing {filename} (attempt {attempt + 1}/{max_retries}) -> batch {batch_id}")
                
                async with self.db_semaphore:
                    # ✅ Use explicit batch_id, not self.state.batch_id
                    item_ids = await asyncio.to_thread(
                        self._add_file_sync,
                        batch_id,  # ✅ Pass locked batch_id
                        filename,
                        content
                    )
                
                if item_ids and len(item_ids) > 0:
                    print(f" Successfully added {filename} with ID: {item_ids[0]} to batch {batch_id}")
                    
                    # Only refresh if still on same batch
                    # try:
                    #     if self.client and self.state.batch_id == batch_id:
                    #         with self.client:
                    #             self.components['stats'].refresh()
                    #             self.components['table'].refresh()
                    #             self.components['bulk_edit'].refresh()
                    #             ui.notify(f'OK {filename}', type='positive', timeout=1)
                    #     elif self.state.batch_id != batch_id:
                    #         print(f"! Skipping UI refresh - user switched batches")
                    if self._is_client_valid() and self.state.batch_id == batch_id:
                        try:
                            with self.client:
                                self.components['stats'].refresh()
                                self.components['table'].refresh()
                                self.components['bulk_edit'].refresh()
                                ui.notify(f' {filename}', type='positive', timeout=1)
                        except Exception as e:
                            print(f"Note: UI refresh failed for {filename} (but file was added)")
                    elif not self._is_client_valid():
                        print(f"Note: Skipping UI refresh for {filename} - client no longer valid")
                    
                    self.active_uploads.discard(upload_id)
                    
                    # ✅ Unlock when all uploads complete
                    if len(self.active_uploads) == 0:
                        self.locked_batch_id = None
                        print(f" UNLOCKED batch ID (all uploads complete)")
                        
                        # ✅ Final refresh - only if client still valid
                        if self._is_client_valid():
                            try:
                                with self.client:
                                    self.components['stats'].refresh()
                                    self.components['table'].refresh()
                                    self.components['bulk_edit'].refresh()
                            except Exception:
                                pass
                    
                    return
                else:
                    raise Exception("add_files_to_batch returned empty list")
                
            except Exception as e:
                error_msg = str(e)
                log.error(f"Attempt {attempt + 1} failed for {filename}: {error_msg}")
                import traceback
                log.error(traceback.format_exc())
                print(f"Attempt {attempt + 1} failed for {filename}: {error_msg}")
                
                if attempt < max_retries - 1:
                    if "FOREIGN KEY" in error_msg:
                        await asyncio.sleep(3.0)
                    else:
                        await asyncio.sleep(retry_delay * (2 ** attempt))
                else:
                    print(f" FAILED after {max_retries} attempts: {filename}")
                    self.failed_uploads.append({
                        'filename': filename,
                        'error': error_msg,
                        'content': content,
                        'batch_id': batch_id  # ✅ Store which batch this should go to
                    })
                    
                    try:
                        ui.notify(f'Failed: {filename}', type='negative', timeout=5)
                    except:
                        pass
        
        self.active_uploads.discard(upload_id)
        
        # ✅ Unlock when all uploads complete
        if len(self.active_uploads) == 0:
            self.locked_batch_id = None
            print(f" UNLOCKED batch ID (all uploads complete)")
    
    def _add_file_sync(self, batch_id: str, filename: str, content: bytes) -> list:
        """
        Synchronous file addition with EXPLICIT batch_id.
        """
        try:
            import logging
            log = logging.getLogger('batch_upload')
            # ✅ Double-check batch exists before adding
            batch = self.ctx.batch_service.get_batch_session(batch_id)
            if not batch:
                raise ValueError(f"Batch {batch_id} does not exist!")
            
            log.info(f"add_file_sync: {filename}, size={len(content)}")
            print(f"DEBUG add_file_sync: {filename}, content size={len(content)}, type={type(content)}")
            print(f"DEBUG add_file_sync: first 100 bytes: {content[:100]}")

            result = self.ctx.batch_service.add_files_to_batch(
                batch_id,  # ✅ Use explicit parameter
                [(filename, content)]
            )
            
            print(f"DEBUG add_file_sync: result={result}")
            log.info(f"add_file_sync result: {result}")

            return result if result else []
                
        except Exception as e:
            print(f"_add_file_sync error for {filename} -> batch {batch_id}: {e}")
            traceback.print_exc()
            log = logging.getLogger('batch_upload')
            log.error(f"add_file_sync FAILED: {filename}: {e}")
            log.error(traceback.format_exc())
            raise
    
    def get_status(self):
        """Get current upload status."""
        from nicegui import app
        
        lock_key = f'upload_lock_{self.client_id}'
        locked = app.storage.client.get(lock_key) if lock_key in app.storage.client else None
        
        return {
            'active': len(self.active_uploads),
            'failed': len(self.failed_uploads),
            'locked_batch_id': locked or self.locked_batch_id
        }
    
    async def retry_failed(self, client):
        """Retry all failed uploads to their original batch."""
        if not self.failed_uploads:
            try:
                with client:
                    ui.notify('No failed uploads to retry', type='info')
            except:
                pass
            return
        
        failed_copy = self.failed_uploads.copy()
        self.failed_uploads.clear()
        
        try:
            with client:
                ui.notify(f'Retrying {len(failed_copy)} failed uploads...', type='info')
        except:
            pass
        
        for item in failed_copy:
            upload_id = f"{item['filename']}_retry"
            self.active_uploads.add(upload_id)
            
            # ✅ Use the original batch_id from failed upload
            original_batch_id = item.get('batch_id', self.state.batch_id)
            
            asyncio.create_task(
                self._process_file_background(
                    item['filename'],
                    item['content'],
                    upload_id,
                    original_batch_id  #  Retry to correct batch
                )
            )

def batch_screen(ctx, batch_id=None):
    """Main batch processing screen - organized and optimized."""
    
    

    ui.add_head_html('''
    <style>
    /* Reset body/html margins */
    html, body {
        margin: 0 !important;
        padding: 0 !important;
    }

    /* NiceGUI main container reset */
    .nicegui-content {
        padding: 0 !important;
        margin: 0 !important;
    }

    body, html {
        background: #f8fafc !important;
    }

    .nicegui-content {
        background: #f8fafc !important;
    }

    .q-page {
        background: #f8fafc !important;
    }

    .q-page {
        padding: 0 !important;
    }

    html, body, 
    .q-layout, 
    .q-page-container, 
    .q-page,
    .nicegui-content,
    .q-drawer-container,
    .q-layout__section--marginal {
        overflow: visible !important;
        overflow-x: clip !important;
    }

    /* Make the specific card sticky */
    .batch-sticky-toolbar {
        position: sticky !important;
        top: 0px !important;  /* Below header */
        z-index: 100 !important;
        background: white !important;
        height: 60px;
        min-height: 60px;
        max-height:60 px;
    }

    .batch-container {
        min-width: 1330px;
        margin: 0 auto;
    }

    /* Fixed width table container */
    .batch-table-container {
        min-height: 0px;
        width: 1400px;
    }

    /* Compact cells */
    .batch-table-container .q-table th,
    .batch-table-container .q-table td {
        padding: 6px 10px !important;
    }

    /* Fade animation */
    @keyframes fadeIn {
        from { opacity: 0; }
        to { opacity: 1; }
    }

    .fade-in {
        animation: fadeIn 0.15s ease-out;
    }

    /* View toggle - compact style */
    .view-toggle {
        border: 1px solid #e2e8f0 !important;
        border-radius: 6px !important;
        padding: 2px !important;
        background: transparent !important;
    }

    .view-toggle .q-btn {
        background: transparent !important;
        color: #94a3b8 !important;
        border: none !important;
        border-radius: 4px !important;
        padding: 4px 14px !important;
        font-size: 0.85rem !important;
        font-weight: 500 !important;
        text-transform: none !important;
        min-height: 28px !important;
        height: 35px !important;
        line-height: 1 !important;
        box-shadow: none !important;
    }

    .view-toggle .q-btn:hover {
        color: #64748b !important;
        background: #f8fafc !important;
    }

    /* Active state - use primary blue */
    .view-toggle .q-btn--active,
    .view-toggle .q-btn.q-btn--active,
    .view-toggle .q-btn[aria-pressed="true"],
    .view-toggle .q-btn--active.q-btn--flat {
        background: #e3f2fd !important;
        color: #1976d2 !important;
    }

    .action-btn-group .q-btn {
        min-height: 28px !important;
        height: 28px !important;
        font-size: 0.75rem !important;
        padding: 4px 12px !important;
    }

    /* Action button hover effects */
    .action-btn-view:hover {
        color: #1976d2 !important;
        background: #e3f2fd !important;
    }

    .action-btn-info:hover {
        color: #7c3aed !important;
        background: #ede9fe !important;
    }

    .action-btn-delete:hover {
        color: #dc2626 !important;
        background: #fef2f2 !important;
    }

    /* Table styling */
    .batch-table-container .q-table {
        border: 1px solid #e2e8f0;
        # border-radius: 8px;
    }

    .batch-table-container .q-table thead th {
        background: #f8fafc;
        font-weight: 600;
        font-size: 0.75rem;
        color: #64748b;
        text-transform: uppercase;
        letter-spacing: 0.025em;
    }

    .batch-table-container .q-table tbody tr:hover {
        background: #f8fafc;
    }

    </style>
    ''')
    
    ui.add_head_html("""
        <script src="https://unpkg.com/gsap@3.12.5/dist/gsap.min.js"></script>
        <script src="https://unpkg.com/gsap@3.12.5/dist/Draggable.min.js"></script>
    """)

    ui.add_body_html("""
        <script>
            function initDraggableClass() {
                Draggable.create(".draggable", {
                    type: "x,y",
                    dragClickables: false,
                    allowEventDefault: true,
                    bounds: "body"
                });
            };
            window.addEventListener("DOMContentLoaded", (event) => {
                gsap.registerPlugin(Draggable);
                initDraggableClass();
            });
        </script>
    """)

    # # Initialize or update state
    
    if 'batch_screen_state' not in app.storage.client:
        app.storage.client['batch_screen_state'] = BatchScreenState()

    state = app.storage.client['batch_screen_state']

    # Initialize/update batch_id for this tab
    if batch_id and batch_id != state.batch_id:
        state.reset(batch_id)
        app.storage.client['current_batch_id'] = batch_id
    elif batch_id is None and 'current_batch_id' in app.storage.client:
        # Restore from client storage
        state.batch_id = app.storage.client['current_batch_id']

    # Load batch data
    batch = None
    if state.batch_id:
        batch = ctx.batch_service.get_batch_session(state.batch_id)
    
            
    # Create component references
    components = {}
   
    async def compress_selected_grids(ctx, components, client):  #  Add client parameter
        """Compress grids for all selected files - with operation lock."""
        
        if not state.selected_items:
            ui.notify('No files selected', type='warning')
            return
        
        # Check if already running
        if hasattr(state, 'compression_running') and state.compression_running:
            ui.notify('Compression already in progress', type='warning')
            return
        
        batch = ctx.batch_service.get_batch_session(state.batch_id)
        if not batch:
            return
        
        results = {
            'success': [],
            'skipped_not_csv': [],
            'skipped_compressed': [],
            'errors': []
        }
        
        # Set lock flag
        state.compression_running = True
        
        # ✅ Use the captured client context
        with client:
            with ui.dialog().props('persistent') as progress_dialog, ui.card():
                ui.label('Compressing Grids...').classes('text-lg font-semibold mb-4')
                progress_label = ui.label('Preparing...')

                with ui.linear_progress(value=0, show_value=False, size='2em').props('instant-feedback') as progress_bar:
                    percentage_label = ui.label('0%').classes('text-lg text-white font-bold absolute-center')
                
                with ui.row().classes('items-center gap-2 mt-2'):
                    ui.icon('lock', size='sm').classes('text-orange-600')
                    ui.label('Operation in progress - please wait').classes('text-sm text-gray-600')
                
                count_label = ui.label('0 / 0').classes('text-sm text-gray-500 mt-2')
        
        progress_dialog.open()
        
        try:
            total = len(state.selected_items)
            processed = 0
            
            for item_id in state.selected_items:
                item = next((i for i in batch['items'] if i['id'] == item_id), None)
                if not item:
                    continue
                
                filename = item['filename']
                processed += 1
                
                # Update progress
                progress_value = processed / total
                progress_bar.set_value(progress_value)
                percentage_label.set_text(f'{progress_value * 100:.0f}%')  # Shows "33%" inside the bar
                count_label.set_text(f'{processed} / {total}')

                progress_label.set_text(f'Processing: {filename}')
                # progress_bar.set_value((processed / total) * 100) 
                # count_label.set_text(f'{processed} / {total}')
                # count_label.set_text(f'{processed} / {total}')
                # progress_bar.set_value(processed / total)
                await asyncio.sleep(0.1)
                
                try:
                    if not filename.lower().endswith('.csv'):
                        results['skipped_not_csv'].append({
                            'file': filename,
                            'reason': 'Not a CSV file'
                        })
                        continue
                    
                    if ctx.batch_service.is_item_compressed(state.batch_id, item_id):
                        results['skipped_compressed'].append({
                            'file': filename,
                            'reason': 'Already compressed'
                        })
                        continue
                    
                    dataset_id = item['dataset_id']
                    dataset = ctx.datasets.get(dataset_id)
                    # exclude the Position label column from the reported size
                    original_size = f"{dataset.df.shape[0]}×{dataset.df.shape[1] - 1}"

                    # Run compression in background thread
                    new_hash, pipe_type = await asyncio.to_thread(
                        ctx.datasets.compress_dataset,
                        dataset_id
                    )
                    
                    dataset = ctx.datasets.get(dataset_id)
                    compressed_size = f"{dataset.df.shape[0]}×{dataset.df.shape[1] - 1}"

                    ctx.batch_service.mark_item_compressed(
                        state.batch_id, 
                        item_id,
                        original_size,
                        compressed_size
                    )
                    
                    if item['status'] in ['complete', 'error']:
                        ctx.batch_service.update_item_status(state.batch_id, item_id, 'pending')
                    
                    results['success'].append({
                        'file': filename,
                        'pipe_type': pipe_type,
                        'original': original_size,
                        'compressed': compressed_size
                    })
                    
                except Exception as e:
                    results['errors'].append({
                        'file': filename,
                        'error': str(e)
                    })
                    traceback.print_exc()
            
            progress_label.set_text('Compression complete!')
            progress_bar.set_value(1.0)
            await asyncio.sleep(0.5)
            
        finally:
            state.compression_running = False
            progress_dialog.close()
        
        show_compression_summary(results, client)
        refresh_all(components)


    def show_compression_summary(results,client):
        """Show summary dialog with professional centered design."""
        success_count = len(results['success'])
        skip_csv_count = len(results['skipped_not_csv'])
        skip_compressed_count = len(results['skipped_compressed'])
        error_count = len(results['errors'])

        with client:
            with ui.dialog() as dialog, ui.card().classes('w-[700px]'):
                # Header with close button
                with ui.row().classes('items-center justify-between w-full mb-6'):
                    ui.label('Compression Results').classes('text-xl font-semibold')
                    ui.button(icon='close', on_click=dialog.close).props('flat round dense')
                
                # ✅ Centered summary statistics in a ROW (not grid)
                with ui.row().classes('justify-center gap-4 mb-6 w-full'):
                    if success_count > 0:
                        with ui.card().classes('p-4 bg-green-50 border border-green-200 min-w-[140px]'):
                            with ui.column().classes('items-center gap-2'):
                                ui.icon('check_circle', size='40px').classes('text-green-600')
                                ui.label(str(success_count)).classes('text-3xl font-bold text-green-700')
                                ui.label('Compressed').classes('text-sm text-green-600 font-medium')
                    
                    if skip_csv_count > 0:
                        with ui.card().classes('p-4 bg-blue-50 border border-blue-200 min-w-[140px]'):
                            with ui.column().classes('items-center gap-2'):
                                ui.icon('description', size='40px').classes('text-blue-600')
                                ui.label(str(skip_csv_count)).classes('text-3xl font-bold text-blue-700')
                                ui.label('Non-CSV').classes('text-sm text-blue-600 font-medium')
                    
                    if skip_compressed_count > 0:
                        with ui.card().classes('p-4 bg-gray-50 border border-gray-200 min-w-[140px]'):
                            with ui.column().classes('items-center gap-2'):
                                ui.icon('done_all', size='40px').classes('text-gray-600')
                                ui.label(str(skip_compressed_count)).classes('text-3xl font-bold text-gray-700')
                                ui.label('Already Done').classes('text-sm text-gray-600 font-medium')
                    
                    if error_count > 0:
                        with ui.card().classes('p-4 bg-red-50 border border-red-200 min-w-[140px]'):
                            with ui.column().classes('items-center gap-2'):
                                ui.icon('error', size='40px').classes('text-red-600')
                                ui.label(str(error_count)).classes('text-3xl font-bold text-red-700')
                                ui.label('Errors').classes('text-sm text-red-600 font-medium')
                
                ui.separator().classes('mb-4')
                
                # Tabs with better styling
                with ui.tabs().classes('w-full bg-gray-50 rounded-lg') as tabs:
                    success_tab = ui.tab('Compressed', icon='check_circle')
                    skipped_tab = ui.tab('Skipped', icon='info')
                    errors_tab = ui.tab('Errors', icon='error')
                
                with ui.tab_panels(tabs, value=success_tab).classes('w-full min-h-[300px]'):
                    # ✅ Success panel with better layout
                    with ui.tab_panel(success_tab).classes('p-4'):
                        if results['success']:
                            with ui.column().classes('gap-3 max-h-[350px] overflow-y-auto'):
                                for item in results['success']:
                                    with ui.card().classes('w-full p-4 bg-white border border-green-200 hover:shadow-md transition-shadow'):
                                        with ui.row().classes('items-center justify-between w-full gap-4'):
                                            # Left side - file info
                                            with ui.row().classes('items-center gap-3 flex-grow'):
                                                ui.icon('check_circle', size='24px').classes('text-green-600')
                                                with ui.column().classes('gap-0.5'):
                                                    ui.label(item['file']).classes('font-semibold text-gray-800')
                                                    ui.label(f"Type: {item['pipe_type']}").classes('text-xs text-gray-500')
                                            
                                            # Right side - compression info
                                            with ui.column().classes('items-end gap-1'):
                                                with ui.row().classes('items-center gap-2 bg-green-50 px-3 py-1 rounded'):
                                                    ui.label(item['original']).classes('text-sm font-mono text-gray-700')
                                                    ui.icon('arrow_forward', size='16px').classes('text-green-600')
                                                    ui.label(item['compressed']).classes('text-sm font-mono text-green-700 font-bold')
                                                
                                                # Reduction percentage
                                                try:
                                                    orig_rows, orig_cols = map(int, item['original'].split('×'))
                                                    comp_rows, comp_cols = map(int, item['compressed'].split('×'))
                                                    reduction = (1 - (comp_rows * comp_cols) / (orig_rows * orig_cols)) * 100
                                                    ui.label(f'↓ {reduction:.0f}% smaller').classes('text-xs text-green-600 font-medium')
                                                except:
                                                    pass
                        else:
                            # ✅ Better empty state
                            with ui.column().classes('items-center justify-center py-16 w-full'):
                                ui.icon('check_circle_outline', size='64px').classes('text-gray-300 mb-3')
                                ui.label('No files were compressed').classes('text-lg text-gray-500')
                                ui.label('All selected files were already compressed or skipped').classes('text-sm text-gray-400 mt-1')
                    
                    # ✅ Skipped panel
                    with ui.tab_panel(skipped_tab).classes('p-4'):
                        all_skipped = results['skipped_not_csv'] + results['skipped_compressed']
                        if all_skipped:
                            with ui.column().classes('gap-3 max-h-[350px] overflow-y-auto'):
                                for item in all_skipped:
                                    with ui.card().classes('w-full p-4 bg-white border border-gray-200'):
                                        with ui.row().classes('items-center gap-3'):
                                            ui.icon('info', size='24px').classes('text-gray-600')
                                            with ui.column().classes('gap-0.5 flex-grow'):
                                                ui.label(item['file']).classes('font-semibold text-gray-800')
                                                ui.label(item['reason']).classes('text-sm text-gray-600')
                        else:
                            with ui.column().classes('items-center justify-center py-16 w-full'):
                                ui.icon('done_all', size='64px').classes('text-gray-300 mb-3')
                                ui.label('No files were skipped').classes('text-lg text-gray-500')
                    
                    # ✅ Errors panel
                    with ui.tab_panel(errors_tab).classes('p-4'):
                        if results['errors']:
                            with ui.column().classes('gap-3 max-h-[350px] overflow-y-auto'):
                                for item in results['errors']:
                                    with ui.card().classes('w-full p-4 bg-white border border-red-200'):
                                        with ui.row().classes('items-start gap-3'):
                                            ui.icon('error', size='24px').classes('text-red-600 mt-0.5')
                                            with ui.column().classes('gap-1 flex-grow'):
                                                ui.label(item['file']).classes('font-semibold text-gray-800')
                                                with ui.card().classes('bg-red-50 p-2 mt-1 border-l-4 border-red-400'):
                                                    ui.label(item['error']).classes('text-sm text-red-700 font-mono')
                        else:
                            with ui.column().classes('items-center justify-center py-16 w-full'):
                                ui.icon('check_circle', size='64px').classes('text-gray-300 mb-3')
                                ui.label('No errors occurred').classes('text-lg text-gray-500')
                                ui.label('All operations completed successfully').classes('text-sm text-gray-400 mt-1')
            
            dialog.open()
            

    # async def run_all_pending():
    #     """Run all pending files."""
    #     if not state.batch_id:
    #         ui.notify('No batch session', type='warning')
    #         return
        
    #     try:
    #         batch = ctx.batch_service.get_batch_session(state.batch_id)
    #         pending_count = sum(1 for item in batch.get('items', []) 
    #                         if item.get('status') == 'pending')
            
    #         if pending_count == 0:
    #             ui.notify('No pending files to process', type='info')
    #             return
            
    #         # No workers param - auto-tuned
    #         results = await run_batch_processing(ctx, state)
            
    #         refresh_all(components)
            
    #         success_count = sum(1 for r in results if r[2] is None)
    #         error_count = sum(1 for r in results if r[2] is not None)
            
    #         if error_count > 0:
    #             ui.notify(f'Processed: {success_count} successful, {error_count} errors', 
    #                     type='warning', timeout=5)
    #         else:
    #             ui.notify(f'OK Successfully processed {success_count} files', 
    #                     type='positive', timeout=5)
                
    #     except Exception as e:
    #         print(f"Processing error: {e}")
    #         traceback.print_exc()
    #         ui.notify(f'Processing failed: {str(e)}', type='negative')

    # async def run_selected():
    #     """Run selected files."""
    #     if not state.selected_items:
    #         ui.notify('No files selected', type='warning')
    #         return
        
    #     try:
    #         for item_id in state.selected_items:
    #             ctx.batch_service.update_item_status(state.batch_id, item_id, 'pending')
            
    #         # No workers param - auto-tuned  
    #         results = await run_batch_processing(ctx, state)
            
    #         state.selected_items.clear()
    #         refresh_all(components)
            
    #         success_count = sum(1 for r in results if r[2] is None)
    #         if success_count > 0:
    #             ui.notify(f'OK Successfully processed {success_count} files', type='positive')
                
    #     except Exception as e:
    #         print(f"Selected processing error: {e}")
    #         ui.notify(f'Processing failed: {str(e)}', type='negative')

    async def run_all_pending(client):
        """Run all pending files."""
        if not state.batch_id:
            with client:
                ui.notify('No batch session', type='warning')
            return
        
        try:
            batch = ctx.batch_service.get_batch_session(state.batch_id)
            pending_count = sum(1 for item in batch.get('items', []) 
                            if item.get('status') == 'pending')
            
            if pending_count == 0:
                with client:
                    ui.notify('No pending files to process', type='info')
                return
            
            results = await run_batch_processing(ctx, state, client)  # <- Pass client
            
            with client:
                refresh_all(components)
                
                success_count = sum(1 for r in results if r[2] is None)
                error_count = sum(1 for r in results if r[2] is not None)
                
                if error_count > 0:
                    ui.notify(f'Processed: {success_count} successful, {error_count} errors', 
                            type='warning', timeout=5)
                else:
                    ui.notify(f'OK Successfully processed {success_count} files', 
                            type='positive', timeout=5)
                
        except Exception as e:
            print(f"Processing error: {e}")
            traceback.print_exc()
            with client:
                ui.notify(f'Processing failed: {str(e)}', type='negative')

    async def run_selected(client):
        """Run selected files only."""
        if not state.selected_items:
            with client:
                ui.notify('No files selected', type='warning')
            return
        
        try:
            # Capture selected IDs BEFORE marking as pending
            selected_ids = set(state.selected_items)
            
            # Mark selected as pending
            for item_id in selected_ids:
                ctx.batch_service.update_item_status(state.batch_id, item_id, 'pending')
            
            # Pass selected_ids to filter processing
            results = await run_batch_processing(ctx, state, client, item_ids=selected_ids)  # <- Add item_ids!
            
            state.selected_items.clear()
            
            with client:
                refresh_all(components)
                
                success_count = sum(1 for r in results if r[2] is None)
                if success_count > 0:
                    ui.notify(f'OK Successfully processed {success_count} files', type='positive')
                
        except Exception as e:
            print(f"Selected processing error: {e}")
            with client:
                ui.notify(f'Processing failed: {str(e)}', type='negative')

                
    # Build UI
    # create_header(ctx, batch, state)
    import_dialog = create_header(ctx, batch, state)
    
    # Main content area
    with ui.column().classes('w-full min-h-screen bg-gray-50'):
        with ui.element('div').classes('batch-container py-6 px-4'):
            
            # Check for empty state
            if not state.batch_id:
                # show_empty_state(ctx)
                show_empty_state(ctx, import_dialog)
                return
            
            # Stats panel
            stats_container = ui.row().classes('gap-4 mb-6 w-full')
            components['stats'] = StatsPanel(ctx, state, stats_container)
            components['stats'].refresh()
            
            # with ui.column().classes('w-full').style(' max-width: 1600px; margin: 0 auto'):

            # Main table card
            # with ui.card().classes('w-full mb-6 p-4'):
            with ui.element('div').classes('w-full mb-6 '):
                
                # # Main table section - single unified card
                # with ui.card().classes('w-full mb-4 p-4 batch-sticky-toolbar'):
                #     with ui.row().classes('items-center gap-4 w-full justify-between'):
                #         # Left side - main controls
                #         with ui.row().classes('items-center gap-4'):
                #             ui.label('Batch Files').classes('text-lg font-semibold text-gray-900')
                            
                #             # Refresh button
                #             ui.button(icon='refresh').props('flat round dense').on(
                #                 'click', lambda: refresh_all(components)
                #             ).tooltip('Refresh')
                            
                #             ui.separator().props('vertical')
            
                #             # ADD FILES - New button that opens dialog
                #             add_files_btn = ui.button('Add Files', icon='add').props(
                #                 'flat dense color=primary'
                #             ).tooltip('Add files to batch')
                            
                #             ui.separator().props('vertical')

                #             ui.button(icon='calculate').props('flat dense').tooltip(
                #                 'Auto-calculate corrosion rate from grid data'
                #             ).on('click', lambda: asyncio.create_task(
                #                 run_auto_corrosion(ctx, state, components, context.client)
                #             ))
                #             ui.label('Auto-Corrosion').classes('text-sm text-gray-600')

                            
                #             # Store button reference
                #             compress_btn = ui.button(icon='compress').props('flat dense color=orange').tooltip(
                #                 'Compress selected file grid (MT: 164->64, CK: 60->45, BR: 53->45)'
                #             ).on('click', lambda: asyncio.create_task(
                #                 compress_selected_grids(ctx, components, context.client)  # ✅ Pass client
                #             ))

                #             ui.label('Compress').classes('text-sm text-orange-600')

                #             # Timer for button state
                #             def update_compress_button():
                #                 if hasattr(state, 'compression_running') and state.compression_running:
                #                     compress_btn.disable()
                #                 else:
                #                     compress_btn.enable()

                #             ui.timer(0.5, update_compress_button)
                                                        
                #             ui.separator().props('vertical')

                #             # View toggle
                #             # toggle = ui.toggle(
                #             #     ['inputs', 'results', 'cleanliness'], 
                #             #     value=state.view_mode
                #             # ).props('dense')
                #             toggle = ui.toggle(
                #                 {
                #                     'inputs': ' Inputs',
                #                     'results': ' Results', 
                #                     'cleanliness': ' Quality'
                #                 },
                #                 value=state.view_mode
                #             ).props('spread no-caps dense ').classes('w-80')
                            
                           
                        
                #         # Right side - Export button
                #         with ui.row().classes('items-center gap-2'):
                #             def export_to_excel():
                #                 if not state.batch_id:
                #                     ui.notify('No batch session', type='warning')
                #                     return
                                
                #                 try:
                #                     from app.services.export_service import ExportService
                #                     from datetime import datetime
                #                     from pathlib import Path
                                    
                #                     # export_service = ExportService(ctx.batch_service)
                #                     export_service = ExportService(ctx.batch_service, ctx.datasets, ctx.cleanliness_cache)
                #                     downloads = Path.home() / 'Downloads'
                                    
                #                     batch = ctx.batch_service.get_batch_session(state.batch_id)
                #                     batch_name = batch.get('name', 'batch') if batch else 'batch'
                #                     safe_name = "".join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in batch_name)
                                    
                #                     output_path = export_service.export_batch_to_excel(
                #                         state.batch_id,
                #                         downloads / f"{safe_name}_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
                #                     )
                                    
                #                     ui.notify(f'OK Exported to {output_path.name}', type='positive', timeout=5)
                                    
                #                     # Open file location
                #                     import os
                #                     import platform
                #                     if platform.system() == 'Windows':
                #                         os.startfile(output_path.parent)
                #                     elif platform.system() == 'Darwin':
                #                         os.system(f'open "{output_path.parent}"')
                #                     else:
                #                         os.system(f'xdg-open "{output_path.parent}"')
                                    
                #                 except Exception as e:
                #                     print(f"Export error: {e}")
                #                     import traceback
                #                     traceback.print_exc()
                #                     ui.notify(f'Export failed: {str(e)}', type='negative')
                            
                #             ui.button('Export to Excel', icon='download', on_click=export_to_excel).props('outline color=green')
                # with ui.card().classes('w-full mb-4 p-4 batch-sticky-toolbar'):
                # Main table section
                with ui.element('div').classes('w-full mb-4 batch-sticky-toolbar'):
                    
                    # Toolbar
                    with ui.element('div').classes(
                        'w-full mb-4 bg-white border border-slate-200 rounded-md '
                        'px-5 py-3 batch-sticky-toolbar'
                    ).style('display: flex; align-items: center; gap: 1rem;'):
                        
                        # Title + Refresh
                        ui.label('Batch Files').classes('text-sm font-semibold text-slate-800')
                        
                        ui.button(icon='refresh', on_click=lambda: refresh_all(components)).props(
                            'flat round dense'
                        ).classes('text-slate-400')
                        
                        ui.element('div').classes('w-px h-6 bg-slate-200')
                        
                        # Action buttons - in a bordered group like toggle
                        with ui.element('div').classes('flex items-center border border-slate-200 rounded-md').style('padding: 2px; gap: 2px;'):
                            add_files_btn = ui.button('Add Files', icon='add').props(
                                'flat dense no-caps'
                            ).classes('text-primary').style('border-radius: 4px; padding: 4px 12px; min-height: 28px;').tooltip("Click to add files to batch")
                            
                            ui.button('Auto-Corrosion', icon='calculate', on_click=lambda: asyncio.create_task(
                                run_auto_corrosion(ctx, state, components, context.client)
                            )).props('flat dense no-caps').classes('text-slate-500').style('border-radius: 4px; padding: 4px 12px; min-height: 28px;').tooltip("Click to automatically calculate corrosion rate")
                            
                            compress_btn = ui.button('Compress', icon='compress', on_click=lambda: asyncio.create_task(
                                compress_selected_grids(ctx, components, context.client)
                            )).props('flat dense no-caps').style('color: #f97316 !important; border-radius: 4px; padding: 4px 12px; min-height: 28px;').tooltip("Click to compress files to old format")
                            
                            def update_compress_button():
                                if hasattr(state, 'compression_running') and state.compression_running:
                                    compress_btn.disable()
                                else:
                                    compress_btn.enable()
                            ui.timer(0.5, update_compress_button)
                        
                        ui.element('div').classes('w-px h-6 bg-slate-200')
                        
                        # Toggle - right after separator, no centering
                        toggle = ui.toggle(
                            {'inputs': 'Inputs', 'results': 'Results', 'cleanliness': 'Quality'},
                            value=state.view_mode
                        ).props('no-caps dense flat').classes('view-toggle')
                        
                        ui.element('div').classes('w-px h-6 bg-slate-200')
                        
                        # Processor counter + Run button - matching action buttons
                        with ui.element('div').classes('flex items-center border border-slate-200 rounded-md').style('padding: 2px; gap: 2px;'):
                            # Processor counter - styled to match button height
                            with ui.element('div').classes('flex items-center gap-1.5').style(
                                'border-radius: 4px; padding: 4px 12px; height: 28px;'
                            ) as processor_badge:
                                processor_icon = ui.icon('memory', size='22px').classes('text-slate-400')
                                processor_label = ui.label('0').classes('text-sm font-semibold text-slate-400')
                                ui.label('active').classes('text-sm text-slate-400').tooltip("Number of active workers")
                            
                            # Run button - actual button to match others
                            run_btn = ui.button('Run', icon='play_arrow').props(
                                'flat dense no-caps'
                            ).classes('text-green-600').style('border-radius: 4px; padding: 4px 12px; min-height: 28px;')
                            
                            with run_btn:
                                with ui.menu().props('auto-close'):
                                    with ui.menu_item(on_click=lambda: asyncio.create_task(run_all_pending(context.client))):
                                        with ui.row().classes('items-center gap-2'):
                                            ui.icon('playlist_play', size='18px').classes('text-green-600')
                                            ui.label('Run All Pending').classes('text-sm')
                                    
                                    with ui.menu_item(on_click=lambda: asyncio.create_task(run_selected(context.client))):
                                        with ui.row().classes('items-center gap-2'):
                                            ui.icon('play_circle', size='18px').classes('text-green-600')
                                            ui.label('Run Selected').classes('text-sm')
                        
                        # Processor counter update
                        def update_processor_counter():
                            try:
                                active_count = ctx.parallel_executor.get_active_worker_count()
                                processor_label.set_text(str(active_count))
                                
                                if active_count > 0:
                                    processor_icon.classes(replace='text-green-600')
                                    processor_label.classes(replace='text-sm font-semibold text-green-600')
                                else:
                                    processor_icon.classes(replace='text-slate-400')
                                    processor_label.classes(replace='text-sm font-semibold text-slate-400')
                            except Exception:
                                processor_label.set_text('0')
                        
                        ui.timer(0.5, update_processor_counter)
                    
                        
                       
                        # Spacer - push export to the right
                        ui.element('div').classes('flex-1')
                        
                        ui.element('div').classes('w-px h-6 bg-slate-200')
                        
                        # Export
                        def export_to_excel():
                            if not state.batch_id:
                                ui.notify('No batch session', type='warning')
                                return
                            try:
                                export_service = ExportService(ctx.batch_service, ctx.datasets, ctx.cleanliness_cache)
                                downloads = Path.home() / 'Downloads'
                                batch = ctx.batch_service.get_batch_session(state.batch_id)
                                batch_name = batch.get('name', 'batch') if batch else 'batch'
                                safe_name = "".join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in batch_name)
                                output_path = export_service.export_batch_to_excel(
                                    state.batch_id,
                                    downloads / f"{safe_name}_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
                                )
                                ui.notify(f'OK Exported to {output_path.name}', type='positive', timeout=5)
                                import os, platform
                                if platform.system() == 'Windows':
                                    os.startfile(output_path.parent)
                                elif platform.system() == 'Darwin':
                                    os.system(f'open "{output_path.parent}"')
                                else:
                                    os.system(f'xdg-open "{output_path.parent}"')
                            except Exception as e:
                                print(f"Export error: {e}")
                                traceback.print_exc()
                                ui.notify(f'Export failed: {str(e)}', type='negative')
                        
                        ui.button('Export', icon='download', on_click=export_to_excel).props(
                            'flat dense no-caps'
                        ).style('color: #16a34a !important;').tooltip("Click to export Excel summary")

                # Table container
                table_container = ui.element('div').classes('batch-table-container')

                # with ui.element('div').classes('fixed z-50 draggable').style('top: 25.5%; right: 18.5%'):
                #     with ui.card().classes('shadow-2xl p-3'):
                #         with ui.column().classes('items-center gap-2'):
                #             # Drag handle
                #             with ui.row().classes('items-center justify-center gap-2 w-full'):
                #                 ui.icon('drag_indicator', size='sm').classes('text-gray-400')
                            
                #             import multiprocessing
                #             max_possible_workers = max(2, multiprocessing.cpu_count() - 1)

                #             # Workers knob
                #             workers_knob = ui.knob(
                #                 value=0, 
                #                 min=0, 
                #                 max=max_possible_workers, 
                #                 step=1,
                #                 show_value=True,
                #                 color='primary'
                #             ).props('size="60px" readonly').tooltip(f'Active Workers (max: {max_possible_workers})')
                            
                #             ui.label('Workers').classes('text-xs text-gray-600')
                            
                #             # FAB
                #             with ui.fab('play_arrow', color='green', direction='down'):
                #                 ui.fab_action('playlist_play', on_click=run_all_pending).props('label="Pending"')
                #                 ui.fab_action('play_circle_outline', on_click=run_selected).props('label="Selected"')

                #         def update_worker_display():
                #             try:
                #                 active_count = ctx.parallel_executor.get_active_worker_count()
                #                 workers_knob.set_value(active_count)
                                
                #                 if active_count > 0:
                #                     workers_knob.props('color=green')
                #                 else:
                #                     workers_knob.props('color=grey')
                #             except Exception:
                #                 workers_knob.set_value(0)
                #                 workers_knob.props('color=grey')
                        
                #         ui.timer(0.5, update_worker_display)

                # # Reinitialize draggable after a short delay to ensure element is rendered
                # ui.timer(0.5, lambda: ui.run_javascript('initDraggableClass();'), once=True)
                
            
                                
            # Bulk edit panel
            # bulk_edit_container = ui.element('div').classes('mb-6')
            bulk_edit_container = ui.element('div').classes('mb-6 batch-table-container')
            components['bulk_edit'] = BulkEditPanel(ctx, state, bulk_edit_container)
            
            # Initialize table
            components['table'] = BatchTable(ctx, state, table_container)
            components['table'].on_data_change = lambda: refresh_all(components)
            components['add_files_btn'] = add_files_btn
            # Setup event handlers
            setup_event_handlers(ctx, state, components, toggle)
            
            # Initial refresh
            refresh_all(components)
            
            # Processing controls
            create_control_panels(ctx, state, components)
            
            # Smart refresh timer - only when processing
            setup_smart_refresh(ctx, state, components)


# def create_header(ctx, batch, state):
#     """Create header section."""
#     async def handle_import(e):
#         from app.services.sharing_service import SharingService
#         try:
#             content = e.content.read() if hasattr(e.content, 'read') else e.content
#             tmp = Path(tempfile.mktemp(suffix='.corr'))
#             tmp.write_bytes(content)
#             sharing = SharingService(ctx)
#             result = sharing.import_package(tmp)
#             tmp.unlink(missing_ok=True)
#             import_dialog.close()
#             ui.notify(f"Imported: {result['name']} ({result.get('items_imported', 0)} items)", type='positive')
#             ui.navigate.to(f'/corrosion/lml/batch/{result["batch_id"]}')
#         except Exception as ex:
#             ui.notify(f'Import failed: {ex}', type='negative')    

#     def export_package():
#         if not state.batch_id:
#             ui.notify('No batch loaded', type='warning')
#             return
#         try:
#             from app.services.sharing_service import SharingService
#             sharing = SharingService(ctx)
#             zip_path = sharing.export_batch(state.batch_id, Path.home() / 'Downloads')
#             size_kb = zip_path.stat().st_size / 1024
#             ui.notify(f'Exported: {zip_path.name} ({size_kb:.0f} KB)', type='positive')
#             import platform, os
#             if platform.system() == 'Windows':
#                 os.startfile(zip_path.parent)
#             elif platform.system() == 'Darwin':
#                 os.system(f'open "{zip_path.parent}"')
#             else:
#                 os.system(f'xdg-open "{zip_path.parent}"')
#         except Exception as e:
#             ui.notify(f'Export failed: {e}', type='negative')
            
#     with ui.header().classes('bg-white shadow-sm border-b'):
#         with ui.row().classes('w-full items-center justify-between px-6'):
#             with ui.row().classes('items-center gap-3'):
#                 ui.button(icon='arrow_back', on_click=lambda: ui.navigate.to('/')).props('flat round')
#                 ui.icon('batch_prediction').classes('text-2xl text-indigo-600')
#                 ui.label('Batch Processing').classes('text-xl font-bold text-gray-900')
#                 if batch:
#                     ui.label(f'- {batch["name"]}').classes('text-xl text-indigo-600')
            
#             with ui.row().classes('gap-2'):
                

#                 with ui.dialog() as import_dialog, ui.card().classes('w-96 p-6'):
#                     with ui.column().classes('w-full items-center gap-4'):
#                         # ui.icon('file_upload', size='2rem').classes('text-indigo-500')
#                         ui.label('Import Batch Package').classes('text-lg font-semibold')
#                         ui.upload(
#                             label='Select .corr file',
#                             auto_upload=True,
#                             on_upload=handle_import,
#                             max_files=1,
#                         ).props('accept=".corr,.zip" flat bordered').classes('w-full')
#                         ui.button('Cancel', on_click=import_dialog.close).props('flat color=grey')

#                 ui.button('Browse', icon='folder_open',
#                     on_click=lambda: show_batch_browser(
#                         ctx,
#                         lambda bid: ui.navigate.to(f'/corrosion/lml/batch/{bid}'),
#                         current_batch_id=state.batch_id
#                     )
#                 ).props('flat')

#                 ui.button('New Batch', icon='add_circle',
#                     on_click=lambda: create_new_batch_dialog(
#                         ctx,
#                         lambda bid: ui.navigate.to(f'/corrosion/lml/batch/{bid}')
#                     )
#                 ).props('unelevated').classes('bg-indigo-600')

#                 with ui.button(icon='more_vert').props('flat round dense'):
#                     with ui.menu():
#                         ui.menu_item('Import Package', on_click=import_dialog.open)
#                         if state.batch_id:
#                             ui.menu_item('Export Package', on_click=export_package)

#     return import_dialog


def create_header(ctx, batch, state):
    """Create header section."""
    async def handle_import(e):
        from app.services.sharing_service import SharingService
        try:
            content = e.content.read() if hasattr(e.content, 'read') else e.content
            tmp = Path(tempfile.mktemp(suffix='.corr'))
            tmp.write_bytes(content)
            sharing = SharingService(ctx)
            result = sharing.import_package(tmp)
            tmp.unlink(missing_ok=True)
            import_dialog.close()
            ui.notify(f"Imported: {result['name']} ({result.get('items_imported', 0)} items)", type='positive')
            # ui.navigate.to(f'/corrosion/lml/batch/{result["batch_id"]}')

            if result.get('type') == 'batch':
                target = f'/corrosion/lml/batch/{result["batch_id"]}'
                ui.navigate.to(target)
                await asyncio.sleep(0.3)
                ui.run_javascript('location.reload()')
            elif result.get('type') == 'session':
                ui.navigate.to(f'/corrosion/lml/session/{result["session_id"]}/calc')

        except Exception as ex:
            ui.notify(f'Import failed: {ex}', type='negative')    

    # async def export_package():
    #     if not state.batch_id:
    #         ui.notify('No batch loaded', type='warning')
    #         return
    #     try:
    #         from app.services.sharing_service import SharingService
    #         sharing = SharingService(ctx)
    #         # zip_path = sharing.export_batch(state.batch_id, Path.home() / 'Downloads')
    #         zip_path = await asyncio.to_thread(
    #             sharing.export_batch, state.batch_id, Path.home() / 'Downloads'
    #         )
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

    async def export_package(client):
        if not state.batch_id:
            with client:
                ui.notify('No batch loaded', type='warning')
            return
        try:
            from app.services.sharing_service import SharingService
            sharing = SharingService(ctx)
            zip_path = await asyncio.to_thread(
                sharing.export_batch, state.batch_id, Path.home() / 'Downloads'
            )
            size_kb = zip_path.stat().st_size / 1024
            with client:
                ui.notify(f'Exported: {zip_path.name} ({size_kb:.0f} KB)', type='positive')
            import platform, os
            if platform.system() == 'Windows':
                os.startfile(zip_path.parent)
        except Exception as e:
            with client:
                ui.notify(f'Export failed: {e}', type='negative')
    
    # Import dialog
    with ui.dialog() as import_dialog, ui.card().style('width: 400px; padding: 0; overflow: hidden;'):
        with ui.element('div').classes('w-full p-5 border-b border-slate-100'):
            with ui.row().classes('items-center gap-4'):
                with ui.element('div').classes(
                    'w-11 h-11 rounded-xl flex items-center justify-center'
                ).style('background: #e0e7ff;'):
                    ui.icon('file_upload', size='24px').style('color: #4f46e5;')
                
                with ui.column().classes('gap-0.5'):
                    ui.label('Import Package').classes('text-base font-semibold text-slate-800')
                    ui.label('Upload a .corr file').classes('text-sm text-slate-500')
        
        with ui.element('div').classes('w-full p-5'):
            with ui.element('div').classes(
                'w-full border-2 border-dashed border-slate-300 rounded-lg '
                'hover:border-indigo-400 hover:bg-indigo-50 transition-colors'
            ):
                ui.upload(
                    on_upload=handle_import,
                    auto_upload=True,
                    max_files=1,
                ).props('accept=".corr,.zip" flat borderless').classes('w-full')
        
        with ui.element('div').classes('w-full p-4 border-t border-slate-100'):
            with ui.row().classes('justify-end'):
                ui.button('Cancel', on_click=import_dialog.close).props('flat no-caps').classes('text-slate-500')
    
    # Floating rounded header - centered with top margin
    with ui.element('div').classes('w-full flex justify-center').style('padding-top: 24px;'):
        with ui.element('div').classes(
            'bg-white border border-slate-200 rounded-md'
        ).style(
            'width: 1400px; '
            'padding: 12px 20px; '
            'box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05); '
            'margin-bottom: 0px;'
        ):
            with ui.row().classes('items-center justify-between w-full'):
                # Left side - navigation and title
                with ui.row().classes('items-center gap-4'):
                    # ui.button(icon='arrow_back', on_click=lambda: ui.navigate.to('/')).props(
                    #     'flat round dense'
                    # ).classes('text-slate-400 hover:text-slate-600')
                    ui.button(icon='arrow_back', on_click=lambda: ui.run_javascript('if (history.length > 1) { history.back(); } else { window.location.href = "/"; }')).props(
                        'flat round dense'
                    ).classes('text-slate-400 hover:text-slate-600')
                    ui.element('div').classes('w-px h-6 bg-slate-200')
                    
                    with ui.row().classes('items-center gap-3'):
                        with ui.element('div').classes(
                            'w-9 h-9 rounded-lg flex items-center justify-center'
                        ).style('background: linear-gradient(135deg, #6366f1, #4f46e5);'):
                            ui.icon('batch_prediction', size='20px').classes('text-white')
                        
                        with ui.column().classes('gap-0'):
                            ui.label('Batch Processing').classes('text-sm font-semibold text-slate-800')
                            if batch:
                                ui.label(batch["name"]).classes('text-xs text-indigo-600 font-medium')
                
                # Right side - actions
                with ui.row().classes('items-center gap-1'):
                    # ui.button('Browse', icon='folder_open', on_click=lambda: show_batch_browser(
                    #     ctx,
                    #     lambda bid: ui.navigate.to(f'/corrosion/lml/batch/{bid}'),
                    #     current_batch_id=state.batch_id
                    # )).props('flat dense no-caps').classes('text-slate-600').style(
                    #     'padding: 6px 12px;'
                    # )

                    ui.button('Browse', icon='folder_open', on_click=lambda: ui.navigate.to('/corrosion/lml')).props(
                        'flat dense no-caps'
                    ).classes('text-slate-600').style('padding: 6px 12px;')
                    
                    ui.button('New Batch', icon='add', on_click=lambda: create_new_batch_dialog(
                        ctx,
                        lambda bid: ui.navigate.to(f'/corrosion/lml/batch/{bid}')
                    )).props('flat dense no-caps').classes('text-indigo-600').style(
                        'padding: 6px 12px;'
                    )
                    
                    ui.element('div').classes('w-px h-6 bg-slate-200 mx-1')
                    
                    with ui.button(icon='more_vert').props('flat round dense').classes('text-slate-400'):
                        with ui.menu().props('auto-close'):
                            with ui.menu_item(on_click=import_dialog.open):
                                with ui.row().classes('items-center gap-2'):
                                    ui.icon('file_upload', size='18px').classes('text-slate-500')
                                    ui.label('Import Package').classes('text-sm')
                            
                            if state.batch_id:
                                # with ui.menu_item(on_click=export_package):
                                with ui.menu_item(on_click=lambda c=context.client: asyncio.create_task(export_package(c))):
                                    with ui.row().classes('items-center gap-2'):
                                        ui.icon('file_download', size='18px').classes('text-slate-500')
                                        ui.label('Export Package').classes('text-sm')

    return import_dialog



def show_empty_state(ctx,import_dialog):
    """Show empty state when no batch selected."""
    with ui.column().classes('items-center justify-center py-24'):
        ui.icon('batch_prediction').classes('text-6xl text-gray-300 mb-4')
        ui.label('No Batch Session Active').classes('text-2xl text-gray-600 mb-2')
        ui.label('Create a new batch or browse existing ones').classes('text-gray-500 mb-6')
        
        with ui.row().classes('gap-3'):
            ui.button('Create New Batch', icon='add',
                on_click=lambda: create_new_batch_dialog(
                    ctx,
                    lambda bid: ui.navigate.to(f'/corrosion/lml/batch/{bid}')
                )
            ).props('unelevated').classes('bg-indigo-600')
            
            ui.button('Browse Existing', icon='folder_open',
                on_click=lambda: show_batch_browser(
                    ctx,
                    lambda bid: ui.navigate.to(f'/corrosion/lml/batch/{bid}')
                )
            ).props('outline')

            ui.button('Import Package', icon='file_upload',
                on_click=import_dialog.open
            ).props('outline')


# def setup_event_handlers(ctx, state, components, toggle, select_all_btn, clear_selection_btn):
def setup_event_handlers(ctx, state, components, toggle):
    """Setup all event handlers with proper initialization."""
    

    client = context.client

    async def on_view_change(e):
        # Format with dict: e.args = ['results', {'value': 'results', 'label': ' Results'}]
        # Format with list: e.args = [1, {'value': 1, 'label': 'results'}]
        
        if isinstance(e.args, list) and len(e.args) >= 2 and isinstance(e.args[1], dict):
            # Use 'value' (the key) not 'label' (the display text)
            value = e.args[1].get('value')
            
            # If value is an index (list toggle), convert to string
            if isinstance(value, int):
                modes = ['inputs', 'results', 'cleanliness']
                value = modes[value] if value < len(modes) else None
        else:
            value = e.args
        
        # Validate it's a valid view mode
        valid_modes = ['inputs', 'results', 'cleanliness']
        if value not in valid_modes:
            print(f"WARNING: Invalid view mode '{value}', ignoring")
            return
        
        state.view_mode = value
        
        # Refresh table for the new view mode
        components['table'].refresh(on_selection_change=on_selection_change)
        
        # If cleanliness view, start background calculation
        if value == 'cleanliness':
            from app.screens.components.cleanliness_prefetch import prefetch_cleanliness_if_needed
            
            def refresh_table():
                if state.view_mode == 'cleanliness':
                    components['table'].refresh(on_selection_change=on_selection_change)
            
            asyncio.create_task(
                prefetch_cleanliness_if_needed(
                    ctx, 
                    state.batch_id,
                    client,
                    state,
                    on_complete=refresh_table,
                    table_refresh=refresh_table
                )
            )
    
    # def on_selection_change(item_id):
    #     # Toggle selection
    #     state.toggle_selection(item_id)
    #     # Always refresh bulk edit panel
    #     components['bulk_edit'].refresh()

    def on_selection_change(item_id):
        # Now handled entirely by handle_row_toggle
        pass
    
    
    # Store refresh callback in state for bulk edit to use
    state.refresh_callback = lambda: refresh_all(components)
    
    # Bind toggle handler
    toggle.on('update:model-value', on_view_change)
    
    # # Initial table setup with selection handler
    # components['table'].refresh(on_selection_change=on_selection_change)
    
    # # Initial bulk edit refresh to ensure it's ready
    # components['bulk_edit'].refresh()

    # Initial table setup with selection handler
    components['table'].refresh(on_selection_change=on_selection_change)
    
    # Wire bulk edit refresh for deferred updates from checkbox clicks
    components['table'].on_bulk_edit_refresh = lambda: components['bulk_edit'].refresh()
    
    # Initial bulk edit refresh to ensure it's ready
    components['bulk_edit'].refresh()


def create_control_panels(ctx, state, components):
    """Upload dialog with full upload logic preserved."""
    
    from nicegui import app, context
    
    upload_manager = BatchUploadManager(ctx, state, components)
    staged_files = []
    upload_timer = None
    client = context.client
    is_uploading = False
    
    async def start_all_uploads():
        """Upload all staged files in one batch."""
        nonlocal upload_timer, is_uploading
        
        try:
            import logging
            upload_log = logging.getLogger('batch_upload')
            upload_log.info(f"start_all_uploads called: {len(staged_files)} files")

            if not staged_files:
                is_uploading = False
                return
            
            total = len(staged_files)
            
            with client:
                progress_label.set_text(f'Adding {total} files to batch...')
            
            print(f"Starting upload of {total} files...")
            
            for file_data in staged_files:
                upload_log.info(f"Sending to upload_manager: {file_data['name']}")
                upload_manager.handle_upload_from_staged(file_data)
            
            staged_files.clear()
            upload_timer = None
            is_uploading = False
            
            with client:
                progress_label.set_text(f'OK {total} files queued!')
                ui.notify(f'OK {total} files added to batch', type='positive')
                ui.timer(0.3, lambda: upload_dialog.close(), once=True)
            
        except Exception as ex:
            import logging, traceback
            logging.getLogger('batch_upload').error(f"start_all_uploads FAILED: {ex}\n{traceback.format_exc()}")
            print(f"start_all_uploads error: {ex}")
            import traceback
            traceback.print_exc()
            is_uploading = False
            try:
                with client:
                    show_idle_state()
                    ui.notify('Upload failed', type='negative')
            except Exception:
                pass
    
    async def on_upload(e):
        """Async file staging - prevents UI freeze."""
        nonlocal upload_timer, is_uploading
        
        try:
            import logging
            upload_log = logging.getLogger('batch_upload')
            upload_log.info(f"on_upload called: {e.name if e else 'None'}")

            if not is_uploading:
                is_uploading = True
                with client:
                    show_loading_state()
            
            content = e.content.read() if hasattr(e.content, 'read') else e.content
            
            if content:
                staged_files.append({'name': e.name, 'content': content})
                upload_log.info(f"Staged file: {e.name}, size={len(content)}")
                
                with client:
                    progress_label.set_text(f'Reading {len(staged_files)} files...')
                
                if upload_timer:
                    upload_timer.cancel()
                
                upload_timer = asyncio.create_task(debounce_upload())
                await asyncio.sleep(0)
                
        except Exception as ex:
            import logging, traceback
            logging.getLogger('batch_upload').error(f"on_upload FAILED: {ex}\n{traceback.format_exc()}")
            print(f"Failed to stage {e.name}: {ex}")
            try:
                with client:
                    ui.notify(f'Failed to read {e.name}', type='warning')
            except:
                pass
    
    async def debounce_upload():
        """Wait for files to finish streaming, then upload."""
        await asyncio.sleep(1.5)
        print(f"Debounce timer expired, uploading {len(staged_files)} files")
        await start_all_uploads()
    
    def show_idle_state():
        """Show the drop zone (idle state)."""
        idle_container.set_visibility(True)
        loading_container.set_visibility(False)
    
    def show_loading_state():
        """Show the loading spinner (uploading state)."""
        idle_container.set_visibility(False)
        loading_container.set_visibility(True)
    
    def reset_dialog():
        """Reset dialog state when reopening."""
        nonlocal is_uploading
        staged_files.clear()
        if upload_timer:
            upload_timer.cancel()
        is_uploading = False
        show_idle_state()
        progress_label.set_text('Reading files...')
    
    def try_close():
        """Attempt to close - blocked if uploading."""
        if is_uploading:
            ui.notify('Please wait...', type='warning', position='top')
            return
        upload_dialog.close()
    
    # Upload Dialog
    with ui.dialog() as upload_dialog, ui.card().classes('w-[450px] p-6'):
        with ui.row().classes('items-center justify-between w-full mb-4'):
            ui.label('Add Files to Batch').classes('text-lg font-semibold')
            ui.button(icon='close', on_click=try_close).props('flat round dense')
        
        # Batch name indicator
        batch = ctx.batch_service.get_batch_session(state.batch_id)
        if batch:
            with ui.row().classes('items-center gap-2 mb-4'):
                ui.icon('folder', size='sm').classes('text-indigo-500')
                ui.label(f'{batch.get("name", "Batch")}').classes('text-sm text-gray-600')
        
        # === IDLE STATE: Drop zone ===
        with ui.column().classes('w-full') as idle_container:
            with ui.element('div').classes(
                'w-full border-2 border-dashed border-gray-300 rounded-lg '
                'hover:border-primary hover:bg-blue-50 transition-colors cursor-pointer'
            ):
                with ui.upload(
                    on_upload=on_upload,
                    multiple=True,
                    auto_upload=True,
                ).props('accept=".xlsx,.xls,.csv" flat borderless').classes('w-full'):
                    with ui.column().classes('items-center justify-center py-10 w-full'):
                        ui.icon('cloud_upload', size='56px').classes('text-gray-300 mb-2')
                        ui.label('Drop files here').classes('text-lg text-gray-600')
                        ui.label('or click to browse').classes('text-sm text-gray-400')
                        ui.label('.csv, .xlsx, .xls').classes('text-xs text-gray-400 mt-2')
        
        # === LOADING STATE: Spinner + progress ===
        with ui.column().classes('w-full items-center justify-center py-12') as loading_container:
            loading_container.set_visibility(False)
            ui.spinner('dots', size='48px', color='primary').classes('mb-4')
            progress_label = ui.label('Reading files...').classes('text-gray-600')
            ui.label('Please wait').classes('text-xs text-gray-400 mt-2')
    
    # Prevent closing by clicking outside
    upload_dialog.props('persistent')
    
    # Reset dialog when opened
    upload_dialog.on('show', reset_dialog)
    
    # Bind the button from toolbar
    if 'add_files_btn' in components:
        components['add_files_btn'].on('click', upload_dialog.open)
    
    # Background status indicator
    def update_status():
        try:
            status = upload_manager.get_status()
            active = status['active']
            failed = status['failed']
            
            if active == 0 and hasattr(update_status, 'was_active') and update_status.was_active:
                update_status.was_active = False
                if failed > 0:
                    ui.notify(f'Upload complete with {failed} errors', type='warning')
            
            if active > 0:
                update_status.was_active = True
                    
        except Exception as e:
            print(f"Status update error: {e}")
    
    ui.timer(0.5, update_status)


def refresh_all(components):
    """Refresh all components safely."""
    try:
        components['stats'].refresh()
        components['table'].refresh()
        components['bulk_edit'].refresh()
    except (RuntimeError, AttributeError):
        # Client deleted - normal when user navigates away
        pass
    except Exception as e:
        print(f"Refresh error: {e}")


def setup_smart_refresh(ctx, state, components):
    """Only refresh during active processing."""
    
    def check_and_refresh():
        try:
            batch = ctx.batch_service.get_batch_session(state.batch_id)
            if batch:
                items = batch.get('items', [])
                # Only refresh if actively processing
                if any(i['status'] == 'processing' for i in items):
                    refresh_all(components)
        except (RuntimeError, AttributeError):
            # Client deleted - stop trying to refresh
            pass
        except Exception as e:
            print(f"Smart refresh error: {e}")
    
    # Check every 3 seconds only for processing status
    ui.timer(3.0, check_and_refresh)



