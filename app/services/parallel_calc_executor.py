# # app/services/parallel_calc_executor.py
# import asyncio
# from typing import List, Tuple, Optional, Dict, Any
# import logging
# import multiprocessing

# logger = logging.getLogger(__name__)

# class ParallelCalcExecutor:
#     """Executes batch calculations in parallel using BatchService."""
    
#     def __init__(self, batch_service, max_workers: int = 8):
#         self.batch_service = batch_service
#         self.max_workers = max_workers or min(8, multiprocessing.cpu_count())
    
#     async def run_batch_parallel(self, batch_id: str, 
#                                 progress_callback=None) -> List[Tuple[str, Optional[str], Optional[Exception]]]:
#         """
#         Run all pending items in a batch session in parallel.
#         Returns: List of (item_id, analysis_id, error)
#         """
        
#         # Get pending items
#         batch_session = self.batch_service.get_batch_session(batch_id)
#         if not batch_session:
#             logger.error(f"Batch session {batch_id} not found")
#             return []
        
#         # Filter pending items
#         items_to_process = [
#             item for item in batch_session.get('items', [])
#             if item['status'] == 'pending'
#         ]
        
#         if not items_to_process:
#             logger.info("No pending items to process")
#             return []
        
#         total = len(items_to_process)
#         logger.info(f"Processing {total} items with {self.max_workers} workers")
        
#         # Create semaphore for rate limiting
#         semaphore = asyncio.Semaphore(self.max_workers)
        
#         # Progress tracking
#         completed = 0
        
#         async def process_item(item, idx):
#             async with semaphore:
#                 nonlocal completed
                
#                 try:
#                     # Update progress
#                     if progress_callback:
#                         await progress_callback(
#                             idx + 1, total, 
#                             f"Processing {item['filename']}"
#                         )
                    
#                     # Get preset inputs
#                     preset_name = item.get('preset_name', 'default')
#                     inputs = self.batch_service.get_preset(batch_id, preset_name)
                    
#                     # Run in thread pool
#                     analysis_id, results = await asyncio.to_thread(
#                         self.batch_service.process_batch_item,
#                         batch_id,
#                         item['id'],
#                         inputs
#                     )
                    
#                     completed += 1
#                     logger.info(f"Completed {item['filename']} ({completed}/{total})")
                    
#                     return (item['id'], analysis_id, None)
                    
#                 except Exception as e:
#                     logger.error(f"Failed to process {item['filename']}: {str(e)}")
#                     return (item['id'], None, e)
        
#         # Create tasks
#         tasks = [
#             process_item(item, idx) 
#             for idx, item in enumerate(items_to_process)
#         ]
        
#         # Run all tasks
#         results = await asyncio.gather(*tasks, return_exceptions=False)
        
#         # Final progress update
#         if progress_callback:
#             await progress_callback(total, total, "Complete")
        
#         # Summary
#         successes = sum(1 for _, _, err in results if err is None)
#         failures = len(results) - successes
        
#         logger.info(f"Batch complete: {successes} succeeded, {failures} failed")
        
#         return results



# # app/services/parallel_calc_executor.py
# import asyncio
# import multiprocessing
# from concurrent.futures import ProcessPoolExecutor
# from typing import List, Tuple, Optional
# import logging
# import traceback

# logger = logging.getLogger(__name__)

# # app/services/parallel_calc_executor.py
# def process_batch_item_worker(args):
#     """
#     Worker function that runs in a separate process.
#     Args: (batch_id, item_id, inputs, db_path)
#     """
#     batch_id, item_id, inputs, db_path = args
    
#     try:
#         # Fix imports to match your actual module structure
#         from app.services.database import DatabaseCore
#         from app.services.core.session_service import SessionService
#         from app.services.dataset_store import DatasetStore
#         from app.services.batch_service import BatchService
#         from app.services.core.analysis_service import AnalysisService
#         from app.analyses.corrosion_lml import CorrosionLMLEngine
#         from app.services.core.analysis_registry import AnalysisRegistry
#         from pathlib import Path
        
#         # Convert string to Path object
#         db_path = Path(db_path)  # FIX: Convert string to Path
#         data_root = db_path.parent  # Get data root from db path
        
#         # Create fresh instances in this process
#         db = DatabaseCore(db_path)  # Now it's a Path object
#         datasets = DatasetStore(root=data_root, db=db)
#         session_service = SessionService(db)
        
#         # Set up registry and analysis service
#         registry = AnalysisRegistry()
#         registry.register(CorrosionLMLEngine())
        
#         analysis_service = AnalysisService(
#             db=db,
#             registry=registry,
#             session_service=session_service,
#             datasets=datasets
#         )
        
#         batch_service = BatchService(
#             db=db,
#             analysis_service=analysis_service,
#             session_service=session_service,
#             datasets=datasets
#         )
        
#         # Now process the item using batch_service
#         analysis_id, results = batch_service.process_batch_item(
#             batch_id, item_id, inputs
#         )
        
#         return (item_id, analysis_id, None)
        
#     except Exception as e:
#         error_msg = f"Error in worker: {str(e)}\n{traceback.format_exc()}"
#         logger.error(error_msg)
        
#         # Try to update status to error
#         try:
#             from app.services.database import DatabaseCore
#             from pathlib import Path
#             db = DatabaseCore(Path(db_path))  # Also convert here
#             with db.get_connection() as conn:
#                 conn.execute(
#                     "UPDATE batch_items SET status = 'error', error_message = ? WHERE id = ?",
#                     (str(e), item_id)
#                 )
#                 conn.commit()
#         except:
#             pass
            
#         return (item_id, None, str(e))


