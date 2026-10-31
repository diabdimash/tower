# app/services/window_storage.py
import pandas as pd
import json
from pathlib import Path
from typing import Dict, Optional
import numpy as np

class WindowStorage:
    """Handles efficient storage and retrieval of window data."""
    
    def __init__(self, data_root: Path):
        self.storage_dir = data_root / "analysis_windows"
        self.storage_dir.mkdir(exist_ok=True)
        self._cache = {}  # Memory cache for current session
        self._max_cached_analyses = 3

    def save_windows(self, analysis_id: str, windows_data: dict) -> dict:
        """
        Save windows to Parquet files, return metadata for DB storage.
        """
        analysis_dir = self.storage_dir / analysis_id
        analysis_dir.mkdir(exist_ok=True)
        
        metadata = {
            'storage_type': 'parquet',
            'analysis_id': analysis_id,
            'files': {}
        }
        
        # Save each window type as separate Parquet
        for window_type in ['collapse', 'burst', 'cf_bottom', 'cf_top']:
            if window_type in windows_data:
                data = windows_data[window_type]
                if data:
                    # Convert to DataFrame
                    df = pd.DataFrame(data)
                    
                    # Save to Parquet
                    file_path = analysis_dir / f"{window_type}.parquet"
                    df.to_parquet(file_path, compression='snappy', index=False)
                    
                    metadata['files'][window_type] = {
                        'path': str(file_path.relative_to(self.storage_dir)),
                        'rows': len(df),
                        'size_bytes': file_path.stat().st_size
                    }
        
        return metadata
    
    # def load_windows(self, analysis_id: str, window_type: Optional[str] = None) -> dict:
    def load_windows(self, analysis_id: str, window_type: Optional[str] = None):
        """
        Load windows from Parquet. Uses cache for repeated access.
        """
        cache_key = f"{analysis_id}_{window_type or 'all'}"
        
        # Check cache first
        if cache_key in self._cache:
            return self._cache[cache_key]
        

        # Evict oldest analysis if over limit
        cached_analyses = {k.split('_')[0] for k in self._cache}
        if analysis_id not in cached_analyses and len(cached_analyses) >= self._max_cached_analyses:
            oldest_id = next(iter(self._cache)).split('_')[0]
            evict_keys = [k for k in self._cache if k.startswith(oldest_id)]
            for k in evict_keys:
                del self._cache[k]

        analysis_dir = self.storage_dir / analysis_id
        result = {}
        
        if window_type:
            # Load specific type
            file_path = analysis_dir / f"{window_type}.parquet"
            if file_path.exists():
                df = pd.read_parquet(file_path)
                # Convert to dict and ensure no numpy arrays
                result = df.to_dict('records')
                result = self._convert_numpy_to_python(result)
        else:
            # Load all types
            for wtype in ['collapse', 'burst', 'cf_bottom', 'cf_top']:
                file_path = analysis_dir / f"{wtype}.parquet"
                if file_path.exists():
                    df = pd.read_parquet(file_path)
                    windows = df.to_dict('records')
                    result[wtype] = self._convert_numpy_to_python(windows)
        
        # Cache for this session
        self._cache[cache_key] = result
        # import sys
        # size_mb = sys.getsizeof(str(self._cache)) / 1024 / 1024
        # print(f"WindowStorage cache: {len(self._cache)} keys, ~{size_mb:.1f}MB")
        return result
    
    def _convert_numpy_to_python(self, obj):
        """Recursively convert numpy arrays to Python lists."""
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        elif isinstance(obj, np.generic):
            return obj.item()
        elif isinstance(obj, dict):
            return {key: self._convert_numpy_to_python(value) for key, value in obj.items()}
        elif isinstance(obj, list):
            return [self._convert_numpy_to_python(item) for item in obj]
        else:
            return obj
    
    def clear_cache(self):
        """Clear memory cache (call when switching analyses)."""
        # print("Clearing window storage cache!!!!!!!!!!!!")
        self._cache.clear()