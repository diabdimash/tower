# tests/test_backend_presets.py
"""Managing presets (M6 slice 5): made, edited and deleted; a scan filled from one never changes with it."""

from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from api.app import create_app
from backend.domain.bulk_inputs import BulkChange
from backend.domain.preset import Preset, PresetDraft
from backend.services.rejected import RejectedInputs
from backend.store.presets import PresetNameTaken, PresetNotFound
from backend.wiring import build_backend
from test_backend_assessments import INPUTS, synthetic_grid

DRAFT = PresetDraft(name='Merton - Main Tube (Slick)', manufacturer='Merton', pipe_type='Main Tube', joint_type='Slick',
                    inputs={'external_diameter_in': 21.25, 'internal_diameter_in': 19.25, 'axial_tension_kips': 9.0})


@pytest.fixture
def backend(tmp_path):
    return build_backend(tmp_path)


def test_a_preset_is_made_and_offered_like_v1s(backend):
    made = backend.preset_service.create(DRAFT)
    assert (made.category, made.manufacturer, made.pipe_type, made.joint_type) == ('Custom', 'Merton', 'Main Tube', 'Slick')
    assert made.inputs == DRAFT.inputs and made in backend.presets.list()
    with pytest.raises(PresetNameTaken):
        backend.preset_service.create(DRAFT.model_copy(update={'manufacturer': 'Other'}))
    with pytest.raises(RejectedInputs):
        backend.preset_service.create(DRAFT.model_copy(update={'name': 'x', 'pipe_type': 'Hose'}))
    for bad in ({'name': '  '}, {'manufacturer': ''}, {'inputs': {'nonsense': 1}}, {'inputs': {'rsfa': 'high'}}):
        with pytest.raises(ValidationError):
            PresetDraft(**{**DRAFT.model_dump(), **bad})
    assert PresetDraft(**{**DRAFT.model_dump(), 'joint_type': ' '}).joint_type is None


def test_editing_a_preset_never_changes_a_scan(backend):
    preset = backend.preset_service.create(DRAFT)
    scans = [backend.scans.add(f'joint {i}', synthetic_grid(rows=60, seed=i)).id for i in range(3)]
    backend.bulk_inputs.change(BulkChange(scan_ids=scans[:2], preset_id=preset.id))
    backend.scans.set_inputs(scans[2], INPUTS)
    [use] = backend.preset_service.overview().presets
    assert (use.scans, use.differ, use.from_v1) == (2, 0, False)

    edited = backend.preset_service.update(preset.id, DRAFT.model_copy(update={'name': 'Merton MT', 'inputs': {**DRAFT.inputs, 'axial_tension_kips': 12.0}}))
    assert edited.name == 'Merton MT' and edited.inputs['axial_tension_kips'] == 12.0
    for scan_id in scans[:2]:
        sheet = backend.scan_inputs.get(scan_id)
        assert sheet.inputs.axial_tension_kips == 9.0 and sheet.preset.name == 'Merton MT'
        assert sheet.changed_from_preset == ['axial_tension_kips']   # where it differs from the preset now
    [use] = backend.preset_service.overview().presets
    assert (use.scans, use.differ) == (2, 2)

    backend.bulk_inputs.change(BulkChange(scan_ids=scans[:1], preset_id=preset.id))   # applied again
    assert backend.preset_service.overview().presets[0].differ == 1
    with pytest.raises(PresetNotFound):
        backend.preset_service.update('nope', DRAFT)


def test_deleting_a_preset_leaves_its_scans_inputs(backend):
    preset = backend.preset_service.create(DRAFT)
    other = backend.preset_service.create(DRAFT.model_copy(update={'name': 'Other'}))
    scan = backend.scans.add('joint', synthetic_grid(rows=60)).id
    backend.bulk_inputs.change(BulkChange(scan_ids=[scan], preset_id=preset.id))
    before = backend.scans.inputs(scan)
    told = backend.preset_service.delete(preset.id)
    assert (told.name, told.scans_left) == ('Merton - Main Tube (Slick)', 1)
    assert backend.scans.inputs(scan) == before and backend.scan_inputs.get(scan).preset is None
    assert [p.id for p in backend.presets.list()] == [other.id]
    with pytest.raises(PresetNotFound):
        backend.preset_service.delete(preset.id)


