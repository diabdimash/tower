"""
SVG utilities.
"""

def get_svg_defs() -> str:
    """SVG defs (filters, gradients, etc.)."""
    return '''<defs>
<filter id="shadow">
    <feDropShadow dx="0" dy="2" stdDeviation="3" flood-opacity="0.1"/>
</filter>
<filter id="shadow-lg">
    <feDropShadow dx="0" dy="4" stdDeviation="6" flood-opacity="0.15"/>
</filter>
</defs>'''
