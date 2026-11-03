# backend/jobs/memory.py
"""
How many workers fit in memory.

Measured on the regression corpus (fresh process per scan, peak working
set): an idle worker is about 92 MB; the largest scans (466k readings) peak
at about 415 MB, and 265k readings at about 325 MB. The estimate below sits
at least 20% above every measured scan, so a 16 GB machine never runs more
workers than it can hold.
"""

import os
import sys
from typing import Iterable, Optional

import psutil

MB = 2 ** 20
WORKER_BASE_BYTES = 160 * MB
BYTES_PER_READING = 1024
RESERVE_BYTES = 1024 * MB   # left free for the app and everything else on the machine


def estimate_bytes(readings: int) -> int:
    """A worker's peak memory while assessing a scan of this many readings."""
    return WORKER_BASE_BYTES + BYTES_PER_READING * max(readings, 0)


def available_bytes() -> int:
    return psutil.virtual_memory().available


def fits(readings: int) -> bool:
    """Whether one more worker on a scan this size fits in free memory now."""
    return available_bytes() - RESERVE_BYTES >= estimate_bytes(readings)


def worker_count(sizes: Iterable[int], max_workers: Optional[int] = None) -> int:
    """
    Workers for a job: one core is left for the app, and the count is capped
    by free memory at the size of the job's largest item.
    """
    sizes = list(sizes)
    if not sizes:
        return 1
    by_cores = max(1, (os.cpu_count() or 2) - 1)
    by_memory = (available_bytes() - RESERVE_BYTES) // estimate_bytes(max(sizes))
    return int(max(1, min(by_cores, by_memory, len(sizes), max_workers or by_cores)))


def peak_mb() -> float:
    """This process's peak memory so far."""
    info = psutil.Process().memory_info()
    if sys.platform == 'win32':
        return info.peak_wset / MB
    import resource
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return peak / MB if sys.platform == 'darwin' else peak * 1024 / MB
