# backend/store/batches.py
"""Batches and which scans are in them."""

import uuid
from datetime import datetime, timezone
from typing import Dict, List, Optional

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

    def scan_ids(self, batch_id: str) -> List[str]:
        """In batch order."""
        with self.db.read() as conn:
            rows = conn.execute('SELECT scan_id FROM batch_scans WHERE batch_id = ? ORDER BY position, scan_id',
                                (batch_id,)).fetchall()
        return [r['scan_id'] for r in rows]

    def names_by_scan(self) -> Dict[str, List[str]]:
        """The names of the batches each scan is in."""
        with self.db.read() as conn:
            rows = conn.execute('SELECT s.scan_id, b.name FROM batch_scans s JOIN batches b ON b.id = s.batch_id '
                                'ORDER BY b.created_at, b.id').fetchall()
        names: Dict[str, List[str]] = {}
        for r in rows:
            names.setdefault(r['scan_id'], []).append(r['name'])
        return names

    def add_scan(self, batch_id: str, scan_id: str, position: Optional[int] = None) -> None:
        """Put the scan in the batch (last, unless a position is given); already there changes nothing."""
        with self.db.transaction() as conn:
            if position is None:
                position = conn.execute('SELECT COALESCE(MAX(position) + 1, 0) FROM batch_scans WHERE batch_id = ?',
                                        (batch_id,)).fetchone()[0]
            conn.execute('INSERT OR IGNORE INTO batch_scans (batch_id, scan_id, position) VALUES (?, ?, ?)',
                         (batch_id, scan_id, position))


_SELECT = """
    SELECT b.*, COUNT(s.scan_id) AS n_scans
    FROM batches b LEFT JOIN batch_scans s ON s.batch_id = b.id
"""


def _batch(row) -> Batch:
    return Batch(id=row['id'], name=row['name'], description=row['description'], created_at=row['created_at'],
                 n_scans=row['n_scans'])
