
# #main.py
# from nicegui import ui, app, native
# from app.logging_conf import setup_logging
# from app.config import DATA_ROOT, APP_TITLE
# from app.app_context import build_context
# from app.screens import SCREENS
# from app.screens import grid_screen as _  # ensure screen registers
# from app.api import routes_datasets, routes_grid, routes_calc, ws, routes_batch
# from app.styles.theme import install_theme
# from app.screens.dashboard import dashboard_screen
# from app.services.parallel_calc_executor import ParallelCalcExecutor
# from app.screens import register_screens
# from pathlib import Path
# import sys
# import multiprocessing
# import logging
# from datetime import datetime
# import psutil, os, asyncio

# def main():
#     install_theme()

#     from app.screens import grid_screen   # noqa: F401
#     from app.screens import calc_screen   # noqa: F401
#     from app.screens import batch_screen
#     # static files
#     # app.add_static_files('/static/js', 'app/public/js')
#     # app.add_static_files('/static/css', 'app/public/css')

#     if getattr(sys, 'frozen', False):
#         # Running as exe - files are in temporary extraction folder
#         base_path = Path(sys._MEIPASS)
#         js_path = base_path / 'app' / 'public' / 'js'
#         css_path = base_path / 'app' / 'public' / 'css'
#     else:
#         # Running as script
#         js_path = 'app/public/js'
#         css_path = 'app/public/css'
    
#     app.add_static_files('/static/js', str(js_path))
#     app.add_static_files('/static/css', str(css_path))

#     setup_logging()
#     CTX = build_context(DATA_ROOT)

#     async def memory_monitor():
#         process = psutil.Process(os.getpid())
#         while True:
#             mem = process.memory_info()
#             rss_mb = mem.rss / 1024 / 1024
#             print(f"MEMORY: {rss_mb:.1f} MB RSS")
#             await asyncio.sleep(30)

#     app.on_startup(lambda: asyncio.create_task(memory_monitor()))

#     # mount APIs
#     routes_datasets.mount(app, CTX)
#     routes_grid.mount(app, CTX)
#     routes_calc.mount(app, CTX)
#     ws.mount(app, CTX)

#     # mount screens
#     # for path, fn in SCREENS.items():
#     #     ui.page(path)(lambda fn=fn: fn(CTX))

#     register_screens(app, CTX)

#     ui.run(title=APP_TITLE)
#     # ui.run(title=APP_TITLE, reload= False, native=True, port=native.find_open_port())
#     # nicegui-pack --onefile --windowed --name "Tower" --add-data "app/public;app/public" --add-data "app/services/database/schema.sql;app/services/database" app/main.py

# if __name__ in {"__main__", "__mp_main__"}:
#     multiprocessing.freeze_support()

#     if getattr(sys, 'frozen', False):
#         app_dir = Path(sys.executable).parent / 'logs'
#         app_dir.mkdir(exist_ok=True)
        
#         log_file = app_dir / f'tower_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'
        
#         # ✅ FIX: UTF-8 encoding only, no console handler
#         logging.basicConfig(
#             level=logging.INFO,
#             format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
#             handlers=[
#                 logging.FileHandler(log_file, encoding='utf-8')  # UTF-8 only
#             ]
#         )
        
#         # ✅ FIX: Simple redirect that won't cause recursion
#         log_file_handle = open(log_file, 'a', encoding='utf-8')
#         sys.stdout = log_file_handle
#         sys.stderr = log_file_handle

#     main()








# main.py
"""
Application entry point.

Works identically in development mode (python main.py).
In frozen mode (PyInstaller exe): native window, proper data paths, auto-update.
"""

import sys
import os
import multiprocessing
import logging
import asyncio
from pathlib import Path
from datetime import datetime

from nicegui import ui, app, native

# ===========================================================================
# Native window settings - MUST be outside the main guard.
# NiceGUI's native mode spawns a child process that re-runs this file.
# Settings inside the guard are ignored by the child process.
# These only take effect when native=True in ui.run().
# In dev mode (native=False), these are harmless no-ops.
# ===========================================================================
app.native.window_args['resizable'] = True
app.native.settings['ALLOW_DOWNLOADS'] = True

IS_FROZEN = getattr(sys, 'frozen', False)

# When frozen with console=False, sys.stdout/stderr are None.
# Any print() call crashes silently, breaking file uploads and other features.
# Redirect to devnull so print() is safe but doesn't need a console window.
if IS_FROZEN:
    os.environ['PYTHONIOENCODING'] = 'utf-8:replace'
    sys.stdout = open(os.devnull, 'w', encoding='utf-8', errors='replace')
    sys.stderr = open(os.devnull, 'w', encoding='utf-8', errors='replace')

# App identity - one place to change the name
APP_ID = 'Tower'


# ===========================================================================
# PATH HELPERS (only used in frozen mode)
# ===========================================================================

def _get_frozen_data_root() -> Path:
    """
    Get writable data directory for frozen app.
    
    Returns platform-appropriate app data location:
      Windows: C:\\Users\\John\\AppData\\Local\\Tower
      macOS:   ~/Library/Application Support/Tower
      Linux:   ~/.local/share/Tower
    
    The installer only touches Program Files (read-only).
    User data (DB, datasets, histograms, results) lives here and is
    NEVER touched by install/update/uninstall.
    """
    if sys.platform == 'win32':
        base = Path(os.environ.get(
            'LOCALAPPDATA', Path.home() / 'AppData' / 'Local'))
    elif sys.platform == 'darwin':
        base = Path.home() / 'Library' / 'Application Support'
    else:
        base = Path(os.environ.get(
            'XDG_DATA_HOME', Path.home() / '.local' / 'share'))
    data_root = base / APP_ID
    data_root.mkdir(parents=True, exist_ok=True)
    return data_root


