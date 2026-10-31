# # # app/services/batch_service.py
# # from typing import Dict, List, Optional, Tuple, Any
# # import uuid
# # import json
# # from datetime import datetime
# # import logging
# # import math 

# # logger = logging.getLogger(__name__)

# # class BatchService:
# #     """Service for managing batch processing operations."""
    
# #     def __init__(self, db, analysis_service, session_service, datasets):
# #         self.db = db
# #         self.analysis_service = analysis_service
# #         self.session_service = session_service
# #         self.datasets = datasets
    
# #     # ============= Batch Session Management =============
    
# #     def create_batch_session(self, name: str = None, description: str = None) -> str:
# #         """Create a new batch processing session."""
# #         batch_id = str(uuid.uuid4())
        
# #         if not name:
# #             name = f"Batch {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        
# #         with self.db.get_connection() as conn:
# #             # Create batch session
# #             conn.execute("""
# #                 INSERT INTO batch_sessions (id, name, description, created_at)
# #                 VALUES (?, ?, ?, CURRENT_TIMESTAMP)
# #             """, (batch_id, name, description))
            
# #             # Create default preset
# #             preset_id = str(uuid.uuid4())
# #             default_inputs = self._get_default_inputs()
            
# #             conn.execute("""
# #                 INSERT INTO batch_presets (id, batch_session_id, name, inputs, is_default)
# #                 VALUES (?, ?, 'default', ?, 1)
# #             """, (preset_id, batch_id, json.dumps(default_inputs)))
            
# #             conn.commit()
        
# #         logger.info(f"Created batch session: {batch_id}")
# #         return batch_id
    
# #     def list_batch_sessions(self, limit: int = 50) -> List[Dict]:
# #         """List all batch sessions with summary statistics."""
# #         with self.db.get_connection() as conn:
# #             sessions = conn.execute("""
# #                 SELECT 
# #                     bs.id,
# #                     bs.name,
# #                     bs.description,
# #                     bs.status,
# #                     bs.created_at,
# #                     bs.updated_at,
# #                     COUNT(bi.id) as total_files,
# #                     SUM(CASE WHEN bi.status = 'complete' THEN 1 ELSE 0 END) as completed,
# #                     SUM(CASE WHEN bi.status = 'pending' THEN 1 ELSE 0 END) as pending,
# #                     SUM(CASE WHEN bi.status = 'error' THEN 1 ELSE 0 END) as errors
# #                 FROM batch_sessions bs
# #                 LEFT JOIN batch_items bi ON bs.id = bi.batch_session_id
# #                 GROUP BY bs.id
# #                 ORDER BY bs.created_at DESC
# #                 LIMIT ?
# #             """, (limit,)).fetchall()
        
# #         return [dict(s) for s in sessions]
    
# #     def get_batch_session(self, batch_id: str, include_items: bool = True) -> Optional[Dict]:
# #         """Get batch session with optional items."""
# #         with self.db.get_connection() as conn:
# #             # Get session
# #             session = conn.execute(
# #                 "SELECT * FROM batch_sessions WHERE id = ?", 
# #                 (batch_id,)
# #             ).fetchone()
            
# #             if not session:
# #                 return None
            
# #             result = dict(session)
            
# #             if include_items:
# #                 # Get items
# #                 items = conn.execute("""
# #                     SELECT bi.*, a.summary as analysis_summary
# #                     FROM batch_items bi
# #                     LEFT JOIN analyses a ON bi.last_analysis_id = a.id
# #                     WHERE bi.batch_session_id = ?
# #                     ORDER BY bi.created_at
# #                 """, (batch_id,)).fetchall()
                
# #                 result['items'] = [dict(item) for item in items]
                
# #                 # Get presets
# #                 presets = conn.execute("""
# #                     SELECT * FROM batch_presets
# #                     WHERE batch_session_id = ?
# #                 """, (batch_id,)).fetchall()
                
# #                 result['presets'] = {
# #                     p['name']: json.loads(p['inputs']) 
# #                     for p in presets
# #                 }
        
# #         return result
    
# #     # ============= File Management =============
    
# #     def add_files_to_batch(self, batch_id: str, files: List[Tuple[str, bytes]]) -> List[str]:
# #         """Add multiple files to batch session."""
# #         item_ids = []
        
# #         for filename, content in files:
# #             # Create dataset
# #             dataset_id = self.datasets.save_from_bytes(
# #                 file_content=content,
# #                 filename=filename
# #             )
            
# #             # Add batch item
# #             item_id = str(uuid.uuid4())
            
# #             with self.db.get_connection() as conn:
# #                 conn.execute("""
# #                     INSERT INTO batch_items 
# #                     (id, batch_session_id, dataset_id, filename, created_at)
# #                     VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
# #                 """, (item_id, batch_id, dataset_id, filename))
# #                 conn.commit()
            
# #             item_ids.append(item_id)
# #             logger.info(f"Added file {filename} to batch {batch_id}")
        
# #         return item_ids
    
# #     def update_item_preset(self, batch_id: str, item_id: str, preset_name: str) -> None:
# #         """Update which preset a batch item uses."""
# #         with self.db.get_connection() as conn:
# #             conn.execute("""
# #                 UPDATE batch_items 
# #                 SET preset_name = ?
# #                 WHERE id = ? AND batch_session_id = ?
# #             """, (preset_name, item_id, batch_id))
# #             conn.commit()
    
# #     # ============= Preset Management =============
    
# #     def save_preset(self, batch_id: str, preset_name: str, inputs: Dict) -> str:
# #         """Save or update an input preset."""
# #         preset_id = str(uuid.uuid4())
        
# #         with self.db.get_connection() as conn:
# #             # Check if exists
# #             existing = conn.execute("""
# #                 SELECT id FROM batch_presets 
# #                 WHERE batch_session_id = ? AND name = ?
# #             """, (batch_id, preset_name)).fetchone()
            
# #             if existing:
# #                 # Update existing
# #                 conn.execute("""
# #                     UPDATE batch_presets 
# #                     SET inputs = ?
# #                     WHERE batch_session_id = ? AND name = ?
# #                 """, (json.dumps(inputs), batch_id, preset_name))
# #                 preset_id = existing['id']
# #             else:
# #                 # Create new
# #                 conn.execute("""
# #                     INSERT INTO batch_presets 
# #                     (id, batch_session_id, name, inputs)
# #                     VALUES (?, ?, ?, ?)
# #                 """, (preset_id, batch_id, preset_name, json.dumps(inputs)))
            
# #             conn.commit()
        
# #         return preset_id
    
# #     # def get_preset(self, batch_id: str, preset_name: str) -> Optional[Dict]:
# #     #     """Get preset inputs."""
# #     #     with self.db.get_connection() as conn:
# #     #         preset = conn.execute("""
# #     #             SELECT inputs FROM batch_presets
# #     #             WHERE batch_session_id = ? AND name = ?
# #     #         """, (batch_id, preset_name)).fetchone()
        
# #     #     if preset:
# #     #         return json.loads(preset['inputs'])
# #     #     return None
# #     def get_preset(self, batch_id: str, preset_name: str) -> Optional[Dict]:
# #         """Get preset inputs."""
# #         with self.db.get_connection() as conn:
# #             preset = conn.execute("""
# #                 SELECT inputs FROM batch_presets
# #                 WHERE batch_session_id = ? AND name = ?
# #             """, (batch_id, preset_name)).fetchone()
        
# #         if preset:
# #             inputs = json.loads(preset['inputs'])
# #             # print(f"Retrieved preset '{preset_name}' from batch {batch_id}: {inputs}")
# #             return inputs
        
# #         # print(f"No preset '{preset_name}' found for batch {batch_id}")
# #         return None
    
# #     # ============= Processing =============
    
# #     # def process_batch_item(self, batch_id: str, item_id: str, 
# #     #                       inputs: Dict = None) -> Tuple[str, Dict]:
# #     #     """Process a single batch item."""
        
# #     #     # Get item details
# #     #     with self.db.get_connection() as conn:
# #     #         item = conn.execute("""
# #     #             SELECT * FROM batch_items WHERE id = ? AND batch_session_id = ?
# #     #         """, (item_id, batch_id)).fetchone()
        
# #     #     if not item:
# #     #         raise ValueError(f"Item {item_id} not found in batch {batch_id}")
        
# #     #     # Get inputs if not provided
# #     #     default_inputs = self._get_default_inputs()
        
# #     #     # if inputs is None:
# #     #     #     preset_name = item['preset_name'] or 'default'
# #     #     #     inputs = self.get_preset(batch_id, preset_name)
# #     #     #     print("Inputs:", inputs)
# #     #     #     if not inputs:
# #     #     #         inputs = self._get_default_inputs()
# #     #     if inputs:
# #     #         # Only override non-None values from the preset
# #     #         merged_inputs = default_inputs.copy()
# #     #         for key, value in inputs.items():
# #     #             if value is not None and value != '-' and value != '':
# #     #                 merged_inputs[key] = value
# #     #         final_inputs = merged_inputs
# #     #     else:
# #     #         # Use defaults if no preset
# #     #         final_inputs = default_inputs
        
# #     #     final_inputs['run_collapse'] = inputs.get('run_collapse', True) if inputs else True
# #     #     final_inputs['run_burst'] = inputs.get('run_burst', True) if inputs else True
# #     #     final_inputs['run_cf_bottom'] = inputs.get('run_cf_bottom', True) if inputs else True
# #     #     final_inputs['run_cf_top'] = inputs.get('run_cf_top', True) if inputs else True
# #     #     final_inputs['run_sensitivity'] = inputs.get('run_sensitivity', False) if inputs else False
# #     #     final_inputs['mode'] = inputs.get('mode', 'Global') if inputs else 'Global'

# #     #     try:
# #     #         # Get grid data
# #     #         dataset = self.datasets.get(item['dataset_id'])
# #     #         grid_data = dataset.df.iloc[:, 1:].values.tolist()
            
# #     #         # Run analysis through existing service
# #     #         analysis_id, results = self.analysis_service.run_analysis(
# #     #             analysis_type='corrosion_lml',
# #     #             session_id=None,  # No session for batch
# #     #             dataset_id=item['dataset_id'],
# #     #             inputs=final_inputs,
# #     #             grid_data=grid_data,
# #     #         )
            
# #     #         # print("INputs for analysis:", inputs)
# #     #         # Extract summary
# #     #         summary = {
# #     #             'collapse_rl': results.get('ep_remaining_life_years'),
# #     #             'burst_rl': results.get('ip_remaining_life_years'),
# #     #             'cf_bottom_rl': results.get('min_rl_cf_bottom_years'),
# #     #             'cf_top_rl': results.get('min_rl_cf_top_years'),
# #     #             'min_rl': min(filter(None, [
# #     #                 results.get('ep_remaining_life_years'),
# #     #                 results.get('ip_remaining_life_years'),
# #     #                 results.get('min_rl_cf_bottom_years'),
# #     #                 results.get('min_rl_cf_top_years')
# #     #             ]), default=None)
# #     #         }
            
# #     #         # Update item
# #     #         with self.db.get_connection() as conn:
# #     #             conn.execute("""
# #     #                 UPDATE batch_items 
# #     #                 SET status = 'complete',
# #     #                     last_analysis_id = ?,
# #     #                     results_summary = ?,
# #     #                     completed_at = CURRENT_TIMESTAMP
# #     #                 WHERE id = ?
# #     #             """, (analysis_id, json.dumps(summary), item_id))
# #     #             conn.commit()
            
# #     #         logger.info(f"Completed batch item {item_id}: analysis {analysis_id}")
# #     #         return analysis_id, results
            
# #     #     except Exception as e:
# #     #         # Update item with error
# #     #         with self.db.get_connection() as conn:
# #     #             conn.execute("""
# #     #                 UPDATE batch_items 
# #     #                 SET status = 'error',
# #     #                     error_message = ?
# #     #                 WHERE id = ?
# #     #             """, (str(e), item_id))
# #     #             conn.commit()
            
# #     #         logger.error(f"Failed to process item {item_id}: {str(e)}")
# #     #         raise



# #     # def process_batch_item(self, batch_id: str, item_id: str, 
# #     #                     inputs: Dict = None) -> Tuple[str, Dict]:
# #     #     """Process a single batch item."""
        
# #     #     # Get item details
# #     #     with self.db.get_connection() as conn:
# #     #         item = conn.execute("""
# #     #             SELECT * FROM batch_items WHERE id = ? AND batch_session_id = ?
# #     #         """, (item_id, batch_id)).fetchone()
        
# #     #     if not item:
# #     #         raise ValueError(f"Item {item_id} not found in batch {batch_id}")
        
# #     #     # Get preset inputs (passed inputs override preset)
# #     #     preset_name = item['preset_name'] or 'default'
# #     #     preset_inputs = self.get_preset(batch_id, preset_name) or {}
        
# #     #     # Override with any passed inputs
# #     #     if inputs:
# #     #         preset_inputs.update(inputs)
        
# #     #     # Get grid data
# #     #     dataset = self.datasets.get(item['dataset_id'])
# #     #     grid_data = dataset.df.iloc[:, 1:].values.tolist()
        
# #     #     # Calculate ALL derived fields to get complete inputs
# #     #     complete_inputs = self._prepare_complete_inputs(preset_inputs, grid_data)
        
# #     #     try:
# #     #         # Run analysis with COMPLETE inputs
# #     #         analysis_id, results = self.analysis_service.run_analysis(
# #     #             analysis_type='corrosion_lml',
# #     #             session_id=None,  # No session for batch
# #     #             dataset_id=item['dataset_id'],
# #     #             inputs=complete_inputs,  # Pass complete inputs with all calculated fields
# #     #             grid_data=grid_data,
# #     #         )
            
# #     #         # Extract summary
# #     #         summary = {
# #     #             'collapse_rl': results.get('ep_remaining_life_years'),
# #     #             'burst_rl': results.get('ip_remaining_life_years'),
# #     #             'cf_bottom_rl': results.get('min_rl_cf_bottom_years'),
# #     #             'cf_top_rl': results.get('min_rl_cf_top_years'),
# #     #             'min_rl': min(filter(None, [
# #     #                 results.get('ep_remaining_life_years'),
# #     #                 results.get('ip_remaining_life_years'),
# #     #                 results.get('min_rl_cf_bottom_years'),
# #     #                 results.get('min_rl_cf_top_years')
# #     #             ]), default=None)
# #     #         }
            
# #     #         # Update item
# #     #         with self.db.get_connection() as conn:
# #     #             conn.execute("""
# #     #                 UPDATE batch_items 
# #     #                 SET status = 'complete',
# #     #                     last_analysis_id = ?,
# #     #                     results_summary = ?,
# #     #                     completed_at = CURRENT_TIMESTAMP
# #     #                 WHERE id = ?
# #     #             """, (analysis_id, json.dumps(summary), item_id))
# #     #             conn.commit()
            
# #     #         logger.info(f"Completed batch item {item_id}: analysis {analysis_id}")
# #     #         return analysis_id, results
            
# #     #     except Exception as e:
# #     #         # Update item with error
# #     #         with self.db.get_connection() as conn:
# #     #             conn.execute("""
# #     #                 UPDATE batch_items 
# #     #                 SET status = 'error',
# #     #                     error_message = ?
# #     #                 WHERE id = ?
# #     #             """, (str(e), item_id))
# #     #             conn.commit()
            
# #     #         logger.error(f"Failed to process item {item_id}: {str(e)}")
# #     #         raise
    

# #     # def open_batch_item_in_session(self, batch_id: str, item_id: str) -> str:
# #     #     """Create OR reuse a session for viewing/editing a batch item."""
        
# #     #     # Check if a session already exists for this batch item
# #     #     with self.db.get_connection() as conn:
# #     #         existing = conn.execute("""
# #     #             SELECT id FROM sessions 
# #     #             WHERE source_batch_item_id = ?
# #     #             ORDER BY created_at DESC
# #     #             LIMIT 1
# #     #         """, (item_id,)).fetchone()
            
# #     #         if existing:
# #     #             # Reuse existing session
# #     #             logger.info(f"Reusing existing session {existing['id']} for batch item {item_id}")
# #     #             return existing['id']
        
# #     #     # Get item details
# #     #     with self.db.get_connection() as conn:
# #     #         item = conn.execute("""
# #     #             SELECT * FROM batch_items 
# #     #             WHERE id = ? AND batch_session_id = ?
# #     #         """, (item_id, batch_id)).fetchone()
        
# #     #     if not item:
# #     #         raise ValueError(f"Item {item_id} not found")
        
# #     #     # Create new session only if one doesn't exist
# #     #     session_id = self.session_service.create_session(
# #     #         session_type='single',
# #     #         name=f"Batch: {item['filename']}"
# #     #     )
        
# #     #     # Link to dataset and batch
# #     #     with self.db.get_connection() as conn:
# #     #         conn.execute("""
# #     #             UPDATE sessions 
# #     #             SET dataset_id = ?,
# #     #                 source_batch_item_id = ?
# #     #             WHERE id = ?
# #     #         """, (item['dataset_id'], item_id, session_id))
# #     #         conn.commit()
        
# #     #     # Copy results if they exist
# #     #     if item['last_analysis_id']:
# #     #         analysis = self.analysis_service.get_analysis(item['last_analysis_id'])
# #     #         if analysis and analysis.get('results'):
# #     #             # Get grid hash
# #     #             dataset = self.datasets.get(item['dataset_id'])
                
# #     #             self.session_service.update_results(
# #     #                 session_id=session_id,
# #     #                 results=analysis['results'],
# #     #                 grid_hash=dataset.grid_hash
# #     #             )
        
# #     #     logger.info(f"Created new session {session_id} for batch item {item_id}")
# #     #     return session_id

# #     # app/services/batch_service.py
# #     # def open_batch_item_in_session(self, batch_id: str, item_id: str) -> str:
# #     #     """Create OR reuse a session for viewing/editing a batch item."""
        
# #     #     # Check if a session already exists
# #     #     with self.db.get_connection() as conn:
# #     #         existing = conn.execute("""
# #     #             SELECT id FROM sessions 
# #     #             WHERE source_batch_item_id = ?
# #     #             ORDER BY created_at DESC
# #     #             LIMIT 1
# #     #         """, (item_id,)).fetchone()
            
# #     #         if existing:
# #     #             # Reuse but UPDATE with latest analysis data
# #     #             session_id = existing['id']
                
# #     #             # Get item and its last analysis
# #     #             item = conn.execute("""
# #     #                 SELECT * FROM batch_items 
# #     #                 WHERE id = ? AND batch_session_id = ?
# #     #             """, (item_id, batch_id)).fetchone()
                
# #     #             if item and item['last_analysis_id']:
# #     #                 analysis = self.analysis_service.get_analysis(item['last_analysis_id'])
# #     #                 if analysis:
# #     #                     # Update session with BOTH inputs and results from analysis
# #     #                     conn.execute("""
# #     #                         UPDATE sessions 
# #     #                         SET current_inputs = ?,
# #     #                             current_results = ?,
# #     #                             grid_hash = ?,
# #     #                             updated_at = CURRENT_TIMESTAMP
# #     #                         WHERE id = ?
# #     #                     """, (
# #     #                         json.dumps(analysis.get('inputs')),
# #     #                         json.dumps(analysis.get('results')),
# #     #                         analysis.get('grid_hash'),
# #     #                         session_id
# #     #                     ))
# #     #                     conn.commit()
                
# #     #             logger.info(f"Reusing session {existing['id']} with updated analysis data")
# #     #             return existing['id']
        
# #     #     # Create new session
# #     #     with self.db.get_connection() as conn:
# #     #         item = conn.execute("""
# #     #             SELECT * FROM batch_items 
# #     #             WHERE id = ? AND batch_session_id = ?
# #     #         """, (item_id, batch_id)).fetchone()
        
# #     #     if not item:
# #     #         raise ValueError(f"Item {item_id} not found")
        
# #     #     # Create session
# #     #     session_id = self.session_service.create_session(
# #     #         session_type='single',
# #     #         name=f"Batch: {item['filename']}"
# #     #     )
        
# #     #     # Link to dataset and batch
# #     #     conn.execute("""
# #     #         UPDATE sessions 
# #     #         SET dataset_id = ?,
# #     #             source_batch_item_id = ?
# #     #         WHERE id = ?
# #     #     """, (item['dataset_id'], item_id, session_id))
        
# #     #     # Load BOTH inputs and results from last analysis
# #     #     if item['last_analysis_id']:
# #     #         analysis = self.analysis_service.get_analysis(item['last_analysis_id'])
# #     #         if analysis:
# #     #             # Update with COMPLETE data from analysis
# #     #             conn.execute("""
# #     #                 UPDATE sessions 
# #     #                 SET current_inputs = ?,
# #     #                     current_results = ?,
# #     #                     grid_hash = ?
# #     #                 WHERE id = ?
# #     #             """, (
# #     #                 json.dumps(analysis.get('inputs')),  # CRITICAL: Load inputs!
# #     #                 json.dumps(analysis.get('results')),
# #     #                 analysis.get('grid_hash'),
# #     #                 session_id
# #     #             ))
        
# #     #     conn.commit()
        
# #     #     logger.info(f"Created session {session_id} with analysis data")
# #     #     return session_id

# #     def open_batch_item_in_session(self, batch_id: str, item_id: str) -> str:
# #         """Create OR reuse a session for viewing/editing a batch item.
# #         Returns session_id."""
        
# #         # Check if a session already exists
# #         with self.db.get_connection() as conn:
# #             existing = conn.execute("""
# #                 SELECT id FROM sessions 
# #                 WHERE source_batch_item_id = ?
# #                 ORDER BY created_at DESC
# #                 LIMIT 1
# #             """, (item_id,)).fetchone()
            
# #             if existing:
# #                 session_id = existing['id']
                
# #                 # Get item and its last analysis
# #                 item = conn.execute("""
# #                     SELECT * FROM batch_items 
# #                     WHERE id = ? AND batch_session_id = ?
# #                 """, (item_id, batch_id)).fetchone()
                
# #                 if item:
# #                     item = dict(item)  # Convert to dict
                    
# #                     # CRITICAL: Update session with dataset_id and latest data
# #                     if item.get('last_analysis_id'):
# #                         analysis = self.analysis_service.get_analysis(item['last_analysis_id'])
# #                         if analysis:
# #                             # Update session with COMPLETE data including dataset_id
# #                             conn.execute("""
# #                                 UPDATE sessions 
# #                                 SET dataset_id = ?,
# #                                     current_inputs = ?,
# #                                     current_results = ?,
# #                                     grid_hash = ?,
# #                                     updated_at = CURRENT_TIMESTAMP
# #                                 WHERE id = ?
# #                             """, (
# #                                 item['dataset_id'],  # IMPORTANT: Set dataset_id
# #                                 json.dumps(analysis.get('inputs', {})),
# #                                 json.dumps(analysis.get('results', {})),
# #                                 analysis.get('grid_hash'),
# #                                 session_id
# #                             ))
# #                     else:
# #                         # Even if no analysis, still update dataset_id
# #                         conn.execute("""
# #                             UPDATE sessions 
# #                             SET dataset_id = ?,
# #                                 updated_at = CURRENT_TIMESTAMP
# #                             WHERE id = ?
# #                         """, (
# #                             item['dataset_id'],
# #                             session_id
# #                         ))
                    
# #                     conn.commit()
                
# #                 logger.info(f"Reusing session {session_id} with updated analysis data")
# #                 return session_id
        
# #         # Create new session if none exists
# #         with self.db.get_connection() as conn:
# #             item = conn.execute("""
# #                 SELECT bi.*, bs.name as batch_name 
# #                 FROM batch_items bi
# #                 JOIN batch_sessions bs ON bi.batch_session_id = bs.id
# #                 WHERE bi.id = ? AND bi.batch_session_id = ?
# #             """, (item_id, batch_id)).fetchone()
        
# #         if not item:
# #             raise ValueError(f"Item {item_id} not found")
        
# #         item = dict(item)  # Convert to dict
        
# #         # Get inputs from last analysis or preset
# #         initial_inputs = None
# #         initial_results = None
# #         initial_grid_hash = None
        
# #         if item.get('last_analysis_id'):
# #             analysis = self.analysis_service.get_analysis(item['last_analysis_id'])
# #             if analysis:
# #                 initial_inputs = analysis.get('inputs')
# #                 initial_results = analysis.get('results')
# #                 initial_grid_hash = analysis.get('grid_hash')
        
# #         if not initial_inputs:
# #             # Get from preset
# #             preset_name = item.get('preset_name', 'default')
# #             initial_inputs = self.get_preset(batch_id, preset_name)
        
# #         # Create session with proper dataset_id
# #         session_id = self.session_service.create_session(
# #             session_type='single',
# #             name=f"{item['batch_name']}: {item['filename']}",
# #             dataset_id=item['dataset_id'],  # IMPORTANT: Set dataset_id
# #             description=f"Batch item from {item['batch_name']}",
# #             default_inputs=initial_inputs
# #         )
        
# #         # Link to batch item and set initial data
# #         with self.db.get_connection() as conn:
# #             # Update with batch item link
# #             conn.execute("""
# #                 UPDATE sessions 
# #                 SET source_batch_item_id = ?
# #                 WHERE id = ?
# #             """, (item_id, session_id))
            
