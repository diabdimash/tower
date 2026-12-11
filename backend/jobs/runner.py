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
- Cancel stops new items from starting. A running item whose task reports
  progress (worker.report) stops at its next report and is marked cancelled;
  one that doesn't finishes and is kept. Running a cancelled job again
  carries on where it stopped.
- While a job runs here, progress() has how far each running item has got.
- After a crash the job's heartbeat goes stale and it can be run again; items
  that were running are run again (tasks are safe to repeat).
"""

import importlib
import logging
import multiprocessing
import queue as queues
import threading
import time
from collections import deque
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from concurrent.futures.process import BrokenProcessPool
from typing import Any, Callable, Deque, Dict, Iterable, List, Mapping, Optional, Protocol, Set

from backend.domain.job import ItemProgress, Job, JobEvent, JobItem
from backend.jobs import TASKS, memory, worker
from backend.store.jobs import JobBusy, JobStore, is_live

logger = logging.getLogger(__name__)

HEARTBEAT_SECONDS = 2.0
POLL_SECONDS = 0.2   # how often the runner looks at progress reports and cancel

WORKER_DIED = 'the worker process stopped unexpectedly (it may have run out of memory)'


class UnknownJobKind(ValueError):
    pass


class CancelSignal(Protocol):
    def is_set(self) -> bool: ...


class _Live:
    """A job this process is running: its stop signal and its items' progress."""

    def __init__(self):
        context = multiprocessing.get_context('spawn')   # the same on every platform; Windows has no other
        self.context = context
        self.stop = context.Event()      # seen by the workers
        self.reports = context.Queue()   # (job id, key, fraction, stage) from the workers
        self.progress: Dict[str, ItemProgress] = {}


class JobRunner:
    def __init__(self, backend, store: JobStore, tasks: Mapping[str, str] = TASKS,
                 max_workers: Optional[int] = None):
        self.backend = backend
        self.store = store
        self.tasks = dict(tasks)
        self.max_workers = max_workers
        self._lock = threading.Lock()
        self._live: Dict[str, _Live] = {}
        self._stop_before_start: Set[str] = set()   # cancelled while queued, before a run claimed it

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

    def list(self, limit: Optional[int] = None) -> List[Job]:
        return self.store.list(limit=limit)

    def items(self, job_id: str) -> List[JobItem]:
        return self.store.items(job_id)

    def resumable(self) -> List[Job]:
        return self.store.resumable()

    def progress(self, job_id: str) -> List[ItemProgress]:
        """How far each running item of a job this process is running has got; empty otherwise."""
        with self._lock:
            live = self._live.get(job_id)
            return list(live.progress.values()) if live else []

    def is_running_here(self, job_id: str) -> bool:
        with self._lock:
            return job_id in self._live

    def is_stopping(self, job_id: str) -> bool:
        """Cancel has been asked for and the job is still running here."""
        with self._lock:
            live = self._live.get(job_id)
            return live is not None and live.stop.is_set()

    def cancel(self, job_id: str) -> Job:
        """
        Stop the job. Running here: no new items start, and running items that
        report progress stop at their next report (the run marks them
        cancelled as it stops). Run by no process: its items still to run are
        marked cancelled now. A finished job is left as it is.
        """
        with self._lock:
            live = self._live.get(job_id)
            if live is not None:
                live.stop.set()
                return self.store.get(job_id)
            job = self.store.get(job_id)
            if job.pending == 0 or job.state == 'finished':
                return job
            if is_live(job):
                raise JobBusy(f'job {job_id} is being run by another process')
            self._stop_before_start.add(job_id)   # a launch on its way must not pick it up
            return self.store.stop(job_id, cancelled=True)

    def run(self, job_id: str, on_event: Optional[Callable[[JobEvent], None]] = None,
            cancel: Optional[CancelSignal] = None) -> Job:
        """Run the job's pending items until they are all done or failed, or until cancelled."""
        job = self.store.get(job_id)
        if job.kind not in self.tasks:
            raise UnknownJobKind(job.kind)
        with self._lock:
            if job_id in self._stop_before_start:
                self._stop_before_start.discard(job_id)
                return job
            if job_id in self._live:
                raise JobBusy(f'job {job_id} is already running')
            live = self._live[job_id] = _Live()
        try:
            self.store.claim(job_id)
            try:
                return _Run(self, job_id, self.tasks[job.kind], on_event, cancel, live).go()
            except BaseException:
                self.store.release(job_id)
                raise
        finally:
            self._forget(job_id)

    def _forget(self, job_id: str) -> None:
        with self._lock:
            live = self._live.pop(job_id, None)
        if live is not None:
            live.reports.close()


