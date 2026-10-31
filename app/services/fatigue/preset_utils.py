# app/services/fatigue/preset_utils.py
"""
Preset comparison utilities for "Modified" detection.

This module provides utilities to:
1. Compare session values against preset configuration
2. Detect which fields have been modified
3. Generate human-readable modification summaries

Edge Cases Handled:
- Float comparison with tolerance (avoids precision issues)
- None/NULL value comparisons
- Boolean stored as int (0/1 vs True/False)
- Partial presets (not all fields required)
- Deleted presets (handled by caller)
"""

import json
import logging
from typing import TYPE_CHECKING, Dict, Any, Optional, List, Tuple

if TYPE_CHECKING:
    from app.services.fatigue.fatigue_service import FatigueSession

logger = logging.getLogger(__name__)


# ===============================================================================
# PRESET FIELDS - Fields tracked for "Modified" detection
# ===============================================================================

# These fields are stored in presets and compared for modification detection
# Organized by category for maintainability
PRESET_COMPARABLE_FIELDS = [
    # -------------------------------------------------------------------------
    # Geometry
    # -------------------------------------------------------------------------
    'outer_diameter_mm',
    'wall_thickness_mm',
    
    # -------------------------------------------------------------------------
    # Material - Pipe-Pipe (Weld B)
    # -------------------------------------------------------------------------
    'pp_yield_mpa',
    'pp_ultimate_mpa',
    'pp_elastic_modulus_mpa',
    'pp_poisson_ratio',
    'pp_ctod_mm',
    
    # -------------------------------------------------------------------------
    # Material - Pipe-Flange (Weld A/C)
    # -------------------------------------------------------------------------
    'pf_yield_mpa',
    'pf_ultimate_mpa',
    'pf_elastic_modulus_mpa',
    'pf_poisson_ratio',
    'pf_ctod_mm',
    
    # -------------------------------------------------------------------------
    # SCF Values - Pipe-Pipe
    # -------------------------------------------------------------------------
    'scf_pp_ktm',
    'scf_pp_ktb',
    'scf_pp_ksr',
    
    # -------------------------------------------------------------------------
    # SCF Values - Pipe-Flange
    # -------------------------------------------------------------------------
    'scf_pf_ktm',
    'scf_pf_ktb',
    'scf_pf_ksr',
    
    # -------------------------------------------------------------------------
    # Weld Geometry
    # -------------------------------------------------------------------------
    'weld_attachment_length_mm',
    'weld_hi_low_mm',
    'weld_wt_tolerance_percent',
    
    # -------------------------------------------------------------------------
    # Environment
    # -------------------------------------------------------------------------
    'environment',
    'in_weld',
    'cathodic_protection',
    # 'water_depth_ft',
    
    # -------------------------------------------------------------------------
    # Paris Law (custom values - NULL means derive from environment)
    # -------------------------------------------------------------------------
    'paris_C1',
    'paris_m1',
    'paris_C2',
    'paris_m2',
    'paris_delta_K_th',
    'paris_delta_K_trans',
    
    # -------------------------------------------------------------------------
    # FAD Constants
    # -------------------------------------------------------------------------
    'primary_membrane_mpa',
    'primary_bending_mpa',
    'km_misalignment',
    
    # -------------------------------------------------------------------------
    # Loading Ratios
    # -------------------------------------------------------------------------
    'ref_membrane_ratio_pp',
    'ref_membrane_ratio_pf',
    'ref_bending_ratio',
    
    # -------------------------------------------------------------------------
    # Analysis Control
    # -------------------------------------------------------------------------
    'max_years',
    'n_blocks',
    'n_increments',
    'bs7910_version',
    
    # -------------------------------------------------------------------------
    # Histogram
    # -------------------------------------------------------------------------
    # 'histogram_dataset_id',
]

# Fields that are per-session and NOT part of preset comparison
# These are set individually for each session (crack location, dimensions, etc.)
PER_SESSION_FIELDS = [
    'id',
    'name',
    'batch_id',
    'batch_sort_order',
    'weld_type',
    'zone',
    'crack_location',
    'initial_a_mm',
    'initial_2c_mm',
    'embedment_p_mm',
    'applied_preset_id',  # The reference itself is not compared
    'last_analysis_id',
    'inputs_hash',
    'histogram_snapshot_path',
    'created_at',
    'updated_at',
]

# Tolerance for float comparisons (handles floating point precision issues)
FLOAT_TOLERANCE = 1e-6

