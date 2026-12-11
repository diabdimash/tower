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

## M5 — Corrosion assessment screens (done)

A single run from start to finish in React: set a scan's inputs, assess it through the job runner, read the headline answer and each check's remaining life along the scan, and open any window's detail. With M5, v2 can replace v1 for single runs; batches, fatigue and the 3D viewer follow.

Decided: ECharts for charts (free, Apache-2.0; v1 uses it); remaining life shown red below 20 years and amber below 50, defined once in the backend as the thickness bands are.

Reviewed against v1's calc screen, whose flaws are not carried over: checkbox changes not saved, labels that never fill, c shown from a different grid than the one assessed, chart-click and detail errors only printed, a command palette that does nothing.

Slices, in order, each verifiable on its own:

1. **Inputs** (done) — the scan's assessment screen with its inputs in groups (pipe and material, corrosion, design loads, von Mises table, hydrostatics, windowing, valid readings, checks to run). Saved as you go, like edits; a refused value says why at the field and is never saved. Derived values (c from the scan, reference wall, bottom pressures) come from the backend, from the same code the engine uses. Presets fill the inputs and the screen shows which preset and what was changed since. The auto corrosion rate from the engine (M2 fix 4), on request. Local LML mode stays out of the screen, as in v1 (global windows only). Done as: changes sent input by input and merged under the database's write lock, so two windows never overwrite each other; rules beyond the model's (inner diameter below outer, weld efficiency at most 1, ...) apply only to values being changed, since two of v1's runs break them; the inputs v1 hid but the engine uses (loss, internal design pressure, Mx) are shown; presets offered by riser model, pipe type and joint type, as v1 did.
2. **Run** (done) — Assess starts an assessment job; progress, cancel, and a failure with its reason, without leaving the screen. One assessment of a scan at a time. Unsaved edits in the grid and unsaved inputs are saved first, so what is assessed is what is shown. Done as: a single run is a one-item job that pins the readings version and inputs the screen showed (refused with 409 if either changed elsewhere since), so a change made while it runs can't leak into it; the engine reports each window of each check (results unchanged, regression identical) and workers send that back through a queue, a few times a second; cancel is a stop signal the worker checks at every report, so a run stops at its next window, not its end; asking again while one is going joins it; one cut short by the app stopping says so and carries on. Assess is held back while an input is refused, since the run would use the saved value, not the one shown.
3. **Results** (done) — the headline answer per check (and the CF sensitivity study when asked for), each check's remaining life along the scan as a chart, and the scan's earlier assessments with whether each is stale or by an older engine. Opening a stale assessment says so and what changed. Done as: Inputs and Results views on the one screen, the view and the assessment shown kept in the address, and a run that ends there shows its results; each check's headline is its worst window (the first, on a tie, as the engine picks it) with that window's values as v1's per-check cards show them, so a check not run says "Not run" instead of v1's 0; the chart is one strip per check sharing the position axis and crosshair (four lines on one plot can't be told apart, by colour-blind readers least), the remaining life levels shaded behind and each lowest marked, with a zoom slider rather than wheel zoom, which would stop the page scrolling; the remaining life levels come from the backend with the results and each assessment's state, never worked out in the screen; each assessment in the list shows its own lowest remaining life; what changed names each input with its old and new value, and the readings version it was made from and now.
4. **Window detail** (done) — choosing a window (from a chart or a list) rebuilds its detail: the window's readings in thickness bands with its axial and circumferential profiles, its results, and the year-by-year tables; "no longer kept" or "no longer reproduces" said plainly when it can't be. Done as: a window opens from the chart (a click anywhere in a check's strip picks the nearest window, so long scans need no markers), its check's card, or a list of each check's windows lowest remaining life first, in a panel over the results with previous and next, kept in the address; the readings it covers come from the readings version the assessment was made from, found by the engine's own windowing (`window_rows`, tested against the windows the engine assesses) and refused unless they are exactly the readings the engine assessed; the readings map shares its axes with the profiles, rings the thinnest reading where they cross, and colours by the grid's band tokens; the tables name their columns with units and keep whole numbers whole (v1 showed raw keys and years as "3.000"), and say where the engine keeps only some rows (collapse points, burst subsections); the sensitivity study by iteration, each with its years.
5. **Between the grid and the assessment** (done) — open the assessment from the grid's badge and the grid from the assessment, and a window's readings in the grid; a command palette (Ctrl+K) for moving between scans and screens. Done as: the grid's badge opens the newest results (the inputs if never assessed), and the scan list shows each scan's lowest remaining life, its cell opening the results; a window's "Show in the grid" opens the grid with its rows outlined and its thinnest reading selected, a strip naming the window with a way back to it, and a warning when the readings have been saved since it was assessed (the grid shows them as they are now); Ctrl+K (or "Go to…" in the sidebar) lists the open scan's screens and every scan with its lowest remaining life, typed words matching word starts; leaving a screen by any way asks it first (`lib/leaving.ts`), so the palette can't skip the grid's flush of edits or its conflict warning, nor the inputs'.
6. **Parity review** (done; `docs/reviews/m5-parity-review.md`) — on scans from v1's data, every number the screen shows checked against v1's calc screen for the same inputs, and a side-by-side checklist as in M4. Done as: seven v1 sessions (and one with two checks off) calculated by v1's own code as its Calculate does, and by v2 on the same scans and inputs, every window rebuilt: 20.1 million numbers, none different; two printed differently only by rounding (an exact 0.0005 tie, a precision). Fixed from it: each CF window's sensitivity result kept and drawn along the scan as v1 draws it (migration 9), a collapse window's allowable collapse pressure, the nominal wall in mm to 3 dp. v1's single runs use the inputs' c, not the scan's, in five of eight cases, but c cancels from every global-window result.

## M6 — Batch screens (done)

Assessing many scans together in React: build a batch, set its scans' inputs together, assess what needs it through the job runner, read every scan's answer and the batch's, step through its scans, and export it. With M6, v2 can replace v1 for corrosion; fatigue and the 3D viewer follow.

Decided: a scan is in at most one batch (or none); moving a scan into a batch takes it out of any other, and never copies it. Re-running a batch keeps its earlier assessments, so a re-run is never a new batch. Bulk inputs change only the fields changed, with an explicit Apply. A batch run assesses each scan with the readings and inputs it had when Assess was pressed, as a single run does. The `.corr` package for sharing between machines comes after M6, with its own design.

Reviewed against v1's batch screen, whose flaws are not carried over: a bulk edit resets every selected scan's checks (all on, sensitivity off); the table never updates during a run; a second run anywhere reports "0 files processed"; a scan's error never shows in the table, and Run All skips failed scans; editing anything makes a scan "pending", the only stale signal, and loses its answer; the Excel export blocks the screen and writes straight to Downloads; deleting one row keeps its readings but deleting many removes them.

Slices, in order, each verifiable on its own:

1. **Batches and their scans** (done) — a batch list (Batches in the sidebar) and a batch screen; create, rename and reorder; files dropped on a batch imported into it; scans moved into a batch from the scan list, or between batches; removing a scan from a batch keeps it; deleting a batch asks whether to keep its scans (the default) or delete them, saying how many scans and assessments that is and that it can't be undone. One batch per scan enforced by the store. The scan list gains a batch column and filter; Ctrl+K lists batches, and a scan's entry names its batch. Done as: the batch screen lists its scans in order, with files dropped on it imported last into it, rows dragged (the selection moves together) or sent to the top or bottom, sort by name, rename, and selected scans moved to another batch or taken out; moving says which batch the scans leave, and its batches are searchable, newest first; the scan list has a batch column, a batch filter kept in the address (`?batch=<id>` or `none`) and selection with Shift-click ranges; the selection bar keeps its height, so choosing a row never moves the rows under the pointer; below 1024 px the Readings and Added columns are left out so names keep room. Migration 10 settles any scan found in two batches in the one it joined first (v1's data has none).
2. **The batch table** (done) — one row per scan in three views: results (each check's lowest remaining life, CF sensitivity when asked for, the scan's lowest, coloured by the backend's levels, and its state: up to date, stale and why, older engine, failed and why, not assessed, no inputs), inputs (the main inputs, the preset and whether it was changed since) and quality (valid readings and excluded by reason, from the grid's own code); a summary above it counting scans below 20 years, below 50, 50 or more, and not assessed or stale, with the batch's lowest and its scan, each count filtering the table; sort, filter, search and select, smooth at 340 scans. Done as: one overview request gives every row its state, the reason (the inputs changed by name, the readings version assessed and now, the engine, or why its last run failed), each check's lowest and sensitivity with the backend's levels, and the inputs with their preset; it takes ~0.1 s for 340 scans, and the table shows in ~0.15 s; quality is fetched only when its view is shown and kept by readings fingerprint and limits (migration 11), ~1 s the first time for 340 small scans and ~40 ms after; view, sort, summary filter and search live in the address, a sort a view lacks is dropped; sorting puts empty values last both ways, a third click returns to the batch's order, and "Keep this order" makes a sorted order the batch's own; dragging works only in the batch's own order; a failed run counts only while the scan still has the readings and inputs it failed on.
3. **Batch run** (done) — Assess takes every scan that needs it (never assessed, stale, older engine, failed) and says so before starting ("Assess 37 of 340: 12 never assessed, 20 stale, 5 failed"); Assess selected takes exactly those chosen; a scan without inputs is listed, not failed. Each scan is pinned to its readings and inputs at the press; asking again joins the run; a single run of a scan the batch still has to do points to the batch; other batches queue on the job runner's worker cap. Rows update as each scan finishes; cancel stops the scans not started and keeps the rest; each failure shows its reason in its row; a run cut short by the app stopping carries on when asked. Done as: a `batch_run` job pins each scan's readings fingerprint and inputs in its params and runs on a lane in the backend (one thread, one batch at a time); Assess first shows what it takes, by reason, and what it leaves out (no inputs, or being assessed on its own); the run strip says how far it has got, which scans are being assessed and at what window, and about how long is left, and rows say "Assessing n%" and take their new answers as scans finish; cancel stops scans not started and running ones at their next window; a run cut short is closed when asked again and the batch planned afresh, so the scans it finished are not done twice; failed runs, single or batch, give a row its Failed state while it still has the readings and inputs that failed; sensitivity columns are headed "CF bottom (S)" as in v1. Checked on six real scans (2,000-4,400 rows): 6 assessed in 20 s, cancel part way, a second batch queued behind and started as the first stopped, and the server stopped mid-run then carrying on.
4. **Bulk inputs** (done) — one inputs panel for the selected scans: agreed fields show their value, differing ones show "mixed" and are left alone unless typed in; a preset fills only the fields it holds and says which scans that changes; Apply saves only the changed fields under the single scan's rules (a refused value says why and nothing is saved), then says how many scans changed and are now stale. The auto corrosion rate per selected scan, on request, listing each rate and each scan skipped and why. Done as: "Inputs…" on the batch's selection opens the panel, with the inputs screen's own fields, a typed input marked and undoable, and a check or pipe type that differs shown as "mixed (n)"; a moment after typing, the backend previews the change (rolled back) and the panel says how many scans it changes, how many have the values already, and how many up-to-date answers become stale, or shows a refusal at its input naming the scans it holds for (each reason, where the scans differ), with Apply held back; a preset fills its inputs into the panel and becomes each scan's preset (or not, if said); the auto corrosion rates show each scan's rate and its working (thinnest reading, years, the floor when it applies) before "Use these rates" saves each its own.
5. **Presets** (done) — create a preset from a scan's or the bulk panel's inputs; edit, rename and delete; the riser model, pipe type and joint type each is offered under. Editing a preset never changes scans: a scan filled from it shows where it now differs, and the preset can be applied again to selected scans. Imported v1 presets edited like any other. Done as: Presets in the sidebar (and Ctrl+K) lists every preset by riser model, v1's "Migrated" ones (no riser model, never offered) last, each with the inputs it holds, the scans last filled from it and how many of those differ now; a preset opens to edit or delete, deleting saying how many scans keep their inputs; the form ticks which inputs a preset holds (by default v1's riser presets' set: geometry, material, design and von Mises loads, corrosion rate, years, s; not hydrostatics, windowing, valid-reading limits or checks), names it as v1 did ("FT-H - Main Tube (Slick)") until a name is typed, and refuses a name already used; "Save as preset…" sits by the preset chooser on a scan's inputs and in the bulk panel, where inputs the scans differ on can't be held. Fixed on the way: v1's import failed if a v2 preset had a v1 preset's name; it now keeps the v1 one as "<name> (from v1)". Esc closes only the dialog on top.
6. **Between the batch and its scans** (done) — a row opens its scan's results (inputs if never assessed); the scan's screens show its batch and place ("scan 12 of 37") with previous and next in the batch table's order and filter as they were when it was opened, and a way back to the table with its view, sort and filter, all kept in the address; stepping goes through the screens' leave checks. Done as: the address carries the batch and the table's own query (`batch=…&in=…`), and every address the scan's screens build keeps them; opening a row keeps the order it shows for the tab (sessionStorage), and a scan opened from a link works the order out again with the table's own code (reading quality only when sorted by it); the strip says the batch, "scan 12 of 196", what the table was narrowed to in words ("only those below 20 years"), and whether it was sorted; previous and next stay on the same screen (readings, inputs or results, the inputs for a scan never assessed); back returns to the table with its view, sort and filter; the scan's back arrow goes to the batch, and the sidebar lights Batches. Checked: an input typed just before Next is saved before the next scan opens.
7. **Excel export** (done) — v1's workbook (summary, detailed results, inputs, cleanliness, window summary, each scan's window mean and minimum thickness by position) with the same content, written by a job from the stored assessments without recomputing, each scan's row saying when its answer is stale, older-engine, failed or missing; saved through Save As. Done as: Export on the batch screen asks Save As first (the name suggested as "<batch> export <date>.xlsx"; cancelling starts nothing; where the window has no Save As it downloads under the same name), then an `export_batch` job writes the workbook while the button says how far it has got, and a note under the button says where it was saved or why it couldn't be; v1's seven sheets keep their names, columns and formats, with Status replaced by each scan's State (coloured; an answer that is not up to date in grey) and Detailed Results adding why, when it was assessed, the readings version and the engine; the Summary adds when it was written, the engine, the counts by state and level, the lowest, and a batch run going at the time; answers are each scan's newest assessment as the table shows them, inputs and valid readings the current ones, window statistics and valid-reading counts the engine's own (v1's, ported). 340 scans in ~4.7 s, the screen usable throughout. v1's Min RL (sensitivity answers included) is kept in the workbook. The readings export's state and file moved to `services/export_jobs.py`, shared by both.
8. **Compress** (under Advanced) (done) — v1's resampling of the readings around the pipe to the standard count for the pipe type (main tube 164 to 64, choke/kill 60 to 45, booster 53 to 45, each reading the minimum of its group), moved into `engine/` unchanged (Cython list) and tested equal to v1's on real scans; for selected scans in a batch and for one scan from its grid; refused with the reason when a scan's column count fits no pipe type; saved as a new readings version (ADR 0008), so earlier assessments stay explained and the scan shows stale; an edit to the earlier shape saved after it is refused, not merged; marked in the batch table ("compressed 164 → 64"). Done as: `engine/corrosion/grid_compression.py` is v1's file with its width rule split out (`detect_pipe_type`, `column_map`), and `tests/test_grid_compression.py` checks v2's path against v1's own file on every width each pipe type takes and on real scans from v1's data folder (2 each of 164, 60, 53 and 55 wide); a `compress` job, one item per scan, each pinned to the readings it had (or the grid showed) at the press, safe to run again; "Compress readings…" under Advanced in the batch's selection bar and in the grid's header (the grid saves what's typed first, then reopens on the compressed readings); before anything is written the dialog groups the scans by pipe type and width ("Main Tube: 164 → 64 round the pipe, 12 scans"), says what's worth knowing (readings round the pipe v1 didn't read; inputs that name another pipe type) and what is left alone and why; a compressed version records the pipe type and the widths (migration 12), the versions list says "compressed 164 → 64", and the batch table marks the scan. v1's own rules are kept, with three refusals where v1's data shows it would go wrong: 64 wide (already a main tube's count: v1 read it as choke/kill and would take it to 45; 210 of v1's scans), more than 164 (v1 dropped every reading past the 164th; only DAQ workbooks are that wide, and v1 compressed CSV files only), and a scan already compressed. Real scans: four (53 and 60 wide, 800-4,400 rows) compressed in ~4.3 s on worker processes; v1 takes 1.2-1.7 s a scan on one thread.
9. **Review** (done) — the largest v1 batch (340 scans) assessed by both apps on the same machine (total time, memory, the screen during the run, cancel, a second batch queued); the batch table checked against v1's for every scan; the Excel workbook compared with v1's sheet by sheet and cell by cell; compress compared with v1's on each pipe type; a side-by-side checklist in `docs/reviews/`. Done as: `docs/reviews/m6-batch-review.md`. HMH-BRAZIL (340 scans, 87 million readings, sensitivity on) took v1 36 min 33 s (8 workers, 7.8 GB peak) and v2 23 min 42 s (11 workers, 3.6 GB); a second batch was queued and said so in v2, refused silently in v1; cancel kept every answer in v2. All 8,160 values of v1's batch table equal; the workbook equal in all 231,718 cells but State and v1's always-blank Riser Model; compress equal on 77.9 million readings over four pipe types and widths (409 scans, 612 s in v1, 255 s in v2). Fixed: the v1 import keeps each batch's order (v1 lists by when added; `display_order` is never set) and each scan's preset (`config_display`); valid readings worked out with numpy (equal to v1's loops, export 54 s to 28 s); the compressed tag no longer squeezes names; min real shown to its own places.

