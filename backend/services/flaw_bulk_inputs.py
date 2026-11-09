# backend/services/flaw_bulk_inputs.py
"""
Inputs for many flaws at once (M8, a flaw batch's Inputs panel), under the
same rules as one flaw's (services/flaws.py), as corrosion's bulk inputs are
(services/bulk_inputs.py): a change sets only the inputs given, on every flaw
or none (one transaction: a value refused for any flaw saves nothing, and
says for which); a fatigue preset fills the inputs it holds and becomes each
flaw's preset, and its water depth re-chooses each flaw's histogram at that
depth from the flaw's own source and zone, saying where it couldn't.

Also the stress histograms of many flaws checked against their sources, each
source file read once however many flaws share it.
"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from backend.domain.fatigue_assessment import FlawInputs
from backend.domain.flaw import SourceCheck
from backend.domain.flaw_view import FlawBulkChange, FlawBulkOutcome, FlawBulkSheet, FlawSourceCheck, NamedRef
from backend.services.fatigue import FatigueService
from backend.services.flaws import checked
from backend.services.scan_inputs import RejectedInputs
from backend.store.fatigue_presets import FatiguePresetStore
from backend.store.flaws import FlawStore
from backend.store.histogram_source import HistogramUnavailable, read_histogram


class FlawBulkInputsService:
    def __init__(self, flaws: FlawStore, presets: FatiguePresetStore, fatigue: FatigueService):
        self.flaws = flaws
        self.presets = presets
        self.fatigue = fatigue

    def sheet(self, flaw_ids: Sequence[str]) -> FlawBulkSheet:
        ids = self._known(flaw_ids)
        inputs = self.flaws.all_inputs()
        preset_ids = self.flaws.all_inputs_preset_ids()
        names = {p.id: p.name for p in self.presets.list()}
        dumps = [(inputs.get(i) or FlawInputs()).model_dump() for i in ids]
        agreed, mixed = {}, {}
        for key in FlawInputs.model_fields:
            values = {repr(d[key]) for d in dumps}
            if len(values) == 1:
                agreed[key] = dumps[0][key]
            else:
                mixed[key] = len(values)
        presets: Dict[str, int] = {}
        for i in ids:
            name = names.get(preset_ids.get(i) or '', '')
            presets[name] = presets.get(name, 0) + 1
        return FlawBulkSheet(flaws=len(ids), agreed=agreed, mixed=mixed,
                             without_inputs=[i for i in ids if inputs.get(i) is None], presets=presets)

    def preview(self, change: FlawBulkChange) -> FlawBulkOutcome:
        """What the change would do (which flaws it changes, which answers go stale), or what it refuses; nothing saved."""
        return self.change(change, dry_run=True)

    def change(self, change: FlawBulkChange, dry_run: bool = False) -> FlawBulkOutcome:
        """Every flaw's inputs with these set, or, if any value is refused for any flaw, none changed."""
        ids = self._known(change.flaw_ids)
        preset = self.presets.get(change.preset_id) if change.preset_id else None
        values: Dict[str, Any] = {**(preset.inputs if preset else {}), **change.values}
        if not values:
            raise RejectedInputs([{'loc': ['values'], 'msg': 'nothing to set', 'type': 'empty'}])
        names = {f.id: f.name for f in self.flaws.list() if f.id in set(ids)}
        refused: Dict[Tuple[str, str], List[str]] = {}   # (input, why) -> the flaws it is refused for

        def merge(flaw_id: str, current: Optional[FlawInputs], preset_id: Optional[str]):
            base = current or FlawInputs()
            changed = {k for k, v in values.items() if k not in FlawInputs.model_fields or getattr(base, k) != v}
            try:
                inputs = checked(base, values, changed)
            except RejectedInputs as e:
                for p in e.problems:
                    refused.setdefault((str(p['loc'][-1]), p['msg']), []).append(names.get(flaw_id, flaw_id))
                return base, preset_id
            return inputs, preset.id if preset else preset_id

        def decide():   # under the lock, after every flaw: one refused, all kept as they were
            if refused:
                raise RejectedInputs([{'loc': [key], 'msg': _for_flaws(why, flaws, len(ids)), 'type': 'rule'}
                                      for (key, why), flaws in refused.items()])
            if dry_run:
                raise _DryRun()

        before = self.flaws.all_inputs()
        seen: Dict[str, Tuple[FlawInputs, Optional[str]]] = {}

        def note(flaw_id, current, preset_id):
            seen[flaw_id] = merge(flaw_id, current, preset_id)
            return seen[flaw_id]

        try:
            after = self.flaws.change_many_inputs(ids, note, decide)
        except _DryRun:   # rolled back: what it would have saved
            after = seen
        changed_ids = [i for i in ids if before.get(i) is None or before[i] != after[i][0]]
        newest = self.fatigue.store.latest_per_flaw()
        now_stale = [i for i in changed_ids if i in newest and before.get(i) is not None
                     and newest[i].inputs_fingerprint == before[i].fingerprint]

        # The preset's water depth: each flaw's histogram at that depth, from its own source and zone
        moves: List[str] = []
        notes: List[str] = []
        depth = preset.water_depth_ft if preset else None
        if depth is not None:
            for flaw_id in ids:
                held = self.flaws.get(flaw_id).histogram
                if held is None:
                    notes.append(f'{names[flaw_id]} has no histogram yet, so none was chosen at {depth:g} ft')
                elif held.water_depth_ft != depth:
                    moves.append(flaw_id)
            if not dry_run:
                for flaw_id in list(moves):
                    held = self.flaws.get(flaw_id).histogram
                    try:
                        self.fatigue.choose_histogram(flaw_id, Path(held.source), depth, held.zone, held.source_name)
                    except HistogramUnavailable as e:
                        moves.remove(flaw_id)
                        notes.append(f'{names[flaw_id]}: its histogram at {depth:g} ft could not be read: {e}')
        return FlawBulkOutcome(changed=changed_ids, unchanged=[i for i in ids if i not in changed_ids],
                               now_stale=now_stale, preset=NamedRef(id=preset.id, name=preset.name) if preset else None,
                               depth_moves=moves, notes=notes)

    # ------------------------------------------------------------ sources
    def check_sources(self, flaw_ids: Sequence[str]) -> List[FlawSourceCheck]:
        """Each flaw's histogram against its source, read again now; each source file read once. Nothing changes."""
        read: Dict[Tuple[str, float, str], Any] = {}
        out = []
        for flaw_id in self._known(flaw_ids):
            flaw = self.flaws.get(flaw_id)
            held = flaw.histogram
            if held is None:
                check = SourceCheck(state='no_histogram')
            else:
                key = (held.source, held.water_depth_ft, held.zone)
                if key not in read:
                    try:
                        read[key] = read_histogram(Path(held.source), held.water_depth_ft, held.zone)
                    except HistogramUnavailable as e:
                        read[key] = e
                found = read[key]
                if isinstance(found, HistogramUnavailable):
                    check = SourceCheck(state='unreachable', reason=str(found))
                elif found.fingerprint == held.fingerprint:
                    check = SourceCheck(state='same')
                else:
                    check = SourceCheck(state='differs', source_histogram=self.fatigue.capture(
                        found, held.source, held.water_depth_ft, held.zone, held.source_name))
            out.append(FlawSourceCheck(flaw_id=flaw_id, name=flaw.name, check=check))
        return out

    def use_sources(self, flaw_ids: Sequence[str]) -> List[str]:
        """Take the bins each flaw's source gives now; the flaws whose histogram changed."""
        changed = []
        for c in self.check_sources(flaw_ids):
            if c.check.state == 'differs':
                self.fatigue.use_source_histogram(c.flaw_id)
                changed.append(c.flaw_id)
        return changed

    def _known(self, flaw_ids: Sequence[str]) -> List[str]:
        ids = list(dict.fromkeys(flaw_ids))
        for flaw_id in ids:
            self.flaws.get(flaw_id)   # FlawNotFound for an unknown id, before anything else
        return ids


class _DryRun(Exception):
    """Raised under the lock to roll a preview back."""


def _for_flaws(why: str, flaws: List[str], of: int) -> str:
    """A refusal, naming the flaws it holds for when more than one was chosen."""
    if of == 1:
        return why
    named = ', '.join(flaws[:3]) + (f' and {len(flaws) - 3} more' if len(flaws) > 3 else '')
    return f'{why}: for {named}'
