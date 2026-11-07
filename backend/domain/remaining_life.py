# backend/domain/remaining_life.py
"""
How remaining life is judged: red below 20 years, amber below 50, ok
otherwise. Defined here once, as the thickness bands are in
engine/corrosion/bands.py: screens and reports colour by these limits and
nothing else (M5 decision).
"""

import math
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict

RL_RED_BELOW_YEARS = 20.0
RL_AMBER_BELOW_YEARS = 50.0

RemainingLifeLevel = Literal['red', 'amber', 'ok']


class RemainingLifeLimits(BaseModel):
    """Remaining life below red_below is red; below amber_below, amber; otherwise ok."""
    model_config = ConfigDict(frozen=True)

    red_below: float = RL_RED_BELOW_YEARS
    amber_below: float = RL_AMBER_BELOW_YEARS

    def level(self, years: Optional[float]) -> Optional[RemainingLifeLevel]:
        if years is None or (isinstance(years, float) and math.isnan(years)):
            return None
        return 'red' if years < self.red_below else 'amber' if years < self.amber_below else 'ok'


REMAINING_LIFE_LIMITS = RemainingLifeLimits()
