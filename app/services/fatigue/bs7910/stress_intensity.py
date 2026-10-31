# app/services/fatigue/bs7910/stress_intensity.py
"""
Stress Intensity Factor (SIF) geometry solutions from BS7910.

Implements:
- m734: External circumferential surface crack (M.7.3.4 -> M.4.1)
- m732: Internal circumferential surface crack (M.7.3.2)
- m736: Embedded flaw in cylinder (M.7.3.6 -> M.4.3)
- m41:  Surface crack in plate (M.4.1)
- m43:  Embedded crack in plate (M.4.3)

Based on MATLAB m734.m, m732.m, m736.m
"""

import math
import numpy as np
from dataclasses import dataclass
from typing import Tuple, Dict

from app.services.fatigue.types import CrackLocation
import logging

logger = logging.getLogger(__name__)

@dataclass
class SIFResult:
    """
    Result from SIF geometry factor calculation.
    
    These are GEOMETRY FACTORS, not K values.
    The calculator uses these to compute K.
    """
    # Bulging and finite width factors
    M: float        # Bulging correction (usually 1.0 for surface flaws)
    fw: float       # Finite width correction
    
    # Membrane geometry factors
    Mm90: float     # At deepest point (θ = 90°)
    Mm0: float      # At surface point (θ = 0°)
    
    # Bending geometry factors  
    Mb90: float     # At deepest point (θ = 90°)
    Mb0: float      # At surface point (θ = 0°)
    
    # Shape factor (for reference)
    Phi: float = 1.0


def calculate_stress_intensity(
    crack_location: CrackLocation,
    a: float,
    c: float,
    B: float,
    W: float,
    ri: float = 0.0,
    ro: float = 0.0,
    p: float = 0.0,
) -> SIFResult:
    """
    Calculate SIF geometry factors for given crack configuration.
    
    This is the main entry point. Dispatches to appropriate BS7910 solution.
    
    Args:
        crack_location: Type of crack (EXTERNAL, INTERNAL, EMBEDDED, etc.)
        a: Crack depth (mm) - for embedded, this is half-height
        c: Crack half-length (mm)
        B: Wall thickness (mm)
        W: Width (mm) - for cylinders, this is mid-wall circumference
        ri: Inner radius (mm)
        ro: Outer radius (mm)
        p: Embedment depth (mm) - for embedded flaws only
        
    Returns:
        SIFResult with M, fw, Mm90, Mb90, Mm0, Mb0 geometry factors
    """
    # Protect inputs
    a = max(a, 0.001)
    c = max(c, 0.001)
    B = max(B, 0.001)
    W = max(W, 1.0)
    
    if crack_location == CrackLocation.EXTERNAL:
        return _m734_external(a, c, B, W, ro)
    
    elif crack_location == CrackLocation.INTERNAL:
        return _m732_internal(a, c, B, W, ri)
    
    elif crack_location == CrackLocation.EMBEDDED:
        return _m736_embedded(a, c, B, W, p)
    
    elif crack_location == CrackLocation.PLATE:
        return _m41_plate_surface(a, c, B, W)
    
    elif crack_location == CrackLocation.EMBEDDED_PLATE:
        return _m43_plate_embedded(a, c, B, W, p)
    
    else:
        # Default to external surface equations
        return _m734_external(a, c, B, W, ro)


# ===============================================================================
# M.7.3.4 - EXTERNAL CIRCUMFERENTIAL SURFACE CRACK
# ===============================================================================

