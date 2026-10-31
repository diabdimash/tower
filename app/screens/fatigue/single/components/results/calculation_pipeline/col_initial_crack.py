"""
Column 5: INITIAL CRACK
Starting flaw dimensions -> calculated ratios

INPUTS: a (depth), 2c (length), p (embedment - conditional)
CALCULATES: a/2c ratio, a/B ratio
OUTPUT: Crack geometry for K calculation

DEPENDENCIES:
- Uses B (wall thickness) from Column 4 (Geometry) for a/B calculation
- Uses crack_loc from Column 2 to determine if embedment (p) is shown
"""

from typing import Dict, Any, Tuple
from .layout import (
    INPUT_COL3_X, INPUT_COL_WIDTH_NEW, INPUT_CONTENT_Y,
    GAP, CORNER_R, CONN_R, ARROW_H, PAD, PAD_SM,
    HEADER_HEIGHT, Bounds,
)
from .flow import (
    Layers,
    line_v, arrow_down,
    PURPLE, GREEN, RED, AMBER, GRAY, CYAN,
)


# =======================================================================
# HELPERS
# =======================================================================

def add_dot(layers: Layers, x: int, y: int, color: str):
    layers.dots.append(f'<circle cx="{x}" cy="{y}" r="{CONN_R}" fill="{color}"/>')


def conn_arrow(layers: Layers, x: int, y1: int, y2: int, color: str):
    add_dot(layers, x, y1, color)
    layers.add_conn('\n'.join([
        line_v(x, y1 + CONN_R, y2 - ARROW_H, color),
        arrow_down(x, y2, color),
    ]), True)


def render_question_box(cx: int, y: int, w: int, h: int, color: str,
                        title: str, subtitle: str) -> Tuple[str, Bounds]:
    """Question/header box."""
    x = cx - w // 2
    b = Bounds(x, y, w, h)
    
    svg = f'''<g transform="translate({x},{y})">
<rect width="{w}" height="{h}" rx="10" fill="{color}08" stroke="{color}" stroke-width="1.5"/>
<text x="{w//2}" y="{h//2 - 4}" fill="{color}" font-size="11" text-anchor="middle" font-weight="600">{title}</text>
<text x="{w//2}" y="{h//2 + 12}" fill="#64748b" font-size="8" text-anchor="middle">{subtitle}</text>
</g>'''
    return svg, b


