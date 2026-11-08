# tests/test_backend_package_copies.py
"""
Importing a package as copies (M7 slice 4, ADR 0009): new scans with new
ids, unrelated to anything here, carrying the package's readings versions,
inputs, preset, assessments (with their window rows) and v1 results, each
version and assessment saying where it came from; a new batch in the
package's order. Done by a job, one item per scan, safe to run again.
"""

import io
from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient

from api.app import create_app
from backend.domain.batch import BatchDraft
from backend.domain.package_import import ImportOrder
from backend.domain.preset import Preset
from backend.domain.readings_edit import CellEdit, ReadingsEdit
from backend.domain.v1_import import V1Result, V1Scan
from backend.services.package_import import PackageNotReady
from backend.wiring import build_backend
from test_backend_assessments import INPUTS, synthetic_grid


@pytest.fixture
def there(tmp_path):
    return build_backend(tmp_path / 'there')


@pytest.fixture
def here(tmp_path):
    return build_backend(tmp_path / 'here')


def edit(backend, scan_id, value):
    backend.readings_edit.save(scan_id, ReadingsEdit(base=backend.scans.get(scan_id).fingerprint,
                                                     cells=[CellEdit(row=1, col=1, value=value)]))


def preset(id_, name):
    return Preset(id=id_, name=name, manufacturer='FT-H', inputs={'years_service': 9.0},
                  created_at=datetime(2026, 1, 1, tzinfo=timezone.utc))


def a_package(there, tmp_path, name='riser.corr'):
    """Riser A: 'joint' (preset p1, assessed on version 2 then edited to 3, a v1 result) and 'other'."""
    there.presets.add(preset('p1', 'FT-H - Main Tube (Slick)'))
    joint = there.scans.add('joint', synthetic_grid(rows=60, cols=45), source_filename='joint.csv')
    other = there.scans.add('other', synthetic_grid(rows=60, cols=45, seed=4))
    there.scans.change_inputs(joint.id, lambda _i, _p: (INPUTS, 'p1'))
    edit(there, joint.id, 20.0)
    there.assessments.assess(joint.id)
    edit(there, joint.id, 21.0)
    there.v1_import.imports.record(
        V1Scan(scan_id=joint.id, v1_dataset_id='d1', v1_session_ids=[], v1_batch_items=[],
               imported_at=datetime(2026, 2, 1, tzinfo=timezone.utc), notes=[]),
        [V1Result(id='a1', scan_id=joint.id, kept_for='batch item', shown_by_v1=True, made_at=None,
                  readings_changed=False, v1_inputs={}, inputs=None, results={'min_remaining_life': 8.0})], [])
    batch = there.batch_service.create(BatchDraft(name='Riser A'))
    there.batch_service.move(batch.id, [other.id, joint.id])
    path = there.packages.write(tmp_path / name, there.batch_service.scans_of(batch.id), batch.id)
    return path, batch, joint, other


def received(here, path):
    started = here.package_import.receive(io.BytesIO(path.read_bytes()), path.name)
    here.jobs.run(started.id)
    assert here.package_import.status(started.id).state == 'ready'
    return started.id


def copied(here, received_id):
    run = here.package_import.start(received_id, ImportOrder(mode='copy'))
    assert run.state == 'working' and run.total == len(here.package_import.status(received_id).preview.scans)
    here.jobs.run(run.job_id)
    done = here.package_import.import_status(run.job_id)
    assert (done.state, done.done, done.failures) == ('finished', run.total, [])
    return done


