# # app/services/core/analysis_service.py
# from pathlib import Path
# import uuid
# from typing import Optional, Dict, Any, List
# import json
# import hashlib
# import numpy as np
# from datetime import datetime

# class AnalysisService:
#     """Service for running and storing immutable analysis snapshots."""
    
#     def __init__(self, db, registry, session_service,datasets):
#         self.db = db
#         self.registry = registry
#         self.session_service = session_service
#         self.datasets = datasets
    
#     # def run_analysis(self, analysis_type: str, session_id: str, dataset_id: str, 
#     #              inputs: dict, grid_data: list, results: dict = None) -> str:
#     #     """
#     #     Run analysis and update session state.
#     #     Creates immutable snapshot and updates mutable session.
#     #     """
        
#     #     analysis_id = str(uuid.uuid4())
#     #     engine = self.registry.get(analysis_type)
        
#     #     # Calculate grid hash
#     #     grid_hash = self._compute_grid_hash(grid_data)
        
#     #     # Record start
#     #     start_time = datetime.now()
#     #     with self.db.get_connection() as conn:
#     #         conn.execute("""
#     #             INSERT INTO analyses 
#     #             (id, type, session_id, dataset_id, grid_hash, 
#     #             inputs, results, status, started_at)  -- ADD 'results' here
#     #             VALUES (?, ?, ?, ?, ?, ?, ?, 'running', CURRENT_TIMESTAMP)
#     #         """, (
#     #             analysis_id, 
#     #             analysis_type, 
#     #             session_id, 
#     #             dataset_id,
#     #             grid_hash,
#     #             json.dumps(inputs),
#     #             json.dumps({}),  # ADD THIS - empty JSON object as placeholder
#     #         ))
        
#     #     try:
#     #         # Run analysis
#     #         results = engine.run(dataset_id, inputs, grid_data)
            
#     #         # Serialize results for JSON storage
#     #         results_json = self._serialize_results(results)
            
#     #         # Extract summary
#     #         summary = engine.get_summary(results)
            
#     #         # Calculate duration
#     #         duration = (datetime.now() - start_time).total_seconds()
            
#     #         # Save complete analysis snapshot
#     #         with self.db.get_connection() as conn:
#     #             conn.execute("""
#     #                 UPDATE analyses 
#     #                 SET status = 'complete',
#     #                     results = ?,
#     #                     summary = ?,
#     #                     completed_at = CURRENT_TIMESTAMP,
#     #                     duration_seconds = ?
#     #                 WHERE id = ?
#     #             """, (
#     #                 json.dumps(results_json),
#     #                 json.dumps(summary),
#     #                 duration,
#     #                 analysis_id
#     #             ))
                
#     #             # Save type-specific results for querying
#     #             self._save_type_specific_results(conn, analysis_type, analysis_id, results)
            
#     #         # Update session with current state
#     #         self.session_service.update_results(
#     #             session_id=session_id,
#     #             inputs=inputs,
#     #             results=results,
                
#     #         )
            
#     #         return analysis_id
            
#     #     except Exception as e:
#     #         with self.db.get_connection() as conn:
#     #             conn.execute("""
#     #                 UPDATE analyses 
#     #                 SET status = 'error',
#     #                     error_message = ?,
#     #                     completed_at = CURRENT_TIMESTAMP
#     #                 WHERE id = ?
#     #             """, (str(e), analysis_id))
#     #         raise
#     # def run_analysis(self, analysis_type: str, session_id: str, dataset_id: str, 
#     #             inputs: dict, grid_data: list, 
#     #             progress_callback=None, run_analyses: dict = None) -> tuple[str, dict]:
#     #     """
#     #     Run calculation and save everything.
#     #     Returns (analysis_id, results) for UI to display.
#     #     """
        
#     #     analysis_id = str(uuid.uuid4())
        
#     #     # Get dataset and its hash
#     #     dataset = self.datasets.get(dataset_id)
#     #     grid_hash = dataset.grid_hash
        
#     #     # Record start
#     #     start_time = datetime.now()
#     #     with self.db.get_connection() as conn:
#     #         conn.execute("""
#     #             INSERT INTO analyses 
#     #             (id, type, session_id, dataset_id, grid_hash, 
#     #             inputs, results, status, started_at)
#     #             VALUES (?, ?, ?, ?, ?, ?, ?, 'running', CURRENT_TIMESTAMP)
#     #         """, (
#     #             analysis_id, 
#     #             analysis_type, 
#     #             session_id, 
#     #             dataset_id,
#     #             grid_hash,
#     #             json.dumps(inputs),
#     #             json.dumps({})
#     #         ))
        
#     #     try:
#     #         # Get engine and run calculation
#     #         engine = self.registry.get(analysis_type)
            
#     #         # Calculate using the engine
#     #         results = engine.run(
#     #             dataset_id, 
#     #             inputs, 
#     #             grid_data,
#     #             progress_callback=progress_callback,
#     #             run_analyses=run_analyses or {'collapse': True, 'burst': True, 'cf_bottom': True, 'cf_top': True}
#     #         )
            