def render_crack_diagram_z0(cx: int, y: int, a: float, c2: float, p: float, is_embedded: bool, color: str) -> Tuple[str, Bounds]:
    """Compact crack cross-section diagram for z0."""
    w, h = 145, 75
    x = cx - w // 2
    b = Bounds(x, y, w, h)
    
    # Wall dimensions
    wall_w = 105
    wall_h = 45
    wall_x = (w - wall_w) // 2
    wall_y = 18
    wall_cx = w // 2
    
    # Scale: map real dimensions to pixels
    scale = wall_h / 20  # Assume ~20mm reference wall
    
    # Crack visual dimensions (capped to fit)
    crack_a_px = min(max(a * scale, 8), wall_h * 0.7)
    crack_c_px = min(max((c2 / 2) * scale, 12), wall_w * 0.35)
    
    if is_embedded:
        # Embedded: full ellipse inside wall
        p_px = max(p * scale, 5) if p > 0 else 8
        crack_cy = wall_y + p_px + crack_a_px / 2
        crack_top = crack_cy - crack_a_px / 2
        crack_bot = crack_cy + crack_a_px / 2
        crack_svg = f'<ellipse cx="{wall_cx}" cy="{crack_cy}" rx="{crack_c_px}" ry="{crack_a_px/2}" fill="{color}25" stroke="{color}" stroke-width="2"/>'
    else:
        # Surface: semi-ellipse at top (clipped)
        crack_cy = wall_y
        crack_top = wall_y
        crack_bot = wall_y + crack_a_px
        crack_svg = f'''<ellipse cx="{wall_cx}" cy="{crack_cy}" rx="{crack_c_px}" ry="{crack_a_px}" fill="{color}25" stroke="{color}" stroke-width="2"/>
<rect x="{wall_x - 1}" y="0" width="{wall_w + 2}" height="{wall_y}" fill="white"/>'''
    
    # p dimension (only for embedded with p > 0)
    p_dim_svg = ''
    if is_embedded and p > 0:
        p_x = wall_cx - crack_c_px - 10
        p_dim_svg = f'''
<line x1="{p_x}" y1="{wall_y}" x2="{p_x}" y2="{crack_top}" stroke="{CYAN}" stroke-width="1.5"/>
<circle cx="{p_x}" cy="{wall_y}" r="2" fill="{CYAN}"/>
<circle cx="{p_x}" cy="{crack_top}" r="2" fill="{CYAN}"/>
<text x="{p_x - 3}" y="{(wall_y + crack_top) / 2 + 2}" fill="{CYAN}" font-size="6" text-anchor="end" font-weight="600">p</text>
'''
    
    svg = f'''<g transform="translate({x},{y})">
<rect width="{w}" height="{h}" rx="6" fill="white" stroke="#e2e8f0" stroke-width="1"/>

<!-- Wall -->
<rect x="{wall_x}" y="{wall_y}" width="{wall_w}" height="{wall_h}" fill="{GRAY}12" stroke="{GRAY}" stroke-width="1"/>

<!-- Surface line -->
<line x1="{wall_x}" y1="{wall_y}" x2="{wall_x + wall_w}" y2="{wall_y}" stroke="{GRAY}" stroke-width="2"/>

<!-- Crack -->
{crack_svg}

<!-- 2c dimension -->
<line x1="{wall_cx - crack_c_px}" y1="{crack_top - 5}" x2="{wall_cx + crack_c_px}" y2="{crack_top - 5}" stroke="{AMBER}" stroke-width="1.5"/>
<circle cx="{wall_cx - crack_c_px}" cy="{crack_top - 5}" r="2" fill="{AMBER}"/>
<circle cx="{wall_cx + crack_c_px}" cy="{crack_top - 5}" r="2" fill="{AMBER}"/>
<text x="{wall_cx}" y="{crack_top - 9}" fill="{AMBER}" font-size="6" text-anchor="middle" font-weight="600">2c</text>

<!-- a dimension -->
<line x1="{wall_cx + crack_c_px + 8}" y1="{crack_top}" x2="{wall_cx + crack_c_px + 8}" y2="{crack_bot}" stroke="{GREEN}" stroke-width="1.5"/>
<circle cx="{wall_cx + crack_c_px + 8}" cy="{crack_top}" r="2" fill="{GREEN}"/>
<circle cx="{wall_cx + crack_c_px + 8}" cy="{crack_bot}" r="2" fill="{GREEN}"/>
<text x="{wall_cx + crack_c_px + 14}" y="{(crack_top + crack_bot) / 2 + 2}" fill="{GREEN}" font-size="6" font-weight="600">a</text>

{p_dim_svg}
</g>'''
    return svg, b


