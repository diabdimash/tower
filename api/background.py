# api/background.py
"""
Running a job without holding up the request that started it: the job
runner drives its worker processes from a thread of its own, and the
frontend polls the job's progress.
"""

import logging
import threading
from typing import Callable

from backend.wiring import Backend

logger = logging.getLogger(__name__)

JobLauncher = Callable[[str], None]


def thread_launcher(backend: Backend) -> JobLauncher:
    """Each job on its own daemon thread: closing the app stops it, and it resumes from what it saved."""
    def launch(job_id: str) -> None:
        def run() -> None:
            try:
                backend.jobs.run(job_id)
            except Exception:
                logger.exception('job %s stopped with an error', job_id)
        threading.Thread(target=run, name=f'job-{job_id[:8]}', daemon=True).start()
    return launch
