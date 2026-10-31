# app/services/database/core.py
import sqlite3
from pathlib import Path
from contextlib import contextmanager
import json
import logging
from .migrations import run_migrations
import sys

class DatabaseCore:
    """Simple SQLite manager - no pooling needed for local DB."""
    
    def __init__(self, db_path: Path):
        # self.db_path = db_path
        self.db_path = Path(db_path) if not isinstance(db_path, Path) else db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.logger = logging.getLogger(__name__)
        self._init_schema()
    
    @contextmanager
    def get_connection(self):
        """Get a database connection."""
        conn = sqlite3.connect(self.db_path, timeout=10.0)
        conn.row_factory = sqlite3.Row  # Return dict-like rows
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("PRAGMA journal_mode=WAL")  # Better concurrency
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            self.logger.error(f"Database error: {e}")
            raise
        finally:
            conn.close()
    
    @contextmanager
    def transaction(self):
        """Explicit transaction context."""
        conn = sqlite3.connect(self.db_path, timeout=10.0)
        conn.row_factory = sqlite3.Row
        conn.execute("BEGIN")
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            self.logger.error(f"Transaction rolled back: {e}")
            raise
        finally:
            conn.close()
    
    # def _init_schema(self):
    #     """Initialize database schema."""
    #     schema_file = Path(__file__).parent / 'schema.sql'
        
    #     with self.get_connection() as conn:
    #         if schema_file.exists():
    #             # Read the schema file and execute it as-is
    #             schema_content = schema_file.read_text()
    #             try:
    #                 conn.executescript(schema_content)
    #             except sqlite3.OperationalError as e:
    #                 if "already exists" in str(e):
    #                     # Tables already exist, that's fine
    #                     pass
    #                 else:
    #                     # Re-raise other errors
    #                     raise
    #         else:
    #             # Create basic schema if file doesn't exist
    #             self._create_basic_schema(conn)
    # def _init_schema(self):
    #     """Initialize database schema - properly handle triggers."""
    #     schema_file = Path(__file__).parent / 'schema.sql'
        
    #     with self.get_connection() as conn:
    #         if schema_file.exists():
    #             schema_content = schema_file.read_text()
                
    #             # Use executescript for the entire schema
    #             try:
    #                 conn.executescript(schema_content)
    #                 self.logger.info("Base schema loaded")
    #             except sqlite3.OperationalError as e:
    #                 # If there's an error, tables might exist but indexes might not
    #                 print(f"Schema initialization warning: {e}")
                    
    #                 # Ensure critical indexes exist
    #                 self._ensure_indexes(conn)

    def _init_schema(self):
        """Initialize database schema and run migrations."""
        # schema_file = Path(__file__).parent / 'schema.sql'
        if getattr(sys, 'frozen', False):
            # Running as exe - look in extraction folder
            schema_file = Path(sys._MEIPASS) / 'app' / 'services' / 'database' / 'schema.sql'
            self.logger.info(f"Running as exe, looking for schema at: {schema_file}")
        else:
            # Running as script - use relative path
            schema_file = Path(__file__).parent / 'schema.sql'
            self.logger.info(f"Running as script, looking for schema at: {schema_file}")
        
        with self.get_connection() as conn:
            if schema_file.exists():
                # Load base schema
                schema_content = schema_file.read_text()
                
                try:
                    # Execute schema (handles CREATE TABLE IF NOT EXISTS)
                    conn.executescript(schema_content)
                    self.logger.info("Base schema loaded")
                except sqlite3.OperationalError as e:
                    self.logger.warning(f"Schema initialization warning: {e}")
                
                # Run migrations for existing databases
                try:
                    run_migrations(conn)
                except Exception as e:
                    self.logger.error(f"Migration failed: {e}")
                    raise
                
                # Ensure critical indexes
                self._ensure_indexes(conn)
                
                # Update query planner statistics
                conn.execute("ANALYZE")
                
                self.logger.info("Database initialization complete")
            else:
                self.logger.warning("schema.sql not found, creating basic schema")
                self._create_basic_schema(conn)

    def _ensure_indexes(self, conn):
        """Make sure critical indexes exist."""
        critical_indexes = [
            "CREATE INDEX IF NOT EXISTS idx_sessions_status ON sessions(status)",
            "CREATE INDEX IF NOT EXISTS idx_sessions_updated_at ON sessions(updated_at DESC)",
            "CREATE INDEX IF NOT EXISTS idx_sessions_dataset ON sessions(dataset_id)",
            "CREATE INDEX IF NOT EXISTS idx_datasets_id ON datasets(id)",
            # This composite index is crucial for your query
            "CREATE INDEX IF NOT EXISTS idx_sessions_status_updated ON sessions(status, updated_at DESC)",
            "CREATE INDEX IF NOT EXISTS idx_batch_items_batch ON batch_items(batch_session_id)",
            "CREATE INDEX IF NOT EXISTS idx_batch_items_status ON batch_items(status)",
        ]
        
        for idx_sql in critical_indexes:
            try:
                conn.execute(idx_sql)
            except Exception as e:
                print(f"Index creation warning: {e}")
        
        conn.execute("ANALYZE")  # Update query planner

    def _create_basic_schema(self, conn):
        """Create basic schema when schema.sql doesn't exist."""
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS sessions (
                id TEXT PRIMARY KEY,
                type TEXT NOT NULL,
                name TEXT NOT NULL,
                description TEXT,
                status TEXT DEFAULT 'active',
                default_inputs JSON,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            
            CREATE TABLE IF NOT EXISTS datasets (
                id TEXT PRIMARY KEY,
                file_path TEXT NOT NULL,
                row_count INTEGER,
                col_count INTEGER,
                source_filename TEXT,
                headers JSON,
                row_labels JSON,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            
            CREATE TABLE IF NOT EXISTS analyses (
                id TEXT PRIMARY KEY,
                type TEXT NOT NULL,
                session_id TEXT,
                dataset_id TEXT NOT NULL,
                summary JSON,
                inputs_file TEXT,
                results_file TEXT,
                status TEXT DEFAULT 'pending',
                error_message TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (session_id) REFERENCES sessions(id),
                FOREIGN KEY (dataset_id) REFERENCES datasets(id)
            );
            
            CREATE TABLE IF NOT EXISTS batch_items (
                id TEXT PRIMARY KEY,
                session_id TEXT NOT NULL,
                dataset_id TEXT NOT NULL,
                filename TEXT NOT NULL,
                display_order INTEGER,
                latest_analysis_id TEXT,
                input_override JSON,
                input_preset_id TEXT,
                FOREIGN KEY (session_id) REFERENCES sessions(id),
                FOREIGN KEY (dataset_id) REFERENCES datasets(id),
                FOREIGN KEY (latest_analysis_id) REFERENCES analyses(id)
            );
            
            CREATE INDEX IF NOT EXISTS idx_analyses_type ON analyses(type);
            CREATE INDEX IF NOT EXISTS idx_analyses_session ON analyses(session_id);
            CREATE INDEX IF NOT EXISTS idx_analyses_dataset ON analyses(dataset_id);
            CREATE INDEX IF NOT EXISTS idx_batch_items_session ON batch_items(session_id);
        """)
        
    def execute(self, query: str, params=None):
        """Execute a single query."""
        with self.get_connection() as conn:
            return conn.execute(query, params or []).fetchall()
    
    def execute_one(self, query: str, params=None):
        """Execute query and return first result."""
        with self.get_connection() as conn:
            return conn.execute(query, params or []).fetchone()

    def get_schema_version(self) -> int:
        """Get current schema version."""
        try:
            result = self.execute_one("SELECT MAX(version) as v FROM schema_version")
            return result['v'] if result and result['v'] else 0
        except:
            return 0




# # app/services/database/core.py
# import sqlite3
# from pathlib import Path
# from contextlib import contextmanager
# import json
# import logging

# class DatabaseCore:
#     """Simple SQLite manager - no pooling needed for local DB."""
    
#     def __init__(self, db_path: Path):
#         self.db_path = db_path
#         self.db_path.parent.mkdir(parents=True, exist_ok=True)
#         self.logger = logging.getLogger(__name__)
#         self._conn = None 
#         self._init_schema()

#     def dict_factory(cursor, row):
#         """Fast dict factory."""
#         fields = [column[0] for column in cursor.description]
#         return {key: value for key, value in zip(fields, row)}

#     def _get_persistent_connection(self):
#         """Get or create a persistent connection."""
#         if self._conn is None:
#             print("CREATING NEW CONNECTION!")  # Add this
#             import time
#             start = time.time()
#             self._conn = sqlite3.connect(str(self.db_path), timeout=10.0, check_same_thread=False)
#             self._conn.row_factory = sqlite3.Row
#             self._conn.execute("PRAGMA foreign_keys = ON")
#             self._conn.execute("PRAGMA journal_mode=WAL")
#             self._conn.execute("PRAGMA synchronous=NORMAL")
#             self._conn.execute("PRAGMA cache_size=10000")
#             print(f"Connection setup took: {time.time() - start:.3f}s")
#         else:
#             print("REUSING CONNECTION")  # Add this
#         return self._conn
    
#     @contextmanager
    
#     def get_connection(self):
#         """Get connection (for compatibility with existing code)."""
#         conn = self._get_persistent_connection()
#         try:
#             yield conn
#             conn.commit()
#         except Exception as e:
#             conn.rollback()
#             self.logger.error(f"Database error: {e}")
#             raise
    
#     @contextmanager
#     def transaction(self):
#         """Explicit transaction context using persistent connection."""
#         conn = self._get_persistent_connection()
#         conn.execute("BEGIN")
#         try:
#             yield conn
#             conn.commit()
#         except Exception as e:
#             conn.rollback()
#             self.logger.error(f"Transaction rolled back: {e}")
#             raise
    
#     def _init_schema(self):
#         """Initialize database schema - properly handle triggers."""
#         schema_file = Path(__file__).parent / 'schema.sql'
        
#         with self.get_connection() as conn:
#             if schema_file.exists():
#                 schema_content = schema_file.read_text()
                
#                 # Use executescript for the entire schema
#                 try:
#                     conn.executescript(schema_content)
#                 except sqlite3.OperationalError as e:
#                     # If there's an error, tables might exist but indexes might not
#                     print(f"Schema initialization warning: {e}")
                    
#                     # Ensure critical indexes exist
#                     self._ensure_indexes(conn)

#     def _ensure_indexes(self, conn):
#         """Make sure critical indexes exist."""
#         critical_indexes = [
#             "CREATE INDEX IF NOT EXISTS idx_sessions_status ON sessions(status)",
#             "CREATE INDEX IF NOT EXISTS idx_sessions_updated_at ON sessions(updated_at DESC)",
#             "CREATE INDEX IF NOT EXISTS idx_sessions_dataset ON sessions(dataset_id)",
#             "CREATE INDEX IF NOT EXISTS idx_datasets_id ON datasets(id)",
#             # This composite index is crucial for your query
#             "CREATE INDEX IF NOT EXISTS idx_sessions_status_updated ON sessions(status, updated_at DESC)",
#         ]
        
#         for idx_sql in critical_indexes:
#             try:
#                 conn.execute(idx_sql)
#             except Exception as e:
#                 print(f"Index creation warning: {e}")
        
#         conn.execute("ANALYZE")  # Update query planner

#     def _create_basic_schema(self, conn):
#         """Create basic schema when schema.sql doesn't exist."""
#         conn.executescript("""
#             CREATE TABLE IF NOT EXISTS sessions (
#                 id TEXT PRIMARY KEY,
#                 type TEXT NOT NULL,
#                 name TEXT NOT NULL,
#                 description TEXT,
#                 status TEXT DEFAULT 'active',
#                 default_inputs JSON,
#                 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
#                 updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
#             );
            
#             CREATE TABLE IF NOT EXISTS datasets (
#                 id TEXT PRIMARY KEY,
#                 file_path TEXT NOT NULL,
#                 row_count INTEGER,
#                 col_count INTEGER,
#                 source_filename TEXT,
#                 headers JSON,
#                 row_labels JSON,
#                 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
#             );
            
#             CREATE TABLE IF NOT EXISTS analyses (
#                 id TEXT PRIMARY KEY,
#                 type TEXT NOT NULL,
#                 session_id TEXT,
#                 dataset_id TEXT NOT NULL,
#                 summary JSON,
#                 inputs_file TEXT,
#                 results_file TEXT,
#                 status TEXT DEFAULT 'pending',
#                 error_message TEXT,
#                 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
#                 FOREIGN KEY (session_id) REFERENCES sessions(id),
#                 FOREIGN KEY (dataset_id) REFERENCES datasets(id)
#             );
            
#             CREATE TABLE IF NOT EXISTS batch_items (
#                 id TEXT PRIMARY KEY,
#                 session_id TEXT NOT NULL,
#                 dataset_id TEXT NOT NULL,
#                 filename TEXT NOT NULL,
#                 display_order INTEGER,
#                 latest_analysis_id TEXT,
#                 input_override JSON,
#                 input_preset_id TEXT,
#                 FOREIGN KEY (session_id) REFERENCES sessions(id),
#                 FOREIGN KEY (dataset_id) REFERENCES datasets(id),
#                 FOREIGN KEY (latest_analysis_id) REFERENCES analyses(id)
#             );
            
#             CREATE INDEX IF NOT EXISTS idx_analyses_type ON analyses(type);
#             CREATE INDEX IF NOT EXISTS idx_analyses_session ON analyses(session_id);
#             CREATE INDEX IF NOT EXISTS idx_analyses_dataset ON analyses(dataset_id);
#             CREATE INDEX IF NOT EXISTS idx_batch_items_session ON batch_items(session_id);
#         """)
        
#     def execute(self, query: str, params=None):
#         """Execute with timing."""
#         import time
        
#         conn = self._get_persistent_connection()
        
#         start = time.time()
#         cursor = conn.execute(query, params or [])
#         print(f"  Query execution: {time.time() - start:.3f}s")
        
#         start = time.time()
#         result = cursor.fetchall()
#         print(f"  Fetchall: {time.time() - start:.3f}s (fetched {len(result)} rows)")
        
#         query_upper = query.strip().upper()
#         if query_upper.startswith(('INSERT', 'UPDATE', 'DELETE', 'CREATE', 'DROP', 'ALTER')):
#             conn.commit()
        
#         return result
    
#     def execute_one(self, query: str, params=None):
#         """Execute query and return first result."""
#         conn = self._get_persistent_connection()
#         cursor = conn.execute(query, params or [])
#         result = cursor.fetchone()
        
#         # Only commit for write operations
#         query_upper = query.strip().upper()
#         if query_upper.startswith(('INSERT', 'UPDATE', 'DELETE', 'CREATE', 'DROP', 'ALTER')):
#             conn.commit()
        
#         return result
    
#     def close(self):
#         """Close the persistent connection when done."""
#         if self._conn:
#             self._conn.close()
#             self._conn = None