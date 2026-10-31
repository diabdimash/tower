# tests/regression/harness.py
"""
Regression harness: run a corpus case through the engine exactly the way a
v1 single run does, and reduce the result to something comparable.

A corpus case is a scan plus the inputs a past v1 assessment used. Corrosion
cases follow the calc screen's path: the scan's grid (every column after
Position), the cleanliness filter with nominal = nominal_wall_in x 25.4 and
the stored Min Real Value, then the corrosion engine with the stored toggles.
Fatigue cases rebuild the crack-growth input from the stored session row and
its histogram snapshot, then run the calculator.

The corpus holds client scans and lives outside the repo (ADR 0006); its
location comes from TOWER_REGRESSION_DIR.
"""

import contextlib
import dataclasses
import enum
import hashlib
import io
import json
import math
import os
import sys
from pathlib import Path
from typing import Any, Dict, Optional

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

CHECKS = ('collapse', 'burst', 'cf_bottom', 'cf_top')

# Result fields that legitimately differ between identical runs.
VOLATILE_KEYS = {'calculation_time_seconds', 'started_at', 'completed_at'}


def corpus_dir() -> Optional[Path]:
    value = os.environ.get('TOWER_REGRESSION_DIR')
    return Path(value) if value else None


# ----------------------------------------------------------------- canonical form
def canonical(obj: Any) -> Any:
    """Reduce a result to plain JSON values, independent of class and module names."""
    if isinstance(obj, dict):
        return {str(k): canonical(v) for k, v in obj.items() if str(k) not in VOLATILE_KEYS}
    if dataclasses.is_dataclass(obj) and not isinstance(obj, type):
        return canonical({f.name: getattr(obj, f.name) for f in dataclasses.fields(obj)})
    if isinstance(obj, enum.Enum):
        return canonical(obj.value)
    if isinstance(obj, np.ndarray):
        return [canonical(v) for v in obj.tolist()]
    if isinstance(obj, (list, tuple)):
        return [canonical(v) for v in obj]
    if isinstance(obj, (set, frozenset)):
        return sorted(canonical(v) for v in obj)
    if isinstance(obj, np.generic):
        return canonical(obj.item())
    if isinstance(obj, float):
        if math.isnan(obj):
            return 'NaN'
        if math.isinf(obj):
            return 'Infinity' if obj > 0 else '-Infinity'
        return obj
    if obj is None or isinstance(obj, (bool, int, str)):
        return obj
    if hasattr(obj, '__dict__'):
        return canonical(vars(obj))
    raise TypeError(f'cannot canonicalise {type(obj).__name__}')


def digest(obj: Any) -> str:
    text = json.dumps(canonical(obj), sort_keys=True, separators=(',', ':'))
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


# ---------------------------------------------------------------------- corrosion
def load_corrosion_case(case: Path):
    import pandas as pd
    inputs = json.loads((case / 'inputs.json').read_text(encoding='utf-8'))
    df = pd.read_parquet(case / 'data.parquet')
    return inputs, df.iloc[:, 1:].values.tolist()


def assess_corrosion(case: Path) -> Dict[str, Any]:
    from app.utils.cleanliness import apply_cleanliness_filter
    from app.analyses.corrosion_lml import CorrosionLMLEngine

    inputs, grid = load_corrosion_case(case)
    nominal_in = inputs.get('nominal_wall_in')
    nominal_mm = float(nominal_in) * 25.4 if nominal_in else None
    min_real = inputs.get('minimum_real_value_mm')
    min_real_mm = float(min_real) if min_real else None
    filtered, _ = apply_cleanliness_filter(grid, nominal_mm=nominal_mm, min_real_mm=min_real_mm)
    run_analyses = {k: inputs.get(f'run_{k}', True) for k in CHECKS}
    with contextlib.redirect_stdout(io.StringIO()):
        return CorrosionLMLEngine().run(case.name, inputs, filtered, run_analyses=run_analyses)


def summarize_corrosion(results: Dict[str, Any]) -> Dict[str, Any]:
    """Headline results and per-window remaining life: what a behaviour diff is reported on."""
    return {
        'headline': canonical({k: v for k, v in results.items()
                               if k.startswith('min_rl_') and not isinstance(v, (dict, list))}),
        'positions_mm': canonical(results.get('positions_mm', [])),
        'series': canonical({k: results.get(f'series_{k}_years', []) for k in CHECKS}),
    }


# ------------------------------------------------------------------------ fatigue
def assess_fatigue(case: Path):
    from app.services.fatigue.fatigue_service import FatigueSession
    from app.services.fatigue.histogram_storage import HistogramStorage
    from app.services.fatigue.fatigue_runner import FatigueRunner
    from app.services.fatigue.crack_growth_calculator import CrackGrowthCalculator
    from app.services.fatigue.types import FatigueHistogram, Zone

    row = json.loads((case / 'session.json').read_text(encoding='utf-8'))
    session = FatigueSession.from_row(row)
    # v1's HistogramStorage.load_as_fatigue_histogram is broken (it names a Zone
    # member that does not exist), so build the histogram from the snapshot's
    # arrays directly. The calculator reads only stress ranges and cycle counts,
    # which the snapshot stores losslessly.
    data = HistogramStorage(base_path=case / 'histograms').load_histogram(session.id)
    if data is None:
        raise FileNotFoundError(f'no histogram snapshot for fatigue case {case.name}')
    histogram = FatigueHistogram(
        stress_ranges_mpa=data['stress_ranges'],
        cycle_counts=data['cycles'],
        water_depth_ft=data.get('meta', {}).get('water_depth_ft', session.water_depth_ft),
        zone=Zone.from_string(session.zone),
    )
    with contextlib.redirect_stdout(io.StringIO()):
        calc_input = FatigueRunner(histogram_loader=None)._build_input(session, histogram)
        return CrackGrowthCalculator(calc_input).run()


def summarize_fatigue(result) -> Dict[str, Any]:
    c = canonical(result)
    keep = ('remaining_life_years', 'failure_mode', 'final_a_mm', 'final_2c_mm',
            'stable_a_mm', 'stable_2c_mm', 'final_lr', 'final_kr', 'cycles_to_failure')
    return {'headline': {k: c.get(k) for k in keep if k in c}}


# ----------------------------------------------------------------------- dispatch
def run_case(kind: str, case: Path) -> Dict[str, Any]:
    """Assess one case and return its digest and summary (picklable, for worker processes)."""
    import time
    t = time.perf_counter()
    if kind == 'corrosion':
        res = assess_corrosion(case)
        summary = summarize_corrosion(res)
    else:
        res = assess_fatigue(case)
        summary = summarize_fatigue(res)
    return {'case': case.name, 'kind': kind, 'digest': digest(res), 'summary': summary,
            'seconds': round(time.perf_counter() - t, 2)}
