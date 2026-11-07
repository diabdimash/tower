# engine/corrosion/assessment.py
"""
One corrosion assessment of a scan - the single entry point for the backend
and the regression harness.

Cleans the readings (cleanliness.reading_limits), derives the circumferential
spacing c from the scan, and runs the window analysis.
"""

import math
from typing import Any, Callable, Dict, List, Optional

from engine.corrosion.calc_engine import CalcEngine, CalcInputs
from engine.corrosion.cleanliness import apply_cleanliness_filter, reading_limits

MM_PER_IN = 25.4
CHECKS = ('collapse', 'burst', 'cf_bottom', 'cf_top')


def circumferential_spacing_mm(inputs: dict, grid: List[List[Any]]) -> float:
    """
    c: arc length per circumferential reading at the inner wall,
    pi * inner diameter / the scan's number of circumferential readings
    (its smaller dimension). 0 when the geometry or grid is missing.

    v1 batch runs used this; v1 single runs used a fixed 64 readings.
    """
    if not grid or not grid[0]:
        return 0.0
    return circumferential_spacing_for_shape(inputs, len(grid), len(grid[0]))


def circumferential_spacing_for_shape(inputs: dict, n_rows: int, n_cols: int) -> float:
    """circumferential_spacing_mm for a scan of this shape, without its readings."""
    internal_in = float(inputs.get('internal_diameter_in') or 0)
    if internal_in > 0:
        d_in_mm = internal_in * MM_PER_IN
    else:
        external_in = float(inputs.get('external_diameter_in') or 0)
        nominal_in = float(inputs.get('nominal_wall_in') or 0)
        d_in_mm = max(0.0, (external_in - 2.0 * nominal_in) * MM_PER_IN)
    readings = min(n_rows, n_cols)
    if readings <= 0 or d_in_mm <= 0:
        return 0.0
    return round(math.pi * d_in_mm / readings, 3)


def assess(
    grid: List[List[Any]],
    inputs: dict,
    progress: Optional[Callable[..., None]] = None,
    only_window: Optional[int] = None,
) -> Dict[str, Any]:
    """
    Assess a scan's raw readings with a calc-inputs dict. The checks run are
    those whose run_<check> flag is not False.

    only_window computes just that window (1-based) - its detail comes out
    exactly as in the full assessment; the headline values then describe
    that window alone.
    """
    filtered, _ = apply_cleanliness_filter(grid, **reading_limits(inputs))
    calc_inputs = CalcInputs.from_dict(inputs)
    run_analyses = {check: bool(inputs.get(f'run_{check}', True)) for check in CHECKS}
    result = CalcEngine().compute(
        calc_inputs, filtered, calc_inputs.s_mm, circumferential_spacing_mm(inputs, grid),
        progress, run_analyses, only_window=only_window,
    )
    if inputs.get('run_cf_sensitivity'):
        _add_sensitivity_headline(result)
    return result


def _add_sensitivity_headline(result: Dict[str, Any]) -> None:
    """
    min_rl_cf_<check>_sens_years / _pos_mm: the lowest critical remaining life
    in the circumferential flaw sensitivity study over the windows (the first
    window, on a tie). v1 worked this out in its analysis service after the
    engine ran, so it was left behind when the engine was extracted.
    """
    for check in ('cf_bottom', 'cf_top'):
        found = []
        for window in result.get('windows', {}).get(check) or []:
            sensitivity = window.get('sensitivity')
            if not sensitivity:
                continue
            value = (sensitivity.get('critical_remaining_life') if isinstance(sensitivity, dict)
                     else getattr(sensitivity, 'critical_remaining_life', None))
            if value is not None:
                found.append((value, window.get('position_mm')))
        if found:
            values = [v for v, _ in found]
            value, position = found[values.index(min(values))]
            result[f'min_rl_{check}_sens_years'] = value
            result[f'min_rl_{check}_sens_pos_mm'] = position
