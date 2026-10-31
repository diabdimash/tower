# """
# Column 3: ENVIRONMENT
# Operating environment -> CP level -> Weld zone -> Paris law parameters

# INPUTS: env ('AIR' or 'MARINE'), cp (CP level), in_weld (bool)
# PARAMETERS: paris_data (m1, m2, dk_th, severity)
# OUTPUT: Paris law crack growth parameters

# NO DEPENDENCIES on other columns.
# This column's output determines crack growth rate in the main loop.
# """

# from typing import Dict, Any
# from .layout import (
#     INPUT_COL_WIDTH,
#     FLOW_DIAMOND_R, FLOW_DIAMOND_SM_R,
#     GAP, CONN_R, ARROW_H, PAD_SM,
#     Bounds,
# )
# from .flow import Layers, line_v, arrow_down, CYAN, AMBER, PURPLE, UNSELECTED
# from .input_helpers import (
#     add_dot, conn_line, conn_arrow,
#     render_box, render_diamond, render_pill_sm, render_pill_expanded,
#     render_paris, render_paris_expanded,
#     split2_sym, split3_sym, merge3_sym, bypass_elbow, merge2_corner_to,
# )


# def environment_col_z0(env: str, cp: str, in_weld: bool, is_marine: bool, paris_data: Dict) -> str:
#     """Environment column - zoom level 0 (compact)."""
#     sev = paris_data.get('severity', 'medium')
#     m1 = paris_data.get('m1', 3.0)
#     m2 = paris_data.get('m2', 3.0)
#     dk = paris_data.get('dk_th', 0)
    
#     is_free = 'FREE' in str(cp).upper()
#     is_850 = '850' in str(cp) and '1100' not in str(cp)
#     is_1100 = '1100' in str(cp)
    
#     layers = Layers()
#     cx = INPUT_COL_WIDTH // 2
    
#     header = f'''
# <text x="{cx}" y="0" fill="{CYAN}" font-size="11" font-weight="700" text-anchor="middle">③ ENVIRONMENT</text>
# <text x="{cx}" y="18" fill="#94a3b8" font-size="8" text-anchor="middle">Determines crack growth rate</text>
# '''
    
#     box_y = 40
#     box_w, box_h = 190, 56
#     d_y = box_y + box_h + 45
#     d_r = FLOW_DIAMOND_R
#     opts_y = d_y + d_r + 50
#     pill_w, pill_h = 76, 44
#     spread = 52
    
#     # Marine subflow positions
#     cp_d_y = opts_y + pill_h + 50
#     cp_r = FLOW_DIAMOND_SM_R
#     cp_opts_y = cp_d_y + cp_r + 45
#     cp_h = 30
#     cp_spread = 44
    
#     weld_d_y = cp_opts_y + cp_h + 50
#     weld_r = FLOW_DIAMOND_SM_R
#     weld_opts_y = weld_d_y + weld_r + 45
#     weld_h = 32
#     weld_spread = 35
    
#     paris_y = weld_opts_y + weld_h + 70
#     paris_w, paris_h = 190, 72
#     end_y = paris_y + paris_h + 40
    
#     q_svg, q_b = render_box(cx, box_y, box_w, box_h, CYAN, "Operating environment?", "Corrosion affects fatigue life")
#     layers.add_elem(q_svg)
    
#     d_svg, d_b = render_diamond(cx, d_y, d_r, AMBER, "Environment?")
#     layers.add_elem(d_svg)
#     conn_line(layers, cx, q_b.bottom, d_b.top - GAP, CYAN)
    
#     air_svg, air_b = render_pill_sm(cx - spread, opts_y, pill_w, pill_h, not is_marine, CYAN, "AIR")
#     marine_svg, marine_b = render_pill_sm(cx + spread, opts_y, pill_w, pill_h, is_marine, CYAN, "MARINE")
#     layers.add_elem(air_svg)
#     layers.add_elem(marine_svg)
    
#     split2_sym(layers, cx, d_b.bottom, spread, opts_y, CYAN, not is_marine, is_marine)
    
