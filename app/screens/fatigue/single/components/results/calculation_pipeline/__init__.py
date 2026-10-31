# """
# Flowchart System v6 - Complete Pipeline Visualization

# SECTIONS:
# 1. INPUT DECISIONS - 3-column decision flowcharts (Weld Type, Location, Environment)
# 2. ADDITIONAL INPUTS - 3 more columns (Geometry, Initial Crack, Histogram)
# 3. ANALYSIS CONTROL - Settings bar
# 4. MAIN LOOP - Calculation pipeline (K Calc -> FAD -> Growth)
# 5. RESULTS - 3 output cards (Life, Mode, Final State)

# KEY FEATURES:
# - Columns 1-3: Original input decisions with dual zoom
# - Columns 4-6: Additional inputs as vertical flowcharts
# - Cross-column dependency: Column 5 uses B from Column 4
# """

# from .layout import (
#     SVG_WIDTH, SVG_HEIGHT_FULL,
#     SECTION_INPUTS_Y, SECTION_CONTROL_Y, SECTION_MAIN_LOOP_Y, SECTION_RESULTS_Y,
#     INPUT_COL1_X, INPUT_COL2_X, INPUT_COL3_X,
#     INPUT_COL4_X, INPUT_COL5_X, INPUT_COL6_X,
#     INPUT_COL_WIDTH, INPUT_COL_WIDTH_NEW, INPUT_CONTENT_Y, input_col_x,
#     GAP, CORNER_R, CONN_R, ARROW_H,
#     PAD, PAD_SM, HEADER_HEIGHT, HEADER_HEIGHT_SM,
#     Bounds, DiamondBounds,
# )

# from .flow import (
#     Layers,
#     line_v, line_h, arrow_down, arrow_right,
#     corner_dr, corner_dl, corner_rd, corner_ld,
#     BLUE, PURPLE, CYAN, AMBER, ORANGE, GREEN, RED, GRAY, UNSELECTED,
#     svg_defs, svg_styles,
#     STROKE,
# )

# from .input_cards import inputs_section
# from .col_geometry import geometry_section
# from .col_initial_crack import initial_crack_section
# from .col_histogram import histogram_section
# from .control_section import control_section
# from .main_loop import main_loop_section
# from .results_section import results_section


# def complete_flowchart(data: dict) -> str:
#     """
#     Generate complete SVG flowchart from data.
    
#     Args:
#         data: Dictionary with all input values and results
        
#     Returns:
#         Complete SVG string
#     """
#     # Merge defaults
#     defaults = {
#         'weld_type': 'B',
#         'crack_loc': 'EXT',
#         'env': 'MARINE',
#         'cp': '-850',
#         'in_weld': True,
#         'sigma_y': 555,
#         'sigma_u': 625,
#         'od': 323.9,
#         'wt': 17.5,
#         'a': 0.5,
#         '2c': 2.0,
#         'E': 207000,
#         'nu': 0.3,
#         'ctod': 0.15,
#         'ktm': 1.20,
#         'ktb': 1.00,
#         'ksr': 1.00,
#         'weld_L': 10.0,
#         'embed_p': None,
#         'zone': 'A',
#         'depth': 5000,
#         'dataset_valid': True,
#         'histogram': [],
#         'total_cycles': 1.24e7,
#         'max_stress': 312.4,
#         'n_bins': 87,
#         'max_years': 60,
#         'bs7910_version': 2015,
#         'increments': 100,
#         'blocks': 12,
#         'ref_pm_pp': 0.80,
#         'ref_pm_pf': 0.67,
#         'ref_pb': 0.0,
#         'init_a': 0.5,
#         'paris': {'m1': 4.30, 'm2': 3.00, 'severity': 'medium', 'dk_th': 57},
#         'life': None,
#         'failure_mode': None,
#         'final_a': None,
#         'final_2c': None,
#         'final_kr': None,
#         'final_lr': None,
#         'life_color': GRAY,
#     }
    
#     full_data = {**defaults, **data}
    
#     # Generate sections
#     inputs_1_3 = inputs_section(full_data)       # Columns 1-3: Weld, Location, Environment
#     col4 = geometry_section(full_data)            # Column 4: Geometry
#     col5 = initial_crack_section(full_data)       # Column 5: Initial Crack
#     col6 = histogram_section(full_data)           # Column 6: Histogram
#     control = control_section(full_data)
#     main_loop = main_loop_section(full_data)
#     results = results_section(full_data)
    
#     svg = f'''<svg viewBox="0 0 {SVG_WIDTH} {SVG_HEIGHT_FULL}" xmlns="http://www.w3.org/2000/svg" class="sz-svg flowchart">
# {svg_defs()}
# {svg_styles()}

# {inputs_1_3}
# {col4}
# {col5}
# {col6}
# {control}
# {main_loop}
# {results}

# </svg>'''
    
#     return svg


# class CalculationPipelineFlowchart:
#     """
#     Semantic zoom flowchart - blocks split into details on zoom.
    
#     The flowchart shows the complete calculation pipeline:
#     1. INPUTS - Geometry, Material, Environment, Loading, Initial Crack
#     2. DERIVED CONSTANTS - Values computed from inputs
#     3. MAIN LOOP - K calculation, FAD check, Crack growth
#     4. RESULTS - Life, termination mode, final state
#     """
    
#     # Weld type to material properties mapping
#     WELD_INFO = {
#         'B': {
#             'name': 'Pipe-Pipe (B)',
#             'mat_set': 'PP',
#             'default_sigma_y': 555,
#             'default_sigma_u': 625,
#             'ref_pm_ratio': 0.80,
#         },
#         'A': {
#             'name': 'Box End (A)',
#             'mat_set': 'PF',
#             'default_sigma_y': 529,
#             'default_sigma_u': 691,
#             'ref_pm_ratio': 0.67,
#         },
#         'C': {
#             'name': 'Pin End (C)',
#             'mat_set': 'PF',
#             'default_sigma_y': 529,
#             'default_sigma_u': 691,
#             'ref_pm_ratio': 0.67,
#         },
#     }
    
#     def __init__(self, state):
#         from nicegui import ui
#         from .styles import get_head_html, get_panzoom_init_js
        
