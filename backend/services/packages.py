# backend/services/packages.py
"""
Writing and reading packages (ADR 0009; the format is in
domain/package.py).

A package is written from what is stored, nothing recomputed: each scan's
readings versions by fingerprint (every one listed, each with the one it was
made from; `current` packs the current readings and those the newest
assessment was made from, `full` every version), its inputs and preset, its
assessments with their window rows (`current`: the newest), its v1 results,
the batch it was shared as, and the presets. It is written beside its target
and renamed, so a half-written package never carries the real name.

Reading one opens the zip, checks the manifest, and reads every packed
readings version once to check it against its fingerprint, so a damaged
package is refused before anything uses it. Readings are read again from
the file when wanted, never all held at once.
"""

import getpass
import io
import json
import os
import platform
import re
import uuid
import zipfile
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence

from pydantic import ValidationError

from backend.domain.package import (EXTENSIONS, PACKAGE_FORMAT, History, Origin, PackageKind, PackagedAssessment,
                                    PackagedBatch, PackagedScan, PackagedVersion, PackageManifest)
from backend.domain.scan import Scan, ScanGrid
from backend.store.migrations import current_version
from backend.store.scans import read_grid

MANIFEST = 'manifest.json'
Report = Callable[[float, str], None]
KIND_NAMES = {'corr': 'a corrosion package', 'flaw': 'a fatigue package'}


class UnreadablePackage(Exception):
    """The file isn't a package this app can open; the message says why."""


class PackageTooNew(UnreadablePackage):
    """The package was written by a newer Tower, in a format this one doesn't know."""


class DamagedPackage(UnreadablePackage):
    """Part of the package is missing or doesn't match its fingerprint."""


_ID = re.compile(r'[A-Za-z0-9_-]{1,64}')   # as ScanStore takes them


def scan_file(scan_id: str) -> str:
    return f'scans/{scan_id}/scan.json'


def readings_member(scan_id: str, fingerprint: str) -> str:
    return f'scans/{scan_id}/readings/{fingerprint}.parquet'


def this_machine() -> Dict[str, str]:
    try:
        user = getpass.getuser()
    except Exception:   # no user name in the environment
        user = 'unknown'
    return {'machine': platform.node() or os.environ.get('COMPUTERNAME', 'unknown'), 'user': user}


class PackageService:
    def __init__(self, db, scans, assessments, batches, presets, v1_imports, engine_version: str):
        self.db = db
        self.scans = scans
        self.assessments = assessments     # the AssessmentStore
        self.batches = batches
        self.presets = presets
        self.v1_imports = v1_imports
        self.engine_version = engine_version

    def write(self, target: Path, scans: Sequence[Scan], batch_id: Optional[str], history: History = 'current',
              report: Report = lambda fraction, stage: None) -> Path:
        """The scans (in this order) as a package at target; with batch_id, as that batch."""
        target = Path(target)
        origin = Origin(shared_at=datetime.now(timezone.utc), engine_version=self.engine_version,
                        schema_version=current_version(self.db), **this_machine())
        batch = None
        if batch_id is not None:
            found = self.batches.get(batch_id)
            batch = PackagedBatch(id=found.id, name=found.name, description=found.description,
                                  created_at=found.created_at, scan_ids=[s.id for s in scans])
        preset_ids: List[str] = []
        tmp = target.with_name(f'{target.name}.{uuid.uuid4().hex[:8]}.tmp')
        target.parent.mkdir(parents=True, exist_ok=True)
        try:
            with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as z:
                for i, scan in enumerate(scans):
                    report(i / max(1, len(scans)), f'Scan {i + 1} of {len(scans)}')
                    packaged = self._scan(scan, history)
                    for version in packaged.versions:
                        member = readings_member(scan.id, version.fingerprint)
                        if version.packed and member not in z.NameToInfo:   # an undo reuses a version's readings
                            z.write(self.scans.readings_file(scan.id, version.fingerprint), member,
                                    compress_type=zipfile.ZIP_STORED)   # parquet is compressed already
                    z.writestr(scan_file(scan.id), packaged.model_dump_json())
                    if packaged.preset_id and packaged.preset_id not in preset_ids:
                        preset_ids.append(packaged.preset_id)
                manifest = PackageManifest(format_version=PACKAGE_FORMAT, kind='corr', history=history,
                                           origin=origin, scan_ids=[s.id for s in scans], batch=batch,
                                           presets=[self.presets.get(p) for p in preset_ids])
                z.writestr(MANIFEST, manifest.model_dump_json(indent=1))
            os.replace(tmp, target)
        finally:
            tmp.unlink(missing_ok=True)
        report(1.0, 'written')
        return target

    def _scan(self, scan: Scan, history: History) -> PackagedScan:
        versions = self.scans.versions(scan.id)
        assessments = self.assessments.for_scan(scan.id)
        if history == 'full':
            chosen = assessments
            wanted = {v.fingerprint for v in versions}
        else:
            chosen = assessments[-1:]
            wanted = {scan.fingerprint} | {a.scan_fingerprint for a in chosen}
        # a version saved before ADR 0008 may have no file: it is listed, but not packed
        packed = {fp for fp in wanted if self.scans.readings_file(scan.id, fp).exists()}
        if scan.fingerprint not in packed:   # never a package without a scan's readings, as v1 wrote them
            raise FileNotFoundError(f"{scan.name}: its current readings are missing from the data folder, "
                                    'so it cannot be shared')
        return PackagedScan(
            scan=scan,
            versions=[PackagedVersion(**v.model_dump(), packed=v.fingerprint in packed) for v in versions],
            inputs=self.scans.inputs(scan.id),
            preset_id=self.scans.inputs_preset_id(scan.id),
            assessments=[PackagedAssessment(assessment=a, windows=self.assessments.windows(a.id),
                                            window_counts=self.assessments.window_counts(a.id)) for a in chosen],
            v1_results=self.v1_imports.results(scan.id),
        )


