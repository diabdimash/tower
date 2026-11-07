# backend/jobs/import_v1.py
"""The 'import_v1' task: one v1 dataset as a scan, or one fatigue session as a flaw. Params: v1_root."""

from pathlib import Path


def size(backend, key: str) -> int:
    return 0   # copying readings needs far less memory than assessing them


def run(backend, job_id: str, key: str) -> str:
    v1_root = backend.jobs.store.params(job_id)['v1_root']
    return backend.v1_import.import_item(Path(v1_root), key)
