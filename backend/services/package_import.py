# backend/services/package_import.py
"""
Opening a package (M7, ADR 0009). A package sent to this machine is saved as
received/<id>.corr in the data folder and checked by an 'open_package' job
(services/packages.py read_package: the format, and every packed readings
version against its fingerprint); the job then works out what importing it
would do here and keeps that preview beside it. Nothing is imported by
opening: the import (copies, or a merge) is asked for separately and works
the preview out again, as this machine may have changed meanwhile.

Received packages are there to be imported, not kept: they go after a day.
"""

import json
import shutil
import time
from pathlib import Path
from typing import BinaryIO, Dict, List, Optional, Set

from backend.domain.assessment import AssessmentInputs
from backend.domain.package import PackagedScan
from backend.domain.package_preview import (BatchPreview, BatchRef, InputDifference, PackagePreview, PresetPreview,
                                            ReadingsRelation, ReceivedPackage, ScanPreview)
from backend.services.packages import OpenedPackage, Report, read_package
from backend.store.batches import BatchNotFound
from backend.store.jobs import JobNotFound
from backend.store.presets import PresetNotFound

OPEN_JOB = 'open_package'
KEY = 'package'
KEEP_RECEIVED_SECONDS = 24 * 3600


class PackageImportService:
    def __init__(self, scans, assessments, batches, presets, v1_imports, jobs, folder: Path):
        self.scans = scans
        self.assessments = assessments   # the AssessmentStore
        self.batches = batches
        self.presets = presets
        self.v1_imports = v1_imports
        self.jobs = jobs
        self.folder = Path(folder)

    # ---- receiving ----

    def receive(self, stream: BinaryIO, filename: str) -> ReceivedPackage:
        """Save a package sent here and queue checking it; the caller runs the job. Follow it with status."""
        self.prune()
        job = self.jobs.create(OPEN_JOB, [KEY], name=Path(filename or 'package.corr').name)
        self.folder.mkdir(parents=True, exist_ok=True)
        with open(self.path(job.id), 'wb') as out:
            shutil.copyfileobj(stream, out, 1 << 20)   # streamed: a package can be hundreds of MB
        return self.status(job.id)

    def path(self, received_id: str) -> Path:
        return self.folder / f'{received_id}.corr'

    def _preview_path(self, received_id: str) -> Path:
        return self.folder / f'{received_id}.preview.json'

    def status(self, received_id: str) -> ReceivedPackage:
        job = self.jobs.get(received_id)
        if job.kind != OPEN_JOB:
            raise JobNotFound(f'{received_id} is not a package received here')
        item = self.jobs.items(received_id)[0]
        base = dict(id=received_id, filename=job.name or 'package.corr')
        if item.state == 'done':
            preview = PackagePreview.model_validate_json(self._preview_path(received_id).read_text(encoding='utf-8'))
            return ReceivedPackage(**base, state='ready', preview=preview)
        if item.state == 'pending' and job.state != 'cancelled':
            reported = next(iter(self.jobs.progress(received_id)), None)
            return ReceivedPackage(**base, state='working', progress=reported.fraction if reported else None,
                                   stage=reported.stage if reported else None)
        return ReceivedPackage(**base, state='failed', error=_message(item.error or 'cancelled'))

    def prune(self) -> None:
        if not self.folder.exists():
            return
        cutoff = time.time() - KEEP_RECEIVED_SECONDS
        for path in self.folder.iterdir():
            try:
                if path.stat().st_mtime < cutoff:
                    path.unlink()
            except OSError:
                pass   # being read right now; next time

    # ---- the job's task ----

    def open(self, received_id: str, report: Report = lambda fraction, stage: None) -> str:
        """Check the package and keep what importing it would do here. Safe to run twice."""
        job = self.jobs.get(received_id)
        opened = read_package(self.path(received_id), report=lambda f, s: report(0.6 * f, 'Checking the readings'))
        preview = self.preview(opened, job.name or opened.path.name,
                               report=lambda f, s: report(0.6 + 0.4 * f, 'Comparing with this machine'))
        self._preview_path(received_id).write_text(preview.model_dump_json(), encoding='utf-8')
        return 'checked'

    # ---- what importing it would do here ----

    def preview(self, opened: OpenedPackage, filename: str,
                report: Report = lambda fraction, stage: None) -> PackagePreview:
        m = opened.manifest
        scans = []
        for n, scan_id in enumerate(m.scan_ids):
            report(n / max(1, len(m.scan_ids)), scan_id)
            scans.append(self._scan(opened.scans[scan_id]))
        return PackagePreview(
            filename=filename, size_bytes=opened.path.stat().st_size, origin=m.origin, history=m.history,
            scans=scans, batch=self._batch(opened), presets=[self._preset(p.id, p.name) for p in m.presets],
            new_scans=sum(not s.here for s in scans), scans_here=sum(s.here for s in scans))

    def _scan(self, packaged: PackagedScan) -> ScanPreview:
        scan_id = packaged.scan.id
        packed = {v.fingerprint for v in packaged.versions if v.packed}
        theirs_assessments = {a.assessment.id for a in packaged.assessments}
        theirs_v1 = {r.id for r in packaged.v1_results}
        if not self.scans.exists(scan_id):
            return ScanPreview(scan_id=scan_id, name=packaged.scan.name, here=False, versions_to_add=len(packed),
                               assessments_to_add=len(theirs_assessments), v1_results_to_add=len(theirs_v1),
                               inputs_in_package=packaged.inputs is not None, inputs_here=False)
        scan = self.scans.get(scan_id)
        versions = self.scans.versions(scan_id)
        ours = {v.fingerprint for v in versions}
        inputs_here = self.scans.inputs(scan_id)
        here_batch = None
        if scan.batch_id is not None:
            here_batch = BatchRef(id=scan.batch_id, name=self.batches.get(scan.batch_id).name)
        return ScanPreview(
            scan_id=scan_id, name=packaged.scan.name, here=True, name_here=scan.name, here_batch=here_batch,
            readings=readings_relation(scan.fingerprint, versions, packaged),
            versions_to_add=len(packed - ours),
            assessments_to_add=len(theirs_assessments - {a.id for a in self.assessments.for_scan(scan_id)}),
            v1_results_to_add=len(theirs_v1 - {r.id for r in self.v1_imports.results(scan_id)}),
            inputs_in_package=packaged.inputs is not None, inputs_here=inputs_here is not None,
            inputs=input_differences(inputs_here, packaged.inputs))

    def _batch(self, opened: OpenedPackage) -> Optional[BatchPreview]:
        shared = opened.manifest.batch
        if shared is None:
            return None
        try:
            here = self.batches.get(shared.id)
        except BatchNotFound:
            return BatchPreview(id=shared.id, name=shared.name, here=False, scans=len(shared.scan_ids))
        ours = self.batches.scan_ids(shared.id)
        theirs = shared.scan_ids
        common = set(ours) & set(theirs)
        return BatchPreview(
            id=shared.id, name=shared.name, here=True, here_name=here.name, scans=len(theirs),
            missing_here=len(set(theirs) - set(ours)), only_here=len(set(ours) - set(theirs)),
            order_differs=[s for s in ours if s in common] != [s for s in theirs if s in common])

    def _preset(self, preset_id: str, name: str) -> PresetPreview:
        try:
            self.presets.get(preset_id)
            return PresetPreview(id=preset_id, name=name, status='here')
        except PresetNotFound:
            taken = any(p.name == name for p in self.presets.list())
            return PresetPreview(id=preset_id, name=name, status='name_taken' if taken else 'new')


