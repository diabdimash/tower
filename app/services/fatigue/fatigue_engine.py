# # app/services/fatigue/fatigue_engine.py
# """
# Fatigue analysis engine implementing the AnalysisEngine interface.

# Integrates with the existing AnalysisRegistry system.
# """

# import logging
# from typing import Dict, Any, Optional, List, Callable
# from pathlib import Path
# from datetime import datetime
# from concurrent.futures import ThreadPoolExecutor, as_completed
# import threading

# from app.services.core.analysis_registry import AnalysisEngine
# from app.services.fatigue.types import (
#     FatigueSessionConfig, JointDefinition, CrackGrowthResult,
#     JointStatus, FailureMode, Zone, PipeGeometry, MaterialProperties,
#     SCFValues, WeldGeometry, LoadingCondition, AnalysisControl,
#     InitialCrack, WeldType, CrackLocation, Environment,
#     CathodicProtection, BS7910Version
# )
# from .fatigue_service import FatigueService
# from .crack_growth_calculator import CrackGrowthCalculator, CrackGrowthInput
# from .histogram_loader import HistogramLoader
# from app.services.database import DatabaseCore

# logger = logging.getLogger(__name__)


# class FatigueEngine(AnalysisEngine):
#     """
#     Fatigue fracture mechanics analysis engine.
    
#     Implements AnalysisEngine interface to integrate with existing
#     AnalysisRegistry and AnalysisService.
    
#     This engine handles both:
#     1. Direct analysis via run() method (matching AnalysisEngine interface)
#     2. Session-based analysis via FatigueService for batch operations
#     """
    
#     def __init__(self, db: DatabaseCore,  histogram_base_path: Optional[Path] = None):
#         """
#         Initialize fatigue engine.
        
#         Args:
#             histogram_base_path: Base path for histogram data files
#         """
#         self._db = db
#         self._histogram_base_path = histogram_base_path
#         self._histogram_loader = HistogramLoader(histogram_base_path)
#         self._service: Optional[FatigueService] = None
        
#         # Batch processing state
#         self._cancel_requested = threading.Event()
    
#     @property
#     def analysis_type(self) -> str:
#         """Unique identifier for this analysis type."""
#         return 'fatigue_fracture'
    
#     @property
#     # def service(self) -> FatigueService:
#     #     """Lazy-loaded FatigueService instance."""
#     #     if self._service is None:
#     #         self._service = FatigueService(self._histogram_base_path)
#     #     return self._service
#     def service(self) -> FatigueService:
#         """Lazy-loaded FatigueService instance."""
#         if self._service is None:
#             self._service = FatigueService(
#                 db=self._db,  # Pass db
#                 histogram_base_path=self._histogram_base_path
#             )
#         return self._service
    
#     def run(
#         self, 
#         dataset_id: str, 
#         inputs: Dict[str, Any],
#         grid_data: Any
#     ) -> Dict[str, Any]:
#         """
#         Run fatigue analysis.
        
#         This method matches the AnalysisEngine interface and is called
#         by AnalysisService for single-item analysis.
        
#         Args:
#             dataset_id: Dataset identifier (histogram dataset path or ID)
#             inputs: Analysis inputs dictionary containing:
#                 - geometry: {outer_diameter_mm, wall_thickness_mm}
#                 - material: {yield_strength_mpa, ultimate_strength_mpa, ...}
#                 - scf: {ktm, ktb, ksr}
#                 - weld: {attachment_length_mm, hi_low_mm, ...}
#                 - environment: {environment, in_weld, cathodic_protection}
#                 - loading: {ref_membrane_ratio, ref_bending_ratio}
#                 - control: {n_blocks, n_increments, max_years, ...}
#                 - crack: {depth_mm, half_length_mm, embedment_mm}
#                 - crack_location: 'EXTERNAL', 'INTERNAL', etc.
#                 - zone: 'A', 'B', 'C', 'D', 'E'
#                 - weld_type: 'A', 'B', 'C'
#                 - water_depth_ft: float
#             grid_data: Not used for fatigue (histogram data loaded separately)
            
#         Returns:
#             Dictionary with analysis results
#         """
#         try:
#             # Build configuration from inputs
#             config = self._build_config_from_inputs(inputs, dataset_id)
            
#             # Build joint definition from inputs
#             joint = self._build_joint_from_inputs(inputs)
            
#             # Load histogram
#             histogram = self._histogram_loader.load_histogram(
#                 depth_ft=int(inputs.get('water_depth_ft', 5000)),
#                 zone=joint.zone,
#                 dataset_path=Path(dataset_id) if dataset_id else None
#             )
            
#             # Build calculator inputs
#             calc_inputs = CrackGrowthInput(
#                 joint_id=inputs.get('joint_id', 'single'),
#                 geometry=config.geometry,
#                 weld_geometry=config.weld_geometry,
#                 material=config.get_material(joint.weld_type),
#                 scf=config.get_scf(joint.weld_type),
#                 initial_crack=joint.initial_crack,
#                 crack_location=joint.crack_location,
#                 loading=config.default_loading,
#                 histogram=histogram,
#                 paris_law=config.get_paris_law(),
#                 control=config.analysis_control
#             )
            
