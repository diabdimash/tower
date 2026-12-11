# backend/services/v1_import.py
"""
Import from a v1 data folder (ADR 0004), read-only on the v1 side.

plan() works out what will come across without writing anything. start()
adds v1's presets and batches, then returns a job with one item per scan and
one per fatigue session; a scan item copies the readings, sets the current
inputs, and keeps v1's results, a fatigue item makes a flaw with its inputs,
its stress histogram read from the session's source, and the result v1
showed. Importing again skips what is already imported, so an interrupted
import can be resumed or started over.
"""

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from backend.jobs.runs import message
from backend.domain.assessment import AssessmentInputs
from backend.domain.fatigue_assessment import FlawInputs
from backend.domain.fatigue_preset import FatiguePreset
from backend.domain.job import Job
from backend.domain.preset import Preset
from backend.domain.riser_presets import COLLAPSE_PRESSURE_PSI, RISER_MODELS
from backend.domain.v1_import import (V1_FATIGUE_RENAMES, ImportPlan, V1FatigueResult, V1Flaw, V1ImportedItem,
                                      V1ImportFailure, V1ImportOffer, V1ImportPart, V1ImportRun, V1Result, V1Scan,
                                      convert_fatigue_inputs, convert_inputs, flatten_v1_fatigue_inputs,
                                      known_inputs, v2_id)
from backend.store.jobs import STALE_AFTER, JobNotFound, is_live
from backend.services.fatigue import FatigueService
from backend.store.batches import BatchStore
from backend.store.fatigue_presets import FatiguePresetNotFound, FatiguePresetStore
from backend.store.histogram_sources import HistogramSourceStore, HistogramSourceTaken
from backend.store.flaw_batches import FlawBatchStore
from backend.store.flaws import FlawStore
from backend.store.histogram_source import HistogramUnavailable, read_histogram
from backend.store.presets import PresetNotFound, PresetStore
from backend.store.scans import ScanStore
from backend.store.v1_folder import NotAV1DataFolder, V1Folder, loads
from backend.store.v1_imports import V1ImportStore

IMPORT_JOB = 'import_v1'
FLAW_KEY = 'flaw:'   # job items for fatigue sessions; the others are v1 dataset ids

# v1 fatigue analysis columns that are about the run or its chart, not its result
_V1_FATIGUE_NOT_RESULTS = frozenset({'id', 'session_id', 'inputs_json', 'inputs_hash', 'history_json',
                                     'calculated_at', 'calculation_time_seconds'})


class V1FolderRefused(Exception):
    """The folder can't be brought in: not there, not v1's, this data folder, or unreadable."""


class V1ImportRunning(Exception):
    """An import from v1 is running already; follow it rather than start another."""


