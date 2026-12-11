# backend/services/flaw_package_import.py
"""
Opening a .flaw (ADR 0009; docs/package-format.md). A package
sent here is received as any other (services/package_import.py): saved in
the data folder and checked by the 'open_package' job, which hands a .flaw
here. Checking reads every histogram's bins against its fingerprint; the
preview then says which flaws are new here and which are here already, and
for those which inputs differ, whether the stress histogram differs, and
what the package would add. Nothing is imported by opening.

The import ('import_flaw_package', one item per flaw) follows the .corr's
rules, with the histogram where a scan has readings:

- copies are new flaws (and a new flaw batch) with new ids;
- a merge only adds - assessments and v1 results by id, each assessment with
  its origin and its histogram's bins - and takes the package's inputs and
  histogram only where chosen (by default every flaw whose differ). A flaw
  here with no inputs or histogram takes the package's;
- fatigue presets this machine lacks are added, a taken name becoming
  "<name> (from <package>)"; one here stays as it is;
- the flaw batch: add the missing flaws keeping this order, take the
  package's order, or take it as it is. A flaw in another flaw batch here
  stays there, but for the last.

Importing the same package twice changes nothing.
"""

import uuid
from pathlib import Path
from typing import Dict, List, Optional

from backend.domain.fatigue_assessment import FlawInputs
from backend.domain.flaw_package import PackagedFlaw
from backend.domain.package_import import FlawImportFailure, FlawImportOrder, FlawImportRun
from backend.domain.package_preview import (BatchRef, FlawBatchPreview, FlawPackagePreview, FlawPreview,
                                            InputDifference, PresetPreview)
from backend.services.flaw_packages import (OpenedFlawPackage, read_flaw_manifest, read_flaw_package,
                                            read_packaged_flaw)
from backend.jobs.runs import message
from backend.services.package_import import _IDS, PackageNotReady, _free_name
from backend.services.packages import Report
from backend.store.fatigue_presets import FatiguePresetNotFound
from backend.store.flaw_batches import FlawBatchNotFound
from backend.store.jobs import JobNotFound

FLAW_IMPORT_JOB = 'import_flaw_package'