#     paris_svg, paris_b = render_paris(cx, paris_y, paris_w, paris_h, CYAN, sev, m1, m2, dk)
#     layers.add_elem(paris_svg)
    
#     # AIR bypass
#     bypass_elbow(layers, cx - spread, opts_y + pill_h, cx, paris_y, 
#                  CYAN if not is_marine else UNSELECTED, not is_marine)
    
#     # MARINE subflow
#     if is_marine:
#         # CP diamond
#         cp_d_svg, cp_d_b = render_diamond(cx + spread, cp_d_y, cp_r, AMBER, "CP?")
#         layers.add_elem(cp_d_svg)
#         conn_arrow(layers, cx + spread, opts_y + pill_h, cp_d_b.top, CYAN)
        
#         # CP pills
#         cp_free_svg, _ = render_pill_sm(cx + spread - cp_spread, cp_opts_y, 36, cp_h, is_free, CYAN, "FREE")
#         cp_850_svg, _ = render_pill_sm(cx + spread, cp_opts_y, 36, cp_h, is_850, CYAN, "-850")
#         cp_1100_svg, _ = render_pill_sm(cx + spread + cp_spread, cp_opts_y, 36, cp_h, is_1100, CYAN, "-1100")
#         layers.add_elem(cp_free_svg)
#         layers.add_elem(cp_850_svg)
#         layers.add_elem(cp_1100_svg)
        
#         split3_sym(layers, cx + spread, cp_d_b.bottom, cp_spread, cp_opts_y, CYAN, is_free, is_850, is_1100)
        
#         # Weld diamond
#         weld_d_svg, weld_d_b = render_diamond(cx + spread, weld_d_y, weld_r, PURPLE, "In weld?")
#         layers.add_elem(weld_d_svg)
        
#         merge3_sym(layers, cx + spread, cp_opts_y + cp_h, cp_spread, weld_d_b.top, CYAN, is_free, is_850, is_1100)
        
#         # Weld pills
#         w_yes_svg, _ = render_pill_sm(cx + spread - weld_spread, weld_opts_y, 44, weld_h, in_weld, PURPLE, "YES")
#         w_no_svg, _ = render_pill_sm(cx + spread + weld_spread, weld_opts_y, 44, weld_h, not in_weld, PURPLE, "NO")
#         layers.add_elem(w_yes_svg)
#         layers.add_elem(w_no_svg)
        
#         split2_sym(layers, cx + spread, weld_d_b.bottom, weld_spread, weld_opts_y, PURPLE, in_weld, not in_weld)
        
#         # Merge to paris with corner
#         merge2_corner_to(layers, cx + spread, weld_opts_y + weld_h, weld_spread, cx, paris_y, CYAN, in_weld, not in_weld)
    
#     # End arrow
#     add_dot(layers, cx, paris_b.bottom, CYAN)
#     layers.add_conn('\n'.join([
#         line_v(cx, paris_b.bottom + CONN_R, end_y - ARROW_H, CYAN),
#         arrow_down(cx, end_y, CYAN),
#     ]), True)
#     layers.add_label(f'<text x="{cx + 15}" y="{end_y + 5}" fill="{CYAN}" font-size="9">-> da/dN</text>')
    
#     return header + layers.render()


# def environment_col_z1(env: str, cp: str, in_weld: bool, is_marine: bool, paris_data: Dict) -> str:
#     """Environment column - zoom level 1 (expanded)."""
#     sev = paris_data.get('severity', 'medium')
#     m1 = paris_data.get('m1', 3.0)
#     m2 = paris_data.get('m2', 3.0)
#     dk = paris_data.get('dk_th', 0)
    
#     is_free = 'FREE' in str(cp).upper()
#     is_850 = '850' in str(cp) and '1100' not in str(cp)
#     is_1100 = '1100' in str(cp)
    
#     layers = Layers()
#     cx = INPUT_COL_WIDTH // 2
    
#     header = f'''
# <text x="{cx}" y="0" fill="{CYAN}" font-size="11" font-weight="700" text-anchor="middle">③ ENVIRONMENT</text>
# <text x="{cx}" y="18" fill="#94a3b8" font-size="8" text-anchor="middle">Determines crack growth rate</text>
# '''
    
