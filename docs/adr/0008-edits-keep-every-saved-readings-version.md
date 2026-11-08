# Editing a scan keeps every saved version of its readings

Saving an edit to a scan's readings never overwrites them: the new readings are stored as a new version, kept by content fingerprint the way stress histograms are, and the scan points at its current version. An assessment records the version it was made from, so it stays rebuildable (window detail, ADR 0003) after the scan is edited, and what an edit changed can always be shown. v1 overwrote the readings on every autosave, so any assessment made before an edit could no longer be explained.

## Considered Options

- **Overwrite, as v1 did** — rejected: an assessment's detail becomes unavailable as soon as one reading is corrected, and there is no record of what the correction was.
- **Keep the original plus a log of cell patches** — rejected: rebuilding any version means replaying the log, and a bug in replay silently changes old answers.

## Consequences

- A version is stored as one compressed column of readings: about 0.25 MB for a 386k-reading scan, and saving one on the largest scan (674k readings) takes about 80 ms. Readings a scan already had (after an undo) reuse their file. Versions no assessment refers to may be pruned later; a referenced version is never removed.
- The grid saves as you go, so each pause in editing is a version. Undo is the editor's, and an undo is saved like any other edit.
- A save names the version it was made from and is merged reading by reading with anything saved since; a reading changed both ways is an edit conflict, and nothing is saved until the engineer chooses, so no edit is ever silently lost.
- Compress (M6 slice 8) is the one change that makes a version of another shape: fewer readings round the pipe, the version saying how it was made. An edit made on a version of the earlier shape is refused, never merged, since no reading of the old shape is one of the new; the engineer opens the scan again.
