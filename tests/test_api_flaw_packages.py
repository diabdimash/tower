# tests/test_api_flaw_packages.py
"""
Sharing and opening .flaw packages through the API (M8 slice 10): a flaw
batch shared from one data folder and opened in another, merged there as the
same flaws, then changed on both sides and merged back by M7's rules, with
the stress histogram where a scan has readings. Also copies, the names a
package is offered under, and what is refused.
"""

from datetime import datetime, timedelta

import pytest
from fastapi.testclient import TestClient

from api.app import create_app
from backend.wiring import build_backend
from fatigue_source_for_tests import make_source

CRACK = {'initial_a_mm': 1.6, 'initial_2c_mm': 4.0, 'max_years': 30, 'n_increments': 4}


class Machine:
    """A data folder with its API, running each job it is asked to as it is asked."""

    def __init__(self, root):
        self.backend = build_backend(root)
        app = create_app(self.backend)
        self.launched = []
        app.state.launch_job = self.launched.append
        self.client = TestClient(app)

    def run_jobs(self):
        while self.launched:
            self.backend.jobs.run(self.launched.pop(0))

    def get(self, url):
        r = self.client.get(f'/api{url}')
        assert r.status_code == 200, r.text
        return r.json()

    def post(self, url, body=None, code=None):
        r = self.client.post(f'/api{url}', json=body)
        assert code is None or r.status_code == code, r.text
        return r

    def assess(self, flaw_id):
        sheet = self.get(f'/flaws/{flaw_id}')
        self.post(f'/flaws/{flaw_id}/fatigue-runs', {'inputs_fingerprint': sheet['inputs_fingerprint'],
                                                     'histogram_fingerprint': sheet['flaw']['histogram']['fingerprint']}, 202)
        self.run_jobs()

    def share(self, order) -> tuple:
        status = self.post('/packages/flaws', order, 202).json()
        self.run_jobs()
        assert self.get(f"/exports/{status['job_id']}")['state'] == 'ready'
        file = self.client.get(f"/api/exports/{status['job_id']}/file")
        assert file.status_code == 200 and file.content[:2] == b'PK'
        return status['filename'], file.content

    def receive(self, filename, content) -> dict:
        r = self.client.post('/api/packages/received', files={'file': (filename, content, 'application/zip')})
        assert r.status_code == 202, r.text
        self.run_jobs()
        received = self.get(f"/packages/received/{r.json()['id']}")
        assert received['state'] == 'ready', received
        return received

    def import_flaws(self, received, order) -> dict:
        run = self.post(f"/packages/received/{received['id']}/import-flaws", order, 202).json()
        self.run_jobs()
        run = self.get(f"/packages/flaw-imports/{run['job_id']}")
        assert run['state'] == 'finished' and run['failures'] == [], run
        return run

    def rows(self, batch_id):
        return {r['name']: r for r in self.get(f'/flaw-batches/{batch_id}/flaws')}


def named(pattern: str) -> set:
    """A package's name as made today, or yesterday when the test ran across midnight."""
    now = datetime.now()
    return {pattern.format(day.strftime('%Y-%m-%d')) for day in (now, now - timedelta(days=1))}


@pytest.fixture
def here(tmp_path):
    return Machine(tmp_path / 'here')


@pytest.fixture
def there(tmp_path):
    return Machine(tmp_path / 'there')


@pytest.fixture
def shared(here, tmp_path):
    """On `here`: a flaw batch of J-1 (filled from a preset, assessed), J-2 (assessed) and J-3 (no histogram)."""
    folder = make_source(tmp_path / 'Brava')
    source = here.post('/histogram-sources', {'name': 'Brava', 'folder': str(folder)}, 201).json()
    preset = here.post('/fatigue-presets', {'name': 'Brava X65', 'inputs': {'outer_diameter_mm': 323.9}}, 201).json()
    batch = here.post('/flaw-batches', {'name': 'Riser A'}, 201).json()
    ids = {}
    for name in ('J-1', 'J-2', 'J-3'):
        ids[name] = here.post('/flaws', {'name': name, 'batch_id': batch['id']}, 201).json()['flaw']['id']
        here.client.patch(f'/api/flaws/{ids[name]}/inputs', json={'values': CRACK})
        if name != 'J-3':
            r = here.client.put(f'/api/flaws/{ids[name]}/histogram',
                                json={'source_id': source['id'], 'water_depth_ft': 5000, 'zone': 'A'})
            assert r.status_code == 200, r.text
    here.post(f"/flaws/{ids['J-1']}/inputs/preset", {'preset_id': preset['id']}, 200)
    for name in ('J-1', 'J-2'):
        here.assess(ids[name])
    return {'batch': batch, 'ids': ids, 'preset': preset, 'source': source, 'folder': folder}


