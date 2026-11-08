# tests/test_backend_package_preview.py
"""
Opening a package (M7 slice 3): it is received, checked by a job, and
compared with this machine - which scans are new here and which are here
already, and for those whether the readings are the same, newer in the
package, newer here or changed on both sides, which inputs differ, and what
the package would add; whether its batch is here and how it differs; which
presets are new, here already, or taken by name. Nothing is imported.
"""

import io
import zipfile
from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient

from api.app import create_app
from backend.domain.batch import BatchDraft
from backend.domain.preset import Preset
from backend.domain.readings_edit import CellEdit, ReadingsEdit
from backend.wiring import build_backend
from test_backend_assessments import INPUTS, synthetic_grid


@pytest.fixture
def there(tmp_path):
    return build_backend(tmp_path / 'there')


@pytest.fixture
def here(tmp_path):
    return build_backend(tmp_path / 'here')


def edit(backend, scan_id, value):
    saved = backend.readings_edit.save(scan_id, ReadingsEdit(base=backend.scans.get(scan_id).fingerprint,
                                                             cells=[CellEdit(row=1, col=1, value=value)]))
    assert saved.outcome == 'saved'


def preset(id_, name):
    return Preset(id=id_, name=name, manufacturer='FT-H', inputs={'years_service': 9.0},
                  created_at=datetime(2026, 1, 1, tzinfo=timezone.utc))


def opened(here, path):
    started = here.package_import.receive(io.BytesIO(path.read_bytes()), path.name)
    assert started.state == 'working' and started.filename == path.name
    here.jobs.run(started.id)
    return here.package_import.status(started.id)


def test_a_package_of_scans_new_here(there, here, tmp_path):
    there.presets.add(preset('p1', 'FT-H - Main Tube (Slick)'))
    a = there.scans.add('joint-a', synthetic_grid(rows=60, cols=45), source_filename='a.csv')
    b = there.scans.add('joint-b', synthetic_grid(rows=60, cols=45, seed=4))
    there.scans.change_inputs(a.id, lambda _i, _p: (INPUTS, 'p1'))
    there.assessments.assess(a.id)
    batch = there.batch_service.create(BatchDraft(name='Riser A'))
    there.batch_service.move(batch.id, [a.id, b.id])
    path = there.packages.write(tmp_path / 'riser.corr', there.batch_service.scans_of(batch.id), batch.id)

    status = opened(here, path)
    assert status.state == 'ready', status.error
    p = status.preview
    assert p.filename == 'riser.corr' and p.history == 'current' and p.size_bytes == path.stat().st_size
    assert p.origin.machine and p.origin.user
    assert [(s.name, s.here) for s in p.scans] == [('joint-a', False), ('joint-b', False)]
    assert (p.new_scans, p.scans_here) == (2, 0)
    assert p.scans[0].assessments_to_add == 1 and p.scans[0].versions_to_add == 1 and p.scans[0].inputs == []
    assert (p.batch.name, p.batch.here, p.batch.scans) == ('Riser A', False, 2)
    assert [(q.name, q.status) for q in p.presets] == [('FT-H - Main Tube (Slick)', 'new')]
    assert here.scans.list() == [] and here.batches.list() == [] and here.presets.list() == []   # nothing imported


def same_scan_both_sides(there, here, name, seed):
    """One scan as both machines have it after a copy: same id, same readings."""
    scan = there.scans.add(name, synthetic_grid(rows=60, cols=45, seed=seed))
    here.scans.add(name, there.scans.grid(scan.id), scan_id=scan.id)
    return scan.id


def test_scans_here_already_say_what_differs(there, here, tmp_path):
    same = same_scan_both_sides(there, here, 'same', 1)
    theirs = same_scan_both_sides(there, here, 'theirs', 2)
    ours = same_scan_both_sides(there, here, 'ours', 3)
    both = same_scan_both_sides(there, here, 'both', 4)
    edit(there, theirs, 20.0)                 # edited there only: the package's readings build on these
    edit(here, ours, 20.0)                    # edited here only: these build on the package's
    edit(there, both, 20.0)
    edit(here, both, 21.0)                    # edited on both sides
    there.scans.set_inputs(same, INPUTS)
    here.scans.set_inputs(same, INPUTS.model_copy(update={'years_service': 14.0, 'corrosion_rate_lml_mm_per_yr': 0.315}))
    there.assessments.assess(same)
    here.scans.set_inputs(theirs, INPUTS)     # inputs only here
    path = there.packages.write(tmp_path / 'back.corr', [there.scans.get(i) for i in (same, theirs, ours, both)], None,
                                history='full')

    p = opened(here, path).preview
    by = {s.name: s for s in p.scans}
    assert all(s.here for s in p.scans) and (p.new_scans, p.scans_here) == (0, 4)
    assert [by[n].readings for n in ('same', 'theirs', 'ours', 'both')] == [
        'same', 'theirs_newer', 'ours_newer', 'both_changed']
    assert [by[n].versions_to_add for n in ('same', 'theirs', 'ours', 'both')] == [0, 1, 0, 1]
    assert [(d.name, d.here, d.package) for d in by['same'].inputs] == [
        ('corrosion_rate_lml_mm_per_yr', 0.315, INPUTS.corrosion_rate_lml_mm_per_yr),
        ('years_service', 14.0, INPUTS.years_service)]
    assert by['same'].assessments_to_add == 1
    assert by['theirs'].inputs_here and not by['theirs'].inputs_in_package and by['theirs'].inputs == []
    assert p.batch is None


