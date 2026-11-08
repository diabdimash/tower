# M5 parity review: the assessment screens against v1's calc screen

M5's last slice checks every number v2's assessment screens show against v1's calc screen, on scans from v1's data with the same inputs. **Verdict: every result number is the same.** Over 20.1 million numbers, from the headline answers to every cell of every window's year tables and sensitivity study, not one value differs. As printed, two texts differ, both in how a 0.0005 tie or a precision is rounded (below).

The review found three things v1 shows that v2 didn't, and all three are fixed in this slice:
- each CF window's sensitivity result as a line along the scan;
- the allowable collapse pressure in a collapse window's results;
- the nominal wall in mm to 3 dp.

It also confirmed v1 flaws that v2 doesn't carry over (side by side, below).

## How it was checked (7 Nov 2026)

- **v1:** the scratch copy of v1 1.0.7's code used for the M4 review. Its data folder is also scratch: a copy of v1's database, made with SQLite's backup from a read-only, immutable connection, plus only the chosen scans' readings. v1's own folder was only read.
- **Cases:** seven v1 sessions whose latest run was made by v1 0.4.0 or later on their current readings, chosen to cover each pipe type, preset family and size. One was run a second time with two checks off.

  | Case | Readings (rows × around) | Pipe type, preset | Sensitivity | Windows per check |
  |---|---|---|---|---|
  | A | 4,367 × 53 | Booster line, FT-H | no | 289 |
  | B | 316 × 53 | Booster line, FT-H (modified) | yes | 19 |
  | B2 | as B, burst and CF top off | | yes | 19 |
  | C | 3,662 × 60 | Choke/kill, MR-6 (modified) | yes | 242 |
  | D | 64 × 164 | Main tube, FT-H slick (modified) | yes | 2 |
  | E | 2,917 × 64 | Main tube, HMF buoyant (modified) | yes | 192 |
  | F | 810 × 60 | Choke/kill, FT-H (modified) | no | 52 |
  | G | 2,158 × 64 | Main tube, custom inputs | no | 142 |

- **v1's numbers:**
  - Each session was calculated by v1's own code exactly as its calc screen's Calculate does (`on_calculate_async`). That means the inputs the screen last sent, the grid through `apply_cleanliness_filter`, then `AnalysisService.run_analysis`.
  - What the screen renders from was kept: the results, and every window with its tables and sensitivity study.
  - On case B, v1's own screen was then opened and read: the overview table, the CF bottom card, both chart series (from the ECharts instance), window 19's panel, the cleanliness card and the derived inputs. Each matched the captured values.
- **v2's numbers:**
  - The same scans were imported by v2's v1 import, given the same inputs (converted as the import converts them; no notes), and assessed.
  - The results and **every window of every check** (3,790 windows) were rebuilt through the same service calls the API routes make (`results`, `window`).
  - On case B, the screens were opened and read in the browser: the check cards, the chart's tooltip, two windows' panels and the inputs' derived values.
- **Compared:** each number as a value (equal to 1e-9 relative, so only float noise passes) and as each screen prints it. v1 prints with Python's format, which rounds an exact tie to even; v2 uses `Intl.NumberFormat` / `toFixed`, which round it away from zero.

## Results

