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

A v1 fatigue session becomes one v2 flaw. Its inputs come across as v1 ran
them, not as stored: v1 replaced a stored 0 (or nothing) with its default and
read a value it didn't recognise as its default, and each such replacement is
noted (convert_fatigue_inputs). v1's primary_membrane_mpa is v2's
design_yield_mpa; an old v1 schema default stored 444 / 0.0 in it when it
meant Pm0 itself, and in a session's current inputs that pair comes across as
Pm0 444 (design yield and bending empty). A v1 result keeps what v1 ran: results made
after the field changed meaning read 444 as a design yield (Pm0 355).
"""

import uuid
from datetime import datetime
from typing import Any, Dict, List, Literal, Optional, Tuple

from pydantic import BaseModel, ConfigDict, ValidationError

from backend.domain.assessment import AssessmentInputs
from backend.domain.fatigue_assessment import FlawInputs
from engine.fatigue.types import CathodicProtection, CrackLocation, Environment, WeldType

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
    fatigue_session_ids: List[str]  # one flaw each, batch flaws first in batch order
    flaws_already_imported: int     # of fatigue_session_ids
    flaw_batches: int
    fatigue_presets: int
    fatigue_preset_notes: List[str]
    scan_names: Dict[str, str] = {}   # dataset id -> the name its scan will have
    flaw_names: Dict[str, str] = {}   # fatigue session id -> the name its flaw will have


class V1ImportPart(BaseModel):
    """One kind of thing a v1 folder holds that comes across, and how much of it is here already."""
    model_config = ConfigDict(frozen=True)

    what: Literal['scans', 'batches', 'presets', 'flaws', 'flaw_batches', 'fatigue_presets']
    count: int      # coming across
    here: int       # of count, here already (an earlier import)


class V1ImportOffer(BaseModel):
    """
    What bringing in a v1 folder's work would do (M11 slice 2), worked out
    without writing anything; or why the folder can't be brought in.
    """
    model_config = ConfigDict(frozen=True)

    folder: str
    usual: bool                       # v1's own data folder on this machine, rather than one chosen
    found: bool
    why_not: Optional[str] = None     # when not found: no such folder, not v1's, this data folder, unreadable
    parts: List[V1ImportPart] = []
    new: int = 0                      # things not here yet, all parts together
    left_out: List[str] = []          # what won't come across, each named with why
    notes: List[str] = []             # presets' values not carried over


class V1ImportedItem(BaseModel):
    model_config = ConfigDict(frozen=True)

    kind: Literal['scan', 'flaw']
    id: str          # here
    name: str


class V1ImportFailure(BaseModel):
    model_config = ConfigDict(frozen=True)

    kind: Literal['scan', 'flaw']
    name: str
    error: str


class V1ImportRun(BaseModel):
    """An import running or run: what came across (scans and flaws, named), what was here already, and what failed."""
    model_config = ConfigDict(frozen=True)

    job_id: str
    folder: str
    state: Literal['working', 'finished']
    total: int
    done: int
    came_across: List[V1ImportedItem] = []
    already_here: int = 0
    failures: List[V1ImportFailure] = []


# ---------------------------------------------------------------- fatigue

# v1's FatigueSession.from_row: a stored value that is 0 or missing was run as
# this default ("row.get(k) or default"). Inputs not listed had no default.
V1_FATIGUE_DEFAULTS: Dict[str, Any] = {
    'outer_diameter_mm': 323.85, 'wall_thickness_mm': 31.75,
    'pp_yield_mpa': 555, 'pp_ultimate_mpa': 625, 'pp_elastic_modulus_mpa': 207000, 'pp_poisson_ratio': 0.3,
    'pp_ctod_mm': 0.254,
    'pf_yield_mpa': 529, 'pf_ultimate_mpa': 691, 'pf_elastic_modulus_mpa': 207000, 'pf_poisson_ratio': 0.3,
    'pf_ctod_mm': 0.254,
    'scf_pp_ktm': 1.1, 'scf_pp_ktb': 1.0, 'scf_pp_ksr': 1.1, 'scf_pf_ktm': 1.1, 'scf_pf_ktb': 1.0, 'scf_pf_ksr': 1.1,
    'weld_attachment_length_mm': 10.0, 'weld_hi_low_mm': 1.0, 'weld_wt_tolerance_percent': 0.0,
    'environment': 'MARINE', 'cathodic_protection': '-850',
    'ref_membrane_ratio_pp': 0.80, 'ref_membrane_ratio_pf': 0.67, 'ref_bending_ratio': 0.0,
    'n_blocks': 1, 'n_increments': 100, 'max_years': 60, 'bs7910_version': 2015,
    'weld_type': 'B', 'initial_a_mm': 0.5, 'initial_2c_mm': 2.0, 'embedment_p_mm': 0, 'crack_location': 'EXT',
    'water_depth_ft': 5000, 'zone': 'A',
}

# v1 column -> v2 flaw input
V1_FATIGUE_RENAMES = {'primary_membrane_mpa': 'design_yield_mpa'}

# What v1's schema default put in primary_membrane_mpa / primary_bending_mpa while
# the field meant Pm0 itself; v1 later read it as a design yield (x0.8, so Pm0 355)
V1_OLD_PM0_DEFAULT = (444.0, 0.0)

# v1 parsed these leniently: anything it didn't recognise was run as its default
_V1_PARSERS = {
    'environment': Environment.from_string,
    'cathodic_protection': CathodicProtection.from_string,
    'crack_location': CrackLocation.from_string,
    'weld_type': WeldType.from_string,
}

# How a v1 fatigue analysis's inputs_json nests the session's values
_V1_ANALYSIS_SECTIONS = {
    'geometry': {}, 'loading': {}, 'control': {}, 'crack': {}, 'environment': {},
    'material_pp': {k: f'pp_{k}' for k in ('yield_mpa', 'ultimate_mpa', 'elastic_modulus_mpa', 'poisson_ratio', 'ctod_mm')},
    'material_pf': {k: f'pf_{k}' for k in ('yield_mpa', 'ultimate_mpa', 'elastic_modulus_mpa', 'poisson_ratio', 'ctod_mm')},
    'scf_pp': {k: f'scf_pp_{k}' for k in ('ktm', 'ktb', 'ksr')},
    'scf_pf': {k: f'scf_pf_{k}' for k in ('ktm', 'ktb', 'ksr')},
    'weld_geometry': {'attachment_length_mm': 'weld_attachment_length_mm', 'hi_low_mm': 'weld_hi_low_mm',
                      'wt_tolerance_percent': 'weld_wt_tolerance_percent'},
    'histogram': {'dataset_id': 'histogram_dataset_id'},
    'paris': {k: f'paris_{k}' for k in ('C1', 'm1', 'C2', 'm2', 'delta_K_th', 'delta_K_trans')},
}


class V1HistogramChoice(BaseModel):
    """The stress histogram a v1 session or result was for: its source folder, depth and zone."""
    model_config = ConfigDict(frozen=True)

    source: Optional[str]
    water_depth_ft: float
    zone: str


def flatten_v1_fatigue_inputs(nested: Dict[str, Any]) -> Dict[str, Any]:
    """A v1 fatigue analysis's inputs_json as session column names."""
    flat: Dict[str, Any] = {}
    for section, values in nested.items():
        renames = _V1_ANALYSIS_SECTIONS.get(section)
        if renames is None or not isinstance(values, dict):
            flat[section] = values
            continue
        for key, value in values.items():
            flat[renames.get(key, key)] = value
    return flat


