"""
STANDARDIZED FLOWCHART ELEMENTS v3

All visual elements for the flowchart with:
1. Consistent padding (PAD from all edges)
2. Proper text centering
3. Standardized dimensions
4. Returns bounds for automatic connection

Each element function returns (svg_string, bounds) where bounds
can be used to compute connection points.
"""

from typing import Tuple, Optional, Dict, Any
from .layout import (
    PAD, PAD_SM, HEADER_HEIGHT, HEADER_HEIGHT_SM,
    FLOW_BOX_HEIGHT, FLOW_DIAMOND_R, FLOW_DIAMOND_SM_R,
    FLOW_OPTION_HEIGHT, FLOW_RESULT_HEIGHT, FLOW_OUTPUT_HEIGHT,
    Bounds, DiamondBounds
)
from .styles import BLUE, PURPLE, CYAN, AMBER, GREEN, RED, GRAY


# =======================================================================
# QUESTION BOXES - Starting elements for decision flows
# =======================================================================

def question_box(
    x: int, y: int, w: int, h: int,
    color: str, title: str, subtitle: str = ""
) -> Tuple[str, Bounds]:
    """
    Question/prompt box - starting point of a flow.
    
    Args:
        x, y: Position
        w, h: Dimensions
        color: Theme color
        title: Main text
        subtitle: Secondary text
    
    Returns:
        (svg_string, Bounds)
    """
    # Calculate text positions with proper centering
    cx = w // 2
    
    if subtitle:
        # Two lines - split the height
        title_y = h // 2 - 6
        sub_y = h // 2 + 12
        sub_svg = f'<text x="{cx}" y="{sub_y}" fill="#64748b" font-size="8" text-anchor="middle">{subtitle}</text>'
    else:
        # Single line - center vertically
        title_y = h // 2 + 4
        sub_svg = ''
    
    svg = f'''<g transform="translate({x}, {y})">
<rect width="{w}" height="{h}" rx="10" fill="{color}08" stroke="{color}" stroke-width="1.5"/>
<text x="{cx}" y="{title_y}" fill="{color}" font-size="10" text-anchor="middle" font-weight="600">{title}</text>
{sub_svg}
</g>'''
    
    return svg, Bounds(x, y, w, h)


# =======================================================================
# DIAMONDS - Decision points
# =======================================================================

def diamond(
    cx: int, cy: int, r: int,
    color: str, text: str
) -> Tuple[str, DiamondBounds]:
    """
    Decision diamond.
    
    Args:
        cx, cy: Center position
        r: "Radius" (half diagonal)
        color: Border color
        text: Decision text
    
    Returns:
        (svg_string, DiamondBounds)
    """
    # Inner rect size (before rotation)
    inner = int(r * 0.707)  # r / sqrt(2)
    
    svg = f'''<g transform="translate({cx}, {cy})">
<g transform="rotate(45)">
<rect x="{-inner}" y="{-inner}" width="{inner*2}" height="{inner*2}" rx="6" fill="#fef3c7" stroke="{color}" stroke-width="1.5"/>
</g>
<text y="4" fill="#92400e" font-size="8" text-anchor="middle" font-weight="600">{text}</text>
</g>'''
    
    return svg, DiamondBounds(cx, cy, r)


def diamond_small(
    cx: int, cy: int, r: int,
    color: str, text: str
) -> Tuple[str, DiamondBounds]:
    """Smaller decision diamond."""
    inner = int(r * 0.707)
    
    svg = f'''<g transform="translate({cx}, {cy})">
<g transform="rotate(45)">
<rect x="{-inner}" y="{-inner}" width="{inner*2}" height="{inner*2}" rx="4" fill="#fef3c7" stroke="{color}" stroke-width="1.5"/>
</g>
<text y="3" fill="#92400e" font-size="7" text-anchor="middle" font-weight="600">{text}</text>
</g>'''
    
    return svg, DiamondBounds(cx, cy, r)


# =======================================================================
# OPTION PILLS - Selectable options
# =======================================================================

