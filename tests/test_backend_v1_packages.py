# tests/test_backend_v1_packages.py
"""
v1's .corr packages (M7 slice 7): format 1 (inputs in a presets table) and
format 2 (each item's own inputs), batches and sessions, opened by the v1
import's rules (ADR 0004) - inputs converted and noted, the preset v1 names
linked when it is here, v1's analysis kept as a read-only v1 result - and
each scan given the id the folder import gives it, so one imported from v1's
folder before is recognised. Laid out here as v1's SharingService wrote them.
"""

import io
import json
import zipfile

import numpy as np
import pandas as pd
import pytest

from backend.domain.package_import import ImportOrder
from backend.domain.preset import Preset
from backend.domain.v1_import import v2_id
from backend.wiring import build_backend
from test_backend_assessments import synthetic_grid

V1_INPUTS = {'pipe_type': 'Booster Line', 'nominal_wall_in': 0.5, 'external_diameter_in': 5, 'internal_diameter_in': 4,
             's_mm': 6.0, 'years_service': 13.0, 'minimum_real_value_mm': 10.8, 'corrosion_rate_lml_mm_per_yr': 0.285,
             'config_display': 'FT-H - Booster Line [Modified]', 'config_base_model': 'FT-H', 'c_mm': 6.0,
             'mode': 'Global', 'surprise_key': 1}


@pytest.fixture
def here(tmp_path):
    return build_backend(tmp_path / 'here')


def frame(seed, cols=53):
    grid = synthetic_grid(rows=60, cols=cols, seed=seed)
    df = pd.DataFrame(grid.readings, columns=[str(i) for i in range(1, cols + 1)])
    df.insert(0, 'Position', [f'{r * 15}' for r in range(len(df))])
    return df


def v1_package(path, kind='batch', fmt=2, n=2, damaged=False):
    """A package as v1's SharingService.export_batch / export_session wrote it."""
    manifest = {'format_version': fmt, 'type': kind, 'exported_at': '2026-03-16T11:58:39', 'datasets': [], 'analyses': []}
    with zipfile.ZipFile(path, 'w') as z:
        for i in range(n):
            ds, an = f'ds-{i}', f'an-{i}'
            buffer = io.BytesIO()
            frame(i).to_parquet(buffer)
            if not damaged:
                z.writestr(f'datasets/{ds}/data.parquet', buffer.getvalue())
            z.writestr(f'datasets/{ds}/meta.json', json.dumps({'source_filename': f'BR-{i}.CSV', 'grid_hash': f'h{i}'}))
            manifest['datasets'].append({'original_id': ds, 'source_filename': f'BR-{i}.CSV', 'grid_hash': f'h{i}'})
            record = {'original_id': an, 'type': 'corrosion_lml', 'inputs': V1_INPUTS,
                      'results': {'min_rl_burst_years': 14.0, 'series_burst_years': [14, 15]},
                      'summary': {'min_remaining_life': 10.0}, 'grid_hash': f'h{i}', 'dataset_ref': ds,
                      'status': 'complete'}
            z.writestr(f'analyses/{an}/record.json', json.dumps(record))
            manifest['analyses'].append({'original_id': an, 'type': 'corrosion_lml', 'dataset_ref': ds, 'has_windows': False})
            if kind == 'batch':
                manifest.setdefault('items', []).append({
                    'filename': f'BR-{i}.CSV', 'preset_name': 'Riser preset', 'inputs': V1_INPUTS if fmt == 2 else None,
                    'status': 'complete', 'results_summary': {'min_rl': 10.0}, 'is_compressed': 0,
                    'dataset_ref': ds, 'analysis_ref': an})
        if kind == 'batch':
            manifest['batch'] = {'name': 'Brava Reruns Batch 2026-03-13 09:11', 'description': ''}
            if fmt == 1:
                manifest['presets'] = {'Riser preset': V1_INPUTS}
        else:
            manifest['session'] = {'name': 'test Session', 'type': 'single', 'current_inputs': V1_INPUTS,
                                   'dataset_ref': 'ds-0', 'analysis_ref': 'an-0'}
        z.writestr('manifest.json', json.dumps(manifest))
    return path


def opened(here, path):
    started = here.package_import.receive(io.BytesIO(path.read_bytes()), path.name)
    here.jobs.run(started.id)
    return here.package_import.status(started.id)


