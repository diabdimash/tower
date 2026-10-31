# # app/services/sharing_service.py
# """
# Export/Import service for sharing sessions and batches between users.

# Produces self-contained .zip packages containing:
#   manifest.json                           - metadata + references
#   datasets/{id}/data.parquet + meta.json  - grid DataFrames (from DatasetStore)
#   analyses/{id}/record.json               - analysis DB record
#   analyses/{id}/windows/*.parquet         - window data (from WindowStorage)

# Usage:
#     sharing = SharingService(ctx)
    
#     # Export
#     path = sharing.export_session(session_id)
#     path = sharing.export_batch(batch_id)
    
#     # Import (auto-detects type)
#     result = sharing.import_package(path)
# """

# import json
# import zipfile
# import tempfile
# import uuid
# from pathlib import Path
# from datetime import datetime
# from io import BytesIO
# from typing import TYPE_CHECKING, Optional

# import pandas as pd

# if TYPE_CHECKING:
#     from app.app_context import AppContext

# FORMAT_VERSION = 2  # Bumped for inputs column support
# EXPORT_EXTENSION = '.corr'


# class SharingService:
#     """Export and import sessions/batches as portable .zip packages."""

#     def __init__(self, ctx: 'AppContext'):
#         self.ctx = ctx
#         self.data_root = ctx.data_root

#     # ===============================================================
#     #  EXPORT SESSION
#     # ===============================================================

#     def export_session(self, session_id: str, output_dir: Path = None) -> Path:
#         """Export a single session with its dataset, analysis, and window data."""
#         session = self.ctx.session_service.get_session(session_id)
#         if not session:
#             raise ValueError(f"Session {session_id} not found")

#         # get_session already JSON-parses current_inputs and current_results
#         # Find analysis_id from current_results (analysis_service embeds it there)
#         analysis_id = None
#         current_results = session.get('current_results')
#         if isinstance(current_results, dict):
#             analysis_id = current_results.get('analysis_id')

#         manifest = {
#             'format_version': FORMAT_VERSION,
#             'type': 'session',
#             'exported_at': datetime.utcnow().isoformat(),
#             'session': {
#                 'name': session.get('name', 'Untitled'),
#                 'type': session.get('type', 'single'),
#                 'description': session.get('description', ''),
#                 'current_inputs': session.get('current_inputs'),
#                 'current_results': current_results,
#                 'grid_hash': session.get('grid_hash'),
#                 'dataset_ref': session.get('dataset_id'),
#                 'analysis_ref': analysis_id,
#             },
#             'datasets': [],
#             'analyses': [],
#         }

#         # Resolve output path
#         output_dir = Path(output_dir or tempfile.gettempdir())
#         output_dir.mkdir(parents=True, exist_ok=True)
#         safe_name = _sanitize(session.get('name', 'session'))
#         ts = datetime.now().strftime('%Y%m%d_%H%M%S')
#         zip_path = output_dir / f"{safe_name}_{ts}{EXPORT_EXTENSION}"

#         with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
#             # Pack dataset
#             ds_id = session.get('dataset_id')
#             if ds_id:
#                 ds_info = self._pack_dataset(zf, ds_id)
#                 if ds_info:
#                     manifest['datasets'].append(ds_info)

#             # Pack analysis + window parquets
#             if analysis_id:
#                 a_info = self._pack_analysis(zf, analysis_id)
#                 if a_info:
#                     manifest['analyses'].append(a_info)

#             zf.writestr('manifest.json', json.dumps(manifest, indent=2, default=str))

#         print(f"Exported session '{session.get('name')}' -> {zip_path} "
#               f"({zip_path.stat().st_size / 1024:.0f} KB)")
#         return zip_path

#     # ===============================================================
#     #  EXPORT BATCH
#     # ===============================================================

#     def export_batch(self, batch_id: str, output_dir: Path = None) -> Path:
#         """Export a batch with all items, datasets, presets, analyses, and windows."""
#         batch = self.ctx.batch_service.get_batch_session(batch_id)
#         if not batch:
#             raise ValueError(f"Batch {batch_id} not found")

#         items = batch.get('items', [])
#         presets = batch.get('presets', {})

#         manifest = {
#             'format_version': FORMAT_VERSION,
#             'type': 'batch',
#             'exported_at': datetime.utcnow().isoformat(),
#             'batch': {
#                 'name': batch.get('name', 'Untitled Batch'),
#                 'description': batch.get('description', ''),
#             },
#             'presets': presets,
#             'items': [],
#             'datasets': [],
#             'analyses': [],
#         }

#         output_dir = Path(output_dir or tempfile.gettempdir())
#         output_dir.mkdir(parents=True, exist_ok=True)
#         safe_name = _sanitize(batch.get('name', 'batch'))
#         ts = datetime.now().strftime('%Y%m%d_%H%M%S')
#         zip_path = output_dir / f"{safe_name}_{ts}{EXPORT_EXTENSION}"

#         added_datasets = set()
#         added_analyses = set()

#         with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
#             for item in items:
#                 if isinstance(item, str):
#                     continue

#                 # Parse results_summary if it's a JSON string
#                 results_summary = item.get('results_summary')
#                 if isinstance(results_summary, str):
#                     try:
#                         results_summary = json.loads(results_summary)
#                     except (json.JSONDecodeError, TypeError):
#                         pass

#                 # Parse item inputs (new column)
#                 item_inputs = item.get('inputs')
#                 if isinstance(item_inputs, str):
#                     try:
#                         item_inputs = json.loads(item_inputs)
#                     except (json.JSONDecodeError, TypeError):
#                         item_inputs = None

#                 item_export = {
#                     'filename': item.get('filename', ''),
#                     'preset_name': item.get('preset_name', 'default'),
#                     'inputs': item_inputs,  # Item's own inputs
#                     'status': item.get('status', 'pending'),
#                     'results_summary': results_summary,
#                     'is_compressed': item.get('is_compressed', 0),
#                     'original_grid_size': item.get('original_grid_size', ''),
#                     'compressed_grid_size': item.get('compressed_grid_size', ''),
#                     'dataset_ref': item.get('dataset_id'),
#                     'analysis_ref': item.get('last_analysis_id'),
#                 }
#                 manifest['items'].append(item_export)

#                 # Pack dataset (deduplicate)
#                 ds_id = item.get('dataset_id')
#                 if ds_id and ds_id not in added_datasets:
#                     ds_info = self._pack_dataset(zf, ds_id)
#                     if ds_info:
#                         manifest['datasets'].append(ds_info)
#                         added_datasets.add(ds_id)

#                 # Pack analysis + windows (deduplicate)
#                 a_id = item.get('last_analysis_id')
#                 if a_id and a_id not in added_analyses:
#                     a_info = self._pack_analysis(zf, a_id)
#                     if a_info:
#                         manifest['analyses'].append(a_info)
#                         added_analyses.add(a_id)

#             zf.writestr('manifest.json', json.dumps(manifest, indent=2, default=str))

#         print(f"Exported batch '{batch.get('name')}' ({len(items)} items) -> {zip_path} "
#               f"({zip_path.stat().st_size / (1024*1024):.1f} MB)")
#         return zip_path

#     # ===============================================================
#     #  IMPORT (auto-detects session vs batch)
#     # ===============================================================

#     def import_package(self, zip_path: Path) -> dict:
#         """
#         Import a .corr/.zip package. Returns dict with:
#           type, session_id or batch_id, name, datasets_imported,
#           analyses_imported, items_imported (batch only)
#         """
#         zip_path = Path(zip_path)
#         if not zip_path.exists():
#             raise FileNotFoundError(f"Package not found: {zip_path}")

#         with zipfile.ZipFile(zip_path, 'r') as zf:
#             try:
#                 manifest = json.loads(zf.read('manifest.json'))
#             except (KeyError, json.JSONDecodeError) as e:
#                 raise ValueError(
#                     f"Invalid package: missing or corrupt manifest.json ({e})"
#                 )

#             version = manifest.get('format_version', 0)
#             if version > FORMAT_VERSION:
#                 raise ValueError(
#                     f"Package version {version} is newer than supported "
#                     f"({FORMAT_VERSION}). Please update your application."
#                 )

#             # Step 1: Import datasets -> {old_id: new_id}
#             dataset_map = self._unpack_datasets(
#                 zf, manifest.get('datasets', [])
#             )

#             # Step 2: Import analyses -> {old_id: new_id}
#             analysis_map = self._unpack_analyses(
#                 zf, manifest.get('analyses', []), dataset_map
#             )

