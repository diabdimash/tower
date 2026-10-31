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