def option_pill(
    x: int, y: int, w: int, h: int,
    selected: bool, color: str,
    title: str, subtitle: str = ""
) -> Tuple[str, Bounds]:
    """
    Option pill for selection.
    
    Args:
        x, y: Position
        w, h: Dimensions
        selected: Whether this option is selected
        color: Theme color
        title: Main text
        subtitle: Secondary text
    """
    # Styling based on selection
    fill = f'{color}15' if selected else '#f8fafc'
    stroke = color if selected else '#e2e8f0'
    text_color = color if selected else '#64748b'
    stroke_width = '2' if selected else '1'
    font_weight = '600' if selected else '400'
    
    # Checkmark for selected
    check = ''
    if selected:
        check = f'''<circle cx="{w - PAD}" cy="{PAD}" r="5" fill="{color}"/>
<text x="{w - PAD}" y="{PAD + 3}" fill="white" font-size="6" text-anchor="middle">OK</text>'''
    
    # Text positioning
    cx = w // 2
    if subtitle:
        title_y = h // 2 - 6
        sub_y = h // 2 + 10
        sub_svg = f'<text x="{cx}" y="{sub_y}" fill="#94a3b8" font-size="7" text-anchor="middle">{subtitle}</text>'
    else:
        title_y = h // 2 + 4
        sub_svg = ''
    
    svg = f'''<g transform="translate({x}, {y})">
<rect width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_width}"/>
<text x="{cx}" y="{title_y}" fill="{text_color}" font-size="9" text-anchor="middle" font-weight="{font_weight}">{title}</text>
{sub_svg}
{check}
</g>'''
    
    return svg, Bounds(x, y, w, h)


def option_pill_expanded(
    x: int, y: int, w: int, h: int,
    selected: bool, color: str,
    title: str, line1: str, line2: str, line3: str
) -> Tuple[str, Bounds]:
    """
    Expanded option pill with 4 lines of text.
    For zoom level 2+ detail view.
    """
    fill = f'{color}12' if selected else '#f8fafc'
    stroke = color if selected else '#e2e8f0'
    text_color = color if selected else '#64748b'
    stroke_width = '2' if selected else '1'
    
    check = ''
    if selected:
        check = f'''<circle cx="{w - PAD_SM}" cy="{PAD_SM}" r="5" fill="{color}"/>
<text x="{w - PAD_SM}" y="{PAD_SM + 3}" fill="white" font-size="5" text-anchor="middle">OK</text>'''
    
    cx = w // 2
    
    svg = f'''<g transform="translate({x}, {y})">
<rect width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_width}"/>
<text x="{cx}" y="{PAD + 4}" fill="{text_color}" font-size="9" text-anchor="middle" font-weight="600">{title}</text>
<text x="{cx}" y="{PAD + 18}" fill="#64748b" font-size="7" text-anchor="middle">{line1}</text>
<text x="{cx}" y="{PAD + 30}" fill="#94a3b8" font-size="6" text-anchor="middle">{line2}</text>
<text x="{cx}" y="{PAD + 42}" fill="#94a3b8" font-size="6" text-anchor="middle">{line3}</text>
{check}
</g>'''
    
    return svg, Bounds(x, y, w, h)


def small_pill(
    x: int, y: int, w: int, h: int,
    selected: bool, color: str, text: str
) -> Tuple[str, Bounds]:
    """Small pill for binary choices (YES/NO, Mk calc, etc)."""
    fill = f'{color}12' if selected else '#f8fafc'
    stroke = color if selected else '#e2e8f0'
    text_color = color if selected else '#94a3b8'
    stroke_width = '2' if selected else '1'
    font_weight = '600' if selected else '400'
    
    check = ''
    if selected:
        check = f'''<circle cx="{w - PAD_SM}" cy="{h//2}" r="4" fill="{color}"/>
<text x="{w - PAD_SM}" y="{h//2 + 3}" fill="white" font-size="5" text-anchor="middle">OK</text>'''
    
    svg = f'''<g transform="translate({x}, {y})">
<rect width="{w}" height="{h}" rx="5" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_width}"/>
<text x="{w//2 - 4}" y="{h//2 + 4}" fill="{text_color}" font-size="8" text-anchor="middle" font-weight="{font_weight}">{text}</text>
{check}
</g>'''
    
    return svg, Bounds(x, y, w, h)


# =======================================================================
# RESULT BOXES - Outputs from decisions
# =======================================================================

