# backend/jobs/export_readings.py
"""The 'export_readings' task: one scan's readings as an Excel workbook. Params: an ExportRequest."""


def size(backend, scan_id: str) -> int:
    scan = backend.scans.get(scan_id)
    return scan.n_rows * scan.n_cols


def run(backend, job_id: str, scan_id: str) -> str:
    return backend.readings_export.write(job_id, scan_id)
