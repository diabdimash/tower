# tests/job_tasks_for_tests.py
"""
A job task for test_backend_jobs.py, behaving according to its key:

    ok-*        returns the key
    fail-*      raises
    die-once-*  kills its worker process the first time, then succeeds
    die-*       kills its worker process every time
    slow-*      takes half a second
    steps-*     reports progress 30 times, a tenth of a second apart

Every run leaves a file in <data root>/runs, so tests can count runs per key.
Workers import this module by name, so it lives in its own file.
"""

import os
import time
import uuid

from backend.jobs import worker


def size(backend, key):
    return 10


def run(backend, job_id, key):
    runs = backend.data_root / 'runs'
    runs.mkdir(exist_ok=True)
    (runs / f'{key}.{uuid.uuid4().hex}').touch()
    if key.startswith('fail-'):
        raise ValueError(f'{key} is broken')
    if key.startswith('die-once-'):
        marker = backend.data_root / f'{key}.died'
        if not marker.exists():
            marker.touch()
            os._exit(1)
    elif key.startswith('die-'):
        os._exit(1)
    if key.startswith('slow-'):
        time.sleep(0.5)
    if key.startswith('steps-'):
        for step in range(30):
            worker.report(step / 30, f'Step: {step + 1} of 30')
            time.sleep(0.1)
        (runs / f'finished.{key}').touch()
    return key
