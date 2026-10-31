# app/services/batch_service.py
from typing import Dict, List, Optional, Tuple, Any
import uuid
import json
from datetime import datetime
import logging
import math 
import sqlite3 
from pathlib import Path
import shutil

logger = logging.getLogger(__name__)


def filter_grid_by_minimum(grid: list, min_value: float) -> tuple:
    """Filter grid values below minimum, replacing with None."""
    if min_value is None or min_value <= 0:
        return grid, 0
    
    filtered = []
    filtered_count = 0
    
    for row in grid:
        filtered_row = []
        for val in row:
            if val is None:
                filtered_row.append(None)
            else:
                try:
                    if float(val) < min_value:
                        filtered_row.append(None)
                        filtered_count += 1
                    else:
                        filtered_row.append(val)
                except (TypeError, ValueError):
                    filtered_row.append(None)
                    filtered_count += 1
        filtered.append(filtered_row)
    
    return filtered, filtered_count


class BatchService:
    """Service for managing batch processing operations."""
    
    def __init__(self, db, analysis_service, session_service, datasets, preset_service=None):
        self.db = db
        self.analysis_service = analysis_service
        self.session_service = session_service
        self.datasets = datasets
        self.preset_service = preset_service  # NEW
    
    # =======================================================================
    # BATCH SESSION MANAGEMENT
    # =======================================================================
    
    def create_batch_session(self, name: str = None, description: str = None,
                            default_preset_id: str = None) -> str:
        """Create a new batch processing session."""
        batch_id = str(uuid.uuid4())
        
        if not name:
            name = f"Batch {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        
        with self.db.get_connection() as conn:
            conn.execute("""
                INSERT INTO batch_sessions (id, name, description, default_preset_id, created_at)
                VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
            """, (batch_id, name, description, default_preset_id))
            conn.commit()
        
        logger.info(f"Created batch session: {batch_id}")
        return batch_id
    

    def list_batch_sessions(self, limit: int = 50, offset: int = 0) -> List[Dict]:
        """List batch sessions with summary statistics."""
        with self.db.get_connection() as conn:
            sessions = conn.execute("""
                SELECT 
                    bs.id,
                    bs.name,
                    bs.description,
                    bs.status,
                    bs.default_preset_id,
                    bs.created_at,
                    bs.updated_at,
                    COUNT(bi.id) as total_files,
                    SUM(CASE WHEN bi.status = 'complete' THEN 1 ELSE 0 END) as completed,
                    SUM(CASE WHEN bi.status = 'pending' THEN 1 ELSE 0 END) as pending,
                    SUM(CASE WHEN bi.status = 'error' THEN 1 ELSE 0 END) as errors
                FROM batch_sessions bs
                LEFT JOIN batch_items bi ON bs.id = bi.batch_session_id
                GROUP BY bs.id
                ORDER BY bs.created_at DESC
                LIMIT ? OFFSET ?
            """, (limit, offset)).fetchall()

        return [dict(s) for s in sessions]
    
    def get_batch_session(self, batch_id: str, include_items: bool = True) -> Optional[Dict]:
        """Get batch session with optional items."""
        with self.db.get_connection() as conn:
            session = conn.execute(
                "SELECT * FROM batch_sessions WHERE id = ?", 
                (batch_id,)
            ).fetchone()
            
            if not session:
                return None
            
            result = dict(session)
            
            if include_items:
                items = conn.execute("""
                    SELECT bi.*, 
                        a.summary as analysis_summary,
                        d.grid_hash as current_grid_hash,
                        a.grid_hash as analysis_grid_hash
                    FROM batch_items bi
                    LEFT JOIN analyses a ON bi.last_analysis_id = a.id
                    LEFT JOIN datasets d ON bi.dataset_id = d.id
                    WHERE bi.batch_session_id = ?
                    ORDER BY bi.created_at
                """, (batch_id,)).fetchall()
                
                result['items'] = []
                for item in items:
                    i = dict(item)
                    # Safety net: if DB status is complete but grid changed,
                    # override to pending (in case proactive update was missed)
                    if (i['status'] == 'complete'
                        and i.get('current_grid_hash')
                        and i.get('analysis_grid_hash')
                        and i['current_grid_hash'] != i['analysis_grid_hash']):
                        i['status'] = 'pending'
                    result['items'].append(i)

        
        return result
    

    def delete_batch_session(self, batch_id: str) -> None:
        with self.db.get_connection() as conn:
            items = conn.execute(
                "SELECT id, dataset_id, last_analysis_id FROM batch_items WHERE batch_session_id = ?",
                (batch_id,)
            ).fetchall()
            
            dataset_ids = [item['dataset_id'] for item in items]
            item_ids = [item['id'] for item in items]
            
            # Collect ALL analyses from both paths
            all_analysis_ids = set()
            
            for item in items:
                # Path 1: by batch_item_id
                by_batch = conn.execute(
                    "SELECT id FROM analyses WHERE batch_item_id = ?",
                    (item['id'],)
                ).fetchall()
                for a in by_batch:
                    all_analysis_ids.add(a['id'])
                
                if item['last_analysis_id']:
                    all_analysis_ids.add(item['last_analysis_id'])
            
            # Path 2: via linked sessions
            for item_id in item_ids:
                sessions = conn.execute(
                    "SELECT id FROM sessions WHERE source_batch_item_id = ?",
                    (item_id,)
                ).fetchall()
                for s in sessions:
                    by_session = conn.execute(
                        "SELECT id FROM analyses WHERE session_id = ?",
                        (s['id'],)
                    ).fetchall()
                    for a in by_session:
                        all_analysis_ids.add(a['id'])
            
            all_analysis_ids = list(all_analysis_ids)
            
            # Break circular references
            conn.execute(
                "UPDATE batch_items SET last_analysis_id = NULL WHERE batch_session_id = ?",
                (batch_id,)
            )
            conn.commit()
            
            # Delete all analyses
            for analysis_id in all_analysis_ids:
                try:
                    self.analysis_service._delete_analysis(analysis_id, conn)
                except Exception as e:
                    logger.warning(f"Failed to delete analysis {analysis_id}: {e}")
            
            conn.commit()
            
            # Delete sessions linked to batch items
            for item_id in item_ids:
                conn.execute("DELETE FROM sessions WHERE source_batch_item_id = ?", (item_id,))
            
            conn.execute("DELETE FROM batch_items WHERE batch_session_id = ?", (batch_id,))
            conn.execute("DELETE FROM batch_sessions WHERE id = ?", (batch_id,))
            conn.commit()
            
            for dataset_id in dataset_ids:
                self._cleanup_orphaned_dataset(conn, dataset_id)
        
        # Filesystem cleanup after DB committed
        for analysis_id in all_analysis_ids:
            try:
                self.analysis_service._delete_analysis_files(analysis_id)
            except Exception as e:
                logger.warning(f"Failed to delete Parquet files for {analysis_id}: {e}")
        
        logger.info(f"Deleted batch session {batch_id}")

    def get_last_batch_id(self) -> str:
        """Get the ID of the most recently created batch."""
        with self.db.get_connection() as conn:
            result = conn.execute(
                "SELECT id FROM batch_sessions ORDER BY created_at DESC LIMIT 1"
            ).fetchone()
            return result['id'] if result else None

    # =======================================================================
    # BATCH DEFAULT PRESET MANAGEMENT
    # =======================================================================
    
    def set_batch_default_preset(self, batch_id: str, preset_id: str) -> None:
        """Set the default preset for a batch (used when adding new files)."""
        with self.db.get_connection() as conn:
            conn.execute(
                "UPDATE batch_sessions SET default_preset_id = ? WHERE id = ?",
                (preset_id, batch_id)
            )
            conn.commit()
    
    def get_batch_default_preset(self, batch_id: str) -> Optional[str]:
        """Get the default preset ID for a batch."""
        with self.db.get_connection() as conn:
            row = conn.execute(
                "SELECT default_preset_id FROM batch_sessions WHERE id = ?",
                (batch_id,)
            ).fetchone()
        return row['default_preset_id'] if row else None

    # =======================================================================
    # FILE / ITEM MANAGEMENT
    # =======================================================================

    def add_files_to_batch(self, batch_id: str, files: list, 
                          preset_id: str = None) -> list:
        """
        Add files to batch. Each item gets its own copy of inputs.
        
        Args:
            batch_id: Batch session ID
            files: List of (filename, content) tuples
            preset_id: Optional preset ID to use (falls back to batch default or engine defaults)
        """
        if not files:
            return []
        
        # Determine inputs for new items
        default_inputs = self._get_inputs_for_new_items(batch_id, preset_id)
        
        item_ids = []
        
        for filename, content in files:
            try:
                # Create dataset
                dataset_id = self.datasets.save_from_bytes(
                    file_content=content,
                    filename=filename
                )
                
                # Verify dataset
                with self.db.get_connection() as conn:
                    ds_check = conn.execute(
                        "SELECT id FROM datasets WHERE id = ?",
                        (dataset_id,)
                    ).fetchone()
                    
                    if not ds_check:
                        raise ValueError(f"Dataset {dataset_id} not found after creation")
                
                # Create batch item with its own inputs copy
                item_id = str(uuid.uuid4())
                
                with self.db.get_connection() as conn:
                    conn.execute("""
                        INSERT INTO batch_items 
                        (id, batch_session_id, dataset_id, filename, preset_name, inputs, status, created_at)
                        VALUES (?, ?, ?, ?, 'default', ?, 'pending', CURRENT_TIMESTAMP)
                    """, (item_id, batch_id, dataset_id, filename, json.dumps(default_inputs)))
                    conn.commit()
                
                item_ids.append(item_id)
                logger.debug(f"Added file {filename} to batch")
                
            except Exception as e:
                logger.error(f"Failed to add {filename}: {e}")
                continue
        
        return item_ids
    
    def _get_inputs_for_new_items(self, batch_id: str, preset_id: str = None) -> Dict:
        """Get inputs to use for new batch items (merges preset over defaults)."""
        defaults = self._get_default_inputs()
        
        # 1. Try explicitly provided preset
        if preset_id and self.preset_service:
            preset_inputs = self.preset_service.get_preset_inputs(preset_id)
            if preset_inputs:
                defaults.update(preset_inputs)
                return defaults
        
        # 2. Try batch's default preset
        with self.db.get_connection() as conn:
            batch = conn.execute(
                "SELECT default_preset_id FROM batch_sessions WHERE id = ?",
                (batch_id,)
            ).fetchone()
        
        if batch and batch['default_preset_id'] and self.preset_service:
            preset_inputs = self.preset_service.get_preset_inputs(batch['default_preset_id'])
            if preset_inputs:
                defaults.update(preset_inputs)
                return defaults
        
        # 3. Fall back to engine defaults only
        return defaults
    

    def remove_batch_item(self, batch_id: str, item_id: str) -> None:
        with self.db.get_connection() as conn:
            item = conn.execute(
                "SELECT dataset_id, last_analysis_id FROM batch_items WHERE id = ? AND batch_session_id = ?",
                (item_id, batch_id)
            ).fetchone()
            
            if not item:
                return
            
            dataset_id = item['dataset_id']
            
            # Collect ALL analysis IDs from two paths:
            # 1. Directly by batch_item_id
            # 2. Via linked sessions
            all_analysis_ids = set()
            
            by_batch = conn.execute(
                "SELECT id FROM analyses WHERE batch_item_id = ?",
                (item_id,)
            ).fetchall()
            for a in by_batch:
                all_analysis_ids.add(a['id'])
            
            if item['last_analysis_id']:
                all_analysis_ids.add(item['last_analysis_id'])
            
            # Find sessions linked to this batch item
            sessions = conn.execute(
                "SELECT id FROM sessions WHERE source_batch_item_id = ?",
                (item_id,)
            ).fetchall()
            session_ids = [s['id'] for s in sessions]
            
            # Find analyses linked to those sessions
            for sid in session_ids:
                by_session = conn.execute(
                    "SELECT id FROM analyses WHERE session_id = ?",
                    (sid,)
                ).fetchall()
                for a in by_session:
                    all_analysis_ids.add(a['id'])
            
            all_analysis_ids = list(all_analysis_ids)
            
            # Break circular reference
            conn.execute(
                "UPDATE batch_items SET last_analysis_id = NULL WHERE id = ?",
                (item_id,)
            )
            conn.commit()
            
            # Delete all analyses
            for analysis_id in all_analysis_ids:
                try:
                    self.analysis_service._delete_analysis(analysis_id, conn)
                except Exception as e:
                    logger.warning(f"Failed to delete analysis {analysis_id}: {e}")
            
            conn.commit()
            
            # Delete linked sessions
            for sid in session_ids:
                conn.execute("DELETE FROM sessions WHERE id = ?", (sid,))
            
            # Delete the batch item
            conn.execute(
                "DELETE FROM batch_items WHERE id = ? AND batch_session_id = ?",
                (item_id, batch_id)
            )
            conn.commit()
            
            # Clean up orphaned dataset
            self._cleanup_orphaned_dataset(conn, dataset_id)

        # Filesystem cleanup
        for analysis_id in all_analysis_ids:
            try:
                self.analysis_service._delete_analysis_files(analysis_id)
            except Exception as e:
                logger.warning(f"Failed to delete Parquet files for {analysis_id}: {e}")

    def get_batch_item(self, batch_id: str, item_id: str) -> Optional[Dict]:
        """Get a specific batch item."""
        with self.db.get_connection() as conn:
            item = conn.execute("""
                SELECT * FROM batch_items 
                WHERE id = ? AND batch_session_id = ?
            """, (item_id, batch_id)).fetchone()
        
        return dict(item) if item else None

    def get_adjacent_batch_item(self, batch_session_id: str, current_item_id: str, direction: int) -> Optional[Dict]:
        """Get adjacent batch item (direction: -1 for prev, 1 for next)."""
        with self.db.get_connection() as conn:
            items = conn.execute("""
                SELECT id, filename, created_at 
                FROM batch_items 
                WHERE batch_session_id = ?
                ORDER BY created_at
            """, (batch_session_id,)).fetchall()
        
        current_idx = next((i for i, item in enumerate(items) 
                        if item['id'] == current_item_id), None)
        
        if current_idx is None:
            return None
        
        new_idx = current_idx + direction
        if 0 <= new_idx < len(items):
            return dict(items[new_idx])
        return None

    def update_item_status(self, batch_id: str, item_id: str, status: str) -> None:
        """Update the status of a batch item."""
        with self.db.get_connection() as conn:
            conn.execute(
                "UPDATE batch_items SET status = ? WHERE id = ?",
                (status, item_id)
            )
            conn.commit()

    
    # =======================================================================
    # ITEM INPUTS MANAGEMENT (per-item storage)
    # =======================================================================
    
    def get_item_inputs(self, batch_id: str, item_id: str) -> Dict:
        """Get item's own inputs, fallback to defaults for pre-migration items."""
        with self.db.get_connection() as conn:
            item = conn.execute(
                "SELECT inputs FROM batch_items WHERE id = ? AND batch_session_id = ?",
                (item_id, batch_id)
            ).fetchone()
        
        if not item:
            return self._get_default_inputs()
        
        if item['inputs']:
            return json.loads(item['inputs'])
        
        # Fallback for pre-migration items (no inputs stored)
        return self._get_default_inputs()

    def get_all_item_inputs(self, batch_id: str) -> Dict[str, Dict]:
        """
        Get inputs for all items in a batch with a single query.
        Use this instead of calling get_item_inputs in a loop.
        
        Returns: {item_id: inputs_dict, ...}
        """
        with self.db.get_connection() as conn:
            items = conn.execute(
                "SELECT id, inputs FROM batch_items WHERE batch_session_id = ?",
                (batch_id,)
            ).fetchall()
        
        result = {}
        default_inputs = None  # Lazy load
        
        for item in items:
            if item['inputs']:
                result[item['id']] = json.loads(item['inputs'])
            else:
                # Fallback for pre-migration items
                if default_inputs is None:
                    default_inputs = self._get_default_inputs()
                result[item['id']] = default_inputs.copy()
        
        return result

    def update_item_inputs(self, batch_id: str, item_id: str, updates: Dict) -> None:
        """Update specific fields in item's own inputs (merge behavior)."""
        current = self.get_item_inputs(batch_id, item_id)
        current.update(updates)
        
        with self.db.get_connection() as conn:
            conn.execute(
                "UPDATE batch_items SET inputs = ? WHERE id = ? AND batch_session_id = ?",
                (json.dumps(current), item_id, batch_id)
            )
            conn.commit()

    def set_item_inputs(self, batch_id: str, item_id: str, inputs: Dict) -> None:
        """Replace item's inputs entirely (no merge)."""
        with self.db.get_connection() as conn:
            conn.execute(
                "UPDATE batch_items SET inputs = ? WHERE id = ? AND batch_session_id = ?",
                (json.dumps(inputs), item_id, batch_id)
            )
            conn.commit()

    # =======================================================================
    # PRESET APPLICATION (uses global preset_service)
    # =======================================================================
    
    def apply_preset_to_items(self, preset_id: str, batch_id: str, item_ids: List[str]) -> int:
        """
        Apply a global preset to multiple items (merge behavior).
        
        Args:
            preset_id: Global preset ID from presets table
            batch_id: Batch session ID
            item_ids: List of item IDs to apply preset to
        
        Returns:
            Number of items updated
        """
        if not self.preset_service:
            logger.warning("preset_service not available")
            return 0
        
        preset = self.preset_service.get_preset(preset_id)
        if not preset:
            logger.warning(f"Preset {preset_id} not found")
            return 0
        
        preset_inputs = preset['inputs']
        preset_name = preset.get('name', 'Unknown')
        
        count = 0
        for item_id in item_ids:
            current = self.get_item_inputs(batch_id, item_id)
            current.update(preset_inputs)
            
            with self.db.get_connection() as conn:
                conn.execute("""
                    UPDATE batch_items 
                    SET inputs = ?, preset_name = ?
                    WHERE id = ? AND batch_session_id = ?
                """, (json.dumps(current), preset_name, item_id, batch_id))
                conn.commit()
            
            count += 1
        
        # Record usage
        self.preset_service.record_usage(preset_id)
        
        return count

    def update_item_preset_label(self, batch_id: str, item_id: str, preset_name: str) -> None:
        """
        Update the preset label for display purposes.
        The actual inputs are stored in item.inputs column.
        Used for: tracking which preset an item was based on.
        """
        with self.db.get_connection() as conn:
            conn.execute("""
                UPDATE batch_items 
                SET preset_name = ?
                WHERE id = ? AND batch_session_id = ?
            """, (preset_name, item_id, batch_id))
            conn.commit()

    # =======================================================================
    # PROCESSING
    # =======================================================================

    def process_batch_item(self, batch_id: str, item_id: str, 
                          inputs: Dict = None) -> Tuple[str, Dict]:
        """Process a single batch item."""
        with self.db.get_connection() as conn:
            item = conn.execute("""
                SELECT * FROM batch_items WHERE id = ? AND batch_session_id = ?
            """, (item_id, batch_id)).fetchone()
        
        if not item:
            raise ValueError(f"Item {item_id} not found in batch {batch_id}")
        
        item = dict(item)
        
        # Get inputs from item's own storage
        preset_inputs = self.get_item_inputs(batch_id, item_id)
        
        # Override with any provided inputs
        if inputs:
            preset_inputs.update(inputs)
        
        # Get grid data
        dataset = self.datasets.get(item['dataset_id'])
        grid_data = dataset.df.iloc[:, 1:].values.tolist()
        
        # Prepare complete inputs
        complete_inputs = self._prepare_complete_inputs(preset_inputs, grid_data)
        complete_inputs['run_cf_sensitivity'] = preset_inputs.get('run_cf_sensitivity', False)

        # Apply minimum filter
        min_real = complete_inputs.get('minimum_real_value_mm')
        if min_real and min_real > 0:
            grid_data, filtered_count = filter_grid_by_minimum(grid_data, min_real)
            if filtered_count > 0:
                logger.debug(f"Filtered {filtered_count} values below {min_real:.3f} mm")
                
        run_analyses = {
            'collapse': complete_inputs.get('run_collapse', True),
            'burst': complete_inputs.get('run_burst', True),
            'cf_bottom': complete_inputs.get('run_cf_bottom', True),
            'cf_top': complete_inputs.get('run_cf_top', True)
        }


        # Check if a session already exists for this batch item
        existing_session_id = None
        with self.db.get_connection() as conn:
            existing = conn.execute(
                "SELECT id FROM sessions WHERE source_batch_item_id = ? LIMIT 1",
                (item_id,)
            ).fetchone()
            if existing:
                existing_session_id = existing['id']

        try:
            analysis_id, results = self.analysis_service.run_analysis(
                analysis_type='corrosion_lml',
                session_id=existing_session_id,
                dataset_id=item['dataset_id'],
                inputs=complete_inputs,
                grid_data=grid_data,
                batch_item_id=item_id,
                run_analyses=run_analyses
            )
            
            logger.info(f"Completed batch item {item_id}: analysis {analysis_id}")
            return analysis_id, results
            
        except Exception as e:
            with self.db.get_connection() as conn:
                conn.execute("""
                    UPDATE batch_items 
                    SET status = 'error', error_message = ?
                    WHERE id = ?
                """, (str(e), item_id))
                conn.commit()
            
            logger.error(f"Failed to process item {item_id}: {e}")
            raise

    def update_batch_item_results(self, batch_item_id: str, results: Dict) -> None:
        """Update batch item with calculation results."""
        collapse_rl = results.get('ep_remaining_life_years')
        burst_rl = results.get('ip_remaining_life_years')
        cf_bottom_rl = results.get('min_rl_cf_bottom_years')
        cf_top_rl = results.get('min_rl_cf_top_years')
        cf_bottom_sens_rl = results.get('min_rl_cf_bottom_sens_years')
        cf_top_sens_rl = results.get('min_rl_cf_top_sens_years')

        # Extract sensitivity from windows if present
        if 'windows' in results:
            for analysis_type in ['cf_bottom', 'cf_top']:
                if analysis_type in results['windows']:
                    windows = results['windows'][analysis_type]
                    sens_values = []
                    
                    for window in windows:
                        if window.get('sensitivity'):
                            sens = window['sensitivity']
                            if isinstance(sens, dict) and 'critical_remaining_life' in sens:
                                sens_values.append(sens['critical_remaining_life'])
                            elif hasattr(sens, 'critical_remaining_life'):
                                sens_values.append(sens.critical_remaining_life)
                    
                    if sens_values:
                        min_sens_rl = min(sens_values)
                        if analysis_type == 'cf_bottom':
                            cf_bottom_sens_rl = min_sens_rl
                        else:
                            cf_top_sens_rl = min_sens_rl

        # Calculate min_rl
        values_list = [collapse_rl, burst_rl, cf_bottom_rl, cf_top_rl, cf_bottom_sens_rl, cf_top_sens_rl]
        numeric_values = [v for v in values_list if v is not None and not isinstance(v, bool)]
        min_rl = min(numeric_values) if numeric_values else None
        
        summary = {
            'collapse_rl': collapse_rl,
            'burst_rl': burst_rl,
            'cf_bottom_rl': cf_bottom_rl,
            'cf_top_rl': cf_top_rl,
            'cf_bottom_sens_rl': cf_bottom_sens_rl, 
            'cf_top_sens_rl': cf_top_sens_rl,    
            'min_rl': min_rl
        }
        
        with self.db.get_connection() as conn:
            conn.execute("""
                UPDATE batch_items 
                SET results_summary = ?, status = 'complete', completed_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (json.dumps(summary), batch_item_id))
            conn.commit()


    def open_batch_item_in_session(self, batch_id: str, item_id: str) -> str:
        """Create or reuse a session for viewing/editing a batch item.
        
        Ensures session hashes are fully in sync with batch item state so that
        all screens (_check_needs_recalc, grid_screen, etc.) agree on status:
        - update_inputs()    -> sets inputs_hash from current item inputs
        - mark_calculated()  -> copies inputs_hash -> last_calc_input_hash (only if complete)
        - grid_hash          -> seeded from dataset when no analysis exists yet
        """
        with self.db.get_connection() as conn:
            item = conn.execute("""
                SELECT * FROM batch_items 
                WHERE id = ? AND batch_session_id = ?
            """, (item_id, batch_id)).fetchone()

        if not item:
            raise ValueError(f"Item {item_id} not found")

        item = dict(item)
        preset_inputs = self.get_item_inputs(batch_id, item_id)
        is_complete = item.get('status') == 'complete'

        # -- Reuse existing session ------------------------------------------
        with self.db.get_connection() as conn:
            existing = conn.execute("""
                SELECT id FROM sessions
                WHERE source_batch_item_id = ?
                ORDER BY created_at DESC
                LIMIT 1
            """, (item_id,)).fetchone()

            if existing:
                session_id = existing['id']

                # Update dataset link (inputs written below via update_inputs,
                # not raw SQL, so inputs_hash is computed correctly)
                conn.execute("""
                    UPDATE sessions
                    SET dataset_id = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (item['dataset_id'], session_id))

                if item.get('last_analysis_id'):
                    analysis = self.analysis_service.get_analysis(item['last_analysis_id'])
                    if analysis and analysis.get('results'):
                        conn.execute("""
                            UPDATE sessions
                            SET current_results = ?, grid_hash = ?
                            WHERE id = ?
                        """, (
                            json.dumps(analysis.get('results', {})),
                            analysis.get('grid_hash'),
                            session_id,
                        ))
                        conn.execute("""
                            UPDATE analyses SET session_id = ?
                            WHERE id = ? AND (session_id IS NULL OR session_id = '')
                        """, (session_id, item['last_analysis_id']))
                else:
                    # No analysis yet - seed grid_hash from the dataset directly
                    # so grid_screen can detect future grid edits correctly
                    dataset_row = conn.execute(
                        "SELECT grid_hash FROM datasets WHERE id = ?",
                        (item['dataset_id'],)
                    ).fetchone()
                    if dataset_row and dataset_row['grid_hash']:
                        conn.execute(
                            "UPDATE sessions SET grid_hash = ? WHERE id = ?",
                            (dataset_row['grid_hash'], session_id)
                        )

                conn.commit()
                logger.info(f"Reusing session {session_id} for item {item_id}")

                # Must happen after commit - sets inputs_hash via proper hash computation
                self.session_service.update_inputs(session_id, preset_inputs)
                if is_complete:
                    # Sync last_calc_input_hash = inputs_hash so _check_needs_recalc
                    # returns False and grid_screen shows "Complete" correctly
                    self.session_service.mark_calculated(session_id)

                return session_id

        # -- Create new session ----------------------------------------------
        with self.db.get_connection() as conn:
            batch_name = conn.execute(
                "SELECT name FROM batch_sessions WHERE id = ?",
                (batch_id,)
            ).fetchone()
            batch_name = batch_name['name'] if batch_name else 'Batch'

        session_id = self.session_service.create_session(
            session_type='single',
            name=f"{batch_name}: {item['filename']}",
            dataset_id=item['dataset_id'],
            description=f"Batch item from {batch_name}",
            default_inputs=preset_inputs,
        )

        # Link to batch item; populate results and grid_hash
        with self.db.get_connection() as conn:
            conn.execute("""
                UPDATE sessions
                SET source_batch_item_id = ?
                WHERE id = ?
            """, (item_id, session_id))

            if item.get('last_analysis_id'):
                analysis = self.analysis_service.get_analysis(item['last_analysis_id'])
                if analysis and analysis.get('results'):
                    conn.execute("""
                        UPDATE sessions
                        SET current_results = ?, grid_hash = ?
                        WHERE id = ?
                    """, (
                        json.dumps(analysis.get('results', {})),
                        analysis.get('grid_hash'),
                        session_id,
                    ))
                    conn.execute("""
                        UPDATE analyses SET session_id = ?
                        WHERE id = ? AND (session_id IS NULL OR session_id = '')
                    """, (session_id, item['last_analysis_id']))
            else:
                # No analysis yet - seed grid_hash from dataset
                dataset_row = conn.execute(
                    "SELECT grid_hash FROM datasets WHERE id = ?",
                    (item['dataset_id'],)
                ).fetchone()
                if dataset_row and dataset_row['grid_hash']:
                    conn.execute(
                        "UPDATE sessions SET grid_hash = ? WHERE id = ?",
                        (dataset_row['grid_hash'], session_id)
                    )

            conn.commit()

        # Sync inputs hash after all raw SQL is committed
        self.session_service.update_inputs(session_id, preset_inputs)
        if is_complete:
            self.session_service.mark_calculated(session_id)

        logger.info(f"Created session {session_id} for batch item {item_id}")
        return session_id

    def sync_session_to_batch_item(self, session_id: str) -> bool:
        """Sync changes from a session back to its batch item."""
        session = self.session_service.get_session(session_id)
        metadata = session.get('metadata', {})
        
        batch_id = metadata.get('batch_id')
        item_id = metadata.get('batch_item_id')
        
        if not batch_id or not item_id:
            return False
        
        inputs = session.get('inputs', {})
        
        item = self.get_batch_item(batch_id, item_id)
        if item:
            with self.db.get_connection() as conn:
                conn.execute(
                    "UPDATE batch_items SET inputs = ? WHERE id = ?",
                    (json.dumps(inputs), item_id)
                )
                conn.commit()
            
            if item['status'] == 'complete':
                self.update_item_status(batch_id, item_id, 'pending')
            
            return True
        
        return False

    def get_batch_info_for_item(self, batch_item_id: str) -> Optional[Dict]:
        """Get batch information for a specific batch item."""
        with self.db.get_connection() as conn:
            result = conn.execute("""
                SELECT bi.*, bs.name as batch_name, bs.id as batch_session_id
                FROM batch_items bi
                JOIN batch_sessions bs ON bi.batch_session_id = bs.id
                WHERE bi.id = ?
            """, (batch_item_id,)).fetchone()
        
        return dict(result) if result else None

    # =======================================================================
    # COMPRESSION
    # =======================================================================

    def is_item_compressed(self, batch_id: str, item_id: str) -> bool:
        """Check if item is already compressed."""
        with self.db.get_connection() as conn:
            result = conn.execute("""
                SELECT is_compressed FROM batch_items 
                WHERE batch_session_id = ? AND id = ?
            """, (batch_id, item_id)).fetchone()
            return bool(result and result['is_compressed'])

    def mark_item_compressed(self, batch_id: str, item_id: str, 
                            original_size: str, compressed_size: str) -> None:
        """Mark an item as compressed."""
        with self.db.get_connection() as conn:
            conn.execute("""
                UPDATE batch_items 
                SET is_compressed = 1,
                    compressed_at = CURRENT_TIMESTAMP,
                    original_grid_size = ?,
                    compressed_grid_size = ?
                WHERE batch_session_id = ? AND id = ?
            """, (original_size, compressed_size, batch_id, item_id))
            conn.commit()

    # =======================================================================
    # PRIVATE HELPERS
    # =======================================================================
    
    def _get_default_inputs(self) -> Dict:
        """Get default calculation inputs."""
        from engine.corrosion.calc_engine import CalcInputs
        defaults = CalcInputs()
        return defaults.__dict__

    def _prepare_complete_inputs(self, user_inputs: Dict, grid_data: list) -> Dict:
        """Prepare complete inputs with all calculated fields for calc engine."""
        from engine.corrosion.calc_engine import CalcInputs
        result = CalcInputs().__dict__.copy()
        
        # Apply user inputs
        for key, value in user_inputs.items():
            if value is not None and value != '-' and value != '':
                result[key] = value
        
        MM_PER_IN = 25.4
        PSI_PER_FT_MUD_PER_PPG = 0.052
        PSI_PER_FT_WATER = 0.445
        
        # Reference WT
        if 'nominal_wall_in' in result:
            result['reference_wall_thickness_mm'] = round(result['nominal_wall_in'] * MM_PER_IN, 3)
        
        # GML mirrors LML
        if 'corrosion_rate_lml_mm_per_yr' in result:
            result['corrosion_rate_gml_mm_per_yr'] = result['corrosion_rate_lml_mm_per_yr']
        
        # Calculate c_mm from grid
        if grid_data:
            c_value = round(self._derive_c_mm(
                grid_data,
                result.get('external_diameter_in', 0),
                result.get('internal_diameter_in', 0),
                result.get('nominal_wall_in', 0)
            ), 3)
            result['c_mm'] = c_value
            result['c_factor'] = c_value
        
        # Calculate pressure fields
        if all(k in result for k in ['top_internal_pressure_psi', 'internal_mud_ppg', 'water_depth_ft']):
            top_internal = result.get('top_internal_pressure_psi', 0)
            mud_ppg = result.get('internal_mud_ppg', 0)
            water_depth = result.get('water_depth_ft', 0)
            
            result['bottom_internal_pressure_psi'] = round(
                top_internal + (mud_ppg * PSI_PER_FT_MUD_PER_PPG * water_depth), 3
            )
            result['bottom_external_pressure_psi'] = round(
                PSI_PER_FT_WATER * water_depth, 3
            )
            result['differential_pressure_psi'] = round(
                result['bottom_internal_pressure_psi'] - result['bottom_external_pressure_psi'], 3
            )
        
        # Ensure run flags
        result['run_collapse'] = result.get('run_collapse', True)
        result['run_burst'] = result.get('run_burst', True)
        result['run_cf_bottom'] = result.get('run_cf_bottom', True)
        result['run_cf_top'] = result.get('run_cf_top', True)
        result['run_cf_sensitivity'] = result.get('run_cf_sensitivity', False)
        
        # Ensure analysis_mode
        if 'mode' in result:
            result['analysis_mode'] = result['mode'].lower()
        elif 'analysis_mode' not in result:
            result['analysis_mode'] = 'global'
        
        return result

    def _derive_c_mm(self, grid: list, ext_in: float, int_in: float, 
                    t_nom_in: float, default_bins: int = 64) -> float:
        """Arc length per circumferential bin at the inner wall."""
        MM_PER_IN = 25.4
        
        if (int_in or 0) > 0:
            d_in_mm = float(int_in) * MM_PER_IN
        else:
            d_in_mm = max(0.0, (float(ext_in) - 2.0 * float(t_nom_in)) * MM_PER_IN)
        
        if grid and len(grid) and len(grid[0]):
            n_rows, n_cols = len(grid), len(grid[0])
            N = min(n_rows, n_cols)
        else:
            N = default_bins
        
        if d_in_mm <= 0 or N <= 0:
            return 0.0
        
        return math.pi * d_in_mm / N

    def _cleanup_orphaned_dataset(self, conn, dataset_id: str) -> None:
        """Clean up dataset if no longer referenced anywhere."""
        from pathlib import Path
        import shutil
        
        other_uses = conn.execute("""
            SELECT COUNT(*) as count FROM (
                SELECT id FROM sessions WHERE dataset_id = ?
                UNION ALL
                SELECT id FROM batch_items WHERE dataset_id = ?
                UNION ALL
                SELECT id FROM analyses WHERE dataset_id = ?
            ) 
        """, (dataset_id, dataset_id, dataset_id)).fetchone()
        
        if other_uses['count'] == 0:
            logger.info(f"Cleaning up orphaned dataset {dataset_id}")
            
            data_root = Path(self.db.db_path).parent
            dataset_path = data_root / 'datasets' / dataset_id
            if dataset_path.exists():
                try:
                    shutil.rmtree(dataset_path)
                except Exception as e:
                    logger.error(f"Failed to delete dataset files: {e}")
            
            try:
                conn.execute("DELETE FROM datasets WHERE id = ?", (dataset_id,))
                conn.commit()
            except sqlite3.IntegrityError as e:
                logger.warning(f"Could not delete dataset: {e}")
                conn.rollback()
            
            if dataset_id in self.datasets.cache:
                del self.datasets.cache[dataset_id]
