# Tower 2

A Windows desktop app for engineering assessment of risers and pipelines:

- **Local metal loss (corrosion)**: remaining life from ultrasonic wall-thickness grids, per API 579 Part 5. The collapse, burst, CF bottom and CF top checks are run window by window along the scan, with an optional CF sensitivity study.
- **Fatigue crack growth**: weld flaws grown under a stress histogram to failure, per BS 7910, with the FAD and the failure mode.

Each analysis keeps its own scans or flaws, presets and batches; the two are never mixed. More analyses (general metal loss, pitting, crack-like flaws, HIC) are planned and shown greyed on Home.

Tower 2 is the rebuild of Tower 1 (v1, 1.0.7). For now the two are **separate apps installed side by side**: Tower 2 has its own install, data folder and update file, and Tower 1 keeps working as before. Tower 2 can bring in Tower 1's work (scans, batches, presets, flaws) from Home. It only reads Tower 1's folder and never changes it.

## How it is built

```
engine/     the calculations: corrosion (API 579 Part 5) and fatigue (BS 7910). Imports nothing from the app.
backend/    the application layer: typed domain models, services, SQLite + parquet store, the job runner
api/        FastAPI over the backend, and the desktop window (pywebview + WebView2)
frontend/   React 19 + TypeScript + Vite; talks to the API through generated types
build/      PyInstaller, Cython and Inno Setup builds of the installer
tests/      pytest for engine, backend and API; the engine regression check against v1
docs/       milestones, architecture decisions (docs/adr/), reviews, the package formats
app/        Tower 1's code, kept for reference and v1's own build; Tower 2 doesn't import it
```

The engine never imports the app, and the backend never imports a UI or FastAPI. `tests/test_boundaries.py` enforces both rules. `CONTEXT.md` is the glossary of the domain's terms, and `docs/adr/` explains the larger decisions. Two to read first are [ADR 0004](docs/adr/0004-v2-imports-v1-data-never-migrates-it.md) (v2 imports v1's data and never migrates it) and [ADR 0006](docs/adr/0006-client-scans-never-enter-the-repo.md) (client scans never enter the repo).

## Development

You need Python 3.10 or later (developed on 3.13) and Node 22.

```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\pip install pytest
cd frontend; npm install; cd ..
```

Run it. The API and the dev server go in two terminals, or use the desktop window:

```powershell
.venv\Scripts\python -m api --data-root data\try --port 8081   # the API; docs at http://127.0.0.1:8081/api/docs
cd frontend; npm run dev                                       # http://localhost:5173, hot reload, /api forwarded to :8081
.venv\Scripts\python -m api.desktop --dev --data-root data\try # Tower 2 in its own window over the dev server
```

Without `--data-root`, Tower 2 uses `TOWER2_DATA_ROOT`, and if that isn't set, `%LOCALAPPDATA%\Tower2`, the installed app's own folder. In development, point it at a scratch folder. It refuses a folder that holds Tower 1's data.

After changing a route or a model that a route returns, regenerate the frontend's API types and commit both files:

```powershell
.venv\Scripts\python -m api.contract
```

## Checks

```powershell
.venv\Scripts\python -m pytest -q        # backend, API and engine tests (about 10 minutes)
cd frontend; npm test                    # frontend unit tests
cd frontend; npx tsc --noEmit            # type check
cd frontend; npm run build               # type check and build frontend/dist
```

Engine numbers are load-bearing. A change under `engine/` must leave the regression check identical to its recorded baseline. The scans the check runs on are client data and live outside the repo:

```powershell
$env:TOWER_REGRESSION_DIR = "<folder holding the regression corpus>"
.venv\Scripts\python tests\regression\regress.py check     # 43 cases, a few minutes
```

A deliberate change to a result gets its own commit, a `CHANGELOG.json` entry, a fresh baseline and a bump of `ENGINE_VERSION` in `engine/__init__.py`.

## Building and releasing

The release build needs `requirements-build.txt` (PyInstaller, Cython) and Inno Setup 6:

```powershell
.venv\Scripts\pip install -r requirements-build.txt
.venv\Scripts\python build\tower2.py release   # frontend + Cython + PyInstaller + installer
```

The installer lands in `dist\installer\Setup_Tower2_<version>.exe`. Each build counts up `build` in `version2.json`. The calculation and file-format modules listed in `build/cython_modules.txt` are compiled so their source isn't shipped. `build\tower2.py dev` makes a quick build without compiling them.

To release:

1. Set the version in `version2.json`, build, and try the built app (`dist\Tower2\Tower2.exe --data-root <scratch folder>`).
2. Copy the installer to the Tower Updates folder on the shared drive.
3. Write the release's entry to `latest-tower2.json` in that folder (`backend/services/updates.py::entry`, with the installer's sha256). Tower 2 shows a banner when that file names a newer version. Leave Tower 1's `latest.json` alone while the two are separate apps.
4. Merge to `main`, tag `v<version>`, and push both.

`docs/milestones.md` records each milestone and release.
