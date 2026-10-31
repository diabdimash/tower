# """
# Input Decision Flowchart - ROBUST ARROWS + HISTOGRAM

# Features:
# 1. Dynamic arrow placement with proper margins
# 2. All connections properly drawn
# 3. Text padding from borders
# 4. Histogram section for loading data
# """

# from typing import Dict, Any
# from .styles import BLUE, PURPLE, CYAN, AMBER, GREEN, RED, GRAY

# # ==============================================================================
# # LAYOUT CONSTANTS
# # ==============================================================================

# COL_WIDTH = 280
# COL_GAP = 20
# BOX_W = 220
# DIAMOND_R = 26
# DIAMOND_R_SM = 18
# GAP = 10
# ARROW_MARGIN = 8  # Extra margin at corners before arrowhead


# def inputs_section(data: Dict[str, Any]) -> str:
#     """Generate the INPUTS section with three decision columns."""
    
#     # Extract state
#     weld_type = data.get('weld_type', 'B')
#     crack_loc = data.get('crack_loc', 'EXT')
#     env = data.get('env', 'MARINE')
#     cp = data.get('cp', '-850')
#     in_weld = data.get('in_weld', True)
    
#     od_mm = data.get('od_mm', 323.85)
#     wt_mm = data.get('wt_mm', 31.75)
#     sigma_y = data.get('sigma_y', 555)
#     sigma_u = data.get('sigma_u', 625)
    
#     init_a = data.get('init_a', 0.5)
#     init_2c = data.get('init_2c', 2.0)
#     paris = data.get('paris', {})
    
#     # Derived
#     lr_max = (sigma_y + sigma_u) / (2 * sigma_y) if sigma_y > 0 else 1.0
#     a_over_B = init_a / wt_mm if wt_mm > 0 else 0
#     is_marine = env == 'MARINE'
    
#     col1_x = 30
#     col2_x = col1_x + COL_WIDTH + COL_GAP
#     col3_x = col2_x + COL_WIDTH + COL_GAP
    
#     return f'''
#     <g class="inputs-section">
#         <!-- Section Header -->
#         <text x="30" y="28" fill="#475569" font-size="13" font-weight="700" 
#               letter-spacing="0.05em">INPUT DECISIONS</text>
#         <text x="30" y="44" fill="#94a3b8" font-size="9">
#             Your selections determine how the crack assessment is performed
#         </text>
        
#         <!-- Three Decision Columns -->
#         {_weld_column(col1_x, 65, weld_type, sigma_y, sigma_u, lr_max)}
#         {_location_column(col2_x, 65, crack_loc)}
#         {_environment_column(col3_x, 65, env, cp, in_weld, is_marine, paris)}
        
#         <!-- Bottom Input Values Row -->
#         {_input_values_row(30, 680, od_mm, wt_mm, init_a, init_2c, a_over_B, data)}
        
#         <!-- Histogram Section -->
#         {_histogram_section(30, 810, data)}
#     </g>
#     '''


# # ==============================================================================
# # COLUMN 1: WELD TYPE
# # ==============================================================================

# def _weld_column(x: int, y: int, weld_type: str, sigma_y: float, 
#                  sigma_u: float, lr_max: float) -> str:
#     """Weld type decision column."""
    
#     is_pp = weld_type == 'B'
#     cx = BOX_W // 2
    
#     # Layout positions
#     L = _Layout()
#     L.add('start', 30, 46)
#     L.add('diamond', L.bottom('start') + 25 + DIAMOND_R, 0)  # center point
#     L.add('options', L.y('diamond') + DIAMOND_R + 30, 36)
#     L.add('result', L.bottom('options') + 45, 46)
#     L.add('output', L.bottom('result') + 30, 38)
    
#     # ZOOM-1: Compact view
#     zoom1 = f'''
#     <g class="zoom-1-only">
#         <!-- Start Box -->
#         <g transform="translate(0, {L.y('start')})">
#             {_process_box(BOX_W, L.h('start'), PURPLE, "What weld connection?", "Joint between pipe segments")}
#         </g>
        
#         <!-- Arrow: start -> diamond -->
#         {_varrow(cx, L.bottom('start') + GAP, L.y('diamond') - DIAMOND_R - ARROW_MARGIN)}
        
#         <!-- Diamond -->
#         <g transform="translate({cx}, {L.y('diamond')})">
#             {_diamond(AMBER, "Weld type?")}
#         </g>
        
#         <!-- Split to options -->
#         {_split_v(cx, L.y('diamond') + DIAMOND_R + GAP, 55, L.y('options') - ARROW_MARGIN)}
        
#         <!-- Type B (left) -->
#         <g transform="translate({cx - 55 - 38}, {L.y('options')})">
#             {_option_pill(76, L.h('options'), is_pp, PURPLE, "Type B", "Pipe-Pipe")}
#         </g>
        
#         <!-- Type A/C (right) -->
#         <g transform="translate({cx + 55 - 38}, {L.y('options')})">
#             {_option_pill(76, L.h('options'), not is_pp, PURPLE, "Type A/C", "Pipe-Flange")}
#         </g>
        
#         <!-- Merge from options -->
#         {_merge_v(cx, L.bottom('options') + GAP, 55, L.y('result') - ARROW_MARGIN)}
        
#         <!-- Result Box -->
#         <g transform="translate(15, {L.y('result')})">
#             {_result_box(BOX_W - 30, L.h('result'), PURPLE, 
#                         f"{'PP' if is_pp else 'PF'} Material Properties",
#                         f"σy = {sigma_y:.0f}   σu = {sigma_u:.0f} MPa")}
#         </g>
        
#         <!-- Arrow: result -> output -->
#         {_varrow(cx, L.bottom('result') + GAP, L.y('output') - ARROW_MARGIN)}
        
#         <!-- Output Box -->
#         <g transform="translate(20, {L.y('output')})">
#             {_output_box(BOX_W - 40, L.h('output'), GREEN, f"Lr_max = {lr_max:.4f}")}
#         </g>
        
#         <!-- Feed indicator -->
#         {_varrow(cx, L.bottom('output') + GAP, L.bottom('output') + 22)}
#         <text x="{cx + 12}" y="{L.bottom('output') + 32}" fill="{PURPLE}" font-size="8">-> FAD</text>
#     </g>
#     '''
    
#     # ZOOM-2: Detailed view
#     L2 = _Layout()
#     L2.add('start', 30, 46)
#     L2.add('diamond', L2.bottom('start') + 25 + DIAMOND_R, 0)
#     L2.add('options', L2.y('diamond') + DIAMOND_R + 30, 55)
#     L2.add('result', L2.bottom('options') + 50, 95)
#     L2.add('output', L2.bottom('result') + 35, 85)
    
#     zoom2 = f'''
#     <g class="zoom-2">
#         <g transform="translate(0, {L2.y('start')})">
#             {_process_box(BOX_W, L2.h('start'), PURPLE, "What weld connection?", "Joint between pipe segments")}
#         </g>
        
#         {_varrow(cx, L2.bottom('start') + GAP, L2.y('diamond') - DIAMOND_R - ARROW_MARGIN)}
        
#         <g transform="translate({cx}, {L2.y('diamond')})">
#             {_diamond(AMBER, "Weld type?")}
#         </g>
        
#         {_split_v(cx, L2.y('diamond') + DIAMOND_R + GAP, 55, L2.y('options') - ARROW_MARGIN)}
        
#         <!-- Type B expanded -->
#         <g transform="translate({cx - 55 - 45}, {L2.y('options')})">
#             {_option_expanded(90, L2.h('options'), is_pp, PURPLE, "Type B",
#                              "Girth Weld", "Both sides cylindrical", "Pipe-to-pipe joint")}
#         </g>
        
#         <!-- Type A/C expanded -->
#         <g transform="translate({cx + 55 - 45}, {L2.y('options')})">
#             {_option_expanded(90, L2.h('options'), not is_pp, PURPLE, "Type A/C",
#                              "Flange Weld", "Pipe meets flat surface", "Different stress pattern")}
#         </g>
        
#         {_merge_v(cx, L2.bottom('options') + GAP, 55, L2.y('result') - ARROW_MARGIN)}
        
#         <!-- Material result with visual -->
#         <g transform="translate(10, {L2.y('result')})">
#             {_material_result_box(BOX_W - 20, L2.h('result'), is_pp, sigma_y, sigma_u)}
#         </g>
        
#         {_varrow(cx, L2.bottom('result') + GAP, L2.y('output') - ARROW_MARGIN)}
        
#         <!-- Lr_max with formula -->
#         <g transform="translate(15, {L2.y('output')})">
#             {_lr_max_box(BOX_W - 30, L2.h('output'), lr_max, sigma_y, sigma_u)}
#         </g>
        
#         {_varrow(cx, L2.bottom('output') + GAP, L2.bottom('output') + 22)}
#         <text x="{cx + 12}" y="{L2.bottom('output') + 32}" fill="{PURPLE}" font-size="8">-> FAD diagram</text>
#     </g>
#     '''
    
#     return f'''
#     <g transform="translate({x}, {y})">
#         <text fill="{PURPLE}" font-size="11" font-weight="700">① WELD TYPE</text>
#         <text y="14" fill="#94a3b8" font-size="8">Determines material properties</text>
#         {zoom1}
#         {zoom2}
#     </g>
#     '''


# # ==============================================================================
# # COLUMN 2: CRACK LOCATION
# # ==============================================================================

# def _location_column(x: int, y: int, crack_loc: str) -> str:
#     """Crack location decision column."""
    
#     LOC_INFO = {
#         'EXT': ('External', 'Cylindrical', True, 'M.7.3.4', 'Outer surface of pipe'),
#         'INT': ('Internal', 'Cylindrical', True, 'M.7.3.2', 'Inner surface of pipe'),
#         'EMB': ('Embedded', 'Cylindrical', False, 'M.7.3.6', 'Buried within pipe wall'),
#         'PLT': ('Plate Surf.', 'Plate', False, 'M.4.1', 'Flat plate, surface flaw'),
#         'EPL': ('Plate Emb.', 'Plate', False, 'M.4.3', 'Flat plate, embedded'),
#     }
    
#     info = LOC_INFO.get(crack_loc, LOC_INFO['EXT'])
#     name, formula, uses_mk, annex, desc = info
#     cx = BOX_W // 2
#     is_cyl = formula == 'Cylindrical'
    
#     # Layout
#     L = _Layout()
#     L.add('start', 30, 46)
#     L.add('diamond', L.bottom('start') + 25 + DIAMOND_R, 0)
#     L.add('pills', L.y('diamond') + DIAMOND_R + 25, 24)
#     L.add('result', L.bottom('pills') + 35, 46)
#     L.add('mk_diamond', L.bottom('result') + 30 + DIAMOND_R_SM, 0)
#     L.add('mk_opts', L.y('mk_diamond') + DIAMOND_R_SM + 30, 28)
    
#     zoom1 = f'''
#     <g class="zoom-1-only">
#         <g transform="translate(0, {L.y('start')})">
#             {_process_box(BOX_W, L.h('start'), BLUE, "Where is the crack?", "Position on pipe geometry")}
#         </g>
        
#         {_varrow(cx, L.bottom('start') + GAP, L.y('diamond') - DIAMOND_R - ARROW_MARGIN)}
        
#         <g transform="translate({cx}, {L.y('diamond')})">
#             {_diamond(AMBER, "Location?")}
#         </g>
        
#         <!-- Line to pills (no arrow) -->
#         <line x1="{cx}" y1="{L.y('diamond') + DIAMOND_R + GAP}" x2="{cx}" y2="{L.y('pills') - 5}" 
#               stroke="#94a3b8" stroke-width="1.5"/>
        
#         <g transform="translate(10, {L.y('pills')})">
#             {_loc_pills_row(crack_loc, BLUE)}
#         </g>
        
#         <circle cx="{cx}" cy="{L.bottom('pills') + 8}" r="4" fill="{BLUE}"/>
        
#         {_varrow(cx, L.bottom('pills') + 12 + GAP, L.y('result') - ARROW_MARGIN)}
        
#         <g transform="translate(15, {L.y('result')})">
#             {_result_box(BOX_W - 30, L.h('result'), BLUE, f"{formula} Formula", f"BS7910 Annex {annex}")}
#         </g>
        
#         {_varrow(cx, L.bottom('result') + GAP, L.y('mk_diamond') - DIAMOND_R_SM - ARROW_MARGIN)}
        
#         <g transform="translate({cx}, {L.y('mk_diamond')})">
#             {_diamond_small(AMBER, "Surface?")}
#         </g>
        
#         {_split_v_sm(cx, L.y('mk_diamond') + DIAMOND_R_SM + GAP, 50, L.y('mk_opts') - ARROW_MARGIN)}
        
#         <g transform="translate({cx - 50 - 33}, {L.y('mk_opts')})">
#             {_small_pill(66, L.h('mk_opts'), uses_mk, BLUE, "Mk calc")}
#         </g>
        
#         <g transform="translate({cx + 50 - 33}, {L.y('mk_opts')})">
#             {_small_pill(66, L.h('mk_opts'), not uses_mk, BLUE, "Mk = 1.0")}
#         </g>
        
#         {_merge_point(cx, L.bottom('mk_opts') + 15)}
        
#         {_varrow(cx, L.bottom('mk_opts') + 19 + GAP, L.bottom('mk_opts') + 38)}
#         <text x="{cx + 12}" y="{L.bottom('mk_opts') + 48}" fill="{BLUE}" font-size="8">-> K calc</text>
#     </g>
#     '''
    
#     # ZOOM-2
#     L2 = _Layout()
#     L2.add('start', 30, 46)
#     L2.add('diamond', L2.bottom('start') + 25 + DIAMOND_R, 0)
#     L2.add('pills', L2.y('diamond') + DIAMOND_R + 25, 24)
#     L2.add('result', L2.bottom('pills') + 40, 90)
#     L2.add('mk_diamond', L2.bottom('result') + 35 + DIAMOND_R_SM, 0)
#     L2.add('mk_opts', L2.y('mk_diamond') + DIAMOND_R_SM + 35, 55)
    
#     zoom2 = f'''
#     <g class="zoom-2">
#         <g transform="translate(0, {L2.y('start')})">
#             {_process_box(BOX_W, L2.h('start'), BLUE, "Where is the crack?", "Position on pipe geometry")}
#         </g>
        
#         {_varrow(cx, L2.bottom('start') + GAP, L2.y('diamond') - DIAMOND_R - ARROW_MARGIN)}
        
#         <g transform="translate({cx}, {L2.y('diamond')})">
#             {_diamond(AMBER, "Location?")}
#         </g>
        
#         <line x1="{cx}" y1="{L2.y('diamond') + DIAMOND_R + GAP}" x2="{cx}" y2="{L2.y('pills') - 5}" 
#               stroke="#94a3b8" stroke-width="1.5"/>
        
#         <g transform="translate(10, {L2.y('pills')})">
#             {_loc_pills_row(crack_loc, BLUE)}
#         </g>
        
#         <circle cx="{cx}" cy="{L2.bottom('pills') + 8}" r="4" fill="{BLUE}"/>
        
#         {_varrow(cx, L2.bottom('pills') + 12 + GAP, L2.y('result') - ARROW_MARGIN)}
        
#         <g transform="translate(10, {L2.y('result')})">
#             {_formula_result_box(BOX_W - 20, L2.h('result'), formula, annex, desc, is_cyl)}
#         </g>
        
#         {_varrow(cx, L2.bottom('result') + GAP, L2.y('mk_diamond') - DIAMOND_R_SM - ARROW_MARGIN)}
        
#         <g transform="translate({cx}, {L2.y('mk_diamond')})">
#             {_diamond_small(AMBER, "Surface flaw?")}
#         </g>
        
#         {_split_v_sm(cx, L2.y('mk_diamond') + DIAMOND_R_SM + GAP, 55, L2.y('mk_opts') - ARROW_MARGIN)}
        
#         <g transform="translate({cx - 55 - 40}, {L2.y('mk_opts')})">
#             {_mk_box(80, L2.h('mk_opts'), uses_mk, BLUE, "Mk calc",
#                     "Weld toe effect", "Stress concentration", "Mk = f(a/B, L/B)")}
#         </g>
        
#         <g transform="translate({cx + 55 - 40}, {L2.y('mk_opts')})">
#             {_mk_box(80, L2.h('mk_opts'), not uses_mk, BLUE, "Mk = 1.0",
#                     "No weld effect", "Embedded or remote", "No magnification")}
#         </g>
        
#         {_merge_point(cx, L2.bottom('mk_opts') + 15)}
        
#         {_varrow(cx, L2.bottom('mk_opts') + 19 + GAP, L2.bottom('mk_opts') + 38)}
#         <text x="{cx + 12}" y="{L2.bottom('mk_opts') + 48}" fill="{BLUE}" font-size="8">-> K calculation</text>
#     </g>
#     '''
    
#     return f'''
#     <g transform="translate({x}, {y})">
#         <text fill="{BLUE}" font-size="11" font-weight="700">② CRACK LOCATION</text>
#         <text y="14" fill="#94a3b8" font-size="8">Determines stress intensity equations</text>
#         {zoom1}
#         {zoom2}
#     </g>
#     '''


# # ==============================================================================
# # COLUMN 3: ENVIRONMENT
# # ==============================================================================

# def _environment_column(x: int, y: int, env: str, cp: str, in_weld: bool,
#                         is_marine: bool, paris: Dict[str, Any]) -> str:
#     """Environment decision column."""
    
#     severity = paris.get('severity', 'medium')
#     sev_color = {'low': GREEN, 'medium': AMBER, 'high': RED}.get(severity, AMBER)
#     m1 = paris.get('m1', 3.0)
#     m2 = paris.get('m2', 3.0)
#     dk_th = paris.get('dk_th', 0)
    
#     is_free = 'FREE' in str(cp).upper()
#     is_850 = '850' in str(cp) and '1100' not in str(cp)
#     is_1100 = '1100' in str(cp)
    
#     cx = BOX_W // 2
    
#     # Layout
#     L = _Layout()
#     L.add('start', 30, 46)
#     L.add('diamond', L.bottom('start') + 25 + DIAMOND_R, 0)
#     L.add('options', L.y('diamond') + DIAMOND_R + 30, 34)
#     L.add('cp_diamond', L.bottom('options') + 35 + DIAMOND_R_SM, 0)
#     L.add('cp_pills', L.y('cp_diamond') + DIAMOND_R_SM + 25, 20)
#     L.add('weld_diamond', L.bottom('cp_pills') + 30 + DIAMOND_R_SM, 0)
#     L.add('weld_opts', L.y('weld_diamond') + DIAMOND_R_SM + 25, 22)
#     L.add('paris', L.bottom('weld_opts') + 45, 60)
    
#     # Build AIR path (skip CP and Weld decisions)
#     air_path = f'''
#     <path d="M{cx - 50},{L.bottom('options') + 5} 
#              L{cx - 50},{L.y('paris') - 15}
#              L{cx},{L.y('paris') - 15}
#              L{cx},{L.y('paris') + 5}"
#           fill="none" stroke="{'#cbd5e1' if is_marine else CYAN}" 
#           stroke-width="{'1.5' if is_marine else '2'}" 
#           stroke-dasharray="{'4,3' if is_marine else 'none'}"/>
#     '''
    
#     # Build MARINE path with ALL connections
#     marine_path = ''
#     if is_marine:
#         marine_path = f'''
#         <!-- MARINE -> CP Diamond -->
#         {_varrow(cx + 50, L.bottom('options') + GAP, L.y('cp_diamond') - DIAMOND_R_SM - ARROW_MARGIN)}
        
#         <g transform="translate({cx + 50}, {L.y('cp_diamond')})">
#             {_diamond_small(AMBER, "CP?")}
#         </g>
        
#         <!-- CP Diamond -> Pills (line, no arrow) -->
#         <line x1="{cx + 50}" y1="{L.y('cp_diamond') + DIAMOND_R_SM + GAP}" 
#               x2="{cx + 50}" y2="{L.y('cp_pills') - 5}" 
#               stroke="#94a3b8" stroke-width="1.5"/>
        
#         <!-- CP Pills -->
#         <g transform="translate({cx + 50 - 52}, {L.y('cp_pills')})">
#             {_cp_pills_row(is_free, is_850, is_1100, CYAN)}
#         </g>
        
#         <!-- Merge point after CP -->
#         <circle cx="{cx + 50}" cy="{L.bottom('cp_pills') + 8}" r="3" fill="{CYAN}"/>
        
#         <!-- CP merge -> Weld Diamond -->
#         {_varrow(cx + 50, L.bottom('cp_pills') + 11 + GAP, L.y('weld_diamond') - DIAMOND_R_SM - ARROW_MARGIN)}
        
