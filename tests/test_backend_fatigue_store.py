# tests/test_backend_fatigue_store.py
"""
What the fatigue screens need underneath (M8 slice 1): a flaw's fatigue
preset link, at most one flaw batch per flaw, histogram sources named on
this machine and the depths they offer, telling when a source now gives
other bins than a flaw holds, origin on fatigue assessments, and which
inputs apply as v1's input screen decides it.
"""

import itertools
import sqlite3
from datetime import datetime, timezone

import numpy as np
import pytest

from backend.domain.fatigue_assessment import FatigueAssessment, FlawInputs
from backend.domain.fatigue_preset import FatiguePreset
from backend.domain.flaw_fields import field_rules
from backend.domain.origin import Origin
from backend.domain.v1_import import v2_id
from backend.services.fatigue import results_of
from backend.store.histogram_source import HistogramUnavailable, read_histogram
from backend.store.histogram_sources import HistogramSourceTaken
from backend.store.migrations import MIGRATIONS
from backend.wiring import build_backend
from engine.fatigue.assessment import assess as engine_assess
from fatigue_source_for_tests import make_source
from test_backend_v1_fatigue_import import run_import, v1   # noqa: F401 (the v1 folder fixture)

WHEN = datetime(2026, 11, 8, tzinfo=timezone.utc)


@pytest.fixture
def backend(tmp_path):
    return build_backend(tmp_path / 'v2')


@pytest.fixture
def brava(tmp_path):
    """A source with 5000 ft (zones A and C) and 6000 ft (zone A)."""
    root = make_source(tmp_path / 'Brava')
    make_source(root, zones=(1,), depth_ft=6000, seed=4)
    return root


def preset(**kw):
    return FatiguePreset(**{'id': 'fp1', 'name': 'Brava 21in', 'inputs': {'outer_diameter_mm': 533.4, 'max_years': 40},
                            'created_at': WHEN, **kw})


# ---------------------------------------------------------------- preset link

def test_applying_a_preset_links_it_and_shows_what_differs_since(backend, brava):
    backend.fatigue_presets.add(preset())
    flaw = backend.flaws.add('J-001')
    inputs, note = backend.fatigue.apply_preset(flaw.id, backend.fatigue_presets.get('fp1'))
    assert note is None and (inputs.outer_diameter_mm, inputs.max_years) == (533.4, 40)
    assert inputs.wall_thickness_mm == FlawInputs().wall_thickness_mm      # the rest: v2's defaults
    assert backend.flaws.inputs_preset_id(flaw.id) == 'fp1'
    assert backend.flaws.all_inputs_preset_ids() == {flaw.id: 'fp1'}
    assert backend.fatigue_presets.get('fp1').changed_in(inputs) == []

    backend.flaws.set_inputs(flaw.id, inputs.model_copy(update={'max_years': 50}))   # edited since: still linked
    assert backend.flaws.inputs_preset_id(flaw.id) == 'fp1'
    assert backend.fatigue_presets.get('fp1').changed_in(backend.flaws.inputs(flaw.id)) == ['max_years']


def test_a_preset_with_a_water_depth_chooses_the_histogram_at_that_depth(backend, brava):
    backend.fatigue_presets.add(preset(id='deep', name='Deep', water_depth_ft=6000))
    flaw = backend.flaws.add('J-001')
    _, note = backend.fatigue.apply_preset(flaw.id, backend.fatigue_presets.get('deep'))
    assert 'choose the histogram, as this flaw has none yet' in note and backend.flaws.get(flaw.id).histogram is None

    source = backend.histogram_sources.add('Brava', brava)
    backend.fatigue.choose_from(flaw.id, source.id, 5000, 'A')
    _, note = backend.fatigue.apply_preset(flaw.id, backend.fatigue_presets.get('deep'))
    h = backend.flaws.get(flaw.id).histogram
    assert note is None and (h.water_depth_ft, h.zone, h.source_name) == (6000, 'A', 'Brava')
    assert h.fingerprint == read_histogram(brava, 6000, 'A').fingerprint

    backend.fatigue.choose_from(flaw.id, source.id, 5000, 'C')               # zone C has no 6000 ft files
    inputs, note = backend.fatigue.apply_preset(flaw.id, backend.fatigue_presets.get('deep'))
    assert "is for 6000 ft, but its histogram could not be read" in note
    assert backend.flaws.get(flaw.id).histogram.water_depth_ft == 5000 and inputs.max_years == 40   # inputs applied


