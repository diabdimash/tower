# from __future__ import annotations
# from dataclasses import dataclass
# from pathlib import Path
# from typing import Dict, List, Tuple, Optional
# import uuid, json
# import pandas as pd

# @dataclass
# class Dataset:
#     id: str
#     df: pd.DataFrame
#     label_col: str
#     version: int
#     rid_to_df_idx: Dict[str, int]
#     headers: List[str]           # original headers including label
#     data_headers: List[str]      # numeric headers (without label)

# class DatasetStore:
#     def __init__(self, root: Path, db = None):
#         self.root = Path(root)
#         (self.root / 'datasets').mkdir(parents=True, exist_ok=True)
#         self.cache: Dict[str, Dataset] = {}
#         self.db = db

#     # ---------- ingest ----------
#     def open_dataframe(self, df: pd.DataFrame, label_col: Optional[str]=None) -> Dataset:
#         if label_col is None:
#             label_col = str(df.columns[0])

#         # make sure numeric columns are numeric
#         for c in df.columns[1:]:
#             df[c] = pd.to_numeric(df[c], errors='coerce')

#         ds_id = uuid.uuid4().hex[:12]
#         headers = [str(c) for c in df.columns]
#         data_headers = headers[1:]

#         # stable row ids
#         rid_to_df_idx = {str(i): int(i) for i in range(len(df))}
#         ds = Dataset(id=ds_id, df=df, label_col=label_col, version=1,
#                      rid_to_df_idx=rid_to_df_idx, headers=headers, data_headers=data_headers)
        
#         if self.db:
#             ddir = self.root / 'datasets' / ds_id
#             file_path = str(ddir / 'data.parquet')
            
#             with self.db.get_connection() as conn:
#                 conn.execute("""
#                     INSERT OR REPLACE INTO datasets 
#                     (id, file_path, row_count, col_count, headers, row_labels, created_at)
#                     VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
#                 """, (
#                     ds_id,
#                     file_path,
#                     len(df),
#                     len(df.columns),
#                     json.dumps(headers),
#                     json.dumps(df.iloc[:, 0].tolist()),  # First column as row labels
#                 ))

#         self.cache[ds_id] = ds
#         self._persist(ds)
#         return ds

#     # ---------- query ----------
#     def list_ids(self) -> List[str]:
#         return list(self.cache.keys())

#     def get(self, ds_id: str) -> Dataset:
#         if ds_id in self.cache:
#             return self.cache[ds_id]
#         # attempt load from disk
#         ddir = self.root / 'datasets' / ds_id
#         if not ddir.exists():
#             raise KeyError(ds_id)
#         df = pd.read_parquet(ddir / 'data.parquet')
#         meta = json.loads((ddir / 'meta.json').read_text(encoding='utf-8'))
#         headers = meta['headers']
#         label_col = meta['label_col']
#         data_headers = headers[1:]
#         rid_to_df_idx = {str(i): int(i) for i in range(len(df))}
#         ds = Dataset(id=ds_id, df=df, label_col=label_col, version=meta['version'],
#                      rid_to_df_idx=rid_to_df_idx, headers=headers, data_headers=data_headers)
#         self.cache[ds_id] = ds
#         return ds

#     def slice_rows(self, ds_id: str, start: int, end: int) -> Tuple[List[dict], int]:
#         ds = self.get(ds_id)
#         end = min(end, len(ds.df))
#         part = ds.df.iloc[start:end]
#         rows = []
#         for i, (_, row) in enumerate(part.iterrows(), start=start):
#             rid = str(i)
#             rec = {'_rid': rid, 'label': str(row.iloc[0])}
#             for j, col in enumerate(ds.data_headers):
#                 v = row[col]
#                 rec[f'c{j}'] = float(v) if pd.notna(v) else None
#             rows.append(rec)
#         return rows, len(ds.df)

#     # ---------- mutate ----------
#     def apply_patch(self, ds_id: str, rid: str, col: str, value) -> int:
#         ds = self.get(ds_id)
#         idx = ds.rid_to_df_idx.get(str(rid))
#         if idx is None:
#             raise KeyError(f"rid {rid} not found")
#         # map cN to column
#         if col.startswith('c'):
#             j = int(col[1:])
#             colname = ds.data_headers[j]
#             # +1 because df includes label in column[0]
#             ds.df.iat[idx, j+1] = float(value) if value is not None else None
#         else:
#             # allow header name too
#             j = ds.df.columns.get_loc(col)
#             ds.df.iat[idx, j] = float(value) if value is not None else None
#         ds.version += 1
#         self._append_patch_log(ds, rid, col, value, ds.version)
#         return ds.version

#     # ---------- persist ----------
#     def _persist(self, ds: Dataset):
#         import pyarrow as pa, pyarrow.parquet as pq
#         ddir = self.root / 'datasets' / ds.id
#         ddir.mkdir(parents=True, exist_ok=True)
#         # write parquet via pyarrow for speed
#         table = pa.Table.from_pandas(ds.df, preserve_index=False)
#         pq.write_table(table, ddir / "data.parquet")
#         meta = {"id": ds.id, "headers": ds.headers, "label_col": ds.label_col, "version": ds.version}
#         (ddir / "meta.json").write_text(json.dumps(meta), encoding="utf-8")

#     def _append_patch_log(self, ds: Dataset, rid, col, value, version):
#         ddir = self.root / 'datasets' / ds.id
#         with open(ddir / "patches.jsonl", "a", encoding="utf-8") as f:
#             f.write(json.dumps({"rid": rid, "col": col, "value": value, "v": version}) + "\n")


#     def apply_patches(self, ds_id: str, patches) -> tuple[list[int], dict[int, float | None]]:
#         """
#         Apply a list of {rid, col, value} items. Bumps version ONCE.
#         Returns (conflict_indexes, server_values_by_index) - basic structure for future validation feedback.
#         """
#         ds = self.get(ds_id)
#         conflicts: list[int] = []
#         server_vals: dict[int, float | None] = {}
#         for i, p in enumerate(patches):
#             rid = str(p.rid) if hasattr(p, 'rid') else str(p.get('rid'))
#             col = p.col if hasattr(p, 'col') else p.get('col')
#             val = p.value if hasattr(p, 'value') else p.get('value')
#             idx = ds.rid_to_df_idx.get(rid)
#             if idx is None:
#                 conflicts.append(i); server_vals[i] = None; continue
#             try:
#                 if isinstance(col, str) and col.startswith('c'):
#                     j = int(col[1:])
#                     colname = ds.data_headers[j]
#                     ds.df.iat[idx, j+1] = float(val) if val is not None else None
#                 else:
#                     j = ds.df.columns.get_loc(col)
#                     ds.df.iat[idx, j] = float(val) if val is not None else None
#             except Exception:
#                 conflicts.append(i)
#                 # report current server value for that cell
#                 try:
#                     sv = ds.df.iat[idx, j+1 if (isinstance(col, str) and col.startswith('c')) else j]
#                     server_vals[i] = float(sv) if sv is not None else None
#                 except Exception:
#                     server_vals[i] = None
#         # Single version bump for the whole batch
#         ds.version += 1
#         # Append to patch log (optional aggregation)
#         ddir = self.root / 'datasets' / ds.id
#         with open(ddir / "patches.jsonl", "a", encoding="utf-8") as f:
#             for p in patches:
#                 rec = {"rid": str(p.rid) if hasattr(p,'rid') else str(p.get('rid')),
#                        "col": p.col if hasattr(p,'col') else p.get('col'),
#                        "value": p.value if hasattr(p,'value') else p.get('value'),
#                        "v": ds.version}
#                 import json as _json
#                 f.write(_json.dumps(rec) + "\n")
#         return conflicts, server_vals