#         <g transform="translate({cx + 50}, {L.y('weld_diamond')})">
#             {_diamond_small(PURPLE, "Weld?")}
#         </g>
        
#         <!-- Weld Diamond -> YES/NO split -->
#         {_split_v_sm(cx + 50, L.y('weld_diamond') + DIAMOND_R_SM + GAP, 23, L.y('weld_opts') - ARROW_MARGIN)}
        
#         <!-- YES/NO Pills -->
#         <g transform="translate({cx + 50 - 23 - 19}, {L.y('weld_opts')})">
#             {_yn_pill(0, "YES", in_weld, PURPLE)}
#         </g>
#         <g transform="translate({cx + 50 + 23 - 19}, {L.y('weld_opts')})">
#             {_yn_pill(0, "NO", not in_weld, PURPLE)}
#         </g>
        
#         <!-- Merge from YES/NO -->
#         <line x1="{cx + 50 - 23}" y1="{L.bottom('weld_opts') + 5}" 
#               x2="{cx + 50 - 23}" y2="{L.bottom('weld_opts') + 12}" stroke="#94a3b8" stroke-width="1.5"/>
#         <line x1="{cx + 50 + 23}" y1="{L.bottom('weld_opts') + 5}" 
#               x2="{cx + 50 + 23}" y2="{L.bottom('weld_opts') + 12}" stroke="#94a3b8" stroke-width="1.5"/>
#         <line x1="{cx + 50 - 23}" y1="{L.bottom('weld_opts') + 12}" 
#               x2="{cx + 50 + 23}" y2="{L.bottom('weld_opts') + 12}" stroke="#94a3b8" stroke-width="1.5"/>
#         <circle cx="{cx + 50}" cy="{L.bottom('weld_opts') + 12}" r="3" fill="{CYAN}"/>
        
#         <!-- MARINE path to Paris -->
#         <path d="M{cx + 50},{L.bottom('weld_opts') + 15} 
#                  L{cx + 50},{L.y('paris') - 15}
#                  L{cx},{L.y('paris') - 15}
#                  L{cx},{L.y('paris') + 5}"
#               fill="none" stroke="{CYAN}" stroke-width="2"/>
#         '''
    
#     zoom1 = f'''
#     <g class="zoom-1-only">
#         <g transform="translate(0, {L.y('start')})">
#             {_process_box(BOX_W, L.h('start'), CYAN, "Operating environment?", "Corrosion affects fatigue life")}
#         </g>
        
#         {_varrow(cx, L.bottom('start') + GAP, L.y('diamond') - DIAMOND_R - ARROW_MARGIN)}
        
#         <g transform="translate({cx}, {L.y('diamond')})">
#             {_diamond(AMBER, "Environment?")}
#         </g>
        
#         {_split_v(cx, L.y('diamond') + DIAMOND_R + GAP, 50, L.y('options') - ARROW_MARGIN)}
        
#         <g transform="translate({cx - 50 - 33}, {L.y('options')})">
#             {_option_pill(66, L.h('options'), not is_marine, CYAN, "AIR", "")}
#         </g>
        
#         <g transform="translate({cx + 50 - 33}, {L.y('options')})">
#             {_option_pill(66, L.h('options'), is_marine, CYAN, "MARINE", "")}
#         </g>
        
#         {air_path}
#         {marine_path}
        
#         <!-- Merge point before Paris -->
#         <circle cx="{cx}" cy="{L.y('paris') + 5}" r="4" fill="{CYAN}"/>
        
#         <g transform="translate(10, {L.y('paris') + 10})">
#             {_paris_compact(BOX_W - 20, L.h('paris'), sev_color, severity, m1, m2, dk_th)}
#         </g>
        
#         {_varrow(cx, L.y('paris') + 10 + L.h('paris') + GAP, L.y('paris') + 10 + L.h('paris') + 22)}
#         <text x="{cx + 12}" y="{L.y('paris') + 10 + L.h('paris') + 32}" fill="{CYAN}" font-size="8">-> da/dN</text>
#     </g>
#     '''
    
#     # ZOOM-2 Layout
#     L2 = _Layout()
#     L2.add('start', 30, 46)
#     L2.add('diamond', L2.bottom('start') + 25 + DIAMOND_R, 0)
#     L2.add('options', L2.y('diamond') + DIAMOND_R + 30, 50)
#     L2.add('cp_diamond', L2.bottom('options') + 40 + DIAMOND_R_SM, 0)
#     L2.add('cp_pills', L2.y('cp_diamond') + DIAMOND_R_SM + 28, 36)
#     L2.add('weld_diamond', L2.bottom('cp_pills') + 35 + DIAMOND_R_SM, 0)
#     L2.add('weld_opts', L2.y('weld_diamond') + DIAMOND_R_SM + 28, 34)
#     L2.add('paris', L2.bottom('weld_opts') + 50, 115)
    
#     # ZOOM-2 AIR path
#     z2_air_path = f'''
#     <path d="M{cx - 50},{L2.bottom('options') + 5} 
#              L{cx - 50},{L2.y('paris') - 15}
#              L{cx},{L2.y('paris') - 15}
#              L{cx},{L2.y('paris') + 5}"
#           fill="none" stroke="{'#cbd5e1' if is_marine else CYAN}" 
#           stroke-width="{'1.5' if is_marine else '2'}" 
#           stroke-dasharray="{'4,3' if is_marine else 'none'}"/>
#     '''
    
#     # ZOOM-2 MARINE path with expanded components
#     z2_marine_path = ''
#     if is_marine:
#         z2_marine_path = f'''
#         {_varrow(cx + 50, L2.bottom('options') + GAP, L2.y('cp_diamond') - DIAMOND_R_SM - ARROW_MARGIN)}
        
#         <g transform="translate({cx + 50}, {L2.y('cp_diamond')})">
#             {_diamond_small(AMBER, "CP level?")}
#         </g>
        
#         <line x1="{cx + 50}" y1="{L2.y('cp_diamond') + DIAMOND_R_SM + GAP}" 
#               x2="{cx + 50}" y2="{L2.y('cp_pills') - 5}" 
#               stroke="#94a3b8" stroke-width="1.5"/>
        
#         <!-- CP Pills expanded -->
#         <g transform="translate({cx + 50 - 57}, {L2.y('cp_pills')})">
#             {_cp_expanded(0, "FREE", is_free, CYAN, "No protect", "Fastest")}
#             {_cp_expanded(38, "-850", is_850, CYAN, "Standard", "Normal")}
#             {_cp_expanded(76, "-1100", is_1100, CYAN, "Over-prot", "H₂ risk")}
#         </g>
        
#         <circle cx="{cx + 50}" cy="{L2.bottom('cp_pills') + 8}" r="3" fill="{CYAN}"/>
        
#         {_varrow(cx + 50, L2.bottom('cp_pills') + 11 + GAP, L2.y('weld_diamond') - DIAMOND_R_SM - ARROW_MARGIN)}
        
#         <g transform="translate({cx + 50}, {L2.y('weld_diamond')})">
#             {_diamond_small(PURPLE, "In weld?")}
#         </g>
        
#         {_split_v_sm(cx + 50, L2.y('weld_diamond') + DIAMOND_R_SM + GAP, 25, L2.y('weld_opts') - ARROW_MARGIN)}
        
#         <g transform="translate({cx + 50 - 25 - 21}, {L2.y('weld_opts')})">
#             {_yn_expanded(0, "YES", in_weld, PURPLE, "Weld metal")}
#         </g>
#         <g transform="translate({cx + 50 + 25 - 21}, {L2.y('weld_opts')})">
#             {_yn_expanded(0, "NO", not in_weld, PURPLE, "Parent")}
#         </g>
        
#         <line x1="{cx + 50 - 25}" y1="{L2.bottom('weld_opts') + 5}" 
#               x2="{cx + 50 - 25}" y2="{L2.bottom('weld_opts') + 15}" stroke="#94a3b8" stroke-width="1.5"/>
#         <line x1="{cx + 50 + 25}" y1="{L2.bottom('weld_opts') + 5}" 
#               x2="{cx + 50 + 25}" y2="{L2.bottom('weld_opts') + 15}" stroke="#94a3b8" stroke-width="1.5"/>
#         <line x1="{cx + 50 - 25}" y1="{L2.bottom('weld_opts') + 15}" 
#               x2="{cx + 50 + 25}" y2="{L2.bottom('weld_opts') + 15}" stroke="#94a3b8" stroke-width="1.5"/>
#         <circle cx="{cx + 50}" cy="{L2.bottom('weld_opts') + 15}" r="3" fill="{CYAN}"/>
        
#         <path d="M{cx + 50},{L2.bottom('weld_opts') + 18} 
#                  L{cx + 50},{L2.y('paris') - 15}
#                  L{cx},{L2.y('paris') - 15}
#                  L{cx},{L2.y('paris') + 5}"
#               fill="none" stroke="{CYAN}" stroke-width="2"/>
#         '''
    
#     zoom2 = f'''
#     <g class="zoom-2">
#         <g transform="translate(0, {L2.y('start')})">
#             {_process_box(BOX_W, L2.h('start'), CYAN, "Operating environment?", "Corrosion affects fatigue life")}
#         </g>
        
#         {_varrow(cx, L2.bottom('start') + GAP, L2.y('diamond') - DIAMOND_R - ARROW_MARGIN)}
        
#         <g transform="translate({cx}, {L2.y('diamond')})">
#             {_diamond(AMBER, "Environment?")}
#         </g>
        
#         {_split_v(cx, L2.y('diamond') + DIAMOND_R + GAP, 50, L2.y('options') - ARROW_MARGIN)}
        
#         <g transform="translate({cx - 50 - 38}, {L2.y('options')})">
#             {_option_expanded(76, L2.h('options'), not is_marine, CYAN, "AIR",
#                              "Dry/Indoor", "Standard fatigue", "No corrosion")}
#         </g>
        
#         <g transform="translate({cx + 50 - 38}, {L2.y('options')})">
#             {_option_expanded(76, L2.h('options'), is_marine, CYAN, "MARINE",
#                              "Seawater", "Corrosion fatigue", "Faster growth")}
#         </g>
        
#         {z2_air_path}
#         {z2_marine_path}
        
#         <circle cx="{cx}" cy="{L2.y('paris') + 5}" r="4" fill="{CYAN}"/>
        
#         <g transform="translate(5, {L2.y('paris') + 10})">
#             {_paris_expanded(BOX_W - 10, L2.h('paris'), sev_color, severity, m1, m2, dk_th)}
#         </g>
        
#         {_varrow(cx, L2.y('paris') + 10 + L2.h('paris') + GAP, L2.y('paris') + 10 + L2.h('paris') + 22)}
#         <text x="{cx + 12}" y="{L2.y('paris') + 10 + L2.h('paris') + 32}" fill="{CYAN}" font-size="8">-> crack growth</text>
#     </g>
#     '''
    
#     return f'''
#     <g transform="translate({x}, {y})">
#         <text fill="{CYAN}" font-size="11" font-weight="700">③ ENVIRONMENT</text>
#         <text y="14" fill="#94a3b8" font-size="8">Determines crack growth rate</text>
#         {zoom1}
#         {zoom2}
#     </g>
#     '''


# # ==============================================================================
# # INPUT VALUES ROW
# # ==============================================================================

# def _input_values_row(x: int, y: int, od_mm: float, wt_mm: float,
#                       init_a: float, init_2c: float, a_over_B: float,
#                       data: Dict) -> str:
#     """Bottom row with input values."""
    
#     cycles = data.get('cycles', '--')
#     bins = data.get('bins', '--')
#     ab_color = RED if a_over_B > 0.5 else AMBER if a_over_B > 0.3 else GREEN
    
#     return f'''
#     <g transform="translate({x}, {y})" class="input-values">
#         <!-- ZOOM-1: Compact -->
#         <g class="zoom-1-only">
#             <g>{_input_compact(165, 55, BLUE, "GEOMETRY", f"OD={od_mm:.1f}  WT={wt_mm:.2f}mm", f"a/B = {a_over_B:.3f}", ab_color)}</g>
#             <g transform="translate(185, 0)">{_input_compact(165, 55, PURPLE, "INITIAL CRACK", f"a={init_a:.2f}  2c={init_2c:.2f}mm", "", None)}</g>
#             <g transform="translate(370, 0)">{_input_compact(165, 55, AMBER, "LOADING", f"{cycles} cyc/yr  {bins} bins", "", None)}</g>
            
#             <text x="275" y="75" fill="#64748b" font-size="9" text-anchor="middle">All inputs -> K calculation</text>
#         </g>
        
#         <!-- ZOOM-2: Expanded with explanations -->
#         <g class="zoom-2">
#             <g>{_geometry_expanded(165, 85, od_mm, wt_mm, a_over_B, ab_color)}</g>
#             <g transform="translate(185, 0)">{_crack_expanded(165, 85, init_a, init_2c)}</g>
#             <g transform="translate(370, 0)">{_loading_expanded(165, 85, cycles, bins)}</g>
            
#             <text x="275" y="105" fill="#64748b" font-size="9" text-anchor="middle">Combined in stress intensity factor K</text>
#         </g>
#     </g>
#     '''


# # ==============================================================================
# # HISTOGRAM SECTION
# # ==============================================================================

# def _histogram_section(x: int, y: int, data: Dict) -> str:
#     """Rainflow histogram visualization section."""
    
#     # Get histogram data or use sample
#     histogram = data.get('histogram', None)
#     bins = data.get('bins', 8)
    
#     # Sample data if none provided
#     if histogram is None:
#         histogram = [
#             {'range': '0-50', 'cycles': 15000, 'pct': 35},
#             {'range': '50-100', 'cycles': 12000, 'pct': 28},
#             {'range': '100-150', 'cycles': 8000, 'pct': 19},
#             {'range': '150-200', 'cycles': 4000, 'pct': 9},
#             {'range': '200-250', 'cycles': 2000, 'pct': 5},
#             {'range': '250-300', 'cycles': 1000, 'pct': 2},
#             {'range': '300-350', 'cycles': 500, 'pct': 1},
#             {'range': '>350', 'cycles': 200, 'pct': 0.5},
#         ]
    
#     # Build histogram bars
#     max_pct = max(h.get('pct', 1) for h in histogram) if histogram else 35
#     bar_width = 50
#     bar_gap = 8
#     max_bar_h = 80
    
#     bars_svg = ''
#     labels_svg = ''
#     for i, h in enumerate(histogram[:8]):  # Max 8 bins
#         pct = h.get('pct', 0)
#         bar_h = (pct / max_pct) * max_bar_h if max_pct > 0 else 0
#         bx = 30 + i * (bar_width + bar_gap)
#         by = 100 - bar_h
        
#         # Gradient opacity based on stress range (higher = more intense)
#         opacity = 0.3 + (i / 8) * 0.5
        
#         bars_svg += f'''
#         <rect x="{bx}" y="{by}" width="{bar_width}" height="{bar_h}" 
#               rx="3" fill="{AMBER}" fill-opacity="{opacity:.2f}"/>
#         <text x="{bx + bar_width//2}" y="{by - 5}" fill="#64748b" font-size="7" 
#               text-anchor="middle">{pct:.0f}%</text>
#         '''
        
#         labels_svg += f'''
#         <text x="{bx + bar_width//2}" y="115" fill="#94a3b8" font-size="6" 
#               text-anchor="middle" transform="rotate(-45, {bx + bar_width//2}, 115)">{h.get('range', '')}</text>
#         '''
    
#     return f'''
#     <g transform="translate({x}, {y})" class="histogram-section">
#         <!-- Section Header -->
#         <text fill="#475569" font-size="11" font-weight="700">STRESS HISTOGRAM</text>
#         <text y="14" fill="#94a3b8" font-size="8">Rainflow cycle counting distribution</text>
        
#         <g transform="translate(0, 30)">
#             <!-- Y Axis -->
#             <line x1="25" y1="0" x2="25" y2="100" stroke="#e2e8f0" stroke-width="1"/>
#             <text x="5" y="10" fill="#94a3b8" font-size="7">% of</text>
#             <text x="5" y="20" fill="#94a3b8" font-size="7">cycles</text>
            
#             <!-- Bars -->
#             {bars_svg}
            
#             <!-- X Axis -->
#             <line x1="25" y1="100" x2="500" y2="100" stroke="#e2e8f0" stroke-width="1"/>
            
#             <!-- Labels -->
#             {labels_svg}
            
#             <text x="275" y="145" fill="#64748b" font-size="9" text-anchor="middle">Stress Range Δσ (MPa)</text>
            
#             <!-- Legend box -->
#             <g transform="translate(520, 20)">
#                 <rect width="100" height="80" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>
#                 <text x="10" y="18" fill="#475569" font-size="8" font-weight="600">Summary</text>
#                 <text x="10" y="35" fill="#64748b" font-size="7">Total bins: {len(histogram)}</text>
#                 <text x="10" y="50" fill="#64748b" font-size="7">Distribution: Weibull</text>
#                 <text x="10" y="65" fill="{AMBER}" font-size="7" font-weight="600">Higher Δσ -> more damage</text>
#             </g>
#         </g>
#     </g>
#     '''


# # ==============================================================================
# # LAYOUT HELPER CLASS
# # ==============================================================================

# class _Layout:
#     """Helper for tracking element positions."""
    
#     def __init__(self):
#         self._items = {}
    
#     def add(self, name: str, y: int, h: int):
#         """Add element with y position and height."""
#         self._items[name] = {'y': y, 'h': h}
    
#     def y(self, name: str) -> int:
#         """Get element top Y."""
#         return self._items[name]['y']
    
#     def h(self, name: str) -> int:
#         """Get element height."""
#         return self._items[name]['h']
    
#     def bottom(self, name: str) -> int:
#         """Get element bottom Y."""
#         item = self._items[name]
#         return item['y'] + item['h']


# # ==============================================================================
# # ARROW HELPERS - ROBUST WITH MARGINS
# # ==============================================================================

# def _varrow(x: int, y1: int, y2: int) -> str:
#     """Vertical arrow with proper margin for arrowhead."""
#     if y2 <= y1:
#         return ''
#     return f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#arr)"/>'


# def _split_v(cx: int, y1: int, spread: int, y2: int) -> str:
#     """Split down from center to two points with corner margin."""
#     mid = y1 + 15  # Fixed corner position
#     return f'''
#     <path d="M{cx},{y1} L{cx},{mid} L{cx - spread},{mid} L{cx - spread},{y2}"
#           fill="none" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#arr)"/>
#     <path d="M{cx},{mid} L{cx + spread},{mid} L{cx + spread},{y2}"
#           fill="none" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#arr)"/>
#     '''


# def _split_v_sm(cx: int, y1: int, spread: int, y2: int) -> str:
#     """Smaller split for sub-decisions."""
#     mid = y1 + 12
#     return f'''
#     <path d="M{cx},{y1} L{cx},{mid} L{cx - spread},{mid} L{cx - spread},{y2}"
#           fill="none" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#arr)"/>
#     <path d="M{cx},{mid} L{cx + spread},{mid} L{cx + spread},{y2}"
#           fill="none" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#arr)"/>
#     '''


# def _merge_v(cx: int, y1: int, spread: int, y2: int) -> str:
#     """Merge from two points to center."""
#     mid = y1 + (y2 - y1) // 2
#     return f'''
#     <path d="M{cx - spread},{y1} L{cx - spread},{mid} L{cx},{mid}"
#           fill="none" stroke="#94a3b8" stroke-width="1.5"/>
#     <path d="M{cx + spread},{y1} L{cx + spread},{mid} L{cx},{mid}"
#           fill="none" stroke="#94a3b8" stroke-width="1.5"/>
#     <circle cx="{cx}" cy="{mid}" r="3" fill="#94a3b8"/>
#     <line x1="{cx}" y1="{mid + 3}" x2="{cx}" y2="{y2}" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#arr)"/>
#     '''


# def _merge_point(cx: int, y: int) -> str:
#     """Simple merge point circle."""
#     return f'<circle cx="{cx}" cy="{y}" r="3" fill="#94a3b8"/>'


# # ==============================================================================
# # BASIC COMPONENTS
# # ==============================================================================

# def _process_box(w: int, h: int, color: str, title: str, sub: str) -> str:
#     return f'''<rect width="{w}" height="{h}" rx="10" fill="{color}08" stroke="{color}" stroke-width="1.5"/>
#     <text x="{w//2}" y="{h//2-4}" fill="{color}" font-size="10" text-anchor="middle" font-weight="600">{title}</text>
#     <text x="{w//2}" y="{h//2+10}" fill="#64748b" font-size="8" text-anchor="middle">{sub}</text>'''


# def _diamond(color: str, text: str) -> str:
#     r = DIAMOND_R
#     return f'''<g transform="rotate(45)"><rect x="{-r}" y="{-r}" width="{r*2}" height="{r*2}" rx="6" fill="#fef3c7" stroke="{color}" stroke-width="1.5"/></g>
#     <text y="4" fill="#92400e" font-size="8" text-anchor="middle" font-weight="600">{text}</text>'''


