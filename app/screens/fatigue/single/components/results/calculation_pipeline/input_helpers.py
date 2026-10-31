"""
Input Column Helpers - Shared rendering functions

Used by all input decision columns (1-3).
NO cross-column calculation dependencies - pure rendering utilities.
"""

from typing import Tuple
from .layout import (
    GAP, CORNER_R, CONN_R, ARROW_H, PAD, PAD_SM,
    HEADER_HEIGHT, HEADER_HEIGHT_SM,
    Bounds, DiamondBounds,
)
from .flow import (
    Layers,
    line_v, line_h, arrow_down, corner_dr, corner_dl, corner_rd, corner_ld,
    BLUE, PURPLE, CYAN, AMBER, GREEN, RED, GRAY, UNSELECTED,
)


# =======================================================================
# DYNAMIC TEXT SIZING
# =======================================================================

def text_width(text: str, font_size: int = 10) -> int:
    avg_char = font_size * 0.6
    return int(len(text) * avg_char)


def fit_width(text: str, font_size: int = 10, min_w: int = 60, pad: int = PAD) -> int:
    return max(min_w, text_width(text, font_size) + pad * 2)


# =======================================================================
# CONNECTION HELPERS
# =======================================================================

def add_dot(layers: Layers, x: int, y: int, color: str):
    layers.dots.append(f'<circle cx="{x}" cy="{y}" r="{CONN_R}" fill="{color}"/>')


def conn_line(layers: Layers, x: int, y1: int, y2: int, color: str):
    """Simple vertical line (no arrow)."""
    layers.add_conn(line_v(x, y1, y2, color), True)


def conn_arrow(layers: Layers, x: int, y1: int, y2: int, color: str, selected: bool = True):
    """Vertical line with arrow at end."""
    add_dot(layers, x, y1, color)
    layers.add_conn('\n'.join([
        line_v(x, y1 + CONN_R, y2 - ARROW_H, color),
        arrow_down(x, y2, color),
    ]), selected)


# =======================================================================
# ELEMENT RENDERERS
# =======================================================================

