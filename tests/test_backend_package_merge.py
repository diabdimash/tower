# tests/test_backend_package_merge.py
"""
Merging a package (M7 slice 5, ADR 0009): into the scans this machine
already has, by their ids. Only what's missing is added - readings versions
(under this machine's next numbers), assessments and v1 results, each with
its origin - and nothing here is overwritten. The package's current readings
become current when they build on these; when both sides changed, this
machine's stay current unless the package's are chosen. Inputs that differ
take the package's for the scans chosen (all, by default). A batch here
takes the package's missing scans, keeping its order, taking the package's,
or becoming the package's batch. Merging the same package again changes
nothing.
"""

import io
from datetime import datetime, timezone

import pytest

from backend.domain.batch import BatchDraft
from backend.domain.compress import CompressOrder
from backend.domain.package_import import ImportOrder
from backend.domain.preset import Preset
from backend.domain.readings_edit import CellEdit, ReadingsEdit
from backend.wiring import build_backend
from test_backend_assessments import INPUTS, synthetic_grid


@pytest.fixture
def a(tmp_path):
    return build_backend(tmp_path / 'a')


@pytest.fixture
def b(tmp_path):
    return build_backend(tmp_path / 'b')


def edit(backend, scan_id, value, row=1):
    saved = backend.readings_edit.save(scan_id, ReadingsEdit(base=backend.scans.get(scan_id).fingerprint,
                                                             cells=[CellEdit(row=row, col=1, value=value)]))
    assert saved.outcome == 'saved'


def send(source, target, tmp_path, scans, batch_id=None, history='current', **order):
    """Share from source and merge into target; gives the finished run."""
    path = source.packages.write(tmp_path / f'p{len(list(tmp_path.glob("*.corr")))}.corr', scans, batch_id,
                                 history=history)
    received = target.package_import.receive(io.BytesIO(path.read_bytes()), path.name)
    target.jobs.run(received.id)
    assert target.package_import.status(received.id).state == 'ready'
    run = target.package_import.start(received.id, ImportOrder(mode='merge', **order))
    target.jobs.run(run.job_id)
    done = target.package_import.import_status(run.job_id)
    assert done.state == 'finished' and done.failures == [], done.failures
    return done


def snapshot(backend):
    return {s.id: (s.fingerprint, s.version, len(backend.scans.versions(s.id)), backend.scans.inputs(s.id),
                   len(backend.assessments.store.for_scan(s.id)), s.batch_id) for s in backend.scans.list()}


def riser(a):
    a.presets.add(Preset(id='p1', name='FT-H - Main Tube (Slick)', manufacturer='FT-H', inputs={'years_service': 9.0},
                         created_at=datetime(2026, 1, 1, tzinfo=timezone.utc)))
    ids = [a.scans.add(f'joint-{i}', synthetic_grid(rows=60, cols=60, seed=i)).id for i in range(3)]
    for i in ids:
        a.scans.change_inputs(i, lambda _i, _p: (INPUTS, 'p1'))
    batch = a.batch_service.create(BatchDraft(name='Riser A'))
    a.batch_service.move(batch.id, ids)
    return batch, ids


def test_a_round_trip_brings_back_what_was_done_there(a, b, tmp_path):
    batch, (one, two, three) = riser(a)
    first = send(a, b, tmp_path, a.batch_service.scans_of(batch.id), batch.id)   # b has none: same ids, same batch
    assert first.scan_ids == [one, two, three] and b.batches.scan_ids(batch.id) == [one, two, three]
    assert b.scans.versions(one)[0].origin.package == 'p0.corr' and b.scans.inputs_preset_id(one) == 'p1'

    edit(b, one, 20.0)                                   # there: an edit, then an answer
    assessed = b.assessments.assess(one)
    b.scans.set_inputs(two, INPUTS.model_copy(update={'years_service': 14.0}))   # there: other inputs
    b.jobs.run(b.compress.start(CompressOrder(scan_ids=[three])).job_id)        # there: compressed
    send(b, a, tmp_path, b.batch_service.scans_of(batch.id), batch.id)

    assert a.scans.get(one).fingerprint == b.scans.get(one).fingerprint and a.scans.get(one).version == 2
    [received] = a.assessments.store.for_scan(one)
    assert received.id == assessed.id and received.origin.package == 'p1.corr'
    assert a.assessments.states(one)[0].readings_changed is False   # up to date here too
    assert a.scans.inputs(two).years_service == 14.0
    three_here = a.scans.get(three)
    assert (three_here.n_cols, three_here.version) == (45, 2) and a.scans.versions(three)[-1].compression.to_cols == 45
    assert a.batches.scan_ids(batch.id) == [one, two, three]

    before = snapshot(a)
    send(b, a, tmp_path, b.batch_service.scans_of(batch.id), batch.id)   # the same again: nothing changes
    assert snapshot(a) == before