class V1ImportService:
    def __init__(self, data_root: Path, scans: ScanStore, batches: BatchStore, presets: PresetStore,
                 imports: V1ImportStore, jobs, flaws: FlawStore, flaw_batches: FlawBatchStore,
                 fatigue_presets: FatiguePresetStore, histogram_sources: HistogramSourceStore):
        self.data_root = Path(data_root)
        self.scans = scans
        self.batches = batches
        self.presets = presets
        self.imports = imports
        self.jobs = jobs
        self.flaws = flaws
        self.flaw_batches = flaw_batches
        self.fatigue_presets = fatigue_presets
        self.histogram_sources = histogram_sources

    def _folder(self, v1_root: Path) -> V1Folder:
        folder = V1Folder(v1_root)
        if folder.root == self.data_root.resolve():
            raise ValueError('the v1 folder is this v2 data folder')
        return folder

    # ------------------------------------------------------------ plan
    def plan(self, v1_root: Path) -> ImportPlan:
        folder = self._folder(v1_root)
        datasets = {d['id']: d for d in folder.datasets()}
        sessions = folder.sessions()
        items = folder.batch_items()

        order: List[str] = []   # batch scans first, in batch order, then standalone sessions
        for item in items:
            order.append(item['dataset_id'])
        in_batches = set(order)
        standalone = [s for s in sessions if s['dataset_id'] in datasets and s['dataset_id'] not in in_batches]
        order += [s['dataset_id'] for s in sorted(standalone, key=lambda s: (s['updated_at'] or '', s['id']))]
        order = list(dict.fromkeys(order))
        # each scan's name as import_scan gives it: its first batch item's file, else its latest session's name
        names: Dict[str, str] = {}
        for item in items:
            names.setdefault(item['dataset_id'], item['filename'])
        for s in sorted(sessions, key=lambda s: (s['updated_at'] or '', s['id']), reverse=True):
            names.setdefault(s['dataset_id'], s['name'])

        missing = [d for d in order if not folder.has_readings(d)]
        importable = [d for d in order if d not in set(missing)]
        presets, skipped = _v1_presets(folder)
        fatigue = folder.fatigue_sessions()
        fatigue_ids = [s['id'] for s in fatigue]
        fatigue_presets, fatigue_skipped = _v1_fatigue_presets(folder)
        return ImportPlan(
            v1_root=str(folder.root),
            dataset_ids=importable,
            already_imported=len(self.imports.imported(importable)),
            in_batches=len(in_batches - set(missing)),
            standalone=len({s['dataset_id'] for s in standalone} - set(missing)),
            batches=len(folder.batches()),
            presets=len(presets),
            preset_notes=skipped,
            missing_readings=[_label(datasets.get(d), d) for d in missing],
            unused_skipped=len(set(datasets) - set(order)),
            sessions_without_scan=[s['name'] for s in sessions if s['dataset_id'] not in datasets],
            fatigue_session_ids=fatigue_ids,
            flaws_already_imported=len(self.imports.flaws_imported(fatigue_ids)),
            flaw_batches=len(folder.fatigue_batches()),
            fatigue_presets=len(fatigue_presets),
            fatigue_preset_notes=fatigue_skipped,
            scan_names={d: names.get(d) or _label(datasets.get(d), d) for d in importable},
            flaw_names={s['id']: s['name'] for s in fatigue},
        )

    # ------------------------------------------------------------ offer
    def offer(self, v1_root: Path, usual: bool = False) -> V1ImportOffer:
        """What bringing in this folder would do, new and here already; or why it can't be. Writes nothing."""
        root = Path(v1_root)
        refused = lambda why: V1ImportOffer(folder=str(root), usual=usual, found=False, why_not=why)
        if not root.is_dir():
            return refused('there is no such folder')
        if root.resolve() == self.data_root.resolve():
            return refused('it is this v2 data folder')
        try:
            plan = self.plan(root)
            folder = self._folder(root)
            presets = _v1_presets(folder)[0]
            fatigue_presets = _v1_fatigue_presets(folder)[0]
            batches, flaw_batches = folder.batches(), folder.fatigue_batches()
        except NotAV1DataFolder:
            return refused("it isn't a v1 data folder: it has no metadata.db")
        except ValueError as e:
            return refused(str(e))
        except sqlite3.Error as e:
            return refused(f"v1's database there couldn't be read: {e}")

        def here(ids, have) -> int:
            return len(set(ids) & have)

        parts = [
            V1ImportPart(what='scans', count=len(plan.dataset_ids), here=plan.already_imported),
            V1ImportPart(what='batches', count=len(batches),
                         here=here((v2_id('batch', b['id']) for b in batches), {b.id for b in self.batches.list()})),
            V1ImportPart(what='presets', count=len(presets),
                         here=here((p.id for p, _ in presets), {p.id for p in self.presets.list()})),
            V1ImportPart(what='flaws', count=len(plan.fatigue_session_ids), here=plan.flaws_already_imported),
            V1ImportPart(what='flaw_batches', count=len(flaw_batches),
                         here=here((v2_id('flaw_batch', b['id']) for b in flaw_batches),
                                   {b.id for b in self.flaw_batches.list()})),
            V1ImportPart(what='fatigue_presets', count=len(fatigue_presets),
                         here=here((p.id for p, _ in fatigue_presets), {p.id for p in self.fatigue_presets.list()})),
        ]
        left_out = ([f'{name}: its readings file is gone' for name in plan.missing_readings]
                    + [f'{name}: its scan is gone from v1' for name in plan.sessions_without_scan]
                    + [n for n in plan.preset_notes + plan.fatigue_preset_notes if _left_out(n)])
        if plan.unused_skipped:
            left_out.append(f'{plan.unused_skipped} v1 scan{"s" if plan.unused_skipped != 1 else ""} '
                            'no session or batch uses')
        return V1ImportOffer(folder=plan.v1_root, usual=usual, found=True, parts=parts,
                             new=sum(p.count - p.here for p in parts), left_out=left_out,
                             notes=[n for n in plan.preset_notes + plan.fatigue_preset_notes if not _left_out(n)])

    def begin(self, v1_root: Path) -> V1ImportRun:
        """Start bringing in the folder (start()), once its offer says it can be and no other import runs."""
        offer = self.offer(v1_root)
        if not offer.found:
            raise V1FolderRefused(f"{offer.folder} can't be brought in: {offer.why_not}")
        now = datetime.now(timezone.utc)
        for job in self.jobs.store.by_kind(IMPORT_JOB, ['queued', 'running']):
            made = job.created_at if job.created_at.tzinfo else job.created_at.replace(tzinfo=timezone.utc)
            if is_live(job) or (job.state == 'queued' and now - made < STALE_AFTER):
                raise V1ImportRunning(f'an import from v1 is running already ({job.name})')
        return self.run(self.start(Path(offer.folder))[1].id)

    def run(self, job_id: str) -> V1ImportRun:
        """An import started with start(): how far it is, what came across and what failed, each named."""
        job = self.jobs.get(job_id)
        if job.kind != IMPORT_JOB:
            raise JobNotFound(f'{job_id} is not an import from v1')
        params = self.jobs.store.params(job_id)
        names, before = params.get('names', {}), set(params.get('already_here', []))
        items = self.jobs.items(job_id)

        def kind(key: str) -> str:
            return 'flaw' if key.startswith(FLAW_KEY) else 'scan'

        def id_here(key: str) -> str:
            return v2_id('flaw', key[len(FLAW_KEY):]) if key.startswith(FLAW_KEY) else v2_id('scan', key)

        working = job.state in ('queued', 'running') or any(i.state == 'pending' for i in items)
        return V1ImportRun(
            job_id=job_id, folder=params['v1_root'], state='working' if working else 'finished', total=len(items),
            done=sum(i.state == 'done' for i in items),
            came_across=[V1ImportedItem(kind=kind(i.key), id=i.result or id_here(i.key), name=names.get(i.key, i.key))
                         for i in items if i.state == 'done' and i.key not in before],
            already_here=sum(i.state == 'done' and i.key in before for i in items),
            failures=[V1ImportFailure(kind=kind(i.key), name=names.get(i.key, i.key),
                                      error=message(i.error or 'cancelled'))
                      for i in items if i.state in ('failed', 'cancelled')])

    # ------------------------------------------------------------ start
    def start(self, v1_root: Path) -> Tuple[ImportPlan, Job]:
        """Add v1's presets and batches now; the scans come across as the returned job runs."""
        plan = self.plan(v1_root)
        folder = self._folder(v1_root)
        for preset, v1_id in _v1_presets(folder)[0]:
            self.presets.add(preset, v1_id=v1_id)
        for batch in folder.batches():
            self.batches.add(batch['name'], batch['description'], batch_id=v2_id('batch', batch['id']),
                             created_at=batch['created_at'], v1_id=batch['id'])
        for preset, v1_id in _v1_fatigue_presets(folder)[0]:
            self.fatigue_presets.add(preset, v1_id=v1_id)
        for batch in folder.fatigue_batches():
            self.flaw_batches.add(batch['name'], batch['description'], batch_id=v2_id('flaw_batch', batch['id']),
                                  created_at=batch['created_at'], v1_id=batch['id'])
        keys = plan.dataset_ids + [FLAW_KEY + s for s in plan.fatigue_session_ids]
        names = {**plan.scan_names, **{FLAW_KEY + s: n for s, n in plan.flaw_names.items()}}
        already = (sorted(self.imports.imported(plan.dataset_ids))
                   + [FLAW_KEY + s for s in sorted(self.imports.flaws_imported(plan.fatigue_session_ids))])
        job = self.jobs.create(IMPORT_JOB, keys, name=f'Import from {plan.v1_root}',
                               params={'v1_root': plan.v1_root, 'names': names, 'already_here': already})
        return plan, job

    def import_item(self, v1_root: Path, key: str) -> str:
        """One job item: a fatigue session (FLAW_KEY + its id) or a dataset."""
        if key.startswith(FLAW_KEY):
            return self.import_flaw(v1_root, key[len(FLAW_KEY):])
        return self.import_scan(v1_root, key)

    def _has_preset(self, preset_id: str) -> bool:
        try:
            self.presets.get(preset_id)
            return True
        except PresetNotFound:
            return False

    # ------------------------------------------------------------ one flaw
    def import_flaw(self, v1_root: Path, session_id: str) -> str:
        """Bring one v1 fatigue session across as a flaw; safe to repeat. Returns the flaw id."""
        flaw_id = v2_id('flaw', session_id)
        if self.imports.flaws_imported([session_id]):
            return flaw_id
        folder = self._folder(v1_root)
        session = folder.fatigue_session(session_id)
        inputs, choice, notes = convert_fatigue_inputs(session)

        self.flaws.add(session['name'], flaw_id=flaw_id, created_at=session['created_at'])
        if inputs is not None:
            preset_id = self._fatigue_preset_link(folder, session.get('applied_preset_id'), notes)
            self.flaws.change_inputs(flaw_id, lambda _current, _old: (inputs, preset_id))
        # v1's snapshots from before the zone was recorded never match a session,
        # so v1 itself would read the histogram from the source again; so does this.
        if choice.source is None:
            notes.append('no stress histogram source was chosen in v1')
        else:
            try:
                data = read_histogram(Path(choice.source), choice.water_depth_ft, choice.zone)
                self.flaws.set_histogram(flaw_id, FatigueService.capture(
                    data, choice.source, choice.water_depth_ft, choice.zone, self._source_name(choice.source)), data)
            except HistogramUnavailable as e:
                notes.append(f'no stress histogram: {e}')

        result = None
        analysis = folder.fatigue_analysis(session['last_analysis_id'])
        if analysis is not None:
            v1_inputs = json.loads(analysis['inputs_json'] or '{}')
            result_inputs, result_choice, result_notes = convert_fatigue_inputs(flatten_v1_fatigue_inputs(v1_inputs),
                                                                                current=False)
            notes += [f'v1 result: {n}' for n in result_notes if n not in notes]
            result = V1FatigueResult(
                id=analysis['id'], flaw_id=flaw_id, made_at=analysis['calculated_at'] or None, v1_inputs=v1_inputs,
                inputs=result_inputs, histogram=result_choice,
                results={k: v for k, v in analysis.items() if k not in _V1_FATIGUE_NOT_RESULTS})

        batch = None
        if session['batch_id']:
            # its place as v1 lists the batch: v1 left every session's sort order empty, so by when it was made
            batch = (v2_id('flaw_batch', session['batch_id']), folder.fatigue_batch_order(session['batch_id']).index(session_id))
        self.imports.record_flaw(V1Flaw(flaw_id=flaw_id, v1_session_id=session_id,
                                        imported_at=datetime.now(timezone.utc), notes=list(dict.fromkeys(notes))),
                                 result, batch)
        return flaw_id

    def _fatigue_preset_link(self, folder: V1Folder, v1_preset_id: Optional[str], notes: List[str]) -> Optional[str]:
        """The imported fatigue preset v1 says the session's inputs were filled from, when it came across."""
        if not v1_preset_id:
            return None
        preset_id = v2_id('fatigue_preset', v1_preset_id)
        try:
            self.fatigue_presets.get(preset_id)
            return preset_id
        except FatiguePresetNotFound:
            names = {r['id']: r['name'] for r in folder.fatigue_presets()}
            notes.append(f'v1 says its inputs were filled from fatigue preset "{names.get(v1_preset_id, v1_preset_id)}", '
                         "which isn't here")
            return None

    def _source_name(self, folder: str) -> str:
        """The name the histogram folder is a source under here, added under its own name if it isn't one yet."""
        for _ in range(3):   # flaws are imported side by side: another may add it first
            found = self.histogram_sources.for_folder(folder)
            if found is not None:
                return found.name
            try:
                return self.histogram_sources.add(self.histogram_sources.free_name(Path(folder).name or folder),
                                                  folder).name
            except HistogramSourceTaken:
                continue
        raise HistogramSourceTaken(f'{folder} could not be added as a histogram source')

    # ------------------------------------------------------------ one scan
    def import_scan(self, v1_root: Path, dataset_id: str) -> str:
        """Bring one v1 dataset across as a scan; safe to repeat. Returns the scan id."""
        scan_id = v2_id('scan', dataset_id)
        if self.imports.imported([dataset_id]):
            return scan_id
        folder = self._folder(v1_root)
        dataset = folder.dataset(dataset_id)
        sessions = folder.sessions_for(dataset_id)
        items = folder.batch_items_for(dataset_id)
        notes: List[str] = []

        if len(sessions) > 1:
            notes.append(f'{len(sessions)} v1 sessions used these readings; the most recently changed, '
                         f'"{sessions[0]["name"]}", is the one compared with the batch item')
        name = items[0]['filename'] if items else sessions[0]['name']
        inputs, input_notes, raw = _current_inputs(items[0] if items else None, sessions[0] if sessions else None,
                                                   folder.latest_analysis_on(dataset_id))
        notes += input_notes
        preset_id = _filled_from(folder, raw, notes) if inputs is not None else None
        if preset_id is not None and not self._has_preset(preset_id):
            name = str(raw['config_display']).strip().removesuffix(' [Modified]')
            notes.append(f'v1 says its inputs were filled from preset "{name}", which was left out of the import '
                         '(its values are not valid in v2)')
            preset_id = None
        for item in items:
            if item['is_compressed']:
                notes.append(f"v1 dropped columns at import: {item['original_grid_size']} -> "
                             f"{item['compressed_grid_size']} (readings, row x column)")

        if not self.scans.exists(scan_id):   # added by an earlier, interrupted try
            self.scans.add(name, folder.grid(dataset_id), dataset['source_filename'], scan_id=scan_id)
        if inputs is not None:
            self.scans.change_inputs(scan_id, lambda _inputs, _preset: (inputs, preset_id))

        # What v1 showed: a batch item's last_analysis_id (a run in a session opened
        # from the item moves it to the session's result) and each session's latest
        # run. Also each item's latest tagged batch run, so the batch's own answer
        # is kept when a session run replaced it. Kept for the record that showed
        # it: v1 tags runs with session and item ids inconsistently, so where a run
        # was made can't be told.
        shown = ([('batch item', folder.analysis(i['last_analysis_id'])) for i in items]
                 + [('session', folder.latest_session_analysis(s['id'])) for s in sessions])
        also = [('batch item', folder.latest_batch_analysis(i['id'])) for i in items]
        results: Dict[str, V1Result] = {}
        for (kept_for, analysis), was_shown in [(a, True) for a in shown] + [(a, False) for a in also]:
            if analysis is not None and analysis['id'] not in results:
                results[analysis['id']] = _v1_result(scan_id, kept_for, analysis, was_shown, dataset, notes)

        self.imports.record(
            V1Scan(scan_id=scan_id, v1_dataset_id=dataset_id, v1_session_ids=[s['id'] for s in sessions],
                   v1_batch_items=[i['id'] for i in items], imported_at=datetime.now(timezone.utc),
                   notes=list(dict.fromkeys(notes))),
            list(results.values()),
            [(v2_id('batch', i['batch_session_id']), i['position']) for i in items])
        return scan_id