#     box_y = 40
#     box_w, box_h = 200, 60
#     d_y = box_y + box_h + 50
#     d_r = FLOW_DIAMOND_R + 4
#     opts_y = d_y + d_r + 55
#     pill_w, pill_h = 84, 60
#     spread = 58
    
#     # Marine subflow
#     cp_d_y = opts_y + pill_h + 55
#     cp_r = FLOW_DIAMOND_SM_R + 2
#     cp_opts_y = cp_d_y + cp_r + 50
#     cp_w, cp_h = 40, 46
#     cp_spread = 48
    
#     weld_d_y = cp_opts_y + cp_h + 55
#     weld_r = FLOW_DIAMOND_SM_R + 2
#     weld_opts_y = weld_d_y + weld_r + 50
#     weld_w, weld_h = 50, 44
#     weld_spread = 38
    
#     paris_y = weld_opts_y + weld_h + 90
#     paris_w, paris_h = 220, 125
#     end_y = paris_y + paris_h + 50
    
#     q_svg, q_b = render_box(cx, box_y, box_w, box_h, CYAN, "Operating environment?", "Corrosion affects fatigue life")
#     layers.add_elem(q_svg)
    
#     d_svg, d_b = render_diamond(cx, d_y, d_r, AMBER, "Environment?")
#     layers.add_elem(d_svg)
#     conn_line(layers, cx, q_b.bottom, d_b.top - GAP, CYAN)
    
#     air_svg, _ = render_pill_expanded(cx - spread, opts_y, pill_w, pill_h, not is_marine, CYAN,
#                                       "AIR", "Dry/Indoor", "Standard fatigue", "No corrosion")
#     marine_svg, _ = render_pill_expanded(cx + spread, opts_y, pill_w, pill_h, is_marine, CYAN,
#                                          "MARINE", "Seawater", "Corrosion fatigue", "Faster growth")
#     layers.add_elem(air_svg)
#     layers.add_elem(marine_svg)
    
#     split2_sym(layers, cx, d_b.bottom, spread, opts_y, CYAN, not is_marine, is_marine)
    
#     paris_svg, paris_b = render_paris_expanded(cx, paris_y, paris_w, paris_h, CYAN, sev, m1, m2, dk)
#     layers.add_elem(paris_svg)
    
#     # AIR bypass
#     bypass_elbow(layers, cx - spread, opts_y + pill_h, cx, paris_y,
#                  CYAN if not is_marine else UNSELECTED, not is_marine)
    
#     # MARINE subflow
#     if is_marine:
#         cp_d_svg, cp_d_b = render_diamond(cx + spread, cp_d_y, cp_r, AMBER, "CP level?")
#         layers.add_elem(cp_d_svg)
#         conn_arrow(layers, cx + spread, opts_y + pill_h, cp_d_b.top, CYAN)
        
#         # Expanded CP pills
#         from .layout import Bounds
#         def cp_exp(x, y, t, sel, l1, l2):
#             b = Bounds(x - cp_w // 2, y, cp_w, cp_h)
#             f = f'{CYAN}15' if sel else '#f8fafc'
#             s = CYAN if sel else '#e2e8f0'
#             tc = CYAN if sel else '#94a3b8'
#             return f'''<g transform="translate({b.x},{b.y})">
# <rect width="{cp_w}" height="{cp_h}" rx="4" fill="{f}" stroke="{s}" stroke-width="{'1.5' if sel else '1'}"/>
# <text x="{cp_w//2}" y="{PAD_SM+8}" fill="{tc}" font-size="7" text-anchor="middle" font-weight="{'600' if sel else '400'}">{t}</text>
# <text x="{cp_w//2}" y="{PAD_SM+20}" fill="#94a3b8" font-size="5" text-anchor="middle">{l1}</text>
# <text x="{cp_w//2}" y="{PAD_SM+30}" fill="#94a3b8" font-size="5" text-anchor="middle">{l2}</text>
# </g>''', b
        