# ---------------------------------------------------------------- one batch per flaw

def test_a_flaw_is_in_at_most_one_flaw_batch(backend):
    a, b = backend.flaw_batches.add('A'), backend.flaw_batches.add('B')
    flaw = backend.flaws.add('J-001')
    backend.flaw_batches.add_flaw(a.id, flaw.id)
    backend.flaw_batches.add_flaw(b.id, flaw.id)                              # moved, not copied
    assert backend.flaw_batches.batch_of(flaw.id) == b.id
    assert (backend.flaw_batches.flaw_ids(a.id), backend.flaw_batches.flaw_ids(b.id)) == ([], [flaw.id])
    backend.flaw_batches.remove_flaw(flaw.id)
    assert backend.flaw_batches.batch_of(flaw.id) is None and backend.flaws.exists(flaw.id)

    with pytest.raises(sqlite3.IntegrityError), backend.db.transaction() as conn:   # the database holds to it too
        conn.execute('INSERT INTO flaw_batch_flaws VALUES (?, ?, 0)', (a.id, flaw.id))
        conn.execute('INSERT INTO flaw_batch_flaws VALUES (?, ?, 0)', (b.id, flaw.id))


def test_a_flaw_in_two_batches_stays_in_the_first_it_joined(backend):
    a, b = backend.flaw_batches.add('A'), backend.flaw_batches.add('B')
    flaw = backend.flaws.add('J-001')
    [delete, drop, unique] = [m for m in MIGRATIONS if m.name == 'one_batch_per_flaw'][0].statements
    with backend.db.transaction() as conn:   # as a database from before the rule could have it
        conn.execute(drop)
        conn.execute('CREATE INDEX idx_flaw_batch_flaws_flaw ON flaw_batch_flaws (flaw_id)')
        conn.execute('INSERT INTO flaw_batch_flaws VALUES (?, ?, 0)', (a.id, flaw.id))
        conn.execute('INSERT INTO flaw_batch_flaws VALUES (?, ?, 0)', (b.id, flaw.id))
        for statement in (delete, drop, unique):
            conn.execute(statement)
    assert backend.flaw_batches.batch_of(flaw.id) == a.id


# ---------------------------------------------------------------- histogram sources

def test_sources_are_named_once_per_folder(backend, brava, tmp_path):
    source = backend.histogram_sources.add('Brava', brava)
    assert backend.histogram_sources.list() == [source] and source.folder == str(brava.resolve())
    with pytest.raises(HistogramSourceTaken, match='"brava" is already a histogram source'):
        backend.histogram_sources.add('brava', tmp_path)                    # names ignore case
    with pytest.raises(HistogramSourceTaken, match='is already the histogram source "Brava"'):
        backend.histogram_sources.add('Other', brava / '.' / '..' / brava.name)   # the same folder, spelled otherwise
    with pytest.raises(ValueError, match='needs a name'):
        backend.histogram_sources.add('  ', tmp_path)
    assert backend.histogram_sources.free_name('Brava') == 'Brava (2)'

    flaw = backend.flaws.add('J-001')
    backend.fatigue.choose_from(flaw.id, source.id, 5000, 'C')
    renamed = backend.histogram_sources.rename(source.id, 'Brava riser')
    assert renamed.name == 'Brava riser' and backend.flaws.get(flaw.id).histogram.source_name == 'Brava'   # as chosen
    backend.histogram_sources.remove(source.id)
    h = backend.flaws.get(flaw.id).histogram
    assert backend.histogram_sources.list() == [] and h is not None and h.source == str(brava.resolve())


def test_a_source_lists_the_depths_and_zones_it_has(backend, brava, tmp_path):
    source = backend.histogram_sources.add('Brava', brava)
    assert backend.fatigue.source_contents(source.id) == {5000.0: ['A', 'C'], 6000.0: ['A']}
    (brava / 'D6' / 'Zone-1' / 'WM' / 'Zone1-Hist-6000ft.csv').unlink()       # half a pair is no histogram
    (brava / 'D5' / 'Zone-3' / 'VIV' / 'VIV-Zone-3-Hist-9000ft.csv').write_text('misfiled')   # in another depth's folder
    assert backend.fatigue.source_contents(source.id) == {5000.0: ['A', 'C']}
    gone = backend.histogram_sources.add('Gone', tmp_path / 'not there')
    with pytest.raises(HistogramUnavailable, match='not a folder'):
        backend.fatigue.source_contents(gone.id)