def _current_inputs(item: Optional[Dict[str, Any]], session: Optional[Dict[str, Any]],
                    newest_run: Optional[Dict[str, Any]]
                    ) -> Tuple[Optional[AssessmentInputs], List[str], Dict[str, Any]]:
    """
    v1 kept a batch scan's inputs twice, on the batch item and on a session
    opened from it, and the copies drift: every session save wrote both, but
    batch edits (bulk edit, presets, auto corrosion rate) wrote only the item.
    So the item's copy is current, unless the session was changed after the
    newest run on the scan to inputs that run didn't use - an edit made in the
    session since.
    """
    item_raw = loads(item['inputs']) if item else None
    session_raw = loads(session['current_inputs']) if session else None
    if item_raw is None and session_raw is None:
        return None, ['no inputs in v1'], {}
    if item_raw is None or session_raw is None:
        raw = item_raw if item_raw is not None else session_raw
        return (*convert_inputs(raw), raw)

    item_inputs, notes = convert_inputs(item_raw)
    session_inputs, session_notes = convert_inputs(session_raw)
    item_values = item_inputs.model_dump() if item_inputs else known_inputs(item_raw)[0]
    session_values = session_inputs.model_dump() if session_inputs else known_inputs(session_raw)[0]
    differ = sorted(k for k in set(item_values) | set(session_values)
                    if item_values.get(k) != session_values.get(k))
    if not differ:
        return item_inputs, notes, item_raw

    run_values = convert_inputs(loads(newest_run['inputs']) or {})[0] if newest_run else None
    edited_since = (newest_run is not None and (session['updated_at'] or '') > _run_time(newest_run)
                    and (run_values is None or run_values.model_dump() != session_values))
    chosen = 'session' if edited_since else 'batch item'
    why = ('the session was changed after the newest run' if edited_since
           else "v1's batch edits only ever updated the batch item")
    conflict = (f"v1's batch item and session inputs differ ({'; '.join(f'{k}: batch item {item_values.get(k)!r}, session {session_values.get(k)!r}' for k in differ)}); "
                f"the {chosen}'s are current because {why}")
    if edited_since:
        return session_inputs, session_notes + [conflict], session_raw
    return item_inputs, notes + [conflict], item_raw


