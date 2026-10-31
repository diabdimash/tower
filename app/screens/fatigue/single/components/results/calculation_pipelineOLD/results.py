# """
# Results Section for Calculation Pipeline Flowchart.

# Displays calculation outcomes:
# - Remaining Life (years)
# - Termination Mode (failure type)
# - Final Crack State (dimensions and assessment point)
# """

# from typing import Optional
# from .styles import BLUE, PURPLE, CYAN, AMBER, GREEN, RED, GRAY


# def life_result_card(life: Optional[float], x: int = 50, y: int = 1170) -> str:
#     """
#     Generate the Remaining Life result card.
    
#     Args:
#         life: Remaining life in years (None if not calculated)
#         x, y: Position
#     """
#     if life is None:
#         life_color = GRAY
#         life_str = '--'
#     elif life > 20:
#         life_color = GREEN
#         life_str = f'{life:.1f}'
#     elif life > 5:
#         life_color = AMBER
#         life_str = f'{life:.1f}'
#     else:
#         life_color = RED
#         life_str = f'{life:.1f}'
    
#     return f'''
#     <g class="zoom-1" transform="translate({x}, {y})">
#         <rect width="180" height="140" rx="12" fill="white" stroke="{life_color}" stroke-width="3" filter="url(#sh)"/>
#         <text x="90" y="35" fill="#94a3b8" font-size="11" text-anchor="middle">Remaining Life</text>
#         <text x="90" y="90" fill="{life_color}" font-size="48" text-anchor="middle" font-weight="700">{life_str}</text>
#         <text x="90" y="120" fill="#94a3b8" font-size="14" text-anchor="middle">years</text>
#     </g>
#     '''


# def termination_mode_card(failure_mode: Optional[str], x: int = 260, y: int = 1170) -> str:
#     """
#     Generate the Termination Mode result card.
    
#     Args:
#         failure_mode: Failure mode string (e.g., 'FAD_EXCEEDED', 'CRACK_THROUGH', 'STABLE')
#         x, y: Position
#     """
#     fm = failure_mode or ''
    
#     # Determine colors and display text
#     if fm == 'FAD_EXCEEDED':
#         border_color = RED
#         fm_str = 'FAD EXCEEDED'
#     elif fm == 'CRACK_THROUGH':
#         border_color = AMBER
#         fm_str = 'CRACK THROUGH'
#     elif fm in ('STABLE', 'MAX_YEARS'):
#         border_color = GREEN
#         fm_str = fm.replace('_', ' ')
#     else:
#         border_color = GRAY
#         fm_str = 'Pending'
    
#     # Mode indicators
#     fad_color = RED if fm == 'FAD_EXCEEDED' else '#cbd5e1'
#     fad_marker = '●' if fm == 'FAD_EXCEEDED' else '○'
    
#     crack_color = AMBER if fm == 'CRACK_THROUGH' else '#cbd5e1'
#     crack_marker = '●' if fm == 'CRACK_THROUGH' else '○'
    
#     stable_color = GREEN if fm in ('STABLE', 'MAX_YEARS') else '#cbd5e1'
#     stable_marker = '●' if fm in ('STABLE', 'MAX_YEARS') else '○'
    
#     return f'''
#     <g class="zoom-1" transform="translate({x}, {y})">
#         <rect width="220" height="140" rx="12" fill="white" stroke="{border_color}" stroke-width="3" filter="url(#sh)"/>
#         <text x="110" y="30" fill="#94a3b8" font-size="11" text-anchor="middle">Termination Mode</text>
#         <text x="110" y="60" fill="{border_color}" font-size="16" text-anchor="middle" font-weight="700">{fm_str}</text>
        
#         <text x="25" y="90" fill="{fad_color}" font-size="10">{fad_marker} FAD_EXCEEDED</text>
#         <text x="25" y="107" fill="{crack_color}" font-size="10">{crack_marker} CRACK_THROUGH</text>
#         <text x="25" y="124" fill="{stable_color}" font-size="10">{stable_marker} STABLE / MAX_YEARS</text>
#     </g>
#     '''


# def final_state_card(final_a: Optional[float], final_2c: Optional[float],
#                      final_kr: Optional[float], final_lr: Optional[float],
#                      x: int = 510, y: int = 1170) -> str:
#     """
#     Generate the Final Crack State result card.
    
#     Args:
#         final_a: Final crack depth in mm
#         final_2c: Final crack length in mm
#         final_kr, final_lr: Final FAD coordinates
#         x, y: Position
#     """
#     a_str = f'{final_a:.2f} mm' if final_a else '--'
#     c_str = f'{final_2c:.2f} mm' if final_2c else '--'
#     kr_str = f'{final_kr:.4f}' if final_kr else '--'
#     lr_str = f'{final_lr:.4f}' if final_lr else '--'
    
