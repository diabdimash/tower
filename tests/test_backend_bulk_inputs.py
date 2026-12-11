# tests/test_backend_bulk_inputs.py
"""Inputs for many scans at once (M6 slice 4): only what is typed changes, on every scan or none."""

from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient

from api.app import create_app
from backend.domain.assessment import AssessmentInputs
from backend.domain.bulk_inputs import BulkChange
from backend.domain.preset import Preset
from backend.services.rejected import RejectedInputs
from backend.store.scans import ScanNotFound
from backend.wiring import build_backend
from test_backend_assessments import INPUTS, synthetic_grid


@pytest.fixture
def backend(tmp_path):
    return build_backend(tmp_path)


@pytest.fixture
def scans(backend):
    """Three with inputs (two alike, one with other checks and rate), one without."""
    ids = [backend.scans.add(f'joint {i}', synthetic_grid(rows=60, seed=i)).id for i in range(4)]
    backend.scans.set_inputs(ids[0], INPUTS)
    backend.scans.set_inputs(ids[1], INPUTS)
    backend.scans.set_inputs(ids[2], INPUTS.model_copy(update={'run_burst': False, 'corrosion_rate_lml_mm_per_yr': 0.4}))
    return ids


def test_the_sheet_shows_what_they_share_and_where_they_differ(backend, scans):
    sheet = backend.bulk_inputs.sheet(scans)
    assert sheet.scans == 4 and sheet.without_inputs == [scans[3]]
    defaults = AssessmentInputs()
    rates = {INPUTS.corrosion_rate_lml_mm_per_yr, 0.4, defaults.corrosion_rate_lml_mm_per_yr}
    assert sheet.mixed['run_burst'] == 2 and sheet.mixed['corrosion_rate_lml_mm_per_yr'] == len(rates)
    assert sheet.agreed['external_diameter_in'] == INPUTS.external_diameter_in == defaults.external_diameter_in
    assert sheet.mixed['minimum_real_value_mm'] == 2   # the scan without inputs counts as the defaults (none)
    assert sheet.presets == {'': 4}
    alike = backend.bulk_inputs.sheet(scans[:2])
    assert alike.mixed == {} and alike.agreed == INPUTS.model_dump()


def test_a_change_sets_only_what_is_given(backend, scans):
    out = backend.bulk_inputs.change(BulkChange(scan_ids=scans, values={'years_service': 12.0}))
    assert sorted(out.changed) == sorted(scans) and out.unchanged == []
    for scan_id in scans:
        assert backend.scans.inputs(scan_id).years_service == 12.0
    third = backend.scans.inputs(scans[2])
    assert not third.run_burst and third.corrosion_rate_lml_mm_per_yr == 0.4   # its own values stay (v1 reset them)
    assert backend.scans.inputs(scans[3]) == AssessmentInputs(years_service=12.0)   # the defaults, with the change

    again = backend.bulk_inputs.change(BulkChange(scan_ids=scans[:2], values={'years_service': 12.0}))
    assert again.changed == [] and again.unchanged == scans[:2]


def test_a_value_refused_for_any_scan_changes_none(backend, scans):
    backend.scans.set_inputs(scans[1], INPUTS.model_copy(update={'external_diameter_in': 16.0, 'internal_diameter_in': 14.0}))
    before = {s: backend.scans.inputs(s) for s in scans}
    with pytest.raises(RejectedInputs) as refused:
        backend.bulk_inputs.change(BulkChange(scan_ids=scans, values={'nominal_wall_in': 8.5, 'years_service': 3.0}))
    [problem] = refused.value.problems   # 8.5 in is more than half joint 1's 16 in
    assert problem['loc'] == ['nominal_wall_in'] and problem['msg'].endswith(': for joint 1')
    assert {s: backend.scans.inputs(s) for s in scans} == before
    with pytest.raises(RejectedInputs):   # one the model itself refuses
        backend.bulk_inputs.change(BulkChange(scan_ids=scans, values={'nonsense': 1}))
    with pytest.raises(ScanNotFound):
        backend.bulk_inputs.change(BulkChange(scan_ids=[scans[0], 'nope'], values={'years_service': 3.0}))
    assert {s: backend.scans.inputs(s) for s in scans} == before