def test_a_preset_holds_its_pipe_type_and_never_a_scans_rate_or_years(backend):
    made = backend.preset_service.create(DRAFT.model_copy(update={'name': 'n', 'inputs': {
        'nominal_wall_in': 0.9, 'corrosion_rate_lml_mm_per_yr': 0.3, 'years_service': 4.0, 'internal_diameter_in': 19.0}}))
    assert made.inputs == {'nominal_wall_in': 0.9, 'pipe_type': 'Main Tube'}


def test_v1s_riser_presets_are_added_once_and_fixed(backend):
    added = backend.preset_service.add_riser_presets()
    assert len(added) == 12 and backend.preset_service.add_riser_presets() == []
    by_name = {p.name: p for p in backend.presets.list()}
    buoyant = by_name['HMF - Main Tube (Buoyant)']
    assert buoyant.inputs['nominal_wall_in'] == 0.875 and buoyant.inputs['collapse_pressure_psi'] == 1996.0
    assert by_name['MR-6 - Choke/Kill Line'].inputs['von_mises_bottom_pressure_psi'] == 15000.0
    assert all('years_service' not in p.inputs and p.inputs['pipe_type'] == p.pipe_type for p in added)


def test_a_v1_preset_is_edited_like_any_other_and_kept_by_a_new_import(backend):
    v1 = Preset(id='v1p', name='FT-H - Booster Line', category='Manufacturer', manufacturer='FT-H', pipe_type='Booster Line',
                inputs={'axial_tension_kips': 9.0}, created_at=datetime.now(timezone.utc))
    backend.presets.add(v1, v1_id='abc')
    assert backend.preset_service.overview().presets[0].from_v1
    backend.preset_service.update('v1p', PresetDraft(name='FT-H BL', manufacturer='FT-H', pipe_type='Booster Line', inputs={'axial_tension_kips': 10.0}))
    backend.presets.add(v1, v1_id='abc')   # imported again: the edit stays
    assert backend.presets.get('v1p').name == 'FT-H BL' and backend.presets.get('v1p').inputs == {'axial_tension_kips': 10.0, 'pipe_type': 'Booster Line'}


def test_routes(backend):
    client = TestClient(create_app(backend))
    made = client.post('/api/presets', json=DRAFT.model_dump())
    assert made.status_code == 201
    preset_id = made.json()['id']
    assert client.post('/api/presets', json=DRAFT.model_dump()).status_code == 409
    assert client.post('/api/presets', json={**DRAFT.model_dump(), 'name': 'y', 'inputs': {'rsfa': 'x'}}).status_code == 422
    overview = client.get('/api/presets/overview').json()
    assert overview['presets'][0]['preset']['id'] == preset_id and 'Main Tube' in overview['pipe_types']
    assert client.put(f'/api/presets/{preset_id}', json={**DRAFT.model_dump(), 'name': 'Renamed'}).json()['name'] == 'Renamed'
    assert client.delete(f'/api/presets/{preset_id}').json()['scans_left'] == 0
    assert client.delete(f'/api/presets/{preset_id}').status_code == 404


def test_a_v1_preset_whose_name_is_taken_is_kept_under_another(backend):
    backend.preset_service.create(PresetDraft(name='FT-H - Booster Line', manufacturer='FT-H', pipe_type='Booster Line', inputs={'rsfa': 0.9}))
    v1 = Preset(id='v1p', name='FT-H - Booster Line', manufacturer='FT-H', pipe_type='Booster Line', inputs={'axial_tension_kips': 9.0},
                created_at=datetime.now(timezone.utc))
    assert backend.presets.add(v1, v1_id='abc').name == 'FT-H - Booster Line (from v1)'
    assert backend.presets.add(v1, v1_id='abc').name == 'FT-H - Booster Line (from v1)'   # again: the same one
    again = Preset(id='v1q', name='FT-H - Booster Line', manufacturer='FT-H', pipe_type='Booster Line', inputs={'rsfa': 1.0},
                   created_at=datetime.now(timezone.utc))
    assert backend.presets.add(again, v1_id='def').name == 'FT-H - Booster Line (from v1, 2)'