# # app/services/dataset_store.py
# from __future__ import annotations
# from dataclasses import dataclass
# from pathlib import Path
# from typing import Dict, List, Tuple, Optional
# import uuid
# import json
# import hashlib
# import pandas as pd
# import numpy as np

# @dataclass
# class Dataset:
#     id: str
#     df: pd.DataFrame
#     label_col: str
#     grid_hash: str  # Current hash of grid
#     rid_to_df_idx: Dict[str, int]
#     headers: List[str]           # original headers including label
#     data_headers: List[str]      # numeric headers (without label)
#     source_filename: Optional[str] = None
#     version: int = 1  

# class DatasetStore:
#     def __init__(self, root: Path, db=None):
#         self.root = Path(root)
#         (self.root / 'datasets').mkdir(parents=True, exist_ok=True)
#         self.cache: Dict[str, Dataset] = {}
#         self.db = db

#     # ============= Creation =============
    
#     # def open_dataframe(self, df: pd.DataFrame, label_col: Optional[str] = None,
#     #                    source_filename: Optional[str] = None) -> Dataset:
#     #     """Create new dataset from dataframe."""
        
#     #     if label_col is None:
#     #         label_col = str(df.columns[0])

#     #     # Ensure numeric columns are numeric
#     #     for c in df.columns[1:]:
#     #         df[c] = pd.to_numeric(df[c], errors='coerce')

#     #     ds_id = uuid.uuid4().hex[:12]
#     #     headers = [str(c) for c in df.columns]
#     #     data_headers = headers[1:]

#     #     # Stable row ids
#     #     rid_to_df_idx = {str(i): int(i) for i in range(len(df))}
        
#     #     # Calculate initial grid hash
#     #     grid_hash = self._compute_hash_from_df(df)
        
#     #     ds = Dataset(
#     #         id=ds_id, 
#     #         df=df, 
#     #         label_col=label_col, 
#     #         grid_hash=grid_hash,
#     #         rid_to_df_idx=rid_to_df_idx, 
#     #         headers=headers, 
#     #         data_headers=data_headers,
#     #         source_filename=source_filename
#     #     )
        
#     #     # Save to database
#     #     if self.db:
#     #         self._register_in_db(ds)
        
#     #     # Cache and persist
#     #     self.cache[ds_id] = ds
#     #     self._persist(ds)
        
#     #     return ds

#     def open_dataframe(self, df: pd.DataFrame, label_col: Optional[str] = None,
#                     source_filename: Optional[str] = None) -> Dataset:
#         """Create new dataset from dataframe with robust column handling."""
        
#         if label_col is None:
#             label_col = str(df.columns[0])

#         # Ensure numeric columns are numeric - with better error handling
#         for c in df.columns[1:]:
#             try:
#                 # First check if the column is accessible
#                 col_data = df[c]
                
#                 # Check if it's already numeric
#                 if pd.api.types.is_numeric_dtype(col_data):
#                     continue
                    
#                 # Check for problematic data types
#                 if hasattr(col_data, 'values'):
#                     # Check if values are multi-dimensional
#                     if hasattr(col_data.values, 'ndim') and col_data.values.ndim > 1:
#                         # Flatten multi-dimensional arrays
#                         df[c] = pd.Series(col_data.values.flatten()[:len(df)])
#                         df[c] = pd.to_numeric(df[c], errors='coerce')
#                     else:
#                         # Standard conversion
#                         df[c] = pd.to_numeric(df[c], errors='coerce')
#                 else:
#                     # If column is not a proper Series, try to convert it
#                     df[c] = pd.Series(list(col_data))
#                     df[c] = pd.to_numeric(df[c], errors='coerce')
                    
#             except TypeError as e:
#                 # If pd.to_numeric fails with TypeError
#                 print(f"Warning: Could not convert column '{c}' to numeric: {e}")
#                 try:
#                     # Try alternative approach - convert to string first
#                     df[c] = df[c].astype(str)
#                     df[c] = pd.to_numeric(df[c], errors='coerce')
#                 except Exception as e2:
#                     print(f"Failed to convert column '{c}' even as string: {e2}")
#                     # Fill with NaN to maintain structure
#                     df[c] = np.nan
                    
#             except Exception as e:
#                 print(f"Unexpected error converting column '{c}': {e}")
#                 # Fill problematic column with NaN rather than failing
#                 df[c] = np.nan

#         ds_id = uuid.uuid4().hex[:12]
#         headers = [str(c) for c in df.columns]
#         data_headers = headers[1:]

#         # Stable row ids
#         rid_to_df_idx = {str(i): int(i) for i in range(len(df))}
        
#         # Calculate initial grid hash
#         grid_hash = self._compute_hash_from_df(df)
        
#         ds = Dataset(
#             id=ds_id, 
#             df=df, 
#             label_col=label_col, 
#             grid_hash=grid_hash,
#             rid_to_df_idx=rid_to_df_idx, 
#             headers=headers, 
#             data_headers=data_headers,
#             source_filename=source_filename
#         )
        
#         # Save to database
#         if self.db:
#             self._register_in_db(ds)
        
#         # Cache and persist
#         self.cache[ds_id] = ds
#         self._persist(ds)
#         return ds
#     # def save_from_bytes(self, file_content: bytes, filename: str) -> str:
#     #     """Create dataset from file bytes using same logic as grid_screen."""
#     #     import io
#     #     from app.utils.grid_parser import _split_numeric_and_row_labels_simple
        
#     #     # Parse based on file type - SAME AS GRID_SCREEN
#     #     if filename.lower().endswith('.csv'):
#     #         df_all = pd.read_csv(io.BytesIO(file_content), header=None, skiprows=7, engine='python')
#     #     elif filename.lower().endswith(('.xlsx', '.xls')):
#     #         df_all = pd.read_excel(io.BytesIO(file_content), header=None, skiprows=6, engine='openpyxl')
#     #     else:
#     #         raise ValueError(f"Unsupported file type: {filename}")
        
#     #     # Process with parser - SAME AS GRID_SCREEN
#     #     grid_mm, col_headers, row_labels, row_label_name = _split_numeric_and_row_labels_simple(df_all)
        
#     #     # Create display dataframe - SAME AS GRID_SCREEN
#     #     df_display = pd.DataFrame(grid_mm, columns=col_headers)
#     #     df_display.insert(0, row_label_name, row_labels)
        
#     #     # Use existing open_dataframe method
#     #     dataset = self.open_dataframe(df_display, source_filename=filename)
#     #     return dataset.id

#     # def save_from_bytes(self, file_content: bytes, filename: str) -> str:
#     #     """Create dataset from file bytes using same logic as grid_screen."""
#     #     import io
#     #     import numpy as np
#     #     from app.utils.grid_parser import _split_numeric_and_row_labels_simple
        
#     #     # Parse based on file type - SAME AS GRID_SCREEN
#     #     if filename.lower().endswith('.csv'):
#     #         df_all = pd.read_csv(io.BytesIO(file_content), header=None, skiprows=7, engine='python')
            
#     #         # Process with parser (no transpose for CSV)
#     #         grid_mm, col_headers, row_labels, row_label_name = _split_numeric_and_row_labels_simple(df_all)
            
#     #         # Convert headers to strings
#     #         col_headers = [str(h) for h in col_headers]
            
#     #         # Create display dataframe
#     #         df_display = pd.DataFrame(grid_mm, columns=col_headers)
#     #         df_display.insert(0, str(row_label_name), row_labels)
            