#         cp_free_svg, _ = cp_exp(cx + spread - cp_spread, cp_opts_y, "FREE", is_free, "No protect", "Fastest")
#         cp_850_svg, _ = cp_exp(cx + spread, cp_opts_y, "-850", is_850, "Standard", "Normal")
#         cp_1100_svg, _ = cp_exp(cx + spread + cp_spread, cp_opts_y, "-1100", is_1100, "Over-prot", "H₂ risk")
#         layers.add_elem(cp_free_svg)
#         layers.add_elem(cp_850_svg)
#         layers.add_elem(cp_1100_svg)
        
#         split3_sym(layers, cx + spread, cp_d_b.bottom, cp_spread, cp_opts_y, CYAN, is_free, is_850, is_1100)
        
#         weld_d_svg, weld_d_b = render_diamond(cx + spread, weld_d_y, weld_r, PURPLE, "In weld?")
#         layers.add_elem(weld_d_svg)
        
#         merge3_sym(layers, cx + spread, cp_opts_y + cp_h, cp_spread, weld_d_b.top, CYAN, is_free, is_850, is_1100)
        
#         # Expanded weld pills
#         def yn_exp(x, y, t, sel, desc):
#             b = Bounds(x - weld_w // 2, y, weld_w, weld_h)
#             f = f'{PURPLE}15' if sel else '#f8fafc'
#             s = PURPLE if sel else '#e2e8f0'
#             tc = PURPLE if sel else '#94a3b8'
#             return f'''<g transform="translate({b.x},{b.y})">
# <rect width="{weld_w}" height="{weld_h}" rx="5" fill="{f}" stroke="{s}" stroke-width="{'1.5' if sel else '1'}"/>
# <text x="{weld_w//2}" y="{PAD_SM+10}" fill="{tc}" font-size="8" text-anchor="middle" font-weight="{'600' if sel else '400'}">{t}</text>
# <text x="{weld_w//2}" y="{PAD_SM+24}" fill="#94a3b8" font-size="6" text-anchor="middle">{desc}</text>
# </g>''', b
        
#         w_yes_svg, _ = yn_exp(cx + spread - weld_spread, weld_opts_y, "YES", in_weld, "Weld metal")
#         w_no_svg, _ = yn_exp(cx + spread + weld_spread, weld_opts_y, "NO", not in_weld, "Parent")
#         layers.add_elem(w_yes_svg)
#         layers.add_elem(w_no_svg)
        
#         split2_sym(layers, cx + spread, weld_d_b.bottom, weld_spread, weld_opts_y, PURPLE, in_weld, not in_weld)
        
#         merge2_corner_to(layers, cx + spread, weld_opts_y + weld_h, weld_spread, cx, paris_y, CYAN, in_weld, not in_weld)
    
#     # End
#     add_dot(layers, cx, paris_b.bottom, CYAN)
#     layers.add_conn('\n'.join([
#         line_v(cx, paris_b.bottom + CONN_R, end_y - ARROW_H, CYAN),
#         arrow_down(cx, end_y, CYAN),
#     ]), True)
#     layers.add_label(f'<text x="{cx + 15}" y="{end_y + 5}" fill="{CYAN}" font-size="9">-> crack growth</text>')
    
#     return header + layers.render()





"""
Column 5: ENVIRONMENT
Operating environment -> CP level -> Weld zone -> Paris law parameters

INPUTS: env ('AIR' or 'MARINE'), cp (CP level), in_weld (bool)
PARAMETERS: paris_data (m1, m2, dk_th, severity)
OUTPUT: Paris law crack growth parameters

NO DEPENDENCIES on other columns.
This column's output determines crack growth rate in the main loop.
"""

from typing import Dict, Any
from .layout import (
    INPUT_COL_WIDTH,
    FLOW_DIAMOND_R, FLOW_DIAMOND_SM_R,
    GAP, CONN_R, ARROW_H, PAD_SM,
    Bounds,
)
from .flow import Layers, line_v, line_h, arrow_down, CYAN, AMBER, PURPLE, UNSELECTED, corner_dl, corner_ld, corner_dr, corner_rd, CORNER_R
from .input_helpers import (
    add_dot, conn_line, conn_arrow, CONN_R,
    render_box, render_diamond, render_pill_sm, render_pill_expanded,
    render_paris, render_paris_expanded,
    split2_sym, split3_sym, merge3_sym, bypass_elbow, merge2_corner_to,
)