# def _diamond_small(color: str, text: str) -> str:
#     r = DIAMOND_R_SM
#     return f'''<g transform="rotate(45)"><rect x="{-r}" y="{-r}" width="{r*2}" height="{r*2}" rx="4" fill="#fef3c7" stroke="{color}" stroke-width="1.5"/></g>
#     <text y="3" fill="#92400e" font-size="7" text-anchor="middle" font-weight="600">{text}</text>'''


# def _option_pill(w: int, h: int, sel: bool, color: str, title: str, sub: str) -> str:
#     fill = f'{color}15' if sel else '#f8fafc'
#     stroke = color if sel else '#e2e8f0'
#     txt = color if sel else '#64748b'
#     chk = f'<circle cx="{w-10}" cy="10" r="5" fill="{color}"/><text x="{w-10}" y="13" fill="white" font-size="6" text-anchor="middle">OK</text>' if sel else ''
#     sub_el = f'<text x="{w//2}" y="{h-7}" fill="#94a3b8" font-size="7" text-anchor="middle">{sub}</text>' if sub else ''
#     return f'''<rect width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{'2' if sel else '1'}"/>
#     <text x="{w//2}" y="{14 if sub else h//2+4}" fill="{txt}" font-size="9" text-anchor="middle" font-weight="{'600' if sel else '400'}">{title}</text>{sub_el}{chk}'''


# def _loc_pills_row(crack_loc: str, color: str) -> str:
#     """Row of 5 location pills."""
#     locs = ['EXT', 'INT', 'EMB', 'PLT', 'EPL']
#     pills = ''
#     for i, loc in enumerate(locs):
#         sel = crack_loc == loc
#         fill = f'{color}18' if sel else '#f8fafc'
#         stroke = color if sel else '#e2e8f0'
#         txt = color if sel else '#94a3b8'
#         pills += f'''<g transform="translate({i * 40}, 0)">
#             <rect width="36" height="24" rx="4" fill="{fill}" stroke="{stroke}" stroke-width="{'2' if sel else '1'}"/>
#             <text x="18" y="16" fill="{txt}" font-size="8" text-anchor="middle" font-weight="{'600' if sel else '400'}">{loc}</text>
#         </g>'''
#     return pills


# def _cp_pills_row(is_free: bool, is_850: bool, is_1100: bool, color: str) -> str:
#     """CP level pills with extra padding."""
#     pills = ''
#     for i, (txt, sel) in enumerate([('FREE', is_free), ('-850', is_850), ('-1100', is_1100)]):
#         fill = f'{color}18' if sel else '#f8fafc'
#         stroke = color if sel else '#e2e8f0'
#         tc = color if sel else '#94a3b8'
#         pills += f'''<g transform="translate({i * 36}, 0)">
#             <rect width="32" height="20" rx="4" fill="{fill}" stroke="{stroke}" stroke-width="{'1.5' if sel else '1'}"/>
#             <text x="16" y="13" fill="{tc}" font-size="7" text-anchor="middle" font-weight="{'600' if sel else '400'}">{txt}</text>
#         </g>'''
#     return pills


# def _small_pill(w: int, h: int, sel: bool, color: str, text: str) -> str:
#     fill = f'{color}12' if sel else '#f8fafc'
#     stroke = color if sel else '#e2e8f0'
#     txt = color if sel else '#94a3b8'
#     chk = f'<circle cx="{w-8}" cy="{h//2}" r="5" fill="{color}"/><text x="{w-8}" y="{h//2+3}" fill="white" font-size="6" text-anchor="middle">OK</text>' if sel else ''
#     return f'''<rect width="{w}" height="{h}" rx="5" fill="{fill}" stroke="{stroke}" stroke-width="{'2' if sel else '1'}"/>
#     <text x="{w//2-4}" y="{h//2+4}" fill="{txt}" font-size="8" text-anchor="middle" font-weight="{'600' if sel else '400'}">{text}</text>{chk}'''


# def _yn_pill(x: int, text: str, sel: bool, color: str) -> str:
#     fill = f'{color}18' if sel else '#f8fafc'
#     stroke = color if sel else '#e2e8f0'
#     txt = color if sel else '#94a3b8'
#     return f'''<g transform="translate({x}, 0)">
#         <rect width="38" height="22" rx="5" fill="{fill}" stroke="{stroke}" stroke-width="{'1.5' if sel else '1'}"/>
#         <text x="19" y="14" fill="{txt}" font-size="8" text-anchor="middle" font-weight="{'600' if sel else '400'}">{text}</text>
#     </g>'''


# def _result_box(w: int, h: int, color: str, title: str, sub: str) -> str:
#     return f'''<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="2" filter="url(#sh)"/>
#     <rect width="{w}" height="20" rx="8" fill="{color}"/>
#     <text x="{w//2}" y="14" fill="white" font-size="9" text-anchor="middle" font-weight="600">{title}</text>
#     <text x="{w//2}" y="36" fill="#334155" font-size="8" text-anchor="middle">{sub}</text>'''


# def _output_box(w: int, h: int, color: str, title: str) -> str:
#     return f'''<rect width="{w}" height="{h}" rx="8" fill="{color}12" stroke="{color}" stroke-width="1.5"/>
#     <text x="{w//2}" y="{h//2+5}" fill="{color}" font-size="12" text-anchor="middle" font-weight="700">{title}</text>'''


# def _paris_compact(w: int, h: int, color: str, sev: str, m1: float, m2: float, dk: float) -> str:
#     st = {'low': '🟢 SLOW', 'medium': '🟡 MODERATE', 'high': '🔴 FAST'}.get(sev, '🟡')
#     return f'''<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="2" filter="url(#sh)"/>
#     <rect width="{w}" height="18" rx="8" fill="{color}"/>
#     <text x="{w//2}" y="13" fill="white" font-size="8" text-anchor="middle" font-weight="600">PARIS LAW</text>
#     <text x="15" y="35" fill="#334155" font-size="9" font-weight="600">m₁={m1:.2f}</text>
#     <text x="{w//2}" y="35" fill="#334155" font-size="9" text-anchor="middle" font-weight="600">m₂={m2:.2f}</text>
#     <text x="{w-15}" y="35" fill="#334155" font-size="9" text-anchor="end" font-weight="600">ΔKth={dk}</text>
#     <text x="{w//2}" y="52" fill="{color}" font-size="9" text-anchor="middle" font-weight="600">{st} growth</text>'''


# def _input_compact(w: int, h: int, color: str, title: str, l1: str, l2: str, l2c) -> str:
#     c = l2c if l2c else '#64748b'
#     l2_el = f'<text x="10" y="45" fill="{c}" font-size="9" font-weight="600">{l2}</text>' if l2 else ''
#     return f'''<rect width="{w}" height="{h}" rx="6" fill="white" stroke="{color}" stroke-width="1.5" filter="url(#sh)"/>
#     <rect width="{w}" height="18" rx="6" fill="{color}"/>
#     <text x="{w//2}" y="12" fill="white" font-size="8" text-anchor="middle" font-weight="600">{title}</text>
#     <text x="10" y="33" fill="#64748b" font-size="8">{l1}</text>{l2_el}'''


# # ==============================================================================
# # EXPANDED COMPONENTS (zoom-2)
# # ==============================================================================

# def _option_expanded(w: int, h: int, sel: bool, color: str, title: str, l1: str, l2: str, l3: str) -> str:
#     fill = f'{color}12' if sel else '#f8fafc'
#     stroke = color if sel else '#e2e8f0'
#     txt = color if sel else '#64748b'
#     chk = f'<circle cx="{w-8}" cy="8" r="5" fill="{color}"/><text x="{w-8}" y="11" fill="white" font-size="5" text-anchor="middle">OK</text>' if sel else ''
#     return f'''<rect width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{'2' if sel else '1'}"/>
#     <text x="{w//2}" y="13" fill="{txt}" font-size="9" text-anchor="middle" font-weight="600">{title}</text>
#     <text x="{w//2}" y="26" fill="#64748b" font-size="7" text-anchor="middle">{l1}</text>
#     <text x="{w//2}" y="38" fill="#94a3b8" font-size="6" text-anchor="middle">{l2}</text>
#     <text x="{w//2}" y="49" fill="#94a3b8" font-size="6" text-anchor="middle">{l3}</text>{chk}'''


# def _material_result_box(w: int, h: int, is_pp: bool, sy: float, su: float) -> str:
#     typ = "PP (Pipe-Pipe)" if is_pp else "PF (Pipe-Flange)"
#     bar_w = max(10, int((w - 40) * sy / su)) if su > 0 else 50
#     return f'''<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{PURPLE}" stroke-width="2" filter="url(#sh)"/>
#     <rect width="{w}" height="22" rx="8" fill="{PURPLE}"/>
#     <text x="{w//2}" y="15" fill="white" font-size="9" text-anchor="middle" font-weight="600">{typ} Material Properties</text>
    
#     <rect x="15" y="32" width="{w-30}" height="8" rx="2" fill="#e2e8f0"/>
#     <rect x="15" y="32" width="{bar_w}" height="8" rx="2" fill="{GREEN}"/>
#     <text x="15" y="52" fill="{GREEN}" font-size="8" font-weight="600">σy = {sy:.0f} MPa</text>
#     <text x="{w-15}" y="52" fill="{AMBER}" font-size="8" text-anchor="end" font-weight="600">σu = {su:.0f} MPa</text>
    
#     <line x1="15" y1="60" x2="{w-15}" y2="60" stroke="#e2e8f0" stroke-width="1"/>
#     <text x="15" y="75" fill="#64748b" font-size="7">σy = Yield strength (elastic limit)</text>
#     <text x="15" y="87" fill="#64748b" font-size="7">σu = Ultimate strength (failure)</text>'''


# def _lr_max_box(w: int, h: int, lr: float, sy: float, su: float) -> str:
#     return f'''<rect width="{w}" height="{h}" rx="8" fill="{GREEN}10" stroke="{GREEN}" stroke-width="1.5"/>
#     <text x="{w//2}" y="20" fill="{GREEN}" font-size="14" text-anchor="middle" font-weight="700">Lr_max = {lr:.4f}</text>
    
#     <text x="{w//2}" y="38" fill="#64748b" font-size="9" text-anchor="middle">Formula: Lr_max = (σy + σu) / (2 × σy)</text>
#     <text x="{w//2}" y="52" fill="#94a3b8" font-size="8" text-anchor="middle">= ({sy:.0f} + {su:.0f}) / (2 × {sy:.0f})</text>
    
#     <line x1="15" y1="60" x2="{w-15}" y2="60" stroke="#e2e8f0" stroke-width="1"/>
#     <text x="{w//2}" y="73" fill="#64748b" font-size="7" text-anchor="middle">Maximum load ratio on FAD curve</text>
#     <text x="{w//2}" y="83" fill="{RED}" font-size="7" text-anchor="middle">If Lr exceeds this -> plastic collapse failure</text>'''


# def _formula_result_box(w: int, h: int, formula: str, annex: str, desc: str, is_cyl: bool) -> str:
#     k_hint = "K = Yσ√(πa) × geometry factors" if is_cyl else "K = Yσ√(πa) (flat plate)"
#     return f'''<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{BLUE}" stroke-width="2" filter="url(#sh)"/>
#     <rect width="{w}" height="22" rx="8" fill="{BLUE}"/>
#     <text x="{w//2}" y="15" fill="white" font-size="9" text-anchor="middle" font-weight="600">{formula} Formula</text>
    
#     <text x="15" y="40" fill="#334155" font-size="9" font-weight="600">BS7910 Annex {annex}</text>
#     <text x="15" y="55" fill="#64748b" font-size="8">{desc}</text>
    
#     <line x1="15" y1="62" x2="{w-15}" y2="62" stroke="#e2e8f0" stroke-width="1"/>
#     <text x="15" y="77" fill="#64748b" font-size="7" font-style="italic">{k_hint}</text>
#     <text x="15" y="88" fill="#94a3b8" font-size="7">{"Includes curvature correction Mm, Mb" if is_cyl else "Simple geometry factors M, fw"}</text>'''


# def _mk_box(w: int, h: int, sel: bool, color: str, title: str, l1: str, l2: str, l3: str) -> str:
#     fill = f'{color}10' if sel else '#f8fafc'
#     stroke = color if sel else '#e2e8f0'
#     txt = color if sel else '#94a3b8'
#     chk = f'<circle cx="{w-7}" cy="7" r="4" fill="{color}"/><text x="{w-7}" y="10" fill="white" font-size="5" text-anchor="middle">OK</text>' if sel else ''
#     return f'''<rect width="{w}" height="{h}" rx="5" fill="{fill}" stroke="{stroke}" stroke-width="{'2' if sel else '1'}"/>
#     <text x="{w//2}" y="12" fill="{txt}" font-size="8" text-anchor="middle" font-weight="600">{title}</text>
#     <text x="{w//2}" y="25" fill="#64748b" font-size="6" text-anchor="middle">{l1}</text>
#     <text x="{w//2}" y="36" fill="#94a3b8" font-size="6" text-anchor="middle">{l2}</text>
#     <text x="{w//2}" y="47" fill="#94a3b8" font-size="6" text-anchor="middle">{l3}</text>{chk}'''


# def _cp_expanded(x: int, txt: str, sel: bool, color: str, l1: str, l2: str) -> str:
#     fill = f'{color}15' if sel else '#f8fafc'
#     stroke = color if sel else '#e2e8f0'
#     tc = color if sel else '#94a3b8'
#     return f'''<g transform="translate({x}, 0)">
#         <rect width="34" height="36" rx="4" fill="{fill}" stroke="{stroke}" stroke-width="{'1.5' if sel else '1'}"/>
#         <text x="17" y="11" fill="{tc}" font-size="7" text-anchor="middle" font-weight="{'600' if sel else '400'}">{txt}</text>
#         <text x="17" y="22" fill="#94a3b8" font-size="5" text-anchor="middle">{l1}</text>
#         <text x="17" y="31" fill="#94a3b8" font-size="5" text-anchor="middle">{l2}</text>
#     </g>'''


# def _yn_expanded(x: int, txt: str, sel: bool, color: str, desc: str) -> str:
#     fill = f'{color}15' if sel else '#f8fafc'
#     stroke = color if sel else '#e2e8f0'
#     tc = color if sel else '#94a3b8'
#     return f'''<g transform="translate({x}, 0)">
#         <rect width="42" height="34" rx="5" fill="{fill}" stroke="{stroke}" stroke-width="{'1.5' if sel else '1'}"/>
#         <text x="21" y="14" fill="{tc}" font-size="8" text-anchor="middle" font-weight="{'600' if sel else '400'}">{txt}</text>
#         <text x="21" y="26" fill="#94a3b8" font-size="6" text-anchor="middle">{desc}</text>
#     </g>'''


# def _paris_expanded(w: int, h: int, color: str, sev: str, m1: float, m2: float, dk: float) -> str:
#     st = {'low': '🟢 SLOW', 'medium': '🟡 MODERATE', 'high': '🔴 FAST'}.get(sev, '🟡')
#     return f'''<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="2" filter="url(#sh)"/>
#     <rect width="{w}" height="22" rx="8" fill="{color}"/>
#     <text x="{w//2}" y="15" fill="white" font-size="9" text-anchor="middle" font-weight="600">PARIS LAW CONSTANTS</text>
    
#     <text x="{w//2}" y="40" fill="#334155" font-size="10" text-anchor="middle" font-weight="600">da/dN = C × ΔK^m</text>
#     <text x="{w//2}" y="54" fill="#64748b" font-size="7" text-anchor="middle">crack growth per cycle</text>
    
#     <g transform="translate(15, 65)">
#         <rect width="55" height="28" rx="4" fill="{color}10"/>
#         <text x="27" y="12" fill="#334155" font-size="9" text-anchor="middle" font-weight="600">m₁ = {m1:.2f}</text>
#         <text x="27" y="24" fill="#94a3b8" font-size="6" text-anchor="middle">below ΔKtr</text>
#     </g>
#     <g transform="translate({w//2 - 27}, 65)">
#         <rect width="55" height="28" rx="4" fill="{color}10"/>
#         <text x="27" y="12" fill="#334155" font-size="9" text-anchor="middle" font-weight="600">m₂ = {m2:.2f}</text>
#         <text x="27" y="24" fill="#94a3b8" font-size="6" text-anchor="middle">above ΔKtr</text>
#     </g>
#     <g transform="translate({w - 70}, 65)">
#         <rect width="55" height="28" rx="4" fill="{color}10"/>
#         <text x="27" y="12" fill="#334155" font-size="9" text-anchor="middle" font-weight="600">ΔKth = {dk}</text>
#         <text x="27" y="24" fill="#94a3b8" font-size="6" text-anchor="middle">threshold</text>
#     </g>
    
#     <text x="{w//2}" y="108" fill="{color}" font-size="10" text-anchor="middle" font-weight="600">{st} crack growth rate</text>'''


# def _geometry_expanded(w: int, h: int, od: float, wt: float, ab: float, ab_color) -> str:
#     return f'''<rect width="{w}" height="{h}" rx="6" fill="white" stroke="{BLUE}" stroke-width="1.5" filter="url(#sh)"/>
#     <rect width="{w}" height="18" rx="6" fill="{BLUE}"/>
#     <text x="{w//2}" y="12" fill="white" font-size="8" text-anchor="middle" font-weight="600">GEOMETRY</text>
    
#     <text x="12" y="33" fill="#64748b" font-size="8">OD = {od:.1f} mm</text>
#     <text x="12" y="46" fill="#64748b" font-size="8">WT = {wt:.2f} mm</text>
#     <text x="12" y="59" fill="{ab_color}" font-size="9" font-weight="600">a/B = {ab:.3f}</text>
    
#     <circle cx="{w-35}" cy="50" r="20" fill="none" stroke="#94a3b8" stroke-width="1"/>
#     <circle cx="{w-35}" cy="50" r="14" fill="white" stroke="#94a3b8" stroke-width="1"/>
#     <text x="{w-35}" y="78" fill="#94a3b8" font-size="6" text-anchor="middle">cross-section</text>'''


# def _crack_expanded(w: int, h: int, a: float, c2: float) -> str:
#     return f'''<rect width="{w}" height="{h}" rx="6" fill="white" stroke="{PURPLE}" stroke-width="1.5" filter="url(#sh)"/>
#     <rect width="{w}" height="18" rx="6" fill="{PURPLE}"/>
#     <text x="{w//2}" y="12" fill="white" font-size="8" text-anchor="middle" font-weight="600">INITIAL CRACK</text>
    
#     <text x="12" y="33" fill="#64748b" font-size="8">Depth a = {a:.2f} mm</text>
#     <text x="12" y="46" fill="#64748b" font-size="8">Length 2c = {c2:.2f} mm</text>
#     <text x="12" y="59" fill="#94a3b8" font-size="7">Semi-elliptical surface flaw</text>
    
#     <ellipse cx="{w-35}" cy="48" rx="22" ry="10" fill="{RED}20" stroke="{RED}" stroke-width="1.5"/>
#     <line x1="{w-35}" y1="48" x2="{w-35}" y2="58" stroke="{RED}" stroke-width="1" stroke-dasharray="2"/>
#     <text x="{w-30}" y="56" fill="{RED}" font-size="6">a</text>
#     <line x1="{w-35}" y1="48" x2="{w-13}" y2="48" stroke="{RED}" stroke-width="1" stroke-dasharray="2"/>
#     <text x="{w-22}" y="46" fill="{RED}" font-size="6">c</text>'''


# def _loading_expanded(w: int, h: int, cycles, bins) -> str:
#     bars = [10, 18, 24, 20, 14, 8, 4]
#     bar_svg = ''
#     for i, bh in enumerate(bars):
#         bar_svg += f'<rect x="{12 + i*12}" y="{70-bh}" width="10" height="{bh}" rx="1" fill="{AMBER}" fill-opacity="{0.3 + i*0.1}"/>'
    
#     return f'''<rect width="{w}" height="{h}" rx="6" fill="white" stroke="{AMBER}" stroke-width="1.5" filter="url(#sh)"/>
#     <rect width="{w}" height="18" rx="6" fill="{AMBER}"/>
#     <text x="{w//2}" y="12" fill="white" font-size="8" text-anchor="middle" font-weight="600">LOADING</text>
    
#     <text x="12" y="33" fill="#64748b" font-size="8">{cycles} cycles/year</text>
#     <text x="12" y="46" fill="#64748b" font-size="8">{bins} stress bins</text>
    
