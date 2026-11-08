# backend/jobs/lane.py
"""
A lane: jobs run one after another on one thread, so long jobs that each
use every worker the machine can spare (batch runs) queue rather than
compete. The thread starts on the first job and is a daemon: closing the
app stops it, and a job it was running is left to be asked for again.
"""

import logging
import queue
import threading
from typing import List, Optional

logger = logging.getLogger(__name__)


class Lane:
    def __init__(self, runner, name: str = 'lane'):
        self.runner = runner
        self.name = name
        self._queue: 'queue.Queue[str]' = queue.Queue()
        self._lock = threading.Lock()
        self._waiting: List[str] = []      # submitted, not yet started, in order
        self._current: Optional[str] = None
        self._thread: Optional[threading.Thread] = None
        self._idle = threading.Event()
        self._idle.set()

    def submit(self, job_id: str) -> None:
        with self._lock:
            if job_id in self._waiting or job_id == self._current:
                return
            self._waiting.append(job_id)
            self._idle.clear()
            if self._thread is None or not self._thread.is_alive():
                self._thread = threading.Thread(target=self._drain, name=self.name, daemon=True)
                self._thread.start()
        self._queue.put(job_id)

    def waiting(self) -> List[str]:
        """Jobs submitted and not started, first first."""
        with self._lock:
            return list(self._waiting)

    def current(self) -> Optional[str]:
        with self._lock:
            return self._current

    def wait_idle(self, timeout: Optional[float] = None) -> bool:
        """Until every submitted job has stopped (tests, and closing tidily)."""
        return self._idle.wait(timeout)

    def _drain(self) -> None:
        while True:
            try:
                job_id = self._queue.get(timeout=1.0)
            except queue.Empty:
                with self._lock:
                    if not self._waiting:
                        self._thread = None
                        return
                continue
            with self._lock:
                if job_id in self._waiting:
                    self._waiting.remove(job_id)
                self._current = job_id
            try:
                self.runner.run(job_id)
            except Exception:
                logger.exception('%s: job %s stopped with an error', self.name, job_id)
            finally:
                with self._lock:
                    self._current = None
                    if not self._waiting:
                        self._idle.set()
