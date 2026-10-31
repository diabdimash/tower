# app/services/fatigue/validators.py
"""
Input validation functions for fatigue module.
Based on BS7910 limits and checkCrackDimLimits MATLAB function.
"""

from typing import List, Tuple, Optional
from .types import (
    PipeGeometry, MaterialProperties, InitialCrack, 
    CrackLocation, FatigueSessionConfig, JointDefinition
)
from .constants import LIMITS


def validate_geometry(geometry: PipeGeometry) -> List[str]:
    """Validate pipe geometry parameters."""
    errors = []
    
    od = geometry.outer_diameter_mm
    wt = geometry.wall_thickness_mm
    
    if od <= 0:
        errors.append("Outer diameter must be positive")
    elif od < LIMITS['min_diameter_mm'] or od > LIMITS['max_diameter_mm']:
        errors.append(f"Outer diameter must be between {LIMITS['min_diameter_mm']} and {LIMITS['max_diameter_mm']} mm")
    
    if wt <= 0:
        errors.append("Wall thickness must be positive")
    elif wt < LIMITS['min_wall_thickness_mm'] or wt > LIMITS['max_wall_thickness_mm']:
        errors.append(f"Wall thickness must be between {LIMITS['min_wall_thickness_mm']} and {LIMITS['max_wall_thickness_mm']} mm")
    
    if wt >= od / 2:
        errors.append("Wall thickness must be less than radius")
    
    return errors


def validate_material(material: MaterialProperties) -> List[str]:
    """Validate material properties."""
    errors = []
    
    if material.yield_strength_mpa <= 0:
        errors.append("Yield strength must be positive")
    elif material.yield_strength_mpa < LIMITS['min_yield_mpa'] or material.yield_strength_mpa > LIMITS['max_yield_mpa']:
        errors.append(f"Yield strength should be between {LIMITS['min_yield_mpa']} and {LIMITS['max_yield_mpa']} MPa")
    
    if material.ultimate_strength_mpa <= 0:
        errors.append("Ultimate strength must be positive")
    elif material.ultimate_strength_mpa < material.yield_strength_mpa:
        errors.append("Ultimate strength must be >= yield strength")
    
    if material.elastic_modulus_mpa <= 0:
        errors.append("Elastic modulus must be positive")
    
    if not 0 < material.poisson_ratio < 0.5:
        errors.append("Poisson ratio must be between 0 and 0.5")
    
    if material.ctod_mm <= 0:
        errors.append("CTOD must be positive")
    
    return errors