def test_a_flaw_batch_round_trip_between_two_data_folders(here, there, shared, tmp_path):
    batch, ids = shared['batch'], shared['ids']
    filename, content = here.share({'batch_id': batch['id']})
    assert filename in named('Riser A {}.flaw')

    # opened there: all new, nothing written yet
    received = there.receive(filename, content)
    assert received['kind'] == 'flaw' and received['preview'] is None
    p = received['flaw_preview']
    assert (p['new_flaws'], p['flaws_here'], p['history']) == (3, 0, 'current')
    assert [f['name'] for f in p['flaws']] == ['J-1', 'J-2', 'J-3']
    assert p['batch'] == {'id': batch['id'], 'name': 'Riser A', 'here': False, 'here_name': None, 'flaws': 3,
                          'missing_here': 0, 'only_here': 0, 'order_differs': False}
    assert [(q['name'], q['status']) for q in p['presets']] == [('Brava X65', 'new')]
    assert p['origin']['machine'] and p['flaws'][0]['assessments_to_add'] == 1
    assert there.get('/flaws') == []

    run = there.import_flaws(received, {'mode': 'merge'})
    assert run['batch_id'] == batch['id'] and run['flaw_ids'] == [ids['J-1'], ids['J-2'], ids['J-3']]

    # the same flaws there, as they are here
    ours, theirs = here.rows(batch['id']), there.rows(batch['id'])
    assert list(theirs) == ['J-1', 'J-2', 'J-3']
    for name in theirs:
        a, b = ours[name], theirs[name]
        assert (b['id'], b['state'], b['histogram'], b['preset'], b['answer']) == (
            a['id'], a['state'], a['histogram'], a['preset'], a['answer'])
    assert theirs['J-1']['state'] == 'up_to_date' and theirs['J-3']['state'] == 'not_ready'
    assert there.get(f"/flaws/{ids['J-1']}")['inputs'] == here.get(f"/flaws/{ids['J-1']}")['inputs']
    fingerprint = theirs['J-2']['histogram']['fingerprint']
    assert there.get(f'/histograms/{fingerprint}') == here.get(f'/histograms/{fingerprint}')   # the bins came too
    answer = there.get(f"/fatigue-assessments/{theirs['J-1']['answer']['assessment_id']}")['assessment']
    assert answer['origin']['package'] == filename and answer['origin']['machine'] == p['origin']['machine']
    assert there.get(f"/fatigue-assessments/{theirs['J-1']['answer']['assessment_id']}/growth")   # rebuilt from the bins

    # the same package again: all here, nothing to add, and merging changes nothing
    again = there.receive(filename, content)['flaw_preview']
    assert (again['new_flaws'], again['flaws_here']) == (0, 3)
    assert all(not f['inputs'] and not f['histogram_differs'] and f['assessments_to_add'] == 0 for f in again['flaws'])
    assert again['presets'][0]['status'] == 'here' and again['batch']['here']
    there.import_flaws(there.receive(filename, content), {'mode': 'merge'})
    assert there.rows(batch['id']) == theirs
    assert len(there.get('/flaws')) == 3 and len(there.get('/fatigue-presets')) == 1


