# engine/corrosion/bands.py
"""
What each reading of a scan is, for showing and reporting it: missing,
excluded by the reading limits (and why), or valid and in which thickness
band. One definition for the grid, exports and 3D (M4 decision; v1 had four).

Validity is exactly cleanliness.py's (a test keeps them equal): no reading
when missing or 0, then negative, then above the Upper Reading Limit x
nominal, then below the Min Real Value - a reading takes the first that
applies. Thickness bands are shares of nominal wall thickness, each from
its lower bound up to (not including) its upper one; the top band includes
200%.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import numpy as np

from engine.corrosion.cleanliness import _limit_factor


@dataclass(frozen=True)
class Band:
    name: str
    low: float    # share of nominal, inclusive
    high: float   # share of nominal, exclusive (inclusive for the top band)


BANDS: Tuple[Band, ...] = (
    Band('below 60%', 0.0, 0.60),
    Band('60-82%', 0.60, 0.82),
    Band('82-88%', 0.82, 0.88),
    Band('88-94%', 0.88, 0.94),
    Band('94-99.5%', 0.94, 0.995),
    Band('99.5-105%', 0.995, 1.05),
    Band('105-200%', 1.05, 2.0),
)

# One byte per reading
NO_READING = 0
NEGATIVE = 1
ABOVE_LIMIT = 2
BELOW_MIN_REAL = 3
VALID_UNBANDED = 9   # valid, but no nominal to band against, or above the top band
FIRST_BAND = 10      # FIRST_BAND + i is BANDS[i]

CLASS_NAMES: Dict[int, str] = {
    NO_READING: 'no reading', NEGATIVE: 'negative', ABOVE_LIMIT: 'above the upper reading limit',
    BELOW_MIN_REAL: 'below the min real value', VALID_UNBANDED: 'valid, not banded',
    **{FIRST_BAND + i: band.name for i, band in enumerate(BANDS)},
}


@dataclass(frozen=True)
class ReadingClasses:
    codes: np.ndarray                 # uint8, the scan's shape
    counts: Dict[int, int]            # code -> readings
    valid_min_mm: Optional[float]
    valid_max_mm: Optional[float]
    valid_mean_mm: Optional[float]

    @property
    def total(self) -> int:
        return int(self.codes.size)

    @property
    def valid(self) -> int:
        return sum(n for code, n in self.counts.items() if code >= VALID_UNBANDED)


def classify(readings: np.ndarray, nominal_mm: Optional[float] = None, min_real_mm: Optional[float] = None,
             upper_limit_factor: Optional[float] = None) -> ReadingClasses:
    """Each reading's class code (see the constants above), with counts and the valid readings' range."""
    values = np.asarray(readings, dtype=np.float64)
    has_nominal = nominal_mm is not None and nominal_mm > 0
    has_min_real = min_real_mm is not None and min_real_mm > 0
    factor = _limit_factor(upper_limit_factor)

    codes = np.full(values.shape, VALID_UNBANDED, dtype=np.uint8)
    open_ = np.ones(values.shape, dtype=bool)   # not yet classed by an earlier layer

    def take(mask: np.ndarray, code: int) -> None:
        hit = open_ & mask
        codes[hit] = code
        open_[hit] = False

    with np.errstate(invalid='ignore'):
        take(np.isnan(values) | (values == 0), NO_READING)
        take(values < 0, NEGATIVE)
        if has_nominal:
            take(values > nominal_mm * factor, ABOVE_LIMIT)
        if has_min_real:
            take(values < min_real_mm, BELOW_MIN_REAL)
        valid = open_.copy()
        if has_nominal:
            share = values / nominal_mm
            for i, band in enumerate(BANDS):
                top = i == len(BANDS) - 1
                take((share >= band.low) & ((share <= band.high) if top else (share < band.high)), FIRST_BAND + i)

    found, n = np.unique(codes, return_counts=True)
    counts = {int(c): int(k) for c, k in zip(found, n)}
    kept = values[valid]
    return ReadingClasses(
        codes=codes, counts=counts,
        valid_min_mm=float(kept.min()) if kept.size else None,
        valid_max_mm=float(kept.max()) if kept.size else None,
        valid_mean_mm=float(kept.mean()) if kept.size else None,
    )


def band_ranges_mm(nominal_mm: Optional[float]) -> List[Tuple[Optional[float], Optional[float]]]:
    """Each band's thickness range in mm for this nominal (None without one)."""
    if not nominal_mm or nominal_mm <= 0:
        return [(None, None) for _ in BANDS]
    return [(band.low * nominal_mm, band.high * nominal_mm) for band in BANDS]
