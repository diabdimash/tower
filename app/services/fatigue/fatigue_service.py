# app/services/fatigue/fatigue_service.py
"""
Fatigue Analysis Service - Restructured

3-Table Architecture:
- fatigue_sessions: Complete analysis case (all inputs, mutable)
- fatigue_analyses: Calculation snapshots (inputs + results, immutable, max 3)
- fatigue_batch_sessions: Batch container

Key concepts:
- Session = current editable inputs
- Analysis = frozen calculation snapshot
- Batch = container grouping sessions
"""

import json
import uuid
import hashlib
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any, Callable, Tuple
from dataclasses import dataclass, asdict
from engine.fatigue.types import Environment, CathodicProtection, ParisLawParams

from app.services.database import DatabaseCore
from engine.fatigue.types import (
    FatigueSessionConfig, PipeGeometry, MaterialProperties,
    SCFValues, WeldGeometry, LoadingCondition, AnalysisControl,
    FatigueHistogram, CrackGrowthResult, Zone, WeldType, CrackLocation,
    Environment, CathodicProtection, BS7910Version, InitialCrack,
    ParisLawParams,
)
from engine.fatigue.crack_growth_calculator import CrackGrowthCalculator, CrackGrowthInput
from .histogram_loader import HistogramLoader
from .histogram_storage import HistogramStorage
from .fatigue_runner import FatigueRunner
from engine.fatigue.fad_constants import PM0_FACTOR, DESIGN_YIELD_MPA

logger = logging.getLogger(__name__)


# ===========================================================================
# DATA CLASSES
# ===========================================================================

class HistogramUnavailable(Exception):
    """A session's stress histogram can't be loaded, so it can't be assessed."""


