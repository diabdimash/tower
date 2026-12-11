"""
What runs inside a worker process. Each worker builds its own backend from
the data folder, since connections can't cross process boundaries.

A task reports how far its item has got with report(fraction, stage). That
goes back to the process running the job (at most a few times a second),
and it is where a cancelled item stops: report() raises ItemStopped once the
job is cancelled, so a task that reports stops at its next report, and one
that doesn't runs to the end and is kept.
"""

import importlib
import os
import sys
import time
import traceback
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from backend.jobs import memory

REPORT_EVERY_SECONDS = 0.2

_backend = None
_reports = None     # a multiprocessing queue back to the runner, or None
_stop = None        # a multiprocessing event set when the job is cancelled, or None
_item: Optional[Tuple[str, str]] = None   # (job id, key) of the item running now
_last_report = 0.0
_last_stage: Optional[str] = None


class ItemStopped(BaseException):
    """
    The job was cancelled while this item ran. A BaseException, so code that
    guards against its progress listener failing (as the engine does) lets it through.
    """


def init(data_root: str, reports=None, stop=None) -> None:
    global _backend, _reports, _stop
    # The engine prints progress lines; a worker has no one to show them to,
    # and a frozen build has no console at all.
    sys.stdout = open(os.devnull, 'w')
    _reports, _stop = reports, stop
    if _reports is not None:
        _reports.cancel_join_thread()   # a last report not yet sent never holds up the worker's exit
    from backend.logs import log_from_worker
    from backend.wiring import build_backend
    log_from_worker(Path(data_root))
    _backend = build_backend(Path(data_root))


def report(fraction: float, stage: str = '') -> None:
    """How far the running item has got (0..1). Raises ItemStopped if the job has been cancelled."""
    global _last_report, _last_stage
    if _stop is not None and _stop.is_set():
        raise ItemStopped()
    if _reports is None or _item is None:
        return
    now = time.monotonic()
    # A new check is always reported; windows within one at most every REPORT_EVERY_SECONDS
    head = stage.split(':', 1)[0]
    if now - _last_report < REPORT_EVERY_SECONDS and head == _last_stage:
        return
    _last_report, _last_stage = now, head
    try:
        _reports.put_nowait((_item[0], _item[1], max(0.0, min(1.0, float(fraction))), stage))
    except Exception:
        pass   # progress is a courtesy; the item's work matters more


def run_item(task_module: str, job_id: str, key: str) -> Dict[str, Any]:
    """Run one item; a failure is returned, never raised, so it is recorded against its item."""
    global _item, _last_report, _last_stage
    task = importlib.import_module(task_module)
    started = time.perf_counter()
    result: Optional[str] = None
    error: Optional[str] = None
    stopped = False
    _item, _last_report, _last_stage = (job_id, key), 0.0, None
    try:
        result = task.run(_backend, job_id, key)
    except ItemStopped:
        stopped = True
    except Exception as e:
        error = f'{type(e).__name__}: {e}\n{traceback.format_exc()}'
    finally:
        _item = None
    return {'result': result, 'error': error, 'stopped': stopped, 'seconds': time.perf_counter() - started,
            'peak_mb': memory.peak_mb()}
