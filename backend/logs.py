# backend/logs.py
"""Where Tower 2 logs: one ASCII file a day in the data folder's logs folder, shared by the app and its job workers."""

import logging
import os
from datetime import date
from pathlib import Path

LOGS = 'logs'   # in the data folder
FORMAT = '%(asctime)s %(levelname)s %(name)s: %(message)s'


def log_file_for(logs: Path, day: date) -> Path:
    return logs / f'app_{day:%Y%m%d}.log'


def file_handler(path: Path) -> logging.FileHandler:
    """Anything outside ASCII written as escapes: frozen builds have failed on it before."""
    handler = logging.FileHandler(path, encoding='ascii', errors='backslashreplace')
    handler.setFormatter(logging.Formatter(FORMAT))
    return handler


def log_from_worker(data_root: Path) -> None:
    """
    A job worker's warnings and errors, to the app's file for today. The worker
    is a process of its own, so without this they would go nowhere.
    """
    logs = Path(data_root) / LOGS
    try:
        logs.mkdir(parents=True, exist_ok=True)
        handler = file_handler(log_file_for(logs, date.today()))
    except OSError:
        return   # no log is better than no worker
    handler.setFormatter(logging.Formatter(FORMAT.replace('%(name)s', f'%(name)s [worker {os.getpid()}]')))
    handler.setLevel(logging.WARNING)
    root = logging.getLogger()
    root.addHandler(handler)
    if root.level > logging.WARNING or root.level == logging.NOTSET:
        root.setLevel(logging.WARNING)
