# # check_indexes.py
# import sqlite3
# from pathlib import Path

# db_path = Path("C:/Users/Di Abdimash/Documents/LML/Tower/data/metadata.db")
# conn = sqlite3.connect(str(db_path))

# # Get all indexes
# indexes = conn.execute("""
#     SELECT tbl_name as 'table', name as 'index_name', sql 
#     FROM sqlite_master 
#     WHERE type = 'index' AND name NOT LIKE 'sqlite_%'
#     ORDER BY tbl_name, name
# """).fetchall()

# print("Current indexes by table:")
# current_table = None
# for table, index_name, sql in indexes:
#     if table != current_table:
#         current_table = table
#         print(f"\n{table}:")
#     print(f"  - {index_name}")

# # Check for potentially missing indexes
# print("\n\nRecommended indexes to add:")

# # Check if batch tables need indexes
# tables = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
# table_names = [t[0] for t in tables]

# if 'batch_sessions' in table_names and 'idx_batch_sessions_updated' not in [i[1] for i in indexes]:
#     print("  - CREATE INDEX idx_batch_sessions_updated ON batch_sessions(updated_at DESC)")

# if 'batch_items' in table_names and 'idx_batch_items_status' not in [i[1] for i in indexes]:
#     print("  - CREATE INDEX idx_batch_items_status ON batch_items(status)")

# conn.close()

# import sqlite3
# from pathlib import Path

# db_path = Path("C:/Users/Di Abdimash/Documents/LML/Tower/data/metadata.db")
# conn = sqlite3.connect(str(db_path))
# conn.execute("CREATE INDEX idx_batch_sessions_updated ON batch_sessions(updated_at DESC)")
# conn.commit()
# conn.close()
# print("Added batch_sessions index")



# import os
# import time
# from pathlib import Path
# import sqlite3

# db_path = Path("C:/Users/Di Abdimash/Documents/LML/Tower/data/metadata.db")

# # Check file stats
# print(f"Database path: {db_path}")
# print(f"Database size: {os.path.getsize(db_path) / 1024 / 1024:.2f} MB")
# print(f"Database exists: {db_path.exists()}")

# # Check for WAL file
# wal_path = Path(str(db_path) + "-wal")
# if wal_path.exists():
#     print(f"WAL file size: {os.path.getsize(wal_path) / 1024 / 1024:.2f} MB")
# else:
#     print("No WAL file")

# # Test raw disk speed
# start = time.time()
# with open(db_path, 'rb') as f:
#     data = f.read(1024 * 1024)  # Read 1MB
# print(f"Raw disk read 1MB: {time.time() - start:.3f}s")

# conn = sqlite3.connect(db_path)
# result = conn.execute("PRAGMA integrity_check").fetchone()
# print(f"Integrity check: {result}")
# conn.close()

# import sqlite3
# import time

# # Test with a fresh connection
# conn = sqlite3.connect("C:/Users/Di Abdimash/Documents/LML/Tower/data/metadata.db")

# # Simple query
# start = time.time()
# cursor = conn.execute("SELECT COUNT(*) FROM sessions")
# count = cursor.fetchone()[0]
# print(f"Count query: {time.time() - start:.3f}s, found {count} sessions")

# # Your problematic query
# start = time.time()
# cursor = conn.execute("""
#     SELECT s.*, d.source_filename 
#     FROM sessions s
#     LEFT JOIN datasets d ON s.dataset_id = d.id
#     WHERE s.status = 'active'
#     ORDER BY s.updated_at DESC 
#     LIMIT 20
# """)
# rows = cursor.fetchall()
# print(f"Main query fetchall: {time.time() - start:.3f}s for {len(rows)} rows")

# conn.close()



# import sqlite3

# conn = sqlite3.connect("C:/Users/Di Abdimash/Documents/LML/Tower/data/metadata.db")

# # Get page count for each table
# tables = conn.execute("""
#     SELECT name FROM sqlite_master 
#     WHERE type='table' 
#     ORDER BY name
# """).fetchall()

# print("Checking table sizes...")
# for table in tables:
#     table_name = table[0]
    
#     # Count rows
#     row_count = conn.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
    
