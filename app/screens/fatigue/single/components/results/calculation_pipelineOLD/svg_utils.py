"""
SVG Utility Functions.

Provides:
- SVG definitions (markers, gradients, filters)
- Helper functions for common SVG elements
- Color utilities
"""

from .styles import BLUE, PURPLE, CYAN, AMBER, GREEN, RED, GRAY


def get_svg_defs() -> str:
    """Generate SVG <defs> with markers, gradients, and filters."""
    return f'''
    <defs>
        <!-- Arrow markers (fixed 6x4 pixels) -->
        <marker id="arr" markerWidth="6" markerHeight="4" refX="6" refY="2" orient="auto" markerUnits="userSpaceOnUse">
            <path d="M0,0 L6,2 L0,4 Z" fill="#94a3b8"/>
        </marker>
        <marker id="arrG" markerWidth="6" markerHeight="4" refX="6" refY="2" orient="auto" markerUnits="userSpaceOnUse">
            <path d="M0,0 L6,2 L0,4 Z" fill="{GREEN}"/>
        </marker>
        <marker id="arrR" markerWidth="6" markerHeight="4" refX="6" refY="2" orient="auto" markerUnits="userSpaceOnUse">
            <path d="M0,0 L6,2 L0,4 Z" fill="{RED}"/>
        </marker>
        <marker id="arrA" markerWidth="6" markerHeight="4" refX="6" refY="2" orient="auto" markerUnits="userSpaceOnUse">
            <path d="M0,0 L6,2 L0,4 Z" fill="{AMBER}"/>
        </marker>
        <marker id="arrP" markerWidth="6" markerHeight="4" refX="6" refY="2" orient="auto" markerUnits="userSpaceOnUse">
            <path d="M0,0 L6,2 L0,4 Z" fill="{PURPLE}"/>
        </marker>
        
        <!-- Filters -->
        <filter id="sh"><feDropShadow dx="0" dy="2" stdDeviation="3" flood-opacity="0.08"/></filter>
        <filter id="sh-lg"><feDropShadow dx="0" dy="4" stdDeviation="6" flood-opacity="0.12"/></filter>
        
        <!-- Gradients -->
        <linearGradient id="pipeGrad" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stop-color="#94a3b8"/>
            <stop offset="50%" stop-color="#cbd5e1"/>
            <stop offset="100%" stop-color="#94a3b8"/>
        </linearGradient>
        <linearGradient id="headerGrad" x1="0%" y1="0%" x2="0%" y2="100%">
            <stop offset="0%" stop-color="#f8fafc"/>
            <stop offset="100%" stop-color="#f1f5f9"/>
        </linearGradient>
    </defs>
    '''


def option_row(x: int, y: int, w: int, label: str, sub: str, is_active: bool, color: str) -> str:
    """
    Generate an option row SVG element.
    
    Args:
        x, y: Position
        w: Width
        label: Main label text
        sub: Subtitle text
        is_active: Whether this option is currently selected
        color: Theme color for active state
    """
    fill = f'{color}15' if is_active else '#f8fafc'
    stroke = color if is_active else '#e2e8f0'
    txt = color if is_active else '#64748b'
    sw = '2' if is_active else '1'
    check = f'<text x="{w-14}" y="18" fill="{color}" font-size="12" font-weight="600">OK</text>' if is_active else ''
    
    return f'''
    <g transform="translate({x},{y})">
        <rect width="{w}" height="38" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
        <text x="10" y="16" fill="{txt}" font-size="11" font-weight="{'600' if is_active else '400'}">{label}</text>
        <text x="10" y="30" fill="#94a3b8" font-size="9">{sub}</text>
        {check}
    </g>'''


def pill(x: int, y: int, w: int, label: str, is_active: bool, color: str) -> str:
    """
    Generate a small pill/badge SVG element.
    
    Args:
        x, y: Position
        w: Width
        label: Text label
        is_active: Whether pill is active
        color: Theme color
    """
    fill = color if is_active else '#f1f5f9'
    txt = 'white' if is_active else '#94a3b8'
    
    return f'''
    <g transform="translate({x},{y})">
        <rect width="{w}" height="24" rx="4" fill="{fill}"/>
        <text x="{w/2}" y="16" fill="{txt}" font-size="9" text-anchor="middle" font-weight="{'600' if is_active else '400'}">{label}</text>
    </g>'''


def toggle_pair(x: int, y: int, label1: str, label2: str, active_idx: int, color: str) -> str:
    """
    Generate a toggle button pair.
    
    Args:
        x, y: Position
        label1, label2: Labels for the two options
        active_idx: Which is active (0 or 1)
        color: Theme color
    """
    w = 75
    gap = 5
    
    is_first = active_idx == 0
    fill1 = f'{color}20' if is_first else '#f8fafc'
    stroke1 = color if is_first else '#e2e8f0'
    txt1 = color if is_first else '#94a3b8'
    
    fill2 = f'{color}20' if not is_first else '#f8fafc'
    stroke2 = color if not is_first else '#e2e8f0'
    txt2 = color if not is_first else '#94a3b8'
    
    return f'''
    <g transform="translate({x},{y})">
        <rect width="{w}" height="30" rx="6" fill="{fill1}" stroke="{stroke1}"/>
        <text x="{w//2}" y="20" fill="{txt1}" font-size="10" text-anchor="middle" font-weight="{'600' if is_first else '400'}">{label1}</text>
        
        <rect x="{w + gap}" width="{w}" height="30" rx="6" fill="{fill2}" stroke="{stroke2}"/>
        <text x="{w + gap + w//2}" y="20" fill="{txt2}" font-size="10" text-anchor="middle" font-weight="{'600' if not is_first else '400'}">{label2}</text>
    </g>'''