#         self._state = state
#         self._svg_el = None
        
#         # Add CSS and panzoom script to head
#         ui.add_head_html(get_head_html())
        
#         # Extract data from state
#         data = self._extract_data()
        
#         # Generate complete SVG
#         svg = self._generate_svg(data)
        
#         # Build UI container
#         with ui.element('div').classes('w-full h-full sz-wrap'):
#             self._svg_el = ui.html(svg).classes('sz-svg')
            
#             # Zoom controls
#             with ui.element('div').classes('sz-ctrl'):
#                 ui.element('button').classes('sz-btn').props('id="sz-out"').text = '−'
#                 ui.element('span').classes('sz-level').props('id="sz-level"').text = '60%'
#                 ui.element('button').classes('sz-btn').props('id="sz-in"').text = '+'
#                 ui.element('button').classes('sz-btn').props('id="sz-reset"').text = '↺'
#                 ui.element('span').classes('sz-hint').props('id="sz-hint"').text = 'Zoom in for details'
            
#             # Initialize panzoom (adjust initial_zoom: 0.6=60%, 1.0=100%, max=500%)
#             ui.run_javascript(get_panzoom_init_js(initial_zoom=0.6))
    
#     def _extract_data(self) -> dict:
#         """Extract all relevant data from state."""
#         session = getattr(self._state, 'session', None)
#         result = getattr(self._state, 'analysis', None)
#         histogram = getattr(self._state, 'histogram', None)
        
#         # Geometry
#         od_mm = getattr(session, 'outer_diameter_mm', 323.85) if session else 323.85
#         wt_mm = getattr(session, 'wall_thickness_mm', 31.75) if session else 31.75
        
#         # Crack location
#         crack_loc = getattr(session, 'crack_location', 'EXT') if session else 'EXT'
        
#         # Weld type and material
#         weld_type = getattr(session, 'weld_type', 'B') if session else 'B'
#         weld = self.WELD_INFO.get(weld_type, self.WELD_INFO['B'])
        
#         # Get actual material values if available
#         sigma_y = weld['default_sigma_y']
#         sigma_u = weld['default_sigma_u']
#         kmat = 225.0
#         ref_pm = weld['ref_pm_ratio']
        
#         if session and hasattr(session, 'get_material'):
#             try:
#                 mat = session.get_material()
#                 sigma_y = mat.yield_strength_mpa
#                 sigma_u = mat.ultimate_strength_mpa
#                 kmat = mat.kmat_mpa_sqrt_m
#             except:
#                 pass
        
#         if session and hasattr(session, 'get_ref_membrane_ratio'):
#             try:
#                 ref_pm = session.get_ref_membrane_ratio()
#             except:
#                 pass
        
#         # Environment
#         env = getattr(session, 'environment', 'MARINE') if session else 'MARINE'
#         cp = getattr(session, 'cathodic_protection', '-850') if session else '-850'
#         in_weld = getattr(session, 'in_weld', True) if session else True
#         paris = self._get_paris_params(env, cp, in_weld)
        
#         # Initial crack
#         init_a = getattr(session, 'initial_a_mm', 0.5) if session else 0.5
#         init_2c = getattr(session, 'initial_2c_mm', 2.0) if session else 2.0
#         init_p = 0.0
        
#         # Try to get embedment from crack object
#         if session and hasattr(session, 'get_initial_crack'):
#             try:
#                 crack = session.get_initial_crack()
#                 init_a = crack.depth_mm
#                 init_2c = crack.length_mm  # or crack.two_c_mm
#                 init_p = crack.embedment_mm
#             except:
#                 pass

#         # Histogram
#         zone = '1'
#         if session:
#             zone_val = getattr(session, 'zone', '1')
#             # Handle Zone enum
#             if hasattr(zone_val, 'value'):
#                 zone = str(zone_val.value)
#             else:
#                 zone = str(zone_val)

#         cycles = '--'
#         bins = '--'
#         if histogram:
#             if hasattr(histogram, 'total_cycles'):
#                 cycles = f'{histogram.total_cycles:,.0f}'
#             if hasattr(histogram, 'num_bins'):
#                 bins = str(histogram.num_bins)
        
#         depth_ft = getattr(session, 'water_depth_ft', 5000) if session else 5000
        
#         # Results
#         life = getattr(result, 'remaining_life_years', None) if result else None
#         fm = self._get_enum(result, 'failure_mode') if result else None
#         final_a = getattr(result, 'final_a_mm', None) if result else None
#         final_2c = getattr(result, 'final_2c_mm', None) if result else None
#         final_kr = getattr(result, 'final_Kr', None) if result else None
#         final_lr = getattr(result, 'final_Lr', None) if result else None
        
#         # Life color for visual indicators
#         if life is None:
#             life_color = GRAY
#         elif life > 20:
#             life_color = GREEN
#         elif life > 5:
#             life_color = AMBER
#         else:
#             life_color = RED
        
#         return {
#             'od': od_mm,
#             'wt': wt_mm,
#             'crack_loc': crack_loc,
#             'weld_type': weld_type,
#             'sigma_y': sigma_y,
#             'sigma_u': sigma_u,
#             'kmat': kmat,
#             'ref_pm': ref_pm,
#             'env': env,
#             'cp': cp,
#             'in_weld': in_weld,
#             'paris': paris,
#             'a': init_a,
#             '2c': init_2c,
#             'p': init_p, 
#             'init_a': init_a,
#             'init_2c': init_2c,
#             'cycles': cycles,
#             'bins': bins,
#             'depth': depth_ft,
#             'life': life,
#             'failure_mode': fm,
#             'final_a': final_a,
#             'final_2c': final_2c,
#             'final_kr': final_kr,
#             'final_lr': final_lr,
#             'life_color': life_color,
#             'zone': zone,
#         }
    
#     def _get_paris_params(self, env: str, cp: str, in_weld: bool) -> dict:
#         """Get Paris law parameters based on environment settings."""
#         if env == 'AIR':
#             return {
#                 'm1': 5.10, 'm2': 2.88, 
#                 'dk_th': 63, 'dk_tr': 196, 
#                 'severity': 'low', 
#                 'desc': 'Standard air'
#             }
        
