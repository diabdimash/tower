# # app/services/core/session_service.py
# from typing import Optional, Dict, List, Any
# import uuid
# import json
# import hashlib
# import time
# from datetime import datetime
# from dataclasses import asdict, is_dataclass

# class SessionService:
#     """Manages mutable session state for analyses."""
    
#     def __init__(self, db):
#         self.db = db
    
#     # ============= Session Creation =============
    
#     def create_session(self, session_type: str, name: str, 
#                       dataset_id: Optional[str] = None,
#                       description: str = "",
#                       default_inputs: Optional[Dict] = None) -> str:
#         """Create a new analysis session."""
#         session_id = str(uuid.uuid4())
        
#         with self.db.get_connection() as conn:
#             conn.execute("""
#                 INSERT INTO sessions 
#                 (id, type, name, description, dataset_id, current_inputs, status)
#                 VALUES (?, ?, ?, ?, ?, ?, 'active')
#             """, (
#                 session_id, 
#                 session_type, 
#                 name, 
#                 description,
#                 dataset_id,  # For single mode
#                 json.dumps(default_inputs) if default_inputs else None
#             ))
        
#         return session_id
    
#     def create_single_from_batch(self, batch_session_id: str, 
#                                 batch_item_id: str) -> str:
#         """Create temporary single session for batch item editing."""
#         # Get batch item details
#         item = self.get_batch_item(batch_session_id, batch_item_id)
#         if not item:
#             raise ValueError(f"Batch item {batch_item_id} not found")
        
#         # Create linked single session
#         session_id = self.create_session(
#             session_type='single',
#             name=f"Edit: {item['filename']}",
#             dataset_id=item['dataset_id'],
#             description=f"Temporary session for batch item {batch_item_id}",
#             default_inputs=item.get('current_inputs')
#         )
        
#         # Copy current state
#         if item.get('current_results'):
#             self.update_results(
#                 session_id=session_id,
#                 inputs=item.get('current_inputs', {}),
#                 results=item.get('current_results', {}),
#                 grid_hash=item.get('grid_hash')
#             )
        
#         return session_id
    
#     # ============= Session Retrieval =============
    
#     def get_session(self, session_id: str) -> Optional[Dict]:
#         """Get complete session with state."""
#         with self.db.get_connection() as conn:
#             session = conn.execute(
#                 "SELECT * FROM sessions WHERE id = ?", 
#                 (session_id,)
#             ).fetchone()
        
#         if not session:
#             return None
        
#         result = dict(session)
        
#         # Parse JSON fields
#         if result.get('current_inputs'):
#             result['current_inputs'] = json.loads(result['current_inputs'])
#         if result.get('current_results'):
#             result['current_results'] = json.loads(result['current_results'])
        
#         # Add type-specific data
#         if result['type'] == 'batch':
#             result['items'] = self._get_batch_items(session_id)
#         elif result['type'] == 'single' and result.get('dataset_id'):
#             # Check if recalc needed
#             result['needs_recalc'] = self._check_needs_recalc(result)
        
#         return result
    
#     # def get_recent(self, limit: int = 5, session_type: Optional[str] = None) -> List[Dict]:
#     #     """Get recent sessions."""
#     #     query = """
#     #         SELECT s.*, d.source_filename 
#     #         FROM sessions s
#     #         LEFT JOIN datasets d ON s.dataset_id = d.id
#     #         WHERE s.status = 'active'
#     #     """
#     #     params = []
        
#     #     if session_type:
#     #         query += " AND s.type = ?"
#     #         params.append(session_type)
        
#     #     query += " ORDER BY s.updated_at DESC LIMIT ?"
#     #     params.append(limit)
        
#     #     sessions = self.db.execute(query, params)
        
#     #     results = []
#     #     for session in sessions:
#     #         s = dict(session)
#     #         # Add summary info
#     #         if s.get('current_results'):
#     #             s['has_results'] = True
#     #         s['needs_recalc'] = self._check_needs_recalc(s) if s['type'] == 'single' else False
#     #         results.append(s)
        
#     #     return results

#     def get_recent(self, limit: int = 5, session_type: Optional[str] = None, offset: int = 0) -> List[Dict]:
#         """Get recent sessions with optional pagination."""
#         query = """
#             SELECT s.*, d.source_filename 
#             FROM sessions s
#             LEFT JOIN datasets d ON s.dataset_id = d.id
#             WHERE s.status = 'active'
#         """
#         start = time.time()
#         params = []
        
#         if session_type:
#             query += " AND s.type = ?"
#             params.append(session_type)
        
#         query += " ORDER BY s.updated_at DESC LIMIT ? OFFSET ?"
#         params.extend([limit, offset])
        
#         print(f"Query took: {time.time() - start:.3f}s")
#         sessions = self.db.execute(query, params)
#         print(f"Execute took: {time.time() - start:.3f}s")
#         results = []
#         for session in sessions:
#             s = dict(session)
#             # Add summary info
#             if s.get('current_results'):
#                 s['has_results'] = True
#             check_start = time.time()
#             s['needs_recalc'] = self._check_needs_recalc(s) if s['type'] == 'single' else False
#             print(f"_check_needs_recalc took: {time.time() - check_start:.3f}s")
#             results.append(s)
        
#         print(f"Total get_recent took: {time.time() - start:.3f}s")
#         return results

    
    
#     # ============= State Updates =============
    
#     # def update_inputs(self, session_id: str, inputs: Dict) -> None:
#     #     """Update session inputs (marks as needs recalc)."""
#     #     inputs_json = json.dumps(inputs)
#     #     inputs_hash = self._compute_hash(inputs_json)
        
#     #     with self.db.get_connection() as conn:
#     #         conn.execute("""
#     #             UPDATE sessions 
#     #             SET current_inputs = ?,
#     #                 inputs_hash = ?,
#     #                 updated_at = CURRENT_TIMESTAMP
#     #             WHERE id = ?
#     #         """, (inputs_json, inputs_hash, session_id))



    
#     # def update_results(self, session_id: str, inputs: Dict, 
#     #                   results: Dict, grid_hash: str) -> None:
#     #     """Update session with calculation results."""
#     #     inputs_json = json.dumps(inputs)
#     #     results_json = json.dumps(self._serialize_results(results))
#     #     inputs_hash = self._compute_hash(inputs_json)
        
