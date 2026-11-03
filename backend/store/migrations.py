# backend/store/migrations.py
"""
Numbered schema migrations for v2's database, starting at 1.

Every schema change is a new entry at the end of MIGRATIONS; an applied
migration is never edited. Each runs in its own transaction and is recorded
in schema_version. A database newer than this code is refused rather than
touched.
"""

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Tuple

from backend.store.database import Database


@dataclass(frozen=True)
class Migration:
    version: int
    name: str
    statements: Tuple[str, ...]


MIGRATIONS: Tuple[Migration, ...] = (
    Migration(1, 'scans', (
        """
        CREATE TABLE scans (
            id              TEXT PRIMARY KEY,
            name            TEXT NOT NULL,
            source_filename TEXT,
            n_rows          INTEGER NOT NULL,
            n_cols          INTEGER NOT NULL,
            fingerprint     TEXT NOT NULL,
            created_at      TEXT NOT NULL
        )
        """,
    )),
    Migration(2, 'assessments', (
        # The inputs an engineer is working with for the scan; an assessment of
        # other inputs is stale.
        'ALTER TABLE scans ADD COLUMN inputs_json TEXT',
        """
        CREATE TABLE assessments (
            id                 TEXT PRIMARY KEY,
            scan_id            TEXT NOT NULL REFERENCES scans(id) ON DELETE CASCADE,
            created_at         TEXT NOT NULL,
            engine_version     TEXT NOT NULL,
            scan_fingerprint   TEXT NOT NULL,
            inputs_fingerprint TEXT NOT NULL,
            inputs_json        TEXT NOT NULL,
            results_json       TEXT NOT NULL,
            seconds            REAL NOT NULL
        )
        """,
        'CREATE INDEX idx_assessments_scan ON assessments (scan_id, created_at)',
        """
        CREATE TABLE assessment_windows (
            assessment_id        TEXT NOT NULL REFERENCES assessments(id) ON DELETE CASCADE,
            check_name           TEXT NOT NULL,
            window_num           INTEGER NOT NULL,
            position_mm          REAL,
            remaining_life_years REAL,
            values_json          TEXT NOT NULL,
            PRIMARY KEY (assessment_id, check_name, window_num)
        )
        """,
    )),
    Migration(3, 'jobs', (
        """
        CREATE TABLE jobs (
            id           TEXT PRIMARY KEY,
            kind         TEXT NOT NULL,
            name         TEXT,
            state        TEXT NOT NULL,
            created_at   TEXT NOT NULL,
            started_at   TEXT,
            finished_at  TEXT,
            heartbeat_at TEXT,
            runner_pid   INTEGER
        )
        """,
        """
        CREATE TABLE job_items (
            job_id      TEXT NOT NULL REFERENCES jobs(id) ON DELETE CASCADE,
            position    INTEGER NOT NULL,
            item_key    TEXT NOT NULL,
            state       TEXT NOT NULL,
            attempts    INTEGER NOT NULL DEFAULT 0,
            result      TEXT,
            error       TEXT,
            seconds     REAL,
            peak_mb     REAL,
            finished_at TEXT,
            PRIMARY KEY (job_id, position),
            UNIQUE (job_id, item_key)
        )
        """,
    )),
)

LATEST_VERSION = MIGRATIONS[-1].version


class NewerDatabase(Exception):
    """The database was written by a newer Tower than this one."""


def current_version(db: Database) -> int:
    with db.read() as conn:
        exists = conn.execute(
            "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'schema_version'").fetchone()
        if not exists:
            return 0
        return conn.execute('SELECT COALESCE(MAX(version), 0) FROM schema_version').fetchone()[0]


def migrate(db: Database) -> int:
    """Bring the database up to LATEST_VERSION; returns the version it is now at."""
    with db.transaction() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS schema_version (
                version    INTEGER PRIMARY KEY,
                name       TEXT NOT NULL,
                applied_at TEXT NOT NULL
            )
        """)
    version = current_version(db)
    if version > LATEST_VERSION:
        raise NewerDatabase(
            f'{db.path} is at schema version {version}; this Tower knows up to {LATEST_VERSION}')
    for migration in MIGRATIONS[version:]:
        with db.transaction() as conn:
            # Re-checked under the write lock, in case another process got here first
            done = conn.execute('SELECT COALESCE(MAX(version), 0) FROM schema_version').fetchone()[0]
            if done >= migration.version:
                continue
            for statement in migration.statements:
                conn.execute(statement)
            conn.execute('INSERT INTO schema_version (version, name, applied_at) VALUES (?, ?, ?)',
                         (migration.version, migration.name, datetime.now(timezone.utc).isoformat()))
    return LATEST_VERSION