#             # Step 3: Import session or batch
#             pkg_type = manifest.get('type')
#             if pkg_type == 'session':
#                 return self._import_session(manifest, dataset_map, analysis_map)
#             elif pkg_type == 'batch':
#                 return self._import_batch(manifest, dataset_map, analysis_map)
#             else:
#                 raise ValueError(f"Unknown package type: {pkg_type}")

#     # ===============================================================
#     #  PACK helpers (export internals)
#     # ===============================================================

#     def _pack_dataset(self, zf: zipfile.ZipFile, dataset_id: str) -> Optional[dict]:
#         """Copy dataset parquet + meta.json into the zip archive."""
#         try:
#             ds_dir = self.data_root / 'datasets' / dataset_id
#             data_path = ds_dir / 'data.parquet'
#             meta_path = ds_dir / 'meta.json'

#             if not data_path.exists():
#                 print(f"Warning: dataset {dataset_id} not found at {data_path}")
#                 return None

#             zf.write(data_path, f'datasets/{dataset_id}/data.parquet')
#             if meta_path.exists():
#                 zf.write(meta_path, f'datasets/{dataset_id}/meta.json')

#             meta = {}
#             if meta_path.exists():
#                 meta = json.loads(meta_path.read_text(encoding='utf-8'))

#             return {
#                 'original_id': dataset_id,
#                 'source_filename': meta.get('source_filename', ''),
#                 'grid_hash': meta.get('grid_hash', ''),
#             }
#         except Exception as e:
#             print(f"Warning: could not pack dataset {dataset_id}: {e}")
#             return None

#     def _pack_analysis(self, zf: zipfile.ZipFile, analysis_id: str) -> Optional[dict]:
#         """Pack analysis DB record + window parquet files into the zip archive."""
#         try:
#             analysis = self.ctx.analysis_service.get_analysis(analysis_id)
#             if not analysis:
#                 return None

#             record = {
#                 'original_id': analysis_id,
#                 'type': analysis.get('type', 'corrosion_lml'),
#                 'inputs': analysis.get('inputs', {}),
#                 'results': analysis.get('results', {}),
#                 'summary': analysis.get('summary', {}),
#                 'grid_hash': analysis.get('grid_hash', ''),
#                 'window_metadata': _ensure_dict(analysis.get('window_metadata')),
#                 'dataset_ref': analysis.get('dataset_id'),
#                 'batch_item_ref': analysis.get('batch_item_id'),
#                 'status': analysis.get('status', 'complete'),
#                 'duration_seconds': analysis.get('duration_seconds'),
#             }

#             zf.writestr(
#                 f'analyses/{analysis_id}/record.json',
#                 json.dumps(record, indent=2, default=str)
#             )

#             # Window parquets live at {data_root}/analysis_windows/{analysis_id}/
#             windows_dir = self.data_root / 'analysis_windows' / analysis_id
#             has_windows = False
#             if windows_dir.exists():
#                 for pq_file in windows_dir.glob('*.parquet'):
#                     zf.write(
#                         pq_file,
#                         f'analyses/{analysis_id}/windows/{pq_file.name}'
#                     )
#                     has_windows = True

#             return {
#                 'original_id': analysis_id,
#                 'type': record['type'],
#                 'dataset_ref': record['dataset_ref'],
#                 'has_windows': has_windows,
#             }
#         except Exception as e:
#             print(f"Warning: could not pack analysis {analysis_id}: {e}")
#             return None

#     # ===============================================================
#     #  UNPACK helpers (import internals)
#     # ===============================================================

#     def _unpack_datasets(self, zf: zipfile.ZipFile, datasets_info: list) -> dict:
#         """Import all datasets from the zip. Returns {old_id: new_id}."""
#         id_map = {}

#         for ds_info in datasets_info:
#             old_id = ds_info['original_id']
#             source_filename = ds_info.get('source_filename', 'imported_file')

#             try:
#                 parquet_bytes = zf.read(f'datasets/{old_id}/data.parquet')
#                 df = pd.read_parquet(BytesIO(parquet_bytes), engine='pyarrow')

#                 meta = {}
#                 try:
#                     meta_bytes = zf.read(f'datasets/{old_id}/meta.json')
#                     meta = json.loads(meta_bytes)
#                 except (KeyError, json.JSONDecodeError):
#                     pass

#                 ds = self.ctx.datasets.open_dataframe(
#                     df,
#                     label_col=meta.get('label_col'),
#                     source_filename=source_filename
#                 )

#                 id_map[old_id] = ds.id
#                 print(f"Imported dataset: {old_id} -> {ds.id}")

#             except Exception as e:
#                 print(f"Warning: could not import dataset {old_id}: {e}")

#         return id_map

#     def _unpack_analyses(self, zf: zipfile.ZipFile, analyses_info: list,
#                          dataset_map: dict) -> dict:
#         """Import analyses from the zip. Returns {old_id: new_id}."""
#         id_map = {}

#         for a_info in analyses_info:
#             old_id = a_info['original_id']

#             try:
#                 record = json.loads(zf.read(f'analyses/{old_id}/record.json'))
#                 new_id = str(uuid.uuid4())
#                 new_dataset_id = dataset_map.get(record.get('dataset_ref'))

#                 # Rebuild window_metadata with new analysis_id and paths
#                 window_metadata = record.get('window_metadata') or {}
#                 if isinstance(window_metadata, dict) and window_metadata.get('files'):
#                     window_metadata['analysis_id'] = new_id
#                     for wtype, finfo in window_metadata['files'].items():
#                         finfo['path'] = f"{new_id}/{wtype}.parquet"

#                 with self.ctx.db.get_connection() as conn:
#                     conn.execute("""
#                         INSERT INTO analyses 
#                         (id, type, session_id, dataset_id, batch_item_id,
#                          inputs, results, grid_hash, window_metadata, summary,
#                          status, started_at, completed_at, duration_seconds,
#                          created_at)
#                         VALUES (?, ?, NULL, ?, NULL,
#                                 ?, ?, ?, ?, ?,
#                                 ?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP, ?,
#                                 CURRENT_TIMESTAMP)
#                     """, (
#                         new_id,
#                         record.get('type', 'corrosion_lml'),
#                         new_dataset_id,
#                         json.dumps(record.get('inputs', {})),
#                         json.dumps(record.get('results', {})),
#                         record.get('grid_hash', ''),
#                         json.dumps(window_metadata) if window_metadata else None,
#                         json.dumps(record.get('summary', {})),
#                         record.get('status', 'complete'),
#                         record.get('duration_seconds'),
#                     ))
#                     conn.commit()

#                 # Copy window parquet files to analysis_windows/{new_id}/
#                 if a_info.get('has_windows'):
#                     dest_dir = self.data_root / 'analysis_windows' / new_id
#                     dest_dir.mkdir(parents=True, exist_ok=True)

#                     for wtype in ['collapse', 'burst', 'cf_bottom', 'cf_top']:
#                         arc_path = f'analyses/{old_id}/windows/{wtype}.parquet'
#                         try:
#                             pq_bytes = zf.read(arc_path)
#                             (dest_dir / f'{wtype}.parquet').write_bytes(pq_bytes)
#                         except KeyError:
#                             pass

#                 id_map[old_id] = new_id
#                 print(f"Imported analysis: {old_id} -> {new_id}")

#             except Exception as e:
#                 print(f"Warning: could not import analysis {old_id}: {e}")

#         return id_map

#     # ===============================================================
#     #  SESSION IMPORT
#     # ===============================================================

#     def _import_session(self, manifest: dict, dataset_map: dict,
#                         analysis_map: dict) -> dict:
#         """Reconstruct a single session from the manifest."""
#         session_info = manifest.get('session', {})
#         original_name = session_info.get('name', 'Imported Session')
#         name = f"{original_name} (imported)"

#         new_dataset_id = dataset_map.get(session_info.get('dataset_ref'))
#         new_analysis_id = analysis_map.get(session_info.get('analysis_ref'))

#         session_id = self.ctx.session_service.create_session(
#             session_type=session_info.get('type', 'single'),
#             name=name,
#             dataset_id=new_dataset_id,
#             description=session_info.get('description', ''),
#             default_inputs=session_info.get('current_inputs'),
#         )

#         updates = {}

#         current_results = session_info.get('current_results')
#         if isinstance(current_results, dict):
#             if new_analysis_id:
#                 current_results['analysis_id'] = new_analysis_id
#             updates['current_results'] = current_results

