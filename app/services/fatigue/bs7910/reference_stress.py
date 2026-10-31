# app/services/fatigue/bs7910/reference_stress.py
"""
Reference stress (σref) solutions from BS7910 Annex P.

Implements:
- p102: Internal circumferential surface crack (P.10.2)
- p104: External circumferential surface crack (P.10.4)
- p106: Embedded flaw in cylinder (P.10.6)
- p61:  Surface flaw in plate (P.6.1)
- p63:  Embedded flaw in plate (P.6.3)

From MATLAB p102.m, p104.m, p106.m, p61.m, p63.m
"""

import math
from typing import Tuple

from app.services.fatigue.types import CrackLocation


def calculate_reference_stress(
    crack_location: CrackLocation,
    Pm: float,
    Pb: float,
    a: float,
    B: float,
    c: float,
    ri: float = 0.0,
    ro: float = 0.0,
    p: float = 0.0,
    W: float = 0.0,
) -> Tuple[float, str]:
    """
    Calculate reference stress σref.
    
    Main dispatcher - calls appropriate BS7910 solution.
    
    Returns:
        (sref, condition)
    """
    if crack_location == CrackLocation.EXTERNAL:
        return _p104_external(Pm, Pb, a, B, c, ro)
    
    elif crack_location == CrackLocation.INTERNAL:
        return _p102_internal(Pm, Pb, a, B, c, ri)
    
    elif crack_location == CrackLocation.EMBEDDED:
        return _p106_embedded(Pm, Pb, a, B, c, p, W)
    
    elif crack_location == CrackLocation.PLATE:
        return _p61_plate_surface(Pm, Pb, a, B, c, W)
    
    elif crack_location == CrackLocation.EMBEDDED_PLATE:
        return _p63_plate_embedded(Pm, Pb, a, B, c, W, p)
    
    else:
        return _p104_external(Pm, Pb, a, B, c, ro)


# ===============================================================================
# P.10.4 - EXTERNAL CIRCUMFERENTIAL SURFACE CRACK
# ===============================================================================

def _p104_external(
    Pm: float,
    Pb: float,
    a: float,
    B: float,
    c: float,
    ro: float
) -> Tuple[float, str]:
    """
    External circumferential surface crack reference stress.
    BS7910 P.10.4 - From MATLAB p104.m
    """
    sref = 0.0
    
    ro = max(ro, 0.001)
    c = max(c, 0.001)
    B = max(B, 0.001)
    
    # Applicability check
    if c / math.pi / ro > 0.8:
        return sref, "p104 -> out of bounds -> c/pi/ro <= 0.8"
    
    a_over_B = a / B
    c_over_ro = c / ro
    
    # α' calculation
    if math.pi * ro >= c + B:
        app = a_over_B / (1 + B / c)
    else:
        app = a_over_B * (c / math.pi / ro)
    
    # Reference stress
    numerator = math.pi * (1 - a_over_B) + 2 * a_over_B * math.sin(c_over_ro)
    denominator = (1 - a_over_B) * (math.pi - c_over_ro * a_over_B)
    
    sref = (Pm * numerator / denominator) + (2 * Pb / (3 * (1 - app) ** 2))
    
    if sref < 0:
        sref = 0.0
    
    return sref, "OK-p104"


# ===============================================================================
# P.10.2 - INTERNAL CIRCUMFERENTIAL SURFACE CRACK
# ===============================================================================

def _p102_internal(
    Pm: float,
    Pb: float,
    a: float,
    B: float,
    c: float,
    ri: float
) -> Tuple[float, str]:
    """
    Internal circumferential surface crack reference stress.
    BS7910 P.10.2 - From MATLAB p102.m
    Same formula as p104 but with ri instead of ro.
    """
    sref = 0.0
    
    ri = max(ri, 0.001)
    c = max(c, 0.001)
    B = max(B, 0.001)
    
    # Applicability check
    if c / math.pi / ri > 0.8:
        return sref, "p102 -> out of bounds -> c/pi/ri <= 0.8"
    
    a_over_B = a / B
    c_over_ri = c / ri
    
    # α' calculation
    if math.pi * ri >= c + B:
        app = a_over_B / (1 + B / c)
    else:
        app = a_over_B * (c / math.pi / ri)
    
    # Reference stress
    numerator = math.pi * (1 - a_over_B) + 2 * a_over_B * math.sin(c_over_ri)
    denominator = (1 - a_over_B) * (math.pi - c_over_ri * a_over_B)
    
    sref = (Pm * numerator / denominator) + (2 * Pb / (3 * (1 - app) ** 2))
    
    if sref < 0:
        sref = 0.0
    
    return sref, "OK-p102"


