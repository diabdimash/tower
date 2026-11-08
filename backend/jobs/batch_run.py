"""
The 'batch_run' task: one scan of a batch run (backend/domain/batch_run.py),
assessed with the readings version and inputs pinned for it when Assess was
pressed, reporting each window so the run shows progress and stops when
cancelled. Safe to repeat: the assessment id is the job's and the scan's.
"""

from backend.domain.batch_run import BatchRunParams
from backend.jobs import worker
from backend.jobs.assess import assessment_id


def size(backend, scan_id: str) -> int:
    scan = backend.scans.get(scan_id)
    return scan.n_rows * scan.n_cols


def run(backend, job_id: str, scan_id: str) -> str:
    wanted = assessment_id(job_id, scan_id)
    if backend.assessments.exists(wanted):   # saved just before an earlier run stopped
        return wanted
    pins = BatchRunParams(**backend.jobs.store.params(job_id)).pins[scan_id]
    return backend.assessments.assess(scan_id, progress=worker.report, assessment_id=wanted, inputs=pins.inputs,
                                      fingerprint=pins.readings_fingerprint).id
