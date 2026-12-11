# backend/store/jobs.py
"""
Jobs and their items. Only the process running a job writes to it; workers
never touch these tables.
"""

import json
import os
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

import psutil

from backend.domain.job import ItemState, Job, JobItem, JobState
from backend.store.database import Database

# A running job whose heartbeat is older than this, or whose process is gone,
# was left by a process that stopped; it can be resumed.
STALE_AFTER = timedelta(seconds=30)


class JobNotFound(KeyError):
    pass


class JobBusy(Exception):
    """Another process is running the job."""


class JobFinished(Exception):
    """Every item of the job has already been run."""


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class JobStore:
    def __init__(self, db: Database):
        self.db = db

    def create(self, kind: str, keys: Iterable[str], name: Optional[str] = None,
               params: Optional[Dict[str, Any]] = None) -> Job:
        """A queued job with one pending item per distinct key, in the given order."""
        with self.db.transaction() as conn:
            job_id = _insert(conn, kind, keys, name, params)
        return self.get(job_id)

    def create_unless_pending(self, kind: str, key: str, name: Optional[str] = None,
                              params: Optional[Dict[str, Any]] = None) -> Tuple[Job, bool]:
        """
        A queued one-item job for the key, unless a job of this kind still has
        that key to run: then that job, and False. Checked and created in one
        transaction, so two callers at once never both create one.
        """
        with self.db.transaction() as conn:
            row = conn.execute("SELECT j.id FROM jobs j JOIN job_items i ON i.job_id = j.id "
                               "WHERE j.kind = ? AND i.item_key = ? AND i.state = 'pending' "
                               'ORDER BY j.created_at DESC LIMIT 1', (kind, key)).fetchone()
            job_id, created = (row['id'], False) if row else (_insert(conn, kind, [key], name, params), True)
        return self.get(job_id), created

    def latest_with_key(self, kind: str, key: str) -> Optional[Job]:
        """The newest job of this kind with an item for the key."""
        with self.db.read() as conn:
            row = conn.execute('SELECT j.id FROM jobs j JOIN job_items i ON i.job_id = j.id '
                               'WHERE j.kind = ? AND i.item_key = ? ORDER BY j.created_at DESC, j.rowid DESC LIMIT 1',
                               (kind, key)).fetchone()
        return self.get(row['id']) if row else None

    def newest_failed_items(self, kinds: Sequence[str]) -> Dict[str, Tuple[str, Optional[str]]]:
        """Key -> (job id, error), for each key whose newest job of these kinds failed on it."""
        marks = ', '.join('?' * len(kinds))
        with self.db.read() as conn:
            rows = conn.execute(
                'SELECT item_key, job_id, state, error FROM ('
                '  SELECT i.item_key, i.job_id, i.state, i.error, ROW_NUMBER() OVER ('
                '    PARTITION BY i.item_key ORDER BY j.created_at DESC, j.rowid DESC) AS newest'
                f'  FROM job_items i JOIN jobs j ON j.id = i.job_id WHERE j.kind IN ({marks})'
                ') WHERE newest = 1 AND state = ?', (*kinds, 'failed')).fetchall()
        return {r['item_key']: (r['job_id'], r['error']) for r in rows}

    def latest_with_param(self, kind: str, name: str, value: str) -> Optional[Job]:
        """The newest job of this kind whose params have name = value."""
        with self.db.read() as conn:
            row = conn.execute('SELECT id FROM jobs WHERE kind = ? AND json_extract(params_json, ?) = ? '
                               'ORDER BY created_at DESC, rowid DESC LIMIT 1', (kind, f'$.{name}', value)).fetchone()
        return self.get(row['id']) if row else None

    def with_pending_key(self, kind: str, key: str) -> List[Job]:
        """Jobs of this kind that still have the key to run, newest first."""
        with self.db.read() as conn:
            rows = conn.execute("SELECT DISTINCT j.id, j.created_at FROM jobs j JOIN job_items i ON i.job_id = j.id "
                                "WHERE j.kind = ? AND i.item_key = ? AND i.state = 'pending' "
                                'ORDER BY j.created_at DESC', (kind, key)).fetchall()
        return [self.get(r['id']) for r in rows]

    def by_kind(self, kind: str, states: Sequence[JobState]) -> List[Job]:
        """Jobs of this kind in these states, oldest first."""
        marks = ', '.join('?' * len(states))
        with self.db.read() as conn:
            rows = conn.execute(_JOB_SELECT + f' WHERE j.kind = ? AND j.state IN ({marks}) GROUP BY j.id '
                                'ORDER BY j.created_at, j.id', (kind, *states)).fetchall()
        return [_job(r) for r in rows]

    def get(self, job_id: str) -> Job:
        with self.db.read() as conn:
            row = conn.execute(_JOB_SELECT + ' WHERE j.id = ? GROUP BY j.id', (job_id,)).fetchone()
        if row is None:
            raise JobNotFound(job_id)
        return _job(row)

    def params(self, job_id: str) -> Dict[str, Any]:
        with self.db.read() as conn:
            row = conn.execute('SELECT params_json FROM jobs WHERE id = ?', (job_id,)).fetchone()
        if row is None:
            raise JobNotFound(job_id)
        return json.loads(row['params_json'] or '{}')

    def list(self, states: Optional[Iterable[JobState]] = None, limit: Optional[int] = None) -> List[Job]:
        """Newest first; the newest `limit` only, when given (jobs are never deleted, so the full list only grows)."""
        sql, args = _JOB_SELECT, ()
        if states is not None:
            states = tuple(states)
            sql += f" WHERE j.state IN ({', '.join('?' * len(states))})"
            args = states
        sql += ' GROUP BY j.id ORDER BY j.created_at DESC, j.id'
        if limit is not None:
            sql += ' LIMIT ?'
            args = (*args, max(0, limit))
        with self.db.read() as conn:
            rows = conn.execute(sql, args).fetchall()
        return [_job(r) for r in rows]

    def resumable(self) -> List[Job]:
        """Jobs with items still to run that no process is running."""
        return [j for j in self.list(('queued', 'running', 'cancelled')) if not is_live(j)]

    def items(self, job_id: str, state: Optional[ItemState] = None) -> List[JobItem]:
        sql, args = 'SELECT * FROM job_items WHERE job_id = ?', (job_id,)
        if state is not None:
            sql += ' AND state = ?'
            args += (state,)
        with self.db.read() as conn:
            rows = conn.execute(sql + ' ORDER BY position', args).fetchall()
        return [_item(r) for r in rows]

    def claim(self, job_id: str) -> Job:
        """
        Mark the job running in this process. Cancelled items become pending
        again, so a cancelled job carries on where it stopped.
        """
        with self.db.transaction() as conn:
            row = conn.execute(_JOB_SELECT + ' WHERE j.id = ? GROUP BY j.id', (job_id,)).fetchone()
            if row is None:
                raise JobNotFound(job_id)
            job = _job(row)
            if is_live(job):
                raise JobBusy(f'job {job_id} is being run by another process')
            if job.pending + job.cancelled == 0:
                raise JobFinished(job_id)
            conn.execute("UPDATE job_items SET state = 'pending' WHERE job_id = ? AND state = 'cancelled'", (job_id,))
            now = _now()
            conn.execute("UPDATE jobs SET state = 'running', started_at = COALESCE(started_at, ?), "
                         'finished_at = NULL, heartbeat_at = ?, runner_pid = ? WHERE id = ?', (now, now, os.getpid(), job_id))
        return self.get(job_id)

    def heartbeat(self, job_id: str) -> None:
        with self.db.transaction() as conn:
            conn.execute('UPDATE jobs SET heartbeat_at = ? WHERE id = ?', (_now(), job_id))

    def start_attempt(self, job_id: str, position: int) -> None:
        with self.db.transaction() as conn:
            conn.execute('UPDATE job_items SET attempts = attempts + 1 WHERE job_id = ? AND position = ?',
                         (job_id, position))

    def finish_item(self, job_id: str, position: int, state: ItemState, result: Optional[str] = None,
                    error: Optional[str] = None, seconds: Optional[float] = None,
                    peak_mb: Optional[float] = None) -> JobItem:
        with self.db.transaction() as conn:
            now = _now()
            conn.execute('UPDATE job_items SET state = ?, result = ?, error = ?, seconds = ?, peak_mb = ?, '
                         'finished_at = ? WHERE job_id = ? AND position = ?',
                         (state, result, error, seconds, peak_mb, now, job_id, position))
            conn.execute('UPDATE jobs SET heartbeat_at = ? WHERE id = ?', (now, job_id))
            row = conn.execute('SELECT * FROM job_items WHERE job_id = ? AND position = ?',
                               (job_id, position)).fetchone()
        return _item(row)

    def stop(self, job_id: str, cancelled: bool) -> Job:
        """The job is no longer running: finished, or cancelled with its pending items marked so."""
        with self.db.transaction() as conn:
            if cancelled:
                conn.execute("UPDATE job_items SET state = 'cancelled' WHERE job_id = ? AND state = 'pending'",
                             (job_id,))
            conn.execute('UPDATE jobs SET state = ?, finished_at = ?, heartbeat_at = NULL WHERE id = ?',
                         ('cancelled' if cancelled else 'finished', _now(), job_id))
        return self.get(job_id)

    def release(self, job_id: str) -> None:
        """
        Give the job up without changing its items, after an unexpected error
        in this process, so it can be resumed straight away.
        """
        with self.db.transaction() as conn:
            conn.execute('UPDATE jobs SET heartbeat_at = NULL WHERE id = ?', (job_id,))