#         # Marine environment
#         if 'FREE' in str(cp).upper():
#             return {
#                 'm1': 3.42, 'm2': 3.42, 
#                 'dk_th': 0, 'dk_tr': 0, 
#                 'severity': 'high', 
#                 'desc': 'Free corrosion'
#             }
#         elif '1100' in str(cp):
#             return {
#                 'm1': 3.32, 'm2': 3.32, 
#                 'dk_th': 0, 'dk_tr': 0, 
#                 'severity': 'medium', 
#                 'desc': '-1100mV CP'
#             }
#         else:  # -850mV
#             if in_weld:
#                 return {
#                     'm1': 4.30, 'm2': 3.00, 
#                     'dk_th': 57, 'dk_tr': 405, 
#                     'severity': 'medium', 
#                     'desc': '-850mV in-weld'
#                 }
#             else:
#                 return {
#                     'm1': 3.50, 'm2': 3.00, 
#                     'dk_th': 170, 'dk_tr': 405, 
#                     'severity': 'low', 
#                     'desc': '-850mV parent'
#                 }
    
#     def _get_enum(self, obj, attr: str):
#         """Get enum value as string."""
#         if obj is None:
#             return None
#         val = getattr(obj, attr, None)
#         if val is None:
#             return None
#         return val.value if hasattr(val, 'value') else str(val)
    
#     def _generate_svg(self, data: dict) -> str:
#         """Generate complete SVG with all sections."""
#         return complete_flowchart(data)
    
#     def update(self):
#         """Update the flowchart with current state."""
#         if self._svg_el is None:
#             return
        
#         data = self._extract_data()
#         svg = self._generate_svg(data)
#         self._svg_el.set_content(svg)
#         return self
    
#     def refresh(self):
#         """Alias for update()."""
#         return self.update()


# __all__ = [
#     # Layout
#     'SVG_WIDTH', 'SVG_HEIGHT_FULL',
#     'SECTION_INPUTS_Y', 'SECTION_CONTROL_Y', 'SECTION_MAIN_LOOP_Y', 'SECTION_RESULTS_Y',
#     'INPUT_COL1_X', 'INPUT_COL2_X', 'INPUT_COL3_X',
#     'INPUT_COL4_X', 'INPUT_COL5_X', 'INPUT_COL6_X',
#     'INPUT_COL_WIDTH', 'INPUT_COL_WIDTH_NEW', 'INPUT_CONTENT_Y', 'input_col_x',
#     'GAP', 'CORNER_R', 'CONN_R', 'ARROW_H',
#     'PAD', 'PAD_SM', 'HEADER_HEIGHT', 'HEADER_HEIGHT_SM',
#     'Bounds', 'DiamondBounds',
    
#     # Flow
#     'Layers',
#     'line_v', 'line_h', 'arrow_down', 'arrow_right',
#     'corner_dr', 'corner_dl', 'corner_rd', 'corner_ld',
#     'BLUE', 'PURPLE', 'CYAN', 'AMBER', 'ORANGE', 'GREEN', 'RED', 'GRAY', 'UNSELECTED',
#     'svg_defs', 'svg_styles',
    
#     # Sections
#     'inputs_section',
#     'geometry_section',
#     'initial_crack_section',
#     'histogram_section',
#     'control_section',
#     'main_loop_section',
#     'results_section',
    
#     # Complete flowchart
#     'complete_flowchart',
#     'CalculationPipelineFlowchart',
# ]






"""
Flowchart System v7 - Complete Pipeline Visualization

COLUMN ORDER (left to right, equally spaced):
1. Weld Type
2. Crack Location ----> 3. Initial Crack (dependency)
4. Geometry
5. Environment
6. Histogram Data
"""

from .layout import (
    SVG_WIDTH, SVG_HEIGHT_FULL,
    SECTION_INPUTS_Y, SECTION_CONTROL_Y, SECTION_MAIN_LOOP_Y, SECTION_RESULTS_Y,
    INPUT_COL1_X, INPUT_COL2_X, INPUT_COL3_X,
    INPUT_COL4_X, INPUT_COL5_X, INPUT_COL6_X,
    INPUT_COL_WIDTH, INPUT_CONTENT_Y, input_col_x, input_col_cx,
    GAP, CORNER_R, CONN_R, ARROW_H, ARROW_W,
    PAD, PAD_SM, HEADER_HEIGHT, HEADER_HEIGHT_SM,
    Bounds, DiamondBounds,
)

from .flow import (
    Layers,
    line_v, line_h, arrow_down, arrow_right,
    corner_dr, corner_dl, corner_rd, corner_ld,
    BLUE, PURPLE, CYAN, AMBER, ORANGE, GREEN, RED, GRAY, UNSELECTED,
    svg_defs, svg_styles,
    STROKE,
)

from .connections import (draw_col5_environment_connections, draw_col6_histogram_connections, draw_input_to_fad_connections, draw_col1_weld_connections,draw_col34_geometry_connections)

from .input_cards import inputs_section
from .col_geometry import geometry_section
from .col_initial_crack import initial_crack_section
from .col_histogram import histogram_section
from .control_section import control_section
from .main_loop import main_loop_section
from .results_section import results_section

def arrow_left(x: int, y: int, color: str) -> str:
    """Leftward arrowhead at point."""
    return f'<path d="M{x+ARROW_H},{y-ARROW_W} L{x},{y} L{x+ARROW_H},{y+ARROW_W}" fill="{color}"/>'


def corner_ru(x: int, y: int, r: int, color: str) -> str:
    """Corner: right then up (coming from left, going up)."""
    return f'<path d="M{x-r},{y} A{r} {r} 0 0 0 {x},{y-r}" stroke="{color}" stroke-width="{STROKE}" fill="none"/>'


def corner_ur(x: int, y: int, r: int, color: str) -> str:
    """Corner: up then right (coming from below, going right)."""
    return f'<path d="M{x},{y+r} A{r} {r} 0 0 1 {x+r},{y}" stroke="{color}" stroke-width="{STROKE}" fill="none"/>'