def _m734_external(
    a: float,
    c: float,
    B: float,
    W: float,
    ro: float
) -> SIFResult:
    """
    External surface crack in cylinder.
    
    BS7910 M.7.3.4 uses M.4.1 (surface crack in plate).
    
    CRITICAL CONVENTIONS (from MATLAB m734.m):
    - Input 'c' is half-length (Python convention)
    - Regime selection uses a/(2c), i.e., a_over_2c
    - M coefficients use a/c
    - When a/(2c) > 0.5, use c/a instead of a/c
    """
    # Protect inputs
    c = max(c, 0.001)
    B = max(B, 0.001)
    
    # =======================================================================
    # DIMENSIONLESS RATIOS (matching MATLAB exactly)
    # =======================================================================
    two_c = 2 * c
    a_over_2c = a / two_c      # MATLAB: a/twoC - for regime selection
    a_over_c = a / c           # MATLAB: a/c - for M coefficients
    c_over_a = c / a if a > 0 else 1.0
    a_over_B = a / B
    
    # =======================================================================
    # BULGING FACTOR M = 1 for surface flaws
    # =======================================================================
    M = 1.0
    
    # =======================================================================
    # FINITE WIDTH CORRECTION fw
    # MATLAB: fw = ( sec( (pi()*c/W)*(a/B)^0.5 ) )^0.5
    # =======================================================================
    arg = (math.pi * c / W) * math.sqrt(a_over_B)
    if arg < math.pi / 2 * 0.95:
        fw = math.sqrt(1.0 / math.cos(arg))
    else:
        fw = 5.0
    
    # =======================================================================
    # REGIME SELECTION based on a/(2c) - MATLAB lines 50, 64, 74
    # =======================================================================
    
    if a_over_2c > 0 and a_over_2c <= 0.5:
        # ===================================================================
        # REGIME 1: a/(2c) <= 0.5 (shallow, wide crack)
        # Uses a/c for coefficients
        # ===================================================================
        
        # M coefficients (MATLAB lines 52-54)
        M1 = 1.13 - 0.09 * a_over_c
        M2 = 0.89 / (0.2 + a_over_c) - 0.54
        M3 = 0.5 - 1.0 / (0.65 + a_over_c) + 14 * max(0, 1 - a_over_c) ** 24
        
        # g factors (MATLAB lines 58-59)
        g_90 = 1.0
        g_0 = 1.1 + 0.35 * a_over_B ** 2
        
        # fphi factors (MATLAB lines 62-63)
        fphi_90 = 1.0
        fphi_0 = math.sqrt(a_over_c) if a_over_c > 0 else 0.01
        
        # Shape factor PHI (MATLAB line 65)
        Phi = math.sqrt(1 + 1.464 * a_over_c ** 1.65)
        
    elif a_over_2c > 0.5 and a_over_2c <= 1.0:
        # ===================================================================
        # REGIME 2: 0.5 < a/(2c) <= 1.0 (deeper crack)
        # Uses c/a for coefficients
        # ===================================================================
        
        # M coefficients (MATLAB lines 68-70)
        M1 = math.sqrt(c_over_a) * (1 + 0.04 * c_over_a)
        M2 = 0.2 * c_over_a ** 4
        M3 = -0.11 * c_over_a ** 4
        
        # g factors (MATLAB lines 74-75)
        g_90 = 1.0
        g_0 = 1.1 + 0.35 * c_over_a * a_over_B ** 2
        
        # fphi factors (MATLAB lines 79-80)
        fphi_90 = math.sqrt(c_over_a)
        fphi_0 = 1.0
        
        # Shape factor PHI (MATLAB line 82)
        Phi = math.sqrt(1 + 1.464 * c_over_a ** 1.65)
        
    else:
        # ===================================================================
        # REGIME 3: a/(2c) > 1.0 (very deep crack - use 0.5 cap)
        # ===================================================================
        
        # M coefficients with c/a = 0.5 (MATLAB lines 86-88)
        M1 = math.sqrt(0.5) * (1 + 0.04 * 0.5)
        M2 = 0.2 * 0.5 ** 4
        M3 = -0.11 * 0.5 ** 4
        
        # g factors (MATLAB lines 91-92)
        g_90 = 1.0
        g_0 = 1.1 + 0.35 * 0.5 * a_over_B ** 2
        
        # fphi factors (MATLAB lines 95-96)
        fphi_90 = math.sqrt(0.5)
        fphi_0 = 1.0
        
        # Shape factor PHI (MATLAB line 98)
        Phi = math.sqrt(1 + 1.464 * 0.5 ** 1.65)
    
    # =======================================================================
    # MEMBRANE FACTORS Mm (MATLAB lines 100-101)
    # Mmd = ( M1 + M2*(a/B)^2 + M3*(a/B)^4 ) * g(1) * fphi(1) / PHI  (90°)
    # Mms = ( M1 + M2*(a/B)^2 + M3*(a/B)^4 ) * g(2) * fphi(2) / PHI  (0°)
    # =======================================================================
    base = M1 + M2 * a_over_B**2 + M3 * a_over_B**4
    Mm90 = base * g_90 * fphi_90 / Phi
    Mm0 = base * g_0 * fphi_0 / Phi
    
    # =======================================================================
    # BENDING H COEFFICIENTS (MATLAB lines 104-125)
    # =======================================================================
    
    if a_over_2c > 0 and a_over_2c <= 0.5:
        # MATLAB lines 105-112
        G1 = -1.22 - 0.12 * a_over_c
        G2 = 0.55 - 1.05 * a_over_c**0.75 + 0.47 * a_over_c**1.5
        H1 = 1 - 0.34 * a_over_B - 0.11 * a_over_c * a_over_B
        H2 = 1 + G1 * a_over_B + G2 * a_over_B**2
        q = 0.2 + a_over_c + 0.6 * a_over_B
        
    elif a_over_2c > 0.5 and a_over_2c <= 1.0:
        # MATLAB lines 115-122
        G1 = -2.11 + 0.77 * c_over_a
        G2 = 0.55 - 0.72 * c_over_a**0.75 + 0.14 * c_over_a**1.5
        H1 = 1 - (0.04 + 0.41 * c_over_a) * a_over_B + \
             (0.55 - 1.93 * c_over_a**0.75 + 1.38 * c_over_a**1.5) * a_over_B**2
        H2 = 1 + G1 * a_over_B + G2 * a_over_B**2
        q = 0.2 + c_over_a + 0.6 * a_over_B
        
    else:
        # MATLAB lines 125-132 with c/a = 0.5
        G1 = -2.11 + 0.77 * 0.5
        G2 = 0.55 - 0.72 * 0.5**0.75 + 0.14 * 0.5**1.5
        H1 = 1 - (0.04 + 0.41 * 0.5) * a_over_B + \
             (0.55 - 1.93 * 0.5**0.75 + 1.38 * 0.5**1.5) * a_over_B**2
        H2 = 1 + G1 * a_over_B + G2 * a_over_B**2
        q = 0.2 + 0.5 + 0.6 * a_over_B
    
    # =======================================================================
    # BENDING FACTORS Mb (MATLAB lines 140-141)
    # H(1) = H2 (90° deepest), H(2) = H1 (0° surface)
    # Mbd = H(1) * Mmd = H2 * Mm90
    # Mbs = H(2) * Mms = H1 * Mm0
    # =======================================================================
    Mb90 = H2 * Mm90
    Mb0 = H1 * Mm0
    
    return SIFResult(
        M=M, fw=fw,
        Mm90=Mm90, Mb90=Mb90,
        Mm0=Mm0, Mb0=Mb0,
        Phi=Phi
    )