def result_box(
    x: int, y: int, w: int, h: int,
    color: str, title: str, content: str
) -> Tuple[str, Bounds]:
    """
    Result box with colored header.
    """
    hdr_h = HEADER_HEIGHT
    cx = w // 2
    content_cy = hdr_h + (h - hdr_h) // 2
    
    svg = f'''<g transform="translate({x}, {y})">
<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="2" filter="url(#sh)"/>
<rect width="{w}" height="{hdr_h}" rx="8" fill="{color}"/>
<rect x="0" y="{hdr_h - 8}" width="{w}" height="8" fill="{color}"/>
<text x="{cx}" y="{hdr_h//2 + 5}" fill="white" font-size="9" text-anchor="middle" font-weight="600">{title}</text>
<text x="{cx}" y="{content_cy + 4}" fill="#334155" font-size="8" text-anchor="middle">{content}</text>
</g>'''
    
    return svg, Bounds(x, y, w, h)


def output_box(
    x: int, y: int, w: int, h: int,
    color: str, value: str
) -> Tuple[str, Bounds]:
    """
    Output value box (e.g., Lr_max = 1.234).
    """
    svg = f'''<g transform="translate({x}, {y})">
<rect width="{w}" height="{h}" rx="8" fill="{color}12" stroke="{color}" stroke-width="1.5"/>
<text x="{w//2}" y="{h//2 + 5}" fill="{color}" font-size="12" text-anchor="middle" font-weight="700">{value}</text>
</g>'''
    
    return svg, Bounds(x, y, w, h)


# =======================================================================
# SPECIALIZED ELEMENTS
# =======================================================================

def location_pills_row(
    x: int, y: int,
    selected: str, color: str,
    options: list = None
) -> Tuple[str, Bounds]:
    """
    Row of location option pills (EXT, INT, EMB, PLT, EPL).
    
    Args:
        x, y: Position
        selected: Currently selected option
        color: Theme color
        options: List of option strings (default: location options)
    
    Returns:
        (svg_string, Bounds) - bounds covers entire row
    """
    if options is None:
        options = ['EXT', 'INT', 'EMB', 'PLT', 'EPL']
    
    pill_w = 36
    pill_h = 32
    gap = 4
    total_w = len(options) * (pill_w + gap) - gap
    
    pills_svg = ''
    for i, opt in enumerate(options):
        sel = selected == opt
        px = i * (pill_w + gap)
        
        fill = f'{color}18' if sel else '#f8fafc'
        stroke = color if sel else '#e2e8f0'
        text_color = color if sel else '#94a3b8'
        stroke_width = '2' if sel else '1'
        font_weight = '600' if sel else '400'
        
        pills_svg += f'''<g transform="translate({px}, 0)">
<rect width="{pill_w}" height="{pill_h}" rx="4" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_width}"/>
<text x="{pill_w//2}" y="{pill_h//2 + 4}" fill="{text_color}" font-size="8" text-anchor="middle" font-weight="{font_weight}">{opt}</text>
</g>
'''
    
    svg = f'<g transform="translate({x}, {y})">{pills_svg}</g>'
    
    return svg, Bounds(x, y, total_w, pill_h)


def cp_pill(
    x: int, y: int,
    text: str, selected: bool, color: str
) -> Tuple[str, Bounds]:
    """Small cathodic protection option pill."""
    w, h = 36, 30
    
    fill = f'{color}18' if selected else '#f8fafc'
    stroke = color if selected else '#e2e8f0'
    text_color = color if selected else '#94a3b8'
    stroke_width = '1.5' if selected else '1'
    font_weight = '600' if selected else '400'
    
    svg = f'''<g transform="translate({x}, {y})">
<rect width="{w}" height="{h}" rx="4" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_width}"/>
<text x="{w//2}" y="{h//2 + 4}" fill="{text_color}" font-size="7" text-anchor="middle" font-weight="{font_weight}">{text}</text>
</g>'''
    
    return svg, Bounds(x, y, w, h)


def yn_pill(
    x: int, y: int,
    text: str, selected: bool, color: str
) -> Tuple[str, Bounds]:
    """YES/NO pill."""
    w, h = 44, 32
    
    fill = f'{color}18' if selected else '#f8fafc'
    stroke = color if selected else '#e2e8f0'
    text_color = color if selected else '#94a3b8'
    stroke_width = '1.5' if selected else '1'
    font_weight = '600' if selected else '400'
    
    svg = f'''<g transform="translate({x}, {y})">
<rect width="{w}" height="{h}" rx="5" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_width}"/>
<text x="{w//2}" y="{h//2 + 4}" fill="{text_color}" font-size="8" text-anchor="middle" font-weight="{font_weight}">{text}</text>
</g>'''
    
    return svg, Bounds(x, y, w, h)


