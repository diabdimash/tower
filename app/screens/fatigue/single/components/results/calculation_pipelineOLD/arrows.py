# """
# STANDARDIZED ARROW SYSTEM v2

# All arrows follow these CONSTANTS and RULES:
# - Imports from layout.py for consistency
# - Every arrow has GAP spacing before and after
# - All arrowheads are identical (ARROW_W x ARROW_H)
# """

# from .layout import ARROW_W, ARROW_H, GAP, CORNER_R, STROKE, MERGE_R


# # =======================================================================
# # PRIMITIVE DRAWING FUNCTIONS
# # =======================================================================

# def _line_v(x: int, y1: int, y2: int, color: str) -> str:
#     """Raw vertical line."""
#     if abs(y2 - y1) < 1:
#         return ''
#     return f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" stroke="{color}" stroke-width="{STROKE}"/>'


# def _line_h(x1: int, y: int, x2: int, color: str) -> str:
#     """Raw horizontal line."""
#     if abs(x2 - x1) < 1:
#         return ''
#     return f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{color}" stroke-width="{STROKE}"/>'


# def _head_down(x: int, y: int, color: str) -> str:
#     """Downward arrowhead with tip at (x, y)."""
#     top = y - ARROW_H
#     return f'<path d="M{x - ARROW_W},{top} L{x},{y} L{x + ARROW_W},{top} Z" fill="{color}"/>'


# def _head_up(x: int, y: int, color: str) -> str:
#     """Upward arrowhead with tip at (x, y)."""
#     bottom = y + ARROW_H
#     return f'<path d="M{x - ARROW_W},{bottom} L{x},{y} L{x + ARROW_W},{bottom} Z" fill="{color}"/>'


# def _head_right(x: int, y: int, color: str) -> str:
#     """Rightward arrowhead with tip at (x, y)."""
#     left = x - ARROW_H
#     return f'<path d="M{left},{y - ARROW_W} L{x},{y} L{left},{y + ARROW_W} Z" fill="{color}"/>'


# def _head_left(x: int, y: int, color: str) -> str:
#     """Leftward arrowhead with tip at (x, y)."""
#     right = x + ARROW_H
#     return f'<path d="M{right},{y - ARROW_W} L{x},{y} L{right},{y + ARROW_W} Z" fill="{color}"/>'


# def _dot(x: int, y: int, color: str) -> str:
#     """Small circle at merge point."""
#     return f'<circle cx="{x}" cy="{y}" r="{MERGE_R}" fill="{color}"/>'


# # =======================================================================
# # SIMPLE ARROWS
# # =======================================================================

# def arrow_down(x: int, y_from: int, y_to: int, color: str = "#94a3b8") -> str:
#     """
#     Vertical downward arrow with GAP spacing.
#     y_from: Bottom edge of source element
#     y_to: Top edge of target element
#     """
#     line_start = y_from + GAP
#     arrow_tip = y_to - GAP
#     line_end = arrow_tip - ARROW_H
    
#     if line_end <= line_start:
#         return _head_down(x, arrow_tip, color)
    
#     return f'{_line_v(x, line_start, line_end, color)}\n{_head_down(x, arrow_tip, color)}'


# def arrow_up(x: int, y_from: int, y_to: int, color: str = "#94a3b8") -> str:
#     """Vertical upward arrow with GAP spacing."""
#     line_start = y_from - GAP
#     arrow_tip = y_to + GAP
#     line_end = arrow_tip + ARROW_H
    
#     if line_end >= line_start:
#         return _head_up(x, arrow_tip, color)
    
#     return f'{_line_v(x, line_start, line_end, color)}\n{_head_up(x, arrow_tip, color)}'


# def arrow_right(x_from: int, y: int, x_to: int, color: str = "#94a3b8") -> str:
#     """Horizontal rightward arrow with GAP spacing."""
#     line_start = x_from + GAP
#     arrow_tip = x_to - GAP
#     line_end = arrow_tip - ARROW_H
    
