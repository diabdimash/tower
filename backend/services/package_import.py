# backend/services/package_import.py
"""
Opening a package (M7, ADR 0009). A package sent to this machine is saved as
received/<id>.corr in the data folder and checked by an 'open_package' job
(services/packages.py read_package: the format, and every packed readings
version against its fingerprint); the job then works out what importing it
would do here and keeps that preview beside it. Nothing is imported by
opening: the import (copies, or a merge) is asked for separately and works
the preview out again, as this machine may have changed meanwhile.

A .flaw is received the same way, kept under the same name whatever its
kind; the job finds what the package carries and hands a .flaw to
services/flaw_package_import.py (M8 slice 10), whose preview it keeps.

Received packages are there to be imported, not kept: they go after a day.
"""

import shutil
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import BinaryIO, Dict, List, Optional, Set

from backend.domain.assessment import AssessmentInputs
from backend.domain.package import PackagedScan
from backend.domain.package_import import ImportFailure, ImportOrder, ImportRun
from backend.domain.scan import ReadingsVersion
from backend.domain.v1_import import V1Scan
from backend.domain.package_preview import (BatchPreview, BatchRef, FlawPackagePreview, InputDifference, PackagePreview,
                                            PresetPreview, ReadingsRelation, ReceivedPackage, ScanPreview)
from backend.services.packages import OpenedPackage, Report, package_kind, read_manifest, read_package, read_scan
from backend.services.v1_packages import convert_v1_package, v1_format
from backend.store.batches import BatchNotFound
from backend.store.jobs import JobNotFound
from backend.store.presets import PresetNotFound

OPEN_JOB = 'open_package'
IMPORT_JOB = 'import_package'
KEY = 'package'
KEEP_RECEIVED_SECONDS = 24 * 3600
_IDS = uuid.UUID('6d7f1c64-0b0e-4f55-9d2b-7c2a6f0e2f11')   # copies' ids: uuid5 of the import's token and the package's id


class PackageNotReady(Exception):
    """The package is still being checked, or couldn't be opened; nothing is imported."""


