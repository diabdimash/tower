# backend/app_version.py
"""
The app's name and version (M11): "Tower 2", 2.0.0. The engine keeps its own
number (engine.ENGINE_VERSION), shown beside it.

They are read from version2.json at the project root - bundled beside the
code when frozen. v1's version.json stays v1's: its build and its update
check still read it while v1 is supported.
"""

import json
import sys
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple

VERSION_FILE = 'version2.json'


class AppVersion(NamedTuple):
    name: str
    version: str
    build: int


def version_file() -> Path:
    base = Path(getattr(sys, '_MEIPASS', Path(__file__).resolve().parents[1]))
    return base / VERSION_FILE


@lru_cache(maxsize=1)
def app_version() -> AppVersion:
    raw = json.loads(version_file().read_text(encoding='utf-8'))
    return AppVersion(name=str(raw['name']), version=str(raw['version']), build=int(raw.get('build', 0)))
