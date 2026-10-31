# fix_db.py
import sqlite3
from pathlib import Path
import time

# Replace with the path you see in the console
db_path = Path(r"C:\Users\Di Abdimash\Documents\LML\Tower\data\metadata.db") # <-- PASTE THE PATH YOU SEE

print(f"Fixing database at: {db_path.absolute()}")

conn = sqlite3.connect(str(db_path))

try:
    # Create the missing composite index
    print("Creating performance indexes...")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_sessions_status_updated ON sessions(status, updated_at DESC)")
    conn.execute("ANALYZE")
    
    # Test the query
    print("Testing query performance...")
    start = time.time()
    result = conn.execute("""
        SELECT s.*, d.source_filename 
        FROM sessions s
        LEFT JOIN datasets d ON s.dataset_id = d.id
        WHERE s.status = 'active'
        ORDER BY s.updated_at DESC 
        LIMIT 100
    """).fetchall()
    
    print(f"Query time: {time.time() - start:.3f}s (should be < 0.1s)")
    conn.commit()
    print("Done! Restart your app.")
    
except Exception as e:
    print(f"Error: {e}")
finally:
    conn.close()