def render_cross_column_arrows_z0(data: dict) -> str:
    """Z0 arrows - compact view."""
    crack_loc = data.get('crack_loc', 'EXT')
    
    if crack_loc == 'EMB':
        loc_color = PURPLE
    elif crack_loc == 'INT':
        loc_color = CYAN
    else:
        loc_color = BLUE
    
    R = CORNER_R
    
    # Z0 POSITIONS
    col2_cx = INPUT_COL_WIDTH // 2
    pills_y = 227
    pill_w, pill_h = 36, 32
    pills_bottom = pills_y + pill_h
    
    locs = ['EXT', 'INT', 'EMB', 'PLT', 'EPL']
    total_pills_w = len(locs) * (pill_w + 4) - 4
    pill_start_x = col2_cx - total_pills_w // 2
    loc_idx = locs.index(crack_loc) if crack_loc in locs else 0
    selected_pill_cx = pill_start_x + loc_idx * (pill_w + 4) + pill_w // 2
    
    col3_cx = INPUT_COL_WIDTH // 2
    diag_y = 125
    diag_w = 145
    diag_h = 75
    diag_left = col3_cx - diag_w // 2
    diag_center_y = diag_y + diag_h // 2
    
    ratio_y = 303
    ratio_w = 150
    ratio_h = 80
    ratio_right = col3_cx + ratio_w // 2
    
    col4_cx = INPUT_COL_WIDTH // 2
    cards_y = 250
    card_w = 72
    card_h = 48
    spread = 42
    wt_cx = col4_cx + spread
    
    # ARROW 1: Pill BOTTOM -> down -> right -> up -> right -> diagram MIDDLE
    start1_x = INPUT_COL2_X + selected_pill_cx
    start1_y = INPUT_CONTENT_Y + pills_bottom
    
    end1_x = INPUT_COL3_X + diag_left
    end1_y = INPUT_CONTENT_Y + diag_center_y
    
    horiz_y = INPUT_CONTENT_Y + pills_bottom + 40
    vert_x = INPUT_COL2_X + INPUT_COL_WIDTH + 15
    
    arrow1 = f'''
    <g class="dep-loc-to-crack-z0">
        <circle cx="{start1_x}" cy="{start1_y}" r="{CONN_R}" fill="{loc_color}"/>
        
        <!-- Down from pill -->
        {line_v(start1_x, start1_y + CONN_R, horiz_y - R, loc_color)}
        
        <!-- Corner: down to right -->
        {corner_dr(start1_x, horiz_y, R, loc_color)}
        
        <!-- Right to vertical line position -->
        {line_h(start1_x + R, horiz_y, vert_x - R, loc_color)}
        
        <!-- Corner: right to up -->
        {corner_ru(vert_x, horiz_y, R, loc_color)}
        
        <!-- Up to diagram center level -->
        {line_v(vert_x, horiz_y - R, end1_y + R, loc_color)}
        
        <!-- Corner: up to right -->
        {corner_ur(vert_x, end1_y, R, loc_color)}
        
        <!-- Right into diagram center -->
        {line_h(vert_x + R, end1_y, end1_x - ARROW_H, loc_color)}
        
        <!-- Arrow pointing right -->
        {arrow_right(end1_x, end1_y, loc_color)}
        
        <!-- Label -->
        <text x="{(vert_x + end1_x) // 2}" y="{end1_y - 5}" 
              fill="{loc_color}" font-size="7" text-anchor="middle" font-weight="500">location</text>
    </g>
    '''
    
    # ARROW 2: WT BOTTOM -> down (short) -> left -> down -> left -> ratios
    start2_x = INPUT_COL4_X + wt_cx
    start2_y = INPUT_CONTENT_Y + cards_y + card_h
    
    end2_x = INPUT_COL3_X + ratio_right
    end2_y = INPUT_CONTENT_Y + ratio_y + 45
    
    horiz2_y = start2_y + 15
    turn2_x = end2_x + 25
    
    arrow2 = f'''
    <g class="dep-wt-to-ratios-z0">
        <circle cx="{start2_x}" cy="{start2_y}" r="{CONN_R}" fill="{GREEN}"/>
        
        <!-- Down from WT (short) -->
        {line_v(start2_x, start2_y + CONN_R, horiz2_y - R, GREEN)}
        
        <!-- Corner: down to left -->
        {corner_dl(start2_x, horiz2_y, R, GREEN)}
        
        <!-- Left to turn point -->
        {line_h(turn2_x + R, horiz2_y, start2_x - R, GREEN)}
        
        <!-- Corner: left to down -->
        {corner_ld(turn2_x, horiz2_y, R, GREEN)}
        
        <!-- Down to ratios level -->
        {line_v(turn2_x, horiz2_y + R, end2_y - R, GREEN)}
        
        <!-- Corner: down to left -->
        {corner_dl(turn2_x, end2_y, R, GREEN)}
        
        <!-- Left into ratios -->
        {line_h(end2_x + ARROW_H, end2_y, turn2_x - R, GREEN)}
        
        <!-- Arrow pointing left -->
        {arrow_left(end2_x, end2_y, GREEN)}
        
        <!-- Label -->
        <text x="{(turn2_x + end2_x+100) // 2}" y="{end2_y - 40}" 
              fill="{GREEN}" font-size="7" text-anchor="middle" font-weight="500">B (wall)</text>
    </g>
    '''
    
    return f'''<g class="cross-column-arrows-z0 zoom-1-only">{arrow1}{arrow2}</g>'''