#             # Run calculation
#             calculator = CrackGrowthCalculator(calc_inputs)
#             result = calculator.run()
            
#             # Convert to dictionary for storage
#             return self._result_to_dict(result, config)
            
#         except Exception as e:
#             logger.error(f"Fatigue analysis failed: {e}")
#             return {
#                 'success': False,
#                 'error': str(e),
#                 'joint_id': inputs.get('joint_id', 'single'),
#                 'completed_at': datetime.now().isoformat()
#             }
    
#     def get_summary(self, results: Dict[str, Any]) -> Dict[str, Any]:
#         """
#         Extract summary metrics from results.
        
#         Args:
#             results: Full results dictionary from run()
            
#         Returns:
#             Summary dictionary with key metrics
#         """
#         if not results.get('success', True):
#             return {
#                 'status': 'error',
#                 'error': results.get('error', 'Unknown error')
#             }
        
#         return {
#             'status': 'complete',
#             'remaining_life_years': results.get('remaining_life_years'),
#             'cycles_to_failure': results.get('cycles_to_failure'),
#             'failure_mode': results.get('failure_mode'),
#             'final_a_mm': results.get('final_a_mm'),
#             'final_2c_mm': results.get('final_2c_mm'),
#             'a_over_B': results.get('a_over_B'),
#             'final_Kr': results.get('final_Kr'),
#             'final_Lr': results.get('final_Lr'),
#         }
    
#     # =======================================================================
#     # INPUT BUILDING HELPERS
#     # =======================================================================
    
#     def _build_config_from_inputs(
#         self, 
#         inputs: Dict[str, Any],
#         dataset_id: str
#     ) -> FatigueSessionConfig:
#         """Build FatigueSessionConfig from inputs dictionary."""
        
#         # Geometry
#         geom = inputs.get('geometry', {})
#         geometry = PipeGeometry(
#             outer_diameter_mm=geom.get('outer_diameter_mm', 546.1),
#             wall_thickness_mm=geom.get('wall_thickness_mm', 25.4)
#         )
        
#         # Material - Pipe-Pipe
#         mat_pp = inputs.get('material_pipe_pipe', inputs.get('material', {}))
#         material_pp = MaterialProperties(
#             yield_strength_mpa=mat_pp.get('yield_strength_mpa', 555),
#             ultimate_strength_mpa=mat_pp.get('ultimate_strength_mpa', 625),
#             elastic_modulus_mpa=mat_pp.get('elastic_modulus_mpa', 207000),
#             poisson_ratio=mat_pp.get('poisson_ratio', 0.3),
#             ctod_mm=mat_pp.get('ctod_mm', 0.254)
#         )
        
#         # Material - Pipe-Flange
#         mat_pf = inputs.get('material_pipe_flange', mat_pp)
#         material_pf = MaterialProperties(
#             yield_strength_mpa=mat_pf.get('yield_strength_mpa', 529),
#             ultimate_strength_mpa=mat_pf.get('ultimate_strength_mpa', 691),
#             elastic_modulus_mpa=mat_pf.get('elastic_modulus_mpa', 207000),
#             poisson_ratio=mat_pf.get('poisson_ratio', 0.3),
#             ctod_mm=mat_pf.get('ctod_mm', 0.254)
#         )
        
#         # SCF
#         scf_data = inputs.get('scf', {})
#         scf_pp = SCFValues(
#             ktm=scf_data.get('ktm', 1.1),
#             ktb=scf_data.get('ktb', 1.0),
#             ksr=scf_data.get('ksr', 1.1)
#         )
#         scf_pf = SCFValues(
#             ktm=scf_data.get('pf_ktm', scf_data.get('ktm', 1.1)),
#             ktb=scf_data.get('pf_ktb', scf_data.get('ktb', 1.0)),
#             ksr=scf_data.get('pf_ksr', scf_data.get('ksr', 1.1))
#         )
        
#         # Weld geometry
#         weld_data = inputs.get('weld', {})
#         weld_geometry = WeldGeometry(
#             attachment_length_mm=weld_data.get('attachment_length_mm', 10.0),
#             hi_low_mm=weld_data.get('hi_low_mm', 1.0),
#             wt_tolerance_percent=weld_data.get('wt_tolerance_percent', 0.0)
#         )
        
#         # Environment
#         env_data = inputs.get('environment', {})
#         environment = Environment.from_string(
#             env_data.get('environment', 'MARINE')
#         )
#         cathodic = CathodicProtection.from_string(
#             env_data.get('cathodic_protection', '-850')
#         )
#         in_weld = env_data.get('in_weld', True)
        
#         # Loading
#         load_data = inputs.get('loading', {})
#         loading = LoadingCondition(
#             ref_membrane_ratio=load_data.get('ref_membrane_ratio', 0.8),
#             ref_bending_ratio=load_data.get('ref_bending_ratio', 0.0)
#         )
        
#         # Control
#         ctrl_data = inputs.get('control', {})
#         control = AnalysisControl(
#             n_blocks=ctrl_data.get('n_blocks', 1),
#             n_increments=ctrl_data.get('n_increments', 100),
#             max_years=ctrl_data.get('max_years', 60),
#             bs7910_version=BS7910Version(ctrl_data.get('bs7910_version', 2015)),
#             store_history=ctrl_data.get('store_history', True)
#         )
        
