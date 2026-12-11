# backend/domain/assessment.py
"""
Assessment inputs, and the record an assessment leaves (ADR 0003).

AssessmentInputs is the typed form of the engine's calc inputs: the same
field names and defaults as engine.corrosion.calc_engine.CalcInputs (a test
keeps them equal), minus the values the engine derives itself, plus which
checks to run. Unknown fields are rejected, so a misspelled input fails
instead of silently using a default.
"""

import hashlib
import json
from datetime import datetime
from typing import Any, Dict, Optional, Union

from pydantic import BaseModel, ConfigDict, Field, computed_field

from backend.domain.origin import Origin
from backend.domain.remaining_life import REMAINING_LIFE_LIMITS, RemainingLifeLevel

CHECKS = ('collapse', 'burst', 'cf_bottom', 'cf_top')

Scalar = Union[float, int, str, bool, None]


def values_fingerprint(model: BaseModel) -> str:
    """SHA-256 of every value of a model, independent of field order: how a set of inputs is told apart."""
    canonical = json.dumps(model.model_dump(), sort_keys=True, separators=(',', ':'))
    return hashlib.sha256(canonical.encode('utf-8')).hexdigest()


class AssessmentInputs(BaseModel):
    model_config = ConfigDict(frozen=True, extra='forbid')

    # Pipe and material
    pipe_type: str = 'Main Tube'
    external_diameter_in: float = Field(21.25, gt=0)
    internal_diameter_in: float = Field(19.25, ge=0)
    nominal_wall_in: float = Field(1.0, gt=0)
    loss_mm: float = 3.26

    # Corrosion
    corrosion_rate_lml_mm_per_yr: float = 0.201
    years_service: float = Field(9.0, ge=0)

    # Design and capacities
    internal_design_pressure_psi: float = 500
    allowable_stress_psi: float = 64000
    yield_capacity_psi: float = 80000
    rsfa: float = 0.9
    weld_efficiency_ec: float = 1.0
    collapse_pressure_psi: float = 1996

    # Spacing: axial s is an input; circumferential c is derived from the scan
    s_mm: float = Field(9.5, gt=0)

    # Collapse / CF loads outside the von Mises table
    axial_tension_kips: float = 1465.0
    bending_mx_ft_kips: float = 0.0
    bending_my_ft_kips: float = 570.0
    groove_angle_deg: float = 11.25

    # von Mises table (top / bottom), used by the circumferential flaw checks
    von_mises_top_tension_kips: float = 2362.0
    von_mises_top_bending_ft_kips: float = 0.0
    von_mises_top_pressure_psi: float = 500.0
    von_mises_bottom_tension_kips: float = 683.0
    von_mises_bottom_bending_ft_kips: float = 570.0
    von_mises_bottom_pressure_psi: float = 3800.0

    # Hydrostatics
    top_internal_pressure_psi: float = 500.0
    internal_mud_ppg: float = 13.67
    water_depth_ft: float = 12000.0

    # Windowing
    analysis_mode: str = 'global'
    axial_lml_col_size: int = 30
    collapse_lml_col_size: int = 30
    von_mises_lml_col_size: int = 30
    burst_lml_col_size: int = 30
    global_window_points: int = 30
    global_window_step_points: int = 15
    global_no_overlap: int = 0
    global_start_col_points: int = 10
    lml_row_size: int = 64
    start_column: int = 10
    start_row: int = 1

    # Valid readings
    minimum_real_value_mm: Optional[float] = None
    upper_reading_limit: float = Field(1.2, gt=0)

    # Which checks to run
    run_collapse: bool = True
    run_burst: bool = True
    run_cf_bottom: bool = True
    run_cf_top: bool = True
    run_cf_sensitivity: bool = False

    def derived(self) -> 'AssessmentInputs':
        """
        These inputs with the values calculated from others filled in: the internal
        diameter is the external less twice the nominal wall, as in every preset.
        Scans' inputs are always saved this way (ScanStore); an
        assessment keeps the inputs it was made with as they were.
        """
        return self.model_copy(update={'internal_diameter_in': internal_diameter(self.external_diameter_in, self.nominal_wall_in)})

    def to_engine(self) -> Dict[str, Any]:
        """The calc-inputs dict engine.corrosion.assessment.assess takes."""
        return self.model_dump()

    @property
    def fingerprint(self) -> str:
        """SHA-256 of every input value, independent of field order."""
        return values_fingerprint(self)


def internal_diameter(external_in: float, wall_in: float) -> float:
    """OD - 2 x wall, rounded off float noise so 21.25 and 1 give 19.25 exactly; never below 0
    (a wall of half the OD or more, refused when typed, can still come from v1)."""
    return max(0.0, round(external_in - 2 * wall_in, 9))


class CheckResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    remaining_life_years: Optional[float]
    position_mm: Optional[float]


class WindowSummary(BaseModel):
    """One window's results for one check; its detail is recomputed on request."""
    model_config = ConfigDict(frozen=True)

    check: str
    window_num: int
    position_mm: Optional[float]
    remaining_life_years: Optional[float]
    values: Dict[str, Scalar]   # every scalar result of the window, as the engine gave it
    # CF checks: the critical remaining life of the window's sensitivity study, when it was asked for
    sensitivity_remaining_life_years: Optional[float] = None


class Assessment(BaseModel):
    """One evaluation of one scan with one set of inputs by one engine version. Never changes."""
    model_config = ConfigDict(frozen=True)

    id: str
    scan_id: str
    created_at: datetime
    engine_version: str
    scan_fingerprint: str
    inputs_fingerprint: str
    inputs: AssessmentInputs
    results: Dict[str, Scalar]   # every scalar result at the top level of the engine output
    seconds: float
    origin: Optional[Origin] = None   # received from another machine: where from; None when made here

    def check(self, name: str) -> CheckResult:
        """Minimum remaining life over the windows, and where, for one check."""
        return CheckResult(remaining_life_years=self.results.get(f'min_rl_{name}_years'),
                           position_mm=self.results.get(f'min_rl_{name}_pos_mm'))


class AssessmentState(BaseModel):
    """Whether an assessment still describes its scan as the scan now is."""
    model_config = ConfigDict(frozen=True)

    assessment_id: str
    created_at: datetime
    engine_version: str
    readings_version: Optional[int]   # the readings version it was made from (ADR 0008)
    readings_changed: bool            # the scan's readings have been saved since
    inputs_changed: bool              # the scan's current inputs differ, or have been cleared
    older_engine: bool                # made by another engine version than this one
    lowest_remaining_life_years: Optional[float] = None   # over the checks run: the headline answer's worst

    @computed_field
    @property
    def stale(self) -> bool:
        return self.readings_changed or self.inputs_changed

    @computed_field
    @property
    def lowest_level(self) -> Optional[RemainingLifeLevel]:
        return REMAINING_LIFE_LIMITS.level(self.lowest_remaining_life_years)
