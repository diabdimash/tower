# backend/jobs/compare_v1.py
"""The 'compare_v1' task: assess one imported scan with v2 and compare it with v1's results."""


def size(backend, scan_id: str) -> int:
    scan = backend.scans.get(scan_id)
    return scan.n_rows * scan.n_cols


def run(backend, job_id: str, scan_id: str) -> str:
    return backend.v1_comparison.compare_scan(job_id, scan_id)
