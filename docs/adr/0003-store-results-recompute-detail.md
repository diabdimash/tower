# Store assessment results, recompute window detail on demand

An assessment permanently stores its inputs, its headline results (minimum remaining life and position per check), one summary row per window, and the engine version plus fingerprints of the scan and inputs that produced it. Per-window working detail (window sub-grids, profiles, year-by-year collapse/burst/CF tables, sensitivity sweeps) is not stored: when a user opens a window, the engine recomputes it and the result is checked against that window's stored summary row; on mismatch the user is warned that the detail cannot be reproduced and the assessment should be re-run. v1 stored all detail for every window, four times over, for the last three assessments of every scan — 56 GB on one machine — and still showed stale detail silently after a scan was edited.

## Considered Options

- **Store all detail, deduplicated and compressed, latest assessment only** — rejected: still gigabytes for large batches, and it needs the same fingerprints to avoid showing stale detail.
- **An "archive" action that freezes full detail for signed-off assessments** — deferred, not rejected; exported workbooks already carry the detail reports need.

## Consequences

- Anything that goes into a report comes from stored results, never from a recompute.
- A fatigue assessment's stress histogram is a captured input like the scan: copied into the session when chosen, included in the fingerprint, re-pulled from its source only by an explicit refresh. A missing or unreadable histogram fails the run; there is no synthetic fallback.
- The engine must stay deterministic: the same scan, inputs and engine version must give bit-identical results. Introducing randomness or order-dependent parallelism inside the engine breaks this ADR.