@dataclass
class FatigueSession:
    """Complete fatigue analysis case with all inputs."""
    id: str
    name: str
    
    # Geometry
    outer_diameter_mm: float
    wall_thickness_mm: float
    
    # Material - Pipe-Pipe
    pp_yield_mpa: float
    pp_ultimate_mpa: float
    pp_elastic_modulus_mpa: float
    pp_poisson_ratio: float
    pp_ctod_mm: float
    
    # Material - Pipe-Flange
    pf_yield_mpa: float
    pf_ultimate_mpa: float
    pf_elastic_modulus_mpa: float
    pf_poisson_ratio: float
    pf_ctod_mm: float
    
    # SCF
    scf_pp_ktm: float
    scf_pp_ktb: float
    scf_pp_ksr: float
    scf_pf_ktm: float
    scf_pf_ktb: float
    scf_pf_ksr: float
    
    # Weld geometry
    weld_attachment_length_mm: float
    weld_hi_low_mm: float
    weld_wt_tolerance_percent: float
    
    # Environment
    environment: str
    in_weld: bool
    cathodic_protection: str
    
    # Loading
    ref_membrane_ratio_pp: float
    ref_membrane_ratio_pf: float
    ref_bending_ratio: float
    primary_membrane_mpa: Optional[float]
    primary_bending_mpa: Optional[float]
    km_misalignment: Optional[float]

    # Analysis control
    n_blocks: int
    n_increments: int
    max_years: int
    bs7910_version: int
    
    # Histogram
    histogram_dataset_id: Optional[str]
    histogram_snapshot_path: Optional[str]
    water_depth_ft: float
    
    # Joint/Crack
    weld_type: str
    initial_a_mm: float
    initial_2c_mm: float
    embedment_p_mm: float
    crack_location: str
    zone: str
    
    # State
    inputs_hash: Optional[str]
    last_analysis_id: Optional[str]
    
    # Batch
    batch_id: Optional[str]
    batch_sort_order: Optional[int]
    
    # Timestamps
    created_at: str
    updated_at: str
    
    # Paris law (custom values, NULL = derive from environment)
    paris_C1: Optional[float] = None
    paris_m1: Optional[float] = None
    paris_C2: Optional[float] = None
    paris_m2: Optional[float] = None
    paris_delta_K_th: Optional[float] = None
    paris_delta_K_trans: Optional[float] = None
    
    applied_preset_id: Optional[str] = None

    @property
    def pm0_membrane_mpa(self) -> float:
        """Calculate Pm0 = PM0_FACTOR × design yield stress."""
        design_yield = self.primary_membrane_mpa if self.primary_membrane_mpa is not None else DESIGN_YIELD_MPA
        return PM0_FACTOR * design_yield

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
    
    @classmethod
    def from_row(cls, row: Dict[str, Any]) -> 'FatigueSession':
        return cls(
            id=row['id'],
            name=row['name'],
            outer_diameter_mm=row.get('outer_diameter_mm') or 323.85,
            wall_thickness_mm=row.get('wall_thickness_mm') or 31.75,
            pp_yield_mpa=row.get('pp_yield_mpa') or 555,
            pp_ultimate_mpa=row.get('pp_ultimate_mpa') or 625,
            pp_elastic_modulus_mpa=row.get('pp_elastic_modulus_mpa') or 207000,
            pp_poisson_ratio=row.get('pp_poisson_ratio') or 0.3,
            pp_ctod_mm=row.get('pp_ctod_mm') or 0.254,
            pf_yield_mpa=row.get('pf_yield_mpa') or 529,
            pf_ultimate_mpa=row.get('pf_ultimate_mpa') or 691,
            pf_elastic_modulus_mpa=row.get('pf_elastic_modulus_mpa') or 207000,
            pf_poisson_ratio=row.get('pf_poisson_ratio') or 0.3,
            pf_ctod_mm=row.get('pf_ctod_mm') or 0.254,
            scf_pp_ktm=row.get('scf_pp_ktm') or 1.1,
            scf_pp_ktb=row.get('scf_pp_ktb') or 1.0,
            scf_pp_ksr=row.get('scf_pp_ksr') or 1.1,
            scf_pf_ktm=row.get('scf_pf_ktm') or 1.1,
            scf_pf_ktb=row.get('scf_pf_ktb') or 1.0,
            scf_pf_ksr=row.get('scf_pf_ksr') or 1.1,
            weld_attachment_length_mm=row.get('weld_attachment_length_mm') or 10.0,
            weld_hi_low_mm=row.get('weld_hi_low_mm') or 1.0,
            weld_wt_tolerance_percent=row.get('weld_wt_tolerance_percent') or 0.0,
            environment=row.get('environment') or 'MARINE',
            in_weld=bool(row.get('in_weld', 1)),
            cathodic_protection=row.get('cathodic_protection') or '-850',
            ref_membrane_ratio_pp=row.get('ref_membrane_ratio_pp') or 0.80,
            ref_membrane_ratio_pf=row.get('ref_membrane_ratio_pf') or 0.67,
            ref_bending_ratio=row.get('ref_bending_ratio') or 0.0,
            primary_membrane_mpa=row.get('primary_membrane_mpa'),
            primary_bending_mpa=row.get('primary_bending_mpa'),
            km_misalignment=row.get('km_misalignment'),
            paris_C1=row.get('paris_C1'),
            paris_m1=row.get('paris_m1'),
            paris_C2=row.get('paris_C2'),
            paris_m2=row.get('paris_m2'),
            paris_delta_K_th=row.get('paris_delta_K_th'),
            paris_delta_K_trans=row.get('paris_delta_K_trans'),
            n_blocks=row.get('n_blocks') or 1,
            n_increments=row.get('n_increments') or 100,
            max_years=row.get('max_years') or 60,
            bs7910_version=row.get('bs7910_version') or 2015,
            histogram_dataset_id=row.get('histogram_dataset_id'),
            histogram_snapshot_path=row.get('histogram_snapshot_path'),
            water_depth_ft=row.get('water_depth_ft') or 5000,
            weld_type=row.get('weld_type') or 'B',
            initial_a_mm=row.get('initial_a_mm') or 0.5,
            initial_2c_mm=row.get('initial_2c_mm') or 2.0,
            embedment_p_mm=row.get('embedment_p_mm') or 0,
            crack_location=row.get('crack_location') or 'EXT',
            zone=row.get('zone') or 'A',
            inputs_hash=row.get('inputs_hash'),
            last_analysis_id=row.get('last_analysis_id'),
            batch_id=row.get('batch_id'),
            batch_sort_order=row.get('batch_sort_order'),
            created_at=row.get('created_at') or '',
            updated_at=row.get('updated_at') or '',
            applied_preset_id=row.get('applied_preset_id'),
        )
    
    def get_geometry(self) -> PipeGeometry:
        return PipeGeometry(self.outer_diameter_mm, self.wall_thickness_mm)
    
    def get_material_pp(self) -> MaterialProperties:
        return MaterialProperties(
            yield_strength_mpa=self.pp_yield_mpa,
            ultimate_strength_mpa=self.pp_ultimate_mpa,
            elastic_modulus_mpa=self.pp_elastic_modulus_mpa,
            poisson_ratio=self.pp_poisson_ratio,
            ctod_mm=self.pp_ctod_mm,
        )
    
    def get_material_pf(self) -> MaterialProperties:
        return MaterialProperties(
            yield_strength_mpa=self.pf_yield_mpa,
            ultimate_strength_mpa=self.pf_ultimate_mpa,
            elastic_modulus_mpa=self.pf_elastic_modulus_mpa,
            poisson_ratio=self.pf_poisson_ratio,
            ctod_mm=self.pf_ctod_mm,
        )
    
    def get_material(self) -> MaterialProperties:
        """Get material for current weld type."""
        if self.weld_type == 'B':
            return self.get_material_pp()
        return self.get_material_pf()
    
    def get_scf_pp(self) -> SCFValues:
        return SCFValues(self.scf_pp_ktm, self.scf_pp_ktb, self.scf_pp_ksr)
    
    def get_scf_pf(self) -> SCFValues:
        return SCFValues(self.scf_pf_ktm, self.scf_pf_ktb, self.scf_pf_ksr)
    
    def get_scf(self) -> SCFValues:
        """Get SCF for current weld type."""
        if self.weld_type == 'B':
            return self.get_scf_pp()
        return self.get_scf_pf()
    
    def get_ref_membrane_ratio(self) -> float:
        """Get ref membrane ratio for current weld type."""
        if self.weld_type == 'B':
            return self.ref_membrane_ratio_pp
        return self.ref_membrane_ratio_pf
    
    def get_initial_crack(self) -> InitialCrack:
        return InitialCrack(
            depth_mm=self.initial_a_mm,
            half_length_mm=self.initial_2c_mm / 2,
            embedment_mm=self.embedment_p_mm,
        )
    
    def get_weld_geometry(self) -> WeldGeometry:
        return WeldGeometry(
            attachment_length_mm=self.weld_attachment_length_mm,
            hi_low_mm=self.weld_hi_low_mm,
            wt_tolerance_percent=self.weld_wt_tolerance_percent,
        )
    

    def get_loading(self) -> LoadingCondition:
        from engine.fatigue.fad_constants import PM0_FACTOR, DESIGN_YIELD_MPA, PB0_DEFAULT, KM_DEFAULT
        
        # User sees 555, we apply 0.8 factor
        base_pm0 = self.primary_membrane_mpa if self.primary_membrane_mpa is not None else DESIGN_YIELD_MPA
        
        return LoadingCondition(
            membrane_stress_mpa=PM0_FACTOR * base_pm0,  # 0.8 × 555 = 444
            bending_stress_mpa=self.primary_bending_mpa if self.primary_bending_mpa is not None else PB0_DEFAULT,
            ref_membrane_ratio_pp=self.ref_membrane_ratio_pp,
            ref_membrane_ratio_pf=self.ref_membrane_ratio_pf,
            ref_bending_ratio=self.ref_bending_ratio,
            km_misalignment=self.km_misalignment if self.km_misalignment is not None else KM_DEFAULT,
        )
    
    def get_analysis_control(self) -> AnalysisControl:
        return AnalysisControl(
            n_blocks=self.n_blocks,
            n_increments=self.n_increments,
            max_years=self.max_years,
            bs7910_version=BS7910Version(self.bs7910_version),
        )

    def get_paris_law(self) -> 'ParisLawParams':
        # Check if ANY paris field is non-NULL
        has_custom = any([
            self.paris_C1 is not None,
            self.paris_m1 is not None,
            self.paris_C2 is not None,
            self.paris_m2 is not None,
            self.paris_delta_K_th is not None,
            self.paris_delta_K_trans is not None,
        ])
        
        if has_custom:
            # Use custom values (fall back to derived for any NULL fields)
            
            
            environment = Environment.from_string(self.environment)
            cathodic = CathodicProtection.from_string(self.cathodic_protection) if self.cathodic_protection else None
            standard = ParisLawParams.from_environment(environment, bool(self.in_weld), cathodic)
            
            return ParisLawParams(
                C1=self.paris_C1 if self.paris_C1 is not None else standard.C1,
                m1=self.paris_m1 if self.paris_m1 is not None else standard.m1,
                C2=self.paris_C2 if self.paris_C2 is not None else standard.C2,
                m2=self.paris_m2 if self.paris_m2 is not None else standard.m2,
                delta_K_th=self.paris_delta_K_th if self.paris_delta_K_th is not None else standard.delta_K_th,
                delta_K_transition=self.paris_delta_K_trans if self.paris_delta_K_trans is not None else standard.delta_K_transition,
                environment=self.environment,
                in_weld=bool(self.in_weld),
                cathodic=self.cathodic_protection,
                is_custom=True,
            )
        
        # Derive from environment (standard behavior)
        environment = Environment.from_string(self.environment)
        cathodic = CathodicProtection.from_string(self.cathodic_protection) if self.cathodic_protection else None
        in_weld = bool(self.in_weld)
        
        return ParisLawParams.from_environment(environment, in_weld, cathodic)


