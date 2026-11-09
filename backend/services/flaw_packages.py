# backend/services/flaw_packages.py
"""
Writing and reading .flaw packages (M7 slice 8; the format is in
domain/flaw_package.py and docs/package-format.md). The fatigue kind of the
package layer in services/packages.py: the same header check, origin and
history, written beside its target and renamed.

A flaw is written from what is stored: its record (with its current
histogram's), inputs, the fatigue preset it was filled from, its assessments (`current`: the newest; `full`:
every one) and v1 results, and the bins of every histogram those refer to,
once per content. Reading one checks the header, every record, and every
histogram's bins against their fingerprint, so a damaged package is refused
before anything uses it. Sharing one is services/flaw_share.py, opening one
services/flaw_package_import.py (M8 slice 10).
"""

import io
import os
import uuid
import zipfile
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Sequence

import numpy as np
from pydantic import ValidationError

from backend.domain.flaw import Flaw, HistogramData
from backend.domain.flaw_package import FlawManifest, PackagedFlaw, PackagedFlawBatch
from backend.domain.package import PACKAGE_FORMAT, History, Origin
from backend.services.packages import (MANIFEST, DamagedPackage, Report, _first, _json, open_package_zip,
                                       package_header, this_machine)
from backend.store.migrations import current_version


def flaw_file(flaw_id: str) -> str:
    return f'flaws/{flaw_id}/flaw.json'


def histogram_member(fingerprint: str) -> str:
    return f'histograms/{fingerprint}.npz'


class FlawPackageService:
    def __init__(self, db, flaws, fatigue_assessments, flaw_batches, fatigue_presets, v1_imports, engine_version: str):
        self.db = db
        self.flaws = flaws                       # the FlawStore
        self.fatigue_assessments = fatigue_assessments   # the FatigueAssessmentStore
        self.flaw_batches = flaw_batches
        self.fatigue_presets = fatigue_presets
        self.v1_imports = v1_imports
        self.engine_version = engine_version

    def write(self, target: Path, flaws: Sequence[Flaw], batch_id: Optional[str], history: History = 'current',
              report: Report = lambda fraction, stage: None) -> Path:
        """The flaws (in this order) as a .flaw at target; with batch_id, as that flaw batch."""
        target = Path(target)
        origin = Origin(shared_at=datetime.now(timezone.utc), engine_version=self.engine_version,
                        schema_version=current_version(self.db), **this_machine())
        batch = None
        if batch_id is not None:
            found = self.flaw_batches.get(batch_id)
            batch = PackagedFlawBatch(id=found.id, name=found.name, description=found.description,
                                      created_at=found.created_at, flaw_ids=[f.id for f in flaws])
        preset_ids: List[str] = []
        tmp = target.with_name(f'{target.name}.{uuid.uuid4().hex[:8]}.tmp')
        target.parent.mkdir(parents=True, exist_ok=True)
        try:
            with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as z:
                for i, flaw in enumerate(flaws):
                    report(i / max(1, len(flaws)), f'Flaw {i + 1} of {len(flaws)}')
                    packaged = self._flaw(flaw, history)
                    for h in packaged.histograms():
                        member = histogram_member(h.fingerprint)
                        if member not in z.NameToInfo:   # flaws at one depth and zone share their bins
                            self.flaws.histogram_data(h.fingerprint)   # HistogramMissing rather than pack bad bins
                            z.write(self.flaws.histogram_folder / f'{h.fingerprint}.npz', member,
                                    compress_type=zipfile.ZIP_STORED)   # .npz is compressed already
                    z.writestr(flaw_file(flaw.id), packaged.model_dump_json())
                    if packaged.preset_id and packaged.preset_id not in preset_ids:
                        preset_ids.append(packaged.preset_id)
                manifest = FlawManifest(format_version=PACKAGE_FORMAT, kind='flaw', history=history, origin=origin,
                                        flaw_ids=[f.id for f in flaws], batch=batch,
                                        presets=[self.fatigue_presets.get(p) for p in preset_ids])
                z.writestr(MANIFEST, manifest.model_dump_json(indent=1))
            os.replace(tmp, target)
        finally:
            tmp.unlink(missing_ok=True)
        report(1.0, 'written')
        return target

    def _flaw(self, flaw: Flaw, history: History) -> PackagedFlaw:
        assessments = self.fatigue_assessments.for_flaw(flaw.id)
        return PackagedFlaw(
            flaw=flaw,
            inputs=self.flaws.inputs(flaw.id),
            preset_id=self.flaws.inputs_preset_id(flaw.id),
            assessments=assessments if history == 'full' else assessments[-1:],
            v1_results=self.v1_imports.fatigue_results(flaw.id),
        )


