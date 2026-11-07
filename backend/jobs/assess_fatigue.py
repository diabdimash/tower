# backend/jobs/assess_fatigue.py
"""The 'assess_fatigue' task: one fatigue assessment of a flaw with its current inputs and histogram."""

import uuid

_NAMESPACE = uuid.UUID('b2e4f6a8-1c3d-4e5f-8a7b-9c0d1e2f3a4b')


def assessment_id(job_id: str, flaw_id: str) -> str:
    """The same id every time the job assesses this flaw, so a resumed item never makes a second copy."""
    return uuid.uuid5(_NAMESPACE, f'{job_id}/{flaw_id}').hex


def size(backend, flaw_id: str) -> int:
    return 0   # a flaw's crack growth needs far less memory than a scan's readings


def run(backend, job_id: str, flaw_id: str) -> str:
    wanted = assessment_id(job_id, flaw_id)
    if backend.fatigue.exists(wanted):   # saved just before an earlier run stopped
        return wanted
    return backend.fatigue.assess(flaw_id, assessment_id=wanted).id
