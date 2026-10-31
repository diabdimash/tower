# # app/screens/fatigue/shared/ui_rules.py
# """
# UI Rules for Fatigue Module Field Dependencies.

# This module defines all the logical dependencies between input fields
# and provides helper functions to determine field states based on selections.

# DEPENDENCIES:
# - Weld Type (A/B/C) -> Material tabs, SCF tabs, refPm ratio
# - Crack Location -> Embedment field, Weld L field, Mk factors
# - Environment -> Cathodic Protection field
# """

# from dataclasses import dataclass, field
# from typing import Optional, Any

# from app.services.fatigue.types import (
#     CrackLocation, WeldType, Environment, CathodicProtection
# )


# @dataclass
# class FieldState:
#     """State of a single UI field."""
#     enabled: bool = True
#     required: bool = False
#     visible: bool = True
#     value: Optional[Any] = None
#     note: Optional[str] = None


# @dataclass
# class TabState:
#     """State of a tab panel."""
#     enabled: bool = True
#     active: bool = False
#     note: Optional[str] = None


# @dataclass
# class UIFieldsState:
#     """Complete UI state for all fatigue input fields."""
    
#     # Material & SCF tabs
#     material_pp_tab: TabState = field(default_factory=lambda: TabState(enabled=True, active=True))
#     material_pf_tab: TabState = field(default_factory=lambda: TabState(enabled=False, active=False))
#     scf_pp_tab: TabState = field(default_factory=lambda: TabState(enabled=True, active=True))
#     scf_pf_tab: TabState = field(default_factory=lambda: TabState(enabled=False, active=False))
    
#     # Crack inputs
#     embedment_p: FieldState = field(default_factory=lambda: FieldState(enabled=False))
    
#     # Weld geometry
#     weld_attachment_length: FieldState = field(default_factory=FieldState)
    
#     # Environment
#     cathodic_protection: FieldState = field(default_factory=FieldState)
    
#     # Loading ratios
#     ref_membrane_ratio_pp: FieldState = field(default_factory=lambda: FieldState(enabled=True))
#     ref_membrane_ratio_pf: FieldState = field(default_factory=lambda: FieldState(enabled=False))
    
#     # Info messages
#     active_material_note: str = "Using Pipe-Pipe: σy=555 MPa, refPm=0.80"
#     crack_location_note: str = ""
#     mk_note: str = "Mk calculated from BS7910 M.11.1.2"
#     environment_note: str = ""
    
#     # Active values
#     active_material_set: str = "Pipe-Pipe"
#     active_sigma_y: float = 555.0
#     active_ref_pm: float = 0.80
#     active_tab_index: int = 0  # 0=PP, 1=PF


# def compute_ui_state(
#     weld_type: WeldType,
#     crack_location: CrackLocation,
#     environment: Environment,
#     pp_yield: float = 555.0,
#     pf_yield: float = 529.0,
# ) -> UIFieldsState:
#     """
#     Compute complete UI state based on current selections.
    
#     Call this whenever weld_type, crack_location, or environment changes.
#     """
#     state = UIFieldsState()
    
#     # ===================================================================
#     # WELD TYPE RULES
#     # ===================================================================
#     is_pipe_pipe = weld_type.uses_pipe_pipe_properties
    
#     state.material_pp_tab = TabState(
#         enabled=is_pipe_pipe,
#         active=is_pipe_pipe,
#         note="Active" if is_pipe_pipe else "Not used for this weld type"
#     )
#     state.material_pf_tab = TabState(
#         enabled=not is_pipe_pipe,
#         active=not is_pipe_pipe,
#         note="Active" if not is_pipe_pipe else "Not used for this weld type"
#     )
    
#     state.scf_pp_tab = TabState(
#         enabled=is_pipe_pipe,
#         active=is_pipe_pipe,
#         note="Active" if is_pipe_pipe else "Not used"
#     )
#     state.scf_pf_tab = TabState(
#         enabled=not is_pipe_pipe,
#         active=not is_pipe_pipe,
#         note="Active" if not is_pipe_pipe else "Not used"
#     )
    
#     state.ref_membrane_ratio_pp = FieldState(enabled=is_pipe_pipe)
#     state.ref_membrane_ratio_pf = FieldState(enabled=not is_pipe_pipe)
    
