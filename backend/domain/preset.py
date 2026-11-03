# backend/domain/preset.py
"""A Preset: named values for some assessment inputs, applied over a scan's inputs."""

from datetime import datetime
from typing import Any, Dict, Optional

from pydantic import BaseModel, ConfigDict, field_validator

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
