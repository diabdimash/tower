# backend/store/reading_summaries.py
"""
Reading summaries kept by content: the readings' fingerprint, the limits and
the engine version decide a summary, so a kept one is never out of date.
"""

from typing import Dict, Iterable, Optional, Tuple

from backend.domain.reading_view import ReadingLimits, ReadingSummary
from backend.store.database import Database


class ReadingSummaryStore:
    def __init__(self, db: Database):
        self.db = db

    def get(self, fingerprint: str, limits: ReadingLimits, engine_version: str) -> Optional[ReadingSummary]:
        with self.db.read() as conn:
            row = conn.execute('SELECT summary_json FROM reading_summaries WHERE fingerprint = ? AND limits_json = ? '
                               'AND engine_version = ?', (fingerprint, _key(limits), engine_version)).fetchone()
        return ReadingSummary.model_validate_json(row['summary_json']) if row else None

    def get_many(self, wanted: Iterable[Tuple[str, ReadingLimits]], engine_version: str
                 ) -> Dict[Tuple[str, str], ReadingSummary]:
        """(fingerprint, limits as JSON) -> summary, for those of the wanted that are kept; one query."""
        keys = {(f, _key(limits)) for f, limits in wanted}
        prints = sorted({f for f, _ in keys})
        if not prints:
            return {}
        with self.db.read() as conn:
            rows = conn.execute(f'SELECT fingerprint, limits_json, summary_json FROM reading_summaries '
                                f'WHERE engine_version = ? AND fingerprint IN ({", ".join("?" * len(prints))})',
                                [engine_version, *prints]).fetchall()
        return {(r['fingerprint'], r['limits_json']): ReadingSummary.model_validate_json(r['summary_json'])
                for r in rows if (r['fingerprint'], r['limits_json']) in keys}

    def put(self, fingerprint: str, limits: ReadingLimits, engine_version: str, summary: ReadingSummary) -> None:
        with self.db.transaction() as conn:
            conn.execute('INSERT OR REPLACE INTO reading_summaries (fingerprint, limits_json, engine_version, summary_json) '
                         'VALUES (?, ?, ?, ?)', (fingerprint, _key(limits), engine_version, summary.model_dump_json()))


def _key(limits: ReadingLimits) -> str:
    return limits.model_dump_json()
