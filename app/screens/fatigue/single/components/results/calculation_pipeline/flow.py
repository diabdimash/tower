"""
FLOWCHART RENDERING ENGINE v5

Renders flowchart elements and connections.
Uses layout.py for all dimensions.
Supports dual zoom layers (CSS-based switching).

KEY RULES:
1. GAP before ALL element entries
2. MIN_LINE ensures visible arrows
3. Selected branches on top of unselected
4. Consistent diamond sizes within columns
"""

from dataclasses import dataclass, field
from typing import List, Tuple, Optional
from .layout import (
    ARROW_W, ARROW_H, GAP, STROKE, CONN_R, CORNER_R, MIN_LINE,
    PAD, PAD_SM, HEADER_HEIGHT,
    FLOW_BOX_W, FLOW_BOX_H, FLOW_DIAMOND_R, FLOW_DIAMOND_SM_R,
    FLOW_PILL_W, FLOW_PILL_H, FLOW_PILL_SM_W, FLOW_PILL_SM_H,
    FLOW_RESULT_H, FLOW_OUTPUT_H,
    Z1_BOX_W, Z1_BOX_H, Z1_DIAMOND_R, Z1_DIAMOND_SM_R,
    Z1_PILL_W, Z1_PILL_H, Z1_PILL_SM_W, Z1_PILL_SM_H,
    Z1_RESULT_H, Z1_OUTPUT_H,
    ELEM_GAP, SPLIT_GAP, MERGE_GAP,
    Bounds, DiamondBounds, get_zoom_dims,
)

# =======================================================================
# COLORS
# =======================================================================

BLUE = '#3b82f6'
PURPLE = '#8b5cf6'
CYAN = '#06b6d4'
AMBER = '#f59e0b'
ORANGE = '#f97316'
GREEN = '#22c55e'
RED = '#ef4444'
GRAY = '#94a3b8'
UNSELECTED = '#cbd5e1'
TEAL = '#14b8a6'

# =======================================================================
# SVG HELPERS
# =======================================================================

def svg_defs() -> str:
    """SVG definitions including filters and arrow markers."""
    return f'''<defs>
<filter id="shadow"><feDropShadow dx="0" dy="2" stdDeviation="3" flood-opacity="0.1"/></filter>

<!-- Arrow markers for each color -->
<marker id="arrow-purple" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
    <path d="M 0 0 L 10 5 L 0 10 z" fill="{PURPLE}"/>
</marker>
<marker id="arrow-blue" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
    <path d="M 0 0 L 10 5 L 0 10 z" fill="{BLUE}"/>
</marker>
<marker id="arrow-cyan" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
    <path d="M 0 0 L 10 5 L 0 10 z" fill="{CYAN}"/>
</marker>
<marker id="arrow-amber" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
    <path d="M 0 0 L 10 5 L 0 10 z" fill="{AMBER}"/>
</marker>
<marker id="arrow-green" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
    <path d="M 0 0 L 10 5 L 0 10 z" fill="{GREEN}"/>
</marker>
<marker id="arrow-red" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
    <path d="M 0 0 L 10 5 L 0 10 z" fill="{RED}"/>
</marker>
<marker id="arrow-gray" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
    <path d="M 0 0 L 10 5 L 0 10 z" fill="{GRAY}"/>
</marker>
</defs>'''

def svg_styles() -> str:
    return '''<style>
.flowchart { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; }
.zoom-1-only { opacity: 1; transition: opacity 0.3s ease; }
.zoom-2 { opacity: 0; transition: opacity 0.3s ease; pointer-events: none; }
.sz-svg.detail-1 .zoom-2 { opacity: 1; pointer-events: auto; }
.sz-svg.detail-1 .zoom-1-only { opacity: 0; pointer-events: none; }
</style>'''


# =======================================================================
# LAYERS - Z-ordering for connections
# =======================================================================