def render_box(x: int, y: int, w: int, h: int, color: str, 
               title: str, subtitle: str = "") -> Tuple[str, Bounds]:
    """Question box centered on x."""
    b = Bounds(x - w // 2, y, w, h)
    
    if subtitle:
        ty = h // 2 - 6
        sub = f'<text x="{w//2}" y="{h//2 + 12}" fill="#64748b" font-size="8" text-anchor="middle">{subtitle}</text>'
    else:
        ty = h // 2 + 4
        sub = ''
    
    svg = f'''<g transform="translate({b.x},{b.y})">
<rect width="{w}" height="{h}" rx="10" fill="{color}08" stroke="{color}" stroke-width="1.5"/>
<text x="{w//2}" y="{ty}" fill="{color}" font-size="10" text-anchor="middle" font-weight="600">{title}</text>
{sub}
</g>'''
    return svg, b


def render_diamond(cx: int, cy: int, r: int, color: str, text: str) -> Tuple[str, DiamondBounds]:
    """Diamond centered at cx, cy."""
    b = DiamondBounds(cx, cy, r)
    inner = int(r * 0.71)
    font = 8 if r < 25 else 9
    
    svg = f'''<g transform="translate({cx},{cy})">
<g transform="rotate(45)">
<rect x="{-inner}" y="{-inner}" width="{inner*2}" height="{inner*2}" rx="4" fill="#fef3c7" stroke="{color}" stroke-width="1.5"/>
</g>
<text y="4" fill="#92400e" font-size="{font}" text-anchor="middle" font-weight="600">{text}</text>
</g>'''
    return svg, b


def render_pill(x: int, y: int, w: int, h: int, selected: bool, color: str,
                title: str, subtitle: str = "") -> Tuple[str, Bounds]:
    """Option pill centered on x."""
    b = Bounds(x - w // 2, y, w, h)
    
    fill = f'{color}15' if selected else '#f8fafc'
    stroke = color if selected else '#e2e8f0'
    tc = color if selected else '#64748b'
    sw = '2' if selected else '1'
    fw = '600' if selected else '400'
    
    chk = ''
    if selected:
        chk = f'<circle cx="{w-12}" cy="12" r="5" fill="{color}"/><text x="{w-12}" y="15" fill="white" font-size="6" text-anchor="middle">OK</text>'
    
    if subtitle:
        ty = h // 2 - 5
        sub = f'<text x="{w//2}" y="{h//2 + 10}" fill="#94a3b8" font-size="7" text-anchor="middle">{subtitle}</text>'
    else:
        ty = h // 2 + 4
        sub = ''
    
    svg = f'''<g transform="translate({b.x},{b.y})">
<rect width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
<text x="{w//2}" y="{ty}" fill="{tc}" font-size="9" text-anchor="middle" font-weight="{fw}">{title}</text>
{sub}{chk}
</g>'''
    return svg, b


def render_pill_expanded(x: int, y: int, w: int, h: int, selected: bool, color: str,
                         title: str, line1: str, line2: str, line3: str) -> Tuple[str, Bounds]:
    """Expanded pill with 4 lines of text."""
    b = Bounds(x - w // 2, y, w, h)
    
    fill = f'{color}12' if selected else '#f8fafc'
    stroke = color if selected else '#e2e8f0'
    tc = color if selected else '#64748b'
    sw = '2' if selected else '1'
    
    chk = ''
    if selected:
        chk = f'<circle cx="{w-10}" cy="10" r="5" fill="{color}"/><text x="{w-10}" y="13" fill="white" font-size="5" text-anchor="middle">OK</text>'
    
    svg = f'''<g transform="translate({b.x},{b.y})">
<rect width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
<text x="{w//2}" y="{PAD + 4}" fill="{tc}" font-size="9" text-anchor="middle" font-weight="600">{title}</text>
<text x="{w//2}" y="{PAD + 18}" fill="#64748b" font-size="7" text-anchor="middle">{line1}</text>
<text x="{w//2}" y="{PAD + 30}" fill="#94a3b8" font-size="6" text-anchor="middle">{line2}</text>
<text x="{w//2}" y="{PAD + 42}" fill="#94a3b8" font-size="6" text-anchor="middle">{line3}</text>
{chk}
</g>'''
    return svg, b


def render_pill_sm(x: int, y: int, w: int, h: int, selected: bool, 
                   color: str, title: str) -> Tuple[str, Bounds]:
    """Small pill centered on x."""
    b = Bounds(x - w // 2, y, w, h)
    
    fill = f'{color}18' if selected else '#f8fafc'
    stroke = color if selected else '#e2e8f0'
    tc = color if selected else '#94a3b8'
    sw = '2' if selected else '1'
    fw = '600' if selected else '400'
    
    svg = f'''<g transform="translate({b.x},{b.y})">
<rect width="{w}" height="{h}" rx="4" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
<text x="{w//2}" y="{h//2+4}" fill="{tc}" font-size="8" text-anchor="middle" font-weight="{fw}">{title}</text>
</g>'''
    return svg, b


def render_result(x: int, y: int, w: int, h: int, color: str,
                  title: str, content: str) -> Tuple[str, Bounds]:
    """Result box with colored header, centered on x."""
    b = Bounds(x - w // 2, y, w, h)
    hdr = HEADER_HEIGHT
    
    svg = f'''<g transform="translate({b.x},{b.y})">
<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="2" filter="url(#shadow)"/>
<rect width="{w}" height="{hdr}" rx="8" fill="{color}"/>
<rect y="{hdr-8}" width="{w}" height="8" fill="{color}"/>
<text x="{w//2}" y="{hdr//2+5}" fill="white" font-size="9" text-anchor="middle" font-weight="600">{title}</text>
<text x="{w//2}" y="{hdr+(h-hdr)//2+4}" fill="#334155" font-size="8" text-anchor="middle">{content}</text>
</g>'''
    return svg, b


def render_output(x: int, y: int, w: int, h: int, color: str, value: str) -> Tuple[str, Bounds]:
    """Output value box centered on x."""
    b = Bounds(x - w // 2, y, w, h)
    
    svg = f'''<g transform="translate({b.x},{b.y})">
<rect width="{w}" height="{h}" rx="8" fill="{color}12" stroke="{color}" stroke-width="1.5"/>
<text x="{w//2}" y="{h//2+5}" fill="{color}" font-size="12" text-anchor="middle" font-weight="700">{value}</text>
</g>'''
    return svg, b


def render_paris(x: int, y: int, w: int, h: int, color: str,
                 sev: str, m1: float, m2: float, dk: float) -> Tuple[str, Bounds]:
    """Paris law box centered on x."""
    status = {'low': '🟢 SLOW', 'medium': '🟡 MODERATE', 'high': '🔴 FAST'}.get(sev, '🟡')
    b = Bounds(x - w // 2, y, w, h)
    hdr = HEADER_HEIGHT_SM
    
    svg = f'''<g transform="translate({b.x},{b.y})">
<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="2" filter="url(#shadow)"/>
<rect width="{w}" height="{hdr}" rx="8" fill="{color}"/>
<rect y="{hdr-8}" width="{w}" height="8" fill="{color}"/>
<text x="{w//2}" y="{hdr//2+4}" fill="white" font-size="8" text-anchor="middle" font-weight="600">PARIS LAW</text>
<text x="{PAD}" y="{hdr+20}" fill="#334155" font-size="9" font-weight="600">m₁={m1:.2f}</text>
<text x="{w//2}" y="{hdr+20}" fill="#334155" font-size="9" text-anchor="middle" font-weight="600">m₂={m2:.2f}</text>
<text x="{w-PAD}" y="{hdr+20}" fill="#334155" font-size="9" text-anchor="end" font-weight="600">ΔKth={dk:.0f}</text>
<text x="{w//2}" y="{hdr+42}" fill="{color}" font-size="9" text-anchor="middle" font-weight="600">{status} growth</text>
</g>'''
    return svg, b


# =======================================================================
# EXPANDED ZOOM-2 COMPONENTS
# =======================================================================

# def render_material_box(x: int, y: int, w: int, h: int, is_pp: bool, 
#                         sigma_y: float, sigma_u: float) -> Tuple[str, Bounds]:
#     """Expanded material properties box."""
#     b = Bounds(x - w // 2, y, w, h)
#     typ = "PP (Pipe-Pipe)" if is_pp else "PF (Pipe-Flange)"
#     hdr = HEADER_HEIGHT
#     bw = max(10, int((w - 2*PAD - 20) * sigma_y / sigma_u)) if sigma_u > 0 else 50
    
#     svg = f'''<g transform="translate({b.x},{b.y})">
# <rect width="{w}" height="{h}" rx="8" fill="white" stroke="{PURPLE}" stroke-width="2" filter="url(#shadow)"/>
# <rect width="{w}" height="{hdr}" rx="8" fill="{PURPLE}"/>
# <rect y="{hdr-8}" width="{w}" height="8" fill="{PURPLE}"/>
# <text x="{w//2}" y="{hdr//2+5}" fill="white" font-size="9" text-anchor="middle" font-weight="600">{typ} Material</text>
# <rect x="{PAD}" y="{hdr+PAD}" width="{w-2*PAD}" height="10" rx="2" fill="#e2e8f0"/>
# <rect x="{PAD}" y="{hdr+PAD}" width="{bw}" height="10" rx="2" fill="{GREEN}"/>
# <text x="{PAD}" y="{hdr+38}" fill="{GREEN}" font-size="8" font-weight="600">σy = {sigma_y:.0f} MPa</text>
# <text x="{w-PAD}" y="{hdr+38}" fill="{AMBER}" font-size="8" text-anchor="end" font-weight="600">σu = {sigma_u:.0f} MPa</text>
# <line x1="{PAD}" y1="{hdr+50}" x2="{w-PAD}" y2="{hdr+50}" stroke="#e2e8f0"/>
# <text x="{PAD}" y="{hdr+66}" fill="#64748b" font-size="7">σy = Yield strength (elastic limit)</text>
# <text x="{PAD}" y="{hdr+80}" fill="#64748b" font-size="7">σu = Ultimate strength (failure)</text>
# </g>'''
#     return svg, b


# def render_lr_box(x: int, y: int, w: int, h: int, lr: float,
#                   sigma_y: float, sigma_u: float) -> Tuple[str, Bounds]:
#     """Expanded Lr_max calculation box."""
#     b = Bounds(x - w // 2, y, w, h)
    
#     svg = f'''<g transform="translate({b.x},{b.y})">
# <rect width="{w}" height="{h}" rx="8" fill="{GREEN}10" stroke="{GREEN}" stroke-width="1.5"/>
# <text x="{w//2}" y="{PAD+18}" fill="{GREEN}" font-size="14" text-anchor="middle" font-weight="700">Lr_max = {lr:.4f}</text>
# <text x="{w//2}" y="{PAD+38}" fill="#64748b" font-size="9" text-anchor="middle">Lr_max = (σy + σu) / (2 × σy)</text>
# <text x="{w//2}" y="{PAD+54}" fill="#94a3b8" font-size="8" text-anchor="middle">= ({sigma_y:.0f} + {sigma_u:.0f}) / (2 × {sigma_y:.0f})</text>
# <line x1="{PAD}" y1="{PAD+66}" x2="{w-PAD}" y2="{PAD+66}" stroke="#e2e8f0"/>
# <text x="{w//2}" y="{PAD+82}" fill="#64748b" font-size="7" text-anchor="middle">Maximum load ratio on FAD curve</text>
# </g>'''
#     return svg, b


def render_material_box(x: int, y: int, w: int, h: int, is_pp: bool, 
                        sigma_y: float, sigma_u: float) -> Tuple[str, Bounds]:
    """Expanded material properties box with strength visualization."""
    b = Bounds(x - w // 2, y, w, h)
    typ = "PP (Pipe-Pipe)" if is_pp else "PF (Pipe-Flange)"
    hdr = HEADER_HEIGHT
    
    # Calculate bar widths for visualization
    bar_total_w = w - 2*PAD
    ratio = sigma_y / sigma_u if sigma_u > 0 else 0.8
    bar_y_w = int(bar_total_w * ratio)
    pct = int(ratio * 100)
    
    svg = f'''<g transform="translate({b.x},{b.y})">
<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{PURPLE}" stroke-width="2" filter="url(#shadow)"/>
<rect width="{w}" height="{hdr}" rx="8" fill="{PURPLE}"/>
<rect y="{hdr-8}" width="{w}" height="8" fill="{PURPLE}"/>
<text x="{w//2}" y="{hdr//2+5}" fill="white" font-size="9" text-anchor="middle" font-weight="600">{typ} Material</text>

<!-- Strength bar visualization -->
<text x="{PAD}" y="{hdr+18}" fill="#64748b" font-size="7">Yield vs Ultimate Strength</text>
<rect x="{PAD}" y="{hdr+24}" width="{bar_total_w}" height="14" rx="3" fill="#fef3c7" stroke="{AMBER}" stroke-width="1"/>
<rect x="{PAD}" y="{hdr+24}" width="{bar_y_w}" height="14" rx="3" fill="{GREEN}"/>
<text x="{PAD + bar_y_w//2}" y="{hdr+34}" fill="white" font-size="7" text-anchor="middle" font-weight="600">σy</text>
<text x="{PAD + bar_y_w + (bar_total_w - bar_y_w)//2}" y="{hdr+34}" fill="{AMBER}" font-size="7" text-anchor="middle" font-weight="600">reserve</text>

<!-- Values -->
<text x="{PAD}" y="{hdr+56}" fill="{GREEN}" font-size="9" font-weight="600">σy = {sigma_y:.0f} MPa</text>
<text x="{w-PAD}" y="{hdr+56}" fill="{AMBER}" font-size="9" text-anchor="end" font-weight="600">σu = {sigma_u:.0f} MPa</text>
<text x="{w//2}" y="{hdr+56}" fill="#64748b" font-size="8" text-anchor="middle">({pct}%)</text>

<line x1="{PAD}" y1="{hdr+68}" x2="{w-PAD}" y2="{hdr+68}" stroke="#e2e8f0"/>

<!-- Explanations -->
<text x="{PAD}" y="{hdr+84}" fill="#64748b" font-size="7">σy = Yield strength (elastic limit)</text>
<text x="{PAD}" y="{hdr+98}" fill="#64748b" font-size="7">σu = Ultimate strength (failure point)</text>
<text x="{PAD}" y="{hdr+112}" fill="#94a3b8" font-size="6">Reserve = margin before material fails</text>
</g>'''
    return svg, b


def render_lr_box(x: int, y: int, w: int, h: int, lr: float,
                  sigma_y: float, sigma_u: float) -> Tuple[str, Bounds]:
    """Expanded Lr_max calculation box with formula breakdown."""
    b = Bounds(x - w // 2, y, w, h)
    
    svg = f'''<g transform="translate({b.x},{b.y})">
<rect width="{w}" height="{h}" rx="8" fill="{GREEN}08" stroke="{GREEN}" stroke-width="2"/>

<!-- Main result -->
<text x="{w//2}" y="{PAD+22}" fill="{GREEN}" font-size="16" text-anchor="middle" font-weight="700">Lr_max = {lr:.4f}</text>

<!-- Formula -->
<text x="{w//2}" y="{PAD+44}" fill="#334155" font-size="9" text-anchor="middle" font-weight="500">Lr_max = (σy + σu) / (2 × σy)</text>

<!-- Calculation -->
<text x="{w//2}" y="{PAD+62}" fill="#64748b" font-size="8" text-anchor="middle">= ({sigma_y:.0f} + {sigma_u:.0f}) / (2 × {sigma_y:.0f})</text>
<text x="{w//2}" y="{PAD+78}" fill="#94a3b8" font-size="8" text-anchor="middle">= {sigma_y + sigma_u:.0f} / {2*sigma_y:.0f}</text>

<line x1="{PAD}" y1="{PAD+90}" x2="{w-PAD}" y2="{PAD+90}" stroke="#e2e8f0"/>

<!-- Explanation -->
<text x="{w//2}" y="{PAD+108}" fill="#64748b" font-size="7" text-anchor="middle">Maximum load ratio on FAD curve</text>
<text x="{w//2}" y="{PAD+122}" fill="#94a3b8" font-size="6" text-anchor="middle">Defines the cutoff for plastic collapse</text>
</g>'''
    return svg, b


# def render_formula_box(x: int, y: int, w: int, h: int, 
#                        formula: str, annex: str) -> Tuple[str, Bounds]:
#     """Expanded formula box."""
#     b = Bounds(x - w // 2, y, w, h)
#     hdr = HEADER_HEIGHT
    
#     svg = f'''<g transform="translate({b.x},{b.y})">
# <rect width="{w}" height="{h}" rx="8" fill="white" stroke="{BLUE}" stroke-width="2" filter="url(#shadow)"/>
# <rect width="{w}" height="{hdr}" rx="8" fill="{BLUE}"/>
# <rect y="{hdr-8}" width="{w}" height="8" fill="{BLUE}"/>
# <text x="{w//2}" y="{hdr//2+5}" fill="white" font-size="9" text-anchor="middle" font-weight="600">{formula} Formula</text>
# <text x="{PAD}" y="{hdr+22}" fill="#334155" font-size="9" font-weight="600">BS7910 Annex {annex}</text>
# <line x1="{PAD}" y1="{hdr+35}" x2="{w-PAD}" y2="{hdr+35}" stroke="#e2e8f0"/>
# <text x="{PAD}" y="{hdr+54}" fill="#64748b" font-size="7" font-style="italic">K = Yσ√(πa) × geometry factors</text>
# <text x="{PAD}" y="{hdr+70}" fill="#94a3b8" font-size="7">Includes curvature correction Mm, Mb</text>
# </g>'''
#     return svg, b


def render_formula_box(x: int, y: int, w: int, h: int, 
                       formula: str, annex: str) -> Tuple[str, Bounds]:
    """Expanded formula box with K equation details."""
    b = Bounds(x - w // 2, y, w, h)
    hdr = HEADER_HEIGHT
    
    svg = f'''<g transform="translate({b.x},{b.y})">
<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{BLUE}" stroke-width="2" filter="url(#shadow)"/>
<rect width="{w}" height="{hdr}" rx="8" fill="{BLUE}"/>
<rect y="{hdr-8}" width="{w}" height="8" fill="{BLUE}"/>
<text x="{w//2}" y="{hdr//2+5}" fill="white" font-size="9" text-anchor="middle" font-weight="600">{formula} Formula</text>

<text x="{PAD}" y="{hdr+20}" fill="#334155" font-size="9" font-weight="600">BS7910 Annex {annex}</text>
<line x1="{PAD}" y1="{hdr+32}" x2="{w-PAD}" y2="{hdr+32}" stroke="#e2e8f0"/>

<text x="{w//2}" y="{hdr+52}" fill="{BLUE}" font-size="10" text-anchor="middle" font-weight="600" font-style="italic">K = Yσ√(πa)</text>
<text x="{w//2}" y="{hdr+68}" fill="#64748b" font-size="7" text-anchor="middle">Stress intensity factor</text>

<line x1="{PAD}" y1="{hdr+80}" x2="{w-PAD}" y2="{hdr+80}" stroke="#e2e8f0"/>
<text x="{PAD}" y="{hdr+96}" fill="#94a3b8" font-size="6">Y = geometry factor (Mm, Mb)</text>
<text x="{PAD}" y="{hdr+108}" fill="#94a3b8" font-size="6">σ = applied stress</text>
<text x="{PAD}" y="{hdr+120}" fill="#94a3b8" font-size="6">a = crack depth</text>
</g>'''
    return svg, b


def render_mk_box(x: int, y: int, w: int, h: int, selected: bool, color: str,
                  title: str, line1: str, line2: str, line3: str) -> Tuple[str, Bounds]:
    """Expanded Mk option box."""
    b = Bounds(x - w // 2, y, w, h)
    fill = f'{color}10' if selected else '#f8fafc'
    stroke = color if selected else '#e2e8f0'
    tc = color if selected else '#94a3b8'
    sw = '2' if selected else '1'
    
    chk = ''
    if selected:
        chk = f'<circle cx="{w-10}" cy="10" r="4" fill="{color}"/><text x="{w-10}" y="13" fill="white" font-size="5" text-anchor="middle">OK</text>'
    
    svg = f'''<g transform="translate({b.x},{b.y})">
<rect width="{w}" height="{h}" rx="5" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
<text x="{w//2}" y="{PAD+6}" fill="{tc}" font-size="8" text-anchor="middle" font-weight="600">{title}</text>
<text x="{w//2}" y="{PAD+20}" fill="#64748b" font-size="6" text-anchor="middle">{line1}</text>
<text x="{w//2}" y="{PAD+32}" fill="#94a3b8" font-size="6" text-anchor="middle">{line2}</text>
<text x="{w//2}" y="{PAD+44}" fill="#94a3b8" font-size="6" text-anchor="middle">{line3}</text>
{chk}
</g>'''
    return svg, b


def render_paris_expanded(x: int, y: int, w: int, h: int, color: str,
                          sev: str, m1: float, m2: float, dk: float) -> Tuple[str, Bounds]:
    """Expanded Paris law box."""
    status = {'low': '🟢 SLOW', 'medium': '🟡 MODERATE', 'high': '🔴 FAST'}.get(sev, '🟡')
    b = Bounds(x - w // 2, y, w, h)
    hdr = HEADER_HEIGHT
    box_y = hdr + 52
    
    svg = f'''<g transform="translate({b.x},{b.y})">
<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="2" filter="url(#shadow)"/>
<rect width="{w}" height="{hdr}" rx="8" fill="{color}"/>
<rect y="{hdr-8}" width="{w}" height="8" fill="{color}"/>
<text x="{w//2}" y="{hdr//2+5}" fill="white" font-size="9" text-anchor="middle" font-weight="600">PARIS LAW CONSTANTS</text>
<text x="{w//2}" y="{hdr+24}" fill="#334155" font-size="10" text-anchor="middle" font-weight="600">da/dN = C × ΔK^m</text>
<text x="{w//2}" y="{hdr+40}" fill="#64748b" font-size="7" text-anchor="middle">crack growth per cycle</text>
<g transform="translate({PAD},{box_y})"><rect width="60" height="32" rx="4" fill="{color}10"/><text x="30" y="15" fill="#334155" font-size="9" text-anchor="middle" font-weight="600">m₁ = {m1:.2f}</text><text x="30" y="27" fill="#94a3b8" font-size="6" text-anchor="middle">below ΔKtr</text></g>
<g transform="translate({w//2-30},{box_y})"><rect width="60" height="32" rx="4" fill="{color}10"/><text x="30" y="15" fill="#334155" font-size="9" text-anchor="middle" font-weight="600">m₂ = {m2:.2f}</text><text x="30" y="27" fill="#94a3b8" font-size="6" text-anchor="middle">above ΔKtr</text></g>
<g transform="translate({w-PAD-60},{box_y})"><rect width="60" height="32" rx="4" fill="{color}10"/><text x="30" y="15" fill="#334155" font-size="9" text-anchor="middle" font-weight="600">ΔKth = {dk:.0f}</text><text x="30" y="27" fill="#94a3b8" font-size="6" text-anchor="middle">threshold</text></g>
<text x="{w//2}" y="{hdr+100}" fill="{color}" font-size="10" text-anchor="middle" font-weight="600">{status} crack growth rate</text>
</g>'''
    return svg, b


# =======================================================================
# SPLIT/MERGE PATTERNS (SYMMETRIC)
# =======================================================================

def split2_sym(layers: Layers, cx: int, y1: int, spread: int, y2: int, 
               color: str, left_sel: bool, right_sel: bool):
    """Symmetric 2-way split from point to two targets."""
    bar_y = y1 + (y2 - y1) // 3
    
    add_dot(layers, cx, y1, color)
    layers.add_conn(line_v(cx, y1 + CONN_R, bar_y - CORNER_R, color), True)
    
    # Left branch
    lc = color if left_sel else UNSELECTED
    layers.add_conn('\n'.join([
        corner_dl(cx, bar_y, CORNER_R, lc),
        line_h(cx - spread + CORNER_R, bar_y, cx - CORNER_R, lc),
        corner_ld(cx - spread, bar_y, CORNER_R, lc),
        line_v(cx - spread, bar_y + CORNER_R, y2 - ARROW_H, lc),
        arrow_down(cx - spread, y2, lc),
    ]), left_sel)
    
    # Right branch
    rc = color if right_sel else UNSELECTED
    layers.add_conn('\n'.join([
        corner_dr(cx, bar_y, CORNER_R, rc),
        line_h(cx + CORNER_R, bar_y, cx + spread - CORNER_R, rc),
        corner_rd(cx + spread, bar_y, CORNER_R, rc),
        line_v(cx + spread, bar_y + CORNER_R, y2 - ARROW_H, rc),
        arrow_down(cx + spread, y2, rc),
    ]), right_sel)


def split3_sym(layers: Layers, cx: int, y1: int, spread: int, y2: int,
               color: str, left_sel: bool, center_sel: bool, right_sel: bool):
    """Symmetric 3-way split."""
    bar_y = y1 + (y2 - y1) // 3
    
    add_dot(layers, cx, y1, color)
    
    # Center goes straight
    cc = color if center_sel else UNSELECTED
    layers.add_conn('\n'.join([
        line_v(cx, y1 + CONN_R, y2 - ARROW_H, cc),
        arrow_down(cx, y2, cc),
    ]), center_sel)
    
    # Left
    lc = color if left_sel else UNSELECTED
    layers.add_conn('\n'.join([
        corner_dl(cx, bar_y, CORNER_R, lc),
        line_h(cx - spread + CORNER_R, bar_y, cx - CORNER_R, lc),
        corner_ld(cx - spread, bar_y, CORNER_R, lc),
        line_v(cx - spread, bar_y + CORNER_R, y2 - ARROW_H, lc),
        arrow_down(cx - spread, y2, lc),
    ]), left_sel)
    
    # Right
    rc = color if right_sel else UNSELECTED
    layers.add_conn('\n'.join([
        corner_dr(cx, bar_y, CORNER_R, rc),
        line_h(cx + CORNER_R, bar_y, cx + spread - CORNER_R, rc),
        corner_rd(cx + spread, bar_y, CORNER_R, rc),
        line_v(cx + spread, bar_y + CORNER_R, y2 - ARROW_H, rc),
        arrow_down(cx + spread, y2, rc),
    ]), right_sel)

def split_n_to_positions(layers: Layers, cx: int, y1: int, y2: int,
                         color: str, positions: list, selected_idx: int):
    """
    Split from center to N positions with rounded corners.
    
    Args:
        layers: Layers object
        cx: Center x (start point)
        y1: Start y (bottom of source element)
        y2: Target y (top of target elements)
        color: Line color
        positions: List of x positions for targets
        selected_idx: Index of selected target (0-based)
    """
    bar_y = y1 + (y2 - y1) // 3
    
    add_dot(layers, cx, y1, color)
    layers.add_conn(line_v(cx, y1 + CONN_R, bar_y, color), True)
    
    for i, pos in enumerate(positions):
        sel = (i == selected_idx)
        c = color if sel else UNSELECTED
        
        if pos < cx:
            # Left branch
            layers.add_conn('\n'.join([
                corner_dl(cx, bar_y, CORNER_R, c),
                line_h(pos + CORNER_R, bar_y, cx - CORNER_R, c),
                corner_ld(pos, bar_y, CORNER_R, c),
                line_v(pos, bar_y + CORNER_R, y2 - ARROW_H, c),
                arrow_down(pos, y2, c),
            ]), sel)
        elif pos > cx:
            # Right branch
            layers.add_conn('\n'.join([
                corner_dr(cx, bar_y, CORNER_R, c),
                line_h(cx + CORNER_R, bar_y, pos - CORNER_R, c),
                corner_rd(pos, bar_y, CORNER_R, c),
                line_v(pos, bar_y + CORNER_R, y2 - ARROW_H, c),
                arrow_down(pos, y2, c),
            ]), sel)
        else:
            # Center - straight down
            layers.add_conn('\n'.join([
                line_v(cx, bar_y, y2 - ARROW_H, c),
                arrow_down(cx, y2, c),
            ]), sel)

def merge2_sym(layers: Layers, cx: int, y1: int, spread: int, y2: int,
               color: str, left_sel: bool, right_sel: bool):
    """Symmetric 2-way merge to point."""
    bar_y = y1 + (y2 - y1) // 2
    
    lc = color if left_sel else UNSELECTED
    rc = color if right_sel else UNSELECTED
    
    add_dot(layers, cx - spread, y1, lc)
    add_dot(layers, cx + spread, y1, rc)
    
    # Left
    layers.add_conn('\n'.join([
        line_v(cx - spread, y1 + CONN_R, bar_y - CORNER_R, lc),
        corner_dr(cx - spread, bar_y, CORNER_R, lc),
        line_h(cx - spread + CORNER_R, bar_y, cx - CORNER_R, lc),
        corner_rd(cx, bar_y, CORNER_R, lc),
    ]), left_sel)
    
    # Right
    layers.add_conn('\n'.join([
        line_v(cx + spread, y1 + CONN_R, bar_y - CORNER_R, rc),
        corner_dl(cx + spread, bar_y, CORNER_R, rc),
        line_h(cx + CORNER_R, bar_y, cx + spread - CORNER_R, rc),
        corner_ld(cx, bar_y, CORNER_R, rc),
    ]), right_sel)
    
    # Down
    layers.add_conn('\n'.join([
        line_v(cx, bar_y + CORNER_R, y2 - ARROW_H, color),
        arrow_down(cx, y2, color),
    ]), True)


def merge3_sym(layers: Layers, cx: int, y1: int, spread: int, y2: int,
               color: str, left_sel: bool, center_sel: bool, right_sel: bool):
    """Symmetric 3-way merge."""
    bar_y = y1 + (y2 - y1) // 2
    
    lc = color if left_sel else UNSELECTED
    cc = color if center_sel else UNSELECTED
    rc = color if right_sel else UNSELECTED
    
    add_dot(layers, cx - spread, y1, lc)
    add_dot(layers, cx, y1, cc)
    add_dot(layers, cx + spread, y1, rc)
    
    # Left
    layers.add_conn('\n'.join([
        line_v(cx - spread, y1 + CONN_R, bar_y - CORNER_R, lc),
        corner_dr(cx - spread, bar_y, CORNER_R, lc),
        line_h(cx - spread + CORNER_R, bar_y, cx - CORNER_R, lc),
        corner_rd(cx, bar_y, CORNER_R, lc),
    ]), left_sel)
    
    # Center
    layers.add_conn(line_v(cx, y1 + CONN_R, bar_y + CORNER_R, cc), center_sel)
    
    # Right
    layers.add_conn('\n'.join([
        line_v(cx + spread, y1 + CONN_R, bar_y - CORNER_R, rc),
        corner_dl(cx + spread, bar_y, CORNER_R, rc),
        line_h(cx + CORNER_R, bar_y, cx + spread - CORNER_R, rc),
        corner_ld(cx, bar_y, CORNER_R, rc),
    ]), right_sel)
    
    # Down
    layers.add_conn('\n'.join([
        line_v(cx, bar_y + CORNER_R, y2 - ARROW_H, color),
        arrow_down(cx, y2, color),
    ]), True)


def merge2_to_arrow(layers: Layers, cx: int, y1: int, spread: int, end_y: int,
                    color: str, left_sel: bool, right_sel: bool):
    """Merge two branches to final arrow."""
    bar_y = y1 + (end_y - y1) // 2
    
    lc = color if left_sel else UNSELECTED
    rc = color if right_sel else UNSELECTED
    
    add_dot(layers, cx - spread, y1, lc)
    add_dot(layers, cx + spread, y1, rc)
    
    # Left
    layers.add_conn('\n'.join([
        line_v(cx - spread, y1 + CONN_R, bar_y - CORNER_R, lc),
        corner_dr(cx - spread, bar_y, CORNER_R, lc),
        line_h(cx - spread + CORNER_R, bar_y, cx - CORNER_R, lc),
        corner_rd(cx, bar_y, CORNER_R, lc),
    ]), left_sel)
    
    # Right
    layers.add_conn('\n'.join([
        line_v(cx + spread, y1 + CONN_R, bar_y - CORNER_R, rc),
        corner_dl(cx + spread, bar_y, CORNER_R, rc),
        line_h(cx + CORNER_R, bar_y, cx + spread - CORNER_R, rc),
        corner_ld(cx, bar_y, CORNER_R, rc),
    ]), right_sel)
    
    # Down to end
    layers.add_conn('\n'.join([
        line_v(cx, bar_y + CORNER_R, end_y - ARROW_H, color),
        arrow_down(cx, end_y, color),
    ]), True)


def bypass_elbow(layers: Layers, x1: int, y1: int, cx: int, y2: int, 
                 color: str, selected: bool = True):
    """Elbow from x1,y1 to cx,y2 (right then down)."""
    c = color if selected else UNSELECTED
    elbow_y = y1 + 30
    
    add_dot(layers, x1, y1, c)
    layers.add_conn('\n'.join([
        line_v(x1, y1 + CONN_R, elbow_y - CORNER_R, c),
        corner_dr(x1, elbow_y, CORNER_R, c),
        line_h(x1 + CORNER_R, elbow_y, cx - CORNER_R, c),
        corner_rd(cx, elbow_y, CORNER_R, c),
        line_v(cx, elbow_y + CORNER_R, y2 - ARROW_H, c),
        arrow_down(cx, y2, c),
    ]), selected)


def merge2_corner_to(layers: Layers, cx: int, y1: int, spread: int, 
                     tgt_x: int, tgt_y: int, color: str, left_sel: bool, right_sel: bool):
    """Merge two branches, then corner to different X."""
    # bar_y = y1 + 30
    # corner_y = tgt_y - 40
    total_space = tgt_y - y1
    bar_y = y1 + total_space // 4    # 25% of available space
    corner_y = tgt_y - total_space // 3  # 33% from target
    
    lc = color if left_sel else UNSELECTED
    rc = color if right_sel else UNSELECTED
    
    add_dot(layers, cx - spread, y1, lc)
    add_dot(layers, cx + spread, y1, rc)
    
    # Left
    layers.add_conn('\n'.join([
        line_v(cx - spread, y1 + CONN_R, bar_y - CORNER_R, lc),
        corner_dr(cx - spread, bar_y, CORNER_R, lc),
        line_h(cx - spread + CORNER_R, bar_y, cx - CORNER_R, lc),
        corner_rd(cx, bar_y, CORNER_R, lc),
    ]), left_sel)
    
    # Right
    layers.add_conn('\n'.join([
        line_v(cx + spread, y1 + CONN_R, bar_y - CORNER_R, rc),
        corner_dl(cx + spread, bar_y, CORNER_R, rc),
        line_h(cx + CORNER_R, bar_y, cx + spread - CORNER_R, rc),
        corner_ld(cx, bar_y, CORNER_R, rc),
    ]), right_sel)
    
    # Corner to target
    layers.add_conn('\n'.join([
        line_v(cx, bar_y + CORNER_R, corner_y - CORNER_R, color),
        corner_dl(cx, corner_y, CORNER_R, color),
        line_h(tgt_x + CORNER_R, corner_y, cx - CORNER_R, color),
        corner_ld(tgt_x, corner_y, CORNER_R, color),
        line_v(tgt_x, corner_y + CORNER_R, tgt_y - ARROW_H, color),
        arrow_down(tgt_x, tgt_y, color),
    ]), True)

def merge_n_from_positions(layers: Layers, cx: int, y1: int, y2: int,
                           color: str, positions: list, selected_idx: int):
    """
    Merge from N positions to center point with rounded corners.
    
    Args:
        layers: Layers object
        cx: Center x (target point)
        y1: Start y (bottom of source elements)
        y2: Target y (top of target element)
        color: Line color
        positions: List of x positions for sources
        selected_idx: Index of selected source (0-based)
    """
    bar_y = y1 + (y2 - y1) // 2
    
    for i, pos in enumerate(positions):
        sel = (i == selected_idx)
        c = color if sel else UNSELECTED
        
        add_dot(layers, pos, y1, c)
        
        if pos < cx:
            # Left branch - goes right then down
            layers.add_conn('\n'.join([
                line_v(pos, y1 + CONN_R, bar_y - CORNER_R, c),
                corner_dr(pos, bar_y, CORNER_R, c),
                line_h(pos + CORNER_R, bar_y, cx - CORNER_R, c),
                corner_rd(cx, bar_y, CORNER_R, c),
            ]), sel)
        elif pos > cx:
            # Right branch - goes left then down
            layers.add_conn('\n'.join([
                line_v(pos, y1 + CONN_R, bar_y - CORNER_R, c),
                corner_dl(pos, bar_y, CORNER_R, c),
                line_h(cx + CORNER_R, bar_y, pos - CORNER_R, c),
                corner_ld(cx, bar_y, CORNER_R, c),
            ]), sel)
        # else:
        #     # Center - straight down to bar
        #     layers.add_conn(line_v(pos, y1 + CONN_R, bar_y, c), sel)
        else:
            layers.add_conn('\n'.join([
                line_v(cx, y1 + CONN_R, y2 - ARROW_H, c),  # Goes all the way
                arrow_down(cx, y2, c),
            ]), sel)
    
    # Final arrow down from merge point
    layers.add_conn('\n'.join([
        line_v(cx, bar_y + CORNER_R, y2 - ARROW_H, color),
        arrow_down(cx, y2, color),
    ]), True)

