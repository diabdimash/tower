# backend/services/flaws.py
"""
Flaws for the fatigue screens (M8): the flaw list and a flaw batch's rows,
a flaw's inputs screen and changes to it, its preset and histogram, its
answers, flaw batches and fatigue presets. The application layer the fatigue
API calls; corrosion's counterparts are scan_inputs.py, batches.py and
presets.py, and this follows them.

Beyond what FlawInputs itself rejects, a changed value must make engineering
sense (a crack shallower than the wall, an ultimate above its yield, ...).
Those rules apply to values being changed only: inputs saved before, such as
v1's, are read as they are.
"""

import uuid
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List, Optional, Sequence, Set, Tuple

import pydantic

from backend.domain.fatigue_assessment import FatigueAssessment, FlawInputs
from backend.domain.fatigue_preset import FatiguePreset
from backend.domain.flaw import Flaw, HistogramSource, SourceCheck, StressHistogram
from backend.domain.flaw_batch import FlawBatch
from backend.domain.flaw_fields import EMBEDDED, field_rules
from backend.domain.remaining_life import REMAINING_LIFE_LIMITS
from backend.domain.flaw_view import (FatiguePresetDeletion, FatiguePresetDraft, FatiguePresetUse, FatigueResults,
                                      FlawAnswer, FlawBatchDeletion, FlawBatchDraft, FlawInputsChange, FlawRow,
                                      FlawSheet, FlawState, FlawV1Answer, FlawV1Result, GrowthHistory, HistogramBins,
                                      HistogramChoice, NamedRef, SourceDepth, SourceDraft, WhatChangedForFlaw)
from backend.services.fatigue import FatigueService
from backend.services.scan_inputs import RejectedInputs
from backend.store.fatigue_presets import FatiguePresetNotFound, FatiguePresetStore
from backend.store.flaw_batches import FlawBatchStore
from backend.store.flaws import FlawStore
from backend.store.v1_imports import V1ImportStore
from engine import ENGINE_VERSION


class FlawBusy(Exception):
    """The flaw is being assessed; the message says what can't be done until it finishes."""


class NotInThisFlawBatch(ValueError):
    """Flaws named for a batch that aren't in it, or not all of its flaws for a new order."""


class FatiguePresetNameTaken(Exception):
    """Another fatigue preset has the name."""


class HistogramNotFound(KeyError):
    """No histogram with that fingerprint is stored here."""


Rule = Tuple[Tuple[str, ...], Callable[[FlawInputs], Optional[str]]]

RULES: List[Rule] = [
    (('wall_thickness_mm', 'outer_diameter_mm'),
     lambda i: None if i.wall_thickness_mm < i.outer_diameter_mm / 2
     else f'the wall ({i.wall_thickness_mm:g} mm) must be less than half the outer diameter'),
    (('initial_a_mm', 'wall_thickness_mm'),
     lambda i: None if i.initial_a_mm < i.wall_thickness_mm
     else f'the crack depth a ({i.initial_a_mm:g} mm) must be less than the wall ({i.wall_thickness_mm:g} mm)'),
    (('pp_ultimate_mpa', 'pp_yield_mpa'),
     lambda i: None if i.pp_ultimate_mpa > i.pp_yield_mpa else 'the pipe-pipe ultimate must be above its yield'),
    (('pf_ultimate_mpa', 'pf_yield_mpa'),
     lambda i: None if i.pf_ultimate_mpa > i.pf_yield_mpa else 'the pipe-flange ultimate must be above its yield'),
    (('embedment_p_mm', 'crack_location'),
     lambda i: None if i.crack_location not in EMBEDDED or i.embedment_p_mm > 0
     else 'an embedded crack needs its embedment depth p'),
]


