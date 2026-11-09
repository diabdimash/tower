# backend/store/histogram_sources.py
"""
Histogram sources added on this machine under a name (M8, CONTEXT.md). A
flaw records the name and folder its histogram was chosen from, and keeps
the bins, so removing or renaming a source here never changes a flaw.
"""

import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional

from backend.domain.flaw import HistogramSource
from backend.store.database import Database


class HistogramSourceNotFound(KeyError):
    pass


class HistogramSourceTaken(ValueError):
    """The name, or the folder, is already a source here; the message says which."""


def _folder(folder) -> str:
    """A folder as sources record it: absolute, so the same folder is never added twice under two spellings."""
    return str(Path(folder).expanduser().resolve())


class HistogramSourceStore:
    def __init__(self, db: Database):
        self.db = db

    def add(self, name: str, folder, source_id: Optional[str] = None) -> HistogramSource:
        name, folder = name.strip(), _folder(folder)
        if not name:
            raise ValueError('a histogram source needs a name')
        taken = self.named(name) or self.for_folder(folder)
        if taken is not None:
            raise HistogramSourceTaken(
                f'"{name}" is already a histogram source here' if taken.name.lower() == name.lower()
                else f'{folder} is already the histogram source "{taken.name}"')
        source = HistogramSource(id=source_id or uuid.uuid4().hex, name=name, folder=folder,
                                 added_at=datetime.now(timezone.utc))
        try:
            with self.db.transaction() as conn:
                conn.execute('INSERT INTO histogram_sources (id, name, folder, added_at) VALUES (?, ?, ?, ?)',
                             (source.id, source.name, source.folder, source.added_at.isoformat()))
        except sqlite3.IntegrityError:   # added meanwhile by another window
            raise HistogramSourceTaken(f'"{name}" or {folder} is already a histogram source here') from None
        return source

    def get(self, source_id: str) -> HistogramSource:
        with self.db.read() as conn:
            row = conn.execute('SELECT * FROM histogram_sources WHERE id = ?', (source_id,)).fetchone()
        if row is None:
            raise HistogramSourceNotFound(source_id)
        return _source(row)

    def list(self) -> List[HistogramSource]:
        with self.db.read() as conn:
            rows = conn.execute('SELECT * FROM histogram_sources ORDER BY name COLLATE NOCASE').fetchall()
        return [_source(r) for r in rows]

    def named(self, name: str) -> Optional[HistogramSource]:
        with self.db.read() as conn:
            row = conn.execute('SELECT * FROM histogram_sources WHERE name = ? COLLATE NOCASE',
                               (name.strip(),)).fetchone()
        return _source(row) if row else None

    def for_folder(self, folder) -> Optional[HistogramSource]:
        with self.db.read() as conn:
            row = conn.execute('SELECT * FROM histogram_sources WHERE folder = ?', (_folder(folder),)).fetchone()
        return _source(row) if row else None

    def rename(self, source_id: str, name: str) -> HistogramSource:
        name = name.strip()
        if not name:
            raise ValueError('a histogram source needs a name')
        taken = self.named(name)
        if taken is not None and taken.id != source_id:
            raise HistogramSourceTaken(f'"{name}" is already a histogram source here')
        with self.db.transaction() as conn:
            if conn.execute('UPDATE histogram_sources SET name = ? WHERE id = ?', (name, source_id)).rowcount == 0:
                raise HistogramSourceNotFound(source_id)
        return self.get(source_id)

    def remove(self, source_id: str) -> None:
        """Forget the source here; flaws keep their histograms and the name and folder they recorded."""
        with self.db.transaction() as conn:
            if conn.execute('DELETE FROM histogram_sources WHERE id = ?', (source_id,)).rowcount == 0:
                raise HistogramSourceNotFound(source_id)

    def free_name(self, name: str) -> str:
        """The name, or "<name> (2)", "<name> (3)" ... when a source here has it."""
        found, n = name, 1
        while self.named(found) is not None:
            n += 1
            found = f'{name} ({n})'
        return found


def _source(row) -> HistogramSource:
    return HistogramSource(id=row['id'], name=row['name'], folder=row['folder'], added_at=row['added_at'])