def test_choosing_from_a_folder_records_its_name_here(backend, brava):
    backend.histogram_sources.add('Brava', brava)
    flaw = backend.flaws.add('J-001')
    assert backend.fatigue.choose_histogram(flaw.id, brava, 5000, 'A').source_name == 'Brava'
    other = make_source(brava.parent / 'elsewhere')
    assert backend.fatigue.choose_histogram(flaw.id, other, 5000, 'A').source_name is None   # not a source here


def test_a_changed_source_is_reported_and_taken_only_when_asked(backend, brava):
    source = backend.histogram_sources.add('Brava', brava)
    flaw = backend.flaws.add('J-001')
    assert backend.fatigue.check_source(flaw.id).state == 'no_histogram'
    held = backend.fatigue.choose_from(flaw.id, source.id, 5000, 'A')
    assert backend.fatigue.check_source(flaw.id).state == 'same'

    viv = brava / 'D5' / 'Zone-1' / 'VIV' / 'VIV-Zone-1-Hist-5000ft.csv'
    viv.write_text(viv.read_text().replace('\n', '\n0.25,7\n', 1))           # the source's files edited since
    check = backend.fatigue.check_source(flaw.id)
    assert check.state == 'differs' and check.source_histogram.fingerprint != held.fingerprint
    assert (check.source_histogram.water_depth_ft, check.source_histogram.zone) == (5000, 'A')
    assert backend.flaws.get(flaw.id).histogram.fingerprint == held.fingerprint   # nothing changed on its own

    taken = backend.fatigue.use_source_histogram(flaw.id)
    assert taken.fingerprint == check.source_histogram.fingerprint and taken.source_name == 'Brava'
    assert backend.fatigue.check_source(flaw.id).state == 'same'

    viv.unlink()
    check = backend.fatigue.check_source(flaw.id)
    assert check.state == 'unreachable' and 'not found' in check.reason
    assert backend.flaws.get(flaw.id).histogram.fingerprint == taken.fingerprint


# ---------------------------------------------------------------- origin

def test_a_fatigue_assessment_keeps_its_origin(backend, brava):
    flaw = backend.flaws.add('J-001')
    backend.flaws.set_inputs(flaw.id, FlawInputs())
    h = backend.fatigue.choose_histogram(flaw.id, brava, 5000, 'A')
    origin = Origin(shared_at=WHEN, engine_version='2.0.0', schema_version=18, machine='RIG-PC', user='eng',
                    package='Brava 2026-11-08.flaw')
    for i, o in enumerate((None, origin)):
        backend.fatigue.store.save(FatigueAssessment(
            id=f'a{i}', flaw_id=flaw.id, created_at=WHEN, engine_version='2.0.0', inputs_fingerprint='x',
            inputs=FlawInputs(), histogram=h, results={'remaining_life_years': 10.0}, seconds=1.0, origin=o))
    assert [a.origin for a in backend.fatigue.for_flaw(flaw.id)] == [None, origin]


# ---------------------------------------------------------------- which inputs apply

def test_which_inputs_apply_is_v1s_rule_on_every_combination():
    from app.screens.fatigue.shared.ui_rules import compute_ui_state
    from engine.fatigue.types import CrackLocation, Environment, WeldType   # as ui_rules imports them

    for weld, location, environment in itertools.product('ABC', ['EXT', 'INT', 'EMB', 'PLT', 'EPL'], ['AIR', 'MARINE']):
        rules = field_rules(FlawInputs(weld_type=weld, crack_location=location, environment=environment))
        v1 = compute_ui_state(WeldType.from_string(weld), CrackLocation(location), Environment(environment))
        case = (weld, location, environment)
        assert rules['pp_yield_mpa'].applies == rules['scf_pp_ktm'].applies == v1.material_pp_tab.enabled \
            == v1.scf_pp_tab.enabled == v1.ref_membrane_ratio_pp.enabled == rules['ref_membrane_ratio_pp'].applies, case
        assert rules['pf_ctod_mm'].applies == rules['scf_pf_ksr'].applies == v1.material_pf_tab.enabled \
            == v1.ref_membrane_ratio_pf.enabled == rules['ref_membrane_ratio_pf'].applies, case
        assert (rules['embedment_p_mm'].applies, rules['embedment_p_mm'].required) == \
            (v1.embedment_p.enabled, v1.embedment_p.required), case
        assert rules['weld_attachment_length_mm'].applies == v1.weld_attachment_length.enabled, case
        assert (rules['cathodic_protection'].applies, rules['cathodic_protection'].required) == \
            (v1.cathodic_protection.enabled, v1.cathodic_protection.required), case
        assert all(r.why for r in rules.values() if not r.applies) and all(r.why is None for r in rules.values()
                                                                          if r.applies), case


