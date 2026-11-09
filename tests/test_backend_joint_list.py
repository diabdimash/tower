# tests/test_backend_joint_list.py
"""
Joint lists (M8 slice 8): read as v1's JointLoader reads them, except where v1
quietly took a default; then previewed and imported as a flaw batch through
the API, with a fatigue preset and a histogram source.
"""

import openpyxl
import pytest
from fastapi.testclient import TestClient

from api.app import create_app
from app.services.fatigue.joint_loader import JointLoader
from backend.store.joint_list import read_joint_list
from backend.store.measurement_files import UnreadableFile
from backend.wiring import build_backend
from fatigue_source_for_tests import make_source

HEAD = [
    [None] * 9,
    [None, 'BS 7910', None, None, None, None, None, None, 'API 579'],
    [None, 'Main Tube'],
    ['Joint #', 'Weld ID', 'Flaw size', None, 'Embedment', 'Type', 'Zone', 'Life to Frac', 'Min.Eff WT'],
    [None, None, 'a', '2c', 'p'],
]

# Rows from 6 on: v1 and v2 read each the same, except those marked
ROWS = [
    ['J-001', 'B', 1.6, 4, 0, 'EXTERNAL', 'A'],
    ['J-002', 'a', 2.5, 10, None, 'INT', 'C'],                 # a blank p is 0 (both)
    ['J-003', 'C', 1.2, 6, 3.5, 'EMBEDDED', 'E'],
    ['Standard1', 'A', 4, 4, 0.01, 'PLT', 'A'],
    [None, None, None, None, None, None, None],                # blank: skipped (both)
    ['J-004', 'D', 1, 2, 0, 'EXT', 'A'],                       # no weld D (both refuse)
    ['J-005', 'B', 'deep', 2, 0, 'EXT', 'A'],                  # a isn't a number (both refuse)
    ['J-006', 'B', 1, 0, 0, 'EXT', 'A'],                       # 2c of 0 (both refuse)
    ['J-007', 'B', 1, 2, 0, 'SIDEWAYS', 'A'],                  # no such type (both refuse)
    ['J-008', 'B', 1, 2, 0, 'EXT', 'F'],                       # no zone F (both refuse)
    ['J-009', 'B', 1, 2, 'shallow', 'EXT', 'B'],               # v1: p = 0; v2 refuses
    ['J-010', 'B', 1, 2, 0, 'EMB', 'B'],                       # v1 assesses an embedded crack at p = 0; v2 refuses
    ['J-011', 'B', 1, 2, 0, 'EXT', '2'],                       # a zone as text 1-5 (both)
    [12, 'B', 1, 2, 0, 'EXT', 3],                              # numbers typed as such, in columns that also hold text (both)
]
V2_ONLY_REFUSED = {'J-009', 'J-010'}


def workbook(path, rows=ROWS, sheet='input'):
    book = openpyxl.Workbook()
    ws = book.active
    ws.title = sheet
    for r in HEAD + rows:
        ws.append(r)
    book.save(path)
    return path


def test_read_as_v1_reads_except_where_v1_took_a_default(tmp_path):
    path = workbook(tmp_path / 'joints.xlsx')
    v2 = read_joint_list(path.read_bytes(), path.name)
    v1 = JointLoader().load_from_file(path)
    assert v2.sheet == 'input'

    v1_rows = {j.joint_id: j for j in v1.valid_joints}
    v2_rows = {r.name: r for r in v2.rows}
    for name, j in v1_rows.items():
        if name in V2_ONLY_REFUSED:
            continue
        r = v2_rows[name]
        assert (r.weld_type, r.crack_location, r.zone) == (j.weld_type.value, j.crack_location.value, j.zone.value), name
        assert (r.initial_a_mm, r.initial_2c_mm, r.embedment_p_mm) == pytest.approx(
            (j.initial_crack.depth_mm, j.initial_crack.half_length_mm * 2, j.initial_crack.embedment_mm)), name
    assert set(v2_rows) <= set(v1_rows) and set(v1_rows) - set(v2_rows) == V2_ONLY_REFUSED

    # The same rows refused, by the same row numbers, but for v2's own choices above
    v1_refused = {row for row, _, _ in v1.invalid_rows}
    v2_refused = {r.row: r for r in v2.refused}
    assert set(v2_refused) - v1_refused == {16, 17}                 # J-009, J-010
    assert v1_refused <= set(v2_refused)
    assert v2_refused[11].why == 'weld ID "D" is not A, B or C' and v2_refused[11].name == 'J-004'
    assert v2_refused[16].why == 'the embedment p = "shallow" is not a number'
    assert v2_refused[17].why == 'an embedded crack needs its embedment p, more than 0'


def test_a_column_of_numbers_alone_is_read_as_whole_numbers(tmp_path):
    # Joint ids and zones all numbers, with a blank row: pandas reads them as 7.0 and 3.0, so v1 named the
    # flaw "7.0" and refused zone "3.0"; v2 reads 7 and zone C
    path = workbook(tmp_path / 'numbers.xlsx', rows=[[7, 'B', 1, 2, 0, 'EXT', 3], [None] * 7, [8, 'B', 1, 2, 0, 'EXT', 1]])
    v2 = read_joint_list(path.read_bytes(), path.name)
    assert [(r.name, r.zone) for r in v2.rows] == [('7', 'C'), ('8', 'A')] and v2.refused == []
    v1 = JointLoader().load_from_file(path)
    assert v1.valid_joints == [] and len(v1.invalid_rows) == 2


