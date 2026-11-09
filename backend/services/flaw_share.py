# backend/services/flaw_share.py
"""
Sharing flaws (M8 slice 10): a flaw batch, a selection of flaws or one flaw
written as a .flaw package (services/flaw_packages.py) by a 'share_flaws' job,
then offered for Save As at /api/exports like any file a job writes, as
services/share.py does for scans.

Flaws all in one flaw batch travel with it, in the batch's order; other flaws
in the order chosen. The package is what is stored when the job writes it.
"""

from datetime import datetime
from typing import List, Optional, Tuple

from backend.domain.flaw import Flaw
from backend.domain.flaw_package import FlawShareOrder
from backend.domain.package import package_filename
from backend.services.export_jobs import ExportJobs, ExportStatus
from backend.services.packages import Report

FLAW_SHARE_JOB = 'share_flaws'
KEY = 'package'


class FlawShareService:
    def __init__(self, flaws, flaw_batches, flaw_packages, jobs, files: ExportJobs):
        self.flaws = flaws
        self.flaw_batches = flaw_batches
        self.flaw_packages = flaw_packages
        self.jobs = jobs
        self.files = files

    def start(self, order: FlawShareOrder) -> ExportStatus:
        """Queue writing the package as a job; the caller runs the job. Follow it at exports."""
        flaws, batch_id = self.resolve(order)
        batch = self.flaw_batches.get(batch_id) if batch_id else None
        name = package_filename(batch.name if batch else None, flaws[0].name if len(flaws) == 1 else None,
                                len(flaws), datetime.now(), selection=order.batch_id is None, kind='flaw')
        self.files.prune()
        job = self.jobs.create(FLAW_SHARE_JOB, [KEY], name=name, params={
            'flaw_ids': [f.id for f in flaws], 'batch_id': batch_id, 'history': order.history})
        return self.files.status(job.id)

    def resolve(self, order: FlawShareOrder) -> Tuple[List[Flaw], Optional[str]]:
        """The flaws to pack, in order, and the flaw batch they travel as (None: no batch)."""
        if order.batch_id is not None:
            self.flaw_batches.get(order.batch_id)   # FlawBatchNotFound
            return [self.flaws.get(i) for i in self.flaw_batches.flaw_ids(order.batch_id)], order.batch_id
        chosen = [self.flaws.get(i) for i in dict.fromkeys(order.flaw_ids)]   # FlawNotFound for an unknown one
        batches = {self.flaw_batches.batch_of(f.id) for f in chosen}
        if len(batches) == 1 and None not in batches:
            [batch_id] = batches
            wanted = {f.id for f in chosen}
            return [self.flaws.get(i) for i in self.flaw_batches.flaw_ids(batch_id) if i in wanted], batch_id
        return chosen, None

    def write(self, job_id: str, report: Report = lambda fraction, stage: None) -> str:
        """The job's task: write the package (once; a rerun finds it written)."""
        path = self.files.path(job_id)
        if not path.exists():
            params = self.jobs.store.params(job_id)
            flaws = [self.flaws.get(i) for i in params['flaw_ids']]
            self.flaw_packages.write(path, flaws, params['batch_id'], history=params['history'], report=report)
        return path.name