# class ParallelCalcExecutor:
#     """Executes batch calculations in parallel using multiprocessing."""
    
#     def __init__(self, batch_service, db_path: str, max_workers: int = None):
#         self.batch_service = batch_service
#         self.db_path = db_path
#         self.max_workers = max_workers or min(8, multiprocessing.cpu_count())
        
#     async def run_batch_parallel(self, batch_id: str, progress_callback=None):
#         """
#         Run all pending items truly in parallel using separate processes.
#         """
#         # Get pending items
#         batch_session = self.batch_service.get_batch_session(batch_id)
#         if not batch_session:
#             logger.error(f"Batch session {batch_id} not found")
#             return []
        
#         items_to_process = [
#             item for item in batch_session.get('items', [])
#             if item['status'] == 'pending'
#         ]
        
#         if not items_to_process:
#             logger.info("No pending items to process")
#             return []
        
#         total = len(items_to_process)
#         logger.info(f"Processing {total} items with {self.max_workers} worker processes")
        
#         # Prepare work items for all processes
#         work_items = []
#         for item in items_to_process:
#             preset_name = item.get('preset_name', 'default')
#             inputs = self.batch_service.get_preset(batch_id, preset_name)
#             print(f"Item {item['id']} using preset '{preset_name}'")
#             print(f"Retrieved preset: {inputs}")
#             work_items.append((
#                 batch_id,
#                 item['id'],
#                 inputs,
#                 self.db_path
#             ))
        
#         # Use ProcessPoolExecutor for true parallelism
#         loop = asyncio.get_event_loop()
#         results = []
#         completed = 0
        
#         with ProcessPoolExecutor(max_workers=self.max_workers) as executor:
#             # Submit all jobs at once
#             futures = [
#                 loop.run_in_executor(executor, process_batch_item_worker, work_item)
#                 for work_item in work_items
#             ]
            
#             # Process results as they complete
#             for i, future in enumerate(asyncio.as_completed(futures)):
#                 try:
#                     item_id, analysis_id, error = await future
#                     completed += 1
                    
#                     if error:
#                         logger.error(f"Item {item_id} failed: {error}")
#                         results.append((item_id, None, Exception(error)))
#                     else:
#                         logger.info(f"Item {item_id} completed ({completed}/{total})")
#                         results.append((item_id, analysis_id, None))
                    
#                     # Update progress
#                     if progress_callback:
#                         item = items_to_process[i]
#                         await progress_callback(
#                             completed, total,
#                             f"Completed {item['filename']}"
#                         )
                        
#                 except Exception as e:
#                     completed += 1
#                     logger.error(f"Unexpected error: {e}")
#                     results.append((None, None, e))
                    
#                     if progress_callback:
#                         await progress_callback(completed, total, "Error")
        
#         # Summary
#         successes = sum(1 for _, _, err in results if err is None)
#         failures = len(results) - successes
#         logger.info(f"Batch complete: {successes} succeeded, {failures} failed")
        
#         return results
































# # app/services/parallel_calc_executor.py
# import asyncio
# import multiprocessing
# from concurrent.futures import ProcessPoolExecutor
# from typing import List, Tuple, Optional
# import logging
# import traceback

# logger = logging.getLogger(__name__)


# def process_batch_item_worker(args):
#     """
#     Worker function that runs in a separate process.
#     Args: (batch_id, item_id, inputs, db_path)
#     """
#     batch_id, item_id, inputs, db_path = args
    
#     try:
#         # Fix imports to match your actual module structure
#         from app.services.database import DatabaseCore
#         from app.services.core.session_service import SessionService
#         from app.services.dataset_store import DatasetStore
#         from app.services.batch_service import BatchService
#         from app.services.core.analysis_service import AnalysisService
#         from app.analyses.corrosion_lml import CorrosionLMLEngine
#         from app.services.core.analysis_registry import AnalysisRegistry
#         from pathlib import Path
        
#         # Convert string to Path object
#         db_path = Path(db_path)
#         data_root = db_path.parent
        
#         # Create fresh instances in this process
#         db = DatabaseCore(db_path)
#         datasets = DatasetStore(root=data_root, db=db)
#         session_service = SessionService(db)
        
#         # Set up registry and analysis service
#         registry = AnalysisRegistry()
#         registry.register(CorrosionLMLEngine())
        
#         analysis_service = AnalysisService(
#             db=db,
#             registry=registry,
#             session_service=session_service,
#             datasets=datasets
#         )
        
#         batch_service = BatchService(
#             db=db,
#             analysis_service=analysis_service,
#             session_service=session_service,
#             datasets=datasets
#         )
        
#         # Now process the item using batch_service
#         # inputs are passed directly (already retrieved before spawning worker)
#         analysis_id, results = batch_service.process_batch_item(
#             batch_id, item_id, inputs
#         )
        
#         return (item_id, analysis_id, None)
        
#     except Exception as e:
#         error_msg = f"Error in worker: {str(e)}\n{traceback.format_exc()}"
#         logger.error(error_msg)
        
#         # Try to update status to error
#         try:
#             from app.services.database import DatabaseCore
#             from pathlib import Path
#             db = DatabaseCore(Path(db_path))
#             with db.get_connection() as conn:
#                 conn.execute(
#                     "UPDATE batch_items SET status = 'error', error_message = ? WHERE id = ?",
#                     (str(e), item_id)
#                 )
#                 conn.commit()
#         except:
#             pass
            
#         return (item_id, None, str(e))


# class ParallelCalcExecutor:
#     """Executes batch calculations in parallel using multiprocessing."""
    
#     def __init__(self, batch_service, db_path: str, max_workers: int = None):
#         self.batch_service = batch_service
#         self.db_path = db_path
#         self.max_workers = max_workers or min(8, multiprocessing.cpu_count())
        