# #             # If we have analysis results, load them
# #             if initial_results:
# #                 conn.execute("""
# #                     UPDATE sessions 
# #                     SET current_inputs = ?,
# #                         current_results = ?,
# #                         grid_hash = ?
# #                     WHERE id = ?
# #                 """, (
# #                     json.dumps(initial_inputs),
# #                     json.dumps(initial_results),
# #                     initial_grid_hash,
# #                     session_id
# #                 ))
            
# #             conn.commit()
        
# #         logger.info(f"Created session {session_id} for batch item {item_id}")
# #         return session_id


# #     def process_batch_item(self, batch_id: str, item_id: str, 
# #                         inputs: Dict = None) -> Tuple[str, Dict]:
# #         """Process a single batch item."""
        
# #         # Get item details
# #         with self.db.get_connection() as conn:
# #             item = conn.execute("""
# #                 SELECT * FROM batch_items WHERE id = ? AND batch_session_id = ?
# #             """, (item_id, batch_id)).fetchone()
        
# #         if not item:
# #             raise ValueError(f"Item {item_id} not found in batch {batch_id}")
        
# #         item = dict(item)
# #         # Get inputs - start with preset, override with provided inputs
# #         preset_name = item.get('preset_name', 'default')
# #         preset_inputs = self.get_preset(batch_id, preset_name) or self._get_default_inputs()
        
# #         # Override with any provided inputs
# #         if inputs:
# #             preset_inputs.update(inputs)
        
# #         # Get grid data
# #         dataset = self.datasets.get(item['dataset_id'])
# #         grid_data = dataset.df.iloc[:, 1:].values.tolist()
        
# #         # Prepare complete inputs with all calculated fields
# #         complete_inputs = self._prepare_complete_inputs(preset_inputs, grid_data)
        
# #         try:
            
            
# #             # Run analysis with complete inputs
# #             analysis_id, results = self.analysis_service.run_analysis(
# #                 analysis_type='corrosion_lml',
# #                 session_id=None,
# #                 dataset_id=item['dataset_id'],
# #                 inputs=complete_inputs,
# #                 grid_data=grid_data,
# #                 batch_item_id=item_id  # Pass batch item ID
# #             )
            
# #             # The analysis service will handle updating the batch item
            
# #             logger.info(f"Completed batch item {item_id}: analysis {analysis_id}")
# #             return analysis_id, results
            
# #         except Exception as e:
# #             # Update item with error
# #             with self.db.get_connection() as conn:
# #                 conn.execute("""
# #                     UPDATE batch_items 
# #                     SET status = 'error',
# #                         error_message = ?
# #                     WHERE id = ?
# #                 """, (str(e), item_id))
# #                 conn.commit()
            
# #             logger.error(f"Failed to process item {item_id}: {str(e)}")
# #             raise

    
# #     def _get_default_inputs(self) -> Dict:
# #         """Get default calculation inputs."""
# #         from app.services.calc_engine import CalcInputs
# #         defaults = CalcInputs()
# #         return defaults.__dict__
    
# #     def get_batch_info_for_item(self, batch_item_id: str) -> Optional[Dict]:
# #         """Get batch information for a specific batch item."""
# #         with self.db.get_connection() as conn:
# #             result = conn.execute("""
# #                 SELECT bi.*, bs.name as batch_name, bs.id as batch_session_id
# #                 FROM batch_items bi
# #                 JOIN batch_sessions bs ON bi.batch_session_id = bs.id
# #                 WHERE bi.id = ?
# #             """, (batch_item_id,)).fetchone()
        
# #         return dict(result) if result else None

# #     # def update_batch_item_results(self, batch_item_id: str, results: Dict) -> None:
# #     #     """Update batch item with new calculation results."""
# #     #     summary = {
# #     #         'collapse_rl': results.get('ep_remaining_life_years'),
# #     #         'burst_rl': results.get('ip_remaining_life_years'),
# #     #         'cf_bottom_rl': results.get('min_rl_cf_bottom_years'),
# #     #         'cf_top_rl': results.get('min_rl_cf_top_years'),
# #     #         'min_rl': min(filter(None, [
# #     #             results.get('ep_remaining_life_years'),
# #     #             results.get('ip_remaining_life_years'),
# #     #             results.get('min_rl_cf_bottom_years'),
# #     #             results.get('min_rl_cf_top_years')
# #     #         ]), default=None)
# #     #     }
        
# #     #     with self.db.get_connection() as conn:
# #     #         conn.execute("""
# #     #             UPDATE batch_items 
# #     #             SET results_summary = ?,
# #     #                 status = 'complete',
# #     #                 completed_at = CURRENT_TIMESTAMP
# #     #             WHERE id = ?
# #     #         """, (json.dumps(summary), batch_item_id))
# #     #         conn.commit()

# #     def update_batch_item_results(self, batch_item_id: str, results: Dict) -> None:
# #         """Update batch item with new calculation results."""
        
# #         # Extract values
# #         collapse_rl = results.get('ep_remaining_life_years')
# #         burst_rl = results.get('ip_remaining_life_years')
# #         cf_bottom_rl = results.get('min_rl_cf_bottom_years')
# #         cf_top_rl = results.get('min_rl_cf_top_years')
        
# #         # Debug print
# #         print(f"DEBUG: Updating batch item {batch_item_id}")
# #         print(f"  collapse_rl: {collapse_rl}")
# #         print(f"  burst_rl: {burst_rl}")
# #         print(f"  cf_bottom_rl: {cf_bottom_rl}")
# #         print(f"  cf_top_rl: {cf_top_rl}")
        
# #         # Calculate min_rl - ensure we handle None and numeric values correctly
# #         values_list = [collapse_rl, burst_rl, cf_bottom_rl, cf_top_rl]
# #         numeric_values = [v for v in values_list if v is not None and not isinstance(v, bool)]
        
# #         if numeric_values:
# #             min_rl = min(numeric_values)
# #         else:
# #             min_rl = None
        
# #         print(f"  calculated min_rl: {min_rl}")
        
# #         summary = {
# #             'collapse_rl': collapse_rl,
# #             'burst_rl': burst_rl,
# #             'cf_bottom_rl': cf_bottom_rl,
# #             'cf_top_rl': cf_top_rl,
# #             'min_rl': min_rl
# #         }
        
# #         import json
# #         print(f"  summary JSON: {json.dumps(summary)}")
        
# #         with self.db.get_connection() as conn:
# #             conn.execute("""
# #                 UPDATE batch_items 
# #                 SET results_summary = ?,
# #                     status = 'complete',
# #                     completed_at = CURRENT_TIMESTAMP
# #                 WHERE id = ?
# #             """, (json.dumps(summary), batch_item_id))
# #             conn.commit()
            
# #             # Verify the update
# #             updated = conn.execute(
# #                 "SELECT results_summary FROM batch_items WHERE id = ?",
# #                 (batch_item_id,)
# #             ).fetchone()
# #             print(f"  DB verification: {updated['results_summary']}")


# #     def get_adjacent_batch_item(self, batch_session_id: str, current_item_id: str, direction: int) -> Optional[Dict]:
# #         """Get adjacent batch item (direction: -1 for prev, 1 for next)."""
# #         with self.db.get_connection() as conn:
# #             items = conn.execute("""
# #                 SELECT id, filename, created_at 
# #                 FROM batch_items 
# #                 WHERE batch_session_id = ?
# #                 ORDER BY created_at
# #             """, (batch_session_id,)).fetchall()
        
# #         current_idx = next((i for i, item in enumerate(items) 
# #                         if item['id'] == current_item_id), None)
        
# #         if current_idx is None:
# #             return None
        
# #         new_idx = current_idx + direction
# #         if 0 <= new_idx < len(items):
# #             return dict(items[new_idx])
# #         return None
    
# #     # app/services/batch_service.py - add these methods
# #     def sync_session_to_batch_item(self, session_id):
# #         """Sync changes from a session back to its batch item."""
# #         session = self.session_service.get_session(session_id)
# #         metadata = session.get('metadata', {})
        
# #         batch_id = metadata.get('batch_id')
# #         item_id = metadata.get('batch_item_id')
        
# #         if not batch_id or not item_id:
# #             return False
        
# #         # Get current inputs from session
# #         inputs = session.get('inputs', {})
        
# #         # Update the batch item's preset with new inputs
# #         item = self.get_batch_item(batch_id, item_id)
# #         if item:
# #             # Create a custom preset for this item with updated inputs
# #             custom_preset_name = f"updated_{item_id[:8]}"
# #             self.save_preset(batch_id, custom_preset_name, inputs)
# #             self.update_item_preset(batch_id, item_id, custom_preset_name)
            
# #             # If inputs changed significantly, mark as pending for re-run
# #             if item['status'] == 'complete':
# #                 self.update_item_status(batch_id, item_id, 'pending')
            
# #             return True
        
# #         return False

# #     def get_batch_item(self, batch_id, item_id):
# #         """Get a specific batch item."""
# #         batch = self.get_batch_session(batch_id)
# #         if batch:
# #             return next((i for i in batch['items'] if i['id'] == item_id), None)
# #         return None

# #     def update_item_status(self, batch_id, item_id, status):
# #         """Update the status of a batch item."""
# #         with self.db.get_connection() as conn:
# #             # Just update status without updated_at since that column doesn't exist
# #             conn.execute(
# #                 "UPDATE batch_items SET status = ? WHERE id = ?",
# #                 (status, item_id)
# #             )
# #             conn.commit()


# #     # app/services/batch_service.py
# #     def _prepare_complete_inputs(self, user_inputs: Dict, grid_data: list) -> Dict:
# #         """Prepare complete inputs with all calculated fields for calc engine."""
        
# #         # Start with defaults
# #         from app.services.calc_engine import CalcInputs
# #         result = CalcInputs().__dict__.copy()
        
# #         # Apply user inputs (overriding defaults)
# #         for key, value in user_inputs.items():
# #             if value is not None and value != '-' and value != '':
# #                 result[key] = value
        
# #         MM_PER_IN = 25.4
# #         PSI_PER_FT_MUD_PER_PPG = 0.052
# #         PSI_PER_FT_WATER = 0.445
        
# #         # 1. Reference WT = nominal * 25.4
# #         if 'nominal_wall_in' in result:
# #             result['reference_wall_thickness_mm'] = round(result['nominal_wall_in'] * MM_PER_IN, 3)
        
# #         # 2. GML ALWAYS mirrors LML
# #         if 'corrosion_rate_lml_mm_per_yr' in result:
# #             result['corrosion_rate_gml_mm_per_yr'] = result['corrosion_rate_lml_mm_per_yr']
        
# #         # 3. Calculate c_mm from grid (NOT c_factor!)
# #         if grid_data:
# #             c_value = round(self._derive_c_mm(
# #                 grid_data,
# #                 result.get('external_diameter_in', 0),
# #                 result.get('internal_diameter_in', 0),
# #                 result.get('nominal_wall_in', 0)
# #             ), 3)
# #             result['c_mm'] = c_value  # Engine expects c_mm
# #             result['c_factor'] = c_value  # UI expects c_factor
        
# #         # 4. Calculate all pressure fields
# #         if all(k in result for k in ['top_internal_pressure_psi', 'internal_mud_ppg', 'water_depth_ft']):
# #             top_internal = result.get('top_internal_pressure_psi', 0)
# #             mud_ppg = result.get('internal_mud_ppg', 0)
# #             water_depth = result.get('water_depth_ft', 0)
            
# #             result['bottom_internal_pressure_psi'] = round(
# #                 top_internal + (mud_ppg * PSI_PER_FT_MUD_PER_PPG * water_depth), 3
# #             )
# #             result['bottom_external_pressure_psi'] = round(
# #                 PSI_PER_FT_WATER * water_depth, 3
# #             )
# #             result['differential_pressure_psi'] = round(
# #                 result['bottom_internal_pressure_psi'] - result['bottom_external_pressure_psi'], 3
# #             )
        
# #         # 5. Ensure run flags are set
# #         result['run_collapse'] = result.get('run_collapse', True)
# #         result['run_burst'] = result.get('run_burst', True)
# #         result['run_cf_bottom'] = result.get('run_cf_bottom', True)
# #         result['run_cf_top'] = result.get('run_cf_top', True)
# #         result['run_cf_sensitivity'] = result.get('run_cf_sensitivity', False)
        
# #         # 6. Ensure analysis_mode is lowercase
# #         if 'mode' in result:
# #             result['analysis_mode'] = result['mode'].lower()
# #         elif 'analysis_mode' not in result:
# #             result['analysis_mode'] = 'global'
        
# #         print(f"Complete inputs prepared with c_mm={result.get('c_mm')}, "
# #             f"c_factor={result.get('c_factor')}, "
# #             f"GML={result.get('corrosion_rate_gml_mm_per_yr')}, "
# #             f"LML={result.get('corrosion_rate_lml_mm_per_yr')}")
        
# #         return result

# #     def _derive_c_mm(self, grid: list, ext_in: float, int_in: float, 
# #                     t_nom_in: float, default_bins: int = 64) -> float:
# #         """Arc length per circumferential bin at the inner wall."""
# #         import math
# #         MM_PER_IN = 25.4
        
# #         if (int_in or 0) > 0:
# #             d_in_mm = float(int_in) * MM_PER_IN
# #         else:
# #             d_in_mm = max(0.0, (float(ext_in) - 2.0 * float(t_nom_in)) * MM_PER_IN)
        
# #         if grid and len(grid) and len(grid[0]):
# #             n_rows, n_cols = len(grid), len(grid[0])
# #             N = min(n_rows, n_cols)
# #         else:
# #             N = default_bins
        
# #         if d_in_mm <= 0 or N <= 0:
# #             return 0.0
        
# #         return math.pi * d_in_mm / N
    

# #     def remove_batch_item(self, batch_id: str, item_id: str) -> None:
# #         """Remove a file from batch session."""
# #         with self.db.get_connection() as conn:
# #             # Get the dataset_id before deletion for potential cleanup
# #             item = conn.execute(
# #                 "SELECT dataset_id FROM batch_items WHERE id = ? AND batch_session_id = ?",
# #                 (item_id, batch_id)
# #             ).fetchone()
            
# #             if item:
# #                 # Delete the batch item
# #                 conn.execute(
# #                     "DELETE FROM batch_items WHERE id = ? AND batch_session_id = ?",
# #                     (item_id, batch_id)
# #                 )
# #                 conn.commit()
                
# #                 # Optional: Clean up orphaned dataset if not used elsewhere
# #                 # Check if dataset is used by any other session or batch item
# #                 dataset_id = item['dataset_id']
# #                 other_uses = conn.execute("""
# #                     SELECT COUNT(*) as count FROM (
# #                         SELECT id FROM sessions WHERE dataset_id = ?
# #                         UNION ALL
# #                         SELECT id FROM batch_items WHERE dataset_id = ? AND id != ?
# #                     ) 
# #                 """, (dataset_id, dataset_id, item_id)).fetchone()
                
# #                 if other_uses['count'] == 0:
# #                     # Dataset is orphaned, can be deleted
# #                     conn.execute("DELETE FROM datasets WHERE id = ?", (dataset_id,))
# #                     conn.commit()

# #     def delete_batch_session(self, batch_id: str) -> None:
# #         """Delete a batch session and all associated data."""
# #         with self.db.get_connection() as conn:
# #             # Delete all batch items first
# #             conn.execute("DELETE FROM batch_items WHERE batch_session_id = ?", (batch_id,))
# #             # Delete the batch session
# #             conn.execute("DELETE FROM batch_sessions WHERE id = ?", (batch_id,))
# #             conn.commit()

# #     def get_last_batch_id(self) -> str:
# #         """Get the ID of the most recently created batch."""
# #         with self.db.get_connection() as conn:
# #             result = conn.execute(
# #                 "SELECT id FROM batch_sessions ORDER BY created_at DESC LIMIT 1"
# #             ).fetchone()
# #             return result['id'] if result else None







# # app/services/batch_service.py
# from typing import Dict, List, Optional, Tuple, Any
# import uuid
# import json
# from datetime import datetime
# import logging
# import math 
# import sqlite3 

# logger = logging.getLogger(__name__)

# def filter_grid_by_minimum(grid: list, min_value: float) -> tuple:
#         """Filter grid values below minimum, replacing with None."""
#         if min_value is None or min_value <= 0:
#             return grid, 0
        
#         filtered = []
#         filtered_count = 0
        
#         for row in grid:
#             filtered_row = []
#             for val in row:
#                 if val is None:
#                     filtered_row.append(None)
#                 else:
#                     try:
#                         if float(val) < min_value:
#                             filtered_row.append(None)
#                             filtered_count += 1
#                         else:
#                             filtered_row.append(val)
#                     except (TypeError, ValueError):
#                         filtered_row.append(None)
#                         filtered_count += 1
#             filtered.append(filtered_row)
        
#         return filtered, filtered_count

# class BatchService:
#     """Service for managing batch processing operations."""
    
#     def __init__(self, db, analysis_service, session_service, datasets):
#         self.db = db
#         self.analysis_service = analysis_service
#         self.session_service = session_service
#         self.datasets = datasets
    
#     # ============= Batch Session Management =============
    
#     def create_batch_session(self, name: str = None, description: str = None) -> str:
#         """Create a new batch processing session."""
#         batch_id = str(uuid.uuid4())
        
#         if not name:
#             name = f"Batch {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        
#         with self.db.get_connection() as conn:
#             # Create batch session
#             conn.execute("""
#                 INSERT INTO batch_sessions (id, name, description, created_at)
#                 VALUES (?, ?, ?, CURRENT_TIMESTAMP)
#             """, (batch_id, name, description))
            
#             # Create default preset
#             preset_id = str(uuid.uuid4())
#             default_inputs = self._get_default_inputs()
            
#             conn.execute("""
#                 INSERT INTO batch_presets (id, batch_session_id, name, inputs, is_default)
#                 VALUES (?, ?, 'default', ?, 1)
#             """, (preset_id, batch_id, json.dumps(default_inputs)))
            
#             conn.commit()
        
#         logger.info(f"Created batch session: {batch_id}")
#         return batch_id
    
#     def list_batch_sessions(self, limit: int = 50) -> List[Dict]:
#         """List all batch sessions with summary statistics."""
#         with self.db.get_connection() as conn:
#             sessions = conn.execute("""
#                 SELECT 
#                     bs.id,
#                     bs.name,
#                     bs.description,
#                     bs.status,
#                     bs.created_at,
#                     bs.updated_at,
#                     COUNT(bi.id) as total_files,
#                     SUM(CASE WHEN bi.status = 'complete' THEN 1 ELSE 0 END) as completed,
#                     SUM(CASE WHEN bi.status = 'pending' THEN 1 ELSE 0 END) as pending,
#                     SUM(CASE WHEN bi.status = 'error' THEN 1 ELSE 0 END) as errors
#                 FROM batch_sessions bs
#                 LEFT JOIN batch_items bi ON bs.id = bi.batch_session_id
#                 GROUP BY bs.id
#                 ORDER BY bs.created_at DESC
#                 LIMIT ?
#             """, (limit,)).fetchall()
        
#         return [dict(s) for s in sessions]
    
#     def get_batch_session(self, batch_id: str, include_items: bool = True) -> Optional[Dict]:
#         """Get batch session with optional items."""
#         with self.db.get_connection() as conn:
#             # Get session
#             session = conn.execute(
#                 "SELECT * FROM batch_sessions WHERE id = ?", 
#                 (batch_id,)
#             ).fetchone()
            
#             if not session:
#                 return None
            
#             result = dict(session)
            
#             if include_items:
#                 # Get items
#                 items = conn.execute("""
#                     SELECT bi.*, a.summary as analysis_summary
#                     FROM batch_items bi
#                     LEFT JOIN analyses a ON bi.last_analysis_id = a.id
#                     WHERE bi.batch_session_id = ?
#                     ORDER BY bi.created_at
#                 """, (batch_id,)).fetchall()
                
#                 result['items'] = [dict(item) for item in items]
                
#                 # Get presets
#                 presets = conn.execute("""
#                     SELECT * FROM batch_presets
#                     WHERE batch_session_id = ?
#                 """, (batch_id,)).fetchall()
                
#                 result['presets'] = {
#                     p['name']: json.loads(p['inputs']) 
#                     for p in presets
#                 }
        
#         return result
    
#     # ============= File Management =============
    
#     # def add_files_to_batch(self, batch_id: str, files: List[Tuple[str, bytes]]) -> List[str]:
#     #     """Add multiple files to batch session."""
#     #     item_ids = []
        
#     #     for filename, content in files:
#     #         # Create dataset
#     #         dataset_id = self.datasets.save_from_bytes(
#     #             file_content=content,
#     #             filename=filename
#     #         )
            
#     #         # Add batch item
#     #         item_id = str(uuid.uuid4())
            
#     #         with self.db.get_connection() as conn:
#     #             conn.execute("""
#     #                 INSERT INTO batch_items 
#     #                 (id, batch_session_id, dataset_id, filename, created_at)
#     #                 VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
#     #             """, (item_id, batch_id, dataset_id, filename))
#     #             conn.commit()
            
#     #         item_ids.append(item_id)
#     #         logger.info(f"Added file {filename} to batch {batch_id}")
        
#     #     return item_ids

#     def add_files_to_batch(self, batch_id: str, files: list) -> list:
#         """
#         Add files with proper transaction handling.
#         Processes ONE file per call for reliability.
#         """
#         if not files:
#             return []
        
#         item_ids = []
        
#         # Process each file individually
#         for filename, content in files:
#             try:
#                 # Step 1: Create dataset (commits internally)
#                 dataset_id = self.datasets.save_from_bytes(
#                     file_content=content,
#                     filename=filename
#                 )
                
#                 # Step 2: Verify dataset was created
#                 with self.db.get_connection() as conn:
#                     ds_check = conn.execute(
#                         "SELECT id FROM datasets WHERE id = ?",
#                         (dataset_id,)
#                     ).fetchone()
                    
#                     if not ds_check:
#                         raise ValueError(f"Dataset {dataset_id} not found after creation")
                
#                 # Step 3: Create batch item in separate transaction
#                 item_id = str(uuid.uuid4())
                
#                 with self.db.get_connection() as conn:
#                     # Get default preset
#                     default_preset = self.get_preset(batch_id, 'default') or self._get_default_inputs()
                    
#                     # Insert batch item
#                     conn.execute("""
#                         INSERT INTO batch_items 
#                         (id, batch_session_id, dataset_id, filename, preset_name, status, created_at)
#                         VALUES (?, ?, ?, ?, 'default', 'pending', CURRENT_TIMESTAMP)
#                     """, (item_id, batch_id, dataset_id, filename))
                    
#                     conn.commit()
                
#                 item_ids.append(item_id)
#                 print(f"OK Batch committed 1 files")
                
#             except Exception as e:
#                 print(f"Failed to add {filename}: {e}")
#                 # Continue with other files instead of failing completely
#                 continue
        
#         return item_ids
    
#     def update_item_preset(self, batch_id: str, item_id: str, preset_name: str) -> None:
#         """Update which preset a batch item uses."""
#         with self.db.get_connection() as conn:
#             conn.execute("""
#                 UPDATE batch_items 
#                 SET preset_name = ?
#                 WHERE id = ? AND batch_session_id = ?
#             """, (preset_name, item_id, batch_id))
#             conn.commit()
    
#     # ============= Preset Management =============
#     def _sanitize_preset_inputs(self, inputs: Dict) -> Dict:
#         """Remove invalid values from preset inputs before saving."""
#         sanitized = {}
#         for key, value in inputs.items():
#             # Skip None, empty strings, and display placeholders
#             if value is None or value == '' or value == '-' or value == '-':
#                 continue
#             # Keep valid values
#             sanitized[key] = value
#         return sanitized

#     def save_preset(self, batch_id: str, preset_name: str, inputs: Dict) -> str:
#         """Save or update an input preset."""
#         preset_id = str(uuid.uuid4())
        
#         clean_inputs = self._sanitize_preset_inputs(inputs)

#         with self.db.get_connection() as conn:
#             # Check if exists
#             existing = conn.execute("""
#                 SELECT id FROM batch_presets 
#                 WHERE batch_session_id = ? AND name = ?
#             """, (batch_id, preset_name)).fetchone()
            
#             if existing:
#                 # Update existing
#                 conn.execute("""
#                     UPDATE batch_presets 
#                     SET inputs = ?
#                     WHERE batch_session_id = ? AND name = ?
#                 """, (json.dumps(clean_inputs), batch_id, preset_name))
#                 preset_id = existing['id']
#             else:
#                 # Create new
#                 conn.execute("""
#                     INSERT INTO batch_presets 
#                     (id, batch_session_id, name, inputs)
#                     VALUES (?, ?, ?, ?)
#                 """, (preset_id, batch_id, preset_name, json.dumps(inputs)))
            
#             conn.commit()
        
#         return preset_id
    
#     # def get_preset(self, batch_id: str, preset_name: str) -> Optional[Dict]:
#     #     """Get preset inputs."""
#     #     with self.db.get_connection() as conn:
#     #         preset = conn.execute("""
#     #             SELECT inputs FROM batch_presets
#     #             WHERE batch_session_id = ? AND name = ?
#     #         """, (batch_id, preset_name)).fetchone()
        
#     #     if preset:
#     #         return json.loads(preset['inputs'])
#     #     return None
#     def get_preset(self, batch_id: str, preset_name: str) -> Optional[Dict]:
#         """Get preset inputs."""
#         with self.db.get_connection() as conn:
#             preset = conn.execute("""
#                 SELECT inputs FROM batch_presets
#                 WHERE batch_session_id = ? AND name = ?
#             """, (batch_id, preset_name)).fetchone()
        
