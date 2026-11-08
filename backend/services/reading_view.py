# backend/services/reading_view.py
"""
A scan's readings against its reading limits (or others, to preview them):
classes and a summary. Summaries are kept by readings fingerprint, limits and
engine version (store/reading_summaries.py), so a batch's quality view reads
them rather than classifying every scan each time.
"""

from typing import Optional, Tuple

import numpy as np

from backend.domain.reading_view import BandCount, ExcludedCounts, ReadingLimits, ReadingSummary
from backend.store.reading_summaries import ReadingSummaryStore
from backend.store.scans import ScanStore
from engine import ENGINE_VERSION
from engine.corrosion import bands
from engine.corrosion.cleanliness import LOW_CLEANLINESS_WARNING_THRESHOLD, reading_limits


class ReadingViewService:
    def __init__(self, scans: ScanStore, kept: Optional[ReadingSummaryStore] = None):
        self.scans = scans
        self.kept = kept

    def limits(self, scan_id: str, preview: Optional[ReadingLimits] = None) -> Tuple[ReadingLimits, bool]:
        """The limits to use, and whether they are the scan's own (from its current inputs)."""
        own = ReadingLimits.of(self.scans.inputs(scan_id))
        return (own, True) if preview is None or preview == own else (preview, False)

    def classes(self, scan_id: str, preview: Optional[ReadingLimits] = None) -> np.ndarray:
        """One class code per reading (engine/corrosion/bands.py), uint8, row by row."""
        limits, _ = self.limits(scan_id, preview)
        return self._classify(scan_id, limits).codes

    def summary(self, scan_id: str, preview: Optional[ReadingLimits] = None) -> ReadingSummary:
        limits, own = self.limits(scan_id, preview)
        fingerprint = self.scans.get(scan_id).fingerprint   # the readings summarised are this version's, saved or not since
        if self.kept is not None:
            kept = self.kept.get(fingerprint, limits, ENGINE_VERSION)
            if kept is not None:
                return kept.model_copy(update={'limits_are_the_scans': own})
        summary = self._summarise(self.scans.grid(scan_id, fingerprint).readings, limits, own)
        if self.kept is not None:
            self.kept.put(fingerprint, limits, ENGINE_VERSION, summary)
        return summary

    @staticmethod
    def _summarise(readings: np.ndarray, limits: ReadingLimits, own: bool) -> ReadingSummary:
        engine_limits = reading_limits(limits.model_dump())
        result = bands.classify(readings, **engine_limits)
        nominal = engine_limits['nominal_mm']
        counts = result.counts
        ranges = bands.band_ranges_mm(nominal)
        return ReadingSummary(
            limits=limits, limits_are_the_scans=own, nominal_mm=nominal,
            upper_limit_mm=nominal * engine_limits['upper_limit_factor'] if nominal else None,
            total=result.total, valid=result.valid,
            valid_pct=100.0 * result.valid / result.total if result.total else 0.0,
            low_valid_share=(100.0 * result.valid / result.total if result.total else 0.0) < LOW_CLEANLINESS_WARNING_THRESHOLD,
            excluded=ExcludedCounts(no_reading=counts.get(bands.NO_READING, 0), negative=counts.get(bands.NEGATIVE, 0),
                                    above_limit=counts.get(bands.ABOVE_LIMIT, 0),
                                    below_min_real=counts.get(bands.BELOW_MIN_REAL, 0)),
            bands=[BandCount(code=bands.FIRST_BAND + i, name=band.name, low_pct=band.low * 100, high_pct=band.high * 100,
                             low_mm=low, high_mm=high, count=counts.get(bands.FIRST_BAND + i, 0))
                   for i, (band, (low, high)) in enumerate(zip(bands.BANDS, ranges))],
            unbanded=counts.get(bands.VALID_UNBANDED, 0),
            valid_min_mm=result.valid_min_mm, valid_max_mm=result.valid_max_mm, valid_mean_mm=result.valid_mean_mm,
            class_names=bands.CLASS_NAMES,
        )

    def _classify(self, scan_id: str, limits: ReadingLimits) -> bands.ReadingClasses:
        return bands.classify(self.scans.grid(scan_id).readings, **reading_limits(limits.model_dump()))