#     async def run_batch_parallel(self, batch_id: str, progress_callback=None):
#         """
#         Run all pending items truly in parallel using separate processes.
#         """
#         # Get pending items
#         batch_session = self.batch_service.get_batch_session(batch_id)
#         if not batch_session:
#             logger.error(f"Batch session {batch_id} not found")
#             return []
        
#         items_to_process = [
#             item for item in batch_session.get('items', [])
#             if item['status'] == 'pending'
#         ]
        
#         if not items_to_process:
#             logger.info("No pending items to process")
#             return []
        
#         total = len(items_to_process)
#         logger.info(f"Processing {total} items with {self.max_workers} worker processes")
        
#         # Get all item inputs in a single query (more efficient)
#         all_inputs = self.batch_service.get_all_item_inputs(batch_id)
        
#         # Prepare work items for all processes
#         work_items = []
#         for item in items_to_process:
#             item_id = item['id']
#             # Get inputs directly from item (new architecture: per-item inputs)
#             inputs = all_inputs.get(item_id, {})
            
#             work_items.append((
#                 batch_id,
#                 item_id,
#                 inputs,
#                 self.db_path
#             ))
        
#         # Use ProcessPoolExecutor for true parallelism
#         loop = asyncio.get_event_loop()
#         results = []
#         completed = 0
        
#         with ProcessPoolExecutor(max_workers=self.max_workers) as executor:
#             # Submit all jobs at once
#             futures = [
#                 loop.run_in_executor(executor, process_batch_item_worker, work_item)
#                 for work_item in work_items
#             ]
            
#             # Process results as they complete
#             for i, future in enumerate(asyncio.as_completed(futures)):
#                 try:
#                     item_id, analysis_id, error = await future
#                     completed += 1
                    
#                     if error:
#                         logger.error(f"Item {item_id} failed: {error}")
#                         results.append((item_id, None, Exception(error)))
#                     else:
#                         logger.info(f"Item {item_id} completed ({completed}/{total})")
#                         results.append((item_id, analysis_id, None))
                    
#                     # Update progress
#                     if progress_callback:
#                         item = items_to_process[i]
#                         await progress_callback(
#                             completed, total,
#                             f"Completed {item['filename']}"
#                         )
                        
#                 except Exception as e:
#                     completed += 1
#                     logger.error(f"Unexpected error: {e}")
#                     results.append((None, None, e))
                    
#                     if progress_callback:
#                         await progress_callback(completed, total, "Error")
        
#         # Summary
#         successes = sum(1 for _, _, err in results if err is None)
#         failures = len(results) - successes
#         logger.info(f"Batch complete: {successes} succeeded, {failures} failed")
        
#         return results

















# # app/services/parallel_calc_executor.py
# import asyncio
# import multiprocessing
# from concurrent.futures import ProcessPoolExecutor
# from typing import List, Tuple, Optional, Dict
# import logging
# import traceback

# logger = logging.getLogger(__name__)

# # ===========================================================================
# # WORKER STATE - Persists across items in the same process
# # ===========================================================================

# _worker_services: Dict = None


# def _init_worker(db_path: str):
#     """
#     Initialize worker services ONCE when process starts.
#     Called by ProcessPoolExecutor's initializer - NOT per item.
#     """
#     global _worker_services
    
#     try:
#         from app.services.database import DatabaseCore
#         from app.services.core.session_service import SessionService
#         from app.services.dataset_store import DatasetStore
#         from app.services.batch_service import BatchService
#         from app.services.core.analysis_service import AnalysisService
#         from app.analyses.corrosion_lml import CorrosionLMLEngine
#         from app.services.core.analysis_registry import AnalysisRegistry
#         from pathlib import Path
        
#         db_path = Path(db_path)
#         data_root = db_path.parent
        
#         # Create services ONCE per worker process
#         db = DatabaseCore(db_path)
#         datasets = DatasetStore(root=data_root, db=db)
#         session_service = SessionService(db)
        
#         registry = AnalysisRegistry()
#         registry.register(CorrosionLMLEngine())
        
#         analysis_service = AnalysisService(
#             db=db,
#             registry=registry,
#             session_service=session_service,
#             datasets=datasets
#         )
        
#         batch_service = BatchService(
#             db=db,
#             analysis_service=analysis_service,
#             session_service=session_service,
#             datasets=datasets
#         )
        
#         _worker_services = {
#             'db': db,
#             'datasets': datasets,
#             'batch_service': batch_service,
#         }
        
#         logger.info(f"Worker {multiprocessing.current_process().name} initialized")
        
#     except Exception as e:
#         logger.error(f"Worker init failed: {e}\n{traceback.format_exc()}")
#         _worker_services = None
#         raise


# def _process_item(args: Tuple) -> Tuple[str, Optional[str], Optional[str]]:
#     """
#     Process single item using pre-initialized services.
#     Services are reused across all items in this worker.
#     """
#     global _worker_services
    
#     batch_id, item_id, inputs = args
    
#     try:
#         if _worker_services is None:
#             raise RuntimeError("Worker not initialized")
        
#         batch_service = _worker_services['batch_service']
#         datasets = _worker_services['datasets']
        
#         # Process the item
#         analysis_id, results = batch_service.process_batch_item(
#             batch_id, item_id, inputs
#         )
        
#         # Clear dataset cache to free memory (keeps services alive)
#         datasets.cache.clear()
        
#         return (item_id, analysis_id, None)
        
#     except Exception as e:
#         error_msg = str(e)
#         logger.error(f"Item {item_id} failed: {error_msg}")
        
