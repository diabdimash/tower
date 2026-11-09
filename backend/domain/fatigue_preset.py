# backend/domain/fatigue_preset.py
"""A Fatigue preset: named values for some of a flaw's inputs, applied over them."""

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

from backend.domain.fatigue_assessment import FlawInputs


class FatiguePreset(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    name: str
    description: Optional[str] = None
    inputs: Dict[str, Any]                  # a subset of FlawInputs' fields
    water_depth_ft: Optional[float] = Field(None, gt=0)   # applying it chooses the histogram for this depth
    created_at: datetime

    @field_validator('inputs')
    @classmethod
    def _valid_inputs(cls, inputs: Dict[str, Any]) -> Dict[str, Any]:
        FlawInputs(**inputs)   # unknown names and bad values are rejected here
        return inputs

    def apply(self, base: FlawInputs) -> FlawInputs:
        return FlawInputs(**{**base.model_dump(), **self.inputs})

    def changed_in(self, inputs: FlawInputs) -> List[str]:
        """The preset's inputs whose value in these inputs is no longer the preset's, in the preset's order."""
        applied = FlawInputs(**{**inputs.model_dump(), **self.inputs})   # the preset's values, validated as inputs
        return [name for name in self.inputs if getattr(inputs, name) != getattr(applied, name)]
