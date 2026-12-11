# tests/test_backend_packages.py
"""
Packages (ADR 0009): the .corr format v2 writes and reads back.
A package holds scans as they are here - their readings versions by
fingerprint, each with the one it was made from, the readings it packs,
inputs, preset, assessments with their window rows and v1 results - plus
the batch and its order, the presets, and where it was shared from. Reading
one back checks every packed reading against its fingerprint.
"""

import json
import zipfile
from datetime import datetime, timezone

import pytest

from backend.domain.batch import BatchDraft
from backend.domain.compress import CompressOrder
from backend.domain.package import PACKAGE_FORMAT
from backend.domain.preset import Preset
from backend.domain.readings_edit import CellEdit, ReadingsEdit
from backend.domain.v1_import import V1Result, V1Scan
from backend.services.packages import DamagedPackage, PackageTooNew, UnreadablePackage, read_package
from backend.store.migrations import MIGRATIONS
from backend.store.scans import write_grid
from backend.wiring import build_backend
from test_backend_assessments import INPUTS, synthetic_grid


@pytest.fixture
def backend(tmp_path):
    return build_backend(tmp_path / 'v2')


def edit(backend, scan, value, row=1):
    saved = backend.readings_edit.save(scan.id, ReadingsEdit(base=backend.scans.get(scan.id).fingerprint,
                                                             cells=[CellEdit(row=row, col=1, value=value)]))
    assert saved.outcome == 'saved'
    return saved.scan


def test_each_version_records_the_one_it_was_made_from(backend):
    scan = backend.scans.add('joint', synthetic_grid(rows=60, cols=60))
    edit(backend, scan, 20.0)
    edit(backend, scan, 21.0)
    backend.jobs.run(backend.compress.start(CompressOrder(scan_ids=[scan.id])).job_id)
    versions = backend.scans.versions(scan.id)
    assert [v.number for v in versions] == [1, 2, 3, 4]
    assert versions[0].made_from is None   # as imported
    assert [v.made_from for v in versions[1:]] == [v.fingerprint for v in versions[:-1]]

    # versions saved before this was recorded take the one numbered before them
    [_, backfill] = [m for m in MIGRATIONS if m.name == 'versions_made_from'][0].statements
    with backend.db.transaction() as conn:
        conn.execute('UPDATE readings_versions SET made_from = NULL')
        conn.execute(backfill)
    assert backend.scans.versions(scan.id) == versions


def a_batch_to_share(backend):
    """Two scans in a batch: 'joint' assessed on version 2 then edited to 3, 'other' never assessed; a preset."""
    preset = backend.presets.add(Preset(id='p1', name='FT-H - Main Tube (Slick)', manufacturer='FT-H',
                                        inputs={'nominal_wall_in': 1.0, 'years_service': 9.0},
                                        created_at=datetime(2026, 1, 1, tzinfo=timezone.utc)))
    joint = backend.scans.add('joint', synthetic_grid(rows=60, cols=45), source_filename='joint.csv')
    other = backend.scans.add('other', synthetic_grid(rows=60, cols=45, seed=9))
    backend.scans.change_inputs(joint.id, lambda _i, _p: (INPUTS, 'p1'))
    backend.scans.set_inputs(other.id, INPUTS)
    first = backend.assessments.assess(joint.id)            # on version 1
    edit(backend, joint, 20.0)
    newest = backend.assessments.assess(joint.id)            # on version 2
    edit(backend, joint, 21.0)                               # now version 3
    batch = backend.batch_service.create(BatchDraft(name='Riser A', description='first'))
    backend.batch_service.move(batch.id, [other.id, joint.id])
    backend.v1_import.imports.record(
        V1Scan(scan_id=joint.id, v1_dataset_id='d1', v1_session_ids=[], v1_batch_items=['i1'],
               imported_at=datetime(2026, 2, 1, tzinfo=timezone.utc), notes=[]),
        [V1Result(id='a1', scan_id=joint.id, kept_for='batch item', shown_by_v1=True, made_at=None,
                  readings_changed=False, v1_inputs={'nominal_wall_in': 1.0}, inputs=None,
                  results={'min_remaining_life': 8.0})], [])
    return batch, joint, other, first, newest, preset