#         # Update status in DB
#         try:
#             if _worker_services:
#                 with _worker_services['db'].get_connection() as conn:
#                     conn.execute(
#                         "UPDATE batch_items SET status = 'error', error_message = ? WHERE id = ?",
#                         (error_msg, item_id)
#                     )
#                     conn.commit()
#         except:
#             pass
        
#         return (item_id, None, error_msg)


# # ===========================================================================
# # PARALLEL EXECUTOR
# # ===========================================================================

# class ParallelCalcExecutor:
#     """
#     Executes batch calculations in parallel with:
#     - Service reuse via worker initializer (major performance gain)
#     - Auto-tuned worker count
#     - Memory-bounded dataset caching
#     """
    
#     def __init__(self, batch_service, db_path: str, max_workers: int = None):
#         self.batch_service = batch_service
#         self.db_path = str(db_path)
#         self._max_workers = max_workers  # None = auto-tune
    
#     def _get_optimal_workers(self, item_count: int) -> int:
#         """
#         Auto-tune worker count based on CPU and batch size.
#         More items = keep workers high for throughput.
#         """
#         cpu_count = multiprocessing.cpu_count()
        
#         # # Use most CPUs, leave 1-2 for system/UI
#         # base = max(2, cpu_count - 1)
        
#         # # Cap at 8 for diminishing returns / memory
#         # optimal = min(base, 8)
#         # Leave 1 CPU for UI/system, use the rest
#         optimal = max(2, cpu_count - 1)
        
#         # Don't use more workers than items
#         optimal = min(optimal, item_count)
        
#         # For very small batches, don't over-parallelize
#         if item_count <= 4:
#             optimal = min(optimal, item_count)
        
#         return optimal
    
#     # async def run_batch_parallel(
#     #     self, 
#     #     batch_id: str, 
#     #     progress_callback=None
#     # ) -> List[Tuple]:
#     #     """
#     #     Run all pending items in parallel.
        
#     #     Returns: List of (item_id, analysis_id, error) tuples
#     #     """
#     #     # Get pending items
#     #     batch_session = self.batch_service.get_batch_session(batch_id)
#     #     if not batch_session:
#     #         logger.error(f"Batch session {batch_id} not found")
#     #         return []
        
#     #     items_to_process = [
#     #         item for item in batch_session.get('items', [])
#     #         if item['status'] == 'pending'
#     #     ]
        
#     #     if not items_to_process:
#     #         logger.info("No pending items to process")
#     #         return []
        
#     #     total = len(items_to_process)
#     #     workers = self._max_workers or self._get_optimal_workers(total)
        
#     #     logger.info(f"Processing {total} items with {workers} workers")
        
#     #     # Get all inputs in single query (efficient)
#     #     all_inputs = self.batch_service.get_all_item_inputs(batch_id)
        
#     #     # Prepare work items (no db_path - workers have it via initializer)
#     #     work_items = [
#     #         (batch_id, item['id'], all_inputs.get(item['id'], {}))
#     #         for item in items_to_process
#     #     ]
        
#     #     # Create item lookup for progress messages
#     #     item_lookup = {item['id']: item for item in items_to_process}
        
#     #     item_ids = [item['id'] for item in items_to_process]
#     #     with self.batch_service.db.get_connection() as conn:
#     #         placeholders = ','.join('?' * len(item_ids))
#     #         conn.execute(f"""
#     #             UPDATE batch_items SET status = 'processing' 
#     #             WHERE id IN ({placeholders})
#     #         """, item_ids)
#     #         conn.commit()
#     #     logger.debug(f"Marked {len(item_ids)} items as processing")

#     #     loop = asyncio.get_event_loop()
#     #     results = []
#     #     completed = 0
        
#     #     # ProcessPoolExecutor with initializer - services created once per worker
#     #     with ProcessPoolExecutor(
#     #         max_workers=workers,
#     #         initializer=_init_worker,
#     #         initargs=(self.db_path,)
#     #     ) as executor:
            
#     #         # Submit all jobs
#     #         futures = {
#     #             loop.run_in_executor(executor, _process_item, work_item): work_item[1]
#     #             for work_item in work_items
#     #         }
            
#     #         # Process as they complete (fastest items finish first)
#     #         for future in asyncio.as_completed(futures.keys()):
#     #             try:
#     #                 item_id, analysis_id, error = await future
#     #                 completed += 1
                    
#     #                 if error:
#     #                     logger.warning(f"Item {item_id} error: {error}")
#     #                     results.append((item_id, None, Exception(error)))
#     #                 else:
#     #                     results.append((item_id, analysis_id, None))
                    
#     #                 # Progress callback
#     #                 if progress_callback:
#     #                     item = item_lookup.get(item_id, {})
#     #                     filename = item.get('filename', item_id[:8])
#     #                     try:
#     #                         # CHANGE: Check return value for cancellation
#     #                         should_continue = await progress_callback(completed, total, filename)
#     #                         if should_continue is False:
#     #                             logger.info("Cancellation requested, stopping after current items")
#     #                             # Cancel remaining futures
#     #                             for f in futures.keys():
#     #                                 f.cancel()
#     #                             break
#     #                     except Exception:
#     #                         pass
                    
#     #             except Exception as e:
#     #                 completed += 1
#     #                 logger.error(f"Future error: {e}")
#     #                 results.append((None, None, e))
        
#     #     # Summary
#     #     successes = sum(1 for _, _, err in results if err is None)
#     #     failures = len(results) - successes
#     #     logger.info(f"Batch complete: {successes} succeeded, {failures} failed")
        
#     #     return results
#     async def run_batch_parallel(
#         self, 
#         batch_id: str, 
#         progress_callback=None
#     ) -> List[Tuple]:
#         """
#         Run all pending items in parallel.
        