#     state.active_tab_index = 0 if is_pipe_pipe else 1
#     if is_pipe_pipe:
#         state.active_material_set = "Pipe-Pipe"
#         state.active_sigma_y = pp_yield
#         state.active_ref_pm = 0.80
#         state.active_material_note = f"Using Pipe-Pipe: σy={pp_yield:.0f} MPa, refPm=0.80"
#     else:
#         state.active_material_set = "Pipe-Flange"
#         state.active_sigma_y = pf_yield
#         state.active_ref_pm = 0.67
#         state.active_material_note = f"Using Pipe-Flange: σy={pf_yield:.0f} MPa, refPm=0.67"
    
#     # ===================================================================
#     # CRACK LOCATION RULES
#     # ===================================================================
#     is_embedded = crack_location.is_embedded
    
#     if is_embedded:
#         state.embedment_p = FieldState(
#             enabled=True,
#             required=True,
#             note="Required for embedded flaws"
#         )
#         state.weld_attachment_length = FieldState(
#             enabled=False,
#             note="Not used: Mk=1.0 for embedded"
#         )
#         state.mk_note = "Mk = 1.0 (embedded flaws)"
#     else:
#         state.embedment_p = FieldState(
#             enabled=False,
#             value=0.0,
#             note="N/A for surface flaws"
#         )
#         state.weld_attachment_length = FieldState(
#             enabled=True,
#             note="For Mk calculation"
#         )
#         state.mk_note = "Mk from BS7910 M.11.1.2"
    
#     location_notes = {
#         CrackLocation.EXTERNAL: "External surface -> outer radius (ro)",
#         CrackLocation.INTERNAL: "Internal surface -> inner radius (ri)",
#         CrackLocation.EMBEDDED: "Embedded -> Mk=1.0, p required",
#         CrackLocation.PLATE: "Plate surface -> flat plate equations",
#         CrackLocation.EMBEDDED_PLATE: "Embedded plate -> Mk=1.0, p required",
#     }
#     state.crack_location_note = location_notes.get(crack_location, "")
    
#     # ===================================================================
#     # ENVIRONMENT RULES
#     # ===================================================================
#     is_marine = (environment == Environment.MARINE)
    
#     if is_marine:
#         state.cathodic_protection = FieldState(
#             enabled=True,
#             required=True,
#             note="Required for marine"
#         )
#         state.environment_note = "Marine - select CP level"
#     else:
#         state.cathodic_protection = FieldState(
#             enabled=False,
#             value=CathodicProtection.FREE.value,
#             note="N/A for air"
#         )
#         state.environment_note = "Air environment"
    
#     return state


# # Convenience functions
# def get_active_tab_index(weld_type: WeldType) -> int:
#     """Get which tab should be active (0=PP, 1=PF)."""
#     return 0 if weld_type.uses_pipe_pipe_properties else 1


# def should_enable_embedment(crack_location: CrackLocation) -> bool:
#     """Check if embedment field should be enabled."""
#     return crack_location.is_embedded


# def should_enable_cathodic(environment: Environment) -> bool:
#     """Check if cathodic protection should be enabled."""
#     return environment == Environment.MARINE


# def should_enable_weld_length(crack_location: CrackLocation) -> bool:
#     """Check if weld attachment length should be enabled."""
#     return not crack_location.is_embedded



























# # app/screens/fatigue/shared/ui_rules.py
# """
# UI Rules for Fatigue Module Field Dependencies.

# This module defines all the logical dependencies between input fields
# and provides helper functions to determine field states based on selections.

# DEPENDENCIES:
# - Weld Type (A/B/C) -> Material tabs, SCF tabs, refPm ratio
# - Crack Location -> Embedment field, Weld L field, Mk factors
# - Environment -> Cathodic Protection field
# """

# from dataclasses import dataclass, field
# from typing import Optional, Any

# from app.services.fatigue.types import (
#     CrackLocation, WeldType, Environment, CathodicProtection
# )


# @dataclass
# class FieldState:
#     """State of a single UI field."""
#     enabled: bool = True
#     required: bool = False
#     visible: bool = True
#     value: Optional[Any] = None
#     note: Optional[str] = None


# @dataclass
# class TabState:
#     """State of a tab panel."""
#     enabled: bool = True
#     active: bool = False
#     note: Optional[str] = None


# @dataclass
# class UIFieldsState:
#     """Complete UI state for all fatigue input fields."""
    
