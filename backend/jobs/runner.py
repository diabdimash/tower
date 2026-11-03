# backend/jobs/runner.py
"""
Runs a job's items in a process pool.

- Workers: one per core but one, capped by free memory at the size of the
  job's largest item; a new item also waits while free memory is too low for it.
- Each item is recorded as it finishes; a failed item is recorded and the
  job goes on.
- A worker process that dies (e.g. out of memory) takes the pool down with
  every item it was running. Those items are then run one at a time, each
  alone in a fresh pool, so only the item that kills its worker even when
  alone is marked failed.
- Cancel stops new items from starting; items already running finish and are
  kept. Running a cancelled job again carries on where it stopped.
- After a crash the job's heartbeat goes stale and it can be run again; items
  that were running are run again (tasks are safe to repeat).
"""

import importlib
import logging
import multiprocessing
import time
from collections import deque
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from concurrent.futures.process import BrokenProcessPool
from typing import Any, Callable, Deque, Dict, Iterable, List, Mapping, Optional, Protocol

from backend.domain.job import Job, JobEvent, JobItem
from backend.jobs import TASKS, memory, worker
from backend.store.jobs import JobStore

logger = logging.getLogger(__name__)

HEARTBEAT_SECONDS = 2.0

WORKER_DIED = 'the worker process stopped unexpectedly (it may have run out of memory)'


class UnknownJobKind(ValueError):
    pass


class CancelSignal(Protocol):
    def is_set(self) -> bool: ...


class JobRunner:
    def __init__(self, backend, store: JobStore, tasks: Mapping[str, str] = TASKS,
                 max_workers: Optional[int] = None):
        self.backend = backend
        self.store = store
        self.tasks = dict(tasks)
        self.max_workers = max_workers

    def create(self, kind: str, keys: Iterable[str], name: Optional[str] = None,
               params: Optional[Dict[str, Any]] = None) -> Job:
        """params: plain JSON values the task reads with store.params(job_id)."""
        if kind not in self.tasks:
            raise UnknownJobKind(kind)
        keys = list(keys)
        if not keys:
            raise ValueError('a job needs at least one item')
        return self.store.create(kind, keys, name, params)

    def get(self, job_id: str) -> Job:
        return self.store.get(job_id)

    def list(self) -> List[Job]:
        return self.store.list()

    def items(self, job_id: str) -> List[JobItem]:
        return self.store.items(job_id)

    def resumable(self) -> List[Job]:
        return self.store.resumable()

    def run(self, job_id: str, on_event: Optional[Callable[[JobEvent], None]] = None,
            cancel: Optional[CancelSignal] = None) -> Job:
        """Run the job's pending items until they are all done or failed, or until cancelled."""
        kind = self.store.get(job_id).kind
        if kind not in self.tasks:
            raise UnknownJobKind(kind)
        self.store.claim(job_id)
        try:
            return _Run(self, job_id, self.tasks[kind], on_event, cancel).go()
        except BaseException:
            self.store.release(job_id)
            raise


class _Run:
    """One run of one job, from claim to stop."""

    def __init__(self, runner: JobRunner, job_id: str, task_module: str,
                 on_event: Optional[Callable[[JobEvent], None]], cancel: Optional[CancelSignal]):
        self.runner = runner
        self.store = runner.store
        self.job_id = job_id
        self.task_module = task_module
        self.on_event = on_event
        self.cancel = cancel
        self.started = time.monotonic()
        self.finished_here = 0

        task = importlib.import_module(task_module)
        pending = self.store.items(job_id, 'pending')
        self.sizes: Dict[int, int] = {i.position: _size(task, runner.backend, i.key) for i in pending}
        # Largest first, so the job doesn't end waiting on one big scan
        self.queue: Deque[JobItem] = deque(sorted(pending, key=lambda i: (-self.sizes[i.position], i.position)))
        self.suspects: Deque[JobItem] = deque()   # were running when a worker died
        self.workers = memory.worker_count(self.sizes.values(), runner.max_workers)

    def go(self) -> Job:
        self._emit('started')
        while (self.queue or self.suspects) and not self._cancelled():
            # A pool returns early only when a worker died; a fresh one carries on
            if self.suspects:
                self._drive_pool(deque([self.suspects.popleft()]), workers=1, alone=True)
            else:
                self._drive_pool(self.queue, self.workers, alone=False)
        job = self.store.stop(self.job_id, cancelled=bool(self.queue or self.suspects))
        self._emit('stopped', job=job)
        return job

    def _drive_pool(self, queue: Deque[JobItem], workers: int, alone: bool) -> None:
        in_flight: Dict = {}
        context = multiprocessing.get_context('spawn')   # the same on every platform; Windows has no other
        with ProcessPoolExecutor(workers, mp_context=context, initializer=worker.init,
                                 initargs=(str(self.runner.backend.data_root),)) as pool:
            while in_flight or (queue and not self._cancelled()):
                while (queue and not self._cancelled() and len(in_flight) < workers
                       and (not in_flight or memory.fits(self.sizes[queue[0].position]))):
                    item = queue.popleft()
                    self.store.start_attempt(self.job_id, item.position)
                    in_flight[pool.submit(worker.run_item, self.task_module, self.job_id, item.key)] = item

                done, _ = wait(in_flight, timeout=HEARTBEAT_SECONDS, return_when=FIRST_COMPLETED)
                self.store.heartbeat(self.job_id)
                down = []
                for future in done:
                    item = in_flight.pop(future)
                    try:
                        out = future.result()
                    except BrokenProcessPool:
                        down.append(item)
                        continue
                    except Exception as e:   # the item couldn't reach or leave its worker
                        out = {'result': None, 'error': f'{type(e).__name__}: {e}', 'seconds': None,
                               'peak_mb': None}
                    self._record(item, out)
                if down:
                    down += in_flight.values()   # every item still running went down with the pool
                    if alone:
                        self._record(down[0], {'result': None, 'error': WORKER_DIED, 'seconds': None,
                                               'peak_mb': None})
                    else:
                        self.suspects.extend(sorted(down, key=lambda i: i.position))
                    return

    def _record(self, item: JobItem, out: Dict) -> None:
        state = 'done' if out['error'] is None else 'failed'
        finished = self.store.finish_item(self.job_id, item.position, state, out['result'], out['error'],
                                          out['seconds'], out['peak_mb'])
        self.finished_here += 1
        self._emit('item', item=finished)

    def _cancelled(self) -> bool:
        return self.cancel is not None and self.cancel.is_set()

    def _emit(self, type_: str, job: Optional[Job] = None, item: Optional[JobItem] = None) -> None:
        if self.on_event is None:
            return
        job = job or self.store.get(self.job_id)
        elapsed = time.monotonic() - self.started
        left = job.pending if job.state == 'running' else 0
        eta = elapsed / self.finished_here * left if self.finished_here and left else None
        try:
            self.on_event(JobEvent(type=type_, job=job, item=item, workers=self.workers,
                                   elapsed_seconds=elapsed, eta_seconds=eta))
        except Exception:
            # A listener's mistake must not stop the job
            logger.exception('job %s: progress listener failed', self.job_id)


def _size(task, backend, key: str) -> int:
    try:
        return int(task.size(backend, key))
    except Exception:
        return 0   # the item will fail when it runs, with its own error
