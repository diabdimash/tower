# backend/services/v1_packages.py
"""
v1's .corr packages: format 1 (a batch's inputs in a presets
table by preset name) and format 2 (each item's own inputs), a batch or one
session, as v1's SharingService wrote them. Opening one turns it into a v2
package (format 3) by the v1 import's rules (ADR 0004, services/v1_import.py)
- inputs converted and noted, the preset v1 names linked when one here has
that name, v1's analysis kept as a read-only v1 result - so the preview, a
merge and copies treat it like any other. Each scan takes the id the folder
import gives its v1 dataset, so one imported from v1's folder is recognised.

v1 didn't record its batch's id in a package, only its name: the batch is the
one imported from v1 under that name when there is exactly one, else one
whose id comes from the name, so opening the same package twice finds it.
"""

import io
import json
import tempfile
import uuid
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence

import pandas as pd

from backend.domain.origin import Origin
from backend.domain.package import (PACKAGE_FORMAT, PackagedBatch, PackagedScan, PackagedVersion, PackageManifest)
from backend.domain.preset import Preset
from backend.domain.scan import Scan
from backend.domain.v1_import import convert_inputs, v2_id
from backend.services.packages import (MANIFEST, DamagedPackage, UnreadablePackage, check_sizes, readings_member,
                                       scan_file, small_manifest)
from backend.services.v1_import import _v1_result
from backend.store.scans import write_grid
from backend.store.v1_folder import grid_from_v1_frame

_V1_BATCHES = uuid.UUID('0f1e9b52-5e3a-4f0e-9a64-2b8c6d1e7a90')   # a v1 package's batch id, from its name


def v1_format(path: Path) -> Optional[int]:
    """The package's format when it is one of v1's (1 or 2), else None."""
    try:
        with zipfile.ZipFile(path) as z:
            version = json.loads(small_manifest(z)).get('format_version')
    except Exception:   # not a package at all: read_package says why
        return None
    return version if isinstance(version, int) and version < PACKAGE_FORMAT else None


def convert_v1_package(source: Path, target: Path, label: str, presets_here: Sequence[Preset],
                       batch_named: Callable[[str], Optional[str]]) -> None:
    """Write v1's package at source as a v2 package at target; label names it in any refusal."""
    try:
        with zipfile.ZipFile(source) as z, tempfile.TemporaryDirectory() as tmp:
            check_sizes(z, label)
            manifest = _member_json(z, MANIFEST, label)
            fmt, kind = manifest.get('format_version'), manifest.get('type')
            exported = _when(manifest.get('exported_at'))
            datasets = {d['original_id']: d for d in manifest.get('datasets', [])}
            records = {a['original_id']: _member_json(z, f"analyses/{a['original_id']}/record.json", label)
                       for a in manifest.get('analyses', [])}
            entries = _entries(manifest, kind, label)
            by_name = {p.name: p for p in presets_here}
            scans: List[PackagedScan] = []
            linked: Dict[str, Preset] = {}
            with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as out:
                for entry in entries:
                    dataset_id = entry['dataset_ref']
                    scan_id = v2_id('scan', dataset_id)
                    if any(s.scan.id == scan_id for s in scans):
                        continue   # v1 let a dataset sit in a batch twice; it is one scan
                    try:
                        raw = z.read(f'datasets/{dataset_id}/data.parquet')
                    except KeyError:
                        raise DamagedPackage(f"{label}: {entry['name']}'s readings are missing") from None
                    grid = grid_from_v1_frame(pd.read_parquet(io.BytesIO(raw)))
                    parquet = Path(tmp) / f'{scan_id}.parquet'
                    write_grid(parquet, grid)
                    out.write(parquet, readings_member(scan_id, grid.fingerprint), compress_type=zipfile.ZIP_STORED)
                    packaged, preset = _scan(entry, scan_id, grid, datasets.get(dataset_id, {}), records, by_name,
                                             exported)
                    if preset is not None:
                        linked[preset.id] = preset
                    scans.append(packaged)
                    out.writestr(scan_file(scan_id), packaged.model_dump_json())
                batch = None
                if kind == 'batch':
                    name = (manifest.get('batch') or {}).get('name') or label
                    batch = PackagedBatch(id=batch_named(name) or uuid.uuid5(_V1_BATCHES, name).hex, name=name,
                                          description=(manifest.get('batch') or {}).get('description') or None,
                                          created_at=exported, scan_ids=[s.scan.id for s in scans])
                out.writestr(MANIFEST, PackageManifest(
                    format_version=PACKAGE_FORMAT, kind='corr', history='current',
                    origin=Origin(shared_at=exported, engine_version='v1', schema_version=0),
                    scan_ids=[s.scan.id for s in scans], batch=batch, presets=list(linked.values()),
                    v1_format=fmt).model_dump_json(indent=1))
    except (UnreadablePackage, zipfile.BadZipFile):
        raise
    except (KeyError, ValueError, TypeError) as e:
        raise DamagedPackage(f'{label}: a v1 package this Tower cannot read ({type(e).__name__}: {e})') from None