#     # Material & SCF tabs
#     material_pp_tab: TabState = field(default_factory=lambda: TabState(enabled=True, active=True))
#     material_pf_tab: TabState = field(default_factory=lambda: TabState(enabled=False, active=False))
#     scf_pp_tab: TabState = field(default_factory=lambda: TabState(enabled=True, active=True))
#     scf_pf_tab: TabState = field(default_factory=lambda: TabState(enabled=False, active=False))
    
#     # Crack inputs
#     embedment_p: FieldState = field(default_factory=lambda: FieldState(enabled=False))
    
#     # Weld geometry
#     weld_attachment_length: FieldState = field(default_factory=FieldState)
    
#     # Environment
#     cathodic_protection: FieldState = field(default_factory=FieldState)
    
#     # Loading ratios
#     ref_membrane_ratio_pp: FieldState = field(default_factory=lambda: FieldState(enabled=True))
#     ref_membrane_ratio_pf: FieldState = field(default_factory=lambda: FieldState(enabled=False))
    
#     # Info messages
#     active_material_note: str = "Using Pipe-Pipe: σy=555 MPa, refPm=0.80"
#     crack_location_note: str = ""
#     mk_note: str = "Mk calculated from BS7910 M.11.1.2"
#     environment_note: str = ""
    
#     # Active values
#     active_material_set: str = "Pipe-Pipe"
#     active_sigma_y: float = 555.0
#     active_ref_pm: float = 0.80
#     active_tab_index: int = 0  # 0=PP, 1=PF


# def compute_ui_state(
#     weld_type: WeldType,
#     crack_location: CrackLocation,
#     environment: Environment,
#     pp_yield: float = 555.0,
#     pf_yield: float = 529.0,
# ) -> UIFieldsState:
#     """
#     Compute complete UI state based on current selections.
    
#     Call this whenever weld_type, crack_location, or environment changes.
#     """
#     state = UIFieldsState()
    
#     # ===================================================================
#     # WELD TYPE RULES
#     # ===================================================================
#     is_pipe_pipe = weld_type.uses_pipe_pipe_properties
    
#     state.material_pp_tab = TabState(
#         enabled=is_pipe_pipe,
#         active=is_pipe_pipe,
#         note="Active" if is_pipe_pipe else "Not used for this weld type"
#     )
#     state.material_pf_tab = TabState(
#         enabled=not is_pipe_pipe,
#         active=not is_pipe_pipe,
#         note="Active" if not is_pipe_pipe else "Not used for this weld type"
#     )
    
#     state.scf_pp_tab = TabState(
#         enabled=is_pipe_pipe,
#         active=is_pipe_pipe,
#         note="Active" if is_pipe_pipe else "Not used"
#     )
#     state.scf_pf_tab = TabState(
#         enabled=not is_pipe_pipe,
#         active=not is_pipe_pipe,
#         note="Active" if not is_pipe_pipe else "Not used"
#     )
    
#     state.ref_membrane_ratio_pp = FieldState(enabled=is_pipe_pipe)
#     state.ref_membrane_ratio_pf = FieldState(enabled=not is_pipe_pipe)
    
#     state.active_tab_index = 0 if is_pipe_pipe else 1
#     if is_pipe_pipe:
#         state.active_material_set = "Pipe-Pipe"
#         state.active_sigma_y = pp_yield
#         state.active_ref_pm = 0.80
#         state.active_material_note = f"Using Pipe-Pipe: σy={pp_yield:.0f} MPa, refPm=0.80"
#     else:
#         state.active_material_set = "Pipe-Flange"
#         state.active_sigma_y = pf_yield
#         state.active_ref_pm = 0.67
#         state.active_material_note = f"Using Pipe-Flange: σy={pf_yield:.0f} MPa, refPm=0.67"
    
#     # ===================================================================
#     # CRACK LOCATION RULES
#     # ===================================================================
#     is_embedded = crack_location.is_embedded
    
#     uses_mk_one = crack_location in (
#         CrackLocation.EMBEDDED, 
#         CrackLocation.EMBEDDED_PLATE, 
#         CrackLocation.PLATE
#     )
    