def convert_fatigue_inputs(values: Dict[str, Any], current: bool = True
                           ) -> Tuple[Optional[FlawInputs], V1HistogramChoice, List[str]]:
    """
    A v1 fatigue session's (or flattened analysis's) values as v2 flaw inputs
    and histogram choice, as v1 ran them, with a note for each value v1
    replaced; inputs None with the reason when v2 rejects them. current: the
    session's current inputs, where the old Pm0 default is read as Pm0; False
    for a result, which keeps exactly what v1 ran.
    """
    notes: List[str] = []

    def as_run(name: str) -> Any:
        stored = values.get(name)
        if name == 'in_weld':
            return bool(values.get('in_weld', 1))
        if name not in V1_FATIGUE_DEFAULTS:
            return stored
        run = stored or V1_FATIGUE_DEFAULTS[name]
        if stored is not None and not stored and run != stored:
            notes.append(f'v1 stored {name} = {stored!r} and ran it as {run!r}')
        if name in _V1_PARSERS:
            parsed = _V1_PARSERS[name](run).value
            if str(parsed) != str(run):
                notes.append(f'v1 stored {name} as {run!r} and ran it as {parsed!r}')
            run = parsed
        return run

    v1_names = {v2: v1 for v1, v2 in V1_FATIGUE_RENAMES.items()}
    flaw_values = {name: as_run(v1_names.get(name, name)) for name in FlawInputs.model_fields}
    if current and (values.get('primary_membrane_mpa'), values.get('primary_bending_mpa')) == V1_OLD_PM0_DEFAULT:
        flaw_values['design_yield_mpa'] = flaw_values['primary_bending_mpa'] = None   # Pb0 is 0 either way
        notes.append('v1 held primary membrane 444 / bending 0.0, the default from when the field meant Pm0 itself; '
                     'it comes across as Pm0 = 444 MPa (design yield and bending empty: 555 x 0.8, Pb0 0), '
                     'what it meant then. '
                     'v1 now reads 444 as a design yield, which gives Pm0 = 355 MPa')
    choice = V1HistogramChoice(source=values.get('histogram_dataset_id') or None,
                               water_depth_ft=float(as_run('water_depth_ft')), zone=str(as_run('zone')))
    try:
        return FlawInputs(**flaw_values), choice, notes
    except ValidationError as e:
        return None, choice, notes + [f'v1 inputs not valid in v2: {_problems(e)}']


class V1Flaw(BaseModel):
    """Where an imported flaw came from in v1."""
    model_config = ConfigDict(frozen=True)

    flaw_id: str
    v1_session_id: str
    imported_at: datetime
    notes: List[str]


class V1FatigueResult(BaseModel):
    """The result v1 showed for a fatigue session, kept read-only and never treated as a v2 assessment."""
    model_config = ConfigDict(frozen=True)

    id: str                                   # v1's analysis id
    flaw_id: str
    made_at: Optional[datetime]
    v1_inputs: Dict[str, Any]                 # exactly as v1 stored them
    inputs: Optional[FlawInputs]              # as v2 inputs, as v1 ran them; None when v2 rejects them
    histogram: V1HistogramChoice              # the histogram it was made for
    results: Dict[str, Any]                   # remaining life, failure mode, final crack, ...