| What the screen shows | Numbers compared | Values differ | Printed differently |
|---|---:|---:|---:|
| Checks run, windowing (count, width, step) | 56 | 0 | 0 |
| Headline: each check's lowest remaining life and position | 60 | 0 | 0 |
| Each check's card: its window, window count, safety factor, MAWPr, RSF min, RSFa limit, MAWP, max stress | 127 | 0 | 0 |
| Remaining life along the scan (v1's per-check charts and overview chart) | 18,980 | 0 | 0 |
| CF sensitivity: headline, each window's study, the line along the scan | 5,634 | 0 | 0 |
| Sensitivity study rows (every iteration, every year) | 9,154,944 | 0 | 0 |
| Window detail: position, remaining life, every result value | 52,112 | 0 | 0 |
| Window readings (every cell of every window) | 6,744,370 | 0 | 0 |
| Window profiles, axial and circumferential | 345,966 | 0 | 0 |
| Window tables (every cell of every row) | 3,806,466 | 0 | 0 |
| Derived inputs (reference wall, bottom pressures) | 56 | 0 | 1 |
| Cleanliness (readings, valid, excluded by reason, min / mean / max) | 80 | 0 | 1 |
| **Total** | **20,128,851** | **0** | **2** |

The two printed differences:
- **Reference wall, case D:** 0.9375 in is exactly 23.8125 mm. v1 prints 23.812 (Python's `round` takes a tie to even) and v2 prints 23.813.
- **Valid readings, case F:** 41,867 of 48,600 is 86.146%. v1 prints 86.15% and v2 prints 86.1%, both correct at their precision.

Precisions also differ where both are right: v1's inputs panel shows bottom pressures unrounded (11700.08 psi), v2 to 1 dp like every psi it shows.

Run time on the same machine, each assessing the whole scan alone: v2 took 0.1-12.8 s against v1's 0.3-21.4 s and was quicker on every case (C: 12.8 s against 21.4 s; E: 6.0 s against 9.5 s). Rebuilding one window's detail on request took 0.03-0.25 s on average per case.

### Two things that look like differences and aren't

- **Excluded readings in the window map.** v1 blanks a reading it excluded. v2 keeps the reading with its reason (no reading, negative, above the upper limit, below the min real value), as the grid does. Compared with excluded readings as blanks, every cell matches.
- **c.** v1's engine doesn't use the c its screen works out: a single run takes `c_mm` from the inputs, else the `c_factor` the inputs panel holds. In five of the eight cases that is not this scan's spacing, for example 4.987 mm (π × ID / 64) where the scan's is 6.022 mm (/ 53). v2 uses the scan's, as decided in M3 slice 3a. In global windows c only reaches θ, where it cancels (positions are divided by c again). So it moves no number, and none moved.

## Fixed in this slice

- **Sensitivity along the scan.** v1 draws each CF window's sensitivity result as a dashed line on the check's chart. v2 didn't store it per window. Now:
  - each CF window row keeps its study's critical remaining life (migration 9);
  - the results give it along the scan;
  - each CF strip draws it as a dashed second line with a legend, coloured with the next categorical slot (validated for colour-blind separation and contrast in both themes, light ΔE 24.7, dark 26.8);
  - the crosshair lists it beside the check.

  Assessments made before this have no line, and their headline still shows the lowest. Where a window has no study, v1 drew the window's own remaining life as if it were one; v2 leaves a gap.
- **Allowable collapse** in a collapse window's results (v1: "Allowable Ext Pressure").
- **Nominal wall in mm** to 3 dp, as v1 shows it (was 2).
- **The headline sentence** said "cf bottom"; it now keeps "CF" in capitals.

## Side by side

| | v1 calc screen | v2 assessment screens |
|---|---|---|
| Headline per check | a table of lowest remaining life and position, plus a card on each check's tab | one card per check: remaining life, its level, position and "window n of N", the worst window's results |
| A check not run | its tab hidden; the table leaves it out | "Not run" on its card (v1's per-check cards would say 0) |
| CF card's loads | von Mises tension, bending, pressure from the inputs **as they are now**, not as assessed | not on the card (σ circumferential instead); the inputs it was made with are kept with it, and a stale one names what changed |
| Charts | all four checks on one plot (can't be told apart, by colour-blind readers least) plus one per tab; positions as category labels | one strip per check on a shared position axis and crosshair, levels shaded, lowest marked, zoom slider |
| Sensitivity along the scan | dashed line; a window without a study drawn at its own remaining life | dashed line in the CF strip; a gap where there is no study |
| Opening a window | clicking a chart point; errors only printed | a click anywhere in a strip (nearest window), a card, or a list lowest first; previous / next; kept in the address; "no longer kept / no longer reproduces" said plainly |
| Window results | remaining life, loss, corrosion rate, tr, and collapse's allowable / burst's λ | all of those (burst's λ is λ max, equal in every window) plus each check's own: safety factor, MAWPr, RSF, MAWP, stresses, utilisation, θ, groove depth |
| Window map | coloured by fixed mm bands (0-15, 15-21, …) whatever the wall, so a 12.7 mm wall is one colour; excluded readings blank | the grid's bands, relative to nominal, with counts; excluded readings with their reason; profiles share the map's axes; thinnest reading ringed; "Show in the grid" |
| Tables | raw keys as headers; every number to 3 dp (years "3.000") | named columns with units; whole numbers whole; a note where the engine keeps only some rows |
| Sensitivity study | iteration summary, then each iteration's years | the same |
| Derived inputs | c from whichever grid the app last held (or 64 readings), not the one assessed; pressures unrounded | c from the scan, as the engine uses it; nominal wall 3 dp; pressures 1 dp |
| Cleanliness | a card on the calc screen | on the grid (M4), the same counts |
| Earlier assessments | the last three, kept silently | every one, each with its lowest remaining life, stale or older-engine said |

## What this decides

- **M5 is done.** For single runs, v2's screens show the same answers as v1's, from the same engine, on the same inputs. v2 can replace v1 for single runs, as M5 set out; batches, fatigue and the 3D viewer follow.
- **Carried forward:** none from parity. The c v1 used differed from the scan's in five of eight cases but moved no global-window number. Local LML mode, where c would matter, stays out of the screens as in v1.
