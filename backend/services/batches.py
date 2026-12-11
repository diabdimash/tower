# backend/services/batches.py
"""
Batches and their scans: making, renaming and ordering a batch, importing
files into it, moving scans into it (out of any other: a scan is in at most
one), taking them out, and deleting it with or without its scans; and what
the batch screen shows (an overview of every scan's state and answer, and
each scan's valid readings).
"""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from typing import Callable, Dict, List, Optional, Sequence

from backend.domain.assessment import CHECKS, Assessment, AssessmentInputs, AssessmentState
from backend.domain.batch import Batch, BatchDeletion, BatchDraft
from backend.domain.batch_view import (NEEDS_ASSESSING, BatchOverview, BatchRow, BatchSummary, CheckCell, Lowest,
                                       ScanGroup, ScanQuality, ScansOverview, ScanState)
from backend.domain.reading_view import ReadingLimits
from backend.domain.remaining_life import REMAINING_LIFE_LIMITS, check_life, governing
from backend.domain.results import input_changes
from backend.domain.scan import Scan
from backend.domain.scan_inputs import PresetName
from backend.domain.batch_run import FailedRun
from backend.services.assessments import AssessmentService
from backend.services.reading_view import ReadingViewService
from backend.services.scan_import import ScanImportService
from backend.services.single_runs import SingleRunService
from backend.store.batches import BatchStore
from backend.store.presets import PresetStore
from backend.store.scans import ScanStore
from engine import ENGINE_VERSION


class NotInBatch(Exception):
    """Scans named that are not the batch's."""


class ScanBusy(Exception):
    """A scan can't be deleted while it is being assessed."""