def test_changes_on_both_sides_merge_back_as_chosen(here, there, shared, tmp_path):
    batch, ids = shared['batch'], shared['ids']
    there.import_flaws(there.receive(*here.share({'batch_id': batch['id']})), {'mode': 'merge'})

    # there: J-1's crack measured again, J-2 moved to zone C and assessed, J-3 given its histogram
    there_folder = make_source(tmp_path / 'Brava there')
    source = there.post('/histogram-sources', {'name': 'Brava', 'folder': str(there_folder)}, 201).json()
    there.client.patch(f"/api/flaws/{ids['J-1']}/inputs", json={'values': {'initial_a_mm': 2.0}})
    for name, zone in (('J-2', 'C'), ('J-3', 'A')):
        r = there.client.put(f'/api/flaws/{ids[name]}/histogram',
                             json={'source_id': source['id'], 'water_depth_ft': 5000, 'zone': zone})
        assert r.status_code == 200, r.text
    there.assess(ids['J-2'])
    # here: J-1's crack measured too, another way
    here.client.patch(f"/api/flaws/{ids['J-1']}/inputs", json={'values': {'initial_a_mm': 1.8}})

    received = here.receive(*there.share({'batch_id': batch['id']}))
    flaws = {f['name']: f for f in received['flaw_preview']['flaws']}
    assert flaws['J-1']['inputs'] == [{'name': 'initial_a_mm', 'here': 1.8, 'package': 2.0}]
    assert not flaws['J-1']['histogram_differs']
    assert flaws['J-2']['histogram_differs'] and flaws['J-2']['histogram_package']['zone'] == 'C'
    assert flaws['J-2']['histogram_here']['zone'] == 'A' and flaws['J-2']['assessments_to_add'] == 1
    assert flaws['J-3']['histogram_here'] is None and not flaws['J-3']['histogram_differs']   # none here: taken

    # keep this machine's J-1 inputs; take the package's histograms (the default)
    here.import_flaws(received, {'mode': 'merge', 'inputs_from_package': []})
    rows = here.rows(batch['id'])
    assert here.get(f"/flaws/{ids['J-1']}")['inputs']['initial_a_mm'] == 1.8
    assert rows['J-2']['histogram']['zone'] == 'C' and rows['J-2']['state'] == 'up_to_date'
    assert rows['J-2']['answer']['assessment_id'] == there.rows(batch['id'])['J-2']['answer']['assessment_id']
    assert rows['J-3']['histogram']['zone'] == 'A' and rows['J-3']['state'] == 'never'
    assert len(here.get(f"/flaws/{ids['J-2']}/fatigue-assessments")) == 2   # its own, and the one made there


def test_a_histogram_left_unticked_stays(here, there, shared, tmp_path):
    batch, ids = shared['batch'], shared['ids']
    there.import_flaws(there.receive(*here.share({'batch_id': batch['id']})), {'mode': 'merge'})
    source = there.post('/histogram-sources', {'name': 'Brava', 'folder': str(make_source(tmp_path / 'B2'))}, 201).json()
    there.client.put(f"/api/flaws/{ids['J-2']}/histogram",
                     json={'source_id': source['id'], 'water_depth_ft': 5000, 'zone': 'C'})
    received = here.receive(*there.share({'flaw_ids': [ids['J-2']]}))
    here.import_flaws(received, {'mode': 'merge', 'histograms_from_package': []})
    assert here.rows(batch['id'])['J-2']['histogram']['zone'] == 'A'


def test_copies_are_new_flaws_in_a_new_flaw_batch(here, shared):
    batch, ids = shared['batch'], shared['ids']
    received = here.receive(*here.share({'batch_id': batch['id']}))
    assert received['flaw_preview']['flaws_here'] == 3
    run = here.import_flaws(received, {'mode': 'copy'})
    assert run['batch_id'] != batch['id'] and not set(run['flaw_ids']) & set(ids.values())
    assert here.get(f"/flaw-batches/{run['batch_id']}")['name'] == 'Riser A (copy)'
    copies, originals = here.rows(run['batch_id']), here.rows(batch['id'])
    assert list(copies) == ['J-1', 'J-2', 'J-3']
    for name in copies:
        assert (copies[name]['state'], copies[name]['histogram']) == (originals[name]['state'], originals[name]['histogram'])
    assert copies['J-1']['answer']['assessment_id'] != originals['J-1']['answer']['assessment_id']
    assert copies['J-1']['answer']['remaining_life_years'] == originals['J-1']['answer']['remaining_life_years']
    assert len(here.get('/flaws')) == 6