#     if line_end <= line_start:
#         return _head_right(arrow_tip, y, color)
    
#     return f'{_line_h(line_start, y, line_end, color)}\n{_head_right(arrow_tip, y, color)}'


# def line_v(x: int, y1: int, y2: int, color: str = "#94a3b8") -> str:
#     """Vertical line (no gaps, no arrow) for internal connections."""
#     return _line_v(x, y1, y2, color)


# def line_h(x1: int, y: int, x2: int, color: str = "#94a3b8") -> str:
#     """Horizontal line (no gaps, no arrow) for internal connections."""
#     return _line_h(x1, y, x2, color)


# def merge_point(x: int, y: int, color: str = "#94a3b8") -> str:
#     """Small circle at merge point."""
#     return _dot(x, y, color)


# # =======================================================================
# # BRANCHING: SPLIT TO 2 OPTIONS
# # =======================================================================

# def split_2(cx: int, y_from: int, spread: int, y_to: int, color: str = "#94a3b8") -> str:
#     """
#     Split from center to 2 endpoints with arrows.
    
#            |
#        +---+---+
#        |       |
#        ▼       ▼
#     """
#     line_start = y_from + GAP
#     corner_y = line_start + CORNER_R
#     arrow_tip = y_to - GAP
#     line_end = arrow_tip - ARROW_H
    
#     left_x = cx - spread
#     right_x = cx + spread
    
#     return f'''
# {_line_v(cx, line_start, corner_y, color)}
# {_line_h(left_x, corner_y, right_x, color)}
# {_line_v(left_x, corner_y, line_end, color)}
# {_line_v(right_x, corner_y, line_end, color)}
# {_head_down(left_x, arrow_tip, color)}
# {_head_down(right_x, arrow_tip, color)}
# '''


# def merge_2(cx: int, y_from: int, spread: int, y_to: int, color: str = "#94a3b8") -> str:
#     """
#     Merge from 2 endpoints to center, then arrow down.
    
#        |       |
#        +---●---+
#            |
#            ▼
#     """
#     line_start = y_from + GAP
#     merge_y = line_start + CORNER_R
#     arrow_tip = y_to - GAP
#     line_end = arrow_tip - ARROW_H
    
#     left_x = cx - spread
#     right_x = cx + spread
    
#     return f'''
# {_line_v(left_x, line_start, merge_y, color)}
# {_line_v(right_x, line_start, merge_y, color)}
# {_line_h(left_x, merge_y, right_x, color)}
# {_dot(cx, merge_y, color)}
# {_line_v(cx, merge_y + MERGE_R, line_end, color)}
# {_head_down(cx, arrow_tip, color)}
# '''


# # =======================================================================
# # BRANCHING: SPLIT TO 3 OPTIONS
# # =======================================================================

# def split_3(cx: int, y_from: int, spread: int, y_to: int, color: str = "#94a3b8") -> str:
#     """
#     Split from center to 3 endpoints with arrows.
    
#            |
#        +---+---+
#        |   |   |
#        ▼   ▼   ▼
#     """
#     line_start = y_from + GAP
#     corner_y = line_start + CORNER_R
#     arrow_tip = y_to - GAP
#     line_end = arrow_tip - ARROW_H
    
#     left_x = cx - spread
#     right_x = cx + spread
    
#     return f'''
# {_line_v(cx, line_start, corner_y, color)}
# {_line_h(left_x, corner_y, right_x, color)}
# {_line_v(left_x, corner_y, line_end, color)}
# {_line_v(cx, corner_y, line_end, color)}
# {_line_v(right_x, corner_y, line_end, color)}
# {_head_down(left_x, arrow_tip, color)}
# {_head_down(cx, arrow_tip, color)}
# {_head_down(right_x, arrow_tip, color)}
# '''


# def merge_3(cx: int, y_from: int, spread: int, y_to: int, color: str = "#94a3b8") -> str:
#     """
#     Merge from 3 endpoints to center, then arrow down.
    
