# app/services/fatigue/histogram_storage.py
"""Managed storage for histogram data snapshots."""

import logging
import os
import shutil
from pathlib import Path
import sys
from typing import Optional, Dict, Any
import json
import numpy as np
from engine.fatigue.types import FatigueHistogram, Zone

logger = logging.getLogger(__name__)


class HistogramStorage:
    """
    Manages histogram data snapshots for fatigue sessions.
    
    Structure:
        data/fatigue/sessions/{session_id}/
            histogram.npz       - Compressed histogram arrays
            histogram_meta.json - Metadata (source path, depth, zones, etc.)
    """
    
    def __init__(self, base_path: Optional[Path] = None):
        """
        Initialize histogram storage.
        
        Args:
            base_path: Base directory for storage. Defaults to 'data/fatigue/sessions'
        """
        if base_path is None:
            # Default to data/fatigue/sessions relative to project root
            if getattr(sys, 'frozen', False):
                base_path = Path(os.environ.get('LOCALAPPDATA', '')) / 'Tower' / 'fatigue' / 'sessions'
            else:
                base_path = Path('data/fatigue/sessions')
        
        self.base_path = Path(base_path)
        self._ensure_base_exists()
    
    def _ensure_base_exists(self):
        """Ensure base directory exists."""
        self.base_path.mkdir(parents=True, exist_ok=True)
    
    def _session_dir(self, session_id: str) -> Path:
        """Get directory for a session."""
        return self.base_path / session_id
    
    def _histogram_path(self, session_id: str) -> Path:
        """Get path to histogram data file."""
        return self._session_dir(session_id) / 'histogram.npz'
    
    def _meta_path(self, session_id: str) -> Path:
        """Get path to metadata file."""
        return self._session_dir(session_id) / 'histogram_meta.json'
    
    # =======================================================================
    # PUBLIC API
    # =======================================================================
    
    def has_snapshot(self, session_id: str) -> bool:
        """Check if session has a histogram snapshot."""
        return self._histogram_path(session_id).exists()
    
    def snapshot_histogram(
        self,
        session_id: str,
        histogram_data: Dict[str, Any],
        source_path: str,
        water_depth_ft: float,
        zones: Optional[list] = None
    ) -> str:
        """
        Save histogram data snapshot for a session.
        
        Args:
            session_id: Session ID
            histogram_data: Dict with 'stress_ranges' and 'cycles' arrays (per zone or combined)
            source_path: Original source path (for reference)
            water_depth_ft: Water depth used
            zones: List of zones included
            
        Returns:
            Relative path to snapshot
        """
        session_dir = self._session_dir(session_id)
        session_dir.mkdir(parents=True, exist_ok=True)
        
        histogram_path = self._histogram_path(session_id)
        meta_path = self._meta_path(session_id)
        
        # Prepare arrays for saving
        arrays_to_save = {}
        
        if 'stress_ranges' in histogram_data:
            # Single combined histogram
            sr = histogram_data['stress_ranges']
            cy = histogram_data['cycles']
            arrays_to_save['stress_ranges'] = np.asarray(sr)
            arrays_to_save['cycles'] = np.asarray(cy)
        
        if 'zones' in histogram_data:
            # Per-zone histograms
            for zone_name, zone_data in histogram_data['zones'].items():
                arrays_to_save[f'stress_ranges_{zone_name}'] = np.asarray(zone_data['stress_ranges'])
                arrays_to_save[f'cycles_{zone_name}'] = np.asarray(zone_data['cycles'])
        
        # Save compressed numpy arrays
        np.savez_compressed(histogram_path, **arrays_to_save)
        logger.info(f"Saved histogram snapshot: {histogram_path}")
        
        # Save metadata
        meta = {
            'source_path': str(source_path),
            'water_depth_ft': water_depth_ft,
            'zones': zones or [],
            'total_bins': len(arrays_to_save.get('stress_ranges', [])),
            'snapshot_version': 1,
        }
        
        # Add statistics
        if 'cycles' in arrays_to_save:
            meta['total_cycles'] = float(np.sum(arrays_to_save['cycles']))
        
        with open(meta_path, 'w') as f:
            json.dump(meta, f, indent=2)
        
        # Return relative path for DB storage
        return f"sessions/{session_id}/histogram.npz"
    
    def snapshot_from_loaded_histogram(
        self,
        session_id: str,
        histogram,  # FatigueHistogram object
        source_path: str,
        water_depth_ft: float,
        zone: Zone,
    ) -> str:
        """
        Save snapshot from a loaded FatigueHistogram object.

        Args:
            session_id: Session ID
            histogram: Loaded FatigueHistogram object
            source_path: Original source path
            water_depth_ft: Water depth used
            zone: Fatigue zone the histogram was loaded for
            
        Returns:
            Relative path to snapshot
        """
        session_dir = self._session_dir(session_id)
        session_dir.mkdir(parents=True, exist_ok=True)
        
        histogram_path = self._histogram_path(session_id)
        meta_path = self._meta_path(session_id)
        
        # Extract arrays from histogram object
        arrays_to_save = {
            'stress_ranges': np.asarray(histogram.stress_ranges_mpa),
            'cycles': np.asarray(histogram.cycle_counts),
        }
        
        # Save compressed
        np.savez_compressed(histogram_path, **arrays_to_save)
        logger.info(f"Saved histogram snapshot: {histogram_path}")
        
        # Save metadata
        meta = {
            'source_path': str(source_path),
            'water_depth_ft': water_depth_ft,
            'zone': zone.name,
            'total_bins': len(histogram.stress_ranges_mpa),
            'total_cycles': float(np.sum(histogram.cycle_counts)),
            'snapshot_version': 2,
        }
        
        with open(meta_path, 'w') as f:
            json.dump(meta, f, indent=2)
        
        return f"sessions/{session_id}/histogram.npz"
    
    def load_histogram(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Load histogram snapshot for a session.
        
        Args:
            session_id: Session ID
            
        Returns:
            Dict with histogram data, or None if not found
        """
        histogram_path = self._histogram_path(session_id)
        meta_path = self._meta_path(session_id)
        
        if not histogram_path.exists():
            logger.warning(f"No histogram snapshot for session {session_id}")
            return None
        
        try:
            # Load arrays
            with np.load(histogram_path) as data:
                result = {
                    'stress_ranges': data['stress_ranges'],
                    'cycles': data['cycles'],
                }
                
                # Check for per-zone data
                zones = {}
                for key in data.files:
                    if key.startswith('stress_ranges_') and key != 'stress_ranges':
                        zone_name = key.replace('stress_ranges_', '')
                        zones[zone_name] = {
                            'stress_ranges': data[f'stress_ranges_{zone_name}'],
                            'cycles': data[f'cycles_{zone_name}'],
                        }
                
                if zones:
                    result['zones'] = zones
            
            # Load metadata if available
            if meta_path.exists():
                with open(meta_path, 'r') as f:
                    result['meta'] = json.load(f)
            
            logger.debug(f"Loaded histogram snapshot for session {session_id}")
            return result
            
        except Exception as e:
            logger.error(f"Failed to load histogram snapshot: {e}")
            return None
    
    def load_matching(
        self,
        session_id: str,
        source_path: Optional[str],
        water_depth_ft: float,
        zone: Zone,
    ) -> Optional[FatigueHistogram]:
        """
        The session's snapshot, if it was taken from this source, depth and zone.

        Returns None when there is no snapshot or it was taken for something
        else (e.g. the zone changed afterwards). Snapshots from before the zone
        was recorded never match, so they are re-taken from their source.
        """
        data = self.load_histogram(session_id)
        if data is None:
            return None
        meta = data.get('meta', {})
        if (not source_path
                or meta.get('zone') != zone.name
                or Path(meta.get('source_path', '')) != Path(source_path)
                or int(meta.get('water_depth_ft') or 0) != int(water_depth_ft)):
            return None
        return FatigueHistogram(
            stress_ranges_mpa=data['stress_ranges'],
            cycle_counts=data['cycles'],
            water_depth_ft=meta['water_depth_ft'],
            zone=zone,
        )

    def get_metadata(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get metadata for a session's histogram snapshot."""
        meta_path = self._meta_path(session_id)
        
        if not meta_path.exists():
            return None
        
        try:
            with open(meta_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load histogram metadata: {e}")
            return None
    
    def delete_session_data(self, session_id: str):
        """
        Delete all data for a session.
        
        Args:
            session_id: Session ID
        """
        session_dir = self._session_dir(session_id)
        
        if session_dir.exists():
            shutil.rmtree(session_dir)
            logger.info(f"Deleted session data: {session_dir}")
    
    def get_snapshot_info(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Get info about a session's histogram snapshot.
        
        Returns:
            Dict with path, size, metadata, or None if not found
        """
        histogram_path = self._histogram_path(session_id)
        
        if not histogram_path.exists():
            return None
        
        info = {
            'path': str(histogram_path),
            'size_bytes': histogram_path.stat().st_size,
            'exists': True,
        }
        
        meta = self.get_metadata(session_id)
        if meta:
            info['metadata'] = meta
        
        return info
