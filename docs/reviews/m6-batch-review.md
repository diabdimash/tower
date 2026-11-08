# M6 batch review: v2's batch screens against v1's batch screen

M6's last slice runs v1's largest batch through both apps on the same machine. It then compares, scan by scan and cell by cell, what each shows: the batch table, the Excel workbook and compress. **Verdict: v2 gives the same answers as v1 for every scan, in about two thirds of the time, at half the memory, and with the screen usable throughout.** Of the 8,160 values v1's batch table shows, none differs. Of the 231,718 workbook cells both write, the only differences are the State column (on purpose) and one column v1 always leaves blank. Of 77.9 million compressed readings, none differs.

The review found four things wrong in v2, and all four are fixed in this slice:
- the v1 import lost each batch's order;
- the v1 import lost each scan's preset;
- the export was as slow as v1's;
- the compressed tag squeezed scan names.

It also confirmed v1's batch flaws that M6 set out not to carry over (side by side, below).

## How it was checked (8 Nov 2026)

- **Machine:** Intel Core i7-1355U (12 logical cores), 64 GB RAM, Windows 11, as for M4. One app at a time, each served on localhost and driven in an embedded browser pane at 1440 x 900.
- **v1:** the scratch copy of v1 1.0.7's code used since M4. It ran on a scratch data folder holding:
  - a copy of v1's database, made with SQLite's backup from a read-only, immutable connection and trimmed to four batches;
  - only those batches' readings.

  v1's batch workers log to `%LOCALAPPDATA%\Tower`, where the installed v1 keeps its data, so the review's v1 had that variable pointed at the scratch folder. v1's own folder was only read.
