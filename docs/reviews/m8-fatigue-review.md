# M8 fatigue review: v2's fatigue screens against v1's

M8's last slice runs v1's fatigue data through both apps:
- each of its 19 sessions, headline answers and chart series point by point;
- its 4 batches, run, timed and exported, the workbooks cell by cell;
- a joint list imported by both;
- a `.flaw` round trip between data folders.

**Verdict:**
- **Given the same inputs, the two apps give the same answers and draw the same charts.** v2's engine was given what v1 runs today. The results:
  - all 13 headline values and all 2,752,280 values of the growth history are equal, on all 19 sessions;
  - every point either app draws lies on that history;
  - the FAD boundary and the histogram bars are equal.
- **As imported, 6 of the 17 sessions v2 can assess give v1's answer exactly.** The other 11 were stored when v1's "primary membrane" field meant Pm0 itself. v1 now reads it as a design yield, so today it runs them at Pm0 = 355.2 MPa, not the 444 MPa they were stored with (ADR 0004). v2 keeps 444.
- **The 2 sessions without a histogram source:**
  - v1 still answers them, from a made-up histogram, with final Kr of −52,461 and 1.8×10¹⁵;
  - v2 holds them as not ready.
- **The batch workbooks:** given v1's reading, 357 of the 360 cells v1 writes are equal. The 3 that differ are the embedment p of cracks with p = 0: v1 leaves it blank, v2 writes 0, as all 35 MATLAB-layout workbooks on this machine do.
- **The joint list:** both apps read the same 6 rows to the same answers. The seventh, an embedded crack with p = 0, v1 assesses at p = 0 and v2 refuses, saying why.
- **The `.flaw` round trip:**
  - Full history carried 25 flaws and 43 assessments to an empty folder, every value equal;
  - changes made on the other side merged back as chosen;
  - merging again changed nothing.

The review found four things to fix in v2, fixed in this slice (below). The most serious: the Results charts of a long answer failed to draw. That happened on one of v1's own sessions, at 172,792 points.

## How it was checked (9 Nov 2026)

- **Machine:** the same as for M4 to M7. Intel Core i7-1355U (12 logical cores), 64 GB RAM, Windows 11. It had about 19 GB of disk free.
- **v1:** a fresh scratch copy of v1 1.0.7's code, on a scratch copy of its data folder:
  - the database copied with SQLite's backup from a read-only, immutable connection (its WAL was empty);
  - the fatigue folder copied as it was;
  - `%LOCALAPPDATA%` and `DATA_ROOT` pointed at scratch;
  - the histogram source folder (`Documents\Fracture`) read in place.

  v1's own folder was only read. v1 was driven through its own code, as its screens drive it:
  - **Runs:** each session by `FatigueService.run_analysis`, as the single screen's Calculate does.
  - **Batches:** as the batch screen's Run. Every session first takes the batch's histogram folder and depth, then `run_analysis` runs in batch order. It was forced to run every session, so a batch's time is the whole batch's.
  - **Exports:** `on_export_results`, with `ui.download` caught to keep the workbook.
  - **Joint lists:** `on_import_excel`.
  - **Charts:** v1's four chart classes (`CrackGrowthChart`, `FADChart`, `DeltaKChart`, `HistogramChart`) were fed each result as its `ChartManager` feeds them. A stand-in for the `ui.echart` they write to kept the series they would draw.
- **v2:** a fresh data folder, filled by v2's v1 import from a second untouched copy of v1's data, before either app ran.
  - **Single runs:** `FatigueService.assess`, the task of the screen's `fatigue_run` job.
  - **Charts:** the screen's own `chartData` (`answers.ts`), run under Node on each rebuilt growth history.
  - **Batches, exports and the joint list:** through the running app (its API and job runner, worker processes included), timed from the press.
  - **The `.flaw` round trip:** through the backend as the routes and jobs drive it.
  - **The fixed screen:** checked in the browser.
- **Compared:**
  - every headline value and every history value, exactly (no tolerance);
  - each chart's series;
  - each workbook cell.

## Results

### The 19 sessions: headline answers

