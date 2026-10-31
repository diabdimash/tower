# """
# Results Section - Output Cards

# Three result cards:
# 1. Remaining Life (years)
# 2. Termination Mode (FAD_EXCEEDED, CRACK_THROUGH, STABLE)
# 3. Final Crack State (a, 2c, Kr, Lr)
# """

# from typing import Dict, Any, Optional
# from .layout import (
#     SECTION_RESULTS_Y,
#     PAD, PAD_SM, HEADER_HEIGHT, HEADER_HEIGHT_SM,
#     Bounds,
# )
# from .flow import BLUE, PURPLE, CYAN, AMBER, GREEN, RED, GRAY


# def results_section(data: Dict[str, Any]) -> str:
#     """Generate the RESULTS section with 3 output cards."""
    
#     life = data.get('life', None)
#     failure_mode = data.get('failure_mode', None)
#     final_a = data.get('final_a', None)
#     final_2c = data.get('final_2c', None)
#     final_kr = data.get('final_kr', None)
#     final_lr = data.get('final_lr', None)
    
#     z0 = _results_z0(life, failure_mode, final_a, final_2c, final_kr, final_lr)
#     z1 = _results_z1(life, failure_mode, final_a, final_2c, final_kr, final_lr)
    
#     return f'''
# <g class="results-section" transform="translate(30, {SECTION_RESULTS_Y})">
#     <text x="0" y="20" fill="#475569" font-size="13" font-weight="700" letter-spacing="0.05em">RESULTS</text>
#     <text x="0" y="40" fill="#94a3b8" font-size="9">Analysis output summary</text>
    
#     <g class="zoom-1-only" transform="translate(0, 55)">
#         {z0}
#     </g>
    
#     <g class="zoom-2" transform="translate(0, 55)">
#         {z1}
#     </g>
# </g>
# '''


# def _get_life_color(life: Optional[float]) -> str:
#     """Get color based on remaining life."""
#     if life is None:
#         return GRAY
#     elif life > 20:
#         return GREEN
#     elif life > 5:
#         return AMBER
#     else:
#         return RED


# def _get_mode_color(mode: Optional[str]) -> str:
#     """Get color based on termination mode."""
#     if not mode:
#         return GRAY
#     elif mode == 'FAD_EXCEEDED':
#         return RED
#     elif mode == 'CRACK_THROUGH':
#         return AMBER
#     elif mode in ('STABLE', 'MAX_YEARS'):
#         return GREEN
#     else:
#         return GRAY


# def _results_z0(life: Optional[float], mode: Optional[str],
#                 a: Optional[float], c2: Optional[float],
#                 kr: Optional[float], lr: Optional[float]) -> str:
#     """Compact results view."""
    
#     life_color = _get_life_color(life)
#     mode_color = _get_mode_color(mode)
    
#     life_str = f'{life:.1f}' if life is not None else '--'
#     mode_str = mode.replace('_', ' ') if mode else 'Pending'
#     a_str = f'{a:.2f}' if a is not None else '--'
#     c2_str = f'{c2:.2f}' if c2 is not None else '--'
#     kr_str = f'{kr:.4f}' if kr is not None else '--'
#     lr_str = f'{lr:.4f}' if lr is not None else '--'
    
#     return f'''
# <!-- Card 1: Remaining Life -->
# <g transform="translate(0, 0)">
#     <rect width="160" height="120" rx="10" fill="white" stroke="{life_color}" stroke-width="3" filter="url(#shadow)"/>
#     <text x="80" y="30" fill="#94a3b8" font-size="10" text-anchor="middle">Remaining Life</text>
#     <text x="80" y="75" fill="{life_color}" font-size="40" text-anchor="middle" font-weight="700">{life_str}</text>
#     <text x="80" y="100" fill="#94a3b8" font-size="12" text-anchor="middle">years</text>
# </g>

# <!-- Card 2: Termination Mode -->
# <g transform="translate(180, 0)">
#     <rect width="200" height="120" rx="10" fill="white" stroke="{mode_color}" stroke-width="3" filter="url(#shadow)"/>
#     <text x="100" y="28" fill="#94a3b8" font-size="10" text-anchor="middle">Termination Mode</text>
#     <text x="100" y="55" fill="{mode_color}" font-size="14" text-anchor="middle" font-weight="700">{mode_str}</text>
    