#        |   |   |
#        +---●---+
#            |
#            ▼
#     """
#     line_start = y_from + GAP
#     merge_y = line_start + CORNER_R
#     arrow_tip = y_to - GAP
#     line_end = arrow_tip - ARROW_H
    
#     left_x = cx - spread
#     right_x = cx + spread
    
#     return f'''
# {_line_v(left_x, line_start, merge_y, color)}
# {_line_v(cx, line_start, merge_y, color)}
# {_line_v(right_x, line_start, merge_y, color)}
# {_line_h(left_x, merge_y, right_x, color)}
# {_dot(cx, merge_y, color)}
# {_line_v(cx, merge_y + MERGE_R, line_end, color)}
# {_head_down(cx, arrow_tip, color)}
# '''


# # =======================================================================
# # MERGE WITHOUT ARROW (for chaining)
# # =======================================================================

# def merge_2_no_arrow(cx: int, y_from: int, spread: int, color: str = "#94a3b8") -> tuple:
#     """
#     Merge 2 lines to center point without continuing arrow.
#     Returns (svg, merge_y) so caller can continue from merge point.
#     """
#     line_start = y_from + GAP
#     merge_y = line_start + CORNER_R
    
#     left_x = cx - spread
#     right_x = cx + spread
    
#     svg = f'''
# {_line_v(left_x, line_start, merge_y, color)}
# {_line_v(right_x, line_start, merge_y, color)}
# {_line_h(left_x, merge_y, right_x, color)}
# {_dot(cx, merge_y, color)}
# '''
#     return svg, merge_y


# def merge_3_no_arrow(cx: int, y_from: int, spread: int, color: str = "#94a3b8") -> tuple:
#     """
#     Merge 3 lines to center point without continuing arrow.
#     Returns (svg, merge_y) so caller can continue from merge point.
#     """
#     line_start = y_from + GAP
#     merge_y = line_start + CORNER_R
    
#     left_x = cx - spread
#     right_x = cx + spread
    
#     svg = f'''
# {_line_v(left_x, line_start, merge_y, color)}
# {_line_v(cx, line_start, merge_y, color)}
# {_line_v(right_x, line_start, merge_y, color)}
# {_line_h(left_x, merge_y, right_x, color)}
# {_dot(cx, merge_y, color)}
# '''
#     return svg, merge_y


# # =======================================================================
# # BYPASS PATHS (for inactive branches that skip to merge point)
# # =======================================================================

# def bypass_to_point(x_from: int, y_from: int, x_to: int, y_to: int, color: str = "#94a3b8") -> str:
#     """
#     Path that goes down, then horizontal to target point (no arrow).
#     Used for inactive branches that merge later.
    
#         |
#         |
#         +-----  (ends at x_to, y_to)
#     """
#     start_y = y_from + GAP
#     corner_y = y_to - CORNER_R
    
#     return f'''
# {_line_v(x_from, start_y, corner_y, color)}
# {_line_h(x_from, corner_y, x_to, color)}
# {_line_v(x_to, corner_y, y_to, color)}
# '''










"""
STANDARDIZED ARROW SYSTEM v3

All arrows and connectors follow these RULES:
1. GAP is applied symmetrically - same space before and after every line
2. Arrowheads are always ARROW_W x ARROW_H
3. CORNER_R ensures arrowhead doesn't overlap with corners
4. No arrows TO first elements - use connect_down for simple lines
5. Arrows only when there's a logical "flow" direction

CONNECTION TYPES:
- connect_*: Simple lines (no arrow) - for connecting to first element
- arrow_*: Lines with arrowhead - for flow direction
- split_*: One source to multiple targets
- merge_*: Multiple sources to one target
"""

from .layout import ARROW_W, ARROW_H, GAP, CORNER_R, STROKE, MERGE_R
from typing import Tuple, List, Optional


# =======================================================================
# PRIMITIVE DRAWING FUNCTIONS (internal use)
# =======================================================================

