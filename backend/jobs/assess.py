# backend/jobs/assess.py
"""The 'assess' task: one corrosion assessment of a scan with its current inputs."""

import uuid

_NAMESPACE = uuid.UUID('6f1d8c62-55a3-4c1e-9d0b-3b7a2f4e9c10')


def assessment_id(job_id: str, scan_id: str) -> str:
    """The same id every time the job assesses this scan, so a resumed item never makes a second copy."""
    return uuid.uuid5(_NAMESPACE, f'{job_id}/{scan_id}').hex


def size(backend, scan_id: str) -> int:
    scan = backend.scans.get(scan_id)
    return scan.n_rows * scan.n_cols


def run(backend, job_id: str, scan_id: str) -> str:
    wanted = assessment_id(job_id, scan_id)
    if backend.assessments.exists(wanted):   # saved just before an earlier run stopped
        return wanted
    return backend.assessments.assess(scan_id, assessment_id=wanted).id