#     <!-- Mode indicators -->
#     <g transform="translate(25, 68)">
#         <circle r="4" fill="{RED if mode == 'FAD_EXCEEDED' else '#e2e8f0'}"/>
#         <text x="10" y="4" fill="{'#334155' if mode == 'FAD_EXCEEDED' else '#94a3b8'}" font-size="8">FAD_EXCEEDED</text>
#     </g>
#     <g transform="translate(25, 85)">
#         <circle r="4" fill="{AMBER if mode == 'CRACK_THROUGH' else '#e2e8f0'}"/>
#         <text x="10" y="4" fill="{'#334155' if mode == 'CRACK_THROUGH' else '#94a3b8'}" font-size="8">CRACK_THROUGH</text>
#     </g>
#     <g transform="translate(25, 102)">
#         <circle r="4" fill="{GREEN if mode in ('STABLE', 'MAX_YEARS') else '#e2e8f0'}"/>
#         <text x="10" y="4" fill="{'#334155' if mode in ('STABLE', 'MAX_YEARS') else '#94a3b8'}" font-size="8">STABLE / MAX_YEARS</text>
#     </g>
# </g>

# <!-- Card 3: Final State -->
# <g transform="translate(400, 0)">
#     <rect width="180" height="120" rx="10" fill="white" stroke="#e2e8f0" filter="url(#shadow)"/>
#     <text x="90" y="28" fill="#94a3b8" font-size="10" text-anchor="middle">Final Crack State</text>
    
#     <text x="20" y="50" fill="#94a3b8" font-size="9">a</text>
#     <text x="160" y="50" fill="#334155" font-size="10" text-anchor="end" font-family="monospace">{a_str} mm</text>
    
#     <text x="20" y="68" fill="#94a3b8" font-size="9">2c</text>
#     <text x="160" y="68" fill="#334155" font-size="10" text-anchor="end" font-family="monospace">{c2_str} mm</text>
    
#     <text x="20" y="86" fill="#94a3b8" font-size="9">Kr</text>
#     <text x="160" y="86" fill="#334155" font-size="10" text-anchor="end" font-family="monospace">{kr_str}</text>
    
#     <text x="20" y="104" fill="#94a3b8" font-size="9">Lr</text>
#     <text x="160" y="104" fill="#334155" font-size="10" text-anchor="end" font-family="monospace">{lr_str}</text>
# </g>
# '''


# def _results_z1(life: Optional[float], mode: Optional[str],
#                 a: Optional[float], c2: Optional[float],
#                 kr: Optional[float], lr: Optional[float]) -> str:
#     """Expanded results view with more details."""
    
#     life_color = _get_life_color(life)
#     mode_color = _get_mode_color(mode)
    
#     life_str = f'{life:.1f}' if life is not None else '--'
#     mode_str = mode.replace('_', ' ') if mode else 'Pending'
#     a_str = f'{a:.3f}' if a is not None else '--'
#     c2_str = f'{c2:.3f}' if c2 is not None else '--'
#     kr_str = f'{kr:.5f}' if kr is not None else '--'
#     lr_str = f'{lr:.5f}' if lr is not None else '--'
    
#     # Life assessment
#     if life is None:
#         life_status = "Not calculated"
#         life_desc = "Run analysis to determine remaining life"
#     elif life > 20:
#         life_status = "ACCEPTABLE"
#         life_desc = "Design life requirement satisfied"
#     elif life > 5:
#         life_status = "MARGINAL"
#         life_desc = "Consider inspection/repair planning"
#     else:
#         life_status = "CRITICAL"
#         life_desc = "Immediate action required"
    
#     # Mode explanation
#     mode_explanations = {
#         'FAD_EXCEEDED': "Assessment point exceeded FAD boundary - plastic collapse or fracture predicted",
#         'CRACK_THROUGH': "Crack depth reached wall thickness - through-wall penetration",
#         'STABLE': "No failure predicted within analysis period - crack remains stable",
#         'MAX_YEARS': "Maximum years reached without failure - design life satisfied",
#         None: "Analysis not yet complete"
#     }
#     mode_desc = mode_explanations.get(mode, "Unknown termination mode")
    
