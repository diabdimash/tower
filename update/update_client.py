# update/update_client.py
"""
Auto-update checker using company Google Drive shared folder.

Setup (one time):
    1. Create 'Tower Updates' folder on company shared GDrive
    2. Create latest.json inside it with:
       {"version": "1.0.0", "download_url": "", "release_notes": "Initial release"}
    3. Set GDRIVE_VERSION_FILE path below

Each release:
    1. Build: python build/version.py bump patch && python build/build.py release
    2. Copy Setup_Tower_X.Y.Z.exe to the GDrive folder
    3. Edit latest.json: update version, download_url, release_notes
"""

import os
import json
import logging
import asyncio
from pathlib import Path
from typing import Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)

# ═══════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# Path to latest.json on the shared Google Drive.
# All users with GDrive for Desktop have this mounted automatically.
# ═══════════════════════════════════════════════════════════════════════════

GDRIVE_VERSION_FILE = r'G:\Shared drives\7 - Quality\PDF Controlled Final Documents\4 - Engineering\Tower Updates\latest.json'


# ═══════════════════════════════════════════════════════════════════════════
# DATA
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class UpdateInfo:
    version: str
    download_url: str
    release_notes: any = ''
    size_mb: float = 0


# ═══════════════════════════════════════════════════════════════════════════
# UPDATE CHECKER
# ═══════════════════════════════════════════════════════════════════════════

class UpdateChecker:

    def __init__(self, current_version: str):
        self.current_version = current_version

    async def check(self) -> Optional[UpdateInfo]:
        """Non-blocking update check. Returns None if up to date or on any error."""
        if not Path(GDRIVE_VERSION_FILE).exists():
            return None

        try:
            data = await self._fetch()
            if not data:
                return None

            server_version = data.get('version', '')
            if not server_version or not self._is_newer(server_version, self.current_version):
                return None

            logger.info(f"Update available: {self.current_version} -> {server_version}")
            return UpdateInfo(
                version=server_version,
                download_url=data.get('download_url', ''),
                release_notes=data.get('release_notes', ''),
                size_mb=data.get('size_mb', 0),
            )
        except Exception as e:
            logger.debug(f"Update check failed: {e}")
            return None

    async def _fetch(self) -> Optional[dict]:
        """Read latest.json from local GDrive mount."""
        loop = asyncio.get_event_loop()

        def do_fetch():
            p = Path(GDRIVE_VERSION_FILE)
            if not p.exists():
                return None
            return json.loads(p.read_text(encoding='utf-8'))

        return await loop.run_in_executor(None, do_fetch)


    @staticmethod
    def open_download(update: UpdateInfo):
        """Launch installer in background thread."""
        if update.download_url:
            import threading
            def _open():
                try:
                    p = Path(update.download_url)
                    if p.exists():
                        import subprocess
                        subprocess.Popen(f'"{p}"', shell=True)
                    else:
                        import webbrowser
                        webbrowser.open(update.download_url)
                except Exception as e:
                    import traceback
                    traceback.print_exc()
            threading.Thread(target=_open, daemon=True).start()

    @staticmethod
    def _is_newer(server: str, current: str) -> bool:
        try:
            s = tuple(int(p) for p in server.strip().split('.')[:4])
            c = tuple(int(p) for p in current.strip().split('.')[:4])
            return s > c
        except (ValueError, IndexError):
            return False


# ═══════════════════════════════════════════════════════════════════════════
# UPDATE BANNER
# ═══════════════════════════════════════════════════════════════════════════