@dataclass
class FatigueAnalysis:
    """Immutable calculation snapshot."""
    id: str
    session_id: str
    
    # Frozen inputs
    inputs_json: str
    inputs_hash: str
    
    # Results
    remaining_life_years: float
    failure_mode: str
    final_a_mm: float
    final_2c_mm: float
    stable_a_mm: float           
    stable_2c_mm: float         
    final_Lr: float
    final_Kr: float
    cycles_to_failure: int
    histogram_loops: int
    a_over_B: float
    a_over_2c: float
    kmat_mpa_sqrt_m: float
    
    # Chart data
    history_json: Optional[str]
    
    # Timing
    calculated_at: str
    calculation_time_seconds: float
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
    
    @classmethod
    def from_row(cls, row: Dict[str, Any]) -> 'FatigueAnalysis':
        return cls(
            id=row['id'],
            session_id=row['session_id'],
            inputs_json=row.get('inputs_json') or '{}',
            inputs_hash=row.get('inputs_hash') or '',
            remaining_life_years=row.get('remaining_life_years') or 0,
            failure_mode=row.get('failure_mode') or 'unknown',
            final_a_mm=row.get('final_a_mm') or 0,
            final_2c_mm=row.get('final_2c_mm') or 0,
            stable_a_mm=row.get('stable_a_mm') or 0,      
            stable_2c_mm=row.get('stable_2c_mm') or 0,    
            final_Lr=row.get('final_lr') or 0,  
            final_Kr=row.get('final_kr') or 0,
            cycles_to_failure=row.get('cycles_to_failure') or 0,
            histogram_loops=row.get('histogram_loops') or 0,
            a_over_B=row.get('a_over_B') or 0,
            a_over_2c=row.get('a_over_2c') or 0,
            kmat_mpa_sqrt_m=row.get('kmat_mpa_sqrt_m') or 0,
            history_json=row.get('history_json'),
            calculated_at=row.get('calculated_at') or '',
            calculation_time_seconds=row.get('calculation_time_seconds') or 0,
        )
    
    def get_inputs(self) -> Dict[str, Any]:
        try:
            return json.loads(self.inputs_json)
        except:
            return {}
    

    def get_history(self) -> Dict[str, List]:
        try:
            if not self.history_json:
                print("DEBUG: history_json is None/empty")
                return {}
            
            data = json.loads(self.history_json)
            print(f"DEBUG: history_json keys: {data.keys()}")
            print(f"DEBUG: history_json size: {len(self.history_json)} bytes")
            for k, v in data.items():
                if isinstance(v, list):
                    print(f"DEBUG: {k} has {len(v)} items")
            return data
        except Exception as e:
            print(f"DEBUG: history_json parse error: {e}")
            return {}


@dataclass
class SessionWithAnalysis:
    """Session with its latest analysis for UI display."""
    session: FatigueSession
    analysis: Optional[FatigueAnalysis]
    needs_recalc: bool
    
    @property
    def has_result(self) -> bool:
        return self.analysis is not None


# ===========================================================================
# SERVICE CLASS
# ===========================================================================