#     #     with self.db.get_connection() as conn:
#     #         conn.execute("""
#     #             UPDATE sessions 
#     #             SET current_inputs = ?,
#     #                 current_results = ?,
#     #                 inputs_hash = ?,
#     #                 grid_hash = ?,
#     #                 last_calculated_at = CURRENT_TIMESTAMP,
#     #                 updated_at = CURRENT_TIMESTAMP
#     #             WHERE id = ?
#     #         """, (
#     #             inputs_json,
#     #             results_json,
#     #             inputs_hash,
#     #             grid_hash,
#     #             session_id
#     #         ))

#     def update_results(self, session_id: str, inputs: dict = None, 
#                 results: dict = None, grid_hash: str = None) -> None:
#         """Update session with calculation results."""
        
#         with self.db.get_connection() as conn:
#             updates = []
#             values = []
            
#             if inputs is not None:
#                 updates.append("current_inputs = ?")
#                 values.append(json.dumps(inputs))
            
#             if results is not None:
#                 updates.append("current_results = ?")
#                 serialized_results = self._serialize_results(results)
#                 values.append(json.dumps(serialized_results))
            
#             if grid_hash is not None:
#                 updates.append("grid_hash = ?")
#                 values.append(grid_hash)
            
#             if updates:
#                 updates.append("updated_at = CURRENT_TIMESTAMP")
#                 values.append(session_id)
                
#                 query = f"""
#                     UPDATE sessions 
#                     SET {', '.join(updates)}
#                     WHERE id = ?
#                 """
                
#                 conn.execute(query, values)
#                 conn.commit()
                
#                 # Check if this session is linked to a batch item
#                 session = conn.execute(
#                     "SELECT source_batch_item_id FROM sessions WHERE id = ?",
#                     (session_id,)
#                 ).fetchone()
                
#                 # If linked to batch item, mark it for update
#                 if session and session['source_batch_item_id']:
#                     # This will be handled by the analysis service
#                     pass
    
#     def clear_results(self, session_id: str) -> None:
#         """Clear results when grid changes."""
#         with self.db.get_connection() as conn:
#             conn.execute("""
#                 UPDATE sessions 
#                 SET current_results = NULL,
#                     grid_hash = NULL,
#                     updated_at = CURRENT_TIMESTAMP
#                 WHERE id = ?
#             """, (session_id,))
    
#     # ============= Batch Operations =============
#     # Add to app/services/core/session_service.py

#     def get_or_create_batch_session(self) -> dict:
#         """Get active batch session or create new one."""
#         with self.db.get_connection() as conn:
#             # Check for existing active batch
#             row = conn.execute("""
#                 SELECT * FROM sessions 
#                 WHERE type = 'batch' AND status = 'active'
#                 ORDER BY created_at DESC LIMIT 1
#             """).fetchone()
            
#             if row:
#                 return self._parse_session(dict(row))
            
#             # Create new batch session
#             return self.create_session(
#                 session_type='batch',
#                 name=f'Batch {datetime.now().strftime("%Y-%m-%d %H:%M")}'
#             )

#     def get_batch_session(self, batch_session_id: str) -> dict:
#         """Get batch session with items."""
#         session = self.get_session(batch_session_id)
#         if session and session['type'] == 'batch':
#             # Load items
#             with self.db.get_connection() as conn:
#                 items = conn.execute("""
#                     SELECT * FROM batch_items 
#                     WHERE session_id = ?
#                     ORDER BY created_at
#                 """, (batch_session_id,)).fetchall()
                
#                 session['items'] = [dict(item) for item in items]
            
#         return session

#     def add_batch_item(self, batch_session_id: str, item: dict):
#         """Add item to batch session."""
#         with self.db.get_connection() as conn:
#             conn.execute("""
#                 INSERT INTO batch_items 
#                 (id, session_id, dataset_id, filename, status, input_preset, created_at)
#                 VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
#             """, (
#                 item['id'],
#                 batch_session_id,
#                 item['dataset_id'],
#                 item['filename'],
#                 item.get('status', 'pending'),
#                 item.get('input_preset', 'default')
#             ))

#     def update_batch_item(self, batch_session_id: str, item_id: str, updates: dict):
#         """Update batch item status."""
#         with self.db.get_connection() as conn:
#             set_clauses = []
#             values = []
            
#             for key, value in updates.items():
#                 set_clauses.append(f"{key} = ?")
#                 values.append(json.dumps(value) if isinstance(value, (dict, list)) else value)
            
#             values.extend([item_id, batch_session_id])
            
#             conn.execute(f"""
#                 UPDATE batch_items 
#                 SET {', '.join(set_clauses)}
#                 WHERE id = ? AND session_id = ?
#             """, values)
#     # def add_batch_item(self, session_id: str, dataset_id: str, 
#     #                   filename: str, order: Optional[int] = None) -> str:
#     #     """Add item to batch session."""
#     #     item_id = str(uuid.uuid4())
        
#     #     if order is None:
#     #         # Get next order number
#     #         max_order = self.db.execute_one("""
#     #             SELECT MAX(display_order) as max_order 
#     #             FROM batch_items 
#     #             WHERE session_id = ?
#     #         """, [session_id])
#     #         order = (max_order['max_order'] or 0) + 1
        
#     #     with self.db.get_connection() as conn:
#     #         conn.execute("""
#     #             INSERT INTO batch_items 
#     #             (id, session_id, dataset_id, filename, display_order, status)
#     #             VALUES (?, ?, ?, ?, ?, 'pending')
#     #         """, (item_id, session_id, dataset_id, filename, order))
        
#     #     return item_id
    
#     # def get_batch_item(self, session_id: str, item_id: str) -> Optional[Dict]:
#     #     """Get single batch item."""
#     #     item = self.db.execute_one("""
#     #         SELECT bi.*, d.grid_hash as current_grid_hash
#     #         FROM batch_items bi
#     #         JOIN datasets d ON bi.dataset_id = d.id
#     #         WHERE bi.session_id = ? AND bi.id = ?
#     #     """, [session_id, item_id])
        
#     #     if item:
#     #         result = dict(item)
#     #         # Parse JSON fields
#     #         if result.get('current_inputs'):
#     #             result['current_inputs'] = json.loads(result['current_inputs'])
#     #         if result.get('current_results'):
#     #             result['current_results'] = json.loads(result['current_results'])
            
#     #         # Check status
#     #         result['needs_recalc'] = (
#     #             result.get('grid_hash') != result.get('current_grid_hash') or
#     #             result.get('status') == 'pending'
#     #         )
#     #         return result
#     #     return None
    
#     # def update_batch_item_results(self, item_id: str, inputs: Dict,
#     #                              results: Dict, grid_hash: str) -> None:
#     #     """Update batch item after calculation."""
#     #     inputs_json = json.dumps(inputs)
#     #     results_json = json.dumps(self._serialize_results(results))
#     #     inputs_hash = self._compute_hash(inputs_json)
        
