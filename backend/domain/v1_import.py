# backend/domain/v1_import.py
"""
What an import from v1 brings across (ADR 0004), and how v1's inputs become
v2's.

A v1 dataset becomes one v2 scan. When a v1 single session was opened from a
batch item, both used the same readings: they become one scan, kept in its
batch. v1 held that scan's inputs twice, and the copies can differ; the
batch item's are current unless the session was edited after the newest run
(services/v1_import.py::_current_inputs). Each v1 result keeps the inputs it
was made with.
"""

import uuid
from datetime import datetime
from typing import Any, Dict, List, Literal, Optional, Tuple

from pydantic import BaseModel, ConfigDict, ValidationError

from backend.domain.assessment import AssessmentInputs

_NAMESPACE = uuid.UUID('0e3b8d0c-9b5f-4a57-8c64-0f3c2a7d11e5')


def v2_id(kind: str, v1_id: str) -> str:
    """The same v2 id every time a v1 record is imported, so an import can be repeated safely."""
    return uuid.uuid5(_NAMESPACE, f'{kind}/{v1_id}').hex


# v1 input keys that v1's engine ignored or worked out for itself, so dropping
# them changes nothing: screen state, preset bookkeeping, and values the
# engine derives (circumferential spacing, the GML rate, groove depth, the
# hydrostatic pressures).
V1_DROPPED_INPUTS = frozenset({
    'config_base_joint', 'config_base_model', 'config_base_pipe', 'config_display', 'config_is_modified',
    'c_auto', 'c_mm', 'c_factor', 'mode', 'corrosion_rate_gml_mm_per_yr', 'groove_depth_mm',
    'min_req_wt_mm', 'reference_wall_thickness_mm', 'differential_pressure_psi',
    'bottom_internal_pressure_psi', 'bottom_external_pressure_psi',
})


def known_inputs(v1_inputs: Dict[str, Any]) -> Tuple[Dict[str, Any], List[str]]:
    """The values v2 has a field for, and a note naming any other key not known to be safe to drop."""
    fields = AssessmentInputs.model_fields
    known = {k: v for k, v in v1_inputs.items() if k in fields}
    other = sorted(set(v1_inputs) - set(fields) - V1_DROPPED_INPUTS)
    notes = [f'v1 inputs not carried over: {", ".join(other)}'] if other else []
    # v1's batch runs set analysis_mode from the screen's mode key when it was present
    mode = str(v1_inputs.get('mode') or '').lower()
    if mode in ('global', 'local') and mode != str(known.get('analysis_mode', 'global')).lower():
        notes.append(f"v1's mode ({mode}) and analysis_mode ({known.get('analysis_mode')}) disagree; "
                     f"{mode} is used, as v1's batch runs did")
        known['analysis_mode'] = mode
    return known, notes


def convert_inputs(v1_inputs: Dict[str, Any]) -> Tuple[Optional[AssessmentInputs], List[str]]:
    """v1's full inputs as v2's, or None with the reason when v2 rejects them."""
    known, notes = known_inputs(v1_inputs)
    try:
        return AssessmentInputs(**known), notes
    except ValidationError as e:
        return None, notes + [f'v1 inputs not valid in v2: {_problems(e)}']


def _problems(error: ValidationError) -> str:
    return '; '.join(f"{'.'.join(map(str, p['loc']))}: {p['msg']}" for p in error.errors())


class V1Result(BaseModel):
    """v1's headline results for one scan, kept read-only and never treated as a v2 assessment."""
    model_config = ConfigDict(frozen=True)

    id: str                                   # v1's analysis id
    scan_id: str
    kept_for: Literal['batch item', 'session']   # the v1 record it was kept for (where it was made is unknown)
    shown_by_v1: bool                         # what v1 showed for that record
    made_at: Optional[datetime]
    readings_changed: bool                    # the readings were edited in v1 after this result was made
    v1_inputs: Dict[str, Any]                 # exactly as v1 stored them
    inputs: Optional[AssessmentInputs]        # as v2 inputs; None when v2 rejects them
    results: Dict[str, Any]                   # v1's single-value results; series are not kept

    @property
    def min_remaining_life_years(self) -> Optional[float]:
        return self.results.get('min_remaining_life')


class V1Scan(BaseModel):
    """Where an imported scan came from in v1."""
    model_config = ConfigDict(frozen=True)

    scan_id: str
    v1_dataset_id: str
    v1_session_ids: List[str]
    v1_batch_items: List[str]
    imported_at: datetime
    notes: List[str]


class ImportPlan(BaseModel):
    """What an import from a v1 folder will bring across, worked out before anything is written."""
    model_config = ConfigDict(frozen=True)

    v1_root: str
    dataset_ids: List[str]          # one scan each, batch scans first in batch order
    already_imported: int           # of dataset_ids
    in_batches: int
    standalone: int                 # single sessions not opened from a batch
    batches: int
    presets: int
    preset_notes: List[str]         # "name: note" for presets left out or values not carried over
    missing_readings: List[str]     # scans v1 lists but whose readings file is gone
    unused_skipped: int             # v1 scans no session or batch uses
    sessions_without_scan: List[str]
    left_for_fatigue_slice: Dict[str, int]   # fatigue is imported with the v2 fatigue store (M3 slice 7)