#     #         # Serialize for storage
#     #         results_json = self._serialize_results(results)
#     #         summary = engine.get_summary(results)
#     #         duration = (datetime.now() - start_time).total_seconds()
            
#     #         # Save analysis record
#     #         with self.db.get_connection() as conn:
#     #             conn.execute("""
#     #                 UPDATE analyses 
#     #                 SET status = 'complete',
#     #                     results = ?,
#     #                     summary = ?,
#     #                     completed_at = CURRENT_TIMESTAMP,
#     #                     duration_seconds = ?
#     #                 WHERE id = ?
#     #             """, (
#     #                 json.dumps(results_json),
#     #                 json.dumps(summary),
#     #                 duration,
#     #                 analysis_id
#     #             ))
            
#     #         # Update session with fresh results - using dataset's hash
#     #         self.session_service.update_results(
#     #             session_id=session_id,
#     #             inputs=inputs,
#     #             results=results_json,
#     #             grid_hash=grid_hash  # This is from dataset, not computed
#     #         )
            
#     #         # Return BOTH id and raw results for UI
#     #         return analysis_id, results
            
#     #     except Exception as e:
#     #         with self.db.get_connection() as conn:
#     #             conn.execute("""
#     #                 UPDATE analyses 
#     #                 SET status = 'error',
#     #                     error_message = ?,
#     #                     completed_at = CURRENT_TIMESTAMP
#     #                 WHERE id = ?
#     #             """, (str(e), analysis_id))
#     #         raise

#     def run_analysis(self, analysis_type: str, session_id: str, dataset_id: str, 
#             inputs: dict, grid_data: list, 
#             progress_callback=None, run_analyses: dict = None,
#             batch_item_id: str = None) -> tuple[str, dict]:  # ADD batch_item_id parameter
#         """
#         Run calculation and save everything.
#         Returns (analysis_id, results) for UI to display.
#         """
        
#         analysis_id = str(uuid.uuid4())
        
#         # Get dataset and its hash
#         dataset = self.datasets.get(dataset_id)
#         grid_hash = dataset.grid_hash
        
#         # Record start
#         start_time = datetime.now()
#         with self.db.get_connection() as conn:
#             conn.execute("""
#                 INSERT INTO analyses 
#                 (id, type, session_id, dataset_id, grid_hash, 
#                 inputs, results, status, started_at)
#                 VALUES (?, ?, ?, ?, ?, ?, ?, 'running', CURRENT_TIMESTAMP)
#             """, (
#                 analysis_id, 
#                 analysis_type, 
#                 session_id, 
#                 dataset_id,
#                 grid_hash,
#                 json.dumps(inputs),
#                 json.dumps({})
#             ))
#             conn.commit()
        
#         try:
#             # Get engine and run calculation
#             engine = self.registry.get(analysis_type)
            
#             # Calculate using the engine
#             results = engine.run(
#                 dataset_id, 
#                 inputs, 
#                 grid_data,
#                 progress_callback=progress_callback,
#                 run_analyses=run_analyses or {'collapse': True, 'burst': True, 'cf_bottom': True, 'cf_top': True}
#             )
            
#             # Serialize for storage
#             results_json = self._serialize_results(results)
#             summary = engine.get_summary(results)
#             duration = (datetime.now() - start_time).total_seconds()
            
#             # Save analysis record
#             with self.db.get_connection() as conn:
#                 conn.execute("""
#                     UPDATE analyses 
#                     SET status = 'complete',
#                         results = ?,
#                         summary = ?,
#                         completed_at = CURRENT_TIMESTAMP,
#                         duration_seconds = ?
#                     WHERE id = ?
#                 """, (
#                     json.dumps(results_json),
#                     json.dumps(summary),
#                     duration,
#                     analysis_id
#                 ))
#                 conn.commit()
            
#             # Update session with fresh results
#             self.session_service.update_results(
#                 session_id=session_id,
#                 inputs=inputs,
#                 results=results_json,
#                 grid_hash=grid_hash
#             )
            
#             # NEW: If this is from a batch item, update it
#             if batch_item_id:
#                 self._update_batch_item_from_analysis(batch_item_id, analysis_id, results_json)
            
#             # Return BOTH id and raw results for UI
#             return analysis_id, results
            
#         except Exception as e:
#             with self.db.get_connection() as conn:
#                 conn.execute("""
#                     UPDATE analyses 
#                     SET status = 'error',
#                         error_message = ?,
#                         completed_at = CURRENT_TIMESTAMP
#                     WHERE id = ?
#                 """, (str(e), analysis_id))
#                 conn.commit()
#             raise

#     # def _update_batch_item_from_analysis(self, batch_item_id: str, analysis_id: str, results: dict):
#     #     """Update batch item when analysis is run from session."""
        
#     #     # Extract summary
#     #     summary = {
#     #         'collapse_rl': results.get('ep_remaining_life_years'),
#     #         'burst_rl': results.get('ip_remaining_life_years'),
#     #         'cf_bottom_rl': results.get('min_rl_cf_bottom_years'),
#     #         'cf_top_rl': results.get('min_rl_cf_top_years'),
#     #         'min_rl': min(filter(None, [
#     #             results.get('ep_remaining_life_years'),
#     #             results.get('ip_remaining_life_years'),
#     #             results.get('min_rl_cf_bottom_years'),
#     #             results.get('min_rl_cf_top_years')
#     #         ]), default=None)
#     #     }
        
