

"""
Column 4: GEOMETRY
Pipe dimensional inputs -> calculated values -> B (wall thickness)

INPUTS: OD, WT (user inputs)
CALCULATES: ID, Ri, Ro
OUTPUT: B (wall thickness) -> used by Column 5 (Initial Crack) for a/B ratio

NO DEPENDENCIES on other columns.
"""

from typing import Dict, Any, Tuple
from .layout import (
    INPUT_COL4_X, INPUT_COL_WIDTH_NEW, INPUT_CONTENT_Y,
    GAP, CORNER_R, CONN_R, ARROW_H, PAD, PAD_SM,
    HEADER_HEIGHT, Bounds,
)
from .flow import (
    Layers,
    line_v, arrow_down,
    BLUE, GREEN, GRAY, AMBER, PURPLE,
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
    """Question/header box matching columns 1-3 style."""
    x = cx - w // 2
    b = Bounds(x, y, w, h)
    
    svg = f'''<g transform="translate({x},{y})">
<rect width="{w}" height="{h}" rx="10" fill="{color}08" stroke="{color}" stroke-width="1.5"/>
<text x="{w//2}" y="{h//2 - 4}" fill="{color}" font-size="11" text-anchor="middle" font-weight="600">{title}</text>
<text x="{w//2}" y="{h//2 + 12}" fill="#64748b" font-size="8" text-anchor="middle">{subtitle}</text>
</g>'''
    return svg, b


def render_pipe_diagram_z0(cx: int, y: int, od: float, wt: float, color: str) -> Tuple[str, Bounds]:
    """Compact pipe cross-section diagram for z0."""
    w, h = 140, 95
    x = cx - w // 2
    b = Bounds(x, y, w, h)
    
    # Scale for display
    ro_px = 35
    ri_px = int(ro_px * (od - 2*wt) / od)
    pipe_cx = w // 2
    pipe_cy = h // 2 + 5
    
    svg = f'''<g transform="translate({x},{y})">
<rect width="{w}" height="{h}" rx="8" fill="white" stroke="#e2e8f0" stroke-width="1"/>

<!-- Pipe cross-section -->
<circle cx="{pipe_cx}" cy="{pipe_cy}" r="{ro_px}" fill="{color}12" stroke="{color}" stroke-width="2"/>
<circle cx="{pipe_cx}" cy="{pipe_cy}" r="{ri_px}" fill="white" stroke="{color}" stroke-width="1" stroke-dasharray="3,2"/>

<!-- OD dimension line -->
<line x1="{pipe_cx - ro_px}" y1="{pipe_cy}" x2="{pipe_cx + ro_px}" y2="{pipe_cy}" stroke="{AMBER}" stroke-width="1.5"/>
<circle cx="{pipe_cx - ro_px}" cy="{pipe_cy}" r="2.5" fill="{AMBER}"/>
<circle cx="{pipe_cx + ro_px}" cy="{pipe_cy}" r="2.5" fill="{AMBER}"/>

<!-- WT dimension - radial line from inner to outer circle at ~30° -->
<line x1="{pipe_cx + int(ri_px * 0.866)}" y1="{pipe_cy + int(ri_px * 0.5)}" x2="{pipe_cx + int(ro_px * 0.866)}" y2="{pipe_cy + int(ro_px * 0.5)}" stroke="{GREEN}" stroke-width="2"/>
<circle cx="{pipe_cx + int(ri_px * 0.866)}" cy="{pipe_cy + int(ri_px * 0.5)}" r="2.5" fill="{GREEN}"/>
<circle cx="{pipe_cx + int(ro_px * 0.866)}" cy="{pipe_cy + int(ro_px * 0.5)}" r="2.5" fill="{GREEN}"/>


<!-- Labels -->
<text x="{pipe_cx}" y="{pipe_cy - ro_px - 5}" fill="{AMBER}" font-size="8" text-anchor="middle" font-weight="600">OD</text>
<text x="{pipe_cx + ro_px + 10}" y="{pipe_cy + 22}" fill="{GREEN}" font-size="7" font-weight="600">WT</text>
</g>'''
    return svg, b


def render_pipe_diagram_z1(cx: int, y: int, od: float, wt: float, id_val: float, color: str) -> Tuple[str, Bounds]:
    """Expanded pipe cross-section diagram with more detail for z1."""
    w, h = 160, 140
    x = cx - w // 2
    b = Bounds(x, y, w, h)
    
    # Scale for display
    ro_px = 45
    ri_px = int(ro_px * (od - 2*wt) / od)
    pipe_cx = w // 2
    pipe_cy = 75
    
    svg = f'''<g transform="translate({x},{y})">
<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="1.5"/>

<!-- Title -->
<text x="{w//2}" y="14" fill="{color}" font-size="8" text-anchor="middle" font-weight="600">Pipe Cross-Section</text>

<!-- Pipe cross-section with gradient effect -->
<circle cx="{pipe_cx}" cy="{pipe_cy}" r="{ro_px}" fill="{color}15" stroke="{color}" stroke-width="2"/>
<circle cx="{pipe_cx}" cy="{pipe_cy}" r="{ri_px}" fill="white" stroke="{color}" stroke-width="1.5" stroke-dasharray="4,2"/>

<!-- Center mark -->
<circle cx="{pipe_cx}" cy="{pipe_cy}" r="2" fill="{color}"/>

<!-- OD dimension line (horizontal) -->
<line x1="{pipe_cx - ro_px}" y1="{pipe_cy}" x2="{pipe_cx + ro_px}" y2="{pipe_cy}" stroke="{AMBER}" stroke-width="1.5"/>
<circle cx="{pipe_cx - ro_px}" cy="{pipe_cy}" r="3" fill="{AMBER}"/>
<circle cx="{pipe_cx + ro_px}" cy="{pipe_cy}" r="3" fill="{AMBER}"/>
<text x="{pipe_cx}" y="{pipe_cy - 8}" fill="{AMBER}" font-size="9" text-anchor="middle" font-weight="700">OD = {od:.1f}</text>

<!-- ID dimension line (vertical, dashed) -->
<line x1="{pipe_cx}" y1="{pipe_cy - ri_px}" x2="{pipe_cx}" y2="{pipe_cy + ri_px}" stroke="{PURPLE}" stroke-width="1" stroke-dasharray="3,2"/>
<text x="{pipe_cx + 4}" y="{pipe_cy - ri_px - 14}" fill="{PURPLE}" font-size="7" font-weight="600">ID = {id_val:.1f}</text>

<!-- WT dimension - radial line from inner to outer circle at ~30° -->
<line x1="{pipe_cx + int(ri_px * 0.866)}" y1="{pipe_cy + int(ri_px * 0.5)}" x2="{pipe_cx + int(ro_px * 0.866)}" y2="{pipe_cy + int(ro_px * 0.5)}" stroke="{GREEN}" stroke-width="2"/>
<circle cx="{pipe_cx + int(ri_px * 0.866)}" cy="{pipe_cy + int(ri_px * 0.5)}" r="3" fill="{GREEN}"/>
<circle cx="{pipe_cx + int(ro_px * 0.866)}" cy="{pipe_cy + int(ro_px * 0.5)}" r="3" fill="{GREEN}"/>
<text x="{pipe_cx + ro_px + 10}" y="{pipe_cy + int(ro_px * 0.5) + 4}" fill="{GREEN}" font-size="8" font-weight="700">WT</text>
```
<!-- Bottom label -->
<text x="{w//2}" y="{h - 8}" fill="#94a3b8" font-size="6" text-anchor="middle">All dimensions in mm</text>
</g>'''
    return svg, b


def render_input_card(cx: int, y: int, w: int, h: int, color: str,
                      label: str, value: str, unit: str, desc: str = "") -> Tuple[str, Bounds]:
    """Input value card."""
    x = cx - w // 2
    b = Bounds(x, y, w, h)
    
    desc_svg = f'<text x="{w//2}" y="{h - 8}" fill="#94a3b8" font-size="6" text-anchor="middle">{desc}</text>' if desc else ''
    
    svg = f'''<g transform="translate({x},{y})">
<rect width="{w}" height="{h}" rx="6" fill="white" stroke="{color}" stroke-width="1.5"/>
<text x="{w//2}" y="14" fill="{color}" font-size="7" font-weight="600" text-anchor="middle">{label}</text>
<text x="{w//2}" y="{h//2 + 8}" fill="#334155" font-size="11" text-anchor="middle" font-weight="700">{value} <tspan fill="#94a3b8" font-size="8">{unit}</tspan></text>
{desc_svg}
</g>'''
    return svg, b


def render_calc_result(cx: int, y: int, w: int, h: int, color: str,
                       results: list) -> Tuple[str, Bounds]:
    """Calculation results box with multiple values."""
    x = cx - w // 2
    b = Bounds(x, y, w, h)
    hdr = 26
    
    items = ''
    item_h = (h - hdr - 8) // len(results)
    for i, (label, value) in enumerate(results):
        iy = hdr + 8 + i * item_h
        items += f'''
<text x="{PAD}" y="{iy + item_h//2}" fill="#64748b" font-size="7">{label}</text>
<text x="{w - PAD}" y="{iy + item_h//2}" fill="{color}" font-size="9" text-anchor="end" font-weight="600">{value}</text>
'''
    
    svg = f'''<g transform="translate({x},{y})">
<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="1.5" filter="url(#shadow)"/>
<rect width="{w}" height="{hdr}" rx="8" fill="{color}"/>
<rect y="{hdr-8}" width="{w}" height="8" fill="{color}"/>
<text x="{w//2}" y="{hdr//2 + 4}" fill="white" font-size="8" text-anchor="middle" font-weight="600">Calculated Values</text>
{items}
</g>'''
    return svg, b


def render_output_box(cx: int, y: int, w: int, h: int, color: str,
                      label: str, value: str, desc: str) -> Tuple[str, Bounds]:
    """Output box matching columns 1-3 style."""
    x = cx - w // 2
    b = Bounds(x, y, w, h)
    
    svg = f'''<g transform="translate({x},{y})">
<rect width="{w}" height="{h}" rx="8" fill="{color}10" stroke="{color}" stroke-width="2"/>
<text x="{w//2}" y="20" fill="{color}" font-size="13" text-anchor="middle" font-weight="700">{value}</text>
<text x="{w//2}" y="36" fill="#64748b" font-size="8" text-anchor="middle">{label}</text>
<text x="{w//2}" y="{h - 10}" fill="#94a3b8" font-size="6" text-anchor="middle">{desc}</text>
</g>'''
    return svg, b


# =======================================================================
# COLUMN RENDERERS
# =======================================================================

def geometry_col_z0(data: Dict) -> str:
    """Geometry column - zoom level 0 (compact)."""
    layers = Layers()
    cx = INPUT_COL_WIDTH_NEW // 2
    
    od = data.get('od', 323.9)
    wt = data.get('wt', 17.5)
    id_val = od - 2 * wt
    ri = id_val / 2
    ro = od / 2
    
    header = f'''
<text x="{cx}" y="0" fill="{BLUE}" font-size="11" font-weight="700" text-anchor="middle">④ GEOMETRY</text>
<text x="{cx}" y="18" fill="#94a3b8" font-size="8" text-anchor="middle">Pipe dimensions</text>
'''
    
    y = 40
    
    # Question box
    svg, q = render_question_box(cx, y, 170, 50, BLUE, "Pipe dimensions?", "Define pipe geometry")
    layers.add_elem(svg)
    y = q.bottom + 35
    
    # Pipe diagram (compact)
    svg, diag = render_pipe_diagram_z0(cx, y, od, wt, BLUE)
    layers.add_elem(svg)
    conn_arrow(layers, cx, q.bottom, diag.top, BLUE)
    y = diag.bottom + 30
    
    # Input cards side by side
    card_w = 72
    spread = 42
    svg, od_b = render_input_card(cx - spread, y, card_w, 48, AMBER, "OD", f"{od:.1f}", "mm")
    layers.add_elem(svg)
    svg, wt_b = render_input_card(cx + spread, y, card_w, 48, GREEN, "WT", f"{wt:.2f}", "mm")
    layers.add_elem(svg)
    conn_arrow(layers, cx, diag.bottom, y, BLUE)
    y = od_b.bottom + 30
    
    # Calculated values
    svg, calc = render_calc_result(cx, y, 150, 80, BLUE, [
        ("ID (inner dia)", f"{id_val:.1f} mm"),
        ("Ri (inner radius)", f"{ri:.1f} mm"),
        ("Ro (outer radius)", f"{ro:.1f} mm"),
    ])
    layers.add_elem(svg)
    conn_arrow(layers, cx, od_b.bottom, calc.top, BLUE)
    y = calc.bottom + 30
    
    # Output
    # svg, out = render_output_box(cx, y, 140, 55, GREEN, "B = Wall Thickness", f"{wt:.2f} mm", "-> Used in crack sizing")
    # layers.add_elem(svg)
    # conn_arrow(layers, cx, calc.bottom, out.top, GREEN)
    
    # end_y = out.bottom + 40
    # add_dot(layers, cx, out.bottom, GREEN)

    end_y = calc.bottom + 40
    add_dot(layers, cx, calc.bottom, BLUE)
    layers.add_conn('\n'.join([
        line_v(cx, calc.bottom + CONN_R, end_y - ARROW_H, BLUE),
        arrow_down(cx, end_y, BLUE),
    ]), True)
    layers.add_label(f'<text x="{cx + 15}" y="{end_y + 5}" fill="{BLUE}" font-size="9">-> a/B ratio</text>')
    
    return header + layers.render()


def geometry_col_z1(data: Dict) -> str:
    """Geometry column - zoom level 1 (expanded with visual diagram)."""
    layers = Layers()
    cx = INPUT_COL_WIDTH_NEW // 2
    
    od = data.get('od', 323.9)
    wt = data.get('wt', 17.5)
    id_val = od - 2 * wt
    ri = id_val / 2
    ro = od / 2
    
    header = f'''
<text x="{cx}" y="0" fill="{BLUE}" font-size="11" font-weight="700" text-anchor="middle">④ GEOMETRY</text>
<text x="{cx}" y="18" fill="#94a3b8" font-size="8" text-anchor="middle">Pipe dimensions</text>
'''
    
    y = 40
    
    # Question box
    svg, q = render_question_box(cx, y, 180, 55, BLUE, "Pipe dimensions?", "Define pipe cross-section")
    layers.add_elem(svg)
    y = q.bottom + 40
    
    # Expanded pipe diagram with ID shown
    svg, diag = render_pipe_diagram_z1(cx, y, od, wt, id_val, BLUE)
    layers.add_elem(svg)
    conn_arrow(layers, cx, q.bottom, diag.top, BLUE)
    y = diag.bottom + 35
    
    # Input cards with descriptions
    card_w = 82
    card_h = 58
    spread = 48
    
    svg, od_b = render_input_card(cx - spread, y, card_w, card_h, AMBER, "OD", f"{od:.1f}", "mm", "Outer diameter")
    layers.add_elem(svg)
    svg, wt_b = render_input_card(cx + spread, y, card_w, card_h, GREEN, "WT", f"{wt:.2f}", "mm", "Wall thickness")
    layers.add_elem(svg)
    conn_arrow(layers, cx, diag.bottom, y, BLUE)
    y = od_b.bottom + 40
    
    # Calculation box with formulas
    calc_w = 175
    calc_h = 130
    x = cx - calc_w // 2
    hdr = 26
    
    calc_svg = f'''<g transform="translate({x},{y})">
<rect width="{calc_w}" height="{calc_h}" rx="8" fill="white" stroke="{BLUE}" stroke-width="1.5"/>
<rect width="{calc_w}" height="{hdr}" rx="8" fill="{BLUE}"/>
<rect y="{hdr-8}" width="{calc_w}" height="8" fill="{BLUE}"/>
<text x="{calc_w//2}" y="{hdr//2 + 4}" fill="white" font-size="8" text-anchor="middle" font-weight="600">Derived Dimensions</text>

<!-- ID formula -->
<text x="10" y="{hdr + 20}" fill="#334155" font-size="8" font-weight="600">ID = OD - 2×WT</text>
<text x="{calc_w - 10}" y="{hdr + 20}" fill="{PURPLE}" font-size="9" text-anchor="end" font-weight="700">{id_val:.1f} mm</text>

<line x1="10" y1="{hdr + 30}" x2="{calc_w - 10}" y2="{hdr + 30}" stroke="#e2e8f0"/>

<!-- Ri -->
<text x="10" y="{hdr + 48}" fill="#64748b" font-size="7">Ri = ID / 2</text>
<text x="{calc_w - 10}" y="{hdr + 48}" fill="{BLUE}" font-size="8" text-anchor="end" font-weight="600">{ri:.2f} mm</text>
<text x="10" y="{hdr + 60}" fill="#94a3b8" font-size="6">Inner radius for stress calc</text>

<!-- Ro -->
<text x="10" y="{hdr + 78}" fill="#64748b" font-size="7">Ro = OD / 2</text>
<text x="{calc_w - 10}" y="{hdr + 78}" fill="{BLUE}" font-size="8" text-anchor="end" font-weight="600">{ro:.2f} mm</text>
<text x="10" y="{hdr + 90}" fill="#94a3b8" font-size="6">Outer radius for stress calc</text>
</g>'''
    layers.add_elem(calc_svg)
    calc_b = Bounds(x, y, calc_w, calc_h)
    conn_arrow(layers, cx, od_b.bottom, calc_b.top, BLUE)
    y = calc_b.bottom + 40
    
#     # Output with explanation
#     out_w = 165
#     out_h = 80
#     ox = cx - out_w // 2
    
#     out_svg = f'''<g transform="translate({ox},{y})">
# <rect width="{out_w}" height="{out_h}" rx="8" fill="{GREEN}15" stroke="{GREEN}" stroke-width="2"/>
# <text x="{out_w//2}" y="22" fill="{GREEN}" font-size="15" text-anchor="middle" font-weight="700">B = {wt:.2f} mm</text>
# <text x="{out_w//2}" y="40" fill="#64748b" font-size="8" text-anchor="middle">Wall Thickness</text>
# <line x1="10" y1="50" x2="{out_w - 10}" y2="50" stroke="#e2e8f0"/>
# <text x="{out_w//2}" y="64" fill="#94a3b8" font-size="6" text-anchor="middle">B defines through-wall extent</text>
# <text x="{out_w//2}" y="74" fill="#94a3b8" font-size="6" text-anchor="middle">a/B = crack depth ratio (0->1)</text>
# </g>'''
#     layers.add_elem(out_svg)
#     out_b = Bounds(ox, y, out_w, out_h)
    # conn_arrow(layers, cx, calc_b.bottom, out_b.top, GREEN)
    
    end_y = calc_b.bottom + 45
    add_dot(layers, cx, calc_b.bottom, BLUE)
    layers.add_conn('\n'.join([
        line_v(cx, calc_b.bottom + CONN_R, end_y - ARROW_H, BLUE),
        arrow_down(cx, end_y, BLUE),
    ]), True)
    layers.add_label(f'<text x="{cx + 15}" y="{end_y + 5}" fill="{BLUE}" font-size="9">-> Initial crack</text>')
    
    return header + layers.render()


# =======================================================================
# SECTION GENERATOR
# =======================================================================

def geometry_section(data: Dict[str, Any]) -> str:
    """Generate geometry column with both zoom layers."""
    col_z0 = geometry_col_z0(data)
    col_z1 = geometry_col_z1(data)
    
    return f'''
<g class="geometry-column" transform="translate({INPUT_COL4_X}, {INPUT_CONTENT_Y})">
    <g class="zoom-1-only">{col_z0}</g>
    <g class="zoom-2">{col_z1}</g>
</g>
'''