@dataclass(frozen=True)
class OpenedFlawPackage:
    """A .flaw checked and ready to read: its manifest, its flaws, and histograms' bins on request."""
    path: Path
    manifest: FlawManifest
    flaws: Dict[str, PackagedFlaw]

    def histogram(self, fingerprint: str) -> HistogramData:
        with zipfile.ZipFile(self.path) as z:
            return _bins(z.read(histogram_member(fingerprint)))


def read_flaw_manifest(path: Path) -> FlawManifest:
    """A .flaw's manifest, for one opened and checked before (read_flaw_package)."""
    with zipfile.ZipFile(path) as z:
        return FlawManifest.model_validate(_json(z, MANIFEST, Path(path).name))


def read_packaged_flaw(path: Path, flaw_id: str) -> PackagedFlaw:
    """One flaw's record from a .flaw opened and checked before."""
    with zipfile.ZipFile(path) as z:
        return PackagedFlaw.model_validate(_json(z, flaw_file(flaw_id), Path(path).name))


def read_flaw_package(path: Path, report: Report = lambda fraction, stage: None, check_histograms: bool = True,
                      name: Optional[str] = None) -> OpenedFlawPackage:
    """
    Open and check a .flaw: UnreadablePackage (or PackageTooNew, DamagedPackage)
    with the reason if it can't be, naming it `name`, else by its file.
    """
    path = Path(path)
    label = name or path.name
    with open_package_zip(path, label) as z:
        raw = package_header(z, label, 'flaw')
        try:
            manifest = FlawManifest.model_validate(raw)
        except ValidationError as e:
            raise DamagedPackage(f'{label} has a manifest this Tower cannot read: {_first(e)}') from None
        if len(set(manifest.flaw_ids)) != len(manifest.flaw_ids):
            raise DamagedPackage(f'{label} lists a flaw twice')
        if manifest.batch is not None and not set(manifest.batch.flaw_ids) <= set(manifest.flaw_ids):
            raise DamagedPackage(f"{label}: its batch lists a flaw the package doesn't carry")
        presets = {p.id for p in manifest.presets}
        flaws: Dict[str, PackagedFlaw] = {}
        checked = set()
        for i, flaw_id in enumerate(manifest.flaw_ids):
            report(i / max(1, len(manifest.flaw_ids)), flaw_id)
            try:
                flaw = PackagedFlaw.model_validate(_json(z, flaw_file(flaw_id), label))
            except ValidationError as e:
                raise DamagedPackage(f'{label}: flaw {flaw_id} cannot be read: {_first(e)}') from None
            if flaw.flaw.id != flaw_id or any(a.flaw_id != flaw_id for a in flaw.assessments + flaw.v1_results):
                raise DamagedPackage(f'{label}: flaw {flaw_id} is filed under another id')
            if flaw.preset_id is not None and flaw.preset_id not in presets:
                raise DamagedPackage(f"{label}: {flaw.flaw.name}'s preset isn't in the package")
            for h in flaw.histograms():
                if not check_histograms or h.fingerprint in checked:
                    continue
                member = histogram_member(h.fingerprint)
                if member not in z.NameToInfo:
                    raise DamagedPackage(f"{label}: {flaw.flaw.name}'s stress histogram ({h.water_depth_ft:g} ft, "
                                         f'zone {h.zone}) is missing')
                try:
                    data = _bins(z.read(member))
                except Exception as e:
                    raise DamagedPackage(f"{label}: {flaw.flaw.name}'s stress histogram cannot be read ({e})") from None
                if data.fingerprint != h.fingerprint or len(data.stress_ranges_mpa) != h.bins:
                    raise DamagedPackage(f"{label}: {flaw.flaw.name}'s stress histogram ({h.water_depth_ft:g} ft, "
                                         f"zone {h.zone}) doesn't match its fingerprint, so the package was changed "
                                         'or damaged after it was written')
                checked.add(h.fingerprint)
            flaws[flaw_id] = flaw
    report(1.0, 'checked')
    return OpenedFlawPackage(path=path, manifest=manifest, flaws=flaws)


def _bins(raw: bytes) -> HistogramData:
    with np.load(io.BytesIO(raw)) as f:
        return HistogramData.build(f['stress_ranges_mpa'], f['cycle_counts'])
