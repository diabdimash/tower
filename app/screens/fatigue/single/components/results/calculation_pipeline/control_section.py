# """
# Analysis Control Section - Settings Card

# Shows:
# - Simulation limits (max years)
# - BS7910 version
# - Numerical settings (increments, blocks)
# - Static FAD loads (Pm0, Pb0 - fixed)
# - Reference load ratios
# """

# from typing import Dict, Any
# from .layout import (
#     SECTION_CONTROL_Y, CTRL_WIDTH, CTRL_HEIGHT_Z0, CTRL_HEIGHT_Z1,
#     PAD, PAD_SM, HEADER_HEIGHT, HEADER_HEIGHT_SM,
#     Bounds,
# )
# from .flow import BLUE, PURPLE, CYAN, AMBER, GREEN, RED, GRAY


# # Fixed values per MATLAB
# PM0_FIXED = 444.0
# PB0_FIXED = 0.0


# def control_section(data: Dict[str, Any]) -> str:
#     """Generate the ANALYSIS CONTROL section."""
    
#     max_years = data.get('max_years', 60)
#     bs7910 = data.get('bs7910_version', 2015)
#     increments = data.get('increments', 100)
#     blocks = data.get('blocks', 12)
#     ref_pm_pp = data.get('ref_pm_pp', 0.80)
#     ref_pm_pf = data.get('ref_pm_pf', 0.67)
#     ref_pb = data.get('ref_pb', 0.0)
#     is_pp = data.get('weld_type', 'B') == 'B'
    
#     z0 = _control_z0(max_years, bs7910, increments, blocks, ref_pm_pp, ref_pm_pf, ref_pb, is_pp)
#     z1 = _control_z1(max_years, bs7910, increments, blocks, ref_pm_pp, ref_pm_pf, ref_pb, is_pp)
    
#     return f'''
# <g class="control-section" transform="translate(30, {SECTION_CONTROL_Y})">
#     <text x="0" y="20" fill="#475569" font-size="13" font-weight="700" letter-spacing="0.05em">ANALYSIS CONTROL</text>
#     <text x="0" y="40" fill="#94a3b8" font-size="9">Simulation settings and numerical parameters</text>
    
#     <g class="zoom-1-only" transform="translate(0, 55)">
#         {z0}
#     </g>
    
#     <g class="zoom-2" transform="translate(0, 55)">
#         {z1}
#     </g>
# </g>
# '''


# def _control_z0(max_yrs: int, bs: int, inc: int, blk: int, 
#                 ref_pp: float, ref_pf: float, ref_pb: float, is_pp: bool) -> str:
#     """Compact control view - single row."""
    
#     active_ref = ref_pp if is_pp else ref_pf
#     mat_label = "PP" if is_pp else "PF"
    
#     return f'''
# <rect width="870" height="55" rx="8" fill="white" stroke="#cbd5e1" filter="url(#shadow)"/>

# <!-- Max Years -->
# <g transform="translate(15, 12)">
#     <text y="0" fill="#64748b" font-size="7">Max Years</text>
#     <text y="20" fill="#334155" font-size="14" font-weight="700">{max_yrs}</text>
# </g>

# <!-- Divider -->
# <line x1="80" y1="8" x2="80" y2="47" stroke="#e2e8f0"/>

# <!-- BS7910 -->
# <g transform="translate(95, 12)">
#     <text y="0" fill="#64748b" font-size="7">BS7910</text>
#     <text y="20" fill="#334155" font-size="14" font-weight="700">{bs}</text>
# </g>

# <!-- Divider -->
# <line x1="165" y1="8" x2="165" y2="47" stroke="#e2e8f0"/>

# <!-- Increments -->
# <g transform="translate(180, 12)">
#     <text y="0" fill="#64748b" font-size="7">Inc/Bin</text>
#     <text y="20" fill="#334155" font-size="14" font-weight="700">{inc}</text>
# </g>

# <!-- Divider -->
# <line x1="245" y1="8" x2="245" y2="47" stroke="#e2e8f0"/>

# <!-- Blocks -->
# <g transform="translate(260, 12)">
#     <text y="0" fill="#64748b" font-size="7">Blk/Year</text>
#     <text y="20" fill="#334155" font-size="14" font-weight="700">{blk}</text>
# </g>

# <!-- Divider -->
# <line x1="330" y1="8" x2="330" y2="47" stroke="#e2e8f0"/>

