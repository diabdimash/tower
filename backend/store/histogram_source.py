# backend/store/histogram_source.py
"""
Reading a stress histogram from a histogram source folder, laid out as
MATLAB's loadHistograms.m expects:

    <source>/D5/Zone-1/VIV/VIV-Zone-1-Hist-5000ft.csv   stress (ksi), cycles
    <source>/D5/Zone-1/WM/Zone1-Hist-5000ft.csv         cycles, stress (ksi)

D<n> is the water depth in thousands of feet and Zone-<n> zone A-E as 1-5.
The VIV and wave-motion histograms are re-binned together exactly as v1's
app/services/fatigue/histogram_loader.py does (a test keeps them equal),
except that a missing or unreadable file is an error: v1 went on with the
other file alone.
"""

import re
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np

from backend.domain.flaw import HistogramData

KSI_TO_MPA = 6.89475908677537
ZONE_NUMBERS = {'A': 1, 'B': 2, 'C': 3, 'D': 4, 'E': 5}
N_BINS = 100


class HistogramUnavailable(Exception):
    """The stress histogram can't be read from its source."""


def histogram_files(source: Path, water_depth_ft: float, zone: str) -> Tuple[Path, Path]:
    """The VIV and wave-motion files for a depth and zone."""
    if zone not in ZONE_NUMBERS:
        raise HistogramUnavailable(f'zone {zone!r} is not one of A-E')
    depth = int(water_depth_ft)
    n = ZONE_NUMBERS[zone]
    folder = Path(source) / f'D{depth // 1000}' / f'Zone-{n}'
    return folder / 'VIV' / f'VIV-Zone-{n}-Hist-{depth}ft.csv', folder / 'WM' / f'Zone{n}-Hist-{depth}ft.csv'


def source_contents(source: Path) -> Dict[float, List[str]]:
    """
    The water depths (ft) a source offers, each with the zones that have both
    their VIV and wave-motion files there, by the layout above.
    """
    source = Path(source)
    if not source.is_dir():
        raise HistogramUnavailable(f'{source} is not a folder that can be read here')
    zones = {n: z for z, n in ZONE_NUMBERS.items()}
    found: Dict[float, List[str]] = {}
    for viv in source.glob('D*/Zone-*/VIV/VIV-Zone-*-Hist-*ft.csv'):
        m = re.fullmatch(r'VIV-Zone-(\d)-Hist-(\d+)ft\.csv', viv.name)
        if m is None or int(m.group(1)) not in zones:
            continue
        depth, zone = float(m.group(2)), zones[int(m.group(1))]
        viv_path, wm_path = histogram_files(source, depth, zone)
        if viv_path == viv and wm_path.is_file():   # in its own depth and zone folder, with its pair
            found.setdefault(depth, []).append(zone)
    return {d: sorted(z) for d, z in sorted(found.items())}


def read_histogram(source: Path, water_depth_ft: float, zone: str) -> HistogramData:
    """The combined VIV and wave-motion histogram for a depth and zone, stress in MPa."""
    viv_path, wm_path = histogram_files(source, water_depth_ft, zone)
    viv_stress, viv_cycles = _read_csv(viv_path, stress_column=0)
    wm_stress, wm_cycles = _read_csv(wm_path, stress_column=1)
    stress, cycles = _combine(viv_stress, viv_cycles, wm_stress, wm_cycles)
    if len(stress) == 0:
        raise HistogramUnavailable(f'no stress bins in {viv_path} or {wm_path}')
    return HistogramData.build(stress * KSI_TO_MPA, cycles)


def _read_csv(path: Path, stress_column: int) -> Tuple[np.ndarray, np.ndarray]:
    """Valid (positive, present) stress ranges and cycle counts from one file, after its header row."""
    if not path.is_file():
        raise HistogramUnavailable(f'{path} not found')
    try:
        data = np.genfromtxt(path, delimiter=',', skip_header=1, usecols=(0, 1))
    except Exception as e:
        raise HistogramUnavailable(f'{path} could not be read ({e})') from e
    if data.ndim == 1:
        data = data.reshape(1, -1)
    if data.size == 0:
        return np.array([]), np.array([])
    stress = data[:, stress_column]
    cycles = data[:, 1 - stress_column]
    valid = ~np.isnan(stress) & ~np.isnan(cycles) & (stress > 0) & (cycles > 0)
    return stress[valid], cycles[valid]


def _combine(viv_stress, viv_cycles, wm_stress, wm_cycles) -> Tuple[np.ndarray, np.ndarray]:
    """
    MATLAB's reBinHist: N_BINS bin centres spread evenly from the lowest to
    the highest stress range; each bin takes the cycles within half a bin
    width of its centre (a range on a boundary counts in both bins).
    """
    if len(viv_stress) == 0 and len(wm_stress) == 0:
        return np.array([]), np.array([])
    if len(viv_stress) == 0:
        return wm_stress, wm_cycles
    if len(wm_stress) == 0:
        return viv_stress, viv_cycles
    all_stress = np.concatenate([wm_stress, viv_stress])
    all_cycles = np.concatenate([wm_cycles, viv_cycles])
    centres = np.linspace(all_stress.min(), all_stress.max(), N_BINS)
    half = np.mean(np.diff(centres)) / 2
    binned = np.zeros(N_BINS)
    for i in range(N_BINS):
        mask = (all_stress >= centres[i] - half) & (all_stress <= centres[i] + half)
        binned[i] = all_cycles[mask].sum()
    return centres, binned