#     # Sample a row to estimate size (if table has data)
#     if row_count > 0:
#         # Get one row to check for large columns
#         cursor = conn.execute(f"SELECT * FROM {table_name} LIMIT 1")
#         row = cursor.fetchone()
        
#         # Check for large text/blob columns
#         if row:
#             large_cols = []
#             for i, col in enumerate(cursor.description):
#                 if row[i] and isinstance(row[i], (str, bytes)):
#                     size = len(str(row[i]))
#                     if size > 1000:  # Flag columns over 1KB
#                         large_cols.append(f"{col[0]} (~{size/1024:.1f}KB)")
            
#             print(f"\n{table_name}: {row_count} rows")
#             if large_cols:
#                 print(f"  Large columns: {', '.join(large_cols)}")

# # Check specific suspects
# print("\n\nChecking for bloat in key tables...")

# # Check analyses table for large JSON
# result = conn.execute("""
#     SELECT 
#         COUNT(*) as count,
#         AVG(LENGTH(results)) as avg_results_size,
#         MAX(LENGTH(results)) as max_results_size,
#         AVG(LENGTH(inputs)) as avg_inputs_size
#     FROM analyses
# """).fetchone()

# if result[0] > 0:
#     print(f"\nAnalyses table:")
#     print(f"  Count: {result[0]}")
#     print(f"  Avg results size: {result[1]/1024/1024:.2f} MB")
#     print(f"  Max results size: {result[2]/1024/1024:.2f} MB")
#     print(f"  Avg inputs size: {result[3]/1024:.2f} KB")

# # Check datasets for embedded data
# result = conn.execute("""
#     SELECT 
#         COUNT(*) as count,
#         AVG(LENGTH(headers)) as avg_headers,
#         AVG(LENGTH(row_labels)) as avg_labels
#     FROM datasets
# """).fetchone()

# print(f"\nDatasets table:")
# print(f"  Count: {result[0]}")

# # Check sessions for large JSON
# result = conn.execute("""
#     SELECT 
#         COUNT(*) as count,
#         AVG(LENGTH(current_results)) as avg_results,
#         MAX(LENGTH(current_results)) as max_results,
#         AVG(LENGTH(current_inputs)) as avg_inputs
#     FROM sessions
#     WHERE current_results IS NOT NULL
# """).fetchone()

# if result[0] > 0:
#     print(f"\nSessions with results:")
#     print(f"  Count: {result[0]}")
#     print(f"  Avg results size: {result[1]/1024/1024:.2f} MB")
#     print(f"  Max results size: {result[2]/1024/1024:.2f} MB")

# conn.close()



# # analyze_results_structure.py
# import sqlite3
# import json
# from pathlib import Path
# from collections import defaultdict
# import sys

# db_path = Path(r"C:\Users\Di Abdimash\Documents\LML\Tower\data\metadata.db")
# conn = sqlite3.connect(str(db_path))
# conn.row_factory = sqlite3.Row

# def analyze_json_structure(obj, path="", sizes=None):
#     """Recursively analyze JSON structure and calculate sizes"""
#     if sizes is None:
#         sizes = defaultdict(int)
    
#     if isinstance(obj, dict):
#         for key, value in obj.items():
#             current_path = f"{path}.{key}" if path else key
#             # Calculate size of this key-value pair
#             sizes[current_path] += len(json.dumps({key: value}))
#             analyze_json_structure(value, current_path, sizes)
#     elif isinstance(obj, list):
#         sizes[path + "[list]"] += len(json.dumps(obj))
#         if obj and len(obj) > 0:
#             # Sample first item to understand structure
#             analyze_json_structure(obj[0], path + "[0]", sizes)
#             sizes[path + f"[count={len(obj)}]"] = len(obj)
#     else:
#         # Leaf node
#         sizes[path] += len(json.dumps(obj))
    
#     return sizes

# print("=" * 80)
# print("ANALYZING RESULTS STRUCTURE")
# print("=" * 80)