#         return FatigueSessionConfig(
#             geometry=geometry,
#             material_pipe_pipe=material_pp,
#             material_pipe_flange=material_pf,
#             scf_pipe_pipe=scf_pp,
#             scf_pipe_flange=scf_pf,
#             weld_geometry=weld_geometry,
#             environment=environment,
#             in_weld=in_weld,
#             cathodic_protection=cathodic,
#             default_loading=loading,
#             analysis_control=control,
#             water_depth_ft=inputs.get('water_depth_ft', 5000),
#             histogram_dataset_id=dataset_id
#         )
    
#     def _build_joint_from_inputs(self, inputs: Dict[str, Any]) -> JointDefinition:
#         """Build JointDefinition from inputs dictionary."""
        
#         # Crack dimensions
#         crack_data = inputs.get('crack', {})
#         initial_crack = InitialCrack(
#             depth_mm=crack_data.get('depth_mm', 0.5),
#             half_length_mm=crack_data.get('half_length_mm', 1.0),
#             embedment_mm=crack_data.get('embedment_mm', 0.0)
#         )
        
#         # Crack location
#         crack_location = CrackLocation.from_string(
#             inputs.get('crack_location', 'EXTERNAL')
#         )
        
#         # Zone
#         zone = Zone.from_string(inputs.get('zone', 'A'))
        
#         # Weld type
#         weld_type = WeldType.from_string(inputs.get('weld_type', 'B'))
        
#         return JointDefinition(
#             joint_id=inputs.get('joint_id', 'single'),
#             weld_type=weld_type,
#             crack_location=crack_location,
#             zone=zone,
#             initial_crack=initial_crack
#         )
    
#     def _result_to_dict(
#         self, 
#         result: CrackGrowthResult,
#         config: FatigueSessionConfig
#     ) -> Dict[str, Any]:
#         """Convert CrackGrowthResult to dictionary."""
        
#         output = {
#             'success': True,
#             'joint_id': result.joint_id,
            
#             # Life results
#             'remaining_life_years': result.remaining_life_years,
#             'cycles_to_failure': result.cycles_to_failure,
#             'histogram_loops': result.histogram_loops,
            
#             # Final crack state
#             'final_a_mm': result.final_a_mm,
#             'final_2c_mm': result.final_2c_mm,
            
#             # Failure info
#             'failure_mode': result.failure_mode.value,
#             'final_Kr': result.final_Kr,
#             'final_Lr': result.final_Lr,
            
#             # Geometry ratios
#             'a_over_B': result.a_over_B,
#             'a_over_2c': result.a_over_2c,
            
#             # Material used
#             'kmat_mpa_sqrt_m': result.kmat_mpa_sqrt_m,
#             'paris_law': result.paris_law.to_dict(),
            
#             # Timing
#             'started_at': result.started_at,
#             'completed_at': result.completed_at,
#             'calculation_time_seconds': result.calculation_time_seconds,
            
#             # FAD curve data (for visualization)
#             'fad_curve': None,  # Can be populated if needed
            
#             # History (if stored)
#             'history': None
#         }
        
#         # Include history if available
#         if result.history and len(result.history) > 0:
#             output['history'] = {
#                 'num_states': len(result.history),
#                 'depths': result.history.depths.tolist(),
#                 'lengths': result.history.lengths.tolist(),
#                 'cycles': result.history.cycles.tolist(),
#                 'years': result.history.years.tolist(),
#                 'Kr_values': result.history.Kr_values.tolist(),
#                 'Lr_values': result.history.Lr_values.tolist(),
#             }
        
#         return output
    
#     # =======================================================================
#     # BATCH ANALYSIS (Extended functionality beyond base interface)
#     # =======================================================================
    
#     def run_batch(
#         self,
#         session_id: str,
#         joint_db_ids: Optional[List[str]] = None,
#         n_workers: int = 4,
#         progress_callback: Optional[Callable[[int, int, str, Optional[str]], None]] = None
#     ) -> Dict[str, CrackGrowthResult]:
#         """
#         Run batch analysis for multiple joints.
        
#         This is an extended method not part of the base AnalysisEngine interface.
        
#         Args:
#             session_id: Fatigue session ID
#             joint_db_ids: List of joint IDs (None = all pending)
#             n_workers: Number of parallel workers
#             progress_callback: Callback(completed, total, joint_id, error)
            
#         Returns:
#             Dictionary mapping joint_db_id to CrackGrowthResult
#         """
#         self._cancel_requested.clear()
        
#         # Get joints to process
#         if joint_db_ids is None:
#             joints = self.service.get_joints(session_id)
#             joint_db_ids = [
#                 j['id'] for j in joints 
#                 if j['status'] in ('pending', 'error')
#             ]
        
#         if not joint_db_ids:
#             logger.info("No joints to process")
#             return {}
        
#         total = len(joint_db_ids)
#         results: Dict[str, CrackGrowthResult] = {}
#         completed = 0
        
#         logger.info(f"Starting batch: {total} joints, {n_workers} workers")
        
#         # Pre-load configuration
#         config = self.service.get_session_config(session_id)
#         if config is None:
#             raise ValueError(f"Session not found: {session_id}")
        
