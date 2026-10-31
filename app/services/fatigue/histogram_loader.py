# # app/services/fatigue/histogram_loader.py
# """
# Fatigue histogram loading service.

# Loads and combines VIV (Vortex-Induced Vibration) and 
# Wave Motion histogram data from CSV files.

# Based on MATLAB loadHistograms.m function.
# """

# import numpy as np
# import pandas as pd
# from pathlib import Path
# from typing import Optional, Dict, List, Tuple
# from dataclasses import dataclass
# import logging

# from app.services.fatigue.types import FatigueHistogram, Zone
# from app.services.fatigue.constants import DEPTH_DIRECTORY_MAP, ZONE_INDEX_MAP

# logger = logging.getLogger(__name__)


# @dataclass
# class HistogramDataset:
#     """Collection of histograms for all depths and zones."""
#     name: str
#     base_path: Path
#     available_depths: List[int]
#     available_zones: List[str]
    
#     # Cached data: {(depth, zone): FatigueHistogram}
#     _cache: Dict[Tuple[int, str], FatigueHistogram] = None
    
#     def __post_init__(self):
#         self._cache = {}


# class HistogramLoader:
#     """
#     Service for loading fatigue histogram data.
    
#     Histogram structure (from MATLAB):
#     - VIV histograms: stress amplitudes from vortex-induced vibration
#     - WM histograms: stress amplitudes from wave motion
#     - Combined: sum of cycles at each stress level
    
#     Directory structure expected:
#     base_path/
#     +-- D1/          (1000 ft)
#     |   +-- VIV/
#     |   |   +-- histogram.csv
#     |   +-- WM/
#     |       +-- histogram.csv
#     +-- D3/          (3000 ft)
#     +-- D5/          (5000 ft)
#     +-- D7/          (7000 ft)
    
#     CSV format:
#     - Column 1: Stress amplitude (half-range) in appropriate units
#     - Columns 2-6: Cycle counts for zones A-E
#     """
    
#     def __init__(self, base_path: Optional[Path] = None):
#         """
#         Initialize histogram loader.
        
#         Args:
#             base_path: Base directory containing histogram data
#         """
#         self.base_path = Path(base_path) if base_path else None
#         self._datasets: Dict[str, HistogramDataset] = {}
    
#     def load_histogram(
#         self,
#         depth_ft: int,
#         zone: Zone,
#         dataset_path: Optional[Path] = None
#     ) -> FatigueHistogram:
#         """
#         Load combined VIV + WM histogram for given depth and zone.
        
#         Args:
#             depth_ft: Water depth in feet (1000, 3000, 5000, 7000)
#             zone: Fatigue zone (A-E)
#             dataset_path: Optional path to dataset (overrides base_path)
            
#         Returns:
#             FatigueHistogram with combined stress ranges and cycles
#         """
#         base = Path(dataset_path) if dataset_path else self.base_path
#         if base is None:
#             raise ValueError("No histogram path specified")
        
#         # Get directory for this depth
#         depth_dir = self._get_depth_directory(depth_ft)
#         zone_idx = zone.index  # 0-based index
        
#         # Load VIV histogram
#         viv_path = base / depth_dir / 'VIV' / 'histogram.csv'
#         viv_stress, viv_cycles = self._load_csv_histogram(viv_path, zone_idx)
        
#         # Load Wave Motion histogram
#         wm_path = base / depth_dir / 'WM' / 'histogram.csv'
#         wm_stress, wm_cycles = self._load_csv_histogram(wm_path, zone_idx)
        
#         # Combine histograms
#         stress_ranges, cycle_counts = self._combine_histograms(
#             viv_stress, viv_cycles,
#             wm_stress, wm_cycles
#         )
        
#         return FatigueHistogram(
#             stress_ranges_mpa=stress_ranges,
#             cycle_counts=cycle_counts,
#             water_depth_ft=float(depth_ft),
#             zone=zone
#         )
    
#     def _get_depth_directory(self, depth_ft: int) -> str:
#         """Map depth to directory name."""
#         # Find closest available depth
#         available = sorted(DEPTH_DIRECTORY_MAP.keys())
        
