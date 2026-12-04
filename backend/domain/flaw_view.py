# backend/domain/flaw_view.py
"""
Flaws as the fatigue screens show them (M8): a row of the flaw list or a
flaw batch, a flaw's inputs screen, its newest answer and whether that is up
to date, and the requests those screens make. Corrosion's counterparts are in
scan_inputs.py, batch.py and results.py; fatigue's follow them.
"""

from datetime import datetime
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

from backend.domain.fatigue_assessment import FatigueAssessment, FlawInputs
from backend.domain.fatigue_preset import FatiguePreset
from backend.domain.flaw import Flaw, SourceCheck, StressHistogram
from backend.domain.flaw_fields import FieldRule
from backend.domain.remaining_life import RemainingLifeLevel
from backend.domain.v1_import import V1HistogramChoice

# not_ready      no inputs or no histogram yet, so it can't be assessed
# never          ready, never assessed
# up_to_date     its newest answer was made with its current inputs and histogram, by this engine
# stale          its inputs or histogram have changed since its newest answer
# older_engine   its newest answer was made by another engine version
FlawState = Literal['not_ready', 'never', 'up_to_date', 'stale', 'older_engine']


class NamedRef(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    name: str


class FlawAnswer(BaseModel):
    """An assessment's headline: what the flaw list and batch table show."""
    model_config = ConfigDict(frozen=True)

    assessment_id: str
    created_at: datetime
    engine_version: str
    remaining_life_years: Optional[float]
    failure_mode: Optional[str]
    final_a_mm: Optional[float]
    final_2c_mm: Optional[float]
    level: Optional[RemainingLifeLevel] = None   # of the remaining life, by the backend's limits


class FlawV1Result(BaseModel):
    """What v1 showed for an imported flaw."""
    model_config = ConfigDict(frozen=True)

    remaining_life_years: Optional[float]
    failure_mode: Optional[str]


class FlawV1Answer(BaseModel):
    """The newest result v1 showed for an imported flaw, with the inputs and histogram it was made for."""
    model_config = ConfigDict(frozen=True)

    made_at: Optional[datetime]
    remaining_life_years: Optional[float]
    failure_mode: Optional[str]
    final_a_mm: Optional[float]
    final_2c_mm: Optional[float]
    inputs: Optional[FlawInputs]       # as v2 reads them; None when v2 rejects them
    histogram: V1HistogramChoice


class FlawRow(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    name: str
    created_at: datetime
    batch: Optional[NamedRef]
    preset: Optional[NamedRef]
    weld_type: Optional[str]           # None until inputs are set
    crack_location: Optional[str]
    histogram: Optional[StressHistogram]
    state: FlawState
    why: List[str]                     # not ready / stale: what is missing or what changed
    answer: Optional[FlawAnswer]
    v1: Optional[FlawV1Result]
    level: Optional[RemainingLifeLevel] = None   # of the answer's remaining life
    initial_a_mm: Optional[float] = None         # the crack as its inputs hold it, None until set
    initial_2c_mm: Optional[float] = None
    embedment_p_mm: Optional[float] = None       # embedded cracks only
    wall_thickness_mm: Optional[float] = None


class FlawSheet(BaseModel):
    """A flaw's inputs as its screen shows them (v2's defaults until set), with its preset, histogram and field rules."""
    model_config = ConfigDict(frozen=True)

    flaw: Flaw
    batch: Optional[NamedRef]
    inputs: FlawInputs
    is_set: bool                       # False: the flaw has no inputs yet and these are the defaults
    inputs_fingerprint: Optional[str]  # of the saved inputs; None while unset
    preset: Optional[NamedRef]         # the fatigue preset the inputs were last filled from
    changed_from_preset: List[str]     # the preset's inputs whose value is not the preset's now
    fields: Dict[str, FieldRule]       # the inputs whose use depends on others: whether each applies now
    note: Optional[str] = None         # what applying a preset couldn't do (its water depth)


class FlawDraft(BaseModel):
    """A new flaw's name, or a flaw renamed."""
    model_config = ConfigDict(frozen=True, extra='forbid')

    name: str = Field(max_length=200)

    @field_validator('name')
    @classmethod
    def _named(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError('a flaw needs a name')
        return value


class FlawInputsChange(BaseModel):
    """Some inputs' new values; the others stay as they are now, including ones changed elsewhere meanwhile."""
    model_config = ConfigDict(frozen=True, extra='forbid')

    values: Dict[str, Any] = Field(min_length=1)


class FatiguePresetChoice(BaseModel):
    model_config = ConfigDict(frozen=True, extra='forbid')

    preset_id: str


class HistogramChoice(BaseModel):
    """A histogram source added here, a water depth it offers, and a zone."""
    model_config = ConfigDict(frozen=True, extra='forbid')

    source_id: str
    water_depth_ft: float = Field(gt=0)
    zone: Literal['A', 'B', 'C', 'D', 'E']


class SourceDraft(BaseModel):
    model_config = ConfigDict(frozen=True, extra='forbid')

    name: str = Field(max_length=200)
    folder: str = Field(min_length=1, max_length=1000)


class SourceRename(BaseModel):
    model_config = ConfigDict(frozen=True, extra='forbid')

    name: str = Field(max_length=200)


class SourceDepth(BaseModel):
    model_config = ConfigDict(frozen=True)

    water_depth_ft: float
    zones: List[str]


class HistogramBins(BaseModel):
    """A stored histogram's bins, for its chart."""
    model_config = ConfigDict(frozen=True)

    fingerprint: str
    stress_ranges_mpa: List[float]
    cycle_counts: List[float]


class WhatChangedForFlaw(BaseModel):
    """Why an assessment no longer describes its flaw."""
    model_config = ConfigDict(frozen=True)

    inputs: List[str]                  # the inputs whose value is not the one it was made with
    histogram: bool                    # the flaw's histogram is now another
    engine: bool                       # made by another engine version


class FatigueResults(BaseModel):
    """An assessment with its headline and whether it still describes the flaw."""
    model_config = ConfigDict(frozen=True)

    assessment: FatigueAssessment
    answer: FlawAnswer
    up_to_date: bool
    changed: Optional[WhatChangedForFlaw]   # None when up to date


class GrowthHistory(BaseModel):
    """The crack's growth year by year and its FAD path, rebuilt from the assessment (ADR 0003)."""
    model_config = ConfigDict(frozen=True)

    years: List[float]
    a_mm: List[float]
    two_c_mm: List[float]
    Lr: List[float]
    Kr: List[float]
    Lr_dyn: List[float]
    Kr_dyn: List[float]
    delta_K: List[float]
    fad_curve_Lr: List[float]
    fad_curve_Kr: List[float]


class FlawBatchDraft(BaseModel):
    model_config = ConfigDict(frozen=True, extra='forbid')

    name: str = Field(max_length=200)
    description: Optional[str] = Field(default=None, max_length=2000)

    @field_validator('name')
    @classmethod
    def _named(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError('a flaw batch needs a name')
        return value


class FlawIds(BaseModel):
    """Flaws to move into a batch, take out of it, or its flaws in a new order."""
    model_config = ConfigDict(frozen=True, extra='forbid')

    flaw_ids: List[str] = Field(min_length=1)


class FlawBatchDeletion(BaseModel):
    model_config = ConfigDict(frozen=True)

    batch_id: str
    name: str
    flaws: int
    assessments: int
    flaws_deleted: bool = False        # True once done with its flaws; False: they stay, in no batch


class FatiguePresetDraft(BaseModel):
    """A new fatigue preset, or one's new name, description, inputs and water depth."""
    model_config = ConfigDict(frozen=True, extra='forbid')

    name: str = Field(max_length=200)
    description: Optional[str] = Field(default=None, max_length=2000)
    inputs: Dict[str, Any] = Field(min_length=1)
    water_depth_ft: Optional[float] = Field(None, gt=0)

    @field_validator('name')
    @classmethod
    def _named(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError('a fatigue preset needs a name')
        return value


class FatiguePresetUse(BaseModel):
    """A fatigue preset with how many flaws were last filled from it, and how many of those differ from it now."""
    model_config = ConfigDict(frozen=True)

    preset: FatiguePreset
    from_v1: bool
    flaws: int
    differ: int


class FatiguePresetDeletion(BaseModel):
    model_config = ConfigDict(frozen=True)

    preset_id: str
    name: str
    flaws_left: int                    # flaws filled from it: their inputs stay, they just no longer name it


# starting / running / done / failed / cancelled / interrupted, as a corrosion single run
FatigueRunState = Literal['starting', 'running', 'done', 'failed', 'cancelled', 'interrupted']


class FatigueAssessOrder(BaseModel):
    """What the flaw's screen shows: the saved inputs and the histogram it asks to be assessed."""
    model_config = ConfigDict(frozen=True, extra='forbid')

    inputs_fingerprint: str
    histogram_fingerprint: str


class FatigueRun(BaseModel):
    """One flaw being assessed from its screen, as a job, so the screen can follow, cancel, leave and come back."""
    model_config = ConfigDict(frozen=True)

    job_id: str
    flaw_id: str
    state: FatigueRunState
    stopping: bool
    fraction: Optional[float]
    stage: Optional[str]
    inputs_fingerprint: str
    histogram_fingerprint: str
    created_at: datetime
    finished_at: Optional[datetime]
    seconds: float
    assessment_id: Optional[str]
    error: Optional[str]


# ---------------------------------------------------------------- many flaws at once (M8 slice 7)

class FlawChoice(BaseModel):
    model_config = ConfigDict(frozen=True, extra='forbid')

    flaw_ids: List[str] = Field(min_length=1)


class FlawBulkSheet(BaseModel):
    """
    The chosen flaws' inputs together: each input they agree on with its
    value, each they differ on with how many values it has. A flaw without
    inputs counts as v2's defaults, as its own screen shows them.
    """
    model_config = ConfigDict(frozen=True)

    flaws: int
    agreed: Dict[str, Any]
    mixed: Dict[str, int]              # input -> how many different values
    without_inputs: List[str]          # flaw ids
    presets: Dict[str, int]            # fatigue preset name -> flaws filled from it ("" for none)


class FlawBulkChange(BaseModel):
    """Set these inputs on every flaw chosen: a fatigue preset's first, then the values typed. Nothing else changes."""
    model_config = ConfigDict(frozen=True, extra='forbid')

    flaw_ids: List[str] = Field(min_length=1)
    values: Dict[str, Any] = {}
    preset_id: Optional[str] = None


class FlawBulkOutcome(BaseModel):
    model_config = ConfigDict(frozen=True)

    changed: List[str]                 # flaw ids whose inputs changed
    unchanged: List[str]               # already had every value
    now_stale: List[str]               # changed, and their newest answer, up to date before, is now stale
    preset: Optional[NamedRef]
    depth_moves: List[str]             # flaws whose histogram the preset's water depth re-chooses (or would)
    notes: List[str]                   # what the preset's water depth couldn't do, flaw by flaw


class FlawSourceCheck(BaseModel):
    """One flaw's histogram checked against its source."""
    model_config = ConfigDict(frozen=True)

    flaw_id: str
    name: str
    check: SourceCheck
