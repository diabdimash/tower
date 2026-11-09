# tests/fatigue_source_for_tests.py
"""A small stress histogram source folder, laid out as v1's histogram loader expects (D5 = 5000 ft)."""

import numpy as np


def make_source(root, zones=(1, 3), depth_ft=5000, seed=0):
    rng = np.random.default_rng(seed)
    for zone in zones:
        folder = root / f'D{depth_ft // 1000}' / f'Zone-{zone}'
        (folder / 'VIV').mkdir(parents=True, exist_ok=True)   # again: the files are written over
        (folder / 'WM').mkdir(parents=True, exist_ok=True)
        viv = np.column_stack([np.sort(rng.uniform(0.01, 0.6, 40)) * zone, rng.uniform(1, 2000, 40)])
        wm = np.column_stack([rng.uniform(1e3, 3e6, 30), np.arange(1, 31) * 0.05 * zone])
        np.savetxt(folder / 'VIV' / f'VIV-Zone-{zone}-Hist-{depth_ft}ft.csv', viv, delimiter=',',
                   header=' AMPLITUD dSig(ksi), Ncycl(-)', comments='')
        np.savetxt(folder / 'WM' / f'Zone{zone}-Hist-{depth_ft}ft.csv', wm, delimiter=',',
                   header='Ncycl, Amplitud  dSigma', comments='')
    return root
