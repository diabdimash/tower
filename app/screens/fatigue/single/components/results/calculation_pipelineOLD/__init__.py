"""
Calculation Pipeline Flowchart Package.

Semantic zoom flowchart showing the complete fatigue crack growth calculation:
- INPUTS: Geometry, Material, Environment, Loading, Initial Crack
- MAIN LOOP: K calculation, FAD check, Paris law crack growth
- RESULTS: Remaining life, termination mode, final state

Usage:
    from calculation_pipeline import CalculationPipelineFlowchart
    
    # In your NiceGUI screen:
    flowchart = CalculationPipelineFlowchart(state)

Package Structure:
    flowchart.py    - Main orchestrator class
    styles.py       - CSS/JS for semantic zoom
    svg_utils.py    - SVG utility functions
    input_cards.py  - Input section cards
    main_loop.py    - Main calculation loop section  
    results.py      - Results section
"""

from .flowchart import CalculationPipelineFlowchart
from .styles import COLORS, BLUE, PURPLE, CYAN, AMBER, GREEN, RED, GRAY

__all__ = [
    'CalculationPipelineFlowchart',
    'COLORS',
    'BLUE', 'PURPLE', 'CYAN', 'AMBER', 'GREEN', 'RED', 'GRAY',
]