#     return f'''
# <!-- Card 1: Remaining Life -->
# <g transform="translate(0, 0)">
#     <rect width="200" height="170" rx="10" fill="white" stroke="{life_color}" stroke-width="3" filter="url(#shadow)"/>
#     <rect width="200" height="35" rx="10" fill="{life_color}"/>
#     <rect y="27" width="200" height="8" fill="{life_color}"/>
#     <text x="100" y="24" fill="white" font-size="11" text-anchor="middle" font-weight="600">Remaining Life</text>
    
#     <text x="100" y="85" fill="{life_color}" font-size="48" text-anchor="middle" font-weight="700">{life_str}</text>
#     <text x="100" y="110" fill="#94a3b8" font-size="14" text-anchor="middle">years</text>
    
#     <rect x="15" y="125" width="170" height="35" rx="4" fill="{life_color}15"/>
#     <text x="100" y="142" fill="{life_color}" font-size="10" text-anchor="middle" font-weight="600">{life_status}</text>
#     <text x="100" y="156" fill="#64748b" font-size="7" text-anchor="middle">{life_desc}</text>
# </g>

# <!-- Card 2: Termination Mode -->
# <g transform="translate(220, 0)">
#     <rect width="240" height="170" rx="10" fill="white" stroke="{mode_color}" stroke-width="3" filter="url(#shadow)"/>
#     <rect width="240" height="35" rx="10" fill="{mode_color}"/>
#     <rect y="27" width="240" height="8" fill="{mode_color}"/>
#     <text x="120" y="24" fill="white" font-size="11" text-anchor="middle" font-weight="600">Termination Mode</text>
    
#     <text x="120" y="65" fill="{mode_color}" font-size="16" text-anchor="middle" font-weight="700">{mode_str}</text>
    
#     <!-- Mode indicators with checkmarks -->
#     <g transform="translate(25, 82)">
#         <rect width="15" height="15" rx="3" fill="{RED if mode == 'FAD_EXCEEDED' else '#f8fafc'}" stroke="{RED if mode == 'FAD_EXCEEDED' else '#e2e8f0'}"/>
#         {f'<text x="7" y="12" fill="white" font-size="10" text-anchor="middle">OK</text>' if mode == 'FAD_EXCEEDED' else ''}
#         <text x="22" y="12" fill="{'#334155' if mode == 'FAD_EXCEEDED' else '#94a3b8'}" font-size="9">FAD_EXCEEDED</text>
#     </g>
#     <g transform="translate(25, 102)">
#         <rect width="15" height="15" rx="3" fill="{AMBER if mode == 'CRACK_THROUGH' else '#f8fafc'}" stroke="{AMBER if mode == 'CRACK_THROUGH' else '#e2e8f0'}"/>
#         {f'<text x="7" y="12" fill="white" font-size="10" text-anchor="middle">OK</text>' if mode == 'CRACK_THROUGH' else ''}
#         <text x="22" y="12" fill="{'#334155' if mode == 'CRACK_THROUGH' else '#94a3b8'}" font-size="9">CRACK_THROUGH</text>
#     </g>
#     <g transform="translate(25, 122)">
#         <rect width="15" height="15" rx="3" fill="{GREEN if mode in ('STABLE', 'MAX_YEARS') else '#f8fafc'}" stroke="{GREEN if mode in ('STABLE', 'MAX_YEARS') else '#e2e8f0'}"/>
#         {f'<text x="7" y="12" fill="white" font-size="10" text-anchor="middle">OK</text>' if mode in ('STABLE', 'MAX_YEARS') else ''}
#         <text x="22" y="12" fill="{'#334155' if mode in ('STABLE', 'MAX_YEARS') else '#94a3b8'}" font-size="9">STABLE / MAX_YEARS</text>
#     </g>
    
#     <text x="20" y="155" fill="#64748b" font-size="7" text-wrap="wrap">{mode_desc[:50]}...</text>
# </g>

