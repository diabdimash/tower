# app/services/fatigue/fad_constants.py
"""
FAD (Failure Assessment Diagram) Constants - Single Source of Truth

All default values for FAD assessment are defined HERE.
Change these values to update defaults across the entire application.
No database migrations required - NULL in database means "use these defaults".

IMPORTANT: These values ONLY affect the static FAD limit check!
They do NOT affect crack growth rates (histogram stresses do that).

References:
- MATLAB UnstableFractureInputData.m: Pm0 = 0.8 * 555 = 444 MPa
- MATLAB d1d.m line 25: km = 1.1; %from 2h report
"""

# ===============================================================================
# DESIGN YIELD STRENGTH
# ===============================================================================
# MATLAB UnstableFractureInputData.m: Yield = [555 529]; % [pipe-pipe, pipe-flange]
# Currently uses pipe-pipe value for all calculations

DESIGN_YIELD_MPA = 555.0  # MPa - base yield strength


# ===============================================================================
# STATIC FAD DESIGN STRESSES
# ===============================================================================
# These are used in _check_static_fad_limit() to determine Kr_lim, Lr_lim
# They determine WHEN the crack becomes unstable (failure criterion)
# They do NOT affect crack growth rate calculations

PM0_FACTOR = 0.8  # Multiplier for design yield
PM0_DEFAULT = PM0_FACTOR * DESIGN_YIELD_MPA  # = 444.0 MPa

PB0_DEFAULT = 0.0  # MPa - static design bending stress


# ===============================================================================
# MISALIGNMENT FACTOR
# ===============================================================================
# MATLAB d1d.m line 25: km = 1.1; %from 2h report
# Used in effective bending calculation: Pb_eff = Pb + (km - 1) * Pm

KM_DEFAULT = 1.1


# ===============================================================================
# HELPER FUNCTION
# ===============================================================================

def get_default_fad_constants() -> dict:
    """
    Get all FAD constants with their default values.
    
    Used by:
    - FatigueSession.get_fad_constants() when database values are NULL
    - UI to show default values for reference
    - Reset functionality
    
    Returns:
        dict with pm0_mpa, pb0_mpa, km_misalignment, design_yield_mpa
    """
    return {
        'pm0_mpa': PM0_DEFAULT,
        'pb0_mpa': PB0_DEFAULT,
        'km_misalignment': KM_DEFAULT,
        'design_yield_mpa': DESIGN_YIELD_MPA,
        'pm0_factor': PM0_FACTOR,
    }


# ===============================================================================
# USAGE EXAMPLES
# ===============================================================================
"""
In types.py / FatigueSession:

    from app.services.fatigue.fad_constants import PM0_DEFAULT, PB0_DEFAULT, KM_DEFAULT
    
    def get_fad_constants(self) -> dict:
        return {
            'pm0_mpa': self.primary_membrane_mpa if self.primary_membrane_mpa is not None else PM0_DEFAULT,
            'pb0_mpa': self.primary_bending_mpa if self.primary_bending_mpa is not None else PB0_DEFAULT,
            'km_misalignment': self.km_misalignment if self.km_misalignment is not None else KM_DEFAULT,
        }

"""