def test_a_selection_and_one_flaw_are_named_as_the_scans_are(here, shared):
    ids = shared['ids']
    name, _ = here.share({'flaw_ids': [ids['J-3'], ids['J-1']]})
    assert name in named('Riser A (2 flaws) {}.flaw')
    name, content = here.share({'flaw_ids': [ids['J-2']]})
    assert name in named('J-2 {}.flaw')
    received = here.receive(name, content)['flaw_preview']
    assert received['batch']['flaws'] == 1 and [f['name'] for f in received['flaws']] == ['J-2']
    loose = here.post('/flaws', {'name': 'K-9'}, 201).json()['flaw']['id']
    name, _ = here.share({'flaw_ids': [loose, ids['J-1']]})
    assert name in named('2 flaws {}.flaw')


def test_what_is_refused(here, there, shared):
    assert here.post('/packages/flaws', {'batch_id': shared['batch']['id'], 'flaw_ids': [shared['ids']['J-1']]}).status_code == 422
    assert here.post('/packages/flaws', {'flaw_ids': ['nope']}).status_code == 404
    received = there.receive(*here.share({'batch_id': shared['batch']['id']}))
    r = there.post(f"/packages/received/{received['id']}/import", {'mode': 'merge'})
    assert r.status_code == 409 and 'fatigue package' in r.json()['detail']
    # a damaged .flaw is refused on opening, naming it
    filename, content = here.share({'flaw_ids': [shared['ids']['J-1']]})
    broken = there.client.post('/api/packages/received', files={'file': (filename, content[:len(content) // 2])})
    there.run_jobs()
    status = there.get(f"/packages/received/{broken.json()['id']}")
    assert status['state'] == 'failed' and filename in status['error']


@pytest.mark.parametrize('choice, order, k1_batch, j2_batch', [
    ('keep_order', ['J-3', 'J-1', 'K-1', 'J-4'], 'Riser A', 'Other'),       # J-2 stays in the other flaw batch there
    ('package_order', ['J-1', 'J-3', 'J-4', 'K-1'], 'Riser A', 'Other'),
    ('as_package', ['J-1', 'J-2', 'J-3', 'J-4'], None, 'Riser A'),           # K-1 taken out, kept; J-2 moved in
])
def test_the_flaw_batch_choices(here, there, shared, choice, order, k1_batch, j2_batch):
    batch, ids = shared['batch'], shared['ids']
    there.import_flaws(there.receive(*here.share({'batch_id': batch['id']})), {'mode': 'merge'})
    # there: J-2 moved to another flaw batch, K-1 made in Riser A, the order changed
    other = there.post('/flaw-batches', {'name': 'Other'}, 201).json()
    there.post(f"/flaw-batches/{other['id']}/flaws", {'flaw_ids': [ids['J-2']]}, 200)
    k1 = there.post('/flaws', {'name': 'K-1', 'batch_id': batch['id']}, 201).json()['flaw']['id']
    r = there.client.put(f"/api/flaw-batches/{batch['id']}/flaws/order", json={'flaw_ids': [ids['J-3'], ids['J-1'], k1]})
    assert r.status_code == 200, r.text
    # here: J-4 added
    here.post('/flaws', {'name': 'J-4', 'batch_id': batch['id']}, 201)

    received = there.receive(*here.share({'batch_id': batch['id']}))
    preview = received['flaw_preview']['batch']
    assert (preview['missing_here'], preview['only_here'], preview['order_differs']) == (2, 1, True)   # J-2 and J-4; K-1
    assert {f['name']: (f['here_batch'] or {}).get('name') for f in received['flaw_preview']['flaws']}['J-2'] == 'Other'
    there.import_flaws(received, {'mode': 'merge', 'batch': choice})
    assert list(there.rows(batch['id'])) == order
    names = {r['name']: (r['batch'] or {}).get('name') for r in there.get('/flaws')}
    assert (names['K-1'], names['J-2']) == (k1_batch, j2_batch)