@dataclass
class Layers:
    """SVG layers for proper z-ordering."""
    back: List[str] = field(default_factory=list)      # Unselected connections
    front: List[str] = field(default_factory=list)     # Selected connections  
    elements: List[str] = field(default_factory=list)  # Boxes, diamonds, pills
    dots: List[str] = field(default_factory=list)      # Connection dots
    labels: List[str] = field(default_factory=list)    # Text labels
    
    def add_conn(self, svg: str, selected: bool = True):
        if selected:
            self.front.append(svg)
        else:
            self.back.append(svg)
    
    def add_elem(self, svg: str):
        self.elements.append(svg)
    
    def add_dot(self, x: int, y: int, color: str):
        self.dots.append(f'<circle cx="{x}" cy="{y}" r="{CONN_R}" fill="{color}"/>')
    
    def add_label(self, svg: str):
        self.labels.append(svg)
    
    def render(self) -> str:
        return '\n'.join([
            '<!-- Back (unselected) -->',
            '\n'.join(self.back),
            '<!-- Front (selected) -->',
            '\n'.join(self.front),
            '<!-- Elements -->',
            '\n'.join(self.elements),
            '<!-- Dots -->',
            '\n'.join(self.dots),
            '<!-- Labels -->',
            '\n'.join(self.labels),
        ])


# =======================================================================
# CONNECTION PRIMITIVES
# =======================================================================

def line_v(x: int, y1: int, y2: int, color: str) -> str:
    """Vertical line."""
    return f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" stroke="{color}" stroke-width="{STROKE}"/>'

def line_h(x1: int, y: int, x2: int, color: str) -> str:
    """Horizontal line."""
    return f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{color}" stroke-width="{STROKE}"/>'

def arrow_down(x: int, y: int, color: str) -> str:
    """Downward arrowhead at point."""
    return f'<path d="M{x-ARROW_W},{y-ARROW_H} L{x},{y} L{x+ARROW_W},{y-ARROW_H}" fill="{color}"/>'

def arrow_right(x: int, y: int, color: str) -> str:
    """Rightward arrowhead at point."""
    return f'<path d="M{x-ARROW_H},{y-ARROW_W} L{x},{y} L{x-ARROW_H},{y+ARROW_W}" fill="{color}"/>'

def arrow_left(x: int, y: int, color: str) -> str:
    """Leftward arrowhead at point."""
    return f'<path d="M{x+ARROW_H},{y-ARROW_W} L{x},{y} L{x+ARROW_H},{y+ARROW_W}" fill="{color}"/>'

def arrow_up(x: int, y: int, color: str) -> str:
    """Upward arrowhead at point."""
    return f'<path d="M{x-ARROW_W},{y+ARROW_H} L{x},{y} L{x+ARROW_W},{y+ARROW_H}" fill="{color}"/>'

def corner_dr(x: int, y: int, r: int, color: str) -> str:
    """Corner: down then right."""
    return f'<path d="M{x},{y-r} Q{x},{y} {x+r},{y}" stroke="{color}" stroke-width="{STROKE}" fill="none"/>'

def corner_dl(x: int, y: int, r: int, color: str) -> str:
    """Corner: down then left."""
    return f'<path d="M{x},{y-r} Q{x},{y} {x-r},{y}" stroke="{color}" stroke-width="{STROKE}" fill="none"/>'

def corner_rd(x: int, y: int, r: int, color: str) -> str:
    """Corner: right then down."""
    return f'<path d="M{x-r},{y} Q{x},{y} {x},{y+r}" stroke="{color}" stroke-width="{STROKE}" fill="none"/>'

def corner_ld(x: int, y: int, r: int, color: str) -> str:
    """Corner: left then down."""
    return f'<path d="M{x+r},{y} Q{x},{y} {x},{y+r}" stroke="{color}" stroke-width="{STROKE}" fill="none"/>'

def corner_ul(x: int, y: int, r: int, color: str) -> str:
    """Corner: up then left."""
    return f'<path d="M{x},{y+r} Q{x},{y} {x-r},{y}" stroke="{color}" stroke-width="{STROKE}" fill="none"/>'

# =======================================================================
# ELEMENT FACTORIES
# All elements return (svg_string, Bounds/DiamondBounds)
# =======================================================================

def box(x: int, y: int, w: int, h: int, color: str, 
        title: str, subtitle: str = "") -> Tuple[str, Bounds]:
    """Question/info box with optional subtitle."""
    b = Bounds(x, y, w, h)
    
    if subtitle:
        ty = h // 2 - 6
        sy = h // 2 + 12
        sub = f'<text x="{w//2}" y="{sy}" fill="#64748b" font-size="8" text-anchor="middle">{subtitle}</text>'
    else:
        ty = h // 2 + 4
        sub = ''
    
    svg = f'''<g transform="translate({x},{y})">
<rect width="{w}" height="{h}" rx="10" fill="{color}08" stroke="{color}" stroke-width="1.5"/>
<text x="{w//2}" y="{ty}" fill="{color}" font-size="10" text-anchor="middle" font-weight="600">{title}</text>
{sub}
</g>'''
    return svg, b


