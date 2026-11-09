# backend/jobs/fatigue_run.py
"""
The 'fatigue_run' task: a flaw assessed from its screen (backend/services/
fatigue_runs.py), with the inputs and histogram pinned in the job's params,
reporting as it goes so the run can show progress and stop when cancelled.
"""

from backend.domain.fatigue_assessment import FlawInputs
from backend.domain.flaw import StressHistogram
from backend.jobs import worker
from backend.jobs.assess_fatigue import assessment_id


def size(backend, flaw_id: str) -> int:
    return 0   # a flaw's crack growth needs far less memory than a scan's readings


def run(backend, job_id: str, flaw_id: str) -> str:
    wanted = assessment_id(job_id, flaw_id)
    if backend.fatigue.exists(wanted):   # saved just before an earlier run stopped
        return wanted
    pins = backend.jobs.store.params(job_id)
    return backend.fatigue.assess(flaw_id, progress=worker.report, assessment_id=wanted,
                                  inputs=FlawInputs(**pins['inputs']),
                                  histogram=StressHistogram(**pins['histogram'])).id