class PackageImportService:
    def __init__(self, scans, assessments, batches, presets, v1_imports, jobs, folder: Path):
        self.scans = scans
        self.assessments = assessments   # the AssessmentStore
        self.batches = batches
        self.presets = presets
        self.v1_imports = v1_imports
        self.jobs = jobs
        self.folder = Path(folder)
        self.flaws = None   # the FlawPackageImportService, for a .flaw (set when the backend is assembled)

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
        return self.folder / f'{received_id}.corr'   # a .flaw too: what it carries is read from its manifest

    def flaw_preview_path(self, received_id: str) -> Path:
        return self.folder / f'{received_id}.flaw-preview.json'

    def _preview_path(self, received_id: str) -> Path:
        return self.folder / f'{received_id}.preview.json'

    def status(self, received_id: str) -> ReceivedPackage:
        job = self.jobs.get(received_id)
        if job.kind != OPEN_JOB:
            raise JobNotFound(f'{received_id} is not a package received here')
        item = self.jobs.items(received_id)[0]
        base = dict(id=received_id, filename=job.name or 'package.corr')
        if item.state == 'done':
            if self.flaw_preview_path(received_id).exists():
                return ReceivedPackage(**base, state='ready', kind='flaw', flaw_preview=FlawPackagePreview.model_validate_json(
                    self.flaw_preview_path(received_id).read_text(encoding='utf-8')))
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
        path = self.path(received_id)
        if package_kind(path) == 'flaw':
            return self.flaws.open(received_id, report)
        if v1_format(path) is not None:   # v1's: read by the v1 import's rules into a v2 package, then as any other
            report(0.0, "Reading v1's package")
            converted = path.with_name(f'{path.stem}.v2.tmp')
            convert_v1_package(path, converted, job.name or path.name, self.presets.list(), self.batches.from_v1_named)
            converted.replace(path)
        opened = read_package(self.path(received_id), report=lambda f, s: report(0.6 * f, 'Checking the readings'),
                              name=job.name)
        preview = self.preview(opened, job.name or opened.path.name,
                               report=lambda f, s: report(0.6 + 0.4 * f, 'Comparing with this machine'))
        self._preview_path(received_id).write_text(preview.model_dump_json(), encoding='utf-8')
        return 'checked'

    # ---- importing ----

    def start(self, received_id: str, order: ImportOrder) -> ImportRun:
        """
        Queue importing a checked package; the caller runs the job, one item per
        scan. Presets and the batch are settled now, and so is what happens to
        each scan - a copy's new id, or what a merge takes - so an item run again
        does the same and finds its work done.
        """
        received = self.status(received_id)
        if received.state != 'ready':
            raise PackageNotReady(f'{received.filename} is still being checked' if received.state == 'working'
                                  else f'{received.filename} could not be opened: {received.error}')
        if received.kind != 'corr':
            raise PackageNotReady(f'{received.filename} is a fatigue package: import it as flaws')
        path = self.path(received_id)
        manifest = read_manifest(path)
        came_from = Path(received.filename).stem
        for preset in manifest.presets:
            if not self._has_preset(preset.id):   # one here already stays as it is, edits and all
                self.presets.add(preset, came_from=came_from)
        params = {'received_id': received_id, 'mode': order.mode, 'batch_id': None, 'positions': {}}
        if order.mode == 'copy':
            token = uuid.uuid4().hex
            params['ids'] = {i: uuid.uuid5(_IDS, f'{token}/{i}').hex for i in manifest.scan_ids}
            if manifest.batch is not None:
                params['batch_id'] = self.batches.add(
                    _free_name(manifest.batch.name, {b.name for b in self.batches.list()}), manifest.batch.description).id
                params['positions'] = {params['ids'][i]: n for n, i in enumerate(manifest.batch.scan_ids)}
        else:
            # the preview again: this machine may have changed since the package was opened
            preview = self.preview(read_package(path, check_readings=False), received.filename)
            params['ids'] = {i: i for i in manifest.scan_ids}
            params['decisions'] = {s.scan_id: self._decision(s, order) for s in preview.scans}
            if manifest.batch is not None:
                params['batch_id'], params['positions'] = self._merge_batch(manifest.batch, order)
        job = self.jobs.create(IMPORT_JOB, manifest.scan_ids, name=received.filename, params=params)
        return self.import_status(job.id)

    @staticmethod
    def _decision(scan: ScanPreview, order: ImportOrder) -> Dict[str, bool]:
        """What a merge takes for one scan here: the package's current readings, its inputs."""
        if not scan.here:
            return {'new': True, 'current': True, 'inputs': True}
        chosen_inputs = order.inputs_from_package is None or scan.scan_id in order.inputs_from_package
        return {
            'new': False,
            'current': scan.readings == 'theirs_newer'
                       or (scan.readings == 'both_changed' and scan.scan_id in order.current_from_package),
            'inputs': scan.inputs_in_package and (not scan.inputs_here or (bool(scan.inputs) and chosen_inputs)),
        }

    def _merge_batch(self, shared, order: ImportOrder):
        """
        Settle the batch now (made here with the package's id and name if it isn't
        here) and give each of its scans its place; the scans not here yet are put
        there as they are made.
        """
        try:
            self.batches.get(shared.id)
            ours = self.batches.scan_ids(shared.id)
            here = True
        except BatchNotFound:
            self.batches.add(shared.name, shared.description, batch_id=shared.id)
            ours, here = [], False
        elsewhere = {i: b for i, b in self.batches.batch_of(shared.scan_ids).items() if b != shared.id}
        if here and order.batch == 'as_package':
            final = list(shared.scan_ids)
            self.batches.remove_scans(shared.id, [i for i in ours if i not in final])
            self.batches.move_scans(shared.id, [i for i in final if i in elsewhere])
        else:
            joining = [i for i in shared.scan_ids if i not in elsewhere]   # one in another batch here stays there
            if here and order.batch == 'package_order':
                final = joining + [i for i in ours if i not in joining]
            else:
                final = ours + [i for i in joining if i not in ours]
        positions = {i: n for n, i in enumerate(final)}
        self.batches.set_order(shared.id, final)
        return shared.id, positions

    def import_status(self, job_id: str) -> ImportRun:
        job = self.jobs.get(job_id)
        if job.kind != IMPORT_JOB:
            raise JobNotFound(f'{job_id} is not a package import')
        params = self.jobs.store.params(job_id)
        items = self.jobs.items(job_id)
        failures = [ImportFailure(scan_id=i.key, name=self._name(params['received_id'], i.key),
                                  error=_message(i.error or 'cancelled'))
                    for i in items if i.state in ('failed', 'cancelled')]
        working = job.state in ('queued', 'running') or any(i.state == 'pending' for i in items)
        return ImportRun(job_id=job_id, received_id=params['received_id'], mode=params['mode'],
                         state='working' if working else 'finished', total=len(items),
                         done=sum(i.state == 'done' for i in items), failures=failures, batch_id=params['batch_id'],
                         scan_ids=[params['ids'][i.key] for i in items if i.state == 'done'])

    def import_scan(self, job_id: str, scan_id: str) -> str:
        """The job's task: one of the package's scans, copied or merged here. Safe to run again. Gives its id here."""
        params = self.jobs.store.params(job_id)
        path = self.path(params['received_id'])
        here_id = params['ids'][scan_id]
        origin = read_manifest(path).origin.model_copy(update={'package': self.jobs.get(job_id).name})
        packaged = read_scan(path, scan_id)
        readings = OpenedPackage(path=path, manifest=None, scans={})
        decision = params.get('decisions', {}).get(scan_id, {'new': True, 'current': True, 'inputs': True})
        received = [(ReadingsVersion(**v.model_dump(exclude={'packed', 'origin'}), origin=v.origin or origin), v)
                    for v in packaged.versions if v.packed]
        if not self.scans.exists(here_id):
            self.scans.add_received(here_id, packaged.scan.name, packaged.scan.source_filename,
                                    [(r, readings.grid(scan_id, v.fingerprint)) for r, v in received])
        elif not decision['new']:
            known = {v.fingerprint for v in self.scans.versions(here_id)}
            self.scans.add_versions(here_id, [(r, readings.grid(scan_id, v.fingerprint))
                                              for r, v in received if v.fingerprint not in known])
            if decision['current'] and self.scans.get(here_id).fingerprint != packaged.scan.fingerprint:
                self.scans.set_current(here_id, packaged.scan.fingerprint)
        if packaged.inputs is not None and (self.scans.inputs(here_id) is None or
                                            (decision['inputs'] and not decision['new'])):
            preset_id = packaged.preset_id if packaged.preset_id and self._has_preset(packaged.preset_id) else None
            if self.scans.inputs(here_id) != packaged.inputs or self.scans.inputs_preset_id(here_id) != preset_id:
                self.scans.change_inputs(here_id, lambda _inputs, _preset: (packaged.inputs, preset_id))
        for shared in packaged.assessments:
            assessment_id = (shared.assessment.id if params['mode'] == 'merge'
                             else uuid.uuid5(_IDS, f'{here_id}/{shared.assessment.id}').hex)
            if not self.assessments.exists(assessment_id):
                self.assessments.save(shared.assessment.model_copy(update={
                    'id': assessment_id, 'scan_id': here_id, 'origin': shared.assessment.origin or origin}),
                    shared.windows)
        self.v1_imports.add_results([r if params['mode'] == 'merge' else r.model_copy(update={
            'id': uuid.uuid5(_IDS, f'{here_id}/{r.id}').hex, 'scan_id': here_id}) for r in packaged.v1_results])
        if packaged.v1_dataset_id is not None:   # from a v1 package: where it came from in v1, with its notes
            self.v1_imports.add_source(V1Scan(scan_id=here_id, v1_dataset_id=packaged.v1_dataset_id, v1_session_ids=[],
                                              v1_batch_items=[], imported_at=datetime.now(timezone.utc),
                                              notes=packaged.notes))
        if params['batch_id'] is not None and here_id in params['positions']:
            self.batches.add_scan(params['batch_id'], here_id, params['positions'][here_id])
        return here_id

    def _name(self, received_id: str, scan_id: str) -> str:
        try:
            return read_scan(self.path(received_id), scan_id).scan.name
        except Exception:   # the package is gone (a day on) or damaged: its id will do
            return scan_id

    def _has_preset(self, preset_id: str) -> bool:
        try:
            self.presets.get(preset_id)
            return True
        except PresetNotFound:
            return False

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
            new_scans=sum(not s.here for s in scans), scans_here=sum(s.here for s in scans), v1_format=m.v1_format)

    def _scan(self, packaged: PackagedScan) -> ScanPreview:
        scan_id = packaged.scan.id
        packed = {v.fingerprint for v in packaged.versions if v.packed}
        theirs_assessments = {a.assessment.id for a in packaged.assessments}
        theirs_v1 = {r.id for r in packaged.v1_results}
        if not self.scans.exists(scan_id):
            return ScanPreview(scan_id=scan_id, name=packaged.scan.name, here=False, versions_to_add=len(packed),
                               assessments_to_add=len(theirs_assessments), v1_results_to_add=len(theirs_v1),
                               inputs_in_package=packaged.inputs is not None, inputs_here=False, notes=packaged.notes)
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
            inputs=input_differences(inputs_here, packaged.inputs), notes=packaged.notes)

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


def _free_name(name: str, taken: Set[str]) -> str:
    """The batch's name, or "<name> (copy)", "<name> (copy 2)" ... when a batch here has it."""
    found, n = name, 1
    while found in taken:
        found = f'{name} (copy{f" {n}" if n > 1 else ""})'
        n += 1
    return found


def _message(error: str) -> str:
    """A failed item's reason without the traceback or exception name."""
    first = error.splitlines()[0]
    name, _, rest = first.partition(': ')
    return rest if rest and name.isidentifier() else first
