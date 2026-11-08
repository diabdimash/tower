# tests/test_backend_flaw_packages.py
"""
.flaw packages (M7 slice 8, ADR 0009): the fatigue kind of the package layer,
written and read back on made-up flaws. A package holds flaws as they are
here - inputs, the record of the stress histogram each is assessed against
with its bins (one file per content), assessments and v1 results - plus the
flaw batch and its order and where it was shared from. Reading one back
checks every histogram's bins against its fingerprint, and each kind of
package refuses the other.
"""

import json
import zipfile
from datetime import datetime, timedelta, timezone

import numpy as np
import pytest

from backend.domain.fatigue_assessment import FatigueAssessment, FlawInputs
from backend.domain.fatigue_preset import FatiguePreset
from backend.domain.flaw import HistogramData
from backend.domain.flaw_package import FlawManifest, PackagedFlaw
from backend.domain.package import PACKAGE_FORMAT, package_filename
from backend.domain.v1_import import V1FatigueResult, V1Flaw, V1HistogramChoice
from backend.services.flaw_packages import histogram_member, read_flaw_package
from backend.services.packages import DamagedPackage, PackageTooNew, UnreadablePackage, read_package
from backend.wiring import build_backend
from test_backend_assessments import synthetic_grid

WHEN = datetime(2026, 11, 8, 9, 0, tzinfo=timezone.utc)


@pytest.fixture
def backend(tmp_path):
    return build_backend(tmp_path / 'v2')


def made_up_histogram(seed):
    rng = np.random.default_rng(seed)
    return HistogramData.build(np.sort(rng.uniform(1, 80, 25)), rng.uniform(1e2, 1e6, 25))


def choose(backend, flaw_id, data, depth=5000, zone='A'):
    histogram = backend.fatigue.capture(data, r'\\server\histograms\Brava', depth, zone)   # a folder not here
    backend.flaws.set_histogram(flaw_id, histogram, data)
    return histogram


def assessed(backend, flaw_id, n, life):
    """A made-up assessment of the flaw as it stands: its inputs and histogram, results as given."""
    inputs, flaw = backend.flaws.inputs(flaw_id), backend.flaws.get(flaw_id)
    a = FatigueAssessment(id=f'{flaw_id}-a{n}', flaw_id=flaw_id, created_at=WHEN + timedelta(minutes=n),
                          engine_version=backend.engine_version, inputs_fingerprint=inputs.fingerprint, inputs=inputs,
                          histogram=flaw.histogram, results={'remaining_life_years': life, 'failure_mode': 'leak'},
                          seconds=1.5)
    backend.fatigue.store.save(a)
    return a


def flaws_to_share(backend):
    """
    A flaw batch of three: J-001 assessed at zone A, moved to zone B and
    assessed again; J-002 at zone A (sharing J-001's first bins), assessed
    once, with a v1 result; J-003 with inputs but no histogram yet.
    """
    zone_a, zone_b = made_up_histogram(1), made_up_histogram(2)
    j1, j2, j3 = (backend.flaws.add(name) for name in ('J-001', 'J-002', 'J-003'))
    backend.flaws.set_inputs(j1.id, FlawInputs(initial_a_mm=1.6, initial_2c_mm=4.0))
    choose(backend, j1.id, zone_a)
    first = assessed(backend, j1.id, 1, 31.0)
    choose(backend, j1.id, zone_b, zone='B')
    newest = assessed(backend, j1.id, 2, 24.5)
    backend.flaws.set_inputs(j2.id, FlawInputs(weld_type='A', crack_location='EMB', embedment_p_mm=7.0))
    choose(backend, j2.id, zone_a)
    only = assessed(backend, j2.id, 1, 55.0)
    backend.flaws.set_inputs(j3.id, FlawInputs())
    batch = backend.flaw_batches.add('Brava joints', description='first pass')
    for f in (j2, j1, j3):
        backend.flaw_batches.add_flaw(batch.id, f.id)
    backend.v1_import.imports.record_flaw(
        V1Flaw(flaw_id=j2.id, v1_session_id='s2', imported_at=WHEN, notes=[]),
        V1FatigueResult(id='v1-a', flaw_id=j2.id, made_at=WHEN, v1_inputs={'weld_type': 'A'}, inputs=None,
                        histogram=V1HistogramChoice(source=None, water_depth_ft=5000, zone='A'),
                        results={'remaining_life_years': 54.0}), None)
    flaws = [backend.flaws.get(i) for i in backend.flaw_batches.flaw_ids(batch.id)]
    return batch, flaws, (zone_a, zone_b), (first, newest, only)


