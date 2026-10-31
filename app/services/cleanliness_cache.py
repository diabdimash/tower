# app/services/cleanliness_cache.py
"""
Cleanliness calculation cache for batch processing.

Caches CleanlinessStats per dataset to avoid redundant calculations.
Each dataset has exactly ONE cache entry that gets updated when parameters change.

Cache invalidation is automatic:
- grid_hash changes (after compression) -> recalculate
- nominal_mm changes (preset edit) -> recalculate  
- min_real_mm changes (preset edit) -> recalculate

Usage:
    cache = CleanlinessCache(datasets)
    stats = cache.get_stats(dataset_id, preset)  # Returns cached or calculates
    cache.invalidate(dataset_id)  # On item delete
"""

from dataclasses import dataclass, field
from typing import Dict, Optional, Any, TYPE_CHECKING
import time

from engine.corrosion.cleanliness import calculate_cleanliness, CleanlinessStats

if TYPE_CHECKING:
    from app.services.dataset_store import DatasetStore


@dataclass
class CacheEntry:
    """Single cache entry for a dataset."""
    grid_hash: str
    nominal_mm: Optional[float]
    min_real_mm: Optional[float]
    stats: CleanlinessStats
    calculated_at: float = field(default_factory=time.time)


class CleanlinessCache:
    """
    In-memory cache for cleanliness calculations.
    
    Structure:
        _cache[dataset_id] = CacheEntry
    
    One entry per dataset. Entry is updated (not duplicated) when params change.
    """
    
    def __init__(self, datasets: 'DatasetStore'):
        self.datasets = datasets
        self._cache: Dict[str, CacheEntry] = {}
        self._hit_count = 0
        self._miss_count = 0
    
    def get_stats(
        self, 
        dataset_id: str, 
        preset: Dict[str, Any],
        force_recalc: bool = False
    ) -> Optional[CleanlinessStats]:
        """
        Get cleanliness stats, using cache if valid.
        
        Args:
            dataset_id: Dataset identifier
            preset: Preset dict containing nominal_wall_in and minimum_real_value_mm
            force_recalc: If True, bypass cache and recalculate
            
        Returns:
            CleanlinessStats or None if calculation fails
        """
        # Extract parameters from preset
        nominal_in = preset.get('nominal_wall_in')
        nominal_mm = nominal_in * 25.4 if nominal_in else None
        min_real_mm = preset.get('minimum_real_value_mm')
        
        # Get current grid hash
        try:
            dataset = self.datasets.get(dataset_id)
            if dataset is None:
                return None
            current_hash = dataset.grid_hash
        except Exception:
            return None
        
        # Check cache validity
        if not force_recalc and dataset_id in self._cache:
            entry = self._cache[dataset_id]
            if self._is_valid(entry, current_hash, nominal_mm, min_real_mm):
                self._hit_count += 1
                return entry.stats
        
        # Cache miss - calculate
        self._miss_count += 1
        stats = self._calculate(dataset, nominal_mm, min_real_mm)
        
        if stats:
            # Update or create entry (single entry per dataset)
            self._cache[dataset_id] = CacheEntry(
                grid_hash=current_hash,
                nominal_mm=nominal_mm,
                min_real_mm=min_real_mm,
                stats=stats
            )
        
        return stats
    
    def _is_valid(
        self, 
        entry: CacheEntry, 
        current_hash: str,
        nominal_mm: Optional[float],
        min_real_mm: Optional[float]
    ) -> bool:
        """Check if cache entry is still valid."""
        return (
            entry.grid_hash == current_hash and
            entry.nominal_mm == nominal_mm and
            entry.min_real_mm == min_real_mm
        )
    
    def _calculate(
        self, 
        dataset: Any, 
        nominal_mm: Optional[float],
        min_real_mm: Optional[float]
    ) -> Optional[CleanlinessStats]:
        """Calculate cleanliness for a dataset."""
        try:
            grid = dataset.df.iloc[:, 1:].values.tolist()
            return calculate_cleanliness(grid, nominal_mm=nominal_mm, min_real_mm=min_real_mm)
        except Exception as e:
            print(f"Error calculating cleanliness: {e}")
            return None
    
    def invalidate(self, dataset_id: str) -> bool:
        """
        Remove entry from cache (e.g., when item is deleted).
        
        Returns:
            True if entry was removed, False if not found
        """
        if dataset_id in self._cache:
            del self._cache[dataset_id]
            return True
        return False
    
    def invalidate_batch(self, dataset_ids: list) -> int:
        """Remove multiple entries. Returns count removed."""
        count = 0
        for ds_id in dataset_ids:
            if self.invalidate(ds_id):
                count += 1
        return count
    
    def clear(self):
        """Clear entire cache."""
        self._cache.clear()
        self._hit_count = 0
        self._miss_count = 0
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache performance statistics."""
        total = self._hit_count + self._miss_count
        hit_rate = (self._hit_count / total * 100) if total > 0 else 0
        
        return {
            'entries': len(self._cache),
            'hits': self._hit_count,
            'misses': self._miss_count,
            'hit_rate_pct': round(hit_rate, 1)
        }
    
    def prefetch_batch(
        self, 
        items: list, 
        get_preset_fn,
        progress_callback=None
    ) -> Dict[str, CleanlinessStats]:
        """
        Pre-calculate cleanliness for multiple items.
        
        Args:
            items: List of batch items with 'dataset_id' and 'preset_name'
            get_preset_fn: Function(preset_name) -> preset dict
            progress_callback: Optional function(current, total) for progress updates
            
        Returns:
            Dict mapping dataset_id to CleanlinessStats
        """
        results = {}
        total = len(items)
        
        for idx, item in enumerate(items):
            dataset_id = item.get('dataset_id')
            preset_name = item.get('preset_name', 'default')
            preset = get_preset_fn(preset_name) or {}
            
            stats = self.get_stats(dataset_id, preset)
            if stats:
                results[dataset_id] = stats
            
            if progress_callback:
                progress_callback(idx + 1, total)
        
        return results
    
    def is_cached(self, dataset_id: str, preset: Dict[str, Any] = None) -> bool:
        """
        Check if dataset has a valid cache entry.
        If preset provided, also validates parameters match.
        """
        if dataset_id not in self._cache:
            return False
        
        if preset is None:
            return True
        
        # Validate parameters match
        entry = self._cache[dataset_id]
        nominal_in = preset.get('nominal_wall_in')
        nominal_mm = nominal_in * 25.4 if nominal_in else None
        min_real_mm = preset.get('minimum_real_value_mm')
        
        try:
            dataset = self.datasets.get(dataset_id)
            if dataset is None:
                return False
            current_hash = dataset.grid_hash
            return self._is_valid(entry, current_hash, nominal_mm, min_real_mm)
        except:
            return False

    def get_cached(self, dataset_id: str) -> Optional[CleanlinessStats]:
        """
        Get from cache only, without calculating.
        Returns None if not cached.
        """
        entry = self._cache.get(dataset_id)
        return entry.stats if entry else None