# # 1. Get a sample of the largest results
# print("\n1. Finding largest results in analyses table...")
# largest_results = conn.execute("""
#     SELECT id, type, LENGTH(results) as size_bytes, 
#            ROUND(LENGTH(results)/1024.0/1024.0, 2) as size_mb
#     FROM analyses 
#     WHERE results IS NOT NULL
#     ORDER BY LENGTH(results) DESC
#     LIMIT 3
# """).fetchall()

# for row in largest_results:
#     print(f"  Analysis {row['id']}: {row['size_mb']} MB (type: {row['type']})")

# # 2. Analyze the structure of the largest result
# print("\n2. Analyzing structure of largest result...")
# largest = conn.execute("""
#     SELECT id, type, results, inputs
#     FROM analyses 
#     WHERE results IS NOT NULL
#     ORDER BY LENGTH(results) DESC
#     LIMIT 1
# """).fetchone()

# if largest and largest['results']:
#     results = json.loads(largest['results'])
#     inputs = json.loads(largest['inputs']) if largest['inputs'] else {}
    
#     print(f"\nAnalyzing result for: {largest['id']} (type: {largest['type']})")
#     print(f"Total size: {len(largest['results'])/1024/1024:.2f} MB")
    
#     # Analyze top-level keys
#     print("\n3. Top-level structure:")
#     for key in results.keys():
#         key_size = len(json.dumps(results[key]))/1024/1024
#         print(f"  '{key}': {key_size:.2f} MB")
        
#         # If it's a dict or list, show its structure
#         if isinstance(results[key], dict):
#             print(f"    -> Dict with {len(results[key])} keys")
#         elif isinstance(results[key], list):
#             print(f"    -> List with {len(results[key])} items")
#             if results[key] and isinstance(results[key][0], (dict, list)):
#                 print(f"      First item type: {type(results[key][0]).__name__}")
#                 if isinstance(results[key][0], dict):
#                     print(f"      First item keys: {list(results[key][0].keys())[:5]}...")
    
#     # 4. Deep structure analysis
#     print("\n4. Deep structure analysis (paths > 1MB):")
#     sizes = analyze_json_structure(results)
    
#     # Sort by size and show largest paths
#     sorted_sizes = sorted(sizes.items(), key=lambda x: x[1], reverse=True)
#     for path, size in sorted_sizes[:20]:
#         size_mb = size/1024/1024
#         if size_mb > 1:  # Only show paths > 1MB
#             print(f"  {path}: {size_mb:.2f} MB")

# # 5. Check for redundancy between sessions and analyses
# print("\n5. Checking redundancy between sessions.current_results and analyses.results...")
# redundancy_check = conn.execute("""
#     SELECT 
#         s.id as session_id,
#         s.current_results IS NOT NULL as has_current_results,
#         LENGTH(s.current_results) as session_results_size,
#         COUNT(a.id) as analysis_count,
#         SUM(LENGTH(a.results)) as total_analysis_size
#     FROM sessions s
#     LEFT JOIN analyses a ON s.id = a.session_id
#     WHERE s.current_results IS NOT NULL
#     GROUP BY s.id
#     LIMIT 5
# """).fetchall()

# for row in redundancy_check:
#     session_mb = row['session_results_size']/1024/1024 if row['session_results_size'] else 0
#     analysis_mb = row['total_analysis_size']/1024/1024 if row['total_analysis_size'] else 0
#     print(f"  Session {row['session_id']}: {session_mb:.2f} MB in session, {analysis_mb:.2f} MB in {row['analysis_count']} analyses")

# # 6. Check what types of data are in the results
# print("\n6. Analyzing data types in results...")
# sample = conn.execute("""
#     SELECT results 
#     FROM analyses 
#     WHERE results IS NOT NULL 
#     AND LENGTH(results) > 10000000  -- > 10MB
#     LIMIT 1
# """).fetchone()

# if sample and sample['results']:
#     results = json.loads(sample['results'])
    
#     def check_data_types(obj, path=""):
#         """Check what types of data we're storing"""
#         findings = []
        
#         if isinstance(obj, dict):
#             for key, value in obj.items():
#                 current_path = f"{path}.{key}" if path else key
                
