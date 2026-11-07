# engine/corrosion/hydrostatics.py
"""
Pressures at the bottom of the riser from the hydrostatic inputs: the mud
column inside, the sea outside, and the difference. Shown with an
assessment's results and beside the inputs; the checks themselves take
their pressures from the design and von Mises inputs.
"""

from dataclasses import dataclass

from engine.corrosion.pipeline_analysis.constants import PSI_PER_FT_MUD_PER_PPG, PSI_PER_FT_WATER


@dataclass(frozen=True)
class BottomPressures:
    internal_psi: float       # top internal pressure plus the mud column
    external_psi: float       # the sea at the water depth
    differential_psi: float   # internal - external


def bottom_pressures(top_internal_pressure_psi: float, internal_mud_ppg: float,
                     water_depth_ft: float) -> BottomPressures:
    internal = float(top_internal_pressure_psi) + float(internal_mud_ppg) * PSI_PER_FT_MUD_PER_PPG * float(water_depth_ft)
    external = PSI_PER_FT_WATER * float(water_depth_ft)
    return BottomPressures(internal, external, internal - external)