#     return f'''
#     <g class="zoom-1" transform="translate({x}, {y})">
#         <rect width="200" height="140" rx="12" fill="white" stroke="#e2e8f0" filter="url(#sh)"/>
#         <text x="100" y="30" fill="#94a3b8" font-size="11" text-anchor="middle">Final Crack State</text>
        
#         <text x="25" y="60" fill="#94a3b8" font-size="10">a</text>
#         <text x="175" y="60" fill="#334155" font-size="12" text-anchor="end" font-family="monospace">{a_str}</text>
        
#         <text x="25" y="82" fill="#94a3b8" font-size="10">2c</text>
#         <text x="175" y="82" fill="#334155" font-size="12" text-anchor="end" font-family="monospace">{c_str}</text>
        
#         <text x="25" y="104" fill="#94a3b8" font-size="10">Kr</text>
#         <text x="175" y="104" fill="#334155" font-size="12" text-anchor="end" font-family="monospace">{kr_str}</text>
        
#         <text x="25" y="126" fill="#94a3b8" font-size="10">Lr</text>
#         <text x="175" y="126" fill="#334155" font-size="12" text-anchor="end" font-family="monospace">{lr_str}</text>
#     </g>
#     '''


# def results_section(life: Optional[float], failure_mode: Optional[str],
#                     final_a: Optional[float], final_2c: Optional[float],
#                     final_kr: Optional[float], final_lr: Optional[float]) -> str:
#     """
#     Generate the complete RESULTS section.
    
#     Args:
#         life: Remaining life in years
#         failure_mode: Termination mode string
#         final_a, final_2c: Final crack dimensions
#         final_kr, final_lr: Final FAD coordinates
#     """
#     return f'''
#     <!-- Arrow Loop -> Results -->
#     <g class="zoom-1">
#         <line x1="500" y1="1070" x2="500" y2="1120" stroke="#cbd5e1" stroke-width="2" marker-end="url(#arr)"/>
#         <text x="510" y="1100" fill="#94a3b8" font-size="10">On termination</text>
#     </g>
    
#     <!-- ========================================================================== -->
#     <!-- RESULTS -->
#     <!-- ========================================================================== -->
#     <text class="zoom-1" x="50" y="1150" fill="#64748b" font-size="14" font-weight="700" letter-spacing="0.15em">RESULTS</text>
    
#     {life_result_card(life)}
#     {termination_mode_card(failure_mode)}
#     {final_state_card(final_a, final_2c, final_kr, final_lr)}
#     '''




"""
Results Section for Calculation Pipeline Flowchart.

Displays calculation outcomes:
- Remaining Life (years)
- Termination Mode (failure type)
- Final Crack State (dimensions and assessment point)
"""

from typing import Optional
from .styles import BLUE, PURPLE, CYAN, AMBER, GREEN, RED, GRAY
from .layout import SECTION_RESULTS_Y, RESULTS_CARDS_Y, RESULTS_CARD_WIDTH, RESULTS_CARD_GAP


def life_result_card(life: Optional[float], x: int, y: int) -> str:
    """
    Generate the Remaining Life result card.
    
    Args:
        life: Remaining life in years (None if not calculated)
        x, y: Position
    """
    if life is None:
        life_color = GRAY
        life_str = '--'
    elif life > 20:
        life_color = GREEN
        life_str = f'{life:.1f}'
    elif life > 5:
        life_color = AMBER
        life_str = f'{life:.1f}'
    else:
        life_color = RED
        life_str = f'{life:.1f}'
    
    return f'''
    <g class="zoom-1" transform="translate({x}, {y})">
        <rect width="180" height="140" rx="12" fill="white" stroke="{life_color}" stroke-width="3" filter="url(#sh)"/>
        <text x="90" y="35" fill="#94a3b8" font-size="11" text-anchor="middle">Remaining Life</text>
        <text x="90" y="90" fill="{life_color}" font-size="48" text-anchor="middle" font-weight="700">{life_str}</text>
        <text x="90" y="120" fill="#94a3b8" font-size="14" text-anchor="middle">years</text>
    </g>
    '''