#     # if is_embedded:
#     #     state.embedment_p = FieldState(
#     #         enabled=True,
#     #         required=True,
#     #         note="Required for embedded flaws"
#     #     )
#     #     state.weld_attachment_length = FieldState(
#     #         enabled=False,
#     #         note="Not used: Mk=1.0 for embedded"
#     #     )
#     #     state.mk_note = "Mk = 1.0 (embedded flaws)"
#     # else:
#     #     state.embedment_p = FieldState(
#     #         enabled=False,
#     #         value=0.0,
#     #         note="N/A for surface flaws"
#     #     )
#     #     state.weld_attachment_length = FieldState(
#     #         enabled=True,
#     #         note="For Mk calculation"
#     #     )
#     #     state.mk_note = "Mk from BS7910 M.11.1.2"

#     if is_embedded:
#         state.embedment_p = FieldState(
#             enabled=True,
#             required=True,
#             visible=True,
#             note="Required for embedded flaws"
#         )
#     else:
#         state.embedment_p = FieldState(
#             enabled=False,
#             required=False,
#             visible=False,
#             value=0.0,
#             note="N/A for surface flaws"
#         )
    
#     if uses_mk_one:
#         state.weld_attachment_length = FieldState(
#             enabled=False,
#             note="Not used: Mk=1.0 for this crack type"
#         )
#         state.mk_note = "Mk = 1.0 (embedded/plate flaws)"
#     else:
#         state.weld_attachment_length = FieldState(
#             enabled=True,
#             note="For Mk calculation per BS7910 M.11.1.2"
#         )
#         state.mk_note = "Mk calculated from weld geometry"

#     location_notes = {
#         CrackLocation.EXTERNAL: "External surface -> outer radius (ro)",
#         CrackLocation.INTERNAL: "Internal surface -> inner radius (ri)",
#         CrackLocation.EMBEDDED: "Embedded -> Mk=1.0, p required",
#         CrackLocation.PLATE: "Plate surface -> flat plate equations",
#         CrackLocation.EMBEDDED_PLATE: "Embedded plate -> Mk=1.0, p required",
#     }
#     state.crack_location_note = location_notes.get(crack_location, "")
    
#     # ===================================================================
#     # ENVIRONMENT RULES
#     # ===================================================================
#     is_marine = (environment == Environment.MARINE)
    
#     if is_marine:
#         state.cathodic_protection = FieldState(
#             enabled=True,
#             required=True,
#             note="Required for marine"
#         )
#         state.environment_note = "Marine - select CP level"
#     else:
#         state.cathodic_protection = FieldState(
#             enabled=False,
#             value=CathodicProtection.FREE.value,
#             note="N/A for air"
#         )
#         state.environment_note = "Air environment"
    
#     return state


# # Convenience functions
# def get_active_tab_index(weld_type: WeldType) -> int:
#     """Get which tab should be active (0=PP, 1=PF)."""
#     return 0 if weld_type.uses_pipe_pipe_properties else 1


# def should_enable_embedment(crack_location: CrackLocation) -> bool:
#     """Check if embedment field should be enabled."""
#     return crack_location.is_embedded


# def should_enable_cathodic(environment: Environment) -> bool:
#     """Check if cathodic protection should be enabled."""
#     return environment == Environment.MARINE


# def should_enable_weld_length(crack_location: CrackLocation) -> bool:
#     """Check if weld attachment length should be enabled."""
#     return not crack_location.is_embedded















# app/screens/fatigue/shared/ui_rules.py
"""
UI Rules for Fatigue Module Field Dependencies.

This module defines all the logical dependencies between input fields
and provides helper functions to determine field states based on selections.

DEPENDENCIES:
- Weld Type (A/B/C) -> Material tabs, SCF tabs, refPm ratio
- Crack Location -> Embedment field, Weld L field, Mk factors
- Environment -> Cathodic Protection field

MATLAB PARITY NOTES:
- Pm0 = 444 MPa ALWAYS (0.8 × 555), regardless of weld type
- Mk = 1.0 for EMBEDDED, EMBEDDED_PLATE, and PLATE
- Mk calculated for EXTERNAL and INTERNAL only
"""

from dataclasses import dataclass, field
from typing import Optional, Any

from app.services.fatigue.types import (
    CrackLocation, WeldType, Environment, CathodicProtection
)


# ===============================================================================
# CONSTANTS (matching MATLAB)
# ===============================================================================

