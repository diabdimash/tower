# build/pyinstaller_build.py
"""
PyInstaller bundling.

Usage:
    python build/pyinstaller_build.py              # Build from source (dev)
    python build/pyinstaller_build.py --from-dist  # Build from dist_source (release)
"""

import sys
import os
import subprocess
import shutil
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
BUILD_DIR = PROJECT_ROOT / 'build'
DIST_SOURCE = BUILD_DIR / 'dist_source'
OUTPUT_DIR = PROJECT_ROOT / 'dist'

APP_NAME = 'Tower'
ENTRY_POINT = 'app/main.py'
ICON_FILE = 'assets/icon.ico'

def generate_spec(source_dir: Path) -> Path:
    """Generate PyInstaller .spec file for this project."""
    from build.version import Version
    v = Version.load()

    # Convert all paths to forward slashes for the .spec file
    # Windows backslashes like C:\Users cause SyntaxError in Python strings
    def fwd(p):
        return str(p).replace('\\', '/')

    source_dir_str = fwd(source_dir)
    hooks_dir_str = fwd(BUILD_DIR / 'hooks')

    icon_path = source_dir / ICON_FILE
    icon_line = f"icon='{fwd(icon_path)}'," if icon_path.exists() else "icon=None,"

    # Check what data files exist in source
    has_static_js = (source_dir / 'app' / 'public' / 'js').exists()
    has_static_css = (source_dir / 'app' / 'public' / 'css').exists()
    has_schema = (source_dir / 'app' / 'services' / 'database' / 'schema.sql').exists()
    has_assets = (source_dir / 'assets').exists()

    data_entries = []
    if has_static_js:
        data_entries.append("            ('app/public/js', 'app/public/js'),")
    if has_static_css:
        data_entries.append("            ('app/public/css', 'app/public/css'),")
    if has_schema:
        data_entries.append("            ('app/services/database/schema.sql', 'app/services/database'),")
    if has_assets:
        data_entries.append("            ('assets', 'assets'),")
    data_entries.append("            ('version.json', '.'),")
    has_changelog = (source_dir / 'CHANGELOG.json').exists()
    if has_changelog:
        data_entries.append("            ('CHANGELOG.json', '.'),")
    datas_str = '\n'.join(data_entries)

    spec_content = f'''# -*- mode: python ; coding: utf-8 -*-
# Auto-generated - do not edit manually
# Version: {v}

from PyInstaller.utils.hooks import collect_all, collect_data_files, collect_submodules

block_cipher = None

# Collect package data
nicegui_datas, nicegui_binaries, nicegui_hiddenimports = collect_all('nicegui')
pyarrow_datas, pyarrow_binaries, pyarrow_hiddenimports = collect_all('pyarrow')

pyvista_datas = []
pyvista_binaries = []
pyvista_hiddenimports = []
try:
    pyvista_datas, pyvista_binaries, pyvista_hiddenimports = collect_all('pyvista')
except Exception:
    pass

vtk_datas = []
vtk_binaries = []
vtk_hiddenimports = []
try:
    vtk_datas, vtk_binaries, vtk_hiddenimports = collect_all('vtkmodules')
except Exception:
    pass

webview_datas = []
try:
    webview_datas = collect_data_files('webview')
except Exception:
    pass

a = Analysis(
    ['{ENTRY_POINT}'],
    pathex=['{source_dir_str}'],
    binaries=(
        nicegui_binaries +
        pyvista_binaries +
        vtk_binaries +
        pyarrow_binaries
    ),
    datas=(
        nicegui_datas +
        pyvista_datas +
        vtk_datas +
        webview_datas +
        pyarrow_datas +
        [
{datas_str}
        ]
    ),
    hiddenimports=(
        nicegui_hiddenimports +
        pyvista_hiddenimports +
        vtk_hiddenimports +
        pyarrow_hiddenimports +
        [
            # NiceGUI / web
            'nicegui', 'nicegui.elements', 'nicegui.ui', 'nicegui.storage',
            'nicegui.native',
            'uvicorn', 'uvicorn.logging', 'uvicorn.loops', 'uvicorn.loops.auto',
            'uvicorn.protocols', 'uvicorn.protocols.http', 'uvicorn.protocols.http.auto',
            'uvicorn.protocols.websockets', 'uvicorn.protocols.websockets.auto',
            'uvicorn.lifespan', 'uvicorn.lifespan.on',
            'starlette', 'fastapi',
            'websockets', 'httptools',

            # App core
            'app', 'app.app_context', 'app.config', 'app.logging_conf',
            'app.styles', 'app.styles.theme', 'app.styles.ag_dynamic_css',
            'app.models', 'app.models.bands',

            # Engine packages (calculation modules inside may be Cython .pyd)
            'engine', 'engine.corrosion', 'engine.fatigue',

            # HTTP API over the application layer (ADR 0005)
            'api', 'api.app', 'api.deps', 'api.errors', 'api.static', 'api.readings', 'api.routes', 'api.routes.system', 'api.routes.scans',
            'api.background', 'api.routes.assessments', 'api.routes.exports', 'api.routes.presets',

            # Application layer (ADR 0007)
            'backend', 'backend.wiring', 'backend.domain', 'backend.domain.scan',
            'backend.store', 'backend.store.database', 'backend.store.migrations', 'backend.store.scans',
            'backend.store.assessments', 'backend.domain.assessment', 'backend.domain.results', 'backend.domain.remaining_life', 'backend.domain.window_view', 'backend.services', 'backend.services.assessments',
            # Workers import task modules by name, so the analyser can't see them
            'backend.domain.job', 'backend.store.jobs', 'backend.jobs', 'backend.jobs.runner',
            'backend.jobs.worker', 'backend.jobs.memory', 'backend.jobs.assess', 'backend.jobs.import_v1',
            'backend.domain.batch', 'backend.domain.preset', 'backend.domain.v1_import', 'backend.store.batches',
            'backend.store.presets', 'backend.store.v1_folder', 'backend.store.v1_imports',
            'backend.services.v1_import', 'backend.services.v1_comparison', 'backend.store.v1_comparisons',
            'backend.domain.v1_comparison', 'backend.jobs.compare_v1',
            'backend.domain.flaw', 'backend.domain.fatigue_assessment', 'backend.domain.flaw_batch',
            'backend.domain.fatigue_preset', 'backend.store.flaws', 'backend.store.fatigue_assessments',
            'backend.store.flaw_batches', 'backend.store.fatigue_presets', 'backend.store.histogram_source',
            'backend.services.fatigue', 'backend.services.scan_import', 'backend.store.measurement_files', 'backend.services.reading_view', 'backend.domain.reading_view', 'backend.services.v1_fatigue_comparison', 'backend.jobs.assess_fatigue',
            'backend.domain.readings_edit', 'backend.services.readings_edit', 'backend.services.readings_export',
            'backend.domain.scan_inputs', 'backend.services.scan_inputs',
            'backend.domain.single_run', 'backend.services.single_runs', 'backend.jobs.single_run', 'api.routes.single_runs',
            'backend.services.batches', 'api.routes.batches', 'backend.domain.batch_view', 'backend.store.reading_summaries',
            'backend.domain.batch_run', 'backend.services.batch_runs', 'backend.jobs.batch_run', 'backend.jobs.lane', 'api.routes.batch_runs',
            'backend.domain.bulk_inputs', 'backend.services.bulk_inputs', 'api.routes.scan_inputs', 'backend.services.presets',
            'backend.jobs.export_readings', 'xlsxwriter',

            # Corrosion - core services (may be Cython .pyd)
            'app.services', 'engine.corrosion.calc_engine',
            'engine.corrosion.corrosion_rate', 'engine.corrosion.hydrostatics', 'app.services.corrosion_rate_service',
            'app.services.core', 'app.services.core.analysis_service',
            'app.services.core.session_service', 'app.services.core.input_service',
            'app.services.core.analysis_registry',

            # Corrosion - pipeline analysis engine (may be Cython .pyd)
            'engine.corrosion.pipeline_analysis',
            'engine.corrosion.pipeline_analysis.constants',
            'engine.corrosion.pipeline_analysis.data_structures',
            'engine.corrosion.pipeline_analysis.global_analysis',
            'engine.corrosion.pipeline_analysis.grid_operations',
            'engine.corrosion.pipeline_analysis.local_analysis',
            'engine.corrosion.pipeline_analysis.main',
            'engine.corrosion.pipeline_analysis.mode_runners',
            'engine.corrosion.pipeline_analysis.parameter_builders',
            'engine.corrosion.pipeline_analysis.debug_utils',

            # Corrosion - analyses
            'app.analyses', 'app.analyses.corrosion_lml',

            # Shared business logic services (may be Cython .pyd)
            'app.services.batch_service', 'app.services.dataset_store',
            'app.services.window_storage', 'app.services.parallel_calc_executor',
            'app.services.grid_compression', 'app.services.export_service',
            'app.services.preset_service',
            'app.services.cleanliness_cache', 'app.services.sharing_service',

            # Database
            'app.services.database', 'app.services.database.core',
            'app.services.database.migrations', 'app.services.database.repositories',

            # Fatigue - core services (may be Cython .pyd)
            'app.services.fatigue',
            'app.services.fatigue.fatigue_service',
            'app.services.fatigue.fatigue_runner',
            'engine.fatigue.assessment',
            'engine.fatigue.crack_growth_calculator',
            'engine.fatigue.types',
            'engine.fatigue.constants',
            'engine.fatigue.fad_constants',
            'engine.fatigue.validators',
            'app.services.fatigue.preset_utils',
            'app.services.fatigue.histogram_loader',
            'app.services.fatigue.histogram_storage',
            'app.services.fatigue.joint_loader',

            # Fatigue - BS7910 engineering formulas (may be Cython .pyd)
            'engine.fatigue.bs7910',
            'engine.fatigue.bs7910.fad_curve',
            'engine.fatigue.bs7910.geometry_limits',
            'engine.fatigue.bs7910.misalignment',
            'engine.fatigue.bs7910.reference_stress',
            'engine.fatigue.bs7910.stress_intensity',
            'engine.fatigue.bs7910.weld_factors',

            # Shared utilities (may be Cython .pyd)
            'app.utils', 'engine.corrosion.cleanliness',
            'app.utils.grid_parser', 'app.utils.csv_read',

            # API routes (mounted dynamically)
            'app.api', 'app.api.routes_datasets', 'app.api.routes_grid',
            'app.api.routes_calc',
            'app.api.ws', 'app.api.schemas',

            # Corrosion screens (registered dynamically)
            'app.screens', 'app.screens.calc_screen', 'app.screens.grid_screen',
            'app.screens.batch_screen', 'app.screens.dashboard',
            'app.screens.corrosion',
            'app.screens.corrosion.session_manager',
            'app.screens.corrosion.session_manager.screen',

            # Fatigue screens
            'app.screens.fatigue',
            'app.screens.fatigue.single', 'app.screens.fatigue.single.screen',
            'app.screens.fatigue.batch', 'app.screens.fatigue.batch.screen',
            'app.screens.fatigue.session_manager',
            'app.screens.fatigue.session_manager.screen',

            # UI components
            'app.components', 'app.components.command_palette',
            'app.components.grids', 'app.components.grids.ut_grid',
            'app.components.grids.window_grid',
            'app.components.nav',

            # Build/update (runtime access to version)
            'build', 'build.version',
            'update', 'update.update_client',

            # Multiprocessing
            'multiprocessing', 'multiprocessing.pool',
            'concurrent.futures', 'concurrent.futures.process',

            # Data
            'pandas', 'numpy', 'openpyxl', 'xlrd',
            'pyarrow', 'pyarrow.parquet',
            'lxml', 'matplotlib', 'PIL',

            # System
            'sqlite3', 'psutil',
        ]
    ),
    hookspath=['{hooks_dir_str}'],
    excludes=[
        # Only exclude packages that are truly never needed at runtime
        'pytest',
        'sphinx',
        'IPython',
        'jupyter',
        'notebook',
    ],
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='{APP_NAME}',
    debug=False,
    strip=False,
    upx=True,
    console=False,
    {icon_line}
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    name='{APP_NAME}',
)
'''

    spec_path = source_dir / f'{APP_NAME}.spec'
    spec_path.write_text(spec_content, encoding='utf-8')
    return spec_path