#         if preset:
#             inputs = json.loads(preset['inputs'])
#             # print(f"Retrieved preset '{preset_name}' from batch {batch_id}: {inputs}")
#             return inputs
        
#         # print(f"No preset '{preset_name}' found for batch {batch_id}")
#         return None
    
#     # ============= Processing =============
    

#     # def open_batch_item_in_session(self, batch_id: str, item_id: str) -> str:
#     #     """Create OR reuse a session for viewing/editing a batch item.
#     #     Returns session_id."""
        
#     #     # Check if a session already exists
#     #     with self.db.get_connection() as conn:
#     #         existing = conn.execute("""
#     #             SELECT id FROM sessions 
#     #             WHERE source_batch_item_id = ?
#     #             ORDER BY created_at DESC
#     #             LIMIT 1
#     #         """, (item_id,)).fetchone()
            
#     #         if existing:
#     #             session_id = existing['id']
                
#     #             # Get item and its last analysis
#     #             item = conn.execute("""
#     #                 SELECT * FROM batch_items 
#     #                 WHERE id = ? AND batch_session_id = ?
#     #             """, (item_id, batch_id)).fetchone()
                
#     #             if item:
#     #                 item = dict(item)  # Convert to dict
                    
#     #                 # CRITICAL: Update session with dataset_id and latest data
#     #                 if item.get('last_analysis_id'):
#     #                     analysis = self.analysis_service.get_analysis(item['last_analysis_id'])
#     #                     if analysis:
#     #                         # Update session with COMPLETE data including dataset_id
#     #                         conn.execute("""
#     #                             UPDATE sessions 
#     #                             SET dataset_id = ?,
#     #                                 current_inputs = ?,
#     #                                 current_results = ?,
#     #                                 grid_hash = ?,
#     #                                 updated_at = CURRENT_TIMESTAMP
#     #                             WHERE id = ?
#     #                         """, (
#     #                             item['dataset_id'],  # IMPORTANT: Set dataset_id
#     #                             json.dumps(analysis.get('inputs', {})),
#     #                             json.dumps(analysis.get('results', {})),
#     #                             analysis.get('grid_hash'),
#     #                             session_id
#     #                         ))
#     #                 else:
#     #                     # Even if no analysis, still update dataset_id
#     #                     conn.execute("""
#     #                         UPDATE sessions 
#     #                         SET dataset_id = ?,
#     #                             updated_at = CURRENT_TIMESTAMP
#     #                         WHERE id = ?
#     #                     """, (
#     #                         item['dataset_id'],
#     #                         session_id
#     #                     ))
                    
#     #                 conn.commit()
                
#     #             logger.info(f"Reusing session {session_id} with updated analysis data")
#     #             return session_id
        
#     #     # Create new session if none exists
#     #     with self.db.get_connection() as conn:
#     #         item = conn.execute("""
#     #             SELECT bi.*, bs.name as batch_name 
#     #             FROM batch_items bi
#     #             JOIN batch_sessions bs ON bi.batch_session_id = bs.id
#     #             WHERE bi.id = ? AND bi.batch_session_id = ?
#     #         """, (item_id, batch_id)).fetchone()
        
#     #     if not item:
#     #         raise ValueError(f"Item {item_id} not found")
        
#     #     item = dict(item)  # Convert to dict
        
#     #     # Get inputs from last analysis or preset
#     #     initial_inputs = None
#     #     initial_results = None
#     #     initial_grid_hash = None
        
#     #     if item.get('last_analysis_id'):
#     #         analysis = self.analysis_service.get_analysis(item['last_analysis_id'])
#     #         if analysis:
#     #             initial_inputs = analysis.get('inputs')
#     #             initial_results = analysis.get('results')
#     #             initial_grid_hash = analysis.get('grid_hash')
        
#     #     if not initial_inputs:
#     #         # Get from preset
#     #         preset_name = item.get('preset_name', 'default')
#     #         initial_inputs = self.get_preset(batch_id, preset_name)
        
#     #     # Create session with proper dataset_id
#     #     session_id = self.session_service.create_session(
#     #         session_type='single',
#     #         name=f"{item['batch_name']}: {item['filename']}",
#     #         dataset_id=item['dataset_id'],  # IMPORTANT: Set dataset_id
#     #         description=f"Batch item from {item['batch_name']}",
#     #         default_inputs=initial_inputs
#     #     )
        
#     #     # Link to batch item and set initial data
#     #     with self.db.get_connection() as conn:
#     #         # Update with batch item link
#     #         conn.execute("""
#     #             UPDATE sessions 
#     #             SET source_batch_item_id = ?
#     #             WHERE id = ?
#     #         """, (item_id, session_id))
            
#     #         # If we have analysis results, load them
#     #         if initial_results:
#     #             conn.execute("""
#     #                 UPDATE sessions 
#     #                 SET current_inputs = ?,
#     #                     current_results = ?,
#     #                     grid_hash = ?
#     #                 WHERE id = ?
#     #             """, (
#     #                 json.dumps(initial_inputs),
#     #                 json.dumps(initial_results),
#     #                 initial_grid_hash,
#     #                 session_id
#     #             ))
            
#     #         conn.commit()
        
#     #     logger.info(f"Created session {session_id} for batch item {item_id}")
#     #     return session_id

#     def open_batch_item_in_session(self, batch_id: str, item_id: str) -> str:
#         """Create OR reuse a session for viewing/editing a batch item."""
#         print(f"DEBUG: Opening batch item {item_id} in batch {batch_id}")
#         # First, get the batch item and its current preset
#         with self.db.get_connection() as conn:
#             item = conn.execute("""
#                 SELECT * FROM batch_items 
#                 WHERE id = ? AND batch_session_id = ?
#             """, (item_id, batch_id)).fetchone()
        
#         if not item:
#             raise ValueError(f"Item {item_id} not found")
        
#         item = dict(item)
        
#         # ALWAYS get current preset inputs (this is the fix!)
#         preset_name = item.get('preset_name', 'default')
#         preset_inputs = self.get_preset(batch_id, preset_name)
#         if not preset_inputs:
#             preset_inputs = self._get_default_inputs()
        
#         # Check if session exists
#         with self.db.get_connection() as conn:
#             existing = conn.execute("""
#                 SELECT id FROM sessions 
#                 WHERE source_batch_item_id = ?
#                 ORDER BY created_at DESC
#                 LIMIT 1
#             """, (item_id,)).fetchone()
            
#             if existing:
#                 session_id = existing['id']
                
#                 # CRITICAL FIX: Update with PRESET inputs, not analysis inputs
#                 conn.execute("""
#                     UPDATE sessions 
#                     SET dataset_id = ?,
#                         current_inputs = ?,  
#                         updated_at = CURRENT_TIMESTAMP
#                     WHERE id = ?
#                 """, (
#                     item['dataset_id'],
#                     json.dumps(preset_inputs),  # USE PRESET, NOT ANALYSIS!
#                     session_id
#                 ))
                
#                 # Load analysis RESULTS if available (keep results, replace inputs)
#                 if item.get('last_analysis_id'):
#                     analysis = self.analysis_service.get_analysis(item['last_analysis_id'])
#                     if analysis and analysis.get('results'):
#                         conn.execute("""
#                             UPDATE sessions 
#                             SET current_results = ?,
#                                 grid_hash = ?
#                             WHERE id = ?
#                         """, (
#                             json.dumps(analysis.get('results', {})),
#                             analysis.get('grid_hash'),
#                             session_id
#                         ))
                
#                 conn.commit()
#                 logger.info(f"Reusing session {session_id} with preset '{preset_name}'")
#                 return session_id
        
#         # Create new session if none exists
#         with self.db.get_connection() as conn:
#             batch_name = conn.execute(
#                 "SELECT name FROM batch_sessions WHERE id = ?", 
#                 (batch_id,)
#             ).fetchone()
#             batch_name = batch_name['name'] if batch_name else 'Batch'
        
#         # Create session with preset inputs
#         session_id = self.session_service.create_session(
#             session_type='single',
#             name=f"{batch_name}: {item['filename']}",
#             dataset_id=item['dataset_id'],
#             description=f"Batch item from {batch_name}",
#             default_inputs=preset_inputs  # Use preset inputs
#         )
        
#         # Link to batch item
#         with self.db.get_connection() as conn:
#             conn.execute("""
#                 UPDATE sessions 
#                 SET source_batch_item_id = ?
#                 WHERE id = ?
#             """, (item_id, session_id))
            
#             # Load analysis results if available
#             if item.get('last_analysis_id'):
#                 analysis = self.analysis_service.get_analysis(item['last_analysis_id'])
#                 if analysis and analysis.get('results'):
#                     conn.execute("""
#                         UPDATE sessions 
#                         SET current_results = ?,
#                             grid_hash = ?
#                         WHERE id = ?
#                     """, (
#                         json.dumps(analysis.get('results', {})),
#                         analysis.get('grid_hash'),
#                         session_id
#                     ))
            
#             conn.commit()
        
#         logger.info(f"Created session {session_id} for batch item {item_id}")
#         return session_id

    

#     def process_batch_item(self, batch_id: str, item_id: str, 
#                         inputs: Dict = None) -> Tuple[str, Dict]:
#         """Process a single batch item."""
        
#         # Get item details
#         with self.db.get_connection() as conn:
#             item = conn.execute("""
#                 SELECT * FROM batch_items WHERE id = ? AND batch_session_id = ?
#             """, (item_id, batch_id)).fetchone()
        
#         if not item:
#             raise ValueError(f"Item {item_id} not found in batch {batch_id}")
        
#         item = dict(item)
#         # Get inputs - start with preset, override with provided inputs
#         preset_name = item.get('preset_name', 'default')
#         preset_inputs = self.get_preset(batch_id, preset_name) or self._get_default_inputs()
        
#         # Override with any provided inputs
#         if inputs:
#             preset_inputs.update(inputs)
        
#         # Get grid data
#         dataset = self.datasets.get(item['dataset_id'])
#         grid_data = dataset.df.iloc[:, 1:].values.tolist()
        
#         # Prepare complete inputs with all calculated fields
#         complete_inputs = self._prepare_complete_inputs(preset_inputs, grid_data)
#         complete_inputs['run_cf_sensitivity'] = preset_inputs.get('run_cf_sensitivity', False)

#         min_real = complete_inputs.get('minimum_real_value_mm')
#         if min_real and min_real > 0:
#             grid_data, filtered_count = filter_grid_by_minimum(grid_data, min_real)
#             if filtered_count > 0:
#                 print(f"Batch item {item['filename']}: Filtered {filtered_count} values below {min_real:.3f} mm")
                
#         run_analyses = {
#             'collapse': complete_inputs.get('run_collapse', True),
#             'burst': complete_inputs.get('run_burst', True),
#             'cf_bottom': complete_inputs.get('run_cf_bottom', True),
#             'cf_top': complete_inputs.get('run_cf_top', True)
#         }
        
#         print(f"DEBUG: Batch processing with run_analyses: {run_analyses}")
#         print(f"DEBUG: run_cf_sensitivity: {complete_inputs.get('run_cf_sensitivity')}")

#         try:
            
            
#             # Run analysis with complete inputs
#             analysis_id, results = self.analysis_service.run_analysis(
#                 analysis_type='corrosion_lml',
#                 session_id=None,
#                 dataset_id=item['dataset_id'],
#                 inputs=complete_inputs,
#                 grid_data=grid_data,
#                 batch_item_id=item_id,  # Pass batch item ID
#                 run_analyses=run_analyses
#             )
            
#             # The analysis service will handle updating the batch item
            
#             logger.info(f"Completed batch item {item_id}: analysis {analysis_id}")
#             return analysis_id, results
            
#         except Exception as e:
#             # Update item with error
#             with self.db.get_connection() as conn:
#                 conn.execute("""
#                     UPDATE batch_items 
#                     SET status = 'error',
#                         error_message = ?
#                     WHERE id = ?
#                 """, (str(e), item_id))
#                 conn.commit()
            
#             logger.error(f"Failed to process item {item_id}: {str(e)}")
#             raise

    
#     def _get_default_inputs(self) -> Dict:
#         """Get default calculation inputs."""
#         from app.services.calc_engine import CalcInputs
#         defaults = CalcInputs()
#         return defaults.__dict__
    
#     def get_batch_info_for_item(self, batch_item_id: str) -> Optional[Dict]:
#         """Get batch information for a specific batch item."""
#         with self.db.get_connection() as conn:
#             result = conn.execute("""
#                 SELECT bi.*, bs.name as batch_name, bs.id as batch_session_id
#                 FROM batch_items bi
#                 JOIN batch_sessions bs ON bi.batch_session_id = bs.id
#                 WHERE bi.id = ?
#             """, (batch_item_id,)).fetchone()
        
#         return dict(result) if result else None

#     def update_batch_item_results(self, batch_item_id: str, results: Dict) -> None:
#         """Update batch item with new calculation results."""
        
#         # Extract values
#         collapse_rl = results.get('ep_remaining_life_years')
#         burst_rl = results.get('ip_remaining_life_years')
#         cf_bottom_rl = results.get('min_rl_cf_bottom_years')
#         cf_top_rl = results.get('min_rl_cf_top_years')
        
#         cf_bottom_sens_rl = results.get('min_rl_cf_bottom_sens_years')
#         cf_top_sens_rl = results.get('min_rl_cf_top_sens_years')

#         # These would come from the window results if sensitivity was run
#         if 'windows' in results:
#             for analysis_type in ['cf_bottom', 'cf_top']:
#                 if analysis_type in results['windows']:
#                     windows = results['windows'][analysis_type]
#                     sens_values = []
                    
#                     for window in windows:
#                         if window.get('sensitivity'):
#                             sens = window['sensitivity']
#                             if isinstance(sens, dict) and 'critical_remaining_life' in sens:
#                                 sens_values.append(sens['critical_remaining_life'])
#                             elif hasattr(sens, 'critical_remaining_life'):
#                                 sens_values.append(sens.critical_remaining_life)
                    
#                     if sens_values:
#                         min_sens_rl = min(sens_values)
#                         if analysis_type == 'cf_bottom':
#                             cf_bottom_sens_rl = min_sens_rl
#                         else:
#                             cf_top_sens_rl = min_sens_rl
                            
#         # Debug print
#         print(f"DEBUG: Updating batch item {batch_item_id}")
#         print(f"  collapse_rl: {collapse_rl}")
#         print(f"  burst_rl: {burst_rl}")
#         print(f"  cf_bottom_rl: {cf_bottom_rl}")
#         print(f"  cf_top_rl: {cf_top_rl}")
#         print(f"  cf_bottom_sens_rl: {cf_bottom_sens_rl}")
#         print(f"  cf_top_sens_rl: {cf_top_sens_rl}")

#         # Calculate min_rl - ensure we handle None and numeric values correctly
#         values_list = [collapse_rl, burst_rl, cf_bottom_rl, cf_top_rl, cf_bottom_sens_rl, cf_top_sens_rl]
#         numeric_values = [v for v in values_list if v is not None and not isinstance(v, bool)]
        
#         if numeric_values:
#             min_rl = min(numeric_values)
#         else:
#             min_rl = None
        
#         print(f"  calculated min_rl: {min_rl}")
        
#         summary = {
#             'collapse_rl': collapse_rl,
#             'burst_rl': burst_rl,
#             'cf_bottom_rl': cf_bottom_rl,
#             'cf_top_rl': cf_top_rl,
#             'cf_bottom_sens_rl': cf_bottom_sens_rl, 
#             'cf_top_sens_rl': cf_top_sens_rl,    
#             'min_rl': min_rl
#         }
        
#         import json
#         print(f"  summary JSON: {json.dumps(summary)}")
        
#         with self.db.get_connection() as conn:
#             conn.execute("""
#                 UPDATE batch_items 
#                 SET results_summary = ?,
#                     status = 'complete',
#                     completed_at = CURRENT_TIMESTAMP
#                 WHERE id = ?
#             """, (json.dumps(summary), batch_item_id))
#             conn.commit()
            
#             # Verify the update
#             updated = conn.execute(
#                 "SELECT results_summary FROM batch_items WHERE id = ?",
#                 (batch_item_id,)
#             ).fetchone()
#             print(f"  DB verification: {updated['results_summary']}")


#     def get_adjacent_batch_item(self, batch_session_id: str, current_item_id: str, direction: int) -> Optional[Dict]:
#         """Get adjacent batch item (direction: -1 for prev, 1 for next)."""
#         with self.db.get_connection() as conn:
#             items = conn.execute("""
#                 SELECT id, filename, created_at 
#                 FROM batch_items 
#                 WHERE batch_session_id = ?
#                 ORDER BY created_at
#             """, (batch_session_id,)).fetchall()
        
#         current_idx = next((i for i, item in enumerate(items) 
#                         if item['id'] == current_item_id), None)
        
#         if current_idx is None:
#             return None
        
#         new_idx = current_idx + direction
#         if 0 <= new_idx < len(items):
#             return dict(items[new_idx])
#         return None
    
#     # app/services/batch_service.py - add these methods
#     def sync_session_to_batch_item(self, session_id):
#         """Sync changes from a session back to its batch item."""
#         session = self.session_service.get_session(session_id)
#         metadata = session.get('metadata', {})
        
#         batch_id = metadata.get('batch_id')
#         item_id = metadata.get('batch_item_id')
        
#         if not batch_id or not item_id:
#             return False
        
#         # Get current inputs from session
#         inputs = session.get('inputs', {})
        
#         # Update the batch item's preset with new inputs
#         item = self.get_batch_item(batch_id, item_id)
#         if item:
#             # Create a custom preset for this item with updated inputs
#             custom_preset_name = f"updated_{item_id[:8]}"
#             self.save_preset(batch_id, custom_preset_name, inputs)
#             self.update_item_preset(batch_id, item_id, custom_preset_name)
            
#             # If inputs changed significantly, mark as pending for re-run
#             if item['status'] == 'complete':
#                 self.update_item_status(batch_id, item_id, 'pending')
            
#             return True
        
#         return False

#     def get_batch_item(self, batch_id, item_id):
#         """Get a specific batch item."""
#         batch = self.get_batch_session(batch_id)
#         if batch:
#             return next((i for i in batch['items'] if i['id'] == item_id), None)
#         return None

#     def update_item_status(self, batch_id, item_id, status):
#         """Update the status of a batch item."""
#         with self.db.get_connection() as conn:
#             # Just update status without updated_at since that column doesn't exist
#             conn.execute(
#                 "UPDATE batch_items SET status = ? WHERE id = ?",
#                 (status, item_id)
#             )
#             conn.commit()


#     # app/services/batch_service.py
#     def _prepare_complete_inputs(self, user_inputs: Dict, grid_data: list) -> Dict:
#         """Prepare complete inputs with all calculated fields for calc engine."""
        
#         # Start with defaults
#         from app.services.calc_engine import CalcInputs
#         result = CalcInputs().__dict__.copy()
        
#         # Apply user inputs (overriding defaults)
#         for key, value in user_inputs.items():
#             if value is not None and value != '-' and value != '':
#                 result[key] = value
        
#         MM_PER_IN = 25.4
#         PSI_PER_FT_MUD_PER_PPG = 0.052
#         PSI_PER_FT_WATER = 0.445
        
#         # 1. Reference WT = nominal * 25.4
#         if 'nominal_wall_in' in result:
#             result['reference_wall_thickness_mm'] = round(result['nominal_wall_in'] * MM_PER_IN, 3)
        
#         # 2. GML ALWAYS mirrors LML
#         if 'corrosion_rate_lml_mm_per_yr' in result:
#             result['corrosion_rate_gml_mm_per_yr'] = result['corrosion_rate_lml_mm_per_yr']
        
#         # 3. Calculate c_mm from grid (NOT c_factor!)
#         if grid_data:
#             c_value = round(self._derive_c_mm(
#                 grid_data,
#                 result.get('external_diameter_in', 0),
#                 result.get('internal_diameter_in', 0),
#                 result.get('nominal_wall_in', 0)
#             ), 3)
#             result['c_mm'] = c_value  # Engine expects c_mm
#             result['c_factor'] = c_value  # UI expects c_factor
        
#         # 4. Calculate all pressure fields
#         if all(k in result for k in ['top_internal_pressure_psi', 'internal_mud_ppg', 'water_depth_ft']):
#             top_internal = result.get('top_internal_pressure_psi', 0)
#             mud_ppg = result.get('internal_mud_ppg', 0)
#             water_depth = result.get('water_depth_ft', 0)
            
#             result['bottom_internal_pressure_psi'] = round(
#                 top_internal + (mud_ppg * PSI_PER_FT_MUD_PER_PPG * water_depth), 3
#             )
#             result['bottom_external_pressure_psi'] = round(
#                 PSI_PER_FT_WATER * water_depth, 3
#             )
#             result['differential_pressure_psi'] = round(
#                 result['bottom_internal_pressure_psi'] - result['bottom_external_pressure_psi'], 3
#             )
        
#         # 5. Ensure run flags are set
#         result['run_collapse'] = result.get('run_collapse', True)
#         result['run_burst'] = result.get('run_burst', True)
#         result['run_cf_bottom'] = result.get('run_cf_bottom', True)
#         result['run_cf_top'] = result.get('run_cf_top', True)
#         result['run_cf_sensitivity'] = result.get('run_cf_sensitivity', False)
        
#         # 6. Ensure analysis_mode is lowercase
#         if 'mode' in result:
#             result['analysis_mode'] = result['mode'].lower()
#         elif 'analysis_mode' not in result:
#             result['analysis_mode'] = 'global'
        
#         print(f"Complete inputs prepared with c_mm={result.get('c_mm')}, "
#             f"c_factor={result.get('c_factor')}, "
#             f"GML={result.get('corrosion_rate_gml_mm_per_yr')}, "
#             f"LML={result.get('corrosion_rate_lml_mm_per_yr')}")
        
#         return result

#     def _derive_c_mm(self, grid: list, ext_in: float, int_in: float, 
#                     t_nom_in: float, default_bins: int = 64) -> float:
#         """Arc length per circumferential bin at the inner wall."""
#         import math
#         MM_PER_IN = 25.4
        
#         if (int_in or 0) > 0:
#             d_in_mm = float(int_in) * MM_PER_IN
#         else:
#             d_in_mm = max(0.0, (float(ext_in) - 2.0 * float(t_nom_in)) * MM_PER_IN)
        
#         if grid and len(grid) and len(grid[0]):
#             n_rows, n_cols = len(grid), len(grid[0])
#             N = min(n_rows, n_cols)
#         else:
#             N = default_bins
        
#         if d_in_mm <= 0 or N <= 0:
#             return 0.0
        
#         return math.pi * d_in_mm / N
    

#     # def remove_batch_item(self, batch_id: str, item_id: str) -> None:
#     #     """Remove a file from batch session."""
#     #     with self.db.get_connection() as conn:
#     #         # Get the dataset_id before deletion for potential cleanup
#     #         item = conn.execute(
#     #             "SELECT dataset_id FROM batch_items WHERE id = ? AND batch_session_id = ?",
#     #             (item_id, batch_id)
#     #         ).fetchone()
            
#     #         if item:
#     #             # Delete the batch item
#     #             conn.execute(
#     #                 "DELETE FROM batch_items WHERE id = ? AND batch_session_id = ?",
#     #                 (item_id, batch_id)
#     #             )
#     #             conn.commit()
                
#     #             # Optional: Clean up orphaned dataset if not used elsewhere
#     #             # Check if dataset is used by any other session or batch item
#     #             dataset_id = item['dataset_id']
#     #             other_uses = conn.execute("""
#     #                 SELECT COUNT(*) as count FROM (
#     #                     SELECT id FROM sessions WHERE dataset_id = ?
#     #                     UNION ALL
#     #                     SELECT id FROM batch_items WHERE dataset_id = ? AND id != ?
#     #                 ) 
#     #             """, (dataset_id, dataset_id, item_id)).fetchone()
                
#     #             if other_uses['count'] == 0:
#     #                 # Dataset is orphaned, can be deleted
#     #                 conn.execute("DELETE FROM datasets WHERE id = ?", (dataset_id,))
#     #                 conn.commit()

#     def remove_batch_item(self, batch_id: str, item_id: str) -> None:
#         """Remove a file from batch session and clean up all associated files."""
#         from pathlib import Path
#         import shutil
        
#         with self.db.get_connection() as conn:
#             # Get the dataset_id and analysis_id before deletion
#             item = conn.execute(
#                 "SELECT dataset_id, last_analysis_id FROM batch_items WHERE id = ? AND batch_session_id = ?",
#                 (item_id, batch_id)
#             ).fetchone()
            
#             if not item:
#                 return
            
#             dataset_id = item['dataset_id']
#             analysis_id = item['last_analysis_id']
            
#             # ✅ Delete analysis using analysis service (handles Parquet cleanup)
#             if analysis_id:
#                 try:
#                     self.analysis_service._delete_analysis(analysis_id, conn)
#                     logger.info(f"Deleted analysis {analysis_id} and its files")
#                 except Exception as e:
#                     logger.warning(f"Failed to delete analysis: {e}")
            
#             # Delete sessions linked to this batch item
#             conn.execute("DELETE FROM sessions WHERE source_batch_item_id = ?", (item_id,))
            
#             # Delete the batch item
#             conn.execute(
#                 "DELETE FROM batch_items WHERE id = ? AND batch_session_id = ?",
#                 (item_id, batch_id)
#             )
#             conn.commit()
            