#         Returns: List of (item_id, analysis_id, error) tuples
#         """
#         # Get pending items
#         batch_session = self.batch_service.get_batch_session(batch_id)
#         if not batch_session:
#             logger.error(f"Batch session {batch_id} not found")
#             return []
        
#         items_to_process = [
#             item for item in batch_session.get('items', [])
#             if item['status'] == 'pending'
#         ]
        
#         if not items_to_process:
#             logger.info("No pending items to process")
#             return []
        
#         total = len(items_to_process)
#         workers = self._max_workers or self._get_optimal_workers(total)
        
#         logger.info(f"Processing {total} items with {workers} workers")
        
#         # Get all inputs in single query (efficient)
#         all_inputs = self.batch_service.get_all_item_inputs(batch_id)
        
#         # Prepare work items
#         work_items = [
#             (batch_id, item['id'], all_inputs.get(item['id'], {}))
#             for item in items_to_process
#         ]
        
#         # Create item lookup for progress messages
#         item_lookup = {item['id']: item for item in items_to_process}
        
#         # Mark all items as "processing" before starting
#         item_ids = [item['id'] for item in items_to_process]
#         with self.batch_service.db.get_connection() as conn:
#             placeholders = ','.join('?' * len(item_ids))
#             conn.execute(f"""
#                 UPDATE batch_items SET status = 'processing'
#                 WHERE id IN ({placeholders})
#             """, item_ids)
#             conn.commit()
#         logger.debug(f"Marked {len(item_ids)} items as processing")

#         loop = asyncio.get_event_loop()
#         results = []
#         completed = 0
#         cancelled = False
        
#         # ProcessPoolExecutor with initializer
#         with ProcessPoolExecutor(
#             max_workers=workers,
#             initializer=_init_worker,
#             initargs=(self.db_path,)
#         ) as executor:
            
#             # Submit all jobs
#             future_to_item = {
#                 loop.run_in_executor(executor, _process_item, work_item): work_item[1]
#                 for work_item in work_items
#             }
            
#             pending_futures = set(future_to_item.keys())
            
#             # Process as they complete
#             while pending_futures and not cancelled:
#                 # Wait for next completion with timeout (allows checking cancel flag)
#                 done, pending_futures = await asyncio.wait(
#                     pending_futures,
#                     timeout=0.5,
#                     return_when=asyncio.FIRST_COMPLETED
#                 )
                
#                 for future in done:
#                     try:
#                         item_id, analysis_id, error = await future
#                         completed += 1
                        
#                         if error:
#                             logger.warning(f"Item {item_id} error: {error}")
#                             results.append((item_id, None, Exception(error)))
#                         else:
#                             results.append((item_id, analysis_id, None))
                        
#                         # Progress callback - check for cancellation
#                         if progress_callback and not cancelled:
#                             item = item_lookup.get(item_id, {})
#                             filename = item.get('filename', item_id[:8] if item_id else 'unknown')
#                             try:
#                                 should_continue = await progress_callback(completed, total, filename)
#                                 if should_continue is False:
#                                     logger.info("Cancellation requested")
#                                     cancelled = True
#                             except Exception:
#                                 pass
                        
#                     except Exception as e:
#                         completed += 1
#                         logger.error(f"Future error: {e}")
#                         results.append((None, None, e))
            
#             # If cancelled, mark remaining items back to pending
#             if cancelled and pending_futures:
#                 remaining_item_ids = [future_to_item[f] for f in pending_futures]
#                 logger.info(f"Marking {len(remaining_item_ids)} cancelled items back to pending")
                
#                 with self.batch_service.db.get_connection() as conn:
#                     placeholders = ','.join('?' * len(remaining_item_ids))
#                     conn.execute(f"""
#                         UPDATE batch_items SET status = 'pending'
#                         WHERE id IN ({placeholders})
#                     """, remaining_item_ids)
#                     conn.commit()
                
#                 # Cancel futures and shutdown
#                 for f in pending_futures:
#                     f.cancel()
                
#                 executor.shutdown(wait=False, cancel_futures=True)
        
#         # Summary
#         successes = sum(1 for _, _, err in results if err is None)
#         failures = sum(1 for _, _, err in results if err is not None)
#         remaining = len(pending_futures) if cancelled else 0
#         logger.info(f"Batch complete: {successes} succeeded, {failures} failed, {remaining} cancelled")
        
#         return results





# app/services/parallel_calc_executor.py
import asyncio
import multiprocessing
from concurrent.futures import ProcessPoolExecutor
from typing import List, Tuple, Optional, Dict, Set
import logging
import traceback

logger = logging.getLogger(__name__)

# ===========================================================================
# WORKER STATE - Persists across items in the same process
# ===========================================================================

_worker_services: Dict = None


# def _init_worker(db_path: str):
#     """
#     Initialize worker services ONCE when process starts.
#     Called by ProcessPoolExecutor's initializer - NOT per item.
#     """
#     global _worker_services
#     import sys, os
#     if getattr(sys, 'frozen', False):
#         os.environ['PYTHONIOENCODING'] = 'utf-8:replace'
#         try:
#             if sys.stdout is None or sys.stdout.closed:
#                 sys.stdout = open(os.devnull, 'w', encoding='utf-8', errors='replace')
#             if sys.stderr is None or sys.stderr.closed:
#                 sys.stderr = open(os.devnull, 'w', encoding='utf-8', errors='replace')
#         except Exception:
#             sys.stdout = open(os.devnull, 'w', encoding='utf-8', errors='replace')
#             sys.stderr = open(os.devnull, 'w', encoding='utf-8', errors='replace')
    
