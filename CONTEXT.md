# Tower

Engineering assessment of riser and pipeline joints from ultrasonic wall-thickness scans: corrosion (remaining life under local metal loss) and fatigue (BS7910 crack growth).

## Language

### Scans and readings

**Scan**:
The grid of wall-thickness readings taken over one joint, imported from one measurement file.
_Avoid_: dataset, file, grid (when meaning the whole scan)

**Reading**:
One wall-thickness value in a scan, at one axial and one circumferential position.
_Avoid_: cell, value, point

**Nominal wall thickness**:
The design wall thickness of the pipe, before any corrosion.
_Avoid_: reference wall, nominal

**Min Real Value**:
A user-set thickness below which a reading is treated as a measurement error rather than real metal loss.
_Avoid_: minimum filter, min real

**Upper Reading Limit**:
A user-set multiple of the nominal wall thickness (default 1.2) above which a reading is treated as a measurement error.
_Avoid_: upper threshold, 1.2× rule, max filter

**Valid reading**:
A reading that is present, greater than zero, no greater than the Upper Reading Limit, and no lower than the Min Real Value. Only valid readings take part in an assessment.
_Avoid_: clean reading, filtered value

**Stress histogram**:
The stress ranges and cycle counts a flaw is assessed against in a fatigue assessment, chosen by source, water depth and zone and kept with the flaw: changing the source's files changes nothing until the histogram is refreshed.
_Avoid_: histogram file, load data

**Histogram source**:
A folder of VIV and wave-motion stress histograms for one riser, by water depth and zone, added once on a machine under a name. A flaw's histogram is chosen from one: its name and folder are recorded with the flaw, which keeps the bins, so a flaw assessed elsewhere needs no source. When a source now gives other bins than a flaw holds, v2 says so; the flaw changes only when the engineer takes them.
_Avoid_: histogram path, load folder

**Flaw**:
One crack at one weld of a joint (its depth, length, location and histogram zone), with the pipe, material and load inputs it is assessed with for fatigue. A joint can have several flaws.
_Avoid_: fatigue session, joint (that is the physical pipe), fatigue case

**Readings version**:
One saved state of a scan's readings. Saving an edit makes a new version and keeps the old one; an assessment is of one version.
_Avoid_: revision, snapshot

**Edit conflict**:
A reading changed in the editor and also, to a different value, in a save made elsewhere since the version the editor started from. Neither value is lost: nothing of that reading is saved until the engineer keeps theirs or takes the saved one.
_Avoid_: merge error, collision

**Thickness band**:
Which of seven ranges a reading falls in, as a share of nominal wall thickness: below 60%, 60-82, 82-88, 88-94, 94-99.5, 99.5-105, and 105-200%. One definition for the grid, exports and 3D.
_Avoid_: colour class, severity

### Assessments

**Assessment**:
One evaluation of one scan with one set of inputs by one engine version. Once made its answers never change; re-running makes a new assessment. Only a scan's newest five keep every window's result; an older one keeps its answers and each check's lowest window.
_Avoid_: analysis, calculation, result

**Headline answer**:
An assessment's worst remaining life for each check (collapse, burst, CF bottom, CF top, and the CF sensitivity study when it was asked for), with where along the scan it falls. It is what a report states and what v1 and v2 are compared on.
_Avoid_: summary, min RL

**Lowest remaining life**:
A scan's headline: the lowest of its checks' remaining lives. A CF check run with the CF sensitivity study counts by its sensitivity answer, which replaces its own, lower or higher (CF bottom 8 years, with the study 10 years: 10 years).
_Avoid_: min RL

**Remaining life level**:
How a remaining life is judged: red below 20 years, amber below 50, otherwise ok. One definition for every screen and report.
_Avoid_: severity, RL colour

