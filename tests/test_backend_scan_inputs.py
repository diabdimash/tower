# tests/test_backend_scan_inputs.py
"""A scan's inputs as the inputs screen sets them: changes merged, rules at the changed values, presets, derived values."""

import math
import threading
from datetime import datetime, timezone

import numpy as np
import pytest

from backend.domain.assessment import AssessmentInputs
from backend.domain.preset import Preset
from backend.domain.scan import ScanGrid
from backend.domain.scan_inputs import InputsChange
from backend.services.rejected import RejectedInputs
from backend.services.scan_inputs import NoCorrosionRate
from backend.store.presets import PresetNotFound
from backend.store.scans import ScanNotFound
from backend.wiring import build_backend
from engine.corrosion.assessment import circumferential_spacing_mm
from engine.corrosion.calc_engine import CalcEngine, CalcInputs


@pytest.fixture
def backend(tmp_path):
    return build_backend(tmp_path)


@pytest.fixture
def scan(backend):
    readings = np.full((40, 16), 24.0)
    readings[5, 3] = 19.4
    grid = ScanGrid.build([f'{i * 9.5:g} mm' for i in range(40)], [f'{j * 22.5:g}' for j in range(16)], readings)
    return backend.scans.add('joint.csv', grid)


def change(backend, scan_id, **values):
    return backend.scan_inputs.change(scan_id, InputsChange(values=values))


def preset(backend, name='HMF - Main Tube (Slick)', **inputs):
    return backend.presets.add(Preset(id=name.replace(' ', '-'), name=name, category='Manufacturer',
                                      manufacturer='HMF', pipe_type='Main Tube', joint_type='Slick',
                                      inputs=inputs or {'nominal_wall_in': 0.902, 'axial_tension_kips': 20.0},
                                      created_at=datetime.now(timezone.utc)))


def problems(error):
    return {tuple(p['loc']): p['msg'] for p in error.value.problems}


# ---------------------------------------------------------------- reading and changing
def test_a_scan_without_inputs_shows_the_defaults_unsaved(backend, scan):
    sheet = backend.scan_inputs.get(scan.id)
    assert sheet.is_set is False and sheet.inputs == AssessmentInputs()
    assert sheet.preset is None and sheet.changed_from_preset == []
    assert sheet.pipe_types == ['Main Tube', 'Choke/Kill Line', 'Booster Line']
    assert backend.scans.inputs(scan.id) is None


def test_a_change_saves_those_values_over_the_rest(backend, scan):
    sheet = change(backend, scan.id, nominal_wall_in=0.902, minimum_real_value_mm=5.0)
    assert sheet.is_set and sheet.inputs.nominal_wall_in == 0.902 and sheet.inputs.minimum_real_value_mm == 5.0
    assert backend.scans.inputs(scan.id) == AssessmentInputs(nominal_wall_in=0.902, minimum_real_value_mm=5.0).derived()
    assert sheet.inputs.internal_diameter_in == 19.446 == sheet.derived.internal_diameter_in   # 21.25 - 2 x 0.902
    cleared = change(backend, scan.id, minimum_real_value_mm=None)
    assert cleared.inputs.minimum_real_value_mm is None and cleared.inputs.nominal_wall_in == 0.902


def test_changes_from_two_windows_to_different_inputs_both_land(backend, scan):
    def write(field, value):
        for _ in range(20):
            change(backend, scan.id, **{field: value})

    threads = [threading.Thread(target=write, args=('years_service', 12.0)),
               threading.Thread(target=write, args=('water_depth_ft', 6000.0))]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    saved = backend.scans.inputs(scan.id)
    assert (saved.years_service, saved.water_depth_ft) == (12.0, 6000.0)


def test_values_the_inputs_cannot_hold_are_rejected_and_nothing_is_saved(backend, scan):
    change(backend, scan.id, years_service=12.0)
    with pytest.raises(RejectedInputs) as e:
        change(backend, scan.id, years_service=-1, global_window_points=2.5, nominal_wal_in=1.0, s_mm=4.0)
    found = problems(e)
    assert set(found) == {('years_service',), ('global_window_points',), ('nominal_wal_in',)}
    assert backend.scans.inputs(scan.id).years_service == 12.0 and backend.scans.inputs(scan.id).s_mm == 9.5


@pytest.mark.parametrize('values, at', [
    ({'internal_diameter_in': 19.0}, 'internal_diameter_in'),   # worked out, never typed
    ({'external_diameter_in': 1.5}, 'external_diameter_in'),     # a wall of 1 in leaves no bore
    ({'nominal_wall_in': 11.0}, 'nominal_wall_in'),
    ({'weld_efficiency_ec': 1.2}, 'weld_efficiency_ec'),
    ({'rsfa': 0}, 'rsfa'),
    ({'corrosion_rate_lml_mm_per_yr': -0.1}, 'corrosion_rate_lml_mm_per_yr'),
    ({'global_window_step_points': 0}, 'global_window_step_points'),
    ({'minimum_real_value_mm': -2}, 'minimum_real_value_mm'),
    ({'pipe_type': 'Main Pipe'}, 'pipe_type'),
])
def test_values_that_make_no_engineering_sense_are_rejected_at_that_input(backend, scan, values, at):
    with pytest.raises(RejectedInputs) as e:
        change(backend, scan.id, **values)
    assert list(problems(e)) == [(at,)]
    assert backend.scans.inputs(scan.id) is None