#     {bar_svg}
#     <line x1="12" y1="72" x2="96" y2="72" stroke="#e2e8f0" stroke-width="1"/>
#     <text x="54" y="82" fill="#94a3b8" font-size="6" text-anchor="middle">Δσ -></text>'''
















# """
# Input Decision Flowchart - FIXED VERSION

# Changes:
# - No arrows TO first diamonds (just connecting lines)
# - Text padding uses PAD consistently (12px)
# - Removed spurious merge points
# - Removed standalone input cards (GEOMETRY, INITIAL CRACK, LOADING)
# - In weld? only shows for MARINE path
# - Consistent arrow GAP on both ends
# """

# from typing import Dict, Any
# from .styles import BLUE, PURPLE, CYAN, AMBER, GREEN, RED, GRAY
# from .layout import (
#     SECTION_INPUTS_Y,
#     INPUT_HEADER_TITLE_Y, INPUT_HEADER_SUB_Y,
#     INPUT_COL1_X, INPUT_COL2_X, INPUT_COL3_X,
#     INPUT_COL_WIDTH, INPUT_BOX_WIDTH,
#     INPUT_CONTENT_Y,
#     INPUT_HISTOGRAM_Y,
#     COL_HEADER_Y, COL_SUBHEADER_Y, COL_FLOWCHART_Y,
#     FLOW_BOX_HEIGHT, FLOW_DIAMOND_R, FLOW_DIAMOND_SM_R,
#     FLOW_OPTION_HEIGHT, FLOW_RESULT_HEIGHT, FLOW_OUTPUT_HEIGHT,
#     FLOW_VERTICAL_GAP,
#     PAD, PAD_SM, HEADER_HEIGHT, HEADER_HEIGHT_SM,
#     GAP, CORNER_R, ARROW_H
# )
# from .arrows import (
#     arrow_down, line_v, line_h, merge_point,
#     split_2, merge_2, split_3, merge_3,
#     bypass_to_point
# )


# def inputs_section(data: Dict[str, Any]) -> str:
#     """Generate the INPUTS section with three decision columns."""
    
#     weld_type = data.get('weld_type', 'B')
#     crack_loc = data.get('crack_loc', 'EXT')
#     env = data.get('env', 'MARINE')
#     cp = data.get('cp', '-850')
#     in_weld = data.get('in_weld', True)
#     sigma_y = data.get('sigma_y', 555)
#     sigma_u = data.get('sigma_u', 625)
#     paris = data.get('paris', {})
    
#     lr_max = (sigma_y + sigma_u) / (2 * sigma_y) if sigma_y > 0 else 1.0
#     is_marine = env == 'MARINE'
    
#     return f'''
#     <g class="inputs-section" transform="translate(0, {SECTION_INPUTS_Y})">
#         <!-- Section Header -->
#         <text x="30" y="{INPUT_HEADER_TITLE_Y}" fill="#475569" font-size="13" font-weight="700" 
#               letter-spacing="0.05em">INPUT DECISIONS</text>
#         <text x="30" y="{INPUT_HEADER_SUB_Y}" fill="#94a3b8" font-size="9">
#             Your selections determine how the crack assessment is performed
#         </text>
        
#         <!-- Three columns -->
#         <g transform="translate({INPUT_COL1_X}, {INPUT_CONTENT_Y})">
#             {_weld_column(weld_type, sigma_y, sigma_u, lr_max)}
#         </g>
#         <g transform="translate({INPUT_COL2_X}, {INPUT_CONTENT_Y})">
#             {_location_column(crack_loc)}
#         </g>
#         <g transform="translate({INPUT_COL3_X}, {INPUT_CONTENT_Y})">
#             {_environment_column(env, cp, in_weld, is_marine, paris)}
#         </g>
        
#         <!-- Histogram only - input cards removed -->
#         <g transform="translate(30, {INPUT_HISTOGRAM_Y})">
#             {_histogram_section(data)}
#         </g>
#     </g>
#     '''


# # =======================================================================
# # COLUMN 1: WELD TYPE
# # =======================================================================

# def _weld_column(weld_type: str, sigma_y: float, sigma_u: float, lr_max: float) -> str:
#     is_pp = weld_type == 'B'
#     W = INPUT_BOX_WIDTH
#     cx = W // 2
    
#     # Y positions
#     box_y = COL_FLOWCHART_Y
#     box_h = FLOW_BOX_HEIGHT
#     diamond_y = box_y + box_h + FLOW_VERTICAL_GAP
#     opts_y = diamond_y + FLOW_DIAMOND_R + FLOW_VERTICAL_GAP
#     opts_h = FLOW_OPTION_HEIGHT
#     result_y = opts_y + opts_h + FLOW_VERTICAL_GAP + 15
#     result_h = FLOW_RESULT_HEIGHT
#     output_y = result_y + result_h + FLOW_VERTICAL_GAP - 10
#     output_h = FLOW_OUTPUT_HEIGHT
#     end_y = output_y + output_h + FLOW_VERTICAL_GAP
    
#     spread = 58
    
#     return f'''
#     <text y="{COL_HEADER_Y}" fill="{PURPLE}" font-size="11" font-weight="700">① WELD TYPE</text>
#     <text y="{COL_SUBHEADER_Y}" fill="#94a3b8" font-size="8">Determines material properties</text>
    
#     <g class="zoom-1-only">
#         <g transform="translate(0, {box_y})">{_box(W, box_h, PURPLE, "What weld connection?", "Joint between pipe segments")}</g>
        
#         <!-- Simple line to diamond (NO arrow - it's just a start) -->
#         {line_v(cx, box_y + box_h, diamond_y - FLOW_DIAMOND_R)}
        
#         <g transform="translate({cx}, {diamond_y})">{_diamond(AMBER, "Weld type?")}</g>
        
#         {split_2(cx, diamond_y + FLOW_DIAMOND_R, spread, opts_y)}
        
#         <g transform="translate({cx - spread - 42}, {opts_y})">{_pill(84, opts_h, is_pp, PURPLE, "Type B", "Pipe-Pipe")}</g>
#         <g transform="translate({cx + spread - 42}, {opts_y})">{_pill(84, opts_h, not is_pp, PURPLE, "Type A/C", "Pipe-Flange")}</g>
        
#         {merge_2(cx, opts_y + opts_h, spread, result_y)}
        
#         <g transform="translate(15, {result_y})">{_result(W - 30, result_h, PURPLE, f"{'PP' if is_pp else 'PF'} Material", f"σy = {sigma_y:.0f}   σu = {sigma_u:.0f} MPa")}</g>
        
#         {arrow_down(cx, result_y + result_h, output_y)}
        
#         <g transform="translate(20, {output_y})">{_output(W - 40, output_h, GREEN, f"Lr_max = {lr_max:.4f}")}</g>
        
#         {arrow_down(cx, output_y + output_h, end_y)}
#         <text x="{cx + 15}" y="{end_y + 5}" fill="{PURPLE}" font-size="9">-> FAD</text>
#     </g>
    
#     <g class="zoom-2">
#         <g transform="translate(0, {box_y})">{_box(W, box_h, PURPLE, "What weld connection?", "Joint between pipe segments")}</g>
#         {line_v(cx, box_y + box_h, diamond_y - FLOW_DIAMOND_R)}
#         <g transform="translate({cx}, {diamond_y})">{_diamond(AMBER, "Weld type?")}</g>
#         {split_2(cx, diamond_y + FLOW_DIAMOND_R, spread, opts_y)}
#         <g transform="translate({cx - spread - 48}, {opts_y})">{_pill_exp(96, 66, is_pp, PURPLE, "Type B", "Girth Weld", "Both cylindrical", "Pipe-to-pipe")}</g>
#         <g transform="translate({cx + spread - 48}, {opts_y})">{_pill_exp(96, 66, not is_pp, PURPLE, "Type A/C", "Flange Weld", "Pipe meets flat", "Different stress")}</g>
#         {merge_2(cx, opts_y + 66, spread, result_y + 50)}
#         <g transform="translate(10, {result_y + 50})">{_material_box(W - 20, 105, is_pp, sigma_y, sigma_u)}</g>
#         {arrow_down(cx, result_y + 50 + 105, output_y + 80)}
#         <g transform="translate(15, {output_y + 80})">{_lr_box(W - 30, 95, lr_max, sigma_y, sigma_u)}</g>
#         {arrow_down(cx, output_y + 80 + 95, end_y + 120)}
#         <text x="{cx + 15}" y="{end_y + 125}" fill="{PURPLE}" font-size="9">-> FAD diagram</text>
#     </g>
#     '''


# # =======================================================================
# # COLUMN 2: CRACK LOCATION
# # =======================================================================

# def _location_column(crack_loc: str) -> str:
#     LOC_INFO = {
#         'EXT': ('External', 'Cylindrical', True, 'M.7.3.4'),
#         'INT': ('Internal', 'Cylindrical', True, 'M.7.3.2'),
#         'EMB': ('Embedded', 'Cylindrical', False, 'M.7.3.6'),
#         'PLT': ('Plate', 'Plate', False, 'M.4.1'),
#         'EPL': ('Plate Emb.', 'Plate', False, 'M.4.3')
#     }
#     info = LOC_INFO.get(crack_loc, LOC_INFO['EXT'])
#     name, formula, uses_mk, annex = info
    
#     W = INPUT_BOX_WIDTH
#     cx = W // 2
    
#     box_y = COL_FLOWCHART_Y
#     box_h = FLOW_BOX_HEIGHT
#     diamond_y = box_y + box_h + FLOW_VERTICAL_GAP
#     pills_y = diamond_y + FLOW_DIAMOND_R + FLOW_VERTICAL_GAP - 10
#     pills_h = 32
#     result_y = pills_y + pills_h + FLOW_VERTICAL_GAP
#     result_h = FLOW_RESULT_HEIGHT
#     mk_diamond_y = result_y + result_h + FLOW_VERTICAL_GAP
#     mk_opts_y = mk_diamond_y + FLOW_DIAMOND_SM_R + FLOW_VERTICAL_GAP - 10
#     mk_h = 38
#     end_y = mk_opts_y + mk_h + FLOW_VERTICAL_GAP + 25
    
#     spread = 52
    
#     return f'''
#     <text y="{COL_HEADER_Y}" fill="{BLUE}" font-size="11" font-weight="700">② CRACK LOCATION</text>
#     <text y="{COL_SUBHEADER_Y}" fill="#94a3b8" font-size="8">Determines stress intensity equations</text>
    
#     <g class="zoom-1-only">
#         <g transform="translate(0, {box_y})">{_box(W, box_h, BLUE, "Where is the crack?", "Position on pipe geometry")}</g>
        
#         <!-- Simple line to diamond (NO arrow) -->
#         {line_v(cx, box_y + box_h, diamond_y - FLOW_DIAMOND_R)}
        
#         <g transform="translate({cx}, {diamond_y})">{_diamond(AMBER, "Location?")}</g>
        
#         <!-- Line down to pills (selection indicator, no arrow) -->
#         {line_v(cx, diamond_y + FLOW_DIAMOND_R, pills_y)}
        
#         <g transform="translate(10, {pills_y})">{_loc_pills(crack_loc, BLUE)}</g>
        
#         <!-- Arrow from pills to result -->
#         {arrow_down(cx, pills_y + pills_h, result_y)}
        
#         <g transform="translate(15, {result_y})">{_result(W - 30, result_h, BLUE, f"{formula} Formula", f"BS7910 Annex {annex}")}</g>
        
#         {arrow_down(cx, result_y + result_h, mk_diamond_y - FLOW_DIAMOND_SM_R)}
        
#         <g transform="translate({cx}, {mk_diamond_y})">{_diamond_sm(AMBER, "Surface?")}</g>
        
#         {split_2(cx, mk_diamond_y + FLOW_DIAMOND_SM_R, spread, mk_opts_y)}
        
#         <g transform="translate({cx - spread - 38}, {mk_opts_y})">{_small_pill(76, mk_h, uses_mk, BLUE, "Mk calc")}</g>
#         <g transform="translate({cx + spread - 38}, {mk_opts_y})">{_small_pill(76, mk_h, not uses_mk, BLUE, "Mk = 1.0")}</g>
        
#         {_merge_to_arrow(cx, mk_opts_y + mk_h, spread, end_y)}
#         <text x="{cx + 15}" y="{end_y + 5}" fill="{BLUE}" font-size="9">-> K calc</text>
#     </g>
    
#     <g class="zoom-2">
#         <g transform="translate(0, {box_y})">{_box(W, box_h, BLUE, "Where is the crack?", "Position on pipe geometry")}</g>
#         {line_v(cx, box_y + box_h, diamond_y - FLOW_DIAMOND_R)}
#         <g transform="translate({cx}, {diamond_y})">{_diamond(AMBER, "Location?")}</g>
#         {line_v(cx, diamond_y + FLOW_DIAMOND_R, pills_y)}
#         <g transform="translate(10, {pills_y})">{_loc_pills(crack_loc, BLUE)}</g>
#         {arrow_down(cx, pills_y + pills_h, result_y + 45)}
#         <g transform="translate(10, {result_y + 45})">{_formula_box(W - 20, 100, formula, annex)}</g>
#         {arrow_down(cx, result_y + 45 + 100, mk_diamond_y + 95 - FLOW_DIAMOND_SM_R)}
#         <g transform="translate({cx}, {mk_diamond_y + 95})">{_diamond_sm(AMBER, "Surface?")}</g>
#         {split_2(cx, mk_diamond_y + 95 + FLOW_DIAMOND_SM_R, 58, mk_opts_y + 130)}
#         <g transform="translate({cx - 58 - 46}, {mk_opts_y + 130})">{_mk_box(92, 68, uses_mk, BLUE, "Mk calc", "Weld toe effect", "Stress conc.", "Mk=f(a/B,L/B)")}</g>
#         <g transform="translate({cx + 58 - 46}, {mk_opts_y + 130})">{_mk_box(92, 68, not uses_mk, BLUE, "Mk = 1.0", "No weld effect", "Embedded/remote", "No magnification")}</g>
#         {_merge_to_arrow(cx, mk_opts_y + 130 + 68, 58, end_y + 180)}
#         <text x="{cx + 15}" y="{end_y + 185}" fill="{BLUE}" font-size="9">-> K calculation</text>
#     </g>
#     '''


# def _merge_to_arrow(cx: int, y_from: int, spread: int, y_to: int, color: str = "#94a3b8") -> str:
#     """Merge two branches and continue with arrow to target."""
#     merge_y = y_from + GAP + CORNER_R
#     return f'''
# {line_v(cx - spread, y_from + GAP, merge_y, color)}
# {line_v(cx + spread, y_from + GAP, merge_y, color)}
# {line_h(cx - spread, merge_y, cx + spread, color)}
# {merge_point(cx, merge_y, color)}
# {arrow_down(cx, merge_y + 3, y_to, color)}
# '''


# # =======================================================================
# # COLUMN 3: ENVIRONMENT
# # =======================================================================

# def _environment_column(env: str, cp: str, in_weld: bool, is_marine: bool, paris: Dict[str, Any]) -> str:
#     severity = paris.get('severity', 'medium')
#     sev_color = {'low': GREEN, 'medium': AMBER, 'high': RED}.get(severity, AMBER)
#     m1, m2, dk_th = paris.get('m1', 3.0), paris.get('m2', 3.0), paris.get('dk_th', 0)
    
#     is_free = 'FREE' in str(cp).upper()
#     is_850 = '850' in str(cp) and '1100' not in str(cp)
#     is_1100 = '1100' in str(cp)
    
#     W = INPUT_BOX_WIDTH
#     cx = W // 2
    
#     box_y = COL_FLOWCHART_Y
#     box_h = FLOW_BOX_HEIGHT
#     diamond_y = box_y + box_h + FLOW_VERTICAL_GAP
#     opts_y = diamond_y + FLOW_DIAMOND_R + FLOW_VERTICAL_GAP
#     opts_h = 44
    
#     # MARINE sub-flow positions
#     cp_diamond_y = opts_y + opts_h + FLOW_VERTICAL_GAP
#     cp_opts_y = cp_diamond_y + FLOW_DIAMOND_SM_R + FLOW_VERTICAL_GAP
#     cp_opts_h = 30
#     weld_diamond_y = cp_opts_y + cp_opts_h + FLOW_VERTICAL_GAP
#     weld_opts_y = weld_diamond_y + FLOW_DIAMOND_SM_R + FLOW_VERTICAL_GAP - 10
#     weld_h = 32
    
#     paris_y = weld_opts_y + weld_h + FLOW_VERTICAL_GAP + 35
#     paris_h = 72
#     end_y = paris_y + paris_h + FLOW_VERTICAL_GAP
    
#     spread = 52
#     cp_spread = 44
#     weld_spread = 30
    
#     # AIR bypasses all MARINE logic
#     air_color = '#cbd5e1' if is_marine else CYAN
#     air_path = bypass_to_point(cx - spread, opts_y + opts_h, cx, paris_y, air_color)
    
#     # MARINE path with CP options and In weld? decision
#     marine_path = ''
#     if is_marine:
#         marine_path = f'''
#         <!-- MARINE -> CP diamond -->
#         {arrow_down(cx + spread, opts_y + opts_h, cp_diamond_y - FLOW_DIAMOND_SM_R, CYAN)}
        
#         <g transform="translate({cx + spread}, {cp_diamond_y})">{_diamond_sm(AMBER, "CP?")}</g>
        
#         <!-- Split to 3 CP options -->
#         {split_3(cx + spread, cp_diamond_y + FLOW_DIAMOND_SM_R, cp_spread, cp_opts_y, CYAN)}
        
#         <g transform="translate({cx + spread - cp_spread - 18}, {cp_opts_y})">{_cp_pill("FREE", is_free, CYAN)}</g>
#         <g transform="translate({cx + spread - 18}, {cp_opts_y})">{_cp_pill("-850", is_850, CYAN)}</g>
#         <g transform="translate({cx + spread + cp_spread - 18}, {cp_opts_y})">{_cp_pill("-1100", is_1100, CYAN)}</g>
        
#         <!-- Merge 3 -> In weld? diamond -->
#         {merge_3(cx + spread, cp_opts_y + cp_opts_h, cp_spread, weld_diamond_y - FLOW_DIAMOND_SM_R, CYAN)}
        
#         <g transform="translate({cx + spread}, {weld_diamond_y})">{_diamond_sm(PURPLE, "In weld?")}</g>
        
#         <!-- Split to YES/NO -->
#         {split_2(cx + spread, weld_diamond_y + FLOW_DIAMOND_SM_R, weld_spread, weld_opts_y)}
        
#         <g transform="translate({cx + spread - weld_spread - 22}, {weld_opts_y})">{_yn_pill("YES", in_weld, PURPLE)}</g>
#         <g transform="translate({cx + spread + weld_spread - 22}, {weld_opts_y})">{_yn_pill("NO", not in_weld, PURPLE)}</g>
        
#         <!-- Merge YES/NO -> Paris -->
#         {_merge_to_corner(cx + spread, weld_opts_y + weld_h, weld_spread, cx, paris_y, CYAN)}
#         '''
    
#     return f'''
#     <text y="{COL_HEADER_Y}" fill="{CYAN}" font-size="11" font-weight="700">③ ENVIRONMENT</text>
#     <text y="{COL_SUBHEADER_Y}" fill="#94a3b8" font-size="8">Determines crack growth rate</text>
    
#     <g class="zoom-1-only">
#         <g transform="translate(0, {box_y})">{_box(W, box_h, CYAN, "Operating environment?", "Corrosion affects fatigue life")}</g>
        
#         <!-- Simple line to diamond (NO arrow) -->
#         {line_v(cx, box_y + box_h, diamond_y - FLOW_DIAMOND_R)}
        
#         <g transform="translate({cx}, {diamond_y})">{_diamond(AMBER, "Environment?")}</g>
        
#         {split_2(cx, diamond_y + FLOW_DIAMOND_R, spread, opts_y)}
        
#         <g transform="translate({cx - spread - 38}, {opts_y})">{_pill(76, opts_h, not is_marine, CYAN, "AIR", "")}</g>
#         <g transform="translate({cx + spread - 38}, {opts_y})">{_pill(76, opts_h, is_marine, CYAN, "MARINE", "")}</g>
        
#         {air_path}
#         {marine_path}
        
#         {merge_point(cx, paris_y - GAP)}
        
#         <g transform="translate(10, {paris_y})">{_paris_compact(W - 20, paris_h, sev_color, severity, m1, m2, dk_th)}</g>
        
#         {arrow_down(cx, paris_y + paris_h, end_y)}
#         <text x="{cx + 15}" y="{end_y + 5}" fill="{CYAN}" font-size="9">-> da/dN</text>
#     </g>
    