def _line_v(x: int, y1: int, y2: int, color: str) -> str:
    """Raw vertical line. y1 < y2 expected."""
    if abs(y2 - y1) < 1:
        return ''
    return f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" stroke="{color}" stroke-width="{STROKE}"/>'


def _line_h(x1: int, y: int, x2: int, color: str) -> str:
    """Raw horizontal line. x1 < x2 expected."""
    if abs(x2 - x1) < 1:
        return ''
    # Ensure x1 < x2
    if x1 > x2:
        x1, x2 = x2, x1
    return f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{color}" stroke-width="{STROKE}"/>'


def _head_down(x: int, y: int, color: str) -> str:
    """Downward arrowhead with TIP at (x, y)."""
    top = y - ARROW_H
    return f'<path d="M{x - ARROW_W},{top} L{x},{y} L{x + ARROW_W},{top}" fill="{color}" stroke="{color}" stroke-width="1" stroke-linejoin="round"/>'


def _head_up(x: int, y: int, color: str) -> str:
    """Upward arrowhead with TIP at (x, y)."""
    bottom = y + ARROW_H
    return f'<path d="M{x - ARROW_W},{bottom} L{x},{y} L{x + ARROW_W},{bottom}" fill="{color}" stroke="{color}" stroke-width="1" stroke-linejoin="round"/>'


def _head_right(x: int, y: int, color: str) -> str:
    """Rightward arrowhead with TIP at (x, y)."""
    left = x - ARROW_H
    return f'<path d="M{left},{y - ARROW_W} L{x},{y} L{left},{y + ARROW_W}" fill="{color}" stroke="{color}" stroke-width="1" stroke-linejoin="round"/>'


def _head_left(x: int, y: int, color: str) -> str:
    """Leftward arrowhead with TIP at (x, y)."""
    right = x + ARROW_H
    return f'<path d="M{right},{y - ARROW_W} L{x},{y} L{right},{y + ARROW_W}" fill="{color}" stroke="{color}" stroke-width="1" stroke-linejoin="round"/>'


def _dot(x: int, y: int, color: str) -> str:
    """Small circle at junction/merge point."""
    return f'<circle cx="{x}" cy="{y}" r="{MERGE_R}" fill="{color}"/>'


# =======================================================================
# SIMPLE CONNECTIONS (no arrow - for first elements)
# Use these when connecting TO a decision point (no direction implied)
# =======================================================================

def connect_down(x: int, y_from: int, y_to: int, color: str = "#94a3b8") -> str:
    """
    Simple vertical line DOWN (no arrow).
    Use for connecting to first diamond where no "flow" is implied.
    
    Args:
        x: X position
        y_from: Bottom edge of source element
        y_to: Top edge of target element (e.g., diamond point)
    """
    # Apply GAP on both ends for visual consistency
    line_start = y_from + GAP
    line_end = y_to - GAP
    
    if line_end <= line_start:
        return ''  # Not enough space
    
    return _line_v(x, line_start, line_end, color)


def connect_up(x: int, y_from: int, y_to: int, color: str = "#94a3b8") -> str:
    """Simple vertical line UP (no arrow)."""
    line_start = y_from - GAP
    line_end = y_to + GAP
    
    if line_start <= line_end:
        return ''
    
    return _line_v(x, line_end, line_start, color)


def connect_right(x_from: int, y: int, x_to: int, color: str = "#94a3b8") -> str:
    """Simple horizontal line RIGHT (no arrow)."""
    line_start = x_from + GAP
    line_end = x_to - GAP
    
    if line_end <= line_start:
        return ''
    
    return _line_h(line_start, y, line_end, color)


def connect_left(x_from: int, y: int, x_to: int, color: str = "#94a3b8") -> str:
    """Simple horizontal line LEFT (no arrow)."""
    return connect_right(x_to, y, x_from, color)


# =======================================================================
# ARROWS (with arrowhead - for flow direction)
# =======================================================================