def environment_col_z0(env: str, cp: str, in_weld: bool, is_marine: bool, paris_data: Dict) -> str:
    """Environment column - zoom level 0 (compact)."""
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
    d_y = box_y + box_h + 55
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
    # paris_w, paris_h = 190, 72
    # end_y = paris_y + paris_h + 40
    
    q_svg, q_b = render_box(cx, box_y, box_w, box_h, CYAN, "Operating environment?", "Corrosion affects fatigue life")
    layers.add_elem(q_svg)
    
    d_svg, d_b = render_diamond(cx, d_y, d_r, AMBER, "Environment?")
    layers.add_elem(d_svg)
    conn_arrow(layers, cx, q_b.bottom, d_b.top, CYAN)
    
    air_svg, air_b = render_pill_sm(cx - spread, opts_y, pill_w, pill_h, not is_marine, CYAN, "AIR")
    marine_svg, marine_b = render_pill_sm(cx + spread, opts_y, pill_w, pill_h, is_marine, CYAN, "MARINE")
    layers.add_elem(air_svg)
    layers.add_elem(marine_svg)
    
    split2_sym(layers, cx, d_b.bottom, spread, opts_y, CYAN, not is_marine, is_marine)
    
    # paris_svg, paris_b = render_paris(cx, paris_y, paris_w, paris_h, CYAN, sev, m1, m2, dk)
    # layers.add_elem(paris_svg)
    
    # AIR bypass - simple: straight down then curve to paris
    air_c = CYAN if not is_marine else UNSELECTED
    air_x = cx - spread
    merge_y = paris_y - 25  # Where it joins before paris
    
    add_dot(layers, air_x, opts_y + pill_h, air_c)
    layers.add_conn('\n'.join([
        line_v(air_x, opts_y + pill_h + CONN_R, merge_y - CORNER_R, air_c),
        corner_dr(air_x, merge_y, CORNER_R, air_c),
        line_h(air_x + CORNER_R, merge_y, cx - CORNER_R, air_c),
        corner_rd(cx, merge_y, CORNER_R, air_c),
        line_v(cx, merge_y + CORNER_R, paris_y - ARROW_H, air_c),
        arrow_down(cx, paris_y, air_c),
    ]), not is_marine)
    
    # MARINE subflow - ALWAYS show, grayed out if AIR selected
    marine_c = CYAN if is_marine else UNSELECTED
    cp_free_c = CYAN if (is_marine and is_free) else UNSELECTED
    cp_850_c = CYAN if (is_marine and is_850) else UNSELECTED
    cp_1100_c = CYAN if (is_marine and is_1100) else UNSELECTED
    weld_yes_c = PURPLE if (is_marine and in_weld) else UNSELECTED
    weld_no_c = PURPLE if (is_marine and not in_weld) else UNSELECTED
    
    # CP diamond
    cp_d_svg, cp_d_b = render_diamond(cx + spread, cp_d_y, cp_r, AMBER if is_marine else '#e2e8f0', "CP?")
    layers.add_elem(cp_d_svg)
    conn_arrow(layers, cx + spread, opts_y + pill_h, cp_d_b.top, marine_c)
    
    # CP pills
    cp_free_svg, _ = render_pill_sm(cx + spread - cp_spread, cp_opts_y, 36, cp_h, is_marine and is_free, CYAN, "FREE")
    cp_850_svg, _ = render_pill_sm(cx + spread, cp_opts_y, 36, cp_h, is_marine and is_850, CYAN, "-850")
    cp_1100_svg, _ = render_pill_sm(cx + spread + cp_spread, cp_opts_y, 36, cp_h, is_marine and is_1100, CYAN, "-1100")
    layers.add_elem(cp_free_svg)
    layers.add_elem(cp_850_svg)
    layers.add_elem(cp_1100_svg)
    
    split3_sym(layers, cx + spread, cp_d_b.bottom, cp_spread, cp_opts_y, marine_c, 
               is_marine and is_free, is_marine and is_850, is_marine and is_1100)
    
    # Weld diamond
    weld_d_svg, weld_d_b = render_diamond(cx + spread, weld_d_y, weld_r, PURPLE if is_marine else '#e2e8f0', "In weld?")
    layers.add_elem(weld_d_svg)
    
    merge3_sym(layers, cx + spread, cp_opts_y + cp_h, cp_spread, weld_d_b.top, marine_c,
               is_marine and is_free, is_marine and is_850, is_marine and is_1100)
    
    # Weld pills
    w_yes_svg, _ = render_pill_sm(cx + spread - weld_spread, weld_opts_y, 44, weld_h, is_marine and in_weld, PURPLE, "YES")
    w_no_svg, _ = render_pill_sm(cx + spread + weld_spread, weld_opts_y, 44, weld_h, is_marine and not in_weld, PURPLE, "NO")
    layers.add_elem(w_yes_svg)
    layers.add_elem(w_no_svg)
    
    split2_sym(layers, cx + spread, weld_d_b.bottom, weld_spread, weld_opts_y, 
               PURPLE if is_marine else UNSELECTED, is_marine and in_weld, is_marine and not in_weld)
    
    # Merge to paris
    merge2_corner_to(layers, cx + spread, weld_opts_y + weld_h, weld_spread, cx, paris_y, 
                     marine_c, is_marine and in_weld, is_marine and not in_weld)
    
    # End arrow
    # add_dot(layers, cx, paris_b.bottom, CYAN)
    # layers.add_conn('\n'.join([
    #     line_v(cx, paris_b.bottom + CONN_R, end_y - ARROW_H, CYAN),
    #     arrow_down(cx, end_y, CYAN),
    # ]), True)
    # layers.add_label(f'<text x="{cx + 15}" y="{end_y + 5}" fill="{CYAN}" font-size="9">-> da/dN</text>')

    add_dot(layers, cx, paris_y, CYAN)
    
    return header + layers.render()