#         if depth_ft in DEPTH_DIRECTORY_MAP:
#             return DEPTH_DIRECTORY_MAP[depth_ft]
        
#         # Find closest
#         closest = min(available, key=lambda x: abs(x - depth_ft))
#         logger.warning(f"Depth {depth_ft} ft not available, using {closest} ft")
#         return DEPTH_DIRECTORY_MAP[closest]
    
#     def _load_csv_histogram(
#         self,
#         filepath: Path,
#         zone_index: int
#     ) -> Tuple[np.ndarray, np.ndarray]:
#         """
#         Load histogram from CSV file.
        
#         Args:
#             filepath: Path to CSV file
#             zone_index: 0-based column index for zone (0=A, 1=B, etc.)
            
#         Returns:
#             (stress_amplitudes, cycle_counts) arrays
#         """
#         if not filepath.exists():
#             logger.warning(f"Histogram file not found: {filepath}")
#             return np.array([]), np.array([])
        
#         try:
#             # Read CSV - assume no header, comma-separated
#             df = pd.read_csv(filepath, header=None)
            
#             # Column 0: stress amplitude
#             # Columns 1-5: zones A-E
#             stress = df.iloc[:, 0].values
            
#             # Zone column is index + 1 (since col 0 is stress)
#             cycle_col = zone_index + 1
#             if cycle_col >= len(df.columns):
#                 logger.warning(f"Zone column {cycle_col} not found in {filepath}")
#                 return stress, np.zeros_like(stress)
            
#             cycles = df.iloc[:, cycle_col].values
            
#             # Filter out zero/negative values
#             mask = (stress > 0) & (cycles > 0)
            
#             return stress[mask], cycles[mask]
        
#         except Exception as e:
#             logger.error(f"Error loading histogram {filepath}: {e}")
#             return np.array([]), np.array([])
    
#     def _combine_histograms(
#         self,
#         viv_stress: np.ndarray,
#         viv_cycles: np.ndarray,
#         wm_stress: np.ndarray,
#         wm_cycles: np.ndarray
#     ) -> Tuple[np.ndarray, np.ndarray]:
#         """
#         Combine VIV and Wave Motion histograms.
        
#         From MATLAB loadHistograms:
#         - Create unified stress bins
#         - Sum cycles at each stress level
        
#         Returns:
#             (combined_stress, combined_cycles) arrays
#         """
#         if len(viv_stress) == 0 and len(wm_stress) == 0:
#             # Return default minimal histogram
#             return np.array([1.0]), np.array([0.0])
        
#         if len(viv_stress) == 0:
#             return wm_stress, wm_cycles
        
#         if len(wm_stress) == 0:
#             return viv_stress, viv_cycles
        
#         # Create unified bins
#         all_stress = np.concatenate([viv_stress, wm_stress])
#         min_stress = all_stress.min()
#         max_stress = all_stress.max()
        
#         # Use finer of the two bin spacings
#         n_bins = max(len(viv_stress), len(wm_stress))
#         bin_edges = np.linspace(min_stress, max_stress, n_bins + 1)
#         bin_centers = (bin_edges[:-1] + bin_edges[1:]) / 2
        
#         # Accumulate cycles into bins
#         combined_cycles = np.zeros(n_bins)
        
#         # Add VIV cycles
#         for s, n in zip(viv_stress, viv_cycles):
#             idx = np.searchsorted(bin_edges[1:], s)
#             idx = min(idx, n_bins - 1)
#             combined_cycles[idx] += n
        
#         # Add WM cycles
#         for s, n in zip(wm_stress, wm_cycles):
#             idx = np.searchsorted(bin_edges[1:], s)
#             idx = min(idx, n_bins - 1)
#             combined_cycles[idx] += n
        
#         # Filter out empty bins
#         mask = combined_cycles > 0
        
#         return bin_centers[mask], combined_cycles[mask]
    
#     def load_all_for_depth(
#         self,
#         depth_ft: int,
#         dataset_path: Optional[Path] = None
#     ) -> Dict[Zone, FatigueHistogram]:
#         """
#         Load histograms for all zones at a given depth.
        
