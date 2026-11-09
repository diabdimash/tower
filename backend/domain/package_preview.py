# backend/domain/package_preview.py
"""
What opening a package would do here (M7 slice 3, ADR 0009), worked out
before anything is imported: which scans are new here and which are here
already, and for those how the readings stand, which inputs differ and what
the package would add; whether its batch is here; which presets are new,
here already, or taken by name.
"""

from typing import Any, List, Literal, Optional

from pydantic import BaseModel, ConfigDict

from backend.domain.flaw import StressHistogram
from backend.domain.package import History, Origin, PackageKind

# How a scan's current readings here stand against the package's:
#   same          the same readings
#   theirs_newer  the package's were made from these (a merge simply takes them)
#   ours_newer    these were made from the package's (the package is behind)
#   both_changed  each side saved readings the other hasn't (a merge asks which is current)
ReadingsRelation = Literal['same', 'theirs_newer', 'ours_newer', 'both_changed']
PresetStatus = Literal['new', 'here', 'name_taken']


class InputDifference(BaseModel):
    model_config = ConfigDict(frozen=True)

    name: str              # the input's field name
    here: Any
    package: Any


class BatchRef(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    name: str


class ScanPreview(BaseModel):
    model_config = ConfigDict(frozen=True)

    scan_id: str
    name: str                          # as the package names it
    here: bool                         # this machine has a scan with its id
    name_here: Optional[str] = None
    here_batch: Optional[BatchRef] = None   # the batch it is in here, if any
    readings: Optional[ReadingsRelation] = None   # here only
    versions_to_add: int               # readings versions the package carries that this machine lacks
    assessments_to_add: int
    v1_results_to_add: int
    inputs_in_package: bool
    inputs_here: bool
    inputs: List[InputDifference] = []   # here, with inputs on both sides: the values that differ
    notes: List[str] = []              # how it was read from a v1 package


class BatchPreview(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    name: str                          # as the package names it
    here: bool
    here_name: Optional[str] = None
    scans: int                         # in the package
    missing_here: int = 0              # the package's scans not in the batch here
    only_here: int = 0                 # scans in the batch here that the package lacks
    order_differs: bool = False        # the scans both have are in another order here


class PresetPreview(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    name: str
    status: PresetStatus               # name_taken: another preset here has its name


class PackagePreview(BaseModel):
    model_config = ConfigDict(frozen=True)

    filename: str
    size_bytes: int
    origin: Origin
    history: History
    scans: List[ScanPreview]
    batch: Optional[BatchPreview] = None
    presets: List[PresetPreview] = []
    new_scans: int
    scans_here: int
    v1_format: Optional[int] = None    # a v1 package


# ---- a .flaw (M8 slice 10): the same, with a flaw's stress histogram where a scan has readings ----

class FlawPreview(BaseModel):
    model_config = ConfigDict(frozen=True)

    flaw_id: str
    name: str                          # as the package names it
    here: bool                         # this machine has a flaw with its id
    name_here: Optional[str] = None
    here_batch: Optional[BatchRef] = None   # the flaw batch it is in here, if any
    histogram_package: Optional[StressHistogram] = None   # the one it is assessed against in the package
    histogram_here: Optional[StressHistogram] = None
    histogram_differs: bool = False    # here, both have one, with other bins (a merge asks; the package's ticked)
    assessments_to_add: int
    v1_results_to_add: int
    inputs_in_package: bool
    inputs_here: bool
    inputs: List[InputDifference] = []   # here, with inputs on both sides: the values that differ


class FlawBatchPreview(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    name: str                          # as the package names it
    here: bool
    here_name: Optional[str] = None
    flaws: int                         # in the package
    missing_here: int = 0              # the package's flaws not in the flaw batch here
    only_here: int = 0                 # flaws in the flaw batch here that the package lacks
    order_differs: bool = False


class FlawPackagePreview(BaseModel):
    model_config = ConfigDict(frozen=True)

    filename: str
    size_bytes: int
    origin: Origin
    history: History
    flaws: List[FlawPreview]
    batch: Optional[FlawBatchPreview] = None
    presets: List[PresetPreview] = []  # fatigue presets
    new_flaws: int
    flaws_here: int


class ReceivedPackage(BaseModel):
    """A package sent to this machine: being checked, checked with its preview, or refused and why."""
    model_config = ConfigDict(frozen=True)

    id: str
    filename: str
    state: Literal['working', 'ready', 'failed']
    progress: Optional[float] = None
    stage: Optional[str] = None
    error: Optional[str] = None
    kind: PackageKind = 'corr'         # known once ready: which preview it has
    preview: Optional[PackagePreview] = None             # a .corr
    flaw_preview: Optional[FlawPackagePreview] = None    # a .flaw