#     #     with self.db.get_connection() as conn:
#     #         conn.execute("""
#     #             UPDATE batch_items 
#     #             SET current_inputs = ?,
#     #                 current_results = ?,
#     #                 inputs_hash = ?,
#     #                 grid_hash = ?,
#     #                 status = 'calculated',
#     #                 last_calculated_at = CURRENT_TIMESTAMP
#     #             WHERE id = ?
#     #         """, (
#     #             inputs_json,
#     #             results_json,
#     #             inputs_hash,
#     #             grid_hash,
#     #             item_id
#     #         ))
    
#     # def sync_batch_item_from_single(self, batch_item_id: str, 
#     #                                single_session_id: str) -> None:
#     #     """Sync changes from single edit back to batch item."""
#     #     session = self.get_session(single_session_id)
#     #     if session and session.get('current_results'):
#     #         self.update_batch_item_results(
#     #             item_id=batch_item_id,
#     #             inputs=session['current_inputs'],
#     #             results=session['current_results'],
#     #             grid_hash=session['grid_hash']
#     #         )
    
#     # ============= Private Helpers =============
    
#     def _get_batch_items(self, session_id: str) -> List[Dict]:
#         """Get all batch items with status."""
#         items = self.db.execute("""
#             SELECT bi.*, 
#                    d.source_filename, 
#                    d.row_count, 
#                    d.col_count,
#                    d.grid_hash as current_grid_hash
#             FROM batch_items bi
#             JOIN datasets d ON bi.dataset_id = d.id
#             WHERE bi.session_id = ?
#             ORDER BY bi.display_order
#         """, [session_id])
        
#         results = []
#         for item in items:
#             i = dict(item)
#             # Check if needs recalc
#             if i['status'] == 'pending':
#                 i['needs_recalc'] = True
#             elif i.get('grid_hash') != i.get('current_grid_hash'):
#                 i['needs_recalc'] = True
#                 i['status'] = 'needs_recalc'
#             else:
#                 i['needs_recalc'] = False
#             results.append(i)
        
#         return results
    
#     # def _check_needs_recalc(self, session: Dict) -> bool:
#     #     """Check if session needs recalculation."""
#     #     if not session.get('current_results'):
#     #         return True
        
#     #     # Check grid hash
#     #     if session.get('dataset_id'):
#     #         dataset = self.db.execute_one(
#     #             "SELECT grid_hash FROM datasets WHERE id = ?",
#     #             [session['dataset_id']]
#     #         )
#     #         if dataset and dataset['grid_hash'] != session.get('grid_hash'):
#     #             return True
        
#     #     # Check inputs hash
#     #     # if session.get('current_inputs'):
#     #     #     current_hash = self._compute_hash(
#     #     #         json.dumps(session['current_inputs']) 
#     #     #         if isinstance(session['current_inputs'], dict) 
#     #     #         else session['current_inputs']
#     #     #     )
#     #     #     if current_hash != session.get('inputs_hash'):
#     #     #         print("Check2")
#     #     #         return True
        
#     #     if session.get('current_inputs') and session.get('inputs_hash'):
#     #         current_hash = self._compute_hash(session['current_inputs'])  # No need to check type
#     #         if current_hash != session.get('inputs_hash'):
#     #             print(f"Hash mismatch: {current_hash} != {session.get('inputs_hash')}")
#     #             return True
#     #     return False


#     def _check_needs_recalc(self, session: Dict) -> bool:
#         """Check if session needs recalculation."""
#         if not session.get('current_results'):
#             return True
        
#         # Check grid hash
#         if session.get('dataset_id'):
#             dataset = self.db.execute_one(
#                 "SELECT grid_hash FROM datasets WHERE id = ?",
#                 [session['dataset_id']]
#             )
#             if dataset and dataset['grid_hash'] != session.get('grid_hash'):
#                 return True
        
#         # Check inputs hash with consistent serialization
#         if session.get('current_inputs') and session.get('inputs_hash'):
#             # print(f"CHECK DEBUG - current_inputs keys: {sorted(session['current_inputs'].keys())}")
#             # print(f"CHECK DEBUG - stored inputs_hash: {session.get('inputs_hash')}")
            
#             current_hash = self._compute_hash(session['current_inputs'])
            
#             if current_hash != session.get('inputs_hash'):
#                 # print(f"Hash mismatch: {current_hash} != {session.get('inputs_hash')}")
#                 return True
        
#         return False


    
#     # def _compute_hash(self, data: str) -> str:
#     #     """Compute hash for change detection."""
#     #     return hashlib.md5(data.encode()).hexdigest()[:16]

#     def _compute_hash(self, data: Any) -> str:
#         """Compute hash for change detection."""
#         if isinstance(data, dict):
#             # Remove computed fields before hashing
#             data_copy = data.copy()
#             computed_fields = ['c_auto', 'reference_wall_thickness_mm', 
#                             'bottom_internal_pressure_psi', 'bottom_external_pressure_psi',
#                             'differential_pressure_psi', 'corrosion_rate_gml_mm_per_yr']
#             for field in computed_fields:
#                 data_copy.pop(field, None)
            
#             # DEBUG: Print what we're hashing
#             # print(f"HASH DEBUG - Keys being hashed: {sorted(data_copy.keys())}")
#             # print(f"HASH DEBUG - Sample values: pipe_type={data_copy.get('pipe_type')}, external_diameter_in={data_copy.get('external_diameter_in')}")
            
#             data_str = json.dumps(data_copy, sort_keys=True, separators=(',', ':'))
#             hash_val = hashlib.md5(data_str.encode()).hexdigest()[:16]
            
#             # print(f"HASH DEBUG - Computed hash: {hash_val}")
#             return hash_val
#         elif isinstance(data, str):
#             # If it's already JSON, parse and re-serialize to ensure consistency
#             data_dict = json.loads(data)
#             return self._compute_hash(data_dict)  # Recursive call with dict
#         else:
#             data_str = json.dumps(data, sort_keys=True, separators=(',', ':'))
        
#         return hashlib.md5(data_str.encode()).hexdigest()[:16]
    
#     # def _serialize_results(self, results: Dict) -> Dict:
#     #     """Convert numpy arrays to lists for JSON storage."""
#     #     import numpy as np
        