#         if new_dataset_id:
#             try:
#                 new_ds = self.ctx.datasets.get(new_dataset_id)
#                 updates['grid_hash'] = new_ds.grid_hash
#             except Exception:
#                 if session_info.get('grid_hash'):
#                     updates['grid_hash'] = session_info['grid_hash']
#         elif session_info.get('grid_hash'):
#             updates['grid_hash'] = session_info['grid_hash']

#         if updates:
#             self.ctx.session_service.update_session(session_id, updates)

#         if new_analysis_id:
#             with self.ctx.db.get_connection() as conn:
#                 conn.execute(
#                     "UPDATE analyses SET session_id = ? WHERE id = ?",
#                     (session_id, new_analysis_id)
#                 )
#                 conn.commit()

#         print(f"Imported session '{name}': "
#               f"{len(dataset_map)} datasets, {len(analysis_map)} analyses")

#         return {
#             'type': 'session',
#             'session_id': session_id,
#             'name': name,
#             'datasets_imported': len(dataset_map),
#             'analyses_imported': len(analysis_map),
#         }

#     # ===============================================================
#     #  BATCH IMPORT
#     # ===============================================================

#     def _import_batch(self, manifest: dict, dataset_map: dict,
#                       analysis_map: dict) -> dict:
#         """Reconstruct a batch from the manifest."""
#         batch_info = manifest.get('batch', {})
#         presets = manifest.get('presets', {})
#         items = manifest.get('items', [])

#         original_name = batch_info.get('name', 'Imported Batch')
#         name = f"{original_name} (imported)"

#         batch_id = self.ctx.batch_service.create_batch_session(
#             name=name,
#             description=batch_info.get('description', '')
#         )

#         # Restore presets (for preset manager / templates)
#         for preset_name, preset_data in presets.items():
#             self.ctx.batch_service.save_preset(batch_id, preset_name, preset_data)

#         items_imported = 0

#         with self.ctx.db.get_connection() as conn:
#             for item_info in items:
#                 new_dataset_id = dataset_map.get(item_info.get('dataset_ref'))
#                 if not new_dataset_id:
#                     print(f"Skipping item '{item_info.get('filename')}': "
#                           f"dataset {item_info.get('dataset_ref')} not imported")
#                     continue

#                 new_analysis_id = analysis_map.get(item_info.get('analysis_ref'))
#                 new_item_id = str(uuid.uuid4())

#                 # Handle results_summary
#                 results_summary = item_info.get('results_summary')
#                 if isinstance(results_summary, dict):
#                     results_summary_json = json.dumps(results_summary)
#                 elif isinstance(results_summary, str):
#                     results_summary_json = results_summary
#                 else:
#                     results_summary_json = None

#                 # Handle item inputs (new in format v2)
#                 item_inputs = item_info.get('inputs')
#                 if item_inputs is None:
#                     # Fallback for v1 exports: use preset
#                     preset_name = item_info.get('preset_name', 'default')
#                     item_inputs = presets.get(preset_name, {})
                
#                 if isinstance(item_inputs, dict):
#                     item_inputs_json = json.dumps(item_inputs)
#                 elif isinstance(item_inputs, str):
#                     item_inputs_json = item_inputs
#                 else:
#                     item_inputs_json = json.dumps({})

#                 conn.execute("""
#                     INSERT INTO batch_items 
#                     (id, batch_session_id, dataset_id, filename, preset_name, inputs,
#                      status, last_analysis_id, results_summary,
#                      is_compressed, original_grid_size, compressed_grid_size,
#                      created_at)
#                     VALUES (?, ?, ?, ?, ?, ?,
#                             ?, ?, ?,
#                             ?, ?, ?,
#                             CURRENT_TIMESTAMP)
#                 """, (
#                     new_item_id,
#                     batch_id,
#                     new_dataset_id,
#                     item_info.get('filename', 'unknown'),
#                     item_info.get('preset_name', 'default'),
#                     item_inputs_json,  # Item's own inputs
#                     item_info.get('status', 'pending'),
#                     new_analysis_id,
#                     results_summary_json,
#                     item_info.get('is_compressed', 0),
#                     item_info.get('original_grid_size', ''),
#                     item_info.get('compressed_grid_size', ''),
#                 ))

#                 # Link analysis -> this batch item
#                 if new_analysis_id:
#                     conn.execute("""
#                         UPDATE analyses 
#                         SET batch_item_id = ?, dataset_id = ?
#                         WHERE id = ?
#                     """, (new_item_id, new_dataset_id, new_analysis_id))

#                 items_imported += 1

#             conn.commit()

#         print(f"Imported batch '{name}': {items_imported} items, "
#               f"{len(dataset_map)} datasets, {len(analysis_map)} analyses")

#         return {
#             'type': 'batch',
#             'batch_id': batch_id,
#             'name': name,
#             'datasets_imported': len(dataset_map),
#             'analyses_imported': len(analysis_map),
#             'items_imported': items_imported,
#         }


# # ===============================================================
# #  Module-level helpers
# # ===============================================================

# def _ensure_dict(value):
#     """JSON string -> dict, already-dict -> passthrough, None -> None."""
#     if value is None:
#         return None
#     if isinstance(value, str):
#         try:
#             return json.loads(value)
#         except (json.JSONDecodeError, TypeError):
#             return value
#     return value


# def _sanitize(name: str) -> str:
#     """Make string safe for use as a filename."""
#     safe = "".join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in name)
#     return safe.strip()[:50] or 'export'





# app/services/sharing_service.py
"""
Export/Import service for sharing sessions and batches between users.

Produces self-contained .zip packages containing:
  manifest.json                           - metadata + references
  datasets/{id}/data.parquet + meta.json  - grid DataFrames (from DatasetStore)
  analyses/{id}/record.json               - analysis DB record
  analyses/{id}/windows/*.parquet         - window data (from WindowStorage)

Usage:
    sharing = SharingService(ctx)
    
    # Export
    path = sharing.export_session(session_id)
    path = sharing.export_batch(batch_id)
    
    # Import (auto-detects type)
    result = sharing.import_package(path)
"""

import json
import zipfile
import tempfile
import uuid
from pathlib import Path
from datetime import datetime
from io import BytesIO
from typing import TYPE_CHECKING, Optional

import pandas as pd

if TYPE_CHECKING:
    from app.app_context import AppContext

FORMAT_VERSION = 2  # Bumped for inputs column support
EXPORT_EXTENSION = '.corr'