def factor_box(x: int, y: int, name: str, sub: str, color: str, value: str = None) -> str:
    """
    Generate a small factor box (for K calculation factors).
    
    Args:
        x, y: Position
        name: Factor name (e.g., "Mm")
        sub: Subtitle (e.g., "geometry")
        color: Theme color
        value: Optional value to display
    """
    w, h = 45, 35
    val_text = f'<text x="{w//2}" y="28" fill="#334155" font-size="7" text-anchor="middle">{value}</text>' if value else f'<text x="{w//2}" y="28" fill="#64748b" font-size="7" text-anchor="middle">{sub}</text>'
    
    return f'''
    <g transform="translate({x},{y})">
        <rect width="{w}" height="{h}" rx="4" fill="{color}15" stroke="{color}"/>
        <text x="{w//2}" y="15" fill="{color}" font-size="10" text-anchor="middle" font-weight="600">{name}</text>
        {val_text}
    </g>'''


def step_header(number: int, title: str, color: str, width: int = 180) -> str:
    """
    Generate a step header with number badge.
    
    Args:
        number: Step number
        title: Step title
        color: Theme color
        width: Header width
    """
    return f'''
    <rect width="{width}" height="35" rx="10" fill="{color}"/>
    <circle cx="22" cy="17" r="12" fill="white"/>
    <text x="22" y="22" fill="{color}" font-size="12" text-anchor="middle" font-weight="700">{number}</text>
    <text x="45" y="23" fill="white" font-size="12" font-weight="600">{title}</text>
    '''


def card_header(title: str, icon: str, color: str, width: int = 280) -> str:
    """
    Generate a card header with icon.
    
    Args:
        title: Card title
        icon: Emoji icon
        color: Theme color
        width: Header width
    """
    return f'''
    <rect width="{width}" height="40" rx="12" fill="{color}08"/>
    <text x="16" y="27" fill="{color}" font-size="13" font-weight="600">{icon} {title}</text>
    '''


def severity_badge(severity: str, description: str, width: int = 272) -> str:
    """
    Generate a severity indicator badge.
    
    Args:
        severity: 'low', 'medium', or 'high'
        description: Description text
        width: Badge width
    """
    colors = {'low': GREEN, 'medium': AMBER, 'high': RED}
    icons = {'low': '🟢', 'medium': '🟡', 'high': '🔴'}
    
    color = colors.get(severity, AMBER)
    icon = icons.get(severity, '🟡')
    
    return f'''
    <rect width="{width}" height="32" rx="6" fill="{color}15" stroke="{color}"/>
    <text x="10" y="21" fill="{color}" font-size="11" font-weight="600">{icon} {severity.capitalize()} crack growth rate</text>
    <text x="{width - 10}" y="21" fill="{color}" font-size="9" text-anchor="end">{description}</text>
    '''


def value_row(label: str, value: str, unit: str = '', color: str = '#334155', 
              label_color: str = '#64748b', y_offset: int = 0) -> str:
    """
    Generate a label-value row.
    
    Args:
        label: Label text
        value: Value text
        unit: Optional unit
        color: Value text color
        label_color: Label text color
        y_offset: Vertical offset
    """
    return f'''
    <text y="{y_offset}" fill="{label_color}" font-size="10">{label}</text>
    <text x="90" y="{y_offset}" fill="{color}" font-size="12" font-weight="600">{value}{f" {unit}" if unit else ""}</text>
    '''


def mini_histogram(x: int, y: int, width: int = 160) -> str:
    """Generate a mini histogram visualization."""
    # Normalized bar heights (representing typical rainflow distribution)
    bars = [22, 30, 38, 32, 24, 16, 10, 5]
    bar_w = 15
    gap = 3
    max_h = 40
    
    bar_svg = ''
    for i, h in enumerate(bars):
        opacity = 0.15 + (0.5 * (max_h - h) / max_h)
        bar_svg += f'<rect x="{i * (bar_w + gap)}" y="{max_h - h}" width="{bar_w}" height="{h}" fill="{AMBER}" fill-opacity="{opacity:.2f}" rx="2"/>'
    
    return f'''
    <g transform="translate({x},{y})">
        {bar_svg}
        <line x1="0" y1="{max_h + 2}" x2="{width}" y2="{max_h + 2}" stroke="#e2e8f0"/>
        <text x="{width//2}" y="{max_h + 14}" fill="#94a3b8" font-size="8" text-anchor="middle">Δσ -></text>
    </g>'''


def crack_ellipse(x: int, y: int, a: float, c: float, color: str = RED) -> str:
    """
    Generate a crack ellipse visualization.
    
    Args:
        x, y: Center position
        a: Crack depth (vertical semi-axis)
        c: Crack half-length (horizontal semi-axis)
        color: Crack color
    """
    # Scale for visualization
    scale = 3.5
    rx = c * scale
    ry = a * scale
    
    return f'''
    <g transform="translate({x},{y})">
        <ellipse rx="{rx}" ry="{ry}" fill="{color}30" stroke="{color}" stroke-width="2"/>
        <!-- Dimension lines -->
        <line x1="0" y1="0" x2="0" y2="{ry}" stroke="{color}" stroke-width="1.5" stroke-dasharray="3"/>
        <text x="8" y="{ry//2 + 5}" fill="{color}" font-size="9">a</text>
        <line x1="0" y1="0" x2="{rx}" y2="0" stroke="{color}" stroke-width="1.5" stroke-dasharray="3"/>
        <text x="{rx//2}" y="-5" fill="{color}" font-size="9">c</text>
    </g>'''