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

## M5 — Corrosion assessment screens

A single run from start to finish in React: set a scan's inputs, assess it through the job runner, read the headline answer and each check's remaining life along the scan, and open any window's detail. With M5, v2 can replace v1 for single runs; batches, fatigue and the 3D viewer follow.

Decided: ECharts for charts (free, Apache-2.0; v1 uses it); remaining life shown red below 20 years and amber below 50, defined once in the backend as the thickness bands are.

Reviewed against v1's calc screen, whose flaws are not carried over: checkbox changes not saved, labels that never fill, c shown from a different grid than the one assessed, chart-click and detail errors only printed, a command palette that does nothing.

Slices, in order, each verifiable on its own:

1. **Inputs** (done) — the scan's assessment screen with its inputs in groups (pipe and material, corrosion, design loads, von Mises table, hydrostatics, windowing, valid readings, checks to run). Saved as you go, like edits; a refused value says why at the field and is never saved. Derived values (c from the scan, reference wall, bottom pressures) come from the backend, from the same code the engine uses. Presets fill the inputs and the screen shows which preset and what was changed since. The auto corrosion rate from the engine (M2 fix 4), on request. Local LML mode stays out of the screen, as in v1 (global windows only). Done as: changes sent input by input and merged under the database's write lock, so two windows never overwrite each other; rules beyond the model's (inner diameter below outer, weld efficiency at most 1, ...) apply only to values being changed, since two of v1's runs break them; the inputs v1 hid but the engine uses (loss, internal design pressure, Mx) are shown; presets offered by riser model, pipe type and joint type, as v1 did.
2. **Run** (done) — Assess starts an assessment job; progress, cancel, and a failure with its reason, without leaving the screen. One assessment of a scan at a time. Unsaved edits in the grid and unsaved inputs are saved first, so what is assessed is what is shown. Done as: a single run is a one-item job that pins the readings version and inputs the screen showed (refused with 409 if either changed elsewhere since), so a change made while it runs can't leak into it; the engine reports each window of each check (results unchanged, regression identical) and workers send that back through a queue, a few times a second; cancel is a stop signal the worker checks at every report, so a run stops at its next window, not its end; asking again while one is going joins it; one cut short by the app stopping says so and carries on. Assess is held back while an input is refused, since the run would use the saved value, not the one shown.
3. **Results** (done) — the headline answer per check (and the CF sensitivity study when asked for), each check's remaining life along the scan as a chart, and the scan's earlier assessments with whether each is stale or by an older engine. Opening a stale assessment says so and what changed. Done as: Inputs and Results views on the one screen, the view and the assessment shown kept in the address, and a run that ends there shows its results; each check's headline is its worst window (the first, on a tie, as the engine picks it) with that window's values as v1's per-check cards show them, so a check not run says "Not run" instead of v1's 0; the chart is one strip per check sharing the position axis and crosshair (four lines on one plot can't be told apart, by colour-blind readers least), the remaining life levels shaded behind and each lowest marked, with a zoom slider rather than wheel zoom, which would stop the page scrolling; the remaining life levels come from the backend with the results and each assessment's state, never worked out in the screen; each assessment in the list shows its own lowest remaining life; what changed names each input with its old and new value, and the readings version it was made from and now.
4. **Window detail** (done) — choosing a window (from a chart or a list) rebuilds its detail: the window's readings in thickness bands with its axial and circumferential profiles, its results, and the year-by-year tables; "no longer kept" or "no longer reproduces" said plainly when it can't be. Done as: a window opens from the chart (a click anywhere in a check's strip picks the nearest window, so long scans need no markers), its check's card, or a list of each check's windows lowest remaining life first, in a panel over the results with previous and next, kept in the address; the readings it covers come from the readings version the assessment was made from, found by the engine's own windowing (`window_rows`, tested against the windows the engine assesses) and refused unless they are exactly the readings the engine assessed; the readings map shares its axes with the profiles, rings the thinnest reading where they cross, and colours by the grid's band tokens; the tables name their columns with units and keep whole numbers whole (v1 showed raw keys and years as "3.000"), and say where the engine keeps only some rows (collapse points, burst subsections); the sensitivity study by iteration, each with its years.
5. **Between the grid and the assessment** (done) — open the assessment from the grid's badge and the grid from the assessment, and a window's readings in the grid; a command palette (Ctrl+K) for moving between scans and screens. Done as: the grid's badge opens the newest results (the inputs if never assessed), and the scan list shows each scan's lowest remaining life, its cell opening the results; a window's "Show in the grid" opens the grid with its rows outlined and its thinnest reading selected, a strip naming the window with a way back to it, and a warning when the readings have been saved since it was assessed (the grid shows them as they are now); Ctrl+K (or "Go to…" in the sidebar) lists the open scan's screens and every scan with its lowest remaining life, typed words matching word starts; leaving a screen by any way asks it first (`lib/leaving.ts`), so the palette can't skip the grid's flush of edits or its conflict warning, nor the inputs'.
6. **Parity review** — on scans from v1's data, every number the screen shows checked against v1's calc screen for the same inputs, and a side-by-side checklist as in M4.
