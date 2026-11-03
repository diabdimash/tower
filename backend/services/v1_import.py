# backend/services/v1_import.py
"""
Import from a v1 data folder (ADR 0004), read-only on the v1 side.

plan() works out what will come across without writing anything. start()
adds v1's presets and batches, then returns a job with one item per scan;
each item copies the readings, sets the current inputs, and keeps v1's
results. Importing again skips scans already imported, so an interrupted
import can be resumed or started over.

Corrosion only: fatigue comes across with the v2 fatigue store (M3 slice 7).
"""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from backend.domain.assessment import AssessmentInputs
from backend.domain.job import Job
from backend.domain.preset import Preset
from backend.domain.v1_import import (ImportPlan, V1Result, V1Scan, convert_inputs, known_inputs, v2_id)
from backend.store.batches import BatchStore
from backend.store.presets import PresetStore
from backend.store.scans import ScanStore
from backend.store.v1_folder import V1Folder, loads
from backend.store.v1_imports import V1ImportStore

IMPORT_JOB = 'import_v1'


class V1ImportService:
    def __init__(self, data_root: Path, scans: ScanStore, batches: BatchStore, presets: PresetStore,
                 imports: V1ImportStore, jobs):
        self.data_root = Path(data_root)
        self.scans = scans
        self.batches = batches
        self.presets = presets
        self.imports = imports
        self.jobs = jobs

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

        missing = [d for d in order if not folder.has_readings(d)]
        importable = [d for d in order if d not in set(missing)]
        presets, skipped = _v1_presets(folder)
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
            left_for_fatigue_slice=folder.fatigue_counts(),
        )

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
        job = self.jobs.create(IMPORT_JOB, plan.dataset_ids, name=f'Import from {plan.v1_root}',
                               params={'v1_root': plan.v1_root})
        return plan, job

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
        inputs, input_notes = _current_inputs(items[0] if items else None, sessions[0] if sessions else None,
                                              folder.latest_analysis_on(dataset_id))
        notes += input_notes
        for item in items:
            if item['is_compressed']:
                notes.append(f"v1 dropped columns at import: {item['original_grid_size']} -> "
                             f"{item['compressed_grid_size']} (readings, row x column)")

        if not self.scans.exists(scan_id):   # added by an earlier, interrupted try
            self.scans.add(name, folder.grid(dataset_id), dataset['source_filename'], scan_id=scan_id)
        if inputs is not None:
            self.scans.set_inputs(scan_id, inputs)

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
            [(v2_id('batch', i['batch_session_id']), i['display_order'] if i['display_order'] is not None else 0)
             for i in items])
        return scan_id


def _current_inputs(item: Optional[Dict[str, Any]], session: Optional[Dict[str, Any]],
                    newest_run: Optional[Dict[str, Any]]) -> Tuple[Optional[AssessmentInputs], List[str]]:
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
        return None, ['no inputs in v1']
    if item_raw is None or session_raw is None:
        return convert_inputs(item_raw if item_raw is not None else session_raw)

    item_inputs, notes = convert_inputs(item_raw)
    session_inputs, session_notes = convert_inputs(session_raw)
    item_values = item_inputs.model_dump() if item_inputs else known_inputs(item_raw)[0]
    session_values = session_inputs.model_dump() if session_inputs else known_inputs(session_raw)[0]
    differ = sorted(k for k in set(item_values) | set(session_values)
                    if item_values.get(k) != session_values.get(k))
    if not differ:
        return item_inputs, notes

    run_values = convert_inputs(loads(newest_run['inputs']) or {})[0] if newest_run else None
    edited_since = (newest_run is not None and (session['updated_at'] or '') > _run_time(newest_run)
                    and (run_values is None or run_values.model_dump() != session_values))
    chosen = 'session' if edited_since else 'batch item'
    why = ('the session was changed after the newest run' if edited_since
           else "v1's batch edits only ever updated the batch item")
    conflict = (f"v1's batch item and session inputs differ ({'; '.join(f'{k}: batch item {item_values.get(k)!r}, session {session_values.get(k)!r}' for k in differ)}); "
                f"the {chosen}'s are current because {why}")
    if edited_since:
        return session_inputs, session_notes + [conflict]
    return item_inputs, notes + [conflict]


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
        try:
            presets.append((Preset(
                id=v2_id('preset', row['id']), name=row['name'], description=row['description'],
                category=row['category'], manufacturer=row['manufacturer'], pipe_type=row['pipe_type'],
                joint_type=row['joint_type'], inputs=known,
                created_at=row['created_at'] or datetime.now(timezone.utc)), row['id']))
        except ValueError as e:
            skipped.append(f"{row['name']}: {e.errors()[0]['msg'] if hasattr(e, 'errors') else e}")
            continue
        skipped += [f"{row['name']}: {n}" for n in notes]
    return presets, skipped


def _label(dataset: Optional[Dict[str, Any]], dataset_id: str) -> str:
    return (dataset or {}).get('source_filename') or dataset_id
