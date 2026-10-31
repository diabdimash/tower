# app/services/database/repositories.py
from typing import Optional, List, Dict, Any
from .core import DatabaseCore
import json
import uuid
from datetime import datetime

class SessionRepository:
    def __init__(self, db: DatabaseCore):
        self.db = db
    
    def create(self, session_type: str, name: str, **kwargs) -> str:
        session_id = str(uuid.uuid4())
        
        with self.db.transaction() as conn:
            conn.execute("""
                INSERT INTO sessions (id, type, name, description, metadata)
                VALUES (?, ?, ?, ?, ?)
            """, (
                session_id, 
                session_type, 
                name,
                kwargs.get('description', ''),
                json.dumps(kwargs.get('metadata', {}))
            ))
        
        return session_id
    
    def get(self, session_id: str) -> Optional[Dict]:
        with self.db.get_connection() as conn:
            row = conn.execute("""
                SELECT * FROM sessions WHERE id = ?
            """, (session_id,)).fetchone()
            
            if row:
                return dict(row)
        return None


class DatasetRepository:
    def __init__(self, db: DatabaseCore):
        self.db = db
    
    def register(self, dataset_id: str, file_path: str, 
                rows: int, cols: int, **kwargs) -> None:
        with self.db.transaction() as conn:
            conn.execute("""
                INSERT OR REPLACE INTO datasets 
                (id, file_path, row_count, col_count, source_filename, headers, row_labels)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                dataset_id, 
                file_path,
                rows,
                cols,
                kwargs.get('source_filename', ''),
                json.dumps(kwargs.get('headers', [])),
                json.dumps(kwargs.get('row_labels', []))
            ))


class CalculationRepository:
    def __init__(self, db: DatabaseCore):
        self.db = db
    
    def save(self, calc_id: str, dataset_id: str, 
            results: Dict, inputs_path: str, results_path: str, **kwargs) -> None:
        
        with self.db.transaction() as conn:
            conn.execute("""
                INSERT OR REPLACE INTO calculations 
                (id, session_id, dataset_id, mode, 
                 ep_remaining_life, ip_remaining_life,
                 cf_bottom_remaining_life, cf_top_remaining_life,
                 inputs_file, results_file, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                calc_id,
                kwargs.get('session_id'),
                dataset_id,
                kwargs.get('mode', 'single'),
                results.get('ep_remaining_life_years'),
                results.get('ip_remaining_life_years'),
                results.get('min_rl_cf_bottom_years'),
                results.get('min_rl_cf_top_years'),
                inputs_path,
                results_path,
                'complete'
            ))
    
    def get_latest_for_dataset(self, dataset_id: str) -> Optional[Dict]:
        with self.db.get_connection() as conn:
            row = conn.execute("""
                SELECT * FROM calculations 
                WHERE dataset_id = ? 
                ORDER BY created_at DESC 
                LIMIT 1
            """, (dataset_id,)).fetchone()
            
            if row:
                return dict(row)
        return None