def test_copies_carry_everything_with_new_ids_and_their_origin(there, here, tmp_path):
    path, batch, joint, other = a_package(there, tmp_path)
    done = copied(here, received(here, path))

    [copy_batch] = here.batches.list()
    assert copy_batch.id != batch.id and copy_batch.name == 'Riser A' and done.batch_id == copy_batch.id
    order = here.batches.scan_ids(copy_batch.id)
    assert [here.scans.get(i).name for i in order] == ['other', 'joint'] and done.scan_ids == order
    copy = here.scans.get(order[1])
    assert copy.id != joint.id and copy.source_filename == 'joint.csv'
    assert (copy.fingerprint, copy.version) == (there.scans.get(joint.id).fingerprint, 3)

    theirs = there.scans.versions(joint.id)
    ours = here.scans.versions(copy.id)
    assert [(v.number, v.fingerprint, v.made_from) for v in ours] == [
        (v.number, v.fingerprint, v.made_from) for v in theirs[1:]]   # the packed ones: current, and the answer's
    assert all(v.origin.package == 'riser.corr' and v.origin.machine for v in ours)
    assert here.scans.grid(copy.id, theirs[1].fingerprint).fingerprint == theirs[1].fingerprint

    assert here.scans.inputs(copy.id) == INPUTS and here.scans.inputs_preset_id(copy.id) == 'p1'
    assert here.presets.get('p1').name == 'FT-H - Main Tube (Slick)'
    [answer] = here.assessments.store.for_scan(copy.id)
    [original] = there.assessments.store.for_scan(joint.id)
    assert answer.id != original.id and answer.scan_id == copy.id and answer.origin.package == 'riser.corr'
    assert answer.model_dump(exclude={'id', 'scan_id', 'origin'}) == original.model_dump(exclude={'id', 'scan_id', 'origin'})
    assert ([w.model_dump() for w in here.assessments.store.windows(answer.id)]
            == [w.model_dump() for w in there.assessments.store.windows(original.id)])
    [state] = here.assessments.states(copy.id)
    assert state.readings_changed and state.readings_version == 2   # stale here as it was there
    [v1] = here.v1_import.imports.results(copy.id)
    assert v1.id != 'a1' and v1.results == {'min_remaining_life': 8.0}


def test_copies_again_are_more_copies(there, here, tmp_path):
    path, *_ = a_package(there, tmp_path)
    first = copied(here, received(here, path))
    second = copied(here, received(here, path))
    assert set(first.scan_ids).isdisjoint(second.scan_ids) and len(here.scans.list()) == 4
    assert sorted(b.name for b in here.batches.list()) == ['Riser A', 'Riser A (copy)']
    assert [p.id for p in here.presets.list()] == ['p1']   # here already: left as it is


def test_copies_beside_the_originals_keep_this_machines_presets(there, here, tmp_path):
    path, batch, joint, other = a_package(there, tmp_path)
    for scan in (joint, other):
        here.scans.add(scan.name, there.scans.grid(scan.id), scan_id=scan.id)
    here.presets.add(preset('p1', 'FT-H - Main Tube (Slick)').model_copy(update={'inputs': {'years_service': 11.0}}))
    done = copied(here, received(here, path))
    assert len(here.scans.list()) == 4 and joint.id not in done.scan_ids
    assert here.presets.get('p1').inputs == {'years_service': 11.0}   # this machine's edit wins

    renamed = build_backend(tmp_path / 'third')
    renamed.presets.add(preset('p7', 'FT-H - Main Tube (Slick)'))   # the name taken by another preset
    copied(renamed, received(renamed, path))
    assert renamed.presets.get('p1').name == 'FT-H - Main Tube (Slick) (from riser)'


def test_an_item_run_again_changes_nothing(there, here, tmp_path):
    path, *_ = a_package(there, tmp_path)
    received_id = received(here, path)
    run = here.package_import.start(received_id, ImportOrder(mode='copy'))
    here.jobs.run(run.job_id)
    before = (len(here.scans.list()), len(here.assessments.store.latest_per_scan()))
    for item in here.jobs.items(run.job_id):
        here.package_import.import_scan(run.job_id, item.key)
    assert (len(here.scans.list()), len(here.assessments.store.latest_per_scan())) == before


def test_a_package_not_checked_is_not_imported(there, here, tmp_path):
    path, *_ = a_package(there, tmp_path)
    started = here.package_import.receive(io.BytesIO(path.read_bytes()), path.name)
    with pytest.raises(PackageNotReady):
        here.package_import.start(started.id, ImportOrder(mode='copy'))


def test_copies_over_http(there, here, tmp_path):
    path, *_ = a_package(there, tmp_path)
    received_id = received(here, path)
    app = create_app(here)
    client = TestClient(app)
    launched = []
    app.state.launch_job = launched.append
    started = client.post(f'/api/packages/received/{received_id}/import', json={'mode': 'copy'})
    assert started.status_code == 202 and launched == [started.json()['job_id']]
    here.jobs.run(started.json()['job_id'])
    got = client.get(f"/api/packages/imports/{started.json()['job_id']}").json()
    assert got['state'] == 'finished' and got['done'] == 2 and len(got['scan_ids']) == 2
    assert client.post(f'/api/packages/received/{received_id}/import', json={'mode': 'other'}).status_code == 422
