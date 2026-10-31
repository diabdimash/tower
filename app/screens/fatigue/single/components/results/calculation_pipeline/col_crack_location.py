"""
Column 2: CRACK LOCATION
Position selection -> K formula -> Mk factor determination

INPUTS: crack_loc (user selection: 'EXT', 'INT', 'EMB', 'PLT', 'EPL')
OUTPUT: K formula type (Cylindrical/Plate), Mk factor (calc or 1.0)

NO DEPENDENCIES on other columns.
This column's output determines which BS7910 annex formulas are used.
"""

from typing import Dict, Any
from .layout import (
    INPUT_COL_WIDTH,
    FLOW_DIAMOND_R, FLOW_DIAMOND_SM_R,
    GAP, CONN_R, ARROW_H,
    Bounds,
)
from .flow import Layers, line_v, arrow_down, BLUE, AMBER
from .input_helpers import (
    add_dot, conn_line, conn_arrow,
    render_box, render_diamond, render_pill_sm,
    render_result, render_formula_box, render_mk_box,
    split2_sym, merge2_to_arrow,split_n_to_positions,
    merge_n_from_positions
)


# Location info: (formula_type, uses_mk, annex)
LOC_INFO = {
    'EXT': ('Cylindrical', True, 'M.7.3.4'),
    'INT': ('Cylindrical', True, 'M.7.3.2'),
    'EMB': ('Cylindrical', False, 'M.7.3.6'),
    'PLT': ('Plate', False, 'M.4.1'),
    'EPL': ('Plate', False, 'M.4.3')
}


def location_col_z0(crack_loc: str) -> str:
    """Location column - zoom level 0 (compact)."""
    formula, uses_mk, annex = LOC_INFO.get(crack_loc, LOC_INFO['EXT'])
    
    layers = Layers()
    cx = INPUT_COL_WIDTH // 2
    
    header = f'''
<text x="{cx}" y="0" fill="{BLUE}" font-size="11" font-weight="700" text-anchor="middle">② CRACK LOCATION</text>
<text x="{cx}" y="18" fill="#94a3b8" font-size="8" text-anchor="middle">Determines stress intensity equations</text>
'''
    
    box_y = 40
    box_w, box_h = 200, 60
    d_y = box_y + box_h + 60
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
    # conn_line(layers, cx, q_b.bottom, d_b.top - GAP, BLUE)
    conn_arrow(layers, cx, q_b.bottom, d_b.top, BLUE)

    # Location pills row
    locs = ['EXT', 'INT', 'EMB', 'PLT', 'EPL']
    total_w = len(locs) * (pill_w + 4) - 4
    pill_positions = []
    px = cx - total_w // 2
    for loc in locs:
        pill_positions.append(px + pill_w // 2)
        sel = loc == crack_loc
        p_svg, _ = render_pill_sm(px + pill_w // 2, pills_y, pill_w, pill_h, sel, BLUE, loc)
        layers.add_elem(p_svg)
        px += pill_w + 4
    
    # conn_line(layers, cx, d_b.bottom, pills_y - GAP, BLUE)

    # 5-way split from diamond to pills
    selected_idx = locs.index(crack_loc) if crack_loc in locs else 0
    split_n_to_positions(layers, cx, d_b.bottom, pills_y, BLUE, pill_positions, selected_idx)
    
    res_svg, res_b = render_result(cx, res_y, res_w, res_h, BLUE, f"{formula} Formula", f"BS7910 Annex {annex}")
    layers.add_elem(res_svg)
    # conn_arrow(layers, cx, pills_y + pill_h, res_b.top, BLUE)
    merge_n_from_positions(layers, cx, pills_y + pill_h, res_b.top, BLUE, pill_positions, selected_idx)
    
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


def location_col_z1(crack_loc: str) -> str:
    """Location column - zoom level 1 (expanded)."""
    formula, uses_mk, annex = LOC_INFO.get(crack_loc, LOC_INFO['EXT'])
    
    layers = Layers()
    cx = INPUT_COL_WIDTH // 2
    
    header = f'''
<text x="{cx}" y="0" fill="{BLUE}" font-size="11" font-weight="700" text-anchor="middle">② CRACK LOCATION</text>
<text x="{cx}" y="18" fill="#94a3b8" font-size="8" text-anchor="middle">Determines stress intensity equations</text>
'''
    
    box_y = 40
    box_w, box_h = 200, 60
    d_y = box_y + box_h + 70
    d_r = FLOW_DIAMOND_R + 4
    pills_y = d_y + d_r + 40
    pill_w, pill_h = 42, 38
    form_y = pills_y + pill_h + 55
    form_w, form_h = 200, 160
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
    # conn_line(layers, cx, q_b.bottom, d_b.top - GAP, BLUE)
    conn_arrow(layers, cx, q_b.bottom, d_b.top, BLUE)
    # Pills
    locs = ['EXT', 'INT', 'EMB', 'PLT', 'EPL']
    total_w = len(locs) * (pill_w + 6) - 6
    pill_positions = []
    px = cx - total_w // 2
    for loc in locs:
        pill_positions.append(px + pill_w // 2)
        sel = loc == crack_loc
        p_svg, _ = render_pill_sm(px + pill_w // 2, pills_y, pill_w, pill_h, sel, BLUE, loc)
        layers.add_elem(p_svg)
        px += pill_w + 6
    
    # conn_line(layers, cx, d_b.bottom, pills_y - GAP, BLUE)

    selected_idx = locs.index(crack_loc) if crack_loc in locs else 0
    split_n_to_positions(layers, cx, d_b.bottom, pills_y, BLUE, pill_positions, selected_idx)



    
    form_svg, form_b = render_formula_box(cx, form_y, form_w, form_h, formula, annex)
    layers.add_elem(form_svg)
    # conn_arrow(layers, cx, pills_y + pill_h, form_b.top, BLUE)

    merge_n_from_positions(layers, cx, pills_y + pill_h, form_b.top, BLUE, pill_positions, selected_idx)
    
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
