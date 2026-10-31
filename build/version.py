# build/version.py
"""
Version management.

Usage:
    python build/version.py show
    python build/version.py bump patch    # 1.0.0 → 1.0.1
    python build/version.py bump minor    # 1.0.0 → 1.1.0
    python build/version.py bump major    # 1.0.0 → 2.0.0

Import from app code:
    from build.version import get_version
    print(get_version())  # "1.0.0"
"""

import json
import sys
from pathlib import Path
from datetime import datetime


def _find_version_file() -> Path:
    """Find version.json in both dev and frozen mode."""
    # Frozen app: version.json is next to the exe or in _MEIPASS
    if getattr(sys, 'frozen', False):
        # Try next to exe first
        exe_dir = Path(sys.executable).parent
        candidate = exe_dir / 'version.json'
        if candidate.exists():
            return candidate
        # Try _MEIPASS (PyInstaller bundle)
        candidate = Path(sys._MEIPASS) / 'version.json'
        if candidate.exists():
            return candidate

    # Dev mode: project root (parent of build/)
    candidate = Path(__file__).parent.parent / 'version.json'
    if candidate.exists():
        return candidate

    # Fallback: current directory
    return Path('version.json')


VERSION_FILE = _find_version_file()


class Version:
    def __init__(self, major=1, minor=0, patch=0, build=0, channel='stable'):
        self.major = major
        self.minor = minor
        self.patch = patch
        self.build = build
        self.channel = channel

    @classmethod
    def load(cls) -> 'Version':
        if VERSION_FILE.exists():
            data = json.loads(VERSION_FILE.read_text(encoding='utf-8'))
            return cls(
                major=data.get('major', 1),
                minor=data.get('minor', 0),
                patch=data.get('patch', 0),
                build=data.get('build', 0),
                channel=data.get('channel', 'stable'),
            )
        return cls()

    def save(self):
        data = {
            'major': self.major,
            'minor': self.minor,
            'patch': self.patch,
            'build': self.build,
            'channel': self.channel,
            'version_string': str(self),
            'updated_at': datetime.now().isoformat(),
        }
        VERSION_FILE.write_text(json.dumps(data, indent=2), encoding='utf-8')

    def bump(self, part: str) -> 'Version':
        if part == 'major':
            self.major += 1
            self.minor = 0
            self.patch = 0
        elif part == 'minor':
            self.minor += 1
            self.patch = 0
        elif part == 'patch':
            self.patch += 1
        elif part == 'build':
            self.build += 1
        else:
            raise ValueError(f"Unknown version part: {part}")
        return self

    def __str__(self):
        return f'{self.major}.{self.minor}.{self.patch}'

    @property
    def full(self):
        return f'{self.major}.{self.minor}.{self.patch}.{self.build}'

    @property
    def tuple(self):
        return (self.major, self.minor, self.patch, self.build)


# ─── Public API (import these from anywhere) ─────────────────────────

def get_version() -> str:
    return str(Version.load())

def get_version_full() -> str:
    return Version.load().full

def get_version_info() -> dict:
    v = Version.load()
    return {
        'version': str(v), 'full': v.full, 'channel': v.channel,
        'major': v.major, 'minor': v.minor, 'patch': v.patch, 'build': v.build,
    }


# ─── CLI ──────────────────────────────────────────────────────────────

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(f"Usage: python {sys.argv[0]} [show|bump|set]")
        sys.exit(1)

    command = sys.argv[1]
    v = Version.load()

    if command == 'show':
        print(f"Version: {v}  (full: {v.full}, channel: {v.channel})")
    elif command == 'bump':
        part = sys.argv[2] if len(sys.argv) > 2 else 'patch'
        old = str(v)
        v.bump(part)
        v.build += 1
        v.save()
        print(f"Bumped: {old} → {v}")
    elif command == 'set':
        parts = sys.argv[2].split('.') if len(sys.argv) > 2 else ['1', '0', '0']
        v.major, v.minor, v.patch = int(parts[0]), int(parts[1]) if len(parts) > 1 else 0, int(parts[2]) if len(parts) > 2 else 0
        v.build += 1
        v.save()
        print(f"Set version: {v}")
    else:
        print(f"Unknown command: {command}")