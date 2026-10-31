# engine/corrosion/corrosion_rate.py
"""
Auto corrosion rate: the metal loss rate implied by a scan.

    rate = (nominal wall - thinnest valid reading) / years in service

raised to the pipe type's floor rate. Only valid readings count (the same
cleaning as an assessment: cleanliness.reading_limits). The single-run calc
screen and the batch auto-corrosion both use this one function.
"""

from dataclasses import dataclass
from typing import Any, List, Optional

from engine.corrosion.cleanliness import apply_cleanliness_filter, reading_limits

MM_PER_IN = 25.4

# Minimum corrosion rates by pipe type (mm/yr) - deliberate engineering floors (CHANGELOG 1.0.5)
FLOOR_RATES = {
    'Main Tube': 0.201,
    'Choke/Kill Line': 0.231,
    'Booster Line': 0.285,
}


class CorrosionRateUnavailable(ValueError):
    """The scan and inputs don't give a corrosion rate; the message says why."""


@dataclass(frozen=True)
class CorrosionRate:
    rate: float                 # mm/yr, floored and rounded to 3 dp - the value to use as the input
    calculated_rate: float      # mm/yr, before the floor
    t_min_mm: float             # thinnest valid reading
    nominal_mm: float
    floor_rate: float           # 0 when the pipe type has no floor
    floored: bool
    valid_readings: int


def auto_corrosion_rate(grid: List[List[Any]], inputs: Optional[dict]) -> CorrosionRate:
    """
    Corrosion rate for one scan with the given calc inputs / preset.

    Uses years_service, nominal_wall_in, pipe_type and the reading limits
    (minimum_real_value_mm, upper_reading_limit). Raises
    CorrosionRateUnavailable when they don't give a rate.
    """
    inputs = inputs or {}
    years = float(inputs.get('years_service') or 0)
    if years <= 0:
        raise CorrosionRateUnavailable('Years in service is 0 or not set')
    nominal_in = float(inputs.get('nominal_wall_in') or 0)
    if nominal_in <= 0:
        raise CorrosionRateUnavailable('Nominal wall thickness not set')
    nominal_mm = nominal_in * MM_PER_IN

    filtered, stats = apply_cleanliness_filter(grid, **reading_limits(inputs))
    valid = [v for row in filtered for v in row if v is not None]
    if not valid:
        raise CorrosionRateUnavailable(
            f'No valid readings ({stats.total_cells} cells, {stats.total_filtered} not valid)'
        )

    t_min = min(valid)
    calculated = (nominal_mm - t_min) / years
    if calculated < 0:
        raise CorrosionRateUnavailable(
            f'Thinnest reading ({t_min:.3f} mm) is above nominal ({nominal_mm:.3f} mm)'
        )

    floor_rate = FLOOR_RATES.get(inputs.get('pipe_type') or '', 0)
    return CorrosionRate(
        rate=round(max(calculated, floor_rate), 3),
        calculated_rate=calculated,
        t_min_mm=t_min,
        nominal_mm=nominal_mm,
        floor_rate=floor_rate,
        floored=calculated < floor_rate,
        valid_readings=len(valid),
    )