#                 # Check for specific patterns
#                 if isinstance(value, list) and len(value) > 100:
#                     if all(isinstance(x, (int, float)) for x in value[:10]):
#                         findings.append(f"Large numeric array at {current_path}: {len(value)} numbers")
#                     elif all(isinstance(x, dict) for x in value[:10]):
#                         findings.append(f"Large object array at {current_path}: {len(value)} objects")
                
#                 elif isinstance(value, dict):
#                     # Check if it looks like a matrix/grid
#                     if all(isinstance(k, str) and k.isdigit() for k in list(value.keys())[:5]):
#                         findings.append(f"Possible matrix/grid at {current_path}: {len(value)} rows")
                    
#                     findings.extend(check_data_types(value, current_path))
                    
#                 elif isinstance(value, str) and len(value) > 100000:
#                     findings.append(f"Large string at {current_path}: {len(value)} chars")
                    
#         elif isinstance(obj, list) and obj:
#             check_data_types(obj[0], path + "[0]")
            
#         return findings
    
#     findings = check_data_types(results)
#     for finding in findings[:10]:
#         print(f"  {finding}")

# # 7. Identify duplicate or repetitive data
# print("\n7. Checking for repetitive patterns...")
# if largest and largest['results']:
#     results_str = largest['results']
    
#     # Check for repeated substrings (might indicate redundant data)
#     common_patterns = []
#     for length in [100, 500, 1000]:
#         substr_count = {}
#         for i in range(0, len(results_str) - length, length):
#             substr = results_str[i:i+length]
#             if substr in substr_count:
#                 substr_count[substr] += 1
#             else:
#                 substr_count[substr] = 1
        
#         # Find most repeated
#         repeated = [(count, substr[:50]) for substr, count in substr_count.items() if count > 10]
#         if repeated:
#             repeated.sort(reverse=True)
#             common_patterns.append((length, repeated[0][0], repeated[0][1]))
    
#     if common_patterns:
#         print("  Found repetitive patterns:")
#         for length, count, sample in common_patterns:
#             print(f"    Pattern of {length} chars repeated {count} times: {sample}...")

# conn.close()




# # analyze_by_type.py
# import sqlite3
# import json
# from pathlib import Path

# db_path = Path(r"C:\Users\Di Abdimash\Documents\LML\Tower\data\metadata.db")
# conn = sqlite3.connect(str(db_path))

# print("Analysis size by type:")
# type_stats = conn.execute("""
#     SELECT 
#         type,
#         COUNT(*) as count,
#         AVG(LENGTH(results))/1024/1024 as avg_mb,
#         MAX(LENGTH(results))/1024/1024 as max_mb,
#         MIN(LENGTH(results))/1024/1024 as min_mb
#     FROM analyses
#     WHERE results IS NOT NULL
#     GROUP BY type
#     ORDER BY avg_mb DESC
# """).fetchall()

# for row in type_stats:
#     print(f"\n{row[0]}:")
#     print(f"  Count: {row[1]}")
#     print(f"  Avg: {row[2]:.2f} MB")
#     print(f"  Max: {row[3]:.2f} MB")
#     print(f"  Min: {row[4]:.2f} MB")

# # Check what's in the 'summary' field vs 'results'
# print("\n\nComparing summary vs results:")
# comparison = conn.execute("""
#     SELECT 
#         type,
#         AVG(LENGTH(summary)) as avg_summary_size,
#         AVG(LENGTH(results)) as avg_results_size,
#         AVG(LENGTH(results))/AVG(LENGTH(summary)) as size_ratio
#     FROM analyses
#     WHERE summary IS NOT NULL AND results IS NOT NULL
#     GROUP BY type
# """).fetchall()

# for row in comparison:
#     print(f"{row[0]}: Summary={row[1]/1024:.1f}KB, Results={row[2]/1024/1024:.1f}MB, Ratio={row[3]:.0f}x")

# conn.close()




# # sample_results_content.py
# import sqlite3
# import json
# from pathlib import Path

# db_path = Path(r"C:\Users\Di Abdimash\Documents\LML\Tower\data\metadata.db")
# conn = sqlite3.connect(str(db_path))

# # Get one result and pretty print a sample
# row = conn.execute("""
#     SELECT id, type, results 
#     FROM analyses 
#     WHERE results IS NOT NULL 
#     ORDER BY LENGTH(results) DESC 
#     LIMIT 1
# """).fetchone()