def arrow_down(x: int, y_from: int, y_to: int, color: str = "#94a3b8") -> str:
    """
    Vertical arrow pointing DOWN.
    
    Geometry:
        y_from (element bottom)
        + GAP
        | line
        + GAP
        ▼ arrowhead (ARROW_H tall)
        y_to (element top)
    
    Args:
        x: X position
        y_from: Bottom edge of source element
        y_to: Top edge of target element
    """
    line_start = y_from + GAP
    arrow_tip = y_to - GAP
    line_end = arrow_tip - ARROW_H  # Line ends where arrowhead starts
    
    if line_end <= line_start:
        # Not enough space for line, just draw arrowhead
        return _head_down(x, arrow_tip, color)
    
    return f'{_line_v(x, line_start, line_end, color)}\n{_head_down(x, arrow_tip, color)}'


def arrow_up(x: int, y_from: int, y_to: int, color: str = "#94a3b8") -> str:
    """Vertical arrow pointing UP."""
    line_start = y_from - GAP
    arrow_tip = y_to + GAP
    line_end = arrow_tip + ARROW_H
    
    if line_end >= line_start:
        return _head_up(x, arrow_tip, color)
    
    return f'{_line_v(x, line_end, line_start, color)}\n{_head_up(x, arrow_tip, color)}'


def arrow_right(x_from: int, y: int, x_to: int, color: str = "#94a3b8") -> str:
    """Horizontal arrow pointing RIGHT."""
    line_start = x_from + GAP
    arrow_tip = x_to - GAP
    line_end = arrow_tip - ARROW_H
    
    if line_end <= line_start:
        return _head_right(arrow_tip, y, color)
    
    return f'{_line_h(line_start, y, line_end, color)}\n{_head_right(arrow_tip, y, color)}'


def arrow_left(x_from: int, y: int, x_to: int, color: str = "#94a3b8") -> str:
    """Horizontal arrow pointing LEFT."""
    line_start = x_from - GAP
    arrow_tip = x_to + GAP
    line_end = arrow_tip + ARROW_H
    
    if line_end >= line_start:
        return _head_left(arrow_tip, y, color)
    
    return f'{_line_h(line_end, y, line_start, color)}\n{_head_left(arrow_tip, y, color)}'


# =======================================================================
# SPLIT: One source to multiple targets (with arrows)
# =======================================================================

def split_2(cx: int, y_from: int, spread: int, y_to: int, color: str = "#94a3b8") -> str:
    """
    Split from center to 2 endpoints with arrows.
    
           | (from y_from)
       +---+---+  (horizontal at corner_y)
       |       |
       ▼       ▼  (arrows to y_to)
       
    Args:
        cx: Center X
        y_from: Bottom of source element
        spread: Distance from center to each branch
        y_to: Top of target elements
    """
    line_start = y_from + GAP
    corner_y = line_start + CORNER_R
    arrow_tip = y_to - GAP
    line_end = arrow_tip - ARROW_H
    
    left_x = cx - spread
    right_x = cx + spread
    
    # Validate geometry
    if line_end <= corner_y:
        # Not enough vertical space - just draw arrows
        return f'{_head_down(left_x, arrow_tip, color)}\n{_head_down(right_x, arrow_tip, color)}'
    
    return f'''
{_line_v(cx, line_start, corner_y, color)}
{_line_h(left_x, corner_y, right_x, color)}
{_line_v(left_x, corner_y, line_end, color)}
{_line_v(right_x, corner_y, line_end, color)}
{_head_down(left_x, arrow_tip, color)}
{_head_down(right_x, arrow_tip, color)}
'''


