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
        self.active_uploads = set()  # Track in-progress uploads
        self.failed_uploads = []     # Track failures for retry
        self.db_semaphore = asyncio.Semaphore(5)
        self.client = context.client  # Store entire client object
        self.client_id = context.client.id if context.client else None
        self.locked_batch_id = None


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

                
    import_dialog = create_header(ctx, batch, state)
    
    # Main content area
    with ui.column().classes('w-full min-h-screen bg-gray-50'):
        with ui.element('div').classes('batch-container py-6 px-4'):
            
            # Check for empty state
            if not state.batch_id:
                show_empty_state(ctx, import_dialog)
                return
            
            # Stats panel
            stats_container = ui.row().classes('gap-4 mb-6 w-full')
            components['stats'] = StatsPanel(ctx, state, stats_container)
            components['stats'].refresh()
            
            with ui.element('div').classes('w-full mb-6 '):
                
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

            if result.get('type') == 'batch':
                target = f'/corrosion/lml/batch/{result["batch_id"]}'
                ui.navigate.to(target)
                await asyncio.sleep(0.3)
                ui.run_javascript('location.reload()')
            elif result.get('type') == 'session':
                ui.navigate.to(f'/corrosion/lml/session/{result["session_id"]}/calc')

        except Exception as ex:
            ui.notify(f'Import failed: {ex}', type='negative')    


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