class SharingService:
    """Export and import sessions/batches as portable .zip packages."""

    def __init__(self, ctx: 'AppContext'):
        self.ctx = ctx
        self.data_root = ctx.data_root

    # ===============================================================
    #  EXPORT SESSION
    # ===============================================================

    def export_session(self, session_id: str, output_dir: Path = None) -> Path:
        """Export a single session with its dataset, analysis, and window data."""
        session = self.ctx.session_service.get_session(session_id)
        if not session:
            raise ValueError(f"Session {session_id} not found")

        # get_session already JSON-parses current_inputs and current_results
        # Find analysis_id from current_results (analysis_service embeds it there)
        analysis_id = None
        current_results = session.get('current_results')
        if isinstance(current_results, dict):
            analysis_id = current_results.get('analysis_id')

        if not analysis_id:
            latest = self.ctx.analysis_service.get_latest_for_session(session_id)
            if latest:
                analysis_id = latest.get('id')

        if not analysis_id:
            with self.ctx.db.get_connection() as conn:
                row = conn.execute(
                    "SELECT source_batch_item_id FROM sessions WHERE id = ?",
                    (session_id,)
                ).fetchone()
                if row and row['source_batch_item_id']:
                    item_row = conn.execute(
                        "SELECT last_analysis_id FROM batch_items WHERE id = ?",
                        (row['source_batch_item_id'],)
                    ).fetchone()
                    if item_row and item_row['last_analysis_id']:
                        analysis_id = item_row['last_analysis_id']
                                
        manifest = {
            'format_version': FORMAT_VERSION,
            'type': 'session',
            'exported_at': datetime.utcnow().isoformat(),
            'session': {
                'name': session.get('name', 'Untitled'),
                'type': session.get('type', 'single'),
                'description': session.get('description', ''),
                'current_inputs': session.get('current_inputs'),
                'current_results': current_results,
                'grid_hash': session.get('grid_hash'),
                'dataset_ref': session.get('dataset_id'),
                'analysis_ref': analysis_id,
            },
            'datasets': [],
            'analyses': [],
        }

        # Resolve output path
        output_dir = Path(output_dir or tempfile.gettempdir())
        output_dir.mkdir(parents=True, exist_ok=True)
        safe_name = _sanitize(session.get('name', 'session'))
        ts = datetime.now().strftime('%Y%m%d_%H%M%S')
        zip_path = output_dir / f"{safe_name}_{ts}{EXPORT_EXTENSION}"

        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            # Pack dataset
            ds_id = session.get('dataset_id')
            if ds_id:
                ds_info = self._pack_dataset(zf, ds_id)
                if ds_info:
                    manifest['datasets'].append(ds_info)

            # Pack analysis + window parquets
            if analysis_id:
                a_info = self._pack_analysis(zf, analysis_id)
                if a_info:
                    manifest['analyses'].append(a_info)

            zf.writestr('manifest.json', json.dumps(manifest, indent=2, default=str))

        print(f"Exported session '{session.get('name')}' -> {zip_path} "
              f"({zip_path.stat().st_size / 1024:.0f} KB)")
        return zip_path

    # ===============================================================
    #  EXPORT BATCH
    # ===============================================================

    def export_batch(self, batch_id: str, output_dir: Path = None) -> Path:
        """Export a batch with all items, datasets, analyses, and windows."""
        batch = self.ctx.batch_service.get_batch_session(batch_id)
        if not batch:
            raise ValueError(f"Batch {batch_id} not found")

        items = batch.get('items', [])

        manifest = {
            'format_version': FORMAT_VERSION,
            'type': 'batch',
            'exported_at': datetime.utcnow().isoformat(),
            'batch': {
                'name': batch.get('name', 'Untitled Batch'),
                'description': batch.get('description', ''),
            },
            # Note: presets removed - now global, item inputs are self-contained
            'items': [],
            'datasets': [],
            'analyses': [],
        }

        output_dir = Path(output_dir or tempfile.gettempdir())
        output_dir.mkdir(parents=True, exist_ok=True)
        safe_name = _sanitize(batch.get('name', 'batch'))
        ts = datetime.now().strftime('%Y%m%d_%H%M%S')
        zip_path = output_dir / f"{safe_name}_{ts}{EXPORT_EXTENSION}"

        added_datasets = set()
        added_analyses = set()

        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            for item in items:
                if isinstance(item, str):
                    continue

                # Parse results_summary if it's a JSON string
                results_summary = item.get('results_summary')
                if isinstance(results_summary, str):
                    try:
                        results_summary = json.loads(results_summary)
                    except (json.JSONDecodeError, TypeError):
                        pass

                # Parse item inputs (each item owns its inputs)
                item_inputs = item.get('inputs')
                if isinstance(item_inputs, str):
                    try:
                        item_inputs = json.loads(item_inputs)
                    except (json.JSONDecodeError, TypeError):
                        item_inputs = None

                item_export = {
                    'filename': item.get('filename', ''),
                    'preset_name': item.get('preset_name', 'default'),  # Display label
                    'inputs': item_inputs,  # Item's own complete inputs
                    'status': item.get('status', 'pending'),
                    'results_summary': results_summary,
                    'is_compressed': item.get('is_compressed', 0),
                    'original_grid_size': item.get('original_grid_size', ''),
                    'compressed_grid_size': item.get('compressed_grid_size', ''),
                    'dataset_ref': item.get('dataset_id'),
                    'analysis_ref': item.get('last_analysis_id'),
                }
                manifest['items'].append(item_export)

                # Pack dataset (deduplicate)
                ds_id = item.get('dataset_id')
                if ds_id and ds_id not in added_datasets:
                    ds_info = self._pack_dataset(zf, ds_id)
                    if ds_info:
                        manifest['datasets'].append(ds_info)
                        added_datasets.add(ds_id)

                # Pack analysis + windows (deduplicate)
                a_id = item.get('last_analysis_id')
                if a_id and a_id not in added_analyses:
                    a_info = self._pack_analysis(zf, a_id)
                    if a_info:
                        manifest['analyses'].append(a_info)
                        added_analyses.add(a_id)

            zf.writestr('manifest.json', json.dumps(manifest, indent=2, default=str))

        print(f"Exported batch '{batch.get('name')}' ({len(items)} items) -> {zip_path} "
              f"({zip_path.stat().st_size / (1024*1024):.1f} MB)")
        return zip_path

    # ===============================================================
    #  IMPORT (auto-detects session vs batch)
    # ===============================================================

    def import_package(self, zip_path: Path) -> dict:
        """
        Import a .corr/.zip package. Returns dict with:
          type, session_id or batch_id, name, datasets_imported,
          analyses_imported, items_imported (batch only)
        """
        zip_path = Path(zip_path)
        if not zip_path.exists():
            raise FileNotFoundError(f"Package not found: {zip_path}")

        with zipfile.ZipFile(zip_path, 'r') as zf:
            try:
                manifest = json.loads(zf.read('manifest.json'))
            except (KeyError, json.JSONDecodeError) as e:
                raise ValueError(
                    f"Invalid package: missing or corrupt manifest.json ({e})"
                )

            version = manifest.get('format_version', 0)
            if version > FORMAT_VERSION:
                raise ValueError(
                    f"Package version {version} is newer than supported "
                    f"({FORMAT_VERSION}). Please update your application."
                )

            # Step 1: Import datasets -> {old_id: new_id}
            dataset_map = self._unpack_datasets(
                zf, manifest.get('datasets', [])
            )

            # Step 2: Import analyses -> {old_id: new_id}
            analysis_map = self._unpack_analyses(
                zf, manifest.get('analyses', []), dataset_map
            )

            # Step 3: Import session or batch
            pkg_type = manifest.get('type')
            if pkg_type == 'session':
                return self._import_session(manifest, dataset_map, analysis_map)
            elif pkg_type == 'batch':
                return self._import_batch(manifest, dataset_map, analysis_map)
            else:
                raise ValueError(f"Unknown package type: {pkg_type}")

    # ===============================================================
    #  PACK helpers (export internals)
    # ===============================================================

    def _pack_dataset(self, zf: zipfile.ZipFile, dataset_id: str) -> Optional[dict]:
        """Copy dataset parquet + meta.json into the zip archive."""
        try:
            ds_dir = self.data_root / 'datasets' / dataset_id
            data_path = ds_dir / 'data.parquet'
            meta_path = ds_dir / 'meta.json'

            if not data_path.exists():
                print(f"Warning: dataset {dataset_id} not found at {data_path}")
                return None

            zf.write(data_path, f'datasets/{dataset_id}/data.parquet')
            if meta_path.exists():
                zf.write(meta_path, f'datasets/{dataset_id}/meta.json')

            meta = {}
            if meta_path.exists():
                meta = json.loads(meta_path.read_text(encoding='utf-8'))

            return {
                'original_id': dataset_id,
                'source_filename': meta.get('source_filename', ''),
                'grid_hash': meta.get('grid_hash', ''),
            }
        except Exception as e:
            print(f"Warning: could not pack dataset {dataset_id}: {e}")
            return None

    def _pack_analysis(self, zf: zipfile.ZipFile, analysis_id: str) -> Optional[dict]:
        """Pack analysis DB record + window parquet files into the zip archive."""
        try:
            analysis = self.ctx.analysis_service.get_analysis(analysis_id)
            if not analysis:
                return None

            record = {
                'original_id': analysis_id,
                'type': analysis.get('type', 'corrosion_lml'),
                'inputs': analysis.get('inputs', {}),
                'results': analysis.get('results', {}),
                'summary': analysis.get('summary', {}),
                'grid_hash': analysis.get('grid_hash', ''),
                'window_metadata': _ensure_dict(analysis.get('window_metadata')),
                'dataset_ref': analysis.get('dataset_id'),
                'batch_item_ref': analysis.get('batch_item_id'),
                'status': analysis.get('status', 'complete'),
                'duration_seconds': analysis.get('duration_seconds'),
            }

            zf.writestr(
                f'analyses/{analysis_id}/record.json',
                json.dumps(record, indent=2, default=str)
            )

            # Window parquets live at {data_root}/analysis_windows/{analysis_id}/
            windows_dir = self.data_root / 'analysis_windows' / analysis_id
            has_windows = False
            if windows_dir.exists():
                for pq_file in windows_dir.glob('*.parquet'):
                    zf.write(
                        pq_file,
                        f'analyses/{analysis_id}/windows/{pq_file.name}'
                    )
                    has_windows = True

            return {
                'original_id': analysis_id,
                'type': record['type'],
                'dataset_ref': record['dataset_ref'],
                'has_windows': has_windows,
            }
        except Exception as e:
            print(f"Warning: could not pack analysis {analysis_id}: {e}")
            return None

    # ===============================================================
    #  UNPACK helpers (import internals)
    # ===============================================================

    def _unpack_datasets(self, zf: zipfile.ZipFile, datasets_info: list) -> dict:
        """Import all datasets from the zip. Returns {old_id: new_id}."""
        id_map = {}

        for ds_info in datasets_info:
            old_id = ds_info['original_id']
            source_filename = ds_info.get('source_filename', 'imported_file')

            try:
                parquet_bytes = zf.read(f'datasets/{old_id}/data.parquet')
                df = pd.read_parquet(BytesIO(parquet_bytes), engine='pyarrow')

                meta = {}
                try:
                    meta_bytes = zf.read(f'datasets/{old_id}/meta.json')
                    meta = json.loads(meta_bytes)
                except (KeyError, json.JSONDecodeError):
                    pass

                ds = self.ctx.datasets.open_dataframe(
                    df,
                    label_col=meta.get('label_col'),
                    source_filename=source_filename
                )

                id_map[old_id] = ds.id
                print(f"Imported dataset: {old_id} -> {ds.id}")

            except Exception as e:
                print(f"Warning: could not import dataset {old_id}: {e}")

        return id_map

    def _unpack_analyses(self, zf: zipfile.ZipFile, analyses_info: list,
                         dataset_map: dict) -> dict:
        """Import analyses from the zip. Returns {old_id: new_id}."""
        id_map = {}

        for a_info in analyses_info:
            old_id = a_info['original_id']

            try:
                record = json.loads(zf.read(f'analyses/{old_id}/record.json'))
                new_id = str(uuid.uuid4())
                new_dataset_id = dataset_map.get(record.get('dataset_ref'))

                # Rebuild window_metadata with new analysis_id and paths
                window_metadata = record.get('window_metadata') or {}
                if isinstance(window_metadata, dict) and window_metadata.get('files'):
                    window_metadata['analysis_id'] = new_id
                    for wtype, finfo in window_metadata['files'].items():
                        finfo['path'] = f"{new_id}/{wtype}.parquet"

                with self.ctx.db.get_connection() as conn:
                    conn.execute("""
                        INSERT INTO analyses 
                        (id, type, session_id, dataset_id, batch_item_id,
                         inputs, results, grid_hash, window_metadata, summary,
                         status, started_at, completed_at, duration_seconds,
                         created_at)
                        VALUES (?, ?, NULL, ?, NULL,
                                ?, ?, ?, ?, ?,
                                ?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP, ?,
                                CURRENT_TIMESTAMP)
                    """, (
                        new_id,
                        record.get('type', 'corrosion_lml'),
                        new_dataset_id,
                        json.dumps(record.get('inputs', {})),
                        json.dumps(record.get('results', {})),
                        record.get('grid_hash', ''),
                        json.dumps(window_metadata) if window_metadata else None,
                        json.dumps(record.get('summary', {})),
                        record.get('status', 'complete'),
                        record.get('duration_seconds'),
                    ))
                    conn.commit()

                # Copy window parquet files to analysis_windows/{new_id}/
                if a_info.get('has_windows'):
                    dest_dir = self.data_root / 'analysis_windows' / new_id
                    dest_dir.mkdir(parents=True, exist_ok=True)

                    for wtype in ['collapse', 'burst', 'cf_bottom', 'cf_top']:
                        arc_path = f'analyses/{old_id}/windows/{wtype}.parquet'
                        try:
                            pq_bytes = zf.read(arc_path)
                            (dest_dir / f'{wtype}.parquet').write_bytes(pq_bytes)
                        except KeyError:
                            pass

                id_map[old_id] = new_id
                print(f"Imported analysis: {old_id} -> {new_id}")

            except Exception as e:
                print(f"Warning: could not import analysis {old_id}: {e}")

        return id_map

    # ===============================================================
    #  SESSION IMPORT
    # ===============================================================

    def _import_session(self, manifest: dict, dataset_map: dict,
                        analysis_map: dict) -> dict:
        """Reconstruct a single session from the manifest."""
        session_info = manifest.get('session', {})
        original_name = session_info.get('name', 'Imported Session')
        name = f"{original_name} (imported)"

        new_dataset_id = dataset_map.get(session_info.get('dataset_ref'))
        new_analysis_id = analysis_map.get(session_info.get('analysis_ref'))

        session_id = self.ctx.session_service.create_session(
            session_type=session_info.get('type', 'single'),
            name=name,
            dataset_id=new_dataset_id,
            description=session_info.get('description', ''),
            default_inputs=session_info.get('current_inputs'),
        )

        updates = {}

        current_results = session_info.get('current_results')
        if isinstance(current_results, dict):
            if new_analysis_id:
                current_results['analysis_id'] = new_analysis_id
            updates['current_results'] = current_results

        if new_dataset_id:
            try:
                new_ds = self.ctx.datasets.get(new_dataset_id)
                updates['grid_hash'] = new_ds.grid_hash
            except Exception:
                if session_info.get('grid_hash'):
                    updates['grid_hash'] = session_info['grid_hash']
        elif session_info.get('grid_hash'):
            updates['grid_hash'] = session_info['grid_hash']

        if updates:
            self.ctx.session_service.update_session(session_id, updates)

        if new_analysis_id:
            with self.ctx.db.get_connection() as conn:
                conn.execute(
                    "UPDATE analyses SET session_id = ? WHERE id = ?",
                    (session_id, new_analysis_id)
                )
                conn.commit()

            # Mark as calculated so it doesn't show as "pending"
            self.ctx.session_service.update_inputs(session_id, 
                session_info.get('current_inputs') or {})
            self.ctx.session_service.mark_calculated(session_id)

        print(f"Imported session '{name}': "
              f"{len(dataset_map)} datasets, {len(analysis_map)} analyses")

        return {
            'type': 'session',
            'session_id': session_id,
            'name': name,
            'datasets_imported': len(dataset_map),
            'analyses_imported': len(analysis_map),
        }

    # ===============================================================
    #  BATCH IMPORT
    # ===============================================================

    def _import_batch(self, manifest: dict, dataset_map: dict,
                      analysis_map: dict) -> dict:
        """Reconstruct a batch from the manifest."""
        batch_info = manifest.get('batch', {})
        items = manifest.get('items', [])
        
        # Legacy support: get old presets if present (v1 format)
        legacy_presets = manifest.get('presets', {})

        original_name = batch_info.get('name', 'Imported Batch')
        name = f"{original_name} (imported)"

        batch_id = self.ctx.batch_service.create_batch_session(
            name=name,
            description=batch_info.get('description', '')
        )

        items_imported = 0

        with self.ctx.db.get_connection() as conn:
            for item_info in items:
                new_dataset_id = dataset_map.get(item_info.get('dataset_ref'))
                if not new_dataset_id:
                    print(f"Skipping item '{item_info.get('filename')}': "
                          f"dataset {item_info.get('dataset_ref')} not imported")
                    continue

                new_analysis_id = analysis_map.get(item_info.get('analysis_ref'))
                new_item_id = str(uuid.uuid4())

                # Handle results_summary
                results_summary = item_info.get('results_summary')
                if isinstance(results_summary, dict):
                    results_summary_json = json.dumps(results_summary)
                elif isinstance(results_summary, str):
                    results_summary_json = results_summary
                else:
                    results_summary_json = None

                # Handle item inputs
                item_inputs = item_info.get('inputs')
                # if item_inputs is None:
                #     # Fallback for v1 exports: try legacy presets, else empty
                #     preset_name = item_info.get('preset_name', 'default')
                #     item_inputs = legacy_presets.get(preset_name, {})

                if item_inputs is None:
                    preset_name = item_info.get('preset_name', 'default')
                    item_inputs = legacy_presets.get(preset_name)
                    if item_inputs is None:
                        print(
                            f"Warning: item '{item_info.get('filename')}' has no inputs and "
                            f"no matching preset '{preset_name}' in legacy presets. "
                            f"Item will be imported with empty inputs and will need manual configuration."
                        )
                        item_inputs = {}
                
                if isinstance(item_inputs, dict):
                    item_inputs_json = json.dumps(item_inputs)
                elif isinstance(item_inputs, str):
                    item_inputs_json = item_inputs
                else:
                    item_inputs_json = json.dumps({})

                conn.execute("""
                    INSERT INTO batch_items 
                    (id, batch_session_id, dataset_id, filename, preset_name, inputs,
                     status, last_analysis_id, results_summary,
                     is_compressed, original_grid_size, compressed_grid_size,
                     created_at)
                    VALUES (?, ?, ?, ?, ?, ?,
                            ?, ?, ?,
                            ?, ?, ?,
                            CURRENT_TIMESTAMP)
                """, (
                    new_item_id,
                    batch_id,
                    new_dataset_id,
                    item_info.get('filename', 'unknown'),
                    item_info.get('preset_name', 'default'),  # Display label
                    item_inputs_json,  # Item's own inputs
                    item_info.get('status', 'pending'),
                    new_analysis_id,
                    results_summary_json,
                    item_info.get('is_compressed', 0),
                    item_info.get('original_grid_size', ''),
                    item_info.get('compressed_grid_size', ''),
                ))

                # Link analysis -> this batch item
                if new_analysis_id:
                    conn.execute("""
                        UPDATE analyses 
                        SET batch_item_id = ?, dataset_id = ?
                        WHERE id = ?
                    """, (new_item_id, new_dataset_id, new_analysis_id))

                items_imported += 1

            conn.commit()

        print(f"Imported batch '{name}': {items_imported} items, "
              f"{len(dataset_map)} datasets, {len(analysis_map)} analyses")

        return {
            'type': 'batch',
            'batch_id': batch_id,
            'name': name,
            'datasets_imported': len(dataset_map),
            'analyses_imported': len(analysis_map),
            'items_imported': items_imported,
        }


