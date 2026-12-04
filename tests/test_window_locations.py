# tests/test_window_locations.py
"""Where in a window collapse and burst govern: the weakest point and the lowest-RSF subsection."""

from engine.corrosion.assessment import assess
from engine.corrosion.pipeline_analysis.data_structures import ExternalPressureParams, InternalPressureParams
from engine.corrosion.pipeline_analysis.global_analysis import (
    global_external_pressure_analysis_detailed, global_internal_pressure_analysis_detailed)

S = 24.9
# a 30-point axial profile, sound but for a dip near its end (points 24 to 27)
PROFILE = [22.0] * 24 + [17.0, 15.5, 15.0, 16.5] + [22.0] * 2


def burst(profile):
    p = InternalPressureParams(dnom_int_mm=19.5 * 25.4, t_nom_mm=22.225, lost_mm=1.0, rsfa=0.9, s_long_grid_mm=S,
                               t_min_req_mm=19.58, sy_pa=80000 * 6894.76, inter_design_pressure_pa=3800 * 6894.76,
                               corrosion_rate_mm_per_yr=0.231, corrosion_rate_ml_mm_per_yr=0.231)
    return global_internal_pressure_analysis_detailed(p, profile, min(profile))


def collapse(profile):
    p = ExternalPressureParams(dnom_ext_in=21.25, t_nom_in=0.875, lost_in=1.0 / 25.4, s_long_grid_in=S / 25.4,
                               total_length_in=len(profile) * S / 25.4, sy_psi=80000, design_collapse_psi=1537,
                               axial_tension_kips=1465, corrosion_rate_in_per_yr=0.231 / 25.4,
                               corrosion_rate_ml_in_per_yr=0.231 / 25.4)
    return global_external_pressure_analysis_detailed(p, profile)


def test_burst_says_where_its_lowest_rsf_sits_even_past_the_subsections_it_keeps():
    r = burst(PROFILE)
    assert r.rsf_min_from_mm < 24 * S and r.rsf_min_to_mm > 26 * S    # the span takes in the dip
    assert r.rsf_min_from_mm < r.rsf_min_to_mm
    kept = [sr for sr in r.subsection_results if sr.year == r.year_summaries[-1].year]
    assert len(kept) == 100                                               # the engine keeps only the first 100
    assert all(sr.reference_point_num < 24 for sr in kept)                # none of them reach the dip


def test_burst_span_moves_with_the_dip():
    early = burst([22.0] * 2 + [17.0, 15.5, 15.0, 16.5] + [22.0] * 24)
    late = burst(PROFILE)
    assert early.rsf_min_to_mm < late.rsf_min_from_mm


def test_collapse_names_its_weakest_point_of_the_last_year():
    r = collapse(PROFILE)
    last = r.year_progression[-1].year
    points = [pr for pr in r.point_results if pr.year == last]
    weakest = min(points, key=lambda pr: pr.allowable_collapse_psi)
    assert r.weakest_allowable_psi == weakest.allowable_collapse_psi
    assert r.weakest_point_mm == weakest.si_position_mm
    assert 24 * S <= r.weakest_point_mm <= 28 * S                         # at the dip
    assert r.weakest_allowable_psi < r.mawpr_psi                          # one point is weaker than the window as a whole


def test_window_results_carry_the_locations_and_no_made_up_allowable():
    scan = [[25.0] * 45 for _ in range(60)]
    for row in range(40, 44):
        for col in range(20, 30):
            scan[row][col] = 19.0
    inputs = {'external_diameter_in': 21.25, 'internal_diameter_in': 19.25, 'nominal_wall_in': 1.0,
              'run_cf_bottom': False, 'run_cf_top': False, 'global_start_col_points': 0}
    windows = assess(scan, inputs)['windows']
    for w in windows['collapse']:
        assert 'allowable_collapse_psi' not in w
        assert {'weakest_point_mm', 'weakest_allowable_psi'} <= w.keys()
    for w in windows['burst']:
        assert w['rsf_min_from_mm'] <= w['rsf_min_to_mm']
