# backend/jobs/export_flaw_batch.py
"""The 'export_flaw_batch' task: a flaw batch as an Excel workbook (backend/services/flaw_batch_export.py). Key: its id."""

from backend.jobs import worker


def size(backend, batch_id: str) -> int:
    return 0   # a flaw batch's answers and histograms are small


def run(backend, job_id: str, batch_id: str) -> str:
    return backend.flaw_batch_export.write(job_id, batch_id, worker.report)