def _entries(manifest: Dict[str, Any], kind: str, label: str) -> List[Dict[str, Any]]:
    """The scans in the package, in its order: each one's dataset, name, v1 inputs and analysis."""
    if kind == 'batch':
        legacy = manifest.get('presets') or {}   # format 1: the inputs by preset name
        entries = []
        for item in manifest.get('items', []):
            inputs = item.get('inputs')
            if isinstance(inputs, str):
                inputs = json.loads(inputs)
            notes = []
            if inputs is None:
                inputs = legacy.get(item.get('preset_name', 'default'))
                if inputs is not None:
                    notes.append(f"inputs from the package's preset \"{item.get('preset_name')}\" (a format 1 package)")
            if item.get('is_compressed'):
                notes.append(f"v1 dropped columns at import: {item.get('original_grid_size')} -> "
                             f"{item.get('compressed_grid_size')} (readings, row x column)")
            entries.append({'dataset_ref': item['dataset_ref'], 'name': item.get('filename') or item['dataset_ref'],
                            'inputs': inputs, 'analysis_ref': item.get('analysis_ref'), 'kept_for': 'batch item',
                            'notes': notes})
        return entries
    if kind == 'session':
        session = manifest.get('session') or {}
        return [{'dataset_ref': session['dataset_ref'], 'name': session.get('name') or label,
                 'inputs': session.get('current_inputs'), 'analysis_ref': session.get('analysis_ref'),
                 'kept_for': 'session', 'notes': []}]
    raise UnreadablePackage(f'{label} is a v1 package of a kind this Tower doesn\'t know ({kind})')


def _scan(entry, scan_id, grid, dataset, records, presets_by_name, exported):
    notes = list(entry['notes'])
    raw = entry['inputs']
    if raw:
        inputs, input_notes = convert_inputs(raw)
        notes += input_notes
    else:
        inputs, raw = None, {}
        notes.append('no inputs in v1')
    preset = None
    if inputs is not None:
        shown = str(raw.get('config_display') or '').strip()
        name = shown[:-len(' [Modified]')] if shown.endswith(' [Modified]') else shown
        if name and name != 'Custom':
            preset = presets_by_name.get(name)
            if preset is None:
                notes.append(f'v1 says its inputs were filled from preset "{name}", which isn\'t here')
    v1_results = []
    record = records.get(entry['analysis_ref'])
    if record is not None:
        row = {'id': record['original_id'], 'inputs': json.dumps(record.get('inputs') or {}),
               'results': json.dumps(record.get('results') or {}), 'summary': json.dumps(record.get('summary') or {}),
               'grid_hash': record.get('grid_hash'), 'completed_at': None, 'started_at': None, 'created_at': None}
        v1_results.append(_v1_result(scan_id, entry['kept_for'], row, True,
                                     {'grid_hash': dataset.get('grid_hash')}, notes))
    scan = Scan(id=scan_id, name=entry['name'], source_filename=dataset.get('source_filename') or entry['name'],
                n_rows=grid.shape[0], n_cols=grid.shape[1], fingerprint=grid.fingerprint, version=1, created_at=exported)
    return PackagedScan(
        scan=scan, versions=[PackagedVersion(number=1, fingerprint=grid.fingerprint, saved_at=exported, changed=0,
                                             packed=True)],
        inputs=inputs, preset_id=preset.id if preset else None, v1_results=v1_results,
        notes=list(dict.fromkeys(notes)), v1_dataset_id=entry['dataset_ref']), preset


def _member_json(z: zipfile.ZipFile, member: str, label: str):
    try:
        return json.loads(z.read(member))
    except KeyError:
        raise DamagedPackage(f'{label} is missing {member}') from None


def _when(value) -> datetime:
    """v1 wrote utcnow().isoformat(): UTC without saying so."""
    try:
        found = datetime.fromisoformat(value)
    except (TypeError, ValueError):
        return datetime.now(timezone.utc)
    return found if found.tzinfo else found.replace(tzinfo=timezone.utc)