def test_the_rules_apply_to_values_being_changed_not_to_inputs_saved_before(backend, scan):
    # v1 has runs with pipe types since renamed
    backend.scans.set_inputs(scan.id, AssessmentInputs(pipe_type='Main Pipe'))
    assert change(backend, scan.id, years_service=10.0).inputs.pipe_type == 'Main Pipe'
    with pytest.raises(RejectedInputs) as e:
        change(backend, scan.id, external_diameter_in=1.5)   # the wall rule is about this one too
    assert list(problems(e)) == [('external_diameter_in',)]


def test_the_internal_diameter_is_saved_worked_out_from_the_outer_and_the_wall(backend, scan):
    # however the inputs come (v1, a preset, a package), the saved ID is OD - 2 x wall
    backend.scans.set_inputs(scan.id, AssessmentInputs(external_diameter_in=6.5, internal_diameter_in=4.5, nominal_wall_in=0.5))
    assert backend.scans.inputs(scan.id).internal_diameter_in == 5.5
    assert change(backend, scan.id, nominal_wall_in=1.0).inputs.internal_diameter_in == 4.5


def test_an_unknown_scan(backend):
    with pytest.raises(ScanNotFound):
        backend.scan_inputs.get('nope')
    with pytest.raises(ScanNotFound):
        change(backend, 'nope', years_service=1.0)


# ---------------------------------------------------------------- presets
def test_a_preset_fills_its_inputs_and_what_is_changed_since_is_named(backend, scan):
    change(backend, scan.id, water_depth_ft=8000.0, nominal_wall_in=1.1)
    p = preset(backend)
    sheet = backend.scan_inputs.apply_preset(scan.id, p.id)
    assert sheet.preset.name == 'HMF - Main Tube (Slick)' and sheet.changed_from_preset == []
    assert sheet.inputs.nominal_wall_in == 0.902 and sheet.inputs.axial_tension_kips == 20.0
    assert sheet.inputs.water_depth_ft == 8000.0   # not in the preset: kept

    sheet = change(backend, scan.id, axial_tension_kips=25.0)
    assert sheet.preset.id == p.id and sheet.changed_from_preset == ['axial_tension_kips']
    assert change(backend, scan.id, axial_tension_kips=20.0).changed_from_preset == []


def test_a_preset_does_not_change_the_inputs_fingerprint(backend, scan):
    p = preset(backend)
    by_preset = backend.scan_inputs.apply_preset(scan.id, p.id).inputs
    other = build_backend(backend.data_root / 'other')
    other_scan = other.scans.add('joint.csv', backend.scans.grid(scan.id))
    typed = other.scan_inputs.change(other_scan.id, InputsChange(values={'nominal_wall_in': 0.902,
                                                                          'axial_tension_kips': 20.0})).inputs
    assert by_preset.fingerprint == typed.fingerprint


def test_an_unknown_preset_changes_nothing(backend, scan):
    with pytest.raises(PresetNotFound):
        backend.scan_inputs.apply_preset(scan.id, 'nope')
    assert backend.scans.inputs(scan.id) is None


# ---------------------------------------------------------------- derived values
def test_derived_values_are_the_engines(backend, scan):
    sheet = change(backend, scan.id, internal_diameter_in=19.25, pipe_type='Booster Line',
                   top_internal_pressure_psi=500.0, internal_mud_ppg=13.67, water_depth_ft=12000.0)
    d = sheet.derived
    grid = backend.scans.grid(scan.id).as_engine_grid()
    assert d.c_mm == circumferential_spacing_mm(sheet.inputs.to_engine(), grid) == round(math.pi * 19.25 * 25.4 / 16, 3)
    assert d.nominal_wall_mm == pytest.approx(25.4) and d.corrosion_rate_floor_mm_per_yr == 0.285

    out = CalcEngine().compute(CalcInputs.from_dict(sheet.inputs.to_engine()), grid, 9.5, d.c_mm)
    assert out['bottom_internal_pressure_mud_psi'] == round(d.bottom_internal_pressure_psi, 3)
    assert out['bottom_external_pressure_water_psi'] == round(d.bottom_external_pressure_psi, 3)
    assert out['differential_pressure_psi'] == round(d.differential_pressure_psi, 3)


# ---------------------------------------------------------------- auto corrosion rate
def test_the_auto_corrosion_rate_says_how_it_was_worked_out(backend, scan):
    change(backend, scan.id, nominal_wall_in=1.0, years_service=10.0, pipe_type='Main Tube')
    rate = backend.scan_inputs.auto_corrosion_rate(scan.id)
    assert rate.thinnest_reading_mm == 19.4 and rate.nominal_wall_mm == pytest.approx(25.4)
    assert rate.calculated_mm_per_yr == pytest.approx(0.6) and rate.rate_mm_per_yr == 0.6 and not rate.floored
    assert rate.valid_readings == 640 and rate.years_service == 10.0
    assert backend.scans.inputs(scan.id).corrosion_rate_lml_mm_per_yr == 0.201   # not saved


def test_the_auto_corrosion_rate_is_raised_to_the_pipe_types_floor(backend, scan):
    change(backend, scan.id, nominal_wall_in=1.0, years_service=100.0, pipe_type='Booster Line')
    rate = backend.scan_inputs.auto_corrosion_rate(scan.id)
    assert rate.floored and rate.rate_mm_per_yr == 0.285 and rate.calculated_mm_per_yr == pytest.approx(0.06)


def test_no_auto_corrosion_rate_says_why(backend, scan):
    change(backend, scan.id, years_service=0.0)
    with pytest.raises(NoCorrosionRate, match='Years in service'):
        backend.scan_inputs.auto_corrosion_rate(scan.id)