class FlawPackageImportService:
    def __init__(self, received, flaws, fatigue_assessments, flaw_batches, fatigue_presets, v1_imports, jobs):
        self.received = received                 # the PackageImportService: where packages sent here are kept
        self.flaws = flaws
        self.fatigue_assessments = fatigue_assessments
        self.flaw_batches = flaw_batches
        self.fatigue_presets = fatigue_presets
        self.v1_imports = v1_imports
        self.jobs = jobs

    # ---- the open_package job, for a .flaw ----

    def open(self, received_id: str, report: Report = lambda fraction, stage: None) -> str:
        """Check the package and keep what importing it would do here. Safe to run twice."""
        job = self.jobs.get(received_id)
        opened = read_flaw_package(self.received.path(received_id), name=job.name,
                                   report=lambda f, s: report(0.6 * f, 'Checking the histograms'))
        preview = self.preview(opened, job.name or opened.path.name,
                               report=lambda f, s: report(0.6 + 0.4 * f, 'Comparing with this machine'))
        self.received.flaw_preview_path(received_id).write_text(preview.model_dump_json(), encoding='utf-8')
        return 'checked'

    # ---- importing ----

    def start(self, received_id: str, order: FlawImportOrder) -> FlawImportRun:
        """
        Queue importing a checked .flaw; the caller runs the job, one item per
        flaw. Presets and the flaw batch are settled now, and so is what happens
        to each flaw, so an item run again does the same and finds its work done.
        """
        received = self.received.status(received_id)
        if received.state != 'ready':
            raise PackageNotReady(f'{received.filename} is still being checked' if received.state == 'working'
                                  else f'{received.filename} could not be opened: {received.error}')
        if received.kind != 'flaw':
            raise PackageNotReady(f'{received.filename} is a corrosion package: import it as scans')
        path = self.received.path(received_id)
        manifest = read_flaw_manifest(path)
        came_from = Path(received.filename).stem
        for preset in manifest.presets:
            if not self._has_preset(preset.id):   # one here already stays as it is, edits and all
                self.fatigue_presets.add(preset, came_from=came_from)
        params = {'received_id': received_id, 'mode': order.mode, 'batch_id': None, 'positions': {}}
        if order.mode == 'copy':
            token = uuid.uuid4().hex
            params['ids'] = {i: uuid.uuid5(_IDS, f'{token}/{i}').hex for i in manifest.flaw_ids}
            if manifest.batch is not None:
                params['batch_id'] = self.flaw_batches.add(
                    _free_name(manifest.batch.name, {b.name for b in self.flaw_batches.list()}),
                    manifest.batch.description).id
                params['positions'] = {params['ids'][i]: n for n, i in enumerate(manifest.batch.flaw_ids)}
        else:
            # the preview again: this machine may have changed since the package was opened
            preview = self.preview(read_flaw_package(path, check_histograms=False), received.filename)
            params['ids'] = {i: i for i in manifest.flaw_ids}
            params['decisions'] = {f.flaw_id: _decision(f, order) for f in preview.flaws}
            if manifest.batch is not None:
                params['batch_id'], params['positions'] = self._merge_batch(manifest.batch, order)
        job = self.jobs.create(FLAW_IMPORT_JOB, manifest.flaw_ids, name=received.filename, params=params)
        return self.import_status(job.id)

    def _merge_batch(self, shared, order: FlawImportOrder):
        """
        Settle the flaw batch now (made here with the package's id and name if
        it isn't here) and give each of its flaws its place; the flaws not here
        yet are put there as they are made.
        """
        try:
            self.flaw_batches.get(shared.id)
            ours = self.flaw_batches.flaw_ids(shared.id)
            here = True
        except FlawBatchNotFound:
            self.flaw_batches.add(shared.name, shared.description, batch_id=shared.id,
                                  created_at=shared.created_at.isoformat())
            ours, here = [], False
        memberships = self.flaw_batches.memberships()
        elsewhere = {i for i in shared.flaw_ids if memberships.get(i) not in (None, shared.id)}
        if here and order.batch == 'as_package':
            final = list(shared.flaw_ids)   # those elsewhere move in as they are imported
            for flaw_id in ours:
                if flaw_id not in final:
                    self.flaw_batches.remove_flaw(flaw_id)
        else:
            joining = [i for i in shared.flaw_ids if i not in elsewhere]   # one in another flaw batch here stays there
            if here and order.batch == 'package_order':
                final = joining + [i for i in ours if i not in joining]
            else:
                final = ours + [i for i in joining if i not in ours]
        positions = {i: n for n, i in enumerate(final)}
        self.flaw_batches.set_positions(shared.id, positions)
        return shared.id, positions

    def import_status(self, job_id: str) -> FlawImportRun:
        job = self.jobs.get(job_id)
        if job.kind != FLAW_IMPORT_JOB:
            raise JobNotFound(f'{job_id} is not a flaw package import')
        params = self.jobs.store.params(job_id)
        items = self.jobs.items(job_id)
        failures = [FlawImportFailure(flaw_id=i.key, name=self._name(params['received_id'], i.key),
                                      error=message(i.error or 'cancelled'))
                    for i in items if i.state in ('failed', 'cancelled')]
        working = job.state in ('queued', 'running') or any(i.state == 'pending' for i in items)
        return FlawImportRun(job_id=job_id, received_id=params['received_id'], mode=params['mode'],
                             state='working' if working else 'finished', total=len(items),
                             done=sum(i.state == 'done' for i in items), failures=failures,
                             batch_id=params['batch_id'],
                             flaw_ids=[params['ids'][i.key] for i in items if i.state == 'done'])

    def import_flaw(self, job_id: str, flaw_id: str) -> str:
        """The job's task: one of the package's flaws, copied or merged here. Safe to run again. Gives its id here."""
        params = self.jobs.store.params(job_id)
        path = self.received.path(params['received_id'])
        opened = OpenedFlawPackage(path=path, manifest=None, flaws={})
        here_id = params['ids'][flaw_id]
        origin = read_flaw_manifest(path).origin.model_copy(update={'package': self.jobs.get(job_id).name})
        packaged = read_packaged_flaw(path, flaw_id)
        decision = params.get('decisions', {}).get(flaw_id, {'new': True, 'histogram': True, 'inputs': True})
        if not self.flaws.exists(here_id):
            self.flaws.add(packaged.flaw.name, flaw_id=here_id,
                           created_at=packaged.flaw.created_at.isoformat() if params['mode'] == 'merge' else None)
        histogram = packaged.flaw.histogram
        if histogram is not None and (self.flaws.get(here_id).histogram is None or
                                      (decision['histogram'] and not decision['new'])):
            if self.flaws.get(here_id).histogram != histogram:
                self.flaws.set_histogram(here_id, histogram, opened.histogram(histogram.fingerprint))
        if packaged.inputs is not None and (self.flaws.inputs(here_id) is None or
                                            (decision['inputs'] and not decision['new'])):
            preset_id = packaged.preset_id if packaged.preset_id and self._has_preset(packaged.preset_id) else None
            if self.flaws.inputs(here_id) != packaged.inputs or self.flaws.inputs_preset_id(here_id) != preset_id:
                self.flaws.change_inputs(here_id, lambda _inputs, _preset: (packaged.inputs, preset_id))
        for shared in packaged.assessments:
            assessment_id = (shared.id if params['mode'] == 'merge'
                             else uuid.uuid5(_IDS, f'{here_id}/{shared.id}').hex)
            if not self.fatigue_assessments.exists(assessment_id):
                self.flaws.save_histogram(opened.histogram(shared.histogram.fingerprint))   # its bins, for its charts
                self.fatigue_assessments.save(shared.model_copy(update={
                    'id': assessment_id, 'flaw_id': here_id, 'origin': shared.origin or origin}))
        self.v1_imports.add_fatigue_results([r if params['mode'] == 'merge' else r.model_copy(update={
            'id': uuid.uuid5(_IDS, f'{here_id}/{r.id}').hex, 'flaw_id': here_id}) for r in packaged.v1_results])
        if params['batch_id'] is not None and here_id in params['positions']:
            self.flaw_batches.add_flaw(params['batch_id'], here_id, params['positions'][here_id])
        return here_id

    def _name(self, received_id: str, flaw_id: str) -> str:
        try:
            return read_packaged_flaw(self.received.path(received_id), flaw_id).flaw.name
        except Exception:   # the package is gone (a day on) or damaged: its id will do
            return flaw_id

    def _has_preset(self, preset_id: str) -> bool:
        try:
            self.fatigue_presets.get(preset_id)
            return True
        except FatiguePresetNotFound:
            return False

    # ---- what importing it would do here ----

    def preview(self, opened: OpenedFlawPackage, filename: str,
                report: Report = lambda fraction, stage: None) -> FlawPackagePreview:
        m = opened.manifest
        memberships = self.flaw_batches.memberships()
        batch_names = {b.id: b.name for b in self.flaw_batches.list()}
        flaws = []
        for n, flaw_id in enumerate(m.flaw_ids):
            report(n / max(1, len(m.flaw_ids)), flaw_id)
            flaws.append(self._flaw(opened.flaws[flaw_id], memberships, batch_names))
        return FlawPackagePreview(
            filename=filename, size_bytes=opened.path.stat().st_size, origin=m.origin, history=m.history,
            flaws=flaws, batch=self._batch(opened), presets=[self._preset(p.id, p.name) for p in m.presets],
            new_flaws=sum(not f.here for f in flaws), flaws_here=sum(f.here for f in flaws))

    def _flaw(self, packaged: PackagedFlaw, memberships: Dict[str, str], batch_names: Dict[str, str]) -> FlawPreview:
        flaw_id = packaged.flaw.id
        theirs_assessments = {a.id for a in packaged.assessments}
        theirs_v1 = {r.id for r in packaged.v1_results}
        theirs_histogram = packaged.flaw.histogram
        if not self.flaws.exists(flaw_id):
            return FlawPreview(flaw_id=flaw_id, name=packaged.flaw.name, here=False,
                               histogram_package=theirs_histogram, assessments_to_add=len(theirs_assessments),
                               v1_results_to_add=len(theirs_v1), inputs_in_package=packaged.inputs is not None,
                               inputs_here=False)
        flaw = self.flaws.get(flaw_id)
        inputs_here = self.flaws.inputs(flaw_id)
        batch_id = memberships.get(flaw_id)
        return FlawPreview(
            flaw_id=flaw_id, name=packaged.flaw.name, here=True, name_here=flaw.name,
            here_batch=BatchRef(id=batch_id, name=batch_names[batch_id]) if batch_id else None,
            histogram_package=theirs_histogram, histogram_here=flaw.histogram,
            histogram_differs=(theirs_histogram is not None and flaw.histogram is not None
                               and theirs_histogram.fingerprint != flaw.histogram.fingerprint),
            assessments_to_add=len(theirs_assessments - {a.id for a in self.fatigue_assessments.for_flaw(flaw_id)}),
            v1_results_to_add=len(theirs_v1 - {r.id for r in self.v1_imports.fatigue_results(flaw_id)}),
            inputs_in_package=packaged.inputs is not None, inputs_here=inputs_here is not None,
            inputs=flaw_input_differences(inputs_here, packaged.inputs))

    def _batch(self, opened: OpenedFlawPackage) -> Optional[FlawBatchPreview]:
        shared = opened.manifest.batch
        if shared is None:
            return None
        try:
            here = self.flaw_batches.get(shared.id)
        except FlawBatchNotFound:
            return FlawBatchPreview(id=shared.id, name=shared.name, here=False, flaws=len(shared.flaw_ids))
        ours = self.flaw_batches.flaw_ids(shared.id)
        theirs = shared.flaw_ids
        common = set(ours) & set(theirs)
        return FlawBatchPreview(
            id=shared.id, name=shared.name, here=True, here_name=here.name, flaws=len(theirs),
            missing_here=len(set(theirs) - set(ours)), only_here=len(set(ours) - set(theirs)),
            order_differs=[f for f in ours if f in common] != [f for f in theirs if f in common])

    def _preset(self, preset_id: str, name: str) -> PresetPreview:
        if self._has_preset(preset_id):
            return PresetPreview(id=preset_id, name=name, status='here')
        return PresetPreview(id=preset_id, name=name,
                             status='name_taken' if self.fatigue_presets.named(name) is not None else 'new')


def _decision(flaw: FlawPreview, order: FlawImportOrder) -> Dict[str, bool]:
    """What a merge takes for one flaw here: the package's histogram, its inputs."""
    if not flaw.here:
        return {'new': True, 'histogram': True, 'inputs': True}
    chosen = lambda ids: ids is None or flaw.flaw_id in ids
    return {
        'new': False,
        'histogram': flaw.histogram_package is not None and (
            flaw.histogram_here is None or (flaw.histogram_differs and chosen(order.histograms_from_package))),
        'inputs': flaw.inputs_in_package and (
            not flaw.inputs_here or (bool(flaw.inputs) and chosen(order.inputs_from_package))),
    }


def flaw_input_differences(here: Optional[FlawInputs], package: Optional[FlawInputs]) -> List[InputDifference]:
    """The inputs whose values differ, in the inputs' order; none unless both sides have inputs."""
    if here is None or package is None:
        return []
    ours, theirs = here.model_dump(mode='json'), package.model_dump(mode='json')
    return [InputDifference(name=k, here=ours[k], package=theirs[k]) for k in ours if ours[k] != theirs[k]]