def split_3(cx: int, y_from: int, spread: int, y_to: int, color: str = "#94a3b8") -> str:
    """
    Split from center to 3 endpoints with arrows.
    
           |
       +---+---+
       |   |   |
       ▼   ▼   ▼
    """
    line_start = y_from + GAP
    corner_y = line_start + CORNER_R
    arrow_tip = y_to - GAP
    line_end = arrow_tip - ARROW_H
    
    left_x = cx - spread
    right_x = cx + spread
    
    if line_end <= corner_y:
        return f'''
{_head_down(left_x, arrow_tip, color)}
{_head_down(cx, arrow_tip, color)}
{_head_down(right_x, arrow_tip, color)}
'''
    
    return f'''
{_line_v(cx, line_start, corner_y, color)}
{_line_h(left_x, corner_y, right_x, color)}
{_line_v(left_x, corner_y, line_end, color)}
{_line_v(cx, corner_y, line_end, color)}
{_line_v(right_x, corner_y, line_end, color)}
{_head_down(left_x, arrow_tip, color)}
{_head_down(cx, arrow_tip, color)}
{_head_down(right_x, arrow_tip, color)}
'''


def split_to_points(cx: int, y_from: int, targets: List[Tuple[int, int]], color: str = "#94a3b8") -> str:
    """
    Split from center to arbitrary target points.
    
    Args:
        cx: Center X of source
        y_from: Bottom of source element
        targets: List of (x, y) target positions
    """
    if not targets:
        return ''
    
    line_start = y_from + GAP
    corner_y = line_start + CORNER_R
    
    xs = [t[0] for t in targets]
    left_x = min(xs)
    right_x = max(xs)
    
    parts = [
        _line_v(cx, line_start, corner_y, color),
        _line_h(left_x, corner_y, right_x, color)
    ]
    
    for tx, ty in targets:
        arrow_tip = ty - GAP
        line_end = arrow_tip - ARROW_H
        
        if line_end > corner_y:
            parts.append(_line_v(tx, corner_y, line_end, color))
        parts.append(_head_down(tx, arrow_tip, color))
    
    return '\n'.join(parts)


# =======================================================================
# MERGE: Multiple sources to one target (with single arrow out)
# =======================================================================

def merge_2(cx: int, y_from: int, spread: int, y_to: int, color: str = "#94a3b8") -> str:
    """
    Merge from 2 endpoints to center, then arrow down.
    
       |       |
       +---●---+  (merge point with dot)
           |
           ▼
    """
    line_start = y_from + GAP
    merge_y = line_start + CORNER_R
    arrow_tip = y_to - GAP
    line_end = arrow_tip - ARROW_H
    
    left_x = cx - spread
    right_x = cx + spread
    
    return f'''
{_line_v(left_x, line_start, merge_y, color)}
{_line_v(right_x, line_start, merge_y, color)}
{_line_h(left_x, merge_y, right_x, color)}
{_dot(cx, merge_y, color)}
{_line_v(cx, merge_y + MERGE_R, line_end, color)}
{_head_down(cx, arrow_tip, color)}
'''


def merge_3(cx: int, y_from: int, spread: int, y_to: int, color: str = "#94a3b8") -> str:
    """
    Merge from 3 endpoints to center, then arrow down.
    
       |   |   |
       +---●---+
           |
           ▼
    """
    line_start = y_from + GAP
    merge_y = line_start + CORNER_R
    arrow_tip = y_to - GAP
    line_end = arrow_tip - ARROW_H
    
    left_x = cx - spread
    right_x = cx + spread
    
    return f'''
{_line_v(left_x, line_start, merge_y, color)}
{_line_v(cx, line_start, merge_y, color)}
{_line_v(right_x, line_start, merge_y, color)}
{_line_h(left_x, merge_y, right_x, color)}
{_dot(cx, merge_y, color)}
{_line_v(cx, merge_y + MERGE_R, line_end, color)}
{_head_down(cx, arrow_tip, color)}
'''


