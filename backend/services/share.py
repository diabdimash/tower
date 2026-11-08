# backend/services/share.py
"""
Share (M7 slice 2): a batch, a selection of scans or one scan written as a
.corr package (services/packages.py) by a 'share' job, then offered for Save
As at /api/exports like any file a job writes (services/export_jobs.py).

Scans all in one batch travel with it, in the batch's order; other scans in
the order chosen. The package is what is stored when the job writes it.
"""

from datetime import datetime
from typing import List, Optional, Tuple

from backend.domain.package import ShareOrder, package_filename
from backend.domain.scan import Scan
from backend.services.export_jobs import ExportJobs, ExportStatus
from backend.services.packages import Report

SHARE_JOB = 'share'
KEY = 'package'


class ShareService:
    def __init__(self, scans, batch_service, packages, jobs, files: ExportJobs):
        self.scans = scans
        self.batch_service = batch_service
        self.packages = packages
        self.jobs = jobs
        self.files = files

    def start(self, order: ShareOrder) -> ExportStatus:
        """Queue writing the package as a job; the caller runs the job. Follow it at exports."""
        scans, batch_id = self.resolve(order)
        batch = self.batch_service.get(batch_id) if batch_id else None
        name = package_filename(batch.name if batch else None, scans[0].name if len(scans) == 1 else None,
                                len(scans), datetime.now(), selection=order.batch_id is None)
        self.files.prune()
        job = self.jobs.create(SHARE_JOB, [KEY], name=name, params={
            'scan_ids': [s.id for s in scans], 'batch_id': batch_id, 'history': order.history})
        return self.files.status(job.id)

    def resolve(self, order: ShareOrder) -> Tuple[List[Scan], Optional[str]]:
        """The scans to pack, in order, and the batch they travel as (None: no batch)."""
        if order.batch_id is not None:
            return self.batch_service.scans_of(order.batch_id), order.batch_id
        chosen = [self.scans.get(i) for i in dict.fromkeys(order.scan_ids)]   # ScanNotFound for an unknown one
        batches = {s.batch_id for s in chosen}
        if len(batches) == 1 and None not in batches:
            [batch_id] = batches
            wanted = {s.id for s in chosen}
            return [s for s in self.batch_service.scans_of(batch_id) if s.id in wanted], batch_id
        return chosen, None

    def size(self) -> int:
        return 1   # readings files are copied into the package, never read into memory

    def write(self, job_id: str, report: Report = lambda fraction, stage: None) -> str:
        """The job's task: write the package (once; a rerun finds it written)."""
        path = self.files.path(job_id)
        if not path.exists():
            params = self.jobs.store.params(job_id)
            scans = [self.scans.get(i) for i in params['scan_ids']]
            self.packages.write(path, scans, params['batch_id'], history=params['history'], report=report)
        return path.name