#     <g class="zoom-2">
#         <g transform="translate(0, {box_y})">{_box(W, box_h, CYAN, "Operating environment?", "Corrosion affects fatigue life")}</g>
#         {line_v(cx, box_y + box_h, diamond_y - FLOW_DIAMOND_R)}
#         <g transform="translate({cx}, {diamond_y})">{_diamond(AMBER, "Environment?")}</g>
#         {split_2(cx, diamond_y + FLOW_DIAMOND_R, spread, opts_y)}
#         <g transform="translate({cx - spread - 42}, {opts_y})">{_pill_exp(84, 60, not is_marine, CYAN, "AIR", "Dry/Indoor", "Standard fatigue", "No corrosion")}</g>
#         <g transform="translate({cx + spread - 42}, {opts_y})">{_pill_exp(84, 60, is_marine, CYAN, "MARINE", "Seawater", "Corrosion fatigue", "Faster growth")}</g>
#         {bypass_to_point(cx - spread, opts_y + 60, cx, paris_y + 150, air_color)}
#         {_marine_path_expanded(cx, spread, cp_spread, weld_spread, opts_y + 60, is_marine, is_free, is_850, is_1100, in_weld, paris_y + 150)}
#         {merge_point(cx, paris_y + 150 - GAP)}
#         <g transform="translate(5, {paris_y + 150})">{_paris_expanded(W - 10, 125, sev_color, severity, m1, m2, dk_th)}</g>
#         {arrow_down(cx, paris_y + 150 + 125, end_y + 220)}
#         <text x="{cx + 15}" y="{end_y + 225}" fill="{CYAN}" font-size="9">-> crack growth</text>
#     </g>
#     '''


# def _merge_to_corner(cx_from: int, y_from: int, spread: int, cx_to: int, y_to: int, color: str) -> str:
#     """Merge two branches, then corner to different X, then down to target."""
#     merge_y = y_from + GAP + CORNER_R
#     corner_y = y_to - CORNER_R
    
#     return f'''
# {line_v(cx_from - spread, y_from + GAP, merge_y, color)}
# {line_v(cx_from + spread, y_from + GAP, merge_y, color)}
# {line_h(cx_from - spread, merge_y, cx_from + spread, color)}
# {merge_point(cx_from, merge_y, color)}
# {line_v(cx_from, merge_y + 3, corner_y, color)}
# {line_h(cx_from, corner_y, cx_to, color)}
# {line_v(cx_to, corner_y, y_to - GAP, color)}
# '''


# def _marine_path_expanded(cx, spread, cp_spread, weld_spread, y_start, is_marine, is_free, is_850, is_1100, in_weld, paris_y):
#     if not is_marine:
#         return ''
    
#     cp_diamond_y = y_start + FLOW_VERTICAL_GAP
#     cp_opts_y = cp_diamond_y + FLOW_DIAMOND_SM_R + FLOW_VERTICAL_GAP
#     cp_opts_h = 46
#     weld_diamond_y = cp_opts_y + cp_opts_h + FLOW_VERTICAL_GAP
#     weld_opts_y = weld_diamond_y + FLOW_DIAMOND_SM_R + FLOW_VERTICAL_GAP
#     weld_h = 44
    
#     return f'''
#     {arrow_down(cx + spread, y_start, cp_diamond_y - FLOW_DIAMOND_SM_R, CYAN)}
#     <g transform="translate({cx + spread}, {cp_diamond_y})">{_diamond_sm(AMBER, "CP level?")}</g>
#     {split_3(cx + spread, cp_diamond_y + FLOW_DIAMOND_SM_R, cp_spread, cp_opts_y, CYAN)}
#     <g transform="translate({cx + spread - cp_spread - 20}, {cp_opts_y})">{_cp_exp("FREE", is_free, CYAN, "No protect", "Fastest")}</g>
#     <g transform="translate({cx + spread - 20}, {cp_opts_y})">{_cp_exp("-850", is_850, CYAN, "Standard", "Normal")}</g>
#     <g transform="translate({cx + spread + cp_spread - 20}, {cp_opts_y})">{_cp_exp("-1100", is_1100, CYAN, "Over-prot", "H₂ risk")}</g>
#     {merge_3(cx + spread, cp_opts_y + cp_opts_h, cp_spread, weld_diamond_y - FLOW_DIAMOND_SM_R, CYAN)}
#     <g transform="translate({cx + spread}, {weld_diamond_y})">{_diamond_sm(PURPLE, "In weld?")}</g>
#     {split_2(cx + spread, weld_diamond_y + FLOW_DIAMOND_SM_R, weld_spread + 4, weld_opts_y)}
#     <g transform="translate({cx + spread - weld_spread - 4 - 25}, {weld_opts_y})">{_yn_exp("YES", in_weld, PURPLE, "Weld metal")}</g>
#     <g transform="translate({cx + spread + weld_spread + 4 - 25}, {weld_opts_y})">{_yn_exp("NO", not in_weld, PURPLE, "Parent")}</g>
#     {_merge_to_corner(cx + spread, weld_opts_y + weld_h, weld_spread + 4, cx, paris_y, CYAN)}
#     '''


# # =======================================================================
# # HISTOGRAM (Input cards removed)
# # =======================================================================

# def _histogram_section(data: Dict) -> str:
#     hist = data.get('histogram', [
#         {'range': '0-50', 'pct': 35}, {'range': '50-100', 'pct': 28},
#         {'range': '100-150', 'pct': 19}, {'range': '150-200', 'pct': 9},
#         {'range': '200-250', 'pct': 5}, {'range': '250-300', 'pct': 2},
#         {'range': '300-350', 'pct': 1}, {'range': '>350', 'pct': 0.5}
#     ])
#     mx = max(h.get('pct', 1) for h in hist) if hist else 35
    
#     bars = ''
#     lbls = ''
#     bar_w, bar_gap = 52, 60
#     for i, h in enumerate(hist[:8]):
#         pct = h.get('pct', 0)
#         bar_h = int(pct / mx * 80) if mx > 0 else 0
#         bx = 35 + i * bar_gap
#         bars += f'<rect x="{bx}" y="{100 - bar_h}" width="{bar_w}" height="{bar_h}" rx="3" fill="{AMBER}" fill-opacity="{0.3 + i * 0.08}"/>'
#         bars += f'<text x="{bx + bar_w // 2}" y="{92 - bar_h}" fill="#64748b" font-size="7" text-anchor="middle">{pct:.0f}%</text>'
#         lbls += f'<text x="{bx + bar_w // 2}" y="120" fill="#94a3b8" font-size="6" text-anchor="middle">{h.get("range", "")}</text>'
    
#     return f'''
#     <text fill="#475569" font-size="11" font-weight="700">STRESS HISTOGRAM</text>
#     <text y="20" fill="#94a3b8" font-size="8">Rainflow cycle counting distribution</text>
#     <g transform="translate(0, 40)">
#         <line x1="30" y1="0" x2="30" y2="100" stroke="#e2e8f0"/>
#         <text x="{PAD}" y="15" fill="#94a3b8" font-size="7">%</text>
#         {bars}
#         <line x1="30" y1="100" x2="520" y2="100" stroke="#e2e8f0"/>
#         {lbls}
#         <text x="285" y="145" fill="#64748b" font-size="9" text-anchor="middle">Stress Range Δσ (MPa)</text>
#     </g>
#     '''


# # =======================================================================
# # COMPONENT HELPERS - WITH PROPER PADDING
# # =======================================================================

# def _box(w, h, c, t, s):
#     """Question box with proper text padding (PAD from edges)."""
#     return f'''<rect width="{w}" height="{h}" rx="10" fill="{c}08" stroke="{c}" stroke-width="1.5"/>
# <text x="{w//2}" y="{h//2 - 6}" fill="{c}" font-size="10" text-anchor="middle" font-weight="600">{t}</text>
# <text x="{w//2}" y="{h//2 + 12}" fill="#64748b" font-size="8" text-anchor="middle">{s}</text>'''


# def _diamond(c, t):
#     r = FLOW_DIAMOND_R
#     return f'''<g transform="rotate(45)"><rect x="{-r}" y="{-r}" width="{r*2}" height="{r*2}" rx="6" fill="#fef3c7" stroke="{c}" stroke-width="1.5"/></g>
# <text y="4" fill="#92400e" font-size="8" text-anchor="middle" font-weight="600">{t}</text>'''


# def _diamond_sm(c, t):
#     r = FLOW_DIAMOND_SM_R
#     return f'''<g transform="rotate(45)"><rect x="{-r}" y="{-r}" width="{r*2}" height="{r*2}" rx="4" fill="#fef3c7" stroke="{c}" stroke-width="1.5"/></g>
# <text y="3" fill="#92400e" font-size="7" text-anchor="middle" font-weight="600">{t}</text>'''


# def _pill(w, h, sel, c, t, s):
#     """Option pill - text properly centered with padding."""
#     f = f'{c}15' if sel else '#f8fafc'
#     st = c if sel else '#e2e8f0'
#     tx = c if sel else '#64748b'
#     sw = '2' if sel else '1'
#     chk = f'<circle cx="{w - PAD}" cy="{PAD}" r="5" fill="{c}"/><text x="{w - PAD}" y="{PAD + 3}" fill="white" font-size="6" text-anchor="middle">OK</text>' if sel else ''
    
#     # Center text vertically with proper spacing
#     if s:
#         t_y = h // 2 - 6
#         s_y = h // 2 + 10
#         sub = f'<text x="{w//2}" y="{s_y}" fill="#94a3b8" font-size="7" text-anchor="middle">{s}</text>'
#     else:
#         t_y = h // 2 + 4
#         sub = ''
    
#     return f'''<rect width="{w}" height="{h}" rx="6" fill="{f}" stroke="{st}" stroke-width="{sw}"/>
# <text x="{w//2}" y="{t_y}" fill="{tx}" font-size="9" text-anchor="middle" font-weight="{'600' if sel else '400'}">{t}</text>
# {sub}{chk}'''


# def _pill_exp(w, h, sel, c, t, l1, l2, l3):
#     """Expanded pill with 4 lines - proper padding from all edges."""
#     f = f'{c}12' if sel else '#f8fafc'
#     st = c if sel else '#e2e8f0'
#     tx = c if sel else '#64748b'
#     sw = '2' if sel else '1'
#     chk = f'<circle cx="{w - PAD_SM}" cy="{PAD_SM}" r="5" fill="{c}"/><text x="{w - PAD_SM}" y="{PAD_SM + 3}" fill="white" font-size="5" text-anchor="middle">OK</text>' if sel else ''
    
#     return f'''<rect width="{w}" height="{h}" rx="6" fill="{f}" stroke="{st}" stroke-width="{sw}"/>
# <text x="{w//2}" y="{PAD + 4}" fill="{tx}" font-size="9" text-anchor="middle" font-weight="600">{t}</text>
# <text x="{w//2}" y="{PAD + 18}" fill="#64748b" font-size="7" text-anchor="middle">{l1}</text>
# <text x="{w//2}" y="{PAD + 30}" fill="#94a3b8" font-size="6" text-anchor="middle">{l2}</text>
# <text x="{w//2}" y="{PAD + 42}" fill="#94a3b8" font-size="6" text-anchor="middle">{l3}</text>
# {chk}'''


# def _small_pill(w, h, sel, c, t):
#     """Small pill for binary options - text centered."""
#     f = f'{c}12' if sel else '#f8fafc'
#     st = c if sel else '#e2e8f0'
#     tx = c if sel else '#94a3b8'
#     sw = '2' if sel else '1'
#     chk = f'<circle cx="{w - PAD_SM}" cy="{h//2}" r="4" fill="{c}"/><text x="{w - PAD_SM}" y="{h//2 + 3}" fill="white" font-size="5" text-anchor="middle">OK</text>' if sel else ''
    
#     return f'''<rect width="{w}" height="{h}" rx="5" fill="{f}" stroke="{st}" stroke-width="{sw}"/>
# <text x="{w//2 - 4}" y="{h//2 + 4}" fill="{tx}" font-size="8" text-anchor="middle" font-weight="{'600' if sel else '400'}">{t}</text>
# {chk}'''


# def _loc_pills(loc, c):
#     """Location option pills (5 options in a row)."""
#     locs = ['EXT', 'INT', 'EMB', 'PLT', 'EPL']
#     pills = ''
#     for i, l in enumerate(locs):
#         sel = loc == l
#         f = f'{c}18' if sel else '#f8fafc'
#         st = c if sel else '#e2e8f0'
#         tx = c if sel else '#94a3b8'
#         sw = '2' if sel else '1'
#         # Text centered in 36x32 box
#         pills += f'''<g transform="translate({i * 40}, 0)">
# <rect width="36" height="32" rx="4" fill="{f}" stroke="{st}" stroke-width="{sw}"/>
# <text x="18" y="20" fill="{tx}" font-size="8" text-anchor="middle" font-weight="{'600' if sel else '400'}">{l}</text>
# </g>'''
#     return pills


# def _cp_pill(t, sel, c):
#     """Small CP option pill - text centered."""
#     f = f'{c}18' if sel else '#f8fafc'
#     st = c if sel else '#e2e8f0'
#     tx = c if sel else '#94a3b8'
#     sw = '1.5' if sel else '1'
#     return f'''<rect width="36" height="30" rx="4" fill="{f}" stroke="{st}" stroke-width="{sw}"/>
# <text x="18" y="19" fill="{tx}" font-size="7" text-anchor="middle" font-weight="{'600' if sel else '400'}">{t}</text>'''


# def _cp_exp(t, sel, c, l1, l2):
#     """Expanded CP option - proper padding."""
#     f = f'{c}15' if sel else '#f8fafc'
#     st = c if sel else '#e2e8f0'
#     tx = c if sel else '#94a3b8'
#     sw = '1.5' if sel else '1'
#     return f'''<rect width="40" height="46" rx="4" fill="{f}" stroke="{st}" stroke-width="{sw}"/>
# <text x="20" y="{PAD_SM + 8}" fill="{tx}" font-size="7" text-anchor="middle" font-weight="{'600' if sel else '400'}">{t}</text>
# <text x="20" y="{PAD_SM + 20}" fill="#94a3b8" font-size="5" text-anchor="middle">{l1}</text>
# <text x="20" y="{PAD_SM + 30}" fill="#94a3b8" font-size="5" text-anchor="middle">{l2}</text>'''


# def _yn_pill(t, sel, c):
#     """YES/NO pill - text centered."""
#     f = f'{c}18' if sel else '#f8fafc'
#     st = c if sel else '#e2e8f0'
#     tx = c if sel else '#94a3b8'
#     sw = '1.5' if sel else '1'
#     return f'''<rect width="44" height="32" rx="5" fill="{f}" stroke="{st}" stroke-width="{sw}"/>
# <text x="22" y="20" fill="{tx}" font-size="8" text-anchor="middle" font-weight="{'600' if sel else '400'}">{t}</text>'''


# def _yn_exp(t, sel, c, desc):
#     """Expanded YES/NO pill - proper padding."""
#     f = f'{c}15' if sel else '#f8fafc'
#     st = c if sel else '#e2e8f0'
#     tx = c if sel else '#94a3b8'
#     sw = '1.5' if sel else '1'
#     return f'''<rect width="50" height="44" rx="5" fill="{f}" stroke="{st}" stroke-width="{sw}"/>
# <text x="25" y="{PAD_SM + 10}" fill="{tx}" font-size="8" text-anchor="middle" font-weight="{'600' if sel else '400'}">{t}</text>
# <text x="25" y="{PAD_SM + 24}" fill="#94a3b8" font-size="6" text-anchor="middle">{desc}</text>'''


# def _result(w, h, c, t, s):
#     """Result box with colored header - text padded."""
#     hdr_h = HEADER_HEIGHT
#     return f'''<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{c}" stroke-width="2" filter="url(#sh)"/>
# <rect width="{w}" height="{hdr_h}" rx="8" fill="{c}"/>
# <text x="{w//2}" y="{hdr_h//2 + 5}" fill="white" font-size="9" text-anchor="middle" font-weight="600">{t}</text>
# <text x="{w//2}" y="{hdr_h + (h - hdr_h)//2 + 4}" fill="#334155" font-size="8" text-anchor="middle">{s}</text>'''


# def _output(w, h, c, t):
#     """Output value box."""
#     return f'''<rect width="{w}" height="{h}" rx="8" fill="{c}12" stroke="{c}" stroke-width="1.5"/>
# <text x="{w//2}" y="{h//2 + 5}" fill="{c}" font-size="12" text-anchor="middle" font-weight="700">{t}</text>'''


# def _paris_compact(w, h, c, sev, m1, m2, dk):
#     """Compact Paris law box."""
#     st = {'low': '🟢 SLOW', 'medium': '🟡 MODERATE', 'high': '🔴 FAST'}.get(sev, '🟡')
#     hdr_h = HEADER_HEIGHT_SM
#     return f'''<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{c}" stroke-width="2" filter="url(#sh)"/>
# <rect width="{w}" height="{hdr_h}" rx="8" fill="{c}"/>
# <text x="{w//2}" y="{hdr_h//2 + 4}" fill="white" font-size="8" text-anchor="middle" font-weight="600">PARIS LAW</text>
# <text x="{PAD}" y="{hdr_h + 20}" fill="#334155" font-size="9" font-weight="600">m₁={m1:.2f}</text>
# <text x="{w//2}" y="{hdr_h + 20}" fill="#334155" font-size="9" text-anchor="middle" font-weight="600">m₂={m2:.2f}</text>
# <text x="{w - PAD}" y="{hdr_h + 20}" fill="#334155" font-size="9" text-anchor="end" font-weight="600">ΔKth={dk}</text>
# <text x="{w//2}" y="{hdr_h + 42}" fill="{c}" font-size="9" text-anchor="middle" font-weight="600">{st} growth</text>'''


# # Expanded component helpers
# def _material_box(w, h, is_pp, sy, su):
#     typ = "PP (Pipe-Pipe)" if is_pp else "PF (Pipe-Flange)"
#     hdr_h = HEADER_HEIGHT
#     bw = max(10, int((w - 2*PAD - 20) * sy / su)) if su > 0 else 50
#     return f'''<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{PURPLE}" stroke-width="2" filter="url(#sh)"/>
# <rect width="{w}" height="{hdr_h}" rx="8" fill="{PURPLE}"/>
# <text x="{w//2}" y="{hdr_h//2 + 5}" fill="white" font-size="9" text-anchor="middle" font-weight="600">{typ} Material</text>
# <rect x="{PAD}" y="{hdr_h + PAD}" width="{w - 2*PAD}" height="10" rx="2" fill="#e2e8f0"/>
# <rect x="{PAD}" y="{hdr_h + PAD}" width="{bw}" height="10" rx="2" fill="{GREEN}"/>
# <text x="{PAD}" y="{hdr_h + 38}" fill="{GREEN}" font-size="8" font-weight="600">σy = {sy:.0f} MPa</text>
# <text x="{w - PAD}" y="{hdr_h + 38}" fill="{AMBER}" font-size="8" text-anchor="end" font-weight="600">σu = {su:.0f} MPa</text>
# <line x1="{PAD}" y1="{hdr_h + 50}" x2="{w - PAD}" y2="{hdr_h + 50}" stroke="#e2e8f0"/>
# <text x="{PAD}" y="{hdr_h + 66}" fill="#64748b" font-size="7">σy = Yield strength (elastic limit)</text>
# <text x="{PAD}" y="{hdr_h + 80}" fill="#64748b" font-size="7">σu = Ultimate strength (failure)</text>'''


# def _lr_box(w, h, lr, sy, su):
#     return f'''<rect width="{w}" height="{h}" rx="8" fill="{GREEN}10" stroke="{GREEN}" stroke-width="1.5"/>
# <text x="{w//2}" y="{PAD + 18}" fill="{GREEN}" font-size="14" text-anchor="middle" font-weight="700">Lr_max = {lr:.4f}</text>
# <text x="{w//2}" y="{PAD + 38}" fill="#64748b" font-size="9" text-anchor="middle">Lr_max = (σy + σu) / (2 × σy)</text>
# <text x="{w//2}" y="{PAD + 54}" fill="#94a3b8" font-size="8" text-anchor="middle">= ({sy:.0f} + {su:.0f}) / (2 × {sy:.0f})</text>
# <line x1="{PAD}" y1="{PAD + 66}" x2="{w - PAD}" y2="{PAD + 66}" stroke="#e2e8f0"/>
# <text x="{w//2}" y="{PAD + 82}" fill="#64748b" font-size="7" text-anchor="middle">Maximum load ratio on FAD curve</text>'''