# <!-- Card 3: Final State -->
# <g transform="translate(480, 0)">
#     <rect width="200" height="170" rx="10" fill="white" stroke="#cbd5e1" filter="url(#shadow)"/>
#     <rect width="200" height="35" rx="10" fill="#64748b"/>
#     <rect y="27" width="200" height="8" fill="#64748b"/>
#     <text x="100" y="24" fill="white" font-size="11" text-anchor="middle" font-weight="600">Final Crack State</text>
    
#     <text x="20" y="60" fill="#64748b" font-size="9">Crack Depth (a)</text>
#     <text x="180" y="60" fill="#334155" font-size="11" text-anchor="end" font-family="monospace" font-weight="600">{a_str} mm</text>
    
#     <text x="20" y="82" fill="#64748b" font-size="9">Surface Length (2c)</text>
#     <text x="180" y="82" fill="#334155" font-size="11" text-anchor="end" font-family="monospace" font-weight="600">{c2_str} mm</text>
    
#     <line x1="20" y1="92" x2="180" y2="92" stroke="#e2e8f0"/>
    
#     <text x="20" y="112" fill="#64748b" font-size="9">Kr (fracture ratio)</text>
#     <text x="180" y="112" fill="{PURPLE}" font-size="11" text-anchor="end" font-family="monospace" font-weight="600">{kr_str}</text>
    
#     <text x="20" y="134" fill="#64748b" font-size="9">Lr (load ratio)</text>
#     <text x="180" y="134" fill="{GREEN}" font-size="11" text-anchor="end" font-family="monospace" font-weight="600">{lr_str}</text>
    
#     <rect x="20" y="145" width="160" height="18" rx="3" fill="#f8fafc"/>
#     <text x="100" y="158" fill="#94a3b8" font-size="7" text-anchor="middle">Final assessment point on FAD</text>
# </g>
# '''



"""
Results Section - Output Cards

Three result cards:
1. Remaining Life (years)
2. Termination Mode (FAD_EXCEEDED, CRACK_THROUGH, STABLE)
3. Final Crack State (a, 2c, Kr, Lr)
"""

from typing import Dict, Any, Optional, Tuple
from .layout import SECTION_RESULTS_Y
from .flow import BLUE, PURPLE, CYAN, AMBER, GREEN, RED, GRAY, TEAL, Layers
from .common import LadderDims, Z0, Z1


def get_life_color(life: Optional[float]) -> str:
    """Get color based on remaining life."""
    if life is None:
        return GRAY
    elif life > 20:
        return GREEN
    elif life > 5:
        return AMBER
    else:
        return RED


def get_mode_color(mode: Optional[str]) -> str:
    """Get color based on termination mode."""
    if not mode:
        return GRAY
    elif mode == 'FAD_EXCEEDED':
        return RED
    elif mode == 'CRACK_THROUGH':
        return AMBER
    elif mode in ('STABLE', 'MAX_YEARS'):
        return GREEN
    else:
        return GRAY


