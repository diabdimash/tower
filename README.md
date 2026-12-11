# Tower 2

A Windows desktop app for engineering assessment of risers and pipelines from inspection data:

- **Local metal loss (corrosion)**: remaining life of a pipe wall from ultrasonic wall-thickness grids, per **API 579 Part 5**.
- **Fatigue crack growth**: remaining life of weld flaws grown under a stress histogram to failure, per **BS 7910**.

Tower 2 is the rebuild of Tower 1 (v1, last release 1.0.7). The calculations were extracted from v1 into their own engine and checked against v1's results. Around them, the app was rebuilt as a typed Python backend with a React interface in a desktop window.

**Current version: 2.0.1** (engine 2.0.1). See `version2.json` and `CHANGELOG.json`.

> **Tower 1 and Tower 2 are separate apps for now.** They install side by side, each with its own install folder, data folder and update file. Tower 1 keeps working exactly as before. Tower 2 can bring in Tower 1's work, but it only reads Tower 1's folder and never changes it. Tower 2 replaces Tower 1 only once it is fully proven.

## Contents

- [What it does](#what-it-does)
- [Using Tower 2, screen by screen](#using-tower-2-screen-by-screen)
- [The rules behind the answers](#the-rules-behind-the-answers)
- [How Tower 2 differs from Tower 1](#how-tower-2-differs-from-tower-1)
- [Installing and using it](#installing-and-using-it)
- [How it is built](#how-it-is-built)
- [Repository layout](#repository-layout)
- [Development](#development)
- [Tests and checks](#tests-and-checks)
- [Making changes safely](#making-changes-safely)
- [Building and releasing](#building-and-releasing)
- [Troubleshooting](#troubleshooting)
- [Further reading](#further-reading)

---

## What it does

Home lists the analyses, grouped by kind of damage. Each analysis has its own lists, presets and batches, and the two are never mixed: a corrosion batch never holds flaws, and a flaw batch never holds scans. More analyses are planned and shown greyed on Home: general metal loss (API 579 Part 4), pitting (Part 6), crack-like flaws (Part 9) and hydrogen blisters and HIC (Part 7).

### Local metal loss (corrosion, API 579 Part 5)

1. **Import scans.** A scan is the grid of wall-thickness readings over one joint, from one measurement file: `.csv`, `.xlsx` or `.xls`, including the wide DAQ export layout.
2. **Set the inputs.** These are pipe geometry, material, loads, corrosion rate, years in service, and the reading limits (Min Real Value and Upper Reading Limit).
   - A **preset** fills a scan's inputs from one riser model's figures. Presets are offered by riser model, pipe type and joint type.
   - Each scan remembers which preset filled it and which of its values now differ from that preset.
   - The **auto corrosion rate** suggests a rate from the readings themselves. It's only used if you take it.
3. **Check and edit the readings.**
   - The grid editor colours each reading by thickness band and zooms with Ctrl and the mouse wheel.
   - Saving an edit makes a new readings version and keeps the old one.
   - If the same reading was changed elsewhere in the meantime, you choose which value to keep. Nothing is lost silently.
   - **Compress** resamples the readings around the pipe to the standard count for its pipe type (main tube 64, choke/kill 45, booster 45). It also saves a new version.
   - A **3D view** shows the scanned wall.
4. **Assess.** The scan is cut into axial **windows**, and each window is assessed for **collapse, burst, CF bottom and CF top**. The CF sensitivity study is optional. A scan's remaining life is the worst over its windows. The results screen shows the following:
   - each check's remaining life along the scan;
   - the governing check and window;
   - each window's axial and circumferential profiles and year-by-year tables, rebuilt on request.
5. **Batches.**
   - A batch is a named, ordered set of scans assessed together, each scan with its own inputs. You can set an input for many scans at once in the side panel, or through an Excel input sheet.
   - A batch run assesses only the scans that need it: those never assessed, changed since, assessed by an older engine, or failed. A run can be cancelled.
   - Batch runs queue one at a time and use several processes in parallel.
6. **Report.**
   - The batch **Excel report** keeps Tower 1's sheets and layout: Summary, Detailed Results, Input Parameters, Data Cleanliness, Window Summary, and per-scan window thickness. Clients' reports look as they always have.
   - A scan can also export its own results, and its readings coloured by band.

### Fatigue crack growth (BS 7910)

1. **Flaws.** A flaw is one crack at one weld of a joint: its depth a, length 2c, ligament p for an embedded crack, location and histogram zone. Each flaw has its own pipe, material, environment and load inputs.
   - Inputs that another input rules out are hidden. For example, p only shows for an embedded crack, and CP only in seawater.
   - **Fatigue presets** fill a flaw's inputs from a riser's figures, like corrosion presets.
2. **Stress histograms.**
   - A **histogram source** is a folder of VIV and wave-motion stress histograms for one riser, by water depth and zone. You add it once per machine, in Settings.
   - A flaw's histogram is chosen from a source and kept with the flaw. A flaw assessed on another machine therefore needs no source, and changing the source's files changes nothing until you refresh the histogram.
3. **Assess.** The crack is grown cycle by cycle under the histogram until failure, using the Paris law, the BS 7910 stress intensity and reference stress solutions, and the FAD.
   - The result gives the remaining life, the failure mode, the final crack size and the failure point on the FAD.
   - It shows the crack drawn growing year by year, and Tower 1's answer beside it where there is one.
4. **Flaw batches.** These work like corrosion batches. A **joint list**, an Excel sheet with one row per flaw in the MATLAB original's layout, can be imported as a whole flaw batch. Flaw batches export to Excel too.

### Shared by both analyses

- **Packages.** A `.corr` carries scans and a `.flaw` carries flaws between machines, with their readings, inputs, presets, assessments and origin. Double-clicking a package opens it in Tower 2.
  - A package's scans keep who they are, so a package sent back is recognised and **merged**: only what's missing is added, nothing is overwritten, and where both sides changed you choose.
  - Opening the same package twice changes nothing. You can also open a package as an unrelated **copy**.
  - Tower 1's `.corr` files open too.
- **Bringing in Tower 1's work.** When Tower 1's data folder is found, Home offers to bring in its scans, batches, presets, flaws, flaw batches and fatigue presets.
  - Tower 1's results come across as read-only **v1 results**, shown beside Tower 2's own answer.
  - Running the import again picks up only what was added in Tower 1 since.
- **Lists and navigation.** Scans, Batches, Flaws and Flaw batches share one layout: search (which also finds items inside batches), sorting by Recent, Made or Name, and a preview on click.
  - Batches can be pinned to the sidebar.
  - **Go to** (Ctrl K) jumps anywhere.
  - Night mode follows Windows until you choose one.
- **Updates.** At start, Tower 2 checks its update file on the shared drive and shows a banner when a newer version is there. The drive being unreachable, for example off the company network, is not an error.

---

## Using Tower 2, screen by screen

### Around every screen

| Where | What you can do |
|---|---|
| **Sidebar** | Home; **Corrosion**: Scans, Batches; **Fatigue**: Flaws, Flaw batches. Pinned batches are listed under their analysis. **Import…** opens a `.corr` or `.flaw` package. **Settings**. The moon/sun switches night mode. The sidebar can be folded. |
| **Go to** (Ctrl K) | Jump to any scan, flaw, batch or screen by typing part of its name. |
| **Update banner** | Appears when a newer Tower 2 is on the shared drive. **Update** shows its installer; **Later** hides it. |

### Home

Each analysis is a card, grouped by kind of damage.

- A card's drawing comes from your latest work there. Its buttons go straight to the usual next step: **Import scans**, **New batch** or **Import…** for corrosion; the flaw and joint list imports for fatigue.
- **Open** goes to the analysis' lists.
- Planned analyses are greyed out.
- When Tower 1's data is found on the machine, a strip offers to **bring in v1's work**. **Review…** shows what would come across before anything is copied; **Not now** hides the offer.

### The lists: Scans, Batches, Flaws, Flaw batches

All four share one layout:

- **Search** finds items by name, and also finds scans or flaws inside batches, saying which batch they're in.
- **Recent / Made / Name** sorts the list.
- **Clicking a row** opens a preview on the right. Its open button, or a double click, opens the item.
- **Scans** lists the scans that are in no batch. A scan's preview shows its thickness map, its checks and the governing window, with **Readings**, **3D**, **Excel report** and **Open**.
- **Batches** lists every batch with its scans, lowest remaining life, a red/amber/ok bar and its state. Click the arrow to open a batch in place and see its scans in the batch's order. **Import…** brings in scan files; **New batch** makes an empty batch.
- **Flaws** and **Flaw batches** work the same way. **New flaw**, **Import a joint list** (an Excel sheet of flaws, as a new flaw batch) and **New flaw batch** are on their headers.

### A batch (corrosion)

The header shows the batch's name, with rename and a pin. Its buttons:

- **Assess N** assesses the scans that need it.
- **Add scans**, **Excel report** and **Export…** (a package or other formats).
- **⋯** for less common actions, such as **Delete the batch…**.

Below the header, a bar shows how many scans are up to date, need assessing or failed, plus the lowest remaining life and where it is.

The table has three views:

- **Inputs:** each scan's inputs in columns, showing where scans differ. **v1 columns** picks which input columns show.
  - **Fill** fills the selected scans, or all of them, from a preset. It also offers **Min real values from a sheet…** (one value per scan from an Excel sheet) and **Auto corrosion rate for each scan…**.
- **Answers:** each check's remaining life, coloured by level.
- **Readings quality:** valid readings and cleanliness per scan.

**Select rows** (click, Shift-click, or the header box) and the selection bar offers:

- **Inputs…** opens the side panel. Change an input for every selected scan at once, filter to the inputs that differ or have changed, fill from a preset, then **Apply**. **Save as preset…** there keeps the values as a new preset.
- **Auto corrosion rate…**, **Assess**, and move to the top or bottom.
- **Move to another batch…**, **Export…** and **Take out of the batch**.
- **Advanced:** **Compress readings…**.

Drag rows to reorder them, or use **Make this the batch's own order**. Double-click a row to open that scan.

### A scan: readings

The grid editor shows every reading coloured by thickness band.

- **Zoom** with the buttons, or Ctrl and the mouse wheel.
- **View** switches between all readings, valid readings only, or the whole scan as the thinnest reading of each block.
- **Reading limits** set the Min Real Value and Upper Reading Limit. You see at once which readings become invalid.
- **Edit a reading** by typing over it. Saving makes a new **readings version**. **Saved versions of the readings** lists them all.
  - If the same reading was saved elsewhere meanwhile, you choose **Yours** or **Saved elsewhere**.
- **Select the thinnest valid reading** jumps to it.
- **Export to Excel** writes the readings coloured by band. **Compress readings…** resamples them around the pipe.
- **3D** shows the scanned wall in three dimensions, coloured by band.
  - Drag to turn it, scroll to zoom, and right-drag to pan. Click a cell to read it.
  - The loss can be drawn larger so it shows, on the outside or on the bore. **Frame the section again** resets the view.

### A scan: assessment

- **Inputs** (left):
  - Fill from a preset by riser model, pipe type and joint type. Values that now differ from the preset are marked.
  - Set the pipe, loads, corrosion rate and years in service.
  - **Auto corrosion rate** works out a rate from the scan; it's only used if you take it.
  - Choose the **checks to run**, and whether to run the **CF sensitivity study**.
- **Assess** runs it. You can leave the screen while it runs, or cancel it.
- **Results:**
  - **Lowest remaining life** and the governing check.
  - **Remaining life along the pipe**, each check window by window.
  - The **lowest windows**.
  - Click a window for its readings, axial and circumferential profiles and year-by-year tables, with **The window before / after**.
- **The scan's assessments** lists earlier runs, with **What changed** between them. An assessment made with older readings, inputs or engine is marked **Stale**. The newest five show everything. An older one shows its answers, inputs and each check's lowest window, but not the chart along the pipe or its other windows; assess again to see those.

### A flaw

- **Inputs:** the crack (weld type, location, a, 2c, p), the pipe, the weld's material, environment and loads.
  - Fill from a **fatigue preset**. Inputs that another input rules out are hidden.
- **Stress histogram:** choose the source, water depth and zone (**Choose the stress histogram**). **Add a histogram source** if none is set up on this machine.
- **Results:**
  - remaining life, failure mode and the crack at failure;
  - the crack drawn growing through the wall year by year;
  - crack growth, the crack's aspect, the failure assessment diagram (FAD) and the histogram;
  - Tower 1's answer beside it, where there is one.
- Step through a flaw batch's flaws with **The previous / next flaw**.

### A flaw batch

It's like a corrosion batch: **Assess**, **Add flaws** (from the flaw list), **New flaw**, **Import a joint list**, **Excel report**, **Export…**, and the **Answers** and **Inputs** views.

- Selecting flaws offers **Inputs…** (the side panel, with **Fill from a fatigue preset**), **Assess**, **Export** and **Take out**.
- A flaw whose source now gives different histogram bins is flagged, so you can refresh it.

### Opening and sharing packages

- **Export…** on a batch, flaw batch or scan writes a package. Choose the **history**: each item as it stands now, or its full history.
- **Import…** (sidebar), or a double-click on a `.corr` or `.flaw`, opens a package. The dialog says what is **in the package** and what is **here**.
  - Items this machine already has are merged: only what's missing is added.
  - Where both sides changed, you choose. If there is **nothing to decide**, it just opens.

### Settings

- **Data folder:** where this window's data is, what it holds, and the engine and data format versions. **Copy the folder's path** copies it.
- **Presets:** corrosion presets grouped by riser model. Each shows the values it sets. Make a new one as a copy of another (**Copy the values of**), or **Save as a new preset**. Presets brought in from Tower 1 are marked.
- **Fatigue presets:** grouped by environment, with water depth and the values each sets. New ones are copied from an existing one.
- **Histogram sources:** the stress histogram folders added on this machine, each checked against its folder, with what it holds.

---

## The rules behind the answers

These definitions are the same on every screen and in every report. `CONTEXT.md` is the full glossary.

| Term | Rule |
|---|---|
| **Valid reading** | Present, above zero, no lower than the Min Real Value and no higher than the Upper Reading Limit (default 1.2 x nominal wall). Only valid readings are assessed. |
| **Thickness band** | Seven ranges of a reading as a share of nominal wall: below 60%, 60-82, 82-88, 88-94, 94-99.5, 99.5-105 and 105-200%. |
| **Remaining life level** | Red below 20 years, amber below 50, otherwise ok. |
| **Lowest remaining life** | The lowest of a scan's checks. A CF check run with the sensitivity study counts by its **sensitivity answer, which replaces its own life, lower or higher**. For example, CF bottom 8 years with the study at 10 years counts as 10 years. Tower 1 took the lower of the two. |
| **Assessment** | One evaluation of one scan, with one set of inputs, by one engine version. It never changes once made; assessing again makes a new one. |
| **Stale / older engine** | An assessment whose scan or inputs have changed since, or that was made by an earlier engine version. It is flagged, and the batch counts it as needing assessment. |
| **Design yield** (fatigue) | Pm0 = 0.8 x design yield; 555 MPa unless given, so Pm0 is 444 MPa, as in the MATLAB original. |

Changes to results between versions are listed in `CHANGELOG.json`.

---

## How Tower 2 differs from Tower 1

### How closely the answers match

Tower 2's engine is Tower 1's calculation code, extracted and then changed only on purpose. Every change is listed in `CHANGELOG.json`. To check it, every result Tower 1 had shown, on all of Tower 1's data, was recalculated by Tower 2 with that result's own inputs:

- **1,719 results; 1,718 compared.** One scan's readings had been edited after its result was made.
- **1,651 were identical.**
- **67 differed, on 98 checks, and every difference was explained by re-running Tower 1's own code:**
  - 83 checks in 58 results were **superseded v1 results**. They were made in September 2025 by an earlier Tower 1 (before 0.4.0), whose code gave a different answer.
  - 15 checks in 9 results came from the batch cleaning fix below, 1-4 years either way.

That comparison came before 2.0.1's sensitivity rule, which changes only which life counts as a scan's lowest. No stored answer changes.

### Calculation differences

| What | Tower 1 | Tower 2 |
|---|---|---|
| **Lowest remaining life with the CF sensitivity study** | The lower of the CF check's own life and its sensitivity answer | The sensitivity answer replaces the check's own life, lower or higher. CF bottom 8 years with the study at 10 counts as 10. |
| **Cleaning readings in a batch run** | Only readings below the Min Real Value were removed | The same rule as a single run: negative readings and readings above the upper limit are removed too |
| **Upper limit for readings** | Fixed at 1.2 x nominal wall | A new input, the **Upper Reading Limit**, default 1.2. Scans without it keep 1.2, so existing answers stay as they were. |
| **Circumferential spacing c** | Single runs assumed 64 readings around the pipe whatever the scan's width; batch runs used the scan's own count | Always π x inner diameter / the scan's own number of readings around. On a 45-reading scan, c is 7.98 mm, not 5.611 mm. |
| **Auto corrosion rate** | Worked out separately for single runs and batches, with its own 0.1-100 mm filter | One calculation from valid readings only, the same cleaning as an assessment. The rate came out the same on all of Tower 1's scans. |
| **CF sensitivity headline** | Worked out after the engine ran | Comes from the engine with every assessment that asks for the study |
| **Collapse window output** | Reported an "allowable collapse pressure" that was MAWPr x safety factor, not a pressure the assessment uses | Reports the window's weakest point and its allowable pressure instead. Burst windows also report where their lowest RSF is. No remaining life changes. |
| **Fatigue: missing stress histogram** | Silently used a built-in example histogram, giving about 0.5 years for typical joints | The run fails with a clear message |
| **Fatigue: histogram files** | Went on with only one of the VIV and wave-motion files | Needs both. Every zone in Tower 1's data has both, so no result changes. |
| **Fatigue: stored histogram** | Reused whatever was stored | Reused only if it was taken for the flaw's current source, water depth and zone; otherwise read again |
| **Fatigue: old Pm0 default** | Now reads the old 444 as a design yield, which would run at 355 MPa | Sessions with the old default are brought in at Pm0 = 444 MPa, as their results were made |

### Working differences

| What | Tower 1 | Tower 2 |
|---|---|---|
| **Editing readings** | A save overwrote the readings | Every save is a new readings version, and the old ones are kept. An assessment records which version it used. A reading changed elsewhere in the meantime is never overwritten silently. |
| **Assessments** | Kept the last few per session; editing anything made a scan "pending" and lost its answer | Every assessment's answers are kept and never change; the newest five per scan also keep every window's result. A scan whose readings, inputs or engine have changed since is flagged **stale** or **older engine**, and still shows its last answer. |
| **Window detail** | Stored with the result | Rebuilt on request, exactly as the full run computes it, so it's always the engine's own working |
| **Batch runs** | Run All skipped failed scans; the table didn't update during a run; a second run could report "0 files processed" | **Assess** takes every scan that needs it (never assessed, stale, older engine, failed) and says which before starting. The table updates as it runs, and runs queue one at a time and can be cancelled. |
| **Bulk input edits** | Reset every selected scan's checks (all on, sensitivity off) | Change only the fields you type. Fields that differ between scans show as mixed and are left alone. |
| **Excel report** | Left out any scan that wasn't "complete"; written on the screen's thread straight into Downloads | The same sheets and layout. Every scan is listed, and each row says when its answer is stale, from an older engine, failed or missing. It's written in the background. |
| **Packages** | Every import made a new "(imported)" copy, so a batch sent back came home as a second batch | A package's scans keep who they are, so opening one merges: only what's missing is added, and where both sides changed you choose. A copy is still available. |
| **Data** | `%LOCALAPPDATA%\Tower`, one database | `%LOCALAPPDATA%\Tower2`, separate. Tower 1's work is brought in, never migrated; its results are kept read-only as **v1 results**. |
| **Updates** | `latest.json` on the shared drive | `latest-tower2.json` beside it, while the two are separate apps |

### What stays the same

- The assessment method, windows and checks: API 579 Part 5 for corrosion, and BS 7910 with the Paris law and the FAD for fatigue.
- The thickness bands, and the presets and inputs as Tower 1 had them. Tower 1's presets come across unchanged.
- The batch Excel report's sheets and layout, so clients' reports look as they did.
- Tower 1's `.corr` files open in Tower 2.

---

## Installing and using it

### Install

Run `Setup_Tower2_<version>.exe` from the Tower Updates folder on the shared drive.

- It installs for all users in `C:\Program Files\Tower 2` and needs administrator rights.
- It installs beside Tower 1, which it doesn't touch.
- Installing a newer version over an older one keeps the data. If Tower 2 is running, the installer closes it first.
- The first time you open a `.corr` on a machine that has Tower 1, Windows asks which app to use. Choose **Tower 2** and **Always** to open packages in Tower 2. Uninstalling Tower 2 hands `.corr` back to Tower 1.
- A `.flaw` is Tower 2's alone and opens without asking.

### Where things are kept

Tower 2's data folder is `%LOCALAPPDATA%\Tower2`. Tower 1's is `%LOCALAPPDATA%\Tower`. The two are never shared.

```
%LOCALAPPDATA%\Tower2\
  tower2.db        SQLite: scans, inputs, presets, batches, flaws, assessments (WAL mode)
  scans\           each scan's readings versions, as parquet
  histograms\      stress histogram bins kept with flaws (.npz)
  exports\         Excel reports and other exports, written by background jobs
  logs\            one log file a day: app_YYYYMMDD.log
  window\          the window's browser profile, and instance.json for the running app
```

- **What is kept, and for how long:**
  - Every assessment is kept until its scan or flaw is deleted.
  - A corrosion assessment's window results are most of its size, about 0.5 MB. Only a scan's newest five assessments keep them all. An older one keeps its answers, inputs, engine and readings version, and each check's lowest window (a few KB), so a scan's assessments stay at about 2.5 MB however often it is assessed. Its answers don't change.
  - A fatigue assessment takes about 2 KB and is kept whole.
  - The database file doesn't shrink when rows are freed; the space is reused for new assessments.
  - Every saved readings version is kept the same way, stored once by content.
  - Exports in `exports\` are deleted after a day.
- **Only one Tower 2 runs per data folder.** Starting it again just brings the open window forward. A package double-clicked while Tower 2 is open opens in that window.
- **The data folder's path can't be too long.** On Windows, a path over 134 characters is refused unless Windows long paths are on.

### Uninstall

Use Windows' **Installed apps**. Uninstalling leaves the data folder in place.

---

## How it is built

```
            +------------------------------------------------+
            |  Desktop window (pywebview, Edge WebView2)     |
            |  React 19 + TypeScript interface (frontend/)   |
            +---------------------------+--------------------+
                                        | HTTP on 127.0.0.1, token-guarded
            +---------------------------v--------------------+
            |  api/        FastAPI routes, errors, the window|
            +---------------------------+--------------------+
                                        |
            +---------------------------v--------------------+
            |  backend/    domain models, services, store,   |
            |              background jobs, wiring           |
            +---------------------------+--------------------+
                                        |
            +---------------------------v--------------------+
            |  engine/     the calculations: corrosion and   |
            |              fatigue; no I/O, no app imports   |
            +------------------------------------------------+
```

- **`engine/` holds the calculations and nothing else.**
  - `engine/corrosion/assessment.py::assess(grid, inputs)` is the one entry point for a corrosion assessment: cleaning, then the circumferential spacing, then the window analysis.
  - `engine/fatigue/` holds the crack growth and the BS 7910 formulas, one concern per file under `bs7910/`. Each file cites the MATLAB source it was ported from.
  - The engine never imports the app (ADR 0002). Every assessment stores `ENGINE_VERSION`, so assessments made by an older engine are flagged.
- **`backend/` is a thin, typed layer around the engine** (ADR 0007).
  - `domain/` holds immutable Pydantic models named after the glossary, with no I/O.
  - `services/` has one module per use case.
  - `store/` is plain SQL over SQLite plus parquet files, with numbered migrations in `store/migrations.py`.
  - `jobs/` is the background job runner.
  - `wiring.py` is the only place the parts are put together.
  - The backend never imports FastAPI or a UI.
- **Assessments are immutable snapshots** (ADR 0003). A run stores its inputs, its headline answers and its windows' results. Window detail, meaning profiles and year-by-year tables, is recomputed on request, exactly as the full run computes it.
- **Long work runs as jobs in separate processes:** batch runs, imports, packages, exports and compression.
  - The number of workers is set by cores and free memory.
  - Batch runs queue one at a time, and each can be cancelled.
  - Workers get only plain data and open their own database connection.
- **The API listens only on 127.0.0.1.** The installed app also requires a token that only its own window holds, so other programs on the machine can't call it. Its port is fixed per data folder (47000-47999), so the window keeps its own storage between starts.
- **The frontend talks to the API through generated types.** `api.contract` writes `frontend/src/api/openapi.json` and `schema.d.ts`, so a renamed field is a type error rather than a runtime surprise. The UI shows the answers the backend sends and never re-derives them (ADR 0005). For example, the governing check comes from the backend.
- **Tower 1's data is imported, never migrated** (ADR 0004). Tower 2 refuses to open a folder holding Tower 1's database.

---

## Repository layout

```
engine/                 calculations (Cython-compiled in releases)
  corrosion/            API 579 Part 5: cleanliness, bands, windows, collapse/burst/CF, corrosion rate
  fatigue/              BS 7910 crack growth; bs7910/ formulas; types.py
backend/
  domain/               immutable models: scans, inputs, assessments, results, batches, flaws, packages
  services/             one per use case: imports, assessments, batches, presets, exports, packages, updates
  store/                SQLite + parquet, migrations, measurement file readers, the data folder
  jobs/                 job runner, worker processes, run tracking, per-job tasks
  wiring.py             builds the Backend from a data folder
api/
  app.py, routes/       FastAPI app and routes
  desktop.py            the desktop window: start, one instance per folder, hand-over of packages
  guard.py              host and token checks
  contract.py           writes the OpenAPI schema and TypeScript types for the frontend
frontend/src/
  screens/              one folder per screen: home, scanList, scan, assessment, batches, flaws,
                        flawBatches, presets, fatiguePresets, packages, share, v1import, settings
  components/           shared pieces: lists, panels, split bars, dialogs, ui/ primitives
  lib/                  shared logic: API calls, errors, formats, check names, pins, theme
  api/                  generated client types
tests/                  pytest; regression/ holds the engine regression check against v1
build/                  tower2.py (Tower 2's build), cython_modules.txt, installer script
docs/
  milestones.md         every milestone and release, what was done and how it was checked
  adr/                  architecture decisions 0001-0009
  reviews/              review and proving write-ups
  package-format.md     the .corr and .flaw formats
CONTEXT.md              the domain glossary
CHANGELOG.json          engine changes that alter results
version2.json           Tower 2's version and build number
app/, update/           Tower 1's code, kept for reference and v1's own build; Tower 2 doesn't import it
```

---

## Development

### Requirements

- Windows 10 or 11 with Microsoft Edge WebView2, which Windows already has.
- Python 3.10 or later. It's developed on 3.13.
- Node 22.
- For release builds only: Inno Setup 6 and a C compiler for Cython (Visual Studio Build Tools).

### Setup

```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\pip install pytest
cd frontend; npm install; cd ..
```

### Running

Always use a scratch data folder in development, never the installed app's.

```powershell
# 1. The API; interactive docs at http://127.0.0.1:8081/api/docs
.venv\Scripts\python -m api --data-root data\try --port 8081

# 2. The interface with hot reload at http://localhost:5173 (/api is forwarded to :8081)
cd frontend; npm run dev

# Or Tower 2 in its own window, showing the dev server
.venv\Scripts\python -m api.desktop --dev --data-root data\try
```

Without `--dev`, `api.desktop` serves the built interface from `frontend/dist`, so run `npm run build` first. `data/` is ignored by git.

### Settings by environment variable

| Variable | Default | Use |
|---|---|---|
| `TOWER2_DATA_ROOT` | `%LOCALAPPDATA%\Tower2` | Tower 2's data folder. `--data-root` overrides it. |
| `TOWER2_V1_ROOT` | `%LOCALAPPDATA%\Tower` | Tower 1's data folder to offer an import from. Use it to try an import from a copy. |
| `TOWER2_UPDATE_FILE` | `latest-tower2.json` on the shared drive | Another update file, to try a release before it is shared. |
| `TOWER_REGRESSION_DIR` | none | The regression corpus folder (see below). |

---

## Tests and checks

```powershell
.venv\Scripts\python -m pytest -q        # engine, backend and API (about 10 minutes; also runs the frontend's unit tests)
.venv\Scripts\python -m pytest tests\test_backend_batches.py -q   # one file
cd frontend; npm test                    # frontend unit tests (Node's test runner)
cd frontend; npx tsc --noEmit            # type check
cd frontend; npm run build               # type check and production build
```

- `tests/test_boundaries.py` keeps the layers apart: the engine imports nothing from the app, and the backend imports no UI or FastAPI.
- `tests/test_data_folder_depth.py` keeps every file Tower 2 writes within Windows' path limit.

### The engine regression check

Engine numbers are load-bearing. Every change under `engine/` must leave the regression check **identical** to its recorded baseline:

```powershell
$env:TOWER_REGRESSION_DIR = "<folder holding the regression corpus>"
.venv\Scripts\python tests\regression\regress.py check          # quick tier: 30 corrosion + 13 fatigue cases, a few minutes
.venv\Scripts\python tests\regression\regress.py check --full   # all ~1,400 cases, hours: only around deliberate calculation changes
```

The corpus is client scans, so it lives outside the repo and never enters it (ADR 0006).

---

## Making changes safely

- **Calculation changes.** If a change under `engine/` is meant to change a result, it gets:
  - its own commit;
  - a `CHANGELOG.json` entry that says what changes and by how much;
  - the regression diff it causes, and then a fresh baseline;
  - a bump of `ENGINE_VERSION` in `engine/__init__.py`.

  Otherwise the regression check must stay identical.
- **Database changes are migrations.** Add a numbered migration to `backend/store/migrations.py`. Existing installs are upgraded at start. A data folder from a newer Tower 2 is refused rather than damaged.
- **API changes.** After changing a route, or a model a route returns, run `.venv\Scripts\python -m api.contract` and commit both generated files.
- **New calculation or file-format modules.** Add them to `build/cython_modules.txt` so releases compile them. Interface, wiring and migrations stay as plain Python.
- **Words.** Use the glossary's terms in code, screens and docs (`CONTEXT.md`). Each term lists the words to avoid.
- **Logs** are ASCII only, because frozen builds have crashed on other characters.

---

## Building and releasing

```powershell
.venv\Scripts\pip install -r requirements-build.txt    # PyInstaller, Cython
.venv\Scripts\python build\tower2.py release           # interface + Cython + PyInstaller + installer
```

| Command | What it does |
|---|---|
| `build\tower2.py release` | Builds the interface, compiles the modules in `cython_modules.txt` (checking that each compiled module imports), bundles with PyInstaller into `dist\Tower2`, and builds `dist\installer\Setup_Tower2_<version>.exe` |
| `build\tower2.py dev` | A quick build from the sources, without compiling anything |
| `build\tower2.py installer` | The installer alone, from `dist\Tower2` as it is |
| `build\tower2.py cython --keep` | Compiles and leaves the `.pyd` files beside the sources, so the tests can run against them |

Each build counts up `build` in `version2.json`.

### Releasing a version

1. Set `version` in `version2.json` and build the release.
2. Try the built app on a scratch folder: `dist\Tower2\Tower2.exe --data-root <scratch folder>`.
3. Copy the installer to the **Tower Updates** folder on the shared drive.
4. Write the release's entry to `latest-tower2.json` in that folder: version, installer path, release notes, size and the installer's sha256 (see `backend/services/updates.py::entry`). Running Tower 2s compare it with their own version and show a banner. The sha256 is checked before the installer is offered.
5. Leave Tower 1's `latest.json` alone while the two are separate apps. Moving Tower 2 onto it, when Tower 2 replaces Tower 1, is a one-line change (`SHARED_FILE` in `backend/services/updates.py`).
6. Merge to `main`, tag `v<version>`, and push both. Record the release in `docs/milestones.md`.

---

## Troubleshooting

| Symptom | What to check |
|---|---|
| Tower 2 won't start | Read the newest `app_YYYYMMDD.log` in `%LOCALAPPDATA%\Tower2\logs`. A data folder that is refused (Tower 1's, too deep, or from a newer Tower 2) is explained there and in the message shown. |
| Starting it again does nothing | It's already running on that data folder. The open window is brought forward instead. |
| A `.corr` opens in Tower 1 | Windows' choice. Right-click it, then **Open with → Tower 2 → Always**. |
| No update banner | The shared drive isn't reachable, or `latest-tower2.json` doesn't name a newer version. |
| A scan says "needs assessing" | Its readings or inputs changed since its last assessment, its assessment is from an older engine, or its last run failed. Assessing again fixes it. |
| An answer differs from Tower 1's | See [How Tower 2 differs from Tower 1](#how-tower-2-differs-from-tower-1) and `CHANGELOG.json`. The lowest remaining life's sensitivity rule, batch cleaning and the circumferential spacing are deliberate changes. A "superseded v1 result" was made by an earlier Tower 1 version, whose code gave a different answer; that difference isn't Tower 2's. |

---

## Further reading

- `CONTEXT.md`: the glossary, the meaning of every domain term.
- `docs/adr/`: why the bigger decisions were made.
  - 0001: extract the engine and rebuild around it.
  - 0002: the engine boundary.
  - 0003: store results, recompute detail.
  - 0004: import Tower 1's data, never migrate it.
  - 0005: a React and TypeScript interface over the Python backend.
  - 0006: client scans never enter the repo.
  - 0007: a functional core and a typed application layer.
  - 0008: edits keep every saved readings version.
  - 0009: packages keep scan identity, and a merge only adds.
- `docs/package-format.md`: what's inside a `.corr` and a `.flaw`.
- `docs/milestones.md`: the history of the rebuild, milestone by milestone, with how each was checked.
- `docs/reviews/`: the proving, release and code reviews.
- `CHANGELOG.json`: engine changes that alter results.