#     #     with self.db.get_connection() as conn:
#     #         conn.execute("""
#     #             UPDATE batch_items 
#     #             SET last_analysis_id = ?,
#     #                 results_summary = ?,
#     #                 status = 'complete',
#     #                 completed_at = CURRENT_TIMESTAMP
#     #             WHERE id = ?
#     #         """, (analysis_id, json.dumps(summary), batch_item_id))
#     #         conn.commit()

#     def _update_batch_item_from_analysis(self, batch_item_id: str, analysis_id: str, results: dict):
#         """Update batch item when analysis is run from session."""
        
#         # Extract summary with proper handling of None values
#         collapse_rl = results.get('ep_remaining_life_years')
#         burst_rl = results.get('ip_remaining_life_years')
#         cf_bottom_rl = results.get('min_rl_cf_bottom_years')
#         cf_top_rl = results.get('min_rl_cf_top_years')
        
#         # Calculate min_rl properly
#         values_list = [collapse_rl, burst_rl, cf_bottom_rl, cf_top_rl]
#         numeric_values = [v for v in values_list if v is not None and isinstance(v, (int, float))]
#         min_rl = min(numeric_values) if numeric_values else None
        
#         summary = {
#             'collapse_rl': collapse_rl,
#             'burst_rl': burst_rl,
#             'cf_bottom_rl': cf_bottom_rl,
#             'cf_top_rl': cf_top_rl,
#             'min_rl': min_rl
#         }
        
#         with self.db.get_connection() as conn:
#             conn.execute("""
#                 UPDATE batch_items 
#                 SET last_analysis_id = ?,
#                     results_summary = ?,
#                     status = 'complete',
#                     completed_at = CURRENT_TIMESTAMP
#                 WHERE id = ?
#             """, (analysis_id, json.dumps(summary), batch_item_id))
#             conn.commit()

#     def run_batch_item_analysis(self, session_id: str, item_id: str,
#                                dataset_store: 'DatasetStore',
#                                input_service: 'InputService') -> str:
#         """Run analysis for a single batch item."""
        
#         # Get batch item
#         item = self.session_service.get_batch_item(session_id, item_id)
#         if not item:
#             raise ValueError(f"Batch item {item_id} not found")
        
#         # Get dataset
#         dataset = dataset_store.get(item['dataset_id'])
#         if not dataset:
#             raise ValueError(f"Dataset {item['dataset_id']} not found")
        
#         # Get inputs (use item's current inputs or defaults)
#         inputs = item.get('current_inputs') or input_service.get_inputs_for_file(session_id, item_id)
        
#         # Extract grid
#         grid_data = dataset.df.iloc[:, 1:].values.tolist()
#         grid_hash = dataset_store.get_hash(item['dataset_id'])
        
#         # Run analysis engine
#         engine = self.registry.get('corrosion_lml')
#         results = engine.run(item['dataset_id'], inputs, grid_data)
        
#         # Create analysis snapshot
#         analysis_id = str(uuid.uuid4())
#         with self.db.get_connection() as conn:
#             conn.execute("""
#                 INSERT INTO analyses 
#                 (id, type, session_id, dataset_id, grid_hash,
#                  inputs, results, summary, status, created_at)
#                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'complete', CURRENT_TIMESTAMP)
#             """, (
#                 analysis_id,
#                 'corrosion_lml',
#                 session_id,
#                 item['dataset_id'],
#                 grid_hash,
#                 json.dumps(inputs),
#                 json.dumps(self._serialize_results(results)),
#                 json.dumps(engine.get_summary(results))
#             ))
        
#         # Update batch item state
#         self.session_service.update_batch_item_results(
#             item_id=item_id,
#             inputs=inputs,
#             results=results,
#             grid_hash=grid_hash
#         )
        
#         return analysis_id
    
#     def get_analysis(self, analysis_id: str) -> Optional[Dict[str, Any]]:
#         """Retrieve analysis snapshot."""
#         with self.db.get_connection() as conn:
#             row = conn.execute("""
#                 SELECT * FROM analyses WHERE id = ?
#             """, (analysis_id,)).fetchone()
            
#             if not row:
#                 return None
            
#             result = dict(row)
            
#             # Parse JSON fields
#             if result.get('inputs'):
#                 result['inputs'] = json.loads(result['inputs'])
#             if result.get('results'):
#                 result['results'] = json.loads(result['results'])
#             if result.get('summary'):
#                 result['summary'] = json.loads(result['summary'])
            
#             # Add metadata for backward compatibility
#             result['metadata'] = {
#                 'run_analyses': result.get('inputs', {}).get('run_analyses', {
#                     'collapse': True,
#                     'burst': True,
#                     'cf_bottom': True,
#                     'cf_top': True
#                 }),
#                 'grid_hash': result.get('grid_hash'),
#                 'session_id': result.get('session_id')
#             }
            
#             return result
    