def checked(base: FlawInputs, values: Dict[str, Any], changed: Set[str]) -> FlawInputs:
    try:
        inputs = FlawInputs(**{**base.model_dump(), **values})
    except pydantic.ValidationError as e:
        raise RejectedInputs([{'loc': list(p['loc']), 'msg': p['msg'], 'type': p['type']}
                              for p in e.errors(include_url=False)]) from None
    problems = []
    for fields, check in RULES:
        if changed.intersection(fields):
            why = check(inputs)
            if why:   # said at each changed input the rule is about
                problems += [{'loc': [f], 'msg': why, 'type': 'rule'} for f in fields if f in changed]
    if problems:
        raise RejectedInputs(problems)
    return inputs


def answer_of(a: FatigueAssessment) -> FlawAnswer:
    r = a.results
    return FlawAnswer(assessment_id=a.id, created_at=a.created_at, engine_version=a.engine_version,
                      remaining_life_years=r.get('remaining_life_years'), failure_mode=r.get('failure_mode'),
                      final_a_mm=r.get('final_a_mm'), final_2c_mm=r.get('final_2c_mm'),
                      level=REMAINING_LIFE_LIMITS.level(r.get('remaining_life_years')))


def what_changed(a: FatigueAssessment, inputs: Optional[FlawInputs],
                 histogram: Optional[StressHistogram]) -> Optional[WhatChangedForFlaw]:
    """None when the assessment still describes the flaw as it is."""
    names = [n for n in FlawInputs.model_fields if inputs is None or getattr(a.inputs, n) != getattr(inputs, n)]
    moved = histogram is None or histogram.fingerprint != a.histogram.fingerprint
    engine = a.engine_version != ENGINE_VERSION
    if not names and not moved and not engine:
        return None
    return WhatChangedForFlaw(inputs=names, histogram=moved, engine=engine)


def state_of(inputs: Optional[FlawInputs], histogram: Optional[StressHistogram],
             latest: Optional[FatigueAssessment]) -> Tuple[FlawState, List[str]]:
    missing = (['no inputs yet'] if inputs is None else []) + (['no stress histogram chosen'] if histogram is None else [])
    if missing:
        return 'not_ready', missing
    if latest is None:
        return 'never', []
    changed = what_changed(latest, inputs, histogram)
    if changed is None:
        return 'up_to_date', []
    if changed.inputs or changed.histogram:
        return 'stale', ([f'inputs changed: {", ".join(changed.inputs)}'] if changed.inputs else []) + \
            (['the stress histogram changed'] if changed.histogram else [])
    return 'older_engine', [f'made by engine {latest.engine_version}; this is {ENGINE_VERSION}']