"v1" is v1 run today. "v2" is v2 on the inputs it imported. Pm0 is what v1 runs today. On sessions where it is 355.2, v2 runs 444, as the session was stored (ADR 0004).

| Session | v1 today | v2 | v1 Pm0 | v1 run | v2 run |
|---|---|---|---:|---:|---:|
| Fatigue 2025-12-02 15:13 | 19.99 y, FAD exceeded | 18.00 y, FAD exceeded | 355.2 | 0.10 s | 0.08 s |
| Fatigue Single Analysis 2025-12-12 15:07 | 18.39 y, FAD exceeded | 17.28 y, FAD exceeded | 355.2 | 5.65 s | 4.46 s |
| Fatigue Single Analysis 2025-12-15 10:54 | 19.00 y, FAD exceeded | 18.00 y, FAD exceeded | 355.2 | 0.14 s | 0.07 s |
| Fatigue Batch Analysis 2026-01-05 12:37 | 0.01 y, FAD exceeded, **made-up histogram** | not ready: no stress histogram | 355.2 | 0.01 s | |
| qwewq | 40.99 y, FAD exceeded | 40.00 y, FAD exceeded | 355.2 | 0.16 s | 0.14 s |
| qweqw | 60.00 y, max years | 59.50 y, FAD exceeded | 355.2 | 1.74 s | 1.45 s |
| 12 | 60.00 y, max years | the same (final Lr, Kr differ) | 355.2 | 0.24 s | 0.22 s |
| Analysis 2026-01-12 10:52 | 19.00 y, FAD exceeded | 18.00 y, FAD exceeded | 355.2 | 0.08 s | 0.07 s |
| Bench 2026-01-15 10:04 | 60.00 y, max years | 15.00 y, FAD exceeded | 355.2 | 0.23 s | 0.08 s |
| Test Session 2026-01-15 14:28 | 19.99 y, FAD exceeded | 18.00 y, FAD exceeded | 355.2 | 0.08 s | 0.09 s |
| J-002 | 0.00 y, geometry limit | **equal** | 444 | 0.02 s | 0.04 s |
| J-003 | 60.00 y, max years | the same (final Lr, Kr differ) | 355.2 | 0.20 s | 0.18 s |
| J-003 (a second session of that name) | 60.00 y, max years | the same (final Lr, Kr differ) | 355.2 | 0.22 s | 0.17 s |
| J-008 | 22.00 y, FAD exceeded | **equal** | 444 | 0.10 s | 0.09 s |
| Rename Session 2026-01-27 14:29 | 0.79 y, FAD exceeded, **made-up histogram** | not ready: no stress histogram | 444 | 0.02 s | |
| 123 | 60.00 y, max years | **equal** | 444 | 0.19 s | 0.19 s |
| 244 | 60.00 y, max years | **equal** | 444 | 0.20 s | 0.18 s |
| 161 | 60.00 y, max years | **equal** | 444 | 0.22 s | 0.19 s |
| No limit Session 2026-10-15 08:51 | 441.00 y, FAD exceeded | **equal** | 444 | 1.41 s | 1.14 s |

- **Equal:** all 13 headline values. That is:
  - remaining life, failure mode;
  - final a and 2c, stable a and 2c;
  - final Lr and Kr;
  - cycles, histogram loops, a/B, a/2c, Kmat.
- **Like for like:** v2's engine was given v1's reading of the stored value (design yield 444, so Pm0 355.2) and the bins v1's runner used, including the made-up ones. On all 19 sessions, all 13 headline values and all 2,752,280 history values were equal. The history is 10 series: years, a, 2c, Lr and Kr at the design load and at each histogram stress, ΔK, and the FAD curve.
- **The histogram:** v2's captured bins equal the ones v1's runner reads from the source, on all 17 that have one (95 to 99 bins with cycles).
- **Time:** on the 6 sessions with the same inputs in both, v1 took 2.14 s and v2's engine 1.83 s. Through the app, each v2 assessment also waits about 2 s for its worker process to start (measured in M7).

### Each chart, point by point

v2's series come from the screen's own code. Every check below held on all 19 sessions, except where a count is given.

