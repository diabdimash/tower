# backend/domain/package.py
"""
A package (ADR 0009; docs/package-format.md): scans (a .corr) carried
from one machine to another with their readings versions, inputs, preset,
assessments and v1 results, the batch they were shared as and its order, the
presets they were filled from, and where they were shared from. Fatigue's
.flaw is the other kind of the same layer (domain/flaw_package.py): the same
header, checks and rules, carrying flaws.

A .corr is a zip:

    manifest.json                                   PackageManifest
    scans/<scan id>/scan.json                       PackagedScan
    scans/<scan id>/readings/<fingerprint>.parquet  a packed readings version, as the store keeps it

Formats 1 and 2 are v1's .corr; v2 writes format 3 onwards, for both kinds.
"""

import re
from datetime import datetime
from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator

from backend.domain.assessment import Assessment, AssessmentInputs, WindowSummary
from backend.domain.filenames import safe_filename
from backend.domain.origin import Origin
from backend.domain.preset import Preset
from backend.domain.scan import ReadingsVersion, Scan
from backend.domain.v1_import import V1Result

PACKAGE_FORMAT = 3
CORR_EXTENSION = '.corr'
FLAW_EXTENSION = '.flaw'   # fatigue's (domain/flaw_package.py)
EXTENSIONS = {'corr': CORR_EXTENSION, 'flaw': FLAW_EXTENSION}

History = Literal['current', 'full']
PackageKind = Literal['corr', 'flaw']


class PackagedBatch(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    name: str
    description: Optional[str] = None
    created_at: datetime
    scan_ids: List[str]            # the batch's scans in the package, in its order


class PackageHeader(BaseModel):
    """What every package's manifest starts with, whatever it carries: read first, to tell what the file is."""
    model_config = ConfigDict(frozen=True)

    format_version: int
    kind: PackageKind
    history: History               # current: each item's newest answer and what it needs; full: everything
    origin: Origin


class PackageManifest(PackageHeader):
    """A .corr's manifest."""
    kind: Literal['corr']
    scan_ids: List[str]            # every scan in the package, in the order shared
    batch: Optional[PackagedBatch] = None   # when the scans were shared as a batch
    presets: List[Preset] = []     # the presets the scans' inputs were filled from
    v1_format: Optional[int] = None   # a v1 package (format 1 or 2), read by the v1 import's rules


class PackagedVersion(ReadingsVersion):
    """A readings version as listed in a package; only `packed` ones carry their readings."""
    packed: bool


class PackagedAssessment(BaseModel):
    model_config = ConfigDict(frozen=True)

    assessment: Assessment
    windows: List[WindowSummary]
    # An older assessment kept with only each check's worst window: how many windows each check had.
    # None (and left out of the manifest by readers that predate it) when every window is given.
    window_counts: Optional[Dict[str, int]] = None


class PackagedScan(BaseModel):
    model_config = ConfigDict(frozen=True)

    scan: Scan                     # as it is on the sending machine
    versions: List[PackagedVersion]   # every version, oldest first, each with the one it was made from
    inputs: Optional[AssessmentInputs] = None
    preset_id: Optional[str] = None
    assessments: List[PackagedAssessment] = []   # oldest first
    v1_results: List[V1Result] = []
    notes: List[str] = []          # how it was read, for a scan from a v1 package (as the v1 import notes)
    v1_dataset_id: Optional[str] = None   # the v1 dataset, for a scan from a v1 package


class ShareOrder(BaseModel):
    """What to share: a whole batch, or scans (a selection, or one scan from its screens)."""
    model_config = ConfigDict(frozen=True, extra='forbid')

    batch_id: Optional[str] = None
    scan_ids: Optional[List[str]] = Field(None, min_length=1)
    history: History = 'current'

    @model_validator(mode='after')
    def _one_of(self) -> 'ShareOrder':
        if (self.batch_id is None) == (self.scan_ids is None):
            raise ValueError('name a batch or scans to share, not both')
        return self


MEASUREMENT_FILE = re.compile(r'\.(csv|xlsx|xls|txt)$', re.IGNORECASE)


def package_filename(batch_name: Optional[str], scan_name: Optional[str], n_scans: int, when,
                     selection: bool = False, kind: PackageKind = 'corr') -> str:
    """
    The name a package is offered under (frontend/src/screens/share/shareName.ts says the same):
    one scan by its name (its measurement file's extension left off), a batch by its name,
    some of a batch's scans as "<batch> (n scans)", other scans as "n scans"; then the date.
    A .flaw is named the same way by its flaws ("n flaws").
    """
    item = 'scan' if kind == 'corr' else 'flaw'
    if n_scans == 1 and scan_name:
        name = MEASUREMENT_FILE.sub('', scan_name.strip()) if kind == 'corr' else scan_name.strip()
        stem = safe_filename(name, item)
    elif batch_name is not None:
        stem = safe_filename(batch_name, 'batch') + (f' ({n_scans} {item}s)' if selection else '')
    else:
        stem = f'{n_scans} {item}s'
    return f'{stem} {when:%Y-%m-%d}{EXTENSIONS[kind]}'
