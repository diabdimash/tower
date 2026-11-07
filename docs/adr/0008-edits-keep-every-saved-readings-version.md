# Editing a scan keeps every saved version of its readings

Saving an edit to a scan's readings never overwrites them: the new readings are stored as a new version, kept by content fingerprint the way stress histograms are, and the scan points at its current version. An assessment records the version it was made from, so it stays rebuildable (window detail, ADR 0003) after the scan is edited, and what an edit changed can always be shown. v1 overwrote the readings on every autosave, so any assessment made before an edit could no longer be explained.

## Considered Options

- **Overwrite, as v1 did** — rejected: an assessment's detail becomes unavailable as soon as one reading is corrected, and there is no record of what the correction was.
- **Keep the original plus a log of cell patches** — rejected: rebuilding any version means replaying the log, and a bug in replay silently changes old answers.

## Consequences

- A version costs a few MB at the largest scans (644k readings); a scan is edited rarely, so storage grows slowly. Versions no assessment refers to may be pruned later; a referenced version is never removed.
- Undo within an editing session is the editor's job; versions are what was saved.