#         Returns:
#             Dictionary mapping Zone to FatigueHistogram
#         """
#         result = {}
#         for zone in Zone:
#             try:
#                 result[zone] = self.load_histogram(depth_ft, zone, dataset_path)
#             except Exception as e:
#                 logger.error(f"Failed to load histogram for zone {zone}: {e}")
#         return result
    
#     def get_available_depths(self, dataset_path: Optional[Path] = None) -> List[int]:
#         """Get list of available water depths in dataset."""
#         base = Path(dataset_path) if dataset_path else self.base_path
#         if base is None or not base.exists():
#             return []
        
#         available = []
#         for depth, dirname in DEPTH_DIRECTORY_MAP.items():
#             if (base / dirname).exists():
#                 available.append(depth)
        
#         return sorted(available)
    
#     def validate_dataset(self, dataset_path: Path) -> Tuple[bool, List[str]]:
#         """
#         Validate histogram dataset structure.
        
#         Returns:
#             (is_valid, list_of_issues)
#         """
#         issues = []
        
#         if not dataset_path.exists():
#             return False, [f"Path does not exist: {dataset_path}"]
        
#         # Check for depth directories
#         found_depths = []
#         for depth, dirname in DEPTH_DIRECTORY_MAP.items():
#             depth_dir = dataset_path / dirname
#             if depth_dir.exists():
#                 found_depths.append(depth)
                
#                 # Check for VIV and WM subdirectories
#                 viv_dir = depth_dir / 'VIV'
#                 wm_dir = depth_dir / 'WM'
                
#                 if not viv_dir.exists():
#                     issues.append(f"Missing VIV directory: {viv_dir}")
#                 elif not (viv_dir / 'histogram.csv').exists():
#                     issues.append(f"Missing VIV histogram: {viv_dir / 'histogram.csv'}")
                
#                 if not wm_dir.exists():
#                     issues.append(f"Missing WM directory: {wm_dir}")
#                 elif not (wm_dir / 'histogram.csv').exists():
#                     issues.append(f"Missing WM histogram: {wm_dir / 'histogram.csv'}")
        
#         if not found_depths:
#             issues.append("No valid depth directories found (expected D1, D3, D5, D7)")
        
#         is_valid = len(issues) == 0 or (len(found_depths) > 0 and 
#                                         len(issues) < len(found_depths) * 2)
        
#         return is_valid, issues
    
#     @staticmethod
#     def create_from_arrays(
#         stress_ranges: np.ndarray,
#         cycle_counts: np.ndarray,
#         depth_ft: float,
#         zone: Zone
#     ) -> FatigueHistogram:
#         """
#         Create histogram directly from arrays.
        
#         Useful for testing or custom histogram creation.
#         """
#         return FatigueHistogram(
#             stress_ranges_mpa=np.array(stress_ranges),
#             cycle_counts=np.array(cycle_counts),
#             water_depth_ft=depth_ft,
#             zone=zone
#         )
    
#     @staticmethod
#     def create_default_histogram(
#         depth_ft: float = 5000,
#         zone: Zone = Zone.A
#     ) -> FatigueHistogram:
#         """
#         Create a default/placeholder histogram for testing.
        
#         Based on typical fatigue loading spectrum.
#         """
#         # Typical stress ranges (MPa) - representative values
#         stress_ranges = np.array([
#             5, 10, 15, 20, 25, 30, 35, 40, 45, 50,
#             55, 60, 65, 70, 75, 80, 85, 90, 95, 100
#         ])
        
#         # Cycles decrease with increasing stress (typical spectrum)
#         # Total ~1e8 cycles/year
#         base_cycles = 1e8
#         cycle_counts = np.array([
#             base_cycles * 0.3,
#             base_cycles * 0.25,
#             base_cycles * 0.15,
#             base_cycles * 0.10,
#             base_cycles * 0.07,
#             base_cycles * 0.05,
#             base_cycles * 0.03,
#             base_cycles * 0.02,
#             base_cycles * 0.015,
#             base_cycles * 0.01,
#             base_cycles * 0.005,
#             base_cycles * 0.003,
#             base_cycles * 0.002,
#             base_cycles * 0.001,
#             base_cycles * 0.0005,
#             base_cycles * 0.0003,
#             base_cycles * 0.0002,
#             base_cycles * 0.0001,
#             base_cycles * 0.00005,
#             base_cycles * 0.00001,
#         ])
        
