# backend/jobs/flaw_batch_run.py
"""
The 'flaw_batch_run' task: one flaw of a flaw batch run
(backend/domain/flaw_batch_run.py), assessed with the inputs and histogram
pinned for it when Assess was pressed, reporting as it goes so the run shows
progress and stops when cancelled. Safe to repeat: the assessment id is the
job's and the flaw's.
"""

from backend.domain.flaw_batch_run import FlawBatchRunParams
from backend.jobs import worker
from backend.jobs.assess_fatigue import assessment_id


def size(backend, flaw_id: str) -> int:
    return 0   # a flaw's crack growth needs far less memory than a scan's readings


def run(backend, job_id: str, flaw_id: str) -> str:
    wanted = assessment_id(job_id, flaw_id)
    if backend.fatigue.exists(wanted):   # saved just before an earlier run stopped
        return wanted
    pins = FlawBatchRunParams(**backend.jobs.store.params(job_id)).pins[flaw_id]
    return backend.fatigue.assess(flaw_id, progress=worker.report, assessment_id=wanted,
                                  inputs=pins.inputs, histogram=pins.histogram).id