## M7 — Sharing between machines (done)

Sending scans and batches from one v2 to another as a `.corr` package, and opening v1's `.corr` files, so work can move between engineers and machines without losing what each scan is. Fatigue's `.flaw` package is designed alongside it, to the same format and rules, and built with the fatigue screens.

Decided (ADR 0009):
- **A scan keeps its identity across machines.** When a package holds scans this machine already has, the import asks each time: *merge* into them or make *copies*.
- **A merge only adds.** Readings versions and assessments this machine lacks come in, each saying where it came from, and nothing here is overwritten. Importing the same package twice changes nothing.
- **Readings on a merge:**
  - when the package's current readings were made from this machine's current ones, they become current;
  - when both sides changed, the dialog asks which to make current (this machine's by default), and the other is kept as a version.
- **Inputs on a merge:** scans whose inputs differ are listed with what differs, the package's ticked to apply.
- **A batch that exists here, on a merge:** the dialog offers to add the missing scans and keep this order (the default), to add them and take the package's order, or to take the package's batch as it is.
- **Presets** a packaged scan was filled from travel with it. One this machine lacks is added; a name taken by another becomes "<name> (from <package>)". This machine's own edits win.
- **Copies** are new scans (and a new batch) with new ids, unrelated to anything here.
- **What the share dialog offers:**
  - *Current* (the default): each scan's current readings, its newest assessment, and the readings version that assessment was made from;
  - *Full history*: every readings version and every assessment.

  Every package lists each scan's version fingerprints either way, so a merge can tell whether one side's readings build on the other's.
- **What else travels:** each scan's inputs, its preset link and its v1 results.
- **A package records its origin:**
  - when it was shared;
  - the app and engine versions;
  - the sending machine's name and Windows user.

  Received versions and assessments show that origin.
- **What can be shared:** a batch, a selection of scans, or one scan, through Save As.
- **How a package is opened:**
  - Import files on the scan list and batch screen (`.corr` alongside measurement files);
  - dropping it on the window;
  - a path on the desktop app's command line.

  The double-click association comes with v2's installer, taking `.corr` over from v1 then.
- **v1's `.corr` files** (format 1, with a presets table, and format 2, with each scan's inputs) open by the v1 import's rules (ADR 0004):
  - inputs converted and noted as the folder import does;
  - v1's analysis kept as a read-only v1 result;
  - each scan given the id the folder import gives it, so one already imported is recognised.
- **Checks on opening:** a package is refused if any readings don't match their fingerprint, or if its format is newer than this app's. Nothing is written until the import is confirmed.
- **`.flaw` packages:**
  - flaws, each with its inputs and captured stress histogram (bins, plus the record of its source, which the receiving machine may not have);
  - fatigue assessments, flaw batches and fatigue presets;
  - the same manifest, origin, merge-or-copy and history rules.

Reviewed against v1's sharing, whose flaws are not carried over:
- every import is a new "(imported)" copy, so a round trip makes duplicates (there are re-exports of re-imports in Downloads);
- a dataset or analysis that fails to pack is left out silently, and the package is still written;
- nothing checks a package's readings;
- export writes to a temporary folder and downloads it, not where the engineer chooses;
- fatigue can't be shared.

Slices, in order, each verifiable on its own:

1. **The package format and writer** (done). A zip with a typed manifest (format version, kind, origin, history mode) and, per scan:
   - its name, source file and batch place;
   - its version fingerprints, oldest first, each with the one it was made from;
   - the packed versions' readings, as stored;
   - its inputs and preset;
   - its assessments, as stored (window summary rows included), and its v1 results.

   Plus the batch (name, description, order) and the presets. Each readings version records the fingerprint it was made from (a migration; existing versions take the one numbered before them). Round-trip tests at the format level.

   Done as: `domain/package.py` (the manifest and scan records, format 3) and `services/packages.py` (`backend.packages.write`, `read_package`); migration 13 adds `made_from`, existing versions backfilled from the one numbered before. Reading checks every packed readings version against its fingerprint and refuses a v1 package for now (slice 7). The review's 340-scan batch (87 million readings, two versions each) packs to 224 MB (`current`; 228 MB `full`) in 16 s and reads back, checked, in 11 s; v1 packed 4 scans to 92 MB, carrying every window's tables.

