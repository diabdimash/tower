# backend/domain/flaw.py
"""
A Flaw: one crack at one weld of a joint, assessed for fatigue.

Flaw is the record kept about it. Its stress histogram is a captured input
(ADR 0003): read once from its source for a water depth and zone, stored by
content (HistogramData), and referred to by fingerprint (StressHistogram), so
editing the source's files changes nothing until the histogram is chosen again.
"""

import hashlib
from dataclasses import dataclass
from datetime import datetime
from typing import Literal, Optional

import numpy as np
from pydantic import BaseModel, ConfigDict

from engine.fatigue.types import FatigueHistogram, Zone

ZoneName = Literal['A', 'B', 'C', 'D', 'E']


class StressHistogram(BaseModel):
    """Which stress histogram a flaw is assessed against, and where it was read from."""
    model_config = ConfigDict(frozen=True)

    fingerprint: str        # of the stress ranges and cycle counts; see HistogramData.fingerprint
    source: str             # the histogram folder it was read from
    source_name: Optional[str] = None   # the name that folder was added under on the machine that chose it
    water_depth_ft: float
    zone: ZoneName
    captured_at: datetime
    bins: int
    cycles_per_year: float


class HistogramSource(BaseModel):
    """A histogram source folder added on this machine under a name (CONTEXT.md)."""
    model_config = ConfigDict(frozen=True)

    id: str
    name: str
    folder: str
    added_at: datetime


class SourceCheck(BaseModel):
    """Whether a flaw's histogram source still gives the bins the flaw holds."""
    model_config = ConfigDict(frozen=True)

    state: Literal['same', 'differs', 'unreachable', 'no_histogram']
    reason: Optional[str] = None             # unreachable: why the source couldn't be read
    source_histogram: Optional[StressHistogram] = None   # differs: what the source gives now


class Flaw(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    name: str
    created_at: datetime
    histogram: Optional[StressHistogram] = None   # None until one is chosen


@dataclass(frozen=True, eq=False)
class HistogramData:
    """A stress histogram's bins: stress range (MPa) and cycles per year in each. Read-only."""
    stress_ranges_mpa: np.ndarray
    cycle_counts: np.ndarray

    @classmethod
    def build(cls, stress_ranges_mpa, cycle_counts) -> 'HistogramData':
        stress = np.array(stress_ranges_mpa, dtype=np.float64)
        cycles = np.array(cycle_counts, dtype=np.float64)
        if stress.ndim != 1 or stress.shape != cycles.shape:
            raise ValueError(f'stress ranges {stress.shape} and cycle counts {cycles.shape} must be matching 1-D arrays')
        if stress.size == 0:
            raise ValueError('a stress histogram needs at least one bin')
        stress.flags.writeable = False
        cycles.flags.writeable = False
        return cls(stress, cycles)

    @property
    def fingerprint(self) -> str:
        """SHA-256 of the bins; the same values always give the same fingerprint."""
        digest = hashlib.sha256()
        digest.update(np.asarray(self.stress_ranges_mpa.shape, dtype='<i8').tobytes())
        for values in (self.stress_ranges_mpa, self.cycle_counts):
            digest.update(np.ascontiguousarray(values + 0.0, dtype='<f8').tobytes())
        return digest.hexdigest()

    @property
    def cycles_per_year(self) -> float:
        return float(np.sum(self.cycle_counts))

    def to_engine(self, water_depth_ft: float, zone: str) -> FatigueHistogram:
        return FatigueHistogram(stress_ranges_mpa=self.stress_ranges_mpa, cycle_counts=self.cycle_counts,
                                water_depth_ft=water_depth_ft, zone=Zone(zone))