def merge_to_point(sources: List[Tuple[int, int]], target_x: int, target_y: int, color: str = "#94a3b8") -> str:
    """
    Merge from arbitrary source points to single target with arrow.
    
    Args:
        sources: List of (x, y_bottom) source positions
        target_x: X of target
        target_y: Top of target element
    """
    if not sources:
        return ''
    
    # Find merge Y - all sources drop down, then turn
    ys = [s[1] for s in sources]
    merge_y = max(ys) + GAP + CORNER_R
    
    xs = [s[0] for s in sources]
    left_x = min(xs + [target_x])
    right_x = max(xs + [target_x])
    
    arrow_tip = target_y - GAP
    line_end = arrow_tip - ARROW_H
    
    parts = []
    
    # Drop down from each source
    for sx, sy in sources:
        parts.append(_line_v(sx, sy + GAP, merge_y, color))
    
    # Horizontal merge line
    parts.append(_line_h(left_x, merge_y, right_x, color))
    
    # Merge dot
    parts.append(_dot(target_x, merge_y, color))
    
    # Down to target
    if line_end > merge_y + MERGE_R:
        parts.append(_line_v(target_x, merge_y + MERGE_R, line_end, color))
    parts.append(_head_down(target_x, arrow_tip, color))
    
    return '\n'.join(parts)


# =======================================================================
# MERGE WITHOUT ARROW (for chaining)
# =======================================================================

def merge_2_no_arrow(cx: int, y_from: int, spread: int, color: str = "#94a3b8") -> Tuple[str, int]:
    """
    Merge 2 lines to center point without continuing arrow.
    Returns (svg, merge_y) so caller can continue from merge point.
    """
    line_start = y_from + GAP
    merge_y = line_start + CORNER_R
    
    left_x = cx - spread
    right_x = cx + spread
    
    svg = f'''
{_line_v(left_x, line_start, merge_y, color)}
{_line_v(right_x, line_start, merge_y, color)}
{_line_h(left_x, merge_y, right_x, color)}
{_dot(cx, merge_y, color)}
'''
    return svg, merge_y


def merge_3_no_arrow(cx: int, y_from: int, spread: int, color: str = "#94a3b8") -> Tuple[str, int]:
    """Merge 3 lines to center point without continuing arrow."""
    line_start = y_from + GAP
    merge_y = line_start + CORNER_R
    
    left_x = cx - spread
    right_x = cx + spread
    
    svg = f'''
{_line_v(left_x, line_start, merge_y, color)}
{_line_v(cx, line_start, merge_y, color)}
{_line_v(right_x, line_start, merge_y, color)}
{_line_h(left_x, merge_y, right_x, color)}
{_dot(cx, merge_y, color)}
'''
    return svg, merge_y


# =======================================================================
# BYPASS PATHS (inactive branches that skip elements)
# =======================================================================

def bypass_down_right(x_from: int, y_from: int, x_to: int, y_to: int, color: str = "#94a3b8") -> str:
    """
    Path that goes down from source, then right to target (no arrow).
    
        | (from x_from, y_from)
        |
        +------> (to x_to, y_to)
    """
    start_y = y_from + GAP
    corner_y = y_to - CORNER_R
    
    if corner_y <= start_y:
        corner_y = start_y + CORNER_R
    
    return f'''
{_line_v(x_from, start_y, corner_y, color)}
{_line_h(x_from, corner_y, x_to, color)}
{_line_v(x_to, corner_y, y_to, color)}
'''


def bypass_down_left(x_from: int, y_from: int, x_to: int, y_to: int, color: str = "#94a3b8") -> str:
    """Path that goes down, then left to target."""
    return bypass_down_right(x_from, y_from, x_to, y_to, color)


# =======================================================================
# RAW LINE ACCESS (for special cases)
# =======================================================================

def line_v(x: int, y1: int, y2: int, color: str = "#94a3b8") -> str:
    """Raw vertical line (no gaps)."""
    return _line_v(x, min(y1, y2), max(y1, y2), color)


def line_h(x1: int, y: int, x2: int, color: str = "#94a3b8") -> str:
    """Raw horizontal line (no gaps)."""
    return _line_h(min(x1, x2), y, max(x1, x2), color)


def merge_point(x: int, y: int, color: str = "#94a3b8") -> str:
    """Merge point dot."""
    return _dot(x, y, color)