def build(from_dist: bool = False, clean: bool = True) -> Path:
    """Run PyInstaller."""
    source_dir = DIST_SOURCE if from_dist else PROJECT_ROOT

    if from_dist and not DIST_SOURCE.exists():
        print("ERROR: dist_source not found. Run: python build/cython_build.py --prepare-dist")
        sys.exit(1)

    print(f"\n{'=' * 60}")
    print(f"  PYINSTALLER BUILD - source: {'dist_source' if from_dist else 'project root'}")
    print(f"{'=' * 60}\n")

    output = OUTPUT_DIR / APP_NAME
    if clean and output.exists():
        shutil.rmtree(output)

    spec_path = generate_spec(source_dir)
    print(f"OK: Generated: {spec_path.name}")

    cmd = [
        sys.executable, '-m', 'PyInstaller',
        str(spec_path),
        '--distpath', str(OUTPUT_DIR),
        '--workpath', str(BUILD_DIR / 'pyinstaller_temp'),
        '--clean', '--noconfirm',
    ]

    print("\nRunning PyInstaller...\n")
    result = subprocess.run(cmd, cwd=str(source_dir))

    if result.returncode != 0:
        print("\nERROR: PyInstaller failed!")
        sys.exit(1)

    if output.exists():
        total_mb = sum(f.stat().st_size for f in output.rglob('*') if f.is_file()) / (1024 * 1024)
        print(f"\nOK: Build complete: {output}")
        print(f"  Total size: {total_mb:.0f} MB")

    temp = BUILD_DIR / 'pyinstaller_temp'
    if temp.exists():
        shutil.rmtree(temp)

    return output


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--from-dist', action='store_true')
    args = parser.parse_args()
    build(from_dist=args.from_dist)