def paris_box_compact(
    x: int, y: int, w: int, h: int,
    color: str, severity: str,
    m1: float, m2: float, dk_th: float
) -> Tuple[str, Bounds]:
    """Compact Paris law box."""
    status_map = {
        'low': '🟢 SLOW',
        'medium': '🟡 MODERATE', 
        'high': '🔴 FAST'
    }
    status = status_map.get(severity, '🟡')
    
    hdr_h = HEADER_HEIGHT_SM
    cx = w // 2
    
    svg = f'''<g transform="translate({x}, {y})">
<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="2" filter="url(#sh)"/>
<rect width="{w}" height="{hdr_h}" rx="8" fill="{color}"/>
<rect x="0" y="{hdr_h - 8}" width="{w}" height="8" fill="{color}"/>
<text x="{cx}" y="{hdr_h//2 + 4}" fill="white" font-size="8" text-anchor="middle" font-weight="600">PARIS LAW</text>
<text x="{PAD}" y="{hdr_h + 20}" fill="#334155" font-size="9" font-weight="600">m₁={m1:.2f}</text>
<text x="{cx}" y="{hdr_h + 20}" fill="#334155" font-size="9" text-anchor="middle" font-weight="600">m₂={m2:.2f}</text>
<text x="{w - PAD}" y="{hdr_h + 20}" fill="#334155" font-size="9" text-anchor="end" font-weight="600">ΔKth={dk_th:.0f}</text>
<text x="{cx}" y="{hdr_h + 42}" fill="{color}" font-size="9" text-anchor="middle" font-weight="600">{status} growth</text>
</g>'''
    
    return svg, Bounds(x, y, w, h)


# =======================================================================
# EXPANDED DETAIL ELEMENTS (zoom level 2+)
# =======================================================================

def material_box_expanded(
    x: int, y: int, w: int, h: int,
    is_pp: bool, sigma_y: float, sigma_u: float
) -> Tuple[str, Bounds]:
    """Expanded material properties box."""
    typ = "PP (Pipe-Pipe)" if is_pp else "PF (Pipe-Flange)"
    hdr_h = HEADER_HEIGHT
    
    # Progress bar showing yield vs ultimate
    bar_w = max(10, int((w - 2*PAD - 20) * sigma_y / sigma_u)) if sigma_u > 0 else 50
    
    svg = f'''<g transform="translate({x}, {y})">
<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{PURPLE}" stroke-width="2" filter="url(#sh)"/>
<rect width="{w}" height="{hdr_h}" rx="8" fill="{PURPLE}"/>
<rect x="0" y="{hdr_h - 8}" width="{w}" height="8" fill="{PURPLE}"/>
<text x="{w//2}" y="{hdr_h//2 + 5}" fill="white" font-size="9" text-anchor="middle" font-weight="600">{typ} Material</text>
<rect x="{PAD}" y="{hdr_h + PAD}" width="{w - 2*PAD}" height="10" rx="2" fill="#e2e8f0"/>
<rect x="{PAD}" y="{hdr_h + PAD}" width="{bar_w}" height="10" rx="2" fill="{GREEN}"/>
<text x="{PAD}" y="{hdr_h + 38}" fill="{GREEN}" font-size="8" font-weight="600">σy = {sigma_y:.0f} MPa</text>
<text x="{w - PAD}" y="{hdr_h + 38}" fill="{AMBER}" font-size="8" text-anchor="end" font-weight="600">σu = {sigma_u:.0f} MPa</text>
<line x1="{PAD}" y1="{hdr_h + 50}" x2="{w - PAD}" y2="{hdr_h + 50}" stroke="#e2e8f0"/>
<text x="{PAD}" y="{hdr_h + 66}" fill="#64748b" font-size="7">σy = Yield strength (elastic limit)</text>
<text x="{PAD}" y="{hdr_h + 80}" fill="#64748b" font-size="7">σu = Ultimate strength (failure)</text>
</g>'''
    
    return svg, Bounds(x, y, w, h)