#     #     def convert(obj):
#     #         if isinstance(obj, np.ndarray):
#     #             return obj.tolist()
#     #         elif isinstance(obj, dict):
#     #             return {k: convert(v) for k, v in obj.items()}
#     #         elif isinstance(obj, list):
#     #             return [convert(i) for i in obj]
#     #         else:
#     #             return obj
        
#     #     return convert(results)
#     def _serialize_results(self, results):
#         """Convert results to JSON-serializable format."""
#         if results is None:
#             return None
        
#         def serialize_obj(obj):
#             """Recursively serialize objects."""
#             if is_dataclass(obj):
#                 # Convert dataclass to dict
#                 return asdict(obj)
#             elif hasattr(obj, '__dict__'):
#                 # Convert other objects to dict
#                 result = {}
#                 for k, v in obj.__dict__.items():
#                     result[k] = serialize_obj(v)
#                 return result
#             elif isinstance(obj, dict):
#                 return {k: serialize_obj(v) for k, v in obj.items()}
#             elif isinstance(obj, (list, tuple)):
#                 return [serialize_obj(item) for item in obj]
#             else:
#                 # Primitive types
#                 return obj
        
#         return serialize_obj(results)

#     def update_results(self, session_id: str, inputs: dict = None, 
#                     results: dict = None, grid_hash: str = None) -> None:
#         """Update session with calculation results."""
        
#         # Debug what we're updating
#         # print(f"UPDATE_RESULTS called for {session_id} with grid_hash={grid_hash}")
        
#         with self.db.get_connection() as conn:
#             updates = []
#             values = []
            
#             if inputs is not None:
#                 # updates.append("current_inputs = ?")
#                 # values.append(json.dumps(inputs))

#                 # updates.append("inputs_hash = ?")
#                 # values.append(self._compute_hash(json.dumps(inputs)))
#                 inputs_json = json.dumps(inputs, sort_keys=True, separators=(',', ':'))
#                 updates.append("current_inputs = ?")
#                 values.append(inputs_json)
                
#                 updates.append("inputs_hash = ?")
#                 values.append(self._compute_hash(inputs)) 
            
#             if results is not None:
#                 updates.append("current_results = ?")
#                 serialized_results = self._serialize_results(results)
#                 values.append(json.dumps(serialized_results))
            
#             if grid_hash is not None:
#                 updates.append("grid_hash = ?")
#                 values.append(grid_hash)
#                 # print(f"Adding grid_hash {grid_hash} to update")
            
#             if updates:
#                 updates.append("updated_at = CURRENT_TIMESTAMP")
#                 values.append(session_id)
                
#                 query = f"""
#                     UPDATE sessions 
#                     SET {', '.join(updates)}
#                     WHERE id = ?
#                 """
                
#                 # Execute and FORCE commit
#                 conn.execute(query, values)
#                 conn.commit()  # <-- CRITICAL: Force the commit
                
#                 print(f"Executed UPDATE for session {session_id}")
                
#                 # Clear any cached version
#                 if hasattr(self, '_cache'):
#                     self._cache.pop(session_id, None)
#                     print(f"Cleared cache for session {session_id}")
                
#                 # Verify the update worked
#                 verify = conn.execute(
#                     "SELECT grid_hash FROM sessions WHERE id = ?", 
#                     (session_id,)
#                 ).fetchone()
#                 print(f"Verified DB now has grid_hash: {verify['grid_hash'] if verify else 'None'}")
    
#     def update_session(self, session_id: str, updates: dict) -> None:
#         """Update session with arbitrary fields."""
#         with self.db.get_connection() as conn:
#             # Build UPDATE statement dynamically
#             set_clauses = []
#             values = []
            
#             for key, value in updates.items():
#                 set_clauses.append(f"{key} = ?")
#                 if isinstance(value, (dict, list)):
#                     values.append(json.dumps(value))
#                 else:
#                     values.append(value)
            
#             # Add session_id at the end for WHERE clause
#             values.append(session_id)
            
#             # Add updated_at
#             set_clauses.append("updated_at = CURRENT_TIMESTAMP")
            
#             query = f"""
#                 UPDATE sessions 
#                 SET {', '.join(set_clauses)}
#                 WHERE id = ?
#             """
            
#             conn.execute(query, values)
    
#     def get_batch_info_for_session(self, session_id: str) -> Optional[Dict]:
#         """Get batch information if session is from a batch item."""
#         session = self.get_session(session_id)
#         if not session or not session.get('source_batch_item_id'):
#             return None
        
#         with self.db.get_connection() as conn:
#             result = conn.execute("""
#                 SELECT bs.name as batch_name, bs.id as batch_id, bi.filename
#                 FROM batch_items bi
#                 JOIN batch_sessions bs ON bi.batch_session_id = bs.id
#                 WHERE bi.id = ?
#             """, (session['source_batch_item_id'],)).fetchone()
        
#         return dict(result) if result else None
    
#     # app/services/core/session_service.py
#     def update_inputs(self, session_id: str, inputs: Dict):
#         """Update session inputs (will need recalc)."""
#         with self.db.get_connection() as conn:
#             conn.execute("""
#                 UPDATE sessions 
#                 SET current_inputs = ?,
#                     updated_at = CURRENT_TIMESTAMP
#                 WHERE id = ?
#             """, (json.dumps(inputs), session_id))
#             conn.commit()

#     def mark_needs_recalc(self, session_id: str):
#         """Mark session as needing recalculation."""
#         with self.db.get_connection() as conn:
#             conn.execute("""
#                 UPDATE sessions 
#                 SET needs_recalc = 1,
#                     updated_at = CURRENT_TIMESTAMP
#                 WHERE id = ?
#             """, (session_id,))
#             conn.commit()

#     def mark_manually_edited(self, session_id: str):
#         """Mark that user has manually edited inputs by clearing results."""
#         with self.db.get_connection() as conn:
#             # Clear results to indicate recalc needed
#             conn.execute("""
#                 UPDATE sessions 
#                 SET current_results = NULL,
#                     updated_at = CURRENT_TIMESTAMP
#                 WHERE id = ?
#             """, (session_id,))
#             conn.commit()
            











# app/services/core/session_service.py
from typing import Optional, Dict, List, Any
import uuid
import json
import hashlib
import time
from datetime import datetime
from dataclasses import asdict, is_dataclass

