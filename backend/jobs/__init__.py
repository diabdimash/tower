# backend/jobs/__init__.py
"""
The job runner: long work run item by item in worker processes.

A task is a module with two functions:

    size(backend, key) -> int     readings the item works on, for the memory estimate
    run(backend, job_id, key) -> str
        does the item and returns its result (e.g. an assessment id). It must
        be safe to run twice for the same job and key: an item that was running
        when a process stopped is run again on resume.

TASKS maps a job kind to its task module. Workers import the module by name,
so tasks must live in importable modules. What a task needs beyond its key
(e.g. the folder an import reads) is in the job's params.
"""

TASKS = {
    'assess': 'backend.jobs.assess',
    'single_run': 'backend.jobs.single_run',
    'batch_run': 'backend.jobs.batch_run',
    'assess_fatigue': 'backend.jobs.assess_fatigue',
    'fatigue_run': 'backend.jobs.fatigue_run',
    'flaw_batch_run': 'backend.jobs.flaw_batch_run',
    'import_v1': 'backend.jobs.import_v1',
    'compare_v1': 'backend.jobs.compare_v1',
    'export_readings': 'backend.jobs.export_readings',
    'export_batch': 'backend.jobs.export_batch',
    'export_scan_results': 'backend.jobs.export_scan_results',
    'export_flaw_batch': 'backend.jobs.export_flaw_batch',
    'compress': 'backend.jobs.compress',
    'share': 'backend.jobs.share',
    'open_package': 'backend.jobs.open_package',
    'import_package': 'backend.jobs.import_package',
    'share_flaws': 'backend.jobs.share_flaws',
    'import_flaw_package': 'backend.jobs.import_flaw_package',
}
