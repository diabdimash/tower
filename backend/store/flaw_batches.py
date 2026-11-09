# backend/store/flaw_batches.py
"""Flaw batches and which flaws are in them."""

import uuid
from datetime import datetime, timezone
from typing import Dict, List, Optional

from backend.domain.flaw_batch import FlawBatch
from backend.store.database import Database


class FlawBatchNotFound(KeyError):
    pass


class FlawBatchStore:
    def __init__(self, db: Database):
        self.db = db

    def add(self, name: str, description: Optional[str] = None, batch_id: Optional[str] = None,
            created_at: Optional[str] = None, v1_id: Optional[str] = None) -> FlawBatch:
        """A new, empty flaw batch; an import passes the id and v1's id, and adding it again changes nothing."""
        batch_id = batch_id or uuid.uuid4().hex
        with self.db.transaction() as conn:
            conn.execute('INSERT OR IGNORE INTO flaw_batches (id, name, description, created_at, v1_id) '
                         'VALUES (?, ?, ?, ?, ?)',
                         (batch_id, name, description, created_at or datetime.now(timezone.utc).isoformat(), v1_id))
        return self.get(batch_id)

    def get(self, batch_id: str) -> FlawBatch:
        with self.db.read() as conn:
            row = conn.execute(_SELECT + ' WHERE b.id = ? GROUP BY b.id', (batch_id,)).fetchone()
        if row is None:
            raise FlawBatchNotFound(batch_id)
        return _batch(row)

    def list(self) -> List[FlawBatch]:
        with self.db.read() as conn:
            rows = conn.execute(_SELECT + ' GROUP BY b.id ORDER BY b.created_at, b.id').fetchall()
        return [_batch(r) for r in rows]

    def flaw_ids(self, batch_id: str) -> List[str]:
        """In batch order."""
        with self.db.read() as conn:
            rows = conn.execute('SELECT flaw_id FROM flaw_batch_flaws WHERE batch_id = ? ORDER BY position, flaw_id',
                                (batch_id,)).fetchall()
        return [r['flaw_id'] for r in rows]

    def add_flaw(self, batch_id: str, flaw_id: str, position: Optional[int] = None) -> None:
        """
        Put the flaw in the batch (last, unless a position is given), taking it
        out of any other: a flaw is in at most one flaw batch. Already there changes nothing.
        """
        with self.db.transaction() as conn:
            conn.execute('DELETE FROM flaw_batch_flaws WHERE flaw_id = ? AND batch_id != ?', (flaw_id, batch_id))
            if position is None:
                position = conn.execute('SELECT COALESCE(MAX(position) + 1, 0) FROM flaw_batch_flaws '
                                        'WHERE batch_id = ?', (batch_id,)).fetchone()[0]
            conn.execute('INSERT OR IGNORE INTO flaw_batch_flaws (batch_id, flaw_id, position) VALUES (?, ?, ?)',
                         (batch_id, flaw_id, position))


    def remove_flaw(self, flaw_id: str) -> None:
        """Take the flaw out of its batch, if it is in one; it is then assessed on its own."""
        with self.db.transaction() as conn:
            conn.execute('DELETE FROM flaw_batch_flaws WHERE flaw_id = ?', (flaw_id,))

    def memberships(self) -> Dict[str, str]:
        """Flaw id -> the flaw batch it is in, for every flaw in one."""
        with self.db.read() as conn:
            return {r['flaw_id']: r['batch_id'] for r in conn.execute('SELECT flaw_id, batch_id FROM flaw_batch_flaws')}

    def rename(self, batch_id: str, name: str, description: Optional[str]) -> FlawBatch:
        with self.db.transaction() as conn:
            if conn.execute('UPDATE flaw_batches SET name = ?, description = ? WHERE id = ?',
                            (name, description, batch_id)).rowcount == 0:
                raise FlawBatchNotFound(batch_id)
        return self.get(batch_id)

    def reorder(self, batch_id: str, flaw_ids: List[str]) -> None:
        """Every flaw in the batch, in its new order; the caller checks they are exactly the batch's."""
        with self.db.transaction() as conn:
            for position, flaw_id in enumerate(flaw_ids):
                conn.execute('UPDATE flaw_batch_flaws SET position = ? WHERE batch_id = ? AND flaw_id = ?',
                             (position, batch_id, flaw_id))

    def set_positions(self, batch_id: str, positions: Dict[str, int]) -> None:
        """The places of those of these flaws already in the batch; the others take theirs as they join."""
        with self.db.transaction() as conn:
            conn.executemany('UPDATE flaw_batch_flaws SET position = ? WHERE batch_id = ? AND flaw_id = ?',
                             [(n, batch_id, flaw_id) for flaw_id, n in positions.items()])

    def delete(self, batch_id: str) -> None:
        """The batch; its flaws stay, in no batch."""
        with self.db.transaction() as conn:
            if conn.execute('DELETE FROM flaw_batches WHERE id = ?', (batch_id,)).rowcount == 0:
                raise FlawBatchNotFound(batch_id)

    def batch_of(self, flaw_id: str) -> Optional[str]:
        """The flaw batch the flaw is in, if any."""
        with self.db.read() as conn:
            row = conn.execute('SELECT batch_id FROM flaw_batch_flaws WHERE flaw_id = ?', (flaw_id,)).fetchone()
        return row['batch_id'] if row else None


_SELECT = """
    SELECT b.*, COUNT(f.flaw_id) AS n_flaws
    FROM flaw_batches b LEFT JOIN flaw_batch_flaws f ON f.batch_id = b.id
"""


def _batch(row) -> FlawBatch:
    return FlawBatch(id=row['id'], name=row['name'], description=row['description'], created_at=row['created_at'],
                     n_flaws=row['n_flaws'])