# Human-readable field names for modification summaries
FIELD_DISPLAY_NAMES = {
    # Geometry
    'outer_diameter_mm': 'Outer Diameter',
    'wall_thickness_mm': 'Wall Thickness',
    
    # Material - Pipe-Pipe
    'pp_yield_mpa': 'Yield (P-P)',
    'pp_ultimate_mpa': 'Ultimate (P-P)',
    'pp_elastic_modulus_mpa': 'Elastic Modulus (P-P)',
    'pp_poisson_ratio': "Poisson's Ratio (P-P)",
    'pp_ctod_mm': 'CTOD (P-P)',
    
    # Material - Pipe-Flange
    'pf_yield_mpa': 'Yield (P-F)',
    'pf_ultimate_mpa': 'Ultimate (P-F)',
    'pf_elastic_modulus_mpa': 'Elastic Modulus (P-F)',
    'pf_poisson_ratio': "Poisson's Ratio (P-F)",
    'pf_ctod_mm': 'CTOD (P-F)',
    
    # SCF
    'scf_pp_ktm': 'SCF Membrane (P-P)',
    'scf_pp_ktb': 'SCF Bending (P-P)',
    'scf_pp_ksr': 'SCF Reference (P-P)',
    'scf_pf_ktm': 'SCF Membrane (P-F)',
    'scf_pf_ktb': 'SCF Bending (P-F)',
    'scf_pf_ksr': 'SCF Reference (P-F)',
    
    # Weld Geometry
    'weld_attachment_length_mm': 'Attachment Length',
    'weld_hi_low_mm': 'Hi-Lo Misalignment',
    'weld_wt_tolerance_percent': 'WT Tolerance',
    
    # Environment
    'environment': 'Environment',
    'in_weld': 'In Weld HAZ',
    'cathodic_protection': 'Cathodic Protection',
    
    # Loading Ratios
    'ref_membrane_ratio_pp': 'Pm/σy (P-P)',
    'ref_membrane_ratio_pf': 'Pm/σy (P-F)',
    'ref_bending_ratio': 'Pb/σy Ratio',
    
    # FAD Constants
    'primary_membrane_mpa': 'Primary Membrane',
    'primary_bending_mpa': 'Primary Bending',
    'km_misalignment': 'Misalignment (km)',
    
    # Analysis
    'max_years': 'Max Years',
    'n_blocks': 'Blocks/Year',
    'n_increments': 'Increments/Bin',
    'bs7910_version': 'BS7910 Version',
    
    # Paris Law
    'paris_C1': 'Paris C₁',
    'paris_m1': 'Paris m₁',
    'paris_C2': 'Paris C₂',
    'paris_m2': 'Paris m₂',
    'paris_delta_K_th': 'ΔK Threshold',
    'paris_delta_K_trans': 'ΔK Transition',
}


# ===============================================================================
# COMPARISON FUNCTIONS
# ===============================================================================

def values_equal(val1: Any, val2: Any, tolerance: float = FLOAT_TOLERANCE) -> bool:
    """
    Compare two values with tolerance for floats.
    
    Handles:
    - Float comparison with tolerance (avoids 0.30000001 != 0.3 issues)
    - None/NULL comparisons
    - Boolean comparisons (including 0/1 vs True/False from SQLite)
    - String comparisons (case-sensitive)
    
    Args:
        val1: First value
        val2: Second value
        tolerance: Tolerance for float comparison
        
    Returns:
        True if values are equal (within tolerance for floats)
    """
    # Handle None cases
    if val1 is None and val2 is None:
        return True
    if val1 is None or val2 is None:
        return False
    
    # Handle boolean - SQLite stores as 0/1, Python may have True/False
    if isinstance(val1, bool) or isinstance(val2, bool):
        return bool(val1) == bool(val2)
    
    # Handle numeric comparison with tolerance
    if isinstance(val1, (int, float)) and isinstance(val2, (int, float)):
        return abs(float(val1) - float(val2)) < tolerance
    
    # Handle strings (case-sensitive)
    if isinstance(val1, str) and isinstance(val2, str):
        return val1 == val2
    
    # Direct comparison for other types
    return val1 == val2


