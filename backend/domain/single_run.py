"""
Single runs: one assessment of one scan, asked for on its screen, run
as a job so the screen can follow it, cancel it, and leave and come back.

A run assesses the readings and inputs that were shown when it was asked
for, not whatever they are by the time it runs. A scan has at most one run
going at a time.
"""

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict

from backend.domain.assessment import AssessmentInputs

# starting     queued, or its worker is starting
# running      reporting progress
# done         stored as an assessment
# failed       stopped with an error; nothing stored
# cancelled    stopped on request; nothing stored
# interrupted  the app stopped while it ran; asking again carries on
RunState = Literal['starting', 'running', 'done', 'failed', 'cancelled', 'interrupted']


class AssessOrder(BaseModel):
    """What the screen shows: the readings version and the saved inputs it asks to be assessed."""
    model_config = ConfigDict(frozen=True, extra='forbid')

    readings_fingerprint: str
    inputs_fingerprint: str


class RunPins(BaseModel):
    """What a run assesses, fixed when it is asked for (the job's params)."""
    model_config = ConfigDict(frozen=True)

    readings_fingerprint: str
    inputs: AssessmentInputs


class SingleRun(BaseModel):
    model_config = ConfigDict(frozen=True)

    job_id: str
    scan_id: str
    state: RunState
    stopping: bool                     # cancel asked for; stops at the next window
    fraction: Optional[float]          # 0..1 while running
    stage: Optional[str]               # e.g. "Burst: window 12 of 38"
    readings_version: Optional[int]    # of the readings it assesses
    inputs_fingerprint: str
    created_at: datetime
    finished_at: Optional[datetime]
    seconds: float                     # so far; once done, how long the assessment took
    assessment_id: Optional[str]       # once done
    error: Optional[str]               # why it failed
