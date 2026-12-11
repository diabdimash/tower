# M12 review: the code after the redesign

The whole of Tower 2 was read after the redesign rounds: `engine/`, `backend/`, `api/` and `frontend/src/`. v1's `app/` and generated files were left out. Four reviewers read it separately, each without the others' findings:

- architecture and reuse;
- memory and performance;
- Cython coverage, security and error handling;
- comments.

Each finding kept here was checked against the code. The four under "Fix first", the Cython coverage (5, 6), the batch-run lane (8) and the memory and performance findings (16 to 23), error handling (24 to 30) and comments are fixed, each noted under its table. Architecture and reuse findings 9 to 15 and the minor list are fixed too, except splitting `FlawService`; Cython finding 7 is not done. The order is the suggested order of work.

How it was checked:

- **Code.** Read in place; the boundary test (3 pass), `npx tsc --noEmit` (clean), frontend tests (154 pass) and backend tests (507 pass) were run. After the fixes: frontend 152 pass (dead helpers' tests removed, one added), backend 536 pass, `npm run build` clean.
- **Timings.** Taken against the dev API over the try-out folder (26 scans, the largest 268,740 readings), and by cProfile on a scratch copy of it, deleted afterwards. One summary GET wrote a cache row into the try-out database: summary GETs are not free of side effects (finding 21).

## Fix first

| # | Finding | Where | What can go wrong | Fix |
|---|---|---|---|---|
| 1 | **A package's scan ids become folder names unchecked.** In merge mode, the default, the ids in a `.corr` are kept as the local ids. They are joined onto the scans folder; a deleted scan's folder is removed with `rmtree`. | `backend/services/package_import.py:161`, `backend/store/scans.py:55`, `:342`, `backend/domain/package.py:64` | A crafted `.corr` with the scan id `C:/Users/<name>/Documents` imports cleanly (an absolute part replaces the base path). Deleting that scan later removes that folder. `..` reaches the data folder. | Check ids when the manifest is read (32 hex characters, as v2 makes them). In `_path` and `delete`, refuse any path not inside the scans folder. |
| 2 | **The local API accepts any caller.** It listens on 127.0.0.1 only and has no CORS, which stops JSON requests from web pages. Multipart uploads are "simple" requests, though, and there is no Host check against DNS rebinding and no token. | `api/desktop.py:58`, `api/app.py` | A web page open in the user's browser can upload a scan or a package to any of the 1,000 possible ports. A rebinding page can reach every route, including delete and finding 1. | Trusted hosts (`127.0.0.1:<port>`, `localhost:<port>`); refuse an `/api` request whose Origin isn't the app's own; a per-start token the page sends as a header. |
| 3 | **`PUT /api/scans/{id}/inputs` skips the input rules.** It calls the store, not `ScanInputsService`. | `api/routes/scans.py:194-198` | Any API caller can save a wall thicker than half the OD, an rsfa above 1 or a derived ID. The screens never call it; only tests do. | Delete the route, or route it through the service. |
| 4 | **No error boundary.** | `frontend/src/main.tsx`, `App.tsx` | A render error from unexpected data, or a lazy chunk that fails to load, leaves the window blank with no way back but closing it. | One boundary at the top and one around each lazy screen, with the error and a Reload button. |

Fixed:

1. **Package ids.** A `.corr` whose scan ids aren't plain names (letters, digits, `-` and `_`, at most 64) is refused as damaged when it is read. `ScanStore` refuses any scan id or fingerprint that isn't a plain name before it builds a path. Deleting a scan whose id isn't one removes its row and touches no files.
2. **The local API** (`api/guard.py`) refuses:
   - a request whose Host isn't 127.0.0.1 or localhost;
   - an `/api` request whose Origin isn't the server's own;
   - in the installed window, an `/api` request without this start's token. The page hands the token to the window as an HttpOnly, SameSite=Strict cookie, so downloads carry it. A second start reads it from `window/instance.json`.

   Development (`--dev`, `python -m api`) has no token. Vite's proxy now keeps the page's Host, so the Origin check holds there too. Checked in headless Chromium against the built frontend with a token: the page loads and its requests pass. Without the token, or from another Origin or Host, requests get 403.
3. **`PUT /api/scans/{id}/inputs` is gone.** `PATCH`, which applies the rules, is the only way to change a scan's inputs. The API types were regenerated.
4. **Error boundaries.** One wraps the whole app and one wraps the screens, and the screens' boundary clears when the address changes. Checked by blocking the 3D view's chunk: "Part of Tower didn't load" with Reload and Home, and the sidebar still works.

## Cython coverage

| # | Finding | Where | Fix |
|---|---|---|---|
| 5 | Five BS 7910 formula files are commented out: stress intensity, reference stress, weld factors, misalignment and geometry limits. The only reason given is "As in v1's list". v1's likely reason, annotation typing, no longer applies: v2 compiles with `annotation_typing=False`. | `build/cython_modules.txt:55-60` | List them, then build with `--keep` and run the tests on the compiled modules. |
| 6 | `backend/services/input_sheets.py` is a file format, like the exports already listed. | `build/cython_modules.txt` | List it. `riser_presets.py`, `flaw_view.py` and `export_scan_results.py` are rightly left as Python. |
| 7 | `domain/assessment.py`, `fatigue_assessment.py`, `preset.py` and `fatigue_preset.py` can't be compiled while their Pydantic models carry plain methods. | as named | Only if protecting them matters: move `internal_diameter` and `apply` out into functions. |

Every listed file exists, and nothing compiled uses `__file__`, `inspect` or runtime annotations.

Fixed (5, 6): the five BS 7910 files and `input_sheets.py` are on the list. Built with `tower2.py cython --keep`: 44 modules compiled, none failed, and the fatigue, flaw, input sheet, joint list and build tests (130) passed against the compiled modules before the `.pyd` files were removed. Not done (7): moving the Pydantic models' methods out, which is a refactor of the domain models for little protection.

## Architecture and reuse

| # | Finding | Where | Fix |
|---|---|---|---|
| 8 | **Corrosion and fatigue batch runs can run at once.** Each has its own lane, though a lane exists so that long runs don't compete. Single runs, imports and exports start on their own threads from the API, and each job sizes its pool from free memory on its own (finding 17). | `backend/services/batch_runs.py:46`, `flaw_batch_runs.py:37`, `api/background.py`, `backend/jobs/runner.py:194` | One lane, and one memory budget across live jobs, decided in `backend/jobs`. |
| 9 | **Run state is copied four times.** `_state`, `cancel`, `_going` and `_describe` are copied between corrosion and fatigue runs, single and batch; `_message` between compress, package import and v1 import. A fix to "interrupted" or the time left in one copy misses the others. | `backend/services/batch_runs.py:109,148`, `flaw_batch_runs.py:102,120`, `single_runs.py:89,101`, `fatigue_runs.py:79,95` | One run tracker in `backend/jobs`; each service keeps only its plan. |
| 10 | **The scan preview picks the governing check itself.** It applies the sensitivity rule in the UI, which ADR 0005 says the UI doesn't do. A third copy, `lowestPerCheck`, is used only by its test. | `frontend/src/screens/scanList/ScanPreview.tsx:154-210`, `scanList/lists.ts:93` | The backend sends the governing check and window; delete `lowestPerCheck`. |
| 11 | **Fatigue results are an untyped dictionary.** The frontend reads `final_Lr`, `final_a_mm` and others by string, so a renamed key still compiles. | `backend/domain/fatigue_assessment.py:114`, `screens/flaws/ResultsPanel.tsx:64` | A typed results model, as corrosion has (ADR 0007). |
| 12 | **The four list screens are two pairs of the same screen.** Scans and Flaws; Batches and Flaw batches. Each repeats the header, search, order, expandable rows, "first 10 of N" and preview. Shared parts are imported from sibling screens (`highlight`, `levelParts`, `OrderToggle`, `StateChip`). The two inputs panels repeat their shell too. One difference is unflagged: an opened batch row orders its scans by activity, a flaw batch row keeps the batch's order. | `screens/ScanList.tsx`, `flaws/FlawList.tsx`, `batches/BatchList.tsx`, `flawBatches/FlawBatchList.tsx`, `scanList/lists.ts`, `flaws/flawLists.ts`, `batches/InputsPanel.tsx`, `flawBatches/FlawInputsPanel.tsx` | A shared list shell and a shared inputs panel shell in `components/`, with rows and field rules per analysis. Decide the row order. |
| 13 | **Small helpers are copied.** Error text has 22 copies in three forms, so dialogs word errors differently. There are also 9 `plural`, 6 life-level tables, 5 check-label tables, 2 `SplitBar` and 2 `refusal`. Number formats mix `en-GB`, `en-US` and the Windows locale. The 20 and 50 year limits are hard-coded in the batch preview and its tooltip. | across `frontend/src` | One module each in `lib/`; one number format; the limits from the API. |
| 14 | **The batch screens are too large.** `BatchScreen.tsx` is 844 lines with about 17 pieces of state; `FlawBatchScreen.tsx` is 624. | `screens/batches/BatchScreen.tsx:85-110` | A loading hook and a dialog/menu reducer; panels as children. |
| 15 | **Data is loaded two ways.** `useApi` (13 files) and about 35 hand-written loaders, each with its own loading state; one has no cancel guard. `useApi` doesn't reload when its inputs change, which is likely why. | `lib/use-api.ts`, `screens/flaws/HistogramPanel.tsx:221` | Give `useApi` dependencies and move the loaders onto it. |

Minor:

- Unused exports: `fetchBatch` and `fetchBatchScans`. Exports used only by their own tests: `checkInSentence`, `levelText`, `filterParam`, `parseFilter`, `differenceText`, `flawDifferenceText`.
- Naming in `Backend` (`wiring.py:136-163`) mixes stores and services: `batches` is a store, `batch_service` a service. `FlawService` holds flaws, flaw batches, fatigue presets and sources, and borrows corrosion's `RejectedInputs`.
- `_only_preset_inputs` is defined twice in `domain/preset.py` (`:48`, `:87`). `fingerprint` has the same body in two domain modules.
- The project notes still say I/O "stays in `app/`", calls the backend "being built", and places fatigue histograms in v1's folder.

Fixed:

- **9.** `backend/jobs/runs.py::RunTracker` holds a run's state, cancel, "going", time left and place in the lane for all four run services. It reads the lane through a callable, so a test or a restart that swaps the lane is seen. `reason` and `message` are the one failure text; the four `_message` copies are gone.
- **10.** The backend sends `AssessmentResults.governing` (the check, its life as `check_life` counts it, whether that is the sensitivity answer, and its worst window). Each `CheckCell` carries `life_years`, `life_level` and `by_sensitivity`, and each `BatchRow` carries `lowest_check`. The scan preview, the batch preview and Home use those; `checkLife`, `lowestCheck` and `lowestPerCheck` are deleted. `remaining_life.governing` has its own tests.
- **11.** `CrackGrowthResults` types a fatigue assessment's results. Every field is optional and extra keys are kept, so stored JSON loads and saves unchanged (`as_stored()`). The export, the v1 comparison and the growth-history check read fields, and `ResultsPanel` no longer casts to a string-keyed record.
- **12.** `components/BatchListRows.tsx` is the one row shell for Batches and Flaw batches, and `components/InputsPanelShell.tsx` the one inputs panel frame (who, filter and find, foldable sections, changes, Apply). Each analysis keeps its own fields and rules. `scanList/lists.ts::entriesOf` builds both lists' entries. `OrderToggle`, `highlight` and `parsePicked` live in `components/ListParts.tsx`, the state chips beside their analysis, and `OpenPackage` and `pickPackage` once each (`pickPackage` had three copies). Row order, as decided: an opened batch on Batches now lists its scans in the batch's own order, as Flaw batches and both batch screens do ("First 10 of N"); a test holds it.
- **13.** `lib/errors.ts` (`errorText`, `problemsText`, `refusal`; 38 files moved onto it), `lib/format.ts` (`plural`, `count`), `lib/checks.ts` (check names, short names, series colours, level text and bar classes), and `components/SplitBar.tsx` (one split bar, its hover and the header hovers worded from the API's limits; the 20/50 defaults are gone). Every number format is `en-GB`.
- **14.** `BatchScreen.tsx` is 418 lines: `useBatchOverview` and `useBatchQuality` load, one `Open` state names the dialog open (`BatchScreenDialogs.tsx`, replacing seven states), and `BatchHeader` and `SelectionBar` are children. `FlawBatchScreen.tsx` is 324 lines with `useFlawBatch`, `useSourceChecks`, `FlawBatchHeader`, `FlawBatchTable` and `FlawBatchScreenDialogs`. `MenuItem` is shared.
- **15.** `useApi(load, deps)` reloads when its dependencies change and drops late answers. Twelve loaders in ten files moved onto it, and the histogram sources load has its cancel guard. Loaders that keep old data on screen while reloading, cancel with an AbortController, or share a dialog's error line stay hand-written, since moving them would change what the screen shows.
- **Minor.** `fetchBatch`, `fetchBatchScans`, `levelText`, the batch filter (`keeps`, `filterParam`, `parseFilter`) and both `differenceText`s are deleted with their tests; `checkInSentence` is used by the inputs rows. `Backend` documents its naming rule and groups stores before services. `RejectedInputs` lives in `services/rejected.py`, shared by both analyses. `values_fingerprint` is the one fingerprint body, and `_only_preset_inputs` is one validator on a shared base. The project notes are corrected and describe the run tracker. Not done: splitting `FlawService` (flaws, flaw batches, fatigue presets and sources) into one service each, which would move most of the fatigue routes for no change in behaviour.

## Memory and performance

The API process stayed at 301-303 MB over 120 heavy requests, so no backend leak was found. Effects, timers, charts and the 3D view clean up after themselves, with one exception (finding 20).

| # | Finding | Measured | Where | Fix |
|---|---|---|---|---|
| 16 | **A new SQLite connection for every read** sets WAL each time. Connecting, setting WAL and closing cost 4.4 ms; a query on an open connection 0.02 ms. Some reads are repeated: the scan list three times, the latest assessments twice. Batch members are read one batch at a time. | Scans overview: 17 connections, ~110 ms. Home: 26, 150-210 ms. | `backend/store/database.py:21-45`, `services/batches.py:139-166`, `home.py:36` | Reuse a connection per thread; set WAL once; read batch members in one query; pass loaded lists on. Expected: tens of ms. |
| 17 | **The memory cap is per job.** Each job's first item starts whatever free memory says, and its pool is sized at its start. A single run or export started during a batch run adds its own pool on top. | | `backend/jobs/runner.py:194` | With finding 8: one budget across jobs. |
| 18 | **A window's detail reruns the whole scan.** Transposing, global pressure and cleanliness run each time, and the grid is converted twice. Home fetches one window on every visit. | 269k readings: 145 ms in process, ~350 ms over HTTP; about 0.4-0.9 s at 674k. | `backend/services/assessments.py:200,236-251`, `screens/home/Home.tsx:264` | Keep the last few rebuilt results; convert once; give Home a lighter card. Don't change the engine's numbers. |
| 19 | **The readings grid rebuilds its columns on every screen re-render.** `defaultColDef` is written inline, and the screen re-renders on every scroll stop and focus change. | Not timed | `screens/scan/ReadingsGrid.tsx:216` | A fixed default column definition; memoise the grid. |
| 20 | **Leaving the 3D view keeps its WebGL context until garbage collection.** Hovering re-renders the whole screen and rescans the section for its thinnest reading on each move. | | `screens/scan/PipeView.tsx:184`, `Pipe3DScreen.tsx:107,186,214` | `forceContextLoss()` after `dispose()`; memoise the thinnest reading; keep the hover card's state in its own component. |
| 21 | **The readings ETag saves almost nothing.** A 304 is answered only after reading, rebuilding and hashing the grid twice. WebView2's disk cache for the try-out folder is 147 MB. Summary GETs also write cache rows. | 304 in 42 ms against 51 ms for the full 2.2 MB. | `api/routes/scans.py:180-190`, `backend/domain/scan.py:84` | An ETag from the scan's row and the parquet's metadata, or `no-store`; cache the fingerprint. |
| 22 | **The sidebar reloads four full lists on every navigation** to show counts and pinned names, and its counts blank while it does. | ~60 ms now; ~300 KB of JSON per move at 1,000 scans | `components/Sidebar.tsx:23-48` | A small sidebar endpoint of counts and names; keep the old values while reloading. |
| 23 | **Some records are never pruned.** Jobs and their items; `received/` and `exports/` until the next import or export (a 224 MB `.corr` can sit for days). Window rows are kept by design: about 400k more per rerun of a 340-scan batch. | | `backend/store/jobs.py:121-130`, `services/package_import.py:64`, `export_jobs.py:73` | Prune finished jobs after N days; clear `received/` and `exports/` at start; LIMIT recent jobs in SQL. |

Fixed:

- **16.** Each thread keeps one connection (`backend/store/database.py`). A read or transaction inside this thread's own open transaction still gets a connection of its own, as before. A thread that ends has its connection closed when the next one opens. The overview reads the scan list once, passes what it has read on, and reads every batch's members in one query. Measured on the try-out folder, in process: scans overview 46 to 2.2 ms, Home 70 to 3.1 ms, flaw rows 23 to 1.0 ms. Over HTTP, with the test suite running beside it: scans overview about 8 ms, Home about 10 ms.
- **8 and 17.** Corrosion and fatigue batch runs share one lane (`Backend.long_runs`), and "queued behind" names a run of either kind. Every job in the process counts against one memory budget: a job starts an item without room in free memory only when nothing else is running.
- **18.** The engine's run for a window is kept for the four newest (assessment, window) pairs, and its grid is converted once. First click on a 270k-reading scan 117 ms; the same window, or another check of it, 10 to 12 ms. Checked that the engine leaves its input grid unchanged.
- **19 and 20.** The grid's default column definition is one fixed object. The 3D view calls `forceContextLoss()` on leaving, and its thinnest reading and end label are memoised.
- **21.** The ETag comes from the stored fingerprint and the readings file's size and time, so a 304 reads nothing: 5 ms, against 21 ms for the full response. A saved edit changes it (tested).
- **22.** `GET /api/sidebar` gives counts and names only (6 ms), and the sidebar keeps its last values while it reloads.
- **23.** Received packages and exports past their keeping time are removed at start (`Backend.tidy`, in the app's process only), and recent jobs are limited in SQL. Job rows themselves are kept: failed-run markers on batch rows and export downloads read them.

Minor: dialogs keep polling an export after they close, until it ends. The window map rebuilds its chart on each cell. Home runs two animation timers. Tables aren't virtualised; that's fine at 340 rows, but watch it at 1,000. Why the page grows by about 400 MB when a scan opens (M11) is still unexplained; a heap snapshot of the window would say.

## Error handling

| # | Finding | Where | Fix |
|---|---|---|---|
| 24 | **Raw exception text reaches the user.** A readings file deleted or corrupt shows "FileNotFoundError: [Errno 2] …"; a full disk shows "OSError: [Errno 28]". A Pydantic error from corrupt stored JSON is shown as a 422 that blames the user's input. | `api/errors.py`, `backend/store/scans.py:111` | A "readings missing" error naming the scan; plain messages for a full disk and a file in use; 422 only for request validation. |
| 25 | **The engine has bare `except:` clauses.** In global and local analysis they quietly substitute `yscp = a`; in grid operations they `pass`. Probably VBA parity, so the numbers stay as they are. | `engine/corrosion/pipeline_analysis/global_analysis.py:297,302`, `local_analysis.py:219,224`, `grid_operations.py:82-152` | Narrow them to the arithmetic errors meant, and log when the fallback is used. Needs your approval: engine code. |
| 26 | **Histograms share a fixed temp name.** Two workers saving the same histogram during a flaw import write to the same `<fp>.tmp`. Not reproduced. | `backend/store/flaws.py:153` | A unique temp name, as `write_grid` already uses. |
| 27 | **The updater trusts the URL in `latest.json`.** It accepts `http://` and has no hash check. | `backend/services/updates.py:114-121` | A `sha256` in `latest.json`, checked; refuse `http://`; sign the installer. |
| 28 | **Packages are read whole into memory, unbounded.** A zip bomb would kill the worker; the runner records that as a failed item, so the damage stays contained. | `backend/services/packages.py:152-200`, `flaw_packages.py:112` | Check sizes and the compression ratio before reading. |
| 29 | **Closing the window with X skips the unsaved-edit guard.** Grid edits autosave in 300 ms, so only a refused or retried save is at risk. Not confirmed. | `api/desktop.py` | Hook pywebview's closing event. |
| 30 | **Some log lines aren't ASCII.** Fatigue logs "Δ" and "°". The main process escapes them; workers set up no logging, so their warnings are lost. | `engine/fatigue/crack_growth_calculator.py:586,622`, `pipeline_analysis/data_structures.py:62`, `backend/jobs/worker.py:40` | ASCII text; a log handler for workers. |

Fixed:

- **24.** A missing or unreadable readings file is `ReadingsMissing` (409), naming the scan and the file. A full disk is "The disk is full…" (`DiskFull`), and a file another program holds is "…open in another program" with its name (`FileInUse`). A Pydantic error raised while reading stored records is a 500 `UnreadableRecord`, logged with its traceback, not a 422; only one route relied on a raw Pydantic error being a 422 (saving a fatigue preset), and it still is.
- **25.** The bare `except:` clauses catch only what they're for: `ArithmeticError` and `ValueError` in global and local analysis, logged at debug when the fallback is used; `TypeError`, `ValueError` and `OverflowError` around `float()` in the grid operations. Rerunning every stored assessment in the try-out copy reproduced all 12,940 windows exactly, and no fallback was needed.
- **26.** Each histogram save writes to a temp name of its own, and a save that finds the other writer already holding the file leaves it (tested with eight threads).
- **27.** An `http://` installer is refused. When `latest.json` gives a `sha256`, the installer is hashed and refused if it differs. The shared `latest.json` doesn't give one yet; `entry()` writes it when the release passes it. Signing the installer is not done.
- **28.** A package's members are checked before anything is read: at most 1 GB each, 16 GB in all, and no member over 1 MB compressing more than 200 to 1. Tower's own packages compress at most about 20 to 1 (measured on the try-out data). v1 packages get the same check, and reading a manifest before the check is capped too.
- **29.** The window's X asks the open screen first, as leaving a screen does. The close is cancelled, the page is asked from another thread, and it closes the window when it agrees. A page that can't be asked closes at once; a second X closes regardless. Checked in the real window: a close message from Windows asked the page and the window exited.
- **30.** The fatigue log lines are ASCII (`dK`, `deg`). Job workers log warnings and errors to the app's file for the day, marked with their process id (`backend/logs.py`).

Done well:

- No pickle, `eval` or `yaml.load`; every SQL value is bound.
- Nothing from a package is extracted to disk, so there is no zip-slip. Readings and histograms are checked against their fingerprints.
- Files are written to a temp name and replaced, before their database rows. Transactions roll back on any exception.
- Jobs survive a restart. Tracebacks are cut to one line before the UI sees them.

## Comments

The engine's and the store's comments read well; `backend/store/database.py:19` and `store/joint_list.py:10-17` are the models to follow. Elsewhere, two habits make comments read as generated:

- **History in the code.** 83 dates and 98 milestone tags ("(M8 slice 10)", "2026-12"), and "X was dropped" notes. The milestones doc and the CHANGELOG hold that history already.
- **A house style.** "is said", "when asked", "worked out", ", say)"; colon-and-semicolon chains; headers of six to eight lines listing every button. Several headers have one long line spliced in later.

Wrong now:

- `components/Sidebar.tsx:131` says the open, unpinned batch is drawn "faded". It's highlighted.
- `screens/flaws/FatigueCharts.tsx:4` says the histogram is drawn "when asked". The only caller passes `histogram={false}`. `ResultsPanel.tsx:71` still fetches the bins for that hidden chart: dead work.
- `backend/services/scan_inputs.py:9` gives "an inner diameter smaller than the outer" as a rule. The ID can no longer be set; the rule is nominal wall under half the OD.
- `FlawInputsPanel.tsx:4` says "L where Mk is 1" and `FlawInputsColumn.tsx:6` says "L only where Mk is worked out". The code shows L only for EXT and INT cracks.
- Eight files in `engine/fatigue/` begin with their v1 path.
- `scanList/lists.ts:12` describes `SHOWN_IN_BATCH` for scans only; flaw batches use it too.
- "Export" is used for a `.flaw` package (`FlawList.tsx:4`), "Share" for the button labelled Export (`BatchPreview.tsx:4`), and "Min RL" (`BatchSummary.tsx:5`), against `CONTEXT.md`.

Missing: why IDs are read in chunks of 500 (SQLite's limit on bound values; `store/fatigue_assessments.py:64`, `v1_imports.py:22`); why two effects in `FlawInputsPanel.tsx:43,67` key on joined strings; why the legacy `?batch=` redirect skips "none" and "all" (`FlawList.tsx:58`).

Fixed: the wrong comments above are corrected. FatigueCharts no longer has the hidden histogram chart, and ResultsPanel no longer fetches its bins. The missing reasons are written in. Milestone tags and dates are gone from comments across api, backend, engine, frontend, build and tests (migrations keep theirs: they are history). "Worked out" is now "calculated" and ", say)" is "(for example, …)". The headers with a long line spliced in are rewrapped. `FlawInputsPanel.tsx` is in `flawBatches/`; its L note now matches the backend's rule. That rule (L only for EXT and INT) is the same as "where Mk is worked out", so `FlawInputsColumn.tsx` was right in substance.

The style to use, for example:

- Before: `// The look of a remaining life's level (decided by the backend): the ink for its years, a soft chip, and an icon. (The "Below 50 years" tags were dropped, 2026-12: the coloured years say it.)`
- After: `// Text colour, chip and icon for each remaining life level. The level comes from the backend.`