class FlawService:
    def __init__(self, flaws: FlawStore, fatigue: FatigueService, batches: FlawBatchStore,
                 presets: FatiguePresetStore, v1_imports: V1ImportStore, busy: Callable[[str], bool]):
        self.flaws = flaws
        self.fatigue = fatigue
        self.batches = batches
        self.presets = presets
        self.v1_imports = v1_imports
        self.busy = busy   # the flaw is being assessed now

    # ------------------------------------------------------------ rows
    def rows(self, flaw_ids: Optional[Sequence[str]] = None) -> List[FlawRow]:
        """The flaw list's rows (every flaw, oldest first), or these flaws' in this order."""
        flaws = {f.id: f for f in self.flaws.list()}
        ids = list(flaws) if flaw_ids is None else list(flaw_ids)
        inputs, preset_ids = self.flaws.all_inputs(), self.flaws.all_inputs_preset_ids()
        memberships, latest = self.batches.memberships(), self.fatigue.store.latest_per_flaw()
        batch_names = {b.id: b.name for b in self.batches.list()}
        preset_names = {p.id: p.name for p in self.presets.list()}
        v1 = self.v1_imports.latest_fatigue_results()
        rows = []
        for flaw_id in ids:
            flaw, i, a = flaws[flaw_id], inputs.get(flaw_id), latest.get(flaw_id)
            state, why = state_of(i, flaw.histogram, a)
            batch_id, preset_id = memberships.get(flaw_id), preset_ids.get(flaw_id)
            shown = v1.get(flaw_id)
            answer = answer_of(a) if a else None
            rows.append(FlawRow(
                id=flaw.id, name=flaw.name, created_at=flaw.created_at,
                batch=NamedRef(id=batch_id, name=batch_names[batch_id]) if batch_id else None,
                preset=NamedRef(id=preset_id, name=preset_names[preset_id]) if preset_id in preset_names else None,
                weld_type=i.weld_type if i else None, crack_location=i.crack_location if i else None,
                histogram=flaw.histogram, state=state, why=why, answer=answer,
                v1=FlawV1Result(remaining_life_years=shown.get('remaining_life_years'),
                                failure_mode=shown.get('failure_mode')) if shown is not None else None,
                level=REMAINING_LIFE_LIMITS.level(answer.remaining_life_years) if answer else None,
                initial_a_mm=i.initial_a_mm if i else None, initial_2c_mm=i.initial_2c_mm if i else None,
                embedment_p_mm=i.embedment_p_mm if i and i.crack_location in EMBEDDED else None,
                wall_thickness_mm=i.wall_thickness_mm if i else None))
        return rows

    # ------------------------------------------------------------ one flaw
    def create(self, name: str, batch_id: Optional[str] = None) -> FlawSheet:
        """A new flaw with no inputs or histogram yet, last in the batch when one is given."""
        if batch_id is not None:
            self.batches.get(batch_id)   # FlawBatchNotFound before anything is made
        flaw = self.flaws.add(name)
        if batch_id is not None:
            self.batches.add_flaw(batch_id, flaw.id)
        return self.sheet(flaw.id)

    def rename(self, flaw_id: str, name: str) -> FlawSheet:
        self.flaws.rename(flaw_id, name)
        return self.sheet(flaw_id)

    def delete(self, flaw_id: str) -> None:
        """The flaw and its assessments; 409 while it is being assessed."""
        flaw = self.flaws.get(flaw_id)
        if self.busy(flaw_id):
            raise FlawBusy(f'{flaw.name} is being assessed; wait for it or cancel it first')
        self.flaws.delete(flaw_id)

    def sheet(self, flaw_id: str, note: Optional[str] = None) -> FlawSheet:
        flaw = self.flaws.get(flaw_id)
        inputs = self.flaws.inputs(flaw_id)
        shown = inputs or FlawInputs()
        preset = self._preset(self.flaws.inputs_preset_id(flaw_id))
        batch_id = self.batches.batch_of(flaw_id)
        return FlawSheet(
            flaw=flaw, batch=NamedRef(id=batch_id, name=self.batches.get(batch_id).name) if batch_id else None,
            inputs=shown, is_set=inputs is not None,
            inputs_fingerprint=inputs.fingerprint if inputs is not None else None,
            preset=NamedRef(id=preset.id, name=preset.name) if preset else None,
            changed_from_preset=preset.changed_in(shown) if preset else [],
            fields=field_rules(shown), note=note)

    def change_inputs(self, flaw_id: str, change: FlawInputsChange) -> FlawSheet:
        """Save the changed values over the inputs as they are saved now; rejected values save nothing."""
        def merge(current: Optional[FlawInputs], preset_id: Optional[str]):
            base = current or FlawInputs()
            changed = {k for k, v in change.values.items() if k not in FlawInputs.model_fields or getattr(base, k) != v}
            return checked(base, change.values, changed), preset_id

        self.flaws.change_inputs(flaw_id, merge)
        return self.sheet(flaw_id)

    def apply_preset(self, flaw_id: str, preset_id: str) -> FlawSheet:
        """Fill the inputs the preset holds (and its water depth's histogram); the rest stay as they are."""
        _, note = self.fatigue.apply_preset(flaw_id, self.presets.get(preset_id))
        return self.sheet(flaw_id, note)

    def choose_histogram(self, flaw_id: str, choice: HistogramChoice) -> FlawSheet:
        self.fatigue.choose_from(flaw_id, choice.source_id, choice.water_depth_ft, choice.zone)
        return self.sheet(flaw_id)

    def check_source(self, flaw_id: str) -> SourceCheck:
        return self.fatigue.check_source(flaw_id)

    def use_source_histogram(self, flaw_id: str) -> FlawSheet:
        self.fatigue.use_source_histogram(flaw_id)
        return self.sheet(flaw_id)

    def histogram_bins(self, fingerprint: str) -> HistogramBins:
        if not fingerprint.isalnum() or not (self.flaws.histogram_folder / f'{fingerprint}.npz').is_file():
            raise HistogramNotFound(fingerprint)
        data = self.flaws.histogram_data(fingerprint)
        return HistogramBins(fingerprint=fingerprint, stress_ranges_mpa=data.stress_ranges_mpa.tolist(),
                             cycle_counts=data.cycle_counts.tolist())

    # ------------------------------------------------------------ answers
    def assessments(self, flaw_id: str) -> List[FatigueResults]:
        """The flaw's assessments, newest first, each with whether it still describes the flaw."""
        self.flaws.get(flaw_id)
        return [self.results(a.id) for a in reversed(self.fatigue.for_flaw(flaw_id))]

    def results(self, assessment_id: str) -> FatigueResults:
        a = self.fatigue.get(assessment_id)
        changed = what_changed(a, self.flaws.inputs(a.flaw_id), self.flaws.get(a.flaw_id).histogram)
        return FatigueResults(assessment=a, answer=answer_of(a), up_to_date=changed is None, changed=changed)

    def v1_answer(self, flaw_id: str) -> Optional[FlawV1Answer]:
        """What v1 last showed for an imported flaw; None for one made in v2 or with no v1 result."""
        self.flaws.get(flaw_id)
        shown = self.v1_imports.fatigue_results(flaw_id)
        if not shown:
            return None
        newest, r = shown[0], shown[0].results
        return FlawV1Answer(made_at=newest.made_at, remaining_life_years=r.get('remaining_life_years'),
                            failure_mode=r.get('failure_mode'), final_a_mm=r.get('final_a_mm'),
                            final_2c_mm=r.get('final_2c_mm'), inputs=newest.inputs, histogram=newest.histogram)

    def growth(self, assessment_id: str) -> GrowthHistory:
        """Rebuilt by the engine and checked against the stored results; 409 HistoryUnavailable if it can't be."""
        return GrowthHistory(**self.fatigue.growth_history(assessment_id))

    # ------------------------------------------------------------ sources
    def sources(self) -> List[HistogramSource]:
        return self.fatigue.sources.list()

    def add_source(self, draft: SourceDraft) -> HistogramSource:
        return self.fatigue.sources.add(draft.name, draft.folder)

    def source_depths(self, source_id: str) -> List[SourceDepth]:
        return [SourceDepth(water_depth_ft=d, zones=z) for d, z in self.fatigue.source_contents(source_id).items()]

    # ------------------------------------------------------------ flaw batches
    def batch_list(self) -> List[FlawBatch]:
        return self.batches.list()

    def create_batch(self, draft: FlawBatchDraft) -> FlawBatch:
        return self.batches.add(draft.name, draft.description)

    def rename_batch(self, batch_id: str, draft: FlawBatchDraft) -> FlawBatch:
        return self.batches.rename(batch_id, draft.name, draft.description)

    def batch_rows(self, batch_id: str) -> List[FlawRow]:
        """The batch's flaws in order, as the flaw list shows them."""
        self.batches.get(batch_id)
        return self.rows(self.batches.flaw_ids(batch_id))

    def move(self, batch_id: str, flaw_ids: Sequence[str]) -> List[FlawRow]:
        """Into the batch, last and in the order given, out of any other."""
        self.batches.get(batch_id)
        for flaw_id in dict.fromkeys(flaw_ids):
            self.flaws.get(flaw_id)   # FlawNotFound before anything moves
        for flaw_id in dict.fromkeys(flaw_ids):
            if self.batches.batch_of(flaw_id) != batch_id:
                self.batches.add_flaw(batch_id, flaw_id)
        return self.batch_rows(batch_id)

    def remove(self, batch_id: str, flaw_ids: Sequence[str]) -> List[FlawRow]:
        self._own(batch_id, flaw_ids)
        for flaw_id in flaw_ids:
            self.batches.remove_flaw(flaw_id)
        return self.batch_rows(batch_id)

    def reorder(self, batch_id: str, flaw_ids: Sequence[str]) -> List[FlawRow]:
        current = self.batches.flaw_ids(batch_id)
        if sorted(current) != sorted(flaw_ids) or len(set(flaw_ids)) != len(flaw_ids):
            raise NotInThisFlawBatch('a new order names every flaw in the batch, once')
        self.batches.reorder(batch_id, list(flaw_ids))
        return self.batch_rows(batch_id)

    def batch_deletion(self, batch_id: str) -> FlawBatchDeletion:
        batch, ids = self.batches.get(batch_id), self.batches.flaw_ids(batch_id)
        return FlawBatchDeletion(batch_id=batch.id, name=batch.name, flaws=len(ids),
                                 assessments=self.fatigue.store.count_for(ids))

    def delete_batch(self, batch_id: str, with_flaws: bool = False) -> FlawBatchDeletion:
        """The batch; its flaws stay, in no batch, unless with_flaws (409 while one is being assessed)."""
        deletion = self.batch_deletion(batch_id)
        ids = self.batches.flaw_ids(batch_id)
        if with_flaws:
            for flaw_id in ids:
                if self.busy(flaw_id):
                    raise FlawBusy(f'{self.flaws.get(flaw_id).name} is being assessed; wait for it or cancel it first')
        self.batches.delete(batch_id)
        if with_flaws:
            for flaw_id in ids:
                self.flaws.delete(flaw_id)
        return deletion.model_copy(update={'flaws_deleted': with_flaws})

    def _own(self, batch_id: str, flaw_ids: Sequence[str]) -> None:
        mine = set(self.batches.flaw_ids(batch_id))
        strangers = [f for f in flaw_ids if f not in mine]
        if strangers:
            raise NotInThisFlawBatch(f'{len(strangers)} of the flaws named are not in this batch')

    # ------------------------------------------------------------ fatigue presets
    def preset_overview(self) -> List[FatiguePresetUse]:
        """Every fatigue preset with how many flaws were last filled from it and how many of those differ from it now."""
        links, inputs, v1 = self.flaws.all_inputs_preset_ids(), self.flaws.all_inputs(), self.presets.from_v1()
        out = []
        for p in self.presets.list():
            filled = [f for f, linked in links.items() if linked == p.id]
            differ = sum(1 for f in filled if inputs.get(f) is None or p.changed_in(inputs[f]))
            out.append(FatiguePresetUse(preset=p, from_v1=p.id in v1, flaws=len(filled), differ=differ))
        return out

    def create_preset(self, draft: FatiguePresetDraft) -> FatiguePreset:
        self._name_free(draft.name)
        return self.presets.add(FatiguePreset(id=uuid.uuid4().hex, created_at=datetime.now(timezone.utc),
                                              **draft.model_dump()))

    def update_preset(self, preset_id: str, draft: FatiguePresetDraft) -> FatiguePreset:
        current = self.presets.get(preset_id)
        self._name_free(draft.name, preset_id)
        return self.presets.update(FatiguePreset(id=current.id, created_at=current.created_at, **draft.model_dump()))

    def delete_preset(self, preset_id: str) -> FatiguePresetDeletion:
        preset = self.presets.get(preset_id)
        left = sum(1 for linked in self.flaws.all_inputs_preset_ids().values() if linked == preset_id)
        self.presets.delete(preset_id)
        return FatiguePresetDeletion(preset_id=preset.id, name=preset.name, flaws_left=left)

    def _name_free(self, name: str, own_id: Optional[str] = None) -> None:
        taken = self.presets.named(name)
        if taken is not None and taken.id != own_id:
            raise FatiguePresetNameTaken(f'another fatigue preset is called "{name}"')

    def _preset(self, preset_id: Optional[str]) -> Optional[FatiguePreset]:
        if preset_id is None:
            return None
        try:
            return self.presets.get(preset_id)
        except FatiguePresetNotFound:
            return None