def _insert(conn, kind: str, keys: Iterable[str], name: Optional[str], params: Optional[Dict[str, Any]]) -> str:
    """A queued job with one pending item per distinct key, in the given order."""
    keys = list(dict.fromkeys(keys))
    job_id = uuid.uuid4().hex
    conn.execute("INSERT INTO jobs (id, kind, name, state, created_at, params_json) "
                 "VALUES (?, ?, ?, 'queued', ?, ?)", (job_id, kind, name, _now(), json.dumps(params or {})))
    conn.executemany("INSERT INTO job_items (job_id, position, item_key, state) VALUES (?, ?, ?, 'pending')",
                     [(job_id, i, key) for i, key in enumerate(keys)])
    return job_id


_JOB_SELECT = """
    SELECT j.*,
           COUNT(i.position) AS total,
           COALESCE(SUM(i.state = 'pending'), 0)   AS n_pending,
           COALESCE(SUM(i.state = 'done'), 0)      AS n_done,
           COALESCE(SUM(i.state = 'failed'), 0)    AS n_failed,
           COALESCE(SUM(i.state = 'cancelled'), 0) AS n_cancelled
    FROM jobs j LEFT JOIN job_items i ON i.job_id = j.id
"""


def is_live(job: Job) -> bool:
    """Some process is running the job now."""
    return (job.state == 'running' and job.heartbeat_at is not None
            and datetime.now(timezone.utc) - job.heartbeat_at < STALE_AFTER
            and job.runner_pid is not None and psutil.pid_exists(job.runner_pid))


def _job(row) -> Job:
    return Job(id=row['id'], kind=row['kind'], name=row['name'], state=row['state'],
               created_at=row['created_at'], started_at=row['started_at'], finished_at=row['finished_at'],
               heartbeat_at=row['heartbeat_at'], runner_pid=row['runner_pid'], total=row['total'], pending=row['n_pending'],
               done=row['n_done'], failed=row['n_failed'], cancelled=row['n_cancelled'])


def _item(row) -> JobItem:
    return JobItem(position=row['position'], key=row['item_key'], state=row['state'], attempts=row['attempts'],
                   result=row['result'], error=row['error'], seconds=row['seconds'], peak_mb=row['peak_mb'],
                   finished_at=row['finished_at'])