# ===============================================================
#  Module-level helpers
# ===============================================================

def _ensure_dict(value):
    """JSON string -> dict, already-dict -> passthrough, None -> None."""
    if value is None:
        return None
    if isinstance(value, str):
        try:
            return json.loads(value)
        except (json.JSONDecodeError, TypeError):
            return value
    return value


def _sanitize(name: str) -> str:
    """Make string safe for use as a filename."""
    safe = "".join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in name)
    return safe.strip()[:50] or 'export'






# # app/services/sharing_service.py
# """
# Export/Import service for sharing sessions and batches between users.

# Produces self-contained .zip packages containing:
#   manifest.json                           - metadata + references
#   datasets/{id}/data.parquet + meta.json  - grid DataFrames (from DatasetStore)
#   analyses/{id}/record.json               - analysis DB record
#   analyses/{id}/windows/*.parquet         - window data (from WindowStorage)

# Usage:
#     sharing = SharingService(ctx)
    
#     # Export
#     path = sharing.export_session(session_id)
#     path = sharing.export_batch(batch_id)
    
#     # Import (auto-detects type)
#     result = sharing.import_package(path)
# """

# import json
# import zipfile
# import tempfile
# import uuid
# from pathlib import Path
# from datetime import datetime
# from io import BytesIO
# from typing import TYPE_CHECKING, Optional