def render_cross_column_arrows_z1(data: dict) -> str:
    """Z1 arrows - expanded view."""
    crack_loc = data.get('crack_loc', 'EXT')
    
    if crack_loc == 'EMB':
        loc_color = PURPLE
    elif crack_loc == 'INT':
        loc_color = CYAN
    else:
        loc_color = BLUE
    
    R = CORNER_R
    
    col2_cx = INPUT_COL_WIDTH // 2
    pills_y = 246
    pill_w, pill_h = 42, 38
    pills_bottom = pills_y + pill_h
    
    locs = ['EXT', 'INT', 'EMB', 'PLT', 'EPL']
    total_pills_w = len(locs) * (pill_w + 6) - 6
    pill_start_x = col2_cx - total_pills_w // 2
    loc_idx = locs.index(crack_loc) if crack_loc in locs else 0
    selected_pill_cx = pill_start_x + loc_idx * (pill_w + 6) + pill_w // 2
    
    col3_cx = INPUT_COL_WIDTH // 2
    diag_y = 135
    diag_w = 165
    diag_h = 95
    diag_left = col3_cx - diag_w // 2
    diag_center_y = diag_y + diag_h // 2
    
    ratio_y = 353
    ratio_w = 175
    ratio_right = col3_cx + ratio_w // 2
    
    col4_cx = INPUT_COL_WIDTH // 2
    cards_y = 310
    card_w = 82
    card_h = 58
    spread = 48
    wt_cx = col4_cx + spread
    
    # Arrow 1
    start1_x = INPUT_COL2_X + selected_pill_cx
    start1_y = INPUT_CONTENT_Y + pills_bottom
    end1_x = INPUT_COL3_X + diag_left
    end1_y = INPUT_CONTENT_Y + diag_center_y
    horiz_y = INPUT_CONTENT_Y + pills_bottom + 45
    vert_x = INPUT_COL2_X + INPUT_COL_WIDTH + 20
    
    arrow1 = f'''
    <g class="dep-loc-to-crack-z1">
        <circle cx="{start1_x}" cy="{start1_y}" r="{CONN_R}" fill="{loc_color}"/>
        {line_v(start1_x, start1_y + CONN_R, horiz_y - R, loc_color)}
        {corner_dr(start1_x, horiz_y, R, loc_color)}
        {line_h(start1_x + R, horiz_y, vert_x - R, loc_color)}
        {corner_ru(vert_x, horiz_y, R, loc_color)}
        {line_v(vert_x, horiz_y - R, end1_y + R, loc_color)}
        {corner_ur(vert_x, end1_y, R, loc_color)}
        {line_h(vert_x + R, end1_y, end1_x - ARROW_H, loc_color)}
        {arrow_right(end1_x, end1_y, loc_color)}
        <text x="{(vert_x + end1_x) // 2}" y="{end1_y - 6}" 
              fill="{loc_color}" font-size="8" text-anchor="middle" font-weight="500">location</text>
    </g>
    '''
    
    # Arrow 2 - Z1 is simpler, just L-shape but higher
    start2_x = INPUT_COL4_X + wt_cx
    start2_y = INPUT_CONTENT_Y + cards_y + card_h
    end2_x = INPUT_COL3_X + ratio_right
    end2_y = INPUT_CONTENT_Y + ratio_y + 40
    
    arrow2 = f'''
    <g class="dep-wt-to-ratios-z1">
        <circle cx="{start2_x}" cy="{start2_y}" r="{CONN_R}" fill="{GREEN}"/>
        {line_v(start2_x, start2_y + CONN_R, end2_y - R, GREEN)}
        {corner_dl(start2_x, end2_y, R, GREEN)}
        {line_h(end2_x + ARROW_H, end2_y, start2_x - R, GREEN)}
        {arrow_left(end2_x, end2_y, GREEN)}
        <text x="{(start2_x + end2_x) // 2}" y="{end2_y - 6}" 
              fill="{GREEN}" font-size="8" text-anchor="middle" font-weight="500">B (wall)</text>
    </g>
    '''
    
    return f'''<g class="cross-column-arrows-z1 zoom-2">{arrow1}{arrow2}</g>'''