#     #     elif filename.lower().endswith(('.xlsx', '.xls')):
#     #         # Check if it's the special Excel format (data at D22)
#     #         df_check = pd.read_excel(io.BytesIO(file_content), header=None, nrows=25, engine='openpyxl')
            
#     #         if df_check.shape[0] > 21 and df_check.shape[1] > 4:
#     #             # Check if data starts around E23
#     #             cell_e23 = df_check.iloc[22, 4] if pd.notna(df_check.iloc[22, 4]) else None
                
#     #             if cell_e23 is not None:
#     #                 # Special Excel format
#     #                 df_full = pd.read_excel(io.BytesIO(file_content), header=None, skiprows=21, engine='openpyxl')
                    
#     #                 # Get headers and labels
#     #                 original_col_headers = df_full.iloc[0, 4:].tolist()
#     #                 original_row_labels = df_full.iloc[1:, 3].tolist()
#     #                 grid_data = df_full.iloc[1:, 4:].values
                    
#     #                 # TRANSPOSE THE GRID FOR EXCEL
#     #                 grid_data_transposed = grid_data.T
                    
#     #                 # After transpose, swap headers and labels
#     #                 col_headers = [str(h) for h in original_row_labels]
#     #                 row_labels = original_col_headers
                    
#     #                 # Create the dataframe with transposed data
#     #                 df_display = pd.DataFrame(grid_data_transposed, columns=col_headers)
#     #                 df_display.insert(0, 'Position', row_labels)
                    
#     #             else:
#     #                 # Standard Excel format
#     #                 df_all = pd.read_excel(io.BytesIO(file_content), header=None, skiprows=6, engine='openpyxl')
                    
#     #                 # Process with parser then transpose
#     #                 grid_mm, col_headers, row_labels, row_label_name = _split_numeric_and_row_labels_simple(df_all)
                    
#     #                 # TRANSPOSE for Excel
#     #                 grid_mm = np.array(grid_mm).T
#     #                 # Swap headers and labels after transpose
#     #                 col_headers, row_labels = row_labels, col_headers
                    
#     #                 col_headers = [str(h) for h in col_headers]
                    
#     #                 # Create display dataframe with transposed data
#     #                 df_display = pd.DataFrame(grid_mm, columns=col_headers)
#     #                 df_display.insert(0, 'Position', row_labels)
#     #         else:
#     #             # Standard Excel format (fallback)
#     #             df_all = pd.read_excel(io.BytesIO(file_content), header=None, skiprows=6, engine='openpyxl')
                
#     #             # Process with parser then transpose
#     #             grid_mm, col_headers, row_labels, row_label_name = _split_numeric_and_row_labels_simple(df_all)
                
#     #             # TRANSPOSE for Excel
#     #             grid_mm = np.array(grid_mm).T
#     #             # Swap headers and labels after transpose
#     #             col_headers, row_labels = row_labels, col_headers
                
#     #             col_headers = [str(h) for h in col_headers]
                
#     #             # Create display dataframe with transposed data
#     #             df_display = pd.DataFrame(grid_mm, columns=col_headers)
#     #             df_display.insert(0, 'Position', row_labels)
#     #     else:
#     #         raise ValueError(f"Unsupported file type: {filename}")
        
#     #     # Use existing open_dataframe method
#     #     dataset = self.open_dataframe(df_display, source_filename=filename)
#     #     return dataset.id

#     # Minimal changes to dataset_store.py - only fix what's broken

#     def save_from_bytes(self, file_content: bytes, filename: str) -> str:
#         """Create dataset from file bytes using same logic as grid_screen."""
#         import io
#         import numpy as np
#         from app.utils.grid_parser import _split_numeric_and_row_labels_simple
        
#         # Parse based on file type - SAME AS GRID_SCREEN
#         if filename.lower().endswith('.csv'):
#             df_all = pd.read_csv(io.BytesIO(file_content), header=None, skiprows=7, engine='python')
            
#             # Process with parser (no transpose for CSV)
#             grid_mm, col_headers, row_labels, row_label_name = _split_numeric_and_row_labels_simple(df_all)
            
#             # Convert headers to strings
#             col_headers = [str(h) for h in col_headers]
            
#             # Create display dataframe
#             df_display = pd.DataFrame(grid_mm, columns=col_headers)
#             df_display.insert(0, str(row_label_name), row_labels)
            
#         elif filename.lower().endswith(('.xlsx', '.xls')):
#             # Check if it's the special Excel format (data at D22)
#             engine = 'xlrd' if filename.lower().endswith('.xls') else 'openpyxl'
#             print(f"[DEBUG] Processing Excel file: {filename}")
#             print(f"[DEBUG] Using engine: {engine}")

#             df_check = pd.read_excel(io.BytesIO(file_content), header=None, nrows=25, engine='openpyxl')
            
#             print(f"[DEBUG] Check dataframe shape: {df_check.shape}")

#             is_special_format = df_check.shape[1] > 200
#             print(f"[DEBUG] Shape: {df_check.shape}, Is special format: {is_special_format}")
            
#             if is_special_format:
#                 # Special Excel format (data at E23, many columns)
#                 print("[DEBUG] Using SPECIAL Excel format (skiprows=21, transpose)")
#                 df_full = pd.read_excel(io.BytesIO(file_content), header=None, skiprows=21, engine=engine)
                
#                 # Get headers and labels
#                 original_col_headers = df_full.iloc[0, 4:].tolist()
#                 original_row_labels = df_full.iloc[1:, 3].tolist()
#                 grid_data = df_full.iloc[1:, 4:].values
                
#                 # TRANSPOSE THE GRID FOR EXCEL
#                 grid_data_transposed = grid_data.T
                
#                 # After transpose, swap headers and labels
#                 col_headers = [str(h) if pd.notna(h) else '' for h in original_row_labels]
#                 row_labels = original_col_headers
                
#                 # Create the dataframe with transposed data
#                 df_display = pd.DataFrame(grid_data_transposed, columns=col_headers)
#                 df_display.insert(0, 'Position', row_labels)
                
#             else:
#                 # Standard Excel format
#                 print("[DEBUG] Using STANDARD Excel format (skiprows=6, transpose)")
#                 df_all = pd.read_excel(io.BytesIO(file_content), header=None, skiprows=6, engine=engine)
                
#                 # Process with parser then transpose
#                 grid_mm, col_headers, row_labels, row_label_name = _split_numeric_and_row_labels_simple(df_all)
                
#                 # TRANSPOSE for Excel
#                 grid_mm = np.array(grid_mm).T
#                 # Swap headers and labels after transpose
#                 col_headers, row_labels = row_labels, col_headers
                
#                 # Use empty string for NaN values
#                 col_headers = [str(h) if pd.notna(h) else '' for h in col_headers]
                
#                 # Create display dataframe with transposed data
#                 df_display = pd.DataFrame(grid_mm, columns=col_headers)
#                 df_display.insert(0, 'Position', row_labels)

#             # if df_check.shape[0] > 21 and df_check.shape[1] > 4:
#             #     # Check if data starts around E23
#             #     cell_e23 = df_check.iloc[22, 4] if pd.notna(df_check.iloc[22, 4]) else None
                
#             #     print(f"[DEBUG] Cell E23 value: {cell_e23}")
#             #     print(f"[DEBUG] Cell E23 type: {type(cell_e23)}")

#             #     if cell_e23 is not None:
#             #         # Special Excel format
#             #         df_full = pd.read_excel(io.BytesIO(file_content), header=None, skiprows=21, engine='openpyxl')
                    