# ===============================================================================
# M.7.3.2 - INTERNAL CIRCUMFERENTIAL SURFACE CRACK
# ===============================================================================

def _m732_internal(
    a: float,
    c: float,
    B: float,
    W: float,
    ri: float
) -> SIFResult:
    """
    Internal surface crack in cylinder.
    
    BS7910 M.7.3.2 uses table interpolation.
    
    From MATLAB m732.m
    """
    import numpy as np
    
    # Protect inputs
    c = max(c, 0.001)
    ri = max(ri, 0.001)
    B = max(B, 0.001)
    
    # =======================================================================
    # M and fw - MATLAB sets these to 1 and NEVER updates them (lines 27-28)
    # NOTE: This may be a MATLAB bug/oversight - fw should probably be 
    # calculated like in m734. However, we match MATLAB exactly here.
    # =======================================================================
    M = 1.0
    fw = 1.0  # MATLAB m732.m never calculates fw - it stays at 1.0
    
    # =======================================================================
    # LOOKUP TABLE AXES (from MATLAB m732.m lines 39-41)
    # =======================================================================
    a_c_values = np.array([1.0, 0.5, 0.2, 0.1])  # a/c ratios
    B_r_values = np.array([0.1, 0.2])             # B/ri ratios
    a_B_values = np.array([0.0, 0.2, 0.4, 0.6, 0.8])  # a/B ratios
    
    # =======================================================================
    # DATA TABLES: dataTable[a/c_idx, B/r_idx, a/B_idx, output_idx]
    # output_idx: 0=Mmd, 1=Mbd, 2=Mms, 3=Mbs
    # =======================================================================
    
    # a/c=1 & B/r=0.1 (MATLAB lines 44-48)
    data_ac1_Br01 = np.array([
        [0.663, 0.663, 0.729, 0.729],
        [0.667, 0.574, 0.681, 0.623],
        [0.670, 0.327, 0.706, 0.528],
        [0.686, 0.140, 0.733, 0.431],
        [0.702, -0.105, 0.764, 0.332]
    ])
    
    # a/c=0.5 & B/r=0.1 (MATLAB lines 49-53)
    data_ac05_Br01 = np.array([
        [0.896, 0.896, 0.697, 0.697],
        [0.999, 0.731, 0.731, 0.628],
        [1.031, 0.504, 0.801, 0.563],
        [1.121, 0.306, 0.889, 0.502],
        [1.148, 0.014, 0.993, 0.445]
    ])
    
    # a/c=0.2 & B/r=0.1 (MATLAB lines 55-59)
    data_ac02_Br01 = np.array([
        [1.059, 1.059, 0.521, 0.521],
        [1.168, 0.870, 0.617, 0.623],
        [1.375, 0.736, 0.835, 0.591],
        [1.599, 0.561, 1.048, 0.556],
        [1.803, 0.269, 1.255, 0.519]
    ])
    
    # a/c=0.1 & B/r=0.1 (MATLAB lines 60-64)
    data_ac01_Br01 = np.array([
        [1.103, 1.103, 0.384, 0.384],
        [1.219, 0.921, 0.482, 0.487],
        [1.529, 0.829, 0.700, 0.498],
        [1.939, 0.677, 0.981, 0.525],
        [2.411, 0.479, 1.363, 0.570]
    ])
    
    # a/c=1.0 & B/r=0.2 (MATLAB lines 67-71)
    data_ac1_Br02 = np.array([
        [0.663, 0.663, 0.729, 0.729],
        [0.667, 0.582, 0.681, 0.623],
        [0.670, 0.334, 0.706, 0.528],
        [0.686, 0.117, 0.733, 0.431],
        [0.702, -0.099, 0.764, 0.332]
    ])
    
    # a/c=0.5 & B/r=0.2 (MATLAB lines 73-77)
    data_ac05_Br02 = np.array([
        [0.896, 0.896, 0.697, 0.697],
        [1.004, 0.735, 0.731, 0.628],
        [1.030, 0.503, 0.801, 0.563],
        [1.124, 0.305, 0.889, 0.502],
        [1.192, 0.027, 0.993, 0.445]
    ])
    
    # a/c=0.2 & B/r=0.2 (MATLAB lines 79-83)
    data_ac02_Br02 = np.array([
        [1.059, 1.059, 0.521, 0.521],
        [1.144, 0.851, 0.617, 0.623],
        [1.318, 0.698, 0.835, 0.591],
        [1.517, 0.515, 1.048, 0.556],
        [1.782, 0.253, 1.255, 0.519]
    ])
    
    # a/c=0.1 & B/r=0.2 (MATLAB lines 84-88)
    data_ac01_Br02 = np.array([
        [1.103, 1.103, 0.384, 0.384],
        [1.214, 0.903, 0.482, 0.487],
        [1.382, 0.776, 0.700, 0.498],
        [1.661, 0.624, 0.981, 0.525],
        [2.031, 0.386, 1.363, 0.570]
    ])
    
    # Organize into 4D array: [a/c_idx, B/r_idx, a/B_idx, output_idx]
    # a/c indices: 0=1.0, 1=0.5, 2=0.2, 3=0.1
    dataTable = np.zeros((4, 2, 5, 4))
    dataTable[0, 0, :, :] = data_ac1_Br01
    dataTable[1, 0, :, :] = data_ac05_Br01
    dataTable[2, 0, :, :] = data_ac02_Br01
    dataTable[3, 0, :, :] = data_ac01_Br01
    dataTable[0, 1, :, :] = data_ac1_Br02
    dataTable[1, 1, :, :] = data_ac05_Br02
    dataTable[2, 1, :, :] = data_ac02_Br02
    dataTable[3, 1, :, :] = data_ac01_Br02
    
    # =======================================================================
    # INPUT RATIOS
    # MATLAB line 113-114: uses a/(twoC/2) = a/c
    # =======================================================================
    a_over_c = a / c
    B_over_ri = B / ri
    a_over_B = a / B
    
    # =======================================================================
    # INTERPOLATION (matching MATLAB lines 98-128)
    # =======================================================================
    
    n_outputs = 4  # Mmd, Mbd, Mms, Mbs
    T = np.zeros(n_outputs)
    
    for ll in range(n_outputs):
        # Step 1 & 2: Interpolate over a/c for each B/r and a/B combination
        t1 = np.zeros(len(a_B_values))  # B/r = 0.1
        t2 = np.zeros(len(a_B_values))  # B/r = 0.2
        
        for kk in range(len(a_B_values)):
            # Get values at each a/c for this a/B and output
            y1 = dataTable[:, 0, kk, ll]  # B/r = 0.1
            y2 = dataTable[:, 1, kk, ll]  # B/r = 0.2
            
            # Interpolate over a/c (note: a_c_values is [1, 0.5, 0.2, 0.1])
            # MATLAB uses 'extrap' for extrapolation
            t1[kk] = np.interp(a_over_c, a_c_values[::-1], y1[::-1])
            t2[kk] = np.interp(a_over_c, a_c_values[::-1], y2[::-1])
        
        # Step 3: Interpolate over B/ri
        t = np.zeros(len(a_B_values))
        for kk in range(len(a_B_values)):
            t[kk] = np.interp(B_over_ri, B_r_values, [t1[kk], t2[kk]])
        
        # Step 4: Interpolate over a/B
        T[ll] = np.interp(a_over_B, a_B_values, t)
    
    Mmd, Mbd, Mms, Mbs = T[0], T[1], T[2], T[3]
    
    return SIFResult(
        M=M, fw=fw,
        Mm90=Mmd, Mb90=Mbd,
        Mm0=Mms, Mb0=Mbs,
        Phi=1.0
    )