def merged(here, received_id):
    run = here.package_import.start(received_id, ImportOrder(mode='merge'))
    here.jobs.run(run.job_id)
    done = here.package_import.import_status(run.job_id)
    assert done.state == 'finished' and done.failures == [], done.failures
    return done


@pytest.mark.parametrize('fmt', [1, 2])
def test_a_v1_batch_package_opens_by_the_v1_import_rules(here, tmp_path, fmt):
    here.presets.add(Preset(id='p1', name='FT-H - Booster Line', manufacturer='FT-H', inputs={'years_service': 9.0},
                            created_at='2026-01-01T00:00:00+00:00'))
    status = opened(here, v1_package(tmp_path / 'Brava.corr', fmt=fmt))
    assert status.state == 'ready', status.error
    p = status.preview
    assert p.v1_format == fmt and p.origin.machine is None and p.origin.engine_version == 'v1'
    assert [(s.name, s.scan_id, s.here) for s in p.scans] == [
        ('BR-0.CSV', v2_id('scan', 'ds-0'), False), ('BR-1.CSV', v2_id('scan', 'ds-1'), False)]
    assert any('surprise_key' in n for n in p.scans[0].notes)
    assert p.batch.name == 'Brava Reruns Batch 2026-03-13 09:11' and not p.batch.here
    assert p.scans[0].v1_results_to_add == 1 and p.scans[0].assessments_to_add == 0

    done = merged(here, status.id)
    scan_id = v2_id('scan', 'ds-0')
    assert done.scan_ids == [scan_id, v2_id('scan', 'ds-1')]
    assert here.scans.get(scan_id).source_filename == 'BR-0.CSV'
    inputs = here.scans.inputs(scan_id)
    assert (inputs.pipe_type, inputs.years_service, inputs.minimum_real_value_mm) == ('Booster Line', 13.0, 10.8)
    assert here.scans.inputs_preset_id(scan_id) == 'p1'                     # the preset v1 names, here by name
    [v1] = here.v1_import.imports.results(scan_id)
    assert (v1.id, v1.kept_for, v1.shown_by_v1, v1.min_remaining_life_years) == ('an-0', 'batch item', True, 10.0)
    assert any('surprise_key' in n for n in here.v1_import.imports.source(scan_id).notes)
    [batch] = here.batches.list()
    assert batch.name == 'Brava Reruns Batch 2026-03-13 09:11' and here.batches.scan_ids(batch.id) == done.scan_ids

    again = opened(here, v1_package(tmp_path / 'Brava again.corr', fmt=fmt))   # the same package once more
    assert again.preview.batch.here and all(s.readings == 'same' for s in again.preview.scans)
    merged(here, again.id)
    assert len(here.scans.list()) == 2 and len(here.batches.list()) == 1


def test_a_v1_session_package_is_one_scan(here, tmp_path):
    status = opened(here, v1_package(tmp_path / 'test Session.corr', kind='session', n=1))
    assert status.state == 'ready', status.error
    [scan] = status.preview.scans
    assert scan.name == 'test Session' and status.preview.batch is None
    merged(here, status.id)
    [v1] = here.v1_import.imports.results(scan.scan_id)
    assert v1.kept_for == 'session'
    assert here.scans.inputs(scan.scan_id).years_service == 13.0


def test_a_scan_imported_from_v1s_folder_is_recognised(here, tmp_path):
    scan_id = v2_id('scan', 'ds-0')
    df = frame(0)
    grid_scan = here.scans.add('BR-0.CSV', synthetic_grid(rows=60, cols=53, seed=0), scan_id=scan_id)
    here.batches.add('Brava Reruns Batch 2026-03-13 09:11', batch_id=v2_id('batch', 'b1'), v1_id='b1')
    here.batch_service.move(v2_id('batch', 'b1'), [scan_id])
    p = opened(here, v1_package(tmp_path / 'Brava.corr', n=1)).preview
    assert p.scans[0].here and p.scans[0].readings == 'same' and grid_scan.fingerprint
    assert (p.batch.here, p.batch.id) == (True, v2_id('batch', 'b1'))   # v1's batch of that name, imported before
    assert df.shape == (60, 54)


def test_a_damaged_v1_package_is_refused(here, tmp_path):
    status = opened(here, v1_package(tmp_path / 'broken.corr', damaged=True))
    assert status.state == 'failed' and status.error.startswith('broken.corr') and 'readings' in status.error
