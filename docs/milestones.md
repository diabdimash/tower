# Milestones

The order is fixed by ADR 0001 and ADR 0005: engine, then application layer, then UI.

## M1 — Engine extraction (done)

Calculation code moved into `engine/` with zero behaviour change, guarded by the boundary test (`tests/test_boundaries.py`) and checked identical against the v1 regression baseline.

## M2 — Deliberate engine fixes (done)

One commit each, each with a CHANGELOG entry and its regression diff:

1. Batch runs clean readings with the single-run rule.
2. Upper Reading Limit is an input (default 1.2).
3. Fatigue never uses a made-up histogram; snapshots match their zone.
4. One auto corrosion rate for single and batch.

## M3 — Application layer (`backend/`) (done)

Everything the app does, written once, with no UI: v2's own data folder, assessments stored per ADR 0003, and one job runner for long work. The React screens (M4) and any CLI call it; it never imports `app/` or a UI library, and a boundary test enforces that like the engine's.

**Done when**, with no UI involved: v1's data is imported into v2's own folder, every scan is assessed by v2 through the job runner (resumable, memory-capped), and a report lists every scan whose headline answer differs from v1's.

Slices, in order, each verifiable on its own:

1. **Skeleton** (done) — `backend/` package and its boundary test (may import `engine/`, never `app/`, NiceGUI or pywebview).
2. **Store** (done) — v2's data folder (`%LOCALAPPDATA%\Tower2`, `TOWER2_DATA_ROOT` in dev). A fresh SQLite schema with a numbered migration runner starting at 1; scans as parquet with a content fingerprint. No v1 schema history carried over.
3. **Corrosion assessment** (done) — assess a scan with inputs: store inputs, headline results, one summary row per window, engine version and fingerprints (ADR 0003). Stale detection from fingerprints. Window detail recomputed on demand and verified against its summary row.
4. **Job runner** (done) — process pool with workers capped by free memory as well as cores (measured peak per scan, so 16 GB machines don't swap); each scan saved as it finishes; a failed scan doesn't stop the job; resume after a crash; cancel; progress events. A batch is a job of assessments; exports and imports run on it too.
5. **v1 import** (done) — read-only from v1's folder (ADR 0004): scans, inputs, presets, batches, and v1's headline results kept as read-only "made by v1". Fatigue moved to slice 7, where its v2 store is made.
6. **Re-run with v2** (done) — a `compare_v1` job compares each v1 result v1 showed with v2's headline answer on that result's own inputs, and reports every difference. This was also the full regression run. On v1's data: 1,718 of 1,719 results compared (one's readings were edited after it); 1,651 identical; 67 differ on 98 checks, every one explained by re-running v1's own code at extraction: 83 checks in 58 superseded v1 results (made 11-29 Sept 2025, before v1 0.4.0), and 15 checks in 9 results from M2 fix 1 (batch cleaning), 1-4 years either way. None from the circumferential spacing. The engine also gained the CF sensitivity headline, which v1 computed outside its engine.
7. **Fatigue assessment** (done) — flaws (v1's fatigue sessions) on the new store with their stress histogram captured as an input (ADR 0003), flaw batches and fatigue presets of their own, fatigue assessments through the job runner, crack growth history rebuilt on request. v1's 19 fatigue sessions, 4 batches and 5 presets imported, inputs as v1 ran them. All 17 v1 fatigue results are identical in v2 on the inputs they were made with. The engine gained one fatigue entry point (`engine/fatigue/assessment.py`), which the old app now calls too.

## M4 — API and the first React screen (done)

FastAPI routes over `backend/`, TypeScript types generated from the Python models (ADR 0005), served inside the pywebview window. The grid editor is the proving screen; if it is not clearly better than the NiceGUI one, ADR 0005 is revisited before other screens are built.

Decided: AG Grid Community (free; no range selection or fill handle); shadcn/ui + Tailwind for the rest of the UI; one set of thickness bands (v1's grid bands) for screen, export and later 3D; saving an edit keeps the previous readings (ADR 0008). The 3D viewer comes after M4.

Slices, in order, each verifiable on its own:

1. **API skeleton** (done) — `api/` package: FastAPI app built from the backend, errors mapped to HTTP, boundary test (api may import `backend/`, never `app/` or `engine/` directly), tested in-process.
2. **Typed contract** (done) — TypeScript types generated from the OpenAPI schema into `frontend/`, committed; a test fails when they are out of date.
3. **Frontend and desktop shell** (done; bundling the v2 window into the installer waits until v2 ships, ADR 0005) — Vite + React + TypeScript in `frontend/`; FastAPI serves the build; a v2 launcher opens it in pywebview; Vite's dev server proxies API calls to FastAPI.
4. **Measurement-file import** (done) — v1's parser ported to `backend/` (equality test against v1's), upload route creating a scan.
5. **Scan list and opening a scan** (done; the 644k-reading scan opens in ~0.2 s and scrolls at 60 fps) — the whole scan in one binary response; AG Grid's client-side row model.
6. **Grid view** (done) — thickness bands and legend from one backend definition, valid-readings view and cleanliness from the backend, column fit, keyboard navigation.
7. **Editing** (done; a save on the largest scan, 674k readings, takes ~80 ms) — edits saved as you go, each save a readings version (ADR 0008) merged reading by reading with saves made elsewhere; edit conflicts kept until the engineer chooses; undo/redo, Delete, paste from Excel; stale assessments shown on the scan and in the list, with window detail rebuilt from the version an assessment was made from; Excel export written by a job, in a layout v2's own reader reads back to the same readings.
8. **Proving review** (done; ADR 0005 confirmed, `docs/reviews/m4-proving-review.md`) — measured on the largest grid in v1's data (674k readings) and the largest dense scan (466k) against NiceGUI: opening 0.12-0.20 s against 0.57-0.64 s, scrolling with no empty rows (v1: 6 frames in 175, jumps 263 ms against 48 ms), edit-to-saved 0.40 s against 0.40-0.50 s; plus a side-by-side checklist. Carried forward: 3D viewer, opening an assessment from the grid, a command palette.
