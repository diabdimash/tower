# # app/services/fatigue/bs7910/weld_factors.py
# """
# Weld toe stress intensity correction factors (Mk).
# BS7910 M.11.1.2 - 2D FE solution for weld toe flaws.
# From MATLAB m1112.m
# """

# import math
# from typing import Tuple
# from app.services.fatigue.types import CrackLocation


# def calculate_weld_Mk_factors(
#     L: float,
#     B: float,
#     z: float = 0.15,
#     crack_location: CrackLocation = CrackLocation.EXTERNAL,
# ) -> Tuple[float, float, float, float]:
#     """
#     Calculate weld Mk factors for 2D solution.
    
#     BS7910 M.11.1.2 - From MATLAB m1112.m
    
#     Args:
#         L: Weld attachment length (mm)
#         B: Wall thickness (mm)
#         z: Distance from weld toe (mm), minimum 0.15mm
#         crack_location: Crack location type
        
#     Returns:
#         (Mkm0, Mkb0, Mkm90, Mkb90) - matches MATLAB return order
#         - 0° (surface): Calculated values
#         - 90° (deepest): Always 1.0 for 2D solution
#     """
#     # Embedded flaws don't see weld toe effects
#     if crack_location in (CrackLocation.EMBEDDED, CrackLocation.EMBEDDED_PLATE):
#         return 1.0, 1.0, 1.0, 1.0
    
#     # =======================================================================
#     # INITIALIZATION (MATLAB lines 20-24)
#     # =======================================================================
#     Mkm0 = 1.0
#     Mkb0 = 1.0
#     Mkm90 = 1.0
#     Mkb90 = 1.0
    
#     # Protect inputs
#     B = max(B, 0.001)
#     L = max(L, 0.001)
    
#     # MATLAB lines 26-31: z minimum check
#     if z < 0.15:
#         z = 0.15
    
#     # Initialize working variables (MATLAB lines 34-35)
#     Mkm = 1.0
#     Mkb = 1.0
    
#     L_over_B = L / B
#     z_over_B = z / B
    
#     # =======================================================================
#     # MEMBRANE Mkm (MATLAB lines 38-55)
#     # CRITICAL: MATLAB uses separate if statements with < and >
#     #           When z/B == threshold, NEITHER executes (Mkm stays at 1)
#     # =======================================================================
#     if L_over_B <= 2:
#         threshold = 0.05 * (L_over_B ** 0.55)
#         if z_over_B < threshold:
#             v = 0.51 * (L_over_B ** 0.27)
#             w = -0.31
#             Mkm = v * (z_over_B ** w)
#         # MATLAB line 43: separate if (not elif!)
#         if z_over_B > threshold:
#             v = 0.83
#             w = -0.15 * (L_over_B ** 0.45)
#             Mkm = v * (z_over_B ** w)
#         # If z_over_B == threshold exactly, Mkm stays at 1.0
#     elif L_over_B > 2:
#         if z_over_B <= 0.073:
#             v = -0.615  # NOTE: Negative - results in Mkm<0, clamped to 1.0 by max()
#             w = -0.31
#             Mkm = v * (z_over_B ** w)
#         # MATLAB line 52: separate if (not elif!)
#         if z_over_B > 0.073:
#             v = 0.83
#             w = -0.20
#             Mkm = v * (z_over_B ** w)
    
#     # =======================================================================
#     # BENDING Mkb (MATLAB lines 58-73)
#     # Uses <= and > so no gap at boundary
#     # =======================================================================
#     if L_over_B <= 1:
#         threshold = 0.03 * (L_over_B ** 0.55)
#         if z_over_B <= threshold:
#             v = 0.45 * (L_over_B ** 0.21)
#             w = -0.31
#             Mkb = v * (z_over_B ** w)
#         # MATLAB line 65: separate if (not elif!)
#         if z_over_B > threshold:
#             v = 0.68
#             w = -0.19 * (L_over_B ** 0.21)
#             Mkb = v * (z_over_B ** w)
#     elif L_over_B > 1:
#         if z_over_B <= 0.03:
#             v = 0.45
#             w = -0.31
#             Mkb = v * (z_over_B ** w)
#         # MATLAB line 70: separate if (not elif!)
#         if z_over_B > 0.03:
#             v = 0.68
#             w = -0.19
#             Mkb = v * (z_over_B ** w)
    
#     # =======================================================================
#     # CLAMP TO MINIMUM OF 1.0 (MATLAB lines 75-76)
#     # =======================================================================
#     Mkb = max(Mkb, 1.0)
#     Mkm = max(Mkm, 1.0)
    
#     # 2D Solution: deepest point = 1 (MATLAB lines 77-78)
#     # NOTE: Line 78 has typo "Mbm90=1" but Mkm90 already initialized to 1
#     Mkb90 = 1.0
#     Mkm90 = 1.0  # MATLAB has typo: Mbm90=1
    
#     # Assign surface values (MATLAB lines 79-80)
#     Mkb0 = Mkb
#     Mkm0 = Mkm
    
#     # Return in MATLAB order: Mkm0, Mkb0, Mkm90, Mkb90
#     return Mkm0, Mkb0, Mkm90, Mkb90




# app/services/fatigue/bs7910/weld_factors.py
"""
Weld toe stress intensity correction factors (Mk).
BS7910 M.11.1.2 - 2D FE solution for weld toe flaws.
From MATLAB m1112.m and evalFlawSize3.m
"""