@dataclass(frozen=True)
class OpenedPackage:
    """A package checked and ready to read: its manifest, its scans, and their readings on request."""
    path: Path
    manifest: PackageManifest
    scans: Dict[str, PackagedScan]

    def grid(self, scan_id: str, fingerprint: str) -> ScanGrid:
        with zipfile.ZipFile(self.path) as z:
            return read_grid(io.BytesIO(z.read(readings_member(scan_id, fingerprint))))


def read_manifest(path: Path) -> PackageManifest:
    """A package's manifest, for one opened and checked before (read_package)."""
    with zipfile.ZipFile(path) as z:
        return PackageManifest.model_validate(_json(z, MANIFEST, Path(path).name))


def read_scan(path: Path, scan_id: str) -> PackagedScan:
    """One scan's record from a package opened and checked before."""
    with zipfile.ZipFile(path) as z:
        return PackagedScan.model_validate(_json(z, scan_file(scan_id), Path(path).name))


def read_package(path: Path, report: Report = lambda fraction, stage: None, check_readings: bool = True,
                 name: Optional[str] = None) -> OpenedPackage:
    """
    Open and check a package: UnreadablePackage (or PackageTooNew, DamagedPackage)
    with the reason if it can't be, naming it `name` (the name it was sent under), else by its file.
    """
    path = Path(path)
    label = name or path.name
    with open_package_zip(path, label) as z:
        raw = package_header(z, label, 'corr')
        try:
            manifest = PackageManifest.model_validate(raw)
        except ValidationError as e:
            raise DamagedPackage(f'{label} has a manifest this Tower cannot read: {_first(e)}') from None
        if len(set(manifest.scan_ids)) != len(manifest.scan_ids):
            raise DamagedPackage(f'{label} lists a scan twice')
        odd = [i for i in manifest.scan_ids if not _ID.fullmatch(i)]
        if odd:   # ids name folders on this machine (ScanStore), so only plain ones are taken
            raise DamagedPackage(f'{label} lists a scan id this Tower cannot take: {odd[0][:80]!r}')
        scans: Dict[str, PackagedScan] = {}
        for i, scan_id in enumerate(manifest.scan_ids):
            report(i / max(1, len(manifest.scan_ids)), scan_id)
            try:
                scan = PackagedScan.model_validate(_json(z, scan_file(scan_id), label))
            except ValidationError as e:
                raise DamagedPackage(f'{label}: scan {scan_id} cannot be read: {_first(e)}') from None
            if scan.scan.id != scan_id:
                raise DamagedPackage(f'{label}: scan {scan_id} is filed under another id')
            checked = set()
            for v in scan.versions:
                if not check_readings:   # opened and checked before: its records only
                    break
                if not _ID.fullmatch(v.fingerprint):
                    raise DamagedPackage(f"{label}: {scan.scan.name}'s readings version {v.number} has a malformed fingerprint")
                if not v.packed or v.fingerprint in checked:
                    continue
                member = readings_member(scan_id, v.fingerprint)
                if member not in z.NameToInfo:
                    raise DamagedPackage(f"{label}: {scan.scan.name}'s readings version {v.number} are missing")
                try:
                    grid = read_grid(io.BytesIO(z.read(member)))
                except Exception as e:
                    raise DamagedPackage(f"{label}: {scan.scan.name}'s readings version {v.number} "
                                         f'cannot be read ({e})') from None
                if grid.fingerprint != v.fingerprint:
                    raise DamagedPackage(f"{label}: {scan.scan.name}'s readings version {v.number} don't match "
                                         'their fingerprint, so the package was changed or damaged after it was written')
                checked.add(v.fingerprint)
            scans[scan_id] = scan
    report(1.0, 'checked')
    return OpenedPackage(path=path, manifest=manifest, scans=scans)