#             # Check if dataset is orphaned
#             other_uses = conn.execute("""
#                 SELECT COUNT(*) as count FROM (
#                     SELECT id FROM sessions WHERE dataset_id = ?
#                     UNION ALL
#                     SELECT id FROM batch_items WHERE dataset_id = ?
#                     UNION ALL
#                     SELECT id FROM analyses WHERE dataset_id = ?
#                 ) 
#             """, (dataset_id, dataset_id, dataset_id)).fetchone()
            
#             if other_uses['count'] == 0:
#                 logger.info(f"Cleaning up orphaned dataset {dataset_id}")
                
#                 # ✅ Delete dataset Parquet files from disk
#                 dataset_path = Path(f'data/datasets/{dataset_id}')
#                 if dataset_path.exists():
#                     try:
#                         shutil.rmtree(dataset_path)
#                         logger.info(f"Deleted dataset files: {dataset_path}")
#                     except Exception as e:
#                         logger.error(f"Failed to delete dataset files: {e}")
                
#                 # Delete from database
#                 try:
#                     conn.execute("DELETE FROM datasets WHERE id = ?", (dataset_id,))
#                     conn.commit()
#                 except sqlite3.IntegrityError as e:
#                     logger.warning(f"Could not delete dataset: {e}")
#                     conn.rollback()
                
#                 # Remove from cache
#                 if dataset_id in self.datasets.cache:
#                     del self.datasets.cache[dataset_id]

#     # def delete_batch_session(self, batch_id: str) -> None:
#     #     """Delete a batch session and all associated data."""
#     #     with self.db.get_connection() as conn:
#     #         # Delete all batch items first
#     #         conn.execute("DELETE FROM batch_items WHERE batch_session_id = ?", (batch_id,))
#     #         # Delete the batch session
#     #         conn.execute("DELETE FROM batch_sessions WHERE id = ?", (batch_id,))
#     #         conn.commit()

#     def delete_batch_session(self, batch_id: str) -> None:
#         """Delete a batch session and all associated data, including all files."""
#         from pathlib import Path
#         import shutil
        
#         with self.db.get_connection() as conn:
#             # Step 1: Get all items and their data
#             items = conn.execute(
#                 "SELECT id, dataset_id, last_analysis_id FROM batch_items WHERE batch_session_id = ?", 
#                 (batch_id,)
#             ).fetchall()
            
#             dataset_ids = [item['dataset_id'] for item in items]
#             analysis_ids = [item['last_analysis_id'] for item in items if item['last_analysis_id']]
#             item_ids = [item['id'] for item in items]
            
#             # Step 2: Break circular reference
#             conn.execute(
#                 "UPDATE batch_items SET last_analysis_id = NULL WHERE batch_session_id = ?",
#                 (batch_id,)
#             )
#             conn.commit()
            
#             # ✅ Step 3: Delete analyses using analysis service (handles Parquet cleanup)
#             for analysis_id in analysis_ids:
#                 try:
#                     self.analysis_service._delete_analysis(analysis_id, conn)
#                     logger.info(f"Deleted analysis {analysis_id} and its files")
#                 except Exception as e:
#                     logger.warning(f"Failed to delete analysis {analysis_id}: {e}")
            
#             conn.commit()
            
#             # Step 4: Delete sessions linked to batch items
#             for item_id in item_ids:
#                 try:
#                     conn.execute("DELETE FROM sessions WHERE source_batch_item_id = ?", (item_id,))
#                 except Exception as e:
#                     logger.warning(f"Failed to delete sessions for item {item_id}: {e}")
            
#             conn.commit()
            
#             # Step 5: Delete batch presets
#             conn.execute("DELETE FROM batch_presets WHERE batch_session_id = ?", (batch_id,))
            
#             # Step 6: Delete batch items
#             conn.execute("DELETE FROM batch_items WHERE batch_session_id = ?", (batch_id,))
            
#             # Step 7: Delete batch session
#             conn.execute("DELETE FROM batch_sessions WHERE id = ?", (batch_id,))
            
#             conn.commit()
            
#             # Step 8: Clean up orphaned datasets
#             for dataset_id in dataset_ids:
#                 other_uses = conn.execute("""
#                     SELECT COUNT(*) as count FROM (
#                         SELECT id FROM sessions WHERE dataset_id = ?
#                         UNION ALL
#                         SELECT id FROM batch_items WHERE dataset_id = ?
#                         UNION ALL
#                         SELECT id FROM analyses WHERE dataset_id = ?
#                     ) 
#                 """, (dataset_id, dataset_id, dataset_id)).fetchone()
                
#                 if other_uses['count'] == 0:
#                     logger.info(f"Cleaning up orphaned dataset {dataset_id}")
                    
#                     # ✅ Delete dataset Parquet files from disk
#                     dataset_path = Path(f'data/datasets/{dataset_id}')
#                     if dataset_path.exists():
#                         try:
#                             shutil.rmtree(dataset_path)
#                             logger.info(f"Deleted dataset files: {dataset_path}")
#                         except Exception as e:
#                             logger.error(f"Failed to delete dataset files: {e}")
                    
#                     # Delete from database
#                     try:
#                         conn.execute("DELETE FROM datasets WHERE id = ?", (dataset_id,))
#                         conn.commit()
#                     except sqlite3.IntegrityError as e:
#                         logger.warning(f"Could not delete dataset {dataset_id}: {e}")
#                         conn.rollback()
                    
#                     # Remove from cache
#                     if dataset_id in self.datasets.cache:
#                         del self.datasets.cache[dataset_id]
            
#             logger.info(f"Successfully deleted batch session {batch_id}")

#     def get_last_batch_id(self) -> str:
#         """Get the ID of the most recently created batch."""
#         with self.db.get_connection() as conn:
#             result = conn.execute(
#                 "SELECT id FROM batch_sessions ORDER BY created_at DESC LIMIT 1"
#             ).fetchone()
#             return result['id'] if result else None
        

#     def is_item_compressed(self, batch_id: str, item_id: str) -> bool:
#         """Check if item is already compressed."""
#         with self.db.get_connection() as conn:
#             result = conn.execute("""
#                 SELECT is_compressed FROM batch_items 
#                 WHERE batch_session_id = ? AND id = ?
#             """, (batch_id, item_id)).fetchone()  # ✅ Changed batch_id to batch_session_id
#             return bool(result and result['is_compressed'])

#     def mark_item_compressed(self, batch_id: str, item_id: str, 
#                             original_size: str, compressed_size: str):
#         """Mark an item as compressed."""
#         with self.db.get_connection() as conn:
#             conn.execute("""
#                 UPDATE batch_items 
#                 SET is_compressed = 1,
#                     compressed_at = CURRENT_TIMESTAMP,
#                     original_grid_size = ?,
#                     compressed_grid_size = ?
#                 WHERE batch_session_id = ? AND id = ?
#             """, (original_size, compressed_size, batch_id, item_id))




































# # app/services/batch_service.py
# from typing import Dict, List, Optional, Tuple, Any
# import uuid
# import json
# from datetime import datetime
# import logging
# import math 

# logger = logging.getLogger(__name__)

# class BatchService:
#     """Service for managing batch processing operations."""
    
#     def __init__(self, db, analysis_service, session_service, datasets):
#         self.db = db
#         self.analysis_service = analysis_service
#         self.session_service = session_service
#         self.datasets = datasets
    
#     # ============= Batch Session Management =============
    
#     def create_batch_session(self, name: str = None, description: str = None) -> str:
#         """Create a new batch processing session."""
#         batch_id = str(uuid.uuid4())
        
#         if not name:
#             name = f"Batch {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        
#         with self.db.get_connection() as conn:
#             # Create batch session
#             conn.execute("""
#                 INSERT INTO batch_sessions (id, name, description, created_at)
#                 VALUES (?, ?, ?, CURRENT_TIMESTAMP)
#             """, (batch_id, name, description))
            
#             # Create default preset
#             preset_id = str(uuid.uuid4())
#             default_inputs = self._get_default_inputs()
            
#             conn.execute("""
#                 INSERT INTO batch_presets (id, batch_session_id, name, inputs, is_default)
#                 VALUES (?, ?, 'default', ?, 1)
#             """, (preset_id, batch_id, json.dumps(default_inputs)))
            
#             conn.commit()
        
#         logger.info(f"Created batch session: {batch_id}")
#         return batch_id
    
#     def list_batch_sessions(self, limit: int = 50) -> List[Dict]:
#         """List all batch sessions with summary statistics."""
#         with self.db.get_connection() as conn:
#             sessions = conn.execute("""
#                 SELECT 
#                     bs.id,
#                     bs.name,
#                     bs.description,
#                     bs.status,
#                     bs.created_at,
#                     bs.updated_at,
#                     COUNT(bi.id) as total_files,
#                     SUM(CASE WHEN bi.status = 'complete' THEN 1 ELSE 0 END) as completed,
#                     SUM(CASE WHEN bi.status = 'pending' THEN 1 ELSE 0 END) as pending,
#                     SUM(CASE WHEN bi.status = 'error' THEN 1 ELSE 0 END) as errors
#                 FROM batch_sessions bs
#                 LEFT JOIN batch_items bi ON bs.id = bi.batch_session_id
#                 GROUP BY bs.id
#                 ORDER BY bs.created_at DESC
#                 LIMIT ?
#             """, (limit,)).fetchall()
        
#         return [dict(s) for s in sessions]
    
#     def get_batch_session(self, batch_id: str, include_items: bool = True) -> Optional[Dict]:
#         """Get batch session with optional items."""
#         with self.db.get_connection() as conn:
#             # Get session
#             session = conn.execute(
#                 "SELECT * FROM batch_sessions WHERE id = ?", 
#                 (batch_id,)
#             ).fetchone()
            
#             if not session:
#                 return None
            
#             result = dict(session)
            
#             if include_items:
#                 # Get items
#                 items = conn.execute("""
#                     SELECT bi.*, a.summary as analysis_summary
#                     FROM batch_items bi
#                     LEFT JOIN analyses a ON bi.last_analysis_id = a.id
#                     WHERE bi.batch_session_id = ?
#                     ORDER BY bi.created_at
#                 """, (batch_id,)).fetchall()
                
#                 result['items'] = [dict(item) for item in items]
                
#                 # Get presets
#                 presets = conn.execute("""
#                     SELECT * FROM batch_presets
#                     WHERE batch_session_id = ?
#                 """, (batch_id,)).fetchall()
                
#                 result['presets'] = {
#                     p['name']: json.loads(p['inputs']) 
#                     for p in presets
#                 }
        
#         return result
    
#     # ============= File Management =============
    
#     def add_files_to_batch(self, batch_id: str, files: List[Tuple[str, bytes]]) -> List[str]:
#         """Add multiple files to batch session."""
#         item_ids = []
        
#         for filename, content in files:
#             # Create dataset
#             dataset_id = self.datasets.save_from_bytes(
#                 file_content=content,
#                 filename=filename
#             )
            
#             # Add batch item
#             item_id = str(uuid.uuid4())
            
#             with self.db.get_connection() as conn:
#                 conn.execute("""
#                     INSERT INTO batch_items 
#                     (id, batch_session_id, dataset_id, filename, created_at)
#                     VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
#                 """, (item_id, batch_id, dataset_id, filename))
#                 conn.commit()
            
#             item_ids.append(item_id)
#             logger.info(f"Added file {filename} to batch {batch_id}")
        
#         return item_ids
    
#     def update_item_preset(self, batch_id: str, item_id: str, preset_name: str) -> None:
#         """Update which preset a batch item uses."""
#         with self.db.get_connection() as conn:
#             conn.execute("""
#                 UPDATE batch_items 
#                 SET preset_name = ?
#                 WHERE id = ? AND batch_session_id = ?
#             """, (preset_name, item_id, batch_id))
#             conn.commit()
    
#     # ============= Preset Management =============
    
#     def save_preset(self, batch_id: str, preset_name: str, inputs: Dict) -> str:
#         """Save or update an input preset."""
#         preset_id = str(uuid.uuid4())
        
#         with self.db.get_connection() as conn:
#             # Check if exists
#             existing = conn.execute("""
#                 SELECT id FROM batch_presets 
#                 WHERE batch_session_id = ? AND name = ?
#             """, (batch_id, preset_name)).fetchone()
            
#             if existing:
#                 # Update existing
#                 conn.execute("""
#                     UPDATE batch_presets 
#                     SET inputs = ?
#                     WHERE batch_session_id = ? AND name = ?
#                 """, (json.dumps(inputs), batch_id, preset_name))
#                 preset_id = existing['id']
#             else:
#                 # Create new
#                 conn.execute("""
#                     INSERT INTO batch_presets 
#                     (id, batch_session_id, name, inputs)
#                     VALUES (?, ?, ?, ?)
#                 """, (preset_id, batch_id, preset_name, json.dumps(inputs)))
            
#             conn.commit()
        
#         return preset_id
    
#     # def get_preset(self, batch_id: str, preset_name: str) -> Optional[Dict]:
#     #     """Get preset inputs."""
#     #     with self.db.get_connection() as conn:
#     #         preset = conn.execute("""
#     #             SELECT inputs FROM batch_presets
#     #             WHERE batch_session_id = ? AND name = ?
#     #         """, (batch_id, preset_name)).fetchone()
        
#     #     if preset:
#     #         return json.loads(preset['inputs'])
#     #     return None
#     def get_preset(self, batch_id: str, preset_name: str) -> Optional[Dict]:
#         """Get preset inputs."""
#         with self.db.get_connection() as conn:
#             preset = conn.execute("""
#                 SELECT inputs FROM batch_presets
#                 WHERE batch_session_id = ? AND name = ?
#             """, (batch_id, preset_name)).fetchone()
        
#         if preset:
#             inputs = json.loads(preset['inputs'])
#             # print(f"Retrieved preset '{preset_name}' from batch {batch_id}: {inputs}")
#             return inputs
        
#         # print(f"No preset '{preset_name}' found for batch {batch_id}")
#         return None
    
#     # ============= Processing =============
    
#     # def process_batch_item(self, batch_id: str, item_id: str, 
#     #                       inputs: Dict = None) -> Tuple[str, Dict]:
#     #     """Process a single batch item."""
        
#     #     # Get item details
#     #     with self.db.get_connection() as conn:
#     #         item = conn.execute("""
#     #             SELECT * FROM batch_items WHERE id = ? AND batch_session_id = ?
#     #         """, (item_id, batch_id)).fetchone()
        
#     #     if not item:
#     #         raise ValueError(f"Item {item_id} not found in batch {batch_id}")
        
#     #     # Get inputs if not provided
#     #     default_inputs = self._get_default_inputs()
        
#     #     # if inputs is None:
#     #     #     preset_name = item['preset_name'] or 'default'
#     #     #     inputs = self.get_preset(batch_id, preset_name)
#     #     #     print("Inputs:", inputs)
#     #     #     if not inputs:
#     #     #         inputs = self._get_default_inputs()
#     #     if inputs:
#     #         # Only override non-None values from the preset
#     #         merged_inputs = default_inputs.copy()
#     #         for key, value in inputs.items():
#     #             if value is not None and value != '-' and value != '':
#     #                 merged_inputs[key] = value
#     #         final_inputs = merged_inputs
#     #     else:
#     #         # Use defaults if no preset
#     #         final_inputs = default_inputs
        
#     #     final_inputs['run_collapse'] = inputs.get('run_collapse', True) if inputs else True
#     #     final_inputs['run_burst'] = inputs.get('run_burst', True) if inputs else True
#     #     final_inputs['run_cf_bottom'] = inputs.get('run_cf_bottom', True) if inputs else True
#     #     final_inputs['run_cf_top'] = inputs.get('run_cf_top', True) if inputs else True
#     #     final_inputs['run_sensitivity'] = inputs.get('run_sensitivity', False) if inputs else False
#     #     final_inputs['mode'] = inputs.get('mode', 'Global') if inputs else 'Global'

#     #     try:
#     #         # Get grid data
#     #         dataset = self.datasets.get(item['dataset_id'])
#     #         grid_data = dataset.df.iloc[:, 1:].values.tolist()
            
#     #         # Run analysis through existing service
#     #         analysis_id, results = self.analysis_service.run_analysis(
#     #             analysis_type='corrosion_lml',
#     #             session_id=None,  # No session for batch
#     #             dataset_id=item['dataset_id'],
#     #             inputs=final_inputs,
#     #             grid_data=grid_data,
#     #         )
            
#     #         # print("INputs for analysis:", inputs)
#     #         # Extract summary
#     #         summary = {
#     #             'collapse_rl': results.get('ep_remaining_life_years'),
#     #             'burst_rl': results.get('ip_remaining_life_years'),
#     #             'cf_bottom_rl': results.get('min_rl_cf_bottom_years'),
#     #             'cf_top_rl': results.get('min_rl_cf_top_years'),
#     #             'min_rl': min(filter(None, [
#     #                 results.get('ep_remaining_life_years'),
#     #                 results.get('ip_remaining_life_years'),
#     #                 results.get('min_rl_cf_bottom_years'),
#     #                 results.get('min_rl_cf_top_years')
#     #             ]), default=None)
#     #         }
            
#     #         # Update item
#     #         with self.db.get_connection() as conn:
#     #             conn.execute("""
#     #                 UPDATE batch_items 
#     #                 SET status = 'complete',
#     #                     last_analysis_id = ?,
#     #                     results_summary = ?,
#     #                     completed_at = CURRENT_TIMESTAMP
#     #                 WHERE id = ?
#     #             """, (analysis_id, json.dumps(summary), item_id))
#     #             conn.commit()
            
#     #         logger.info(f"Completed batch item {item_id}: analysis {analysis_id}")
#     #         return analysis_id, results
            
#     #     except Exception as e:
#     #         # Update item with error
#     #         with self.db.get_connection() as conn:
#     #             conn.execute("""
#     #                 UPDATE batch_items 
#     #                 SET status = 'error',
#     #                     error_message = ?
#     #                 WHERE id = ?
#     #             """, (str(e), item_id))
#     #             conn.commit()
            
#     #         logger.error(f"Failed to process item {item_id}: {str(e)}")
#     #         raise



#     # def process_batch_item(self, batch_id: str, item_id: str, 
#     #                     inputs: Dict = None) -> Tuple[str, Dict]:
#     #     """Process a single batch item."""
        
#     #     # Get item details
#     #     with self.db.get_connection() as conn:
#     #         item = conn.execute("""
#     #             SELECT * FROM batch_items WHERE id = ? AND batch_session_id = ?
#     #         """, (item_id, batch_id)).fetchone()
        
#     #     if not item:
#     #         raise ValueError(f"Item {item_id} not found in batch {batch_id}")
        
#     #     # Get preset inputs (passed inputs override preset)
#     #     preset_name = item['preset_name'] or 'default'
#     #     preset_inputs = self.get_preset(batch_id, preset_name) or {}
        
#     #     # Override with any passed inputs
#     #     if inputs:
#     #         preset_inputs.update(inputs)
        
#     #     # Get grid data
#     #     dataset = self.datasets.get(item['dataset_id'])
#     #     grid_data = dataset.df.iloc[:, 1:].values.tolist()
        
#     #     # Calculate ALL derived fields to get complete inputs
#     #     complete_inputs = self._prepare_complete_inputs(preset_inputs, grid_data)
        
#     #     try:
#     #         # Run analysis with COMPLETE inputs
#     #         analysis_id, results = self.analysis_service.run_analysis(
#     #             analysis_type='corrosion_lml',
#     #             session_id=None,  # No session for batch
#     #             dataset_id=item['dataset_id'],
#     #             inputs=complete_inputs,  # Pass complete inputs with all calculated fields
#     #             grid_data=grid_data,
#     #         )
            
#     #         # Extract summary
#     #         summary = {
#     #             'collapse_rl': results.get('ep_remaining_life_years'),
#     #             'burst_rl': results.get('ip_remaining_life_years'),
#     #             'cf_bottom_rl': results.get('min_rl_cf_bottom_years'),
#     #             'cf_top_rl': results.get('min_rl_cf_top_years'),
#     #             'min_rl': min(filter(None, [
#     #                 results.get('ep_remaining_life_years'),
#     #                 results.get('ip_remaining_life_years'),
#     #                 results.get('min_rl_cf_bottom_years'),
#     #                 results.get('min_rl_cf_top_years')
#     #             ]), default=None)
#     #         }
            
#     #         # Update item
#     #         with self.db.get_connection() as conn:
#     #             conn.execute("""
#     #                 UPDATE batch_items 
#     #                 SET status = 'complete',
#     #                     last_analysis_id = ?,
#     #                     results_summary = ?,
#     #                     completed_at = CURRENT_TIMESTAMP
#     #                 WHERE id = ?
#     #             """, (analysis_id, json.dumps(summary), item_id))
#     #             conn.commit()
            
#     #         logger.info(f"Completed batch item {item_id}: analysis {analysis_id}")
#     #         return analysis_id, results
            
#     #     except Exception as e:
#     #         # Update item with error
#     #         with self.db.get_connection() as conn:
#     #             conn.execute("""
#     #                 UPDATE batch_items 
#     #                 SET status = 'error',
#     #                     error_message = ?
#     #                 WHERE id = ?
#     #             """, (str(e), item_id))
#     #             conn.commit()
            
#     #         logger.error(f"Failed to process item {item_id}: {str(e)}")
#     #         raise
    

#     # def open_batch_item_in_session(self, batch_id: str, item_id: str) -> str:
#     #     """Create OR reuse a session for viewing/editing a batch item."""
        
#     #     # Check if a session already exists for this batch item
#     #     with self.db.get_connection() as conn:
#     #         existing = conn.execute("""
#     #             SELECT id FROM sessions 
#     #             WHERE source_batch_item_id = ?
#     #             ORDER BY created_at DESC
#     #             LIMIT 1
#     #         """, (item_id,)).fetchone()
            
#     #         if existing:
#     #             # Reuse existing session
#     #             logger.info(f"Reusing existing session {existing['id']} for batch item {item_id}")
#     #             return existing['id']
        
#     #     # Get item details
#     #     with self.db.get_connection() as conn:
#     #         item = conn.execute("""
#     #             SELECT * FROM batch_items 
#     #             WHERE id = ? AND batch_session_id = ?
#     #         """, (item_id, batch_id)).fetchone()
        
#     #     if not item:
#     #         raise ValueError(f"Item {item_id} not found")
        
#     #     # Create new session only if one doesn't exist
#     #     session_id = self.session_service.create_session(
#     #         session_type='single',
#     #         name=f"Batch: {item['filename']}"
#     #     )
        
#     #     # Link to dataset and batch
#     #     with self.db.get_connection() as conn:
#     #         conn.execute("""
#     #             UPDATE sessions 
#     #             SET dataset_id = ?,
#     #                 source_batch_item_id = ?
#     #             WHERE id = ?
#     #         """, (item['dataset_id'], item_id, session_id))
#     #         conn.commit()
        
#     #     # Copy results if they exist
#     #     if item['last_analysis_id']:
#     #         analysis = self.analysis_service.get_analysis(item['last_analysis_id'])
#     #         if analysis and analysis.get('results'):
#     #             # Get grid hash
#     #             dataset = self.datasets.get(item['dataset_id'])
                
#     #             self.session_service.update_results(
#     #                 session_id=session_id,
#     #                 results=analysis['results'],
#     #                 grid_hash=dataset.grid_hash
#     #             )
        
#     #     logger.info(f"Created new session {session_id} for batch item {item_id}")
#     #     return session_id

#     # app/services/batch_service.py
#     # def open_batch_item_in_session(self, batch_id: str, item_id: str) -> str:
#     #     """Create OR reuse a session for viewing/editing a batch item."""
        
#     #     # Check if a session already exists
#     #     with self.db.get_connection() as conn:
#     #         existing = conn.execute("""
#     #             SELECT id FROM sessions 
#     #             WHERE source_batch_item_id = ?
#     #             ORDER BY created_at DESC
#     #             LIMIT 1
#     #         """, (item_id,)).fetchone()
            
#     #         if existing:
#     #             # Reuse but UPDATE with latest analysis data
#     #             session_id = existing['id']
                
#     #             # Get item and its last analysis
#     #             item = conn.execute("""
#     #                 SELECT * FROM batch_items 
#     #                 WHERE id = ? AND batch_session_id = ?
#     #             """, (item_id, batch_id)).fetchone()
                
#     #             if item and item['last_analysis_id']:
#     #                 analysis = self.analysis_service.get_analysis(item['last_analysis_id'])
#     #                 if analysis:
#     #                     # Update session with BOTH inputs and results from analysis
#     #                     conn.execute("""
#     #                         UPDATE sessions 
#     #                         SET current_inputs = ?,
#     #                             current_results = ?,
#     #                             grid_hash = ?,
#     #                             updated_at = CURRENT_TIMESTAMP
#     #                         WHERE id = ?
#     #                     """, (
#     #                         json.dumps(analysis.get('inputs')),
#     #                         json.dumps(analysis.get('results')),
#     #                         analysis.get('grid_hash'),
#     #                         session_id
#     #                     ))
#     #                     conn.commit()
                
#     #             logger.info(f"Reusing session {existing['id']} with updated analysis data")
#     #             return existing['id']
        
#     #     # Create new session
#     #     with self.db.get_connection() as conn:
#     #         item = conn.execute("""
#     #             SELECT * FROM batch_items 
#     #             WHERE id = ? AND batch_session_id = ?
#     #         """, (item_id, batch_id)).fetchone()
        
