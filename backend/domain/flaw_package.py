# backend/domain/flaw_package.py
"""
A .flaw package (M7 slice 8, ADR 0009; docs/package-format.md): flaws
carried from one machine to another, the fatigue kind of the same package
layer as a .corr - the same header (format, kind, history, origin), the same
checks on opening, and the same merge-or-copy rules.

A flaw has no readings versions. Its stress histogram is its captured input
(ADR 0003): the record says where it was read from (a source folder the
receiving machine may not have) and the bins travel by fingerprint, so a
flaw can be assessed and its assessments checked without that folder.

The file is a zip:

    manifest.json                     FlawManifest
    flaws/<flaw id>/flaw.json         PackagedFlaw
    histograms/<fingerprint>.npz      a histogram's bins, as the store keeps them; one file per content

Every histogram a packaged record refers to (each flaw's current one and
each packaged assessment's) is packed.
"""

from datetime import datetime
from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict

from backend.domain.fatigue_assessment import FatigueAssessment, FlawInputs
from backend.domain.fatigue_preset import FatiguePreset
from backend.domain.flaw import Flaw, StressHistogram
from backend.domain.package import PackageHeader
from backend.domain.v1_import import V1FatigueResult


class PackagedFlawBatch(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    name: str
    description: Optional[str] = None
    created_at: datetime
    flaw_ids: List[str]            # the batch's flaws in the package, in its order


class FlawManifest(PackageHeader):
    """A .flaw's manifest."""
    kind: Literal['flaw']
    flaw_ids: List[str]            # every flaw in the package, in the order shared
    batch: Optional[PackagedFlawBatch] = None   # when the flaws were shared as a batch
    presets: List[FatiguePreset] = []   # the presets the flaws' inputs were filled from


class PackagedFlaw(BaseModel):
    model_config = ConfigDict(frozen=True)

    flaw: Flaw                     # as it is on the sending machine, its current histogram's record included
    inputs: Optional[FlawInputs] = None
    preset_id: Optional[str] = None   # once a flaw records the preset it was filled from (the fatigue screens)
    assessments: List[FatigueAssessment] = []   # oldest first; current: the newest only
    v1_results: List[V1FatigueResult] = []

    def histograms(self) -> List[StressHistogram]:
        """Every histogram the record refers to, the current one first, each once: all are packed."""
        found = {}
        for h in ([self.flaw.histogram] if self.flaw.histogram else []) + [a.histogram for a in self.assessments]:
            found.setdefault(h.fingerprint, h)
        return list(found.values())