def complete_flowchart(data: dict) -> str:
    """
    Generate complete SVG flowchart from data.
    """
    # Merge defaults
    defaults = {
        'weld_type': 'B',
        'crack_loc': 'EXT',
        'env': 'MARINE',
        'cp': '-850',
        'in_weld': True,
        'sigma_y': 555,
        'sigma_u': 625,
        'od': 323.9,
        'wt': 17.5,
        'a': 0.5,
        '2c': 2.0,
        'E': 207000,
        'nu': 0.3,
        'ctod': 0.15,
        'ktm': 1.20,
        'ktb': 1.00,
        'ksr': 1.00,
        'weld_L': 10.0,
        'embed_p': None,
        'zone': 'A',
        'depth': 5000,
        'dataset_valid': True,
        'histogram': [],
        'total_cycles': 1.24e7,
        'max_stress': 312.4,
        'n_bins': 87,
        'max_years': 60,
        'bs7910_version': 2015,
        'increments': 100,
        'blocks': 12,
        'ref_pm_pp': 0.80,
        'ref_pm_pf': 0.67,
        'ref_pb': 0.0,
        'init_a': 0.5,
        'paris': {'m1': 4.30, 'm2': 3.00, 'severity': 'medium', 'dk_th': 57},
        'life': None,
        'failure_mode': None,
        'final_a': None,
        'final_2c': None,
        'final_kr': None,
        'final_lr': None,
        'life_color': GRAY,
    }
    
    full_data = {**defaults, **data}
    
    # Generate all sections
    # Columns 1, 2, 5: Weld Type, Crack Location, Environment
    cols_1_2_5 = inputs_section(full_data)
    
    # Column 3: Initial Crack
    col3 = initial_crack_section(full_data)
    
    # Column 4: Geometry
    col4 = geometry_section(full_data)
    
    # Column 6: Histogram Data
    col6 = histogram_section(full_data)
    
    # Cross-column dependency arrows
    arrows_z0 = render_cross_column_arrows_z0(full_data)
    arrows_z1 = render_cross_column_arrows_z1(full_data)
    
    # Other sections
    control = control_section(full_data)
    # main_loop, main_loop_h = main_loop_section(full_data)
    # results = results_section(full_data)

    # main_loop = main_loop_section(full_data)
    main_loop_svg, z0_anchors, z1_anchors = main_loop_section(full_data)

    # ===========================================================================
    # INPUT -> MAIN LOOP CONNECTIONS
    # ===========================================================================
    
    main_loop_x_offset = 30  # From transform="translate(30, ...)" in main_loop_section
    
    CONTROL_PANEL_RIGHT_Z0 = 990
    CONTROL_PANEL_RIGHT_Z1 = 1090

    # Z0 connections
    z0_connections = draw_input_to_fad_connections(
        location_diamond_left=main_loop_x_offset + z0_anchors['location_diamond_left'],
        location_diamond_cy=SECTION_MAIN_LOOP_Y + z0_anchors['location_diamond_cy'],
        geom_diamond_right=main_loop_x_offset + z0_anchors['geom_diamond_right'],
        geom_diamond_cy=SECTION_MAIN_LOOP_Y + z0_anchors['geom_diamond_cy'],
        step4_diamond_left=main_loop_x_offset + z0_anchors['step4_diamond_left'],
        step4_diamond_cy=SECTION_MAIN_LOOP_Y + z0_anchors['step4_diamond_cy'],
        loc_growth_diamond_left=main_loop_x_offset + z0_anchors['loc_growth_diamond_left'],
        loc_growth_diamond_cy=SECTION_MAIN_LOOP_Y + z0_anchors['loc_growth_diamond_cy'],
        main_loop_x=main_loop_x_offset,
        is_z1=False
    )
    
    # Z1 connections (same pattern)
    z1_connections = draw_input_to_fad_connections(
        location_diamond_left=main_loop_x_offset + z1_anchors['location_diamond_left'],
        location_diamond_cy=SECTION_MAIN_LOOP_Y + z1_anchors['location_diamond_cy'],
        geom_diamond_right=main_loop_x_offset + z1_anchors['geom_diamond_right'],
        geom_diamond_cy=SECTION_MAIN_LOOP_Y + z1_anchors['geom_diamond_cy'],
        step4_diamond_left=main_loop_x_offset + z1_anchors['step4_diamond_left'],
        step4_diamond_cy=SECTION_MAIN_LOOP_Y + z1_anchors['step4_diamond_cy'],
        loc_growth_diamond_left=main_loop_x_offset + z1_anchors['loc_growth_diamond_left'],
        loc_growth_diamond_cy=SECTION_MAIN_LOOP_Y + z1_anchors['loc_growth_diamond_cy'],
        main_loop_x=main_loop_x_offset,
        is_z1=True
    )

    z0_weld_connections = draw_col1_weld_connections(
        apply_scf_left=main_loop_x_offset + z0_anchors['apply_scf_left'],
        apply_scf_cy=SECTION_MAIN_LOOP_Y + z0_anchors['apply_scf_cy'],
        load_ratio_left=main_loop_x_offset + z0_anchors['load_ratio_left'],
        load_ratio_cy=SECTION_MAIN_LOOP_Y + z0_anchors['load_ratio_cy'],
        step4_y_factor_left =main_loop_x_offset + z0_anchors['step4_y_factor_left'],
        step4_y_factor_cy=SECTION_MAIN_LOOP_Y + z0_anchors['step4_y_factor_cy'],
        main_loop_x=main_loop_x_offset,
        is_z1=False
    )

    z1_weld_connections = draw_col1_weld_connections(
        apply_scf_left=main_loop_x_offset + z1_anchors['apply_scf_left'],
        apply_scf_cy=SECTION_MAIN_LOOP_Y + z1_anchors['apply_scf_cy'],
        load_ratio_left=main_loop_x_offset + z1_anchors['load_ratio_left'],
        load_ratio_cy=SECTION_MAIN_LOOP_Y + z1_anchors['load_ratio_cy'],
        step4_y_factor_left =main_loop_x_offset + z1_anchors['step4_y_factor_left'],
        step4_y_factor_cy=SECTION_MAIN_LOOP_Y + z1_anchors['step4_y_factor_cy'],
        main_loop_x=main_loop_x_offset,
        is_z1=True
    )

    z0_geom_connections = draw_col34_geometry_connections(
        static_load_right=main_loop_x_offset + z0_anchors['static_load_right'],  # CHANGED
        static_load_cy=SECTION_MAIN_LOOP_Y + z0_anchors['static_load_cy'],
        geom_check_right=main_loop_x_offset + z0_anchors['geom_check_right'],
        geom_check_top=SECTION_MAIN_LOOP_Y + z0_anchors['geom_check_top'],
        all_limits_right=main_loop_x_offset + z0_anchors['all_limits_right'],
        all_limits_cy=SECTION_MAIN_LOOP_Y + z0_anchors['all_limits_cy'],
        step4_calc_left=main_loop_x_offset + z0_anchors['step4_calc_left'],
        step4_y_factor_right=main_loop_x_offset + z0_anchors['step4_y_factor_right'],
        step4_y_factor_cy=SECTION_MAIN_LOOP_Y + z0_anchors['step4_y_factor_cy'],
        all_types_right=main_loop_x_offset + z0_anchors['all_types_right'],
        all_types_cy=SECTION_MAIN_LOOP_Y + z0_anchors['all_types_cy'],
        control_panel_right=CONTROL_PANEL_RIGHT_Z0,
        main_loop_x=main_loop_x_offset,
        is_z1=False
    )

    z1_geom_connections = draw_col34_geometry_connections(
        static_load_right=main_loop_x_offset + z1_anchors['static_load_right'],  # FIXED
        static_load_cy=SECTION_MAIN_LOOP_Y + z1_anchors['static_load_cy'],
        geom_check_right=main_loop_x_offset + z1_anchors['geom_check_right'],
        geom_check_top=SECTION_MAIN_LOOP_Y + z1_anchors['geom_check_top'],
        all_limits_right=main_loop_x_offset + z1_anchors['all_limits_right'],
        all_limits_cy=SECTION_MAIN_LOOP_Y + z1_anchors['all_limits_cy'],
        step4_calc_left=main_loop_x_offset + z1_anchors['step4_calc_left'],
        step4_y_factor_right=main_loop_x_offset + z1_anchors['step4_y_factor_right'],
        step4_y_factor_cy=SECTION_MAIN_LOOP_Y + z1_anchors['step4_y_factor_cy'],
        all_types_right=main_loop_x_offset + z1_anchors['all_types_right'],
        all_types_cy=SECTION_MAIN_LOOP_Y + z1_anchors['all_types_cy'],
        control_panel_right=CONTROL_PANEL_RIGHT_Z1,
        main_loop_x=main_loop_x_offset,
        is_z1=True
    )

    # Z0 environment connections
    z0_env_connections = draw_col5_environment_connections(
        paris_right=main_loop_x_offset + z0_anchors['paris_right'],
        paris_cy=SECTION_MAIN_LOOP_Y + z0_anchors['paris_cy'],
        main_loop_x=main_loop_x_offset,
        is_z1=False
    )
    
    # Z1 environment connections
    z1_env_connections = draw_col5_environment_connections(
        paris_right=main_loop_x_offset + z1_anchors['paris_right'],
        paris_cy=SECTION_MAIN_LOOP_Y + z1_anchors['paris_cy'],
        main_loop_x=main_loop_x_offset,
        is_z1=True
    )


    # Z0 histogram connections
    z0_hist_connections = draw_col6_histogram_connections(
        histogram_right=main_loop_x_offset + z0_anchors['histogram_right'],
        histogram_cy=SECTION_MAIN_LOOP_Y + z0_anchors['histogram_cy'],
        step4_context_right=main_loop_x_offset + z0_anchors['step4_context_right'],
        step4_context_cy=SECTION_MAIN_LOOP_Y + z0_anchors['step4_context_cy'],
        main_loop_x=main_loop_x_offset,
        is_z1=False
    )
    
    # Z1 histogram connections
    z1_hist_connections = draw_col6_histogram_connections(
        histogram_right=main_loop_x_offset + z1_anchors['histogram_right'],
        histogram_cy=SECTION_MAIN_LOOP_Y + z1_anchors['histogram_cy'],
        step4_context_right=main_loop_x_offset + z1_anchors['step4_context_right'],
        step4_context_cy=SECTION_MAIN_LOOP_Y + z1_anchors['step4_context_cy'],
        main_loop_x=main_loop_x_offset,
        is_z1=True
    )
    