2. **Share** (done). From the batch screen, a selection (batch or scan list) and a scan's screens:
   - Save As first, named "<batch or scan> <date>.corr";
   - Current or Full history;
   - written by a job, with progress, the screen usable throughout;
   - the note under the button says where it was saved.

   Done as: "Share…" in the batch screen's header (the batch), its selection bar and the scan list's (the scans chosen: as their batch, in its order, when all are in one; otherwise as chosen), the grid's header (what's typed is saved first) and the assessment screens' (that scan). The dialog says what goes and that the package records this computer's name and Windows user, offers Current (the default) or Full history, then Save As, named "<batch> <date>.corr", "<batch> (n scans) <date>.corr", "n scans <date>.corr" or "<scan> <date>.corr" (its measurement file's extension left off); cancelling writes nothing. A `share` job writes the package, the dialog saying "Scan 33 of 340" and "Packing 9%" as it goes. The 340-scan batch: 224 MB in ~20 s from the press. Fixed on the way: below 1280 px the grid's header overflowed (Export and Advanced off-screen at 1024 px even before Share); its buttons now show icons only there, and the readings count is left out.

3. **Reading a package** (done). It is opened and checked (fingerprints, format), and a preview says:
   - what it holds;
   - which scans are new here and which are here already;
   - for those, what differs: inputs, readings (builds on this machine's, or both changed), assessments to add;
   - whether its batch exists;
   - which presets are new, or taken by name.

   Nothing is written.

   Done as: `POST /api/packages/received` saves the upload (streamed) and an `open_package` job checks it and works out the preview (`services/package_import.py`), followed at `GET /api/packages/received/{id}`. Whether readings build on each other comes from each version's `made_from`. The 340-scan package (224 MB): uploaded in 0.9 s, checked and compared in ~14 s on a fresh data folder (all new) and ~21 s on the one it came from (all the same, nothing to add), progress reported throughout.

4. **Import as copies** (done). New scans, versions, assessments (each with its origin) and a new batch, by a job. Safe to resume.

   Done as: an `import_package` job, one item per scan (`services/package_import.py`), started at `POST /api/packages/received/{id}/import` for a checked package (409 otherwise). A copy keeps the packed versions' numbers, so "Readings v3" means the same on both machines; each received version and assessment records its origin (migration 14), keeping the one it already had if it was received before. The 340-scan package copied into a fresh data folder in 47 s; its batch table equals the original's row for row (states, every answer, inputs, presets).

5. **Merge** (done). The rules above, by a job, idempotent; received versions and assessments show their origin in the versions list and the assessment's header.

   Done as: `ImportOrder(mode='merge')` with `inputs_from_package` (default: every scan whose inputs differ), `current_from_package` (scans changed on both sides; default: none) and `batch` (`keep_order`, `package_order`, `as_package`); everything is settled when the import starts, from the preview worked out again then, and each job item carries out its scan's part. Found on the way: version numbers are per machine (both sides may have saved a "version 2"), so received versions take this machine's next numbers; a copy keeps the sender's, starting empty. The 340-scan batch round trip: merged into a fresh folder in 35 s, one scan edited and assessed and two scans' inputs changed there, shared back and merged in 27 s (339 the same, 1 newer; its readings current as version 3 and its answer up to date here; one scan's inputs taken, the other kept as not chosen), and merged again with nothing changed.

6. **The import dialog** (done).
   - Import files and dropping on the window take `.corr`;
   - the preview, with merge or copy, the inputs list, readings choices where both changed, and the batch options;
   - then the job, and a notice of what changed;
   - the desktop app opens a package given on its command line.

   Done as: `PackageDialog`, opened over any screen: sending, then "Checking the readings n%", then the preview - where it came from, how many scans are new or here; for a merge the readings (newer in the package, newer here, the same, and those changed on both sides, each with "Make the package's current"), the inputs that differ in words ("Corrosion rate: 0.285 mm/yr here, 0.31 mm/yr in the package", ticked), what it adds, the three batch choices when they would differ, scans staying in other batches, the presets - or, for copies, what they make; "Starting…" while the import compares the package again, "Importing n of N", then what it did ("Merged 340 scans: the package's readings made current on 1 scan; its inputs taken on 1 scan; added 1 readings version.") with "Open the batch". Checked on the 340-scan batch between two data folders, choices saved exactly as ticked. Fixed on the way: a refused package was named by its file in the data folder, not the name it was sent under; "1 scans" on the batch screen.

7. **v1's `.corr` files** (done). Formats 1 and 2 through the v1 import's rules, checked on the packages in Downloads (read only).

   Done as: a v1 package is read into a v2 package when it is opened (`services/v1_packages.py`), so the preview, a merge and copies treat it like any other; the dialog says it is a v1 package and lists what reading it noted. v1 named its batch, not its id, so the batch is the one imported from v1's folder under that name, or one with an id from the name. All 12 packages in Downloads (formats 1 and 2, batches and sessions, 1-5 scans, up to 92 MB) opened and merged into a fresh data folder in 3-5 s each; the same scan in two packages was recognised, and the New Regates package against the folder imported from v1's data: 5 scans here and the same, its batch and presets found, nothing to note.

8. **The `.flaw` format** (done). Written down, its manifest a kind of the same package layer, with a writer and reader test on made-up flaws. Its share and import are slices of the fatigue screens milestone.

   Done as: `docs/package-format.md` (both kinds, the checks, and the merge and copy rules side by side). The manifests share a header (`PackageHeader`: format, kind, history, origin), checked first by `package_header` for both kinds, so each refuses the other by name. `domain/flaw_package.py` and `services/flaw_packages.py` (`backend.flaw_packages.write`, `read_flaw_package`) hold each flaw's record with its current histogram's, its inputs, its assessments (`current`: the newest; `full`: every one) and v1 results, plus the bins of every histogram those use, one file per content, each checked against its fingerprint on opening. On a merge the histogram plays the part readings play for a scan: when the current histograms differ, the flaw is listed with both, the package's ticked. Left for the fatigue screens: a preset link on flaws (the format carries it), origin on fatigue assessments (a migration), the jobs, the dialog and the file association.
9. **Review** (done).
   - The 340-scan batch shared from one data folder to another (Current and Full history), imported as copies, edited and compressed there, shared back and merged; every reading, input and assessment compared.
   - Each of the 12 v1 packages opened, and compared with what v1's own import makes of it.
   - Package sizes and times against v1's.
   - A side-by-side checklist in `docs/reviews/`.

   Done as: `docs/reviews/m7-sharing-review.md`. The 340-scan batch (87 million readings): Current 213 MB in 16 s, Full 218 MB in 17 s; Full merged into a fresh folder equal in every version (154.6 million readings), assessment and window row; Current as copies equal in every reading and newest assessment; a colleague's 3 edits, 20 compressions, 5 assessments and 2 input changes merged back as chosen (both-changed, newer-here and an unticked input kept), all 345 of its assessments arrived with their origin, and merging again changed nothing. Each of the 12 v1 packages: the same readings (4.86 million), inputs and v1 result as v1's own import for all 28 scans, BVS-024-KL recognised across three packages. v1's 340-scan package would be about 7.1 GB, 98% window tables. Every v2 job spends about 2 s starting its workers, so a small package takes about 4 s to open and import against v1's 0.1-1.3 s. Fixed: a scan whose current readings were missing would have been left out of a package silently; the share now fails, naming it.

## M8 — Fatigue screens (done)

Fatigue in React, from the flaw list to a flaw batch's workbook: make flaws by hand or from a joint list, set their inputs and choose their stress histogram, assess them through the job runner, read the answer and its charts, run and export flaw batches, and share them as `.flaw` packages. The backend for most of it exists since M3 (flaws, captured histograms, fatigue assessments, flaw batches, fatigue presets, v1's fatigue import); M8 gives it an API and screens. With M8, v2 can replace v1 for fatigue; the 3D viewer follows.

Decided:
- **Flaws come in two ways:**
  - one by hand, from the flaw list;
  - a flaw batch from a joint list (the MATLAB original's sheet: Joint #, Weld ID, a, 2c, p, Type, Zone), one flaw per row. The import asks for a fatigue preset (or v2's defaults) and a histogram source and water depth; each flaw takes its zone from its row. Rows that can't be read are listed, with why, before anything is made.
- **A flaw keeps its fatigue preset link**, as a scan does: which preset its inputs were last filled from, and which values differ from it now. Editing a preset never changes a flaw. Applying a preset that holds a water depth chooses the histogram at that depth. The link travels in a `.flaw`.
- **Histogram sources are named and kept per machine.** A folder is added once (Browse) under a name. Choosing a histogram picks a source, then a depth from those its files offer, then the zone. The flaw records the source's name and folder, and keeps the bins.
- **A changed source is reported, never applied on its own.** When a flaw or flaw batch opens and its source is reachable, v2 reads it again and marks flaws whose source now gives other bins, offering "Use the source's current histogram". An unreachable source is only said to be unreachable.
- **Results:**
  - the headline (remaining life, failure mode, final crack);
  - four charts: crack growth (a and 2c by year), the FAD with the crack's path, ΔK by year, and the stress histogram;
  - beside the crack inputs, a sketch of the crack drawn to scale in the wall, so a wrong a, 2c, p or location shows before anything runs.

  v1's year-by-year geometry animation and its calculation flowchart are left out: they explain an answer without changing it, and they are its largest views (about 15,000 lines). Either can be a later milestone.
- **Flaw batches work like corrosion batches:**
  - a table of flaws with their state and answer;
  - select some and set inputs together or apply a preset, previewing what changes;
  - open a flaw for its full inputs.

  There are no hidden batch defaults. A flaw is in at most one flaw batch; one in none is assessed on its own.
- **Export** writes v1's workbook first, then v2's additions, by a job, to where the engineer chooses:
  - v1's Output sheet exactly in the MATLAB layout, so existing spreadsheets keep working, and its Summary;
  - v2's sheets: each flaw's state, its inputs, and the histogram each flaw used.
- **The sidebar has two groups:**
  - "Corrosion": Scans, Batches, Presets;
  - "Fatigue": Flaws, Flaw batches, Fatigue presets.
- **As corrosion does:**
  - how inputs are saved;
  - the presets screen;
  - batch runs (progress, cancel, one at a time);
  - stale answers (inputs, histogram or engine changed);
  - v1 results shown beside v2's answer on imported flaws.
- **Fields that don't apply follow v1's rules** (`app/screens/fatigue/shared/ui_rules.py`), each shown as not applying and why:
  - embedment only for embedded cracks;
  - cathodic protection only in seawater;
  - the pipe-pipe or pipe-flange material by weld type.
- **`.flaw` packages** share and open as `docs/package-format.md` sets out, through the same dialog as `.corr`.

Reviewed against v1's fatigue screens, whose flaws are not carried over:
- anything unrecognised in an input was run as a default (e.g. an unknown environment as MARINE);
- the design yield field changed meaning, so old sessions would now run at another Pm0 (ADR 0004);
- a made-up histogram was used when none could be read (M2 fix 3);
- batch defaults applied out of sight;
- fatigue could not be shared.

Slices, in order, each verifiable on its own:

1. **What the screens need underneath** (done).
   - Store, with migrations:
     - a flaw's preset link;
     - at most one flaw batch per flaw (any flaw in two stays in the one it joined first);
     - named histogram sources;
     - origin on fatigue assessments.
   - The depths a source offers.
   - Checking a flaw's captured histogram against its source.
   - v1's field rules as a backend function, tested against v1's `compute_ui_state`.
   - Backend tests only.

   Done as: migrations 15-18 (`flaws.inputs_preset_id`; a unique flaw per flaw batch, as migration 10 did for scans; `histogram_sources`; `fatigue_assessments.origin_json`).
   - **Preset link:** `FlawStore.change_inputs` keeps inputs and link together. `FatigueService.apply_preset` fills a flaw over v2's defaults and links it; a preset with a water depth re-chooses the histogram at that depth from the flaw's source and zone, or says why it couldn't. `FatiguePreset.changed_in` gives the values that differ since.
   - **One batch per flaw:** `FlawBatchStore.add_flaw` moves a flaw; `remove_flaw`, `batch_of`.
   - **Sources:** `HistogramSourceStore` (a name and a folder, each once; renaming or removing one never changes a flaw). `source_contents` gives the depths a folder offers and their zones, counting a depth only where both its VIV and wave-motion files are. A histogram's record now carries the source's name (`StressHistogram.source_name`). `FatigueService.check_source` says same, differs (with what the source gives now), unreachable (why) or no histogram, and changes nothing; `use_source_histogram` takes the source's bins.
   - **Field rules:** `domain/flaw_fields.py`, equal to v1's `compute_ui_state` on all 30 combinations of weld type, crack location and environment. On four of them, changing each input that doesn't apply leaves the engine's answer unchanged.
   - **The v1 import** links each flaw's preset (`applied_preset_id`; 1 of v1's 19 sessions has one) and adds each histogram folder it reads as a source under the folder's own name. `.flaw` packages carry the preset link.
2. **The fatigue API** (done). Routes for:
   - flaws (list, new, rename, delete), their inputs and preset;
   - histogram sources and choosing a flaw's histogram;
   - assessing (the `assess_fatigue` job);
   - assessments and growth history;
   - fatigue presets;
   - flaw batches and moving flaws.

   In the contract, with API tests.

   Done as: 28 routes in `api/routes/flaws.py`, `flaw_batches.py`, `fatigue_presets.py` and `histogram_sources.py`, over `services/flaws.py` (`backend.flaw_service`) and `services/fatigue_runs.py`.
   - **Flaws:** a row per flaw for the list and the batch table (batch, preset, histogram, state, why, newest answer, v1's), read in a few queries whatever the count. The state is not ready, never assessed, up to date, stale or older engine.
   - **A flaw's sheet:** its inputs (v2's defaults until set), preset and what differs from it, batch, histogram and field rules.
   - **Changing inputs:** only the values sent are changed, with rules beyond the types (a crack shallower than the wall, an ultimate above its yield, an embedded crack's p); a refused value is 422 at its input and saves nothing.
   - **Assessing:** a `fatigue_run` job assesses the inputs and histogram shown when it was asked for (refused, 409, when they have changed since, as corrosion's single runs); one going is joined, not doubled.
   - **Answers:** each with what changed when it no longer describes the flaw (inputs by name, histogram, engine), and its growth history rebuilt.
   - **The rest:** histogram bins by fingerprint, flaw batches (move, remove, order, delete with or without their flaws), fatigue presets with how many flaws each filled and how many differ now, and sources with their depths.
3. **The sidebar groups and the flaw list** (done). Flaws with their state, answer, batch and preset; new flaw; search, sort and filter as on the scan list; flaws imported from v1 listed with their v1 result.

   Done as: the sidebar's Corrosion and Fatigue groups (Flaw batches and Fatigue presets marked "soon" until their slices), and `/flaws` (`screens/flaws/FlawList.tsx`, its logic in `listState.ts`).
   - **Rows:** name, flaw batch, histogram (depth, zone, source), the newest answer's remaining life and failure mode with the state when not up to date (why in its tooltip), and v1's remaining life when any flaw came from v1. Weld and location show from 1280 px, the preset from 1536 px.
   - **Finding:** typed words over name, flaw batch, preset and source; a flaw batch filter (or those in none); a state filter counting what each state would show; a sort by any column, empty values last, else newest first. All kept in the address.
   - **New flaw:** a name and a flaw batch (the filtered one to start with); it opens on its screen, which for now shows its batch, preset, weld and histogram until slice 4. Ctrl+K offers Flaws.
4. **The flaw screen: inputs and histogram** (done).
   - The input panels, with v1's field rules.
   - The crack sketch.
   - Applying a preset, and the values that differ from it.
   - Choosing a histogram from a named source.
   - The changed-source notice.

   Done as: `/flaws/<id>` (`screens/flaws/FlawScreen.tsx`), its inputs in `flawFields.ts`.
   - **Saving:** corrosion's saving as you type (`InputsDraft`, `useInputsSheet`), now shared by both screens rather than copied. A refused value stays in its box with the backend's reason.
   - **Panels:** grouped as v1's (crack, pipe, each weld side's material and SCFs, weld geometry, environment, loading, custom Paris law, analysis), named with v1's labels and units.
     - An input that doesn't apply is struck through with the backend's why in its tooltip.
     - A weld side that doesn't apply says so once, at the top of its panel.
     - Choices send their own type, so the BS7910 edition goes as a number.
   - **Crack sketch** (`sketchGeometry.ts`): the crack to scale in a length of the wall, as the engine reads it (an embedded crack's a is its full height, p from the surface), from what the boxes show (refused values too). It gives a/B and a/2c, and the engine's limits as problems: a surface crack as deep as the wall; an embedded crack without p, or with a + 2p not less than the wall.
   - **Fatigue presets:** "Fill from preset" lists them by name, saying what each holds; the strip says which preset filled the flaw and which inputs differ now, and each changed input has a dot. A preset whose water depth couldn't choose a histogram says why.
   - **Histogram:** depth, zone, source, bins and cycles a year. Choosing picks a source added here (or adds one: a name and a folder, Browse in the desktop window through a new `WindowBridge.choose_folder`, a pasted path in a browser), then a depth its files offer, then a zone.
   - **Changed source:** the source is read again when the flaw opens; it says it matches, that it couldn't be read (and why), or that it now gives other bins, with "Use the source's current histogram". Nothing is applied on its own.
   - **Also:** renaming and deleting a flaw; the flaw list's "why" names inputs by their labels.
5. **Assess and results** (done).
   - Assess by a job, with progress.
   - The headline and the four charts, and whether the answer is up to date and why not.
   - v1's result beside v2's on imported flaws.

   Done as: Assess and a Results view on the flaw screen (`?view=results&assessment=`), over corrosion's run following (`useRun`, `RunStrip`), now shared by both screens.
   - **Assess:** typed inputs are saved first, then the inputs and histogram shown are assessed by the `fatigue_run` job, its progress in the strip under the header. Refusals are said there ("Show the current ones" when they changed elsewhere). The newest answer opens when it ends, and the header says whether it is up to date.
   - **Results:** any of the flaw's answers, newest first; up to date or stale, with what changed (inputs by label, histogram, engine); remaining life, failure mode, final crack and a/B, and what it was assessed against. The flaw list's answer cell opens them.
   - **v1's answer** (a new route, `GET /api/flaws/{id}/v1-result`): its remaining life, failure mode and final crack beside v2's, the difference, and whether v1 ran the same inputs (by label where not) and histogram (depth, zone, folder).
   - **Charts** (`FatigueCharts.tsx`, ECharts in their own chunk):
     - crack growth: a and 2c as two strips on one year axis, with the wall marked once a passes half of it;
     - the FAD: the boundary, the crack's path at the design load and at each histogram stress, and the final point;
     - ΔK: the largest in each year, or shorter stretch for a life under 30 years (the history has a point per bin, ramping through each year's stress ranges);
     - the histogram: cycles a year by stress range, on a log scale.
6. **Fatigue presets** (done). The presets screen for fatigue: list, new, edit, delete, save from a flaw, and the flaws filled from each.

   Done as: `/fatigue-presets` (`screens/fatiguePresets/`), in the sidebar's Fatigue group and Ctrl+K.
   - **List:** each preset with whether it came from v1, how many inputs it holds, its water depth, and how many flaws were last filled from it and how many of those differ now. That count opens the flaw list on those flaws (a new `preset` filter in its address, shown as a removable chip).
   - **New and edit:** a name, a description, an optional water depth, and each input with a tick for whether the preset holds it (typing a value holds it); choices send their own type. Editing changes no flaw; deleting says how many flaws keep their inputs and no longer name it.
   - **Save as preset…** on a flaw's inputs (saved first): holds every input but the crack itself (weld type, location, a, 2c, p), as v1's Standard preset does, 40 of 45. The flaw's histogram depth is offered as a hint, not held.
7. **Flaw batches** (done).
   - The list and the batch screen: table, state and answers, select and set inputs or apply a preset, move flaws in and out.
   - Batch runs with progress and cancel.
   - The changed-source notice for the batch.

   Done as: `/flaw-batches` and `/flaw-batches/<id>` (`screens/flawBatches/`), in the sidebar and Ctrl+K; the flaw list's flaw batch names open them.
   - **Runs** (`services/flaw_batch_runs.py`, job `flaw_batch_run`, routes in `api/routes/flaw_batch_runs.py`): as corrosion's batch runs. Assess takes the flaws never assessed, stale or by an older engine (or those selected), each with its inputs and histogram pinned when asked; flaws without inputs or a histogram, or being assessed on their own, are listed, not taken. One flaw batch run goes at a time, asking again joins it, and cancel stops the rest. A flaw a run still has to do can't be assessed alone or deleted meanwhile. A finished run names each flaw it couldn't assess and why.
   - **Inputs for many flaws** (`services/flaw_bulk_inputs.py`, `api/routes/flaw_inputs.py`): their sheet (shared values, how many values the others have), a preview, and a change saved on every flaw or none, a refusal naming the flaws. A fatigue preset fills what it holds and becomes their preset; its water depth chooses each flaw's histogram at that depth from the flaw's own source and zone, and says where it couldn't.
   - **Sources:** when the flaw batch opens, every flaw's source is read again, each file once however many flaws share it. Flaws whose source now gives other bins are named, and marked in the table, with "Use the sources' current histograms"; unreachable sources are only said.
   - **The screen:** the flaws in the batch's order with their histogram, answer, state and v1's answer; what Assess will take, said before it starts; select to set inputs, assess or take out; add flaws from the flaw list (moving them out of any other flaw batch) or make one here; rename; delete with or without its flaws.
8. **Joint lists** (done). Import a joint list as a flaw batch: the dialog (file, preset, source and depth), the rows that can't be read, then the batch. Tested on joint lists in the MATLAB layout, and against v1's `JointLoader` on the same files.

   Done as: "Import joint list…" on the flaw batch list, over `store/joint_list.py` (reading), `services/joint_lists.py` (preview and import) and `POST /api/joint-lists/preview` and `/import`.
   - **Reading:** as v1's `JointLoader` (and MATLAB's `loadJointList.m`): sheet "input" (any case, else the first), rows from 6, columns A to G, a row with no joint id skipped.
     - Where v1 took a default, v2 refuses the row instead: a p that isn't a number (v1: 0), and an embedded crack without p above 0 (v1 assessed it at p = 0).
     - A column of numbers alone (joint ids, zones) is read as whole numbers; v1 named such flaws "7.0" and refused zone "3.0".
   - **Before anything is made**, every row that can't be a flaw is listed with why:
     - the joint list's own refusals;
     - the flaw rules over the preset's inputs (a crack deeper than the preset's wall);
     - zones the source has no histogram for at that depth.

     Joint ids used twice are noted, not refused. A depth the source doesn't offer is refused, naming those it does.
   - **Import** makes the flaw batch of the readable rows in the file's order. Each flaw takes its crack from its row and every other input from the preset (linked), or v2's defaults. Each zone's histogram is read once before anything is made.
   - **Against v1:** on the 35 MATLAB-layout workbooks on this machine (client files, read in place and kept out of the repo), v2 and v1 read 2,232 rows identically, in order. The only difference: 3 embedded cracks with p = 0, which v1 took and v2 refuses. `tests/test_backend_joint_list.py` holds the same comparison on made-up workbooks.
9. **Export** (done). v1's Output and Summary sheets, then v2's, by a job, Save As first.

   Done as: Export on the flaw batch screen (corrosion's export button, now given its start and name), over `services/flaw_batch_export.py`, the `export_flaw_batch` job and `POST /api/flaw-batches/{id}/exports`, followed and fetched at `/api/exports` as corrosion's are.
   - **Output** is the MATLAB original's output sheet column for column: rows 2 to 5 the headings, a flaw a row from row 6, A to G its joint list row, then H aend, I 2cend, J Nc, K Life to Frac, L Nc/Ntot (Nc over the histogram's cycles a year).
     - Its headings equal those of 33 of the 35 MATLAB-layout workbooks on this machine; the other two were edited by hand.
     - v1's own variant put the failure mode in L and rounded the values. v2 keeps MATLAB's L and writes unrounded values (to the 16 figures a workbook holds), with the failure mode and the answer's state after them in M and N.
     - A row's A to G and its answer come from the same assessment, so a stale answer is written with the inputs it was made with, and N says it is stale. A flaw never assessed has H to L empty.
   - **Summary** is v1's, with v2's counts of each state and the engine.
   - **v2's sheets:**
     - Flaws: each flaw's state, why, its newest answer and v1's;
     - Inputs: each flaw's inputs now, with units;
     - Histograms: the histogram each answer was made with, and whether the flaw still has it;
     - Histogram bins: each histogram's stress ranges and cycles, once each.
10. **`.flaw` share and open** (done). Share from the flaw list, a flaw batch and a flaw's screen; open through Import files, drop and the desktop command line; merge or copies by M7's rules, with the histogram in the place readings take for scans.

    Done as: `services/flaw_share.py` (job `share_flaws`, `POST /api/packages/flaws`) and `services/flaw_package_import.py` (job `import_flaw_package`, `POST /api/packages/received/{id}/import-flaws`). A package sent here is received as before; the `open_package` job reads its kind and hands a `.flaw` on, so one route, drop and command line take both kinds.
    - **Share:**
      - Share… on the flaw batch screen (the batch, and its selection bar);
      - the flaw list, which gains row selection as the scan list has;
      - an icon on a flaw's screen, saving what's typed first.

      The dialog is corrosion's, worded for flaws. Names follow the `.corr`'s: "<flaw batch> <date>.flaw", "<flaw batch> (n flaws)", "n flaws", "<flaw>".
    - **Open:**
      - Open package… on the flaw list and flaw batch list;
      - Import files on the scan screens, and dropping anywhere, now take `.flaw` too;
      - the desktop command line.

      The dialog says which flaws are new or here already. For a merge it shows:
      - stress histograms that differ (depth, zone, source on each side), the package's ticked;
      - flaws with no histogram here, which take the package's;
      - inputs that differ, by label and unit, ticked;
      - answers and v1 results to add;
      - the three flaw batch choices, and flaws staying in other flaw batches;
      - fatigue presets, a taken name becoming "<name> (from <package>)".

      Each received answer brings its histogram's bins and its origin, shown on its results.
    - **Checked:**
      - API tests between two data folders: a round trip; changes on both sides merged back as ticked; copies; the batch choices; refusals.
      - In the app: the 5-flaw Test Batch imported from v1, shared through the dialog (14 KB) and dropped back on its own window (all here, nothing to change); opened in an empty folder through the command-line path, and merged there with every state, answer and v1 result as at home; one input changed and one flaw assessed there, shared back and merged (the input taken as ticked, the answer added and up to date).
    - **Fixed on the way:**
      - "the 1 scan only here go last" in the `.corr` dialog;
      - on the flaw list, the remaining life wrapping onto two lines beside a state.
11. **Review** (done).
    - All 19 of v1's fatigue sessions assessed in both apps: headline results, and each chart's series point by point.
    - Each of the 4 batches run in both, timed, and exported, the workbooks compared cell by cell.
    - A joint list imported by both.
    - A `.flaw` round trip between two data folders.
    - A side-by-side checklist in `docs/reviews/`.

    Done as: `docs/reviews/m8-fatigue-review.md`. v1 1.0.7 ran on a scratch copy through its own services and chart classes, v2 on its import of the same data.
    - **Engine and charts:** given the inputs v1 runs today, all 13 headline values and all 2,752,280 growth-history values are equal on all 19 sessions; every point either app draws lies on that history; the FAD boundary and histogram bars are equal.
    - **As imported:** 6 of the 17 assessable sessions give v1's answer exactly. The other 11 were stored when "primary membrane" meant Pm0; v1 now runs them at Pm0 355.2 rather than 444 (ADR 0004). v1 answers the 2 without a source from a made-up histogram; v2 holds them as not ready.
    - **Batches:** the workbooks equal in 357 of the 360 cells v1 writes. The 3 others are p = 0, which v1 leaves blank and v2 writes, as all 35 MATLAB-layout workbooks on this machine do. v2's runs take ~2 s longer from the press, for its worker start.
    - **Joint list:** the same 6 rows and answers; the embedded crack with p = 0, refused by v2 and assessed at p = 0 by v1.
    - **`.flaw` round trip:** 25 flaws and 43 assessments, Full history, equal in an empty folder; copies equal; changes on both sides merged back as chosen; merging again changed nothing.
    - **Fixed:**
      - the Results charts failed to draw for an answer of 172,792 points (one of v1's sessions);
      - flaw batches imported from v1 came out in id order, not v1's;
      - the Summary's water depth was text;
      - the last year on the chart axes was unrounded.

## M9 — The new interface (done)

Every screen redesigned to the "Tower Screens" design canvas, built on the "Tower" design system (Twenty CRM's record layout and Gecko Cantilever's density): the same backend and API, the screens changed, not what they do, except where noted. Each slice is checked against its board on the canvas.

Decided:
- **Look:** the Tower design system: warm neutrals, Geist and Geist Mono, mono upper-case labels, the remaining life levels and thickness bands as now, series colours 1 to 4 for the four corrosion checks in a fixed order.
- **Navigation:**
  - Home;
  - Corrosion: Scans, with each batch listed under it;
  - Fatigue: Flaws, with each flaw batch listed under it;
  - Open package and Settings at the foot.

  Presets, fatigue presets, histogram sources and the data folder are settings. The 3D view is a tab of a scan, not a module.
- **Home:** start actions, the running job, one panel per module (how its scans or flaws split by remaining life, what needs assessing, its batches) and recent work. A module added later gets a panel.
- **A scan's assessment is one page:**
  - inputs on the left: the checks to run, the preset, the readings and their quality (collapsed), then the inputs by what they feed, marked when only some checks use them;
  - results on the right as tabs: Overview (all checks on one chart) and one per check.
  - Each check's tab: its lowest life and lowest windows, its life along the pipe, and the window picked:
    - its readings with both profiles and where the check governs (engine 2.0.1);
    - its values now and in the year it fails;
    - editing a reading;
    - the year-by-year tables.
- **A flaw's assessment is one page** the same way.
- **The scan and flaw lists are grouped by batch.**

Slices, in order, each verifiable on its own:

1. **Look and navigation** (done) — the tokens and fonts, the sidebar as above with batches and flaw batches under their module, every screen restyled through the tokens. Done as: batches holding something listed first, newest first, the rest behind "n more"; the open one always shown. The design system's own colours (sidebar, hover, ink-2, link, ok, the module marks, series 3 and 4) reached Tailwind's theme only in slice 2.
2. **Home** (done) — start actions, the job running now, a panel per module, recent jobs. Done as:
   - Home is `/`; the scan list moved to `/scans`.
   - The backend counts each module by batch (`/api/home`) exactly as a batch's summary counts it, and flaws by the same remaining life levels; a test holds a batch's Home row equal to its own summary.
   - Recent jobs (`/api/jobs`) name what each was about, so a row opens it; a job left running by a stopped process shows as stopped.
   - "Needs assessing" points to the batches: there is no assessing across batches yet.
   - 0.46 s on the inspect folder (349 scans, 25 flaws).
3. **Scans grouped by batch** (done) — with a preview panel; a batch's screen opens from its group. Done as:
   - one request (`/api/scans/overview`, 0.48 s for 349 scans) gives every scan as its batch's table shows it: each check's lowest, the lowest, the state and why; a test holds a group equal to its batch's own overview;
   - groups are batches holding scans, newest first, then the scans on their own; empty batches are counted, not listed;
   - a group shows its first 8 scans until opened, folds, selects as a whole, and its Assess opens the batch with Assess's question asked (`?assess=1`);
   - batch order or lowest life first, and a name search, within each group; the batch filter stays in the address;
   - clicking a scan previews it: its lowest and which check gives it, why it is stale or failed (inputs by their labels), a thickness map (the thinnest band in each block, from the grid's reading classes), batch, preset, readings and valid share, nominal wall and source file; double-clicking opens its readings;
   - moving to a batch and sharing as before, from a selection bar.
4. **The scan's assessment page** — inputs and results together, the check tabs, the window detail with where each check governs, and editing a reading. In three parts:
   1. **One page, inputs by what they feed** (done). The view switch is gone: the inputs run down the left, the results on the right. The column holds:
      - the checks to run as a switch, and the CF sensitivity study;
      - the preset, what differs from it, Reapply, Choose and Save as;
      - the readings, folded: their valid share, what is not counted and the two limits that decide it, each with how many readings it excludes, the readings by band and the thinnest;
      - Pipe, Corrosion (with the auto rate), Material, Loads (the von Mises loads as a top and bottom table, My at both ends) and Windows, each input that feeds only some checks marked with their colours;
      - folded, the inputs only reported (years in service, pipe type, the hydrostatics) and those no check of a global assessment reads (internal design pressure, loss, the design Mx), traced in the engine; M5 had listed the last three as used.

      A test keeps every input placed once.
   2. **The check tabs** (done) — Overview (every check on one chart) and a tab per check with its lowest windows and its life along the pipe. Done as:
      - tabs: Overview, then each check with its lowest remaining life in its level's colour; the scan's assessments move into a list behind "n assessments";
      - Overview: every check on one plot in its series colour (collapse, burst, CF bottom, CF top), the levels shaded behind and each lowest dotted, then each check's card as before. This reverses M5's strips, at the engineer's asking: the tabs give each check its own plot;
      - a check's tab: its lowest, where, its values and sensitivity, its five lowest windows, and its own taller plot;
      - a click opens the window there: in Overview, on the check lowest at that window;
      - the stale note folds to one line, "What changed" opening its detail.
   3. **The window** (done) — its readings with both profiles and where the check governs, its values now and in the year it fails, editing a reading, and the year-by-year tables. Done as:
      - the window opens under its check's plot instead of a panel over the page, stepping with ‹ › and closing with ×;
      - the readings map:
        - collapse's weakest pair of points and burst's lowest-RSF span are boxed (from engine 2.0.1's results; an older assessment says to assess again);
        - the mean each check takes is dashed on the profile it comes from;
        - CF's flaw is named by its depth and θ;
      - the check's card: its rule, its key values now and in the year it fails (the first and last rows of its own year table), and every value it stores;
      - a reading clicked on the map, or in the 5 × 5 around it, can be changed or excluded:
        - Save readings sends the changes as a new readings version (ADR 0008), which makes the assessment stale;
        - editing is offered only while the assessment was made from the readings as they are now;
      - the tables as before, below.
5. **A scan's readings tab** (done). Done as:
   - the grid screen is the scan's Readings tab, under the header and tabs it shares with Assessment;
   - above the grid, the whole scan in a strip:
     - the thinnest band in each block, drawn as the scan list's preview draws it;
     - a frame round the rows on screen that follows the grid, moved by a click or drag on the strip;
     - the newest assessment's 12 lowest windows under 20 years boxed, when it was made from these readings;
   - "Thinnest" selects the thinnest valid reading;
   - the grid now registers AG Grid's row and event API modules, which the strip reads from.
6. **A batch's inputs side by side** (done). Done as:
   - the batch's views are Answers, Inputs and Readings quality;
   - Inputs shows as columns only the inputs that differ across the batch's scans, in the inputs' order, with each header's unit and how many values it has. The pipe's three sizes are one column, and so are the checks to run (four marks in the checks' colours, S for the sensitivity study). A line under the table names what every scan shares; "Show every input" (`cols=all`) shows them all, those that differ first;
   - a value that differs from the scan's preset is dotted;
   - a header's "n values" sets one value on the scans selected, or on those shown when none are. It says the values now and which checks the input feeds, and previews which scans change and which answers go stale before Set. The corrosion rate also offers each scan's own auto rate;
   - above the table, the preset line: the preset the scans were filled from and how many differ from it, Reapply (to those that differ), and Choose a preset for the scans chosen, each previewed before it fills;
   - with scans selected, the bar also offers Auto corrosion rate in this view; To the top and To the bottom became icons, so the bar fits;
   - every change goes through the bulk inputs API as before.
7. **Flaws grouped by flaw batch, and a flaw's assessment page.** In two parts:
   1. **Flaws grouped by flaw batch** (done). Done as:
      - one request (`/api/flaws/overview`) gives every flaw as the flaw list showed it, grouped: flaw batches holding flaws newest first, each in its own order, then the flaws on their own newest first; empty flaw batches are counted, not listed. A test holds a group's rows equal to the flaw list's;
      - a flaw's row now carries its crack (a, 2c, and p when embedded), its wall and its answer's remaining life level, all from the backend;
      - each group shows how its flaws split by level, its lowest and what needs assessing, folds, selects as a whole, and its Assess opens the flaw batch and assesses (`?assess=1`);
      - columns: weld and where, a · 2c · p, histogram (depth and zone), life, how it ends, v1's life, state; batch order or lowest first, the flaw batch, state and preset filters and a search, kept in the address;
      - clicking a flaw previews it: its life and how it ends, why it is stale or not ready, the crack drawn to scale in the wall, its crack, size at failure, histogram, preset and v1; the table leaves out weld and histogram while it shows. A double click or Open opens the flaw;
      - Import joint list moved here from the flaw batches screen too.
   2. **A flaw's assessment page** (done). Done as:
      - the Inputs and Results views are one page, as a scan's: the inputs down the left, the answer on the right;
      - the header names the flaw's flaw batch and its state, and steps to the previous and next flaw in the batch's order ("3 of 4");
      - the inputs column: how many inputs changed since the newest answer, the fatigue preset (fill, save as), the stress histogram with its bins drawn small and its source checked, then v1's groups. Each input changed since the answer says what it was assessed with, and the crack is drawn under its inputs;
      - the answer: why it is stale, the assessments to choose from, the remaining life in its level's colour (now from the backend with each answer), final a and 2c, Lr and Kr at failure, v1's life; v1's comparison as before; then the crack in the wall as assessed and at failure (dashed, to scale), the FAD, the crack's growth and ΔK;
      - a flaw not ready says what it lacks where its answer would be.
8. **Settings** — presets, fatigue presets, histogram sources, the data folder (done). Done as:
   - Settings is one place (`/settings/…`) with its own list down the left: Data folder; Corrosion: Presets; Fatigue: Fatigue presets, Histogram sources, each with how many. The sidebar's Settings opens it; `/presets` and `/fatigue-presets` lead there;
   - Data folder: the folder this window works on (copied with a click), what it holds (scans, batches, flaws, flaw batches), the engine and data format, and how another folder is chosen (when Tower starts);
   - Corrosion presets: grouped by where they came from (made here; riser models from v1; v1's migrated sessions, folded, as no scan is offered them), with pipe type, joint, values, scans and how many differ. A preset opens beside the list: what it is offered under, only the values it sets (each removable, others added from a list), how many scans use it and differ, Save and Delete. The dialog stays for saving a scan's or batch's inputs as a preset;
   - Fatigue presets: the same, with the water depth, and the flaws filled from one shown in the flaw list;
   - Histogram sources (new): each folder added on this machine with what it offers, how many flaws hold a histogram from it (named under it, or read from its folder) and whether it can be read. Beside it: its depths by zone with the flaws using each, a cell's bins drawn from a flaw that holds them, every flaw checked against the folder, Rename and Remove, and the flaws whose histogram came from no source added here;
   - checked on a copy of the inspect folder, with v1's Fracture folder added as a source: 23 flaws, 5,000 ft by zones A to E, all holding the bins the folder gives now.
9. **Open package and Go to restyled** (done). Done as:
   - Go to (Ctrl+K) searches scans, batches, flaw batches, flaws, screens and actions, from the scans' and flaws' overviews: each row with its icon, its batch or what it holds, and its lowest remaining life in its level's colour; what matched is marked. Typing keeps the groups in order, each showing its best five and "n more"; with nothing typed it offers this scan's tabs, the screens, the actions (Open package, New preset, New fatigue preset) and the batches. A scan opens its assessment (its readings if never assessed, or when "read…" is typed);
   - Open package, for a .corr and a .flaw alike: the package's module and where it came from under its name; its counts (scans or flaws and how many are here, inputs that differ, answers to add, readings changed on both sides or histograms that differ); merge or copies as two cards; what differs as a table, one tick per scan or flaw, the value here struck through when the package's is taken; "Nothing to decide" for what a merge settles on its own; and, beside the button, what pressing it will do as the ticks stand. The import itself is as before;
   - checked on a copy of the inspect folder, with a package of each kind shared from it and an input changed after: the dialogs said so and imported nothing until asked.
10. **Review** (done). Done as: `docs/reviews/m9-interface-review.md`.
    - Every screen was checked against its board at 1440 px, the flaw page also in dark mode.
    - A reviewer who hadn't written it read the milestone's code; its 11 defects were verified and fixed:
      - the reading editor could carry the previous window's reading into the next;
      - unsaved reading and preset edits were dropped without asking;
      - "Open" from Overview did nothing;
      - charts were redrawn on every keystroke;
      - empty flaw batches couldn't be chosen;
      - a job left queued showed as waiting for ever;
      - two preset groups wouldn't fold;
      - the preview legend lacked a band;
      - "Edit readings" lost the batch walk;
      - the strip's windows didn't follow the engine's slicing.
    - A batch, a flaw batch and their lists took the crumbs header the other pages have.
    - Backend 450 and frontend 133 tests pass; the regression corpus is identical.

## M10 — The 3D viewer (done)

The scan's third tab, carried forward since M4: the pipe's wall in 3D in the browser, where v1 opened a separate PyVista window.

Done as:
- `/scans/<id>/3d`, beside Assessment and Readings. It loads three.js in its own chunk (143 KB gzipped), only when opened.
- **What is drawn.** A section of the scan at true scale round and along. Each reading is a cell standing out from the inner wall by its thickness, in its band's colour as the grid colours it; excluded readings sit at the nominal wall. The inner wall is drawn too.
  - Corners take the mean of the cells meeting there, so the surface is closed.
  - The loss below nominal can be drawn true or ×5, ×10 (the default) or ×20, so it shows.
  - Rows are as far apart as the scan's own positions say (the Readings tab's), or the inputs' s when its positions aren't numbers.
- **Choosing the section.** The whole-scan strip of the Readings tab picks it by click or drag, the newest assessment's lowest windows boxed on it (shared with Readings, `scan/lowWindows.ts`). The section can be 1 m, 3 m, 10 m or the whole scan.
- **Opening.** The view opens on the scan's thinnest valid reading, turned to face it, with a pin on the thinnest reading in view.
- **Using it.** Drag turns it, the wheel zooms, a right drag moves it, and it is drawn only when something changes. Hovering a cell gives its reading, band and position. A click opens that reading in the Readings tab (`?at=row-col`).
- Its geometry (`scan/pipe3d.ts`) is tested apart from three.js.
- Made clearer after the first look (the engineer found it unclear next to v1's viewer):
  - the same bands in strong colours (`scan/bandColours3d.ts`), red where thinnest through amber and yellow to green at nominal and teal above, as v1's viewer ran from red to green; the legend shows them too;
  - each cell's edge drawn in the shader, as v1 drew them, fading out where cells are under about 5 px apart;
  - lower ambient light, so dents shade.
- Checked on v1's largest dense scan, HMH_BRA_LGS_085_MW (2842 × 164 = 466,088 readings, imported into the inspect folder and filled from HMF - Main Tube (Buoyant), whose 0.875 in wall its readings centre on):
  - the whole scan's surface (about 930k triangles) builds in 37 ms and shows in one 173 ms task;
  - it redraws in 1.6 ms median, 3.5 ms at worst, GPU included;
  - the cell under the pointer is found from where the ray crosses the wall, not by testing triangles, so hover stays immediate.
- Then, as v1 drew them (the engineer preferred sharp blocks to the smoothed surface, and asked for v1's indicators):
  - each cell a flat block at its own radius, with a wall where neighbours differ, coloured as the higher one, and the wall's thickness shown at the section's two ends. Sections over 250,000 cells (the whole of a large scan) are drawn as tops only, as walls there would be under a pixel;
  - a ruler under the pipe, the section's length in ten ticks labelled with their place along the scan;
  - a click picks a cell rather than leaving for Readings:
    - its outline;
    - its angle round from 0°: a reference line, a line to the cell and the arc between, labelled in degrees (blue);
    - where it is along: a ring round the pipe dropping to a marker on the ruler, labelled in mm (red);
    - a card with its reading, band, place along and round, row and column, and Open in Readings. Esc lets it go.
- The inside (the engineer found the bore neither visible nor usable):
  - each block has an inner face too, in its band's colour, so the bore shows the readings;
  - "Loss drawn on" picks the face that steps with the loss: the outside (the bore round, as v1 drew it) or the bore (the outside round, for internal loss); the other stays at its nominal radius;
  - "View from inside" stands the camera in the bore near one end, looking along it;
  - from inside, or through an open end, the cell under the pointer is found where the ray meets the bore, so hovering and picking work there as outside.


## M11 — Ship v2 (done)

v2 as an installed desktop app that engineers use in place of v1: one installer, their v1 work brought across on request, `.corr` and `.flaw` files opening in it, and updates through the channel v1 already reads. ADR 0005 holds v2's release until its screens cover the main workflows; with M9 and M10 they do.

As released (2.0.1, see M12 step 11): for now Tower 2 runs as a separate app beside v1, not in its place. It has its own update file, and v1's `latest.json` stays on 1.0.7 until Tower 2 is proven.

Decided (2026-12-05):
- **Side by side.**
  - v2 installs as its own app, "Tower 2" (a new installer id), next to v1, which stays as a fallback until a later release retires it.
  - `.corr` and `.flaw` files open in v2.
  - Each app keeps its own data folder: v1 `%LOCALAPPDATA%\Tower`, v2 `%LOCALAPPDATA%\Tower2` (ADR 0004).
- **v1's work is offered, never taken.**
  - When v2 finds a v1 data folder, it says what would come across and imports only when asked.
  - Running it again picks up work done in v1 since. The import already skips what came across before.
- **One update channel.**
  - v2 is published in the same `latest.json` on the shared drive that v1 checks, in the same format.
  - v1 users see a banner leading to v2's installer, and v2 checks the same file for its own updates.
  - Changed at M12's release: until Tower 2 is proven it is a separate app beside v1. It reads its own `latest-tower2.json` in the same folder, and v1's `latest.json` stays on 1.0.7, so v1 users see no banner. Moving Tower 2 to v1's file, when it replaces v1, is one line (`SHARED_FILE` in `backend/services/updates.py`).
- **2.0.0.** The app's version is 2.0.0; the engine keeps its own number (now 2.0.1), shown beside it.

What exists:
- the desktop window (`api/desktop.py`: the API and the built frontend on a free port in pywebview, a package path opening its dialog);
- the v1 import as a service and a job (M3), with no screen yet;
- v1's build pipeline (`build/`: Cython, PyInstaller, Inno Setup, versioning) and update client (`update/`), both still building and checking v1.

Slices, in order, each verifiable on its own:

1. **Version and identity** (done).
   - `version.json` at 2.0.0, read by the backend and shown in the status bar and Settings · Data folder with the engine's version.
   - The app's name, "Tower 2", in the window title and the installer.
   - When installed, a log file per day in the data folder's `logs`, ASCII only, as v1's frozen builds need.
   - A failure at start is shown in a plain error window rather than nothing.
   Done as:
   - The version is in its own file, `version2.json` (name "Tower 2", 2.0.0, build 0), read by `backend/app_version.py` (bundled beside the code when frozen). `version.json` stays v1's, since v1's build and update check still read it while v1 is supported.
   - `/api/health` gives `app_version` beside `engine_version`. The status bar shows "Tower 2 2.0.0 · engine 2.0.1"; Settings · Data folder lists Tower 2, Engine and Data format. The window, the page title and the sidebar say "Tower 2". The installer's name comes with slice 5.
   - The desktop window writes `logs/app_YYYYMMDD.log` in the data folder (ASCII, anything else as escapes), keeps 30 days, and logs uncaught errors on any thread and the API server's warnings. A page dropping its connection, which asyncio on Windows reports as an error, is left out. It logs in development too, so the log is the same wherever the window runs. Logging starts only once the folder is accepted, so a refused folder (v1's) is never written to.
   - A failure at start (a v1 or too-deep folder, a package that isn't there, no built frontend, the API not starting, anything else) shows an error window titled "Tower 2" naming the reason and the log, and the app exits non-zero.
   - Checked: the window opened on a fresh folder with its title, versions and log; on a v1 folder the error window showed until closed and the folder was left as it was.
2. **Bring in v1's work** (done).
   - An API over the existing import: whether a v1 folder is found, its plan (scans, batches, presets, flaws, flaw batches, fatigue presets; new and already here), start, and follow the job.
   - Home shows it when a v1 folder is found and anything in it is not here yet. Settings · Data folder offers it always, with another v1 folder chosen by Browse.
   - The plan is shown before anything is written; progress while it runs; at the end, what came across and what couldn't, each named.
   - Checked on a copy of v1's own data folder. Its counts match the inspect folder made from the same data by script, and running it again adds nothing.
   Done as:
   - `/api/v1-import`:
     - GET gives the offer for v1's own folder (`%LOCALAPPDATA%\Tower`, or `TOWER2_V1_ROOT` to try a copy) or a folder given: each kind of thing with how many are here already, what won't come across and why (readings gone, a session's scan gone, presets whose values aren't valid in v2, scans nothing uses), and preset values not carried over. A folder that can't be brought in says why: not there, not v1's, this data folder, or unreadable.
     - POST starts it (422 for such a folder, 409 while another import runs). GET `/{job_id}` follows it: done of total, what came across (scans and flaws by name), how many were here already, and what failed, with the reason.
   - The dialog shows the offer, writing nothing; then progress; then what came across (each opening its scan or flaw) and what couldn't. Home offers it when v1's folder has anything not here yet ("Not now" hides it until that changes). Settings · Data folder offers it always, and another folder by Browse in the window or by its path in a browser.
   - v1's database is now opened immutable when v1 doesn't have it open. Opened read-only, SQLite made empty `-wal` and `-shm` files in v1's folder, which the checks' folder digests had missed because their test databases weren't in WAL mode; a test now uses one.
   - Checked on a copy of v1's own data folder (its database and readings, 1.4 GB), not against the inspect folder as planned: that folder wasn't made by this import (7 of its 350 scans came from it), so it can't be compared. A script counting both databases by plain SQL instead found:
     - 2,220 scans (the same v1 ids), 45 batches with each one's scans, 89 presets, 19 flaws, 4 flaw batches with each one's flaws and 5 fatigue presets, all as in v1;
     - the readings of 25 sampled scans the same, value for value.
     - The import took 2 min 19 s with none failed.
     - Run again, it brought nothing: all 2,239 were here already, the counts didn't change, and v1's folder was left as it was, byte for byte, with no files added.
3. **Updates** (done).
   - `/api/update` reads `latest.json` from the shared drive (unreachable is not an error, just no news), compared with 2.0.0.
   - A banner in the app's shell: the new version, its notes, and the installer's link opened in Explorer.
   - The file's format stays exactly what v1's client reads, so the same entry tells v1 users about v2. A test reads it with v1's own parser.
   Done as:
   - `backend/services/updates.py` reads the shared `latest.json` (or `TOWER2_UPDATE_FILE`, to try a release before it is shared), in v1's format: version, `download_url`, `release_notes` (a list or one text), `size_mb`.
     - Versions compare as v1 compares them: the first four dotted numbers.
     - A file that is missing, unreadable, not JSON or slower than 5 s (a drive mounted but offline) is no news.
     - `entry()` writes a release's entry in that format; slice 7 uses it. A test reads such an entry with v1's own `UpdateChecker`: v1 at 1.0.7 sees 2.0.0, with its installer, notes and size.
   - `GET /api/update` gives the version running and the newer one, if any. `POST /api/update/installer` selects the installer in Explorer, or opens a web address in the browser. It only ever opens the one the file names, read again when pressed, and gives 409 when there is none or the file isn't where the entry says.
   - The banner, over the top right of the shell, asks once when the window opens. It shows the new version, its size, and up to four notes (more on request), with Later and Show installer.
   - Checked against a test file naming 2.0.1: the banner showed it, and Show installer opened Explorer on the installer's folder. Naming 2.0.0, or no file at all, showed nothing. The real shared file is read too: it names 1.0.7, so v2 has no news from it.
4. **The bundle** (done).
   - PyInstaller builds from `api/desktop.py`: the built frontend, the database migrations, `version.json` and `CHANGELOG.json`. Every job task module is declared, since workers import them by name.
   - It leaves out v1's `app/` with NiceGUI, PyVista and VTK, which v2 doesn't use.
   - `build/cython_modules.txt` lists v2's business logic: the engine as now, and `backend/` services and domain with calculations or file formats. The API, migrations and `__init__` files stay Python, by its own rule.
   - `python build/build.py dev` and `release` build v2; v1's build is kept as is, under its own command, while v1 is supported.
   - Checked:
     - the built app opens, assesses a scan through the job runner (spawned workers);
     - it exports, shares and opens a package;
     - it opens the 466k scan in 3D, all without Python installed.
   Done as:
   - `build/tower2.py` builds Tower 2; `python build/build.py dev`, `release`, `cython` and `clean` run it. v1's build is unchanged under `v1-dev`, `v1-release` and the rest, with its list renamed `build/cython_modules_v1.txt`.
     - Both builds run `npm run build` first, so the bundle carries the frontend of the sources it was built from. Each bumps `version2.json`'s `build`, which is also the `.exe`'s fourth version number (2.0.0.3 in its properties).
     - The app is `dist/Tower2/Tower2.exe` (185 MB), a folder build. It bundles `api/desktop.py` with all of `api`, `backend` and `engine` declared, so every job task module is in, whatever it is named. The data files are `frontend/dist`, `version2.json`, `CHANGELOG.json` and `assets`. There is no schema file to carry: the migrations are code.
     - Left out: v1's `app/`, `update/`, NiceGUI, PyVista, VTK, matplotlib, SciPy, Qt, Cython and setuptools.
   - `build/cython_modules.txt` is v2's list: the engine as v1's list had it, and 15 backend modules with rules or file formats (the v1 import, compress, flaw fields, the measurement-file, histogram and joint-list readers, packages, and the workbooks).
     - A release compiles them and copies the tree to `build/dist_source_v2` with each `.py` replaced. It removes the `.pyd` from the sources, where Python would otherwise run them instead of an edited `.py`. It then imports each one compiled before bundling.
   - Two things don't survive Cython as it was set up for v1, both found here:
     - **Cython's reading of annotations changes what code does.** With `value: Optional[float]`, `float(value)` was taken as a no-op, so `cleanliness._limit_factor(None)` failed on `None > 0` instead of falling back to the default. Every scan without an upper reading limit would have failed to assess. Tower 2's build compiles with `annotation_typing=False`.
       - v1's build keeps its own settings. v1 1.0.7 isn't affected, since that function is v2's, but a v1 build made from this repository would be.
     - **A Pydantic model's plain method, compiled, is taken for a field without a type.** So `domain/remaining_life.py` and `domain/flaw_package.py` stay Python (validators are fine).
     - The list's header says both. `tests/test_build.py` checks them, the list's rule, the job task modules, the spec and the version resource.
   - Checked:
     - The whole backend suite ran against the compiled modules (483 passed); the first failure above was found only that way.
     - Then the dev build and the release build each ran on a fresh folder, started with Python off the PATH and the v1 folder pointed elsewhere:
       - A .corr given on the command line opened the window on its dialog (as a double-click will) and imported 3 scans, among them the 466k-reading one.
       - Assessing ran in spawned `Tower2.exe` workers: 4.2 s for the 466k scan, its 748 window rows and results identical between the two builds.
       - The 3D view showed it, a 3 m section and the whole scan.
       - A .flaw written by the dev build opened in the release build, and its flaw assessed as v1 did (20.0 years, FAD exceeded).
       - Exported: the readings as Excel (1.7 MB, 3.6 s), a batch as v1's 7-sheet workbook, the batch as a .corr and the flaws as a .flaw.
       - Closing the window stopped every process; the log had no warnings.
     - Python was taken off the PATH, not uninstalled; slice 6 runs it on a clean machine.
5. **The installer** (done).
   - Inno Setup for "Tower 2": its own id and install folder, Start-menu and desktop shortcuts, and `.corr` and `.flaw` associated with v2, which opens a package given on its command line (M7).
   - Installing over an older v2 closes it first and keeps its data. Uninstalling leaves the data folder.
   - v1's installer and data are not touched.
   Done as:
   - `python build/build.py release` now ends with the installer, and `installer` builds it alone from `dist/Tower2`. The output is `dist/installer/Setup_Tower2_2.0.0.exe` (54 MB). `build/tower2.py` writes its Inno Setup script (`dist/installer/Tower2.iss`).
   - Tower 2 has its own AppId (`687EF55F-...`, kept for good), name and folder (`Program Files\Tower 2`), so it installs beside v1.
     - It installs for everyone by default, as v1 does. "Just for me" can be chosen in its first dialog (or `/CURRENTUSER`); it needs no administrator and installs to `%LOCALAPPDATA%\Programs\Tower 2`.
     - There is one Start-menu shortcut (no folder), and a desktop shortcut unless unticked.
   - `.corr` and `.flaw` open `Tower2.exe "<file>"`, so a double-click opens the window on the package's dialog (M7).
     - Where .corr has been opened with v1 before, Windows asks once which app to use, listing Tower and Tower 2, and remembers the answer. That is Windows' rule when a second app takes a file type; an installer can't choose for the engineer. .flaw, which only Tower 2 opens, opens directly.
     - Uninstalling removes Tower 2's file types and gives .corr back to v1 when v1 is still installed.
   - Installing (or uninstalling) closes a running Tower 2 first:
     - first as its window's close button does, so its server and jobs stop cleanly, and an interrupted job resumes at the next start;
     - then forced only for what is still running after 10 s.
     - The old version's program files (`_internal`) are removed before the new ones go in, so nothing of an older version outlives an update. The data folder is never the installer's: uninstalling leaves it.
   - Checked on this machine, "just for me" (installing for everyone needs an administrator's approval, which slice 6 covers on a clean machine):
     - Installed in 15 s, with the shortcuts, file types and an entry in Apps.
     - A .corr opened through its registered command and its 3 scans imported. Then, with Tower 2 running, the installer ran over it: Tower 2 closed itself cleanly (its log ends "closed"), the program files were replaced, and the data was kept.
     - A .flaw double-clicked in Windows then opened the installed Tower 2 on its package, with the 3 scans still there.
     - Uninstalled while running: Tower 2 closed cleanly, and the program folder, shortcuts, file types and Apps entry went. .corr went back to v1 and the data folder stayed.
     - v1's install (6,566 files), its .corr type and its data folder (560 files) were compared before and after and are unchanged.
   - Found for slice 6:
     - In the window, anything the frontend keeps in the browser's storage lasts only until Tower 2 closes. The window runs WebView2 in private mode, on a new port each time. So Home's "Not now" on the v1 offer, for one, is forgotten at the next start.
     - A package double-clicked while Tower 2 is open starts a second Tower 2 on the same data folder, rather than opening it in the first.
6. **Release review** (done; `docs/reviews/m11-release-review.md`) — a side-by-side checklist in `docs/reviews/`.
   - A clean Windows machine, or a virtual one, with v1 1.0.7 installed and used.
   - Install v2, open it, bring in v1's work, assess, export, open a `.corr` and a `.flaw` by double-click.
   - The update banner from a test `latest.json`, both in v1 and in v2.
   - Install over itself, uninstall.
   - Opening times and memory on the largest scans measured against M4's figures.
   - Anything found fixed before release.
   Done as:
   - Run on the engineer's laptop, with v1 1.0.7 installed and in use, because Windows Sandbox would not install (0x800f0920 twice). Safeguards: v1's install, data (hashed) and registry recorded before and compared after, unchanged; Tower 2 on a scratch data folder; v1's banner on a scratch copy of v1; Python off the PATH; every administrator prompt answered by the engineer.
   - Every item passed. Installed for everyone; v1's work brought in (26 scans and 1 flaw in 7 s); a batch assessed and exported four ways; a `.flaw` and v1's `.corr` opened in the running window by double-click, and a `.corr` started Tower 2 when closed; the banner in both v1 and v2; build 6 installed over a running build 5, which closed gently and kept its data; uninstalled while running, leaving v1's `.corr` handler and Tower 2's data.
   - For the release notes: on a machine with v1, Windows asks once which app opens a `.corr` (no installer can answer it); choose Tower 2 and Always.
   - Fixed, found here: **a hand-over that came while the window was loading froze Tower 2** (window and API). pywebview 6.0 sets on-top from the calling thread, which deadlocked with the loading window; the hand-over now only restores and shows (both on the window's thread), and the starting process passes on its foreground right. Froze 3 of 3 before, 0 of 3 after, from source and in the installed build 6.
   - Fixed, both found in slice 5:
     - **The window keeps what the page stores.** WebView2's profile is now in the data folder (`window/`), not a private one, and the window serves on a port fixed by the data folder (47000-47999, from its path; a free one when that is taken, with a warning in the log), so the page's origin, and with it its storage, is the same at each start. Home's "Not now" on the v1 offer is remembered.
     - **One Tower 2 per data folder.** The running app records its process and port in `window/instance.json`. A second start finds it, checks the process lives and that its API serves the same folder, hands over its package (`POST /api/window/show`, not in the API's schema), or just raises the window, and exits. The package opens in the first window's dialog, as a double-click does.
     - Checked in build 5: a second start with a .corr exited in 2.4 s and its dialog opened in the first window; a third with nothing exited in 2.5 s; a value stored in the window was still there after closing and starting again on the same port; `instance.json` went with the window.
   - Opening times in the built window (build 5, compiled; same machine as M4), each scan imported read-only from v1's data, four opens each, the first after the app started:

     | | M4 (frame in the browser pane) | Build 5 (its own window) |
     |---|---|---|
     | Open, 674k grid, to readings shown | 0.12-0.17 s; coloured by 0.20 s | 0.14-0.16 s; coloured by 0.22 s |
     | Open, 466k scan, to readings shown | 0.11-0.13 s; coloured by 0.19 s | 0.11-0.17 s; coloured by 0.21 s |
     | First open after the app starts | 0.40-0.50 s | 0.64 s (coloured 0.72 s) |
     | Start, launch to the window shown | - | 4.7-6.5 s |

   - Memory (working set) in build 5: at rest after starting 590 MB, of which Tower 2's own process 200 MB and the window's six WebView2 processes 390 MB; 1.0 GB with both scans opened (the readings are held in the page, as M4 chose), and it stays there while the screen is open. M4 recorded no memory to compare with.
7. **Release** (done as 2.0.1 in M12 step 11).
   - Build the installer.
   - With the engineer's go-ahead: copy it to the shared drive and add its entry to `latest.json`.
   - Tag the commit `v2.0.0` and push.
   - Done as: 2.0.0 was built, copied to the shared drive and tagged, but never announced. After M12 the release went out as 2.0.1, with its own `latest-tower2.json` in place of v1's `latest.json`.

## M12 — Redesign after review (done)

The engineer reviewed every screen in the built window and asked for changes screen by screen. No calculation changed, except the lowest remaining life's sensitivity rule (CHANGELOG). The direction:
- Home's one job is choosing an analysis.
- Each analysis has its own lists.
- The sidebar holds fixed sections per analysis and only the batches pinned.
- Corrosion and fatigue look and work alike, apart from what they show.

1. **Home** (done) — analyses grouped by damage, each a card drawn from its latest work; planned analyses greyed, on Home only.
2. **Scans and batches as in v1** (done) — Scans lists the scans in no batch; Batches lists every batch, each opening in place to its scans.
3. **A scan's pages** (done):
   - the preset card lighter, with sensitivity as an icon;
   - the grid zooms (buttons, or Ctrl and the wheel, kept per machine);
   - the result charts scaled to their values;
   - the band classification on one row.
4. **Night mode** (done) — a sun and moon button in the sidebar. The system's choice until one is picked, then that one, kept per machine. Charts, the strip and the 3D view redraw on a switch.
5. **The fatigue screens** (done):
   - **Lists and sidebar:** Flaws and Flaw batches are separate, as Scans and Batches are.
   - **A flaw's page:**
     - a strip with remaining life, final crack, the failure point and v1's answer;
     - the crack drawn growing year by year, as on Home; only the drawing animates;
     - the charts in Home's line style;
     - the inputs in a shorter column with values side by side, scrolling on its own;
     - an input another one rules out is hidden, as in v1, by the backend's rules: p only for an embedded crack, the weld side the weld type uses, CP only in seawater, L only where Mk is worked out.
   - **A flaw batch:** the corrosion batch's header, state bar, Answers and Inputs views, and its inputs panel beside the table, which hides ruled-out inputs while the flaws agree on what rules them out.
   - **Fatigue presets:** cards in columns by environment, with a side panel; a new preset is copied from one.
6. **One layout for the lists** (done):
   - Scans, Batches, Flaws and Flaw batches share the header, the search box, Recent, Made and Name, the columns and a preview on click.
   - A search finds what is in batches too and says where.
   - A row also opens by its own button, and on a batch's table a click selects and a double click opens, in both analyses.
7. **Pinned batches** (done) — a batch is pinned from its header or its row on the batch list. The sidebar lists only those, in the order pinned, and the batch open while it isn't pinned. Pins are kept per machine, not in the data folder.
8. **The 3D view's flicker** (done) — the canvas was sized in pixels from its box, so at some window sizes it pushed the page into scrollbars that narrowed the box, which shrank it, and so on, several times a second. It now fills its box by CSS. Checked at four window sizes with scrollbars shown.
9. **Code review** (done; `docs/reviews/m12-code-review.md`) — four separate readings of `engine/`, `backend/`, `api/` and `frontend/src/`: architecture, performance, Cython coverage and error handling, and comments. Every finding is fixed except two left on purpose (moving the Pydantic models' methods out for Cython, and splitting `FlawService`), each with its reason. The regression check stayed identical; on Batches an opened batch now lists its scans in the batch's own order.
10. **Decided not needed** — a batch's Answers view, night mode on every screen and the Excel report's redesign: the engineer found them fine as they are.
11. **Release 2.0.1** — 2.0.0 was tagged and its installer copied in M11 but never announced, so this release is 2.0.1 (the engine is 2.0.1 too).
   - A separate app beside Tower 1.0.7, as above: its own update file, v1's `latest.json` untouched. Tower 2 still opens a double-clicked `.corr` (the engineer's choice); v1 gets it back if Tower 2 is uninstalled.
   - Built with `tower2.py release`: 44 modules compiled; the built app started on a scratch data folder, served its API and drew Home.
   - Published (2026-12-11): `Setup_Tower2_2.0.1.exe` (build 10, 54 MB) and `latest-tower2.json` with its sha256, on the shared drive; v1's `latest.json` byte-for-byte unchanged. `main` and the `v2.0.1` tag pushed.
   - Installed on the engineer's laptop for all users, beside v1 1.0.7, with the try-out data folder copied in as its data. The installed app reported 2.0.1, engine 2.0.1 and schema 20 over it.
12. **Assessments kept bounded** — every corrosion assessment kept all its window rows (about 0.5 MB), with no limit. Now only a scan's newest five do; an older one keeps its row and each check's worst window, with how many windows the check had (migration 21, which slims existing data the same way). Its answers, governing check and staleness come out exactly as before; it shows no chart along the pipe, and opening a window other than a check's worst says it isn't kept. A package carries an older assessment as it is kept. Fatigue assessments and readings versions are unchanged. Checked by `tests/test_backend_assessment_retention.py` and on a copy of the try-out data (a scan assessed seven times: its oldest two keep 4 of 1,156 rows each).
