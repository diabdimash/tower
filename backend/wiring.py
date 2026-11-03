# backend/wiring.py
"""
Builds the backend from a data folder - the only place its parts are
assembled (ADR 0007).
"""

import os
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from backend.jobs.runner import JobRunner
from backend.services.assessments import AssessmentService
from backend.store.assessments import AssessmentStore
from backend.store.database import DATABASE_FILE, Database
from backend.store.jobs import JobStore
from backend.store.migrations import migrate
from backend.store.scans import ScanStore

APP_FOLDER = 'Tower2'
DATA_ROOT_ENV = 'TOWER2_DATA_ROOT'   # not DATA_ROOT, which points the old app/ at v1-format data

# v1 keeps its database here; v2 must never write into a v1 data folder (ADR 0004)
V1_DATABASE = 'metadata.db'


class NotAV2DataFolder(Exception):
    """The chosen data folder belongs to v1."""


def default_data_root() -> Path:
    """
    v2's own data folder (ADR 0004): TOWER2_DATA_ROOT when set, otherwise the
    per-user app-data folder - %LOCALAPPDATA%\\Tower2 on Windows.
    """
    override = os.environ.get(DATA_ROOT_ENV)
    if override:
        return Path(override).resolve()
    if sys.platform == 'win32':
        base = Path(os.environ.get('LOCALAPPDATA', Path.home() / 'AppData' / 'Local'))
    elif sys.platform == 'darwin':
        base = Path.home() / 'Library' / 'Application Support'
    else:
        base = Path(os.environ.get('XDG_DATA_HOME', Path.home() / '.local' / 'share'))
    return base / APP_FOLDER


@dataclass(frozen=True)
class Backend:
    data_root: Path
    db: Database
    scans: ScanStore
    assessments: AssessmentService
    jobs: JobRunner = field(init=False)   # its tasks are given this backend, so it is built last

    def __post_init__(self):
        object.__setattr__(self, 'jobs', JobRunner(self, JobStore(self.db)))


def build_backend(data_root: Optional[Path] = None) -> Backend:
    """Assemble the backend over data_root (default: default_data_root())."""
    root = Path(data_root).resolve() if data_root else default_data_root()
    if (root / V1_DATABASE).exists():
        raise NotAV2DataFolder(f'{root} holds v1 data; v2 imports from it but never writes to it')
    root.mkdir(parents=True, exist_ok=True)
    db = Database(root / DATABASE_FILE)
    migrate(db)
    scans = ScanStore(db, root / 'scans')
    return Backend(data_root=root, db=db, scans=scans,
                   assessments=AssessmentService(scans, AssessmentStore(db)))