# if row:
#     results = json.loads(row[2])
    
#     print(f"Sample from {row[0]} (type: {row[1]})")
#     print("=" * 80)
    
#     # Show structure with truncated values
#     def show_structure(obj, indent=0, max_depth=3):
#         if indent > max_depth:
#             return "..."
        
#         spaces = "  " * indent
        
#         if isinstance(obj, dict):
#             print(f"{spaces}{{")
#             for i, (key, value) in enumerate(obj.items()):
#                 if i > 5:  # Only show first 5 keys at each level
#                     print(f"{spaces}  ... ({len(obj)-5} more keys)")
#                     break
                    
#                 if isinstance(value, (dict, list)):
#                     print(f"{spaces}  '{key}': ", end="")
#                     show_structure(value, indent+2, max_depth)
#                 else:
#                     value_str = str(value)[:50] + "..." if len(str(value)) > 50 else str(value)
#                     print(f"{spaces}  '{key}': {value_str}")
#             print(f"{spaces}}}")
            
#         elif isinstance(obj, list):
#             print(f"[  # {len(obj)} items")
#             if obj:
#                 show_structure(obj[0], indent+1, max_depth)
#             print(f"{spaces}]")
#         else:
#             print(str(obj)[:100])
    
#     show_structure(results)

# conn.close()


# check_databases.py
from pathlib import Path
import sqlite3

data_root = Path('data')
print("Checking databases in:", data_root.resolve())
print("="*60)
print("DATABASE FILES")
print("="*60)

# Find all .db files
db_files = list(data_root.rglob('*.db'))

for db_file in db_files:
    size_gb = db_file.stat().st_size / 1024 / 1024 / 1024
    size_mb = db_file.stat().st_size / 1024 / 1024
    
    print(f"\n[DIR] {db_file}")
    print(f"   Size: {size_gb:.2f} GB ({size_mb:.0f} MB)")
    
    try:
        conn = sqlite3.connect(db_file)
        
        # Get tables
        cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
        tables = [row[0] for row in cursor.fetchall()]
        print(f"   Tables: {len(tables)}")
        
        # Count records in each table
        for table in tables:
            if not table.startswith('sqlite_'):
                try:
                    count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
                    if count > 0:
                        print(f"      - {table}: {count} rows")
                except:
                    pass
        
        # Check for large columns
        if 'analyses' in tables:
            print("\n   Checking analyses table for large data...")
            cursor = conn.execute("""
                SELECT 
                    AVG(LENGTH(inputs)) / 1024.0 as avg_inputs_kb,
                    AVG(LENGTH(results)) / 1024.0 as avg_results_kb,
                    AVG(LENGTH(window_metadata)) / 1024.0 as avg_window_kb,
                    MAX(LENGTH(inputs)) / 1024.0 as max_inputs_kb,
                    MAX(LENGTH(results)) / 1024.0 as max_results_kb
                FROM analyses
            """)
            row = cursor.fetchone()
            if row:
                print(f"      Avg inputs: {row[0]:.1f} KB")
                print(f"      Avg results: {row[1]:.1f} KB")
                print(f"      Avg windows: {row[2]:.1f} KB")
                print(f"      Max inputs: {row[3]:.1f} KB")
                print(f"      Max results: {row[4]:.1f} KB")
        
        conn.close()
        
    except Exception as e:
        print(f"   [ERROR] Error: {e}")

print("\n" + "="*60)
print("OTHER FILES IN DATA/")
print("="*60)

# Check for other large files
for item in data_root.rglob('*'):
    if item.is_file() and not item.suffix == '.db':
        size_mb = item.stat().st_size / 1024 / 1024
        if size_mb > 10:  # Show files > 10MB
            print(f"{item}: {size_mb:.1f} MB")

# Check total size of analyses folder
analyses_folder = data_root / 'analyses'
if analyses_folder.exists():
    total_size = sum(f.stat().st_size for f in analyses_folder.rglob('*') if f.is_file())
    print(f"\nTotal size of analyses/ folder: {total_size / 1024 / 1024 / 1024:.2f} GB")