#     try:
#         from app.services.database import DatabaseCore
#         from app.services.core.session_service import SessionService
#         from app.services.dataset_store import DatasetStore
#         from app.services.batch_service import BatchService
#         from app.services.core.analysis_service import AnalysisService
#         from app.analyses.corrosion_lml import CorrosionLMLEngine
#         from app.services.core.analysis_registry import AnalysisRegistry
#         from pathlib import Path
        
#         db_path = Path(db_path)
#         data_root = db_path.parent
        
#         db = DatabaseCore(db_path)
#         datasets = DatasetStore(root=data_root, db=db)
#         session_service = SessionService(db)
        
#         registry = AnalysisRegistry()
#         registry.register(CorrosionLMLEngine())
        
#         analysis_service = AnalysisService(
#             db=db,
#             registry=registry,
#             session_service=session_service,
#             datasets=datasets
#         )
        
#         batch_service = BatchService(
#             db=db,
#             analysis_service=analysis_service,
#             session_service=session_service,
#             datasets=datasets
#         )
        
#         _worker_services = {
#             'db': db,
#             'datasets': datasets,
#             'batch_service': batch_service,
#         }
        
#         logger.info(f"Worker {multiprocessing.current_process().name} initialized")
        
#     except Exception as e:
#         logger.error(f"Worker init failed: {e}\n{traceback.format_exc()}")
#         _worker_services = None
#         raise


def _init_worker(db_path: str):
    global _worker_services
    import sys, os
    if getattr(sys, 'frozen', False):
        os.environ['PYTHONIOENCODING'] = 'utf-8:replace'
        try:
            if sys.stdout is None or sys.stdout.closed:
                sys.stdout = open(os.devnull, 'w', encoding='utf-8', errors='replace')
            if sys.stderr is None or sys.stderr.closed:
                sys.stderr = open(os.devnull, 'w', encoding='utf-8', errors='replace')
        except Exception:
            sys.stdout = open(os.devnull, 'w', encoding='utf-8', errors='replace')
            sys.stderr = open(os.devnull, 'w', encoding='utf-8', errors='replace')
    
    # DEBUG: Write to file since logging may not work yet
    import multiprocessing
    from pathlib import Path
    debug_log = Path(os.environ.get('LOCALAPPDATA', '')) / 'Tower' / 'logs' / f'worker_{multiprocessing.current_process().pid}.log'
    
    def wlog(msg):
        try:
            with open(debug_log, 'a', encoding='utf-8') as f:
                f.write(f"{msg}\n")
        except:
            pass
    
    wlog("Worker starting")
    
    try:
        wlog("Importing DatabaseCore...")
        from app.services.database import DatabaseCore
        wlog("Importing SessionService...")
        from app.services.core.session_service import SessionService
        wlog("Importing DatasetStore...")
        from app.services.dataset_store import DatasetStore
        wlog("Importing BatchService...")
        from app.services.batch_service import BatchService
        wlog("Importing AnalysisService...")
        from app.services.core.analysis_service import AnalysisService
        wlog("Importing CorrosionLMLEngine...")
        from app.analyses.corrosion_lml import CorrosionLMLEngine
        wlog("Importing AnalysisRegistry...")
        from app.services.core.analysis_registry import AnalysisRegistry
        wlog("All imports done")
        
        from pathlib import Path
        # db_path = Path(db_path)
        # data_root = db_path.parent
        db_path_obj = Path(db_path)
        data_root = str(db_path_obj.parent)
        
        wlog(f"Creating DB at {db_path}")
        db = DatabaseCore(str(db_path))
        
        wlog("Creating DatasetStore...")
        datasets = DatasetStore(root=str(data_root), db=db)
        wlog("Creating services...")
        session_service = SessionService(db)
        
        registry = AnalysisRegistry()
        registry.register(CorrosionLMLEngine())
        
        analysis_service = AnalysisService(
            db=db, registry=registry,
            session_service=session_service, datasets=datasets
        )
        
        batch_service = BatchService(
            db=db, analysis_service=analysis_service,
            session_service=session_service, datasets=datasets
        )
        
        _worker_services = {
            'db': db, 'datasets': datasets, 'batch_service': batch_service,
        }
        
        wlog("Worker initialized OK")
        logger.info(f"Worker {multiprocessing.current_process().name} initialized")
        
    except Exception as e:
        wlog(f"Worker init FAILED: {e}")
        import traceback
        wlog(traceback.format_exc())
        _worker_services = None
        raise


def _process_item(args: Tuple) -> Tuple[str, Optional[str], Optional[str]]:
    """
    Process single item using pre-initialized services.
    """
    global _worker_services
    
    batch_id, item_id, inputs = args
    
    try:
        if _worker_services is None:
            raise RuntimeError("Worker not initialized")
        
        batch_service = _worker_services['batch_service']
        datasets = _worker_services['datasets']
        
        analysis_id, results = batch_service.process_batch_item(
            batch_id, item_id, inputs
        )
        
        datasets.cache.clear()
        
        return (item_id, analysis_id, None)
        
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Item {item_id} failed: {error_msg}")
        
        try:
            if _worker_services:
                with _worker_services['db'].get_connection() as conn:
                    conn.execute(
                        "UPDATE batch_items SET status = 'error', error_message = ? WHERE id = ?",
                        (error_msg, item_id)
                    )
                    conn.commit()
        except:
            pass
        
        return (item_id, None, error_msg)


# ===========================================================================
# PARALLEL EXECUTOR
# ===========================================================================

