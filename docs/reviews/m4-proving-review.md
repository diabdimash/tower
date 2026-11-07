# M4 proving review: the React grid against the NiceGUI grid

ADR 0005 made the grid editor the proving case for moving the screens to React: if it was not clearly better than v1's NiceGUI grid, the decision would be revisited before more screens were built. This is that review. **Verdict: clearly better on every measure and every reliability point; ADR 0005 stands.** The gaps are features scheduled for later screens (3D viewer, calculations, command palette), not shortcomings of the approach.

## How it was measured (7 Nov 2026)

- **Machine:** Intel Core i7-1355U (12 logical cores), 64 GB RAM, Windows 11. Both apps on the same machine, served on localhost, one at a time in the same browser engine (Chromium in an embedded browser pane, 800 x 550 viewport); v2 also in its own desktop window (pywebview / WebView2, 1440 x 900).
- **v1:** a scratch copy of v1's code (NiceGUI 2.22.1) on a fresh scratch data folder; v1's own data and code were only read.
- **Scans:** taken read-only from v1's data and imported into each app the normal way (each app's own measurement-file import), with the same reading limits:
  - **Largest grid:** RUN_DAQ_0040_BOX, 2256 x 299 = **674,544 readings** (a DAQ export, mostly empty cells; the largest grid in v1's data).
  - **Largest dense scan:** HMH_BRA_LGS_085_MW, 2842 x 164 = **466,088 readings**, 99.9% filled.
- **Open:** the screen loaded in a full-size same-origin frame, timed from the request until 10 reading cells show values (and, for v2, until they are coloured: v2 colours from a second request, v1 on first draw). Three runs each; v2's first open after the app starts is reported separately.
- **Scroll:** 3 s of continuous scrolling at 100 px a frame, frame times recorded; then a jump to 75% down, timed until readings show there.
- **Edit to saved:** a reading typed and Enter pressed; time from Enter until the save's response arrives, from the browser's resource timings. Two to three edits each.

## Results

| | v1 (NiceGUI) | v2 (React) |
|---|---|---|
| **Open, 674k grid** (to readings shown) | 0.57-0.64 s, every open | 0.12-0.17 s; coloured by 0.20 s |
| **Open, 466k scan** (to readings shown) | 0.59-0.63 s, every open | 0.11-0.13 s; coloured by 0.19 s |
| First open after the app starts | (every open is a page load) | 0.40-0.50 s (AG Grid's first start); same in the desktop window |
| **Scroll** frame time, median / p95 / worst (466k) | 17 / 19 / 60 ms | 17 / 18 / 24 ms |
| Scroll, 674k grid | 17 / 19 / 44 ms | 17 / 17 / 20 ms |
| Frames with no readings while scrolling | 6 of 175 (rows fetched in blocks) | 0 of 180 (all readings in memory) |
| **Jump to 75% down**, until readings show | 263 ms | 48 ms |
| **Edit to saved** (Enter to the save confirmed) | 0.40-0.50 s (200 ms pause + 130-230 ms save) | 0.40 s (300 ms pause + ~90 ms save) |
| What a save keeps | overwrites the readings | a new version; earlier ones kept (ADR 0008) |
| Whole scan transferred | in blocks as you scroll | 3.8-5.4 MB once, 40 ms on localhost; revalidated by ETag after |

v2's server-side save (~90 ms) is faster than v1's (130-230 ms) even though it writes a whole new version. The pause before saving is a choice: v2's was 600 ms when first built and is now 300 ms, because typing a value and pressing Enter takes well over a second, so the longer pause grouped nothing extra.

Fixed in v2 along the way:

- Saves racing each other in the same app (four at once, in a test that ran clean the first time) could give up after losing three times: 8 runs in 30. The edits were never lost (the screen keeps them and retries), but now saves to one scan queue within the app, and the version check still catches a save from another process and merges again on top of it. 0 failures in 40 runs, plus a test for the other-process case.
- The colours and summary were fetched twice on every open; now once.
- The grid's code now loads while the scan list is idle, so the first click doesn't wait for it.

## Side by side

| | v1 | v2 |
|---|---|---|
| Thickness bands | colours only; bands hard-coded in the screen, separate from the export's and 3D's | the engine's one definition; legend with each band's range in mm and count |
| Valid readings | RAW / FILTERED / ANALYSIS views | All readings / Valid only, plus previewing other limits without saving them |
| Cleanliness | % chip, colour thresholds hard-coded in the screen | % with the reason each excluded reading is excluded; warning from the engine's own threshold |
| Column width | zoom slider 50-250%, fit to headers, auto-fit | S / M / L widths, Fit (no font zoom) |
| Editing | type a value | type a value, Delete to clear, paste a block from Excel |
| Undo / redo | none | Ctrl+Z / Ctrl+Y, in whole edits |
| Save status | "Saved" chip, shown **even when the save failed** (`patch_client.js` sends `ut:saved` after a network error) | Saved / unsaved / saving / not saved with retries; a refused save says why and keeps the edits |
| Edits saved elsewhere at the same time | the edit is **dropped**: a rejected save reloads the grid from the server | merged reading by reading; a real conflict keeps both values until the engineer chooses |
| Earlier readings | gone after the first edit, so earlier results can't be explained | every saved version kept; window detail rebuilt from the version an assessment used |
| Stale results | "needs recalc" in the session list | "Assessment stale" on the scan and in the list, with the reason |
| Excel export | original or analysis; blocks the screen while written; doesn't import back into Tower as the same scan | all or valid, with previewed limits; written by a job in the background; reads back into Tower as the same readings |
| 3D viewer | yes | after M4 (planned) |
| Calculations from the grid | Calculations button | not yet: the assessment screens come next |
| Command palette | Ctrl+K: home, calculations, fit, export | not yet |
| Import | one file, on the grid screen | many files at once, drag and drop, on the scan list |
| Desktop window | pywebview | pywebview (same packaging); export downloads through a Save As dialog, checked in the window |

## What this decides

- **ADR 0005 is confirmed.** The React grid opens 3-5x faster, never shows empty rows while scrolling, saves faster, and fixes two ways v1 loses edits without saying so. Nothing measured is worse.
- **Carried forward** to the screens that follow: the 3D viewer (after M4, as planned), opening an assessment from the grid, a command palette, and a font-size zoom if engineers miss v1's slider.
- **Watch:** the first open after the app starts takes ~0.45 s, mostly AG Grid starting in a fresh page; later opens take ~0.15 s. Not worth more work now.