def test_a_current_flaw_package_holds_the_newest_answer_and_the_bins_it_needs(backend, tmp_path):
    batch, flaws, (zone_a, zone_b), (first, newest, only) = flaws_to_share(backend)
    j2, j1, j3 = flaws
    path = backend.flaw_packages.write(tmp_path / 'brava.flaw', flaws, batch.id, history='current')
    package = read_flaw_package(path)
    m = package.manifest
    assert (m.format_version, m.kind, m.history) == (PACKAGE_FORMAT, 'flaw', 'current')
    assert m.flaw_ids == [j2.id, j1.id, j3.id] and m.batch.flaw_ids == m.flaw_ids
    assert (m.batch.id, m.batch.name, m.batch.description) == (batch.id, 'Brava joints', 'first pass')
    assert m.origin.machine and m.origin.user and m.origin.engine_version == backend.engine_version
    assert m.presets == []

    shared = package.flaws[j1.id]
    assert shared.flaw == j1 and shared.flaw.histogram.zone == 'B'
    assert shared.flaw.histogram.source == r'\\server\histograms\Brava'   # where it was read, which may not be here
    assert shared.inputs == backend.flaws.inputs(j1.id)
    assert shared.assessments == [newest]                                 # current: the newest only
    assert [h.fingerprint for h in shared.histograms()] == [zone_b.fingerprint]
    assert package.flaws[j2.id].assessments == [only]
    assert [r.id for r in package.flaws[j2.id].v1_results] == ['v1-a']
    never = package.flaws[j3.id]
    assert never.flaw.histogram is None and never.assessments == [] and never.inputs == FlawInputs()

    for data in (zone_a, zone_b):   # each content once, though two flaws are at zone A
        got = package.histogram(data.fingerprint)
        assert got.fingerprint == data.fingerprint
        assert np.array_equal(got.stress_ranges_mpa, data.stress_ranges_mpa)
        assert np.array_equal(got.cycle_counts, data.cycle_counts)
    with zipfile.ZipFile(path) as z:
        assert sorted(n for n in z.namelist() if n.startswith('histograms/')) == sorted(
            histogram_member(d.fingerprint) for d in (zone_a, zone_b))
        assert all(i.compress_type == zipfile.ZIP_STORED for i in z.infolist() if i.filename.endswith('.npz'))


def test_a_full_flaw_package_holds_every_answer_and_each_histogram_they_used(backend, tmp_path):
    batch, flaws, (zone_a, zone_b), (first, newest, only) = flaws_to_share(backend)
    j1 = flaws[1]
    path = backend.flaw_packages.write(tmp_path / 'brava.flaw', [j1], None, history='full')
    package = read_flaw_package(path)
    assert package.manifest.batch is None and package.manifest.history == 'full'
    shared = package.flaws[j1.id]
    assert shared.assessments == [first, newest]
    assert [h.fingerprint for h in shared.histograms()] == [zone_b.fingerprint, zone_a.fingerprint]
    assert package.histogram(zone_a.fingerprint).fingerprint == zone_a.fingerprint


def rewrite(path, member, change):
    """The package with one member changed, as if edited or damaged after it was written."""
    with zipfile.ZipFile(path) as z:
        members = {n: z.read(n) for n in z.namelist()}
    members[member] = change(members[member])
    with zipfile.ZipFile(path, 'w') as z:
        for n, raw in members.items():
            if raw is not None:
                z.writestr(n, raw)


def test_changed_or_missing_bins_are_refused(backend, tmp_path):
    batch, flaws, (zone_a, _), _ = flaws_to_share(backend)
    path = backend.flaw_packages.write(tmp_path / 'brava.flaw', flaws, batch.id)
    other = made_up_histogram(7)
    rewrite(path, histogram_member(zone_a.fingerprint), lambda _raw: _npz(other))
    with pytest.raises(DamagedPackage, match="J-002's stress histogram .5000 ft, zone A. doesn't match"):
        read_flaw_package(path)

    path = backend.flaw_packages.write(tmp_path / 'again.flaw', flaws, batch.id)
    rewrite(path, histogram_member(zone_a.fingerprint), lambda _raw: None)
    with pytest.raises(DamagedPackage, match='is missing'):
        read_flaw_package(path, name='Brava joints.flaw')


def _npz(data):
    import io
    buffer = io.BytesIO()
    np.savez_compressed(buffer, stress_ranges_mpa=data.stress_ranges_mpa, cycle_counts=data.cycle_counts)
    return buffer.getvalue()