# def _formula_box(w, h, formula, annex):
#     hdr_h = HEADER_HEIGHT
#     return f'''<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{BLUE}" stroke-width="2" filter="url(#sh)"/>
# <rect width="{w}" height="{hdr_h}" rx="8" fill="{BLUE}"/>
# <text x="{w//2}" y="{hdr_h//2 + 5}" fill="white" font-size="9" text-anchor="middle" font-weight="600">{formula} Formula</text>
# <text x="{PAD}" y="{hdr_h + 22}" fill="#334155" font-size="9" font-weight="600">BS7910 Annex {annex}</text>
# <line x1="{PAD}" y1="{hdr_h + 35}" x2="{w - PAD}" y2="{hdr_h + 35}" stroke="#e2e8f0"/>
# <text x="{PAD}" y="{hdr_h + 54}" fill="#64748b" font-size="7" font-style="italic">K = Yσ√(πa) × geometry factors</text>
# <text x="{PAD}" y="{hdr_h + 70}" fill="#94a3b8" font-size="7">Includes curvature correction Mm, Mb</text>'''


# def _mk_box(w, h, sel, c, t, l1, l2, l3):
#     f = f'{c}10' if sel else '#f8fafc'
#     st = c if sel else '#e2e8f0'
#     tx = c if sel else '#94a3b8'
#     sw = '2' if sel else '1'
#     chk = f'<circle cx="{w - PAD_SM}" cy="{PAD_SM}" r="4" fill="{c}"/><text x="{w - PAD_SM}" y="{PAD_SM + 3}" fill="white" font-size="5" text-anchor="middle">OK</text>' if sel else ''
#     return f'''<rect width="{w}" height="{h}" rx="5" fill="{f}" stroke="{st}" stroke-width="{sw}"/>
# <text x="{w//2}" y="{PAD + 6}" fill="{tx}" font-size="8" text-anchor="middle" font-weight="600">{t}</text>
# <text x="{w//2}" y="{PAD + 20}" fill="#64748b" font-size="6" text-anchor="middle">{l1}</text>
# <text x="{w//2}" y="{PAD + 32}" fill="#94a3b8" font-size="6" text-anchor="middle">{l2}</text>
# <text x="{w//2}" y="{PAD + 44}" fill="#94a3b8" font-size="6" text-anchor="middle">{l3}</text>
# {chk}'''


# def _paris_expanded(w, h, c, sev, m1, m2, dk):
#     st = {'low': '🟢 SLOW', 'medium': '🟡 MODERATE', 'high': '🔴 FAST'}.get(sev, '🟡')
#     hdr_h = HEADER_HEIGHT
#     box_y = hdr_h + 52
#     return f'''<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{c}" stroke-width="2" filter="url(#sh)"/>
# <rect width="{w}" height="{hdr_h}" rx="8" fill="{c}"/>
# <text x="{w//2}" y="{hdr_h//2 + 5}" fill="white" font-size="9" text-anchor="middle" font-weight="600">PARIS LAW CONSTANTS</text>
# <text x="{w//2}" y="{hdr_h + 24}" fill="#334155" font-size="10" text-anchor="middle" font-weight="600">da/dN = C × ΔK^m</text>
# <text x="{w//2}" y="{hdr_h + 40}" fill="#64748b" font-size="7" text-anchor="middle">crack growth per cycle</text>
# <g transform="translate({PAD}, {box_y})"><rect width="60" height="32" rx="4" fill="{c}10"/><text x="30" y="15" fill="#334155" font-size="9" text-anchor="middle" font-weight="600">m₁ = {m1:.2f}</text><text x="30" y="27" fill="#94a3b8" font-size="6" text-anchor="middle">below ΔKtr</text></g>
# <g transform="translate({w//2 - 30}, {box_y})"><rect width="60" height="32" rx="4" fill="{c}10"/><text x="30" y="15" fill="#334155" font-size="9" text-anchor="middle" font-weight="600">m₂ = {m2:.2f}</text><text x="30" y="27" fill="#94a3b8" font-size="6" text-anchor="middle">above ΔKtr</text></g>
# <g transform="translate({w - PAD - 60}, {box_y})"><rect width="60" height="32" rx="4" fill="{c}10"/><text x="30" y="15" fill="#334155" font-size="9" text-anchor="middle" font-weight="600">ΔKth = {dk}</text><text x="30" y="27" fill="#94a3b8" font-size="6" text-anchor="middle">threshold</text></g>
# <text x="{w//2}" y="{hdr_h + 100}" fill="{c}" font-size="10" text-anchor="middle" font-weight="600">{st} crack growth rate</text>'''









"""
Input Decision Cards - FIXED v3

FIXES:
- Symmetric splits for all columns (like weld type)
- Marine subflow properly spaced
- Zoom-2 expanded content restored from old version
"""

from typing import Dict, Any, Tuple
from .layout import (
    INPUT_COL1_X, INPUT_COL2_X, INPUT_COL3_X,
    INPUT_COL_WIDTH, INPUT_CONTENT_Y,
    FLOW_DIAMOND_R, FLOW_DIAMOND_SM_R,
    ELEM_GAP, SPLIT_GAP, MERGE_GAP,
    GAP, CORNER_R, CONN_R, ARROW_H, MIN_LINE, PAD, PAD_SM,
    HEADER_HEIGHT, HEADER_HEIGHT_SM,
    Bounds, DiamondBounds,
)
from .flow import (
    Layers,
    line_v, line_h, arrow_down, corner_dr, corner_dl, corner_rd, corner_ld,
    BLUE, PURPLE, CYAN, AMBER, GREEN, RED, GRAY, UNSELECTED,
    CONN_R, STROKE,
)


# =======================================================================
# DYNAMIC TEXT SIZING
# =======================================================================

def text_width(text: str, font_size: int = 10) -> int:
    avg_char = font_size * 0.6
    return int(len(text) * avg_char)


def fit_width(text: str, font_size: int = 10, min_w: int = 60, pad: int = PAD) -> int:
    return max(min_w, text_width(text, font_size) + pad * 2)


# =======================================================================
# CONNECTION HELPERS
# =======================================================================

def add_dot(layers: Layers, x: int, y: int, color: str):
    layers.dots.append(f'<circle cx="{x}" cy="{y}" r="{CONN_R}" fill="{color}"/>')


def conn_line(layers: Layers, x: int, y1: int, y2: int, color: str):
    """Simple vertical line (no arrow)."""
    layers.add_conn(line_v(x, y1, y2, color), True)


def conn_arrow(layers: Layers, x: int, y1: int, y2: int, color: str, selected: bool = True):
    """Vertical line with arrow at end."""
    add_dot(layers, x, y1, color)
    layers.add_conn('\n'.join([
        line_v(x, y1 + CONN_R, y2 - ARROW_H, color),
        arrow_down(x, y2, color),
    ]), selected)


# =======================================================================
# ELEMENT RENDERERS
# =======================================================================

