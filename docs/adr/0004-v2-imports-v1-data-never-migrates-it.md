# v2 imports v1 data into its own folder and never writes to v1's

v2 keeps its data in its own folder (e.g. `%LOCALAPPDATA%\Tower2`) and never writes to v1's. On first start it offers to import from v1 — scans, inputs, presets, batches, fatigue sessions and v1's headline results, the last kept read-only and labelled as made by v1 — but not v1's window detail, which ADR 0003 makes unnecessary. A "re-run all with v2" job turns imported results into v2 assessments and lists every scan whose headline answer differs from v1's, so the imported scans double as the regression set. v1 stays usable until the user deletes its folder themselves.

## How v1's records map

- One v2 scan per v1 dataset that a session or batch uses; datasets nothing uses (left by deleted sessions) are not imported.
- A v1 single session opened from a batch item used that item's readings. They become **one scan, kept in its batch**. The rejected alternative, a scan each, would store the readings twice and show the joint twice.
- v1 kept that scan's inputs twice, on the batch item and on the session, synced by hand: opening the item overwrote the session, session saves wrote both, but batch edits (bulk edit, presets, auto corrosion rate) wrote only the item. In 36 of 169 such scans the copies differ in values that change an assessment. **The batch item's copy is current**, unless the session was changed after the newest run on the scan to inputs that run didn't use (2 scans). Each conflict is noted on the scan with both values. A first rule, "the session's copy wins", was dropped: for at least 15 scans the newest run had used the item's copy and the session's was stale.
- v1 results kept: what v1 showed for each batch item and session, plus each item's latest batch run when a session run replaced it. Each keeps the inputs it was made with, and is labelled with the record it was kept for — not where it was made, which v1's records can't tell (opening an item re-tagged its last batch run with the session's id, and batch runs were recorded with it too).
- v2 never keeps a second copy of a scan's inputs: a batch is a list of scans, and a scan has one set of current inputs.
- v1's database is opened read-only (`mode=ro`); the only file a read touches is SQLite's `-shm` lock index, which holds no data.

## Considered Options

- **Fresh start, v1 kept for old work** — rejected: two apps and two session lists indefinitely.
- **Upgrade v1's database in place** — rejected: a migration bug would damage the only copy of every past assessment.