def test_a_current_package_holds_the_newest_answer_and_the_readings_it_needs(backend, tmp_path):
    batch, joint, other, first, newest, preset = a_batch_to_share(backend)
    path = backend.packages.write(tmp_path / 'riser.corr', backend.batch_service.scans_of(batch.id), batch.id,
                                  history='current')
    package = read_package(path)
    m = package.manifest
    assert (m.format_version, m.kind, m.history) == (PACKAGE_FORMAT, 'corr', 'current')
    assert m.batch.name == 'Riser A' and m.batch.description == 'first' and m.batch.scan_ids == [other.id, joint.id]
    assert m.scan_ids == [other.id, joint.id]
    assert m.origin.machine and m.origin.user and m.origin.engine_version == backend.engine_version
    assert [p.id for p in m.presets] == ['p1'] and m.presets[0] == preset

    shared = package.scans[joint.id]
    here = backend.scans.versions(joint.id)
    assert [(v.fingerprint, v.made_from) for v in shared.versions] == [(v.fingerprint, v.made_from) for v in here]
    assert [v.packed for v in shared.versions] == [False, True, True]   # current, and what the newest answer used
    assert shared.scan.fingerprint == here[-1].fingerprint and shared.scan.name == 'joint'
    assert shared.scan.source_filename == 'joint.csv'
    assert shared.inputs == INPUTS and shared.preset_id == 'p1'
    [answer] = shared.assessments
    assert answer.assessment == newest and answer.windows == backend.assessments.store.windows(newest.id)
    assert [r.id for r in shared.v1_results] == ['a1']
    assert package.grid(joint.id, here[1].fingerprint).fingerprint == here[1].fingerprint
    assert package.grid(joint.id, here[2].fingerprint).fingerprint == here[2].fingerprint

    never = package.scans[other.id]
    assert never.assessments == [] and [v.packed for v in never.versions] == [True]


def test_a_full_history_package_holds_every_version_and_assessment(backend, tmp_path):
    batch, joint, *_ = a_batch_to_share(backend)
    path = backend.packages.write(tmp_path / 'riser.corr', [backend.scans.get(joint.id)], None, history='full')
    package = read_package(path)
    assert package.manifest.batch is None and package.manifest.history == 'full'
    shared = package.scans[joint.id]
    assert [v.packed for v in shared.versions] == [True, True, True]
    assert [a.assessment.id for a in shared.assessments] == [a.id for a in backend.assessments.store.for_scan(joint.id)]


def test_the_package_is_laid_out_as_documented(backend, tmp_path):
    batch, joint, other, *_ = a_batch_to_share(backend)
    path = backend.packages.write(tmp_path / 'riser.corr', backend.batch_service.scans_of(batch.id), batch.id)
    with zipfile.ZipFile(path) as z:
        names = set(z.namelist())
        assert 'manifest.json' in names and f'scans/{joint.id}/scan.json' in names
        readings = [i for i in z.infolist() if i.filename.endswith('.parquet')]
        assert {i.filename for i in readings} == {
            f'scans/{joint.id}/readings/{v.fingerprint}.parquet' for v in backend.scans.versions(joint.id)[1:]
        } | {f'scans/{other.id}/readings/{backend.scans.get(other.id).fingerprint}.parquet'}
        assert all(i.compress_type == zipfile.ZIP_STORED for i in readings)   # already compressed
        assert json.loads(z.read('manifest.json'))['format_version'] == PACKAGE_FORMAT
    assert not list(tmp_path.glob('*.tmp'))


def rewrite(path, change):
    """The package with one member's bytes changed by change(name, data)."""
    with zipfile.ZipFile(path) as z:
        members = [(i, z.read(i.filename)) for i in z.infolist()]
    with zipfile.ZipFile(path, 'w') as z:
        for info, data in members:
            z.writestr(info, change(info.filename, data))