def lr_box_expanded(
    x: int, y: int, w: int, h: int,
    lr_max: float, sigma_y: float, sigma_u: float
) -> Tuple[str, Bounds]:
    """Expanded Lr_max calculation box."""
    cx = w // 2
    
    svg = f'''<g transform="translate({x}, {y})">
<rect width="{w}" height="{h}" rx="8" fill="{GREEN}10" stroke="{GREEN}" stroke-width="1.5"/>
<text x="{cx}" y="{PAD + 18}" fill="{GREEN}" font-size="14" text-anchor="middle" font-weight="700">Lr_max = {lr_max:.4f}</text>
<text x="{cx}" y="{PAD + 38}" fill="#64748b" font-size="9" text-anchor="middle">Lr_max = (σy + σu) / (2 × σy)</text>
<text x="{cx}" y="{PAD + 54}" fill="#94a3b8" font-size="8" text-anchor="middle">= ({sigma_y:.0f} + {sigma_u:.0f}) / (2 × {sigma_y:.0f})</text>
<line x1="{PAD}" y1="{PAD + 66}" x2="{w - PAD}" y2="{PAD + 66}" stroke="#e2e8f0"/>
<text x="{cx}" y="{PAD + 82}" fill="#64748b" font-size="7" text-anchor="middle">Maximum load ratio on FAD curve</text>
</g>'''
    
    return svg, Bounds(x, y, w, h)


def formula_box_expanded(
    x: int, y: int, w: int, h: int,
    formula: str, annex: str
) -> Tuple[str, Bounds]:
    """Expanded formula reference box."""
    hdr_h = HEADER_HEIGHT
    
    svg = f'''<g transform="translate({x}, {y})">
<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{BLUE}" stroke-width="2" filter="url(#sh)"/>
<rect width="{w}" height="{hdr_h}" rx="8" fill="{BLUE}"/>
<rect x="0" y="{hdr_h - 8}" width="{w}" height="8" fill="{BLUE}"/>
<text x="{w//2}" y="{hdr_h//2 + 5}" fill="white" font-size="9" text-anchor="middle" font-weight="600">{formula} Formula</text>
<text x="{PAD}" y="{hdr_h + 22}" fill="#334155" font-size="9" font-weight="600">BS7910 Annex {annex}</text>
<line x1="{PAD}" y1="{hdr_h + 35}" x2="{w - PAD}" y2="{hdr_h + 35}" stroke="#e2e8f0"/>
<text x="{PAD}" y="{hdr_h + 54}" fill="#64748b" font-size="7" font-style="italic">K = Yσ√(πa) × geometry factors</text>
<text x="{PAD}" y="{hdr_h + 70}" fill="#94a3b8" font-size="7">Includes curvature correction Mm, Mb</text>
</g>'''
    
    return svg, Bounds(x, y, w, h)


def mk_box_expanded(
    x: int, y: int, w: int, h: int,
    selected: bool, color: str,
    title: str, line1: str, line2: str, line3: str
) -> Tuple[str, Bounds]:
    """Expanded Mk factor box."""
    fill = f'{color}10' if selected else '#f8fafc'
    stroke = color if selected else '#e2e8f0'
    text_color = color if selected else '#94a3b8'
    stroke_width = '2' if selected else '1'
    
    check = ''
    if selected:
        check = f'''<circle cx="{w - PAD_SM}" cy="{PAD_SM}" r="4" fill="{color}"/>
<text x="{w - PAD_SM}" y="{PAD_SM + 3}" fill="white" font-size="5" text-anchor="middle">OK</text>'''
    
    svg = f'''<g transform="translate({x}, {y})">
<rect width="{w}" height="{h}" rx="5" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_width}"/>
<text x="{w//2}" y="{PAD + 6}" fill="{text_color}" font-size="8" text-anchor="middle" font-weight="600">{title}</text>
<text x="{w//2}" y="{PAD + 20}" fill="#64748b" font-size="6" text-anchor="middle">{line1}</text>
<text x="{w//2}" y="{PAD + 32}" fill="#94a3b8" font-size="6" text-anchor="middle">{line2}</text>
<text x="{w//2}" y="{PAD + 44}" fill="#94a3b8" font-size="6" text-anchor="middle">{line3}</text>
{check}
</g>'''
    
    return svg, Bounds(x, y, w, h)


