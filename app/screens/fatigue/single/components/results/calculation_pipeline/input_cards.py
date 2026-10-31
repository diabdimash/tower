"""
Input Decision Cards - Main Section Generator

Combines 3 input decision columns into one section.
Each column is in its own file for independent development.

COLUMNS:
1. Weld Type (col_weld_type.py) - Material selection -> Lr_max
2. Crack Location (col_crack_location.py) - Position -> K formula & Mk
3. Environment (col_environment.py) - Conditions -> Paris law params

CROSS-COLUMN DEPENDENCIES: None - all 3 columns are independent.
They each produce outputs used by the main calculation loop.
"""

from typing import Dict, Any
from .layout import INPUT_COL1_X, INPUT_COL2_X, INPUT_COL5_X, INPUT_CONTENT_Y, INPUT_COL_WIDTH
from .col_weld_type import weld_col_z0, weld_col_z1
from .col_crack_location import location_col_z0, location_col_z1
from .col_environment import environment_col_z0, environment_col_z1


def inputs_section(data: Dict[str, Any]) -> str:
    """Generate INPUT DECISIONS section with both zoom layers.
    
    Extracts relevant data for each column and renders them side by side.
    Each column has z0 (compact) and z1 (expanded) versions for zoom levels.
    """
    # Extract data for columns
    weld_type = data.get('weld_type', 'B')
    crack_loc = data.get('crack_loc', 'EXT')
    env = data.get('env', 'MARINE')
    cp = data.get('cp', '-850')
    in_weld = data.get('in_weld', True)
    sigma_y = data.get('sigma_y', 555)
    sigma_u = data.get('sigma_u', 625)
    paris_data = data.get('paris', {})
    
    # Calculate Lr_max from material properties
    lr_max = (sigma_y + sigma_u) / (2 * sigma_y) if sigma_y > 0 else 1.0
    is_marine = env == 'MARINE'
    
    # Section header
    header = f'''
<text x="30" y="30" fill="#475569" font-size="13" font-weight="700" letter-spacing="0.05em">INPUT DECISIONS</text>
<text x="30" y="50" fill="#94a3b8" font-size="9">Your selections determine how the crack assessment is performed</text>
'''
    
    # Render each column at both zoom levels
    col1_z0 = weld_col_z0(weld_type, sigma_y, sigma_u, lr_max)
    col1_z1 = weld_col_z1(weld_type, sigma_y, sigma_u, lr_max)
    
    col2_z0 = location_col_z0(crack_loc)
    col2_z1 = location_col_z1(crack_loc)
    
    col3_z0 = environment_col_z0(env, cp, in_weld, is_marine, paris_data)
    col3_z1 = environment_col_z1(env, cp, in_weld, is_marine, paris_data)
    
    return f'''
<g class="inputs-section">
    {header}
    
    <g transform="translate({INPUT_COL1_X}, {INPUT_CONTENT_Y})">
        <g class="zoom-1-only">{col1_z0}</g>
        <g class="zoom-2">{col1_z1}</g>
    </g>
    
    <g transform="translate({INPUT_COL2_X}, {INPUT_CONTENT_Y})">
        <g class="zoom-1-only">{col2_z0}</g>
        <g class="zoom-2">{col2_z1}</g>
    </g>
    
    <g transform="translate({INPUT_COL5_X}, {INPUT_CONTENT_Y})">
        <g class="zoom-1-only">{col3_z0}</g>
        <g class="zoom-2">{col3_z1}</g>
    </g>
</g>
'''
