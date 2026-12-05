# backend/services/activity.py
"""
Recent work for Home (M9 slice 2): the newest jobs, whether each is still
running, how far it has got, and what it was about, so a row can open it.
"""

from datetime import datetime, timezone
from typing import List, Optional

from backend.domain.job import JobActivity, JobSubject
from backend.store.jobs import STALE_AFTER, JobStore, is_live

# What a job is about, by kind: where its batch is in its params, or its one item is the thing
_BATCH_IN_PARAMS = {'batch_run': 'batch', 'export_batch': 'batch',
                    'flaw_batch_run': 'flaw_batch', 'export_flaw_batch': 'flaw_batch'}
_ITEM_IS = {'single_run': 'scan', 'export_readings': 'scan', 'fatigue_run': 'flaw'}


class ActivityService:
    def __init__(self, jobs: JobStore):
        self.jobs = jobs

    def recent(self, limit: int = 20) -> List[JobActivity]:
        """
        The newest jobs first; a job left running by a process that stopped shows as stopped, and so does
        one still queued long after it was made (its process stopped before starting it).
        """
        return [self._activity(job) for job in self.jobs.list()[:max(0, limit)]]

    def _activity(self, job) -> JobActivity:
        state = job.state
        if state == 'running' and not is_live(job):
            state = 'stopped'
        elif state == 'queued' and datetime.now(timezone.utc) - _aware(job.created_at) > STALE_AFTER:
            state = 'stopped'
        return JobActivity(id=job.id, kind=job.kind, name=job.name, state=state, created_at=job.created_at,
                           finished_at=job.finished_at, total=job.total, done=job.done, failed=job.failed,
                           cancelled=job.cancelled, about=self._about(job))

    def _about(self, job) -> Optional[JobSubject]:
        if job.kind in _BATCH_IN_PARAMS:
            batch_id = self.jobs.params(job.id).get('batch_id')
            return JobSubject(kind=_BATCH_IN_PARAMS[job.kind], id=batch_id) if batch_id else None
        if job.kind in _ITEM_IS:
            items = self.jobs.items(job.id)
            return JobSubject(kind=_ITEM_IS[job.kind], id=items[0].key) if len(items) == 1 else None
        return None


def _aware(when: datetime) -> datetime:
    return when if when.tzinfo else when.replace(tzinfo=timezone.utc)
