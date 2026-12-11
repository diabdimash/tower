# backend/jobs/export_scan_results.py
"""The 'export_scan_results' task: one scan's results in the batch workbook (backend/services/batch_export.py). Key: the scan id."""

from backend.jobs import worker


def size(backend, scan_id: str) -> int:
    return backend.batch_export.size_scan(scan_id)


def run(backend, job_id: str, scan_id: str) -> str:
    return backend.batch_export.write_scan(job_id, scan_id, worker.report)