#             #         # Get headers and labels
#             #         original_col_headers = df_full.iloc[0, 4:].tolist()
#             #         original_row_labels = df_full.iloc[1:, 3].tolist()
#             #         grid_data = df_full.iloc[1:, 4:].values
                    
#             #         # TRANSPOSE THE GRID FOR EXCEL
#             #         grid_data_transposed = grid_data.T
                    
#             #         # After transpose, swap headers and labels
#             #         # Use empty string for NaN values to preserve emptiness
#             #         col_headers = [str(h) if pd.notna(h) else '' for h in original_row_labels]
#             #         row_labels = original_col_headers
                    
#             #         # Create the dataframe with transposed data
#             #         df_display = pd.DataFrame(grid_data_transposed, columns=col_headers)
#             #         df_display.insert(0, 'Position', row_labels)
                    
#             #     else:
#             #         # Standard Excel format
#             #         df_all = pd.read_excel(io.BytesIO(file_content), header=None, skiprows=6, engine='openpyxl')
                    
#             #         # Process with parser then transpose
#             #         grid_mm, col_headers, row_labels, row_label_name = _split_numeric_and_row_labels_simple(df_all)
                    
#             #         # TRANSPOSE for Excel
#             #         grid_mm = np.array(grid_mm).T
#             #         # Swap headers and labels after transpose
#             #         col_headers, row_labels = row_labels, col_headers
                    
#             #         # Use empty string for NaN values
#             #         col_headers = [str(h) if pd.notna(h) else '' for h in col_headers]
                    
#             #         # Create display dataframe with transposed data
#             #         df_display = pd.DataFrame(grid_mm, columns=col_headers)
#             #         df_display.insert(0, 'Position', row_labels)
#             # else:
#             #     # Standard Excel format (fallback)
#             #     df_all = pd.read_excel(io.BytesIO(file_content), header=None, skiprows=6, engine='openpyxl')
                
#             #     # Process with parser then transpose
#             #     grid_mm, col_headers, row_labels, row_label_name = _split_numeric_and_row_labels_simple(df_all)
                
#             #     # TRANSPOSE for Excel
#             #     grid_mm = np.array(grid_mm).T
#             #     # Swap headers and labels after transpose
#             #     col_headers, row_labels = row_labels, col_headers
                
#             #     # Use empty string for NaN values
#             #     col_headers = [str(h) if pd.notna(h) else '' for h in col_headers]
                
#             #     # Create display dataframe with transposed data
#             #     df_display = pd.DataFrame(grid_mm, columns=col_headers)
#             #     df_display.insert(0, 'Position', row_labels)
#         else:
#             raise ValueError(f"Unsupported file type: {filename}")
        
#         # Fix empty and duplicate column names
#         seen = {}
#         new_columns = []
#         nan_counter = 0
        
#         for col in df_display.columns:
#             # Handle empty/NaN columns
#             if col == '' or pd.isna(col) or str(col).lower() == 'nan':
#                 nan_counter += 1
#                 new_columns.append(f'Nan{nan_counter}')
#             elif col in seen:
#                 # Handle other duplicates
#                 seen[col] += 1
#                 new_columns.append(f"{col}_{seen[col]}")
#             else:
#                 # Keep original name for non-empty, non-duplicate columns
#                 seen[col] = 0
#                 new_columns.append(col)
        
#         df_display.columns = new_columns
        
#         # Use existing open_dataframe method
#         dataset = self.open_dataframe(df_display, source_filename=filename)
#         return dataset.id
#     # ============= Retrieval =============
    
#     def get(self, ds_id: str) -> Dataset:
#         """Get dataset, loading from disk if needed."""
#         if ds_id in self.cache:
#             return self.cache[ds_id]
        
#         # Load from disk
#         ddir = self.root / 'datasets' / ds_id
#         if not ddir.exists():
#             raise KeyError(f"Dataset {ds_id} not found")
        
#         df = pd.read_parquet(ddir / 'data.parquet')
#         meta = json.loads((ddir / 'meta.json').read_text(encoding='utf-8'))
        
#         headers = meta['headers']
#         label_col = meta['label_col']
#         data_headers = headers[1:]
#         rid_to_df_idx = {str(i): int(i) for i in range(len(df))}
        
#         ds = Dataset(
#             id=ds_id, 
#             df=df, 
#             label_col=label_col,
#             grid_hash=meta.get('grid_hash', self._compute_hash_from_df(df)),
#             rid_to_df_idx=rid_to_df_idx, 
#             headers=headers, 
#             data_headers=data_headers,
#             source_filename=meta.get('source_filename'),
#             version=meta.get('version', 1)
#         )
        
#         self.cache[ds_id] = ds
#         return ds

#     def get_hash(self, ds_id: str) -> str:
#         """Get current grid hash for dataset."""
#         ds = self.get(ds_id)
#         return ds.grid_hash

#     def exists(self, ds_id: str) -> bool:
#         """Check if dataset exists."""
#         if ds_id in self.cache:
#             return True
#         ddir = self.root / 'datasets' / ds_id
#         return ddir.exists()

#     # ============= Grid Access =============
    
#     def get_grid(self, ds_id: str) -> List[List[float]]:
#         """Get grid data (numeric columns only) as list of lists."""
#         ds = self.get(ds_id)
#         return ds.df.iloc[:, 1:].values.tolist()
    
#     def slice_rows(self, ds_id: str, start: int, end: int) -> Tuple[List[dict], int]:
#         """Get slice of rows for display."""
#         ds = self.get(ds_id)
#         end = min(end, len(ds.df))
#         part = ds.df.iloc[start:end]
#         rows = []
#         for i, (_, row) in enumerate(part.iterrows(), start=start):
#             rid = str(i)
#             rec = {'_rid': rid, 'label': str(row.iloc[0])}
#             for j, col in enumerate(ds.data_headers):
#                 v = row[col]
#                 rec[f'c{j}'] = float(v) if pd.notna(v) else None
#             rows.append(rec)
#         return rows, len(ds.df)

#     # ============= Modification =============
    
#     def apply_patch(self, ds_id: str, rid: str, col: str, value) -> str:
#         """Apply single patch and return new grid hash."""
#         print(f"Applying patch: ds_id={ds_id}, rid={rid}, col={col}, value={value}")
#         ds = self.get(ds_id)
#         idx = ds.rid_to_df_idx.get(str(rid))
#         if idx is None:
#             raise KeyError(f"rid {rid} not found")
        
#         # Apply the change
#         if col.startswith('c'):
#             j = int(col[1:])
#             # +1 because df includes label in column[0]
#             ds.df.iat[idx, j+1] = float(value) if value is not None else None
#         else:
#             j = ds.df.columns.get_loc(col)
#             ds.df.iat[idx, j] = float(value) if value is not None else None
        
#         # Recalculate hash
#         ds.grid_hash = self._compute_hash_from_df(ds.df)
        
#         # Update database
#         if self.db:
#             self._update_grid_hash_in_db(ds_id, ds.grid_hash)
        
#         # Persist changes
#         self._persist(ds)
#         self._append_patch_log(ds, rid, col, value)
        
#         return ds.grid_hash

#     def apply_patches(self, ds_id: str, patches) -> Tuple[List[int], Dict[int, Optional[float]], str]:
#         """
#         Apply multiple patches and return conflicts and new grid hash.
#         Returns: (conflict_indexes, server_values, new_grid_hash)
#         """
#         print("Applying patches:", patches)
#         ds = self.get(ds_id)
#         conflicts: List[int] = []
#         server_vals: Dict[int, Optional[float]] = {}
        
