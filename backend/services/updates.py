# backend/services/updates.py
"""
Updates (M11 slice 3): the same latest.json on the shared drive that v1
checks, in the same format v1's update client reads (update/update_client.py):

    {"version": "2.0.1",
     "download_url": "G:\\\\...\\\\Setup_Tower2_2.0.1.exe",
     "release_notes": ["...", "..."]   (or one string),
     "size_mb": 160}

One entry tells v1's users and v2's alike. A file that can't be reached or
read is not an error, only no news: the drive may be offline, or not there at
all off the company network.
"""

import json
import os
import subprocess
import sys
import threading
import webbrowser
from pathlib import Path
from typing import List, Optional

from pydantic import BaseModel, ConfigDict

from backend.app_version import app_version

SHARED_FILE = r'G:\Shared drives\7 - Quality\PDF Controlled Final Documents\4 - Engineering\Tower Updates\latest.json'
UPDATE_FILE_ENV = 'TOWER2_UPDATE_FILE'   # another latest.json, to try a release before it is shared
READ_TIMEOUT_S = 5                        # a drive that is mounted but offline can hang a read


class Update(BaseModel):
    model_config = ConfigDict(frozen=True)

    version: str
    notes: List[str]                 # one per change, as the file lists them
    installer: str                   # the file's download_url: a path on the drive, or a web address
    size_mb: Optional[float] = None


class UpdateNews(BaseModel):
    """What the update file says, against the version running."""
    model_config = ConfigDict(frozen=True)

    current: str
    update: Optional[Update] = None  # only when the file names a newer version


class NoUpdate(Exception):
    """There is no newer version (now) whose installer could be shown."""


def entry(version: str, installer: str, notes: List[str], size_mb: Optional[float] = None) -> dict:
    """A release's entry for the update file, in v1's format (what the release writes to latest.json)."""
    raw = {'version': version, 'download_url': installer, 'release_notes': list(notes)}
    if size_mb:
        raw['size_mb'] = round(size_mb)
    return raw


def update_file() -> Path:
    return Path(os.environ.get(UPDATE_FILE_ENV) or SHARED_FILE)


def newer(candidate: str, current: str) -> bool:
    """As v1 compares: the first four dotted numbers; anything else is never newer."""
    try:
        return (tuple(int(p) for p in candidate.strip().split('.')[:4])
                > tuple(int(p) for p in current.strip().split('.')[:4]))
    except (ValueError, AttributeError):
        return False


def _read(path: Path) -> Optional[dict]:
    """The file's contents, or None when it can't be had within READ_TIMEOUT_S."""
    found: list = []

    def read():
        try:
            found.append(json.loads(path.read_text(encoding='utf-8-sig')))
        except (OSError, ValueError):
            pass

    reader = threading.Thread(target=read, name='update-check', daemon=True)
    reader.start()
    reader.join(READ_TIMEOUT_S)
    return found[0] if found and isinstance(found[0], dict) else None


def check(path: Optional[Path] = None, current: Optional[str] = None) -> UpdateNews:
    current = current or app_version().version
    raw = _read(path or update_file())
    if raw is None or not newer(str(raw.get('version', '')), current):
        return UpdateNews(current=current)
    notes = raw.get('release_notes') or []
    notes = [str(n) for n in notes] if isinstance(notes, list) else [str(notes)]
    size = raw.get('size_mb')
    return UpdateNews(current=current, update=Update(
        version=str(raw['version']).strip(), notes=notes, installer=str(raw.get('download_url') or ''),
        size_mb=float(size) if isinstance(size, (int, float)) and size > 0 else None))


def show_installer(path: Optional[Path] = None, current: Optional[str] = None) -> Update:
    """
    Show the newer version's installer: selected in Explorer when it is a
    file, opened in the browser when it is a web address. Only ever the one
    the update file names, read again now.
    """
    update = check(path, current).update
    if update is None or not update.installer:
        raise NoUpdate('there is no newer version to install')
    if update.installer.lower().startswith(('http://', 'https://')):
        webbrowser.open(update.installer)
        return update
    installer = Path(update.installer)
    if not installer.is_file():
        raise NoUpdate(f"the installer isn't where the update file says: {installer}")
    if sys.platform == 'win32':
        subprocess.Popen(['explorer', f'/select,{installer}'])
    else:
        webbrowser.open(installer.parent.as_uri())
    return update
