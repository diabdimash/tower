# backend/services/scan_inputs.py
"""
Setting a scan's assessment inputs from the inputs screen: a change sends
only the inputs that changed, merged under the store's write lock with
whatever else is saved; a preset fills the inputs it holds; the auto
corrosion rate is worked out from the scan on request.

Beyond what AssessmentInputs itself rejects, a changed value must make
engineering sense (an inner diameter smaller than the outer, a weld
efficiency of at most 1, ...). Those rules apply to values being changed
only: inputs saved before, such as v1's, are read as they are.
"""

from typing import Any, Callable, Dict, List, Optional, Set, Tuple

import pydantic

from backend.domain.assessment import AssessmentInputs
from backend.domain.preset import Preset
from backend.domain.scan_inputs import AutoCorrosionRate, DerivedInputs, InputsChange, PresetName, ScanInputs
from backend.store.presets import PresetNotFound, PresetStore
from backend.store.scans import ScanStore
from engine.corrosion.assessment import circumferential_spacing_for_shape
from engine.corrosion.corrosion_rate import FLOOR_RATES, MM_PER_IN, CorrosionRateUnavailable, auto_corrosion_rate
from engine.corrosion.hydrostatics import bottom_pressures

PIPE_TYPES = list(FLOOR_RATES)


class RejectedInputs(ValueError):
    """Values that can't be inputs; problems says which and why, as a 422 lists them."""

    def __init__(self, problems: List[Dict[str, Any]]):
        super().__init__('; '.join(f"{p['loc'][-1]}: {p['msg']}" for p in problems))
        self.problems = problems


class NoCorrosionRate(Exception):
    """The scan and its inputs don't give an auto corrosion rate; the message says why."""


Rule = Tuple[Tuple[str, ...], Callable[[AssessmentInputs], Optional[str]]]


def _at_least(field: str, low: float, inclusive: bool = True) -> Rule:
    def check(i: AssessmentInputs) -> Optional[str]:
        value = getattr(i, field)
        if value is None or value > low or (inclusive and value == low):
            return None
        return f'must be {"at least" if inclusive else "more than"} {low:g}'
    return (field,), check


def _at_most(field: str, high: float) -> Rule:
    return (field,), lambda i: None if getattr(i, field) <= high else f'must be at most {high:g}'


# (the inputs a rule is about, the check: None when it holds, else why not)
RULES: List[Rule] = [
    (('pipe_type',), lambda i: None if i.pipe_type in PIPE_TYPES else f'must be one of {", ".join(PIPE_TYPES)}'),
    (('internal_diameter_in', 'external_diameter_in'),
     lambda i: None if i.internal_diameter_in < i.external_diameter_in
     else f'the internal diameter ({i.internal_diameter_in:g} in) must be less than the external ({i.external_diameter_in:g} in)'),
    (('nominal_wall_in', 'external_diameter_in'),
     lambda i: None if i.nominal_wall_in < i.external_diameter_in / 2
     else f'the nominal wall ({i.nominal_wall_in:g} in) must be less than half the external diameter'),
    _at_least('loss_mm', 0),
    _at_least('corrosion_rate_lml_mm_per_yr', 0),
    _at_least('internal_design_pressure_psi', 0),
    _at_least('allowable_stress_psi', 0, inclusive=False),
    _at_least('yield_capacity_psi', 0, inclusive=False),
    _at_least('rsfa', 0, inclusive=False), _at_most('rsfa', 1),
    _at_least('weld_efficiency_ec', 0, inclusive=False), _at_most('weld_efficiency_ec', 1),
    _at_least('collapse_pressure_psi', 0, inclusive=False),
    _at_least('top_internal_pressure_psi', 0),
    _at_least('internal_mud_ppg', 0),
    _at_least('water_depth_ft', 0),
    _at_least('global_window_points', 1),
    _at_least('global_window_step_points', 1),
    _at_least('global_start_col_points', 0),
    _at_least('minimum_real_value_mm', 0),
]


