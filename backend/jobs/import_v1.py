# backend/jobs/import_v1.py
"""The 'import_v1' task: one v1 dataset brought across as a scan. Params: v1_root."""

from pathlib import Path


def size(backend, dataset_id: str) -> int:
    return 0   # copying readings needs far less memory than assessing them


def run(backend, job_id: str, dataset_id: str) -> str:
    v1_root = backend.jobs.store.params(job_id)['v1_root']
    return backend.v1_import.import_scan(Path(v1_root), dataset_id)
