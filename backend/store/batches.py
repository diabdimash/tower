# backend/store/batches.py
"""Batches and which scans are in them: a scan is in at most one."""

import uuid
from datetime import datetime, timezone
from typing import Dict, List, Optional, Sequence

from backend.domain.batch import Batch
from backend.store.database import Database


class BatchNotFound(KeyError):
    pass


class BatchStore:
    def __init__(self, db: Database):
        self.db = db

    def add(self, name: str, description: Optional[str] = None, batch_id: Optional[str] = None,
            created_at: Optional[str] = None, v1_id: Optional[str] = None) -> Batch:
        """A new, empty batch; an import passes the id and v1's id, and adding it again changes nothing."""
        batch_id = batch_id or uuid.uuid4().hex
        with self.db.transaction() as conn:
            conn.execute('INSERT OR IGNORE INTO batches (id, name, description, created_at, v1_id) VALUES (?, ?, ?, ?, ?)',
                         (batch_id, name, description, created_at or datetime.now(timezone.utc).isoformat(), v1_id))
        return self.get(batch_id)

    def get(self, batch_id: str) -> Batch:
        with self.db.read() as conn:
            row = conn.execute(_SELECT + ' WHERE b.id = ? GROUP BY b.id', (batch_id,)).fetchone()
        if row is None:
            raise BatchNotFound(batch_id)
        return _batch(row)

    def list(self) -> List[Batch]:
        with self.db.read() as conn:
            rows = conn.execute(_SELECT + ' GROUP BY b.id ORDER BY b.created_at, b.id').fetchall()
        return [_batch(r) for r in rows]

    def from_v1_named(self, name: str) -> Optional[str]:
        """The one batch imported from v1 with this name, if exactly one is (a v1 package names its batch only)."""
        with self.db.read() as conn:
            rows = conn.execute('SELECT id FROM batches WHERE name = ? AND v1_id IS NOT NULL', (name,)).fetchall()
        return rows[0]['id'] if len(rows) == 1 else None

    def scan_ids(self, batch_id: str) -> List[str]:
        """In batch order."""
        with self.db.read() as conn:
            rows = conn.execute('SELECT scan_id FROM batch_scans WHERE batch_id = ? ORDER BY position, scan_id',
                                (batch_id,)).fetchall()
        return [r['scan_id'] for r in rows]

    def all_scan_ids(self) -> Dict[str, List[str]]:
        """Every batch's scans in batch order, in one read (batch id -> scan ids)."""
        with self.db.read() as conn:
            rows = conn.execute('SELECT batch_id, scan_id FROM batch_scans ORDER BY batch_id, position, scan_id').fetchall()
        found: Dict[str, List[str]] = {}
        for r in rows:
            found.setdefault(r['batch_id'], []).append(r['scan_id'])
        return found

    def names_by_scan(self) -> Dict[str, List[str]]:
        """The names of the batches each scan is in."""
        with self.db.read() as conn:
            rows = conn.execute('SELECT s.scan_id, b.name FROM batch_scans s JOIN batches b ON b.id = s.batch_id '
                                'ORDER BY b.created_at, b.id').fetchall()
        names: Dict[str, List[str]] = {}
        for r in rows:
            names.setdefault(r['scan_id'], []).append(r['name'])
        return names

    def rename(self, batch_id: str, name: str, description: Optional[str]) -> Batch:
        with self.db.transaction() as conn:
            if conn.execute('UPDATE batches SET name = ?, description = ? WHERE id = ?',
                            (name, description, batch_id)).rowcount == 0:
                raise BatchNotFound(batch_id)
        return self.get(batch_id)

    def batch_of(self, scan_ids: Sequence[str]) -> Dict[str, str]:
        """The batch each of these scans is in, for those in one."""
        with self.db.read() as conn:
            rows = conn.execute(f'SELECT scan_id, batch_id FROM batch_scans WHERE scan_id IN ({_marks(scan_ids)})',
                                list(scan_ids)).fetchall()
        return {r['scan_id']: r['batch_id'] for r in rows}

    def move_scans(self, batch_id: str, scan_ids: Sequence[str]) -> None:
        """Put the scans at the end of the batch, in the order given, taking each out of any other batch."""
        with self.db.transaction() as conn:
            self._exists(conn, batch_id)
            conn.execute(f'DELETE FROM batch_scans WHERE scan_id IN ({_marks(scan_ids)}) AND batch_id != ?',
                         [*scan_ids, batch_id])
            there = {r['scan_id'] for r in conn.execute('SELECT scan_id FROM batch_scans WHERE batch_id = ?', (batch_id,))}
            last = conn.execute('SELECT COALESCE(MAX(position) + 1, 0) FROM batch_scans WHERE batch_id = ?',
                                (batch_id,)).fetchone()[0]
            new = [s for s in dict.fromkeys(scan_ids) if s not in there]
            conn.executemany('INSERT INTO batch_scans (batch_id, scan_id, position) VALUES (?, ?, ?)',
                             [(batch_id, s, last + i) for i, s in enumerate(new)])

    def remove_scans(self, batch_id: str, scan_ids: Sequence[str]) -> None:
        """Take the scans out of the batch; the scans themselves stay."""
        with self.db.transaction() as conn:
            self._exists(conn, batch_id)
            conn.execute(f'DELETE FROM batch_scans WHERE batch_id = ? AND scan_id IN ({_marks(scan_ids)})',
                         [batch_id, *scan_ids])

    def set_order(self, batch_id: str, scan_ids: Sequence[str]) -> None:
        """The batch's scans in this order; the caller gives exactly its scans."""
        with self.db.transaction() as conn:
            self._exists(conn, batch_id)
            conn.executemany('UPDATE batch_scans SET position = ? WHERE batch_id = ? AND scan_id = ?',
                             [(i, batch_id, s) for i, s in enumerate(scan_ids)])

    def delete(self, batch_id: str) -> None:
        """The batch only: its scans stay, in no batch."""
        with self.db.transaction() as conn:
            if conn.execute('DELETE FROM batches WHERE id = ?', (batch_id,)).rowcount == 0:
                raise BatchNotFound(batch_id)

    @staticmethod
    def _exists(conn, batch_id: str) -> None:
        if conn.execute('SELECT 1 FROM batches WHERE id = ?', (batch_id,)).fetchone() is None:
            raise BatchNotFound(batch_id)

    def add_scan(self, batch_id: str, scan_id: str, position: Optional[int] = None) -> None:
        """
        Put the scan in the batch (last, unless a position is given); already
        there, or in another batch, changes nothing. v1's import uses it;
        moving a scan between batches is move_scans.
        """
        with self.db.transaction() as conn:
            if position is None:
                position = conn.execute('SELECT COALESCE(MAX(position) + 1, 0) FROM batch_scans WHERE batch_id = ?',
                                        (batch_id,)).fetchone()[0]
            conn.execute('INSERT OR IGNORE INTO batch_scans (batch_id, scan_id, position) VALUES (?, ?, ?)',
                         (batch_id, scan_id, position))


def _marks(values: Sequence[str]) -> str:
    return ', '.join('?' * len(values))


_SELECT = """
    SELECT b.*, COUNT(s.scan_id) AS n_scans
    FROM batches b LEFT JOIN batch_scans s ON s.batch_id = b.id
"""


def _batch(row) -> Batch:
    return Batch(id=row['id'], name=row['name'], description=row['description'], created_at=row['created_at'],
                 n_scans=row['n_scans'])