def environment_col_z1(env: str, cp: str, in_weld: bool, is_marine: bool, paris_data: Dict) -> str:
    """Environment column - zoom level 1 (expanded with detailed explanations)."""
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
    d_y = box_y + box_h + 60
    d_r = FLOW_DIAMOND_R + 4
    opts_y = d_y + d_r + 55
    pill_w, pill_h = 84, 60
    spread = 58
    
    # Marine subflow - more space for explanations
    cp_d_y = opts_y + pill_h + 60
    cp_r = FLOW_DIAMOND_SM_R + 2
    cp_opts_y = cp_d_y + cp_r + 55
    cp_w, cp_h = 58, 70
    cp_spread = 62
    
    weld_d_y = cp_opts_y + cp_h + 60
    weld_r = FLOW_DIAMOND_SM_R + 2
    weld_opts_y = weld_d_y + weld_r + 55
    weld_w, weld_h = 70, 70
    weld_spread = 50
    
    paris_y = weld_opts_y + weld_h + 100
    paris_w, paris_h = 220, 125
    end_y = paris_y + paris_h + 50
    
    q_svg, q_b = render_box(cx, box_y, box_w, box_h, CYAN, "Operating environment?", "Corrosion affects fatigue life")
    layers.add_elem(q_svg)
    
    d_svg, d_b = render_diamond(cx, d_y, d_r, AMBER, "Environment?")
    layers.add_elem(d_svg)
    conn_arrow(layers, cx, q_b.bottom, d_b.top, CYAN)
    
    air_svg, _ = render_pill_expanded(cx - spread, opts_y, pill_w, pill_h, not is_marine, CYAN,
                                      "AIR", "Dry/Indoor", "Standard fatigue", "No corrosion")
    marine_svg, _ = render_pill_expanded(cx + spread, opts_y, pill_w, pill_h, is_marine, CYAN,
                                         "MARINE", "Seawater", "Corrosion fatigue", "Faster growth")
    layers.add_elem(air_svg)
    layers.add_elem(marine_svg)
    
    split2_sym(layers, cx, d_b.bottom, spread, opts_y, CYAN, not is_marine, is_marine)
    
    # paris_svg, paris_b = render_paris_expanded(cx, paris_y, paris_w, paris_h, CYAN, sev, m1, m2, dk)
    # layers.add_elem(paris_svg)
    
    # AIR bypass - goes left to avoid marine subflow
    air_c = CYAN if not is_marine else UNSELECTED
    air_x = cx - spread - 50
    add_dot(layers, cx - spread, opts_y + pill_h, air_c)
    layers.add_conn('\n'.join([
        line_v(cx - spread, opts_y + pill_h + CONN_R, opts_y + pill_h + 35 - CORNER_R, air_c),
        corner_dl(cx - spread, opts_y + pill_h + 35, CORNER_R, air_c),
        line_h(air_x + CORNER_R, opts_y + pill_h + 35, cx - spread - CORNER_R, air_c),
        corner_ld(air_x, opts_y + pill_h + 35, CORNER_R, air_c),
        line_v(air_x, opts_y + pill_h + 35 + CORNER_R, paris_y - 25 - CORNER_R, air_c),
        corner_dr(air_x, paris_y - 25, CORNER_R, air_c),
        line_h(air_x + CORNER_R, paris_y - 25, cx - CORNER_R, air_c),
        corner_rd(cx, paris_y - 25, CORNER_R, air_c),
        line_v(cx, paris_y - 25 + CORNER_R, paris_y - ARROW_H, air_c),
        arrow_down(cx, paris_y, air_c),
    ]), not is_marine)
    
    # MARINE subflow - ALWAYS show, grayed out if AIR selected
    marine_c = CYAN if is_marine else UNSELECTED
    
    # CP diamond
    cp_d_svg, cp_d_b = render_diamond(cx + spread, cp_d_y, cp_r, AMBER if is_marine else '#e2e8f0', "CP level?")
    layers.add_elem(cp_d_svg)
    conn_arrow(layers, cx + spread, opts_y + pill_h, cp_d_b.top, marine_c)
    
    # Expanded CP pills with detailed explanations
    from .layout import Bounds
    
    def render_cp_box(x, y, w, h, sel, title, line1, line2, line3, line4):
        """Render CP option box with detailed explanation."""
        b = Bounds(x - w // 2, y, w, h)
        f = f'{CYAN}15' if sel else '#f8fafc'
        s = CYAN if sel else '#e2e8f0'
        tc = CYAN if sel else '#94a3b8'
        chk = f'<circle cx="{w-8}" cy="8" r="4" fill="{CYAN}"/><text x="{w-8}" y="11" fill="white" font-size="5" text-anchor="middle">OK</text>' if sel else ''
        return f'''<g transform="translate({b.x},{b.y})">
<rect width="{w}" height="{h}" rx="6" fill="{f}" stroke="{s}" stroke-width="{'1.5' if sel else '1'}"/>
<text x="{w//2}" y="14" fill="{tc}" font-size="9" text-anchor="middle" font-weight="600">{title}</text>
<line x1="4" y1="20" x2="{w-4}" y2="20" stroke="#e2e8f0"/>
<text x="{w//2}" y="32" fill="#64748b" font-size="6" text-anchor="middle">{line1}</text>
<text x="{w//2}" y="42" fill="#64748b" font-size="6" text-anchor="middle">{line2}</text>
<text x="{w//2}" y="54" fill="#94a3b8" font-size="5" text-anchor="middle">{line3}</text>
<text x="{w//2}" y="64" fill="#94a3b8" font-size="5" text-anchor="middle">{line4}</text>
{chk}
</g>''', b
    
    cp_free_svg, _ = render_cp_box(cx + spread - cp_spread, cp_opts_y, cp_w, cp_h, is_marine and is_free,
                                   "FREE", "No protection", "Freely corroding", "Fastest crack", "growth rate")
    cp_850_svg, _ = render_cp_box(cx + spread, cp_opts_y, cp_w, cp_h, is_marine and is_850,
                                  "-850 mV", "Standard CP", "vs Ag/AgCl ref", "Normal crack", "growth rate")
    cp_1100_svg, _ = render_cp_box(cx + spread + cp_spread, cp_opts_y, cp_w, cp_h, is_marine and is_1100,
                                   "-1100 mV", "Over-protected", "H₂ embrittlement", "Can accelerate", "cracking")
    layers.add_elem(cp_free_svg)
    layers.add_elem(cp_850_svg)
    layers.add_elem(cp_1100_svg)
    
    split3_sym(layers, cx + spread, cp_d_b.bottom, cp_spread, cp_opts_y, marine_c,
               is_marine and is_free, is_marine and is_850, is_marine and is_1100)
    
    # Weld/HAZ diamond
    weld_d_svg, weld_d_b = render_diamond(cx + spread, weld_d_y, weld_r, PURPLE if is_marine else '#e2e8f0', "In HAZ?")
    layers.add_elem(weld_d_svg)
    
    merge3_sym(layers, cx + spread, cp_opts_y + cp_h, cp_spread, weld_d_b.top, marine_c,
               is_marine and is_free, is_marine and is_850, is_marine and is_1100)
    
    # Expanded weld/HAZ pills
    def render_haz_box(x, y, w, h, sel, title, line1, line2, line3, line4):
        """Render HAZ option box with explanation."""
        b = Bounds(x - w // 2, y, w, h)
        f = f'{PURPLE}15' if sel else '#f8fafc'
        s = PURPLE if sel else '#e2e8f0'
        tc = PURPLE if sel else '#94a3b8'
        chk = f'<circle cx="{w-8}" cy="8" r="4" fill="{PURPLE}"/><text x="{w-8}" y="11" fill="white" font-size="5" text-anchor="middle">OK</text>' if sel else ''
        return f'''<g transform="translate({b.x},{b.y})">
<rect width="{w}" height="{h}" rx="6" fill="{f}" stroke="{s}" stroke-width="{'1.5' if sel else '1'}"/>
<text x="{w//2}" y="14" fill="{tc}" font-size="9" text-anchor="middle" font-weight="600">{title}</text>
<line x1="4" y1="20" x2="{w-4}" y2="20" stroke="#e2e8f0"/>
<text x="{w//2}" y="32" fill="#64748b" font-size="6" text-anchor="middle">{line1}</text>
<text x="{w//2}" y="42" fill="#64748b" font-size="6" text-anchor="middle">{line2}</text>
<text x="{w//2}" y="54" fill="#94a3b8" font-size="5" text-anchor="middle">{line3}</text>
<text x="{w//2}" y="64" fill="#94a3b8" font-size="5" text-anchor="middle">{line4}</text>
{chk}
</g>''', b
    
    w_yes_svg, _ = render_haz_box(cx + spread - weld_spread, weld_opts_y, weld_w, weld_h, is_marine and in_weld,
                                  "YES", "Weld/HAZ zone", "Residual stress", "Faster crack", "propagation")
    w_no_svg, _ = render_haz_box(cx + spread + weld_spread, weld_opts_y, weld_w, weld_h, is_marine and not in_weld,
                                 "NO", "Parent metal", "Base material", "Standard crack", "growth rate")
    layers.add_elem(w_yes_svg)
    layers.add_elem(w_no_svg)
    
    split2_sym(layers, cx + spread, weld_d_b.bottom, weld_spread, weld_opts_y,
               PURPLE if is_marine else UNSELECTED, is_marine and in_weld, is_marine and not in_weld)
    
    # Merge to paris
    merge2_corner_to(layers, cx + spread, weld_opts_y + weld_h, weld_spread, cx, paris_y,
                     marine_c, is_marine and in_weld, is_marine and not in_weld)
    
    # End
    add_dot(layers, cx, paris_y, CYAN)
    # layers.add_conn('\n'.join([
    #     line_v(cx, paris_b.bottom + CONN_R, end_y - ARROW_H, CYAN),
    #     arrow_down(cx, end_y, CYAN),
    # ]), True)
    # layers.add_label(f'<text x="{cx + 15}" y="{end_y + 5}" fill="{CYAN}" font-size="9">-> crack growth</text>')
    
    return header + layers.render()
    