# # BEFORE (calculated fw):
# W_calc = W if W > 0 else 2 * math.pi * (ri + B / 2)
# arg = (math.pi * c / W_calc) * math.sqrt(a_over_B)
# if arg < math.pi / 2 * 0.95:
#     fw = math.sqrt(1.0 / math.cos(arg))
# else:
#     fw = 5.0

# # AFTER (matches MATLAB exactly):
# M = 1.0
# fw = 1.0  # MATLAB m732.m never calculates fw - it stays at 1.0

# ===============================================================================
# M.7.3.6 - EMBEDDED FLAW IN CYLINDER (uses M.4.3)
# ===============================================================================

def _m736_embedded(
    a: float,
    c: float,
    B: float,
    W: float,
    p: float
) -> SIFResult:
    """
    Embedded flaw in cylinder.
    
    BS7910 M.7.3.6 refers to M.4.3 (embedded crack in plate).
    
    For embedded flaws:
    - 'a' INPUT is FULL HEIGHT (2a in BS7910 notation)
    - Internally we halve it to get half-height for calculations
    - 'p' is embedment from nearest surface
    
    From MATLAB m736.m - CRITICAL: a is halved at line 37
    """
    # =======================================================================
    # CRITICAL: MATLAB halves 'a' immediately (line 37 of m736.m)
    # Input 'a' is FULL flaw height, we need half-height for calculations
    # =======================================================================
    c = max(c, 0.001)
    B = max(B, 0.001)
    
    # MATLAB line 36-38
    # c = twoC/2;  (Python already receives c as half-length)
    # a = a/2;
    a_half = a / 2
    two_a = 2 * a_half  # = a_original
    Bprime = two_a + 2 * p
    Bprime = max(Bprime, 0.001)
    
    # =======================================================================
    # DIMENSIONLESS RATIOS
    # CRITICAL: MATLAB uses a/twoC for regime selection (where a is halved)
    #           which equals a_half / (2*c)
    # =======================================================================
    two_c = 2 * c
    a_over_2c = a_half / two_c   # For regime selection (MATLAB: a/twoC after a=a/2)
    a_over_c = a_half / c         # For M coefficients (MATLAB: a/c after a=a/2)
    c_over_a = c / a_half if a_half > 0 else 1.0
    two_a_over_Bp = two_a / Bprime
    four_a_over_Bp = 4 * a_half / Bprime
    a_over_B = a_half / B
    p_over_B = p / B
    
    # =======================================================================
    # BULGING FACTOR M = 1
    # =======================================================================
    M = 1.0
    
    # =======================================================================
    # FINITE WIDTH CORRECTION fw (MATLAB line 40)
    # fw = ( sec( (pi()*c/W)*( (2*a)/Bprime)^0.5 ) )^0.5
    # =======================================================================
    arg = (math.pi * c / W) * math.sqrt(two_a_over_Bp)
    if arg < math.pi / 2 * 0.95:
        fw = math.sqrt(1.0 / math.cos(arg))
    else:
        fw = 5.0
    
    # =======================================================================
    # REGIME SELECTION based on a/twoC (MATLAB lines 47, 57, 71)
    # Remember: MATLAB's 'a' is already halved, and twoC = 2*c
    # So MATLAB's a/twoC = a_half / (2*c) = a_over_2c
    # =======================================================================
    
    if a_over_2c > 0 and a_over_2c <= 0.5:
        # ===================================================================
        # REGIME 1: a/(2c) <= 0.5 (MATLAB lines 47-56)
        # ===================================================================
        M1 = 1.0
        M2 = 0.05 / (0.11 + a_over_c ** 1.5)
        M3 = 0.29 / (0.23 + a_over_c ** 1.5)
        Phi = math.sqrt(1 + 1.464 * a_over_c ** 1.65)
        
        fphi_90 = 1.0
        fphi_0 = math.sqrt(a_over_c) if a_over_c > 0 else 0.01
        
    elif a_over_2c > 0.5 and a_over_2c <= 1.0:
        # ===================================================================
        # REGIME 2: 0.5 < a/(2c) <= 1.0 (MATLAB lines 57-70)
        # ===================================================================
        M1 = math.sqrt(c_over_a)
        M2 = 0.05 / (0.11 + a_over_c ** 1.5)
        M3 = 0.29 / (0.23 + a_over_c ** 1.5)
        Phi = math.sqrt(1 + 1.464 * c_over_a ** 1.65)
        
        fphi_90 = math.sqrt(c_over_a)
        fphi_0 = 1.0
        
    else:
        # ===================================================================
        # REGIME 3: a/(2c) > 1.0 (MATLAB lines 71-79)
        # Uses fixed values: c/a = 0.5, a/c = 2.0
        # ===================================================================
        M1 = math.sqrt(0.5)  # (1/2)^0.5
        M2 = 0.05 / (0.11 + 2.0 ** 1.5)  # Uses 2.0, not a_over_c!
        M3 = 0.29 / (0.23 + 2.0 ** 1.5)  # Uses 2.0, not a_over_c!
        Phi = math.sqrt(1 + 1.464 * 0.5 ** 1.65)
        
        fphi_90 = math.sqrt(0.5)
        fphi_0 = 1.0
    
    # =======================================================================
    # g FACTORS (same formula for all regimes)
    # MATLAB line 56, 67, 78
    # g(1) = 1
    # g(2) = 1 - ( ((2*a/Bprime)^4 * (2.6-(4*a/Bprime))^0.5 ) /(1+4*(a/c)) )
    # =======================================================================
    g_90 = 1.0
    
    if four_a_over_Bp < 2.6:
        term = (two_a_over_Bp ** 4) * math.sqrt(2.6 - four_a_over_Bp)
        g_0 = 1 - term / (1 + 4 * a_over_c)
    else:
        g_0 = 1.0
    g_0 = max(g_0, 0.1)  # Prevent negative/zero
    
    # =======================================================================
    # MEMBRANE FACTORS (MATLAB lines 80-81)
    # Mm(1) = ( M1 + M2*(2*a/Bprime)^2 + M3*(2*a/Bprime)^4 ) * g(1) * fphi(1) / PHI
    # Mm(2) = ( M1 + M2*(2*a/Bprime)^2 + M3*(2*a/Bprime)^4 ) * g(2) * fphi(2) / PHI
    # =======================================================================
    base = M1 + M2 * two_a_over_Bp**2 + M3 * two_a_over_Bp**4
    Mm90 = base * g_90 * fphi_90 / Phi
    Mm0 = base * g_0 * fphi_0 / Phi
    
    # =======================================================================
    # BENDING FACTORS (MATLAB lines 84-100)
    # Only calculated for Regime 1 (a/twoC <= 0.5)
    # Otherwise Mbd stays at initial value of 1
    # =======================================================================
    Mbd = 1.0  # Default (MATLAB line 27)
    
    if a_over_2c > 0 and a_over_2c <= 0.5:
        # MATLAB lines 85-95
        if p_over_B <= 0.1841:
            l1, l2, l3, l4 = 1.044, -2.44, 0.0, -3.166
        elif p_over_B > 0.1841 and a_over_B <= 0.125:
            l1, l2, l3, l4 = 0.94, -1.875, -0.1146, -1.844
        elif p_over_B > 0.1841 and a_over_B > 0.125:
            l1, l2, l3, l4 = 1.06, -2.2, -0.6666, -0.6666
        else:
            # Fallback (shouldn't reach here)
            l1, l2, l3, l4 = 1.044, -2.44, 0.0, -3.166
        
        # MATLAB line 98: PHI recalculated (same as before for Regime 1)
        Phi_bend = math.sqrt(1 + 1.464 * a_over_c ** 1.65)
        
        # MATLAB line 99: Mbd = ( l1+l2*(p/B)+l3*(a/B)+l4*(p*a/B^2) ) / PHI
        Mbd = (l1 + l2 * p_over_B + l3 * a_over_B + l4 * (p * a_half / B**2)) / Phi_bend
    
    # MATLAB lines 102-105: Mbs = Mbd (same value for both positions)
    Mb90 = Mbd
    Mb0 = Mbd
    
    return SIFResult(
        M=M, fw=fw,
        Mm90=Mm90, Mb90=Mb90,
        Mm0=Mm0, Mb0=Mb0,
        Phi=Phi
    )


