"""The 'share_flaws' task: flaws written as a .flaw package (backend/services/flaw_share.py). Key: 'package'."""

from backend.jobs import worker


def size(backend, key: str) -> int:
    return 1   # histogram files are copied into the package, never read into memory but to check them


def run(backend, job_id: str, key: str) -> str:
    return backend.flaw_share.write(job_id, worker.report)