#     connections_svg = f'''
# <g class="input-to-loop-connections">
#     <g class="zoom-1-only">{z0_connections}</g>
#     <g class="zoom-2">{z1_connections}</g>
# </g>
# '''

    connections_svg = f'''
<g class="zoom-1-only">{z0_connections}{z0_weld_connections}{z0_geom_connections}{z0_env_connections}{z0_hist_connections}</g>
<g class="zoom-2">{z1_connections}{z1_weld_connections}{z1_geom_connections}{z1_env_connections}{z1_hist_connections}</g>
'''

    
    svg = f'''<svg viewBox="0 0 {SVG_WIDTH} {SVG_HEIGHT_FULL}" xmlns="http://www.w3.org/2000/svg" class="sz-svg flowchart">
{svg_defs()}
{svg_styles()}

<!-- Input Columns (equally spaced) -->
<!-- Col 1: Weld Type, Col 2: Crack Location, Col 5: Environment -->
{cols_1_2_5}

<!-- Col 3: Initial Crack -->
{col3}

<!-- Col 4: Geometry -->
{col4}

<!-- Col 6: Histogram Data -->
{col6}

<!-- Cross-column dependency arrows -->
{arrows_z0}
{arrows_z1}



<!-- Analysis sections (moved down) -->
{control}
{main_loop_svg}

<!-- Input -> Main Loop Connections -->
{connections_svg}

</svg>'''
    
    return svg


