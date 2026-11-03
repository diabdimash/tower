# v2 imports v1 data into its own folder and never writes to v1's

v2 keeps its data in its own folder (e.g. `%LOCALAPPDATA%\Tower2`) and never writes to v1's. On first start it offers to import from v1 — scans, inputs, presets, batches, fatigue sessions and v1's headline results, the last kept read-only and labelled as made by v1 — but not v1's window detail, which ADR 0003 makes unnecessary. A "re-run all with v2" job turns imported results into v2 assessments and lists every scan whose headline answer differs from v1's, so the imported scans double as the regression set. v1 stays usable until the user deletes its folder themselves.

## How v1's records map

- One v2 scan per v1 dataset that a session or batch uses; datasets nothing uses (left by deleted sessions) are not imported.
- A v1 single session opened from a batch item used that item's readings. They become **one scan, kept in its batch, with the session's inputs as current** — the session is where an engineer took the scan for a closer look. The rejected alternative, a scan each, would store the readings twice and show the joint twice.
- v1 results kept: what v1 showed for each batch item and session, plus each item's latest batch run when a session run replaced it. Each keeps the inputs it was made with.
- v1's database is opened read-only (`mode=ro`); the only file a read touches is SQLite's `-shm` lock index, which holds no data.

## Considered Options

- **Fresh start, v1 kept for old work** — rejected: two apps and two session lists indefinitely.
- **Upgrade v1's database in place** — rejected: a migration bug would damage the only copy of every past assessment.
