# backend/jobs/import_package.py
"""The 'import_package' task: one of a package's scans made here (backend/services/package_import.py). Key: its id in the package."""


def size(backend, scan_id: str) -> int:
    return 1   # one readings version at a time


def run(backend, job_id: str, scan_id: str) -> str:
    return backend.package_import.import_scan(job_id, scan_id)