def _get_frozen_base_path() -> Path:
    """Where PyInstaller extracted the bundled files."""
    return Path(sys._MEIPASS)


def _setup_frozen_logging(data_root: Path):
    """
    Logging for frozen app - writes to data_root/logs/.
    
    Does NOT redirect stdout/stderr. That breaks:
    - pywebview's native window communication
    - ProcessPoolExecutor worker processes
    - Any library that writes to stdout
    """
    log_dir = data_root / 'logs'
    log_dir.mkdir(exist_ok=True)
    log_file = log_dir / f'app_{datetime.now().strftime("%Y%m%d")}.log'

    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s [%(name)s] %(levelname)s: %(message)s',
        handlers=[logging.FileHandler(log_file, encoding='utf-8')],
    )

    for name in ['uvicorn', 'nicegui', 'httpx', 'PIL', 'asyncio']:
        logging.getLogger(name).setLevel(logging.WARNING)


# ===========================================================================
# MAIN
# ===========================================================================

def main():

    # --- Imports ------------------------------------------------------
    from app.styles.theme import install_theme
    from app.screens import register_screens

    install_theme()

    # Trigger @screen decorator registration
    from app.screens import grid_screen   # noqa: F401
    from app.screens import calc_screen   # noqa: F401
    from app.screens import batch_screen  # noqa: F401

    # --- Static files -------------------------------------------------
    if IS_FROZEN:
        base_path = _get_frozen_base_path()
        js_path = base_path / 'app' / 'public' / 'js'
        css_path = base_path / 'app' / 'public' / 'css'
    else:
        js_path = 'app/public/js'
        css_path = 'app/public/css'

    app.add_static_files('/static/js', str(js_path))
    app.add_static_files('/static/css', str(css_path))

    # --- Logging ------------------------------------------------------
    if IS_FROZEN:
        data_root = _get_frozen_data_root()
        _setup_frozen_logging(data_root)
    else:
        from app.logging_conf import setup_logging
        setup_logging()
        from app.config import DATA_ROOT
        data_root = DATA_ROOT

    logger = logging.getLogger(__name__)
    logger.info(f"Starting {APP_ID}  frozen={IS_FROZEN}  data={data_root}")

    try:
        from build.version import get_version
        logger.info(f"  Version: {get_version()}")
    except Exception:
        pass

    # --- Build context ------------------------------------------------
    from app.app_context import build_context
    CTX = build_context(data_root)

    # --- Memory monitor (dev only) ------------------------------------
    if not IS_FROZEN:
        import psutil
        async def memory_monitor():
            process = psutil.Process(os.getpid())
            while True:
                rss_mb = process.memory_info().rss / 1024 / 1024
                print(f"MEMORY: {rss_mb:.1f} MB RSS")
                await asyncio.sleep(30)
        app.on_startup(lambda: asyncio.create_task(memory_monitor()))

    # # --- Auto-update check (frozen only) ------------------------------
    # if IS_FROZEN:
    #     async def _check_updates():
    #         try:
    #             from update.update_client import check_and_notify
    #             await check_and_notify()
    #         except Exception as e:
    #             logger.debug(f"Update check skipped: {e}")
    #     app.on_startup(lambda: asyncio.create_task(_check_updates()))


    # --- Auto-update check --------------------------------------------
    _update_info = {'checked': False, 'update': None}

    async def _do_update_check():
        if _update_info['checked']:
            return
        _update_info['checked'] = True
        try:
            from update.update_client import UpdateChecker
            from build.version import get_version
            checker = UpdateChecker(get_version())
            _update_info['update'] = await checker.check()
        except Exception:
            pass

    @app.on_connect
    async def _show_update_banner(client):
        await _do_update_check()
        if _update_info['update']:
            from update.update_client import show_update_banner
            with client:
                show_update_banner(_update_info['update'])

    
    # --- Handle --import flag (.corr file association) ----------------
    if '--import' in sys.argv:
        idx = sys.argv.index('--import')
        if idx + 1 < len(sys.argv):
            import_path = Path(sys.argv[idx + 1])
            logger.info(f"Import requested: {import_path}")
            async def _do_import():
                try:
                    from app.services.sharing_service import SharingService
                    result = SharingService(CTX).import_package(import_path)
                    if result.get('type') == 'batch':
                        ui.navigate.to(f'/corrosion/lml/batch/{result["batch_id"]}')
                    else:
                        ui.navigate.to(f'/corrosion/lml/session/{result["session_id"]}/calc')
                except Exception as e:
                    logger.error(f"Import failed: {e}")
            app.on_startup(lambda: asyncio.create_task(_do_import()))

    # --- Mount API routes ---------------------------------------------
    from app.api import routes_datasets, routes_grid, routes_calc, ws
    routes_datasets.mount(app, CTX)
    routes_grid.mount(app, CTX)
    routes_calc.mount(app, CTX)
    ws.mount(app, CTX)

    # --- Register screens ---------------------------------------------
    register_screens(app, CTX)

    # --- Launch -------------------------------------------------------
    from app.config import APP_TITLE

    if IS_FROZEN:
        ui.run(
            title=APP_TITLE,
            native=True,
            reload=False,
            port=native.find_open_port(),
        )
    else:
        ui.run(title=APP_TITLE)


# ===========================================================================
# ENTRY POINT
# ===========================================================================

if __name__ in {"__main__", "__mp_main__"}:
    multiprocessing.freeze_support()
    main()