#     #     if not item:
#     #         raise ValueError(f"Item {item_id} not found")
        
#     #     # Create session
#     #     session_id = self.session_service.create_session(
#     #         session_type='single',
#     #         name=f"Batch: {item['filename']}"
#     #     )
        
#     #     # Link to dataset and batch
#     #     conn.execute("""
#     #         UPDATE sessions 
#     #         SET dataset_id = ?,
#     #             source_batch_item_id = ?
#     #         WHERE id = ?
#     #     """, (item['dataset_id'], item_id, session_id))
        
#     #     # Load BOTH inputs and results from last analysis
#     #     if item['last_analysis_id']:
#     #         analysis = self.analysis_service.get_analysis(item['last_analysis_id'])
#     #         if analysis:
#     #             # Update with COMPLETE data from analysis
#     #             conn.execute("""
#     #                 UPDATE sessions 
#     #                 SET current_inputs = ?,
#     #                     current_results = ?,
#     #                     grid_hash = ?
#     #                 WHERE id = ?
#     #             """, (
#     #                 json.dumps(analysis.get('inputs')),  # CRITICAL: Load inputs!
#     #                 json.dumps(analysis.get('results')),
#     #                 analysis.get('grid_hash'),
#     #                 session_id
#     #             ))
        
#     #     conn.commit()
        
#     #     logger.info(f"Created session {session_id} with analysis data")
#     #     return session_id

#     def open_batch_item_in_session(self, batch_id: str, item_id: str) -> str:
#         """Create OR reuse a session for viewing/editing a batch item.
#         Returns session_id."""
        
#         # Check if a session already exists
#         with self.db.get_connection() as conn:
#             existing = conn.execute("""
#                 SELECT id FROM sessions 
#                 WHERE source_batch_item_id = ?
#                 ORDER BY created_at DESC
#                 LIMIT 1
#             """, (item_id,)).fetchone()
            
#             if existing:
#                 session_id = existing['id']
                
#                 # Get item and its last analysis
#                 item = conn.execute("""
#                     SELECT * FROM batch_items 
#                     WHERE id = ? AND batch_session_id = ?
#                 """, (item_id, batch_id)).fetchone()
                
#                 if item:
#                     item = dict(item)  # Convert to dict
                    
#                     # CRITICAL: Update session with dataset_id and latest data
#                     if item.get('last_analysis_id'):
#                         analysis = self.analysis_service.get_analysis(item['last_analysis_id'])
#                         if analysis:
#                             # Update session with COMPLETE data including dataset_id
#                             conn.execute("""
#                                 UPDATE sessions 
#                                 SET dataset_id = ?,
#                                     current_inputs = ?,
#                                     current_results = ?,
#                                     grid_hash = ?,
#                                     updated_at = CURRENT_TIMESTAMP
#                                 WHERE id = ?
#                             """, (
#                                 item['dataset_id'],  # IMPORTANT: Set dataset_id
#                                 json.dumps(analysis.get('inputs', {})),
#                                 json.dumps(analysis.get('results', {})),
#                                 analysis.get('grid_hash'),
#                                 session_id
#                             ))
#                     else:
#                         # Even if no analysis, still update dataset_id
#                         conn.execute("""
#                             UPDATE sessions 
#                             SET dataset_id = ?,
#                                 updated_at = CURRENT_TIMESTAMP
#                             WHERE id = ?
#                         """, (
#                             item['dataset_id'],
#                             session_id
#                         ))
                    
#                     conn.commit()
                
#                 logger.info(f"Reusing session {session_id} with updated analysis data")
#                 return session_id
        
#         # Create new session if none exists
#         with self.db.get_connection() as conn:
#             item = conn.execute("""
#                 SELECT bi.*, bs.name as batch_name 
#                 FROM batch_items bi
#                 JOIN batch_sessions bs ON bi.batch_session_id = bs.id
#                 WHERE bi.id = ? AND bi.batch_session_id = ?
#             """, (item_id, batch_id)).fetchone()
        
#         if not item:
#             raise ValueError(f"Item {item_id} not found")
        
#         item = dict(item)  # Convert to dict
        
#         # Get inputs from last analysis or preset
#         initial_inputs = None
#         initial_results = None
#         initial_grid_hash = None
        
#         if item.get('last_analysis_id'):
#             analysis = self.analysis_service.get_analysis(item['last_analysis_id'])
#             if analysis:
#                 initial_inputs = analysis.get('inputs')
#                 initial_results = analysis.get('results')
#                 initial_grid_hash = analysis.get('grid_hash')
        
#         if not initial_inputs:
#             # Get from preset
#             preset_name = item.get('preset_name', 'default')
#             initial_inputs = self.get_preset(batch_id, preset_name)
        
#         # Create session with proper dataset_id
#         session_id = self.session_service.create_session(
#             session_type='single',
#             name=f"{item['batch_name']}: {item['filename']}",
#             dataset_id=item['dataset_id'],  # IMPORTANT: Set dataset_id
#             description=f"Batch item from {item['batch_name']}",
#             default_inputs=initial_inputs
#         )
        
#         # Link to batch item and set initial data
#         with self.db.get_connection() as conn:
#             # Update with batch item link
#             conn.execute("""
#                 UPDATE sessions 
#                 SET source_batch_item_id = ?
#                 WHERE id = ?
#             """, (item_id, session_id))
            
#             # If we have analysis results, load them
#             if initial_results:
#                 conn.execute("""
#                     UPDATE sessions 
#                     SET current_inputs = ?,
#                         current_results = ?,
#                         grid_hash = ?
#                     WHERE id = ?
#                 """, (
#                     json.dumps(initial_inputs),
#                     json.dumps(initial_results),
#                     initial_grid_hash,
#                     session_id
#                 ))
            
#             conn.commit()
        
#         logger.info(f"Created session {session_id} for batch item {item_id}")
#         return session_id


#     def process_batch_item(self, batch_id: str, item_id: str, 
#                         inputs: Dict = None) -> Tuple[str, Dict]:
#         """Process a single batch item."""
        
#         # Get item details
#         with self.db.get_connection() as conn:
#             item = conn.execute("""
#                 SELECT * FROM batch_items WHERE id = ? AND batch_session_id = ?
#             """, (item_id, batch_id)).fetchone()
        
#         if not item:
#             raise ValueError(f"Item {item_id} not found in batch {batch_id}")
        
#         item = dict(item)
#         # Get inputs - start with preset, override with provided inputs
#         preset_name = item.get('preset_name', 'default')
#         preset_inputs = self.get_preset(batch_id, preset_name) or self._get_default_inputs()
        
#         # Override with any provided inputs
#         if inputs:
#             preset_inputs.update(inputs)
        
#         # Get grid data
#         dataset = self.datasets.get(item['dataset_id'])
#         grid_data = dataset.df.iloc[:, 1:].values.tolist()
        
#         # Prepare complete inputs with all calculated fields
#         complete_inputs = self._prepare_complete_inputs(preset_inputs, grid_data)
        
#         try:
            
            
#             # Run analysis with complete inputs
#             analysis_id, results = self.analysis_service.run_analysis(
#                 analysis_type='corrosion_lml',
#                 session_id=None,
#                 dataset_id=item['dataset_id'],
#                 inputs=complete_inputs,
#                 grid_data=grid_data,
#                 batch_item_id=item_id  # Pass batch item ID
#             )
            
#             # The analysis service will handle updating the batch item
            
#             logger.info(f"Completed batch item {item_id}: analysis {analysis_id}")
#             return analysis_id, results
            
#         except Exception as e:
#             # Update item with error
#             with self.db.get_connection() as conn:
#                 conn.execute("""
#                     UPDATE batch_items 
#                     SET status = 'error',
#                         error_message = ?
#                     WHERE id = ?
#                 """, (str(e), item_id))
#                 conn.commit()
            
#             logger.error(f"Failed to process item {item_id}: {str(e)}")
#             raise

    
#     def _get_default_inputs(self) -> Dict:
#         """Get default calculation inputs."""
#         from app.services.calc_engine import CalcInputs
#         defaults = CalcInputs()
#         return defaults.__dict__
    
#     def get_batch_info_for_item(self, batch_item_id: str) -> Optional[Dict]:
#         """Get batch information for a specific batch item."""
#         with self.db.get_connection() as conn:
#             result = conn.execute("""
#                 SELECT bi.*, bs.name as batch_name, bs.id as batch_session_id
#                 FROM batch_items bi
#                 JOIN batch_sessions bs ON bi.batch_session_id = bs.id
#                 WHERE bi.id = ?
#             """, (batch_item_id,)).fetchone()
        
#         return dict(result) if result else None

#     # def update_batch_item_results(self, batch_item_id: str, results: Dict) -> None:
#     #     """Update batch item with new calculation results."""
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
#     #             SET results_summary = ?,
#     #                 status = 'complete',
#     #                 completed_at = CURRENT_TIMESTAMP
#     #             WHERE id = ?
#     #         """, (json.dumps(summary), batch_item_id))
#     #         conn.commit()

#     def update_batch_item_results(self, batch_item_id: str, results: Dict) -> None:
#         """Update batch item with new calculation results."""
        
#         # Extract values
#         collapse_rl = results.get('ep_remaining_life_years')
#         burst_rl = results.get('ip_remaining_life_years')
#         cf_bottom_rl = results.get('min_rl_cf_bottom_years')
#         cf_top_rl = results.get('min_rl_cf_top_years')
        
#         # Debug print
#         print(f"DEBUG: Updating batch item {batch_item_id}")
#         print(f"  collapse_rl: {collapse_rl}")
#         print(f"  burst_rl: {burst_rl}")
#         print(f"  cf_bottom_rl: {cf_bottom_rl}")
#         print(f"  cf_top_rl: {cf_top_rl}")
        
#         # Calculate min_rl - ensure we handle None and numeric values correctly
#         values_list = [collapse_rl, burst_rl, cf_bottom_rl, cf_top_rl]
#         numeric_values = [v for v in values_list if v is not None and not isinstance(v, bool)]
        
#         if numeric_values:
#             min_rl = min(numeric_values)
#         else:
#             min_rl = None
        
#         print(f"  calculated min_rl: {min_rl}")
        
#         summary = {
#             'collapse_rl': collapse_rl,
#             'burst_rl': burst_rl,
#             'cf_bottom_rl': cf_bottom_rl,
#             'cf_top_rl': cf_top_rl,
#             'min_rl': min_rl
#         }
        
#         import json
#         print(f"  summary JSON: {json.dumps(summary)}")
        
#         with self.db.get_connection() as conn:
#             conn.execute("""
#                 UPDATE batch_items 
#                 SET results_summary = ?,
#                     status = 'complete',
#                     completed_at = CURRENT_TIMESTAMP
#                 WHERE id = ?
#             """, (json.dumps(summary), batch_item_id))
#             conn.commit()
            
#             # Verify the update
#             updated = conn.execute(
#                 "SELECT results_summary FROM batch_items WHERE id = ?",
#                 (batch_item_id,)
#             ).fetchone()
#             print(f"  DB verification: {updated['results_summary']}")


#     def get_adjacent_batch_item(self, batch_session_id: str, current_item_id: str, direction: int) -> Optional[Dict]:
#         """Get adjacent batch item (direction: -1 for prev, 1 for next)."""
#         with self.db.get_connection() as conn:
#             items = conn.execute("""
#                 SELECT id, filename, created_at 
#                 FROM batch_items 
#                 WHERE batch_session_id = ?
#                 ORDER BY created_at
#             """, (batch_session_id,)).fetchall()
        
#         current_idx = next((i for i, item in enumerate(items) 
#                         if item['id'] == current_item_id), None)
        
#         if current_idx is None:
#             return None
        
#         new_idx = current_idx + direction
#         if 0 <= new_idx < len(items):
#             return dict(items[new_idx])
#         return None
    
#     # app/services/batch_service.py - add these methods
#     def sync_session_to_batch_item(self, session_id):
#         """Sync changes from a session back to its batch item."""
#         session = self.session_service.get_session(session_id)
#         metadata = session.get('metadata', {})
        
#         batch_id = metadata.get('batch_id')
#         item_id = metadata.get('batch_item_id')
        
#         if not batch_id or not item_id:
#             return False
        
#         # Get current inputs from session
#         inputs = session.get('inputs', {})
        
#         # Update the batch item's preset with new inputs
#         item = self.get_batch_item(batch_id, item_id)
#         if item:
#             # Create a custom preset for this item with updated inputs
#             custom_preset_name = f"updated_{item_id[:8]}"
#             self.save_preset(batch_id, custom_preset_name, inputs)
#             self.update_item_preset(batch_id, item_id, custom_preset_name)
            
#             # If inputs changed significantly, mark as pending for re-run
#             if item['status'] == 'complete':
#                 self.update_item_status(batch_id, item_id, 'pending')
            
#             return True
        
#         return False

#     def get_batch_item(self, batch_id, item_id):
#         """Get a specific batch item."""
#         batch = self.get_batch_session(batch_id)
#         if batch:
#             return next((i for i in batch['items'] if i['id'] == item_id), None)
#         return None

#     def update_item_status(self, batch_id, item_id, status):
#         """Update the status of a batch item."""
#         with self.db.get_connection() as conn:
#             # Just update status without updated_at since that column doesn't exist
#             conn.execute(
#                 "UPDATE batch_items SET status = ? WHERE id = ?",
#                 (status, item_id)
#             )
#             conn.commit()


#     # app/services/batch_service.py
#     def _prepare_complete_inputs(self, user_inputs: Dict, grid_data: list) -> Dict:
#         """Prepare complete inputs with all calculated fields for calc engine."""
        
#         # Start with defaults
#         from app.services.calc_engine import CalcInputs
#         result = CalcInputs().__dict__.copy()
        
#         # Apply user inputs (overriding defaults)
#         for key, value in user_inputs.items():
#             if value is not None and value != '-' and value != '':
#                 result[key] = value
        
#         MM_PER_IN = 25.4
#         PSI_PER_FT_MUD_PER_PPG = 0.052
#         PSI_PER_FT_WATER = 0.445
        
#         # 1. Reference WT = nominal * 25.4
#         if 'nominal_wall_in' in result:
#             result['reference_wall_thickness_mm'] = round(result['nominal_wall_in'] * MM_PER_IN, 3)
        
#         # 2. GML ALWAYS mirrors LML
#         if 'corrosion_rate_lml_mm_per_yr' in result:
#             result['corrosion_rate_gml_mm_per_yr'] = result['corrosion_rate_lml_mm_per_yr']
        
#         # 3. Calculate c_mm from grid (NOT c_factor!)
#         if grid_data:
#             c_value = round(self._derive_c_mm(
#                 grid_data,
#                 result.get('external_diameter_in', 0),
#                 result.get('internal_diameter_in', 0),
#                 result.get('nominal_wall_in', 0)
#             ), 3)
#             result['c_mm'] = c_value  # Engine expects c_mm
#             result['c_factor'] = c_value  # UI expects c_factor
        
#         # 4. Calculate all pressure fields
#         if all(k in result for k in ['top_internal_pressure_psi', 'internal_mud_ppg', 'water_depth_ft']):
#             top_internal = result.get('top_internal_pressure_psi', 0)
#             mud_ppg = result.get('internal_mud_ppg', 0)
#             water_depth = result.get('water_depth_ft', 0)
            
#             result['bottom_internal_pressure_psi'] = round(
#                 top_internal + (mud_ppg * PSI_PER_FT_MUD_PER_PPG * water_depth), 3
#             )
#             result['bottom_external_pressure_psi'] = round(
#                 PSI_PER_FT_WATER * water_depth, 3
#             )
#             result['differential_pressure_psi'] = round(
#                 result['bottom_internal_pressure_psi'] - result['bottom_external_pressure_psi'], 3
#             )
        
#         # 5. Ensure run flags are set
#         result['run_collapse'] = result.get('run_collapse', True)
#         result['run_burst'] = result.get('run_burst', True)
#         result['run_cf_bottom'] = result.get('run_cf_bottom', True)
#         result['run_cf_top'] = result.get('run_cf_top', True)
#         result['run_cf_sensitivity'] = result.get('run_cf_sensitivity', False)
        
#         # 6. Ensure analysis_mode is lowercase
#         if 'mode' in result:
#             result['analysis_mode'] = result['mode'].lower()
#         elif 'analysis_mode' not in result:
#             result['analysis_mode'] = 'global'
        
#         print(f"Complete inputs prepared with c_mm={result.get('c_mm')}, "
#             f"c_factor={result.get('c_factor')}, "
#             f"GML={result.get('corrosion_rate_gml_mm_per_yr')}, "
#             f"LML={result.get('corrosion_rate_lml_mm_per_yr')}")
        
#         return result

#     def _derive_c_mm(self, grid: list, ext_in: float, int_in: float, 
#                     t_nom_in: float, default_bins: int = 64) -> float:
#         """Arc length per circumferential bin at the inner wall."""
#         import math
#         MM_PER_IN = 25.4
        
#         if (int_in or 0) > 0:
#             d_in_mm = float(int_in) * MM_PER_IN
#         else:
#             d_in_mm = max(0.0, (float(ext_in) - 2.0 * float(t_nom_in)) * MM_PER_IN)
        
#         if grid and len(grid) and len(grid[0]):
#             n_rows, n_cols = len(grid), len(grid[0])
#             N = min(n_rows, n_cols)
#         else:
#             N = default_bins
        
#         if d_in_mm <= 0 or N <= 0:
#             return 0.0
        
#         return math.pi * d_in_mm / N
    

#     def remove_batch_item(self, batch_id: str, item_id: str) -> None:
#         """Remove a file from batch session."""
#         with self.db.get_connection() as conn:
#             # Get the dataset_id before deletion for potential cleanup
#             item = conn.execute(
#                 "SELECT dataset_id FROM batch_items WHERE id = ? AND batch_session_id = ?",
#                 (item_id, batch_id)
#             ).fetchone()
            
#             if item:
#                 # Delete the batch item
#                 conn.execute(
#                     "DELETE FROM batch_items WHERE id = ? AND batch_session_id = ?",
#                     (item_id, batch_id)
#                 )
#                 conn.commit()
                
#                 # Optional: Clean up orphaned dataset if not used elsewhere
#                 # Check if dataset is used by any other session or batch item
#                 dataset_id = item['dataset_id']
#                 other_uses = conn.execute("""
#                     SELECT COUNT(*) as count FROM (
#                         SELECT id FROM sessions WHERE dataset_id = ?
#                         UNION ALL
#                         SELECT id FROM batch_items WHERE dataset_id = ? AND id != ?
#                     ) 
#                 """, (dataset_id, dataset_id, item_id)).fetchone()
                
#                 if other_uses['count'] == 0:
#                     # Dataset is orphaned, can be deleted
#                     conn.execute("DELETE FROM datasets WHERE id = ?", (dataset_id,))
#                     conn.commit()

#     def delete_batch_session(self, batch_id: str) -> None:
#         """Delete a batch session and all associated data."""
#         with self.db.get_connection() as conn:
#             # Delete all batch items first
#             conn.execute("DELETE FROM batch_items WHERE batch_session_id = ?", (batch_id,))
#             # Delete the batch session
#             conn.execute("DELETE FROM batch_sessions WHERE id = ?", (batch_id,))
#             conn.commit()

#     def get_last_batch_id(self) -> str:
#         """Get the ID of the most recently created batch."""
#         with self.db.get_connection() as conn:
#             result = conn.execute(
#                 "SELECT id FROM batch_sessions ORDER BY created_at DESC LIMIT 1"
#             ).fetchone()
#             return result['id'] if result else None







# # app/services/batch_service.py
# from typing import Dict, List, Optional, Tuple, Any
# import uuid
# import json
# from datetime import datetime
# import logging
# import math 
# import sqlite3 

# logger = logging.getLogger(__name__)

# def filter_grid_by_minimum(grid: list, min_value: float) -> tuple:
#         """Filter grid values below minimum, replacing with None."""
#         if min_value is None or min_value <= 0:
#             return grid, 0
        
#         filtered = []
#         filtered_count = 0
        
#         for row in grid:
#             filtered_row = []
#             for val in row:
#                 if val is None:
#                     filtered_row.append(None)
#                 else:
#                     try:
#                         if float(val) < min_value:
#                             filtered_row.append(None)
#                             filtered_count += 1
#                         else:
#                             filtered_row.append(val)
#                     except (TypeError, ValueError):
#                         filtered_row.append(None)
#                         filtered_count += 1
#             filtered.append(filtered_row)
        
#         return filtered, filtered_count

# class BatchService:
#     """Service for managing batch processing operations."""
    
#     def __init__(self, db, analysis_service, session_service, datasets):
#         self.db = db
#         self.analysis_service = analysis_service
#         self.session_service = session_service
#         self.datasets = datasets
    
#     # ============= Batch Session Management =============
    
#     def create_batch_session(self, name: str = None, description: str = None) -> str:
#         """Create a new batch processing session."""
#         batch_id = str(uuid.uuid4())
        
#         if not name:
#             name = f"Batch {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        
#         with self.db.get_connection() as conn:
#             # Create batch session
#             conn.execute("""
#                 INSERT INTO batch_sessions (id, name, description, created_at)
#                 VALUES (?, ?, ?, CURRENT_TIMESTAMP)
#             """, (batch_id, name, description))
            
#             # Create default preset
#             preset_id = str(uuid.uuid4())
#             default_inputs = self._get_default_inputs()
            
#             conn.execute("""
#                 INSERT INTO batch_presets (id, batch_session_id, name, inputs, is_default)
#                 VALUES (?, ?, 'default', ?, 1)
#             """, (preset_id, batch_id, json.dumps(default_inputs)))
            
#             conn.commit()
        
#         logger.info(f"Created batch session: {batch_id}")
#         return batch_id
    
#     def list_batch_sessions(self, limit: int = 50) -> List[Dict]:
#         """List all batch sessions with summary statistics."""
#         with self.db.get_connection() as conn:
#             sessions = conn.execute("""
#                 SELECT 
#                     bs.id,
#                     bs.name,
#                     bs.description,
#                     bs.status,
#                     bs.created_at,
#                     bs.updated_at,
#                     COUNT(bi.id) as total_files,
#                     SUM(CASE WHEN bi.status = 'complete' THEN 1 ELSE 0 END) as completed,
#                     SUM(CASE WHEN bi.status = 'pending' THEN 1 ELSE 0 END) as pending,
#                     SUM(CASE WHEN bi.status = 'error' THEN 1 ELSE 0 END) as errors
#                 FROM batch_sessions bs
#                 LEFT JOIN batch_items bi ON bs.id = bi.batch_session_id
#                 GROUP BY bs.id
#                 ORDER BY bs.created_at DESC
#                 LIMIT ?
#             """, (limit,)).fetchall()
        
#         return [dict(s) for s in sessions]
    
#     def get_batch_session(self, batch_id: str, include_items: bool = True) -> Optional[Dict]:
#         """Get batch session with optional items."""
#         with self.db.get_connection() as conn:
#             # Get session
#             session = conn.execute(
#                 "SELECT * FROM batch_sessions WHERE id = ?", 
#                 (batch_id,)
#             ).fetchone()
            
#             if not session:
#                 return None
            
#             result = dict(session)
            
#             if include_items:
#                 # Get items
#                 items = conn.execute("""
#                     SELECT bi.*, a.summary as analysis_summary
#                     FROM batch_items bi
#                     LEFT JOIN analyses a ON bi.last_analysis_id = a.id
#                     WHERE bi.batch_session_id = ?
#                     ORDER BY bi.created_at
#                 """, (batch_id,)).fetchall()
                
#                 result['items'] = [dict(item) for item in items]
                
#                 # Get presets
#                 presets = conn.execute("""
#                     SELECT * FROM batch_presets
#                     WHERE batch_session_id = ?
#                 """, (batch_id,)).fetchall()
                
#                 result['presets'] = {
#                     p['name']: json.loads(p['inputs']) 
#                     for p in presets
#                 }
        
#         return result
    
#     # ============= File Management =============

#     def add_files_to_batch(self, batch_id: str, files: list) -> list:
#         """
#         Add files with proper transaction handling.
#         Processes ONE file per call for reliability.
#         """
#         if not files:
#             return []
        
#         item_ids = []
        
#         # Process each file individually
#         for filename, content in files:
#             try:
#                 # Step 1: Create dataset (commits internally)
#                 dataset_id = self.datasets.save_from_bytes(
#                     file_content=content,
#                     filename=filename
#                 )
                
#                 # Step 2: Verify dataset was created
#                 with self.db.get_connection() as conn:
#                     ds_check = conn.execute(
#                         "SELECT id FROM datasets WHERE id = ?",
#                         (dataset_id,)
#                     ).fetchone()
                    
#                     if not ds_check:
#                         raise ValueError(f"Dataset {dataset_id} not found after creation")
                
#                 # Step 3: Create batch item in separate transaction
#                 item_id = str(uuid.uuid4())
                
#                 with self.db.get_connection() as conn:
#                     # Get default preset
#                     # default_preset = self.get_preset(batch_id, 'default') or self._get_default_inputs()
                    
#                     # # Insert batch item
#                     # conn.execute("""
#                     #     INSERT INTO batch_items 
#                     #     (id, batch_session_id, dataset_id, filename, preset_name, status, created_at)
#                     #     VALUES (?, ?, ?, ?, 'default', 'pending', CURRENT_TIMESTAMP)
#                     # """, (item_id, batch_id, dataset_id, filename))