# ===============================================================================
# M.4.1 - SURFACE CRACK IN PLATE
# ===============================================================================

def _m41_plate_surface(
    a: float,
    c: float,
    B: float,
    W: float
) -> SIFResult:
    """
    Surface crack in flat plate.
    
    BS7910 M.4.1 - this is the base solution used by cylinder solutions.
    Same as external cylinder with very large radius.
    """
    # Use external equations (equivalent for flat plate)
    return _m734_external(a, c, B, W, ro=1e9)


# ===============================================================================
# M.4.3 - EMBEDDED CRACK IN PLATE
# ===============================================================================

# def _m43_plate_embedded(
#     a: float,
#     c: float,
#     B: float,
#     W: float,
#     p: float
# ) -> SIFResult:
#     """
#     Embedded flaw in plate.
    
#     BS7910 M.4.3 - From MATLAB m43.m
    
#     CRITICAL DIFFERENCES FROM m736:
#     - 'a' is NOT halved (unlike m736)
#     - Bprime = 2*a + 2*c (uses c, not p!)
#     """
#     # Protect inputs
#     c = max(c, 0.001)
#     B = max(B, 0.001)
#     W = max(W, 0.001)
    
#     # NOTE: Unlike m736, we do NOT halve 'a'!
#     two_c = 2 * c
    