def paris_box_expanded(
    x: int, y: int, w: int, h: int,
    color: str, severity: str,
    m1: float, m2: float, dk_th: float
) -> Tuple[str, Bounds]:
    """Expanded Paris law box with full details."""
    status_map = {
        'low': '🟢 SLOW',
        'medium': '🟡 MODERATE', 
        'high': '🔴 FAST'
    }
    status = status_map.get(severity, '🟡')
    
    hdr_h = HEADER_HEIGHT
    cx = w // 2
    box_y = hdr_h + 52
    
    svg = f'''<g transform="translate({x}, {y})">
<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="2" filter="url(#sh)"/>
<rect width="{w}" height="{hdr_h}" rx="8" fill="{color}"/>
<rect x="0" y="{hdr_h - 8}" width="{w}" height="8" fill="{color}"/>
<text x="{cx}" y="{hdr_h//2 + 5}" fill="white" font-size="9" text-anchor="middle" font-weight="600">PARIS LAW CONSTANTS</text>
<text x="{cx}" y="{hdr_h + 24}" fill="#334155" font-size="10" text-anchor="middle" font-weight="600">da/dN = C × ΔK^m</text>
<text x="{cx}" y="{hdr_h + 40}" fill="#64748b" font-size="7" text-anchor="middle">crack growth per cycle</text>

<g transform="translate({PAD}, {box_y})">
<rect width="60" height="32" rx="4" fill="{color}10"/>
<text x="30" y="15" fill="#334155" font-size="9" text-anchor="middle" font-weight="600">m₁ = {m1:.2f}</text>
<text x="30" y="27" fill="#94a3b8" font-size="6" text-anchor="middle">below ΔKtr</text>
</g>

<g transform="translate({cx - 30}, {box_y})">
<rect width="60" height="32" rx="4" fill="{color}10"/>
<text x="30" y="15" fill="#334155" font-size="9" text-anchor="middle" font-weight="600">m₂ = {m2:.2f}</text>
<text x="30" y="27" fill="#94a3b8" font-size="6" text-anchor="middle">above ΔKtr</text>
</g>

<g transform="translate({w - PAD - 60}, {box_y})">
<rect width="60" height="32" rx="4" fill="{color}10"/>
<text x="30" y="15" fill="#334155" font-size="9" text-anchor="middle" font-weight="600">ΔKth = {dk_th:.0f}</text>
<text x="30" y="27" fill="#94a3b8" font-size="6" text-anchor="middle">threshold</text>
</g>

<text x="{cx}" y="{hdr_h + 100}" fill="{color}" font-size="10" text-anchor="middle" font-weight="600">{status} crack growth rate</text>
</g>'''
    
    return svg, Bounds(x, y, w, h)


def cp_pill_expanded(
    x: int, y: int,
    text: str, selected: bool, color: str,
    line1: str, line2: str
) -> Tuple[str, Bounds]:
    """Expanded CP option with description."""
    w, h = 40, 46
    
    fill = f'{color}15' if selected else '#f8fafc'
    stroke = color if selected else '#e2e8f0'
    text_color = color if selected else '#94a3b8'
    stroke_width = '1.5' if selected else '1'
    font_weight = '600' if selected else '400'
    
    svg = f'''<g transform="translate({x}, {y})">
<rect width="{w}" height="{h}" rx="4" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_width}"/>
<text x="{w//2}" y="{PAD_SM + 8}" fill="{text_color}" font-size="7" text-anchor="middle" font-weight="{font_weight}">{text}</text>
<text x="{w//2}" y="{PAD_SM + 20}" fill="#94a3b8" font-size="5" text-anchor="middle">{line1}</text>
<text x="{w//2}" y="{PAD_SM + 30}" fill="#94a3b8" font-size="5" text-anchor="middle">{line2}</text>
</g>'''
    
    return svg, Bounds(x, y, w, h)


def yn_pill_expanded(
    x: int, y: int,
    text: str, selected: bool, color: str,
    description: str
) -> Tuple[str, Bounds]:
    """Expanded YES/NO pill with description."""
    w, h = 50, 44
    
    fill = f'{color}15' if selected else '#f8fafc'
    stroke = color if selected else '#e2e8f0'
    text_color = color if selected else '#94a3b8'
    stroke_width = '1.5' if selected else '1'
    font_weight = '600' if selected else '400'
    
    svg = f'''<g transform="translate({x}, {y})">
<rect width="{w}" height="{h}" rx="5" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_width}"/>
<text x="{w//2}" y="{PAD_SM + 10}" fill="{text_color}" font-size="8" text-anchor="middle" font-weight="{font_weight}">{text}</text>
<text x="{w//2}" y="{PAD_SM + 24}" fill="#94a3b8" font-size="6" text-anchor="middle">{description}</text>
</g>'''
    
    return svg, Bounds(x, y, w, h)