CHANGED = {'pp_yield_mpa': 600.0, 'pp_ultimate_mpa': 700.0, 'pp_ctod_mm': 0.3, 'pp_elastic_modulus_mpa': 200000.0,
           'pp_poisson_ratio': 0.28, 'pf_elastic_modulus_mpa': 200000.0, 'pf_poisson_ratio': 0.28, 'scf_pp_ktb': 1.2,
           'scf_pf_ktb': 1.2, 'scf_pp_ktm': 1.3, 'scf_pp_ksr': 1.4,
           'ref_membrane_ratio_pp': 0.6, 'pf_yield_mpa': 480.0, 'pf_ultimate_mpa': 650.0, 'pf_ctod_mm': 0.2,
           'scf_pf_ktm': 1.3, 'scf_pf_ksr': 1.4, 'ref_membrane_ratio_pf': 0.5, 'embedment_p_mm': 6.0,
           'weld_attachment_length_mm': 25.0, 'cathodic_protection': '-1100'}


@pytest.mark.parametrize('weld, location, environment', [
    ('B', 'EXT', 'MARINE'), ('A', 'EMB', 'AIR'), ('C', 'PLT', 'MARINE'), ('B', 'INT', 'AIR')])
def test_an_input_that_does_not_apply_does_not_change_the_answer(tmp_path, weld, location, environment):
    data = read_histogram(make_source(tmp_path / 's'), 5000, 'A').to_engine(5000, 'A')
    base = FlawInputs(weld_type=weld, crack_location=location, environment=environment, initial_a_mm=1.6,
                      initial_2c_mm=4.0, embedment_p_mm=8.0 if location in ('EMB', 'EPL') else 0.0,
                      max_years=30, n_increments=4)
    answer = results_of(engine_assess(base.to_engine(), data))
    rules = field_rules(base)
    not_applying = [n for n, r in rules.items() if not r.applies]
    assert not_applying
    for name in not_applying:
        changed = base.model_copy(update={name: CHANGED[name]})
        assert results_of(engine_assess(changed.to_engine(), data)) == answer, name
    applying = [n for n in ('pp_yield_mpa', 'pf_yield_mpa') if rules[n].applies]
    for name in applying:   # and the one that does apply is read
        changed = base.model_copy(update={name: CHANGED[name]})
        assert results_of(engine_assess(changed.to_engine(), data)) != answer, name


# ---------------------------------------------------------------- the v1 import

def test_the_v1_import_links_presets_and_names_its_sources(backend, v1):
    db = sqlite3.connect(v1 / 'metadata.db')
    db.execute("UPDATE fatigue_sessions SET applied_preset_id = 'fp2' WHERE id = 'f2'")
    db.execute("UPDATE fatigue_sessions SET applied_preset_id = 'gone' WHERE id = 'f1'")
    db.commit()
    db.close()
    _, job = run_import(backend, v1)
    assert (job.state, job.failed) == ('finished', 0)
    f1, f2, f3 = (v2_id('flaw', s) for s in ('f1', 'f2', 'f3'))
    assert backend.flaws.inputs_preset_id(f2) == v2_id('fatigue_preset', 'fp2')
    assert backend.flaws.inputs_preset_id(f1) is None and backend.flaws.inputs_preset_id(f3) is None
    assert any('fatigue preset "gone", which isn\'t here' in n for n in backend.v1_import.imports.flaw_source(f1).notes)
    [source] = backend.histogram_sources.list()   # both flaws read the same folder: added once, by its name
    assert source.name == 'Fracture'
    assert backend.flaws.get(f1).histogram.source_name == backend.flaws.get(f2).histogram.source_name == 'Fracture'