def test_a_preset_fills_what_it_holds_and_becomes_each_scans(backend, scans):
    preset = backend.presets.add(Preset(id='p1', name='FT-H - Booster Line', inputs={'axial_tension_kips': 7.0, 'rsfa': 0.85},
                                        created_at=datetime.now(timezone.utc)))
    out = backend.bulk_inputs.change(BulkChange(scan_ids=scans[:3], preset_id=preset.id, values={'rsfa': 0.8}))
    assert out.preset.name == 'FT-H - Booster Line' and len(out.changed) == 3
    for scan_id in scans[:3]:
        sheet = backend.scan_inputs.get(scan_id)
        assert sheet.preset.id == 'p1' and sheet.inputs.axial_tension_kips == 7.0 and sheet.inputs.rsfa == 0.8
        assert sheet.changed_from_preset == ['rsfa']   # typed over the preset
    assert backend.bulk_inputs.sheet(scans).presets == {'FT-H - Booster Line': 3, '': 1}


def test_scans_whose_answer_was_current_are_said_to_be_stale_now(backend, scans):
    backend.assessments.assess(scans[0])
    backend.assessments.assess(scans[1])
    backend.scans.set_inputs(scans[1], INPUTS.model_copy(update={'rsfa': 0.8}))   # stale already
    out = backend.bulk_inputs.change(BulkChange(scan_ids=scans[:3], values={'years_service': 4.0}))
    assert out.now_stale == [scans[0]]


def test_auto_corrosion_rates_are_shown_then_used_on_request(backend, scans):
    backend.scans.set_inputs(scans[3], AssessmentInputs(years_service=0))   # no rate: no years in service
    rates = backend.bulk_inputs.auto_rates(scans)
    assert [r.scan_id for r in rates] == scans
    for r in rates[:3]:
        assert r.rate == backend.scan_inputs.auto_corrosion_rate(r.scan_id) and r.why is None
    assert rates[3].rate is None and rates[3].why and rates[2].current_mm_per_yr == 0.4
    assert backend.scans.inputs(scans[0]) == INPUTS   # nothing saved by looking

    used = backend.bulk_inputs.use_auto_rates(scans)
    for r in rates[:3]:
        assert backend.scans.inputs(r.scan_id).corrosion_rate_lml_mm_per_yr == r.rate.rate_mm_per_yr
    assert scans[3] in used.outcome.unchanged and backend.scans.inputs(scans[3]).years_service == 0


def test_routes(backend, scans):
    client = TestClient(create_app(backend))
    assert client.post('/api/scan-inputs/sheet', json={'scan_ids': scans}).json()['without_inputs'] == [scans[3]]
    changed = client.post('/api/scan-inputs', json={'scan_ids': scans[:2], 'values': {'years_service': 10}})
    assert changed.status_code == 200 and len(changed.json()['changed']) == 2
    refused = client.post('/api/scan-inputs', json={'scan_ids': scans[:2], 'values': {'rsfa': 2}})
    assert refused.status_code == 422 and refused.json()['problems'][0]['loc'] == ['rsfa']
    assert client.post('/api/scan-inputs/sheet', json={'scan_ids': []}).status_code == 422
    rates = client.post('/api/scan-inputs/auto-corrosion-rates', json={'scan_ids': scans[:1]}).json()
    assert rates[0]['rate']['rate_mm_per_yr'] > 0
    used = client.post('/api/scan-inputs/auto-corrosion-rates/use', json={'scan_ids': scans[:1]}).json()
    assert used['outcome']['changed'] == scans[:1]


def test_a_preview_says_what_a_change_would_do_and_saves_nothing(backend, scans):
    backend.assessments.assess(scans[0])
    before = {s: backend.scans.inputs(s) for s in scans}
    told = backend.bulk_inputs.preview(BulkChange(scan_ids=scans, values={'corrosion_rate_lml_mm_per_yr': 0.4}))
    assert told.unchanged == [scans[2]] and sorted(told.changed) == sorted([scans[0], scans[1], scans[3]])
    assert told.now_stale == [scans[0]]
    assert {s: backend.scans.inputs(s) for s in scans} == before
    with pytest.raises(RejectedInputs):
        backend.bulk_inputs.preview(BulkChange(scan_ids=scans, values={'rsfa': 2}))