class _Run:
    """One run of one job, from claim to stop."""

    def __init__(self, runner: JobRunner, job_id: str, task_module: str,
                 on_event: Optional[Callable[[JobEvent], None]], cancel: Optional[CancelSignal], live: _Live):
        self.runner = runner
        self.store = runner.store
        self.job_id = job_id
        self.task_module = task_module
        self.on_event = on_event
        self.cancel = cancel
        self.live = live
        self.started = time.monotonic()
        self.finished_here = 0
        self.stopped_here = 0   # items stopped part way by cancel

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
        job = self.store.stop(self.job_id, cancelled=bool(self.queue or self.suspects or self.stopped_here))
        self._emit('stopped', job=job)
        return job

    def _drive_pool(self, queue: Deque[JobItem], workers: int, alone: bool) -> None:
        in_flight: Dict = {}
        beat = time.monotonic()
        with ProcessPoolExecutor(workers, mp_context=self.live.context, initializer=worker.init,
                                 initargs=(str(self.runner.backend.data_root), self.live.reports,
                                           self.live.stop)) as pool:
            try:
                self._drive(pool, queue, in_flight, workers, alone, beat)
            finally:
                memory.items_finished(len(in_flight))   # whatever was still running when the pool closed

    def _drive(self, pool, queue: Deque[JobItem], in_flight: Dict, workers: int, alone: bool, beat: float) -> None:
        while in_flight or (queue and not self._cancelled()):
            while (queue and not self._cancelled() and len(in_flight) < workers
                   and memory.may_start(self.sizes[queue[0].position], len(in_flight))):
                item = queue.popleft()
                self.store.start_attempt(self.job_id, item.position)
                in_flight[pool.submit(worker.run_item, self.task_module, self.job_id, item.key)] = item
                memory.items_started()

            if in_flight:
                done, _ = wait(in_flight, timeout=POLL_SECONDS, return_when=FIRST_COMPLETED)
            else:   # waiting for memory another job is using
                time.sleep(POLL_SECONDS)
                done = set()
            self._take_reports({i.key for i in in_flight.values()})
            if time.monotonic() - beat >= HEARTBEAT_SECONDS:
                self.store.heartbeat(self.job_id)
                beat = time.monotonic()
            down = []
            for future in done:
                item = in_flight.pop(future)
                memory.items_finished()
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
        with self.runner._lock:
            self.live.progress.pop(item.key, None)
        if out.get('stopped'):
            state = 'cancelled'
            self.stopped_here += 1
        else:
            state = 'done' if out['error'] is None else 'failed'
            self.finished_here += 1
        finished = self.store.finish_item(self.job_id, item.position, state, out['result'], out['error'],
                                          out['seconds'], out['peak_mb'])
        self._emit('item', item=finished)

    def _take_reports(self, running: Set[str]) -> None:
        """The latest report of each running item; one arriving after its item finished is dropped."""
        latest: Dict[str, ItemProgress] = {}
        while True:
            try:
                job_id, key, fraction, stage = self.live.reports.get_nowait()
            except queues.Empty:
                break
            except Exception:   # a report cut short as its worker died
                break
            if job_id == self.job_id and key in running:
                latest[key] = ItemProgress(key=key, fraction=fraction, stage=stage)
        if latest:
            with self.runner._lock:
                self.live.progress.update(latest)

    def _cancelled(self) -> bool:
        if self.cancel is not None and self.cancel.is_set():
            self.live.stop.set()   # so running items stop too
        return self.live.stop.is_set()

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
