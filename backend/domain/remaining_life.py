# backend/domain/remaining_life.py
"""
How remaining life is judged: red below 20 years, amber below 50, ok
otherwise. Defined here once, as the thickness bands are in
engine/corrosion/bands.py: screens and reports colour by these limits and
nothing else.
"""

import math
from typing import Iterable, Literal, Optional, Tuple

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


def check_life(years: Optional[float], sensitivity_years: Optional[float]) -> Optional[float]:
    """
    A check's remaining life as every lowest-of counts it: a CF check run with
    the sensitivity study is answered by the study's (critical) remaining life,
    which replaces its plain one, lower or higher (CF bottom 8 y, with the study
    10 y: 10 y). Other checks, and CF checks without the study, by their own.
    """
    return sensitivity_years if sensitivity_years is not None else years


def governing(lives: Iterable[Tuple[str, Optional[float], Optional[float]]]) -> Optional[Tuple[str, float, bool]]:
    """
    The check that sets the lowest remaining life, from (check, its own years, its sensitivity years)
    in check order: the check, its life as check_life counts it, and whether that is the sensitivity
    answer. The first in order on a tie; None when no check has a life.
    """
    best = None
    for check, years, sensitivity_years in lives:
        life = check_life(years, sensitivity_years)
        if life is not None and (best is None or life < best[1]):
            best = (check, life, sensitivity_years is not None)
    return best
