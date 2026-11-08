# backend/jobs/export_batch.py
"""The 'export_batch' task: a batch as v1's Excel workbook (backend/services/batch_export.py). Key: the batch id."""

from backend.jobs import worker


def size(backend, batch_id: str) -> int:
    return backend.batch_export.size(batch_id)


def run(backend, job_id: str, batch_id: str) -> str:
    return backend.batch_export.write(job_id, batch_id, worker.report)
