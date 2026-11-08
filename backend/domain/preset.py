# backend/domain/preset.py
"""
A Preset: named values for some assessment inputs, applied over a scan's
inputs, and offered by riser model (v1's "manufacturer"), pipe type and joint
type. Editing a preset never changes a scan: a scan filled from it shows
where it differs from the preset now.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

from backend.domain.assessment import AssessmentInputs


class Preset(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    name: str
    description: Optional[str] = None
    category: Optional[str] = None
    manufacturer: Optional[str] = None
    pipe_type: Optional[str] = None
    joint_type: Optional[str] = None
    inputs: Dict[str, Any]   # a subset of AssessmentInputs' fields
    created_at: datetime

    @field_validator('inputs')
    @classmethod
    def _valid_inputs(cls, inputs: Dict[str, Any]) -> Dict[str, Any]:
        AssessmentInputs(**inputs)   # unknown names and bad values are rejected here
        return inputs

    def apply(self, base: AssessmentInputs) -> AssessmentInputs:
        return AssessmentInputs(**{**base.model_dump(), **self.inputs})


class PresetDraft(BaseModel):
    """A new preset, or a preset's new name, offering and inputs."""
    model_config = ConfigDict(frozen=True, extra='forbid')

    name: str = Field(max_length=200)
    description: Optional[str] = Field(default=None, max_length=2000)
    manufacturer: str = Field(max_length=200)       # the riser model it is offered under
    pipe_type: str
    joint_type: Optional[str] = Field(default=None, max_length=200)
    inputs: Dict[str, Any] = Field(min_length=1)

    @field_validator('name', 'manufacturer')
    @classmethod
    def _named(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError('needs a name')
        return value

    @field_validator('joint_type', 'description')
    @classmethod
    def _optional(cls, value: Optional[str]) -> Optional[str]:
        return (value or '').strip() or None

    @field_validator('inputs')
    @classmethod
    def _valid_inputs(cls, inputs: Dict[str, Any]) -> Dict[str, Any]:
        AssessmentInputs(**inputs)   # unknown names and bad values are rejected here
        return inputs


class PresetUse(BaseModel):
    """A preset with how many scans were last filled from it, and how many of those differ from it now."""
    model_config = ConfigDict(frozen=True)

    preset: Preset
    from_v1: bool
    scans: int
    differ: int


class PresetsOverview(BaseModel):
    model_config = ConfigDict(frozen=True)

    presets: List[PresetUse]
    pipe_types: List[str]


class PresetDeletion(BaseModel):
    model_config = ConfigDict(frozen=True)

    preset_id: str
    name: str
    scans_left: int                # scans filled from it: their inputs stay, they just no longer name it