class FatigueService:
    """
    Main service for fatigue analysis operations.
    
    Supports:
    - Session CRUD (complete analysis case)
    - Analysis execution and storage
    - Recalc detection
    - Batch operations
    - History (keep last 3 analyses)
    """
    
    MAX_ANALYSES_PER_SESSION = 3
    
    def __init__(self, db: DatabaseCore, histogram_base_path: Optional[Path] = None,
                 snapshot_path: Optional[Path] = None):
        self._db = db
        self._histogram_loader = HistogramLoader(histogram_base_path)
        self._histogram_storage = HistogramStorage(snapshot_path)
        self._runner = FatigueRunner()
    

    def compute_inputs_hash(self, session: FatigueSession) -> str:
        """Compute hash of all inputs that affect calculation."""
        inputs = {
            'geometry': (
                session.outer_diameter_mm, 
                session.wall_thickness_mm,
            ),
            'material_pp': (
                session.pp_yield_mpa, 
                session.pp_ultimate_mpa, 
                session.pp_elastic_modulus_mpa, 
                session.pp_poisson_ratio,  # ADDED
                session.pp_ctod_mm,
            ),
            'material_pf': (
                session.pf_yield_mpa, 
                session.pf_ultimate_mpa,
                session.pf_elastic_modulus_mpa, 
                session.pf_poisson_ratio,  # ADDED
                session.pf_ctod_mm,
            ),
            'scf_pp': (
                session.scf_pp_ktm, 
                session.scf_pp_ktb, 
                session.scf_pp_ksr,
            ),
            'scf_pf': (
                session.scf_pf_ktm, 
                session.scf_pf_ktb, 
                session.scf_pf_ksr,
            ),
            'weld': (
                session.weld_attachment_length_mm, 
                session.weld_hi_low_mm,
                session.weld_wt_tolerance_percent,  # ADDED
            ),
            'env': (
                session.environment, 
                session.in_weld, 
                session.cathodic_protection,
            ),
            'loading': (
                session.ref_membrane_ratio_pp, 
                session.ref_membrane_ratio_pf,
                session.ref_bending_ratio, 
                session.primary_membrane_mpa,
                session.primary_bending_mpa, 
                session.km_misalignment,
            ),
            'control': (
                session.n_blocks, 
                session.n_increments, 
                session.max_years,
                session.bs7910_version,
            ),
            'histogram': (
                session.histogram_dataset_id, 
                session.water_depth_ft,
            ),
            'crack': (
                session.weld_type, 
                session.initial_a_mm, 
                session.initial_2c_mm,
                session.embedment_p_mm, 
                session.crack_location, 
                session.zone,
            ),
            'paris': (  # ADDED entire section
                session.paris_C1,
                session.paris_m1,
                session.paris_C2,
                session.paris_m2,
                session.paris_delta_K_th,
                session.paris_delta_K_trans,
            ),
        }
        hash_str = json.dumps(inputs, sort_keys=True)
        return hashlib.md5(hash_str.encode()).hexdigest()[:16]
    

    def create_session(
        self,
        name: str,
        batch_id: Optional[str] = None,
        batch_sort_order: Optional[int] = None,
        **kwargs
    ) -> str:
        """Create a new fatigue session with default values."""
        session_id = str(uuid.uuid4())
        
        # Default values
        defaults = {
            'outer_diameter_mm': 546.1,
            'wall_thickness_mm': 25.4,
            'pp_yield_mpa': 555,
            'pp_ultimate_mpa': 625,
            'pp_elastic_modulus_mpa': 207000,
            'pp_poisson_ratio': 0.3,
            'pp_ctod_mm': 0.254,
            'pf_yield_mpa': 529,
            'pf_ultimate_mpa': 691,
            'pf_elastic_modulus_mpa': 207000,
            'pf_poisson_ratio': 0.3,
            'pf_ctod_mm': 0.254,
            'scf_pp_ktm': 1.1,
            'scf_pp_ktb': 1.0,
            'scf_pp_ksr': 1.1,
            'scf_pf_ktm': 1.1,
            'scf_pf_ktb': 1.0,
            'scf_pf_ksr': 1.1,
            'weld_attachment_length_mm': 10.0,
            'weld_hi_low_mm': 1.0,
            'weld_wt_tolerance_percent': 0.0,
            'environment': 'MARINE',
            'in_weld': 1,
            'cathodic_protection': '-850',
            'ref_membrane_ratio_pp': 0.80,
            'ref_membrane_ratio_pf': 0.67,
            'ref_bending_ratio': 0.0,
            'primary_membrane_mpa': None,      # ADDED
            'primary_bending_mpa': None,       # ADDED
            'km_misalignment': None,           # ADDED
            'paris_C1': None,                  # ADDED
            'paris_m1': None,                  # ADDED
            'paris_C2': None,                  # ADDED
            'paris_m2': None,                  # ADDED
            'paris_delta_K_th': None,          # ADDED
            'paris_delta_K_trans': None,       # ADDED
            'n_blocks': 1,
            'n_increments': 1,
            'max_years': 60,
            'bs7910_version': 2015,
            'water_depth_ft': 5000,
            'weld_type': 'B',
            'initial_a_mm': 0.5,
            'initial_2c_mm': 2.0,
            'embedment_p_mm': 0,
            'crack_location': 'EXT',
            'zone': 'A',
            'applied_preset_id': None,         # ADDED
        }
        
        # Override with provided kwargs
        defaults.update(kwargs)
        
        with self._db.get_connection() as conn:
            conn.execute("""
                INSERT INTO fatigue_sessions (
                    id, name,
                    outer_diameter_mm, wall_thickness_mm,
                    pp_yield_mpa, pp_ultimate_mpa, pp_elastic_modulus_mpa, pp_poisson_ratio, pp_ctod_mm,
                    pf_yield_mpa, pf_ultimate_mpa, pf_elastic_modulus_mpa, pf_poisson_ratio, pf_ctod_mm,
                    scf_pp_ktm, scf_pp_ktb, scf_pp_ksr,
                    scf_pf_ktm, scf_pf_ktb, scf_pf_ksr,
                    weld_attachment_length_mm, weld_hi_low_mm, weld_wt_tolerance_percent,
                    environment, in_weld, cathodic_protection,
                    ref_membrane_ratio_pp, ref_membrane_ratio_pf, ref_bending_ratio,
                    primary_membrane_mpa, primary_bending_mpa, km_misalignment,
                    paris_C1, paris_m1, paris_C2, paris_m2, paris_delta_K_th, paris_delta_K_trans,
                    n_blocks, n_increments, max_years, bs7910_version,
                    water_depth_ft, histogram_dataset_id,
                    weld_type, initial_a_mm, initial_2c_mm, embedment_p_mm, crack_location, zone,
                    batch_id, batch_sort_order, applied_preset_id
                ) VALUES (
                    ?, ?,
                    ?, ?,
                    ?, ?, ?, ?, ?,
                    ?, ?, ?, ?, ?,
                    ?, ?, ?,
                    ?, ?, ?,
                    ?, ?, ?,
                    ?, ?, ?,
                    ?, ?, ?,
                    ?, ?, ?,
                    ?, ?, ?, ?, ?, ?,
                    ?, ?, ?, ?,
                    ?, ?,
                    ?, ?, ?, ?, ?, ?,
                    ?, ?, ?
                )
            """, (
                session_id, name,
                defaults['outer_diameter_mm'], defaults['wall_thickness_mm'],
                defaults['pp_yield_mpa'], defaults['pp_ultimate_mpa'], 
                defaults['pp_elastic_modulus_mpa'], defaults['pp_poisson_ratio'], defaults['pp_ctod_mm'],
                defaults['pf_yield_mpa'], defaults['pf_ultimate_mpa'],
                defaults['pf_elastic_modulus_mpa'], defaults['pf_poisson_ratio'], defaults['pf_ctod_mm'],
                defaults['scf_pp_ktm'], defaults['scf_pp_ktb'], defaults['scf_pp_ksr'],
                defaults['scf_pf_ktm'], defaults['scf_pf_ktb'], defaults['scf_pf_ksr'],
                defaults['weld_attachment_length_mm'], defaults['weld_hi_low_mm'], defaults['weld_wt_tolerance_percent'],
                defaults['environment'], defaults['in_weld'], defaults['cathodic_protection'],
                defaults['ref_membrane_ratio_pp'], defaults['ref_membrane_ratio_pf'], defaults['ref_bending_ratio'],
                defaults['primary_membrane_mpa'], defaults['primary_bending_mpa'], defaults['km_misalignment'],
                defaults['paris_C1'], defaults['paris_m1'], defaults['paris_C2'], 
                defaults['paris_m2'], defaults['paris_delta_K_th'], defaults['paris_delta_K_trans'],
                defaults['n_blocks'], defaults['n_increments'], defaults['max_years'], defaults['bs7910_version'],
                defaults['water_depth_ft'], defaults.get('histogram_dataset_id'),
                defaults['weld_type'], defaults['initial_a_mm'], defaults['initial_2c_mm'],
                defaults['embedment_p_mm'], defaults['crack_location'], defaults['zone'],
                batch_id, batch_sort_order, defaults['applied_preset_id'],
            ))
        
        # ADDED: Compute initial inputs_hash
        session = self.get_session(session_id)
        if session:
            inputs_hash = self.compute_inputs_hash(session)
            with self._db.get_connection() as conn:
                conn.execute(
                    "UPDATE fatigue_sessions SET inputs_hash = ? WHERE id = ?",
                    (inputs_hash, session_id)
                )
        
        logger.info(f"Created fatigue session: {session_id} ({name})")
        return session_id
    
    def get_session(self, session_id: str) -> Optional[FatigueSession]:
        """Get session by ID."""
        with self._db.get_connection() as conn:
            cursor = conn.execute(
                "SELECT * FROM fatigue_sessions WHERE id = ?",
                (session_id,)
            )
            row = cursor.fetchone()
            if row is None:
                return None
            return FatigueSession.from_row(dict(row))
    
    def update_session(self, session_id: str, **kwargs) -> None:
        """
        Update session fields.
        
        Automatically recomputes inputs_hash.
        """
        if not kwargs:
            return
        
        # Build SET clause
        set_parts = []
        values = []
        for key, value in kwargs.items():
            set_parts.append(f"{key} = ?")
            values.append(value)
        
        # Add updated_at
        set_parts.append("updated_at = CURRENT_TIMESTAMP")
        
        values.append(session_id)
        
        with self._db.get_connection() as conn:
            conn.execute(f"""
                UPDATE fatigue_sessions 
                SET {', '.join(set_parts)}
                WHERE id = ?
            """, values)
        
        # Recompute inputs_hash
        session = self.get_session(session_id)
        if session:
            new_hash = self.compute_inputs_hash(session)
            with self._db.get_connection() as conn:
                conn.execute("""
                    UPDATE fatigue_sessions SET inputs_hash = ? WHERE id = ?
                """, (new_hash, session_id))
    
    def delete_session(self, session_id: str) -> None:
        """Delete session and all its analyses."""
        with self._db.get_connection() as conn:
            # Delete analyses first
            conn.execute("DELETE FROM fatigue_analyses WHERE session_id = ?", (session_id,))
            conn.execute("DELETE FROM fatigue_sessions WHERE id = ?", (session_id,))
        logger.info(f"Deleted fatigue session: {session_id}")
    
    def list_sessions(self, batch_id: Optional[str] = None) -> List[FatigueSession]:
        """List sessions, optionally filtered by batch."""
        with self._db.get_connection() as conn:
            if batch_id:
                cursor = conn.execute("""
                    SELECT * FROM fatigue_sessions 
                    WHERE batch_id = ?
                    ORDER BY batch_sort_order, created_at
                """, (batch_id,))
            else:
                cursor = conn.execute("""
                    SELECT * FROM fatigue_sessions 
                    WHERE batch_id IS NULL
                    ORDER BY updated_at DESC
                """)
            return [FatigueSession.from_row(dict(row)) for row in cursor.fetchall()]
    
    
    def run_analysis(
        self,
        session_id: str,
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> FatigueAnalysis:
        """
        Run calculation for a session.
        
        Delegates to FatigueRunner, then stores result.
        """
        session = self.get_session(session_id)
        if session is None:
            raise ValueError(f"Session not found: {session_id}")
        
        if progress_callback:
            progress_callback(0.05, "Loading histogram...")
        histogram = self.resolve_histogram(session)

        # Run calculation via runner
        result = self._runner.run(session, histogram, progress_callback)
        
        # Store and return
        return self._store_analysis(session_id, session, result)
    
    def _store_analysis(
        self,
        session_id: str,
        session: FatigueSession,
        result: CrackGrowthResult
    ) -> FatigueAnalysis:
        """Store calculation result as analysis record."""
        analysis_id = str(uuid.uuid4())
        inputs_hash = self.compute_inputs_hash(session)
        
        # Build history JSON
        history_json = None
        if result.history and len(result.history) > 0:
            history_json = json.dumps({
                'years': result.history.years.tolist(),
                'a_mm': result.history.depths.tolist(),
                'two_c_mm': result.history.lengths.tolist(),
                'Lr': result.history.Lr_values.tolist(),
                'Kr': result.history.Kr_values.tolist(),
                'Lr_dyn': result.history.Lr_dyn_values.tolist(),   # ADD
                'Kr_dyn': result.history.Kr_dyn_values.tolist(),   # ADD
                'delta_K': result.history.delta_K_values.tolist(),
                'fad_curve_Lr': result.history.fad_curve_Lr,       # ADD
                'fad_curve_Kr': result.history.fad_curve_Kr,       
            })
        
        # Build inputs snapshot
        inputs_json = json.dumps(self._session_to_inputs_dict(session))
        
        with self._db.get_connection() as conn:
            conn.execute("""
                INSERT INTO fatigue_analyses (
                    id, session_id, inputs_json, inputs_hash,
                    remaining_life_years, failure_mode,
                    final_a_mm, final_2c_mm, stable_a_mm, stable_2c_mm, 
                    final_lr, final_kr,
                    cycles_to_failure, histogram_loops,
                    a_over_B, a_over_2c, kmat_mpa_sqrt_m,
                    history_json, calculation_time_seconds
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                analysis_id, session_id, inputs_json, inputs_hash,
                result.remaining_life_years, result.failure_mode.value,
                result.final_a_mm, result.final_2c_mm,
                result.stable_a_mm, result.stable_2c_mm, 
                result.final_Lr, result.final_Kr,
                result.cycles_to_failure, result.histogram_loops,
                result.a_over_B, result.a_over_2c, result.kmat_mpa_sqrt_m,
                history_json, result.calculation_time_seconds,
            ))
            
            # Update session
            conn.execute("""
                UPDATE fatigue_sessions 
                SET last_analysis_id = ?, inputs_hash = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (analysis_id, inputs_hash, session_id))
        
        # Cleanup old analyses
        self._cleanup_old_analyses(session_id)
        
        logger.info(f"Stored analysis {analysis_id}: {result.remaining_life_years:.1f} years")
        
        return self.get_analysis(analysis_id)
    
    def _session_to_inputs_dict(self, session: FatigueSession) -> Dict[str, Any]:
        """Convert session to inputs dictionary for snapshot."""
        return {
            'geometry': {
                'outer_diameter_mm': session.outer_diameter_mm,
                'wall_thickness_mm': session.wall_thickness_mm,
            },
            'material_pp': {
                'yield_mpa': session.pp_yield_mpa,
                'ultimate_mpa': session.pp_ultimate_mpa,
                'elastic_modulus_mpa': session.pp_elastic_modulus_mpa,
                'poisson_ratio': session.pp_poisson_ratio,
                'ctod_mm': session.pp_ctod_mm,
            },
            'material_pf': {
                'yield_mpa': session.pf_yield_mpa,
                'ultimate_mpa': session.pf_ultimate_mpa,
                'elastic_modulus_mpa': session.pf_elastic_modulus_mpa,
                'poisson_ratio': session.pf_poisson_ratio,
                'ctod_mm': session.pf_ctod_mm,
            },
            'scf_pp': {
                'ktm': session.scf_pp_ktm,
                'ktb': session.scf_pp_ktb,
                'ksr': session.scf_pp_ksr,
            },
            'scf_pf': {
                'ktm': session.scf_pf_ktm,
                'ktb': session.scf_pf_ktb,
                'ksr': session.scf_pf_ksr,
            },
            'weld_geometry': {
                'attachment_length_mm': session.weld_attachment_length_mm,
                'hi_low_mm': session.weld_hi_low_mm,
                'wt_tolerance_percent': session.weld_wt_tolerance_percent,
            },
            'environment': {
                'environment': session.environment,
                'in_weld': session.in_weld,
                'cathodic_protection': session.cathodic_protection,
            },
            'loading': {
                'ref_membrane_ratio_pp': session.ref_membrane_ratio_pp,
                'ref_membrane_ratio_pf': session.ref_membrane_ratio_pf,
                'ref_bending_ratio': session.ref_bending_ratio,
                'primary_membrane_mpa': session.primary_membrane_mpa,
                'primary_bending_mpa': session.primary_bending_mpa,
                'km_misalignment': session.km_misalignment,
            },
            'control': {
                'n_blocks': session.n_blocks,
                'n_increments': session.n_increments,
                'max_years': session.max_years,
                'bs7910_version': session.bs7910_version,
            },
            'histogram': {
                'dataset_id': session.histogram_dataset_id,
                'water_depth_ft': session.water_depth_ft,
            },
            'crack': {
                'weld_type': session.weld_type,
                'initial_a_mm': session.initial_a_mm,
                'initial_2c_mm': session.initial_2c_mm,
                'embedment_p_mm': session.embedment_p_mm,
                'crack_location': session.crack_location,
                'zone': session.zone,
            },
            'paris': {  # ADDED entire section
                'C1': session.paris_C1,
                'm1': session.paris_m1,
                'C2': session.paris_C2,
                'm2': session.paris_m2,
                'delta_K_th': session.paris_delta_K_th,
                'delta_K_trans': session.paris_delta_K_trans,
            },
        }
    
    def get_analysis(self, analysis_id: str) -> Optional[FatigueAnalysis]:
        """Get analysis by ID."""
        with self._db.get_connection() as conn:
            cursor = conn.execute(
                "SELECT * FROM fatigue_analyses WHERE id = ?",
                (analysis_id,)
            )
            row = cursor.fetchone()
            if row is None:
                return None
            return FatigueAnalysis.from_row(dict(row))
    
    def get_session_analyses(
        self, 
        session_id: str, 
        limit: int = 3
    ) -> List[FatigueAnalysis]:
        """Get analyses for a session, newest first."""
        with self._db.get_connection() as conn:
            cursor = conn.execute("""
                SELECT * FROM fatigue_analyses 
                WHERE session_id = ?
                ORDER BY calculated_at DESC
                LIMIT ?
            """, (session_id, limit))
            return [FatigueAnalysis.from_row(dict(row)) for row in cursor.fetchall()]
    
    def _cleanup_old_analyses(self, session_id: str) -> int:
        """Keep only the most recent N analyses for a session."""
        with self._db.get_connection() as conn:
            # Get IDs to keep
            cursor = conn.execute("""
                SELECT id FROM fatigue_analyses 
                WHERE session_id = ?
                ORDER BY calculated_at DESC
                LIMIT ?
            """, (session_id, self.MAX_ANALYSES_PER_SESSION))
            keep_ids = [row[0] for row in cursor.fetchall()]
            
            if not keep_ids:
                return 0
            
            # Delete older ones
            placeholders = ','.join(['?'] * len(keep_ids))
            cursor = conn.execute(f"""
                DELETE FROM fatigue_analyses 
                WHERE session_id = ? AND id NOT IN ({placeholders})
            """, [session_id] + keep_ids)
            
            deleted = cursor.rowcount
            if deleted > 0:
                logger.info(f"Cleaned up {deleted} old analyses for session {session_id}")
            return deleted
    
    # =======================================================================
    # RECALC DETECTION
    # =======================================================================
    
    def needs_recalculation(self, session_id: str) -> bool:
        """Check if session inputs have changed since last calculation."""
        session = self.get_session(session_id)
        if session is None:
            return False
        
        if session.last_analysis_id is None:
            return True  # Never calculated
        
        analysis = self.get_analysis(session.last_analysis_id)
        if analysis is None:
            return True  # Analysis deleted?
        
        # Compare hashes
        current_hash = self.compute_inputs_hash(session)
        return current_hash != analysis.inputs_hash
    
    def get_session_with_analysis(self, session_id: str) -> Optional[SessionWithAnalysis]:
        """Get session with its latest analysis and recalc status."""
        session = self.get_session(session_id)
        if session is None:
            return None
        
        analysis = None
        if session.last_analysis_id:
            analysis = self.get_analysis(session.last_analysis_id)
        
        needs_recalc = self.needs_recalculation(session_id)
        
        return SessionWithAnalysis(
            session=session,
            analysis=analysis,
            needs_recalc=needs_recalc,
        )
    
    # =======================================================================
    # BATCH OPERATIONS
    # =======================================================================
    
    def create_batch(
        self, 
        name: str, 
        description: Optional[str] = None,
        default_config: Optional[Dict[str, Any]] = None
    ) -> str:
        """Create a new batch session."""
        batch_id = str(uuid.uuid4())
        
        with self._db.get_connection() as conn:
            conn.execute("""
                INSERT INTO fatigue_batch_sessions (id, name, description, default_config_json)
                VALUES (?, ?, ?, ?)
            """, (batch_id, name, description, json.dumps(default_config) if default_config else None))
            
        
        logger.info(f"Created fatigue batch: {batch_id} ({name})")
        return batch_id
    
    def get_batch(self, batch_id: str) -> Optional[Dict[str, Any]]:
        """Get batch by ID."""
        with self._db.get_connection() as conn:
            cursor = conn.execute(
                "SELECT * FROM fatigue_batch_sessions WHERE id = ?",
                (batch_id,)
            )
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def list_batches(self) -> List[Dict[str, Any]]:
        """List all batches."""
        with self._db.get_connection() as conn:
            cursor = conn.execute("""
                SELECT * FROM fatigue_batch_sessions 
                ORDER BY updated_at DESC
            """)
            return [dict(row) for row in cursor.fetchall()]
    
    def add_session_to_batch(self, batch_id: str, session_id: str) -> None:
        """Add an existing session to a batch."""
        with self._db.get_connection() as conn:
            # Get next sort order
            cursor = conn.execute("""
                SELECT MAX(batch_sort_order) FROM fatigue_sessions WHERE batch_id = ?
            """, (batch_id,))
            max_order = cursor.fetchone()[0] or 0
            
            conn.execute("""
                UPDATE fatigue_sessions 
                SET batch_id = ?, batch_sort_order = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (batch_id, max_order + 1, session_id))
            
            # Update batch stats
            self._update_batch_stats(batch_id)
    
    def remove_session_from_batch(self, session_id: str) -> None:
        """Remove a session from its batch (keeps session as standalone)."""
        with self._db.get_connection() as conn:
            # Get current batch
            cursor = conn.execute(
                "SELECT batch_id FROM fatigue_sessions WHERE id = ?",
                (session_id,)
            )
            row = cursor.fetchone()
            batch_id = row[0] if row else None
            
            conn.execute("""
                UPDATE fatigue_sessions 
                SET batch_id = NULL, batch_sort_order = NULL, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (session_id,))
            
            if batch_id:
                self._update_batch_stats(batch_id)
    
    def get_batch_sessions(self, batch_id: str) -> List[SessionWithAnalysis]:
        """Get all sessions in a batch with their analysis status."""
        sessions = self.list_sessions(batch_id=batch_id)
        results = []
        for session in sessions:
            analysis = None
            if session.last_analysis_id:
                analysis = self.get_analysis(session.last_analysis_id)
            
            needs_recalc = True
            if analysis:
                current_hash = self.compute_inputs_hash(session)
                needs_recalc = current_hash != analysis.inputs_hash
            
            results.append(SessionWithAnalysis(
                session=session,
                analysis=analysis,
                needs_recalc=needs_recalc,
            ))
        
        return results
    
    def run_batch(
        self,
        batch_id: str,
        progress_callback: Optional[Callable[[int, int, str], None]] = None
    ) -> Dict[str, Any]:
        """
        Run all pending/changed sessions in a batch.
        
        Returns summary of results.
        """
        sessions = self.get_batch_sessions(batch_id)
        
        total = len(sessions)
        completed = 0
        failed = 0
        results = []
        
        for i, item in enumerate(sessions):
            if progress_callback:
                progress_callback(i, total, item.session.name)
            
            # Skip if already calculated and unchanged
            if item.analysis and not item.needs_recalc:
                completed += 1
                results.append({
                    'session_id': item.session.id,
                    'name': item.session.name,
                    'status': 'skipped',
                    'life': item.analysis.remaining_life_years,
                })
                continue
            
            try:
                analysis = self.run_analysis(item.session.id)
                completed += 1
                results.append({
                    'session_id': item.session.id,
                    'name': item.session.name,
                    'status': 'complete',
                    'life': analysis.remaining_life_years,
                })
            except Exception as e:
                failed += 1
                logger.error(f"Batch analysis failed for {item.session.name}: {e}")
                results.append({
                    'session_id': item.session.id,
                    'name': item.session.name,
                    'status': 'error',
                    'error': str(e),
                })
        
        # Update batch stats
        self._update_batch_stats(batch_id)
        
        return {
            'total': total,
            'completed': completed,
            'failed': failed,
            'results': results,
        }
    
    def _update_batch_stats(self, batch_id: str) -> None:
        """Update batch statistics from session data."""
        with self._db.get_connection() as conn:
            cursor = conn.execute("""
                SELECT 
                    COUNT(*) as total,
                    SUM(CASE WHEN last_analysis_id IS NOT NULL THEN 1 ELSE 0 END) as completed
                FROM fatigue_sessions 
                WHERE batch_id = ?
            """, (batch_id,))
            row = cursor.fetchone()
            
            conn.execute("""
                UPDATE fatigue_batch_sessions 
                SET total_items = ?, completed_items = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (row[0], row[1], batch_id))
    
    def delete_batch(self, batch_id: str, delete_sessions: bool = False) -> None:
        """
        Delete a batch.
        
        Args:
            batch_id: Batch to delete
            delete_sessions: If True, also delete all sessions. If False, sessions become standalone.
        """
        with self._db.get_connection() as conn:
            if delete_sessions:
                # Delete analyses for sessions in batch
                conn.execute("""
                    DELETE FROM fatigue_analyses 
                    WHERE session_id IN (SELECT id FROM fatigue_sessions WHERE batch_id = ?)
                """, (batch_id,))
                conn.execute("""
                    DELETE FROM fatigue_sessions WHERE batch_id = ?
                """, (batch_id,))
            else:
                conn.execute("""
                    UPDATE fatigue_sessions 
                    SET batch_id = NULL, batch_sort_order = NULL
                    WHERE batch_id = ?
                """, (batch_id,))
            
            conn.execute("""
                DELETE FROM fatigue_batch_sessions WHERE id = ?
            """, (batch_id,))
        
        logger.info(f"Deleted fatigue batch: {batch_id}")
    
    # =======================================================================
    # IMPORT FROM EXCEL
    # =======================================================================
    
    def import_sessions_from_excel(
        self,
        batch_id: str,
        filepath: Path,
        default_config: Optional[Dict[str, Any]] = None
    ) -> Tuple[int, int, List[str]]:
        """
        Import sessions from Excel file into a batch.
        
        Excel should have columns: Joint, Weld, a(mm), 2c(mm), Location, Zone
        
        Returns: (imported_count, error_count, error_messages)
        """
        from .joint_loader import JointLoader
        
        loader = JointLoader()
        result = loader.load_from_file(filepath)
        
        imported = 0
        errors = []
        
        # Get max sort order
        with self._db.get_connection() as conn:
            cursor = conn.execute("""
                SELECT MAX(batch_sort_order) FROM fatigue_sessions WHERE batch_id = ?
            """, (batch_id,))
            sort_order = (cursor.fetchone()[0] or 0) + 1
        
        # Get default config from batch if not provided
        if default_config is None:
            batch = self.get_batch(batch_id)
            if batch and batch.get('default_config_json'):
                default_config = json.loads(batch['default_config_json'])
        
        default_config = default_config or {}
        
        for joint in result.valid_joints:
            try:
                session_id = self.create_session(
                    name=joint.joint_id,
                    batch_id=batch_id,
                    batch_sort_order=sort_order,
                    weld_type=joint.weld_type.value,
                    initial_a_mm=joint.initial_crack.depth_mm,
                    initial_2c_mm=joint.initial_crack.half_length_mm * 2,
                    embedment_p_mm=joint.initial_crack.embedment_mm,
                    crack_location=joint.crack_location.value,
                    zone=joint.zone.value,
                    **default_config,
                )
                imported += 1
                sort_order += 1
            except Exception as e:
                errors.append(f"Joint {joint.joint_id}: {e}")
        
        # Add invalid row errors
        for row_num, error, _ in result.invalid_rows:
            errors.append(f"Row {row_num}: {error}")
        
        # Update batch stats
        self._update_batch_stats(batch_id)
        
        return imported, len(errors), errors
    
    # =======================================================================
    # HISTOGRAM MANAGEMENT
    # =======================================================================
    
    def snapshot_histogram(
        self,
        session_id: str,
        histogram: FatigueHistogram,
        source_path: str,
        water_depth_ft: float,
        zone: Zone,
    ) -> str:
        """Create histogram snapshot for session."""
        snapshot_path = self._histogram_storage.snapshot_from_loaded_histogram(
            session_id=session_id,
            histogram=histogram,
            source_path=source_path,
            water_depth_ft=water_depth_ft,
            zone=zone,
        )
        
        self.update_session(session_id, histogram_snapshot_path=snapshot_path)
        return snapshot_path
    
    def resolve_histogram(self, session: FatigueSession) -> FatigueHistogram:
        """
        The stress histogram an assessment of this session uses.

        The session's snapshot when it was taken for the session's current
        source, depth and zone; otherwise the histogram is loaded from the
        source and a new snapshot taken. Raises HistogramUnavailable when
        neither works - there is no default histogram (ADR 0003).
        """
        zone = Zone.from_string(session.zone)
        source = session.histogram_dataset_id
        histogram = self._histogram_storage.load_matching(session.id, source, session.water_depth_ft, zone)
        if histogram is not None:
            return histogram
        if not source:
            raise HistogramUnavailable(f'{session.name or session.id}: no stress histogram has been chosen')
        try:
            histogram = self._histogram_loader.load_histogram(
                depth_ft=int(session.water_depth_ft), zone=zone, dataset_path=Path(source)
            )
        except Exception as e:
            raise HistogramUnavailable(
                f'{session.name or session.id}: stress histogram for zone {zone.name}, '
                f'{int(session.water_depth_ft)} ft could not be loaded from {source} ({e})'
            ) from e
        self.snapshot_histogram(session.id, histogram, source, session.water_depth_ft, zone)
        return histogram

    def has_histogram_snapshot(self, session_id: str) -> bool:
        """Check if session has histogram snapshot."""
        session = self.get_session(session_id)
        return session is not None and session.histogram_snapshot_path is not None
    
   
    def list_sessions_with_status(self, batch_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        List sessions with computed status and result summary.
        
        Args:
            batch_id: If provided, only sessions in that batch.
                    If None, ALL sessions (including those in batches).
        """
        with self._db.get_connection() as conn:
            if batch_id:
                # Sessions for a specific batch
                cursor = conn.execute("""
                    SELECT 
                        s.*,
                        a.remaining_life_years,
                        a.failure_mode,
                        a.final_a_mm,
                        a.final_2c_mm,
                        a.inputs_hash as analysis_inputs_hash,
                        b.name as batch_name,
                        CASE 
                            WHEN s.last_analysis_id IS NULL THEN 'pending'
                            WHEN a.id IS NULL THEN 'pending'
                            WHEN s.inputs_hash IS NULL THEN 'pending'
                            WHEN s.inputs_hash != a.inputs_hash THEN 'stale'
                            ELSE 'complete'
                        END as status
                    FROM fatigue_sessions s
                    LEFT JOIN fatigue_analyses a ON s.last_analysis_id = a.id
                    LEFT JOIN fatigue_batch_sessions b ON s.batch_id = b.id
                    WHERE s.batch_id = ?
                    ORDER BY s.batch_sort_order, s.created_at
                """, (batch_id,))
            else:
                # ALL sessions (including those in batches)
                cursor = conn.execute("""
                    SELECT 
                        s.*,
                        a.remaining_life_years,
                        a.failure_mode,
                        a.final_a_mm,
                        a.final_2c_mm,
                        a.inputs_hash as analysis_inputs_hash,
                        b.name as batch_name,
                        CASE 
                            WHEN s.last_analysis_id IS NULL THEN 'pending'
                            WHEN a.id IS NULL THEN 'pending'
                            WHEN s.inputs_hash IS NULL THEN 'complete'
                            WHEN s.inputs_hash != a.inputs_hash THEN 'stale'
                            ELSE 'complete'
                        END as status
                    FROM fatigue_sessions s
                    LEFT JOIN fatigue_analyses a ON s.last_analysis_id = a.id
                    LEFT JOIN fatigue_batch_sessions b ON s.batch_id = b.id
                    ORDER BY s.updated_at DESC
                """)
            
            return [dict(row) for row in cursor.fetchall()]
    
        
    def list_batches_with_status(self) -> List[Dict[str, Any]]:
        """
        List batches with computed session counts.
        """
        with self._db.get_connection() as conn:
            cursor = conn.execute("""
                SELECT 
                    b.id,
                    b.name,
                    b.description,
                    b.created_at,
                    b.updated_at,
                    COUNT(s.id) as total_items,
                    SUM(CASE 
                        WHEN s.last_analysis_id IS NOT NULL AND s.inputs_hash = a.inputs_hash 
                        THEN 1 ELSE 0 
                    END) as completed_items
                FROM fatigue_batch_sessions b
                LEFT JOIN fatigue_sessions s ON s.batch_id = b.id
                LEFT JOIN fatigue_analyses a ON a.id = s.last_analysis_id
                GROUP BY b.id
                ORDER BY b.updated_at DESC
            """)
            
            results = [dict(row) for row in cursor.fetchall()]
            
            
            return results
        
    
    def get_preset(self, preset_id: str) -> Optional[Dict[str, Any]]:
        """
        Get preset by ID.
        
        Returns:
            Dict with full preset data (id, name, config_json, etc.),
            or None if preset not found or deleted.
            
        Note:
            Returns raw dict from database, config_json is still a string.
            Use get_preset_config() for parsed config.
        """
        if not preset_id:
            return None
            
        with self._db.get_connection() as conn:
            cursor = conn.execute(
                "SELECT * FROM fatigue_presets WHERE id = ?",
                (preset_id,)
            )
            row = cursor.fetchone()
            if row:
                return dict(row)
        return None
    
    def get_preset_config(self, preset_id: str) -> Optional[Dict[str, Any]]:
        """
        Get preset config as parsed dictionary.
        
        This is the main method for getting preset values for comparison.
        
        Returns:
            Parsed config_json dict with all preset field values,
            or None if preset not found.
            
        Example:
            >>> config = service.get_preset_config("preset-123")
            >>> if config:
            ...     print(f"Yield: {config.get('pp_yield_mpa')}")
        """
        preset = self.get_preset(preset_id)
        if not preset:
            return None
        
        try:
            config_json = preset.get('config_json', '{}')
            return json.loads(config_json)
        except (json.JSONDecodeError, TypeError) as e:
            logger.warning(f"Failed to parse preset config for {preset_id}: {e}")
            return {}
    
    def apply_preset_to_session(
        self, 
        session_id: str, 
        preset_id: str,
        track_reference: bool = True
    ) -> bool:
        """
        Apply preset configuration to a single session.
        
        This copies all preset values to the session and optionally
        sets the applied_preset_id for tracking.
        
        Args:
            session_id: Target session ID
            preset_id: Preset to apply
            track_reference: If True, set applied_preset_id for "Modified" tracking
            
        Returns:
            True if successful, False if preset not found or invalid
            
        Example:
            >>> success = service.apply_preset_to_session(
            ...     "session-123", 
            ...     "preset-marine-850",
            ...     track_reference=True
            ... )
        """
        preset = self.get_preset(preset_id)
        if not preset:
            logger.warning(f"Preset not found: {preset_id}")
            return False
        
        try:
            config = json.loads(preset.get('config_json', '{}'))
        except (json.JSONDecodeError, TypeError) as e:
            logger.error(f"Invalid preset config for {preset_id}: {e}")
            return False
        
        # Track preset reference if requested
        if track_reference:
            config['applied_preset_id'] = preset_id
        
        # Apply all config fields to session
        # This uses existing update_session() which handles hash recomputation
        self.update_session(session_id, **config)
        
        logger.info(f"Applied preset '{preset.get('name')}' to session {session_id}")
        return True
    
    def apply_preset_to_sessions(
        self, 
        session_ids: List[str], 
        preset_id: str,
        track_reference: bool = True
    ) -> int:
        """
        Apply preset to multiple sessions (bulk operation).
        
        Used for "Apply to Selected" and "Apply to All" in batch mode.
        
        Args:
            session_ids: List of session IDs to update
            preset_id: Preset to apply
            track_reference: If True, set applied_preset_id for tracking
            
        Returns:
            Number of sessions successfully updated
            
        Example:
            >>> selected_ids = ["sess-1", "sess-2", "sess-3"]
            >>> count = service.apply_preset_to_sessions(
            ...     selected_ids,
            ...     "preset-marine-850"
            ... )
            >>> print(f"Updated {count} sessions")
        """
        if not session_ids:
            return 0
            
        preset = self.get_preset(preset_id)
        if not preset:
            logger.warning(f"Preset not found: {preset_id}")
            return 0
        
        try:
            config = json.loads(preset.get('config_json', '{}'))
        except (json.JSONDecodeError, TypeError) as e:
            logger.error(f"Invalid preset config for {preset_id}: {e}")
            return 0
        
        # Track preset reference if requested
        if track_reference:
            config['applied_preset_id'] = preset_id
        
        count = 0
        for session_id in session_ids:
            try:
                self.update_session(session_id, **config)
                count += 1
            except Exception as e:
                logger.error(f"Failed to apply preset to session {session_id}: {e}")
        
        preset_name = preset.get('name', preset_id)
        logger.info(f"Applied preset '{preset_name}' to {count}/{len(session_ids)} sessions")
        return count
    
    def clear_preset_reference(self, session_id: str) -> None:
        """
        Clear the preset reference from a session.
        
        Use when user wants to "detach" session from a preset.
        This does NOT change any values, just clears the tracking reference.
        
        Args:
            session_id: Session to clear reference from
        """
        self.update_session(session_id, applied_preset_id=None)
        logger.debug(f"Cleared preset reference from session {session_id}")
    
    def get_sessions_using_preset(self, preset_id: str) -> List[str]:
        """
        Get all session IDs that reference a specific preset.
        
        Useful for:
        - Showing warning before deleting a preset
        - Bulk updating sessions when preset changes
        
        Args:
            preset_id: Preset ID to search for
            
        Returns:
            List of session IDs that have this preset applied
            
        Example:
            >>> sessions = service.get_sessions_using_preset("preset-123")
            >>> if sessions:
            ...     print(f"Warning: {len(sessions)} sessions use this preset")
        """
        with self._db.get_connection() as conn:
            cursor = conn.execute(
                "SELECT id FROM fatigue_sessions WHERE applied_preset_id = ?",
                (preset_id,)
            )
            return [row['id'] for row in cursor.fetchall()]
    
    def count_sessions_using_preset(self, preset_id: str) -> int:
        """
        Count sessions using a preset (more efficient than getting all IDs).
        
        Args:
            preset_id: Preset ID to count
            
        Returns:
            Number of sessions referencing this preset
        """
        with self._db.get_connection() as conn:
            cursor = conn.execute(
                "SELECT COUNT(*) as count FROM fatigue_sessions WHERE applied_preset_id = ?",
                (preset_id,)
            )
            row = cursor.fetchone()
            return row['count'] if row else 0