#         for i, p in enumerate(patches):
#             rid = str(p.rid) if hasattr(p, 'rid') else str(p.get('rid'))
#             col = p.col if hasattr(p, 'col') else p.get('col')
#             val = p.value if hasattr(p, 'value') else p.get('value')
            
#             idx = ds.rid_to_df_idx.get(rid)
#             if idx is None:
#                 conflicts.append(i)
#                 server_vals[i] = None
#                 continue
            
#             try:
#                 if isinstance(col, str) and col.startswith('c'):
#                     j = int(col[1:])
#                     ds.df.iat[idx, j+1] = float(val) if val is not None else None
#                 else:
#                     j = ds.df.columns.get_loc(col)
#                     ds.df.iat[idx, j] = float(val) if val is not None else None
#             except Exception:
#                 conflicts.append(i)
#                 # Report current server value for that cell
#                 try:
#                     if isinstance(col, str) and col.startswith('c'):
#                         j = int(col[1:])
#                         sv = ds.df.iat[idx, j+1]
#                     else:
#                         j = ds.df.columns.get_loc(col)
#                         sv = ds.df.iat[idx, j]
#                     server_vals[i] = float(sv) if pd.notna(sv) else None
#                 except Exception:
#                     server_vals[i] = None
        
#         # Recalculate hash after all patches
#         ds.grid_hash = self._compute_hash_from_df(ds.df)
#         ds.version = getattr(ds, 'version', 1) + 1

#         # Update database
#         if self.db:
#             self._update_grid_hash_in_db(ds_id, ds.grid_hash)
        
#         # Persist changes
#         self._persist(ds)
        
#         # Log patches
#         for p in patches:
#             self._append_patch_log(
#                 ds,
#                 str(p.rid) if hasattr(p, 'rid') else str(p.get('rid')),
#                 p.col if hasattr(p, 'col') else p.get('col'),
#                 p.value if hasattr(p, 'value') else p.get('value')
#             )
        
#         # return conflicts, server_vals, ds.grid_hash
#         return conflicts, server_vals

#     # ============= Private Helpers =============
    
#     # def _compute_hash_from_df(self, df: pd.DataFrame) -> str:
#     #     """Compute hash of dataframe grid data."""
#     #     # Only hash numeric columns (excluding label column)
#     #     grid_data = df.iloc[:, 1:].values
        
#     #     # Convert to bytes for hashing
#     #     if len(grid_data) > 0:
#     #         # Use numpy's tobytes for consistent hashing
#     #         grid_bytes = grid_data.astype(np.float32).tobytes()
#     #     else:
#     #         grid_bytes = b"empty"
        
#     #     # Return first 16 chars of hash
#     #     return hashlib.md5(grid_bytes).hexdigest()[:16]

#     def _compute_hash_from_df(self, df: pd.DataFrame) -> str:
#         """Compute hash of dataframe grid data."""
#         import json
        
#         # Only hash numeric columns (excluding label column)
#         grid_data = df.iloc[:, 1:].values
        
#         if len(grid_data) > 0:
#             # Convert to list for consistent JSON serialization
#             grid_list = grid_data.tolist()
#             # Use JSON for deterministic string representation
#             grid_str = json.dumps(grid_list, sort_keys=True, separators=(',', ':'))
#             grid_bytes = grid_str.encode('utf-8')
#         else:
#             grid_bytes = b"empty"
        
#         # Return first 16 chars of hash
#         return hashlib.md5(grid_bytes).hexdigest()[:16]
    
#     def _register_in_db(self, ds: Dataset):
#         """Register dataset in database."""
#         ddir = self.root / 'datasets' / ds.id
#         file_path = str(ddir / 'data.parquet')
        
#         with self.db.get_connection() as conn:
#             conn.execute("""
#                 INSERT OR REPLACE INTO datasets 
#                 (id, file_path, row_count, col_count, source_filename,
#                  headers, row_labels, grid_hash, created_at, updated_at)
#                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
#             """, (
#                 ds.id,
#                 file_path,
#                 len(ds.df),
#                 len(ds.df.columns),
#                 ds.source_filename,
#                 json.dumps(ds.headers),
#                 json.dumps(ds.df.iloc[:, 0].tolist()),
#                 ds.grid_hash
#             ))
    
#     def _update_grid_hash_in_db(self, ds_id: str, grid_hash: str):
#         """Update grid hash in database when grid changes."""
#         if self.db:
#             with self.db.get_connection() as conn:
#                 conn.execute("""
#                     UPDATE datasets 
#                     SET grid_hash = ?, updated_at = CURRENT_TIMESTAMP
#                     WHERE id = ?
#                 """, (grid_hash, ds_id))
                
#                 # Mark analyses as potentially invalid
#                 conn.execute("""
#                     UPDATE sessions 
#                     SET grid_hash = NULL
#                     WHERE dataset_id = ? AND grid_hash != ?
#                 """, (ds_id, grid_hash))
    
#     def _persist(self, ds: Dataset):
#         """Persist dataset to disk."""
#         import pyarrow as pa
#         import pyarrow.parquet as pq
        
#         ddir = self.root / 'datasets' / ds.id
#         ddir.mkdir(parents=True, exist_ok=True)
        
#         # Write parquet
#         table = pa.Table.from_pandas(ds.df, preserve_index=False)
#         pq.write_table(table, ddir / 'data.parquet')
        
#         # Write metadata
#         meta = {
#             "id": ds.id,
#             "headers": ds.headers,
#             "label_col": ds.label_col,
#             "grid_hash": ds.grid_hash,
#             "source_filename": ds.source_filename,
#             "version": getattr(ds, 'version', 1) 
#         }
#         (ddir / 'meta.json').write_text(json.dumps(meta), encoding='utf-8')
    
#     def _append_patch_log(self, ds: Dataset, rid, col, value):
#         """Append patch to log file for audit trail."""
#         ddir = self.root / 'datasets' / ds.id
#         with open(ddir / 'patches.jsonl', 'a', encoding='utf-8') as f:
#             f.write(json.dumps({
#                 "rid": rid,
#                 "col": col,
#                 "value": value,
#                 "hash": ds.grid_hash,
#                 "timestamp": pd.Timestamp.now().isoformat()
#             }) + "\n")
    
#     # ============= Cleanup =============
    
#     def cleanup_old_datasets(self, days: int = 30):
#         """Remove datasets not referenced by any session."""
#         if not self.db:
#             return
        
#         with self.db.get_connection() as conn:
#             # Find orphaned datasets
#             orphaned = conn.execute("""
#                 SELECT d.id 
#                 FROM datasets d
#                 LEFT JOIN sessions s ON d.id = s.dataset_id
#                 LEFT JOIN batch_items bi ON d.id = bi.dataset_id
#                 WHERE s.id IS NULL AND bi.id IS NULL
#                 AND d.created_at < datetime('now', ? || ' days')
#             """, (-days,)).fetchall()
            
#             for row in orphaned:
#                 ds_id = row['id']
#                 # Remove from disk
#                 ddir = self.root / 'datasets' / ds_id
#                 if ddir.exists():
#                     import shutil
#                     shutil.rmtree(ddir)
                
#                 # Remove from cache
#                 self.cache.pop(ds_id, None)
                
#                 # Remove from database
#                 conn.execute("DELETE FROM datasets WHERE id = ?", (ds_id,))

#     def compress_dataset(self, ds_id: str) -> Tuple[str, str]:
#         """
#         Compress an existing dataset's grid and update it.
#         Returns (new_grid_hash, pipe_type)
#         """
#         from app.services.grid_compression import compress_csv_grid
        