#         # Pre-load histograms
#         histograms = {}
#         for zone in Zone:
#             try:
#                 histograms[zone] = self._histogram_loader.load_histogram(
#                     depth_ft=int(config.water_depth_ft),
#                     zone=zone,
#                     dataset_path=Path(config.histogram_dataset_id) if config.histogram_dataset_id else None
#                 )
#             except Exception as e:
#                 logger.warning(f"Failed to load histogram for zone {zone}: {e}")
#                 histograms[zone] = HistogramLoader.create_default_histogram(
#                     config.water_depth_ft, zone
#                 )
        
#         # Process in parallel
#         n_workers = min(n_workers, 8, total)
        
#         with ThreadPoolExecutor(max_workers=n_workers) as executor:
#             future_to_joint = {
#                 executor.submit(
#                     self._process_joint,
#                     session_id, jid, config, histograms
#                 ): jid
#                 for jid in joint_db_ids
#             }
            
#             for future in as_completed(future_to_joint):
#                 if self._cancel_requested.is_set():
#                     for f in future_to_joint:
#                         f.cancel()
#                     break
                
#                 joint_id = future_to_joint[future]
#                 completed += 1
                
#                 try:
#                     result = future.result()
#                     results[joint_id] = result
#                     if progress_callback:
#                         progress_callback(completed, total, joint_id, None)
#                 except Exception as e:
#                     logger.error(f"Joint {joint_id} failed: {e}")
#                     if progress_callback:
#                         progress_callback(completed, total, joint_id, str(e))
        
#         return results
    
#     def _process_joint(
#         self,
#         session_id: str,
#         joint_db_id: str,
#         config: FatigueSessionConfig,
#         histograms: Dict[Zone, Any]
#     ) -> CrackGrowthResult:
#         """Process single joint for batch execution."""
#         joint = self.service.get_joint_definition(joint_db_id)
#         if joint is None:
#             raise ValueError(f"Joint not found: {joint_db_id}")
        
#         self.service.update_joint_status(joint_db_id, JointStatus.PROCESSING)
        
#         try:
#             histogram = histograms.get(joint.zone)
#             if histogram is None:
#                 histogram = HistogramLoader.create_default_histogram(
#                     config.water_depth_ft, joint.zone
#                 )
            
#             inputs = self.service._build_analysis_inputs(config, joint, histogram)
            
#             calculator = CrackGrowthCalculator(inputs)
#             result = calculator.run()
            
#             self.service._store_result(session_id, joint_db_id, result, inputs)
#             self.service.update_joint_status(joint_db_id, JointStatus.COMPLETE)
            
#             return result
            
#         except Exception as e:
#             self.service.update_joint_status(joint_db_id, JointStatus.ERROR, str(e))
#             raise
    
#     def cancel_batch(self):
#         """Request cancellation of current batch."""
#         self._cancel_requested.set()
    
#     def get_batch_statistics(self, session_id: str) -> Dict[str, Any]:
#         """Get statistics for a batch session."""
#         results = self.service.get_all_results(session_id)
#         joints = self.service.get_joints(session_id)
        
#         if not results:
#             return {
#                 'total': len(joints),
#                 'completed': 0,
#                 'pending': len(joints),
#                 'error': 0,
#                 'min_life_years': None,
#                 'max_life_years': None,
#                 'mean_life_years': None,
#                 'failure_modes': {}
#             }
        
#         status_counts = {'pending': 0, 'processing': 0, 'complete': 0, 'error': 0}
#         for j in joints:
#             status = j.get('status', 'pending')
#             status_counts[status] = status_counts.get(status, 0) + 1
        
#         lives = [r['remaining_life_years'] for r in results 
#                  if r.get('remaining_life_years') is not None]
        
#         failure_modes = {}
#         for r in results:
#             mode = r.get('failure_mode', 'UNKNOWN')
#             failure_modes[mode] = failure_modes.get(mode, 0) + 1
        
#         return {
#             'total': len(joints),
#             'completed': status_counts['complete'],
#             'pending': status_counts['pending'],
#             'processing': status_counts['processing'],
#             'error': status_counts['error'],
#             'min_life_years': min(lives) if lives else None,
#             'max_life_years': max(lives) if lives else None,
#             'mean_life_years': sum(lives) / len(lives) if lives else None,
#             'failure_modes': failure_modes
#         }



# app/services/fatigue/fatigue_engine.py
"""
Fatigue analysis engine implementing the AnalysisEngine interface.

Integrates with the existing AnalysisRegistry system.
"""

import logging
from typing import Dict, Any, Optional, List, Callable
from pathlib import Path
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

from app.services.core.analysis_registry import AnalysisEngine
from app.services.fatigue.types import (
    FatigueSessionConfig, JointDefinition, CrackGrowthResult,
    FailureMode, Zone, PipeGeometry, MaterialProperties,
    SCFValues, WeldGeometry, LoadingCondition, AnalysisControl,
    InitialCrack, WeldType, CrackLocation, Environment,
    CathodicProtection, BS7910Version, FatigueHistogram
)
from .fatigue_service import FatigueService, FatigueSession, FatigueAnalysis
from .crack_growth_calculator import CrackGrowthCalculator, CrackGrowthInput
from .histogram_loader import HistogramLoader
from app.services.database import DatabaseCore