def test_damaged_records_are_refused(backend, tmp_path):
    batch, flaws, _, _ = flaws_to_share(backend)
    j2 = flaws[0]

    def manifest(change):
        path = backend.flaw_packages.write(tmp_path / 'brava.flaw', flaws, batch.id)
        rewrite(path, 'manifest.json', lambda raw: json.dumps(change(json.loads(raw))).encode())
        return path

    with pytest.raises(DamagedPackage, match='lists a flaw twice'):
        read_flaw_package(manifest(lambda m: {**m, 'flaw_ids': m['flaw_ids'] + m['flaw_ids'][:1]}))
    with pytest.raises(DamagedPackage, match="its batch lists a flaw the package doesn't carry"):
        read_flaw_package(manifest(lambda m: {**m, 'batch': {**m['batch'], 'flaw_ids': ['elsewhere']}}))
    with pytest.raises(DamagedPackage, match='is missing flaws/'):
        read_flaw_package(manifest(lambda m: {**m, 'flaw_ids': m['flaw_ids'] + ['elsewhere']}))

    path = backend.flaw_packages.write(tmp_path / 'brava.flaw', flaws, batch.id)
    rewrite(path, f'flaws/{j2.id}/flaw.json',
            lambda raw: json.dumps({**json.loads(raw), 'inputs': {'weld_type': 'D'}}).encode())
    with pytest.raises(DamagedPackage, match=f'flaw {j2.id} cannot be read: inputs.weld_type'):
        read_flaw_package(path)

    path = backend.flaw_packages.write(tmp_path / 'brava.flaw', flaws, batch.id)
    rewrite(path, f'flaws/{j2.id}/flaw.json', lambda raw: json.dumps({**json.loads(raw), 'preset_id': 'p9'}).encode())
    with pytest.raises(DamagedPackage, match="J-002's preset isn't in the package"):
        read_flaw_package(path)


def test_a_preset_travels_in_the_manifest(backend, tmp_path):
    """Flaws don't record their preset yet (the fatigue screens); the format carries it when they do."""
    batch, flaws, _, _ = flaws_to_share(backend)
    j2 = flaws[0]
    preset = FatiguePreset(id='fp1', name='Brava 21in', inputs={'outer_diameter_mm': 533.4}, water_depth_ft=5000,
                           created_at=WHEN)
    path = backend.flaw_packages.write(tmp_path / 'brava.flaw', flaws, batch.id)
    rewrite(path, 'manifest.json', lambda raw: json.dumps(
        {**json.loads(raw), 'presets': [json.loads(preset.model_dump_json())]}).encode())
    rewrite(path, f'flaws/{j2.id}/flaw.json', lambda raw: json.dumps({**json.loads(raw), 'preset_id': 'fp1'}).encode())
    package = read_flaw_package(path)
    assert package.manifest.presets == [preset] and package.flaws[j2.id].preset_id == 'fp1'


def test_each_kind_refuses_the_other_and_a_newer_format(backend, tmp_path):
    batch, flaws, _, _ = flaws_to_share(backend)
    flaw_path = backend.flaw_packages.write(tmp_path / 'brava.flaw', flaws, batch.id)
    scan = backend.scans.add('joint', synthetic_grid(rows=60, cols=30))
    corr_path = backend.packages.write(tmp_path / 'joint.corr', [scan], None)

    with pytest.raises(UnreadablePackage, match=r'brava.flaw is a fatigue package \(.flaw\), not a corrosion package; '
                                                'this Tower cannot open fatigue packages yet'):
        read_package(flaw_path)
    with pytest.raises(UnreadablePackage, match=r'joint.corr is a corrosion package \(.corr\), not a fatigue package'):
        read_flaw_package(corr_path)

    rewrite(flaw_path, 'manifest.json', lambda raw: json.dumps({**json.loads(raw), 'kind': 'weld'}).encode())
    with pytest.raises(PackageTooNew, match='a kind of package this Tower does not know .weld.'):
        read_flaw_package(flaw_path)
    rewrite(flaw_path, 'manifest.json', lambda raw: json.dumps(
        {**json.loads(raw), 'kind': 'flaw', 'format_version': PACKAGE_FORMAT + 1}).encode())
    with pytest.raises(PackageTooNew, match='newer Tower'):
        read_flaw_package(flaw_path)
    rewrite(flaw_path, 'manifest.json', lambda raw: json.dumps({**json.loads(raw), 'format_version': 2}).encode())
    with pytest.raises(UnreadablePackage, match='is a v1 package .format 2., not a fatigue package'):
        read_flaw_package(flaw_path)


def test_a_flaw_package_is_named_like_a_corr(backend):
    assert package_filename('Brava joints', None, 3, WHEN, kind='flaw') == 'Brava joints 2026-11-08.flaw'
    assert package_filename('Brava joints', None, 2, WHEN, selection=True, kind='flaw') == \
        'Brava joints (2 flaws) 2026-11-08.flaw'
    assert package_filename(None, None, 4, WHEN, kind='flaw') == '4 flaws 2026-11-08.flaw'
    assert package_filename(None, 'J-001.csv', 1, WHEN, kind='flaw') == 'J-001.csv 2026-11-08.flaw'   # a name, not a file


def test_the_records_round_trip_unchanged(backend, tmp_path):
    batch, flaws, _, _ = flaws_to_share(backend)
    path = backend.flaw_packages.write(tmp_path / 'brava.flaw', flaws, batch.id, history='full')
    with zipfile.ZipFile(path) as z:
        manifest = FlawManifest.model_validate_json(z.read('manifest.json'))
        records = [PackagedFlaw.model_validate_json(z.read(f'flaws/{i}/flaw.json')) for i in manifest.flaw_ids]
    package = read_flaw_package(path)
    assert package.manifest == manifest and list(package.flaws.values()) == records