# ===============================================================================
# P.10.6 - EMBEDDED FLAW IN CYLINDER
# ===============================================================================

def _p106_embedded(
    Pm: float,
    Pb: float,
    a: float,
    B: float,
    c: float,
    p: float,
    W: float
) -> Tuple[float, str]:
    """
    Embedded flaw reference stress (cylinder).
    BS7910 P.10.6 -> P.6.3 - From MATLAB p106.m
    
    Note: 'a' is HALF-HEIGHT (caller must halve if needed)
    """
    sref = 0.0
    
    W = max(W, 0.001)
    c = max(c, 0.001)
    B = max(B, 0.001)
    
    two_a_over_B = (2 * a) / B
    
    # α' calculation
    if W >= 2 * (c + B):
        app = two_a_over_B / (1 + B / c)
    else:
        app = two_a_over_B * (2 * c / W)
    
    # Reference stress
    inner = (1 - app) ** 2 + 4 * p * app / B
    term1 = Pb + 3 * Pm * app
    sqrt_term = math.sqrt(term1 ** 2 + 9 * Pm ** 2 * inner)
    
    sref = (term1 + sqrt_term) / (3 * inner)
    
    if sref < 0:
        sref = 0.0
    
    return sref, "OK-p106"


# ===============================================================================
# P.6.1 - SURFACE FLAW IN PLATES
# ===============================================================================

def _p61_plate_surface(
    Pm: float,
    Pb: float,
    a: float,
    B: float,
    c: float,
    W: float
) -> Tuple[float, str]:
    """
    Surface flaw in plate reference stress.
    BS7910 P.6.1 - From MATLAB p61.m
    """
    sref = 0.0
    
    W = max(W, 0.001)
    c = max(c, 0.001)
    B = max(B, 0.001)
    
    a_over_B = a / B
    
    # α' calculation
    if W >= 2 * (c + B):
        app = a_over_B / (1 + B / c)
    else:
        app = a_over_B * (2 * c / W)
    
    # Reference stress (NO negative check in MATLAB p61!)
    one_minus_app_sq = (1 - app) ** 2
    sref = (Pb + math.sqrt(Pb ** 2 + 9 * Pm ** 2 * one_minus_app_sq)) / (3 * one_minus_app_sq)
    
    return sref, "ok-p61"


# ===============================================================================
# P.6.3 - EMBEDDED FLAW IN PLATES
# ===============================================================================

def _p63_plate_embedded(
    Pm: float,
    Pb: float,
    a: float,
    B: float,
    c: float,
    W: float,
    p: float
) -> Tuple[float, str]:
    """
    Embedded flaw in plate reference stress.
    BS7910 P.6.3 - From MATLAB p63.m
    
    Note: Same formula as p106 but NO negative check!
    """
    sref = 0.0
    
    W = max(W, 0.001)
    c = max(c, 0.001)
    B = max(B, 0.001)
    
    two_a_over_B = (2 * a) / B
    
    # α' calculation
    if W >= 2 * (c + B):
        app = two_a_over_B / (1 + B / c)
    else:
        app = two_a_over_B * (2 * c / W)
    
    # Reference stress (NO negative check in MATLAB p63!)
    inner = (1 - app) ** 2 + 4 * p * app / B
    term1 = Pb + 3 * Pm * app
    sqrt_term = math.sqrt(term1 ** 2 + 9 * Pm ** 2 * inner)
    
    sref = (term1 + sqrt_term) / (3 * inner)
    
    return sref, "ok-p63"