class BatchService:
    def __init__(self, batches: BatchStore, scans: ScanStore, assessments: AssessmentService,
                 scan_import: ScanImportService, single_runs: SingleRunService, presets: PresetStore,
                 reading_view: ReadingViewService):
        self.batches = batches
        self.scans = scans
        self.assessments = assessments
        self.scan_import = scan_import
        self.single_runs = single_runs
        self.presets = presets
        self.reading_view = reading_view
        self.failures: Callable[[], Dict[str, FailedRun]] = lambda: {}   # set by the wiring: batch_runs.failures

    def list(self) -> List[Batch]:
        return self.batches.list()

    def get(self, batch_id: str) -> Batch:
        return self.batches.get(batch_id)

    def create(self, draft: BatchDraft) -> Batch:
        return self.batches.add(draft.name, draft.description)

    def rename(self, batch_id: str, draft: BatchDraft) -> Batch:
        return self.batches.rename(batch_id, draft.name, draft.description)

    def scans_of(self, batch_id: str) -> List[Scan]:
        """The batch's scans, in its order."""
        self.batches.get(batch_id)   # BatchNotFound for an unknown id
        return [self.scans.get(scan_id) for scan_id in self.batches.scan_ids(batch_id)]

    def import_file(self, batch_id: str, content: bytes, filename: str) -> Scan:
        """A new scan from a measurement file, last in the batch."""
        self.batches.get(batch_id)   # before reading the file
        scan = self.scan_import.import_file(content, filename)
        self.batches.move_scans(batch_id, [scan.id])
        return self.scans.get(scan.id)

    def move(self, batch_id: str, scan_ids: Sequence[str]) -> List[Scan]:
        """Put the scans last in the batch, in the order given, out of any other batch. Never copies."""
        for scan_id in scan_ids:
            self.scans.get(scan_id)   # ScanNotFound before anything moves
        self.batches.move_scans(batch_id, list(scan_ids))
        return self.scans_of(batch_id)

    def remove(self, batch_id: str, scan_ids: Sequence[str]) -> List[Scan]:
        """Take the scans out of the batch; they stay, with their readings, inputs and assessments."""
        self._own(batch_id, scan_ids)
        self.batches.remove_scans(batch_id, list(scan_ids))
        return self.scans_of(batch_id)

    def reorder(self, batch_id: str, scan_ids: Sequence[str]) -> List[Scan]:
        """The batch's scans in the order given, which must name each of them once."""
        self.batches.get(batch_id)
        current = self.batches.scan_ids(batch_id)
        if len(scan_ids) != len(current) or set(scan_ids) != set(current):
            raise NotInBatch('the new order must name every scan in the batch once, and no other')
        self.batches.set_order(batch_id, list(scan_ids))
        return self.scans_of(batch_id)

    def deletion(self, batch_id: str) -> BatchDeletion:
        """What deleting the batch with its scans would take, to say before it is done."""
        batch = self.batches.get(batch_id)
        scan_ids = self.batches.scan_ids(batch_id)
        return BatchDeletion(
            batch_id=batch_id, name=batch.name, scans=len(scan_ids),
            assessments=sum(len(self.assessments.for_scan(s)) for s in scan_ids),
            readings_versions=sum(len(self.scans.versions(s)) for s in scan_ids))

    def delete(self, batch_id: str, with_scans: bool = False) -> BatchDeletion:
        """
        Delete the batch. Its scans stay, in no batch, unless with_scans: then
        each goes with every readings version and assessment it has, which
        can't be undone. Refused while any of them is being assessed.
        """
        told = self.deletion(batch_id)
        scan_ids = self.batches.scan_ids(batch_id)
        if with_scans:
            busy = [self.scans.get(s).name for s in scan_ids if self._being_assessed(s)]
            if busy:
                raise ScanBusy(f"{', '.join(busy[:3])}{' and others' if len(busy) > 3 else ''} "
                               f"{'is' if len(busy) == 1 else 'are'} being assessed; wait or cancel first")
        self.batches.delete(batch_id)   # first: a crash part-way leaves scans in no batch, never a half-empty batch
        if with_scans:
            for scan_id in scan_ids:
                self.scans.delete(scan_id)
        return told.model_copy(update={'scans_deleted': with_scans})

    # ------------------------------------------------------------ what the batch screen shows
    def overview(self, batch_id: str) -> BatchOverview:
        """Every scan in the batch's order with its state and newest answer, and how the batch stands."""
        batch = self.batches.get(batch_id)
        rows = self.rows(self.batches.scan_ids(batch_id))
        return BatchOverview(batch=batch, engine_version_now=ENGINE_VERSION, limits=REMAINING_LIFE_LIMITS, rows=rows,
                             summary=_summary(rows))

    def scans_overview(self) -> ScansOverview:
        """Every scan as its batch's table shows it, grouped by batch, each group with its summary."""
        scans = self.scans.list()
        rows = {r.scan.id: r for r in self.rows([s.id for s in scans], scans)}
        batches = sorted(self.batches.list(), key=lambda b: _aware(b.created_at), reverse=True)
        members = self.batches.all_scan_ids()
        groups = []
        for b in batches:
            ids = members.get(b.id, [])
            if ids:
                mine = [rows[i].model_copy(update={'position': n}) for n, i in enumerate(ids, start=1)]
                groups.append(ScanGroup(batch=b, rows=mine, summary=_summary(mine)))
        loose = sorted((rows[s.id] for s in scans if s.batch_id is None), key=lambda r: _aware(r.scan.created_at),
                       reverse=True)
        loose = [r.model_copy(update={'position': n}) for n, r in enumerate(loose, start=1)]
        if loose:
            groups.append(ScanGroup(batch=None, rows=loose, summary=_summary(loose)))
        return ScansOverview(engine_version_now=ENGINE_VERSION, limits=REMAINING_LIFE_LIMITS, groups=groups,
                             empty_batches=sum(1 for b in batches if b.n_scans == 0))

    def rows(self, ids: Sequence[str], every_scan: Optional[Sequence[Scan]] = None) -> List[BatchRow]:
        """
        These scans in this order, each with its state and newest answer, as a batch's table shows them.
        every_scan: the scan list when the caller has just read it, so it isn't read again.
        """
        wanted = set(ids)
        every_scan = self.scans.list() if every_scan is None else every_scan
        scans = {s.id: s for s in every_scan if s.id in wanted}
        latest = self.assessments.store.latest_per_scan()
        inputs = self.scans.all_inputs()
        states = self.assessments.latest_states(latest=latest, inputs=inputs, scans=every_scan)
        presets = {p.id: p for p in self.presets.list()}
        preset_ids = self.scans.all_inputs_preset_ids()
        failed = self.failures()
        compressed = self.scans.compressions(ids)
        rows = []
        for position, scan_id in enumerate(ids, start=1):
            preset = presets.get(preset_ids.get(scan_id) or '')
            current = inputs.get(scan_id)
            changed = (sorted(k for k, v in preset.inputs.items() if current is not None and getattr(current, k) != v)
                       if preset else [])
            rows.append(_row(position, scans[scan_id], latest.get(scan_id), states.get(scan_id), current,
                             failed.get(scan_id),
                             PresetName.of(preset) if preset else None, changed)
                        .model_copy(update={'compressed': compressed.get(scan_id)}))
        return rows

    def quality(self, batch_id: str) -> List[ScanQuality]:
        """Each scan's valid readings and excluded counts with its own limits, in the batch's order (kept once calculated)."""
        self.batches.get(batch_id)
        return self.quality_of(self.batches.scan_ids(batch_id))

    def quality_of(self, ids: Sequence[str]) -> List[ScanQuality]:
        """These scans' valid readings and excluded counts with their own limits, in this order."""
        prints = {s.id: s.fingerprint for s in self.scans.list()}
        inputs = self.scans.all_inputs()
        limits = {i: ReadingLimits.of(inputs.get(i)) for i in ids}
        kept = (self.reading_view.kept.get_many([(prints[i], limits[i]) for i in ids], ENGINE_VERSION)
                if self.reading_view.kept else {})
        found = {i: kept.get((prints[i], limits[i].model_dump_json())) for i in ids}
        missing = [i for i in ids if found[i] is None]
        with ThreadPoolExecutor(max_workers=4) as pool:   # reading and classifying release the GIL for most of their time
            found.update(zip(missing, pool.map(self.reading_view.summary, missing)))
        return [ScanQuality(scan_id=i, summary=found[i].model_copy(update={'limits_are_the_scans': True})) for i in ids]

    def _being_assessed(self, scan_id: str) -> bool:
        run = self.single_runs.latest(scan_id)
        return run is not None and run.state in ('starting', 'running')

    def _own(self, batch_id: str, scan_ids: Sequence[str]) -> None:
        self.batches.get(batch_id)
        mine = set(self.batches.scan_ids(batch_id))
        strangers = [s for s in scan_ids if s not in mine]
        if strangers:
            raise NotInBatch(f'{len(strangers)} of the scans named are not in this batch')


