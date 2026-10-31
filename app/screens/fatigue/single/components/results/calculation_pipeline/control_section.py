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
