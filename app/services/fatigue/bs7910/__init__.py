# app/services/fatigue/bs7910/__init__.py
"""
BS7910 calculation functions.

Implements equations from BS7910:2015 (and 2005) for:
- Failure Assessment Diagram (FAD) curves
- Stress intensity factor (SIF) geometry solutions
- Reference stress solutions
- Weld toe Mk factors
- Geometry limit checks
- Misalignment effects

MATLAB Source Files:
    kLimit.m              -> fad_curve.py
    m734.m, m732.m, m736.m, m43.m -> stress_intensity.py
    p102.m, p104.m, p106.m, p61.m, p63.m -> reference_stress.py
    m1112.m               -> weld_factors.py
    checkCrackDimLimits.m -> geometry_limits.py
    d1d.m                 -> misalignment.py

Main Entry Points:
    calculate_fad_curve()        - Calculate FAD curve for material
    calculate_stress_intensity() - Get SIF geometry factors (M, fw, Mm, Mb)
    calculate_reference_stress() - Get reference stress σref
    calculate_weld_Mk_factors()  - Get Mk factors (Mkm0, Mkb0, Mkm90, Mkb90)
    check_geometry_limits()      - Check BS7910 validity limits

Usage in Calculator:
    The crack growth calculator uses these functions to compute:
    
    For crack growth (using histogram stress):
        K = M × fw × ktm × Mk × Mm × σ × √(πa) + ...
        
    For FAD assessment (using Pm0, Pb0):
        Kr = K / Kmat
        Lr = σref × ksr / σy
        
    Crack is stable if point (Lr, Kr) is inside FAD curve.
"""

# ===============================================================================
# FAD curve (from kLimit.m)
# ===============================================================================
from .fad_curve import (
    calculate_fad_curve,
    FADCalculator,
)

# ===============================================================================
# Stress intensity factors (from m734.m, m732.m, m736.m, m43.m)
# ===============================================================================
from .stress_intensity import (
    calculate_stress_intensity,
    SIFResult,
)

# ===============================================================================
# Reference stress (from p102.m, p104.m, p106.m, p61.m, p63.m)
# ===============================================================================
from .reference_stress import (
    calculate_reference_stress,
)

# ===============================================================================
# Weld Mk factors (from m1112.m)
# ===============================================================================
from .weld_factors import (
    calculate_weld_Mk_factors,
)

# ===============================================================================
# Geometry limits (from checkCrackDimLimits.m)
# ===============================================================================
from .geometry_limits import (
    check_geometry_limits,
    check_through_wall,
    check_aspect_ratio,
)

# ===============================================================================
# Misalignment (from d1d.m)
# ===============================================================================
from .misalignment import (
    get_km_misalignment,
    calculate_effective_bending,
    d1d,
    KM_HARDCODED,
)


__all__ = [
    # FAD (kLimit.m)
    'calculate_fad_curve',
    'FADCalculator',
    
    # Stress Intensity (m734.m, m732.m, m736.m, m43.m)
    'calculate_stress_intensity',
    'SIFResult',
    
    # Reference Stress (p102.m, p104.m, p106.m, p61.m, p63.m)
    'calculate_reference_stress',
    
    # Weld Factors (m1112.m)
    'calculate_weld_Mk_factors',
    
    # Geometry Limits (checkCrackDimLimits.m)
    'check_geometry_limits',
    'check_through_wall',
    'check_aspect_ratio',
    
    # Misalignment (d1d.m)
    'get_km_misalignment',
    'calculate_effective_bending',
    'd1d',
    'KM_HARDCODED',
]