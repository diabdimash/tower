# backend/services/export_jobs.py
"""
Files written by a job to be saved elsewhere (a scan's readings, a batch's
workbook, a package): how one is getting on, and the file once written. Each
is one job with one item, written to <folder>/<job id><its kind's extension>
and offered under the job's name. Written
files are there to be downloaded, not kept: they go after a day.
"""

import time
from pathlib import Path
from typing import Literal, Mapping, Optional, Tuple

from pydantic import BaseModel, ConfigDict

from backend.domain.filenames import safe_filename  # noqa: F401 (the exports' names use it)

KEEP_EXPORTS_SECONDS = 24 * 3600


class ExportStatus(BaseModel):
    model_config = ConfigDict(frozen=True)

    job_id: str
    state: Literal['working', 'ready', 'failed']
    filename: str                    # the name the file is offered under
    error: Optional[str] = None      # why it failed
    progress: Optional[float] = None   # working: how far it has got (0..1), when the export says
    stage: Optional[str] = None        # working: what it is doing, e.g. "Scan 12 of 340"


class ExportNotFound(KeyError):
    pass


class ExportNotReady(Exception):
    """The file is still being written, or writing it failed."""


class ExportJobs:
    def __init__(self, jobs, folder: Path, kinds: Mapping[str, str]):
        """kinds: each job kind written here, with its file's extension ('.xlsx', '.corr')."""
        self.jobs = jobs
        self.folder = Path(folder)
        self.kinds = dict(kinds)

    def status(self, job_id: str) -> ExportStatus:
        job = self.jobs.get(job_id)
        if job.kind not in self.kinds:
            raise ExportNotFound(job_id)
        item = self.jobs.items(job_id)[0]
        if item.state == 'done':
            return ExportStatus(job_id=job_id, state='ready', filename=job.name)
        if item.state == 'pending' and job.state != 'cancelled':
            reported = next(iter(self.jobs.progress(job_id)), None)
            return ExportStatus(job_id=job_id, state='working', filename=job.name,
                                progress=reported.fraction if reported else None,
                                stage=reported.stage if reported else None)
        error = (item.error or 'cancelled').splitlines()[0]   # the message, not the traceback
        return ExportStatus(job_id=job_id, state='failed', filename=job.name, error=error)

    def file(self, job_id: str) -> Tuple[Path, str]:
        """The written file and the name to offer it under."""
        status = self.status(job_id)
        path = self.path(job_id)
        if status.state != 'ready' or not path.exists():
            raise ExportNotReady(status.error or f'{status.filename} is still being written')
        return path, status.filename

    def path(self, job_id: str) -> Path:
        return self.folder / f'{job_id}{self.kinds[self.jobs.get(job_id).kind]}'

    def prune(self) -> None:
        if not self.folder.exists():
            return
        cutoff = time.time() - KEEP_EXPORTS_SECONDS
        for path in [p for extension in set(self.kinds.values()) for p in self.folder.glob(f'*{extension}')]:
            try:
                if path.stat().st_mtime < cutoff:
                    path.unlink()
            except OSError:
                pass   # being downloaded right now; next time