def show_update_banner(update: UpdateInfo):
    """Show update notification banner at top center."""
    from nicegui import ui

    with ui.element('div').style(
        'position: fixed; top: 20px; left: 50%; transform: translateX(-50%); z-index: 9999; '
        'width: 460px; max-width: 90vw; '
        'background: white; border-radius: 12px; '
        'box-shadow: 0 20px 60px rgba(0,0,0,0.15), 0 0 0 1px rgba(0,0,0,0.05); '
        'overflow: hidden; animation: slideDown 0.4s ease-out;'
    ) as banner:

        def _safe_delete():
            try:
                banner.delete()
            except (ValueError, Exception):
                pass

        # Dark header
        with ui.element('div').style(
            'background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%); '
            'padding: 16px 20px; display: flex; align-items: center; justify-content: space-between;'
        ):
            with ui.element('div').style('display: flex; align-items: center; gap: 12px;'):
                with ui.element('div').style(
                    'width: 32px; height: 32px; background: rgba(99, 102, 241, 0.2); '
                    'border-radius: 8px; display: flex; align-items: center; justify-content: center;'
                ):
                    ui.icon('system_update', size='18px').style('color: #818cf8;')
                with ui.column().classes('gap-0'):
                    ui.label(f'Tower v{update.version} available').style(
                        'font-size: 0.875rem; font-weight: 600; color: white;'
                    )
                    ui.label('A new version is ready to install').style(
                        'font-size: 0.75rem; color: rgba(255,255,255,0.5);'
                    )

            ui.button(icon='close', on_click=lambda: _safe_delete()).props(
                'flat round dense size=sm'
            ).style('color: rgba(255,255,255,0.4);')

        # Release notes
        notes = update.release_notes
        if notes:
            with ui.element('div').style('padding: 14px 20px; border-bottom: 1px solid #f1f5f9;'):
                if isinstance(notes, list):
                    for note in notes[:4]:
                        with ui.element('div').style(
                            'display: flex; gap: 8px; align-items: baseline; margin-bottom: 4px;'
                        ):
                            ui.icon('check_circle', size='12px').style(
                                'color: #22c55e; flex-shrink: 0; margin-top: 2px;'
                            )
                            ui.label(note).style(
                                'font-size: 0.8rem; color: #475569; line-height: 1.3;'
                            )
                    if len(notes) > 4:
                        ui.label(f'+{len(notes) - 4} more changes').style(
                            'font-size: 0.75rem; color: #94a3b8; margin-top: 4px; padding-left: 20px;'
                        )
                else:
                    ui.label(str(notes)[:150]).style('font-size: 0.8rem; color: #475569;')

        # Actions
        with ui.element('div').style(
            'padding: 12px 20px; display: flex; align-items: center; '
            'justify-content: space-between; background: #f8fafc;'
        ):
            if update.size_mb:
                ui.label(f'{update.size_mb:.0f} MB').style(
                    'font-size: 0.75rem; color: #94a3b8;'
                )
            else:
                ui.element('div')

            with ui.element('div').style('display: flex; gap: 8px;'):
                ui.button('Later', on_click=lambda: _safe_delete()).props('flat dense').style(
                    'color: #64748b; font-size: 0.8rem; font-weight: 500;'
                )

                def do_update():
                    UpdateChecker.open_download(update)
                    _safe_delete()

                ui.button('Install Update', on_click=do_update, icon='download').props(
                    'unelevated dense'
                ).style(
                    'background: #0f172a; color: white; font-size: 0.8rem; '
                    'font-weight: 600; border-radius: 6px; padding: 4px 16px;'
                )

    ui.add_head_html('''<style>
    @keyframes slideDown {
        from { transform: translateX(-50%) translateY(-20px); opacity: 0; }
        to { transform: translateX(-50%) translateY(0); opacity: 1; }
    }
    </style>''')

    ui.timer(30.0, _safe_delete, once=True)

# ═══════════════════════════════════════════════════════════════════════════
# ENTRY POINT — called from main.py on startup
# ═══════════════════════════════════════════════════════════════════════════

async def check_and_notify():
    """
    Run update check and show banner if update available.
    Safe to call on every startup — fails silently on any error.
    """
    try:
        from build.version import get_version
        current = get_version()
    except Exception:
        return

    update = await UpdateChecker(current).check()
    if update:
        show_update_banner(update)