def render_crack_diagram_z1(cx: int, y: int, a: float, c2: float, p: float, is_embedded: bool, color: str) -> Tuple[str, Bounds]:
    """Expanded crack diagram with values shown."""
    w, h = 165, 95
    x = cx - w // 2
    b = Bounds(x, y, w, h)
    
    # Wall dimensions
    wall_w = 115
    wall_h = 50
    wall_x = (w - wall_w) // 2
    wall_y = 28
    wall_cx = w // 2
    
    # Scale
    scale = wall_h / 20
    
    # Crack visual dimensions
    crack_a_px = min(max(a * scale, 10), wall_h * 0.7)
    crack_c_px = min(max((c2 / 2) * scale, 15), wall_w * 0.35)
    
    if is_embedded:
        # Embedded: full ellipse
        p_px = max(p * scale, 6) if p > 0 else 10
        crack_cy = wall_y + p_px + crack_a_px / 2
        crack_top = crack_cy - crack_a_px / 2
        crack_bot = crack_cy + crack_a_px / 2
        crack_svg = f'<ellipse cx="{wall_cx}" cy="{crack_cy}" rx="{crack_c_px}" ry="{crack_a_px/2}" fill="{color}20" stroke="{color}" stroke-width="2"/>'
    else:
        # Surface: semi-ellipse
        crack_cy = wall_y
        crack_top = wall_y
        crack_bot = wall_y + crack_a_px
        crack_svg = f'''<ellipse cx="{wall_cx}" cy="{crack_cy}" rx="{crack_c_px}" ry="{crack_a_px}" fill="{color}20" stroke="{color}" stroke-width="2"/>
<rect x="{wall_x - 1}" y="12" width="{wall_w + 2}" height="{wall_y - 11}" fill="white"/>'''
    
    # p dimension (only for embedded with p > 0)
    p_dim_svg = ''
    if is_embedded and p > 0:
        p_x = wall_cx - crack_c_px - 12
        p_dim_svg = f'''
<line x1="{p_x}" y1="{wall_y}" x2="{p_x}" y2="{crack_top}" stroke="{CYAN}" stroke-width="1.5" stroke-dasharray="2,1"/>
<circle cx="{p_x}" cy="{wall_y}" r="2.5" fill="{CYAN}"/>
<circle cx="{p_x}" cy="{crack_top}" r="2.5" fill="{CYAN}"/>
<text x="{p_x - 4}" y="{(wall_y + crack_top) / 2 + 2}" fill="{CYAN}" font-size="7" text-anchor="end" font-weight="600">p={p:.2f}</text>
'''
    
    flaw_label = 'Embedded flaw' if is_embedded else 'Surface flaw'
    
    svg = f'''<g transform="translate({x},{y})">
<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="1.5"/>

<!-- Title -->
<text x="{w//2}" y="12" fill="{color}" font-size="7" text-anchor="middle" font-weight="600">Crack Cross-Section</text>

<!-- Wall -->
<rect x="{wall_x}" y="{wall_y}" width="{wall_w}" height="{wall_h}" fill="{GRAY}12" stroke="{GRAY}" stroke-width="1"/>

<!-- Surface line with label -->
<line x1="{wall_x}" y1="{wall_y}" x2="{wall_x + wall_w}" y2="{wall_y}" stroke="{GRAY}" stroke-width="2"/>
<text x="{wall_x + 3}" y="{wall_y -6}" fill="#94a3b8" font-size="5">Surface</text>

<!-- Crack -->
{crack_svg}

<!-- 2c dimension -->
<line x1="{wall_cx - crack_c_px}" y1="{crack_top - 6}" x2="{wall_cx + crack_c_px}" y2="{crack_top - 6}" stroke="{AMBER}" stroke-width="1.5" stroke-dasharray="2,1"/>
<circle cx="{wall_cx - crack_c_px}" cy="{crack_top - 6}" r="2.5" fill="{AMBER}"/>
<circle cx="{wall_cx + crack_c_px}" cy="{crack_top - 6}" r="2.5" fill="{AMBER}"/>
<text x="{wall_cx}" y="{crack_top - 10}" fill="{AMBER}" font-size="7" text-anchor="middle" font-weight="600">2c={c2:.2f}</text>

<!-- a dimension -->
<line x1="{wall_cx + crack_c_px + 10}" y1="{crack_top}" x2="{wall_cx + crack_c_px + 10}" y2="{crack_bot}" stroke="{GREEN}" stroke-width="1.5" stroke-dasharray="2,1"/>
<circle cx="{wall_cx + crack_c_px + 10}" cy="{crack_top}" r="2.5" fill="{GREEN}"/>
<circle cx="{wall_cx + crack_c_px + 10}" cy="{crack_bot}" r="2.5" fill="{GREEN}"/>
<text x="{wall_cx + crack_c_px + 16}" y="{(crack_top + crack_bot) / 2 + 2}" fill="{GREEN}" font-size="7" font-weight="600">a={a:.2f}</text>

{p_dim_svg}

<!-- Bottom label -->
<text x="{w//2}" y="{h - 5}" fill="#94a3b8" font-size="5" text-anchor="middle">{flaw_label}</text>
</g>'''
    return svg, b


def render_input_card(cx: int, y: int, w: int, h: int, color: str,
                      label: str, value: str, unit: str, desc: str = "") -> Tuple[str, Bounds]:
    """Input value card."""
    x = cx - w // 2
    b = Bounds(x, y, w, h)
    
    desc_svg = f'<text x="{w//2}" y="{h - 5}" fill="#94a3b8" font-size="5" text-anchor="middle">{desc}</text>' if desc else ''
    
    svg = f'''<g transform="translate({x},{y})">
<rect width="{w}" height="{h}" rx="6" fill="white" stroke="{color}" stroke-width="1.5"/>
<text x="{w//2}" y="14" fill="{color}" font-size="7" font-weight="600" text-anchor="middle">{label}</text>
<text x="{w//2}" y="{h//2 + 8}" fill="#334155" font-size="11" text-anchor="middle" font-weight="700">{value} <tspan fill="#94a3b8" font-size="8">{unit}</tspan></text>
{desc_svg}
</g>'''
    return svg, b