def open_package_zip(path: Path, label: str) -> zipfile.ZipFile:
    try:
        z = zipfile.ZipFile(path)
    except (zipfile.BadZipFile, OSError) as e:
        raise UnreadablePackage(f'{label} is not a package (not a zip file: {e})') from None
    try:
        check_sizes(z, label)
    except DamagedPackage:
        z.close()
        raise
    return z


# Members are read whole into memory, so their stated sizes are checked first (zipfile never inflates
# a member past its stated size). Tower's own packages compress about 20 to 1 at most; a zip bomb, 1000.
MAX_MEMBER_BYTES = 1 << 30
MAX_PACKAGE_BYTES = 16 << 30
MAX_RATIO = 200
RATIO_FROM_BYTES = 1 << 20   # small members can compress further without harm


def check_sizes(z: zipfile.ZipFile, label: str) -> None:
    total = 0
    for m in z.infolist():
        total += m.file_size
        if m.file_size > MAX_MEMBER_BYTES or (m.file_size > RATIO_FROM_BYTES
                                              and m.file_size > MAX_RATIO * max(1, m.compress_size)):
            raise DamagedPackage(f'{label}: {m.filename} unpacks to {m.file_size >> 20} MB, '
                                 f'far more than a package holds')
    if total > MAX_PACKAGE_BYTES:
        raise DamagedPackage(f'{label} unpacks to {total >> 30} GB, far more than a package holds')


def small_manifest(z: zipfile.ZipFile) -> bytes:
    """The manifest, read only when its stated size is a manifest's (before the package is checked)."""
    if z.getinfo(MANIFEST).file_size > RATIO_FROM_BYTES * 16:
        raise ValueError('the manifest is too large')
    return z.read(MANIFEST)


def package_header(z: zipfile.ZipFile, label: str, kind: PackageKind) -> Dict[str, Any]:
    """
    The manifest, as read, once its header says it is a package of this kind
    in a format this Tower reads; every kind of package is checked here first.
    """
    if MANIFEST not in z.NameToInfo:
        raise UnreadablePackage(f'{label} is not a package: it has no manifest')
    raw = _json(z, MANIFEST, label)
    version = raw.get('format_version') if isinstance(raw, dict) else None
    if not isinstance(version, int):
        raise UnreadablePackage(f'{label} is not a package: its manifest has no format version')
    if version > PACKAGE_FORMAT:
        raise PackageTooNew(f'{label} was written by a newer Tower (package format {version}; this one '
                            f'reads up to {PACKAGE_FORMAT}); update Tower to open it')
    if version < PACKAGE_FORMAT:   # only v1 wrote these, and only .corr
        if kind == 'corr':
            raise UnreadablePackage(f'{label} is a v1 package (format {version}), which v2 cannot open yet')
        raise UnreadablePackage(f'{label} is a v1 package (format {version}), not {KIND_NAMES[kind]}')
    found = raw.get('kind')
    if found not in KIND_NAMES:
        raise PackageTooNew(f'{label} is a kind of package this Tower does not know ({found}); update Tower to open it')
    if found != kind:   # opening a package reads its kind first (package_kind), so this is a reader's mistake
        raise UnreadablePackage(f'{label} is {KIND_NAMES[found]} ({EXTENSIONS[found]}), not {KIND_NAMES[kind]}')
    return raw


def package_kind(path: Path) -> Optional[str]:
    """What a v2 package says it carries ('corr', 'flaw'), before checking it; None when it doesn't say."""
    try:
        with zipfile.ZipFile(path) as z:
            return json.loads(small_manifest(z)).get('kind')
    except Exception:   # not a package at all, or v1's: reading it says why
        return None


def _json(z: zipfile.ZipFile, member: str, label: str):
    try:
        return json.loads(z.read(member))
    except KeyError:
        raise DamagedPackage(f'{label} is missing {member}') from None
    except (ValueError, zipfile.BadZipFile) as e:
        raise DamagedPackage(f'{label}: {member} cannot be read ({e})') from None


def _first(error: ValidationError) -> str:
    first = error.errors()[0]
    return f"{'.'.join(str(p) for p in first['loc'])}: {first['msg']}"