class ScanInputsService:
    def __init__(self, scans: ScanStore, presets: PresetStore):
        self.scans = scans
        self.presets = presets

    def get(self, scan_id: str) -> ScanInputs:
        inputs = self.scans.inputs(scan_id)
        return self._sheet(scan_id, inputs, self.scans.inputs_preset_id(scan_id))

    def change(self, scan_id: str, change: InputsChange) -> ScanInputs:
        """Save the changed values over the inputs as they are saved now; rejected values save nothing."""
        def merge(current: Optional[AssessmentInputs], preset_id: Optional[str]):
            base = current or AssessmentInputs()
            changed = {k for k, v in change.values.items() if k not in AssessmentInputs.model_fields or getattr(base, k) != v}
            return _checked(base, change.values, changed), preset_id

        inputs, preset_id = self.scans.change_inputs(scan_id, merge)
        return self._sheet(scan_id, inputs, preset_id)

    def apply_preset(self, scan_id: str, preset_id: str) -> ScanInputs:
        """Fill the inputs the preset holds; the rest stay as they are."""
        preset = self.presets.get(preset_id)

        def fill(current: Optional[AssessmentInputs], _: Optional[str]):
            return preset.apply(current or AssessmentInputs()), preset.id

        inputs, kept = self.scans.change_inputs(scan_id, fill)
        return self._sheet(scan_id, inputs, kept)

    def auto_corrosion_rate(self, scan_id: str) -> AutoCorrosionRate:
        """The rate the scan's readings imply with its saved inputs (or the defaults); not saved."""
        inputs = self.scans.inputs(scan_id) or AssessmentInputs()
        grid = self.scans.grid(scan_id)
        try:
            rate = auto_corrosion_rate(grid.as_engine_grid(), inputs.to_engine())
        except CorrosionRateUnavailable as e:
            raise NoCorrosionRate(str(e)) from None
        return AutoCorrosionRate(
            rate_mm_per_yr=rate.rate, calculated_mm_per_yr=rate.calculated_rate, thinnest_reading_mm=rate.t_min_mm,
            nominal_wall_mm=rate.nominal_mm, years_service=inputs.years_service, floor_mm_per_yr=rate.floor_rate,
            floored=rate.floored, valid_readings=rate.valid_readings)

    def _sheet(self, scan_id: str, inputs: Optional[AssessmentInputs], preset_id: Optional[str]) -> ScanInputs:
        scan = self.scans.get(scan_id)
        shown = inputs or AssessmentInputs()
        preset = self._preset(preset_id)
        return ScanInputs(
            scan_id=scan_id, inputs=shown, is_set=inputs is not None,
            inputs_fingerprint=inputs.fingerprint if inputs is not None else None,
            preset=PresetName(id=preset.id, name=preset.name) if preset else None,
            changed_from_preset=sorted(k for k, v in preset.inputs.items() if getattr(shown, k) != v) if preset else [],
            derived=derived(shown, scan.n_rows, scan.n_cols),
            pipe_types=PIPE_TYPES)

    def _preset(self, preset_id: Optional[str]) -> Optional[Preset]:
        if preset_id is None:
            return None
        try:
            return self.presets.get(preset_id)
        except PresetNotFound:   # removed since; the scan just has no preset now
            return None


def derived(inputs: AssessmentInputs, n_rows: int, n_cols: int) -> DerivedInputs:
    values = inputs.to_engine()
    bottom = bottom_pressures(inputs.top_internal_pressure_psi, inputs.internal_mud_ppg, inputs.water_depth_ft)
    return DerivedInputs(
        c_mm=circumferential_spacing_for_shape(values, n_rows, n_cols),
        nominal_wall_mm=inputs.nominal_wall_in * MM_PER_IN,
        corrosion_rate_floor_mm_per_yr=FLOOR_RATES.get(inputs.pipe_type, 0.0),
        bottom_internal_pressure_psi=bottom.internal_psi,
        bottom_external_pressure_psi=bottom.external_psi,
        differential_pressure_psi=bottom.differential_psi)


def _checked(base: AssessmentInputs, values: Dict[str, Any], changed: Set[str]) -> AssessmentInputs:
    try:
        inputs = AssessmentInputs(**{**base.model_dump(), **values})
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