# import pandas as pd

# if TYPE_CHECKING:
#     from app.app_context import AppContext

# FORMAT_VERSION = 1
# EXPORT_EXTENSION = '.corr'


# class SharingService:
#     """Export and import sessions/batches as portable .zip packages."""

#     def __init__(self, ctx: 'AppContext'):
#         self.ctx = ctx
#         self.data_root = ctx.data_root

#     # ===============================================================
#     #  EXPORT SESSION
#     # ===============================================================

#     def export_session(self, session_id: str, output_dir: Path = None) -> Path:
#         """Export a single session with its dataset, analysis, and window data."""
#         session = self.ctx.session_service.get_session(session_id)
#         if not session:
#             raise ValueError(f"Session {session_id} not found")

#         # get_session already JSON-parses current_inputs and current_results
#         # Find analysis_id from current_results (analysis_service embeds it there)
#         analysis_id = None
#         current_results = session.get('current_results')
#         if isinstance(current_results, dict):
#             analysis_id = current_results.get('analysis_id')

#         manifest = {
#             'format_version': FORMAT_VERSION,
#             'type': 'session',
#             'exported_at': datetime.utcnow().isoformat(),
#             'session': {
#                 'name': session.get('name', 'Untitled'),
#                 'type': session.get('type', 'single'),
#                 'description': session.get('description', ''),
#                 'current_inputs': session.get('current_inputs'),   # already dict
#                 'current_results': current_results,                # already dict
#                 'grid_hash': session.get('grid_hash'),
#                 'dataset_ref': session.get('dataset_id'),
#                 'analysis_ref': analysis_id,
#             },
#             'datasets': [],
#             'analyses': [],
#         }

#         # Resolve output path
#         output_dir = Path(output_dir or tempfile.gettempdir())
#         output_dir.mkdir(parents=True, exist_ok=True)
#         safe_name = _sanitize(session.get('name', 'session'))
#         ts = datetime.now().strftime('%Y%m%d_%H%M%S')
#         zip_path = output_dir / f"{safe_name}_{ts}{EXPORT_EXTENSION}"

#         with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
#             # Pack dataset
#             ds_id = session.get('dataset_id')
#             if ds_id:
#                 ds_info = self._pack_dataset(zf, ds_id)
#                 if ds_info:
#                     manifest['datasets'].append(ds_info)

#             # Pack analysis + window parquets
#             if analysis_id:
#                 a_info = self._pack_analysis(zf, analysis_id)
#                 if a_info:
#                     manifest['analyses'].append(a_info)

#             zf.writestr('manifest.json', json.dumps(manifest, indent=2, default=str))

#         print(f"Exported session '{session.get('name')}' -> {zip_path} "
#               f"({zip_path.stat().st_size / 1024:.0f} KB)")
#         return zip_path

#     # ===============================================================
#     #  EXPORT BATCH
#     # ===============================================================

#     def export_batch(self, batch_id: str, output_dir: Path = None) -> Path:
#         """Export a batch with all items, datasets, presets, analyses, and windows."""
#         # get_batch_session returns items list + presets dict (already parsed)
#         batch = self.ctx.batch_service.get_batch_session(batch_id)
#         if not batch:
#             raise ValueError(f"Batch {batch_id} not found")

#         items = batch.get('items', [])
#         presets = batch.get('presets', {})  # {name: inputs_dict}

#         manifest = {
#             'format_version': FORMAT_VERSION,
#             'type': 'batch',
#             'exported_at': datetime.utcnow().isoformat(),
#             'batch': {
#                 'name': batch.get('name', 'Untitled Batch'),
#                 'description': batch.get('description', ''),
#             },
#             'presets': presets,
#             'items': [],
#             'datasets': [],
#             'analyses': [],
#         }

#         output_dir = Path(output_dir or tempfile.gettempdir())
#         output_dir.mkdir(parents=True, exist_ok=True)
#         safe_name = _sanitize(batch.get('name', 'batch'))
#         ts = datetime.now().strftime('%Y%m%d_%H%M%S')
#         zip_path = output_dir / f"{safe_name}_{ts}{EXPORT_EXTENSION}"

#         added_datasets = set()
#         added_analyses = set()

#         with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
#             for item in items:
#                 if isinstance(item, str):
#                     continue

#                 # results_summary comes from DB as JSON string via sqlite3.Row
#                 results_summary = item.get('results_summary')
#                 if isinstance(results_summary, str):
#                     try:
#                         results_summary = json.loads(results_summary)
#                     except (json.JSONDecodeError, TypeError):
#                         pass

#                 item_export = {
#                     'filename': item.get('filename', ''),
#                     'preset_name': item.get('preset_name', 'default'),
#                     'status': item.get('status', 'pending'),
#                     'results_summary': results_summary,
#                     'is_compressed': item.get('is_compressed', 0),
#                     'original_grid_size': item.get('original_grid_size', ''),
#                     'compressed_grid_size': item.get('compressed_grid_size', ''),
#                     'dataset_ref': item.get('dataset_id'),
#                     'analysis_ref': item.get('last_analysis_id'),
#                 }
#                 manifest['items'].append(item_export)

#                 # Pack dataset (deduplicate)
#                 ds_id = item.get('dataset_id')
#                 if ds_id and ds_id not in added_datasets:
#                     ds_info = self._pack_dataset(zf, ds_id)
#                     if ds_info:
#                         manifest['datasets'].append(ds_info)
#                         added_datasets.add(ds_id)