def _filled_from(folder: V1Folder, raw: Dict[str, Any], notes: List[str]) -> Optional[str]:
    """
    The v2 id of the preset v1 says these inputs were filled from. v1 keeps it
    in the inputs as the preset's name ("FT-H - Booster Line", with
    " [Modified]" once changed since; "Custom" when none); whether they differ
    from it now is v2's to say.
    """
    shown = str(raw.get('config_display') or '').strip()
    name = shown[:-len(' [Modified]')] if shown.endswith(' [Modified]') else shown
    if not name or name == 'Custom':
        return None
    preset = folder.preset_named(name)
    if preset is None:
        notes.append(f'v1 says its inputs were filled from preset "{name}", which v1 no longer has')
        return None
    return v2_id('preset', preset['id'])


def _run_time(analysis: Dict[str, Any]) -> str:
    return analysis['completed_at'] or analysis['started_at'] or analysis['created_at'] or ''


def _v1_result(scan_id: str, kept_for: str, analysis: Dict[str, Any], shown: bool, dataset: Dict[str, Any],
               notes: List[str]) -> V1Result:
    v1_inputs = json.loads(analysis['inputs'])
    inputs, input_notes = convert_inputs(v1_inputs)
    for note in input_notes:
        notes.append(f'v1 result for the {kept_for}: {note}')
    results = json.loads(analysis['results'])
    summary = loads(analysis['summary']) or {}
    headline = {k: v for k, v in results.items() if not isinstance(v, (list, dict))}
    headline['min_remaining_life'] = summary.get('min_remaining_life')
    return V1Result(
        id=analysis['id'], scan_id=scan_id, kept_for=kept_for, shown_by_v1=shown,
        made_at=_run_time(analysis) or None,
        readings_changed=analysis['grid_hash'] != dataset['grid_hash'],
        v1_inputs=v1_inputs, inputs=inputs, results=headline)