def test_readings_changed_on_both_sides_keep_this_machines_unless_chosen(a, b, tmp_path):
    batch, (one, two, _) = riser(a)
    send(a, b, tmp_path, a.batch_service.scans_of(batch.id), batch.id)
    for scan in (one, two):
        edit(a, scan, 20.0)
        edit(b, scan, 21.0, row=2)
    mine = {s: a.scans.get(s).fingerprint for s in (one, two)}
    send(b, a, tmp_path, [b.scans.get(one), b.scans.get(two)], current_from_package=[two])
    assert a.scans.get(one).fingerprint == mine[one]                     # kept this machine's
    assert a.scans.get(two).fingerprint == b.scans.get(two).fingerprint  # the package's, as chosen
    versions = a.scans.versions(one)
    assert [v.number for v in versions] == [1, 2, 3]                     # theirs added under the next number
    assert versions[2].fingerprint == b.scans.get(one).fingerprint and versions[2].origin.machine
    assert versions[2].made_from == versions[0].fingerprint             # made from the version both had
    assert a.scans.get(two).version == 3


def test_inputs_take_the_packages_only_where_chosen(a, b, tmp_path):
    batch, (one, two, three) = riser(a)
    send(a, b, tmp_path, a.batch_service.scans_of(batch.id), batch.id)
    for scan in (one, two):
        b.scans.set_inputs(scan, INPUTS.model_copy(update={'years_service': 20.0}))
    send(b, a, tmp_path, [b.scans.get(one), b.scans.get(two)], inputs_from_package=[two])
    assert a.scans.inputs(one).years_service == INPUTS.years_service and a.scans.inputs(two).years_service == 20.0


def test_a_batch_here_by_each_choice(a, b, tmp_path):
    batch, (one, two, three) = riser(a)
    send(a, b, tmp_path, a.batch_service.scans_of(batch.id), batch.id)
    four = b.scans.add('joint-4', synthetic_grid(rows=60, cols=60, seed=4)).id   # new there
    b.batch_service.move(batch.id, [four])
    b.batch_service.reorder(batch.id, [four, three, two, one])
    here_only = a.scans.add('mine', synthetic_grid(rows=60, cols=60, seed=9)).id
    a.batch_service.move(batch.id, [here_only])
    other = a.batch_service.create(BatchDraft(name='Riser B'))
    a.batch_service.move(other.id, [two])                                     # here, in another batch

    def merged(tmp, **order):
        target = build_backend(tmp)
        for scan in a.scans.list():
            target.scans.add(scan.name, a.scans.grid(scan.id), scan_id=scan.id)
        target.batches.add('Riser A', batch_id=batch.id)
        target.batch_service.move(batch.id, a.batches.scan_ids(batch.id))
        target.batches.add('Riser B', batch_id=other.id)
        target.batch_service.move(other.id, [two])
        send(b, target, tmp_path, b.batch_service.scans_of(batch.id), batch.id, **order)
        return target.batches.scan_ids(batch.id), target.batches.scan_ids(other.id)

    assert merged(tmp_path / 'keep') == ([one, three, here_only, four], [two])
    assert merged(tmp_path / 'theirs', batch='package_order') == ([four, three, one, here_only], [two])
    assert merged(tmp_path / 'as', batch='as_package') == ([four, three, two, one], [])


def test_a_batch_new_here_keeps_its_id_and_name(a, b, tmp_path):
    batch, ids = riser(a)
    done = send(a, b, tmp_path, a.batch_service.scans_of(batch.id), batch.id)
    assert done.batch_id == batch.id and b.batches.get(batch.id).name == 'Riser A'