# <!-- Static FAD Loads (fixed) -->
# <g transform="translate(345, 8)">
#     <rect width="200" height="40" rx="4" fill="#fef3c7"/>
#     <text x="10" y="14" fill="#92400e" font-size="7" font-weight="600">🔒 Static FAD Loads (fixed)</text>
#     <text x="10" y="30" fill="#92400e" font-size="10" font-weight="700">Pm₀ = {PM0_FIXED:.0f} MPa</text>
#     <text x="115" y="30" fill="#92400e" font-size="10" font-weight="700">Pb₀ = {PB0_FIXED:.0f} MPa</text>
# </g>

# <!-- Divider -->
# <line x1="560" y1="8" x2="560" y2="47" stroke="#e2e8f0"/>

# <!-- Reference ratios -->
# <g transform="translate(575, 12)">
#     <text y="0" fill="#64748b" font-size="7">Ref Pm/σy ({mat_label})</text>
#     <text y="20" fill="{PURPLE}" font-size="14" font-weight="700">{active_ref:.2f}</text>
# </g>

# <!-- Divider -->
# <line x1="680" y1="8" x2="680" y2="47" stroke="#e2e8f0"/>

# <!-- Ref Pb -->
# <g transform="translate(695, 12)">
#     <text y="0" fill="#64748b" font-size="7">Ref Pb/σy</text>
#     <text y="20" fill="#64748b" font-size="14" font-weight="700">{ref_pb:.2f}</text>
# </g>

# <!-- Arrow to main loop -->
# <g transform="translate(780, 20)">
#     <line x1="0" y1="0" x2="60" y2="0" stroke="{GREEN}" stroke-width="2" marker-end="url(#arrow-green)"/>
#     <text x="30" y="15" fill="{GREEN}" font-size="7" text-anchor="middle">to loop</text>
# </g>
# '''


# def _control_z1(max_yrs: int, bs: int, inc: int, blk: int,
#                 ref_pp: float, ref_pf: float, ref_pb: float, is_pp: bool) -> str:
#     """Expanded control view with explanations."""
    
#     mat_label = "Pipe-Pipe" if is_pp else "Pipe-Flange"
#     active_ref = ref_pp if is_pp else ref_pf
    
#     return f'''
# <rect width="870" height="130" rx="8" fill="white" stroke="#cbd5e1" filter="url(#shadow)"/>
# <rect width="870" height="28" rx="8" fill="#64748b"/>
# <rect y="20" width="870" height="8" fill="#64748b"/>
# <text x="15" y="18" fill="white" font-size="10" font-weight="600">⚙ ANALYSIS SETTINGS</text>

# <!-- Row 1: Simulation parameters -->
# <g transform="translate(15, 40)">
#     <!-- Max Years -->
#     <g transform="translate(0, 0)">
#         <rect width="100" height="50" rx="4" fill="#f8fafc"/>
#         <text x="50" y="15" fill="#64748b" font-size="8" text-anchor="middle">Maximum Years</text>
#         <text x="50" y="38" fill="#334155" font-size="16" text-anchor="middle" font-weight="700">{max_yrs}</text>
#     </g>
    
#     <!-- BS7910 -->
#     <g transform="translate(115, 0)">
#         <rect width="100" height="50" rx="4" fill="#f8fafc"/>
#         <text x="50" y="15" fill="#64748b" font-size="8" text-anchor="middle">BS7910 Version</text>
#         <text x="50" y="38" fill="#334155" font-size="16" text-anchor="middle" font-weight="700">{bs}</text>
#     </g>
    
#     <!-- Increments -->
#     <g transform="translate(230, 0)">
#         <rect width="100" height="50" rx="4" fill="#f8fafc"/>
#         <text x="50" y="15" fill="#64748b" font-size="8" text-anchor="middle">Increments/Bin</text>
#         <text x="50" y="38" fill="#334155" font-size="16" text-anchor="middle" font-weight="700">{inc}</text>
#     </g>
    
#     <!-- Blocks -->
#     <g transform="translate(345, 0)">
#         <rect width="100" height="50" rx="4" fill="#f8fafc"/>
#         <text x="50" y="15" fill="#64748b" font-size="8" text-anchor="middle">Blocks/Year</text>
#         <text x="50" y="38" fill="#334155" font-size="16" text-anchor="middle" font-weight="700">{blk}</text>
#     </g>
# </g>