#                     default_inputs = self.get_preset(batch_id, 'default') or self._get_default_inputs()

#                     conn.execute("""
#                         INSERT INTO batch_items 
#                         (id, batch_session_id, dataset_id, filename, preset_name, inputs, status, created_at)
#                         VALUES (?, ?, ?, ?, 'default', ?, 'pending', CURRENT_TIMESTAMP)
#                     """, (item_id, batch_id, dataset_id, filename, json.dumps(default_inputs)))
                    
#                     conn.commit()
                
#                 item_ids.append(item_id)
#                 print(f"OK Batch committed 1 files")
                
#             except Exception as e:
#                 print(f"Failed to add {filename}: {e}")
#                 # Continue with other files instead of failing completely
#                 continue
        
#         return item_ids
    
#     def update_item_preset(self, batch_id: str, item_id: str, preset_name: str) -> None:
#         """Update which preset a batch item uses."""
#         with self.db.get_connection() as conn:
#             conn.execute("""
#                 UPDATE batch_items 
#                 SET preset_name = ?
#                 WHERE id = ? AND batch_session_id = ?
#             """, (preset_name, item_id, batch_id))
#             conn.commit()
    
#     # ============= Preset Management =============
#     def _sanitize_preset_inputs(self, inputs: Dict) -> Dict:
#         """Remove invalid values from preset inputs before saving."""
#         sanitized = {}
#         for key, value in inputs.items():
#             # Skip None, empty strings, and display placeholders
#             if value is None or value == '' or value == '-' or value == '-':
#                 continue
#             # Keep valid values
#             sanitized[key] = value
#         return sanitized

#     def save_preset(self, batch_id: str, preset_name: str, inputs: Dict) -> str:
#         """Save or update an input preset."""
#         preset_id = str(uuid.uuid4())
        
#         clean_inputs = self._sanitize_preset_inputs(inputs)

#         with self.db.get_connection() as conn:
#             # Check if exists
#             existing = conn.execute("""
#                 SELECT id FROM batch_presets 
#                 WHERE batch_session_id = ? AND name = ?
#             """, (batch_id, preset_name)).fetchone()
            
#             if existing:
#                 # Update existing
#                 conn.execute("""
#                     UPDATE batch_presets 
#                     SET inputs = ?
#                     WHERE batch_session_id = ? AND name = ?
#                 """, (json.dumps(clean_inputs), batch_id, preset_name))
#                 preset_id = existing['id']
#             else:
#                 # Create new
#                 conn.execute("""
#                     INSERT INTO batch_presets 
#                     (id, batch_session_id, name, inputs)
#                     VALUES (?, ?, ?, ?)
#                 """, (preset_id, batch_id, preset_name, json.dumps(inputs)))
            
#             conn.commit()
        
#         return preset_id
    
#     def get_preset(self, batch_id: str, preset_name: str) -> Optional[Dict]:
#         """Get preset inputs."""
#         with self.db.get_connection() as conn:
#             preset = conn.execute("""
#                 SELECT inputs FROM batch_presets
#                 WHERE batch_session_id = ? AND name = ?
#             """, (batch_id, preset_name)).fetchone()
        
#         if preset:
#             inputs = json.loads(preset['inputs'])
#             # print(f"Retrieved preset '{preset_name}' from batch {batch_id}: {inputs}")
#             return inputs
        
#         # print(f"No preset '{preset_name}' found for batch {batch_id}")
#         return None
    
#     def get_item_inputs(self, batch_id: str, item_id: str) -> Dict:
#         """Get item's own inputs, fallback to preset for old items."""
#         with self.db.get_connection() as conn:
#             item = conn.execute(
#                 "SELECT inputs, preset_name FROM batch_items WHERE id = ? AND batch_session_id = ?",
#                 (item_id, batch_id)
#             ).fetchone()
        
#         if not item:
#             return self._get_default_inputs()
        
#         # New items have inputs directly
#         if item['inputs']:
#             return json.loads(item['inputs'])
        
#         # Fallback for pre-migration items
#         return self.get_preset(batch_id, item['preset_name']) or self._get_default_inputs()

#     def update_item_inputs(self, batch_id: str, item_id: str, updates: Dict):
#         """Update specific fields in item's own inputs."""
#         current = self.get_item_inputs(batch_id, item_id)
#         current.update(updates)
        
#         with self.db.get_connection() as conn:
#             conn.execute(
#                 "UPDATE batch_items SET inputs = ? WHERE id = ? AND batch_session_id = ?",
#                 (json.dumps(current), item_id, batch_id)
#             )
#             conn.commit()

#     def get_all_item_inputs(self, batch_id: str) -> Dict[str, Dict]:
#         """
#         Get inputs for all items in a batch with a single query.
#         Returns: {item_id: inputs_dict, ...}
#         """
#         with self.db.get_connection() as conn:
#             items = conn.execute(
#                 "SELECT id, inputs, preset_name FROM batch_items WHERE batch_session_id = ?",
#                 (batch_id,)
#             ).fetchall()
        
#         result = {}
#         default_inputs = None  # Lazy load
        
#         for item in items:
#             if item['inputs']:
#                 result[item['id']] = json.loads(item['inputs'])
#             else:
#                 # Fallback for pre-migration items
#                 preset = self.get_preset(batch_id, item['preset_name'])
#                 if preset:
#                     result[item['id']] = preset
#                 else:
#                     if default_inputs is None:
#                         default_inputs = self._get_default_inputs()
#                     result[item['id']] = default_inputs
        
#         return result

#     # ============= Processing =============

#     def open_batch_item_in_session(self, batch_id: str, item_id: str) -> str:
#         """Create OR reuse a session for viewing/editing a batch item."""
#         print(f"DEBUG: Opening batch item {item_id} in batch {batch_id}")
#         # First, get the batch item and its current preset
#         with self.db.get_connection() as conn:
#             item = conn.execute("""
#                 SELECT * FROM batch_items 
#                 WHERE id = ? AND batch_session_id = ?
#             """, (item_id, batch_id)).fetchone()
        
#         if not item:
#             raise ValueError(f"Item {item_id} not found")
        
#         item = dict(item)
        
#         # # ALWAYS get current preset inputs (this is the fix!)
#         # preset_name = item.get('preset_name', 'default')
#         # preset_inputs = self.get_preset(batch_id, preset_name)
#         # if not preset_inputs:
#         #     preset_inputs = self._get_default_inputs()

#         # Get inputs from item's own storage
#         preset_inputs = self.get_item_inputs(batch_id, item_id)
        
#         # Check if session exists
#         with self.db.get_connection() as conn:
#             existing = conn.execute("""
#                 SELECT id FROM sessions 
#                 WHERE source_batch_item_id = ?
#                 ORDER BY created_at DESC
#                 LIMIT 1
#             """, (item_id,)).fetchone()
            
#             if existing:
#                 session_id = existing['id']
                
#                 # CRITICAL FIX: Update with PRESET inputs, not analysis inputs
#                 conn.execute("""
#                     UPDATE sessions 
#                     SET dataset_id = ?,
#                         current_inputs = ?,  
#                         updated_at = CURRENT_TIMESTAMP
#                     WHERE id = ?
#                 """, (
#                     item['dataset_id'],
#                     json.dumps(preset_inputs),  # USE PRESET, NOT ANALYSIS!
#                     session_id
#                 ))
                
#                 # Load analysis RESULTS if available (keep results, replace inputs)
#                 if item.get('last_analysis_id'):
#                     analysis = self.analysis_service.get_analysis(item['last_analysis_id'])
#                     if analysis and analysis.get('results'):
#                         conn.execute("""
#                             UPDATE sessions 
#                             SET current_results = ?,
#                                 grid_hash = ?
#                             WHERE id = ?
#                         """, (
#                             json.dumps(analysis.get('results', {})),
#                             analysis.get('grid_hash'),
#                             session_id
#                         ))
                
#                 conn.commit()
#                 logger.info(f"Reusing session {session_id} for item {item_id}")
#                 return session_id
        
#         # Create new session if none exists
#         with self.db.get_connection() as conn:
#             batch_name = conn.execute(
#                 "SELECT name FROM batch_sessions WHERE id = ?", 
#                 (batch_id,)
#             ).fetchone()
#             batch_name = batch_name['name'] if batch_name else 'Batch'
        
#         # Create session with preset inputs
#         session_id = self.session_service.create_session(
#             session_type='single',
#             name=f"{batch_name}: {item['filename']}",
#             dataset_id=item['dataset_id'],
#             description=f"Batch item from {batch_name}",
#             default_inputs=preset_inputs  # Use preset inputs
#         )
        
#         # Link to batch item
#         with self.db.get_connection() as conn:
#             conn.execute("""
#                 UPDATE sessions 
#                 SET source_batch_item_id = ?
#                 WHERE id = ?
#             """, (item_id, session_id))
            
#             # Load analysis results if available
#             if item.get('last_analysis_id'):
#                 analysis = self.analysis_service.get_analysis(item['last_analysis_id'])
#                 if analysis and analysis.get('results'):
#                     conn.execute("""
#                         UPDATE sessions 
#                         SET current_results = ?,
#                             grid_hash = ?
#                         WHERE id = ?
#                     """, (
#                         json.dumps(analysis.get('results', {})),
#                         analysis.get('grid_hash'),
#                         session_id
#                     ))
            
#             conn.commit()
        
#         logger.info(f"Created session {session_id} for batch item {item_id}")
#         return session_id

    

#     def process_batch_item(self, batch_id: str, item_id: str, 
#                         inputs: Dict = None) -> Tuple[str, Dict]:
#         """Process a single batch item."""
        
#         # Get item details
#         with self.db.get_connection() as conn:
#             item = conn.execute("""
#                 SELECT * FROM batch_items WHERE id = ? AND batch_session_id = ?
#             """, (item_id, batch_id)).fetchone()
        
#         if not item:
#             raise ValueError(f"Item {item_id} not found in batch {batch_id}")
        
#         item = dict(item)
#         # # Get inputs - start with preset, override with provided inputs
#         # preset_name = item.get('preset_name', 'default')
#         # preset_inputs = self.get_preset(batch_id, preset_name) or self._get_default_inputs()

#         # Get inputs from item's own storage
#         preset_inputs = self.get_item_inputs(batch_id, item_id)
        
#         # Override with any provided inputs
#         if inputs:
#             preset_inputs.update(inputs)
        
#         # Get grid data
#         dataset = self.datasets.get(item['dataset_id'])
#         grid_data = dataset.df.iloc[:, 1:].values.tolist()
        
#         # Prepare complete inputs with all calculated fields
#         complete_inputs = self._prepare_complete_inputs(preset_inputs, grid_data)
#         complete_inputs['run_cf_sensitivity'] = preset_inputs.get('run_cf_sensitivity', False)

#         min_real = complete_inputs.get('minimum_real_value_mm')
#         if min_real and min_real > 0:
#             grid_data, filtered_count = filter_grid_by_minimum(grid_data, min_real)
#             if filtered_count > 0:
#                 print(f"Batch item {item['filename']}: Filtered {filtered_count} values below {min_real:.3f} mm")
                
#         run_analyses = {
#             'collapse': complete_inputs.get('run_collapse', True),
#             'burst': complete_inputs.get('run_burst', True),
#             'cf_bottom': complete_inputs.get('run_cf_bottom', True),
#             'cf_top': complete_inputs.get('run_cf_top', True)
#         }
        
#         print(f"DEBUG: Batch processing with run_analyses: {run_analyses}")
#         print(f"DEBUG: run_cf_sensitivity: {complete_inputs.get('run_cf_sensitivity')}")

#         try:
            
            
#             # Run analysis with complete inputs
#             analysis_id, results = self.analysis_service.run_analysis(
#                 analysis_type='corrosion_lml',
#                 session_id=None,
#                 dataset_id=item['dataset_id'],
#                 inputs=complete_inputs,
#                 grid_data=grid_data,
#                 batch_item_id=item_id,  # Pass batch item ID
#                 run_analyses=run_analyses
#             )
            
#             # The analysis service will handle updating the batch item
            
#             logger.info(f"Completed batch item {item_id}: analysis {analysis_id}")
#             return analysis_id, results
            
#         except Exception as e:
#             # Update item with error
#             with self.db.get_connection() as conn:
#                 conn.execute("""
#                     UPDATE batch_items 
#                     SET status = 'error',
#                         error_message = ?
#                     WHERE id = ?
#                 """, (str(e), item_id))
#                 conn.commit()
            
#             logger.error(f"Failed to process item {item_id}: {str(e)}")
#             raise

    
#     def _get_default_inputs(self) -> Dict:
#         """Get default calculation inputs."""
#         from app.services.calc_engine import CalcInputs
#         defaults = CalcInputs()
#         return defaults.__dict__
    
#     def get_batch_info_for_item(self, batch_item_id: str) -> Optional[Dict]:
#         """Get batch information for a specific batch item."""
#         with self.db.get_connection() as conn:
#             result = conn.execute("""
#                 SELECT bi.*, bs.name as batch_name, bs.id as batch_session_id
#                 FROM batch_items bi
#                 JOIN batch_sessions bs ON bi.batch_session_id = bs.id
#                 WHERE bi.id = ?
#             """, (batch_item_id,)).fetchone()
        
#         return dict(result) if result else None

#     def update_batch_item_results(self, batch_item_id: str, results: Dict) -> None:
#         """Update batch item with new calculation results."""
        
#         # Extract values
#         collapse_rl = results.get('ep_remaining_life_years')
#         burst_rl = results.get('ip_remaining_life_years')
#         cf_bottom_rl = results.get('min_rl_cf_bottom_years')
#         cf_top_rl = results.get('min_rl_cf_top_years')
        
#         cf_bottom_sens_rl = results.get('min_rl_cf_bottom_sens_years')
#         cf_top_sens_rl = results.get('min_rl_cf_top_sens_years')

#         # These would come from the window results if sensitivity was run
#         if 'windows' in results:
#             for analysis_type in ['cf_bottom', 'cf_top']:
#                 if analysis_type in results['windows']:
#                     windows = results['windows'][analysis_type]
#                     sens_values = []
                    
#                     for window in windows:
#                         if window.get('sensitivity'):
#                             sens = window['sensitivity']
#                             if isinstance(sens, dict) and 'critical_remaining_life' in sens:
#                                 sens_values.append(sens['critical_remaining_life'])
#                             elif hasattr(sens, 'critical_remaining_life'):
#                                 sens_values.append(sens.critical_remaining_life)
                    
#                     if sens_values:
#                         min_sens_rl = min(sens_values)
#                         if analysis_type == 'cf_bottom':
#                             cf_bottom_sens_rl = min_sens_rl
#                         else:
#                             cf_top_sens_rl = min_sens_rl
                            
#         # Debug print
#         print(f"DEBUG: Updating batch item {batch_item_id}")
#         print(f"  collapse_rl: {collapse_rl}")
#         print(f"  burst_rl: {burst_rl}")
#         print(f"  cf_bottom_rl: {cf_bottom_rl}")
#         print(f"  cf_top_rl: {cf_top_rl}")
#         print(f"  cf_bottom_sens_rl: {cf_bottom_sens_rl}")
#         print(f"  cf_top_sens_rl: {cf_top_sens_rl}")

#         # Calculate min_rl - ensure we handle None and numeric values correctly
#         values_list = [collapse_rl, burst_rl, cf_bottom_rl, cf_top_rl, cf_bottom_sens_rl, cf_top_sens_rl]
#         numeric_values = [v for v in values_list if v is not None and not isinstance(v, bool)]
        
#         if numeric_values:
#             min_rl = min(numeric_values)
#         else:
#             min_rl = None
        
#         print(f"  calculated min_rl: {min_rl}")
        
#         summary = {
#             'collapse_rl': collapse_rl,
#             'burst_rl': burst_rl,
#             'cf_bottom_rl': cf_bottom_rl,
#             'cf_top_rl': cf_top_rl,
#             'cf_bottom_sens_rl': cf_bottom_sens_rl, 
#             'cf_top_sens_rl': cf_top_sens_rl,    
#             'min_rl': min_rl
#         }
        
#         import json
#         print(f"  summary JSON: {json.dumps(summary)}")
        
#         with self.db.get_connection() as conn:
#             conn.execute("""
#                 UPDATE batch_items 
#                 SET results_summary = ?,
#                     status = 'complete',
#                     completed_at = CURRENT_TIMESTAMP
#                 WHERE id = ?
#             """, (json.dumps(summary), batch_item_id))
#             conn.commit()
            
#             # Verify the update
#             updated = conn.execute(
#                 "SELECT results_summary FROM batch_items WHERE id = ?",
#                 (batch_item_id,)
#             ).fetchone()
#             print(f"  DB verification: {updated['results_summary']}")


#     def get_adjacent_batch_item(self, batch_session_id: str, current_item_id: str, direction: int) -> Optional[Dict]:
#         """Get adjacent batch item (direction: -1 for prev, 1 for next)."""
#         with self.db.get_connection() as conn:
#             items = conn.execute("""
#                 SELECT id, filename, created_at 
#                 FROM batch_items 
#                 WHERE batch_session_id = ?
#                 ORDER BY created_at
#             """, (batch_session_id,)).fetchall()
        
#         current_idx = next((i for i, item in enumerate(items) 
#                         if item['id'] == current_item_id), None)
        
#         if current_idx is None:
#             return None
        
#         new_idx = current_idx + direction
#         if 0 <= new_idx < len(items):
#             return dict(items[new_idx])
#         return None
    
#     # app/services/batch_service.py - add these methods
#     def sync_session_to_batch_item(self, session_id):
#         """Sync changes from a session back to its batch item."""
#         session = self.session_service.get_session(session_id)
#         metadata = session.get('metadata', {})
        
#         batch_id = metadata.get('batch_id')
#         item_id = metadata.get('batch_item_id')
        
#         if not batch_id or not item_id:
#             return False
        
#         # Get current inputs from session
#         inputs = session.get('inputs', {})
        
#         # Update the batch item's preset with new inputs
#         item = self.get_batch_item(batch_id, item_id)
#         if item:
#             # Create a custom preset for this item with updated inputs
#             # custom_preset_name = f"updated_{item_id[:8]}"
#             # self.save_preset(batch_id, custom_preset_name, inputs)
#             # self.update_item_preset(batch_id, item_id, custom_preset_name)

#             # Update item's inputs directly
#             with self.db.get_connection() as conn:
#                 conn.execute(
#                     "UPDATE batch_items SET inputs = ? WHERE id = ?",
#                     (json.dumps(inputs), item_id)
#                 )
#                 conn.commit()
            
#             # If inputs changed significantly, mark as pending for re-run
#             if item['status'] == 'complete':
#                 self.update_item_status(batch_id, item_id, 'pending')
            
#             return True
        
#         return False

#     def get_batch_item(self, batch_id, item_id):
#         """Get a specific batch item."""
#         batch = self.get_batch_session(batch_id)
#         if batch:
#             return next((i for i in batch['items'] if i['id'] == item_id), None)
#         return None

#     def update_item_status(self, batch_id, item_id, status):
#         """Update the status of a batch item."""
#         with self.db.get_connection() as conn:
#             # Just update status without updated_at since that column doesn't exist
#             conn.execute(
#                 "UPDATE batch_items SET status = ? WHERE id = ?",
#                 (status, item_id)
#             )
#             conn.commit()


#     # app/services/batch_service.py
#     def _prepare_complete_inputs(self, user_inputs: Dict, grid_data: list) -> Dict:
#         """Prepare complete inputs with all calculated fields for calc engine."""
        
#         # Start with defaults
#         from app.services.calc_engine import CalcInputs
#         result = CalcInputs().__dict__.copy()
        
#         # Apply user inputs (overriding defaults)
#         for key, value in user_inputs.items():
#             if value is not None and value != '-' and value != '':
#                 result[key] = value
        
#         MM_PER_IN = 25.4
#         PSI_PER_FT_MUD_PER_PPG = 0.052
#         PSI_PER_FT_WATER = 0.445
        
#         # 1. Reference WT = nominal * 25.4
#         if 'nominal_wall_in' in result:
#             result['reference_wall_thickness_mm'] = round(result['nominal_wall_in'] * MM_PER_IN, 3)
        
#         # 2. GML ALWAYS mirrors LML
#         if 'corrosion_rate_lml_mm_per_yr' in result:
#             result['corrosion_rate_gml_mm_per_yr'] = result['corrosion_rate_lml_mm_per_yr']
        
#         # 3. Calculate c_mm from grid (NOT c_factor!)
#         if grid_data:
#             c_value = round(self._derive_c_mm(
#                 grid_data,
#                 result.get('external_diameter_in', 0),
#                 result.get('internal_diameter_in', 0),
#                 result.get('nominal_wall_in', 0)
#             ), 3)
#             result['c_mm'] = c_value  # Engine expects c_mm
#             result['c_factor'] = c_value  # UI expects c_factor
        
#         # 4. Calculate all pressure fields
#         if all(k in result for k in ['top_internal_pressure_psi', 'internal_mud_ppg', 'water_depth_ft']):
#             top_internal = result.get('top_internal_pressure_psi', 0)
#             mud_ppg = result.get('internal_mud_ppg', 0)
#             water_depth = result.get('water_depth_ft', 0)
            
#             result['bottom_internal_pressure_psi'] = round(
#                 top_internal + (mud_ppg * PSI_PER_FT_MUD_PER_PPG * water_depth), 3
#             )
#             result['bottom_external_pressure_psi'] = round(
#                 PSI_PER_FT_WATER * water_depth, 3
#             )
#             result['differential_pressure_psi'] = round(
#                 result['bottom_internal_pressure_psi'] - result['bottom_external_pressure_psi'], 3
#             )
        
#         # 5. Ensure run flags are set
#         result['run_collapse'] = result.get('run_collapse', True)
#         result['run_burst'] = result.get('run_burst', True)
#         result['run_cf_bottom'] = result.get('run_cf_bottom', True)
#         result['run_cf_top'] = result.get('run_cf_top', True)
#         result['run_cf_sensitivity'] = result.get('run_cf_sensitivity', False)
        
#         # 6. Ensure analysis_mode is lowercase
#         if 'mode' in result:
#             result['analysis_mode'] = result['mode'].lower()
#         elif 'analysis_mode' not in result:
#             result['analysis_mode'] = 'global'
        
#         print(f"Complete inputs prepared with c_mm={result.get('c_mm')}, "
#             f"c_factor={result.get('c_factor')}, "
#             f"GML={result.get('corrosion_rate_gml_mm_per_yr')}, "
#             f"LML={result.get('corrosion_rate_lml_mm_per_yr')}")
        
#         return result

#     def _derive_c_mm(self, grid: list, ext_in: float, int_in: float, 
#                     t_nom_in: float, default_bins: int = 64) -> float:
#         """Arc length per circumferential bin at the inner wall."""
#         import math
#         MM_PER_IN = 25.4
        
#         if (int_in or 0) > 0:
#             d_in_mm = float(int_in) * MM_PER_IN
#         else:
#             d_in_mm = max(0.0, (float(ext_in) - 2.0 * float(t_nom_in)) * MM_PER_IN)
        
#         if grid and len(grid) and len(grid[0]):
#             n_rows, n_cols = len(grid), len(grid[0])
#             N = min(n_rows, n_cols)
#         else:
#             N = default_bins
        
#         if d_in_mm <= 0 or N <= 0:
#             return 0.0
        
#         return math.pi * d_in_mm / N
    

#     def remove_batch_item(self, batch_id: str, item_id: str) -> None:
#         """Remove a file from batch session and clean up all associated files."""
#         from pathlib import Path
#         import shutil
        
#         with self.db.get_connection() as conn:
#             # Get the dataset_id and analysis_id before deletion
#             item = conn.execute(
#                 "SELECT dataset_id, last_analysis_id FROM batch_items WHERE id = ? AND batch_session_id = ?",
#                 (item_id, batch_id)
#             ).fetchone()
            
#             if not item:
#                 return
            
#             dataset_id = item['dataset_id']
#             analysis_id = item['last_analysis_id']
            
#             # ✅ Delete analysis using analysis service (handles Parquet cleanup)
#             if analysis_id:
#                 try:
#                     self.analysis_service._delete_analysis(analysis_id, conn)
#                     logger.info(f"Deleted analysis {analysis_id} and its files")
#                 except Exception as e:
#                     logger.warning(f"Failed to delete analysis: {e}")
            
#             # Delete sessions linked to this batch item
#             conn.execute("DELETE FROM sessions WHERE source_batch_item_id = ?", (item_id,))
            
#             # Delete the batch item
#             conn.execute(
#                 "DELETE FROM batch_items WHERE id = ? AND batch_session_id = ?",
#                 (item_id, batch_id)
#             )
#             conn.commit()
            
#             # Check if dataset is orphaned
#             other_uses = conn.execute("""
#                 SELECT COUNT(*) as count FROM (
#                     SELECT id FROM sessions WHERE dataset_id = ?
#                     UNION ALL
#                     SELECT id FROM batch_items WHERE dataset_id = ?
#                     UNION ALL
#                     SELECT id FROM analyses WHERE dataset_id = ?
#                 ) 
#             """, (dataset_id, dataset_id, dataset_id)).fetchone()
            
#             if other_uses['count'] == 0:
#                 logger.info(f"Cleaning up orphaned dataset {dataset_id}")
                