#     def get_latest_for_session(self, session_id: str) -> Optional[Dict[str, Any]]:
#         """Get most recent analysis for a session."""
#         with self.db.get_connection() as conn:
#             row = conn.execute("""
#                 SELECT id FROM analyses 
#                 WHERE session_id = ? AND status = 'complete'
#                 ORDER BY created_at DESC
#                 LIMIT 1
#             """, (session_id,)).fetchone()
            
#             if row:
#                 return self.get_analysis(row['id'])
#             return None
    
#     def get_analyses_for_dataset(self, dataset_id: str, limit: int = 10) -> List[Dict]:
#         """Get all analyses for a dataset."""
#         with self.db.get_connection() as conn:
#             rows = conn.execute("""
#                 SELECT a.*, s.name as session_name
#                 FROM analyses a
#                 JOIN sessions s ON a.session_id = s.id
#                 WHERE a.dataset_id = ? AND a.status = 'complete'
#                 ORDER BY a.created_at DESC
#                 LIMIT ?
#             """, (dataset_id, limit)).fetchall()
            
#             results = []
#             for row in rows:
#                 r = dict(row)
#                 if r.get('summary'):
#                     r['summary'] = json.loads(r['summary'])
#                 results.append(r)
            
#             return results
    
#     def validate_analysis(self, analysis_id: str, dataset_id: str) -> bool:
#         """Check if analysis is still valid for current grid."""
#         analysis = self.get_analysis(analysis_id)
#         if not analysis:
#             return False
        
#         # Get current grid hash
#         with self.db.get_connection() as conn:
#             dataset = conn.execute(
#                 "SELECT grid_hash FROM datasets WHERE id = ?",
#                 (dataset_id,)
#             ).fetchone()
        
#         if not dataset:
#             return False
        
#         return analysis.get('metadata', {}).get('grid_hash') == dataset['grid_hash']
    
#     # ============= Private Helpers =============
    
#     def _save_type_specific_results(self, conn, analysis_type: str, 
#                                    analysis_id: str, results: Dict):
#         """Save analysis-specific results for querying."""
#         if analysis_type == 'corrosion_lml':
#             # Extract key metrics
#             ep_rl = results.get('ep_remaining_life_years')
#             ip_rl = results.get('ip_remaining_life_years')
#             cf_bottom_rl = results.get('min_rl_cf_bottom_years')
#             cf_top_rl = results.get('min_rl_cf_top_years')
            
#             # Calculate minimum
#             min_rl = None
#             valid_values = [v for v in [ep_rl, ip_rl, cf_bottom_rl, cf_top_rl] 
#                           if v is not None]
#             if valid_values:
#                 min_rl = min(valid_values)
            
#             conn.execute("""
#                 INSERT INTO corrosion_lml_results 
#                 (analysis_id, ep_remaining_life, ip_remaining_life, 
#                  cf_bottom_remaining_life, cf_top_remaining_life, min_remaining_life)
#                 VALUES (?, ?, ?, ?, ?, ?)
#             """, (
#                 analysis_id,
#                 ep_rl,
#                 ip_rl,
#                 cf_bottom_rl,
#                 cf_top_rl,
#                 min_rl
#             ))
    
#     def _compute_grid_hash(self, grid_data: Any) -> str:
#         """Compute hash of grid for change detection."""
#         if grid_data is None:
#             return "no_grid"
        
#         # Convert to string representation
#         if isinstance(grid_data, (list, tuple)):
#             grid_str = json.dumps(grid_data, sort_keys=True)
#         elif isinstance(grid_data, np.ndarray):
#             grid_str = grid_data.tobytes()
#         else:
#             grid_str = str(grid_data)
        
#         # Return first 16 chars of hash
#         return hashlib.md5(grid_str.encode() if isinstance(grid_str, str) else grid_str).hexdigest()[:16]
    
#     def _serialize_results(self, results: Dict) -> Dict:
#         """Convert numpy arrays and other non-JSON types to JSON-serializable format."""
#         def convert(obj):
#             if isinstance(obj, np.ndarray):
#                 return obj.tolist()
#             elif isinstance(obj, (np.integer, np.floating)):
#                 return float(obj)
#             elif isinstance(obj, dict):
#                 return {k: convert(v) for k, v in obj.items()}
#             elif isinstance(obj, (list, tuple)):
#                 return [convert(i) for i in obj]
#             elif hasattr(obj, '__dict__'):  # Handle dataclasses
#                 return convert(obj.__dict__)
#             else:
#                 return obj
        
#         return convert(results)









# app/services/core/analysis_service.py
from pathlib import Path
import uuid
from typing import Optional, Dict, Any, List
import json
import hashlib
import numpy as np
from datetime import datetime
from ..window_storage import WindowStorage