def test_the_input_sheet_in_any_case_else_the_first(tmp_path):
    other = workbook(tmp_path / 'other.xlsx', sheet='Joints')
    assert read_joint_list(other.read_bytes(), other.name).sheet == 'Joints'
    upper = workbook(tmp_path / 'upper.xlsx', sheet='INPUT')
    assert len(read_joint_list(upper.read_bytes(), upper.name).rows) == len(read_joint_list(other.read_bytes(), other.name).rows)


def test_what_is_not_a_joint_list(tmp_path):
    with pytest.raises(UnreadableFile):
        read_joint_list(b'not a workbook', 'x.xlsx')
    book = openpyxl.Workbook()
    for r in [['a', 'b']] * 8:
        book.active.append(r)
    book.save(tmp_path / 'narrow.xlsx')
    with pytest.raises(UnreadableFile, match='columns A to G'):
        read_joint_list((tmp_path / 'narrow.xlsx').read_bytes(), 'narrow.xlsx')


# ---------------------------------------------------------------- preview and import

@pytest.fixture
def client(tmp_path):
    return TestClient(create_app(build_backend(tmp_path / 'v2')))


@pytest.fixture
def source(client, tmp_path):
    folder = make_source(tmp_path / 'Brava', zones=(1, 2, 3))   # A, B, C at 5000 ft
    return client.post('/api/histogram-sources', json={'name': 'Brava', 'folder': str(folder)}).json()


def send(client, path, route, **fields):
    with open(path, 'rb') as f:
        return client.post(f'/api/joint-lists/{route}', files={'file': (path.name, f)},
                           data={k: str(v) for k, v in fields.items() if v is not None})


def test_preview_says_every_row_refused_and_why_before_anything_is_made(client, source, tmp_path):
    rows = [
        ['J-1', 'B', 1.6, 4, 0, 'EXT', 'A'],
        ['J-2', 'A', 2, 8, 3, 'EMB', 'C'],
        ['J-3', 'B', 30, 60, 0, 'INT', 'A'],          # deeper than the preset's 28.6 mm wall
        ['J-4', 'B', 1, 2, 0, 'EXT', 'E'],            # the source has no zone E at 5000 ft
        ['J-5', 'Q', 1, 2, 0, 'EXT', 'A'],            # the joint list refuses it
        ['J-1', 'C', 1, 2, 0, 'EXT', 'B'],            # a joint id again: noted, not refused
    ]
    path = workbook(tmp_path / 'Riser A joints.xlsx', rows=rows)
    preset = client.post('/api/fatigue-presets', json={'name': 'X80', 'inputs': {'wall_thickness_mm': 28.6, 'max_years': 40}}).json()
    preview = send(client, path, 'preview', source_id=source['id'], water_depth_ft=5000, preset_id=preset['id'])
    assert preview.status_code == 200, preview.json()
    p = preview.json()
    assert [f['name'] for f in p['flaws']] == ['J-1', 'J-2', 'J-1']
    assert {r['name']: r['why'] for r in p['refused']} == {
        'J-3': 'the crack depth a (30 mm) must be less than the wall (28.6 mm)',
        'J-4': 'Brava has no zone E histogram at 5000 ft',
        'J-5': 'weld ID "Q" is not A, B or C',
    }
    assert p['notes'] == ['Joint ids used more than once (each is its own flaw): J-1']
    assert client.get('/api/flaw-batches').json() == [] and client.get('/api/flaws').json() == []   # nothing made

    bad_depth = send(client, path, 'preview', source_id=source['id'], water_depth_ft=6000)
    assert bad_depth.status_code == 422 and 'no histograms at 6000 ft (it has: 5000 ft)' in bad_depth.json()['detail']
    assert send(client, path, 'preview', source_id='nope', water_depth_ft=5000).status_code == 404


def test_import_makes_the_flaw_batch_of_the_readable_rows(client, source, tmp_path):
    rows = [['J-1', 'B', 1.6, 4, 0, 'EXT', 'A'], ['J-2', 'A', 2, 8, 3, 'EMB', 'C'], ['J-3', 'Q', 1, 2, 0, 'EXT', 'A']]
    path = workbook(tmp_path / 'Riser A joints.xlsx', rows=rows)
    preset = client.post('/api/fatigue-presets', json={'name': 'X80', 'inputs': {'max_years': 40}}).json()
    made = send(client, path, 'import', source_id=source['id'], water_depth_ft=5000, preset_id=preset['id'], batch_name='Riser A')
    assert made.status_code == 201, made.json()
    m = made.json()
    assert m['batch']['name'] == 'Riser A' and m['batch']['n_flaws'] == 2 and m['flaws'] == 2
    assert [r['name'] for r in m['refused']] == ['J-3']

    flaws = client.get(f"/api/flaw-batches/{m['batch']['id']}/flaws").json()
    assert [(f['name'], f['state'], f['preset']['name'], f['histogram']['zone']) for f in flaws] == [
        ('J-1', 'never', 'X80', 'A'), ('J-2', 'never', 'X80', 'C')]
    sheet = client.get(f"/api/flaws/{flaws[1]['id']}").json()
    assert sheet['inputs']['max_years'] == 40 and sheet['inputs']['weld_type'] == 'A'
    assert (sheet['inputs']['crack_location'], sheet['inputs']['initial_a_mm'], sheet['inputs']['embedment_p_mm']) == ('EMB', 2, 3)
    assert sheet['changed_from_preset'] == [] and sheet['flaw']['histogram']['source_name'] == 'Brava'

    nothing = workbook(tmp_path / 'none.xlsx', rows=[['J-9', 'Q', 1, 2, 0, 'EXT', 'A']])
    refused = send(client, nothing, 'import', source_id=source['id'], water_depth_ft=5000, batch_name='x')
    assert refused.status_code == 422 and 'no row that can be a flaw' in refused.json()['detail']