def test_damaged_readings_are_refused(backend, tmp_path):
    scan = backend.scans.add('joint', synthetic_grid(rows=60, cols=45))
    path = backend.packages.write(tmp_path / 'one.corr', [scan], None)
    write_grid(tmp_path / 'other.parquet', synthetic_grid(rows=60, cols=45, seed=5))   # another scan's readings
    swapped = (tmp_path / 'other.parquet').read_bytes()
    rewrite(path, lambda name, data: swapped if name.endswith('.parquet') else data)
    with pytest.raises(DamagedPackage, match="joint's readings version 1 don't match their fingerprint"):
        read_package(path)


def test_a_newer_format_and_other_files_are_refused(backend, tmp_path):
    scan = backend.scans.add('joint', synthetic_grid(rows=60, cols=45))
    path = backend.packages.write(tmp_path / 'one.corr', [scan], None)

    def newer(name, data):
        if name != 'manifest.json':
            return data
        manifest = json.loads(data)
        manifest['format_version'] = PACKAGE_FORMAT + 1
        return json.dumps(manifest).encode()
    rewrite(path, newer)
    with pytest.raises(PackageTooNew, match=f'format {PACKAGE_FORMAT + 1}'):
        read_package(path)

    (tmp_path / 'not.corr').write_bytes(b'not a zip')
    with pytest.raises(UnreadablePackage, match='not a package'):
        read_package(tmp_path / 'not.corr')
    with zipfile.ZipFile(tmp_path / 'empty.corr', 'w') as z:
        z.writestr('readme.txt', 'hello')
    with pytest.raises(UnreadablePackage, match='no manifest'):
        read_package(tmp_path / 'empty.corr')


def test_a_scan_whose_current_readings_are_missing_is_not_shared(backend, tmp_path):
    """v1 left such a scan out and wrote the package anyway (M7 review); v2 refuses and writes nothing."""
    scan = backend.scans.add('joint', synthetic_grid(rows=60, cols=45))
    backend.scans.readings_file(scan.id, scan.fingerprint).unlink()
    with pytest.raises(FileNotFoundError, match='joint: its current readings are missing'):
        backend.packages.write(tmp_path / 'one.corr', [scan], None)
    assert list(tmp_path.glob('one.corr*')) == []


@pytest.mark.parametrize('bad_id', ['..', 'C:/Users/someone/Documents', 'a/../../b', ''])
def test_a_scan_id_that_is_not_a_plain_name_is_refused(backend, tmp_path, bad_id):
    # Merging keeps a package's scan ids, and they name folders here: a crafted one must
    # never reach a path outside the scans folder.
    scan = backend.scans.add('joint', synthetic_grid(rows=60, cols=45))
    path = backend.packages.write(tmp_path / 'one.corr', [scan], None)

    def renamed(name, data):
        if name == 'manifest.json':
            manifest = json.loads(data)
            manifest['scan_ids'] = [bad_id]
            return json.dumps(manifest).encode()
        return data
    rewrite(path, renamed)
    with pytest.raises(DamagedPackage, match='scan id this Tower cannot take'):
        read_package(path)


def test_the_store_never_reaches_outside_its_scans_folder(backend, tmp_path):
    outside = tmp_path / 'outside'
    outside.mkdir()
    (outside / 'keep.txt').write_text('kept')
    for bad_id in ['..', str(outside), 'x/../..']:
        with pytest.raises(ValueError):
            backend.scans.readings_file(bad_id, 'f' * 64)
    with backend.scans.db.transaction() as conn:   # a row as a crafted package could once have left
        conn.execute("INSERT INTO scans (id, name, n_rows, n_cols, fingerprint, created_at) "
                     "VALUES (?, 'crafted', 1, 1, 'x', '2026-01-01T00:00:00+00:00')", (str(outside),))
    backend.scans.delete(str(outside))
    assert (outside / 'keep.txt').read_text() == 'kept'


def test_a_package_that_unpacks_to_far_more_than_it_holds_is_refused_before_reading(tmp_path):
    import zipfile
    from backend.services.packages import DamagedPackage, read_package
    bomb = tmp_path / 'bomb.corr'
    with zipfile.ZipFile(bomb, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('manifest.json', '{"format_version": 2, "kind": "corr"}')
        z.writestr('scans/x/scan.json', b'0' * (64 << 20))   # 64 MB of one byte: about 1000 to 1
    with pytest.raises(DamagedPackage, match='far more than a package holds'):
        read_package(bomb)