def render_ratio_box(cx: int, y: int, w: int, h: int, color: str,
                     ratios: list, b_value: float) -> Tuple[str, Bounds]:
    """Ratio results box with color-coded values."""
    x = cx - w // 2
    b = Bounds(x, y, w, h)
    hdr = 24
    
    items = ''
    item_h = (h - hdr - 18) // len(ratios)
    for i, (label, value, val_color, status) in enumerate(ratios):
        iy = hdr + 8 + i * item_h
        status_icon = "OK" if status == "ok" else "!" if status == "warn" else "X"
        items += f'''
<text x="10" y="{iy + item_h//2}" fill="#64748b" font-size="7">{label}</text>
<text x="{w - 28}" y="{iy + item_h//2}" fill="{val_color}" font-size="10" text-anchor="end" font-weight="700">{value}</text>
<text x="{w - 8}" y="{iy + item_h//2}" fill="{val_color}" font-size="9" text-anchor="end">{status_icon}</text>
'''
    
    svg = f'''<g transform="translate({x},{y})">
<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="1.5"/>
<rect width="{w}" height="{hdr}" rx="8" fill="{color}"/>
<rect y="{hdr-8}" width="{w}" height="8" fill="{color}"/>
<text x="{w//2}" y="{hdr//2 + 4}" fill="white" font-size="8" text-anchor="middle" font-weight="600">Geometry Ratios</text>
{items}
<text x="{w//2}" y="{h - 6}" fill="#94a3b8" font-size="5" text-anchor="middle" font-style="italic">B = {b_value:.2f} mm (from ④ Geometry)</text>
</g>'''
    return svg, b


# =======================================================================
# COLUMN RENDERERS
# =======================================================================

def initial_crack_col_z0(data: Dict) -> str:
    """Initial crack column - zoom level 0 (compact)."""
    layers = Layers()
    cx = INPUT_COL_WIDTH_NEW // 2
    
    a = data.get('a', 0.5)
    c2 = data.get('2c', 2.0)
    p = data.get('p', 0.0)
    wt = data.get('wt', 17.5)
    crack_loc = data.get('crack_loc', 'EXT')
    is_embedded = crack_loc in ('EMB', 'EPL')
    
    a_2c = a / c2 if c2 > 0 else 0
    a_B = a / wt if wt > 0 else 0
    
    header = f'''
<text x="{cx}" y="0" fill="{PURPLE}" font-size="11" font-weight="700" text-anchor="middle">⑤ INITIAL CRACK</text>
<text x="{cx}" y="18" fill="#94a3b8" font-size="8" text-anchor="middle">Starting flaw size</text>
'''
    
    y = 40
    
    # Question box
    svg, q = render_question_box(cx, y, 170, 50, PURPLE, "Initial crack size?", "Define flaw dimensions")
    layers.add_elem(svg)
    y = q.bottom + 35
    
    # Crack diagram
    svg, diag = render_crack_diagram_z0(cx, y, a, c2, p, is_embedded, PURPLE)
    layers.add_elem(svg)
    conn_arrow(layers, cx, q.bottom, diag.top, PURPLE)
    y = diag.bottom + 25
    
    # Input cards - 2 or 3 depending on embedded
    if is_embedded:
        card_w = 48
        spread = 52
        svg, a_b = render_input_card(cx - spread, y, card_w, 48, GREEN, "a", f"{a:.2f}", "mm")
        layers.add_elem(svg)
        svg, p_b = render_input_card(cx, y, card_w, 48, CYAN, "p", f"{p:.2f}", "mm")
        layers.add_elem(svg)
        svg, c2_b = render_input_card(cx + spread, y, card_w, 48, AMBER, "2c", f"{c2:.2f}", "mm")
        layers.add_elem(svg)
    else:
        card_w = 72
        spread = 44
        svg, a_b = render_input_card(cx - spread, y, card_w, 48, GREEN, "a", f"{a:.2f}", "mm")
        layers.add_elem(svg)
        svg, c2_b = render_input_card(cx + spread, y, card_w, 48, AMBER, "2c", f"{c2:.2f}", "mm")
        layers.add_elem(svg)
    
    conn_arrow(layers, cx, diag.bottom, y, PURPLE)
    y = a_b.bottom + 30
    
    # Ratio box with color coding
    a2c_status = "ok" if a_2c <= 0.5 else "warn" if a_2c <= 1.0 else "bad"
    a2c_color = GREEN if a_2c <= 0.5 else AMBER if a_2c <= 1.0 else RED
    
    aB_status = "ok" if a_B <= 0.5 else "warn" if a_B <= 0.8 else "bad"
    aB_color = GREEN if a_B <= 0.5 else AMBER if a_B <= 0.8 else RED
    
    svg, ratio = render_ratio_box(cx, y, 150, 80, PURPLE, [
        ("a/2c", f"{a_2c:.3f}", a2c_color, a2c_status),
        ("a/B", f"{a_B:.3f}", aB_color, aB_status),
    ], wt)
    layers.add_elem(svg)
    conn_arrow(layers, cx, a_b.bottom, ratio.top, PURPLE)
    
    end_y = ratio.bottom + 40
    add_dot(layers, cx, ratio.bottom, PURPLE)
    layers.add_conn('\n'.join([
        line_v(cx, ratio.bottom + CONN_R, end_y - ARROW_H, PURPLE),
        arrow_down(cx, end_y, PURPLE),
    ]), True)
    layers.add_label(f'<text x="{cx + 15}" y="{end_y + 5}" fill="{PURPLE}" font-size="9">-> K calc</text>')
    
    return header + layers.render()