def render_box(x: int, y: int, w: int, h: int, color: str, 
               title: str, subtitle: str = "") -> Tuple[str, Bounds]:
    """Question box centered on x."""
    b = Bounds(x - w // 2, y, w, h)
    
    if subtitle:
        ty = h // 2 - 6
        sub = f'<text x="{w//2}" y="{h//2 + 12}" fill="#64748b" font-size="8" text-anchor="middle">{subtitle}</text>'
    else:
        ty = h // 2 + 4
        sub = ''
    
    svg = f'''<g transform="translate({b.x},{b.y})">
<rect width="{w}" height="{h}" rx="10" fill="{color}08" stroke="{color}" stroke-width="1.5"/>
<text x="{w//2}" y="{ty}" fill="{color}" font-size="10" text-anchor="middle" font-weight="600">{title}</text>
{sub}
</g>'''
    return svg, b


def render_diamond(cx: int, cy: int, r: int, color: str, text: str) -> Tuple[str, DiamondBounds]:
    """Diamond centered at cx, cy."""
    b = DiamondBounds(cx, cy, r)
    inner = int(r * 0.71)
    font = 8 if r < 25 else 9
    
    svg = f'''<g transform="translate({cx},{cy})">
<g transform="rotate(45)">
<rect x="{-inner}" y="{-inner}" width="{inner*2}" height="{inner*2}" rx="4" fill="#fef3c7" stroke="{color}" stroke-width="1.5"/>
</g>
<text y="4" fill="#92400e" font-size="{font}" text-anchor="middle" font-weight="600">{text}</text>
</g>'''
    return svg, b


def render_pill(x: int, y: int, w: int, h: int, selected: bool, color: str,
                title: str, subtitle: str = "") -> Tuple[str, Bounds]:
    """Option pill centered on x."""
    b = Bounds(x - w // 2, y, w, h)
    
    fill = f'{color}15' if selected else '#f8fafc'
    stroke = color if selected else '#e2e8f0'
    tc = color if selected else '#64748b'
    sw = '2' if selected else '1'
    fw = '600' if selected else '400'
    
    chk = ''
    if selected:
        chk = f'<circle cx="{w-12}" cy="12" r="5" fill="{color}"/><text x="{w-12}" y="15" fill="white" font-size="6" text-anchor="middle">OK</text>'
    
    if subtitle:
        ty = h // 2 - 5
        sub = f'<text x="{w//2}" y="{h//2 + 10}" fill="#94a3b8" font-size="7" text-anchor="middle">{subtitle}</text>'
    else:
        ty = h // 2 + 4
        sub = ''
    
    svg = f'''<g transform="translate({b.x},{b.y})">
<rect width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
<text x="{w//2}" y="{ty}" fill="{tc}" font-size="9" text-anchor="middle" font-weight="{fw}">{title}</text>
{sub}{chk}
</g>'''
    return svg, b


def render_pill_expanded(x: int, y: int, w: int, h: int, selected: bool, color: str,
                         title: str, line1: str, line2: str, line3: str) -> Tuple[str, Bounds]:
    """Expanded pill with 4 lines of text."""
    b = Bounds(x - w // 2, y, w, h)
    
    fill = f'{color}12' if selected else '#f8fafc'
    stroke = color if selected else '#e2e8f0'
    tc = color if selected else '#64748b'
    sw = '2' if selected else '1'
    
    chk = ''
    if selected:
        chk = f'<circle cx="{w-10}" cy="10" r="5" fill="{color}"/><text x="{w-10}" y="13" fill="white" font-size="5" text-anchor="middle">OK</text>'
    
    svg = f'''<g transform="translate({b.x},{b.y})">
<rect width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
<text x="{w//2}" y="{PAD + 4}" fill="{tc}" font-size="9" text-anchor="middle" font-weight="600">{title}</text>
<text x="{w//2}" y="{PAD + 18}" fill="#64748b" font-size="7" text-anchor="middle">{line1}</text>
<text x="{w//2}" y="{PAD + 30}" fill="#94a3b8" font-size="6" text-anchor="middle">{line2}</text>
<text x="{w//2}" y="{PAD + 42}" fill="#94a3b8" font-size="6" text-anchor="middle">{line3}</text>
{chk}
</g>'''
    return svg, b


def render_pill_sm(x: int, y: int, w: int, h: int, selected: bool, 
                   color: str, title: str) -> Tuple[str, Bounds]:
    """Small pill centered on x."""
    b = Bounds(x - w // 2, y, w, h)
    
    fill = f'{color}18' if selected else '#f8fafc'
    stroke = color if selected else '#e2e8f0'
    tc = color if selected else '#94a3b8'
    sw = '2' if selected else '1'
    fw = '600' if selected else '400'
    
    svg = f'''<g transform="translate({b.x},{b.y})">
<rect width="{w}" height="{h}" rx="4" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
<text x="{w//2}" y="{h//2+4}" fill="{tc}" font-size="8" text-anchor="middle" font-weight="{fw}">{title}</text>
</g>'''
    return svg, b


def render_result(x: int, y: int, w: int, h: int, color: str,
                  title: str, content: str) -> Tuple[str, Bounds]:
    """Result box with colored header, centered on x."""
    b = Bounds(x - w // 2, y, w, h)
    hdr = HEADER_HEIGHT
    
    svg = f'''<g transform="translate({b.x},{b.y})">
<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="2" filter="url(#shadow)"/>
<rect width="{w}" height="{hdr}" rx="8" fill="{color}"/>
<rect y="{hdr-8}" width="{w}" height="8" fill="{color}"/>
<text x="{w//2}" y="{hdr//2+5}" fill="white" font-size="9" text-anchor="middle" font-weight="600">{title}</text>
<text x="{w//2}" y="{hdr+(h-hdr)//2+4}" fill="#334155" font-size="8" text-anchor="middle">{content}</text>
</g>'''
    return svg, b


def render_output(x: int, y: int, w: int, h: int, color: str, value: str) -> Tuple[str, Bounds]:
    """Output value box centered on x."""
    b = Bounds(x - w // 2, y, w, h)
    
    svg = f'''<g transform="translate({b.x},{b.y})">
<rect width="{w}" height="{h}" rx="8" fill="{color}12" stroke="{color}" stroke-width="1.5"/>
<text x="{w//2}" y="{h//2+5}" fill="{color}" font-size="12" text-anchor="middle" font-weight="700">{value}</text>
</g>'''
    return svg, b


def render_paris(x: int, y: int, w: int, h: int, color: str,
                 sev: str, m1: float, m2: float, dk: float) -> Tuple[str, Bounds]:
    """Paris law box centered on x."""
    status = {'low': '🟢 SLOW', 'medium': '🟡 MODERATE', 'high': '🔴 FAST'}.get(sev, '🟡')
    b = Bounds(x - w // 2, y, w, h)
    hdr = HEADER_HEIGHT_SM
    
    svg = f'''<g transform="translate({b.x},{b.y})">
<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="2" filter="url(#shadow)"/>
<rect width="{w}" height="{hdr}" rx="8" fill="{color}"/>
<rect y="{hdr-8}" width="{w}" height="8" fill="{color}"/>
<text x="{w//2}" y="{hdr//2+4}" fill="white" font-size="8" text-anchor="middle" font-weight="600">PARIS LAW</text>
<text x="{PAD}" y="{hdr+20}" fill="#334155" font-size="9" font-weight="600">m₁={m1:.2f}</text>
<text x="{w//2}" y="{hdr+20}" fill="#334155" font-size="9" text-anchor="middle" font-weight="600">m₂={m2:.2f}</text>
<text x="{w-PAD}" y="{hdr+20}" fill="#334155" font-size="9" text-anchor="end" font-weight="600">ΔKth={dk:.0f}</text>
<text x="{w//2}" y="{hdr+42}" fill="{color}" font-size="9" text-anchor="middle" font-weight="600">{status} growth</text>
</g>'''
    return svg, b


# =======================================================================
# EXPANDED ZOOM-2 COMPONENTS (from old version)
# =======================================================================

def render_material_box(x: int, y: int, w: int, h: int, is_pp: bool, 
                        sigma_y: float, sigma_u: float) -> Tuple[str, Bounds]:
    """Expanded material properties box."""
    b = Bounds(x - w // 2, y, w, h)
    typ = "PP (Pipe-Pipe)" if is_pp else "PF (Pipe-Flange)"
    hdr = HEADER_HEIGHT
    bw = max(10, int((w - 2*PAD - 20) * sigma_y / sigma_u)) if sigma_u > 0 else 50
    
    svg = f'''<g transform="translate({b.x},{b.y})">
<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{PURPLE}" stroke-width="2" filter="url(#shadow)"/>
<rect width="{w}" height="{hdr}" rx="8" fill="{PURPLE}"/>
<rect y="{hdr-8}" width="{w}" height="8" fill="{PURPLE}"/>
<text x="{w//2}" y="{hdr//2+5}" fill="white" font-size="9" text-anchor="middle" font-weight="600">{typ} Material</text>
<rect x="{PAD}" y="{hdr+PAD}" width="{w-2*PAD}" height="10" rx="2" fill="#e2e8f0"/>
<rect x="{PAD}" y="{hdr+PAD}" width="{bw}" height="10" rx="2" fill="{GREEN}"/>
<text x="{PAD}" y="{hdr+38}" fill="{GREEN}" font-size="8" font-weight="600">σy = {sigma_y:.0f} MPa</text>
<text x="{w-PAD}" y="{hdr+38}" fill="{AMBER}" font-size="8" text-anchor="end" font-weight="600">σu = {sigma_u:.0f} MPa</text>
<line x1="{PAD}" y1="{hdr+50}" x2="{w-PAD}" y2="{hdr+50}" stroke="#e2e8f0"/>
<text x="{PAD}" y="{hdr+66}" fill="#64748b" font-size="7">σy = Yield strength (elastic limit)</text>
<text x="{PAD}" y="{hdr+80}" fill="#64748b" font-size="7">σu = Ultimate strength (failure)</text>
</g>'''
    return svg, b


def render_lr_box(x: int, y: int, w: int, h: int, lr: float,
                  sigma_y: float, sigma_u: float) -> Tuple[str, Bounds]:
    """Expanded Lr_max calculation box."""
    b = Bounds(x - w // 2, y, w, h)
    
    svg = f'''<g transform="translate({b.x},{b.y})">
<rect width="{w}" height="{h}" rx="8" fill="{GREEN}10" stroke="{GREEN}" stroke-width="1.5"/>
<text x="{w//2}" y="{PAD+18}" fill="{GREEN}" font-size="14" text-anchor="middle" font-weight="700">Lr_max = {lr:.4f}</text>
<text x="{w//2}" y="{PAD+38}" fill="#64748b" font-size="9" text-anchor="middle">Lr_max = (σy + σu) / (2 × σy)</text>
<text x="{w//2}" y="{PAD+54}" fill="#94a3b8" font-size="8" text-anchor="middle">= ({sigma_y:.0f} + {sigma_u:.0f}) / (2 × {sigma_y:.0f})</text>
<line x1="{PAD}" y1="{PAD+66}" x2="{w-PAD}" y2="{PAD+66}" stroke="#e2e8f0"/>
<text x="{w//2}" y="{PAD+82}" fill="#64748b" font-size="7" text-anchor="middle">Maximum load ratio on FAD curve</text>
</g>'''
    return svg, b


def render_formula_box(x: int, y: int, w: int, h: int, 
                       formula: str, annex: str) -> Tuple[str, Bounds]:
    """Expanded formula box."""
    b = Bounds(x - w // 2, y, w, h)
    hdr = HEADER_HEIGHT
    
    svg = f'''<g transform="translate({b.x},{b.y})">
<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{BLUE}" stroke-width="2" filter="url(#shadow)"/>
<rect width="{w}" height="{hdr}" rx="8" fill="{BLUE}"/>
<rect y="{hdr-8}" width="{w}" height="8" fill="{BLUE}"/>
<text x="{w//2}" y="{hdr//2+5}" fill="white" font-size="9" text-anchor="middle" font-weight="600">{formula} Formula</text>
<text x="{PAD}" y="{hdr+22}" fill="#334155" font-size="9" font-weight="600">BS7910 Annex {annex}</text>
<line x1="{PAD}" y1="{hdr+35}" x2="{w-PAD}" y2="{hdr+35}" stroke="#e2e8f0"/>
<text x="{PAD}" y="{hdr+54}" fill="#64748b" font-size="7" font-style="italic">K = Yσ√(πa) × geometry factors</text>
<text x="{PAD}" y="{hdr+70}" fill="#94a3b8" font-size="7">Includes curvature correction Mm, Mb</text>
</g>'''
    return svg, b


def render_mk_box(x: int, y: int, w: int, h: int, selected: bool, color: str,
                  title: str, line1: str, line2: str, line3: str) -> Tuple[str, Bounds]:
    """Expanded Mk option box."""
    b = Bounds(x - w // 2, y, w, h)
    fill = f'{color}10' if selected else '#f8fafc'
    stroke = color if selected else '#e2e8f0'
    tc = color if selected else '#94a3b8'
    sw = '2' if selected else '1'
    
    chk = ''
    if selected:
        chk = f'<circle cx="{w-10}" cy="10" r="4" fill="{color}"/><text x="{w-10}" y="13" fill="white" font-size="5" text-anchor="middle">OK</text>'
    
    svg = f'''<g transform="translate({b.x},{b.y})">
<rect width="{w}" height="{h}" rx="5" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
<text x="{w//2}" y="{PAD+6}" fill="{tc}" font-size="8" text-anchor="middle" font-weight="600">{title}</text>
<text x="{w//2}" y="{PAD+20}" fill="#64748b" font-size="6" text-anchor="middle">{line1}</text>
<text x="{w//2}" y="{PAD+32}" fill="#94a3b8" font-size="6" text-anchor="middle">{line2}</text>
<text x="{w//2}" y="{PAD+44}" fill="#94a3b8" font-size="6" text-anchor="middle">{line3}</text>
{chk}
</g>'''
    return svg, b


def render_paris_expanded(x: int, y: int, w: int, h: int, color: str,
                          sev: str, m1: float, m2: float, dk: float) -> Tuple[str, Bounds]:
    """Expanded Paris law box."""
    status = {'low': '🟢 SLOW', 'medium': '🟡 MODERATE', 'high': '🔴 FAST'}.get(sev, '🟡')
    b = Bounds(x - w // 2, y, w, h)
    hdr = HEADER_HEIGHT
    box_y = hdr + 52
    
    svg = f'''<g transform="translate({b.x},{b.y})">
<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="2" filter="url(#shadow)"/>
<rect width="{w}" height="{hdr}" rx="8" fill="{color}"/>
<rect y="{hdr-8}" width="{w}" height="8" fill="{color}"/>
<text x="{w//2}" y="{hdr//2+5}" fill="white" font-size="9" text-anchor="middle" font-weight="600">PARIS LAW CONSTANTS</text>
<text x="{w//2}" y="{hdr+24}" fill="#334155" font-size="10" text-anchor="middle" font-weight="600">da/dN = C × ΔK^m</text>
<text x="{w//2}" y="{hdr+40}" fill="#64748b" font-size="7" text-anchor="middle">crack growth per cycle</text>
<g transform="translate({PAD},{box_y})"><rect width="60" height="32" rx="4" fill="{color}10"/><text x="30" y="15" fill="#334155" font-size="9" text-anchor="middle" font-weight="600">m₁ = {m1:.2f}</text><text x="30" y="27" fill="#94a3b8" font-size="6" text-anchor="middle">below ΔKtr</text></g>
<g transform="translate({w//2-30},{box_y})"><rect width="60" height="32" rx="4" fill="{color}10"/><text x="30" y="15" fill="#334155" font-size="9" text-anchor="middle" font-weight="600">m₂ = {m2:.2f}</text><text x="30" y="27" fill="#94a3b8" font-size="6" text-anchor="middle">above ΔKtr</text></g>
<g transform="translate({w-PAD-60},{box_y})"><rect width="60" height="32" rx="4" fill="{color}10"/><text x="30" y="15" fill="#334155" font-size="9" text-anchor="middle" font-weight="600">ΔKth = {dk:.0f}</text><text x="30" y="27" fill="#94a3b8" font-size="6" text-anchor="middle">threshold</text></g>
<text x="{w//2}" y="{hdr+100}" fill="{color}" font-size="10" text-anchor="middle" font-weight="600">{status} crack growth rate</text>
</g>'''
    return svg, b


# =======================================================================
# SPLIT/MERGE PATTERNS (SYMMETRIC)
# =======================================================================

def split2_sym(layers: Layers, cx: int, y1: int, spread: int, y2: int, 
               color: str, left_sel: bool, right_sel: bool):
    """Symmetric 2-way split from point to two targets."""
    bar_y = y1 + (y2 - y1) // 3
    
    add_dot(layers, cx, y1, color)
    layers.add_conn(line_v(cx, y1 + CONN_R, bar_y - CORNER_R, color), True)
    
    # Left branch
    lc = color if left_sel else UNSELECTED
    layers.add_conn('\n'.join([
        corner_dl(cx, bar_y, CORNER_R, lc),
        line_h(cx - spread + CORNER_R, bar_y, cx - CORNER_R, lc),
        corner_ld(cx - spread, bar_y, CORNER_R, lc),
        line_v(cx - spread, bar_y + CORNER_R, y2 - ARROW_H, lc),
        arrow_down(cx - spread, y2, lc),
    ]), left_sel)
    
    # Right branch
    rc = color if right_sel else UNSELECTED
    layers.add_conn('\n'.join([
        corner_dr(cx, bar_y, CORNER_R, rc),
        line_h(cx + CORNER_R, bar_y, cx + spread - CORNER_R, rc),
        corner_rd(cx + spread, bar_y, CORNER_R, rc),
        line_v(cx + spread, bar_y + CORNER_R, y2 - ARROW_H, rc),
        arrow_down(cx + spread, y2, rc),
    ]), right_sel)


def split3_sym(layers: Layers, cx: int, y1: int, spread: int, y2: int,
               color: str, left_sel: bool, center_sel: bool, right_sel: bool):
    """Symmetric 3-way split."""
    bar_y = y1 + (y2 - y1) // 3
    
    add_dot(layers, cx, y1, color)
    
    # Center goes straight
    cc = color if center_sel else UNSELECTED
    layers.add_conn('\n'.join([
        line_v(cx, y1 + CONN_R, y2 - ARROW_H, cc),
        arrow_down(cx, y2, cc),
    ]), center_sel)
    
    # Left
    lc = color if left_sel else UNSELECTED
    layers.add_conn('\n'.join([
        corner_dl(cx, bar_y, CORNER_R, lc),
        line_h(cx - spread + CORNER_R, bar_y, cx - CORNER_R, lc),
        corner_ld(cx - spread, bar_y, CORNER_R, lc),
        line_v(cx - spread, bar_y + CORNER_R, y2 - ARROW_H, lc),
        arrow_down(cx - spread, y2, lc),
    ]), left_sel)
    
    # Right
    rc = color if right_sel else UNSELECTED
    layers.add_conn('\n'.join([
        corner_dr(cx, bar_y, CORNER_R, rc),
        line_h(cx + CORNER_R, bar_y, cx + spread - CORNER_R, rc),
        corner_rd(cx + spread, bar_y, CORNER_R, rc),
        line_v(cx + spread, bar_y + CORNER_R, y2 - ARROW_H, rc),
        arrow_down(cx + spread, y2, rc),
    ]), right_sel)


def merge2_sym(layers: Layers, cx: int, y1: int, spread: int, y2: int,
               color: str, left_sel: bool, right_sel: bool):
    """Symmetric 2-way merge to point."""
    bar_y = y1 + (y2 - y1) // 2
    
    lc = color if left_sel else UNSELECTED
    rc = color if right_sel else UNSELECTED
    
    add_dot(layers, cx - spread, y1, lc)
    add_dot(layers, cx + spread, y1, rc)
    
    # Left
    layers.add_conn('\n'.join([
        line_v(cx - spread, y1 + CONN_R, bar_y - CORNER_R, lc),
        corner_dr(cx - spread, bar_y, CORNER_R, lc),
        line_h(cx - spread + CORNER_R, bar_y, cx - CORNER_R, lc),
        corner_rd(cx, bar_y, CORNER_R, lc),
    ]), left_sel)
    
    # Right
    layers.add_conn('\n'.join([
        line_v(cx + spread, y1 + CONN_R, bar_y - CORNER_R, rc),
        corner_dl(cx + spread, bar_y, CORNER_R, rc),
        line_h(cx + CORNER_R, bar_y, cx + spread - CORNER_R, rc),
        corner_ld(cx, bar_y, CORNER_R, rc),
    ]), right_sel)
    
    # Down
    layers.add_conn('\n'.join([
        line_v(cx, bar_y + CORNER_R, y2 - ARROW_H, color),
        arrow_down(cx, y2, color),
    ]), True)


def merge3_sym(layers: Layers, cx: int, y1: int, spread: int, y2: int,
               color: str, left_sel: bool, center_sel: bool, right_sel: bool):
    """Symmetric 3-way merge."""
    bar_y = y1 + (y2 - y1) // 2
    
    lc = color if left_sel else UNSELECTED
    cc = color if center_sel else UNSELECTED
    rc = color if right_sel else UNSELECTED
    
    add_dot(layers, cx - spread, y1, lc)
    add_dot(layers, cx, y1, cc)
    add_dot(layers, cx + spread, y1, rc)
    
    # Left
    layers.add_conn('\n'.join([
        line_v(cx - spread, y1 + CONN_R, bar_y - CORNER_R, lc),
        corner_dr(cx - spread, bar_y, CORNER_R, lc),
        line_h(cx - spread + CORNER_R, bar_y, cx - CORNER_R, lc),
        corner_rd(cx, bar_y, CORNER_R, lc),
    ]), left_sel)
    
    # Center
    layers.add_conn(line_v(cx, y1 + CONN_R, bar_y + CORNER_R, cc), center_sel)
    
    # Right
    layers.add_conn('\n'.join([
        line_v(cx + spread, y1 + CONN_R, bar_y - CORNER_R, rc),
        corner_dl(cx + spread, bar_y, CORNER_R, rc),
        line_h(cx + CORNER_R, bar_y, cx + spread - CORNER_R, rc),
        corner_ld(cx, bar_y, CORNER_R, rc),
    ]), right_sel)
    
    # Down
    layers.add_conn('\n'.join([
        line_v(cx, bar_y + CORNER_R, y2 - ARROW_H, color),
        arrow_down(cx, y2, color),
    ]), True)


def merge2_to_arrow(layers: Layers, cx: int, y1: int, spread: int, end_y: int,
                    color: str, left_sel: bool, right_sel: bool):
    """Merge two branches to final arrow."""
    bar_y = y1 + (end_y - y1) // 2
    
    lc = color if left_sel else UNSELECTED
    rc = color if right_sel else UNSELECTED
    
    add_dot(layers, cx - spread, y1, lc)
    add_dot(layers, cx + spread, y1, rc)
    
    # Left
    layers.add_conn('\n'.join([
        line_v(cx - spread, y1 + CONN_R, bar_y - CORNER_R, lc),
        corner_dr(cx - spread, bar_y, CORNER_R, lc),
        line_h(cx - spread + CORNER_R, bar_y, cx - CORNER_R, lc),
        corner_rd(cx, bar_y, CORNER_R, lc),
    ]), left_sel)
    
    # Right
    layers.add_conn('\n'.join([
        line_v(cx + spread, y1 + CONN_R, bar_y - CORNER_R, rc),
        corner_dl(cx + spread, bar_y, CORNER_R, rc),
        line_h(cx + CORNER_R, bar_y, cx + spread - CORNER_R, rc),
        corner_ld(cx, bar_y, CORNER_R, rc),
    ]), right_sel)
    
    # Down to end
    layers.add_conn('\n'.join([
        line_v(cx, bar_y + CORNER_R, end_y - ARROW_H, color),
        arrow_down(cx, end_y, color),
    ]), True)


def bypass_elbow(layers: Layers, x1: int, y1: int, cx: int, y2: int, 
                 color: str, selected: bool = True):
    """Elbow from x1,y1 to cx,y2 (right then down)."""
    c = color if selected else UNSELECTED
    elbow_y = y1 + 30
    
    add_dot(layers, x1, y1, c)
    layers.add_conn('\n'.join([
        line_v(x1, y1 + CONN_R, elbow_y - CORNER_R, c),
        corner_dr(x1, elbow_y, CORNER_R, c),
        line_h(x1 + CORNER_R, elbow_y, cx - CORNER_R, c),
        corner_rd(cx, elbow_y, CORNER_R, c),
        line_v(cx, elbow_y + CORNER_R, y2 - ARROW_H, c),
        arrow_down(cx, y2, c),
    ]), selected)


# =======================================================================
# MAIN SECTION
# =======================================================================

def inputs_section(data: Dict[str, Any]) -> str:
    """Generate INPUT DECISIONS section with both zoom layers."""
    weld_type = data.get('weld_type', 'B')
    crack_loc = data.get('crack_loc', 'EXT')
    env = data.get('env', 'MARINE')
    cp = data.get('cp', '-850')
    in_weld = data.get('in_weld', True)
    sigma_y = data.get('sigma_y', 555)
    sigma_u = data.get('sigma_u', 625)
    paris_data = data.get('paris', {})
    
    lr_max = (sigma_y + sigma_u) / (2 * sigma_y) if sigma_y > 0 else 1.0
    is_marine = env == 'MARINE'
    
    header = f'''
<text x="30" y="30" fill="#475569" font-size="13" font-weight="700" letter-spacing="0.05em">INPUT DECISIONS</text>
<text x="30" y="50" fill="#94a3b8" font-size="9">Your selections determine how the crack assessment is performed</text>
'''
    
    col1_z0 = _weld_col_z0(weld_type, sigma_y, sigma_u, lr_max)
    col1_z1 = _weld_col_z1(weld_type, sigma_y, sigma_u, lr_max)
    
    col2_z0 = _location_col_z0(crack_loc)
    col2_z1 = _location_col_z1(crack_loc)
    
    col3_z0 = _environment_col_z0(env, cp, in_weld, is_marine, paris_data)
    col3_z1 = _environment_col_z1(env, cp, in_weld, is_marine, paris_data)
    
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
    
    <g transform="translate({INPUT_COL3_X}, {INPUT_CONTENT_Y})">
        <g class="zoom-1-only">{col3_z0}</g>
        <g class="zoom-2">{col3_z1}</g>
    </g>
</g>
'''


# =======================================================================
# COLUMN 1: WELD TYPE
# =======================================================================

def _weld_col_z0(weld_type: str, sigma_y: float, sigma_u: float, lr_max: float) -> str:
    """Weld column - zoom level 0."""
    is_pp = weld_type == 'B'
    layers = Layers()
    cx = INPUT_COL_WIDTH // 2
    
    header = f'''
<text x="{cx}" y="0" fill="{PURPLE}" font-size="11" font-weight="700" text-anchor="middle">① WELD TYPE</text>
<text x="{cx}" y="18" fill="#94a3b8" font-size="8" text-anchor="middle">Determines material properties</text>
'''
    
    # Positions
    box_y = 40
    box_w, box_h = 190, 56
    d_y = box_y + box_h + 45
    d_r = FLOW_DIAMOND_R
    opts_y = d_y + d_r + 50
    pill_w, pill_h = 84, 48
    spread = 58
    res_y = opts_y + pill_h + 60
    res_w, res_h = 170, 60
    out_y = res_y + res_h + 40
    out_w, out_h = 150, 48
    end_y = out_y + out_h + 40
    
    # Elements
    q_svg, q_b = render_box(cx, box_y, box_w, box_h, PURPLE, "What weld connection?", "Joint between pipe segments")
    layers.add_elem(q_svg)
    
    d_svg, d_b = render_diamond(cx, d_y, d_r, AMBER, "Weld type?")
    layers.add_elem(d_svg)
    conn_line(layers, cx, q_b.bottom, d_b.top - GAP, PURPLE)
    
    opt_l_svg, opt_l = render_pill(cx - spread, opts_y, pill_w, pill_h, is_pp, PURPLE, "Type B", "Pipe-Pipe")
    opt_r_svg, opt_r = render_pill(cx + spread, opts_y, pill_w, pill_h, not is_pp, PURPLE, "Type A/C", "Pipe-Flange")
    layers.add_elem(opt_l_svg)
    layers.add_elem(opt_r_svg)
    
    split2_sym(layers, cx, d_b.bottom, spread, opts_y, PURPLE, is_pp, not is_pp)
    
    res_svg, res_b = render_result(cx, res_y, res_w, res_h, PURPLE, 
                                   f"{'PP' if is_pp else 'PF'} Material",
                                   f"σy = {sigma_y:.0f}   σu = {sigma_u:.0f} MPa")
    layers.add_elem(res_svg)
    
    merge2_sym(layers, cx, opts_y + pill_h, spread, res_y, PURPLE, is_pp, not is_pp)
    
    out_svg, out_b = render_output(cx, out_y, out_w, out_h, GREEN, f"Lr_max = {lr_max:.4f}")
    layers.add_elem(out_svg)
    conn_arrow(layers, cx, res_b.bottom, out_b.top, PURPLE)
    
    add_dot(layers, cx, out_b.bottom, GREEN)
    layers.add_conn('\n'.join([
        line_v(cx, out_b.bottom + CONN_R, end_y - ARROW_H, GREEN),
        arrow_down(cx, end_y, GREEN),
    ]), True)
    layers.add_label(f'<text x="{cx + 15}" y="{end_y + 5}" fill="{PURPLE}" font-size="9">-> FAD</text>')
    
    return header + layers.render()


def _weld_col_z1(weld_type: str, sigma_y: float, sigma_u: float, lr_max: float) -> str:
    """Weld column - zoom level 1 (expanded)."""
    is_pp = weld_type == 'B'
    layers = Layers()
    cx = INPUT_COL_WIDTH // 2
    
    header = f'''
<text x="{cx}" y="0" fill="{PURPLE}" font-size="11" font-weight="700" text-anchor="middle">① WELD TYPE</text>
<text x="{cx}" y="18" fill="#94a3b8" font-size="8" text-anchor="middle">Determines material properties</text>
'''
    
    box_y = 40
    box_w, box_h = 200, 60
    d_y = box_y + box_h + 50
    d_r = FLOW_DIAMOND_R + 4
    opts_y = d_y + d_r + 60
    pill_w, pill_h = 96, 66
    spread = 65
    mat_y = opts_y + pill_h + 80
    mat_w, mat_h = 210, 105
    lr_y = mat_y + mat_h + 50
    lr_w, lr_h = 190, 95
    end_y = lr_y + lr_h + 50
    
    q_svg, q_b = render_box(cx, box_y, box_w, box_h, PURPLE, "What weld connection?", "Joint between pipe segments")
    layers.add_elem(q_svg)
    
    d_svg, d_b = render_diamond(cx, d_y, d_r, AMBER, "Weld type?")
    layers.add_elem(d_svg)
    conn_line(layers, cx, q_b.bottom, d_b.top - GAP, PURPLE)
    
    opt_l_svg, opt_l = render_pill_expanded(cx - spread, opts_y, pill_w, pill_h, is_pp, PURPLE, 
                                            "Type B", "Girth Weld", "Both cylindrical", "Pipe-to-pipe")
    opt_r_svg, opt_r = render_pill_expanded(cx + spread, opts_y, pill_w, pill_h, not is_pp, PURPLE,
                                            "Type A/C", "Flange Weld", "Pipe meets flat", "Different stress")
    layers.add_elem(opt_l_svg)
    layers.add_elem(opt_r_svg)
    
    split2_sym(layers, cx, d_b.bottom, spread, opts_y, PURPLE, is_pp, not is_pp)
    
    mat_svg, mat_b = render_material_box(cx, mat_y, mat_w, mat_h, is_pp, sigma_y, sigma_u)
    layers.add_elem(mat_svg)
    
    merge2_sym(layers, cx, opts_y + pill_h, spread, mat_y, PURPLE, is_pp, not is_pp)
    
    lr_svg, lr_b = render_lr_box(cx, lr_y, lr_w, lr_h, lr_max, sigma_y, sigma_u)
    layers.add_elem(lr_svg)
    conn_arrow(layers, cx, mat_b.bottom, lr_b.top, PURPLE)
    
    add_dot(layers, cx, lr_b.bottom, GREEN)
    layers.add_conn('\n'.join([
        line_v(cx, lr_b.bottom + CONN_R, end_y - ARROW_H, GREEN),
        arrow_down(cx, end_y, GREEN),
    ]), True)
    layers.add_label(f'<text x="{cx + 15}" y="{end_y + 5}" fill="{PURPLE}" font-size="9">-> FAD diagram</text>')
    
    return header + layers.render()


# =======================================================================
# COLUMN 2: CRACK LOCATION
# =======================================================================

def _location_col_z0(crack_loc: str) -> str:
    """Location column - zoom level 0."""
    LOC_INFO = {
        'EXT': ('Cylindrical', True, 'M.7.3.4'),
        'INT': ('Cylindrical', True, 'M.7.3.2'),
        'EMB': ('Cylindrical', False, 'M.7.3.6'),
        'PLT': ('Plate', False, 'M.4.1'),
        'EPL': ('Plate', False, 'M.4.3')
    }
    formula, uses_mk, annex = LOC_INFO.get(crack_loc, LOC_INFO['EXT'])
    
    layers = Layers()
    cx = INPUT_COL_WIDTH // 2
    
    header = f'''
<text x="{cx}" y="0" fill="{BLUE}" font-size="11" font-weight="700" text-anchor="middle">② CRACK LOCATION</text>
<text x="{cx}" y="18" fill="#94a3b8" font-size="8" text-anchor="middle">Determines stress intensity equations</text>
'''
    
    box_y = 40
    box_w, box_h = 190, 56
    d_y = box_y + box_h + 45
    d_r = FLOW_DIAMOND_R
    pills_y = d_y + d_r + 35
    pill_w, pill_h = 36, 32
    res_y = pills_y + pill_h + 45
    res_w, res_h = 170, 60
    d2_y = res_y + res_h + 45
    d2_r = FLOW_DIAMOND_SM_R
    mk_y = d2_y + d2_r + 50
    mk_w, mk_h = 76, 38
    spread = 52
    end_y = mk_y + mk_h + 60
    
    q_svg, q_b = render_box(cx, box_y, box_w, box_h, BLUE, "Where is the crack?", "Position on pipe geometry")
    layers.add_elem(q_svg)
    
    d_svg, d_b = render_diamond(cx, d_y, d_r, AMBER, "Location?")
    layers.add_elem(d_svg)
    conn_line(layers, cx, q_b.bottom, d_b.top - GAP, BLUE)
    
    # Location pills row
    locs = ['EXT', 'INT', 'EMB', 'PLT', 'EPL']
    total_w = len(locs) * (pill_w + 4) - 4
    px = cx - total_w // 2
    for loc in locs:
        sel = loc == crack_loc
        p_svg, _ = render_pill_sm(px + pill_w // 2, pills_y, pill_w, pill_h, sel, BLUE, loc)
        layers.add_elem(p_svg)
        px += pill_w + 4
    
    conn_line(layers, cx, d_b.bottom, pills_y - GAP, BLUE)
    
    res_svg, res_b = render_result(cx, res_y, res_w, res_h, BLUE, f"{formula} Formula", f"BS7910 Annex {annex}")
    layers.add_elem(res_svg)
    conn_arrow(layers, cx, pills_y + pill_h, res_b.top, BLUE)
    
    d2_svg, d2_b = render_diamond(cx, d2_y, d2_r, AMBER, "Surface?")
    layers.add_elem(d2_svg)
    conn_arrow(layers, cx, res_b.bottom, d2_b.top, BLUE)
    
    mk_l_svg, mk_l = render_pill_sm(cx - spread, mk_y, mk_w, mk_h, uses_mk, BLUE, "Mk calc")
    mk_r_svg, mk_r = render_pill_sm(cx + spread, mk_y, mk_w, mk_h, not uses_mk, BLUE, "Mk = 1.0")
    layers.add_elem(mk_l_svg)
    layers.add_elem(mk_r_svg)
    
    split2_sym(layers, cx, d2_b.bottom, spread, mk_y, BLUE, uses_mk, not uses_mk)
    merge2_to_arrow(layers, cx, mk_y + mk_h, spread, end_y, BLUE, uses_mk, not uses_mk)
    
    layers.add_label(f'<text x="{cx + 15}" y="{end_y + 5}" fill="{BLUE}" font-size="9">-> K calc</text>')
    
    return header + layers.render()


def _location_col_z1(crack_loc: str) -> str:
    """Location column - zoom level 1 (expanded)."""
    LOC_INFO = {
        'EXT': ('Cylindrical', True, 'M.7.3.4'),
        'INT': ('Cylindrical', True, 'M.7.3.2'),
        'EMB': ('Cylindrical', False, 'M.7.3.6'),
        'PLT': ('Plate', False, 'M.4.1'),
        'EPL': ('Plate', False, 'M.4.3')
    }
    formula, uses_mk, annex = LOC_INFO.get(crack_loc, LOC_INFO['EXT'])
    
    layers = Layers()
    cx = INPUT_COL_WIDTH // 2
    
    header = f'''
<text x="{cx}" y="0" fill="{BLUE}" font-size="11" font-weight="700" text-anchor="middle">② CRACK LOCATION</text>
<text x="{cx}" y="18" fill="#94a3b8" font-size="8" text-anchor="middle">Determines stress intensity equations</text>
'''
    
    box_y = 40
    box_w, box_h = 200, 60
    d_y = box_y + box_h + 50
    d_r = FLOW_DIAMOND_R + 4
    pills_y = d_y + d_r + 40
    pill_w, pill_h = 42, 38
    form_y = pills_y + pill_h + 50
    form_w, form_h = 200, 100
    d2_y = form_y + form_h + 50
    d2_r = FLOW_DIAMOND_SM_R + 4
    mk_y = d2_y + d2_r + 60
    mk_w, mk_h = 92, 68
    spread = 60
    end_y = mk_y + mk_h + 80
    
    q_svg, q_b = render_box(cx, box_y, box_w, box_h, BLUE, "Where is the crack?", "Position on pipe geometry")
    layers.add_elem(q_svg)
    
    d_svg, d_b = render_diamond(cx, d_y, d_r, AMBER, "Location?")
    layers.add_elem(d_svg)
    conn_line(layers, cx, q_b.bottom, d_b.top - GAP, BLUE)
    
    # Pills
    locs = ['EXT', 'INT', 'EMB', 'PLT', 'EPL']
    total_w = len(locs) * (pill_w + 6) - 6
    px = cx - total_w // 2
    for loc in locs:
        sel = loc == crack_loc
        p_svg, _ = render_pill_sm(px + pill_w // 2, pills_y, pill_w, pill_h, sel, BLUE, loc)
        layers.add_elem(p_svg)
        px += pill_w + 6
    
    conn_line(layers, cx, d_b.bottom, pills_y - GAP, BLUE)
    
    form_svg, form_b = render_formula_box(cx, form_y, form_w, form_h, formula, annex)
    layers.add_elem(form_svg)
    conn_arrow(layers, cx, pills_y + pill_h, form_b.top, BLUE)
    
    d2_svg, d2_b = render_diamond(cx, d2_y, d2_r, AMBER, "Surface?")
    layers.add_elem(d2_svg)
    conn_arrow(layers, cx, form_b.bottom, d2_b.top, BLUE)
    
    mk_l_svg, _ = render_mk_box(cx - spread, mk_y, mk_w, mk_h, uses_mk, BLUE,
                                "Mk calc", "Weld toe effect", "Stress conc.", "Mk=f(a/B,L/B)")
    mk_r_svg, _ = render_mk_box(cx + spread, mk_y, mk_w, mk_h, not uses_mk, BLUE,
                                "Mk = 1.0", "No weld effect", "Embedded/remote", "No magnification")
    layers.add_elem(mk_l_svg)
    layers.add_elem(mk_r_svg)
    
    split2_sym(layers, cx, d2_b.bottom, spread, mk_y, BLUE, uses_mk, not uses_mk)
    merge2_to_arrow(layers, cx, mk_y + mk_h, spread, end_y, BLUE, uses_mk, not uses_mk)
    
    layers.add_label(f'<text x="{cx + 15}" y="{end_y + 5}" fill="{BLUE}" font-size="9">-> K calculation</text>')
    
    return header + layers.render()


# =======================================================================
# COLUMN 3: ENVIRONMENT
# =======================================================================

def _environment_col_z0(env: str, cp: str, in_weld: bool, is_marine: bool, paris_data: Dict) -> str:
    """Environment column - zoom level 0."""
    sev = paris_data.get('severity', 'medium')
    m1 = paris_data.get('m1', 3.0)
    m2 = paris_data.get('m2', 3.0)
    dk = paris_data.get('dk_th', 0)
    
    is_free = 'FREE' in str(cp).upper()
    is_850 = '850' in str(cp) and '1100' not in str(cp)
    is_1100 = '1100' in str(cp)
    
    layers = Layers()
    cx = INPUT_COL_WIDTH // 2
    
    header = f'''
<text x="{cx}" y="0" fill="{CYAN}" font-size="11" font-weight="700" text-anchor="middle">③ ENVIRONMENT</text>
<text x="{cx}" y="18" fill="#94a3b8" font-size="8" text-anchor="middle">Determines crack growth rate</text>
'''
    
    box_y = 40
    box_w, box_h = 190, 56
    d_y = box_y + box_h + 45
    d_r = FLOW_DIAMOND_R
    opts_y = d_y + d_r + 50
    pill_w, pill_h = 76, 44
    spread = 52
    
    # Marine subflow positions
    cp_d_y = opts_y + pill_h + 50
    cp_r = FLOW_DIAMOND_SM_R
    cp_opts_y = cp_d_y + cp_r + 45
    cp_h = 30
    cp_spread = 44
    
    weld_d_y = cp_opts_y + cp_h + 50
    weld_r = FLOW_DIAMOND_SM_R
    weld_opts_y = weld_d_y + weld_r + 45
    weld_h = 32
    weld_spread = 35
    
    paris_y = weld_opts_y + weld_h + 70
    paris_w, paris_h = 190, 72
    end_y = paris_y + paris_h + 40
    
    q_svg, q_b = render_box(cx, box_y, box_w, box_h, CYAN, "Operating environment?", "Corrosion affects fatigue life")
    layers.add_elem(q_svg)
    
    d_svg, d_b = render_diamond(cx, d_y, d_r, AMBER, "Environment?")
    layers.add_elem(d_svg)
    conn_line(layers, cx, q_b.bottom, d_b.top - GAP, CYAN)
    
    air_svg, air_b = render_pill_sm(cx - spread, opts_y, pill_w, pill_h, not is_marine, CYAN, "AIR")
    marine_svg, marine_b = render_pill_sm(cx + spread, opts_y, pill_w, pill_h, is_marine, CYAN, "MARINE")
    layers.add_elem(air_svg)
    layers.add_elem(marine_svg)
    
    split2_sym(layers, cx, d_b.bottom, spread, opts_y, CYAN, not is_marine, is_marine)
    
    paris_svg, paris_b = render_paris(cx, paris_y, paris_w, paris_h, CYAN, sev, m1, m2, dk)
    layers.add_elem(paris_svg)
    
    # AIR bypass
    bypass_elbow(layers, cx - spread, opts_y + pill_h, cx, paris_y, 
                 CYAN if not is_marine else UNSELECTED, not is_marine)
    
    # MARINE subflow
    if is_marine:
        # CP diamond
        cp_d_svg, cp_d_b = render_diamond(cx + spread, cp_d_y, cp_r, AMBER, "CP?")
        layers.add_elem(cp_d_svg)
        conn_arrow(layers, cx + spread, opts_y + pill_h, cp_d_b.top, CYAN)
        
        # CP pills
        cp_free_svg, _ = render_pill_sm(cx + spread - cp_spread, cp_opts_y, 36, cp_h, is_free, CYAN, "FREE")
        cp_850_svg, _ = render_pill_sm(cx + spread, cp_opts_y, 36, cp_h, is_850, CYAN, "-850")
        cp_1100_svg, _ = render_pill_sm(cx + spread + cp_spread, cp_opts_y, 36, cp_h, is_1100, CYAN, "-1100")
        layers.add_elem(cp_free_svg)
        layers.add_elem(cp_850_svg)
        layers.add_elem(cp_1100_svg)
        
        split3_sym(layers, cx + spread, cp_d_b.bottom, cp_spread, cp_opts_y, CYAN, is_free, is_850, is_1100)
        
        # Weld diamond
        weld_d_svg, weld_d_b = render_diamond(cx + spread, weld_d_y, weld_r, PURPLE, "In weld?")
        layers.add_elem(weld_d_svg)
        
        merge3_sym(layers, cx + spread, cp_opts_y + cp_h, cp_spread, weld_d_b.top, CYAN, is_free, is_850, is_1100)
        
        # Weld pills
        w_yes_svg, _ = render_pill_sm(cx + spread - weld_spread, weld_opts_y, 44, weld_h, in_weld, PURPLE, "YES")
        w_no_svg, _ = render_pill_sm(cx + spread + weld_spread, weld_opts_y, 44, weld_h, not in_weld, PURPLE, "NO")
        layers.add_elem(w_yes_svg)
        layers.add_elem(w_no_svg)
        
        split2_sym(layers, cx + spread, weld_d_b.bottom, weld_spread, weld_opts_y, PURPLE, in_weld, not in_weld)
        
        # Merge to paris with corner
        _merge2_corner_to(layers, cx + spread, weld_opts_y + weld_h, weld_spread, cx, paris_y, CYAN, in_weld, not in_weld)
    
    # End arrow
    add_dot(layers, cx, paris_b.bottom, CYAN)
    layers.add_conn('\n'.join([
        line_v(cx, paris_b.bottom + CONN_R, end_y - ARROW_H, CYAN),
        arrow_down(cx, end_y, CYAN),
    ]), True)
    layers.add_label(f'<text x="{cx + 15}" y="{end_y + 5}" fill="{CYAN}" font-size="9">-> da/dN</text>')
    
    return header + layers.render()


def _merge2_corner_to(layers: Layers, cx: int, y1: int, spread: int, 
                      tgt_x: int, tgt_y: int, color: str, left_sel: bool, right_sel: bool):
    """Merge two branches, then corner to different X."""
    bar_y = y1 + 30
    corner_y = tgt_y - 40
    
    lc = color if left_sel else UNSELECTED
    rc = color if right_sel else UNSELECTED
    
    add_dot(layers, cx - spread, y1, lc)
    add_dot(layers, cx + spread, y1, rc)
    
    # Left
    layers.add_conn('\n'.join([
        line_v(cx - spread, y1 + CONN_R, bar_y - CORNER_R, lc),
        corner_dr(cx - spread, bar_y, CORNER_R, lc),
        line_h(cx - spread + CORNER_R, bar_y, cx - CORNER_R, lc),
        corner_rd(cx, bar_y, CORNER_R, lc),
    ]), left_sel)
    
    # Right
    layers.add_conn('\n'.join([
        line_v(cx + spread, y1 + CONN_R, bar_y - CORNER_R, rc),
        corner_dl(cx + spread, bar_y, CORNER_R, rc),
        line_h(cx + CORNER_R, bar_y, cx + spread - CORNER_R, rc),
        corner_ld(cx, bar_y, CORNER_R, rc),
    ]), right_sel)
    
    # Corner to target
    layers.add_conn('\n'.join([
        line_v(cx, bar_y + CORNER_R, corner_y - CORNER_R, color),
        corner_dl(cx, corner_y, CORNER_R, color),
        line_h(tgt_x + CORNER_R, corner_y, cx - CORNER_R, color),
        corner_ld(tgt_x, corner_y, CORNER_R, color),
        line_v(tgt_x, corner_y + CORNER_R, tgt_y - ARROW_H, color),
        arrow_down(tgt_x, tgt_y, color),
    ]), True)


def _environment_col_z1(env: str, cp: str, in_weld: bool, is_marine: bool, paris_data: Dict) -> str:
    """Environment column - zoom level 1 (expanded)."""
    sev = paris_data.get('severity', 'medium')
    m1 = paris_data.get('m1', 3.0)
    m2 = paris_data.get('m2', 3.0)
    dk = paris_data.get('dk_th', 0)
    
    is_free = 'FREE' in str(cp).upper()
    is_850 = '850' in str(cp) and '1100' not in str(cp)
    is_1100 = '1100' in str(cp)
    
    layers = Layers()
    cx = INPUT_COL_WIDTH // 2
    
    header = f'''
<text x="{cx}" y="0" fill="{CYAN}" font-size="11" font-weight="700" text-anchor="middle">③ ENVIRONMENT</text>
<text x="{cx}" y="18" fill="#94a3b8" font-size="8" text-anchor="middle">Determines crack growth rate</text>
'''
    
    box_y = 40
    box_w, box_h = 200, 60
    d_y = box_y + box_h + 50
    d_r = FLOW_DIAMOND_R + 4
    opts_y = d_y + d_r + 55
    pill_w, pill_h = 84, 60
    spread = 58
    
    # Marine subflow
    cp_d_y = opts_y + pill_h + 55
    cp_r = FLOW_DIAMOND_SM_R + 2
    cp_opts_y = cp_d_y + cp_r + 50
    cp_w, cp_h = 40, 46
    cp_spread = 48
    
    weld_d_y = cp_opts_y + cp_h + 55
    weld_r = FLOW_DIAMOND_SM_R + 2
    weld_opts_y = weld_d_y + weld_r + 50
    weld_w, weld_h = 50, 44
    weld_spread = 38
    
    paris_y = weld_opts_y + weld_h + 90
    paris_w, paris_h = 220, 125
    end_y = paris_y + paris_h + 50
    
    q_svg, q_b = render_box(cx, box_y, box_w, box_h, CYAN, "Operating environment?", "Corrosion affects fatigue life")
    layers.add_elem(q_svg)
    
    d_svg, d_b = render_diamond(cx, d_y, d_r, AMBER, "Environment?")
    layers.add_elem(d_svg)
    conn_line(layers, cx, q_b.bottom, d_b.top - GAP, CYAN)
    
    air_svg, _ = render_pill_expanded(cx - spread, opts_y, pill_w, pill_h, not is_marine, CYAN,
                                      "AIR", "Dry/Indoor", "Standard fatigue", "No corrosion")
    marine_svg, _ = render_pill_expanded(cx + spread, opts_y, pill_w, pill_h, is_marine, CYAN,
                                         "MARINE", "Seawater", "Corrosion fatigue", "Faster growth")
    layers.add_elem(air_svg)
    layers.add_elem(marine_svg)
    
    split2_sym(layers, cx, d_b.bottom, spread, opts_y, CYAN, not is_marine, is_marine)
    
    paris_svg, paris_b = render_paris_expanded(cx, paris_y, paris_w, paris_h, CYAN, sev, m1, m2, dk)
    layers.add_elem(paris_svg)
    
    # AIR bypass
    bypass_elbow(layers, cx - spread, opts_y + pill_h, cx, paris_y,
                 CYAN if not is_marine else UNSELECTED, not is_marine)
    
    # MARINE subflow
    if is_marine:
        cp_d_svg, cp_d_b = render_diamond(cx + spread, cp_d_y, cp_r, AMBER, "CP level?")
        layers.add_elem(cp_d_svg)
        conn_arrow(layers, cx + spread, opts_y + pill_h, cp_d_b.top, CYAN)
        
        # Expanded CP pills
        def cp_exp(x, y, t, sel, l1, l2):
            b = Bounds(x - cp_w // 2, y, cp_w, cp_h)
            f = f'{CYAN}15' if sel else '#f8fafc'
            s = CYAN if sel else '#e2e8f0'
            tc = CYAN if sel else '#94a3b8'
            return f'''<g transform="translate({b.x},{b.y})">
<rect width="{cp_w}" height="{cp_h}" rx="4" fill="{f}" stroke="{s}" stroke-width="{'1.5' if sel else '1'}"/>
<text x="{cp_w//2}" y="{PAD_SM+8}" fill="{tc}" font-size="7" text-anchor="middle" font-weight="{'600' if sel else '400'}">{t}</text>
<text x="{cp_w//2}" y="{PAD_SM+20}" fill="#94a3b8" font-size="5" text-anchor="middle">{l1}</text>
<text x="{cp_w//2}" y="{PAD_SM+30}" fill="#94a3b8" font-size="5" text-anchor="middle">{l2}</text>
</g>''', b
        
        cp_free_svg, _ = cp_exp(cx + spread - cp_spread, cp_opts_y, "FREE", is_free, "No protect", "Fastest")
        cp_850_svg, _ = cp_exp(cx + spread, cp_opts_y, "-850", is_850, "Standard", "Normal")
        cp_1100_svg, _ = cp_exp(cx + spread + cp_spread, cp_opts_y, "-1100", is_1100, "Over-prot", "H₂ risk")
        layers.add_elem(cp_free_svg)
        layers.add_elem(cp_850_svg)
        layers.add_elem(cp_1100_svg)
        
        split3_sym(layers, cx + spread, cp_d_b.bottom, cp_spread, cp_opts_y, CYAN, is_free, is_850, is_1100)
        
        weld_d_svg, weld_d_b = render_diamond(cx + spread, weld_d_y, weld_r, PURPLE, "In weld?")
        layers.add_elem(weld_d_svg)
        
        merge3_sym(layers, cx + spread, cp_opts_y + cp_h, cp_spread, weld_d_b.top, CYAN, is_free, is_850, is_1100)
        
        # Expanded weld pills
        def yn_exp(x, y, t, sel, desc):
            b = Bounds(x - weld_w // 2, y, weld_w, weld_h)
            f = f'{PURPLE}15' if sel else '#f8fafc'
            s = PURPLE if sel else '#e2e8f0'
            tc = PURPLE if sel else '#94a3b8'
            return f'''<g transform="translate({b.x},{b.y})">
<rect width="{weld_w}" height="{weld_h}" rx="5" fill="{f}" stroke="{s}" stroke-width="{'1.5' if sel else '1'}"/>
<text x="{weld_w//2}" y="{PAD_SM+10}" fill="{tc}" font-size="8" text-anchor="middle" font-weight="{'600' if sel else '400'}">{t}</text>
<text x="{weld_w//2}" y="{PAD_SM+24}" fill="#94a3b8" font-size="6" text-anchor="middle">{desc}</text>
</g>''', b
        
        w_yes_svg, _ = yn_exp(cx + spread - weld_spread, weld_opts_y, "YES", in_weld, "Weld metal")
        w_no_svg, _ = yn_exp(cx + spread + weld_spread, weld_opts_y, "NO", not in_weld, "Parent")
        layers.add_elem(w_yes_svg)
        layers.add_elem(w_no_svg)
        
        split2_sym(layers, cx + spread, weld_d_b.bottom, weld_spread, weld_opts_y, PURPLE, in_weld, not in_weld)
        
        _merge2_corner_to(layers, cx + spread, weld_opts_y + weld_h, weld_spread, cx, paris_y, CYAN, in_weld, not in_weld)
    
    # End
    add_dot(layers, cx, paris_b.bottom, CYAN)
    layers.add_conn('\n'.join([
        line_v(cx, paris_b.bottom + CONN_R, end_y - ARROW_H, CYAN),
        arrow_down(cx, end_y, CYAN),
    ]), True)
    layers.add_label(f'<text x="{cx + 15}" y="{end_y + 5}" fill="{CYAN}" font-size="9">-> crack growth</text>')
    
    return header + layers.render()