#         return FatigueHistogram(
#             stress_ranges_mpa=stress_ranges,
#             cycle_counts=cycle_counts,
#             water_depth_ft=depth_ft,
#             zone=zone
#         )




# app/services/fatigue/histogram_loader.py
"""
Histogram data loader for fatigue analysis.

Loads VIV and Wave Motion histogram data from CSV files
matching MATLAB's loadHistograms.m structure.

Expected folder structure:
    base_path/
    +-- D1/                              # 1000ft depth
    |   +-- Zone-1/
    |   |   +-- VIV/
    |   |   |   +-- VIV-Zone-1-Hist-1000ft.csv
    |   |   +-- WM/
    |   |       +-- Zone1-Hist-1000ft.csv
    |   +-- Zone-2/
    |   +-- ...
    +-- D3/                              # 3000ft depth
    +-- D5/                              # 5000ft depth
    +-- D7/                              # 7000ft depth
"""

import logging
from pathlib import Path
from typing import Optional, Dict, List, Tuple
from dataclasses import dataclass
import numpy as np

from .types import FatigueHistogram, Zone

logger = logging.getLogger(__name__)

# Unit conversion
KSI_TO_MPA = 6.89475908677537

# Zone mapping: Zone enum (A-E) to MATLAB zone number (1-5)
ZONE_TO_NUMBER = {
    Zone.A: 1,
    Zone.B: 2,
    Zone.C: 3,
    Zone.D: 4,
    Zone.E: 5,
}

NUMBER_TO_ZONE = {v: k for k, v in ZONE_TO_NUMBER.items()}


@dataclass
class HistogramDataset:
    """Metadata about a histogram dataset."""
    path: Path
    available_depths: List[int]  # [1000, 3000, 5000, 7000]
    available_zones: List[Zone]
    description: str = ""


