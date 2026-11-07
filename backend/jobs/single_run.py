"""
The 'single_run' task: a single run (backend/domain/single_run.py),
of the readings version and inputs pinned in the job's params, reporting
each window as it goes so the run can show progress and stop when cancelled.
"""

from backend.domain.single_run import RunPins
from backend.jobs import worker
from backend.jobs.assess import assessment_id


def size(backend, scan_id: str) -> int:
    scan = backend.scans.get(scan_id)
    return scan.n_rows * scan.n_cols


def run(backend, job_id: str, scan_id: str) -> str:
    wanted = assessment_id(job_id, scan_id)
    if backend.assessments.exists(wanted):   # saved just before an earlier run stopped
        return wanted
    pins = RunPins(**backend.jobs.store.params(job_id))
    return backend.assessments.assess(scan_id, progress=worker.report, assessment_id=wanted, inputs=pins.inputs,
                                      fingerprint=pins.readings_fingerprint).id
