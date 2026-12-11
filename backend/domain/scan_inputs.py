# backend/domain/scan_inputs.py
"""
A scan's assessment inputs as the inputs screen shows them: the values, the
preset they were filled from and what differs from it, and the values the
engine derives from them and the scan.
"""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field

from backend.domain.assessment import AssessmentInputs


class DerivedInputs(BaseModel):
    """Worked out from the inputs and the scan by the same engine code an assessment uses; never typed in."""
    model_config = ConfigDict(frozen=True)

    c_mm: float                          # circumferential spacing: pi x inner diameter / readings round the scan
    nominal_wall_mm: float
    internal_diameter_in: float          # the external diameter less twice the nominal wall
    corrosion_rate_floor_mm_per_yr: float   # the pipe type's floor for the auto corrosion rate; 0 when it has none
    bottom_internal_pressure_psi: float  # top internal pressure plus the mud column
    bottom_external_pressure_psi: float  # the sea at the water depth
    differential_pressure_psi: float


class PresetName(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    name: str
    short_name: str = ''   # without the pipe type (Preset.short_name); the name when not given

    @classmethod
    def of(cls, preset) -> 'PresetName':
        return cls(id=preset.id, name=preset.name, short_name=preset.short_name)


class ScanInputs(BaseModel):
    model_config = ConfigDict(frozen=True)

    scan_id: str
    inputs: AssessmentInputs
    is_set: bool                         # False: the scan has no inputs yet and these are the defaults
    inputs_fingerprint: Optional[str]    # of the saved inputs; None while unset
    preset: Optional[PresetName]         # the preset the inputs were last filled from
    changed_from_preset: List[str]       # inputs whose value is not the preset's
    derived: DerivedInputs
    pipe_types: List[str]                # the pipe types a scan's inputs can be changed to


class InputsChange(BaseModel):
    """Some inputs' new values; the others stay as they are now, including ones changed elsewhere meanwhile."""
    model_config = ConfigDict(frozen=True, extra='forbid')

    values: Dict[str, Any] = Field(min_length=1)


class PresetChoice(BaseModel):
    model_config = ConfigDict(frozen=True, extra='forbid')

    preset_id: str


class AutoCorrosionRate(BaseModel):
    """The corrosion rate a scan's thinnest valid reading implies, and how it was calculated."""
    model_config = ConfigDict(frozen=True)

    rate_mm_per_yr: float                # the value to use: the calculated rate, raised to the floor
    calculated_mm_per_yr: float
    thinnest_reading_mm: float
    nominal_wall_mm: float
    years_service: float
    floor_mm_per_yr: float
    floored: bool
    valid_readings: int