# <!-- Static FAD loads (fixed) -->
# <g transform="translate(475, 40)">
#     <rect width="190" height="50" rx="4" fill="#fef3c7" stroke="{AMBER}"/>
#     <g transform="translate(10, 0)">
#         <text y="14" fill="#92400e" font-size="8" font-weight="600">🔒 Static FAD Loads (MATLAB fixed)</text>
#         <text y="32" fill="#92400e" font-size="11" font-weight="700">Pm₀ = {PM0_FIXED:.0f} MPa</text>
#         <text x="95" y="32" fill="#92400e" font-size="11" font-weight="700">Pb₀ = {PB0_FIXED:.0f}</text>
#         <text y="45" fill="#b45309" font-size="7">(0.8 × 555 MPa pipe-pipe yield)</text>
#     </g>
# </g>

# <!-- Reference ratios -->
# <g transform="translate(680, 40)">
#     <rect width="175" height="50" rx="4" fill="{PURPLE}10" stroke="{PURPLE}"/>
#     <text x="88" y="14" fill="{PURPLE}" font-size="8" text-anchor="middle" font-weight="600">Reference Load Ratios</text>
#     <text x="10" y="32" fill="#64748b" font-size="8">{mat_label}:</text>
#     <text x="100" y="32" fill="{PURPLE}" font-size="11" font-weight="700">{active_ref:.2f}</text>
#     <text x="10" y="45" fill="#64748b" font-size="8">Pb/σy:</text>
#     <text x="100" y="45" fill="#64748b" font-size="11" font-weight="700">{ref_pb:.2f}</text>
# </g>

# <!-- Explanation row -->
# <g transform="translate(15, 98)">
#     <text fill="#94a3b8" font-size="7">
#         <tspan>Max Years: simulation terminates at this year if no failure</tspan>
#         <tspan x="300">|</tspan>
#         <tspan x="310">Increments: sub-steps per histogram bin for accuracy</tspan>
#         <tspan x="600">|</tspan>
#         <tspan x="610">Blocks: histogram repetitions per year</tspan>
#     </text>
# </g>

# <!-- Arrow to main loop -->
# <g transform="translate(780, 120)">
#     <line x1="0" y1="0" x2="60" y2="0" stroke="{GREEN}" stroke-width="2" marker-end="url(#arrow-green)"/>
#     <text x="30" y="-8" fill="{GREEN}" font-size="8" text-anchor="middle" font-weight="600">-> Main Loop</text>
# </g>
# '''




"""
Analysis Control Section - Settings Card

Shows simulation settings:
- Max Years (loop termination)
- BS7910 Version (standard reference)
- Increments/Bin (numerical accuracy)
- Blocks/Year (histogram repetition)
"""

from typing import Dict, Any
from .layout import SECTION_CONTROL_Y
from .flow import PURPLE, GREEN, GRAY


def control_section(data: Dict[str, Any]) -> str:
    """Generate the ANALYSIS CONTROL section."""
    
    # Handle different possible key names
    max_years = data.get('max_years', 60)
    bs7910 = data.get('bs7910_version', data.get('bs7910', 2015))
    increments = data.get('n_increments', data.get('increments', 1))
    blocks = data.get('n_blocks', data.get('blocks', 1))
    
    z0 = _control_z0(max_years, bs7910, increments, blocks)
    z1 = _control_z1(max_years, bs7910, increments, blocks)
    
#     CENTER_X = 700

#     return f'''
# <g class="control-section" transform="translate({CENTER_X}, {SECTION_CONTROL_Y})">
#     <g class="zoom-1-only">{z0}</g>
#     <g class="zoom-2">{z1}</g>
# </g>
# '''

    Z0_X = 650
    Z0_Y = 0        # Z0 vertical offset from SECTION_CONTROL_Y
    
    Z1_X = 550
    Z1_Y = 180       # Z1 vertical offset (e.g., 50px lower)
    
    return f'''
<g class="control-section" transform="translate(0, {SECTION_CONTROL_Y})">
    <g class="zoom-1-only" transform="translate({Z0_X}, {Z0_Y})">{z0}</g>
    <g class="zoom-2" transform="translate({Z1_X}, {Z1_Y})">{z1}</g>
</g>
'''


