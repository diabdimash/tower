# backend/jobs/compress.py
"""The 'compress' task: one scan's pinned readings compressed into a new version (backend/services/compress.py)."""


def size(backend, scan_id: str) -> int:
    scan = backend.scans.get(scan_id)
    return scan.n_rows * scan.n_cols


def run(backend, job_id: str, scan_id: str) -> str:
    return backend.compress.compress(job_id, scan_id)