def readings_relation(current_here: str, versions_here, packaged: PackagedScan) -> ReadingsRelation:
    """
    How the readings here stand against the package's, from the fingerprint
    each version was made from: whichever current one is an ancestor of the
    other is behind; neither, and both sides changed.
    """
    current_there = packaged.scan.fingerprint
    if current_here == current_there:
        return 'same'
    made_from: Dict[str, Set[str]] = {}
    for v in list(versions_here) + list(packaged.versions):
        if v.made_from:
            made_from.setdefault(v.fingerprint, set()).add(v.made_from)
    if current_here in _ancestors(current_there, made_from):
        return 'theirs_newer'
    if current_there in _ancestors(current_here, made_from):
        return 'ours_newer'
    return 'both_changed'


def _ancestors(fingerprint: str, made_from: Dict[str, Set[str]]) -> Set[str]:
    seen: Set[str] = set()
    todo = list(made_from.get(fingerprint, ()))
    while todo:
        f = todo.pop()
        if f not in seen:
            seen.add(f)
            todo.extend(made_from.get(f, ()))
    return seen


def input_differences(here: Optional[AssessmentInputs], package: Optional[AssessmentInputs]) -> List[InputDifference]:
    """The inputs whose values differ, in the inputs' order; none unless both sides have inputs."""
    if here is None or package is None:
        return []
    ours, theirs = here.model_dump(), package.model_dump()
    return [InputDifference(name=k, here=ours[k], package=theirs[k]) for k in ours if ours[k] != theirs[k]]


def _message(error: str) -> str:
    """A failed item's reason without the traceback or exception name."""
    first = error.splitlines()[0]
    name, _, rest = first.partition(': ')
    return rest if rest and name.isidentifier() else first