def _results_cards(D: LadderDims, data: Dict[str, Any]) -> Tuple[str, int]:
    """
    Generate results cards for given zoom level.
    Returns (svg, height).
    """
    
    # ===========================================================================
    # SPACING CONTROL PANEL
    # ===========================================================================
    
    if D == Z0:
        # Card dimensions
        LIFE_W = 160
        LIFE_H = 120
        MODE_W = 200
        MODE_H = 120
        STATE_W = 180
        STATE_H = 120
        
        # Spacing
        CARD_GAP = 20
        PAD = 14
        
        # Font sizes
        LIFE_NUM_SIZE = 42
        TITLE_SIZE = 10
        BODY_SIZE = 10
        SMALL_SIZE = 9
        
    else:  # Z1
        # Card dimensions
        LIFE_W = 200
        LIFE_H = 170
        MODE_W = 260
        MODE_H = 170
        STATE_W = 220
        STATE_H = 170
        
        # Spacing
        CARD_GAP = 25
        PAD = 16
        
        # Font sizes
        LIFE_NUM_SIZE = 48
    
    # ===========================================================================
    # EXTRACT DATA
    # ===========================================================================
    
    life = data.get('life', None)
    failure_mode = data.get('failure_mode', None)
    final_a = data.get('final_a', None)
    final_2c = data.get('final_2c', None)
    final_kr = data.get('final_kr', None)
    final_lr = data.get('final_lr', None)
    
    # Initial values for comparison
    init_a = data.get('init_a', data.get('a', None))
    init_2c = data.get('init_2c', data.get('2c', None))
    
    # Calculate growth
    a_growth = (final_a - init_a) if (final_a and init_a) else None
    c_growth = (final_2c - init_2c) if (final_2c and init_2c) else None
    
    # Colors
    life_color = get_life_color(life)
    mode_color = get_mode_color(failure_mode)
    
    # Format strings
    life_str = f'{life:.1f}' if life is not None else '--'
    mode_str = failure_mode.replace('_', ' ') if failure_mode else 'Pending'
    a_str = f'{final_a:.3f}' if final_a is not None else '--'
    c2_str = f'{final_2c:.3f}' if final_2c is not None else '--'
    kr_str = f'{final_kr:.4f}' if final_kr is not None else '--'
    lr_str = f'{final_lr:.4f}' if final_lr is not None else '--'
    
    a_growth_str = f'+{a_growth:.3f}' if a_growth is not None else ''
    c_growth_str = f'+{c_growth:.3f}' if c_growth is not None else ''
    
    layers = Layers()
    curr_x = 0
    
    # ===========================================================================
    # CARD 1: REMAINING LIFE
    # ===========================================================================
    
    if D == Z0:
        layers.add_elem(f'''
<g transform="translate({curr_x}, 0)">
<rect width="{LIFE_W}" height="{LIFE_H}" rx="10" fill="white" stroke="{life_color}" stroke-width="2.5" filter="url(#shadow)"/>
<text x="{LIFE_W//2}" y="24" fill="#64748b" font-size="{TITLE_SIZE}" text-anchor="middle">Remaining Life</text>
<text x="{LIFE_W//2}" y="72" fill="{life_color}" font-size="{LIFE_NUM_SIZE}" text-anchor="middle" font-weight="700">{life_str}</text>
<text x="{LIFE_W//2}" y="100" fill="#94a3b8" font-size="{BODY_SIZE}" text-anchor="middle">years</text>
</g>
''')
    else:
        # Life assessment
        if life is None:
            life_status = "NOT CALCULATED"
            life_desc = "Run analysis to determine"
        elif life > 20:
            life_status = "ACCEPTABLE"
            life_desc = "Design life satisfied"
        elif life > 5:
            life_status = "MARGINAL"
            life_desc = "Plan inspection/repair"
        else:
            life_status = "CRITICAL"
            life_desc = "Immediate action required"
        
        layers.add_elem(f'''
<g transform="translate({curr_x}, 0)">
<rect width="{LIFE_W}" height="{LIFE_H}" rx="12" fill="white" stroke="{life_color}" stroke-width="3" filter="url(#shadow)"/>
<rect width="{LIFE_W}" height="32" rx="12" fill="{life_color}"/>
<rect y="22" width="{LIFE_W}" height="10" fill="{life_color}"/>
<text x="{LIFE_W//2}" y="22" fill="white" font-size="{D.f_body}" text-anchor="middle" font-weight="600">Remaining Life</text>

<text x="{LIFE_W//2}" y="85" fill="{life_color}" font-size="{LIFE_NUM_SIZE}" text-anchor="middle" font-weight="700">{life_str}</text>
<text x="{LIFE_W//2}" y="108" fill="#94a3b8" font-size="{D.f_body + 2}" text-anchor="middle">years</text>

<rect x="{PAD}" y="125" width="{LIFE_W - 2*PAD}" height="35" rx="5" fill="{life_color}15"/>
<text x="{LIFE_W//2}" y="142" fill="{life_color}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">{life_status}</text>
<text x="{LIFE_W//2}" y="156" fill="#64748b" font-size="{D.f_small}" text-anchor="middle">{life_desc}</text>
</g>
''')
    
    curr_x += LIFE_W + CARD_GAP
    
    # ===========================================================================
    # CARD 2: TERMINATION MODE
    # ===========================================================================
    
    if D == Z0:
        fad_active = failure_mode == 'FAD_EXCEEDED'
        crack_active = failure_mode == 'CRACK_THROUGH'
        stable_active = failure_mode in ('STABLE', 'MAX_YEARS')
        
        layers.add_elem(f'''
<g transform="translate({curr_x}, 0)">
<rect width="{MODE_W}" height="{MODE_H}" rx="10" fill="white" stroke="{mode_color}" stroke-width="2.5" filter="url(#shadow)"/>
<text x="{MODE_W//2}" y="24" fill="#64748b" font-size="{TITLE_SIZE}" text-anchor="middle">Termination Mode</text>
<text x="{MODE_W//2}" y="50" fill="{mode_color}" font-size="{BODY_SIZE + 2}" text-anchor="middle" font-weight="700">{mode_str}</text>

<g transform="translate({PAD}, 62)">
<circle r="5" fill="{RED if fad_active else '#e2e8f0'}"/>
<text x="12" y="4" fill="{'#334155' if fad_active else '#94a3b8'}" font-size="{SMALL_SIZE}">FAD EXCEEDED</text>
</g>
<g transform="translate({PAD}, 80)">
<circle r="5" fill="{AMBER if crack_active else '#e2e8f0'}"/>
<text x="12" y="4" fill="{'#334155' if crack_active else '#94a3b8'}" font-size="{SMALL_SIZE}">CRACK THROUGH</text>
</g>
<g transform="translate({PAD}, 98)">
<circle r="5" fill="{GREEN if stable_active else '#e2e8f0'}"/>
<text x="12" y="4" fill="{'#334155' if stable_active else '#94a3b8'}" font-size="{SMALL_SIZE}">STABLE</text>
</g>
</g>
''')
    else:
        fad_active = failure_mode == 'FAD_EXCEEDED'
        crack_active = failure_mode == 'CRACK_THROUGH'
        stable_active = failure_mode in ('STABLE', 'MAX_YEARS')
        
        # Mode explanations
        mode_explanations = {
            'FAD_EXCEEDED': "Kr/Lr exceeded FAD boundary",
            'CRACK_THROUGH': "Crack reached wall thickness",
            'STABLE': "No failure in analysis period",
            'MAX_YEARS': "Max years reached safely",
            None: "Analysis not complete"
        }
        mode_desc = mode_explanations.get(failure_mode, "Unknown mode")
        
        layers.add_elem(f'''
<g transform="translate({curr_x}, 0)">
<rect width="{MODE_W}" height="{MODE_H}" rx="12" fill="white" stroke="{mode_color}" stroke-width="3" filter="url(#shadow)"/>
<rect width="{MODE_W}" height="32" rx="12" fill="{mode_color}"/>
<rect y="22" width="{MODE_W}" height="10" fill="{mode_color}"/>
<text x="{MODE_W//2}" y="22" fill="white" font-size="{D.f_body}" text-anchor="middle" font-weight="600">Termination Mode</text>

<text x="{MODE_W//2}" y="58" fill="{mode_color}" font-size="{D.f_body + 4}" text-anchor="middle" font-weight="700">{mode_str}</text>

<g transform="translate({PAD}, 75)">
<rect width="18" height="18" rx="4" fill="{RED if fad_active else '#f8fafc'}" stroke="{RED if fad_active else '#e2e8f0'}" stroke-width="1.5"/>
{'<text x="9" y="14" fill="white" font-size="12" text-anchor="middle" font-weight="700">OK</text>' if fad_active else ''}
<text x="26" y="14" fill="{'#334155' if fad_active else '#94a3b8'}" font-size="{D.f_small}">FAD_EXCEEDED</text>
</g>
<g transform="translate({PAD}, 100)">
<rect width="18" height="18" rx="4" fill="{AMBER if crack_active else '#f8fafc'}" stroke="{AMBER if crack_active else '#e2e8f0'}" stroke-width="1.5"/>
{'<text x="9" y="14" fill="white" font-size="12" text-anchor="middle" font-weight="700">OK</text>' if crack_active else ''}
<text x="26" y="14" fill="{'#334155' if crack_active else '#94a3b8'}" font-size="{D.f_small}">CRACK_THROUGH</text>
</g>
<g transform="translate({PAD}, 125)">
<rect width="18" height="18" rx="4" fill="{GREEN if stable_active else '#f8fafc'}" stroke="{GREEN if stable_active else '#e2e8f0'}" stroke-width="1.5"/>
{'<text x="9" y="14" fill="white" font-size="12" text-anchor="middle" font-weight="700">OK</text>' if stable_active else ''}
<text x="26" y="14" fill="{'#334155' if stable_active else '#94a3b8'}" font-size="{D.f_small}">STABLE / MAX_YEARS</text>
</g>

<text x="{PAD}" y="162" fill="#64748b" font-size="{D.f_tiny}">{mode_desc}</text>
</g>
''')
    
    curr_x += MODE_W + CARD_GAP
    
    # ===========================================================================
    # CARD 3: FINAL CRACK STATE
    # ===========================================================================
    
    if D == Z0:
        layers.add_elem(f'''
<g transform="translate({curr_x}, 0)">
<rect width="{STATE_W}" height="{STATE_H}" rx="10" fill="white" stroke="#cbd5e1" stroke-width="2" filter="url(#shadow)"/>
<text x="{STATE_W//2}" y="24" fill="#64748b" font-size="{TITLE_SIZE}" text-anchor="middle">Final Crack State</text>

<text x="{PAD}" y="46" fill="#94a3b8" font-size="{SMALL_SIZE}">a</text>
<text x="{STATE_W - PAD}" y="46" fill="#334155" font-size="{BODY_SIZE}" text-anchor="end" font-family="monospace">{a_str} mm</text>

<text x="{PAD}" y="64" fill="#94a3b8" font-size="{SMALL_SIZE}">2c</text>
<text x="{STATE_W - PAD}" y="64" fill="#334155" font-size="{BODY_SIZE}" text-anchor="end" font-family="monospace">{c2_str} mm</text>

<line x1="{PAD}" y1="72" x2="{STATE_W - PAD}" y2="72" stroke="#e2e8f0"/>

<text x="{PAD}" y="90" fill="#94a3b8" font-size="{SMALL_SIZE}">Kr</text>
<text x="{STATE_W - PAD}" y="90" fill="{PURPLE}" font-size="{BODY_SIZE}" text-anchor="end" font-family="monospace" font-weight="600">{kr_str}</text>

<text x="{PAD}" y="108" fill="#94a3b8" font-size="{SMALL_SIZE}">Lr</text>
<text x="{STATE_W - PAD}" y="108" fill="{GREEN}" font-size="{BODY_SIZE}" text-anchor="end" font-family="monospace" font-weight="600">{lr_str}</text>
</g>
''')
    else:
        layers.add_elem(f'''
<g transform="translate({curr_x}, 0)">
<rect width="{STATE_W}" height="{STATE_H}" rx="12" fill="white" stroke="#cbd5e1" stroke-width="2" filter="url(#shadow)"/>
<rect width="{STATE_W}" height="32" rx="12" fill="#64748b"/>
<rect y="22" width="{STATE_W}" height="10" fill="#64748b"/>
<text x="{STATE_W//2}" y="22" fill="white" font-size="{D.f_body}" text-anchor="middle" font-weight="600">Final Crack State</text>

<text x="{PAD}" y="55" fill="#64748b" font-size="{D.f_small}">Crack Depth (a)</text>
<text x="{STATE_W - PAD}" y="55" fill="#334155" font-size="{D.f_body}" text-anchor="end" font-family="monospace" font-weight="600">{a_str} mm</text>
<text x="{STATE_W - PAD}" y="68" fill="{CYAN}" font-size="{D.f_tiny}" text-anchor="end">{a_growth_str}</text>

<text x="{PAD}" y="88" fill="#64748b" font-size="{D.f_small}">Surface Length (2c)</text>
<text x="{STATE_W - PAD}" y="88" fill="#334155" font-size="{D.f_body}" text-anchor="end" font-family="monospace" font-weight="600">{c2_str} mm</text>
<text x="{STATE_W - PAD}" y="101" fill="{BLUE}" font-size="{D.f_tiny}" text-anchor="end">{c_growth_str}</text>

<line x1="{PAD}" y1="110" x2="{STATE_W - PAD}" y2="110" stroke="#e2e8f0"/>

<text x="{PAD}" y="128" fill="#64748b" font-size="{D.f_small}">Kr (fracture ratio)</text>
<text x="{STATE_W - PAD}" y="128" fill="{PURPLE}" font-size="{D.f_body}" text-anchor="end" font-family="monospace" font-weight="700">{kr_str}</text>

<text x="{PAD}" y="148" fill="#64748b" font-size="{D.f_small}">Lr (load ratio)</text>
<text x="{STATE_W - PAD}" y="148" fill="{GREEN}" font-size="{D.f_body}" text-anchor="end" font-family="monospace" font-weight="700">{lr_str}</text>

<rect x="{PAD}" y="155" width="{STATE_W - 2*PAD}" height="12" rx="2" fill="#f8fafc"/>
<text x="{STATE_W//2}" y="164" fill="#94a3b8" font-size="{D.f_tiny}" text-anchor="middle">Final point on FAD</text>
</g>
''')
    
    curr_x += STATE_W
    
    total_w = curr_x
    total_h = LIFE_H if D == Z0 else LIFE_H
    
    svg = f'''<g>
{layers.render()}
</g>'''
    
    return svg, total_h, total_w