#                 # Pack analysis + windows (deduplicate)
#                 a_id = item.get('last_analysis_id')
#                 if a_id and a_id not in added_analyses:
#                     a_info = self._pack_analysis(zf, a_id)
#                     if a_info:
#                         manifest['analyses'].append(a_info)
#                         added_analyses.add(a_id)

#             zf.writestr('manifest.json', json.dumps(manifest, indent=2, default=str))

#         print(f"Exported batch '{batch.get('name')}' ({len(items)} items) -> {zip_path} "
#               f"({zip_path.stat().st_size / (1024*1024):.1f} MB)")
#         return zip_path

#     # ===============================================================
#     #  IMPORT (auto-detects session vs batch)
#     # ===============================================================

#     def import_package(self, zip_path: Path) -> dict:
#         """
#         Import a .corr/.zip package. Returns dict with:
#           type, session_id or batch_id, name, datasets_imported,
#           analyses_imported, items_imported (batch only)
#         """
#         zip_path = Path(zip_path)
#         if not zip_path.exists():
#             raise FileNotFoundError(f"Package not found: {zip_path}")

#         with zipfile.ZipFile(zip_path, 'r') as zf:
#             try:
#                 manifest = json.loads(zf.read('manifest.json'))
#             except (KeyError, json.JSONDecodeError) as e:
#                 raise ValueError(
#                     f"Invalid package: missing or corrupt manifest.json ({e})"
#                 )

#             version = manifest.get('format_version', 0)
#             if version > FORMAT_VERSION:
#                 raise ValueError(
#                     f"Package version {version} is newer than supported "
#                     f"({FORMAT_VERSION}). Please update your application."
#                 )

#             # Step 1: Import datasets  ->  {old_id: new_id}
#             dataset_map = self._unpack_datasets(
#                 zf, manifest.get('datasets', [])
#             )

#             # Step 2: Import analyses  ->  {old_id: new_id}
#             analysis_map = self._unpack_analyses(
#                 zf, manifest.get('analyses', []), dataset_map
#             )

#             # Step 3: Import session or batch
#             pkg_type = manifest.get('type')
#             if pkg_type == 'session':
#                 return self._import_session(manifest, dataset_map, analysis_map)
#             elif pkg_type == 'batch':
#                 return self._import_batch(manifest, dataset_map, analysis_map)
#             else:
#                 raise ValueError(f"Unknown package type: {pkg_type}")

#     # ===============================================================
#     #  PACK helpers (export internals)
#     # ===============================================================

#     def _pack_dataset(self, zf: zipfile.ZipFile, dataset_id: str) -> Optional[dict]:
#         """Copy dataset parquet + meta.json into the zip archive."""
#         try:
#             ds_dir = self.data_root / 'datasets' / dataset_id
#             data_path = ds_dir / 'data.parquet'
#             meta_path = ds_dir / 'meta.json'

#             if not data_path.exists():
#                 print(f"Warning: dataset {dataset_id} not found at {data_path}")
#                 return None

#             zf.write(data_path, f'datasets/{dataset_id}/data.parquet')
#             if meta_path.exists():
#                 zf.write(meta_path, f'datasets/{dataset_id}/meta.json')

#             meta = {}
#             if meta_path.exists():
#                 meta = json.loads(meta_path.read_text(encoding='utf-8'))

#             return {
#                 'original_id': dataset_id,
#                 'source_filename': meta.get('source_filename', ''),
#                 'grid_hash': meta.get('grid_hash', ''),
#             }
#         except Exception as e:
#             print(f"Warning: could not pack dataset {dataset_id}: {e}")
#             return None

#     def _pack_analysis(self, zf: zipfile.ZipFile, analysis_id: str) -> Optional[dict]:
#         """Pack analysis DB record + window parquet files into the zip archive.
        
#         get_analysis() already parses inputs/results/summary from JSON->dict
#         but does NOT parse window_metadata - _ensure_dict handles that.
#         """
#         try:
#             analysis = self.ctx.analysis_service.get_analysis(analysis_id)
#             if not analysis:
#                 return None

#             record = {
#                 'original_id': analysis_id,
#                 'type': analysis.get('type', 'corrosion_lml'),
#                 'inputs': analysis.get('inputs', {}),       # dict via get_analysis
#                 'results': analysis.get('results', {}),     # dict via get_analysis
#                 'summary': analysis.get('summary', {}),     # dict via get_analysis
#                 'grid_hash': analysis.get('grid_hash', ''),
#                 'window_metadata': _ensure_dict(analysis.get('window_metadata')),
#                 'dataset_ref': analysis.get('dataset_id'),
#                 'batch_item_ref': analysis.get('batch_item_id'),
#                 'status': analysis.get('status', 'complete'),
#                 'duration_seconds': analysis.get('duration_seconds'),
#             }

#             zf.writestr(
#                 f'analyses/{analysis_id}/record.json',
#                 json.dumps(record, indent=2, default=str)
#             )

#             # Window parquets live at {data_root}/analysis_windows/{analysis_id}/
#             windows_dir = self.data_root / 'analysis_windows' / analysis_id
#             has_windows = False
#             if windows_dir.exists():
#                 for pq_file in windows_dir.glob('*.parquet'):
#                     zf.write(
#                         pq_file,
#                         f'analyses/{analysis_id}/windows/{pq_file.name}'
#                     )
#                     has_windows = True

#             return {
#                 'original_id': analysis_id,
#                 'type': record['type'],
#                 'dataset_ref': record['dataset_ref'],
#                 'has_windows': has_windows,
#             }
#         except Exception as e:
#             print(f"Warning: could not pack analysis {analysis_id}: {e}")
#             return None

#     # ===============================================================
#     #  UNPACK helpers (import internals)
#     # ===============================================================

#     def _unpack_datasets(self, zf: zipfile.ZipFile, datasets_info: list) -> dict:
#         """Import all datasets from the zip. Returns {old_id: new_id}."""
#         id_map = {}

#         for ds_info in datasets_info:
#             old_id = ds_info['original_id']
#             source_filename = ds_info.get('source_filename', 'imported_file')

#             try:
#                 parquet_bytes = zf.read(f'datasets/{old_id}/data.parquet')
#                 df = pd.read_parquet(BytesIO(parquet_bytes), engine='pyarrow')

#                 # Read meta.json for label_col so the imported dataset
#                 # preserves the same column structure
#                 meta = {}
#                 try:
#                     meta_bytes = zf.read(f'datasets/{old_id}/meta.json')
#                     meta = json.loads(meta_bytes)
#                 except (KeyError, json.JSONDecodeError):
#                     pass

#                 # DatasetStore.open_dataframe: creates new id, persists
#                 # to disk (parquet + meta.json) and registers in DB
#                 ds = self.ctx.datasets.open_dataframe(
#                     df,
#                     label_col=meta.get('label_col'),
#                     source_filename=source_filename
#                 )

#                 id_map[old_id] = ds.id
#                 print(f"Imported dataset: {old_id} -> {ds.id}")

#             except Exception as e:
#                 print(f"Warning: could not import dataset {old_id}: {e}")

#         return id_map

#     def _unpack_analyses(self, zf: zipfile.ZipFile, analyses_info: list,
#                          dataset_map: dict) -> dict:
#         """Import analyses from the zip. Returns {old_id: new_id}.
        
#         Uses direct SQL since there is no AnalysisService method that
#         creates an analysis from pre-computed results.
#         session_id and batch_item_id are set to NULL here; they get
#         linked in _import_session() / _import_batch().
#         """
#         id_map = {}

#         for a_info in analyses_info:
#             old_id = a_info['original_id']

#             try:
#                 record = json.loads(zf.read(f'analyses/{old_id}/record.json'))
#                 new_id = str(uuid.uuid4())
#                 new_dataset_id = dataset_map.get(record.get('dataset_ref'))

#                 # Rebuild window_metadata with new analysis_id and paths
#                 window_metadata = record.get('window_metadata') or {}
#                 if isinstance(window_metadata, dict) and window_metadata.get('files'):
#                     window_metadata['analysis_id'] = new_id
#                     for wtype, finfo in window_metadata['files'].items():
#                         finfo['path'] = f"{new_id}/{wtype}.parquet"