# MATLAB: Pm0 = 0.8 * 555 = 444 MPa (hardcoded in UnstableFractureInputData.m)
PM0_HARDCODED = 444.0
PB0_HARDCODED = 0.0


@dataclass
class FieldState:
    """State of a single UI field."""
    enabled: bool = True
    required: bool = False
    visible: bool = True
    value: Optional[Any] = None
    note: Optional[str] = None


@dataclass
class TabState:
    """State of a tab panel."""
    enabled: bool = True
    active: bool = False
    note: Optional[str] = None


@dataclass
class UIFieldsState:
    """Complete UI state for all fatigue input fields."""
    
    # Material & SCF tabs
    material_pp_tab: TabState = field(default_factory=lambda: TabState(enabled=True, active=True))
    material_pf_tab: TabState = field(default_factory=lambda: TabState(enabled=False, active=False))
    scf_pp_tab: TabState = field(default_factory=lambda: TabState(enabled=True, active=True))
    scf_pf_tab: TabState = field(default_factory=lambda: TabState(enabled=False, active=False))
    
    # Crack inputs
    embedment_p: FieldState = field(default_factory=lambda: FieldState(enabled=False, visible=False))
    
    # Weld geometry
    weld_attachment_length: FieldState = field(default_factory=FieldState)
    
    # Environment
    cathodic_protection: FieldState = field(default_factory=FieldState)
    
    # Loading ratios (for display only - Pm0 is always 444)
    ref_membrane_ratio_pp: FieldState = field(default_factory=lambda: FieldState(enabled=True))
    ref_membrane_ratio_pf: FieldState = field(default_factory=lambda: FieldState(enabled=False))
    
    # Info messages
    active_material_note: str = "Using Pipe-Pipe: σy=555 MPa"
    crack_location_note: str = ""
    mk_note: str = "Mk calculated from BS7910 M.11.1.2"
    environment_note: str = ""
    pm0_note: str = f"Pm₀ = {PM0_HARDCODED:.0f} MPa (fixed per MATLAB)"
    
    # Active values
    active_material_set: str = "Pipe-Pipe"
    active_sigma_y: float = 555.0
    active_ref_pm: float = 0.80
    active_tab_index: int = 0  # 0=PP, 1=PF