def results_section(data: Dict[str, Any], y_position: int = None) -> str:
    """Generate the RESULTS section with both zoom levels."""
    
    y = y_position if y_position is not None else SECTION_RESULTS_Y
    
    z0_svg, z0_h, z0_w = _results_cards(Z0, data)
    z1_svg, z1_h, z1_w = _results_cards(Z1, data)
    
    return f'''
<g class="results-section" transform="translate(30, {y})">
    <text x="0" y="20" fill="#475569" font-size="13" font-weight="700" letter-spacing="0.05em">RESULTS</text>
    <text x="0" y="40" fill="#94a3b8" font-size="9">Analysis output summary</text>
    
    <g class="zoom-1-only" transform="translate(0, 55)">
        {z0_svg}
    </g>
    
    <g class="zoom-2" transform="translate(0, 55)">
        {z1_svg}
    </g>
</g>
'''


def results_pill(x: int, y: int, D: LadderDims, data: Dict[str, Any]) -> Tuple[str, int]:
    """
    Simple results pill for end of main loop.
    Returns (svg, height).
    """
    
    if D == Z0:
        W = 160
        H = 50
    else:
        W = 200
        H = 65
    
    life = data.get('life', None)
    life_color = get_life_color(life)
    life_str = f'{life:.1f}' if life is not None else '--'
    
    failure_mode = data.get('failure_mode', None)
    mode_str = failure_mode.replace('_', ' ')[:12] if failure_mode else 'Pending'
    
    if D == Z0:
        svg = f'''
<g transform="translate({x - W//2}, {y})">
<rect width="{W}" height="{H}" rx="{H//2}" fill="{life_color}12" stroke="{life_color}" stroke-width="2"/>
<text x="{W//2}" y="20" fill="{life_color}" font-size="{D.f_title}" text-anchor="middle" font-weight="700">RESULTS</text>
<text x="{W//2}" y="38" fill="#64748b" font-size="{D.f_body}" text-anchor="middle">{life_str} years</text>
</g>
'''
    else:
        svg = f'''
<g transform="translate({x - W//2}, {y})">
<rect width="{W}" height="{H}" rx="{H//2}" fill="{life_color}12" stroke="{life_color}" stroke-width="2.5"/>
<text x="{W//2}" y="22" fill="{life_color}" font-size="{D.f_title + 2}" text-anchor="middle" font-weight="700">RESULTS</text>
<text x="{W//2}" y="42" fill="{life_color}" font-size="{D.f_body + 2}" text-anchor="middle" font-weight="600">{life_str} years</text>
<text x="{W//2}" y="58" fill="#64748b" font-size="{D.f_small}" text-anchor="middle">{mode_str}</text>
</g>
'''
    
    return svg, H