class ParallelCalcExecutor:
    """
    Executes batch calculations in parallel with:
    - Service reuse via worker initializer
    - In-memory processing state tracking
    - Auto-tuned worker count
    """
    
    def __init__(self, batch_service, db_path: str, max_workers: int = None):
        self.batch_service = batch_service
        self.db_path = str(db_path)
        self._max_workers = max_workers
        
        # In-memory state tracking (never touches database for "processing" status)
        self._active_batch_id: Optional[str] = None
        self._processing_item_ids: Set[str] = set()
        self._active_worker_count: int = 0  

    # -----------------------------------------------------------------------
    # Public state query methods
    # -----------------------------------------------------------------------
    
    def is_processing(self, batch_id: str = None) -> bool:
        """Check if processing is active, optionally for specific batch."""
        if batch_id:
            return self._active_batch_id == batch_id and len(self._processing_item_ids) > 0
        return len(self._processing_item_ids) > 0
    
    def is_item_processing(self, item_id: str) -> bool:
        """Check if specific item is currently being processed."""
        return item_id in self._processing_item_ids
    
    def get_processing_count(self) -> int:
        """Get number of items currently being processed."""
        return len(self._processing_item_ids)
    
    def get_active_worker_count(self) -> int:
        """Get number of currently active workers (in-flight tasks)."""
        return self._active_worker_count

    def get_active_batch_id(self) -> Optional[str]:
        """Get the batch ID currently being processed, or None."""
        return self._active_batch_id
    
    # -----------------------------------------------------------------------
    # Worker count optimization
    # -----------------------------------------------------------------------
    
    def _get_optimal_workers(self, item_count: int) -> int:
        """Auto-tune worker count based on CPU and batch size."""
        cpu_count = multiprocessing.cpu_count()
        optimal = max(2, cpu_count - 1)
        optimal = min(optimal, item_count)
        return optimal
    
    # -----------------------------------------------------------------------
    # Main processing method
    # -----------------------------------------------------------------------
    
    # async def run_batch_parallel(
    #     self, 
    #     batch_id: str, 
    #     progress_callback=None
    # ) -> List[Tuple]:
    #     """
    #     Run all pending items in parallel.
        
    #     Returns: List of (item_id, analysis_id, error) tuples
    #     """
    #     # Prevent concurrent batch runs
    #     if self.is_processing():
    #         logger.error("Already processing a batch")
    #         return []
        
    #     # Get pending items
    #     batch_session = self.batch_service.get_batch_session(batch_id)
    #     if not batch_session:
    #         logger.error(f"Batch session {batch_id} not found")
    #         return []
        
    #     items_to_process = [
    #         item for item in batch_session.get('items', [])
    #         if item['status'] == 'pending'
    #     ]
        
    #     if not items_to_process:
    #         logger.info("No pending items to process")
    #         return []
        
    #     total = len(items_to_process)
    #     workers = self._max_workers or self._get_optimal_workers(total)
        
    #     logger.info(f"Processing {total} items with {workers} workers")
        
    #     # Get all inputs in single query
    #     all_inputs = self.batch_service.get_all_item_inputs(batch_id)
        
    #     # Prepare work items
    #     work_items = [
    #         (batch_id, item['id'], all_inputs.get(item['id'], {}))
    #         for item in items_to_process
    #     ]
        
    #     # Create item lookup for progress messages
    #     item_lookup = {item['id']: item for item in items_to_process}
        
    #     # Set in-memory state (NOT database)
    #     self._active_batch_id = batch_id
    #     self._processing_item_ids = {item['id'] for item in items_to_process}
        
    #     loop = asyncio.get_event_loop()
    #     results = []
    #     completed = 0
    #     cancelled = False
        
    #     try:
    #         with ProcessPoolExecutor(
    #             max_workers=workers,
    #             initializer=_init_worker,
    #             initargs=(self.db_path,)
    #         ) as executor:
                
    #             future_to_item = {
    #                 loop.run_in_executor(executor, _process_item, work_item): work_item[1]
    #                 for work_item in work_items
    #             }
                
    #             pending_futures = set(future_to_item.keys())
                
    #             while pending_futures and not cancelled:
    #                 done, pending_futures = await asyncio.wait(
    #                     pending_futures,
    #                     timeout=0.5,
    #                     return_when=asyncio.FIRST_COMPLETED
    #                 )
                    
    #                 for future in done:
    #                     try:
    #                         item_id, analysis_id, error = await future
    #                         completed += 1
                            
    #                         # Remove from in-memory processing set
    #                         self._processing_item_ids.discard(item_id)
                            
    #                         if error:
    #                             logger.warning(f"Item {item_id} error: {error}")
    #                             results.append((item_id, None, Exception(error)))
    #                         else:
    #                             results.append((item_id, analysis_id, None))
                            
    #                         # Progress callback
    #                         if progress_callback and not cancelled:
    #                             item = item_lookup.get(item_id, {})
    #                             filename = item.get('filename', item_id[:8] if item_id else 'unknown')
    #                             try:
    #                                 should_continue = await progress_callback(completed, total, filename)
    #                                 if should_continue is False:
    #                                     logger.info("Cancellation requested")
    #                                     cancelled = True
    #                             except Exception:
    #                                 pass
                            
    #                     except Exception as e:
    #                         completed += 1
    #                         logger.error(f"Future error: {e}")
    #                         results.append((None, None, e))
                
    #             # Handle cancellation
    #             if cancelled and pending_futures:
    #                 logger.info(f"Cancelled with {len(pending_futures)} items remaining")
    #                 for f in pending_futures:
    #                     f.cancel()
    #                 executor.shutdown(wait=False, cancel_futures=True)
        
    #     finally:
    #         # Always clear in-memory state
    #         self._active_batch_id = None
    #         self._processing_item_ids.clear()
        
    #     # Summary
    #     successes = sum(1 for _, _, err in results if err is None)
    #     failures = sum(1 for _, _, err in results if err is not None)
    #     logger.info(f"Batch complete: {successes} succeeded, {failures} failed")
        
    #     return results

    async def run_batch_parallel(
        self, 
        batch_id: str, 
        progress_callback=None,
        item_ids: set = None
    ) -> List[Tuple]:
        """
        Run all pending items in parallel with incremental task submission.
        Only submits new tasks as workers become free - enables proper cancellation.
        """
        # Prevent concurrent batch runs
        if self.is_processing():
            logger.error("Already processing a batch")
            return []
        
        # Get pending items
        batch_session = self.batch_service.get_batch_session(batch_id)
        if not batch_session:
            logger.error(f"Batch session {batch_id} not found")
            return []
        
        items_to_process = [
            item for item in batch_session.get('items', [])
            if item['status'] == 'pending'
            and (item_ids is None or item['id'] in item_ids)
        ]
        
        if not items_to_process:
            logger.info("No pending items to process")
            return []
        
        total = len(items_to_process)
        workers = self._max_workers or self._get_optimal_workers(total)
        
        logger.info(f"Processing {total} items with {workers} workers")
        
        # Get all inputs in single query
        all_inputs = self.batch_service.get_all_item_inputs(batch_id)
        
        # Prepare work items as a list (not submitted yet)
        work_items = [
            (batch_id, item['id'], all_inputs.get(item['id'], {}))
            for item in items_to_process
        ]
        
        # Create item lookup for progress messages
        item_lookup = {item['id']: item for item in items_to_process}
        
        # Set in-memory state
        self._active_batch_id = batch_id
        self._processing_item_ids = {item['id'] for item in items_to_process}
        self._active_worker_count = 0

        loop = asyncio.get_event_loop()
        results = []
        completed = 0
        cancelled = False
        executor = None
        work_index = 0  # Track which items we've submitted
        
        try:
            executor = ProcessPoolExecutor(
                max_workers=workers,
                initializer=_init_worker,
                initargs=(self.db_path,)
            )
            
            pending_futures = {}  # future -> item_id
            
            # Submit initial batch (just enough to fill workers)
            while work_index < len(work_items) and len(pending_futures) < workers:
                work_item = work_items[work_index]
                future = loop.run_in_executor(executor, _process_item, work_item)
                pending_futures[future] = work_item[1]  # item_id
                work_index += 1
            
            self._active_worker_count = len(pending_futures)
            logger.debug(f"Initial submission: {work_index} items")
            
            # Process as they complete
            while pending_futures and not cancelled:
                done, _ = await asyncio.wait(
                    pending_futures.keys(),
                    timeout=0.5,
                    return_when=asyncio.FIRST_COMPLETED
                )
                
                for future in done:
                    item_id = pending_futures.pop(future)
                    
                    try:
                        result_item_id, analysis_id, error = await future
                        completed += 1
                        
                        # Remove from in-memory processing set
                        self._processing_item_ids.discard(item_id)
                        
                        if error:
                            logger.warning(f"Item {item_id} error: {error}")
                            results.append((item_id, None, Exception(error)))
                        else:
                            results.append((item_id, analysis_id, None))
                        
                        # Progress callback
                        if progress_callback and not cancelled:
                            item = item_lookup.get(item_id, {})
                            filename = item.get('filename', item_id[:8] if item_id else 'unknown')
                            try:
                                should_continue = await progress_callback(completed, total, filename)
                                if should_continue is False:
                                    logger.info("Cancellation requested")
                                    cancelled = True
                            except Exception:
                                pass
                        
                    except Exception as e:
                        completed += 1
                        self._processing_item_ids.discard(item_id)
                        logger.error(f"Future error: {e}")
                        results.append((item_id, None, e))
                    
                    # Submit next item if not cancelled and more work remains
                    if not cancelled and work_index < len(work_items):
                        work_item = work_items[work_index]
                        future = loop.run_in_executor(executor, _process_item, work_item)
                        pending_futures[future] = work_item[1]
                        work_index += 1

                self._active_worker_count = len(pending_futures)

            # Handle cancellation - wait for in-flight tasks only
            if cancelled and pending_futures:
                remaining_in_flight = len(pending_futures)
                remaining_not_started = len(work_items) - work_index
                logger.info(f"Cancelled: {remaining_in_flight} in flight, {remaining_not_started} not started")
                
                # Wait for in-flight tasks to complete (they're already running)
                if pending_futures:
                    logger.info("Waiting for running tasks to complete...")
                    done, _ = await asyncio.wait(pending_futures.keys(), timeout=60)
                    
                    for future in done:
                        item_id = pending_futures.pop(future, None)
                        if item_id:
                            self._processing_item_ids.discard(item_id)
                        try:
                            result_item_id, analysis_id, error = await future
                            completed += 1
                            
                            if error:
                                results.append((item_id, None, Exception(error)))
                            else:
                                results.append((item_id, analysis_id, None))
                        except Exception as e:
                            completed += 1
                            results.append((item_id, None, e))
                
                logger.info(f"Stopped. {remaining_not_started} items remain pending in database.")
        
        finally:
            # Always clear in-memory state
            self._active_batch_id = None
            self._processing_item_ids.clear()
            self._active_worker_count = 0

            # Clean up executor
            if executor is not None:
                executor.shutdown(wait=False)
        
        # Summary
        successes = sum(1 for _, _, err in results if err is None)
        failures = sum(1 for _, _, err in results if err is not None)
        logger.info(f"Batch complete: {successes} succeeded, {failures} failed")
        
        return results