class AnalysisService:
    """Service for running and storing immutable analysis snapshots."""
    
    def __init__(self, db, registry, session_service,datasets):
        self.db = db
        self.registry = registry
        self.session_service = session_service
        self.datasets = datasets
        data_root = Path(db.db_path).parent
        self.window_storage = WindowStorage(data_root)

    # def run_analysis(self, analysis_type: str, session_id: str, dataset_id: str, 
    #         inputs: dict, grid_data: list, 
    #         progress_callback=None, run_analyses: dict = None,
    #         batch_item_id: str = None) -> tuple[str, dict]: 
    # 
    def run_analysis(self, analysis_type, session_id, dataset_id,
        inputs: dict, grid_data: list,
        progress_callback=None, run_analyses: dict = None,
        batch_item_id=None) -> tuple: 
        """
        Run calculation and save everything.
        Returns (analysis_id, results) for UI to display.
        """
        print(f"DEBUG: analysis_service inputs has run_cf_sensitivity = {inputs.get('run_cf_sensitivity')}")
        analysis_id = str(uuid.uuid4())
        
        # Get dataset and its hash
        dataset = self.datasets.get(dataset_id)
        grid_hash = dataset.grid_hash
        
        # Record start
        start_time = datetime.now()
        with self.db.get_connection() as conn:
            conn.execute("""
                INSERT INTO analyses 
                (id, type, session_id, batch_item_id, dataset_id, grid_hash, 
                inputs, results, status, started_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'running', CURRENT_TIMESTAMP)
            """, (
                analysis_id, 
                analysis_type, 
                session_id,
                batch_item_id,
                dataset_id,
                grid_hash,
                json.dumps(inputs),
                json.dumps({})
            ))
        
        try:
            # Get engine and run calculation
            engine = self.registry.get(analysis_type)
            print(f"DEBUG: analysis_service received run_analyses: {run_analyses}")
            # Calculate using the engine
            results = engine.run(
                dataset_id, 
                inputs, 
                grid_data,
                progress_callback=progress_callback,
                run_analyses=run_analyses or {'collapse': True, 'burst': True, 'cf_bottom': True, 'cf_top': True}
            )
            


            # ✅ ADD THIS SECTION: Extract min sensitivity RL from windows
            if inputs.get('run_cf_sensitivity') and 'windows' in results:
                print("DEBUG: Extracting min sensitivity RL from windows")
                for analysis_type_key in ['cf_bottom', 'cf_top']:
                    if analysis_type_key in results['windows']:
                        windows = results['windows'][analysis_type_key]
                        sens_values = []
                        sens_positions = []
                        
                        for window in windows:
                            if window.get('sensitivity'):
                                sens = window['sensitivity']
                                if isinstance(sens, dict) and 'critical_remaining_life' in sens:
                                    sens_values.append(sens['critical_remaining_life'])
                                    sens_positions.append(window.get('position_mm'))
                                elif hasattr(sens, 'critical_remaining_life'):
                                    sens_values.append(sens.critical_remaining_life)
                                    sens_positions.append(window.get('position_mm'))
                        
                        if sens_values:
                            min_idx = sens_values.index(min(sens_values))
                            if analysis_type_key == 'cf_bottom':
                                results['min_rl_cf_bottom_sens_years'] = sens_values[min_idx]
                                results['min_rl_cf_bottom_sens_pos_mm'] = sens_positions[min_idx]
                                print(f"DEBUG: Added CF Bottom Sens to results: {sens_values[min_idx]:.1f}")
                            else:
                                results['min_rl_cf_top_sens_years'] = sens_values[min_idx]
                                results['min_rl_cf_top_sens_pos_mm'] = sens_positions[min_idx]
                                print(f"DEBUG: Added CF Top Sens to results: {sens_values[min_idx]:.1f}")
                                
            # # Serialize for storage
            # results_json = self._serialize_results(results)
            # summary = engine.get_summary(results)
            # MODIFIED: Split results for storage

            serialized_results = self._serialize_results(results)
            
            # Extract windows for separate storage
            windows_data = serialized_results.pop('windows', {})
            windows_typed = serialized_results.pop('windows_typed', {})
            
            # Save windows to Parquet files
            window_metadata = {}
            if windows_data:
                # window_metadata = self.window_storage.save_windows(analysis_id, windows_data)
                serialized_windows = self._serialize_results({'windows': windows_data})['windows']
                window_metadata = self.window_storage.save_windows(analysis_id, serialized_windows)
            
            # Store core results in DB (now only ~1MB instead of 113MB)
            results_json = self._serialize_results(serialized_results)
            summary = engine.get_summary(results)

            duration = (datetime.now() - start_time).total_seconds()
            
            # Save analysis record
            with self.db.get_connection() as conn:
                conn.execute("""
                    UPDATE analyses 
                    SET status = 'complete',
                        results = ?,
                        summary = ?,
                        window_metadata = ?,
                        completed_at = CURRENT_TIMESTAMP,
                        duration_seconds = ?
                    WHERE id = ?
                """, (
                    json.dumps(results_json),
                    json.dumps(summary),
                    json.dumps(window_metadata),
                    duration,
                    analysis_id
                ))
                conn.commit()
            
            results_for_session = results_json.copy()
            results_for_session['analysis_id'] = analysis_id

            # Update session with fresh results
            # self.session_service.update_results(
            #     session_id=session_id,
            #     inputs=inputs,
            #     results=results_for_session,
            #     grid_hash=grid_hash
            # )
            
            # self.session_service.mark_calculated(session_id)

            if session_id:
                self.session_service.update_results(
                    session_id=session_id,
                    inputs=inputs,
                    results=results_for_session,
                    grid_hash=grid_hash
                )
                self.session_service.mark_calculated(session_id)
            
            # If this is from a batch item, update it
            if batch_item_id:
                self._update_batch_item_from_analysis(batch_item_id, analysis_id, results_json)
            
            if session_id:
                print(f"ALERT: Cleaning up old analyses for session {session_id}")
                self._cleanup_old_analyses(session_id, keep_count=3)
            # Return BOTH id and raw results for UI
            return analysis_id, results
            
        except Exception as e:
            with self.db.get_connection() as conn:
                conn.execute("""
                    UPDATE analyses 
                    SET status = 'error',
                        error_message = ?,
                        completed_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (str(e), analysis_id))
                conn.commit()
            raise


    def _update_batch_item_from_analysis(self, batch_item_id: str, analysis_id: str, results: dict):
        """Update batch item when analysis is run from session."""
        
        # Extract summary with proper handling of None values
        collapse_rl = results.get('ep_remaining_life_years')
        burst_rl = results.get('ip_remaining_life_years')
        cf_bottom_rl = results.get('min_rl_cf_bottom_years')
        cf_top_rl = results.get('min_rl_cf_top_years')
        cf_bottom_sens_rl = results.get('min_rl_cf_bottom_sens_years')
        cf_top_sens_rl = results.get('min_rl_cf_top_sens_years')

        print(f"DEBUG: Extracted sensitivity - CF Bottom: {cf_bottom_sens_rl}, CF Top: {cf_top_sens_rl}")

        # Calculate min_rl properly
        values_list = [collapse_rl, burst_rl, cf_bottom_rl, cf_top_rl, cf_bottom_sens_rl, cf_top_sens_rl]
        numeric_values = [v for v in values_list if v is not None and isinstance(v, (int, float))]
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
                SET last_analysis_id = ?,
                    results_summary = ?,
                    status = 'complete',
                    completed_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (analysis_id, json.dumps(summary), batch_item_id))
            conn.commit()

        self._cleanup_old_batch_item_analyses(batch_item_id, keep_id=analysis_id)


    # def run_batch_item_analysis(self, session_id: str, item_id: str,
    #                            dataset_store: 'DatasetStore',
    #                            input_service: 'InputService') -> str:
    #     """Run analysis for a single batch item."""
        
    #     # Get batch item
    #     item = self.session_service.get_batch_item(session_id, item_id)
    #     if not item:
    #         raise ValueError(f"Batch item {item_id} not found")
        
    #     # Get dataset
    #     dataset = dataset_store.get(item['dataset_id'])
    #     if not dataset:
    #         raise ValueError(f"Dataset {item['dataset_id']} not found")
        
    #     # Get inputs (use item's current inputs or defaults)
    #     inputs = item.get('current_inputs') or input_service.get_inputs_for_file(session_id, item_id)
        
    #     # Extract grid
    #     grid_data = dataset.df.iloc[:, 1:].values.tolist()
    #     grid_hash = dataset_store.get_hash(item['dataset_id'])
        
    #     # Run analysis engine
    #     engine = self.registry.get('corrosion_lml')
    #     results = engine.run(item['dataset_id'], inputs, grid_data)
        
    #     # Create analysis snapshot
    #     analysis_id = str(uuid.uuid4())
    #     with self.db.get_connection() as conn:
    #         conn.execute("""
    #             INSERT INTO analyses 
    #             (id, type, session_id, dataset_id, grid_hash,
    #              inputs, results, summary, status, created_at)
    #             VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'complete', CURRENT_TIMESTAMP)
    #         """, (
    #             analysis_id,
    #             'corrosion_lml',
    #             session_id,
    #             item['dataset_id'],
    #             grid_hash,
    #             json.dumps(inputs),
    #             json.dumps(self._serialize_results(results)),
    #             json.dumps(engine.get_summary(results))
    #         ))
        
    #     # Update batch item state
    #     self.session_service.update_batch_item_results(
    #         item_id=item_id,
    #         inputs=inputs,
    #         results=results,
    #         grid_hash=grid_hash
    #     )
        
    #     return analysis_id
    
    def get_analysis(self, analysis_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve analysis snapshot."""
        with self.db.get_connection() as conn:
            row = conn.execute("""
                SELECT * FROM analyses WHERE id = ?
            """, (analysis_id,)).fetchone()
            
            if not row:
                return None
            
            result = dict(row)
            
            # Parse JSON fields
            if result.get('inputs'):
                result['inputs'] = json.loads(result['inputs'])
            if result.get('results'):
                result['results'] = json.loads(result['results'])
            if result.get('summary'):
                result['summary'] = json.loads(result['summary'])
            
            # Add metadata for backward compatibility
            result['metadata'] = {
                'run_analyses': result.get('inputs', {}).get('run_analyses', {
                    'collapse': True,
                    'burst': True,
                    'cf_bottom': True,
                    'cf_top': True
                }),
                'grid_hash': result.get('grid_hash'),
                'session_id': result.get('session_id')
            }
            
            return result
    
    def get_latest_for_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get most recent analysis for a session."""
        with self.db.get_connection() as conn:
            row = conn.execute("""
                SELECT id FROM analyses 
                WHERE session_id = ? AND status = 'complete'
                ORDER BY created_at DESC
                LIMIT 1
            """, (session_id,)).fetchone()
            
            if row:
                return self.get_analysis(row['id'])
            return None
    
    def get_analyses_for_dataset(self, dataset_id: str, limit: int = 10) -> List[Dict]:
        """Get all analyses for a dataset."""
        with self.db.get_connection() as conn:
            rows = conn.execute("""
                SELECT a.*, s.name as session_name
                FROM analyses a
                JOIN sessions s ON a.session_id = s.id
                WHERE a.dataset_id = ? AND a.status = 'complete'
                ORDER BY a.created_at DESC
                LIMIT ?
            """, (dataset_id, limit)).fetchall()
            
            results = []
            for row in rows:
                r = dict(row)
                if r.get('summary'):
                    r['summary'] = json.loads(r['summary'])
                results.append(r)
            
            return results
    
    def validate_analysis(self, analysis_id: str, dataset_id: str) -> bool:
        """Check if analysis is still valid for current grid."""
        analysis = self.get_analysis(analysis_id)
        if not analysis:
            return False
        
        # Get current grid hash
        with self.db.get_connection() as conn:
            dataset = conn.execute(
                "SELECT grid_hash FROM datasets WHERE id = ?",
                (dataset_id,)
            ).fetchone()
        
        if not dataset:
            return False
        
        return analysis.get('metadata', {}).get('grid_hash') == dataset['grid_hash']
    
    # ============= Private Helpers =============
    
    # def _save_type_specific_results(self, conn, analysis_type: str, 
    #                                analysis_id: str, results: Dict):
    #     """Save analysis-specific results for querying."""
    #     if analysis_type == 'corrosion_lml':
    #         # Extract key metrics
    #         ep_rl = results.get('ep_remaining_life_years')
    #         ip_rl = results.get('ip_remaining_life_years')
    #         cf_bottom_rl = results.get('min_rl_cf_bottom_years')
    #         cf_top_rl = results.get('min_rl_cf_top_years')
            
    #         # Calculate minimum
    #         min_rl = None
    #         valid_values = [v for v in [ep_rl, ip_rl, cf_bottom_rl, cf_top_rl] 
    #                       if v is not None]
    #         if valid_values:
    #             min_rl = min(valid_values)
            
    #         conn.execute("""
    #             INSERT INTO corrosion_lml_results 
    #             (analysis_id, ep_remaining_life, ip_remaining_life, 
    #              cf_bottom_remaining_life, cf_top_remaining_life, min_remaining_life)
    #             VALUES (?, ?, ?, ?, ?, ?)
    #         """, (
    #             analysis_id,
    #             ep_rl,
    #             ip_rl,
    #             cf_bottom_rl,
    #             cf_top_rl,
    #             min_rl
    #         ))
    
    def _compute_grid_hash(self, grid_data: Any) -> str:
        """Compute hash of grid for change detection."""
        if grid_data is None:
            return "no_grid"
        
        # Convert to string representation
        if isinstance(grid_data, (list, tuple)):
            grid_str = json.dumps(grid_data, sort_keys=True)
        elif isinstance(grid_data, np.ndarray):
            grid_str = grid_data.tobytes()
        else:
            grid_str = str(grid_data)
        
        # Return first 16 chars of hash
        return hashlib.md5(grid_str.encode() if isinstance(grid_str, str) else grid_str).hexdigest()[:16]
    
    def _serialize_results(self, results: Dict) -> Dict:
        """Convert numpy arrays and other non-JSON types to JSON-serializable format."""
        def convert(obj):
            if isinstance(obj, np.ndarray):
                return obj.tolist()
            elif isinstance(obj, (np.integer, np.floating)):
                return float(obj)
            elif isinstance(obj, dict):
                return {k: convert(v) for k, v in obj.items()}
            elif isinstance(obj, (list, tuple)):
                return [convert(i) for i in obj]
            elif hasattr(obj, '__dict__'):  # Handle dataclasses
                return convert(obj.__dict__)
            else:
                return obj
        
        return convert(results)
    


    # def _cleanup_old_analyses(self, session_id: str, keep_count: int = 3):
    #     """
    #     Keep only N most recent analyses per session to prevent unbounded growth.
    #     """
    #     with self.db.get_connection() as conn:
    #         # Get all analyses for this session, ordered newest first
    #         analyses = conn.execute("""
    #             SELECT id, created_at 
    #             FROM analyses 
    #             WHERE session_id = ?
    #             ORDER BY created_at DESC
    #         """, (session_id,)).fetchall()
            
    #         # If we have more than keep_count, delete the oldest ones
    #         if len(analyses) > keep_count:
    #             analyses_to_keep = [a['id'] for a in analyses[:keep_count]]
    #             analyses_to_delete = [a['id'] for a in analyses[keep_count:]]
                
    #             print(f"Session {session_id}: Keeping {len(analyses_to_keep)} analyses, deleting {len(analyses_to_delete)} old ones")
                
    #             for analysis_id in analyses_to_delete:
    #                 self._delete_analysis(analysis_id, conn)
                
    #             conn.commit()


    def _cleanup_old_analyses(self, session_id: str, keep_count: int = 3):
        with self.db.get_connection() as conn:
            analyses = conn.execute("""
                SELECT id FROM analyses 
                WHERE session_id = ?
                ORDER BY created_at DESC
            """, (session_id,)).fetchall()
            
            analyses_to_delete = []

            if len(analyses) > keep_count:
                analyses_to_delete = [a['id'] for a in analyses[keep_count:]]
                
                for analysis_id in analyses_to_delete:
                    self._delete_analysis(analysis_id, conn)
                
                conn.commit()  # DB committed and consistent
        
        # Filesystem cleanup outside the connection block, after commit
        for analysis_id in analyses_to_delete:
            self._delete_analysis_files(analysis_id)



    # def _cleanup_old_batch_item_analyses(self, batch_item_id: str, keep_id: str):
    #     """
    #     Delete all pure-batch analyses for this batch item except the current one.
    #     Only targets session_id IS NULL - session analyses are handled by
    #     _cleanup_old_analyses and must not be touched here.
    #     """
    #     with self.db.get_connection() as conn:
    #         old = conn.execute("""
    #             SELECT id FROM analyses
    #             WHERE batch_item_id = ?
    #             AND id != ?
    #             AND session_id IS NULL
    #         """, (batch_item_id, keep_id)).fetchall()
            
    #         to_delete = [r['id'] for r in old]
            
    #         for analysis_id in to_delete:
    #             self._delete_analysis(analysis_id, conn)
            
    #         if to_delete:
    #             conn.commit()
        
    #     for analysis_id in to_delete:
    #         self._delete_analysis_files(analysis_id)

    def _cleanup_old_batch_item_analyses(self, batch_item_id: str, keep_id: str):
        with self.db.get_connection() as conn:
            old = conn.execute("""
                SELECT id FROM analyses
                WHERE batch_item_id = ?
                AND id != ?
                ORDER BY created_at DESC
            """, (batch_item_id, keep_id)).fetchall()
            
            # Keep 2 most recent (3 total with keep_id), delete the rest
            to_delete = [r['id'] for r in old[2:]]
            
            for analysis_id in to_delete:
                self._delete_analysis(analysis_id, conn)
            
            if to_delete:
                conn.commit()
        
        for analysis_id in to_delete:
            self._delete_analysis_files(analysis_id)

    # def _delete_analysis(self, analysis_id: str, conn):
    #     """
    #     Delete a single analysis and all associated data.
        
    #     This includes:
    #     - Parquet files in analysis_windows/
    #     - Type-specific results (corrosion_lml_results)
    #     - Analysis record
    #     - Clearing batch_items references (if any)
    #     """
    #     from pathlib import Path
    #     import shutil
        
    #     # 1. Delete Parquet files
    #     data_root = Path(self.db.db_path).parent
    #     parquet_dir = data_root / 'analysis_windows' / analysis_id
    #     if parquet_dir.exists():
    #         shutil.rmtree(parquet_dir)
    #         print(f"Deleted Parquet files for analysis {analysis_id}")
        
    #     # 2. Delete type-specific results
    #     conn.execute("""
    #         DELETE FROM corrosion_lml_results 
    #         WHERE analysis_id = ?
    #     """, (analysis_id,))
        
    #     # 3. Clear any batch_items references to this analysis
    #     # (Set to NULL so batch item shows as "pending" if this was its last calc)
    #     conn.execute("""
    #         UPDATE batch_items 
    #         SET last_analysis_id = NULL 
    #         WHERE last_analysis_id = ?
    #     """, (analysis_id,))
        
    #     # 4. Delete the analysis record itself
    #     conn.execute("""
    #         DELETE FROM analyses 
    #         WHERE id = ?
    #     """, (analysis_id,))


    def _delete_analysis(self, analysis_id: str, conn):
        """Stage DB deletions only. Caller must commit, then call _delete_analysis_files."""
        # Clear batch_items reference first (FK safety)
        conn.execute("""
            UPDATE batch_items 
            SET last_analysis_id = NULL 
            WHERE last_analysis_id = ?
        """, (analysis_id,))
        
        # Remove from corrosion_lml_results (always empty post Problem 4 fix,
        # but keep for safety until table is dropped)
        conn.execute("""
            DELETE FROM corrosion_lml_results WHERE analysis_id = ?
        """, (analysis_id,))
        
        # Delete the analysis record
        conn.execute("""
            DELETE FROM analyses WHERE id = ?
        """, (analysis_id,))

    def _delete_analysis_files(self, analysis_id: str):
        """Delete Parquet files. Call this AFTER _delete_analysis + conn.commit()."""
        from pathlib import Path
        import shutil
        data_root = Path(self.db.db_path).parent
        parquet_dir = data_root / 'analysis_windows' / analysis_id
        if parquet_dir.exists():
            shutil.rmtree(parquet_dir)
            print(f"Deleted Parquet files for analysis {analysis_id}")