logger = logging.getLogger(__name__)


class FatigueEngine(AnalysisEngine):
    """
    Fatigue fracture mechanics analysis engine.
    
    Implements AnalysisEngine interface to integrate with existing
    AnalysisRegistry and AnalysisService.
    
    This engine handles both:
    1. Direct analysis via run() method (matching AnalysisEngine interface)
    2. Session-based analysis via FatigueService for batch operations
    """
    
    def __init__(self, db: DatabaseCore, histogram_base_path: Optional[Path] = None):
        """
        Initialize fatigue engine.
        
        Args:
            db: Database connection
            histogram_base_path: Base path for histogram data files
        """
        self._db = db
        self._histogram_base_path = histogram_base_path
        self._histogram_loader = HistogramLoader(histogram_base_path)
        self._service: Optional[FatigueService] = None
        
        # Batch processing state
        self._cancel_requested = threading.Event()
    
    @property
    def analysis_type(self) -> str:
        """Unique identifier for this analysis type."""
        return 'fatigue_fracture'
    
    @property
    def service(self) -> FatigueService:
        """Lazy-loaded FatigueService instance."""
        if self._service is None:
            self._service = FatigueService(
                db=self._db,
                histogram_base_path=self._histogram_base_path
            )
        return self._service
    
    def run(
        self, 
        dataset_id: str, 
        inputs: Dict[str, Any],
        grid_data: Any
    ) -> Dict[str, Any]:
        """
        Run fatigue analysis.
        
        This method matches the AnalysisEngine interface and is called
        by AnalysisService for single-item analysis.
        
        Args:
            dataset_id: Dataset identifier (histogram dataset path or ID)
            inputs: Analysis inputs dictionary containing:
                - geometry: {outer_diameter_mm, wall_thickness_mm}
                - material_pipe_pipe: {yield_strength_mpa, ultimate_strength_mpa, ...}
                - material_pipe_flange: {yield_strength_mpa, ...}
                - scf: {ktm, ktb, ksr, pf_ktm, pf_ktb, pf_ksr}
                - weld: {attachment_length_mm, hi_low_mm, ...}
                - environment: {environment, in_weld, cathodic_protection}
                - loading: {ref_membrane_ratio_pp, ref_membrane_ratio_pf, ref_bending_ratio}
                - control: {n_blocks, n_increments, max_years, ...}
                - crack: {depth_mm, half_length_mm, embedment_mm}
                - crack_location: 'EXTERNAL', 'INTERNAL', etc.
                - zone: 'A', 'B', 'C', 'D', 'E'
                - weld_type: 'A', 'B', 'C'
                - water_depth_ft: float
            grid_data: Not used for fatigue (histogram data loaded separately)
            
        Returns:
            Dictionary with analysis results
        """
        try:
            # Build configuration from inputs
            config = self._build_config_from_inputs(inputs, dataset_id)
            
            # Build joint definition from inputs
            joint = self._build_joint_from_inputs(inputs)
            
            # Load histogram
            histogram = self._histogram_loader.load_histogram(
                depth_ft=int(inputs.get('water_depth_ft', 5000)),
                zone=joint.zone,
                dataset_path=Path(dataset_id) if dataset_id else None
            )
            
            # Build calculator inputs
            calc_inputs = CrackGrowthInput(
                joint_id=inputs.get('joint_id', 'single'),
                geometry=config.geometry,
                weld_geometry=config.weld_geometry,
                material=config.get_material(joint.weld_type),
                scf=config.get_scf(joint.weld_type),
                initial_crack=joint.initial_crack,
                crack_location=joint.crack_location,
                loading=config.default_loading,
                histogram=histogram,
                paris_law=config.get_paris_law(),
                control=config.analysis_control
            )
            
            # Run calculation
            calculator = CrackGrowthCalculator(calc_inputs)
            result = calculator.run()
            
            # Convert to dictionary for storage
            return self._result_to_dict(result, config)
            
        except Exception as e:
            logger.error(f"Fatigue analysis failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'joint_id': inputs.get('joint_id', 'single'),
                'completed_at': datetime.now().isoformat()
            }
    
    def get_summary(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract summary metrics from results.
        
        Args:
            results: Full results dictionary from run()
            
        Returns:
            Summary dictionary with key metrics
        """
        if not results.get('success', True):
            return {
                'status': 'error',
                'error': results.get('error', 'Unknown error')
            }
        
        return {
            'status': 'complete',
            'remaining_life_years': results.get('remaining_life_years'),
            'cycles_to_failure': results.get('cycles_to_failure'),
            'failure_mode': results.get('failure_mode'),
            'final_a_mm': results.get('final_a_mm'),
            'final_2c_mm': results.get('final_2c_mm'),
            'a_over_B': results.get('a_over_B'),
            'final_Kr': results.get('final_Kr'),
            'final_Lr': results.get('final_Lr'),
        }
    
    # =======================================================================
    # SESSION-BASED ANALYSIS (uses new 3-table architecture)
    # =======================================================================
    
    def run_session_analysis(self, session_id: str) -> FatigueAnalysis:
        """
        Run analysis for a single session.
        
        This is the primary method for running analysis in the new architecture.
        The session contains all inputs (geometry, material, crack, etc.).
        
        Args:
            session_id: Session ID
            
        Returns:
            FatigueAnalysis with results
        """
        session = self.service.get_session(session_id)
        if session is None:
            raise ValueError(f"Session not found: {session_id}")
        
        # Build typed objects from session
        geometry = session.get_geometry()
        weld_type = WeldType.from_string(session.weld_type)
        material = session.get_material()  # Gets PP or PF based on weld_type
        scf = session.get_scf()            # Gets PP or PF based on weld_type
        initial_crack = session.get_initial_crack()
        crack_location = CrackLocation.from_string(session.crack_location)
        zone = Zone.from_string(session.zone)
        weld_geometry = session.get_weld_geometry()
        loading = session.get_loading()
        control = session.get_analysis_control()
        paris_law = session.get_paris_law()
        
        # Load histogram
        histogram = self._histogram_loader.load_histogram(
            depth_ft=int(session.water_depth_ft),
            zone=zone,
            dataset_path=Path(session.histogram_dataset_id) if session.histogram_dataset_id else None
        )
        
        # Build calculator inputs
        calc_inputs = CrackGrowthInput(
            joint_id=session.name or session.id,
            geometry=geometry,
            weld_geometry=weld_geometry,
            material=material,
            scf=scf,
            initial_crack=initial_crack,
            crack_location=crack_location,
            loading=loading,
            histogram=histogram,
            paris_law=paris_law,
            control=control
        )
        
        # Run calculation
        calculator = CrackGrowthCalculator(calc_inputs)
        result = calculator.run()
        
        # Store via service (creates FatigueAnalysis record)
        analysis = self.service.run_analysis(session_id, result)
        
        return analysis
    
    # =======================================================================
    # INPUT BUILDING HELPERS
    # =======================================================================
    
    def _build_config_from_inputs(
        self, 
        inputs: Dict[str, Any],
        dataset_id: str
    ) -> FatigueSessionConfig:
        """Build FatigueSessionConfig from inputs dictionary."""
        
        # Geometry
        geom = inputs.get('geometry', {})
        geometry = PipeGeometry(
            outer_diameter_mm=geom.get('outer_diameter_mm', 546.1),
            wall_thickness_mm=geom.get('wall_thickness_mm', 25.4)
        )
        
        # Material - Pipe-Pipe
        mat_pp = inputs.get('material_pipe_pipe', inputs.get('material', {}))
        material_pp = MaterialProperties(
            yield_strength_mpa=mat_pp.get('yield_strength_mpa', 555),
            ultimate_strength_mpa=mat_pp.get('ultimate_strength_mpa', 625),
            elastic_modulus_mpa=mat_pp.get('elastic_modulus_mpa', 207000),
            poisson_ratio=mat_pp.get('poisson_ratio', 0.3),
            ctod_mm=mat_pp.get('ctod_mm', 0.254)
        )
        
        # Material - Pipe-Flange
        mat_pf = inputs.get('material_pipe_flange', mat_pp)
        material_pf = MaterialProperties(
            yield_strength_mpa=mat_pf.get('yield_strength_mpa', 529),
            ultimate_strength_mpa=mat_pf.get('ultimate_strength_mpa', 691),
            elastic_modulus_mpa=mat_pf.get('elastic_modulus_mpa', 207000),
            poisson_ratio=mat_pf.get('poisson_ratio', 0.3),
            ctod_mm=mat_pf.get('ctod_mm', 0.254)
        )
        
        # SCF - Pipe-Pipe
        scf_data = inputs.get('scf', {})
        scf_pp = SCFValues(
            ktm=scf_data.get('ktm', scf_data.get('pp_ktm', 1.1)),
            ktb=scf_data.get('ktb', scf_data.get('pp_ktb', 1.0)),
            ksr=scf_data.get('ksr', scf_data.get('pp_ksr', 1.1))
        )
        
        # SCF - Pipe-Flange
        scf_pf = SCFValues(
            ktm=scf_data.get('pf_ktm', scf_pp.ktm),
            ktb=scf_data.get('pf_ktb', scf_pp.ktb),
            ksr=scf_data.get('pf_ksr', scf_pp.ksr)
        )
        
        # Weld geometry
        weld_data = inputs.get('weld', {})
        weld_geometry = WeldGeometry(
            attachment_length_mm=weld_data.get('attachment_length_mm', 10.0),
            hi_low_mm=weld_data.get('hi_low_mm', 1.0),
            wt_tolerance_percent=weld_data.get('wt_tolerance_percent', 0.0)
        )
        
        # Environment
        env_data = inputs.get('environment', {})
        environment = Environment.from_string(
            env_data.get('environment', 'MARINE')
        )
        cathodic = CathodicProtection.from_string(
            env_data.get('cathodic_protection', '-850')
        )
        in_weld = env_data.get('in_weld', True)
        
        # Loading - now with separate PP/PF ratios
        load_data = inputs.get('loading', {})
        loading = LoadingCondition(
            ref_membrane_ratio_pp=load_data.get('ref_membrane_ratio_pp', 
                                                 load_data.get('ref_membrane_ratio', 0.80)),
            ref_membrane_ratio_pf=load_data.get('ref_membrane_ratio_pf', 0.67),
            ref_bending_ratio=load_data.get('ref_bending_ratio', 0.0)
        )
        
        # Control
        ctrl_data = inputs.get('control', {})
        control = AnalysisControl(
            n_blocks=ctrl_data.get('n_blocks', 1),
            n_increments=ctrl_data.get('n_increments', 100),
            max_years=ctrl_data.get('max_years', 60),
            bs7910_version=BS7910Version(ctrl_data.get('bs7910_version', 2015)),
            store_history=ctrl_data.get('store_history', True)
        )
        
        return FatigueSessionConfig(
            geometry=geometry,
            material_pipe_pipe=material_pp,
            material_pipe_flange=material_pf,
            scf_pipe_pipe=scf_pp,
            scf_pipe_flange=scf_pf,
            weld_geometry=weld_geometry,
            environment=environment,
            in_weld=in_weld,
            cathodic_protection=cathodic,
            default_loading=loading,
            analysis_control=control,
            water_depth_ft=inputs.get('water_depth_ft', 5000),
            histogram_dataset_id=dataset_id
        )
    
    def _build_joint_from_inputs(self, inputs: Dict[str, Any]) -> JointDefinition:
        """Build JointDefinition from inputs dictionary."""
        
        # Crack dimensions
        crack_data = inputs.get('crack', {})
        initial_crack = InitialCrack(
            depth_mm=crack_data.get('depth_mm', 0.5),
            half_length_mm=crack_data.get('half_length_mm', 1.0),
            embedment_mm=crack_data.get('embedment_mm', 0.0)
        )
        
        # Crack location
        crack_location = CrackLocation.from_string(
            inputs.get('crack_location', 'EXTERNAL')
        )
        
        # Zone
        zone = Zone.from_string(inputs.get('zone', 'A'))
        
        # Weld type
        weld_type = WeldType.from_string(inputs.get('weld_type', 'B'))
        
        return JointDefinition(
            joint_id=inputs.get('joint_id', 'single'),
            weld_type=weld_type,
            crack_location=crack_location,
            zone=zone,
            initial_crack=initial_crack
        )
    
    def _result_to_dict(
        self, 
        result: CrackGrowthResult,
        config: FatigueSessionConfig
    ) -> Dict[str, Any]:
        """Convert CrackGrowthResult to dictionary."""
        
        output = {
            'success': True,
            'joint_id': result.joint_id,
            
            # Life results
            'remaining_life_years': result.remaining_life_years,
            'cycles_to_failure': result.cycles_to_failure,
            'histogram_loops': result.histogram_loops,
            
            # Final crack state
            'final_a_mm': result.final_a_mm,
            'final_2c_mm': result.final_2c_mm,
            
            # Failure info
            'failure_mode': result.failure_mode.value,
            'final_Kr': result.final_Kr,
            'final_Lr': result.final_Lr,
            
            # Geometry ratios
            'a_over_B': result.a_over_B,
            'a_over_2c': result.a_over_2c,
            
            # Material used
            'kmat_mpa_sqrt_m': result.kmat_mpa_sqrt_m,
            'paris_law': result.paris_law.to_dict(),
            
            # Timing
            'started_at': result.started_at,
            'completed_at': result.completed_at,
            'calculation_time_seconds': result.calculation_time_seconds,
            
            # FAD curve data (for visualization)
            'fad_curve': None,  # Can be populated if needed
            
            # History (if stored)
            'history': None
        }
        
        # Include history if available
        if result.history and len(result.history) > 0:
            output['history'] = {
                'num_states': len(result.history),
                'depths': result.history.depths.tolist(),
                'lengths': result.history.lengths.tolist(),
                'cycles': result.history.cycles.tolist(),
                'years': result.history.years.tolist(),
                'Kr_values': result.history.Kr_values.tolist(),
                'Lr_values': result.history.Lr_values.tolist(),
            }
        
        return output
    
    # =======================================================================
    # BATCH ANALYSIS (processes sessions within a batch)
    # =======================================================================
    
    def run_batch(
        self,
        batch_id: str,
        session_ids: Optional[List[str]] = None,
        n_workers: int = 4,
        progress_callback: Optional[Callable[[int, int, str, Optional[str]], None]] = None
    ) -> Dict[str, FatigueAnalysis]:
        """
        Run batch analysis for multiple sessions.
        
        In the new architecture, a batch contains multiple sessions,
        and each session is a complete analysis case.
        
        Args:
            batch_id: Batch ID
            session_ids: List of session IDs to process (None = all needing recalc)
            n_workers: Number of parallel workers
            progress_callback: Callback(completed, total, session_id, error)
            
        Returns:
            Dictionary mapping session_id to FatigueAnalysis
        """
        self._cancel_requested.clear()
        
        # Get sessions to process
        if session_ids is None:
            # Get all sessions in batch that need recalculation
            all_sessions = self.service.get_batch_sessions(batch_id)
            session_ids = []
            for session in all_sessions:
                if self.service.needs_recalculation(session.id):
                    session_ids.append(session.id)
        
        if not session_ids:
            logger.info("No sessions to process")
            return {}
        
        total = len(session_ids)
        results: Dict[str, FatigueAnalysis] = {}
        completed = 0
        
        logger.info(f"Starting batch: {total} sessions, {n_workers} workers")
        
        # Pre-load histograms for all zones (optimization)
        # Get water depth from first session
        first_session = self.service.get_session(session_ids[0])
        if first_session is None:
            raise ValueError(f"Session not found: {session_ids[0]}")
        
        histograms: Dict[Zone, FatigueHistogram] = {}
        histogram_path = Path(first_session.histogram_dataset_id) if first_session.histogram_dataset_id else None
        
        for zone in Zone:
            try:
                histograms[zone] = self._histogram_loader.load_histogram(
                    depth_ft=int(first_session.water_depth_ft),
                    zone=zone,
                    dataset_path=histogram_path
                )
            except Exception as e:
                logger.warning(f"Failed to load histogram for zone {zone}: {e}")
                histograms[zone] = HistogramLoader.create_default_histogram(
                    first_session.water_depth_ft, zone
                )
        
        # Process in parallel
        n_workers = min(n_workers, 8, total)
        
        with ThreadPoolExecutor(max_workers=n_workers) as executor:
            future_to_session = {
                executor.submit(
                    self._process_session,
                    session_id,
                    histograms
                ): session_id
                for session_id in session_ids
            }
            
            for future in as_completed(future_to_session):
                if self._cancel_requested.is_set():
                    for f in future_to_session:
                        f.cancel()
                    break
                
                session_id = future_to_session[future]
                completed += 1
                
                try:
                    analysis = future.result()
                    results[session_id] = analysis
                    if progress_callback:
                        progress_callback(completed, total, session_id, None)
                except Exception as e:
                    logger.error(f"Session {session_id} failed: {e}")
                    if progress_callback:
                        progress_callback(completed, total, session_id, str(e))
        
        # Update batch statistics
        self.service.update_batch_counts(batch_id)
        
        return results
    
    def _process_session(
        self,
        session_id: str,
        histograms: Dict[Zone, FatigueHistogram]
    ) -> FatigueAnalysis:
        """Process single session for batch execution."""
        session = self.service.get_session(session_id)
        if session is None:
            raise ValueError(f"Session not found: {session_id}")
        
        try:
            # Build typed objects from session
            geometry = session.get_geometry()
            weld_type = WeldType.from_string(session.weld_type)
            material = session.get_material()
            scf = session.get_scf()
            initial_crack = session.get_initial_crack()
            crack_location = CrackLocation.from_string(session.crack_location)
            zone = Zone.from_string(session.zone)
            weld_geometry = session.get_weld_geometry()
            loading = session.get_loading()
            control = session.get_analysis_control()
            paris_law = session.get_paris_law()
            
            # Get pre-loaded histogram for this zone
            histogram = histograms.get(zone)
            if histogram is None:
                histogram = HistogramLoader.create_default_histogram(
                    session.water_depth_ft, zone
                )
            
            # Build calculator inputs
            calc_inputs = CrackGrowthInput(
                joint_id=session.name or session.id,
                geometry=geometry,
                weld_geometry=weld_geometry,
                material=material,
                scf=scf,
                initial_crack=initial_crack,
                crack_location=crack_location,
                loading=loading,
                histogram=histogram,
                paris_law=paris_law,
                control=control
            )
            
            # Run calculation
            calculator = CrackGrowthCalculator(calc_inputs)
            result = calculator.run()
            
            # Store via service
            analysis = self.service.run_analysis(session_id, result)
            
            return analysis
            
        except Exception as e:
            logger.error(f"Session {session_id} analysis failed: {e}")
            raise
    
    def cancel_batch(self):
        """Request cancellation of current batch."""
        self._cancel_requested.set()
    
    def get_batch_statistics(self, batch_id: str) -> Dict[str, Any]:
        """Get statistics for a batch."""
        # Get batch info
        batch = self.service.get_batch(batch_id)
        if batch is None:
            return {
                'total': 0,
                'completed': 0,
                'pending': 0,
                'failed': 0,
                'min_life_years': None,
                'max_life_years': None,
                'mean_life_years': None,
                'failure_modes': {}
            }
        
        # Get all sessions in batch with their analyses
        sessions = self.service.get_batch_sessions(batch_id)
        
        lives = []
        failure_modes: Dict[str, int] = {}
        completed = 0
        pending = 0
        failed = 0
        
        for session in sessions:
            session_with_analysis = self.service.get_session_with_analysis(session.id)
            if session_with_analysis is None:
                pending += 1
                continue
            
            if session_with_analysis.analysis is None:
                pending += 1
            elif session_with_analysis.needs_recalc:
                pending += 1  # Has old result but needs recalc
            else:
                completed += 1
                analysis = session_with_analysis.analysis
                
                if analysis.remaining_life_years is not None:
                    lives.append(analysis.remaining_life_years)
                
                mode = analysis.failure_mode or 'UNKNOWN'
                failure_modes[mode] = failure_modes.get(mode, 0) + 1
        
        return {
            'total': len(sessions),
            'completed': completed,
            'pending': pending,
            'failed': failed,
            'min_life_years': min(lives) if lives else None,
            'max_life_years': max(lives) if lives else None,
            'mean_life_years': sum(lives) / len(lives) if lives else None,
            'failure_modes': failure_modes
        }