#     # CRITICAL: m43 uses Bprime = 2*a + 2*c (not 2*a + 2*p like m736!)
#     Bprime = 2 * a + 2 * c
#     Bprime = max(Bprime, 0.001)
    
#     # Dimensionless ratios (using full 'a', not halved)
#     a_over_2c = a / two_c      # For regime selection
#     a_over_c = a / c
#     c_over_a = c / a if a > 0 else 1.0
#     two_a_over_Bp = (2 * a) / Bprime
#     four_a_over_Bp = (4 * a) / Bprime
#     a_over_B = a / B
#     p_over_B = p / B
    
#     # Bulging factor
#     M = 1.0
    
#     # Finite width correction (MATLAB line 30)
#     # fw = ( sec( (pi()*c/W)*(2*a/Bprime)^0.5 ) )^0.5
#     arg = (math.pi * c / W) * math.sqrt(two_a_over_Bp)
#     if arg < math.pi / 2 * 0.95:
#         fw = math.sqrt(1.0 / math.cos(arg))
#     else:
#         fw = 5.0
    
#     # phi values for fphi calculations
#     phi_90 = math.pi / 2  # 90 degrees
#     phi_0 = 0.0           # 0 degrees
    
#     # =======================================================================
#     # REGIME SELECTION (MATLAB lines 67-92)
#     # =======================================================================
    
#     if a_over_2c > 0 and a_over_2c <= 0.5:
#         # Regime 1
#         M1 = 1.0
#         # fphi(1) = ( (a/c)^2 * cos(phi(1))^2 + sin(phi(1))^2 )^0.25
#         fphi_90 = ((a_over_c ** 2) * (math.cos(phi_90) ** 2) + (math.sin(phi_90) ** 2)) ** 0.25
#         fphi_0 = ((a_over_c ** 2) * (math.cos(phi_0) ** 2) + (math.sin(phi_0) ** 2)) ** 0.25
#         Phi = math.sqrt(1 + 1.464 * a_over_c ** 1.65)
        
#     elif a_over_2c > 0.5 and a_over_2c <= 1.0:
#         # Regime 2
#         M1 = math.sqrt(c_over_a)
#         # fphi(1) = ( (c/a)^2 * sin(phi(1))^2 + cos(phi(1))^2 )^0.25
#         fphi_90 = ((c_over_a ** 2) * (math.sin(phi_90) ** 2) + (math.cos(phi_90) ** 2)) ** 0.25
#         fphi_0 = ((c_over_a ** 2) * (math.sin(phi_0) ** 2) + (math.cos(phi_0) ** 2)) ** 0.25
#         Phi = math.sqrt(1 + 1.464 * c_over_a ** 1.65)
        
#     else:
#         # Regime 3 (a/2c > 1)
#         M1 = math.sqrt(0.5)
#         fphi_90 = ((0.5 ** 2) * (math.sin(phi_90) ** 2) + (math.cos(phi_90) ** 2)) ** 0.25
#         fphi_0 = ((0.5 ** 2) * (math.sin(phi_0) ** 2) + (math.cos(phi_0) ** 2)) ** 0.25
#         Phi = math.sqrt(1 + 1.464 * 0.5 ** 1.65)
    
#     # M2, M3 (outside regime blocks in MATLAB, lines 93-95)
#     M2 = 0.05 / (0.11 + a_over_c ** 1.5)
#     M3 = 0.29 / (0.23 + a_over_c ** 1.5)
    