| Chart | v1 draws | v2 draws | Checked |
|---|---|---|---|
| Crack growth: a and 2c | every point (2 to 183,886) | at most 800, evenly spread, both ends kept | every v2 point is one of v1's; v1's end-state marker is the answer's life and final a |
| FAD boundary | 20 points, from the history | the same 20 | equal |
| FAD path | design load and histogram stresses as one series sorted by Lr, sampled to 92-270 points above 500 | the two apart, at most 800 each (up to 1,599 points) | every point either draws lies on the engine's series; the final point is the answer's (v1 leaves it off for the 2 made-up histograms, whose final Lr is 0) |
| ΔK | every point, or every n-th above 500 (501-653) | the largest in each year, or shorter stretch for a short life (1-441) | every point either draws lies on the series. The largest ΔK of the life is in v2's chart on all 19. It is in v1's on 15: on 4, v1's every-n-th sampling skips it |
| Stress histogram | combined bars, plus VIV and wave motion apart | combined bars, cycles on a log scale | the same bars |

v1's VIV and wave-motion panel is not in v2: v2 keeps the combined bins a flaw is assessed against, not the source's two files.

### The 4 batches: run, time, export

Each batch was run whole in both apps. v1's time is its run loop. v2's runs from the press to the run finished, through its job runner.

| Batch | Flaws | v1 run | v2 run | v2 export |
|---|---:|---:|---:|---:|
| Fatigue Batch Analysis 2026-01-05 12:45 | 3 | 2.11 s | 4.05 s | 1.99 s |
| Test Batch 2026-01-15 14:25 | 4 | 0.54 s | 2.92 s | 2.49 s |
| Batch 2026-03-16 10:21 | 1 | 0.20 s | 2.43 s | 2.42 s |
| BP Batch 2026-10-13 10:17 | 2 | 0.42 s | 2.56 s | 2.20 s |

- **Time:** these batches are small. v2's run and export each spend about 2 s starting a worker process; v1 runs inside the app's own process. On the flaws themselves v2's engine is the quicker (above).
- **Workbooks compared:**
  - Output: every cell v1 writes, rows 1 to the last flaw, A to L;
  - Summary: every label and value but the export's date and time.
- **v2's deliberate differences were checked, not skipped:**
  - v1's L (failure mode) is compared with v2's M. v2's L is MATLAB's Nc/Ntot.
  - v1 rounds H, I and K (4, 4 and 2 places). v2's values were compared rounded the same way.

| Workbooks | Cells | Differ |
|---|---:|---|
| v2 given v1's reading of the old Pm0 | 360 | **3**: column E on the three cracks with p = 0 (J-002, qwewq, qweqw): v1 blank, v2 0 |
| v2 as imported | 360 | 12: the same 3, plus H to L of qwewq and qweqw (Pm0, as above) |

- **Summary:** equal, given the fix below.
- **v2 adds:** its M and N, and four sheets.
- **The p column:** MATLAB never leaves p blank. Across the 35 MATLAB-layout workbooks on this machine (client files, read in place, not kept), p is a number on all 4,177 rows of their input and output sheets, 0 included. So v2 writes the 0.

### A joint list imported by both

A made-up 7-row joint list in the MATLAB layout. It has:
- external, internal and embedded cracks;
- a plate crack with no p;
- a joint id used twice;
- an embedded crack with p = 0;
- zones A to E.

| | v1 | v2 |
|---|---|---|
| Rows made | 7 | 6, and RA-04 refused: "an embedded crack needs its embedment p, more than 0" |
| RA-04 (embedded, p = 0) | assessed at p = 0: 30.99 y | not made |
| The other 6 | | the same names, order, weld, crack, type and zone |
| Answers (H to L) | | all equal |
| Workbook | | 72 cells over the 6 rows: 5 differ, all column E (blank against 0, as above) |
| Run | 2.42 s | 4.72 s from the press |

### A `.flaw` round trip

Folders:
- **H:** the review's v2 folder: the 19 imported flaws plus the joint list's 6, each assessed several times.
- **B:** an empty folder.
- **C:** an empty folder.