#         # Get current dataset
#         ds = self.get(ds_id)
        
#         # Compress the grid
#         compressed_df, pipe_type = compress_csv_grid(ds.df)
        
#         # ✅ CRITICAL: Reset column names to match expected format
#         # First column should be the label column name, rest should be numeric strings
#         new_columns = [ds.label_col] + [str(i) for i in range(1, len(compressed_df.columns))]
#         compressed_df.columns = new_columns
        
#         for c in compressed_df.columns[1:]:  # Skip label column
#             try:
#                 compressed_df[c] = pd.to_numeric(compressed_df[c], errors='coerce')
#             except Exception as e:
#                 print(f"Warning: Could not convert column '{c}' to numeric after compression: {e}")
#                 compressed_df[c] = np.nan
                
#         # Update dataset with compressed data
#         ds.df = compressed_df
        
#         # Recalculate hash
#         ds.grid_hash = self._compute_hash_from_df(compressed_df)
        
#         # ✅ Update headers to match new column structure
#         ds.headers = new_columns
#         ds.data_headers = new_columns[1:]  # All columns except first (label)
        
#         # Update rid_to_df_idx to match new row count
#         ds.rid_to_df_idx = {str(i): int(i) for i in range(len(compressed_df))}
        
#         # Update database
#         if self.db:
#             self._update_grid_hash_in_db(ds_id, ds.grid_hash)
            
#             # Update row/col counts and headers
#             with self.db.get_connection() as conn:
#                 conn.execute("""
#                     UPDATE datasets 
#                     SET row_count = ?, col_count = ?, 
#                         headers = ?, 
#                         row_labels = ?,
#                         updated_at = CURRENT_TIMESTAMP
#                     WHERE id = ?
#                 """, (
#                     len(ds.df), 
#                     len(ds.df.columns), 
#                     json.dumps(ds.headers),
#                     json.dumps(ds.df.iloc[:, 0].tolist()),
#                     ds_id
#                 ))
        
#         # Persist changes
#         self._persist(ds)
        
#         print(f"Compressed dataset {ds_id} ({pipe_type})")
        
#         return ds.grid_hash, pipe_type


















# app/services/dataset_store.py
from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import uuid
import json
import hashlib
import pandas as pd
import numpy as np

@dataclass
class Dataset:
    id: str
    df: pd.DataFrame
    label_col: str
    grid_hash: str  # Current hash of grid
    rid_to_df_idx: Dict[str, int]
    headers: List[str]           # original headers including label
    data_headers: List[str]      # numeric headers (without label)
    source_filename: Optional[str] = None
    version: int = 1  