- **v2:** a fresh data folder, filled from the same scratch copy by v2's own v1 import (414 scans in 20 s), before v1 ran on it.
- **Batches:**

  | Batch | Scans | Readings round the pipe | Rows |
  |---|---:|---|---|
  | HMH-BRAZIL Batch 2026-09-09 15:12 (v1's largest) | 340 | 256 × 60, 84 × 53 | 1,894-4,507 each; 87.0 million readings |
  | New Regates Batch 2026-02-19 10:42 (the second batch) | 5 | 60 and 53 | |
  | BP Batch 2026-10-13 08:48 (main tubes, for compress) | 3 | 164 | |
  | Test 3 Batch 2025-11-06 15:03 (boosters, for compress) | 66 | 55 | |

  The big batch has the CF sensitivity study on for every scan.
- **Run:** every scan assessed from its own inputs:
  - v1 by selecting all 340 and pressing Run Selected (v1's only way to re-run complete scans);
  - v2 by pressing Assess.

  A sampler read the server and its worker processes' memory and CPU four times a second. While each ran, the 5-scan batch was started from a second tab, and each was later cancelled part way.
- **Compared:**
  - v1's table, rebuilt by v1's own code paths: `get_batch_session`, `get_all_item_inputs`, and the cleanliness cache its quality view reads.
  - v2's overview and quality, as the API routes give them.
  - Each value is compared as a number (1e-9 relative) and as each screen prints it.
  - v1's workbook was written by its own `ExportService.export_batch_to_excel` (its button writes to Downloads; the same call was given a scratch path), and v2's by its `export_batch` job. The two were compared sheet by sheet: rows by file name (the n-th of a repeated name with the n-th), columns by header, each cell as a value and by its number format.
  - Compress was run on all four of those batches (409 scans): v1 as its Compress button does (`compress_dataset`, one scan at a time), and v2 as its dialog does (the preview, then the `compress` job). The two results were compared reading by reading, with their row and column labels.

## Results

### The run

| | v1 | v2 |
|---|---|---|
| **340 scans assessed** | **36 min 33 s** | **23 min 42 s** |
| Workers | 8 (fixed) | 11 (cores, capped by free memory) |
| Peak working set, server and workers | 7.8 GB | 3.6 GB |
| Peak private memory | 11.1 GB | 8.7 GB |
| CPU busy on average | 65% | 83% |
| Failures | 0 | 0 |
| The screen during the run | a modal "Processing Files" dialog over the screen: a bar, "72 / 340" and the last file done; the rows behind it keep their old status | a strip above the table with how many are done, which scans are being assessed and at what window, and about how long is left. Each row says "Assessing n%" and takes its answer as its scan finishes. The table can be sorted, filtered and opened throughout |
| A second batch started meanwhile | logs "Already processing a batch". The screen says nothing, and its 5 scans are left "pending" | "Waiting to assess 5 scans: HMH-BRAZIL Batch 2026-09-09 15:12's run goes first". It started 0.04 s after the first finished and took 33 s |
| Cancel | waits for the 7 scans running, then leaves the 332 not started as "pending" — though each still holds the answer from the full run minutes before (Run Selected had marked them all pending) | stops the scans not started, and running ones at their next window; the strip says "Cancelled: 11 of 340 assessed; the rest were not. Those assessed keep their answers. Assess again to do the rest." The others keep their answers and their state |

The two took the scans in different orders: v1 in its screen's order, and v2 in the order its import had given the batch (wrong, and fixed below). So only the totals compare. v2 was behind at 100 scans (7 min 55 s against 7 min 4 s) and ahead from 150 on.

### The batch table, 340 scans

| What the table shows | Values compared | Values differ | Printed differently |
|---|---:|---:|---:|
| State (v1 "complete", v2 "Up to date") | 340 | 0 | — |
| Each check's lowest remaining life (collapse, burst, CF bottom, CF top) | 1,360 | 0 | 0 |
| CF sensitivity, bottom and top | 680 | 0 | 0 |
| Min RL (v1's, sensitivity included) and v2's Lowest (checks only) | 680 | 0 | 0 |
| Inputs view (ID, OD, wall, corrosion rate, years, min real, s, start column) | 2,720 | 0 | 1,020 |
| Quality view (readings, no reading, negative, above limit, below min, valid, valid %) | 2,380 | 0 | 0 |
| **Total** | **8,160** | **0** | **1,020** |

The printed differences are precision, not value:
- **ID and OD:** v1 shows 2 dp ("4.00"), v2 3 dp ("4.000"), like the wall.
- **Min real value:** v1 shows 3 dp ("10.800"). v2 showed 1 dp ("10.8"), which hid the second place of 11 of the 1,721 min real values in v1's data (22.86, 10.43, 12.001, …). It now shows every place a value has, up to 3 (fixed in this slice).
- **Valid %:** v1 stores it rounded to 2 dp. v2 keeps the exact share and prints it to 1 dp; rounded to 2 dp, all 340 equal v1's.

### The Excel workbook, 340 scans

| Sheet | Cells compared | Differ | Number formats differ |
|---|---:|---:|---:|
| Summary (its labels, then the results table) | 4,764 | 340: State | 0 |
| Detailed Results | 6,800 | 340: State | 0 |
| Input Parameters | 9,180 | 340: Riser Model | 0 |
| Data Cleanliness | 4,081 | 0 | 0 |
| Window Summary | 3,061 | 0 | 0 |
| Window Mean (mm): 298 positions, each with its window number, place and 340 scans | 101,916 | 0 | 0 |
| Window Min (mm) | 101,916 | 0 | 0 |
| **Total** | **231,718** | **680** | **0** |

The differences, all by design:
- **State:** v2's replaces v1's Status. It is coloured, and an answer that is not up to date is grey, as decided in slice 7.
- **Riser Model:** v1 reads it from an inputs key, `riser_model`, that v1 never writes, so the column is blank on every row of every v1 workbook. v2 fills it from the scan's preset ("FT-H").
- **What v2 adds:** Detailed Results gains Why, Assessed, Readings Version and Engine. The Summary's labels replace v1's Completed / Errors / Pending with the counts by state and by level, the lowest, when the workbook was written and the engine. The sheets, their order, every other column and every number format are v1's.

Writing it: v1 52.7 s, with its screen blocked. v2 now takes 27.7 s, as a job, with the screen usable throughout; it took 54 s before this slice's fix (below).

### Compress, 409 scans

| Pipe type, readings round the pipe | Scans | Compressed readings | Differ | v1 (one at a time) | v2 (job) |
|---|---:|---:|---:|---:|---:|
| Choke/kill, 60 → 45 | 256 | 67,165,020 together | 0 | 521 s together | 208 s together |
| Booster, 53 → 45 | 84 | | 0 | | |
| Main tube, 164 → 64 | 3 | 416,896 | 0 | 4.7 s | 5.6 s |
| Booster, 55 → 45 (the last 2 not read, as in v1) | 66 | 10,293,165 | 0 | 86.6 s | 42.0 s |
| **Total** | **409** | **77,875,081** | **0** | **612 s** | **255 s** |

Row and column labels are the same on all 409. Before anything is written, v2's dialog says two things about these scans that v1 never shows:
- **21 booster scans** in HMH-BRAZIL (named "-BR", inputs "Booster Line") have 60 readings round the pipe, a choke/kill line's count. So both apps compress them 60 → 45 as choke/kill. v2's dialog notes "its inputs say Booster Line" on each.
- **All 66 of Test 3's 55-wide boosters** have inputs that say Main Tube.

Both are for the engineer to look at; neither is a difference between the apps.

Answers on the compressed readings were compared on 20 scans:
- the 11 v2 finished before it was cancelled;
- the 3 main tubes;
- 6 of the 55-wide boosters.

119 of 120 remaining lives are equal, and so are all 20 valid-reading counts. The one difference is burst on HMH_BRA_BVS_030_BR.CSV: v1 13 years, v2 12.0. v1's own code gives 12 when its readings are cleaned as its calc screen and v2 clean them. Its batch run removes only readings below the min real value, and keeps this scan's 3,616 readings above the Upper Reading Limit. That is M2 fix 1 (batch cleaning), already counted in M3's comparison. It changed no answer on the uncompressed readings of this batch.

## Fixed in this slice

- **The v1 import lost each batch's order.** v1's batch screen lists a batch's scans by when each was added, then as inserted (`ORDER BY created_at`). The import took `display_order`, which v1 never sets: every item of each of v1's 45 batches has the same one. Ties then fell to the scan id, an arbitrary order. The import now uses v1's order, and on all four batches it is v1's screen order exactly.
- **The v1 import lost each scan's preset.** v1 records the preset a scan's inputs were filled from in the inputs (`config_display`, "FT-H - Choke/Kill Line [Modified]"). The import dropped it as bookkeeping, so the Preset column was blank, the workbook said "Custom", and the Presets screen showed no v1 scans filled from v1's presets. In v1's data, 1,889 batch items and 121 sessions name a preset v1 still has, by name and by model, pipe and joint type alike, and 4 name one it no longer has. The import now links the scan to that preset. Whether the inputs differ from it is v2's own comparison. On this batch, it gives v1's "Configuration" for all 340 scans, including the 340 "[Modified]". A preset v1 no longer has, or one v2 leaves out as invalid, is named in the scan's import notes.
- **Valid readings a whole grid at a time.** The export spent 94% of its time in `apply_cleanliness_filter`, v1's reading-by-reading loop, 0.6 s for a 476,000-reading scan. The same function runs in every assessment and the quality view. A plainly numeric grid now goes through numpy; the means are still summed in the loop's order, so a 3 dp mean can't move. `tests/test_cleanliness_vectorised.py` holds the two equal on every statistic and every filtered reading:
  - on grids built to sit on each limit (NaN, 0 and −0.0, negatives, exactly on the upper limit and the min real value, ±infinity, ints and bools);
  - under every combination of limits;
  - on the largest real scan of each of v1's seven widths.

  The regression check (43 cases) is identical. Window statistics for 20 of these scans went from 13.5 s to 2.4 s, and the export from 54 s to 27.7 s.
- **The compressed tag squeezed scan names** to "HMH-BRA-LG…" at 1440 px. The name column now keeps room for the tag when the table shows one.

## Side by side

| | v1 batch screen | v2 batch screens |
|---|---|---|
| Running a batch | Run All Pending; Run Selected marks every selected scan pending first, losing its "complete" | Assess says what it takes and why ("340 never assessed", "340 stale"); Assess selected takes exactly those |
| During the run | a modal dialog; the table doesn't update | a strip and per-row progress; answers arrive as scans finish; the table is usable |
| A second batch | refused in the log only; its scans left pending | queued, said so, run next |
| Cancel | waits for running scans; the rest left "pending" whatever answer they hold | running scans stop at their next window; answers and states kept and said |
| A scan's answer | one status (pending / complete / error) | up to date, stale and why, older engine, failed and why, not assessed, no inputs |
| Batch order | when each scan was added; never changeable | the same order when imported; drag, send to top or bottom, sort and keep |
| Configuration | the preset name as text in the inputs | the preset itself, and what differs from it now |
| Export | blocks the screen ~53 s, writes to Downloads | Save As first, a job (~28 s), the screen usable; State and why per scan |
| Compress | one scan at a time; by width only, so 64 wide (210 v1 main tubes) would go to 45 | a job across workers; the plan first, by pipe type and width, with what's worth knowing; 64 wide, over 164 and already compressed refused; a new readings version, the earlier one kept |
| Riser Model in the workbook | always blank | the preset's |

## What this decides

- **M6 is done.** For corrosion, single runs (M5) and batches give v1's answers from the same engine, in less time and memory, with the screen usable throughout. v2 can replace v1 for corrosion, as M6 set out. Fatigue screens and the 3D viewer follow.
- **Carried forward:**
  - **v2 needs a short data folder path on Windows.** A scan's file sits 124 characters below the data folder, and Windows opens at most 259 without long paths, so in a folder over 134 characters every write failed ("path not found"). The default (`%LOCALAPPDATA%\Tower2`) is well short of it; the review hit it only with a deeply nested scratch folder. Guarded since: such a folder is refused before anything is written, with the reason and the limit, unless a file that deep can be written there (`backend/store/data_folder.py`).
  - **Batch cleaning.** v1's batch runs keep readings above the Upper Reading Limit, and v2 doesn't (M2 fix 1). It moved one answer in this review, by one year, on compressed readings. As before, v2 is the one that agrees with v1's own calc screen.