#     # g factors (MATLAB lines 97-98)
#     # g(1) = 1 - ( ( (2*a/Bprime)^4 * ( 2.6 - (4*a/Bprime))^0.5 ) / ( 1+4*(a/c) ) ) * cos(phi(1))
#     # g(2) = 1 - ( ( (2*a/Bprime)^4 * ( 2.6 - (4*a/Bprime))^0.5 ) / ( 1+4*(a/c) ) ) * cos(phi(2))
#     if four_a_over_Bp < 2.6:
#         g_term = (two_a_over_Bp ** 4) * math.sqrt(2.6 - four_a_over_Bp) / (1 + 4 * a_over_c)
#         g_90 = 1 - g_term * math.cos(phi_90)  # cos(90°) = 0, so g_90 = 1
#         g_0 = 1 - g_term * math.cos(phi_0)    # cos(0°) = 1
#     else:
#         g_90 = 1.0
#         g_0 = 1.0
    
#     # Membrane factors (MATLAB lines 100-101)
#     base = M1 + M2 * two_a_over_Bp ** 2 + M3 * two_a_over_Bp ** 4
#     Mm90 = base * g_90 * fphi_90 / Phi
#     Mm0 = base * g_0 * fphi_0 / Phi
    
#     # =======================================================================
#     # BENDING (MATLAB lines 104-119)
#     # Only for a/2c <= 0.5
#     # =======================================================================
#     Mbd = 1.0  # Default
    
#     if a_over_2c > 0 and a_over_2c <= 0.5:
#         if p_over_B < 0.1841:
#             l1, l2, l3, l4 = 1.044, -2.44, 0.0, -3.166
#         elif p_over_B > 0.1841 and a_over_B <= 0.125:
#             l1, l2, l3, l4 = 0.94, -1.875, -0.1146, -1.844
#         elif p_over_B > 0.1841 and a_over_B > 0.125:
#             l1, l2, l3, l4 = 1.06, -2.2, -0.6666, -0.6666
#         else:
#             l1, l2, l3, l4 = 1.044, -2.44, 0.0, -3.166
        
#         Phi_bend = math.sqrt(1 + 1.464 * a_over_c ** 1.65)
        
#         # MATLAB line 120: Mbd = (lambda1 + lambda2*(p/B) + lambda3*(a/B) + lambda4*(p*a/B*2)) / PHI
#         # NOTE: MATLAB has p*a/B*2 which is likely a typo for p*a/B^2
#         # We use p*a/B^2 to match m736 and BS7910 intent
#         # Mbd = (l1 + l2 * p_over_B + l3 * a_over_B + l4 * (p * a / B ** 2)) / Phi_bend
#         Mbd = (l1 + l2 * p_over_B + l3 * a_over_B + l4 * (p * a / B * 2)) / Phi_bend
    
#     Mb90 = Mbd
#     Mb0 = Mbd
    
#     return SIFResult(
#         M=M, fw=fw,
#         Mm90=Mm90, Mb90=Mb90,
#         Mm0=Mm0, Mb0=Mb0,
#         Phi=Phi
#     )