def termination_mode_card(failure_mode: Optional[str], x: int, y: int) -> str:
    """
    Generate the Termination Mode result card.
    
    Args:
        failure_mode: Failure mode string (e.g., 'FAD_EXCEEDED', 'CRACK_THROUGH', 'STABLE')
        x, y: Position
    """
    fm = failure_mode or ''
    
    # Determine colors and display text
    if fm == 'FAD_EXCEEDED':
        border_color = RED
        fm_str = 'FAD EXCEEDED'
    elif fm == 'CRACK_THROUGH':
        border_color = AMBER
        fm_str = 'CRACK THROUGH'
    elif fm in ('STABLE', 'MAX_YEARS'):
        border_color = GREEN
        fm_str = fm.replace('_', ' ')
    else:
        border_color = GRAY
        fm_str = 'Pending'
    
    # Mode indicators
    fad_color = RED if fm == 'FAD_EXCEEDED' else '#cbd5e1'
    fad_marker = '●' if fm == 'FAD_EXCEEDED' else '○'
    
    crack_color = AMBER if fm == 'CRACK_THROUGH' else '#cbd5e1'
    crack_marker = '●' if fm == 'CRACK_THROUGH' else '○'
    
    stable_color = GREEN if fm in ('STABLE', 'MAX_YEARS') else '#cbd5e1'
    stable_marker = '●' if fm in ('STABLE', 'MAX_YEARS') else '○'
    
    return f'''
    <g class="zoom-1" transform="translate({x}, {y})">
        <rect width="220" height="140" rx="12" fill="white" stroke="{border_color}" stroke-width="3" filter="url(#sh)"/>
        <text x="110" y="30" fill="#94a3b8" font-size="11" text-anchor="middle">Termination Mode</text>
        <text x="110" y="60" fill="{border_color}" font-size="16" text-anchor="middle" font-weight="700">{fm_str}</text>
        
        <text x="25" y="90" fill="{fad_color}" font-size="10">{fad_marker} FAD_EXCEEDED</text>
        <text x="25" y="107" fill="{crack_color}" font-size="10">{crack_marker} CRACK_THROUGH</text>
        <text x="25" y="124" fill="{stable_color}" font-size="10">{stable_marker} STABLE / MAX_YEARS</text>
    </g>
    '''


def final_state_card(final_a: Optional[float], final_2c: Optional[float],
                     final_kr: Optional[float], final_lr: Optional[float],
                     x: int, y: int) -> str:
    """
    Generate the Final Crack State result card.
    
    Args:
        final_a: Final crack depth in mm
        final_2c: Final crack length in mm
        final_kr, final_lr: Final FAD coordinates
        x, y: Position
    """
    a_str = f'{final_a:.2f} mm' if final_a else '--'
    c_str = f'{final_2c:.2f} mm' if final_2c else '--'
    kr_str = f'{final_kr:.4f}' if final_kr else '--'
    lr_str = f'{final_lr:.4f}' if final_lr else '--'
    
    return f'''
    <g class="zoom-1" transform="translate({x}, {y})">
        <rect width="200" height="140" rx="12" fill="white" stroke="#e2e8f0" filter="url(#sh)"/>
        <text x="100" y="30" fill="#94a3b8" font-size="11" text-anchor="middle">Final Crack State</text>
        
        <text x="25" y="60" fill="#94a3b8" font-size="10">a</text>
        <text x="175" y="60" fill="#334155" font-size="12" text-anchor="end" font-family="monospace">{a_str}</text>
        
        <text x="25" y="82" fill="#94a3b8" font-size="10">2c</text>
        <text x="175" y="82" fill="#334155" font-size="12" text-anchor="end" font-family="monospace">{c_str}</text>
        
        <text x="25" y="104" fill="#94a3b8" font-size="10">Kr</text>
        <text x="175" y="104" fill="#334155" font-size="12" text-anchor="end" font-family="monospace">{kr_str}</text>
        
        <text x="25" y="126" fill="#94a3b8" font-size="10">Lr</text>
        <text x="175" y="126" fill="#334155" font-size="12" text-anchor="end" font-family="monospace">{lr_str}</text>
    </g>
    '''


def results_section(life: Optional[float], failure_mode: Optional[str],
                    final_a: Optional[float], final_2c: Optional[float],
                    final_kr: Optional[float], final_lr: Optional[float]) -> str:
    """
    Generate the complete RESULTS section.
    
    Args:
        life: Remaining life in years
        failure_mode: Termination mode string
        final_a, final_2c: Final crack dimensions
        final_kr, final_lr: Final FAD coordinates
    """
    # Card positions relative to section
    card1_x = 50
    card2_x = card1_x + RESULTS_CARD_WIDTH + RESULTS_CARD_GAP
    card3_x = card2_x + RESULTS_CARD_WIDTH + RESULTS_CARD_GAP
    cards_y = SECTION_RESULTS_Y + RESULTS_CARDS_Y
    
    return f'''
    <!-- ========================================================================== -->
    <!-- RESULTS - positioned at y={SECTION_RESULTS_Y} -->
    <!-- ========================================================================== -->
    <text class="zoom-1" x="50" y="{SECTION_RESULTS_Y}" fill="#64748b" font-size="14" font-weight="700" letter-spacing="0.15em">RESULTS</text>
    
    {life_result_card(life, card1_x, cards_y)}
    {termination_mode_card(failure_mode, card2_x, cards_y)}
    {final_state_card(final_a, final_2c, final_kr, final_lr, card3_x, cards_y)}
    '''