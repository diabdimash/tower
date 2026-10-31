# app/services/fatigue/bs7910/geometry_limits.py
"""
BS7910 geometry limit checks.

From MATLAB checkCrackDimLimits.m

Checks validity of crack dimensions for BS7910 equations.
If limits are exceeded, the SIF and reference stress equations
may not be accurate.
"""

from typing import Tuple

from app.services.fatigue.types import CrackLocation


def check_geometry_limits(
    crack_location: CrackLocation,
    a: float,
    c: float,
    B: float,
    W: float,
    ri: float = 0.0,
    p: float = 0.0,
) -> Tuple[bool, str]:
    """
    Check BS7910 geometry limits for crack dimensions.
    
    EXACT MATCH to MATLAB checkCrackDimLimits.m
    
    Args:
        crack_location: Type of crack
        a: Crack depth (mm) - for embedded, FULL height (not half)
        c: Crack half-length (mm)
        B: Wall thickness (mm)
        W: Width/circumference (mm)
        ri: Inner radius (mm) - use Ri naming to match MATLAB
        p: Embedment depth (mm)
        
    Returns:
        (is_valid, message)
        - is_valid: True (1) if within BS7910 limits
        - message: "OK-checkCrackDimLimits" if valid, otherwise error message
    """
    # Initialize (MATLAB lines 28-29)
    errMsg = 'Init-checkCrackDimLimits'
    limitFlag = True
    
    # Protect against division by zero
    if B <= 0 or c <= 0 or W <= 0:
        return False, "Invalid geometry: B, c, W must be positive"
    
    # Calculate ratios using MATLAB conventions
    # MATLAB uses twoC, Python uses c (half-length)
    two_c = 2 * c
    
    # =======================================================================
    # PLATE (MATLAB lines 35-63)
    # =======================================================================
    if crack_location == CrackLocation.PLATE:
        # MATLAB line 36-40
        if two_c > 0.8 * W:
            return False, 'Out of Bounds Surface PLATE Limit  2c > 0.8*W'
        
        # MATLAB line 42-46: Check ratio of a and twoC
        a_over_twoC = a / two_c
        if not (a_over_twoC > 0 and a_over_twoC <= 1):
            return False, 'Out of Bounds Surface PLATE  a/2c ->m41'
        
        # MATLAB lines 48-54
        if a_over_twoC > 0 and a_over_twoC <= 0.1:
            # a/(twoC/2) = a/c
            a_over_c = a / c
            if not (a / B < 1.25 * (a_over_c + 0.6)):
                return False, 'Out of Bounds Surface PLATE  a/B<1.25(a/c+0.6) ->m41'
        
        # MATLAB lines 56-62
        if a_over_twoC > 0.1 and a_over_twoC <= 1.0:
            if not (a / B < 1.0):
                return False, 'Out of Bounds Surface PLATE  a/B<1 ->m41'
    
    # =======================================================================
    # EMBEDDED (MATLAB lines 66-95)
    # =======================================================================
    elif crack_location == CrackLocation.EMBEDDED:
        # MATLAB line 68
        Bprime = a + 2 * p
        
        # MATLAB lines 69-73: (a/2)/twoC > 1
        half_a = a / 2
        if half_a / two_c > 1:
            return False, 'Out of Bounds EMBEDDED Limit a/twoC > 1'
        
        # MATLAB lines 74-80
        if half_a / two_c <= 0.1:
            # (a/2)/(twoC/2) = (a/2)/c = a/(2c)
            half_a_over_c = half_a / c
            half_a_over_Bprime = half_a / Bprime
            if 0.625 * (half_a_over_c + 0.6) < half_a_over_Bprime:
                return False, 'Out of Bounds EMBEDDED Limit  a/twoC <=0.1 & 0.625*(a/(twoC/2)+0.6) > a/Bprime'
        
        # MATLAB lines 81-85
        if two_c / W > 0.5:
            return False, 'Out of Bounds EMBEDDED Limit twoC/W >0.5'
        
        # MATLAB lines 87-91
        if a + (2 * p) >= B:
            return False, 'Out of Bounds EMBEDDED Limit 2*a+2*p >= B'
    
    # =======================================================================
    # INTERNAL (MATLAB lines 97-125)
    # =======================================================================
    elif crack_location == CrackLocation.INTERNAL:
        # MATLAB lines 98-102
        if a / B > 0.8:
            return False, f'Out of Bounds INTERNAL Limit a[{a}]/B[{B}] > 0.8'
        
        # MATLAB lines 103-107: a/(twoC/2) = a/c
        a_over_c = a / c
        if a_over_c > 1:
            return False, 'Out of Bounds INTERNAL Limit a/(twoC/2) > 1'
        
        # MATLAB lines 108-112
        if a_over_c < 0.1:
            return False, 'Out of Bounds INTERNAL Limit a/(twoC/2) < 0.1'
        
        # MATLAB lines 113-117
        if ri > 0:
            B_over_Ri = B / ri
            if B_over_Ri > 0.2:
                return False, 'Out of Bounds INTERNAL Limit  B/Ri > 0.2 '
            
            # MATLAB lines 118-122
            if B_over_Ri < 0.1:
                return False, 'Out of Bounds INTERNAL Limit B/Ri < 0.1'
    
    # =======================================================================
    # EXTERNAL (MATLAB lines 128-167)
    # =======================================================================
    elif crack_location == CrackLocation.EXTERNAL:
        # MATLAB lines 130-134
        if a / B > 0.8:
            return False, f'Out of Bounds EXTERNAL Limit a[{a}]/B[{B}] > 0.8'
        
        # MATLAB lines 136-140
        if two_c > 0.8 * W:
            return False, f'Out of Bounds EXTERNAL Limit  2c[{two_c}] > 0.8*W[{0.8*W}]'
        
        # MATLAB lines 142-146: Check ratio of a and twoC
        a_over_twoC = a / two_c
        if not (a_over_twoC > 0 and a_over_twoC <= 1):
            return False, 'Out of Bounds EXTERNAL a/2c m734'
        
        # MATLAB lines 148-154
        if a_over_twoC > 0 and a_over_twoC <= 0.1:
            a_over_c = a / c
            if not (a / B < 1.25 * (a_over_c + 0.6)):
                return False, 'Out of Bounds EXTERNAL a/B<1.25(a/c+0.6) m734'
        
        # MATLAB lines 156-162
        if a_over_twoC > 0.1 and a_over_twoC <= 1.0:
            if not (a / B < 1.0):
                return False, 'Out of Bounds EXTERNAL a/B<1 m734'
    
    # =======================================================================
    # EMBEDDED_PLATE - Not in MATLAB, use same as EMBEDDED
    # =======================================================================
    elif crack_location == CrackLocation.EMBEDDED_PLATE:
        # Same checks as EMBEDDED
        Bprime = a + 2 * p
        half_a = a / 2
        
        if half_a / two_c > 1:
            return False, 'Out of Bounds EMBEDDED Limit a/twoC > 1'
        
        if half_a / two_c <= 0.1:
            half_a_over_c = half_a / c
            half_a_over_Bprime = half_a / Bprime
            if 0.625 * (half_a_over_c + 0.6) < half_a_over_Bprime:
                return False, 'Out of Bounds EMBEDDED Limit  a/twoC <=0.1 & 0.625*(a/(twoC/2)+0.6) > a/Bprime'
        
        if two_c / W > 0.5:
            return False, 'Out of Bounds EMBEDDED Limit twoC/W >0.5'
        
        if a + (2 * p) >= B:
            return False, 'Out of Bounds EMBEDDED Limit 2*a+2*p >= B'
    
    # MATLAB line 170
    return True, 'OK-checkCrackDimLimits'


def check_through_wall(
    a: float,
    B: float,
    threshold: float = 0.95
) -> Tuple[bool, str]:
    """
    Check if crack has grown through wall.
    
    Args:
        a: Crack depth (mm)
        B: Wall thickness (mm)
        threshold: Fraction of B considered "through" (default 0.95)
        
    Returns:
        (is_through, message)
    """
    if a >= B * threshold:
        return True, f"a = {a:.3f} >= {threshold*100:.0f}% of B = {B:.3f}"
    return False, "OK"


def check_aspect_ratio(
    a: float,
    c: float,
    max_ratio: float = 2.0
) -> Tuple[bool, str]:
    """
    Check if crack aspect ratio is within reasonable bounds.
    
    Very deep, narrow cracks (a/c >> 1) are unusual and may indicate
    calculation issues.
    
    Args:
        a: Crack depth (mm)
        c: Crack half-length (mm)
        max_ratio: Maximum a/c ratio to allow
        
    Returns:
        (is_valid, message)
    """
    if c <= 0:
        return False, "Invalid: c <= 0"
    
    a_over_c = a / c
    if a_over_c > max_ratio:
        return False, f"a/c = {a_over_c:.3f} > {max_ratio} (unusual aspect ratio)"
    
    return True, "OK"