import math
from typing import Tuple
from app.services.fatigue.types import CrackLocation


def calculate_weld_Mk_factors(
    L: float,
    B: float,
    z: float = 0.15,
    crack_location: CrackLocation = CrackLocation.EXTERNAL,
) -> Tuple[float, float, float, float]:
    """
    Calculate weld Mk factors for 2D solution.
    
    BS7910 M.11.1.2 - From MATLAB m1112.m
    
    Args:
        L: Weld attachment length (mm)
        B: Wall thickness (mm)
        z: Distance from weld toe (mm), minimum 0.15mm
        crack_location: Crack location type
        
    Returns:
        (Mkm0, Mkb0, Mkm90, Mkb90) - matches MATLAB return order
        - 0° (surface): Calculated values
        - 90° (deepest): Always 1.0 for 2D solution
    """
    # =======================================================================
    # SPECIAL CASES: All Mk = 1.0
    # MATLAB evalFlawSize3.m overrides Mk to 1.0 for these crack types
    # =======================================================================
    
    # EMBEDDED: MATLAB lines 72-73: Mkm0=1; Mkb0=1; Mkm90=1; Mkb90=1;
    # PLATE: MATLAB lines 88-91: Mkm0=1; Mkb0=1; Mkm90=1; Mkb90=1;
    # EMBEDDEDPLATE: MATLAB line 96: Mkm0=1; Mkb0=1; Mkm90=1; Mkb90=1;
    # if crack_location in (CrackLocation.EMBEDDED, 
    #                       CrackLocation.EMBEDDED_PLATE, 
    #                       CrackLocation.PLATE):
    #     return 1.0, 1.0, 1.0, 1.0

    if crack_location in (CrackLocation.EMBEDDED, CrackLocation.PLATE):
        return 1.0, 1.0, 1.0, 1.0
    
    # =======================================================================
    # INITIALIZATION (MATLAB lines 20-24)
    # =======================================================================
    Mkm0 = 1.0
    Mkb0 = 1.0
    Mkm90 = 1.0
    Mkb90 = 1.0
    
    # Protect inputs
    B = max(B, 0.001)
    L = max(L, 0.001)
    
    # MATLAB lines 26-31: z minimum check
    if z < 0.15:
        z = 0.15
    
    # Initialize working variables (MATLAB lines 34-35)
    Mkm = 1.0
    Mkb = 1.0
    
    L_over_B = L / B
    z_over_B = z / B
    
    # =======================================================================
    # MEMBRANE Mkm (MATLAB lines 38-55)
    # CRITICAL: MATLAB uses separate if statements with < and >
    #           When z/B == threshold, NEITHER executes (Mkm stays at 1)
    # =======================================================================
    if L_over_B <= 2:
        threshold = 0.05 * (L_over_B ** 0.55)
        if z_over_B < threshold:
            v = 0.51 * (L_over_B ** 0.27)
            w = -0.31
            Mkm = v * (z_over_B ** w)
        # MATLAB line 43: separate if (not elif!)
        if z_over_B > threshold:
            v = 0.83
            w = -0.15 * (L_over_B ** 0.45)
            Mkm = v * (z_over_B ** w)
        # If z_over_B == threshold exactly, Mkm stays at 1.0
    elif L_over_B > 2:
        if z_over_B <= 0.073:
            v = -0.615  # NOTE: Negative - results in Mkm<0, clamped to 1.0 by max()
            w = -0.31
            Mkm = v * (z_over_B ** w)
        # MATLAB line 52: separate if (not elif!)
        if z_over_B > 0.073:
            v = 0.83
            w = -0.20
            Mkm = v * (z_over_B ** w)
    
    # =======================================================================
    # BENDING Mkb (MATLAB lines 58-73)
    # =======================================================================
    if L_over_B <= 1:
        threshold = 0.03 * (L_over_B ** 0.55)
        if z_over_B <= threshold:
            v = 0.45 * (L_over_B ** 0.21)
            w = -0.31
            Mkb = v * (z_over_B ** w)
        # MATLAB line 65: separate if (not elif!)
        if z_over_B > threshold:
            v = 0.68
            w = -0.19 * (L_over_B ** 0.21)
            Mkb = v * (z_over_B ** w)
    elif L_over_B > 1:
        if z_over_B <= 0.03:
            v = 0.45
            w = -0.31
            Mkb = v * (z_over_B ** w)
        # MATLAB line 70: separate if (not elif!)
        if z_over_B > 0.03:
            v = 0.68
            w = -0.19
            Mkb = v * (z_over_B ** w)
    
    # =======================================================================
    # CLAMP TO MINIMUM OF 1.0 (MATLAB lines 75-76)
    # =======================================================================
    Mkb = max(Mkb, 1.0)
    Mkm = max(Mkm, 1.0)
    
    # 2D Solution: deepest point = 1 (MATLAB lines 77-78)
    # NOTE: Line 78 has typo "Mbm90=1" but Mkm90 already initialized to 1
    Mkb90 = 1.0
    Mkm90 = 1.0  # MATLAB has typo: Mbm90=1
    
    # Assign surface values (MATLAB lines 79-80)
    Mkb0 = Mkb
    Mkm0 = Mkm
    
    # Return in MATLAB order: Mkm0, Mkb0, Mkm90, Mkb90
    return Mkm0, Mkb0, Mkm90, Mkb90