def diamond(cx: int, cy: int, r: int, color: str, text: str) -> Tuple[str, DiamondBounds]:
    """Decision diamond."""
    b = DiamondBounds(cx, cy, r)
    inner = int(r * 0.71)
    font = min(10, max(7, r // 4))
    
    svg = f'''<g transform="translate({cx},{cy})">
<g transform="rotate(45)">
<rect x="{-inner}" y="{-inner}" width="{inner*2}" height="{inner*2}" rx="4" fill="#fef3c7" stroke="{color}" stroke-width="1.5"/>
</g>
<text y="4" fill="#92400e" font-size="{font}" text-anchor="middle" font-weight="600">{text}</text>
</g>'''
    return svg, b


def pill(x: int, y: int, w: int, h: int, selected: bool, color: str,
         title: str, subtitle: str = "") -> Tuple[str, Bounds]:
    """Option pill."""
    b = Bounds(x, y, w, h)
    
    fill = f'{color}15' if selected else '#f8fafc'
    stroke = color if selected else '#e2e8f0'
    tc = color if selected else '#64748b'
    sw = '2' if selected else '1'
    fw = '600' if selected else '400'
    
    chk = ''
    if selected:
        chk = f'<circle cx="{w-10}" cy="10" r="5" fill="{color}"/><text x="{w-10}" y="13" fill="white" font-size="5" text-anchor="middle">OK</text>'
    
    if subtitle:
        ty = h // 2 - 4
        sy = h // 2 + 10
        sub = f'<text x="{w//2}" y="{sy}" fill="#94a3b8" font-size="7" text-anchor="middle">{subtitle}</text>'
    else:
        ty = h // 2 + 4
        sub = ''
    
    svg = f'''<g transform="translate({x},{y})">
<rect width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
<text x="{w//2}" y="{ty}" fill="{tc}" font-size="9" text-anchor="middle" font-weight="{fw}">{title}</text>
{sub}{chk}
</g>'''
    return svg, b


def pill_row(x: int, y: int, options: List[str], selected: str, color: str,
             pill_w: int = 42, pill_h: int = 30, gap: int = 4) -> Tuple[str, Bounds]:
    """Row of small option pills (like location selector)."""
    total_w = len(options) * (pill_w + gap) - gap
    b = Bounds(x, y, total_w, pill_h)
    
    pills = ''
    for i, opt in enumerate(options):
        sel = opt == selected
        f = f'{color}18' if sel else '#f8fafc'
        s = color if sel else '#e2e8f0'
        t = color if sel else '#94a3b8'
        sw = '2' if sel else '1'
        fw = '600' if sel else '400'
        px = i * (pill_w + gap)
        pills += f'''<g transform="translate({px},0)">
<rect width="{pill_w}" height="{pill_h}" rx="4" fill="{f}" stroke="{s}" stroke-width="{sw}"/>
<text x="{pill_w//2}" y="{pill_h//2+4}" fill="{t}" font-size="8" text-anchor="middle" font-weight="{fw}">{opt}</text>
</g>'''
    
    svg = f'<g transform="translate({x},{y})">{pills}</g>'
    return svg, b


def result_box(x: int, y: int, w: int, h: int, color: str,
               title: str, content: str) -> Tuple[str, Bounds]:
    """Result box with colored header."""
    b = Bounds(x, y, w, h)
    hdr = HEADER_HEIGHT
    
    svg = f'''<g transform="translate({x},{y})">
<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="2" filter="url(#shadow)"/>
<rect width="{w}" height="{hdr}" rx="8" fill="{color}"/>
<rect y="{hdr-8}" width="{w}" height="8" fill="{color}"/>
<text x="{w//2}" y="{hdr//2+5}" fill="white" font-size="9" text-anchor="middle" font-weight="600">{title}</text>
<text x="{w//2}" y="{hdr+(h-hdr)//2+4}" fill="#334155" font-size="8" text-anchor="middle">{content}</text>
</g>'''
    return svg, b


def output_box(x: int, y: int, w: int, h: int, color: str, value: str) -> Tuple[str, Bounds]:
    """Output value box."""
    b = Bounds(x, y, w, h)
    
    svg = f'''<g transform="translate({x},{y})">
<rect width="{w}" height="{h}" rx="8" fill="{color}12" stroke="{color}" stroke-width="1.5"/>
<text x="{w//2}" y="{h//2+5}" fill="{color}" font-size="12" text-anchor="middle" font-weight="700">{value}</text>
</g>'''
    return svg, b


def paris_box(x: int, y: int, w: int, h: int, color: str,
              severity: str, m1: float, m2: float, dk_th: float) -> Tuple[str, Bounds]:
    """Paris law parameters box."""
    b = Bounds(x, y, w, h)
    hdr = 24
    status = {'low': '🟢 SLOW', 'medium': '🟡 MODERATE', 'high': '🔴 FAST'}.get(severity, '🟡')
    
    svg = f'''<g transform="translate({x},{y})">
<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="2" filter="url(#shadow)"/>
<rect width="{w}" height="{hdr}" rx="8" fill="{color}"/>
<rect y="{hdr-8}" width="{w}" height="8" fill="{color}"/>
<text x="{w//2}" y="{hdr//2+4}" fill="white" font-size="8" text-anchor="middle" font-weight="600">PARIS LAW</text>
<text x="{PAD}" y="{hdr+20}" fill="#334155" font-size="9" font-weight="600">m₁={m1:.2f}</text>
<text x="{w//2}" y="{hdr+20}" fill="#334155" font-size="9" text-anchor="middle" font-weight="600">m₂={m2:.2f}</text>
<text x="{w-PAD}" y="{hdr+20}" fill="#334155" font-size="9" text-anchor="end" font-weight="600">ΔKth={dk_th:.0f}</text>
<text x="{w//2}" y="{hdr+42}" fill="{color}" font-size="10" text-anchor="middle" font-weight="600">{status}</text>
</g>'''
    return svg, b


# =======================================================================
# CONNECTION FUNCTIONS
# All connections:
# 1. Add dot at source
# 2. Stop GAP pixels before target
# 3. Ensure MIN_LINE length
# =======================================================================

def conn_down(src: Bounds, tgt: Bounds, color: str, layers: Layers, 
              selected: bool = True) -> None:
    """Vertical connection from source bottom to target top."""
    x = src.cx
    y1 = src.bottom
    y2 = tgt.top - GAP  # Stop GAP before target
    
    # Ensure minimum line length
    line_len = y2 - ARROW_H - y1 - CONN_R
    if line_len < MIN_LINE:
        y2 = y1 + CONN_R + MIN_LINE + ARROW_H
    
    layers.add_dot(x, y1, color)
    layers.add_conn('\n'.join([
        line_v(x, y1 + CONN_R, y2 - ARROW_H, color),
        arrow_down(x, y2, color),
    ]), selected)


def conn_down_diamond(src: Bounds, tgt: DiamondBounds, color: str, 
                      layers: Layers, selected: bool = True) -> None:
    """Vertical connection to diamond top point."""
    x = src.cx
    y1 = src.bottom
    y2 = tgt.top - GAP
    
    line_len = y2 - ARROW_H - y1 - CONN_R
    if line_len < MIN_LINE:
        y2 = y1 + CONN_R + MIN_LINE + ARROW_H
    
    layers.add_dot(x, y1, color)
    layers.add_conn('\n'.join([
        line_v(x, y1 + CONN_R, y2 - ARROW_H, color),
        arrow_down(x, y2, color),
    ]), selected)


def conn_from_diamond(src: DiamondBounds, tgt: Bounds, color: str,
                      layers: Layers, selected: bool = True) -> None:
    """Vertical connection from diamond bottom to target."""
    x = src.cx
    y1 = src.bottom
    y2 = tgt.top - GAP
    
    line_len = y2 - ARROW_H - y1 - CONN_R
    if line_len < MIN_LINE:
        y2 = y1 + CONN_R + MIN_LINE + ARROW_H
    
    layers.add_dot(x, y1, color)
    layers.add_conn('\n'.join([
        line_v(x, y1 + CONN_R, y2 - ARROW_H, color),
        arrow_down(x, y2, color),
    ]), selected)


def split2(src: DiamondBounds, left: Bounds, right: Bounds, color: str,
           layers: Layers, left_sel: bool = True, right_sel: bool = True) -> None:
    """Split from diamond to two targets."""
    cx = src.cx
    y1 = src.bottom
    
    lx = left.cx
    rx = right.cx
    y2 = left.top - GAP  # Targets should be at same Y
    
    # Calculate bar position
    space = y2 - y1
    bar_y = y1 + max(CONN_R + MIN_LINE + CORNER_R, space // 3)
    
    # Ensure room after bar
    if y2 - ARROW_H - bar_y - CORNER_R < MIN_LINE:
        bar_y = y2 - ARROW_H - MIN_LINE - CORNER_R
    
    layers.add_dot(cx, y1, color)
    
    # Stem
    layers.add_conn(line_v(cx, y1 + CONN_R, bar_y - CORNER_R, color), True)
    
    # Left branch
    lc = color if left_sel else UNSELECTED
    layers.add_conn('\n'.join([
        corner_dl(cx, bar_y, CORNER_R, lc),
        line_h(lx + CORNER_R, bar_y, cx - CORNER_R, lc),
        corner_ld(lx, bar_y, CORNER_R, lc),
        line_v(lx, bar_y + CORNER_R, y2 - ARROW_H, lc),
        arrow_down(lx, y2, lc),
    ]), left_sel)
    
    # Right branch
    rc = color if right_sel else UNSELECTED
    layers.add_conn('\n'.join([
        corner_dr(cx, bar_y, CORNER_R, rc),
        line_h(cx + CORNER_R, bar_y, rx - CORNER_R, rc),
        corner_rd(rx, bar_y, CORNER_R, rc),
        line_v(rx, bar_y + CORNER_R, y2 - ARROW_H, rc),
        arrow_down(rx, y2, rc),
    ]), right_sel)


def split3(src: DiamondBounds, left: Bounds, center: Bounds, right: Bounds,
           color: str, layers: Layers, 
           left_sel: bool = False, center_sel: bool = True, right_sel: bool = False) -> None:
    """Split from diamond to three targets."""
    cx = src.cx
    y1 = src.bottom
    
    lx = left.cx
    mx = center.cx
    rx = right.cx
    y2 = left.top - GAP
    
    space = y2 - y1
    bar_y = y1 + max(CONN_R + MIN_LINE + CORNER_R, space // 3)
    
    if y2 - ARROW_H - bar_y - CORNER_R < MIN_LINE:
        bar_y = y2 - ARROW_H - MIN_LINE - CORNER_R
    
    layers.add_dot(cx, y1, color)
    
    # Center goes straight
    cc = color if center_sel else UNSELECTED
    layers.add_conn('\n'.join([
        line_v(mx, y1 + CONN_R, y2 - ARROW_H, cc),
        arrow_down(mx, y2, cc),
    ]), center_sel)
    
    # Left branch
    lc = color if left_sel else UNSELECTED
    layers.add_conn('\n'.join([
        corner_dl(cx, bar_y, CORNER_R, lc),
        line_h(lx + CORNER_R, bar_y, cx - CORNER_R, lc),
        corner_ld(lx, bar_y, CORNER_R, lc),
        line_v(lx, bar_y + CORNER_R, y2 - ARROW_H, lc),
        arrow_down(lx, y2, lc),
    ]), left_sel)
    
    # Right branch
    rc = color if right_sel else UNSELECTED
    layers.add_conn('\n'.join([
        corner_dr(cx, bar_y, CORNER_R, rc),
        line_h(cx + CORNER_R, bar_y, rx - CORNER_R, rc),
        corner_rd(rx, bar_y, CORNER_R, rc),
        line_v(rx, bar_y + CORNER_R, y2 - ARROW_H, rc),
        arrow_down(rx, y2, rc),
    ]), right_sel)


def merge2(left: Bounds, right: Bounds, tgt: Bounds, color: str,
           layers: Layers, left_sel: bool = True, right_sel: bool = False) -> None:
    """Merge two sources to one target."""
    lx = left.cx
    rx = right.cx
    y1 = left.bottom  # Assume same Y
    
    cx = tgt.cx
    y2 = tgt.top - GAP
    
    space = y2 - y1
    bar_y = y1 + space // 2
    
    if bar_y - CORNER_R - y1 - CONN_R < MIN_LINE:
        bar_y = y1 + CONN_R + MIN_LINE + CORNER_R
    if y2 - ARROW_H - bar_y - CORNER_R < MIN_LINE:
        bar_y = y2 - ARROW_H - MIN_LINE - CORNER_R
    
    lc = color if left_sel else UNSELECTED
    rc = color if right_sel else UNSELECTED
    
    layers.add_dot(lx, y1, lc)
    layers.add_dot(rx, y1, rc)
    
    # Left branch
    layers.add_conn('\n'.join([
        line_v(lx, y1 + CONN_R, bar_y - CORNER_R, lc),
        corner_dr(lx, bar_y, CORNER_R, lc),
        line_h(lx + CORNER_R, bar_y, cx - CORNER_R, lc),
        corner_rd(cx, bar_y, CORNER_R, lc),
    ]), left_sel)
    
    # Right branch  
    layers.add_conn('\n'.join([
        line_v(rx, y1 + CONN_R, bar_y - CORNER_R, rc),
        corner_dl(rx, bar_y, CORNER_R, rc),
        line_h(cx + CORNER_R, bar_y, rx - CORNER_R, rc),
        corner_ld(cx, bar_y, CORNER_R, rc),
    ]), right_sel)
    
    # Output stem
    layers.add_conn('\n'.join([
        line_v(cx, bar_y + CORNER_R, y2 - ARROW_H, color),
        arrow_down(cx, y2, color),
    ]), True)


def merge3(left: Bounds, center: Bounds, right: Bounds, tgt_y: int, tgt_cx: int,
           color: str, layers: Layers,
           left_sel: bool = False, center_sel: bool = True, right_sel: bool = False) -> None:
    """Merge three sources to target Y position."""
    lx = left.cx
    mx = center.cx
    rx = right.cx
    y1 = left.bottom
    y2 = tgt_y - GAP
    
    space = y2 - y1
    bar_y = y1 + space // 2
    
    if bar_y - CORNER_R - y1 - CONN_R < MIN_LINE:
        bar_y = y1 + CONN_R + MIN_LINE + CORNER_R
    
    lc = color if left_sel else UNSELECTED
    cc = color if center_sel else UNSELECTED
    rc = color if right_sel else UNSELECTED
    
    layers.add_dot(lx, y1, lc)
    layers.add_dot(mx, y1, cc)
    layers.add_dot(rx, y1, rc)
    
    # Left branch
    layers.add_conn('\n'.join([
        line_v(lx, y1 + CONN_R, bar_y - CORNER_R, lc),
        corner_dr(lx, bar_y, CORNER_R, lc),
        line_h(lx + CORNER_R, bar_y, mx - CORNER_R, lc),
        corner_rd(mx, bar_y, CORNER_R, lc),
    ]), left_sel)
    
    # Center
    layers.add_conn(line_v(mx, y1 + CONN_R, bar_y + CORNER_R, cc), center_sel)
    
    # Right branch
    layers.add_conn('\n'.join([
        line_v(rx, y1 + CONN_R, bar_y - CORNER_R, rc),
        corner_dl(rx, bar_y, CORNER_R, rc),
        line_h(mx + CORNER_R, bar_y, rx - CORNER_R, rc),
        corner_ld(mx, bar_y, CORNER_R, rc),
    ]), right_sel)
    
    # Output
    layers.add_conn('\n'.join([
        line_v(mx, bar_y + CORNER_R, y2 - ARROW_H, color),
        arrow_down(mx, y2, color),
    ]), True)


def elbow_right_down(src: Bounds, tgt_x: int, tgt_y: int, color: str,
                     layers: Layers, selected: bool = True) -> None:
    """Elbow: down from source, right, then down to target."""
    x1 = src.cx
    y1 = src.bottom
    y2 = tgt_y - GAP
    
    bar_y = y1 + (y2 - y1) // 3
    
    if bar_y - CORNER_R - y1 - CONN_R < MIN_LINE:
        bar_y = y1 + CONN_R + MIN_LINE + CORNER_R
    
    c = color if selected else UNSELECTED
    layers.add_dot(x1, y1, c)
    
    layers.add_conn('\n'.join([
        line_v(x1, y1 + CONN_R, bar_y - CORNER_R, c),
        corner_dr(x1, bar_y, CORNER_R, c),
        line_h(x1 + CORNER_R, bar_y, tgt_x - CORNER_R, c),
        corner_rd(tgt_x, bar_y, CORNER_R, c),
        line_v(tgt_x, bar_y + CORNER_R, y2 - ARROW_H, c),
        arrow_down(tgt_x, y2, c),
    ]), selected)
