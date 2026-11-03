# backend/jobs/worker.py
"""
What runs inside a worker process. Each worker builds its own backend from
the data folder, since connections can't cross process boundaries.
"""

import importlib
import os
import sys
import time
import traceback
from pathlib import Path
from typing import Any, Dict, Optional

from backend.jobs import memory

_backend = None


def init(data_root: str) -> None:
    global _backend
    # The engine prints progress lines; a worker has no one to show them to,
    # and a frozen build has no console at all.
    sys.stdout = open(os.devnull, 'w')
    from backend.wiring import build_backend
    _backend = build_backend(Path(data_root))


def run_item(task_module: str, job_id: str, key: str) -> Dict[str, Any]:
    """Run one item; a failure is returned, never raised, so it is recorded against its item."""
    task = importlib.import_module(task_module)
    started = time.perf_counter()
    result: Optional[str] = None
    error: Optional[str] = None
    try:
        result = task.run(_backend, job_id, key)
    except Exception as e:
        error = f'{type(e).__name__}: {e}\n{traceback.format_exc()}'
    return {'result': result, 'error': error, 'seconds': time.perf_counter() - started,
            'peak_mb': memory.peak_mb()}