#                 with self.ctx.db.get_connection() as conn:
#                     conn.execute("""
#                         INSERT INTO analyses 
#                         (id, type, session_id, dataset_id, batch_item_id,
#                          inputs, results, grid_hash, window_metadata, summary,
#                          status, started_at, completed_at, duration_seconds,
#                          created_at)
#                         VALUES (?, ?, NULL, ?, NULL,
#                                 ?, ?, ?, ?, ?,
#                                 ?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP, ?,
#                                 CURRENT_TIMESTAMP)
#                     """, (
#                         new_id,                                       # id
#                         record.get('type', 'corrosion_lml'),          # type
#                         new_dataset_id,                               # dataset_id
#                         json.dumps(record.get('inputs', {})),         # inputs
#                         json.dumps(record.get('results', {})),        # results
#                         record.get('grid_hash', ''),                  # grid_hash
#                         json.dumps(window_metadata) if window_metadata else None,
#                         json.dumps(record.get('summary', {})),        # summary
#                         record.get('status', 'complete'),             # status
#                         record.get('duration_seconds'),               # duration
#                     ))
#                     conn.commit()

#                 # Copy window parquet files to analysis_windows/{new_id}/
#                 if a_info.get('has_windows'):
#                     dest_dir = self.data_root / 'analysis_windows' / new_id
#                     dest_dir.mkdir(parents=True, exist_ok=True)

#                     for wtype in ['collapse', 'burst', 'cf_bottom', 'cf_top']:
#                         arc_path = f'analyses/{old_id}/windows/{wtype}.parquet'
#                         try:
#                             pq_bytes = zf.read(arc_path)
#                             (dest_dir / f'{wtype}.parquet').write_bytes(pq_bytes)
#                         except KeyError:
#                             pass  # This window type wasn't in the export

#                 id_map[old_id] = new_id
#                 print(f"Imported analysis: {old_id} -> {new_id}")

#             except Exception as e:
#                 print(f"Warning: could not import analysis {old_id}: {e}")

#         return id_map

#     # ===============================================================
#     #  SESSION IMPORT
#     # ===============================================================

#     def _import_session(self, manifest: dict, dataset_map: dict,
#                         analysis_map: dict) -> dict:
#         """Reconstruct a single session from the manifest."""
#         session_info = manifest.get('session', {})
#         original_name = session_info.get('name', 'Imported Session')
#         name = f"{original_name} (imported)"

#         new_dataset_id = dataset_map.get(session_info.get('dataset_ref'))
#         new_analysis_id = analysis_map.get(session_info.get('analysis_ref'))

#         # create_session(session_type, name, dataset_id, description, default_inputs)
#         session_id = self.ctx.session_service.create_session(
#             session_type=session_info.get('type', 'single'),
#             name=name,
#             dataset_id=new_dataset_id,
#             description=session_info.get('description', ''),
#             default_inputs=session_info.get('current_inputs'),
#         )

#         # Build updates dict for update_session (auto JSON-serializes dicts)
#         updates = {}

#         current_results = session_info.get('current_results')
#         if isinstance(current_results, dict):
#             # Remap the embedded analysis_id reference
#             if new_analysis_id:
#                 current_results['analysis_id'] = new_analysis_id
#             updates['current_results'] = current_results

#         # Use the NEW dataset's grid_hash so _check_needs_recalc
#         # won't falsely flag a mismatch from parquet round-tripping
#         if new_dataset_id:
#             try:
#                 new_ds = self.ctx.datasets.get(new_dataset_id)
#                 updates['grid_hash'] = new_ds.grid_hash
#             except Exception:
#                 if session_info.get('grid_hash'):
#                     updates['grid_hash'] = session_info['grid_hash']
#         elif session_info.get('grid_hash'):
#             updates['grid_hash'] = session_info['grid_hash']

#         if updates:
#             # update_session builds dynamic UPDATE, JSON-serializes dicts/lists
#             self.ctx.session_service.update_session(session_id, updates)

#         # Link analysis -> this session
#         if new_analysis_id:
#             with self.ctx.db.get_connection() as conn:
#                 conn.execute(
#                     "UPDATE analyses SET session_id = ? WHERE id = ?",
#                     (session_id, new_analysis_id)
#                 )
#                 conn.commit()

#         print(f"Imported session '{name}': "
#               f"{len(dataset_map)} datasets, {len(analysis_map)} analyses")

#         return {
#             'type': 'session',
#             'session_id': session_id,
#             'name': name,
#             'datasets_imported': len(dataset_map),
#             'analyses_imported': len(analysis_map),
#         }

#     # ===============================================================
#     #  BATCH IMPORT
#     # ===============================================================

#     def _import_batch(self, manifest: dict, dataset_map: dict,
#                       analysis_map: dict) -> dict:
#         """Reconstruct a batch from the manifest."""
#         batch_info = manifest.get('batch', {})
#         presets = manifest.get('presets', {})
#         items = manifest.get('items', [])

#         original_name = batch_info.get('name', 'Imported Batch')
#         name = f"{original_name} (imported)"

#         # create_batch_session auto-creates a 'default' preset with engine defaults
#         batch_id = self.ctx.batch_service.create_batch_session(
#             name=name,
#             description=batch_info.get('description', '')
#         )

#         # Overwrite with exported presets (save_preset does upsert,
#         # so the auto-created 'default' gets replaced)
#         for preset_name, preset_data in presets.items():
#             self.ctx.batch_service.save_preset(batch_id, preset_name, preset_data)

#         # Insert batch items via direct SQL
#         # (add_files_to_batch expects raw file bytes, not pre-built dataset_ids)
#         items_imported = 0

#         with self.ctx.db.get_connection() as conn:
#             for item_info in items:
#                 new_dataset_id = dataset_map.get(item_info.get('dataset_ref'))
#                 if not new_dataset_id:
#                     print(f"Skipping item '{item_info.get('filename')}': "
#                           f"dataset {item_info.get('dataset_ref')} not imported")
#                     continue

#                 new_analysis_id = analysis_map.get(item_info.get('analysis_ref'))
#                 new_item_id = str(uuid.uuid4())

#                 # Ensure results_summary is a JSON string for the DB
#                 results_summary = item_info.get('results_summary')
#                 if isinstance(results_summary, dict):
#                     results_summary_json = json.dumps(results_summary)
#                 elif isinstance(results_summary, str):
#                     results_summary_json = results_summary
#                 else:
#                     results_summary_json = None

#                 conn.execute("""
#                     INSERT INTO batch_items 
#                     (id, batch_session_id, dataset_id, filename, preset_name,
#                      status, last_analysis_id, results_summary,
#                      is_compressed, original_grid_size, compressed_grid_size,
#                      created_at)
#                     VALUES (?, ?, ?, ?, ?,
#                             ?, ?, ?,
#                             ?, ?, ?,
#                             CURRENT_TIMESTAMP)
#                 """, (
#                     new_item_id,
#                     batch_id,
#                     new_dataset_id,
#                     item_info.get('filename', 'unknown'),
#                     item_info.get('preset_name', 'default'),
#                     item_info.get('status', 'pending'),
#                     new_analysis_id,
#                     results_summary_json,
#                     item_info.get('is_compressed', 0),
#                     item_info.get('original_grid_size', ''),
#                     item_info.get('compressed_grid_size', ''),
#                 ))

#                 # Link analysis -> this batch item + correct dataset
#                 if new_analysis_id:
#                     conn.execute("""
#                         UPDATE analyses 
#                         SET batch_item_id = ?, dataset_id = ?
#                         WHERE id = ?
#                     """, (new_item_id, new_dataset_id, new_analysis_id))

#                 items_imported += 1

#             conn.commit()

#         print(f"Imported batch '{name}': {items_imported} items, "
#               f"{len(dataset_map)} datasets, {len(analysis_map)} analyses")

#         return {
#             'type': 'batch',
#             'batch_id': batch_id,
#             'name': name,
#             'datasets_imported': len(dataset_map),
#             'analyses_imported': len(analysis_map),
#             'items_imported': items_imported,
#         }


# # ===============================================================
# #  Module-level helpers
# # ===============================================================

# def _ensure_dict(value):
#     """JSON string -> dict, already-dict -> passthrough, None -> None."""
#     if value is None:
#         return None
#     if isinstance(value, str):
#         try:
#             return json.loads(value)
#         except (json.JSONDecodeError, TypeError):
#             return value
#     return value


# def _sanitize(name: str) -> str:
#     """Make string safe for use as a filename."""
#     safe = "".join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in name)
#     return safe.strip()[:50] or 'export'