def _m43_plate_embedded(
    a: float,
    c: float,
    B: float,
    W: float,
    p: float
) -> SIFResult:
    """
    Embedded flaw in plate.
    
    BS7910 M.4.3 - From MATLAB m43.m
    
    CRITICAL: If a/(2c) > 0.5 for bending calculation, MATLAB returns
    penalty values (all M = 5) and exits. We must match this behavior.
    """
    # Protect inputs
    c = max(c, 0.001)
    B = max(B, 0.001)
    W = max(W, 0.001)
    
    OUT_LIM = 5.0  # MATLAB penalty factor
    
    two_c = 2 * c
    a_over_2c = a / two_c
    a_over_c = a / c
    c_over_a = c / a if a > 0 else 1.0
    
    # CRITICAL: m43 uses Bprime = 2*a + 2*c (not 2*p like m736!)
    Bprime = 2 * a + 2 * c
    Bprime = max(Bprime, 0.001)
    
    two_a_over_Bp = (2 * a) / Bprime
    four_a_over_Bp = (4 * a) / Bprime
    a_over_B = a / B
    p_over_B = p / B
    
    M = 1.0
    
    # Finite width correction (MATLAB line 37)
    arg = (math.pi * c / W) * math.sqrt(two_a_over_Bp)
    if arg < math.pi / 2 * 0.95:
        fw = math.sqrt(1.0 / math.cos(arg))
    else:
        fw = 5.0
    
    # =======================================================================
    # VALIDITY CHECKS (MATLAB lines 42-65)
    # If out of bounds, return penalty values
    # =======================================================================
    
    # Check a/2c bounds (lines 42-52)
    if not (a_over_2c > 0 and a_over_2c <= 1.0):
        # Out of bounds
        return SIFResult(M=M, fw=fw, Mm90=OUT_LIM, Mb90=OUT_LIM, 
                        Mm0=OUT_LIM, Mb0=OUT_LIM, Phi=1.0)
    
    # Check a/Bprime for regime 1 (lines 44-51)
    if a_over_2c > 0 and a_over_2c <= 0.1:
        if a / Bprime >= 0.625 * (a_over_c + 0.6):
            return SIFResult(M=M, fw=fw, Mm90=OUT_LIM, Mb90=OUT_LIM,
                            Mm0=OUT_LIM, Mb0=OUT_LIM, Phi=1.0)
    
    # Check 2c/W (lines 53-58)
    if two_c / W > 0.8:
        return SIFResult(M=M, fw=fw, Mm90=OUT_LIM, Mb90=OUT_LIM,
                        Mm0=OUT_LIM, Mb0=OUT_LIM, Phi=1.0)
    
    # phi values
    phi_90 = math.pi / 2
    phi_0 = 0.0
    
    # =======================================================================
    # MEMBRANE CALCULATION (MATLAB lines 67-101)
    # =======================================================================
    
    if a_over_2c > 0 and a_over_2c <= 0.5:
        # Regime 1
        M1 = 1.0
        fphi_90 = ((a_over_c ** 2) * (math.cos(phi_90) ** 2) + (math.sin(phi_90) ** 2)) ** 0.25
        fphi_0 = ((a_over_c ** 2) * (math.cos(phi_0) ** 2) + (math.sin(phi_0) ** 2)) ** 0.25
        Phi = math.sqrt(1 + 1.464 * a_over_c ** 1.65)
        
    elif a_over_2c > 0.5 and a_over_2c <= 1.0:
        # Regime 2
        M1 = math.sqrt(c_over_a)
        fphi_90 = ((c_over_a ** 2) * (math.sin(phi_90) ** 2) + (math.cos(phi_90) ** 2)) ** 0.25
        fphi_0 = ((c_over_a ** 2) * (math.sin(phi_0) ** 2) + (math.cos(phi_0) ** 2)) ** 0.25
        Phi = math.sqrt(1 + 1.464 * c_over_a ** 1.65)
        
    else:
        # Regime 3 (a/2c > 1) - shouldn't reach here due to earlier check
        M1 = math.sqrt(0.5)
        fphi_90 = ((0.5 ** 2) * (math.sin(phi_90) ** 2) + (math.cos(phi_90) ** 2)) ** 0.25
        fphi_0 = ((0.5 ** 2) * (math.sin(phi_0) ** 2) + (math.cos(phi_0) ** 2)) ** 0.25
        Phi = math.sqrt(1 + 1.464 * 0.5 ** 1.65)
    
    # M2, M3 ALWAYS use actual a/c (MATLAB lines 93-95, outside regime blocks)
    M2 = 0.05 / (0.11 + a_over_c ** 1.5)
    M3 = 0.29 / (0.23 + a_over_c ** 1.5)
    
    # g factors (MATLAB lines 97-98)
    if four_a_over_Bp < 2.6:
        g_term = (two_a_over_Bp ** 4) * math.sqrt(2.6 - four_a_over_Bp) / (1 + 4 * a_over_c)
        g_90 = 1 - g_term * math.cos(phi_90)  # cos(90°) = 0
        g_0 = 1 - g_term * math.cos(phi_0)    # cos(0°) = 1
    else:
        g_90 = 1.0
        g_0 = 1.0
    
    # Membrane factors (MATLAB lines 100-101)
    base = M1 + M2 * two_a_over_Bp ** 2 + M3 * two_a_over_Bp ** 4
    Mm90 = base * g_90 * fphi_90 / Phi
    Mm0 = base * g_0 * fphi_0 / Phi
    
    # =======================================================================
    # BENDING CALCULATION (MATLAB lines 104-125)
    # CRITICAL: Only calculated for a/2c <= 0.5!
    # If a/2c > 0.5, MATLAB returns penalty and exits (lines 118-123)
    # =======================================================================
    
    if a_over_2c > 0 and a_over_2c <= 0.5:
        # Calculate bending coefficients (MATLAB lines 106-117)
        if p_over_B < 0.1841:
            l1, l2, l3, l4 = 1.044, -2.44, 0.0, -3.166
        elif p_over_B > 0.1841 and a_over_B <= 0.125:
            l1, l2, l3, l4 = 0.94, -1.875, -0.1146, -1.844
        elif p_over_B > 0.1841 and a_over_B > 0.125:
            l1, l2, l3, l4 = 1.06, -2.2, -0.6666, -0.6666
        else:
            # Gap at exactly p/B = 0.1841 - use first case as default
            l1, l2, l3, l4 = 1.044, -2.44, 0.0, -3.166
        
        Phi_bend = math.sqrt(1 + 1.464 * a_over_c ** 1.65)
        
        # MATLAB line 120: Mbd = (l1 + l2*(p/B) + l3*(a/B) + l4*(p*a/B*2)) / PHI
        # Note: p*a/B*2 = 2*p*a/B (NOT p*a/B^2 like m736!)
        Mbd = (l1 + l2 * p_over_B + l3 * a_over_B + l4 * (p * a / B * 2)) / Phi_bend
    else:
        # MATLAB lines 118-123: Return penalty values for a/2c > 0.5!
        return SIFResult(M=M, fw=fw, Mm90=OUT_LIM, Mb90=OUT_LIM,
                        Mm0=OUT_LIM, Mb0=OUT_LIM, Phi=Phi)
    
    Mb90 = Mbd
    Mb0 = Mbd
    
    # if a_over_B > 0.12 and a_over_B < 0.13:  # Around threshold
    #     logger.warning(f"DEBUG m43: a={a:.4f}, a/B={a_over_B:.4f}, p/B={p_over_B:.4f}")
    #     logger.warning(f"  lambdas: l1={l1}, l2={l2}, l3={l3}, l4={l4}")
    #     logger.warning(f"  Mbd={Mbd:.4f}, Mb90={Mbd:.4f}, Mb0={Mbd:.4f}")
        
    return SIFResult(
        M=M, fw=fw,
        Mm90=Mm90, Mb90=Mb90,
        Mm0=Mm0, Mb0=Mb0,
        Phi=Phi
    )

