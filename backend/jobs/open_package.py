# backend/jobs/open_package.py
"""The 'open_package' task: a received package checked and compared with this machine (backend/services/package_import.py)."""

from backend.jobs import worker


def size(backend, key: str) -> int:
    return 1   # readings are read one version at a time to check them


def run(backend, job_id: str, key: str) -> str:
    return backend.package_import.open(job_id, worker.report)