def test_a_batch_here_already_and_presets_by_id_and_name(there, here, tmp_path):
    a = same_scan_both_sides(there, here, 'a', 1)
    b = same_scan_both_sides(there, here, 'b', 2)
    c = there.scans.add('c', synthetic_grid(rows=60, cols=45, seed=3)).id
    d = here.scans.add('d', synthetic_grid(rows=60, cols=45, seed=5)).id
    batch = there.batch_service.create(BatchDraft(name='Riser A'))
    there.batch_service.move(batch.id, [b, a, c])
    here.batches.add('Riser A (mine)', batch_id=batch.id)
    here.batch_service.move(batch.id, [a, b, d])           # another order, and a scan the package lacks
    for side in (there, here):
        side.presets.add(preset('p1', 'FT-H - Main Tube (Slick)'))
    there.presets.add(preset('p2', 'FT-H - Booster Line'))
    here.presets.add(preset('p9', 'FT-H - Booster Line'))   # the same name, another preset
    there.presets.add(preset('p3', 'MR-6 - Choke/Kill Line'))
    for i, p_id in ((a, 'p1'), (b, 'p2'), (c, 'p3')):
        there.scans.change_inputs(i, lambda _i, _p, p_id=p_id: (INPUTS, p_id))
    path = there.packages.write(tmp_path / 'riser.corr', there.batch_service.scans_of(batch.id), batch.id)

    p = opened(here, path).preview
    assert (p.batch.here, p.batch.here_name, p.batch.scans) == (True, 'Riser A (mine)', 3)
    assert (p.batch.missing_here, p.batch.only_here, p.batch.order_differs) == (1, 1, True)
    assert {q.name: q.status for q in p.presets} == {
        'FT-H - Main Tube (Slick)': 'here', 'FT-H - Booster Line': 'name_taken', 'MR-6 - Choke/Kill Line': 'new'}


def test_a_scan_here_in_another_batch_is_said(there, here, tmp_path):
    a = same_scan_both_sides(there, here, 'a', 1)
    batch = there.batch_service.create(BatchDraft(name='Riser A'))
    there.batch_service.move(batch.id, [a])
    other = here.batch_service.create(BatchDraft(name='Riser B'))
    here.batch_service.move(other.id, [a])
    p = opened(here, there.packages.write(tmp_path / 'p.corr', [there.scans.get(a)], batch.id)).preview
    assert (p.scans[0].here_batch.name, p.batch.here) == ('Riser B', False)


def test_a_damaged_package_fails_with_the_reason(there, here, tmp_path):
    scan = there.scans.add('joint', synthetic_grid(rows=60, cols=45))
    path = there.packages.write(tmp_path / 'one.corr', [scan], None)
    with zipfile.ZipFile(path) as z:
        members = [(i, z.read(i.filename)) for i in z.infolist()]
    with zipfile.ZipFile(path, 'w') as z:
        for info, data in members:
            z.writestr(info, data[:-40] if info.filename.endswith('.parquet') else data)
    status = opened(here, path)
    assert status.state == 'failed' and status.preview is None
    assert status.error.startswith("one.corr: joint's readings version 1")
    (tmp_path / 'not.corr').write_bytes(b'hello')
    status = opened(here, tmp_path / 'not.corr')
    assert status.state == 'failed' and status.error.startswith('not.corr is not a package')   # by the name it was sent under


def test_opening_over_http(there, here, tmp_path):
    scan = there.scans.add('joint', synthetic_grid(rows=60, cols=45))
    path = there.packages.write(tmp_path / 'one.corr', [scan], None)
    app = create_app(here)
    client = TestClient(app)
    launched = []
    app.state.launch_job = launched.append
    sent = client.post('/api/packages/received', files={'file': ('one.corr', path.read_bytes(), 'application/zip')})
    assert sent.status_code == 202 and sent.json()['state'] == 'working' and launched == [sent.json()['id']]
    here.jobs.run(sent.json()['id'])
    got = client.get(f"/api/packages/received/{sent.json()['id']}").json()
    assert got['state'] == 'ready' and got['preview']['scans'][0]['name'] == 'joint'
    assert client.get('/api/packages/received/nope').status_code == 404