def _control_z0(max_yrs: int, bs: int, inc: int, blk: int) -> str:
    """Z0: Compact pill-shaped bar."""
    
    W = 340
    H = 36
    
    return f'''
<rect width="{W}" height="{H}" rx="{H//2}" fill="white" stroke="#cbd5e1" stroke-width="1.5" filter="url(#shadow)"/>

<text x="14" y="{H//2 + 1}" fill="{PURPLE}" font-size="8" font-weight="600" dominant-baseline="middle">⚙ Settings</text>

<line x1="78" y1="8" x2="78" y2="{H-8}" stroke="#e2e8f0"/>

<text x="90" y="13" fill="#94a3b8" font-size="6">Years</text>
<text x="90" y="26" fill="#334155" font-size="10" font-weight="600">{max_yrs}</text>

<line x1="130" y1="8" x2="130" y2="{H-8}" stroke="#e2e8f0"/>

<text x="142" y="13" fill="#94a3b8" font-size="6">BS7910</text>
<text x="142" y="26" fill="#334155" font-size="10" font-weight="600">{bs}</text>

<line x1="190" y1="8" x2="190" y2="{H-8}" stroke="#e2e8f0"/>

<text x="202" y="13" fill="#94a3b8" font-size="6">Inc/Bin</text>
<text x="202" y="26" fill="#334155" font-size="10" font-weight="600">{inc}</text>

<line x1="250" y1="8" x2="250" y2="{H-8}" stroke="#e2e8f0"/>

<text x="262" y="13" fill="#94a3b8" font-size="6">Blk/Yr</text>
<text x="262" y="26" fill="#334155" font-size="10" font-weight="600">{blk}</text>

<text x="{W - 14}" y="{H//2}" fill="#94a3b8" font-size="11" text-anchor="end" dominant-baseline="middle">↓</text>
'''


def _control_z1(max_yrs: int, bs: int, inc: int, blk: int) -> str:
    """Z1: Compact 2-column layout with explanations."""
    
    W = 540
    H = 150
    COL_W = 255
    PAD = 16
    VALUE_X = 175
    ROW_H = 46
    
    return f'''
<rect width="{W}" height="{H}" rx="8" fill="white" stroke="#e2e8f0" stroke-width="1" filter="url(#shadow)"/>

<!-- Header -->
<text x="{PAD}" y="22" fill="#334155" font-size="11" font-weight="600">⚙ Simulation Settings</text>
<line x1="{PAD}" y1="32" x2="{W - PAD}" y2="32" stroke="#f1f5f9"/>

<!-- Left Column -->
<g transform="translate({PAD}, 48)">
    
    <!-- Max Years -->
    <g transform="translate(0, 0)">
        <text y="0" fill="#64748b" font-size="8" font-weight="600">Max Years</text>
        <text y="12" fill="#94a3b8" font-size="7">Simulation stops after {max_yrs} years if no failure.</text>
        <text y="22" fill="#94a3b8" font-size="7">↑ for slow cracks · ↓ for quick runs</text>
        <text x="{VALUE_X}" y="11" fill="#334155" font-size="18" font-weight="700" text-anchor="middle">{max_yrs}</text>
    </g>
    
    <!-- Increments/Bin -->
    <g transform="translate(0, {ROW_H})">
        <text y="0" fill="#64748b" font-size="8" font-weight="600">Increments/Bin</text>
        <text y="12" fill="#94a3b8" font-size="7">Sub-steps per histogram bin for ΔK recalculation.</text>
        <text y="22" fill="#94a3b8" font-size="7">1 = fast (MATLAB) · 100+ = high accuracy</text>
        <text x="{VALUE_X}" y="11" fill="#334155" font-size="18" font-weight="700" text-anchor="middle">{inc}</text>
    </g>
    
</g>

<!-- Right Column -->
<g transform="translate({PAD + COL_W}, 48)">
    
    <!-- BS7910 -->
    <g transform="translate(0, 0)">
        <text y="0" fill="#64748b" font-size="8" font-weight="600">BS7910 Version</text>
        <text y="12" fill="#94a3b8" font-size="7">Standard for FAD curve and M-factors.</text>
        <text y="22" fill="#94a3b8" font-size="7">2015 = current · 2005 = legacy projects</text>
        <text x="{VALUE_X}" y="11" fill="#334155" font-size="18" font-weight="700" text-anchor="middle">{bs}</text>
    </g>
    
    <!-- Blocks/Year -->
    <g transform="translate(0, {ROW_H})">
        <text y="0" fill="#64748b" font-size="8" font-weight="600">Blocks/Year</text>
        <text y="12" fill="#94a3b8" font-size="7">Histogram repetitions per simulated year.</text>
        <text y="22" fill="#94a3b8" font-size="7">1 = annual histogram · 12 = monthly histogram</text>
        <text x="{VALUE_X}" y="11" fill="#334155" font-size="18" font-weight="700" text-anchor="middle">{blk}</text>
    </g>
    
</g>

<!-- Footer -->
<line x1="{PAD}" y1="{H - 22}" x2="{W - PAD}" y2="{H - 22}" stroke="#f1f5f9"/>
<text x="{PAD}" y="{H - 8}" fill="#94a3b8" font-size="7">MATLAB defaults: Inc=1, Blk=1 - fast computation, acceptable accuracy for design.</text>
'''