def _row(position: int, scan: Scan, newest: Optional[Assessment], state: Optional[AssessmentState],
         current: Optional[AssessmentInputs], run: Optional[FailedRun], preset: Optional[PresetName],
         changed_from_preset: List[str]) -> BatchRow:
    """A scan's place in the batch, what its answer is now and why."""
    kind: ScanState
    failure = None
    if _failed_since(run, newest, scan, current):
        kind, failure = 'failed', run.error
    elif newest is None:
        kind = 'no_inputs' if current is None else 'not_assessed'
    elif state is not None and state.stale:
        kind = 'stale'
    elif state is not None and state.older_engine:
        kind = 'older_engine'
    else:
        kind = 'up_to_date'
    stale = state is not None and state.stale
    lowest = state.lowest_remaining_life_years if state else None
    cells = [] if newest is None else [_cell(newest, check) for check in CHECKS]
    sets = governing((c.check, c.remaining_life_years, c.sensitivity_years) for c in cells if c.ran)
    return BatchRow(
        position=position, scan=scan, state=kind, assessment=state,
        changed_inputs=[c.key for c in input_changes(newest.inputs, current)] if stale and newest and current else [],
        inputs_cleared=stale and current is None, failure=failure,
        checks=cells,
        lowest_remaining_life_years=lowest, lowest_level=REMAINING_LIFE_LIMITS.level(lowest),
        lowest_check=sets[0] if sets else None,
        inputs=current, preset=preset, changed_from_preset=changed_from_preset)


def _failed_since(run: Optional[FailedRun], newest: Optional[Assessment], scan: Scan,
                  current: Optional[AssessmentInputs]) -> bool:
    """Its newest run failed, after its newest assessment, on the readings and inputs it has now."""
    return (run is not None and current is not None
            and (newest is None or run.created_at > newest.created_at)
            and run.inputs_fingerprint == current.fingerprint and run.readings_fingerprint == scan.fingerprint)


def _cell(assessment: Assessment, check: str) -> CheckCell:
    if not getattr(assessment.inputs, f'run_{check}'):
        return CheckCell(check=check, ran=False)
    years = _number(assessment.check(check).remaining_life_years)
    sensitivity = None
    if assessment.inputs.run_cf_sensitivity and check in ('cf_bottom', 'cf_top'):
        sensitivity = _number(assessment.results.get(f'min_rl_{check}_sens_years'))
    life = check_life(years, sensitivity)
    return CheckCell(check=check, ran=True, remaining_life_years=years, level=REMAINING_LIFE_LIMITS.level(years),
                     sensitivity_years=sensitivity, sensitivity_level=REMAINING_LIFE_LIMITS.level(sensitivity),
                     life_years=life, life_level=REMAINING_LIFE_LIMITS.level(life), by_sensitivity=sensitivity is not None)


def _number(value) -> Optional[float]:
    return None if value is None or (isinstance(value, float) and value != value) else float(value)


def summarise(rows: List[BatchRow]) -> BatchSummary:
    """How these rows stand, as a batch's summary counts them."""
    return _summary(rows)


def _summary(rows: List[BatchRow]) -> BatchSummary:
    answered = [r for r in rows if r.lowest_remaining_life_years is not None]
    count: Dict[str, int] = {}
    for r in rows:
        count[r.state] = count.get(r.state, 0) + 1
    levels = [r.lowest_level for r in answered]
    lowest = min(answered, key=lambda r: r.lowest_remaining_life_years, default=None)   # the first, on a tie
    return BatchSummary(
        scans=len(rows), red=levels.count('red'), amber=levels.count('amber'), ok=levels.count('ok'),
        stale=count.get('stale', 0), older_engine=count.get('older_engine', 0), failed=count.get('failed', 0),
        not_assessed=count.get('not_assessed', 0), no_inputs=count.get('no_inputs', 0),
        needs_assessing=sum(count.get(s, 0) for s in NEEDS_ASSESSING),
        lowest=None if lowest is None else Lowest(
            scan_id=lowest.scan.id, name=lowest.scan.name, remaining_life_years=lowest.lowest_remaining_life_years,
            level=lowest.lowest_level, state=lowest.state))


def _aware(when: datetime) -> datetime:
    """Dates imported from v1 carry no time zone: those are UTC, as v2's own are."""
    return when if when.tzinfo else when.replace(tzinfo=timezone.utc)
