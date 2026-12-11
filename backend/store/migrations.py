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

from backend.store.assessments import slim_all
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
    Migration(4, 'batches, presets and v1 imports', (
        # What a job's task needs beyond its item keys, e.g. the folder an import reads
        'ALTER TABLE jobs ADD COLUMN params_json TEXT',
        """
        CREATE TABLE batches (
            id          TEXT PRIMARY KEY,
            name        TEXT NOT NULL,
            description TEXT,
            created_at  TEXT NOT NULL,
            v1_id       TEXT UNIQUE
        )
        """,
        """
        CREATE TABLE batch_scans (
            batch_id TEXT NOT NULL REFERENCES batches(id) ON DELETE CASCADE,
            scan_id  TEXT NOT NULL REFERENCES scans(id) ON DELETE CASCADE,
            position INTEGER NOT NULL,
            PRIMARY KEY (batch_id, scan_id)
        )
        """,
        'CREATE INDEX idx_batch_scans_scan ON batch_scans (scan_id)',
        """
        CREATE TABLE presets (
            id           TEXT PRIMARY KEY,
            name         TEXT NOT NULL UNIQUE,
            description  TEXT,
            category     TEXT,
            manufacturer TEXT,
            pipe_type    TEXT,
            joint_type   TEXT,
            inputs_json  TEXT NOT NULL,
            created_at   TEXT NOT NULL,
            v1_id        TEXT UNIQUE
        )
        """,
        # Where an imported scan came from in v1; written last, so its presence
        # means the scan's import is complete.
        """
        CREATE TABLE v1_scans (
            scan_id         TEXT PRIMARY KEY REFERENCES scans(id) ON DELETE CASCADE,
            v1_dataset_id   TEXT NOT NULL UNIQUE,
            v1_session_ids  TEXT NOT NULL,
            v1_batch_items  TEXT NOT NULL,
            imported_at     TEXT NOT NULL,
            notes_json      TEXT NOT NULL
        )
        """,
        # v1's headline results, read-only and never treated as v2 assessments
        """
        CREATE TABLE v1_results (
            id               TEXT PRIMARY KEY,
            scan_id          TEXT NOT NULL REFERENCES scans(id) ON DELETE CASCADE,
            kept_for         TEXT NOT NULL,
            shown_by_v1      INTEGER NOT NULL,
            made_at          TEXT,
            readings_changed INTEGER NOT NULL,
            v1_inputs_json   TEXT NOT NULL,
            inputs_json      TEXT,
            results_json     TEXT NOT NULL
        )
        """,
        'CREATE INDEX idx_v1_results_scan ON v1_results (scan_id)',
    )),
    Migration(5, 'v1 comparisons', (
        """
        CREATE TABLE v1_comparisons (
            v1_result_id         TEXT NOT NULL REFERENCES v1_results(id) ON DELETE CASCADE,
            engine_version       TEXT NOT NULL,
            scan_id              TEXT NOT NULL REFERENCES scans(id) ON DELETE CASCADE,
            compared_at          TEXT NOT NULL,
            basis                TEXT NOT NULL,
            not_compared_because TEXT,
            assessment_id        TEXT REFERENCES assessments(id) ON DELETE SET NULL,
            v1_c_mm              REAL,
            v2_c_mm              REAL,
            differences_json     TEXT NOT NULL,
            PRIMARY KEY (v1_result_id, engine_version)
        )
        """,
    )),
    Migration(6, 'fatigue', (
        # A flaw's current inputs, and the stress histogram it is assessed against:
        # the bins are in histograms/<fingerprint>.npz, the rest in histogram_json
        """
        CREATE TABLE flaws (
            id             TEXT PRIMARY KEY,
            name           TEXT NOT NULL,
            created_at     TEXT NOT NULL,
            inputs_json    TEXT,
            histogram_json TEXT
        )
        """,
        """
        CREATE TABLE fatigue_assessments (
            id                    TEXT PRIMARY KEY,
            flaw_id               TEXT NOT NULL REFERENCES flaws(id) ON DELETE CASCADE,
            created_at            TEXT NOT NULL,
            engine_version        TEXT NOT NULL,
            inputs_fingerprint    TEXT NOT NULL,
            histogram_fingerprint TEXT NOT NULL,
            inputs_json           TEXT NOT NULL,
            histogram_json        TEXT NOT NULL,
            results_json          TEXT NOT NULL,
            seconds               REAL NOT NULL
        )
        """,
        'CREATE INDEX idx_fatigue_assessments_flaw ON fatigue_assessments (flaw_id, created_at)',
        """
        CREATE TABLE flaw_batches (
            id          TEXT PRIMARY KEY,
            name        TEXT NOT NULL,
            description TEXT,
            created_at  TEXT NOT NULL,
            v1_id       TEXT UNIQUE
        )
        """,
        """
        CREATE TABLE flaw_batch_flaws (
            batch_id TEXT NOT NULL REFERENCES flaw_batches(id) ON DELETE CASCADE,
            flaw_id  TEXT NOT NULL REFERENCES flaws(id) ON DELETE CASCADE,
            position INTEGER NOT NULL,
            PRIMARY KEY (batch_id, flaw_id)
        )
        """,
        'CREATE INDEX idx_flaw_batch_flaws_flaw ON flaw_batch_flaws (flaw_id)',
        """
        CREATE TABLE fatigue_presets (
            id             TEXT PRIMARY KEY,
            name           TEXT NOT NULL UNIQUE,
            description    TEXT,
            inputs_json    TEXT NOT NULL,
            water_depth_ft REAL,
            created_at     TEXT NOT NULL,
            v1_id          TEXT UNIQUE
        )
        """,
        # Where an imported flaw came from in v1; written last, so its presence
        # means the flaw's import is complete.
        """
        CREATE TABLE v1_flaws (
            flaw_id       TEXT PRIMARY KEY REFERENCES flaws(id) ON DELETE CASCADE,
            v1_session_id TEXT NOT NULL UNIQUE,
            imported_at   TEXT NOT NULL,
            notes_json    TEXT NOT NULL
        )
        """,
        # The result v1 showed for a fatigue session, read-only, never a v2 assessment
        """
        CREATE TABLE v1_fatigue_results (
            id             TEXT PRIMARY KEY,
            flaw_id        TEXT NOT NULL REFERENCES flaws(id) ON DELETE CASCADE,
            made_at        TEXT,
            v1_inputs_json TEXT NOT NULL,
            inputs_json    TEXT,
            histogram_json TEXT,
            results_json   TEXT NOT NULL
        )
        """,
        'CREATE INDEX idx_v1_fatigue_results_flaw ON v1_fatigue_results (flaw_id)',
    )),
    Migration(7, 'readings_versions', (
        # Every saved version of a scan's readings (ADR 0008); scans.fingerprint
        # is the current one's. A version's file is named by its fingerprint, so
        # saving readings a scan already had reuses that file.
        'ALTER TABLE scans ADD COLUMN version INTEGER NOT NULL DEFAULT 1',
        """
        CREATE TABLE readings_versions (
            scan_id     TEXT NOT NULL REFERENCES scans(id) ON DELETE CASCADE,
            number      INTEGER NOT NULL,
            fingerprint TEXT NOT NULL,
            saved_at    TEXT NOT NULL,
            changed     INTEGER NOT NULL,   -- readings that differ from the version before
            PRIMARY KEY (scan_id, number)
        )
        """,
        'INSERT INTO readings_versions (scan_id, number, fingerprint, saved_at, changed) '
        'SELECT id, 1, fingerprint, created_at, 0 FROM scans',
    )),
    Migration(8, 'inputs_preset', (
        # The preset a scan's inputs were last filled from, so the screen can say
        # which and what has been changed since; not part of the inputs or their fingerprint
        'ALTER TABLE scans ADD COLUMN inputs_preset_id TEXT REFERENCES presets(id) ON DELETE SET NULL',
    )),
    Migration(9, 'window_sensitivity', (
        # A CF window's sensitivity study's critical remaining life, so the chart can
        # draw it along the scan as v1's does; NULL for windows assessed before this
        'ALTER TABLE assessment_windows ADD COLUMN sensitivity_years REAL',
    )),
    Migration(10, 'one_batch_per_scan', (
        # A scan is in at most one batch (CONTEXT.md). v1's data never had a scan in
        # two; should a database have one, the scan stays in the batch it joined first
        'DELETE FROM batch_scans WHERE rowid NOT IN (SELECT MIN(rowid) FROM batch_scans GROUP BY scan_id)',
        'DROP INDEX idx_batch_scans_scan',
        'CREATE UNIQUE INDEX idx_batch_scans_scan ON batch_scans (scan_id)',
    )),
    Migration(11, 'reading_summaries', (
        # A scan's valid readings and excluded counts for some limits, kept so a batch's
        # quality view doesn't classify every scan each time. Keyed by the readings'
        # content fingerprint, the limits and the engine version, so it never goes stale.
        """
        CREATE TABLE reading_summaries (
            fingerprint    TEXT NOT NULL,
            limits_json    TEXT NOT NULL,
            engine_version TEXT NOT NULL,
            summary_json   TEXT NOT NULL,
            PRIMARY KEY (fingerprint, limits_json, engine_version)
        )
        """,
    )),
    Migration(12, 'compressed_versions', (
        # A readings version made by compress (M6 slice 8) says so: the pipe type and the
        # readings round the pipe before and after. NULL for a version saved by editing.
        'ALTER TABLE readings_versions ADD COLUMN compression_json TEXT',
    )),
    Migration(13, 'versions_made_from', (
        # The fingerprint each readings version was made from (ADR 0009), so a package
        # from another machine can tell whether its readings build on these. NULL for a
        # scan's first version; a version saved before this was made from the one before it.
        'ALTER TABLE readings_versions ADD COLUMN made_from TEXT',
        'UPDATE readings_versions SET made_from = (SELECT p.fingerprint FROM readings_versions p '
        'WHERE p.scan_id = readings_versions.scan_id AND p.number = readings_versions.number - 1) '
        'WHERE made_from IS NULL',
    )),
    Migration(14, 'received_origin', (
        # Where a readings version or assessment received from another machine came
        # from (ADR 0009): the package, when it was shared, and the machine and user.
        # NULL for what was made here.
        'ALTER TABLE readings_versions ADD COLUMN origin_json TEXT',
        'ALTER TABLE assessments ADD COLUMN origin_json TEXT',
    )),
    Migration(15, 'flaw_inputs_preset', (
        # The fatigue preset a flaw's inputs were last filled from (M8), as migration 8
        # did for scans; not part of the inputs or their fingerprint
        'ALTER TABLE flaws ADD COLUMN inputs_preset_id TEXT REFERENCES fatigue_presets(id) ON DELETE SET NULL',
    )),
    Migration(16, 'one_batch_per_flaw', (
        # A flaw is in at most one flaw batch (CONTEXT.md), as migration 10 made scans.
        # v1 never put a session in two; should a database have one, the flaw stays
        # in the batch it joined first
        'DELETE FROM flaw_batch_flaws WHERE rowid NOT IN (SELECT MIN(rowid) FROM flaw_batch_flaws GROUP BY flaw_id)',
        'DROP INDEX idx_flaw_batch_flaws_flaw',
        'CREATE UNIQUE INDEX idx_flaw_batch_flaws_flaw ON flaw_batch_flaws (flaw_id)',
    )),
    Migration(17, 'histogram_sources', (
        # Stress histogram source folders added on this machine under a name (M8);
        # a flaw records the name and folder it was chosen from, and keeps the bins
        """
        CREATE TABLE histogram_sources (
            id       TEXT PRIMARY KEY,
            name     TEXT NOT NULL UNIQUE COLLATE NOCASE,
            folder   TEXT NOT NULL UNIQUE,
            added_at TEXT NOT NULL
        )
        """,
    )),
    Migration(18, 'fatigue_origin', (
        # Where a fatigue assessment received in a .flaw came from (ADR 0009), as
        # migration 14 did for corrosion assessments; NULL for one made here
        'ALTER TABLE fatigue_assessments ADD COLUMN origin_json TEXT',
    )),
    Migration(19, 'internal_diameter_derived', (
        # A scan's internal diameter is worked out, OD - 2 x nominal wall (2026-12), no longer
        # typed: saved inputs that say otherwise are brought in line, so their assessments
        # show as changed since. Assessments keep the inputs they were made with.
        "UPDATE scans SET inputs_json = json_set(inputs_json, '$.internal_diameter_in', "
        "max(0.0, round(json_extract(inputs_json, '$.external_diameter_in') - 2 * json_extract(inputs_json, '$.nominal_wall_in'), 9))) "
        "WHERE inputs_json IS NOT NULL AND abs(json_extract(inputs_json, '$.internal_diameter_in') - "
        "max(0.0, json_extract(inputs_json, '$.external_diameter_in') - 2 * json_extract(inputs_json, '$.nominal_wall_in'))) > 1e-9",
    )),
    Migration(20, 'preset_inputs', (
        # What a preset holds (2026-12, backend.domain.preset.NOT_IN_PRESETS): no corrosion rate
        # or years (each scan's and job's), no worked-out or scratch values; its own pipe type;
        # and v1's riser models' presets get the collapse pressure some of them lacked.
        "UPDATE presets SET inputs_json = json_remove(inputs_json, '$.corrosion_rate_lml_mm_per_yr', "
        "'$.years_service', '$.internal_diameter_in', '$.start_column', '$.loss_mm', "
        "'$.internal_design_pressure_psi', '$.bending_mx_ft_kips')",
        "UPDATE presets SET inputs_json = json_set(inputs_json, '$.pipe_type', pipe_type) WHERE pipe_type IS NOT NULL",
        "UPDATE presets SET inputs_json = json_set(inputs_json, '$.collapse_pressure_psi', 1996.0) "
        "WHERE manufacturer IN ('FT-H', 'HMF', 'MR-6') AND json_extract(inputs_json, '$.collapse_pressure_psi') IS NULL",
    )),
    Migration(21, 'older_assessments_keep_worst_windows', (
        # Only a scan's newest five assessments keep every window row (2026-12,
        # backend.store.assessments.KEEP_FULL); older ones keep each check's worst window
        # and how many windows it had. Their answers don't change. Frees the rows, not the file.
        # The 5 is this migration's own: a later change to KEEP_FULL applies from then on.
        'ALTER TABLE assessments ADD COLUMN window_counts_json TEXT',
        *slim_all(5),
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
