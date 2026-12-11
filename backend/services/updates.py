# backend/services/updates.py
"""
Updates: Tower 2's own update file on the shared drive, latest-tower2.json, beside the
latest.json that v1 checks. While Tower 2 is proven beside v1 it is a separate app, so
a Tower 2 release never shows in v1's banner. The format is v1's (update/update_client.py),
so a later release can move to v1's file once Tower 2 replaces it:

    {"version": "2.0.2",
     "download_url": "G:\\...\\Setup_Tower2_2.0.2.exe",
     "release_notes": ["...", "..."]   (or one string),
     "size_mb": 54,
     "sha256": "..."}   (optional: the installer's hash, checked before it is shown)

Only an https web address is opened; an http one is refused. A file that can't be reached or
read is not an error, only no news: the drive may be offline, or not there at
all off the company network.
"""

import hashlib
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

SHARED_FOLDER = r'G:\Shared drives\7 - Quality\PDF Controlled Final Documents\4 - Engineering\Tower Updates'
SHARED_FILE = SHARED_FOLDER + r'\latest-tower2.json'   # Tower 2's alone: v1 reads latest.json in the same folder
UPDATE_FILE_ENV = 'TOWER2_UPDATE_FILE'   # another update file, to try a release before it is shared
READ_TIMEOUT_S = 5                        # a drive that is mounted but offline can hang a read


class Update(BaseModel):
    model_config = ConfigDict(frozen=True)

    version: str
    notes: List[str]                 # one per change, as the file lists them
    installer: str                   # the file's download_url: a path on the drive, or a web address
    size_mb: Optional[float] = None
    sha256: Optional[str] = None     # the installer's, when the file gives it


class UpdateNews(BaseModel):
    """What the update file says, against the version running."""
    model_config = ConfigDict(frozen=True)

    current: str
    update: Optional[Update] = None  # only when the file names a newer version


class NoUpdate(Exception):
    """There is no newer version (now) whose installer could be shown."""


def entry(version: str, installer: str, notes: List[str], size_mb: Optional[float] = None,
          sha256: Optional[str] = None) -> dict:
    """A release's entry for the update file, in v1's format (what the release writes to latest-tower2.json)."""
    raw = {'version': version, 'download_url': installer, 'release_notes': list(notes)}
    if size_mb:
        raw['size_mb'] = round(size_mb)
    if sha256:
        raw['sha256'] = sha256.lower()
    return raw


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            digest.update(block)
    return digest.hexdigest()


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
    size, sha = raw.get('size_mb'), raw.get('sha256')
    return UpdateNews(current=current, update=Update(
        version=str(raw['version']).strip(), notes=notes, installer=str(raw.get('download_url') or ''),
        size_mb=float(size) if isinstance(size, (int, float)) and size > 0 else None,
        sha256=sha.strip().lower() if isinstance(sha, str) and sha.strip() else None))


def show_installer(path: Optional[Path] = None, current: Optional[str] = None) -> Update:
    """
    Show the newer version's installer: selected in Explorer when it is a
    file, opened in the browser when it is a web address. Only ever the one
    the update file names, read again now.
    """
    update = check(path, current).update
    if update is None or not update.installer:
        raise NoUpdate('there is no newer version to install')
    if update.installer.lower().startswith('http://'):   # anyone on the way could swap what it downloads
        raise NoUpdate('the update file gives the installer as an http address; only https is opened')
    if update.installer.lower().startswith('https://'):
        webbrowser.open(update.installer)
        return update
    installer = Path(update.installer)
    if not installer.is_file():
        raise NoUpdate(f"the installer isn't where the update file says: {installer}")
    if update.sha256 and file_sha256(installer) != update.sha256:
        raise NoUpdate(f"the installer at {installer} isn't the one the update file describes "
                       '(its hash differs); ask whoever released it')
    if sys.platform == 'win32':
        subprocess.Popen(['explorer', f'/select,{installer}'])
    else:
        webbrowser.open(installer.parent.as_uri())
    return update
