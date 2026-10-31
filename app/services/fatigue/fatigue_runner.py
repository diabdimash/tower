# app/services/fatigue/fatigue_runner.py
"""
Fatigue calculation orchestration.

Builds inputs from session, runs calculator, handles batch parallelization.
Does NOT touch database - that's the service's job.
"""

import logging
from typing import Dict, List, Optional, Callable
from pathlib import Path
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

from .types import (
    CrackGrowthResult, FatigueHistogram, Zone,
    WeldType, CrackLocation, ParisLawParams,
    Environment, CathodicProtection,
)
from .crack_growth_calculator import CrackGrowthCalculator, CrackGrowthInput
from .histogram_loader import HistogramLoader

# Import FatigueSession type for type hints only
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from .fatigue_service import FatigueSession

logger = logging.getLogger(__name__)


class FatigueRunner:
    """
    Orchestrates fatigue calculations.
    
    Stateless - receives session data, returns results.
    Does NOT access database.
    """
    
    def __init__(self, histogram_loader: HistogramLoader):
        self._histogram_loader = histogram_loader
        self._cancel_requested = threading.Event()
    
    # =======================================================================
    # SINGLE SESSION
    # =======================================================================
    
    def run(
        self, 
        session: 'FatigueSession',
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> CrackGrowthResult:
        """
        Run fatigue analysis for a session.
        
        Args:
            session: Complete session with all inputs
            progress_callback: Optional progress updates
            
        Returns:
            CrackGrowthResult with calculation results
        """
        start_time = datetime.now()
        
        if progress_callback:
            progress_callback(0.05, "Loading histogram...")
        
        # Load histogram
        zone = Zone.from_string(session.zone)
        histogram = self._load_histogram(session, zone)
        
        if progress_callback:
            progress_callback(0.1, "Building inputs...")
        
        # Build calculator input
        calc_input = self._build_input(session, histogram)
        
        if progress_callback:
            progress_callback(0.15, "Running crack growth analysis...")
        
        # Run calculation
        calculator = CrackGrowthCalculator(calc_input)
        result = calculator.run(progress_callback)
        
        # Add timing
        result.calculation_time_seconds = (datetime.now() - start_time).total_seconds()
        
        logger.info(
            f"Analysis complete: {result.remaining_life_years:.1f} years, "
            f"mode={result.failure_mode.value}, time={result.calculation_time_seconds:.2f}s"
        )
        
        return result
    
    def _load_histogram(self, session: 'FatigueSession', zone: Zone) -> FatigueHistogram:
        """Load histogram for session."""
        try:
            dataset_path = Path(session.histogram_dataset_id) if session.histogram_dataset_id else None
            return self._histogram_loader.load_histogram(
                depth_ft=int(session.water_depth_ft),
                zone=zone,
                dataset_path=dataset_path
            )
        except Exception as e:
            logger.warning(f"Failed to load histogram: {e}, using default")
            return HistogramLoader.create_default_histogram(session.water_depth_ft, zone)
    
    def _build_input(self, session: 'FatigueSession', histogram: FatigueHistogram) -> CrackGrowthInput:
        """Build calculator input from session."""
        paris_law = self._get_paris_law(session)
        
        return CrackGrowthInput(
            joint_id=session.name or session.id,
            geometry=session.get_geometry(),
            weld_geometry=session.get_weld_geometry(),
            material=session.get_material(),
            scf=session.get_scf(),
            initial_crack=session.get_initial_crack(),
            crack_location=CrackLocation.from_string(session.crack_location),
            weld_type=WeldType.from_string(session.weld_type),
            loading=session.get_loading(),
            histogram=histogram,
            paris_law=paris_law,
            control=session.get_analysis_control(),
        )
    
    # def _get_paris_law(self, session: 'FatigueSession') -> ParisLawParams:
    #     """Get Paris law parameters from session environment settings."""
    #     return ParisLawParams.from_environment(
    #         environment=Environment.from_string(session.environment),
    #         in_weld=session.in_weld,
    #         cathodic=CathodicProtection.from_string(session.cathodic_protection),
    #     )
    def _get_paris_law(self, session: 'FatigueSession') -> ParisLawParams:
        """Get Paris law parameters from session (custom or derived)."""
        return session.get_paris_law()
    
    # =======================================================================
    # BATCH PROCESSING
    # =======================================================================
    
    def run_batch(
        self,
        sessions: List['FatigueSession'],
        n_workers: int = 4,
        progress_callback: Optional[Callable[[int, int, str, Optional[str]], None]] = None
    ) -> Dict[str, CrackGrowthResult]:
        """
        Run calculations for multiple sessions in parallel.
        
        Args:
            sessions: List of sessions to process
            n_workers: Number of parallel workers
            progress_callback: Callback(completed, total, session_id, error)
            
        Returns:
            Dict mapping session_id to CrackGrowthResult
        """
        self._cancel_requested.clear()
        
        if not sessions:
            return {}
        
        total = len(sessions)
        results: Dict[str, CrackGrowthResult] = {}
        
        logger.info(f"Starting batch: {total} sessions, {n_workers} workers")
        
        # Pre-load histograms for all zones (optimization)
        histograms = self._preload_histograms(sessions[0])
        
        # Process in parallel
        n_workers = min(n_workers, 8, total)
        completed = 0
        
        with ThreadPoolExecutor(max_workers=n_workers) as executor:
            future_to_session = {
                executor.submit(self._run_single, session, histograms): session
                for session in sessions
            }
            
            for future in as_completed(future_to_session):
                if self._cancel_requested.is_set():
                    for f in future_to_session:
                        f.cancel()
                    break
                
                session = future_to_session[future]
                completed += 1
                
                try:
                    result = future.result()
                    results[session.id] = result
                    if progress_callback:
                        progress_callback(completed, total, session.id, None)
                except Exception as e:
                    logger.error(f"Session {session.id} failed: {e}")
                    if progress_callback:
                        progress_callback(completed, total, session.id, str(e))
        
        return results
    
    def _preload_histograms(self, reference_session: 'FatigueSession') -> Dict[Zone, FatigueHistogram]:
        """Pre-load histograms for all zones based on reference session."""
        histograms = {}
        dataset_path = Path(reference_session.histogram_dataset_id) if reference_session.histogram_dataset_id else None
        
        for zone in Zone:
            try:
                histograms[zone] = self._histogram_loader.load_histogram(
                    depth_ft=int(reference_session.water_depth_ft),
                    zone=zone,
                    dataset_path=dataset_path
                )
            except Exception as e:
                logger.warning(f"Failed to load histogram for zone {zone}: {e}")
                histograms[zone] = HistogramLoader.create_default_histogram(
                    reference_session.water_depth_ft, zone
                )
        
        return histograms
    
    def _run_single(
        self, 
        session: 'FatigueSession', 
        histograms: Dict[Zone, FatigueHistogram]
    ) -> CrackGrowthResult:
        """Run single session using pre-loaded histograms."""
        zone = Zone.from_string(session.zone)
        histogram = histograms.get(zone)
        
        if histogram is None:
            histogram = HistogramLoader.create_default_histogram(
                session.water_depth_ft, zone
            )
        
        calc_input = self._build_input(session, histogram)
        calculator = CrackGrowthCalculator(calc_input)
        return calculator.run()
    
    def cancel(self):
        """Request cancellation of current batch."""
        self._cancel_requested.set()