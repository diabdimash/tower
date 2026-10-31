# v2 imports v1 data into its own folder and never writes to v1's

v2 keeps its data in its own folder (e.g. `%LOCALAPPDATA%\Tower2`) and never writes to v1's. On first start it offers to import from v1 — scans, inputs, presets, batches, fatigue sessions and v1's headline results, the last kept read-only and labelled as made by v1 — but not v1's window detail, which ADR 0003 makes unnecessary. A "re-run all with v2" job turns imported results into v2 assessments and lists every scan whose headline answer differs from v1's, so the imported scans double as the regression set. v1 stays usable until the user deletes its folder themselves.

## Considered Options

- **Fresh start, v1 kept for old work** — rejected: two apps and two session lists indefinitely.
- **Upgrade v1's database in place** — rejected: a migration bug would damage the only copy of every past assessment.