#                 # ✅ Delete dataset Parquet files from disk
#                 dataset_path = Path(f'data/datasets/{dataset_id}')
#                 if dataset_path.exists():
#                     try:
#                         shutil.rmtree(dataset_path)
#                         logger.info(f"Deleted dataset files: {dataset_path}")
#                     except Exception as e:
#                         logger.error(f"Failed to delete dataset files: {e}")
                
#                 # Delete from database
#                 try:
#                     conn.execute("DELETE FROM datasets WHERE id = ?", (dataset_id,))
#                     conn.commit()
#                 except sqlite3.IntegrityError as e:
#                     logger.warning(f"Could not delete dataset: {e}")
#                     conn.rollback()
                
#                 # Remove from cache
#                 if dataset_id in self.datasets.cache:
#                     del self.datasets.cache[dataset_id]


#     def delete_batch_session(self, batch_id: str) -> None:
#         """Delete a batch session and all associated data, including all files."""
#         from pathlib import Path
#         import shutil
        
#         with self.db.get_connection() as conn:
#             # Step 1: Get all items and their data
#             items = conn.execute(
#                 "SELECT id, dataset_id, last_analysis_id FROM batch_items WHERE batch_session_id = ?", 
#                 (batch_id,)
#             ).fetchall()
            
#             dataset_ids = [item['dataset_id'] for item in items]
#             analysis_ids = [item['last_analysis_id'] for item in items if item['last_analysis_id']]
#             item_ids = [item['id'] for item in items]
            
#             # Step 2: Break circular reference
#             conn.execute(
#                 "UPDATE batch_items SET last_analysis_id = NULL WHERE batch_session_id = ?",
#                 (batch_id,)
#             )
#             conn.commit()
            
#             # ✅ Step 3: Delete analyses using analysis service (handles Parquet cleanup)
#             for analysis_id in analysis_ids:
#                 try:
#                     self.analysis_service._delete_analysis(analysis_id, conn)
#                     logger.info(f"Deleted analysis {analysis_id} and its files")
#                 except Exception as e:
#                     logger.warning(f"Failed to delete analysis {analysis_id}: {e}")
            
#             conn.commit()
            
#             # Step 4: Delete sessions linked to batch items
#             for item_id in item_ids:
#                 try:
#                     conn.execute("DELETE FROM sessions WHERE source_batch_item_id = ?", (item_id,))
#                 except Exception as e:
#                     logger.warning(f"Failed to delete sessions for item {item_id}: {e}")
            
#             conn.commit()
            
#             # Step 5: Delete batch presets
#             conn.execute("DELETE FROM batch_presets WHERE batch_session_id = ?", (batch_id,))
            
#             # Step 6: Delete batch items
#             conn.execute("DELETE FROM batch_items WHERE batch_session_id = ?", (batch_id,))
            
#             # Step 7: Delete batch session
#             conn.execute("DELETE FROM batch_sessions WHERE id = ?", (batch_id,))
            
#             conn.commit()
            
#             # Step 8: Clean up orphaned datasets
#             for dataset_id in dataset_ids:
#                 other_uses = conn.execute("""
#                     SELECT COUNT(*) as count FROM (
#                         SELECT id FROM sessions WHERE dataset_id = ?
#                         UNION ALL
#                         SELECT id FROM batch_items WHERE dataset_id = ?
#                         UNION ALL
#                         SELECT id FROM analyses WHERE dataset_id = ?
#                     ) 
#                 """, (dataset_id, dataset_id, dataset_id)).fetchone()
                
#                 if other_uses['count'] == 0:
#                     logger.info(f"Cleaning up orphaned dataset {dataset_id}")
                    
#                     # ✅ Delete dataset Parquet files from disk
#                     dataset_path = Path(f'data/datasets/{dataset_id}')
#                     if dataset_path.exists():
#                         try:
#                             shutil.rmtree(dataset_path)
#                             logger.info(f"Deleted dataset files: {dataset_path}")
#                         except Exception as e:
#                             logger.error(f"Failed to delete dataset files: {e}")
                    
#                     # Delete from database
#                     try:
#                         conn.execute("DELETE FROM datasets WHERE id = ?", (dataset_id,))
#                         conn.commit()
#                     except sqlite3.IntegrityError as e:
#                         logger.warning(f"Could not delete dataset {dataset_id}: {e}")
#                         conn.rollback()
                    
#                     # Remove from cache
#                     if dataset_id in self.datasets.cache:
#                         del self.datasets.cache[dataset_id]
            
#             logger.info(f"Successfully deleted batch session {batch_id}")

#     def get_last_batch_id(self) -> str:
#         """Get the ID of the most recently created batch."""
#         with self.db.get_connection() as conn:
#             result = conn.execute(
#                 "SELECT id FROM batch_sessions ORDER BY created_at DESC LIMIT 1"
#             ).fetchone()
#             return result['id'] if result else None
        

#     def is_item_compressed(self, batch_id: str, item_id: str) -> bool:
#         """Check if item is already compressed."""
#         with self.db.get_connection() as conn:
#             result = conn.execute("""
#                 SELECT is_compressed FROM batch_items 
#                 WHERE batch_session_id = ? AND id = ?
#             """, (batch_id, item_id)).fetchone()  # ✅ Changed batch_id to batch_session_id
#             return bool(result and result['is_compressed'])

#     def mark_item_compressed(self, batch_id: str, item_id: str, 
#                             original_size: str, compressed_size: str):
#         """Mark an item as compressed."""
#         with self.db.get_connection() as conn:
#             conn.execute("""
#                 UPDATE batch_items 
#                 SET is_compressed = 1,
#                     compressed_at = CURRENT_TIMESTAMP,
#                     original_grid_size = ?,
#                     compressed_grid_size = ?
#                 WHERE batch_session_id = ? AND id = ?
#             """, (original_size, compressed_size, batch_id, item_id))























# # app/services/batch_service.py
# from typing import Dict, List, Optional, Tuple, Any
# import uuid
# import json
# from datetime import datetime
# import logging
# import math 
# import sqlite3 

# logger = logging.getLogger(__name__)


# def filter_grid_by_minimum(grid: list, min_value: float) -> tuple:
#     """Filter grid values below minimum, replacing with None."""
#     if min_value is None or min_value <= 0:
#         return grid, 0
    
#     filtered = []
#     filtered_count = 0
    
#     for row in grid:
#         filtered_row = []
#         for val in row:
#             if val is None:
#                 filtered_row.append(None)
#             else:
#                 try:
#                     if float(val) < min_value:
#                         filtered_row.append(None)
#                         filtered_count += 1
#                     else:
#                         filtered_row.append(val)
#                 except (TypeError, ValueError):
#                     filtered_row.append(None)
#                     filtered_count += 1
#         filtered.append(filtered_row)
    
#     return filtered, filtered_count


# class BatchService:
#     """Service for managing batch processing operations."""
    
#     def __init__(self, db, analysis_service, session_service, datasets):
#         self.db = db
#         self.analysis_service = analysis_service
#         self.session_service = session_service
#         self.datasets = datasets
    
#     # =======================================================================
#     # BATCH SESSION MANAGEMENT
#     # =======================================================================
    
#     def create_batch_session(self, name: str = None, description: str = None) -> str:
#         """Create a new batch processing session."""
#         batch_id = str(uuid.uuid4())
        
#         if not name:
#             name = f"Batch {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        
#         with self.db.get_connection() as conn:
#             conn.execute("""
#                 INSERT INTO batch_sessions (id, name, description, created_at)
#                 VALUES (?, ?, ?, CURRENT_TIMESTAMP)
#             """, (batch_id, name, description))
            
#             # Create default preset template
#             preset_id = str(uuid.uuid4())
#             default_inputs = self._get_default_inputs()
            
#             conn.execute("""
#                 INSERT INTO batch_presets (id, batch_session_id, name, inputs, is_default)
#                 VALUES (?, ?, 'default', ?, 1)
#             """, (preset_id, batch_id, json.dumps(default_inputs)))
            
#             conn.commit()
        
#         logger.info(f"Created batch session: {batch_id}")
#         return batch_id
    
#     def list_batch_sessions(self, limit: int = 50) -> List[Dict]:
#         """List all batch sessions with summary statistics."""
#         with self.db.get_connection() as conn:
#             sessions = conn.execute("""
#                 SELECT 
#                     bs.id,
#                     bs.name,
#                     bs.description,
#                     bs.status,
#                     bs.created_at,
#                     bs.updated_at,
#                     COUNT(bi.id) as total_files,
#                     SUM(CASE WHEN bi.status = 'complete' THEN 1 ELSE 0 END) as completed,
#                     SUM(CASE WHEN bi.status = 'pending' THEN 1 ELSE 0 END) as pending,
#                     SUM(CASE WHEN bi.status = 'error' THEN 1 ELSE 0 END) as errors
#                 FROM batch_sessions bs
#                 LEFT JOIN batch_items bi ON bs.id = bi.batch_session_id
#                 GROUP BY bs.id
#                 ORDER BY bs.created_at DESC
#                 LIMIT ?
#             """, (limit,)).fetchall()
        
#         return [dict(s) for s in sessions]
    
#     def get_batch_session(self, batch_id: str, include_items: bool = True) -> Optional[Dict]:
#         """Get batch session with optional items."""
#         with self.db.get_connection() as conn:
#             session = conn.execute(
#                 "SELECT * FROM batch_sessions WHERE id = ?", 
#                 (batch_id,)
#             ).fetchone()
            
#             if not session:
#                 return None
            
#             result = dict(session)
            
#             if include_items:
#                 items = conn.execute("""
#                     SELECT bi.*, a.summary as analysis_summary
#                     FROM batch_items bi
#                     LEFT JOIN analyses a ON bi.last_analysis_id = a.id
#                     WHERE bi.batch_session_id = ?
#                     ORDER BY bi.created_at
#                 """, (batch_id,)).fetchall()
                
#                 result['items'] = [dict(item) for item in items]
                
#                 # Include presets for preset manager
#                 presets = conn.execute("""
#                     SELECT * FROM batch_presets
#                     WHERE batch_session_id = ?
#                 """, (batch_id,)).fetchall()
                
#                 result['presets'] = {
#                     p['name']: json.loads(p['inputs']) 
#                     for p in presets
#                 }
        
#         return result
    
#     def delete_batch_session(self, batch_id: str) -> None:
#         """Delete a batch session and all associated data."""
#         from pathlib import Path
#         import shutil
        
#         with self.db.get_connection() as conn:
#             items = conn.execute(
#                 "SELECT id, dataset_id, last_analysis_id FROM batch_items WHERE batch_session_id = ?", 
#                 (batch_id,)
#             ).fetchall()
            
#             dataset_ids = [item['dataset_id'] for item in items]
#             analysis_ids = [item['last_analysis_id'] for item in items if item['last_analysis_id']]
#             item_ids = [item['id'] for item in items]
            
#             # Break circular reference
#             conn.execute(
#                 "UPDATE batch_items SET last_analysis_id = NULL WHERE batch_session_id = ?",
#                 (batch_id,)
#             )
#             conn.commit()
            
#             # Delete analyses
#             for analysis_id in analysis_ids:
#                 try:
#                     self.analysis_service._delete_analysis(analysis_id, conn)
#                 except Exception as e:
#                     logger.warning(f"Failed to delete analysis {analysis_id}: {e}")
            
#             conn.commit()
            
#             # Delete sessions linked to batch items
#             for item_id in item_ids:
#                 try:
#                     conn.execute("DELETE FROM sessions WHERE source_batch_item_id = ?", (item_id,))
#                 except Exception as e:
#                     logger.warning(f"Failed to delete sessions for item {item_id}: {e}")
            
#             conn.commit()
            
#             # Delete batch data
#             conn.execute("DELETE FROM batch_presets WHERE batch_session_id = ?", (batch_id,))
#             conn.execute("DELETE FROM batch_items WHERE batch_session_id = ?", (batch_id,))
#             conn.execute("DELETE FROM batch_sessions WHERE id = ?", (batch_id,))
#             conn.commit()
            
#             # Clean up orphaned datasets
#             for dataset_id in dataset_ids:
#                 self._cleanup_orphaned_dataset(conn, dataset_id)
            
#             logger.info(f"Deleted batch session {batch_id}")

#     def get_last_batch_id(self) -> str:
#         """Get the ID of the most recently created batch."""
#         with self.db.get_connection() as conn:
#             result = conn.execute(
#                 "SELECT id FROM batch_sessions ORDER BY created_at DESC LIMIT 1"
#             ).fetchone()
#             return result['id'] if result else None

#     # =======================================================================
#     # FILE / ITEM MANAGEMENT
#     # =======================================================================

#     def add_files_to_batch(self, batch_id: str, files: list) -> list:
#         """Add files to batch. Each item gets its own copy of inputs."""
#         if not files:
#             return []
        
#         item_ids = []
        
#         for filename, content in files:
#             try:
#                 # Create dataset
#                 dataset_id = self.datasets.save_from_bytes(
#                     file_content=content,
#                     filename=filename
#                 )
                
#                 # Verify dataset
#                 with self.db.get_connection() as conn:
#                     ds_check = conn.execute(
#                         "SELECT id FROM datasets WHERE id = ?",
#                         (dataset_id,)
#                     ).fetchone()
                    
#                     if not ds_check:
#                         raise ValueError(f"Dataset {dataset_id} not found after creation")
                
#                 # Create batch item with its own inputs copy
#                 item_id = str(uuid.uuid4())
                
#                 with self.db.get_connection() as conn:
#                     default_inputs = self.get_preset(batch_id, 'default') or self._get_default_inputs()

#                     conn.execute("""
#                         INSERT INTO batch_items 
#                         (id, batch_session_id, dataset_id, filename, preset_name, inputs, status, created_at)
#                         VALUES (?, ?, ?, ?, 'default', ?, 'pending', CURRENT_TIMESTAMP)
#                     """, (item_id, batch_id, dataset_id, filename, json.dumps(default_inputs)))
                    
#                     conn.commit()
                
#                 item_ids.append(item_id)
#                 logger.debug(f"Added file {filename} to batch")
                
#             except Exception as e:
#                 logger.error(f"Failed to add {filename}: {e}")
#                 continue
        
#         return item_ids
    
#     def remove_batch_item(self, batch_id: str, item_id: str) -> None:
#         """Remove a file from batch session and clean up associated data."""
#         from pathlib import Path
#         import shutil
        
#         with self.db.get_connection() as conn:
#             item = conn.execute(
#                 "SELECT dataset_id, last_analysis_id FROM batch_items WHERE id = ? AND batch_session_id = ?",
#                 (item_id, batch_id)
#             ).fetchone()
            
#             if not item:
#                 return
            
#             dataset_id = item['dataset_id']
#             analysis_id = item['last_analysis_id']
            
#             # Delete analysis
#             if analysis_id:
#                 try:
#                     self.analysis_service._delete_analysis(analysis_id, conn)
#                 except Exception as e:
#                     logger.warning(f"Failed to delete analysis: {e}")
            
#             # Delete linked sessions
#             conn.execute("DELETE FROM sessions WHERE source_batch_item_id = ?", (item_id,))
            
#             # Delete the batch item
#             conn.execute(
#                 "DELETE FROM batch_items WHERE id = ? AND batch_session_id = ?",
#                 (item_id, batch_id)
#             )
#             conn.commit()
            
#             # Clean up orphaned dataset
#             self._cleanup_orphaned_dataset(conn, dataset_id)

#     def get_batch_item(self, batch_id: str, item_id: str) -> Optional[Dict]:
#         """Get a specific batch item."""
#         with self.db.get_connection() as conn:
#             item = conn.execute("""
#                 SELECT * FROM batch_items 
#                 WHERE id = ? AND batch_session_id = ?
#             """, (item_id, batch_id)).fetchone()
        
#         return dict(item) if item else None

#     def get_adjacent_batch_item(self, batch_session_id: str, current_item_id: str, direction: int) -> Optional[Dict]:
#         """Get adjacent batch item (direction: -1 for prev, 1 for next)."""
#         with self.db.get_connection() as conn:
#             items = conn.execute("""
#                 SELECT id, filename, created_at 
#                 FROM batch_items 
#                 WHERE batch_session_id = ?
#                 ORDER BY created_at
#             """, (batch_session_id,)).fetchall()
        
#         current_idx = next((i for i, item in enumerate(items) 
#                         if item['id'] == current_item_id), None)
        
#         if current_idx is None:
#             return None
        
#         new_idx = current_idx + direction
#         if 0 <= new_idx < len(items):
#             return dict(items[new_idx])
#         return None

#     def update_item_status(self, batch_id: str, item_id: str, status: str) -> None:
#         """Update the status of a batch item."""
#         with self.db.get_connection() as conn:
#             conn.execute(
#                 "UPDATE batch_items SET status = ? WHERE id = ?",
#                 (status, item_id)
#             )
#             conn.commit()

#     # =======================================================================
#     # ITEM INPUTS MANAGEMENT (per-item storage)
#     # =======================================================================
    
#     def get_item_inputs(self, batch_id: str, item_id: str) -> Dict:
#         """Get item's own inputs, fallback to preset for pre-migration items."""
#         with self.db.get_connection() as conn:
#             item = conn.execute(
#                 "SELECT inputs, preset_name FROM batch_items WHERE id = ? AND batch_session_id = ?",
#                 (item_id, batch_id)
#             ).fetchone()
        
#         if not item:
#             return self._get_default_inputs()
        
#         if item['inputs']:
#             return json.loads(item['inputs'])
        
#         # Fallback for pre-migration items
#         return self.get_preset(batch_id, item['preset_name']) or self._get_default_inputs()

#     def get_all_item_inputs(self, batch_id: str) -> Dict[str, Dict]:
#         """
#         Get inputs for all items in a batch with a single query.
#         Use this instead of calling get_item_inputs in a loop.
        
#         Returns: {item_id: inputs_dict, ...}
#         """
#         with self.db.get_connection() as conn:
#             items = conn.execute(
#                 "SELECT id, inputs, preset_name FROM batch_items WHERE batch_session_id = ?",
#                 (batch_id,)
#             ).fetchall()
        
#         result = {}
#         default_inputs = None  # Lazy load
        
#         for item in items:
#             if item['inputs']:
#                 result[item['id']] = json.loads(item['inputs'])
#             else:
#                 # Fallback for pre-migration items
#                 preset = self.get_preset(batch_id, item['preset_name'])
#                 if preset:
#                     result[item['id']] = preset
#                 else:
#                     if default_inputs is None:
#                         default_inputs = self._get_default_inputs()
#                     result[item['id']] = default_inputs
        
#         return result

#     def update_item_inputs(self, batch_id: str, item_id: str, updates: Dict) -> None:
#         """Update specific fields in item's own inputs."""
#         current = self.get_item_inputs(batch_id, item_id)
#         current.update(updates)
        
#         with self.db.get_connection() as conn:
#             conn.execute(
#                 "UPDATE batch_items SET inputs = ? WHERE id = ? AND batch_session_id = ?",
#                 (json.dumps(current), item_id, batch_id)
#             )
#             conn.commit()

#     # =======================================================================
#     # PRESET MANAGEMENT (for templates and future preset manager)
#     # =======================================================================
    
#     def get_preset(self, batch_id: str, preset_name: str) -> Optional[Dict]:
#         """
#         Get preset template by name.
#         Used for: default template, preset manager.
#         """
#         with self.db.get_connection() as conn:
#             preset = conn.execute("""
#                 SELECT inputs FROM batch_presets
#                 WHERE batch_session_id = ? AND name = ?
#             """, (batch_id, preset_name)).fetchone()
        
#         if preset:
#             return json.loads(preset['inputs'])
#         return None
    
#     def save_preset(self, batch_id: str, preset_name: str, inputs: Dict) -> str:
#         """
#         Save or update a preset template.
#         Used for: updating default template, preset manager.
#         """
#         preset_id = str(uuid.uuid4())
#         clean_inputs = self._sanitize_preset_inputs(inputs)

#         with self.db.get_connection() as conn:
#             existing = conn.execute("""
#                 SELECT id FROM batch_presets 
#                 WHERE batch_session_id = ? AND name = ?
#             """, (batch_id, preset_name)).fetchone()
            
#             if existing:
#                 conn.execute("""
#                     UPDATE batch_presets 
#                     SET inputs = ?
#                     WHERE batch_session_id = ? AND name = ?
#                 """, (json.dumps(clean_inputs), batch_id, preset_name))
#                 preset_id = existing['id']
#             else:
#                 conn.execute("""
#                     INSERT INTO batch_presets 
#                     (id, batch_session_id, name, inputs)
#                     VALUES (?, ?, ?, ?)
#                 """, (preset_id, batch_id, preset_name, json.dumps(clean_inputs)))
            
#             conn.commit()
        
#         return preset_id

#     def delete_preset(self, batch_id: str, preset_name: str) -> bool:
#         """
#         Delete a preset template (except 'default').
#         Used for: preset manager.
#         """
#         if preset_name == 'default':
#             return False  # Cannot delete default preset
        
#         with self.db.get_connection() as conn:
#             conn.execute("""
#                 DELETE FROM batch_presets 
#                 WHERE batch_session_id = ? AND name = ?
#             """, (batch_id, preset_name))
#             conn.commit()
        
#         return True

#     def list_presets(self, batch_id: str) -> List[Dict]:
#         """
#         List all presets for a batch.
#         Used for: preset manager.
#         """
#         with self.db.get_connection() as conn:
#             presets = conn.execute("""
#                 SELECT id, name, is_default, created_at 
#                 FROM batch_presets
#                 WHERE batch_session_id = ?
#                 ORDER BY is_default DESC, name
#             """, (batch_id,)).fetchall()
        
#         return [dict(p) for p in presets]

#     def update_item_preset_label(self, batch_id: str, item_id: str, preset_name: str) -> None:
#         """
#         Update the preset label for display purposes.
#         The actual inputs are stored in item.inputs column.
#         Used for: tracking which preset an item was based on.
#         """
#         with self.db.get_connection() as conn:
#             conn.execute("""
#                 UPDATE batch_items 
#                 SET preset_name = ?
#                 WHERE id = ? AND batch_session_id = ?
#             """, (preset_name, item_id, batch_id))
#             conn.commit()

#     def apply_preset_to_items(self, batch_id: str, preset_name: str, item_ids: List[str]) -> int:
#         """
#         Apply a preset template to multiple items.
#         Used for: preset manager, bulk apply.
#         """
#         preset = self.get_preset(batch_id, preset_name)
#         if not preset:
#             return 0
        
#         count = 0
#         for item_id in item_ids:
#             current = self.get_item_inputs(batch_id, item_id)
#             current.update(preset)
            
#             with self.db.get_connection() as conn:
#                 conn.execute("""
#                     UPDATE batch_items 
#                     SET inputs = ?, preset_name = ?
#                     WHERE id = ? AND batch_session_id = ?
#                 """, (json.dumps(current), preset_name, item_id, batch_id))
#                 conn.commit()
            
#             count += 1
        
#         return count

#     def _sanitize_preset_inputs(self, inputs: Dict) -> Dict:
#         """Remove invalid values from preset inputs before saving."""
#         sanitized = {}
#         for key, value in inputs.items():
#             if value is None or value == '' or value == '-' or value == '-':
#                 continue
#             sanitized[key] = value
#         return sanitized

#     # =======================================================================
#     # PROCESSING
#     # =======================================================================

#     def process_batch_item(self, batch_id: str, item_id: str, 
#                           inputs: Dict = None) -> Tuple[str, Dict]:
#         """Process a single batch item."""
#         with self.db.get_connection() as conn:
#             item = conn.execute("""
#                 SELECT * FROM batch_items WHERE id = ? AND batch_session_id = ?
#             """, (item_id, batch_id)).fetchone()
        
#         if not item:
#             raise ValueError(f"Item {item_id} not found in batch {batch_id}")
        
#         item = dict(item)
        
#         # Get inputs from item's own storage
#         preset_inputs = self.get_item_inputs(batch_id, item_id)
        
#         # Override with any provided inputs
#         if inputs:
#             preset_inputs.update(inputs)
        
#         # Get grid data
#         dataset = self.datasets.get(item['dataset_id'])
#         grid_data = dataset.df.iloc[:, 1:].values.tolist()
        
#         # Prepare complete inputs
#         complete_inputs = self._prepare_complete_inputs(preset_inputs, grid_data)
#         complete_inputs['run_cf_sensitivity'] = preset_inputs.get('run_cf_sensitivity', False)

#         # Apply minimum filter
#         min_real = complete_inputs.get('minimum_real_value_mm')
#         if min_real and min_real > 0:
#             grid_data, filtered_count = filter_grid_by_minimum(grid_data, min_real)
#             if filtered_count > 0:
#                 logger.debug(f"Filtered {filtered_count} values below {min_real:.3f} mm")
                
#         run_analyses = {
#             'collapse': complete_inputs.get('run_collapse', True),
#             'burst': complete_inputs.get('run_burst', True),
#             'cf_bottom': complete_inputs.get('run_cf_bottom', True),
#             'cf_top': complete_inputs.get('run_cf_top', True)
#         }

#         try:
#             analysis_id, results = self.analysis_service.run_analysis(
#                 analysis_type='corrosion_lml',
#                 session_id=None,
#                 dataset_id=item['dataset_id'],
#                 inputs=complete_inputs,
#                 grid_data=grid_data,
#                 batch_item_id=item_id,
#                 run_analyses=run_analyses
#             )
            
#             logger.info(f"Completed batch item {item_id}: analysis {analysis_id}")
#             return analysis_id, results
            