def is_session_modified_from_preset(
    session: 'FatigueSession',
    preset_config: Dict[str, Any]
) -> bool:
    """
    Check if session values differ from preset configuration.
    
    This is the main function used by the UI to determine if the
    "Modified" badge should be shown.
    
    Args:
        session: FatigueSession dataclass instance
        preset_config: Parsed preset config_json dictionary
        
    Returns:
        True if ANY preset field differs from session value
        
    Example:
        >>> preset_config = {'pp_yield_mpa': 555, 'max_years': 60}
        >>> is_modified = is_session_modified_from_preset(session, preset_config)
        >>> if is_modified:
        ...     show_modified_badge()
    """
    for field in PRESET_COMPARABLE_FIELDS:
        # Get session value using getattr (dataclass)
        session_value = getattr(session, field, None)
        
        # Get preset value from dict
        preset_value = preset_config.get(field)
        
        # Skip if field not in preset (preset might be partial/minimal)
        # This allows presets to only store a subset of fields
        if field not in preset_config:
            continue
        
        # Compare with tolerance for floats
        if not values_equal(session_value, preset_value):
            logger.debug(
                f"Field '{field}' modified: "
                f"preset={preset_value} ({type(preset_value).__name__}), "
                f"session={session_value} ({type(session_value).__name__})"
            )
            return True
    
    return False


def get_modified_fields(
    session: 'FatigueSession',
    preset_config: Dict[str, Any]
) -> List[Tuple[str, Any, Any]]:
    """
    Get list of fields that differ between session and preset.
    
    Useful for showing detailed modification information in tooltips
    or modification dialogs.
    
    Args:
        session: FatigueSession dataclass instance
        preset_config: Parsed preset config_json dictionary
        
    Returns:
        List of (field_name, session_value, preset_value) tuples
        
    Example:
        >>> modified = get_modified_fields(session, preset_config)
        >>> for field, sess_val, preset_val in modified:
        ...     print(f"{field}: {preset_val} -> {sess_val}")
    """
    modified = []
    
    for field in PRESET_COMPARABLE_FIELDS:
        session_value = getattr(session, field, None)
        preset_value = preset_config.get(field)
        
        # Skip if field not in preset
        if field not in preset_config:
            continue
        
        if not values_equal(session_value, preset_value):
            modified.append((field, session_value, preset_value))
    
    return modified


def get_modification_summary(
    session: 'FatigueSession',
    preset_config: Dict[str, Any],
    max_fields: int = 3
) -> Optional[str]:
    """
    Get human-readable summary of modifications.
    
    Used for tooltips and quick info displays.
    
    Args:
        session: FatigueSession dataclass instance
        preset_config: Parsed preset config_json dictionary
        max_fields: Maximum number of field names to show
        
    Returns:
        Summary string like "3 fields: Yield (P-P), Max Years, +1 more"
        or None if not modified
        
    Example:
        >>> summary = get_modification_summary(session, preset_config)
        >>> if summary:
        ...     badge.tooltip(summary)
    """
    modified = get_modified_fields(session, preset_config)
    
    if not modified:
        return None
    
    count = len(modified)
    
    # Build field name list
    field_names = []
    for field, _, _ in modified[:max_fields]:
        display_name = FIELD_DISPLAY_NAMES.get(field, field.replace('_', ' ').title())
        field_names.append(display_name)
    
    # Format the summary
    if count == 1:
        return f"Modified: {field_names[0]}"
    elif count <= max_fields:
        return f"{count} fields: {', '.join(field_names)}"
    else:
        remaining = count - max_fields
        return f"{count} fields: {', '.join(field_names)}, +{remaining} more"


def format_modification_details(
    session: 'FatigueSession',
    preset_config: Dict[str, Any]
) -> List[str]:
    """
    Get detailed modification list for display in dialogs.
    
    Args:
        session: FatigueSession dataclass instance
        preset_config: Parsed preset config_json dictionary
        
    Returns:
        List of formatted strings like ["Yield (P-P): 555 -> 560", ...]
    """
    modified = get_modified_fields(session, preset_config)
    
    details = []
    for field, session_value, preset_value in modified:
        display_name = FIELD_DISPLAY_NAMES.get(field, field.replace('_', ' ').title())
        
        # Format values (handle None, floats, etc.)
        def fmt(v):
            if v is None:
                return "-"
            if isinstance(v, float):
                if v == int(v):
                    return str(int(v))
                return f"{v:.4g}"
            return str(v)
        
        details.append(f"{display_name}: {fmt(preset_value)} -> {fmt(session_value)}")
    
    return details


# ===============================================================================
# HELPER FUNCTIONS
# ===============================================================================

def get_preset_field_count() -> int:
    """Get count of fields tracked for preset comparison."""
    return len(PRESET_COMPARABLE_FIELDS)


def is_preset_field(field_name: str) -> bool:
    """Check if a field is part of preset comparison."""
    return field_name in PRESET_COMPARABLE_FIELDS


def is_per_session_field(field_name: str) -> bool:
    """Check if a field is per-session (not in presets)."""
    return field_name in PER_SESSION_FIELDS