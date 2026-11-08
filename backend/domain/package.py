# backend/domain/package.py
"""
A package (M7, ADR 0009): scans (a .corr) carried from one machine to
another with their readings versions, inputs, preset, assessments and v1
results, the batch they were shared as and its order, the presets they were
filled from, and where they were shared from.

The file is a zip:

    manifest.json                                   PackageManifest
    scans/<scan id>/scan.json                       PackagedScan
    scans/<scan id>/readings/<fingerprint>.parquet  a packed readings version, as the store keeps it

Formats 1 and 2 are v1's .corr; v2 writes format 3 onwards.
"""

from datetime import datetime
from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict

from backend.domain.assessment import Assessment, AssessmentInputs, WindowSummary
from backend.domain.preset import Preset
from backend.domain.scan import ReadingsVersion, Scan
from backend.domain.v1_import import V1Result

PACKAGE_FORMAT = 3
CORR_EXTENSION = '.corr'
FLAW_EXTENSION = '.flaw'   # fatigue's, designed in slice 8

History = Literal['current', 'full']


class Origin(BaseModel):
    """Where and when a package was shared; received versions and assessments show it."""
    model_config = ConfigDict(frozen=True)

    shared_at: datetime
    engine_version: str
    schema_version: int
    machine: str
    user: str


class PackagedBatch(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    name: str
    description: Optional[str] = None
    created_at: datetime
    scan_ids: List[str]            # the batch's scans in the package, in its order


class PackageManifest(BaseModel):
    model_config = ConfigDict(frozen=True)

    format_version: int
    kind: Literal['corr']
    history: History               # current: each scan's newest answer and the readings it needs; full: everything
    origin: Origin
    scan_ids: List[str]            # every scan in the package, in the order shared
    batch: Optional[PackagedBatch] = None   # when the scans were shared as a batch
    presets: List[Preset] = []     # the presets the scans' inputs were filled from


class PackagedVersion(ReadingsVersion):
    """A readings version as listed in a package; only `packed` ones carry their readings."""
    packed: bool


class PackagedAssessment(BaseModel):
    model_config = ConfigDict(frozen=True)

    assessment: Assessment
    windows: List[WindowSummary]


class PackagedScan(BaseModel):
    model_config = ConfigDict(frozen=True)

    scan: Scan                     # as it is on the sending machine
    versions: List[PackagedVersion]   # every version, oldest first, each with the one it was made from
    inputs: Optional[AssessmentInputs] = None
    preset_id: Optional[str] = None
    assessments: List[PackagedAssessment] = []   # oldest first
    v1_results: List[V1Result] = []