#         except Exception as e:
#             with self.db.get_connection() as conn:
#                 conn.execute("""
#                     UPDATE batch_items 
#                     SET status = 'error', error_message = ?
#                     WHERE id = ?
#                 """, (str(e), item_id))
#                 conn.commit()
            
#             logger.error(f"Failed to process item {item_id}: {e}")
#             raise

#     def update_batch_item_results(self, batch_item_id: str, results: Dict) -> None:
#         """Update batch item with calculation results."""
#         collapse_rl = results.get('ep_remaining_life_years')
#         burst_rl = results.get('ip_remaining_life_years')
#         cf_bottom_rl = results.get('min_rl_cf_bottom_years')
#         cf_top_rl = results.get('min_rl_cf_top_years')
#         cf_bottom_sens_rl = results.get('min_rl_cf_bottom_sens_years')
#         cf_top_sens_rl = results.get('min_rl_cf_top_sens_years')

#         # Extract sensitivity from windows if present
#         if 'windows' in results:
#             for analysis_type in ['cf_bottom', 'cf_top']:
#                 if analysis_type in results['windows']:
#                     windows = results['windows'][analysis_type]
#                     sens_values = []
                    
#                     for window in windows:
#                         if window.get('sensitivity'):
#                             sens = window['sensitivity']
#                             if isinstance(sens, dict) and 'critical_remaining_life' in sens:
#                                 sens_values.append(sens['critical_remaining_life'])
#                             elif hasattr(sens, 'critical_remaining_life'):
#                                 sens_values.append(sens.critical_remaining_life)
                    
#                     if sens_values:
#                         min_sens_rl = min(sens_values)
#                         if analysis_type == 'cf_bottom':
#                             cf_bottom_sens_rl = min_sens_rl
#                         else:
#                             cf_top_sens_rl = min_sens_rl

#         # Calculate min_rl
#         values_list = [collapse_rl, burst_rl, cf_bottom_rl, cf_top_rl, cf_bottom_sens_rl, cf_top_sens_rl]
#         numeric_values = [v for v in values_list if v is not None and not isinstance(v, bool)]
#         min_rl = min(numeric_values) if numeric_values else None
        
#         summary = {
#             'collapse_rl': collapse_rl,
#             'burst_rl': burst_rl,
#             'cf_bottom_rl': cf_bottom_rl,
#             'cf_top_rl': cf_top_rl,
#             'cf_bottom_sens_rl': cf_bottom_sens_rl, 
#             'cf_top_sens_rl': cf_top_sens_rl,    
#             'min_rl': min_rl
#         }
        
#         with self.db.get_connection() as conn:
#             conn.execute("""
#                 UPDATE batch_items 
#                 SET results_summary = ?, status = 'complete', completed_at = CURRENT_TIMESTAMP
#                 WHERE id = ?
#             """, (json.dumps(summary), batch_item_id))
#             conn.commit()

#     # =======================================================================
#     # SESSION <-> BATCH SYNC
#     # =======================================================================

#     def open_batch_item_in_session(self, batch_id: str, item_id: str) -> str:
#         """Create or reuse a session for viewing/editing a batch item."""
#         with self.db.get_connection() as conn:
#             item = conn.execute("""
#                 SELECT * FROM batch_items 
#                 WHERE id = ? AND batch_session_id = ?
#             """, (item_id, batch_id)).fetchone()
        
#         if not item:
#             raise ValueError(f"Item {item_id} not found")
        
#         item = dict(item)
#         preset_inputs = self.get_item_inputs(batch_id, item_id)
        
#         # Check for existing session
#         with self.db.get_connection() as conn:
#             existing = conn.execute("""
#                 SELECT id FROM sessions 
#                 WHERE source_batch_item_id = ?
#                 ORDER BY created_at DESC
#                 LIMIT 1
#             """, (item_id,)).fetchone()
            
#             if existing:
#                 session_id = existing['id']
                
#                 # Update session with current inputs
#                 conn.execute("""
#                     UPDATE sessions 
#                     SET dataset_id = ?, current_inputs = ?, updated_at = CURRENT_TIMESTAMP
#                     WHERE id = ?
#                 """, (item['dataset_id'], json.dumps(preset_inputs), session_id))
                
#                 # Load analysis results if available
#                 if item.get('last_analysis_id'):
#                     analysis = self.analysis_service.get_analysis(item['last_analysis_id'])
#                     if analysis and analysis.get('results'):
#                         conn.execute("""
#                             UPDATE sessions 
#                             SET current_results = ?, grid_hash = ?
#                             WHERE id = ?
#                         """, (json.dumps(analysis.get('results', {})), analysis.get('grid_hash'), session_id))
                
#                 conn.commit()
#                 logger.info(f"Reusing session {session_id} for item {item_id}")
#                 return session_id
        
#         # Create new session
#         with self.db.get_connection() as conn:
#             batch_name = conn.execute(
#                 "SELECT name FROM batch_sessions WHERE id = ?", 
#                 (batch_id,)
#             ).fetchone()
#             batch_name = batch_name['name'] if batch_name else 'Batch'
        
#         session_id = self.session_service.create_session(
#             session_type='single',
#             name=f"{batch_name}: {item['filename']}",
#             dataset_id=item['dataset_id'],
#             description=f"Batch item from {batch_name}",
#             default_inputs=preset_inputs
#         )
        
#         # Link to batch item
#         with self.db.get_connection() as conn:
#             conn.execute("""
#                 UPDATE sessions 
#                 SET source_batch_item_id = ?
#                 WHERE id = ?
#             """, (item_id, session_id))
            
#             if item.get('last_analysis_id'):
#                 analysis = self.analysis_service.get_analysis(item['last_analysis_id'])
#                 if analysis and analysis.get('results'):
#                     conn.execute("""
#                         UPDATE sessions 
#                         SET current_results = ?, grid_hash = ?
#                         WHERE id = ?
#                     """, (json.dumps(analysis.get('results', {})), analysis.get('grid_hash'), session_id))
            
#             conn.commit()
        
#         logger.info(f"Created session {session_id} for batch item {item_id}")
#         return session_id

#     def sync_session_to_batch_item(self, session_id: str) -> bool:
#         """Sync changes from a session back to its batch item."""
#         session = self.session_service.get_session(session_id)
#         metadata = session.get('metadata', {})
        
#         batch_id = metadata.get('batch_id')
#         item_id = metadata.get('batch_item_id')
        
#         if not batch_id or not item_id:
#             return False
        
#         inputs = session.get('inputs', {})
        
#         item = self.get_batch_item(batch_id, item_id)
#         if item:
#             with self.db.get_connection() as conn:
#                 conn.execute(
#                     "UPDATE batch_items SET inputs = ? WHERE id = ?",
#                     (json.dumps(inputs), item_id)
#                 )
#                 conn.commit()
            
#             if item['status'] == 'complete':
#                 self.update_item_status(batch_id, item_id, 'pending')
            
#             return True
        
#         return False

#     def get_batch_info_for_item(self, batch_item_id: str) -> Optional[Dict]:
#         """Get batch information for a specific batch item."""
#         with self.db.get_connection() as conn:
#             result = conn.execute("""
#                 SELECT bi.*, bs.name as batch_name, bs.id as batch_session_id
#                 FROM batch_items bi
#                 JOIN batch_sessions bs ON bi.batch_session_id = bs.id
#                 WHERE bi.id = ?
#             """, (batch_item_id,)).fetchone()
        
#         return dict(result) if result else None

#     # =======================================================================
#     # COMPRESSION
#     # =======================================================================

#     def is_item_compressed(self, batch_id: str, item_id: str) -> bool:
#         """Check if item is already compressed."""
#         with self.db.get_connection() as conn:
#             result = conn.execute("""
#                 SELECT is_compressed FROM batch_items 
#                 WHERE batch_session_id = ? AND id = ?
#             """, (batch_id, item_id)).fetchone()
#             return bool(result and result['is_compressed'])

#     def mark_item_compressed(self, batch_id: str, item_id: str, 
#                             original_size: str, compressed_size: str) -> None:
#         """Mark an item as compressed."""
#         with self.db.get_connection() as conn:
#             conn.execute("""
#                 UPDATE batch_items 
#                 SET is_compressed = 1,
#                     compressed_at = CURRENT_TIMESTAMP,
#                     original_grid_size = ?,
#                     compressed_grid_size = ?
#                 WHERE batch_session_id = ? AND id = ?
#             """, (original_size, compressed_size, batch_id, item_id))
#             conn.commit()

#     # =======================================================================
#     # PRIVATE HELPERS
#     # =======================================================================
    
#     def _get_default_inputs(self) -> Dict:
#         """Get default calculation inputs."""
#         from app.services.calc_engine import CalcInputs
#         defaults = CalcInputs()
#         return defaults.__dict__

#     def _prepare_complete_inputs(self, user_inputs: Dict, grid_data: list) -> Dict:
#         """Prepare complete inputs with all calculated fields for calc engine."""
#         from app.services.calc_engine import CalcInputs
#         result = CalcInputs().__dict__.copy()
        
#         # Apply user inputs
#         for key, value in user_inputs.items():
#             if value is not None and value != '-' and value != '':
#                 result[key] = value
        
#         MM_PER_IN = 25.4
#         PSI_PER_FT_MUD_PER_PPG = 0.052
#         PSI_PER_FT_WATER = 0.445
        
#         # Reference WT
#         if 'nominal_wall_in' in result:
#             result['reference_wall_thickness_mm'] = round(result['nominal_wall_in'] * MM_PER_IN, 3)
        
#         # GML mirrors LML
#         if 'corrosion_rate_lml_mm_per_yr' in result:
#             result['corrosion_rate_gml_mm_per_yr'] = result['corrosion_rate_lml_mm_per_yr']
        
#         # Calculate c_mm from grid
#         if grid_data:
#             c_value = round(self._derive_c_mm(
#                 grid_data,
#                 result.get('external_diameter_in', 0),
#                 result.get('internal_diameter_in', 0),
#                 result.get('nominal_wall_in', 0)
#             ), 3)
#             result['c_mm'] = c_value
#             result['c_factor'] = c_value
        
#         # Calculate pressure fields
#         if all(k in result for k in ['top_internal_pressure_psi', 'internal_mud_ppg', 'water_depth_ft']):
#             top_internal = result.get('top_internal_pressure_psi', 0)
#             mud_ppg = result.get('internal_mud_ppg', 0)
#             water_depth = result.get('water_depth_ft', 0)
            
#             result['bottom_internal_pressure_psi'] = round(
#                 top_internal + (mud_ppg * PSI_PER_FT_MUD_PER_PPG * water_depth), 3
#             )
#             result['bottom_external_pressure_psi'] = round(
#                 PSI_PER_FT_WATER * water_depth, 3
#             )
#             result['differential_pressure_psi'] = round(
#                 result['bottom_internal_pressure_psi'] - result['bottom_external_pressure_psi'], 3
#             )
        
#         # Ensure run flags
#         result['run_collapse'] = result.get('run_collapse', True)
#         result['run_burst'] = result.get('run_burst', True)
#         result['run_cf_bottom'] = result.get('run_cf_bottom', True)
#         result['run_cf_top'] = result.get('run_cf_top', True)
#         result['run_cf_sensitivity'] = result.get('run_cf_sensitivity', False)
        
#         # Ensure analysis_mode
#         if 'mode' in result:
#             result['analysis_mode'] = result['mode'].lower()
#         elif 'analysis_mode' not in result:
#             result['analysis_mode'] = 'global'
        
#         return result

#     def _derive_c_mm(self, grid: list, ext_in: float, int_in: float, 
#                     t_nom_in: float, default_bins: int = 64) -> float:
#         """Arc length per circumferential bin at the inner wall."""
#         MM_PER_IN = 25.4
        
#         if (int_in or 0) > 0:
#             d_in_mm = float(int_in) * MM_PER_IN
#         else:
#             d_in_mm = max(0.0, (float(ext_in) - 2.0 * float(t_nom_in)) * MM_PER_IN)
        
#         if grid and len(grid) and len(grid[0]):
#             n_rows, n_cols = len(grid), len(grid[0])
#             N = min(n_rows, n_cols)
#         else:
#             N = default_bins
        
#         if d_in_mm <= 0 or N <= 0:
#             return 0.0
        
#         return math.pi * d_in_mm / N

#     def _cleanup_orphaned_dataset(self, conn, dataset_id: str) -> None:
#         """Clean up dataset if no longer referenced anywhere."""
#         from pathlib import Path
#         import shutil
        
#         other_uses = conn.execute("""
#             SELECT COUNT(*) as count FROM (
#                 SELECT id FROM sessions WHERE dataset_id = ?
#                 UNION ALL
#                 SELECT id FROM batch_items WHERE dataset_id = ?
#                 UNION ALL
#                 SELECT id FROM analyses WHERE dataset_id = ?
#             ) 
#         """, (dataset_id, dataset_id, dataset_id)).fetchone()
        
#         if other_uses['count'] == 0:
#             logger.info(f"Cleaning up orphaned dataset {dataset_id}")
            
#             dataset_path = Path(f'data/datasets/{dataset_id}')
#             if dataset_path.exists():
#                 try:
#                     shutil.rmtree(dataset_path)
#                 except Exception as e:
#                     logger.error(f"Failed to delete dataset files: {e}")
            
#             try:
#                 conn.execute("DELETE FROM datasets WHERE id = ?", (dataset_id,))
#                 conn.commit()
#             except sqlite3.IntegrityError as e:
#                 logger.warning(f"Could not delete dataset: {e}")
#                 conn.rollback()
            
#             if dataset_id in self.datasets.cache:
#                 del self.datasets.cache[dataset_id]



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
    
    # def list_batch_sessions(self, limit: int = 50) -> List[Dict]:
    #     """List all batch sessions with summary statistics."""
    #     with self.db.get_connection() as conn:
    #         sessions = conn.execute("""
    #             SELECT 
    #                 bs.id,
    #                 bs.name,
    #                 bs.description,
    #                 bs.status,
    #                 bs.default_preset_id,
    #                 bs.created_at,
    #                 bs.updated_at,
    #                 COUNT(bi.id) as total_files,
    #                 SUM(CASE WHEN bi.status = 'complete' THEN 1 ELSE 0 END) as completed,
    #                 SUM(CASE WHEN bi.status = 'pending' THEN 1 ELSE 0 END) as pending,
    #                 SUM(CASE WHEN bi.status = 'error' THEN 1 ELSE 0 END) as errors
    #             FROM batch_sessions bs
    #             LEFT JOIN batch_items bi ON bs.id = bi.batch_session_id
    #             GROUP BY bs.id
    #             ORDER BY bs.created_at DESC
    #             LIMIT ?
    #         """, (limit,)).fetchall()
        
    #     return [dict(s) for s in sessions]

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

                # items = conn.execute("""
                #     SELECT bi.*, a.summary as analysis_summary
                #     FROM batch_items bi
                #     LEFT JOIN analyses a ON bi.last_analysis_id = a.id
                #     WHERE bi.batch_session_id = ?
                #     ORDER BY bi.created_at
                # """, (batch_id,)).fetchall()

                # items = conn.execute("""
                #     SELECT bi.*, a.summary as analysis_summary,
                #         CASE 
                #             WHEN bi.status != 'complete' THEN 0
                #             WHEN bi.last_analysis_id IS NULL THEN 0
                #             WHEN d.grid_hash != a.grid_hash THEN 1
                #             ELSE 0
                #         END as needs_recalc
                #     FROM batch_items bi
                #     LEFT JOIN analyses a ON bi.last_analysis_id = a.id
                #     LEFT JOIN datasets d ON bi.dataset_id = d.id
                #     WHERE bi.batch_session_id = ?
                #     ORDER BY bi.created_at
                # """, (batch_id,)).fetchall()
                
                # result['items'] = [dict(item) for item in items]
        
        return result
    
    # def delete_batch_session(self, batch_id: str) -> None:
    #     """Delete a batch session and all associated data."""

    #     with self.db.get_connection() as conn:
    #         items = conn.execute(
    #             "SELECT id, dataset_id, last_analysis_id FROM batch_items WHERE batch_session_id = ?", 
    #             (batch_id,)
    #         ).fetchall()
            
    #         dataset_ids = [item['dataset_id'] for item in items]
    #         analysis_ids = [item['last_analysis_id'] for item in items if item['last_analysis_id']]
    #         item_ids = [item['id'] for item in items]
            
    #         # Break circular reference
    #         conn.execute(
    #             "UPDATE batch_items SET last_analysis_id = NULL WHERE batch_session_id = ?",
    #             (batch_id,)
    #         )
    #         conn.commit()
            
    #         # Delete analyses
    #         for analysis_id in analysis_ids:
    #             try:
    #                 self.analysis_service._delete_analysis(analysis_id, conn)
    #             except Exception as e:
    #                 logger.warning(f"Failed to delete analysis {analysis_id}: {e}")
            
    #         conn.commit()
            
    #         # Delete sessions linked to batch items
    #         for item_id in item_ids:
    #             try:
    #                 conn.execute("DELETE FROM sessions WHERE source_batch_item_id = ?", (item_id,))
    #             except Exception as e:
    #                 logger.warning(f"Failed to delete sessions for item {item_id}: {e}")
            
    #         conn.commit()
            
    #         # Delete batch data (no more batch_presets)
    #         conn.execute("DELETE FROM batch_items WHERE batch_session_id = ?", (batch_id,))
    #         conn.execute("DELETE FROM batch_sessions WHERE id = ?", (batch_id,))
    #         conn.commit()
            
    #         # Clean up orphaned datasets
    #         for dataset_id in dataset_ids:
    #             self._cleanup_orphaned_dataset(conn, dataset_id)
            
    #         logger.info(f"Deleted batch session {batch_id}")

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
    
    # def remove_batch_item(self, batch_id: str, item_id: str) -> None:
    #     """Remove a file from batch session and clean up associated data."""
        
    #     with self.db.get_connection() as conn:
    #         item = conn.execute(
    #             "SELECT dataset_id, last_analysis_id FROM batch_items WHERE id = ? AND batch_session_id = ?",
    #             (item_id, batch_id)
    #         ).fetchone()
            
    #         if not item:
    #             return
            
    #         dataset_id = item['dataset_id']
    #         analysis_id = item['last_analysis_id']
            
    #         # Delete analysis
    #         if analysis_id:
    #             try:
    #                 self.analysis_service._delete_analysis(analysis_id, conn)
    #             except Exception as e:
    #                 logger.warning(f"Failed to delete analysis: {e}")
            
    #         # Delete linked sessions
    #         conn.execute("DELETE FROM sessions WHERE source_batch_item_id = ?", (item_id,))
            
    #         # Delete the batch item
    #         conn.execute(
    #             "DELETE FROM batch_items WHERE id = ? AND batch_session_id = ?",
    #             (item_id, batch_id)
    #         )
    #         conn.commit()
            
    #         # Clean up orphaned dataset
    #         self._cleanup_orphaned_dataset(conn, dataset_id)

    #     # Filesystem cleanup after commit and connection closed
    #     if analysis_id:
    #         try:
    #             self.analysis_service._delete_analysis_files(analysis_id)
    #         except Exception as e:
    #             logger.warning(f"Failed to delete Parquet files for {analysis_id}: {e}")


    # def remove_batch_item(self, batch_id: str, item_id: str) -> None:
    #     """Remove a file from batch session and clean up associated data."""
        
    #     with self.db.get_connection() as conn:
    #         item = conn.execute(
    #             "SELECT dataset_id, last_analysis_id FROM batch_items WHERE id = ? AND batch_session_id = ?",
    #             (item_id, batch_id)
    #         ).fetchone()
            
    #         if not item:
    #             return
            
    #         dataset_id = item['dataset_id']
            
    #         # Find ALL analyses referencing this batch item
    #         all_analyses = conn.execute(
    #             "SELECT id FROM analyses WHERE batch_item_id = ?",
    #             (item_id,)
    #         ).fetchall()
    #         all_analysis_ids = [a['id'] for a in all_analyses]
            
    #         # Include last_analysis_id in case it has NULL batch_item_id
    #         if item['last_analysis_id'] and item['last_analysis_id'] not in all_analysis_ids:
    #             all_analysis_ids.append(item['last_analysis_id'])
            
    #         # Break circular reference first
    #         conn.execute(
    #             "UPDATE batch_items SET last_analysis_id = NULL WHERE id = ?",
    #             (item_id,)
    #         )
    #         conn.commit()
            
    #         # Delete all analyses in DB
    #         for analysis_id in all_analysis_ids:
    #             try:
    #                 self.analysis_service._delete_analysis(analysis_id, conn)
    #             except Exception as e:
    #                 logger.warning(f"Failed to delete analysis {analysis_id}: {e}")
            
    #         conn.commit()
            
    #         # Delete linked sessions
    #         conn.execute("DELETE FROM sessions WHERE source_batch_item_id = ?", (item_id,))
            
    #         # Delete the batch item
    #         conn.execute(
    #             "DELETE FROM batch_items WHERE id = ? AND batch_session_id = ?",
    #             (item_id, batch_id)
    #         )
    #         conn.commit()
            
    #         # Clean up orphaned dataset
    #         self._cleanup_orphaned_dataset(conn, dataset_id)

    #     # Filesystem cleanup after DB is committed
    #     for analysis_id in all_analysis_ids:
    #         try:
    #             self.analysis_service._delete_analysis_files(analysis_id)
    #         except Exception as e:
    #             logger.warning(f"Failed to delete Parquet files for {analysis_id}: {e}")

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

        # try:
        #     analysis_id, results = self.analysis_service.run_analysis(
        #         analysis_type='corrosion_lml',
        #         session_id=None,
        #         dataset_id=item['dataset_id'],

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

    # =======================================================================
    # SESSION <-> BATCH SYNC
    # =======================================================================

    # def open_batch_item_in_session(self, batch_id: str, item_id: str) -> str:
    #     """Create or reuse a session for viewing/editing a batch item."""
    #     with self.db.get_connection() as conn:
    #         item = conn.execute("""
    #             SELECT * FROM batch_items 
    #             WHERE id = ? AND batch_session_id = ?
    #         """, (item_id, batch_id)).fetchone()
        
    #     if not item:
    #         raise ValueError(f"Item {item_id} not found")
        
    #     item = dict(item)
    #     preset_inputs = self.get_item_inputs(batch_id, item_id)
        
    #     # Check for existing session
    #     with self.db.get_connection() as conn:
    #         existing = conn.execute("""
    #             SELECT id FROM sessions 
    #             WHERE source_batch_item_id = ?
    #             ORDER BY created_at DESC
    #             LIMIT 1
    #         """, (item_id,)).fetchone()
            
    #         if existing:
    #             session_id = existing['id']
                
    #             # Update session with current inputs
    #             conn.execute("""
    #                 UPDATE sessions 
    #                 SET dataset_id = ?, current_inputs = ?, updated_at = CURRENT_TIMESTAMP
    #                 WHERE id = ?
    #             """, (item['dataset_id'], json.dumps(preset_inputs), session_id))
                
    #             # Load analysis results if available
    #             if item.get('last_analysis_id'):
    #                 analysis = self.analysis_service.get_analysis(item['last_analysis_id'])
    #                 if analysis and analysis.get('results'):
    #                     conn.execute("""
    #                         UPDATE sessions 
    #                         SET current_results = ?, grid_hash = ?
    #                         WHERE id = ?
    #                     """, (json.dumps(analysis.get('results', {})), analysis.get('grid_hash'), session_id))
                
    #             conn.commit()
    #             logger.info(f"Reusing session {session_id} for item {item_id}")
    #             return session_id
        
    #     # Create new session
    #     with self.db.get_connection() as conn:
    #         batch_name = conn.execute(
    #             "SELECT name FROM batch_sessions WHERE id = ?", 
    #             (batch_id,)
    #         ).fetchone()
    #         batch_name = batch_name['name'] if batch_name else 'Batch'
        
    #     session_id = self.session_service.create_session(
    #         session_type='single',
    #         name=f"{batch_name}: {item['filename']}",
    #         dataset_id=item['dataset_id'],
    #         description=f"Batch item from {batch_name}",
    #         default_inputs=preset_inputs
    #     )
        
    #     # Link to batch item
    #     with self.db.get_connection() as conn:
    #         conn.execute("""
    #             UPDATE sessions 
    #             SET source_batch_item_id = ?
    #             WHERE id = ?
    #         """, (item_id, session_id))
            
    #         if item.get('last_analysis_id'):
    #             analysis = self.analysis_service.get_analysis(item['last_analysis_id'])
    #             if analysis and analysis.get('results'):
    #                 conn.execute("""
    #                     UPDATE sessions 
    #                     SET current_results = ?, grid_hash = ?
    #                     WHERE id = ?
    #                 """, (json.dumps(analysis.get('results', {})), analysis.get('grid_hash'), session_id))
            
    #         conn.commit()
        
    #     logger.info(f"Created session {session_id} for batch item {item_id}")
    #     return session_id

    # =======================================================================
    # SESSION <-> BATCH SYNC
    # =======================================================================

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
        from app.services.calc_engine import CalcInputs
        defaults = CalcInputs()
        return defaults.__dict__

    def _prepare_complete_inputs(self, user_inputs: Dict, grid_data: list) -> Dict:
        """Prepare complete inputs with all calculated fields for calc engine."""
        from app.services.calc_engine import CalcInputs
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
            
            # dataset_path = Path(f'data/datasets/{dataset_id}')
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