def compute_ui_state(
    weld_type: WeldType,
    crack_location: CrackLocation,
    environment: Environment,
    pp_yield: float = 555.0,
    pf_yield: float = 529.0,
) -> UIFieldsState:
    """
    Compute complete UI state based on current selections.
    
    Call this whenever weld_type, crack_location, or environment changes.
    """
    state = UIFieldsState()
    
    # ===================================================================
    # WELD TYPE RULES
    # Determines which Material/SCF tab is active
    # NOTE: Pm0 is ALWAYS 444 MPa regardless of weld type!
    # ===================================================================
    is_pipe_pipe = weld_type.uses_pipe_pipe_properties
    
    state.material_pp_tab = TabState(
        enabled=is_pipe_pipe,
        active=is_pipe_pipe,
        note="Active" if is_pipe_pipe else "Not used for this weld type"
    )
    state.material_pf_tab = TabState(
        enabled=not is_pipe_pipe,
        active=not is_pipe_pipe,
        note="Active" if not is_pipe_pipe else "Not used for this weld type"
    )
    
    state.scf_pp_tab = TabState(
        enabled=is_pipe_pipe,
        active=is_pipe_pipe,
        note="Active" if is_pipe_pipe else "Not used"
    )
    state.scf_pf_tab = TabState(
        enabled=not is_pipe_pipe,
        active=not is_pipe_pipe,
        note="Active" if not is_pipe_pipe else "Not used"
    )
    
    state.ref_membrane_ratio_pp = FieldState(enabled=is_pipe_pipe)
    state.ref_membrane_ratio_pf = FieldState(enabled=not is_pipe_pipe)
    
    state.active_tab_index = 0 if is_pipe_pipe else 1
    if is_pipe_pipe:
        state.active_material_set = "Pipe-Pipe"
        state.active_sigma_y = pp_yield
        state.active_ref_pm = 0.80
        state.active_material_note = f"Using Pipe-Pipe: σy={pp_yield:.0f} MPa"
    else:
        state.active_material_set = "Pipe-Flange"
        state.active_sigma_y = pf_yield
        state.active_ref_pm = 0.67
        state.active_material_note = f"Using Pipe-Flange: σy={pf_yield:.0f} MPa"
    
    # Pm0 is always 444 MPa (hardcoded per MATLAB)
    state.pm0_note = f"Pm₀ = {PM0_HARDCODED:.0f} MPa (fixed)"
    
    # ===================================================================
    # CRACK LOCATION RULES
    # - Embedment (p): only for EMBEDDED and EMBEDDED_PLATE
    # - Mk factors: 1.0 for EMBEDDED, EMBEDDED_PLATE, PLATE
    #               Calculated for EXTERNAL, INTERNAL
    # ===================================================================
    is_embedded = crack_location.is_embedded
    uses_mk_one = crack_location.uses_mk_one  # EMBEDDED, EMBEDDED_PLATE, PLATE
    
    # Embedment field - only for embedded types
    if is_embedded:
        state.embedment_p = FieldState(
            enabled=True,
            required=True,
            visible=True,
            note="Required for embedded flaws"
        )
    else:
        state.embedment_p = FieldState(
            enabled=False,
            required=False,
            visible=False,
            value=0.0,
            note="N/A for surface flaws"
        )
    
    # Weld attachment length - only affects Mk for EXTERNAL/INTERNAL
    if uses_mk_one:
        state.weld_attachment_length = FieldState(
            enabled=False,
            note="Not used: Mk=1.0 for this crack type"
        )
        state.mk_note = "Mk = 1.0 (per MATLAB evalFlawSize3.m)"
    else:
        state.weld_attachment_length = FieldState(
            enabled=True,
            note="For Mk calculation per BS7910 M.11.1.2"
        )
        state.mk_note = "Mk calculated from weld geometry (m1112)"
    
    # Crack location notes
    location_notes = {
        CrackLocation.EXTERNAL: "External surface -> uses m734, p104",
        CrackLocation.INTERNAL: "Internal surface -> uses m732, p102",
        CrackLocation.EMBEDDED: "Embedded cylinder -> uses m736, p106, Mk=1.0",
        CrackLocation.PLATE: "Plate surface -> uses m734, p61, Mk=1.0",
        CrackLocation.EMBEDDED_PLATE: "Embedded plate -> uses m43, p63, Mk=1.0",
    }
    state.crack_location_note = location_notes.get(crack_location, "")
    
    # ===================================================================
    # ENVIRONMENT RULES
    # Cathodic protection only relevant for MARINE environment
    # ===================================================================
    is_marine = (environment == Environment.MARINE)
    
    if is_marine:
        state.cathodic_protection = FieldState(
            enabled=True,
            required=True,
            visible=True,
            note="Required for marine environment"
        )
        state.environment_note = "Marine - select cathodic protection level"
    else:
        state.cathodic_protection = FieldState(
            enabled=False,
            required=False,
            visible=False,
            value=CathodicProtection.FREE.value,
            note="N/A for air environment"
        )
        state.environment_note = "Air environment - Paris law from Table 8.1"
    
    return state


# ===============================================================================
# CONVENIENCE FUNCTIONS
# ===============================================================================

def get_active_tab_index(weld_type: WeldType) -> int:
    """Get which tab should be active (0=PP, 1=PF)."""
    return 0 if weld_type.uses_pipe_pipe_properties else 1


def should_enable_embedment(crack_location: CrackLocation) -> bool:
    """Check if embedment field should be enabled."""
    return crack_location.is_embedded


def should_enable_cathodic(environment: Environment) -> bool:
    """Check if cathodic protection should be enabled."""
    return environment == Environment.MARINE


def should_enable_weld_length(crack_location: CrackLocation) -> bool:
    """
    Check if weld attachment length should be enabled.
    
    Only EXTERNAL and INTERNAL use calculated Mk factors.
    EMBEDDED, EMBEDDED_PLATE, and PLATE all use Mk=1.0.
    """
    return not crack_location.uses_mk_one


def get_pm0() -> float:
    """
    Get Pm0 value (always 444 MPa per MATLAB).
    
    MATLAB UnstableFractureInputData.m: Pm0 = 0.8 * 555 = 444
    """
    return PM0_HARDCODED


def get_pb0() -> float:
    """
    Get Pb0 value (always 0 MPa per MATLAB).
    
    MATLAB UnstableFractureInputData.m: Pb0 = 0
    """
    return PB0_HARDCODED