| Step | Time | Checked | Differs |
|---|---|---|---:|
| H shares its 5 flaw batches and its 9 loose flaws, Full history | 1.9-2.3 s each; 4-18 KB | | |
| B opens and merges each | opened 1.7-2.1 s, merged 2.1-4.3 s each | all 25 flaws: record, inputs, preset, histogram record and bins, all 43 assessments, v1 results. Every assessment shows the package it came in. The flaw batches and their order, and the preset | **0** |
| C imports the same as copies, Current | | every flaw: inputs, preset, histogram and bins, newest assessment, v1 results; no id shared with H | **0** |
| B (the colleague) | | J-008's depth to 2.5 mm; 12's histogram to zone C; both assessed | |
| Meanwhile, at H | | J-008's depth to 2.2 mm | |
| H opens B's two flaw batches, Current | | 12: histogram zone A here, C in the package, 1 answer to add. J-008: depth 2.2 here, 2.5 in the package, 1 answer to add | as made |
| H merges, keeping its own inputs and taking the package's histograms | | only 12 and J-008 changed: J-008 kept 2.2; 12 took zone C and B's answer, with its origin | as chosen |
| H merges the same packages again | | every flaw | nothing changed |

Every step's time is mostly the ~2 s its job spends starting a worker; v1 can't share fatigue at all.

## Not compared

- **v1's year-by-year geometry animation and its calculation flowchart:** left out of v2 by M8's decision.
- **The native Save As dialog, and dropping a file in the desktop window:** they can't be driven from here. Everything after Save As was checked with a stand-in for the dialog (slices 9 and 10).
- **A `.flaw` from v1:** v1 never wrote one.

## Fixed in this slice

1. **The Results charts of a long answer failed to draw.**
   - **Cause:** the ΔK chart found its time span by spreading every history point into `Math.max`, which overflows the call stack beyond about 120,000 points. One of v1's sessions has 172,792 (Fatigue Single Analysis 2025-12-12 15:07).
   - **Fix:** it now finds the span in a loop. A test covers 200,000 points. The session's charts were checked in the app.
2. **Flaw batches imported from v1 lost their order.**
   - **Cause:** v1 lists a batch by sort order, then by when each session was made, and left every sort order empty. v2's import placed every flaw at 0, so a batch came out in id order.
   - **Fix:** it now takes v1's order. A test fails without the fix. All 4 batches came out in v1's order and their workbooks row for row.
   - **Folders imported before:** they keep the order they got. v2 hasn't shipped, so only scratch folders have one.
3. **The workbook's Summary wrote the water depth as text.** It is now a number, as v1 writes it, when the batch's flaws share one depth.
4. **The crack growth and ΔK charts' last year label was unrounded** ("17.279982748013627"). Both year axes now label to one decimal.

## Side by side

| | v1 fatigue | v2 fatigue |
|---|---|---|
| The engine | its MATLAB port | the same answers on the same inputs (above) |
| A stored "primary membrane" of 444 | now read as a design yield: run at Pm0 355.2, so 11 old sessions give answers v1 never showed | kept as stored: Pm0 444 (ADR 0004), the import noting it |
| No histogram source | a made-up histogram, silently: answers with final Kr of −52,461 or 1.8×10¹⁵ | not ready, saying why |
| Charts | every point drawn, except FAD path and ΔK sampled above 500: the largest ΔK can be skipped | at most 800 points a series; ΔK as each stretch's largest, which always keeps it |
| Batch defaults | applied to every session out of sight when a batch runs (folder, depth) | none hidden; set inputs or a preset on chosen flaws, previewing what changes |
| A batch run | on the screen's own process; skips sessions it holds up to date | a job: progress, cancel, one at a time; what it takes said before it starts |
| Export | written to a temporary file and downloaded; failure mode in L, values rounded | Save As first, by a job; MATLAB's columns A to L exactly, unrounded; failure mode and state after; v2's sheets |
| Joint lists | an embedded crack with p = 0 assessed at p = 0 | refused before anything is made, with why |
| Sharing | none | `.flaw`, merge or copies, by M7's rules |