class CalculationPipelineFlowchart:
    """Semantic zoom flowchart."""
    
    WELD_INFO = {
        'B': {'name': 'Pipe-Pipe (B)', 'mat_set': 'PP', 'default_sigma_y': 555, 'default_sigma_u': 625, 'ref_pm_ratio': 0.80},
        'A': {'name': 'Box End (A)', 'mat_set': 'PF', 'default_sigma_y': 529, 'default_sigma_u': 691, 'ref_pm_ratio': 0.67},
        'C': {'name': 'Pin End (C)', 'mat_set': 'PF', 'default_sigma_y': 529, 'default_sigma_u': 691, 'ref_pm_ratio': 0.67},
    }
    
    def __init__(self, state):
        from nicegui import ui
        from .styles import get_head_html, get_panzoom_init_js
        
        self._state = state
        self._svg_el = None
        
        ui.add_head_html(get_head_html())
        data = self._extract_data()
        svg = self._generate_svg(data)
        
        with ui.element('div').classes('w-full h-full sz-wrap'):
            self._svg_el = ui.html(svg).classes('sz-svg')
            with ui.element('div').classes('sz-ctrl'):
                ui.element('button').classes('sz-btn').props('id="sz-out"').text = '−'
                ui.element('span').classes('sz-level').props('id="sz-level"').text = '60%'
                ui.element('button').classes('sz-btn').props('id="sz-in"').text = '+'
                ui.element('button').classes('sz-btn').props('id="sz-reset"').text = '↺'
                ui.element('span').classes('sz-hint').props('id="sz-hint"').text = 'Zoom in for details'
            ui.run_javascript(get_panzoom_init_js())
    
    def _extract_data(self) -> dict:
        session = getattr(self._state, 'session', None)
        result = getattr(self._state, 'analysis', None)
        histogram = getattr(self._state, 'histogram', None)
        
        od_mm = getattr(session, 'outer_diameter_mm', 323.85) if session else 323.85
        wt_mm = getattr(session, 'wall_thickness_mm', 31.75) if session else 31.75
        crack_loc = getattr(session, 'crack_location', 'EXT') if session else 'EXT'
        weld_type = getattr(session, 'weld_type', 'B') if session else 'B'
        weld = self.WELD_INFO.get(weld_type, self.WELD_INFO['B'])
        
        sigma_y = weld['default_sigma_y']
        sigma_u = weld['default_sigma_u']
        kmat = 225.0
        ref_pm = weld['ref_pm_ratio']
        
        if session and hasattr(session, 'get_material'):
            try:
                mat = session.get_material()
                sigma_y = mat.yield_strength_mpa
                sigma_u = mat.ultimate_strength_mpa
                kmat = mat.kmat_mpa_sqrt_m
            except: pass
        
        if session and hasattr(session, 'get_ref_membrane_ratio'):
            try: ref_pm = session.get_ref_membrane_ratio()
            except: pass
        
        env = getattr(session, 'environment', 'MARINE') if session else 'MARINE'
        cp = getattr(session, 'cathodic_protection', '-850') if session else '-850'
        in_weld = getattr(session, 'in_weld', True) if session else True
        paris = self._get_paris_params(env, cp, in_weld)
        
        init_a = getattr(session, 'initial_a_mm', 0.5) if session else 0.5
        init_2c = getattr(session, 'initial_2c_mm', 2.0) if session else 2.0
        init_p = 0.0
        
        if session and hasattr(session, 'get_initial_crack'):
            try:
                crack = session.get_initial_crack()
                init_a = crack.depth_mm
                init_2c = crack.length_mm
                init_p = crack.embedment_mm
            except: pass

        zone = 'A'
        if session:
            zone_val = getattr(session, 'zone', 'A')
            zone = str(zone_val.value) if hasattr(zone_val, 'value') else str(zone_val)

        total_cycles = 1.24e7
        n_bins = 87
        max_stress = 312.4
        
        if histogram:
            if hasattr(histogram, 'total_cycles'): total_cycles = float(histogram.total_cycles)
            if hasattr(histogram, 'num_bins'): n_bins = histogram.num_bins
            if hasattr(histogram, 'stress_ranges_mpa'): max_stress = float(max(histogram.stress_ranges_mpa))
        
        depth_ft = getattr(session, 'water_depth_ft', 5000) if session else 5000
        
        life = getattr(result, 'remaining_life_years', None) if result else None
        fm = self._get_enum(result, 'failure_mode') if result else None
        final_a = getattr(result, 'final_a_mm', None) if result else None
        final_2c = getattr(result, 'final_2c_mm', None) if result else None
        final_kr = getattr(result, 'final_Kr', None) if result else None
        final_lr = getattr(result, 'final_Lr', None) if result else None
        
        if life is None: life_color = GRAY
        elif life > 20: life_color = GREEN
        elif life > 5: life_color = AMBER
        else: life_color = RED
        
        # ===========================================================================
        # ANALYSIS CONTROL SETTINGS
        # ===========================================================================
        max_years = 60
        bs7910_version = 2015
        n_increments = 1
        n_blocks = 1
        
        if session and hasattr(session, 'get_analysis_control'):
            try:
                control = session.get_analysis_control()
                max_years = control.max_years
                bs7910_version = control.bs7910_version.value if hasattr(control.bs7910_version, 'value') else control.bs7910_version
                n_increments = control.n_increments
                n_blocks = control.n_blocks
            except:
                pass

        return {
            'od': od_mm, 'wt': wt_mm, 'crack_loc': crack_loc, 'weld_type': weld_type,
            'sigma_y': sigma_y, 'sigma_u': sigma_u, 'kmat': kmat, 'ref_pm': ref_pm,
            'env': env, 'cp': cp, 'in_weld': in_weld, 'paris': paris,
            'a': init_a, '2c': init_2c, 'p': init_p, 'init_a': init_a, 'init_2c': init_2c,
            'total_cycles': total_cycles, 'n_bins': n_bins, 'max_stress': max_stress,
            'depth': depth_ft, 'life': life, 'failure_mode': fm,
            'final_a': final_a, 'final_2c': final_2c, 'final_kr': final_kr, 'final_lr': final_lr,
            'life_color': life_color, 'zone': zone, 'max_years': max_years,
            'bs7910_version': bs7910_version,
            'n_increments': n_increments,
            'n_blocks': n_blocks,
        }
    
    def _get_paris_params(self, env, cp, in_weld):
        if env == 'AIR':
            return {'m1': 5.10, 'm2': 2.88, 'dk_th': 63, 'dk_tr': 196, 'severity': 'low', 'desc': 'Standard air'}
        if 'FREE' in str(cp).upper():
            return {'m1': 3.42, 'm2': 3.42, 'dk_th': 0, 'dk_tr': 0, 'severity': 'high', 'desc': 'Free corrosion'}
        elif '1100' in str(cp):
            return {'m1': 3.32, 'm2': 3.32, 'dk_th': 0, 'dk_tr': 0, 'severity': 'medium', 'desc': '-1100mV CP'}
        else:
            if in_weld:
                return {'m1': 4.30, 'm2': 3.00, 'dk_th': 57, 'dk_tr': 405, 'severity': 'medium', 'desc': '-850mV in-weld'}
            else:
                return {'m1': 3.50, 'm2': 3.00, 'dk_th': 170, 'dk_tr': 405, 'severity': 'low', 'desc': '-850mV parent'}
    
    def _get_enum(self, obj, attr):
        if obj is None: return None
        val = getattr(obj, attr, None)
        if val is None: return None
        return val.value if hasattr(val, 'value') else str(val)
    
    def _generate_svg(self, data): return complete_flowchart(data)
    def update(self):
        if self._svg_el is None: return
        self._svg_el.set_content(self._generate_svg(self._extract_data()))
        return self
    def refresh(self): return self.update()


__all__ = [
    'SVG_WIDTH', 'SVG_HEIGHT_FULL', 'SECTION_INPUTS_Y', 'SECTION_CONTROL_Y', 'SECTION_MAIN_LOOP_Y', 'SECTION_RESULTS_Y',
    'INPUT_COL1_X', 'INPUT_COL2_X', 'INPUT_COL3_X', 'INPUT_COL4_X', 'INPUT_COL5_X', 'INPUT_COL6_X',
    'INPUT_COL_WIDTH', 'INPUT_CONTENT_Y', 'input_col_x',
    'GAP', 'CORNER_R', 'CONN_R', 'ARROW_H', 'PAD', 'PAD_SM', 'HEADER_HEIGHT', 'HEADER_HEIGHT_SM',
    'Bounds', 'DiamondBounds', 'Layers',
    'line_v', 'line_h', 'arrow_down', 'arrow_right',
    'corner_dr', 'corner_dl', 'corner_rd', 'corner_ld',
    'BLUE', 'PURPLE', 'CYAN', 'AMBER', 'ORANGE', 'GREEN', 'RED', 'GRAY', 'UNSELECTED',
    'svg_defs', 'svg_styles',
    'inputs_section', 'geometry_section', 'initial_crack_section', 'histogram_section',
    'control_section', 'main_loop_section', 'results_section',
    'complete_flowchart', 'CalculationPipelineFlowchart',
]