**Remaining life along the scan**:
A check's remaining life window by window, in order along the scan: where its headline answer comes from. With the CF sensitivity study asked for, each window's critical remaining life is shown along the scan beside it.
_Avoid_: profile (that is a window's readings), series

**Window**:
An axial slice of a scan, a fixed number of readings long, assessed on its own; a scan's remaining life is the worst over its windows.
_Avoid_: section, segment

**Axial profile** / **Circumferential profile**:
A window's thinnest valid reading at each position along the scan / around the pipe. The two cross at the window's thinnest reading.
_Avoid_: row minimums, column minimums

**Window detail**:
The working behind one window's results — its profiles and year-by-year tables — rebuilt on request rather than kept with the assessment.
_Avoid_: window data, drill-down data

**Stale assessment**:
An assessment whose scan or inputs have changed since it was made.
_Avoid_: outdated, needs recalc

**Needs assessing**:
A scan whose answer is missing or not current: never assessed, its newest assessment stale or made by an older engine, or its last run failed on the readings and inputs it has now. A scan without inputs can't be assessed and is counted apart.
_Avoid_: pending (v1's word, which lost the old answer)

**Single run**:
Assessing one scan with its own inputs, from its assessment screen. It assesses the readings and inputs as they were shown when it was asked for, even if they change while it runs. A scan has at most one going at a time; it can be cancelled (nothing is kept), and it carries on if the screen is left. One cut short because the app stopped is carried on when asked for again.
_Avoid_: session calc, assessment run

**Batch**:
A named, ordered set of scans assessed together. Each scan in it keeps its own inputs, often set alike from a preset. A scan is in at most one batch; one in none is assessed on its own. Re-running a batch keeps its earlier assessments, so a re-run is never a new batch.
_Avoid_: batch session, project

**Design yield**:
The yield stress a flaw's static design stress comes from: Pm0 = 0.8 x the design yield, 555 MPa unless given (Pm0 444 MPa, as in the MATLAB original).
_Avoid_: primary membrane (v1's name for it), Pm0 (that is 0.8 x it)

**Flaw batch**:
A named, ordered set of flaws assessed together for fatigue, each with its own inputs. A flaw is in at most one flaw batch; one in none is assessed on its own. Never holds scans: corrosion and fatigue batches are separate things.
_Avoid_: fatigue batch session

**Compress**:
Resampling a scan's readings around the pipe to the standard count for its pipe type (main tube 64, choke/kill 45, booster 45), each new reading the thinnest of its group of neighbours. It changes the readings and so c and the answers; it is saved as a new readings version, the original kept. The pipe type is read from the number of readings round the pipe; a scan already at a standard count is never compressed again.
_Avoid_: drop columns, reduce grid

**Batch run**:
Assessing a batch's scans that need assessing, or those chosen, each with its own inputs. A batch run is a single run repeated per scan; it never assesses a scan differently. Each scan is assessed with the readings and inputs it had when the run was asked for. One batch run goes at a time; others wait their turn. Cancelling keeps the answers already made.
_Avoid_: bulk run, parallel run

**Preset**:
Named values for some of the inputs — typically one riser model's pipe and load figures — applied over a scan's inputs, and offered by riser model, pipe type and joint type. A scan's inputs keep which preset they were last filled from, and which of its values differ from it now: editing a preset never changes a scan.
_Avoid_: template, config

**Auto corrosion rate**:
The corrosion rate a scan's readings imply: the nominal wall thickness less the thinnest valid reading, over the years in service, never below the pipe type's floor rate. Worked out on request and used only when the engineer takes it.
_Avoid_: calculated rate, measured rate

**Joint list**:
An Excel sheet of flaws to assess, one row each: the joint, its weld, the crack (a, 2c, p, location) and the histogram zone, in the MATLAB original's layout. Imported as a flaw batch, every flaw taking its other inputs from one fatigue preset and its histogram from one source and water depth.
_Avoid_: joint file, input sheet

**Fatigue preset**:
Named values for some of a flaw's inputs — typically a riser's pipe, material and environment, and perhaps a water depth — applied over a flaw's inputs. Separate from corrosion presets, whose inputs differ. A flaw's inputs keep which fatigue preset they were last filled from, and which of its values differ from it now: editing a preset never changes a flaw.
_Avoid_: fatigue template

### Sharing

**Package**:
A file that carries scans (a `.corr`) or flaws (a `.flaw`) from one machine to another, with their readings, inputs, presets and assessments, and where and by whom it was shared. Its scans keep who they are, so a package sent back is recognised. It carries either each scan's current state or its full history.
_Avoid_: export (that is a workbook), archive, bundle

**Merge**:
Opening a package into scans this machine already has: only what's missing is added, nothing here is overwritten, and where both sides changed the engineer chooses. Opening the same package twice changes nothing.
_Avoid_: sync, overwrite, update

**Copy** (of a package):
Opening a package as new scans, unrelated to any already here, even if they came from them.
_Avoid_: duplicate, imported copy

**Origin**:
Where a received readings version or assessment came from: the package, when it was shared, the app and engine versions, and the sending machine and user.
_Avoid_: author, source (that is a scan's measurement file)

### Coming from v1

**v1 result**:
The headline results of an assessment made by v1, imported read-only with the inputs it was made with. Never treated as an assessment: it has no windows and can't be rebuilt.
_Avoid_: legacy assessment, old analysis

**Superseded v1 result**:
A v1 result that v1's own code, as it stood when v2 was extracted, no longer gives for the same readings and inputs: it was made by an earlier v1. Its difference from v2 is not a v2 change.
_Avoid_: stale (that is an assessment whose scan or inputs changed), wrong result