class HistogramLoader:
    """
    Loads fatigue histograms from CSV files.
    
    Matches MATLAB's loadHistograms.m structure exactly:
    - Folder: base_path/D{n}/Zone-{zone}/VIV/ and /WM/
    - VIV file: VIV-Zone-{zone}-Hist-{depth}ft.csv  [stress, cycles]
    - WM file: Zone{zone}-Hist-{depth}ft.csv  [cycles, stress]
    - Units: KSI (converted to MPa)
    """
    
    def __init__(self, base_path: Optional[Path] = None):
        """
        Initialize histogram loader.
        
        Args:
            base_path: Base path to histogram data directory
        """
        self.base_path = Path(base_path) if base_path else None
        self._cache: Dict[Tuple[int, int], FatigueHistogram] = {}
    
    def load_histogram(
        self,
        zone: Zone,
        depth_ft: int,
        dataset_path: Optional[Path] = None,
    ) -> FatigueHistogram:
        """
        Load combined VIV + WM histogram for a zone and depth.
        
        Args:
            zone: Fatigue zone (A-E, mapped to 1-5)
            depth_ft: Water depth in feet (1000, 3000, 5000, 7000)
            dataset_path: Path to histogram dataset (overrides base_path)
            
        Returns:
            FatigueHistogram with combined VIV and WM cycles (in MPa)
        """
        base = Path(dataset_path) if dataset_path else self.base_path
        if base is None:
            raise ValueError("No histogram path provided")
        
        # Convert zone enum to number
        zone_num = ZONE_TO_NUMBER.get(zone)
        if zone_num is None:
            raise ValueError(f"Invalid zone: {zone}")
        
        # Check cache
        cache_key = (depth_ft, zone_num, str(base))
        if cache_key in self._cache:
            logger.debug(f"Cache hit for depth={depth_ft}, zone={zone_num}")
            return self._cache[cache_key]
        
        # Build paths matching MATLAB structure
        # Depth folder: D1 = 1000ft, D3 = 3000ft, etc.
        depth_folder = f"D{depth_ft // 1000}"
        zone_folder = f"Zone-{zone_num}"
        
        depth_path = base / depth_folder
        if not depth_path.exists():
            raise FileNotFoundError(f"Depth folder not found: {depth_path}")
        
        zone_path = depth_path / zone_folder
        if not zone_path.exists():
            raise FileNotFoundError(f"Zone folder not found: {zone_path}")
        
        # Load VIV histogram
        # Format: VIV-Zone-{zone}-Hist-{depth}ft.csv
        viv_filename = f"VIV-Zone-{zone_num}-Hist-{depth_ft}ft.csv"
        viv_path = zone_path / "VIV" / viv_filename
        viv_stress, viv_cycles = self._load_viv_csv(viv_path)
        
        # Load WM (Wave Motion) histogram
        # Format: Zone{zone}-Hist-{depth}ft.csv
        wm_filename = f"Zone{zone_num}-Hist-{depth_ft}ft.csv"
        wm_path = zone_path / "WM" / wm_filename
        wm_stress, wm_cycles = self._load_wm_csv(wm_path)
        
        viv_stress_mpa = viv_stress * KSI_TO_MPA if len(viv_stress) > 0 else np.array([])
        wm_stress_mpa = wm_stress * KSI_TO_MPA if len(wm_stress) > 0 else np.array([])

        # Combine histograms (MATLAB's reBinHist equivalent)
        combined_stress, combined_cycles = self._combine_histograms(
            viv_stress, viv_cycles,
            wm_stress, wm_cycles
        )
        
        if len(combined_stress) == 0:
            raise ValueError(f"No histogram data found for zone {zone_num}, depth {depth_ft}")
        
        # Convert from KSI to MPa
        combined_stress_mpa = combined_stress * KSI_TO_MPA
        
        histogram = FatigueHistogram(
            stress_ranges_mpa=combined_stress_mpa,
            cycle_counts=combined_cycles,
            water_depth_ft=float(depth_ft),
            zone=zone,
            viv_stress_mpa=viv_stress_mpa,
            viv_cycles=viv_cycles.copy() if len(viv_cycles) > 0 else np.array([]),
            wm_stress_mpa=wm_stress_mpa,
            wm_cycles=wm_cycles.copy() if len(wm_cycles) > 0 else np.array([]),
        )
        
        # Cache result
        self._cache[cache_key] = histogram
        
        logger.info(
            f"Loaded histogram for zone {zone_num}, depth {depth_ft}ft: "
            f"{len(combined_stress)} bins, {combined_cycles.sum():.2e} cycles/year"
        )
        
        logger.warning(f"RAW HISTOGRAM DEBUG:")
        logger.warning(f"  VIV: {len(viv_stress)} bins, stress range: {viv_stress.min():.6f} - {viv_stress.max():.6f} KSI")
        logger.warning(f"  WM: {len(wm_stress)} bins, stress range: {wm_stress.min():.6f} - {wm_stress.max():.6f} KSI")
        logger.warning(f"  Combined: {len(combined_stress)} bins")
        logger.warning(f"  Combined stress (KSI): {combined_stress.min():.6f} - {combined_stress.max():.6f}")
        logger.warning(f"  Combined stress (MPa): {combined_stress_mpa.min():.6f} - {combined_stress_mpa.max():.6f}")
        logger.warning(f"  First 3 combined (stress KSI, cycles): {list(zip(combined_stress[:3], combined_cycles[:3]))}")

        return histogram
    
    def _load_viv_csv(self, filepath: Path) -> Tuple[np.ndarray, np.ndarray]:
        """
        Load VIV histogram from CSV.
        
        MATLAB format: [stress, cycles] - columns 1, 2
        Has 1 header row.
        """
        if not filepath.exists():
            logger.warning(f"VIV file not found: {filepath}")
            return np.array([]), np.array([])
        
        try:
            # Skip 1 header row, columns: stress, cycles
            data = np.genfromtxt(
                filepath, 
                delimiter=',', 
                skip_header=1,
                usecols=(0, 1)
            )
            
            if data.ndim == 1:
                # Single row
                data = data.reshape(1, -1)
            
            if data.size == 0:
                return np.array([]), np.array([])
            
            stress = data[:, 0]  # Column 1: stress
            cycles = data[:, 1]  # Column 2: cycles
            
            # Filter valid values
            valid = ~np.isnan(stress) & ~np.isnan(cycles) & (stress > 0) & (cycles > 0)
            
            return stress[valid], cycles[valid]
            
        except Exception as e:
            logger.error(f"Error loading VIV CSV {filepath}: {e}")
            return np.array([]), np.array([])
    
    def _load_wm_csv(self, filepath: Path) -> Tuple[np.ndarray, np.ndarray]:
        """
        Load WM (Wave Motion) histogram from CSV.
        
        MATLAB format: [cycles, stress] - columns 1, 2 (swapped!)
        Has 1 header row.
        """
        if not filepath.exists():
            logger.warning(f"WM file not found: {filepath}")
            return np.array([]), np.array([])
        
        try:
            # Skip 1 header row, columns: cycles, stress (note swap)
            data = np.genfromtxt(
                filepath, 
                delimiter=',', 
                skip_header=1,
                usecols=(0, 1)
            )
            
            if data.ndim == 1:
                data = data.reshape(1, -1)
            
            if data.size == 0:
                return np.array([]), np.array([])
            
            cycles = data[:, 0]  # Column 1: cycles
            stress = data[:, 1]  # Column 2: stress
            
            # Filter valid values
            valid = ~np.isnan(stress) & ~np.isnan(cycles) & (stress > 0) & (cycles > 0)
            
            return stress[valid], cycles[valid]
            
        except Exception as e:
            logger.error(f"Error loading WM CSV {filepath}: {e}")
            return np.array([]), np.array([])
    
    # def _combine_histograms(
    #     self,
    #     viv_stress: np.ndarray, viv_cycles: np.ndarray,
    #     wm_stress: np.ndarray, wm_cycles: np.ndarray,
    #     n_bins: int = 100
    # ) -> Tuple[np.ndarray, np.ndarray]:
    #     """
    #     Combine VIV and WM histograms into unified bins.
        
    #     Replicates MATLAB's reBinHist function:
    #     1. Concatenate both datasets
    #     2. Create uniform bins from min to max stress
    #     3. Sum cycles in each bin
        
    #     Args:
    #         viv_stress, viv_cycles: VIV histogram data
    #         wm_stress, wm_cycles: WM histogram data  
    #         n_bins: Number of output bins (default 100, same as MATLAB)
            
    #     Returns:
    #         (stress_bins, cycle_counts) with zero bins removed
    #     """
    #     # Handle empty inputs
    #     if len(viv_stress) == 0 and len(wm_stress) == 0:
    #         return np.array([]), np.array([])
        
    #     if len(viv_stress) == 0:
    #         return wm_stress, wm_cycles
        
    #     if len(wm_stress) == 0:
    #         return viv_stress, viv_cycles
        
    #     # Combine data - MATLAB does: [wm.data; viv.data(:,[2 1])]
    #     # WM is [cycles, stress], VIV is [stress, cycles]
    #     # After swap, both are [cycles, stress] then combined
    #     # Result: temp = [[cycles1, stress1], [cycles2, stress2], ...]
    #     all_stress = np.concatenate([wm_stress, viv_stress])
    #     all_cycles = np.concatenate([wm_cycles, viv_cycles])
        
    #     # Create uniform bins (MATLAB: linspace(min, max, 100))
    #     min_stress = all_stress.min()
    #     max_stress = all_stress.max()
    #     bin_edges = np.linspace(min_stress, max_stress, n_bins + 1)
    #     bin_centers = (bin_edges[:-1] + bin_edges[1:]) / 2
        
    #     # Bin the data and sum cycles
    #     binned_cycles = np.zeros(n_bins)
    #     for s, c in zip(all_stress, all_cycles):
    #         # Find which bin this stress belongs to
    #         bin_idx = np.searchsorted(bin_edges[1:], s)
    #         if bin_idx >= n_bins:
    #             bin_idx = n_bins - 1
    #         binned_cycles[bin_idx] += c
        
    #     # Remove zero bins (MATLAB: id = find(data(:,2)==0); data(id,:)=[])
    #     non_zero = binned_cycles > 0
        
    #     return bin_centers[non_zero], binned_cycles[non_zero]
    def _combine_histograms(
        self,
        viv_stress: np.ndarray, viv_cycles: np.ndarray,
        wm_stress: np.ndarray, wm_cycles: np.ndarray,
        n_bins: int = 100
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Combine VIV and WM histograms into unified bins.
        
        Matches MATLAB's reBinHist exactly:
        - cBin = linspace(min, max, 100) as bin CENTERS
        - dn = mean bin width
        - Assign to bin if value is within center ± dn/2
        """
        # Handle empty inputs
        if len(viv_stress) == 0 and len(wm_stress) == 0:
            return np.array([]), np.array([])
        
        if len(viv_stress) == 0:
            return wm_stress, wm_cycles
        
        if len(wm_stress) == 0:
            return viv_stress, viv_cycles
        
        # Combine data - MATLAB: temp = [wm.data; viv.data(:,[2 1])]
        # WM is [cycles, stress], VIV is [stress, cycles]
        # Combined temp is [cycles, stress]
        all_stress = np.concatenate([wm_stress, viv_stress])
        all_cycles = np.concatenate([wm_cycles, viv_cycles])
        
        # MATLAB: cBin = linspace(min, max, 100) - these are BIN CENTERS
        min_stress = all_stress.min()
        max_stress = all_stress.max()
        bin_centers = np.linspace(min_stress, max_stress, n_bins)
        
        # MATLAB: dn = mean(diff(cBin))
        dn = np.mean(np.diff(bin_centers))
        
        # MATLAB reBinHist: assign cycles to bins based on center ± dn/2
        binned_cycles = np.zeros(n_bins)
        for ic in range(n_bins):
            # MATLAB: idf = find(histA(:,2) >= cBin(ic)-dn/2 & histA(:,2) <= cBin(ic)+dn/2)
            mask = (all_stress >= bin_centers[ic] - dn/2) & (all_stress <= bin_centers[ic] + dn/2)
            binned_cycles[ic] = all_cycles[mask].sum()
        
        # Remove zero bins - MATLAB: id = find(data(:,2)==0); data(id,:)=[]
        # non_zero_stress = bin_centers != 0
        # logger.warning(f"REBIN: {n_bins} initial, {non_zero.sum()} after zero removal")
        return bin_centers, binned_cycles
    
    def get_available_depths(self, dataset_path: Optional[Path] = None) -> List[int]:
        """Get list of available water depths in dataset."""
        base = Path(dataset_path) if dataset_path else self.base_path
        if base is None or not base.exists():
            return []
        
        depths = []
        for item in base.iterdir():
            if item.is_dir() and item.name.startswith('D'):
                try:
                    # D1 -> 1000, D3 -> 3000, etc.
                    depth_num = int(item.name[1:])
                    depths.append(depth_num * 1000)
                except ValueError:
                    continue
        
        return sorted(depths)
    
    def get_available_zones(self, depth_ft: int, dataset_path: Optional[Path] = None) -> List[Zone]:
        """Get list of available zones for a given depth."""
        base = Path(dataset_path) if dataset_path else self.base_path
        if base is None:
            return []
        
        depth_folder = f"D{depth_ft // 1000}"
        depth_path = base / depth_folder
        
        if not depth_path.exists():
            return []
        
        zones = []
        for zone_num in range(1, 6):  # Zones 1-5
            zone_path = depth_path / f"Zone-{zone_num}"
            if zone_path.exists():
                zone_enum = NUMBER_TO_ZONE.get(zone_num)
                if zone_enum:
                    zones.append(zone_enum)
        
        return zones
    
    def validate_dataset(self, dataset_path: Path) -> Tuple[bool, List[str]]:
        """
        Validate histogram dataset structure.
        
        Returns:
            Tuple of (is_valid, list_of_issues)
        """
        issues = []
        
        if not dataset_path.exists():
            return False, [f"Path does not exist: {dataset_path}"]
        
        if not dataset_path.is_dir():
            return False, [f"Path is not a directory: {dataset_path}"]
        
        # Check for depth folders
        depths_found = self.get_available_depths(dataset_path)
        
        if not depths_found:
            issues.append("No depth folders (D1, D3, D5, D7) found")
            return False, issues
        
        # Check each depth folder
        for depth_ft in depths_found:
            depth_folder = f"D{depth_ft // 1000}"
            depth_path = dataset_path / depth_folder
            
            zones_found = []
            for zone_num in range(1, 6):
                zone_folder = f"Zone-{zone_num}"
                zone_path = depth_path / zone_folder
                
                if not zone_path.exists():
                    issues.append(f"{depth_folder}: Missing {zone_folder}")
                    continue
                
                zones_found.append(zone_num)
                
                # Check VIV folder and file
                viv_path = zone_path / "VIV"
                if not viv_path.exists():
                    issues.append(f"{depth_folder}/{zone_folder}: Missing VIV folder")
                else:
                    viv_file = viv_path / f"VIV-Zone-{zone_num}-Hist-{depth_ft}ft.csv"
                    if not viv_file.exists():
                        issues.append(f"{depth_folder}/{zone_folder}/VIV: Missing {viv_file.name}")
                
                # Check WM folder and file
                wm_path = zone_path / "WM"
                if not wm_path.exists():
                    issues.append(f"{depth_folder}/{zone_folder}: Missing WM folder")
                else:
                    wm_file = wm_path / f"Zone{zone_num}-Hist-{depth_ft}ft.csv"
                    if not wm_file.exists():
                        issues.append(f"{depth_folder}/{zone_folder}/WM: Missing {wm_file.name}")
            
            if not zones_found:
                issues.append(f"{depth_folder}: No zone folders found")
        
        is_valid = len(issues) == 0
        return is_valid, issues
    
    def preload_all(self, dataset_path: Optional[Path] = None) -> Dict[Tuple[int, Zone], FatigueHistogram]:
        """
        Preload all available histograms into cache.
        
        Useful for batch processing to avoid repeated file I/O.
        
        Returns:
            Dict mapping (depth_ft, zone) to FatigueHistogram
        """
        base = Path(dataset_path) if dataset_path else self.base_path
        if base is None:
            return {}
        
        result = {}
        depths = self.get_available_depths(base)
        
        for depth_ft in depths:
            zones = self.get_available_zones(depth_ft, base)
            for zone in zones:
                try:
                    histogram = self.load_histogram(zone, depth_ft, base)
                    result[(depth_ft, zone)] = histogram
                except Exception as e:
                    logger.error(f"Failed to preload histogram for depth={depth_ft}, zone={zone}: {e}")
        
        logger.info(f"Preloaded {len(result)} histograms")
        return result
    
    def clear_cache(self):
        """Clear the histogram cache."""
        self._cache.clear()
    
    @staticmethod
    def create_default_histogram(
        water_depth_ft: float = 5000,
        zone: Zone = Zone.A
    ) -> FatigueHistogram:
        """Create a default/example histogram for testing."""
        # Typical stress range distribution (in MPa)
        stress_ranges = np.array([
            34.5, 68.9, 103.4, 137.9, 172.4, 206.8, 241.3, 275.8, 310.3, 344.7,
            379.2, 413.7, 448.2, 482.6, 517.1, 551.6, 586.1, 620.5, 655.0, 689.5
        ], dtype=float)
        
        # Cycle counts (decreasing with stress)
        cycle_counts = np.array([
            1e7, 5e6, 2e6, 1e6, 5e5, 2e5, 1e5, 5e4, 2e4, 1e4,
            5e3, 2e3, 1e3, 500, 200, 100, 50, 20, 10, 5
        ], dtype=float)
        
        return FatigueHistogram(
            stress_ranges_mpa=stress_ranges,
            cycle_counts=cycle_counts,
            water_depth_ft=water_depth_ft,
            zone=zone
        )