def _v1_presets(folder: V1Folder) -> Tuple[List[Tuple[Preset, str]], List[str]]:
    presets, skipped = [], []
    for row in folder.presets():
        known, notes = known_inputs(json.loads(row['inputs']))
        if row['manufacturer'] in RISER_MODELS and 'collapse_pressure_psi' not in known:
            known['collapse_pressure_psi'] = COLLAPSE_PRESSURE_PSI   # v1 left it out of some
        try:
            presets.append((Preset(
                id=v2_id('preset', row['id']), name=row['name'], description=row['description'],
                category=row['category'], manufacturer=row['manufacturer'], pipe_type=row['pipe_type'],
                joint_type=row['joint_type'], inputs=known,
                created_at=row['created_at'] or datetime.now(timezone.utc)), row['id']))
        except ValueError as e:
            skipped.append(f"{row['name']}: left out, its values are not valid in v2 "
                           f"({e.errors()[0]['msg'] if hasattr(e, 'errors') else e})")
            continue
        skipped += [f"{row['name']}: {n}" for n in notes]
    return presets, skipped


def _v1_fatigue_presets(folder: V1Folder) -> Tuple[List[Tuple[FatiguePreset, str]], List[str]]:
    """v1's fatigue presets with their values as v1 ran them; the histogram depth is kept apart from the inputs."""
    presets, notes = [], []
    for row in folder.fatigue_presets():
        config = json.loads(row['config_json'] or '{}')
        flaw_inputs, choice, value_notes = convert_fatigue_inputs(config)
        if flaw_inputs is None:
            notes.append(f"{row['name']}: left out, its values are not valid in v2 ({value_notes[-1]})")
            continue
        names = {k: V1_FATIGUE_RENAMES.get(k, k) for k in config}
        known = {v2: getattr(flaw_inputs, v2) for k, v2 in names.items() if v2 in FlawInputs.model_fields}
        other = sorted(k for k, v2 in names.items() if v2 not in known and k != 'water_depth_ft')
        presets.append((FatiguePreset(
            id=v2_id('fatigue_preset', row['id']), name=row['name'], description=row['description'],
            inputs=known, water_depth_ft=choice.water_depth_ft if 'water_depth_ft' in config else None,
            created_at=row['created_at'] or datetime.now(timezone.utc)), row['id']))
        notes += [f"{row['name']}: {n}" for n in value_notes]
        if other:
            notes.append(f"{row['name']}: v1 values not carried over: {', '.join(other)}")
    return presets, notes


def _left_out(note: str) -> bool:
    """A preset's note that says it doesn't come across at all (rather than some of its values)."""
    return ': left out' in note


def _label(dataset: Optional[Dict[str, Any]], dataset_id: str) -> str:
    return (dataset or {}).get('source_filename') or dataset_id
