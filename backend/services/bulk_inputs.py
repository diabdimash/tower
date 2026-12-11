# backend/services/bulk_inputs.py
"""
Inputs for many scans at once, under the same rules as one scan's
(services/scan_inputs.py): a change sets only the inputs given, on every
scan or none (one transaction: a value refused for any scan saves nothing,
and says for which); a preset fills the inputs it holds and becomes each
scan's preset; and each scan's own auto corrosion rate, shown on request and
saved only when asked.
"""

from concurrent.futures import ThreadPoolExecutor
from typing import Any, Dict, List, Optional, Sequence, Tuple

from backend.domain.assessment import AssessmentInputs
from backend.domain.bulk_inputs import BulkChange, BulkOutcome, BulkSheet, EachChange, RatesUsed, ScanRate
from backend.domain.scan_inputs import AutoCorrosionRate, PresetName
from backend.services.rejected import RejectedInputs
from backend.services.scan_inputs import PIPE_TYPES, NoCorrosionRate, ScanInputsService, checked
from backend.store.assessments import AssessmentStore
from backend.store.presets import PresetStore
from backend.store.scans import ScanStore

RATE = 'corrosion_rate_lml_mm_per_yr'


class BulkInputsService:
    def __init__(self, scans: ScanStore, presets: PresetStore, scan_inputs: ScanInputsService,
                 assessments: AssessmentStore):
        self.scans = scans
        self.presets = presets
        self.scan_inputs = scan_inputs
        self.assessments = assessments

    def sheet(self, scan_ids: Sequence[str]) -> BulkSheet:
        ids = self._known(scan_ids)
        inputs = self.scans.all_inputs()
        preset_ids = self.scans.all_inputs_preset_ids()
        names = {p.id: p.name for p in self.presets.list()}
        dumps = [(inputs.get(i) or AssessmentInputs()).model_dump() for i in ids]
        agreed, mixed = {}, {}
        for key in AssessmentInputs.model_fields:
            values = {repr(d[key]) for d in dumps}
            if len(values) == 1:
                agreed[key] = dumps[0][key]
            else:
                mixed[key] = len(values)
        presets: Dict[str, int] = {}
        for i in ids:
            name = names.get(preset_ids.get(i) or '', '')
            presets[name] = presets.get(name, 0) + 1
        return BulkSheet(scans=len(ids), agreed=agreed, mixed=mixed,
                         without_inputs=[i for i in ids if inputs.get(i) is None], presets=presets,
                         pipe_types=PIPE_TYPES)

    def preview(self, change: BulkChange) -> BulkOutcome:
        """What change would do (which scans it changes, which answers go stale), or what it refuses; nothing saved."""
        return self.change(change, dry_run=True)

    def change(self, change: BulkChange, dry_run: bool = False) -> BulkOutcome:
        """Every scan's inputs with these set, or, if any value is refused for any scan, none changed."""
        ids = self._known(change.scan_ids)
        preset = self.presets.get(change.preset_id) if change.preset_id else None
        values: Dict[str, Any] = {**(preset.inputs if preset else {}), **change.values}
        if not values:
            raise RejectedInputs([{'loc': ['values'], 'msg': 'nothing to set', 'type': 'empty'}])
        names = {s.id: s.name for s in self.scans.list() if s.id in set(ids)}
        refused: Dict[Tuple[str, str], List[str]] = {}   # (input, why) -> the scans it is refused for

        def merge(scan_id: str, current: Optional[AssessmentInputs], preset_id: Optional[str]):
            base = current or AssessmentInputs()
            changed = {k for k, v in values.items() if k not in AssessmentInputs.model_fields or getattr(base, k) != v}
            try:
                inputs = checked(base, values, changed)
            except RejectedInputs as e:
                for p in e.problems:
                    refused.setdefault((str(p['loc'][-1]), p['msg']), []).append(names.get(scan_id, scan_id))
                return base, preset_id
            return inputs, preset.id if preset else preset_id

        def verdict():   # under the lock, after every scan: one refused, all kept as they were
            if refused:
                raise RejectedInputs([{'loc': [key], 'msg': _for_scans(why, scans, len(ids)), 'type': 'rule'}
                                      for (key, why), scans in refused.items()])

        return self._apply(ids, merge, verdict, PresetName.of(preset) if preset else None, dry_run)

    def change_each(self, change: EachChange, dry_run: bool = False) -> BulkOutcome:
        """Each scan's input set to its own value, or, if any is refused, none changed (as change)."""
        if change.key not in AssessmentInputs.model_fields:
            raise RejectedInputs([{'loc': ['key'], 'msg': f'no input called {change.key}', 'type': 'unknown'}])
        own = {v.scan_id: v.value for v in change.values}
        ids = self._known(list(own))
        names = {s.id: s.name for s in self.scans.list() if s.id in set(ids)}
        refused: Dict[str, List[str]] = {}   # why -> the scans it is refused for

        def merge(scan_id: str, current: Optional[AssessmentInputs], preset_id: Optional[str]):
            base = current or AssessmentInputs()
            value = own[scan_id]
            try:
                return checked(base, {change.key: value}, {change.key} if getattr(base, change.key) != value else set()), preset_id
            except RejectedInputs as e:
                for p in e.problems:
                    refused.setdefault(p['msg'], []).append(names.get(scan_id, scan_id))
                return base, preset_id

        def verdict():
            if refused:
                raise RejectedInputs([{'loc': [change.key], 'msg': _for_scans(why, scans, len(ids)), 'type': 'rule'}
                                      for why, scans in refused.items()])

        return self._apply(ids, merge, verdict, None, dry_run)

    def auto_rates(self, scan_ids: Sequence[str]) -> List[ScanRate]:
        """Each scan's auto corrosion rate with its saved inputs, or why it has none; nothing saved."""
        ids = self._known(scan_ids)
        names = {s.id: s.name for s in self.scans.list() if s.id in set(ids)}
        inputs = self.scans.all_inputs()
        with ThreadPoolExecutor(max_workers=4) as pool:   # each reads its scan's readings
            found = list(pool.map(self._rate, ids))
        return [ScanRate(scan_id=i, name=names[i], rate=rate, why=why,
                         current_mm_per_yr=(inputs.get(i) or AssessmentInputs()).corrosion_rate_lml_mm_per_yr)
                for i, (rate, why) in zip(ids, found)]

    def use_auto_rates(self, scan_ids: Sequence[str]) -> RatesUsed:
        """Work each scan's rate out again and save it as its corrosion rate; a scan without one is left as it is."""
        rates = self.auto_rates(scan_ids)
        usable = {r.scan_id: r.rate.rate_mm_per_yr for r in rates if r.rate is not None}

        def merge(scan_id: str, current: Optional[AssessmentInputs], preset_id: Optional[str]):
            return checked(current or AssessmentInputs(), {RATE: usable[scan_id]}, {RATE}), preset_id

        outcome = self._apply(list(usable), merge, lambda: None, None) if usable else \
            BulkOutcome(changed=[], unchanged=[], now_stale=[], preset=None)
        unchanged = [r.scan_id for r in rates if r.scan_id not in outcome.changed]
        return RatesUsed(rates=rates, outcome=outcome.model_copy(update={'unchanged': unchanged}))

    # ------------------------------------------------------------------
    def _apply(self, ids: List[str], merge, verdict, preset: Optional[PresetName], dry_run: bool = False) -> BulkOutcome:
        before = self.scans.all_inputs()
        seen: Dict[str, Tuple[AssessmentInputs, Optional[str]]] = {}

        def decide():
            verdict()
            if dry_run:
                raise _DryRun()

        def merge_and_note(scan_id, current, preset_id):
            seen[scan_id] = merge(scan_id, current, preset_id)
            return seen[scan_id]

        try:
            after = self.scans.change_many_inputs(ids, merge_and_note, decide)
        except _DryRun:   # rolled back: what it would have saved
            after = seen
        changed = [i for i in ids if before.get(i) is None or before[i] != after[i][0]]
        newest = self.assessments.latest_per_scan()
        now_stale = [i for i in changed if i in newest and before.get(i) is not None
                     and newest[i].inputs_fingerprint == before[i].fingerprint]
        return BulkOutcome(changed=changed, unchanged=[i for i in ids if i not in changed], now_stale=now_stale,
                           preset=preset)

    def _known(self, scan_ids: Sequence[str]) -> List[str]:
        ids = list(dict.fromkeys(scan_ids))
        for scan_id in ids:
            self.scans.get(scan_id)   # ScanNotFound for an unknown id, before anything else
        return ids

    def _rate(self, scan_id: str) -> Tuple[Optional[AutoCorrosionRate], Optional[str]]:
        try:
            return self.scan_inputs.auto_corrosion_rate(scan_id), None
        except NoCorrosionRate as e:
            return None, str(e)


class _DryRun(Exception):
    """Raised under the lock to roll a preview back."""


def _for_scans(why: str, scans: List[str], of: int) -> str:
    """A refusal, naming the scans it holds for when more than one was chosen."""
    if of == 1:
        return why
    named = ', '.join(scans[:3]) + (f' and {len(scans) - 3} more' if len(scans) > 3 else '')
    return f'{why}: for {named}'