def validate_crack_dimensions(
    crack: InitialCrack,
    geometry: PipeGeometry,
    location: CrackLocation
) -> Tuple[bool, str]:
    """
    Validate crack dimensions against BS7910 limits.
    Based on MATLAB checkCrackDimLimits.m
    
    Returns:
        (is_valid, error_message)
    """
    a = crack.depth_mm
    two_c = crack.length_mm
    c = crack.half_length_mm
    p = crack.embedment_mm
    
    B = geometry.wall_thickness_mm
    Ri = geometry.inner_radius_mm
    W = geometry.width_mm
    
    # Basic checks
    if a <= 0 or two_c <= 0:
        return False, f"Crack dimensions must be positive: a={a}, 2c={two_c}"
    
    if a >= B:
        return False, f"Crack depth ({a:.3f} mm) >= wall thickness ({B:.3f} mm)"
    
    location_name = location.matlab_name
    
    # =======================================================================
    # EXTERNAL - BS7910 M.7.3.4
    # =======================================================================
    if location_name == 'EXTERNAL':
        if a / B > 0.8:
            return False, f"EXTERNAL: a/B ({a/B:.3f}) > 0.8"
        
        if two_c > 0.8 * W:
            return False, f"EXTERNAL: 2c ({two_c:.1f}) > 0.8*W ({0.8*W:.1f})"
        
        a_2c = a / two_c
        if not (0 < a_2c <= 1):
            return False, f"EXTERNAL: a/2c ({a_2c:.3f}) must be in (0, 1]"
        
        if 0 < a_2c <= 0.1:
            limit = 1.25 * (a / c + 0.6)
            if a / B >= limit:
                return False, f"EXTERNAL: a/B ({a/B:.3f}) >= 1.25*(a/c+0.6) ({limit:.3f})"
        elif 0.1 < a_2c <= 1.0:
            if a / B >= 1.0:
                return False, f"EXTERNAL: a/B ({a/B:.3f}) >= 1.0"
    
    # =======================================================================
    # INTERNAL - BS7910 M.7.3.2
    # =======================================================================
    elif location_name == 'INTERNAL':
        if a / B > 0.8:
            return False, f"INTERNAL: a/B ({a/B:.3f}) > 0.8"
        
        # MATLAB: a/c must be in [0.1, 1.0]
        a_c = a / c
        if a_c > 1:
            return False, f"INTERNAL: a/c ({a_c:.3f}) > 1"
        if a_c < 0.1:
            return False, f"INTERNAL: a/c ({a_c:.3f}) < 0.1"
        
        # MATLAB: B/Ri must be in [0.1, 0.2]
        B_Ri = B / Ri
        if B_Ri > 0.2:
            return False, f"INTERNAL: B/Ri ({B_Ri:.3f}) > 0.2"
        if B_Ri < 0.1:
            return False, f"INTERNAL: B/Ri ({B_Ri:.3f}) < 0.1"
    
    # =======================================================================
    # EMBEDDED - BS7910 M.7.3.6
    # CRITICAL: Uses a_half = a/2 for ratio checks
    # =======================================================================
    elif location_name == 'EMBEDDED':
        a_half = a / 2  # MATLAB: a = a/2 at start
        Bprime = a + 2 * p  # Uses ORIGINAL a, not halved!
        
        # Check: (a/2)/(2c) must be <= 1
        ratio = a_half / two_c
        if ratio > 1:
            return False, f"EMBEDDED: (a/2)/(2c) ({ratio:.3f}) > 1"
        
        # Regime-dependent a/Bprime check
        if ratio <= 0.1:
            # Regime 1: (a/2)/Bprime <= 0.625*((a/2)/c + 0.6)
            limit = 0.625 * (a_half / c + 0.6)
            if a_half / Bprime > limit:
                return False, f"EMBEDDED: (a/2)/Bprime ({a_half/Bprime:.3f}) > 0.625*((a/2)/c+0.6) ({limit:.3f})"
        else:
            # Regime 2 (0.1 < ratio <= 1.0): (a/2)/Bprime < 1.0
            if a_half / Bprime >= 1.0:
                return False, f"EMBEDDED: (a/2)/Bprime ({a_half/Bprime:.3f}) >= 1.0"
        
        # 2c/W check
        if two_c / W > 0.5:
            return False, f"EMBEDDED: 2c/W ({two_c/W:.3f}) > 0.5"
        
        # Through-wall check
        if a + 2 * p >= B:
            return False, f"EMBEDDED: a+2p ({a + 2*p:.3f}) >= B ({B:.3f})"
    
    # =======================================================================
    # PLATE - BS7910 M.4.1 (Surface flaw in plate)
    # =======================================================================
    elif location_name == 'PLATE':
        if two_c > 0.8 * W:
            return False, f"PLATE: 2c ({two_c:.1f}) > 0.8*W ({0.8*W:.1f})"
        
        a_2c = a / two_c
        if not (0 < a_2c <= 1):
            return False, f"PLATE: a/2c ({a_2c:.3f}) must be in (0, 1]"
        
        if 0 < a_2c <= 0.1:
            limit = 1.25 * (a / c + 0.6)
            if a / B >= limit:
                return False, f"PLATE: a/B ({a/B:.3f}) >= 1.25*(a/c+0.6) ({limit:.3f})"
        elif 0.1 < a_2c <= 1.0:
            if a / B >= 1.0:
                return False, f"PLATE: a/B ({a/B:.3f}) >= 1.0"
    
    # =======================================================================
    # EMBEDDED_PLATE - BS7910 M.4.3 (Embedded flaw in plate)
    # NOTE: Does NOT halve 'a' unlike cylinder EMBEDDED
    # =======================================================================
    elif location_name == 'EMBEDDEDPLATE':
        Bprime = 2 * a + 2 * p  # Different from EMBEDDED: uses 2a + 2p
        
        # Check: a/(2c) must be <= 1 (uses full 'a', not halved)
        ratio = a / two_c
        if ratio > 1:
            return False, f"EMBEDDEDPLATE: a/(2c) ({ratio:.3f}) > 1"
        
        # 2c/W check
        if two_c / W > 0.5:
            return False, f"EMBEDDEDPLATE: 2c/W ({two_c/W:.3f}) > 0.5"
        
        # Through-wall check
        if 2 * a + 2 * p >= B:
            return False, f"EMBEDDEDPLATE: 2a+2p ({2*a + 2*p:.3f}) >= B ({B:.3f})"
    
    return True, "OK"


def validate_joint(
    joint: JointDefinition,
    geometry: PipeGeometry
) -> List[str]:
    """Validate a complete joint definition."""
    errors = []
    
    # Basic joint validation
    if not joint.joint_id:
        errors.append("Joint ID is required")
    
    # Crack dimension validation
    is_valid, msg = validate_crack_dimensions(
        joint.initial_crack,
        geometry,
        joint.crack_location
    )
    if not is_valid:
        errors.append(msg)
    
    return errors


def validate_session_config(config: FatigueSessionConfig) -> List[str]:
    """Validate complete session configuration."""
    errors = []
    
    # Geometry
    errors.extend(validate_geometry(config.geometry))
    
    # Materials
    pp_errors = validate_material(config.material_pipe_pipe)
    for e in pp_errors:
        errors.append(f"Pipe-Pipe material: {e}")
    
    pf_errors = validate_material(config.material_pipe_flange)
    for e in pf_errors:
        errors.append(f"Pipe-Flange material: {e}")
    
    # Analysis control
    if config.analysis_control.n_blocks < 1:
        errors.append("n_blocks must be at least 1")
    if config.analysis_control.n_increments < 1:
        errors.append("n_increments must be at least 1")
    if config.analysis_control.max_years < 1:
        errors.append("max_years must be at least 1")
    
    return errors