class DatasetStore:
    def __init__(self, root: Path, db=None):
        self.root = Path(root)
        (self.root / 'datasets').mkdir(parents=True, exist_ok=True)
        self.cache: Dict[str, Dataset] = {}
        self.db = db

    # ============= Creation =============
    
    # def open_dataframe(self, df: pd.DataFrame, label_col: Optional[str] = None,
    #                 source_filename: Optional[str] = None) -> Dataset:
        
    def open_dataframe(self, df: pd.DataFrame, label_col: Optional[str] = None,
                source_filename: Optional[str] = None,
                persist: bool = True) -> Dataset:
        """Create new dataset from dataframe with robust column handling."""
        
        if label_col is None:
            label_col = str(df.columns[0])

        # Ensure numeric columns are numeric - with better error handling
        for c in df.columns[1:]:
            try:
                # First check if the column is accessible
                col_data = df[c]
                
                # Check if it's already numeric
                if pd.api.types.is_numeric_dtype(col_data):
                    continue
                    
                # Check for problematic data types
                if hasattr(col_data, 'values'):
                    # Check if values are multi-dimensional
                    if hasattr(col_data.values, 'ndim') and col_data.values.ndim > 1:
                        # Flatten multi-dimensional arrays
                        df[c] = pd.Series(col_data.values.flatten()[:len(df)])
                        df[c] = pd.to_numeric(df[c], errors='coerce')
                    else:
                        # Standard conversion
                        df[c] = pd.to_numeric(df[c], errors='coerce')
                else:
                    # If column is not a proper Series, try to convert it
                    df[c] = pd.Series(list(col_data))
                    df[c] = pd.to_numeric(df[c], errors='coerce')
                    
            except TypeError as e:
                # If pd.to_numeric fails with TypeError
                print(f"Warning: Could not convert column '{c}' to numeric: {e}")
                try:
                    # Try alternative approach - convert to string first
                    df[c] = df[c].astype(str)
                    df[c] = pd.to_numeric(df[c], errors='coerce')
                except Exception as e2:
                    print(f"Failed to convert column '{c}' even as string: {e2}")
                    # Fill with NaN to maintain structure
                    df[c] = np.nan
                    
            except Exception as e:
                print(f"Unexpected error converting column '{c}': {e}")
                # Fill problematic column with NaN rather than failing
                df[c] = np.nan

        ds_id = uuid.uuid4().hex[:12]
        headers = [str(c) for c in df.columns]
        data_headers = headers[1:]

        # Stable row ids
        rid_to_df_idx = {str(i): int(i) for i in range(len(df))}
        
        # Calculate initial grid hash
        grid_hash = self._compute_hash_from_df(df)
        
        ds = Dataset(
            id=ds_id, 
            df=df, 
            label_col=label_col, 
            grid_hash=grid_hash,
            rid_to_df_idx=rid_to_df_idx, 
            headers=headers, 
            data_headers=data_headers,
            source_filename=source_filename
        )
        
        # Save to database
        # if self.db:
        #     self._register_in_db(ds)
        
        # # Cache and persist
        # self.cache[ds_id] = ds
        # self._persist(ds)
        # return ds
        if persist:
            if self.db:
                self._register_in_db(ds)
            self._persist(ds)

        self.cache[ds_id] = ds
        return ds
    
    # Minimal changes to dataset_store.py - only fix what's broken

    def save_from_bytes(self, file_content: bytes, filename: str) -> str:
        """Create dataset from file bytes. Shares one parser with grid_screen."""
        from app.utils.grid_parser import parse_measurement_file

        df_display = parse_measurement_file(file_content, filename)
        dataset = self.open_dataframe(df_display, source_filename=filename)
        return dataset.id

    def _save_from_bytes_legacy(self, file_content: bytes, filename: str) -> str:
        """Superseded by parse_measurement_file. Retained for reference only."""
        import io
        import numpy as np
        from app.utils.grid_parser import _split_numeric_and_row_labels_simple

        # Parse based on file type - SAME AS GRID_SCREEN
        if filename.lower().endswith('.csv'):
            df_all = pd.read_csv(io.BytesIO(file_content), header=None, skiprows=7, engine='python')
            
            # Process with parser (no transpose for CSV)
            grid_mm, col_headers, row_labels, row_label_name = _split_numeric_and_row_labels_simple(df_all)
            
            # Convert headers to strings
            col_headers = [str(h) for h in col_headers]
            
            # Create display dataframe
            df_display = pd.DataFrame(grid_mm, columns=col_headers)
            df_display.insert(0, str(row_label_name), row_labels)
            
        elif filename.lower().endswith(('.xlsx', '.xls')):
            # Check if it's the special Excel format (data at D22)
            engine = 'xlrd' if filename.lower().endswith('.xls') else 'openpyxl'
            print(f"[DEBUG] Processing Excel file: {filename}")
            print(f"[DEBUG] Using engine: {engine}")

            df_check = pd.read_excel(io.BytesIO(file_content), header=None, nrows=25, engine='openpyxl')
            
            print(f"[DEBUG] Check dataframe shape: {df_check.shape}")

            is_special_format = df_check.shape[1] > 200
            print(f"[DEBUG] Shape: {df_check.shape}, Is special format: {is_special_format}")
            
            if is_special_format:
                # Special Excel format (data at E23, many columns)
                print("[DEBUG] Using SPECIAL Excel format (skiprows=21, transpose)")
                df_full = pd.read_excel(io.BytesIO(file_content), header=None, skiprows=21, engine=engine)
                
                # Get headers and labels
                original_col_headers = df_full.iloc[0, 4:].tolist()
                original_row_labels = df_full.iloc[1:, 3].tolist()
                grid_data = df_full.iloc[1:, 4:].values
                
                # TRANSPOSE THE GRID FOR EXCEL
                grid_data_transposed = grid_data.T
                
                # After transpose, swap headers and labels
                col_headers = [str(h) if pd.notna(h) else '' for h in original_row_labels]
                row_labels = original_col_headers
                
                # Create the dataframe with transposed data
                df_display = pd.DataFrame(grid_data_transposed, columns=col_headers)
                df_display.insert(0, 'Position', row_labels)
                
            else:
                # Standard Excel format
                print("[DEBUG] Using STANDARD Excel format (skiprows=6, transpose)")
                df_all = pd.read_excel(io.BytesIO(file_content), header=None, skiprows=6, engine=engine)
                
                # Process with parser then transpose
                grid_mm, col_headers, row_labels, row_label_name = _split_numeric_and_row_labels_simple(df_all)
                
                # TRANSPOSE for Excel
                grid_mm = np.array(grid_mm).T
                # Swap headers and labels after transpose
                col_headers, row_labels = row_labels, col_headers
                
                # Use empty string for NaN values
                col_headers = [str(h) if pd.notna(h) else '' for h in col_headers]
                
                # Create display dataframe with transposed data
                df_display = pd.DataFrame(grid_mm, columns=col_headers)
                df_display.insert(0, 'Position', row_labels)

        else:
            raise ValueError(f"Unsupported file type: {filename}")
        
        # Fix empty and duplicate column names
        seen = {}
        new_columns = []
        nan_counter = 0
        
        for col in df_display.columns:
            # Handle empty/NaN columns
            if col == '' or pd.isna(col) or str(col).lower() == 'nan':
                nan_counter += 1
                new_columns.append(f'Nan{nan_counter}')
            elif col in seen:
                # Handle other duplicates
                seen[col] += 1
                new_columns.append(f"{col}_{seen[col]}")
            else:
                # Keep original name for non-empty, non-duplicate columns
                seen[col] = 0
                new_columns.append(col)
        
        df_display.columns = new_columns
        
        # Use existing open_dataframe method
        dataset = self.open_dataframe(df_display, source_filename=filename)
        return dataset.id
    # ============= Retrieval =============
    
    def get(self, ds_id: str) -> Dataset:
        """Get dataset, loading from disk if needed."""
        if ds_id in self.cache:
            return self.cache[ds_id]
        
        # Load from disk
        ddir = self.root / 'datasets' / ds_id
        if not ddir.exists():
            raise KeyError(f"Dataset {ds_id} not found")
        
        df = pd.read_parquet(ddir / 'data.parquet')
        meta = json.loads((ddir / 'meta.json').read_text(encoding='utf-8'))
        
        headers = meta['headers']
        label_col = meta['label_col']
        data_headers = headers[1:]
        rid_to_df_idx = {str(i): int(i) for i in range(len(df))}
        
        ds = Dataset(
            id=ds_id, 
            df=df, 
            label_col=label_col,
            grid_hash=meta.get('grid_hash', self._compute_hash_from_df(df)),
            rid_to_df_idx=rid_to_df_idx, 
            headers=headers, 
            data_headers=data_headers,
            source_filename=meta.get('source_filename'),
            version=meta.get('version', 1)
        )
        
        self.cache[ds_id] = ds
        return ds

    def get_hash(self, ds_id: str) -> str:
        """Get current grid hash for dataset."""
        ds = self.get(ds_id)
        return ds.grid_hash

    def exists(self, ds_id: str) -> bool:
        """Check if dataset exists."""
        if ds_id in self.cache:
            return True
        ddir = self.root / 'datasets' / ds_id
        return ddir.exists()

    # ============= Grid Access =============
    
    def get_grid(self, ds_id: str) -> List[List[float]]:
        """Get grid data (numeric columns only) as list of lists."""
        ds = self.get(ds_id)
        return ds.df.iloc[:, 1:].values.tolist()
    
    def slice_rows(self, ds_id: str, start: int, end: int) -> Tuple[List[dict], int]:
        """Get slice of rows for display."""
        ds = self.get(ds_id)
        end = min(end, len(ds.df))
        part = ds.df.iloc[start:end]
        rows = []
        for i, (_, row) in enumerate(part.iterrows(), start=start):
            rid = str(i)
            rec = {'_rid': rid, 'label': str(row.iloc[0])}
            for j, col in enumerate(ds.data_headers):
                v = row[col]
                rec[f'c{j}'] = float(v) if pd.notna(v) else None
            rows.append(rec)
        return rows, len(ds.df)

    # ============= Modification =============
    
    def apply_patch(self, ds_id: str, rid: str, col: str, value) -> str:
        """Apply single patch and return new grid hash."""
        print(f"Applying patch: ds_id={ds_id}, rid={rid}, col={col}, value={value}")
        ds = self.get(ds_id)
        idx = ds.rid_to_df_idx.get(str(rid))
        if idx is None:
            raise KeyError(f"rid {rid} not found")
        
        # Apply the change
        if col.startswith('c'):
            j = int(col[1:])
            # +1 because df includes label in column[0]
            ds.df.iat[idx, j+1] = float(value) if value is not None else None
        else:
            j = ds.df.columns.get_loc(col)
            ds.df.iat[idx, j] = float(value) if value is not None else None
        
        # Recalculate hash
        ds.grid_hash = self._compute_hash_from_df(ds.df)
        
        # Update database
        if self.db:
            self._update_grid_hash_in_db(ds_id, ds.grid_hash)
        
        # Persist changes
        self._persist(ds)
        self._append_patch_log(ds, rid, col, value)
        
        return ds.grid_hash

    def apply_patches(self, ds_id: str, patches) -> Tuple[List[int], Dict[int, Optional[float]], str]:
        """
        Apply multiple patches and return conflicts and new grid hash.
        Returns: (conflict_indexes, server_values, new_grid_hash)
        """
        print("Applying patches:", patches)
        ds = self.get(ds_id)
        conflicts: List[int] = []
        server_vals: Dict[int, Optional[float]] = {}
        
        for i, p in enumerate(patches):
            rid = str(p.rid) if hasattr(p, 'rid') else str(p.get('rid'))
            col = p.col if hasattr(p, 'col') else p.get('col')
            val = p.value if hasattr(p, 'value') else p.get('value')
            
            idx = ds.rid_to_df_idx.get(rid)
            if idx is None:
                conflicts.append(i)
                server_vals[i] = None
                continue
            
            try:
                if isinstance(col, str) and col.startswith('c'):
                    j = int(col[1:])
                    ds.df.iat[idx, j+1] = float(val) if val is not None else None
                else:
                    j = ds.df.columns.get_loc(col)
                    ds.df.iat[idx, j] = float(val) if val is not None else None
            except Exception:
                conflicts.append(i)
                # Report current server value for that cell
                try:
                    if isinstance(col, str) and col.startswith('c'):
                        j = int(col[1:])
                        sv = ds.df.iat[idx, j+1]
                    else:
                        j = ds.df.columns.get_loc(col)
                        sv = ds.df.iat[idx, j]
                    server_vals[i] = float(sv) if pd.notna(sv) else None
                except Exception:
                    server_vals[i] = None
        
        # Recalculate hash after all patches
        ds.grid_hash = self._compute_hash_from_df(ds.df)
        ds.version = getattr(ds, 'version', 1) + 1

        # Update database
        if self.db:
            self._update_grid_hash_in_db(ds_id, ds.grid_hash)
        
        # Persist changes
        self._persist(ds)
        
        # Log patches
        for p in patches:
            self._append_patch_log(
                ds,
                str(p.rid) if hasattr(p, 'rid') else str(p.get('rid')),
                p.col if hasattr(p, 'col') else p.get('col'),
                p.value if hasattr(p, 'value') else p.get('value')
            )
        
        # return conflicts, server_vals, ds.grid_hash
        return conflicts, server_vals

    # ============= Private Helpers =============
    

    def _compute_hash_from_df(self, df: pd.DataFrame) -> str:
        """Compute hash of dataframe grid data."""
        import json
        
        # Only hash numeric columns (excluding label column)
        grid_data = df.iloc[:, 1:].values
        
        if len(grid_data) > 0:
            # Convert to list for consistent JSON serialization
            grid_list = grid_data.tolist()
            # Use JSON for deterministic string representation
            grid_str = json.dumps(grid_list, sort_keys=True, separators=(',', ':'))
            grid_bytes = grid_str.encode('utf-8')
        else:
            grid_bytes = b"empty"
        
        # Return first 16 chars of hash
        return hashlib.md5(grid_bytes).hexdigest()[:16]
    
    def _register_in_db(self, ds: Dataset):
        """Register dataset in database."""
        ddir = self.root / 'datasets' / ds.id
        file_path = str(ddir / 'data.parquet')
        
        with self.db.get_connection() as conn:
            conn.execute("""
                INSERT OR REPLACE INTO datasets 
                (id, file_path, row_count, col_count, source_filename,
                 headers, row_labels, grid_hash, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
            """, (
                ds.id,
                file_path,
                len(ds.df),
                len(ds.df.columns),
                ds.source_filename,
                json.dumps(ds.headers),
                json.dumps(ds.df.iloc[:, 0].tolist()),
                ds.grid_hash
            ))
    
    def _update_grid_hash_in_db(self, ds_id: str, grid_hash: str):
        """Update grid hash in database when grid changes."""
        if self.db:
            with self.db.get_connection() as conn:
                conn.execute("""
                    UPDATE datasets 
                    SET grid_hash = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (grid_hash, ds_id))
                
                # Mark analyses as potentially invalid
                conn.execute("""
                    UPDATE sessions 
                    SET grid_hash = NULL
                    WHERE dataset_id = ? AND grid_hash != ?
                """, (ds_id, grid_hash))

                # -- NEW: Mark batch items as pending when their grid changes --
                conn.execute("""
                    UPDATE batch_items 
                    SET status = 'pending'
                    WHERE dataset_id = ? AND status = 'complete'
                """, (ds_id,))
    
    def _persist(self, ds: Dataset):
        """Persist dataset to disk."""
        import pyarrow as pa
        import pyarrow.parquet as pq
        
        ddir = self.root / 'datasets' / ds.id
        ddir.mkdir(parents=True, exist_ok=True)
        
        # Write parquet
        table = pa.Table.from_pandas(ds.df, preserve_index=False)
        pq.write_table(table, ddir / 'data.parquet')
        
        # Write metadata
        meta = {
            "id": ds.id,
            "headers": ds.headers,
            "label_col": ds.label_col,
            "grid_hash": ds.grid_hash,
            "source_filename": ds.source_filename,
            "version": getattr(ds, 'version', 1) 
        }
        (ddir / 'meta.json').write_text(json.dumps(meta), encoding='utf-8')
    
    def _append_patch_log(self, ds: Dataset, rid, col, value):
        """Append patch to log file for audit trail."""
        ddir = self.root / 'datasets' / ds.id
        with open(ddir / 'patches.jsonl', 'a', encoding='utf-8') as f:
            f.write(json.dumps({
                "rid": rid,
                "col": col,
                "value": value,
                "hash": ds.grid_hash,
                "timestamp": pd.Timestamp.now().isoformat()
            }) + "\n")
    
    # ============= Cleanup =============
    
    def cleanup_old_datasets(self, days: int = 30):
        """Remove datasets not referenced by any session."""
        if not self.db:
            return
        
        with self.db.get_connection() as conn:
            # Find orphaned datasets
            orphaned = conn.execute("""
                SELECT d.id 
                FROM datasets d
                LEFT JOIN sessions s ON d.id = s.dataset_id
                LEFT JOIN batch_items bi ON d.id = bi.dataset_id
                WHERE s.id IS NULL AND bi.id IS NULL
                AND d.created_at < datetime('now', ? || ' days')
            """, (-days,)).fetchall()
            
            for row in orphaned:
                ds_id = row['id']
                # Remove from disk
                ddir = self.root / 'datasets' / ds_id
                if ddir.exists():
                    import shutil
                    shutil.rmtree(ddir)
                
                # Remove from cache
                self.cache.pop(ds_id, None)
                
                # Remove from database
                conn.execute("DELETE FROM datasets WHERE id = ?", (ds_id,))

    def compress_dataset(self, ds_id: str) -> Tuple[str, str]:
        """
        Compress an existing dataset's grid and update it.
        Returns (new_grid_hash, pipe_type)
        """
        from app.services.grid_compression import compress_csv_grid
        
        # Get current dataset
        ds = self.get(ds_id)
        
        # Compress the grid
        compressed_df, pipe_type = compress_csv_grid(ds.df)
        
        # ✅ CRITICAL: Reset column names to match expected format
        # First column should be the label column name, rest should be numeric strings
        new_columns = [ds.label_col] + [str(i) for i in range(1, len(compressed_df.columns))]
        compressed_df.columns = new_columns
        
        for c in compressed_df.columns[1:]:  # Skip label column
            try:
                compressed_df[c] = pd.to_numeric(compressed_df[c], errors='coerce')
            except Exception as e:
                print(f"Warning: Could not convert column '{c}' to numeric after compression: {e}")
                compressed_df[c] = np.nan
                
        # Update dataset with compressed data
        ds.df = compressed_df
        
        # Recalculate hash
        ds.grid_hash = self._compute_hash_from_df(compressed_df)
        
        # ✅ Update headers to match new column structure
        ds.headers = new_columns
        ds.data_headers = new_columns[1:]  # All columns except first (label)
        
        # Update rid_to_df_idx to match new row count
        ds.rid_to_df_idx = {str(i): int(i) for i in range(len(compressed_df))}
        
        # Update database
        if self.db:
            self._update_grid_hash_in_db(ds_id, ds.grid_hash)
            
            # Update row/col counts and headers
            with self.db.get_connection() as conn:
                conn.execute("""
                    UPDATE datasets 
                    SET row_count = ?, col_count = ?, 
                        headers = ?, 
                        row_labels = ?,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (
                    len(ds.df), 
                    len(ds.df.columns), 
                    json.dumps(ds.headers),
                    json.dumps(ds.df.iloc[:, 0].tolist()),
                    ds_id
                ))
        
        # Persist changes
        self._persist(ds)
        
        print(f"Compressed dataset {ds_id} ({pipe_type})")
        
        return ds.grid_hash, pipe_type
















