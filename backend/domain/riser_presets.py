# backend/domain/riser_presets.py
"""
v1's riser presets (app/presets/riser_presets.py, MANUFACTURER_PRESETS), as v2
ships them. Three riser models - FT-H, HMF, MR-6 - each with a main tube
(Slick and Buoyant joints), a choke/kill line and a booster line.

Fixed from v1:
- every one sets the pipe type, so filling from it also sets the corrosion
  rate's floor;
- every one sets a collapse pressure of 1,996 psi (v1's Buoyant main tubes
  and choke/kill lines had none, so a scan kept whatever it had);
- none sets the corrosion rate or years in service: those belong to each scan
  and job (the auto corrosion rate, the inspection), not to the riser;
- start_column (local LML mode only) and the internal diameter (calculated
  from OD and wall) are left out.
Values are otherwise v1's; HMF's buoyant main tube has the thinner 0.875 in wall.
"""

from typing import Any, Dict, List, Optional, Tuple

RISER_MODELS = ('FT-H', 'HMF', 'MR-6')
COLLAPSE_PRESSURE_PSI = 1996.0

_MAIN_TUBE: Dict[str, Any] = {
    'external_diameter_in': 21.25, 'nominal_wall_in': 1.0, 's_mm': 9.5,
    'axial_tension_kips': 1465.0, 'bending_my_ft_kips': 570.0, 'collapse_pressure_psi': COLLAPSE_PRESSURE_PSI,
    'von_mises_top_tension_kips': 2362.0, 'von_mises_top_bending_ft_kips': 0.0, 'von_mises_top_pressure_psi': 500.0,
    'von_mises_bottom_tension_kips': 683.0, 'von_mises_bottom_bending_ft_kips': 570.0,
    'von_mises_bottom_pressure_psi': 3800.0,
}
_CHOKE_KILL: Dict[str, Any] = {
    'external_diameter_in': 6.5, 'nominal_wall_in': 1.0, 's_mm': 6.0,
    'axial_tension_kips': 270.0, 'bending_my_ft_kips': 0.0, 'collapse_pressure_psi': COLLAPSE_PRESSURE_PSI,
    'von_mises_top_tension_kips': 492.0, 'von_mises_top_bending_ft_kips': 0.0, 'von_mises_top_pressure_psi': 10670.0,
    'von_mises_bottom_tension_kips': 125.0, 'von_mises_bottom_bending_ft_kips': 15.0,
    'von_mises_bottom_pressure_psi': 15000.0,
}
_BOOSTER: Dict[str, Any] = {
    'external_diameter_in': 5.0, 'nominal_wall_in': 0.5, 's_mm': 6.0,
    'axial_tension_kips': 116.85, 'bending_my_ft_kips': 0.0, 'collapse_pressure_psi': COLLAPSE_PRESSURE_PSI,
    'von_mises_top_tension_kips': 98.9, 'von_mises_top_bending_ft_kips': 0.0, 'von_mises_top_pressure_psi': 3170.0,
    'von_mises_bottom_tension_kips': 50.0, 'von_mises_bottom_bending_ft_kips': 3.9,
    'von_mises_bottom_pressure_psi': 7500.0,
}


def preset_name(model: str, pipe_type: str, joint_type: Optional[str]) -> str:
    """v1's way of naming them: "FT-H - Main Tube (Slick)"."""
    return f'{model} - {pipe_type}' + (f' ({joint_type})' if joint_type else '')


def riser_presets() -> List[Tuple[str, str, Optional[str], Dict[str, Any]]]:
    """(riser model, pipe type, joint type, inputs) for each of v1's twelve."""
    out = []
    for model in RISER_MODELS:
        for joint in ('Slick', 'Buoyant'):
            values = dict(_MAIN_TUBE)
            if model == 'HMF' and joint == 'Buoyant':
                values['nominal_wall_in'] = 0.875
            out.append((model, 'Main Tube', joint, {'pipe_type': 'Main Tube', **values}))
        out.append((model, 'Choke/Kill Line', None, {'pipe_type': 'Choke/Kill Line', **_CHOKE_KILL}))
        out.append((model, 'Booster Line', None, {'pipe_type': 'Booster Line', **_BOOSTER}))
    return out
