# app/services/fatigue/__init__.py
"""
Fatigue fracture mechanics analysis services.

BS7910 implementation with full MATLAB parity.
See crack_growth_calculator.py for detailed parity notes.
"""

from .histogram_storage import HistogramStorage
from .types import (
    # Enums
    WeldType, CrackLocation, Zone, Environment, CathodicProtection,
    BS7910Version, FailureMode, JointStatus,
    # Input types
    PipeGeometry, MaterialProperties, SCFValues, WeldGeometry,
    ParisLawParams, InitialCrack, LoadingCondition, AnalysisControl,
    FatigueHistogram, JointDefinition, FatigueSessionConfig,
    # Output types
    CrackState, CrackGrowthHistory, FADCurve, CrackGrowthResult,
)

from .bs7910 import (
    # FAD curve (kLimit.m)
    calculate_fad_curve,
    FADCalculator,
    # Stress intensity factors (m734.m, m732.m, m736.m, m43.m)
    calculate_stress_intensity,
    SIFResult,
    # Reference stress (p102.m, p104.m, p106.m, p61.m, p63.m)
    calculate_reference_stress,
    # Weld Mk factors (m1112.m)
    calculate_weld_Mk_factors,
    # Geometry limits (checkCrackDimLimits.m)
    check_geometry_limits,
    check_through_wall,
    check_aspect_ratio,
    # Misalignment (d1d.m) - returns 1.1 hardcoded
    get_km_misalignment,
    calculate_effective_bending,
    d1d,
    KM_HARDCODED,
)

from .crack_growth_calculator import (
    CrackGrowthCalculator,
    CrackGrowthInput,
    create_crack_growth_input,
    run_crack_growth_analysis,
)

from .fatigue_service import (
    FatigueService,
    FatigueSession,
    FatigueAnalysis,
    SessionWithAnalysis,
)

from .histogram_loader import HistogramLoader
from .joint_loader import JointLoader


__all__ = [
    # Types - Enums
    'WeldType',
    'CrackLocation',
    'Zone',
    'Environment',
    'CathodicProtection',
    'BS7910Version',
    'FailureMode',
    'JointStatus',
    # Types - Input
    'PipeGeometry',
    'MaterialProperties',
    'SCFValues',
    'WeldGeometry',
    'ParisLawParams',
    'InitialCrack',
    'LoadingCondition',
    'AnalysisControl',
    'FatigueHistogram',
    'JointDefinition',
    'FatigueSessionConfig',
    # Types - Output
    'CrackState',
    'CrackGrowthHistory',
    'FADCurve',
    'CrackGrowthResult',
    
    # BS7910 - FAD (kLimit.m)
    'calculate_fad_curve',
    'FADCalculator',
    # BS7910 - Stress intensity (m734.m, m732.m, m736.m, m43.m)
    'calculate_stress_intensity',
    'SIFResult',
    # BS7910 - Reference stress (p102.m, p104.m, p106.m, p61.m, p63.m)
    'calculate_reference_stress',
    # BS7910 - Weld Mk factors (m1112.m)
    'calculate_weld_Mk_factors',
    # BS7910 - Geometry limits (checkCrackDimLimits.m)
    'check_geometry_limits',
    'check_through_wall',
    'check_aspect_ratio',
    # BS7910 - Misalignment (d1d.m)
    'get_km_misalignment',
    'calculate_effective_bending',
    'd1d',
    'KM_HARDCODED',
    
    # Crack growth (fCrackGrow6.m, evalFlawSize3.m)
    'CrackGrowthCalculator',
    'CrackGrowthInput',
    'create_crack_growth_input',
    'run_crack_growth_analysis',
    
    # Services
    'FatigueService',
    'FatigueSession',
    'FatigueAnalysis',
    'SessionWithAnalysis',
    'HistogramLoader',
    'JointLoader',
    'HistogramStorage',
]