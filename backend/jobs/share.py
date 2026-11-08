# backend/jobs/share.py
"""The 'share' task: scans written as a .corr package (backend/services/share.py). Key: 'package'."""

from backend.jobs import worker


def size(backend, key: str) -> int:
    return backend.share.size()


def run(backend, job_id: str, key: str) -> str:
    return backend.share.write(job_id, worker.report)
