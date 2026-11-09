"""The 'import_flaw_package' task: one of a .flaw's flaws made here (backend/services/flaw_package_import.py). Key: its id in the package."""


def size(backend, flaw_id: str) -> int:
    return 1


def run(backend, job_id: str, flaw_id: str) -> str:
    return backend.flaw_package_import.import_flaw(job_id, flaw_id)