def initial_crack_col_z1(data: Dict) -> str:
    """Initial crack column - zoom level 1 (expanded)."""
    layers = Layers()
    cx = INPUT_COL_WIDTH_NEW // 2
    
    a = data.get('a', 0.5)
    c2 = data.get('2c', 2.0)
    p = data.get('p', 0.0)
    wt = data.get('wt', 17.5)
    crack_loc = data.get('crack_loc', 'EXT')
    is_embedded = crack_loc in ('EMB', 'EPL')
    
    a_2c = a / c2 if c2 > 0 else 0
    a_B = a / wt if wt > 0 else 0
    
    header = f'''
<text x="{cx}" y="0" fill="{PURPLE}" font-size="11" font-weight="700" text-anchor="middle">⑤ INITIAL CRACK</text>
<text x="{cx}" y="18" fill="#94a3b8" font-size="8" text-anchor="middle">Starting flaw size</text>
'''
    
    y = 40
    
    # Question box
    svg, q = render_question_box(cx, y, 180, 55, PURPLE, "Initial crack size?", "Define flaw dimensions")
    layers.add_elem(svg)
    y = q.bottom + 40
    
    # Expanded crack diagram with values
    svg, diag = render_crack_diagram_z1(cx, y, a, c2, p, is_embedded, PURPLE)
    layers.add_elem(svg)
    conn_arrow(layers, cx, q.bottom, diag.top, PURPLE)
    y = diag.bottom + 30
    
    # Input cards with descriptions - 2 or 3 depending on embedded
    if is_embedded:
        card_w = 52
        card_h = 58
        spread = 56
        svg, a_b = render_input_card(cx - spread, y, card_w, card_h, GREEN, "a", f"{a:.2f}", "mm", "Crack depth")
        layers.add_elem(svg)
        svg, p_b = render_input_card(cx, y, card_w, card_h, CYAN, "p", f"{p:.2f}", "mm", "Embedment")
        layers.add_elem(svg)
        svg, c2_b = render_input_card(cx + spread, y, card_w, card_h, AMBER, "2c", f"{c2:.2f}", "mm", "Crack length")
        layers.add_elem(svg)
    else:
        card_w = 78
        card_h = 58
        spread = 48
        svg, a_b = render_input_card(cx - spread, y, card_w, card_h, GREEN, "a", f"{a:.2f}", "mm", "Crack depth")
        layers.add_elem(svg)
        svg, c2_b = render_input_card(cx + spread, y, card_w, card_h, AMBER, "2c", f"{c2:.2f}", "mm", "Crack length")
        layers.add_elem(svg)
    
    conn_arrow(layers, cx, diag.bottom, y, PURPLE)
    y = a_b.bottom + 35
    
    # Expanded ratio box with formulas
    calc_w = 175
    calc_h = 125
    x = cx - calc_w // 2
    hdr = 26
    
    a2c_color = GREEN if a_2c <= 0.5 else AMBER if a_2c <= 1.0 else RED
    aB_color = GREEN if a_B <= 0.5 else AMBER if a_B <= 0.8 else RED
    a2c_icon = "OK" if a_2c <= 1.0 else "X"
    aB_icon = "OK" if a_B <= 0.8 else "X"
    
    calc_svg = f'''<g transform="translate({x},{y})">
<rect width="{calc_w}" height="{calc_h}" rx="8" fill="white" stroke="{PURPLE}" stroke-width="1.5"/>
<rect width="{calc_w}" height="{hdr}" rx="8" fill="{PURPLE}"/>
<rect y="{hdr-8}" width="{calc_w}" height="8" fill="{PURPLE}"/>
<text x="{calc_w//2}" y="{hdr//2 + 4}" fill="white" font-size="8" text-anchor="middle" font-weight="600">Geometry Ratios</text>

<!-- a/2c -->
<text x="10" y="{hdr + 20}" fill="#334155" font-size="8" font-weight="600">a/2c = {a:.2f} ÷ {c2:.2f}</text>
<text x="{calc_w - 10}" y="{hdr + 20}" fill="{a2c_color}" font-size="10" text-anchor="end" font-weight="700">{a_2c:.3f} {a2c_icon}</text>
<text x="10" y="{hdr + 32}" fill="#94a3b8" font-size="6">Aspect ratio (≤0.5 ideal, ≤1.0 valid)</text>

<line x1="10" y1="{hdr + 42}" x2="{calc_w - 10}" y2="{hdr + 42}" stroke="#e2e8f0"/>

<!-- a/B -->
<text x="10" y="{hdr + 58}" fill="#334155" font-size="8" font-weight="600">a/B = {a:.2f} ÷ {wt:.2f}</text>
<text x="{calc_w - 10}" y="{hdr + 58}" fill="{aB_color}" font-size="10" text-anchor="end" font-weight="700">{a_B:.3f} {aB_icon}</text>
<text x="10" y="{hdr + 70}" fill="#94a3b8" font-size="6">Through-wall (≤0.5 ideal, ≤0.8 limit)</text>

<line x1="10" y1="{hdr + 80}" x2="{calc_w - 10}" y2="{hdr + 80}" stroke="#e2e8f0"/>

<!-- B reference with dependency indicator -->
<text x="{calc_w//2}" y="{hdr + 95}" fill="#94a3b8" font-size="6" text-anchor="middle" font-style="italic">B = {wt:.2f} mm (wall thickness from ④ Geometry)</text>
</g>'''
    layers.add_elem(calc_svg)
    calc_b = Bounds(x, y, calc_w, calc_h)
    conn_arrow(layers, cx, a_b.bottom, calc_b.top, PURPLE)
    
    end_y = calc_b.bottom + 45
    add_dot(layers, cx, calc_b.bottom, PURPLE)
    layers.add_conn('\n'.join([
        line_v(cx, calc_b.bottom + CONN_R, end_y - ARROW_H, PURPLE),
        arrow_down(cx, end_y, PURPLE),
    ]), True)
    layers.add_label(f'<text x="{cx + 15}" y="{end_y + 5}" fill="{PURPLE}" font-size="9">-> K calculation</text>')
    
    return header + layers.render()


# =======================================================================
# SECTION GENERATOR
# =======================================================================

def initial_crack_section(data: Dict[str, Any]) -> str:
    """Generate initial crack column with both zoom layers."""
    col_z0 = initial_crack_col_z0(data)
    col_z1 = initial_crack_col_z1(data)
    
    return f'''
<g class="initial-crack-column" transform="translate({INPUT_COL3_X}, {INPUT_CONTENT_Y})">
    <g class="zoom-1-only">{col_z0}</g>
    <g class="zoom-2">{col_z1}</g>
</g>
'''