class SessionService:
    """Manages mutable session state for analyses."""
    
    def __init__(self, db):
        self.db = db
    
    # ============= Session Creation =============
    
    def create_session(self, session_type: str, name: str, 
                      dataset_id: Optional[str] = None,
                      description: str = "",
                      default_inputs: Optional[Dict] = None) -> str:
        """Create a new analysis session."""
        session_id = str(uuid.uuid4())
        
        with self.db.get_connection() as conn:
            conn.execute("""
                INSERT INTO sessions 
                (id, type, name, description, dataset_id, current_inputs, status)
                VALUES (?, ?, ?, ?, ?, ?, 'active')
            """, (
                session_id, 
                session_type, 
                name, 
                description,
                dataset_id,  # For single mode
                json.dumps(default_inputs) if default_inputs else None
            ))
        
        return session_id
    
    def create_single_from_batch(self, batch_session_id: str, 
                                batch_item_id: str) -> str:
        """Create temporary single session for batch item editing."""
        # Get batch item details
        item = self.get_batch_item(batch_session_id, batch_item_id)
        if not item:
            raise ValueError(f"Batch item {batch_item_id} not found")
        
        # Create linked single session
        session_id = self.create_session(
            session_type='single',
            name=f"Edit: {item['filename']}",
            dataset_id=item['dataset_id'],
            description=f"Temporary session for batch item {batch_item_id}",
            default_inputs=item.get('current_inputs')
        )
        
        # Copy current state
        if item.get('current_results'):
            self.update_results(
                session_id=session_id,
                inputs=item.get('current_inputs', {}),
                results=item.get('current_results', {}),
                grid_hash=item.get('grid_hash')
            )
        
        return session_id
    
    # ============= Session Retrieval =============
    
    def get_session(self, session_id: str) -> Optional[Dict]:
        """Get complete session with state."""
        with self.db.get_connection() as conn:
            # session = conn.execute(
            #     "SELECT * FROM sessions WHERE id = ?", 
            #     (session_id,)
            # ).fetchone()
            session = conn.execute(
                """SELECT s.*, d.grid_hash as current_grid_hash 
                FROM sessions s
                LEFT JOIN datasets d ON s.dataset_id = d.id
                WHERE s.id = ?""",
                (session_id,)
            ).fetchone()
        
        if not session:
            return None
        
        result = dict(session)
        
        # Parse JSON fields
        if result.get('current_inputs'):
            result['current_inputs'] = json.loads(result['current_inputs'])
        if result.get('current_results'):
            result['current_results'] = json.loads(result['current_results'])
        
        # Add type-specific data
        if result['type'] == 'batch':
            result['items'] = self._get_batch_items(session_id)
        elif result['type'] == 'single' and result.get('dataset_id'):
            # Check if recalc needed
            # result['needs_recalc'] = self._check_needs_recalc(result)
            result['needs_recalc'] = self._check_needs_recalc_fast(result)
        
        return result
    

    # def get_recent(self, limit: int = 5, session_type: Optional[str] = None, offset: int = 0) -> List[Dict]:
    #     """Get recent sessions with optional pagination."""
    #     query = """
    #         SELECT s.*, d.source_filename 
    #         FROM sessions s
    #         LEFT JOIN datasets d ON s.dataset_id = d.id
    #         WHERE s.status = 'active'
    #     """
    #     start = time.time()
    #     params = []
        
    #     if session_type:
    #         query += " AND s.type = ?"
    #         params.append(session_type)
        
    #     query += " ORDER BY s.updated_at DESC LIMIT ? OFFSET ?"
    #     params.extend([limit, offset])
        
    #     print(f"Query took: {time.time() - start:.3f}s")
    #     sessions = self.db.execute(query, params)
    #     print(f"Execute took: {time.time() - start:.3f}s")
    #     results = []
    #     for session in sessions:
    #         s = dict(session)
    #         # Add summary info
    #         if s.get('current_results'):
    #             s['has_results'] = True
    #         check_start = time.time()
    #         s['needs_recalc'] = self._check_needs_recalc(s) if s['type'] == 'single' else False
    #         print(f"_check_needs_recalc took: {time.time() - check_start:.3f}s")
    #         results.append(s)
        
    #     print(f"Total get_recent took: {time.time() - start:.3f}s")
    #     return results

    def get_recent(self, limit: int = 100, session_type: Optional[str] = None, offset: int = 0) -> List[Dict]:
        """Get recent sessions with optional pagination - OPTIMIZED."""
        
        # JOIN datasets to get current_grid_hash in ONE query
        query = """
            SELECT s.*, d.source_filename, d.grid_hash as current_grid_hash
            FROM sessions s
            LEFT JOIN datasets d ON s.dataset_id = d.id
            WHERE s.status = 'active'
        """

        start = time.time()
        params = []
        
        if session_type:
            query += " AND s.type = ?"
            params.append(session_type)
        
        query += " ORDER BY s.updated_at DESC LIMIT ? OFFSET ?"
        params.extend([limit, offset])
        
        print(f"Query took: {time.time() - start:.3f}s")

        sessions = self.db.execute(query, params)
        print(f"Execute took: {time.time() - start:.3f}s")

        results = []
        for session in sessions:
            s = dict(session)
            if s.get('current_results'):
                s['has_results'] = True
            
            # Fast in-memory check (no extra DB queries)
            check_start = time.time()
            s['needs_recalc'] = self._check_needs_recalc_fast(s)
            print(f"_check_needs_recalc took: {time.time() - check_start:.3f}s")
            results.append(s)
        
        print(f"Total get_recent took: {time.time() - start:.3f}s")
        return results


    def _check_needs_recalc_fast(self, session: Dict) -> bool:
        """Fast recalc check using pre-fetched data. No DB queries."""
        # No results = needs calc
        if not session.get('current_results'):
            return True
        
        # Grid hash check - uses current_grid_hash from JOIN
        current_grid_hash = session.get('current_grid_hash')
        stored_grid_hash = session.get('grid_hash')
        if current_grid_hash and stored_grid_hash and current_grid_hash != stored_grid_hash:
            return True
        
        # Input hash check
        input_hash = session.get('inputs_hash')
        last_calc_hash = session.get('last_calc_input_hash')
        
        if not input_hash or not last_calc_hash:
            return True
        
        return input_hash != last_calc_hash

    
    
    # ============= State Updates =============

    # def update_results(self, session_id: str, inputs: dict = None, 
    #             results: dict = None, grid_hash: str = None) -> None:
    #     """Update session with calculation results."""
        
    #     with self.db.get_connection() as conn:
    #         updates = []
    #         values = []
            
    #         if inputs is not None:
    #             updates.append("current_inputs = ?")
    #             values.append(json.dumps(inputs))
            
    #         if results is not None:
    #             updates.append("current_results = ?")
    #             serialized_results = self._serialize_results(results)
    #             values.append(json.dumps(serialized_results))
            
    #         if grid_hash is not None:
    #             updates.append("grid_hash = ?")
    #             values.append(grid_hash)
            
    #         if updates:
    #             updates.append("updated_at = CURRENT_TIMESTAMP")
    #             values.append(session_id)
                
    #             query = f"""
    #                 UPDATE sessions 
    #                 SET {', '.join(updates)}
    #                 WHERE id = ?
    #             """
                
    #             conn.execute(query, values)
    #             conn.commit()
                
    #             # Check if this session is linked to a batch item
    #             session = conn.execute(
    #                 "SELECT source_batch_item_id FROM sessions WHERE id = ?",
    #                 (session_id,)
    #             ).fetchone()
                
    #             # If linked to batch item, mark it for update
    #             if session and session['source_batch_item_id']:
    #                 # This will be handled by the analysis service
    #                 pass 
    
    def clear_results(self, session_id: str) -> None:
        """Clear results when grid changes."""
        with self.db.get_connection() as conn:
            conn.execute("""
                UPDATE sessions 
                SET current_results = NULL,
                    grid_hash = NULL,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (session_id,))
    
    # ============= Batch Operations =============
    # Add to app/services/core/session_service.py

    def get_or_create_batch_session(self) -> dict:
        """Get active batch session or create new one."""
        with self.db.get_connection() as conn:
            # Check for existing active batch
            row = conn.execute("""
                SELECT * FROM sessions 
                WHERE type = 'batch' AND status = 'active'
                ORDER BY created_at DESC LIMIT 1
            """).fetchone()
            
            if row:
                return self._parse_session(dict(row))
            
            # Create new batch session
            return self.create_session(
                session_type='batch',
                name=f'Batch {datetime.now().strftime("%Y-%m-%d %H:%M")}'
            )

    def get_batch_session(self, batch_session_id: str) -> dict:
        """Get batch session with items."""
        session = self.get_session(batch_session_id)
        if session and session['type'] == 'batch':
            # Load items
            with self.db.get_connection() as conn:
                items = conn.execute("""
                    SELECT * FROM batch_items 
                    WHERE session_id = ?
                    ORDER BY created_at
                """, (batch_session_id,)).fetchall()
                
                session['items'] = [dict(item) for item in items]
            
        return session

    def add_batch_item(self, batch_session_id: str, item: dict):
        """Add item to batch session."""
        with self.db.get_connection() as conn:
            conn.execute("""
                INSERT INTO batch_items 
                (id, session_id, dataset_id, filename, status, input_preset, created_at)
                VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            """, (
                item['id'],
                batch_session_id,
                item['dataset_id'],
                item['filename'],
                item.get('status', 'pending'),
                item.get('input_preset', 'default')
            ))

    def update_batch_item(self, batch_session_id: str, item_id: str, updates: dict):
        """Update batch item status."""
        with self.db.get_connection() as conn:
            set_clauses = []
            values = []
            
            for key, value in updates.items():
                set_clauses.append(f"{key} = ?")
                values.append(json.dumps(value) if isinstance(value, (dict, list)) else value)
            
            values.extend([item_id, batch_session_id])
            
            conn.execute(f"""
                UPDATE batch_items 
                SET {', '.join(set_clauses)}
                WHERE id = ? AND session_id = ?
            """, values)
    
    # ============= Private Helpers =============
    
    def _get_batch_items(self, session_id: str) -> List[Dict]:
        """Get all batch items with status."""
        items = self.db.execute("""
            SELECT bi.*, 
                   d.source_filename, 
                   d.row_count, 
                   d.col_count,
                   d.grid_hash as current_grid_hash
            FROM batch_items bi
            JOIN datasets d ON bi.dataset_id = d.id
            WHERE bi.session_id = ?
            ORDER BY bi.display_order
        """, [session_id])
        
        results = []
        for item in items:
            i = dict(item)
            # Check if needs recalc
            if i['status'] == 'pending':
                i['needs_recalc'] = True
            elif i.get('grid_hash') != i.get('current_grid_hash'):
                i['needs_recalc'] = True
                i['status'] = 'needs_recalc'
            else:
                i['needs_recalc'] = False
            results.append(i)
        
        return results
    

    # def _check_needs_recalc(self, session: Dict) -> bool:
    #     """Check if session needs recalculation."""
    #     # No results = needs calc
    #     if not session.get('current_results'):
    #         return True
        
    #     # Check grid hash
    #     if session.get('dataset_id'):
    #         dataset = self.db.execute_one(
    #             "SELECT grid_hash FROM datasets WHERE id = ?",
    #             [session['dataset_id']]
    #         )
    #         if dataset and dataset['grid_hash'] != session.get('grid_hash'):
    #             return True
        
    #     # Check input hash comparison
    #     input_hash = session.get('inputs_hash')
    #     last_calc_hash = session.get('last_calc_input_hash')
        
    #     # Both must exist for valid comparison
    #     if not input_hash or not last_calc_hash:
    #         return True  # Missing hashes = needs recalc
        
    #     # Compare hashes
    #     return input_hash != last_calc_hash


    def _compute_hash(self, data: Any) -> str:
        """Compute hash for change detection."""
        if isinstance(data, dict):
            # Remove computed fields before hashing
            data_copy = data.copy()
            computed_fields = ['c_auto', 'reference_wall_thickness_mm', 
                            'bottom_internal_pressure_psi', 'bottom_external_pressure_psi',
                            'differential_pressure_psi', 'corrosion_rate_gml_mm_per_yr']
            for field in computed_fields:
                data_copy.pop(field, None)
            
            # DEBUG: Print what we're hashing
            # print(f"HASH DEBUG - Keys being hashed: {sorted(data_copy.keys())}")
            # print(f"HASH DEBUG - Sample values: pipe_type={data_copy.get('pipe_type')}, external_diameter_in={data_copy.get('external_diameter_in')}")
            
            data_str = json.dumps(data_copy, sort_keys=True, separators=(',', ':'))
            hash_val = hashlib.md5(data_str.encode()).hexdigest()[:16]
            
            # print(f"HASH DEBUG - Computed hash: {hash_val}")
            return hash_val
        elif isinstance(data, str):
            # If it's already JSON, parse and re-serialize to ensure consistency
            data_dict = json.loads(data)
            return self._compute_hash(data_dict)  # Recursive call with dict
        else:
            data_str = json.dumps(data, sort_keys=True, separators=(',', ':'))
        
        return hashlib.md5(data_str.encode()).hexdigest()[:16]
    
   
    def _serialize_results(self, results):
        """Convert results to JSON-serializable format."""
        if results is None:
            return None
        
        def serialize_obj(obj):
            """Recursively serialize objects."""
            if is_dataclass(obj):
                # Convert dataclass to dict
                return asdict(obj)
            elif hasattr(obj, '__dict__'):
                # Convert other objects to dict
                result = {}
                for k, v in obj.__dict__.items():
                    result[k] = serialize_obj(v)
                return result
            elif isinstance(obj, dict):
                return {k: serialize_obj(v) for k, v in obj.items()}
            elif isinstance(obj, (list, tuple)):
                return [serialize_obj(item) for item in obj]
            else:
                # Primitive types
                return obj
        
        return serialize_obj(results)

    def update_results(self, session_id: str, inputs: dict = None, 
                    results: dict = None, grid_hash: str = None) -> None:
        """Update session with calculation results."""
        
        # Debug what we're updating
        # print(f"UPDATE_RESULTS called for {session_id} with grid_hash={grid_hash}")
        
        with self.db.get_connection() as conn:
            updates = []
            values = []
            
            if inputs is not None:
                # updates.append("current_inputs = ?")
                # values.append(json.dumps(inputs))

                # updates.append("inputs_hash = ?")
                # values.append(self._compute_hash(json.dumps(inputs)))
                inputs_json = json.dumps(inputs, sort_keys=True, separators=(',', ':'))
                updates.append("current_inputs = ?")
                values.append(inputs_json)
                
                updates.append("inputs_hash = ?")
                values.append(self._compute_hash(inputs)) 
            
            if results is not None:
                updates.append("current_results = ?")
                serialized_results = self._serialize_results(results)
                values.append(json.dumps(serialized_results))
            
            if grid_hash is not None:
                updates.append("grid_hash = ?")
                values.append(grid_hash)
                # print(f"Adding grid_hash {grid_hash} to update")
            
            if updates:
                updates.append("updated_at = CURRENT_TIMESTAMP")
                values.append(session_id)
                
                query = f"""
                    UPDATE sessions 
                    SET {', '.join(updates)}
                    WHERE id = ?
                """
                
                # Execute and FORCE commit
                conn.execute(query, values)
                conn.commit()  # <-- CRITICAL: Force the commit
                
                print(f"Executed UPDATE for session {session_id}")
                
                # Clear any cached version
                if hasattr(self, '_cache'):
                    self._cache.pop(session_id, None)
                    print(f"Cleared cache for session {session_id}")
                
                # Verify the update worked
                verify = conn.execute(
                    "SELECT grid_hash FROM sessions WHERE id = ?", 
                    (session_id,)
                ).fetchone()
                print(f"Verified DB now has grid_hash: {verify['grid_hash'] if verify else 'None'}")
    
    def update_session(self, session_id: str, updates: dict) -> None:
        """Update session with arbitrary fields."""
        with self.db.get_connection() as conn:
            # Build UPDATE statement dynamically
            set_clauses = []
            values = []
            
            for key, value in updates.items():
                set_clauses.append(f"{key} = ?")
                if isinstance(value, (dict, list)):
                    values.append(json.dumps(value))
                else:
                    values.append(value)
            
            # Add session_id at the end for WHERE clause
            values.append(session_id)
            
            # Add updated_at
            set_clauses.append("updated_at = CURRENT_TIMESTAMP")
            
            query = f"""
                UPDATE sessions 
                SET {', '.join(set_clauses)}
                WHERE id = ?
            """
            
            conn.execute(query, values)
    
    def get_batch_info_for_session(self, session_id: str) -> Optional[Dict]:
        """Get batch information if session is from a batch item."""
        session = self.get_session(session_id)
        if not session or not session.get('source_batch_item_id'):
            return None
        
        with self.db.get_connection() as conn:
            result = conn.execute("""
                SELECT bs.name as batch_name, bs.id as batch_id, bi.filename
                FROM batch_items bi
                JOIN batch_sessions bs ON bi.batch_session_id = bs.id
                WHERE bi.id = ?
            """, (session['source_batch_item_id'],)).fetchone()
        
        return dict(result) if result else None
    
    # app/services/core/session_service.py
    # def update_inputs(self, session_id: str, inputs: Dict):
    #     """Update session inputs (will need recalc)."""
    #     with self.db.get_connection() as conn:
    #         conn.execute("""
    #             UPDATE sessions 
    #             SET current_inputs = ?,
    #                 updated_at = CURRENT_TIMESTAMP
    #             WHERE id = ?
    #         """, (json.dumps(inputs), session_id))
    #         conn.commit()
    def update_inputs(self, session_id: str, inputs: Dict):
        """Update session inputs and compute hash."""
        inputs_json = json.dumps(inputs, sort_keys=True, separators=(',', ':'))
        input_hash = self._compute_hash(inputs)
        
        print(f"DEBUG update_inputs: session={session_id}, hash={input_hash}, inputs has {len(inputs)} fields")

        with self.db.get_connection() as conn:
            conn.execute("""
                UPDATE sessions 
                SET current_inputs = ?,
                    inputs_hash = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (inputs_json, input_hash, session_id))

            verify = conn.execute("SELECT inputs_hash FROM sessions WHERE id = ?", (session_id,)).fetchone()
            print(f"DEBUG verify after update: inputs_hash = {verify['inputs_hash'] if verify else 'NOT FOUND'}")

            conn.commit()
        
        

    def mark_calculated(self, session_id: str):
        """Mark that current inputs have been calculated."""
        with self.db.get_connection() as conn:
            # Copy current input hash to last_calc_input_hash
            conn.execute("""
                UPDATE sessions 
                SET last_calc_input_hash = inputs_hash,
                    last_calculated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (session_id,))
            conn.commit()

    def mark_needs_recalc(self, session_id: str):
        """Mark session as needing recalculation."""
        with self.db.get_connection() as conn:
            conn.execute("""
                UPDATE sessions 
                SET needs_recalc = 1,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (session_id,))
            conn.commit()

    def clear_needs_recalc(self, session_id: str):
        """Clear needs_recalc flag after calculation."""
        with self.db.get_connection() as conn:
            conn.execute("""
                UPDATE sessions 
                SET needs_recalc = 0,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (session_id,))
            conn.commit()

    def mark_manually_edited(self, session_id: str):
        """Mark that user has manually edited inputs by clearing results."""
        with self.db.get_connection() as conn:
            # Clear results to indicate recalc needed
            conn.execute("""
                UPDATE sessions 
                SET current_results = NULL,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (session_id,))
            conn.commit()
            
    # def delete_session(self, session_id: str, delete_dataset: bool = False) -> None:
    #     """Delete a session and clean up related data in the correct order."""
    #     with self.db.get_connection() as conn:
    #         # Get session details
    #         session = conn.execute(
    #             "SELECT dataset_id, source_batch_item_id FROM sessions WHERE id = ?",
    #             (session_id,)
    #         ).fetchone()
            
    #         if not session:
    #             return
            
    #         # Get all analyses for this session
    #         analyses = conn.execute(
    #             "SELECT id FROM analyses WHERE session_id = ?",
    #             (session_id,)
    #         ).fetchall()
            
    #         # IMPORTANT: Clear batch_items references to these analyses first
    #         for analysis in analyses:
    #             conn.execute("""
    #                 UPDATE batch_items 
    #                 SET last_analysis_id = NULL 
    #                 WHERE last_analysis_id = ?
    #             """, (analysis['id'],))
            
    #         # Delete in correct order
    #         from pathlib import Path
    #         for analysis in analyses:
    #             analysis_id = analysis['id']
                
    #             # Delete any analysis_windows records (if table exists)
    #             try:
    #                 conn.execute("DELETE FROM analysis_windows WHERE analysis_id = ?", (analysis_id,))
    #             except:
    #                 pass
                
    #             # Delete Parquet files
    #             parquet_dir = Path('data/analysis_windows') / analysis_id
    #             if parquet_dir.exists():
    #                 import shutil
    #                 shutil.rmtree(parquet_dir)
    #                 print(f"Deleted Parquet files for analysis {analysis_id}")
            
    #         # Now safe to delete analyses
    #         conn.execute("DELETE FROM analyses WHERE session_id = ?", (session_id,))
            
    #         # Delete the session
    #         conn.execute("DELETE FROM sessions WHERE id = ?", (session_id,))
            
    #         # Reset batch item if this was a batch-linked session
    #         if session['source_batch_item_id']:
    #             conn.execute("""
    #                 UPDATE batch_items 
    #                 SET status = 'pending'
    #                 WHERE id = ?
    #             """, (session['source_batch_item_id'],))
    #             print(f"Reset batch item {session['source_batch_item_id']} to pending")
            
    #         # Handle dataset cleanup for standalone sessions
    #         elif delete_dataset and session['dataset_id']:
    #             other_uses = conn.execute("""
    #                 SELECT COUNT(*) as count FROM (
    #                     SELECT id FROM sessions WHERE dataset_id = ? AND id != ?
    #                     UNION ALL
    #                     SELECT id FROM batch_items WHERE dataset_id = ?
    #                 )
    #             """, (session['dataset_id'], session_id, session['dataset_id'])).fetchone()
                
    #             if other_uses['count'] == 0:
    #                 grid_file = Path('data/grids') / f"{session['dataset_id']}.pkl"
    #                 if grid_file.exists():
    #                     grid_file.unlink()
    #                 conn.execute("DELETE FROM datasets WHERE id = ?", (session['dataset_id'],))
            
    #         conn.commit()
    #         print(f"Successfully deleted session {session_id}")


    def delete_session(self, session_id: str, delete_dataset: bool = False) -> None:
        """Delete a session and clean up related data in the correct order."""
        from pathlib import Path
        import shutil

        with self.db.get_connection() as conn:
            # Get session details
            session = conn.execute(
                "SELECT dataset_id, source_batch_item_id FROM sessions WHERE id = ?",
                (session_id,)
            ).fetchone()

            if not session:
                return

            # Get all analyses for this session
            analyses = conn.execute(
                "SELECT id FROM analyses WHERE session_id = ?",
                (session_id,)
            ).fetchall()

            # Collect IDs now - needed for filesystem cleanup after commit
            analysis_ids = [a['id'] for a in analyses]

            # Clear batch_items references to these analyses first (FK safety)
            for analysis_id in analysis_ids:
                conn.execute("""
                    UPDATE batch_items 
                    SET last_analysis_id = NULL 
                    WHERE last_analysis_id = ?
                """, (analysis_id,))

            # Delete analysis_windows table records if table exists
            for analysis_id in analysis_ids:
                try:
                    conn.execute("DELETE FROM analysis_windows WHERE analysis_id = ?", (analysis_id,))
                except:
                    pass

            # Delete analyses and session records
            conn.execute("DELETE FROM analyses WHERE session_id = ?", (session_id,))
            conn.execute("DELETE FROM sessions WHERE id = ?", (session_id,))

            # Reset batch item if this was a batch-linked session
            if session['source_batch_item_id']:
                conn.execute("""
                    UPDATE batch_items 
                    SET status = 'pending'
                    WHERE id = ?
                """, (session['source_batch_item_id'],))
                print(f"Reset batch item {session['source_batch_item_id']} to pending")

            # Handle dataset cleanup for standalone sessions
            elif delete_dataset and session['dataset_id']:
                other_uses = conn.execute("""
                    SELECT COUNT(*) as count FROM (
                        SELECT id FROM sessions WHERE dataset_id = ? AND id != ?
                        UNION ALL
                        SELECT id FROM batch_items WHERE dataset_id = ?
                    )
                """, (session['dataset_id'], session_id, session['dataset_id'])).fetchone()

                if other_uses['count'] == 0:
                    # grid_file = Path('data/grids') / f"{session['dataset_id']}.pkl"
                    grid_file = Path(self.db.db_path).parent / 'grids' / f"{session['dataset_id']}.pkl"
                    if grid_file.exists():
                        grid_file.unlink()
                    conn.execute("DELETE FROM datasets WHERE id = ?", (session['dataset_id'],))

            conn.commit()
            print(f"Successfully deleted session {session_id}")

        # Filesystem cleanup AFTER commit and connection closed
        # Worst case if crash here: orphaned Parquet dirs on disk (harmless)
        # vs old behavior: missing Parquet dirs with live DB records (causes exceptions)
        # for analysis_id in analysis_ids:
        #     parquet_dir = Path('data/analysis_windows') / analysis_id
        #     if parquet_dir.exists():
        #         shutil.rmtree(parquet_dir)
        #         print(f"Deleted Parquet files for analysis {analysis_id}")

        # Filesystem cleanup AFTER commit and connection closed
        data_root = Path(self.db.db_path).parent
        for analysis_id in analysis_ids:
            parquet_dir = data_root / 'analysis_windows' / analysis_id
            if parquet_dir.exists():
                shutil.rmtree(parquet_dir)
                print(f"Deleted Parquet files for analysis {analysis_id}")