# app/services/fatigue/bs7910/misalignment.py
"""
Misalignment stress calculations (BS7910 Annex D).

From MATLAB d1d.m and UnstableFractureInputData.m

===============================================================================
CRITICAL: km = 1.1 is HARDCODED in the MATLAB implementation (from 2H report)
===============================================================================

The full D.1 calculation exists but is NOT used. Instead:
    km = 1.1 (constant)
    Pb_eff = Pb + (km - 1) × Pm = Pb + 0.1 × Pm

This is applied in the calculator, not here. This module provides the
reference calculations for documentation purposes.
"""

import math
from typing import Tuple


# ===============================================================================
# HARDCODED km VALUE (from 2H report via MATLAB)
# ===============================================================================

KM_HARDCODED = 1.1


def get_km_misalignment() -> float:
    """
    Get the misalignment factor km.
    
    HARDCODED to 1.1 per MATLAB implementation (from 2H report).
    
    Returns:
        km = 1.1
    """
    return KM_HARDCODED


def calculate_effective_bending(
    Pm: float,
    Pb: float,
    km: float = KM_HARDCODED
) -> float:
    """
    Calculate effective bending stress including misalignment.
    
    Pb_eff = Pb + (km - 1) × Pm
    
    For km = 1.1:
        Pb_eff = Pb + 0.1 × Pm
    
    Args:
        Pm: Membrane stress (MPa)
        Pb: Bending stress (MPa)  
        km: Misalignment factor (default = 1.1)
        
    Returns:
        Effective bending stress Pb_eff (MPa)
    """
    return Pb + (km - 1) * Pm


# ===============================================================================
# REFERENCE CALCULATION - EXACT MATLAB MATCH
# NOTE: The formula is calculated but IGNORED - km = 1.1 is always returned
# ===============================================================================

def d1d(
    B: float,
    e: float,
    nu: float,
    wttol: Tuple[float, float]
) -> Tuple[float, str]:
    """
    Calculate km using BS7910 Annex D.1 - EXACT MATLAB d1d.m match.
    
    CRITICAL: The formula is calculated but IGNORED.
              km = 1.1 is HARDCODED (from 2H report).
    
    Args:
        B: Wall thickness (mm)
        e: Axial misalignment (mm)
        nu: Poisson's ratio
        wttol: Wall thickness tolerances (positive%, negative%)
               e.g., (12.5, 10.0) means +12.5% / -10%
        
    Returns:
        (km, condition) where km = 1.1 always
    """
    condition = 'Init-d1d'
    
    # MATLAB lines 18-19
    B2 = B * (1 + wttol[0] / 100)   # Thicker wall (positive tolerance)
    B1 = B * (1 - wttol[1] / 100)   # Thinner wall (negative tolerance)
    
    # MATLAB line 23: Formula IS calculated...
    SsPm = 6 * e / (B1 * (1 - nu**2)) * (1 / (1 + (B2/B1)**1.5))
    
    # MATLAB line 24-25: ...but NOT USED! km is hardcoded
    # km = 1 + SsPm  <-- This line is COMMENTED OUT in MATLAB
    km = 1.1  # from 2H report
    
    condition = 'OK-d1d'
    
    return km, condition
