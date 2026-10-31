# """
# Column 1: WELD TYPE
# Material selection decision -> σy, σu values -> Lr_max calculation

# INPUTS: weld_type (user selection: 'B' or 'A/C')
# PARAMETERS: sigma_y, sigma_u (material properties)
# OUTPUT: Lr_max (maximum load ratio for FAD)

# NO DEPENDENCIES on other columns.
# This column's output (Lr_max) is used by the main loop FAD calculation.
# """

# from typing import Dict, Any
# from .layout import (
#     INPUT_COL_WIDTH,
#     FLOW_DIAMOND_R,
#     GAP, CONN_R, ARROW_H,
#     Bounds,
# )
# from .flow import Layers, line_v, arrow_down, PURPLE, AMBER, GREEN
# from .input_helpers import (
#     add_dot, conn_line, conn_arrow,
#     render_box, render_diamond, render_pill, render_pill_expanded,
#     render_result, render_output,
#     render_material_box, render_lr_box,
#     split2_sym, merge2_sym,
# )


# def weld_col_z0(weld_type: str, sigma_y: float, sigma_u: float, lr_max: float) -> str:
#     """Weld column - zoom level 0 (compact)."""
#     is_pp = weld_type == 'B'
#     layers = Layers()
#     cx = INPUT_COL_WIDTH // 2
    
#     header = f'''
# <text x="{cx}" y="0" fill="{PURPLE}" font-size="11" font-weight="700" text-anchor="middle">① WELD TYPE</text>
# <text x="{cx}" y="18" fill="#94a3b8" font-size="8" text-anchor="middle">Determines material properties</text>
# '''
    
#     # Positions
#     box_y = 40
#     box_w, box_h = 190, 56
#     d_y = box_y + box_h + 45
#     d_r = FLOW_DIAMOND_R
#     opts_y = d_y + d_r + 50
#     pill_w, pill_h = 84, 48
#     spread = 58
#     res_y = opts_y + pill_h + 60
#     res_w, res_h = 170, 60
#     out_y = res_y + res_h + 40
#     out_w, out_h = 150, 48
#     end_y = out_y + out_h + 40
    
#     # Elements
#     q_svg, q_b = render_box(cx, box_y, box_w, box_h, PURPLE, "What weld connection?", "Joint between pipe segments")
#     layers.add_elem(q_svg)
    
#     d_svg, d_b = render_diamond(cx, d_y, d_r, AMBER, "Weld type?")
#     layers.add_elem(d_svg)
#     conn_line(layers, cx, q_b.bottom, d_b.top - GAP, PURPLE)
    
#     opt_l_svg, opt_l = render_pill(cx - spread, opts_y, pill_w, pill_h, is_pp, PURPLE, "Type B", "Pipe-Pipe")
#     opt_r_svg, opt_r = render_pill(cx + spread, opts_y, pill_w, pill_h, not is_pp, PURPLE, "Type A/C", "Pipe-Flange")
#     layers.add_elem(opt_l_svg)
#     layers.add_elem(opt_r_svg)
    
#     split2_sym(layers, cx, d_b.bottom, spread, opts_y, PURPLE, is_pp, not is_pp)
    
#     res_svg, res_b = render_result(cx, res_y, res_w, res_h, PURPLE, 
#                                    f"{'PP' if is_pp else 'PF'} Material",
#                                    f"σy = {sigma_y:.0f}   σu = {sigma_u:.0f} MPa")
#     layers.add_elem(res_svg)
    
#     merge2_sym(layers, cx, opts_y + pill_h, spread, res_y, PURPLE, is_pp, not is_pp)
    
#     out_svg, out_b = render_output(cx, out_y, out_w, out_h, GREEN, f"Lr_max = {lr_max:.4f}")
#     layers.add_elem(out_svg)
#     conn_arrow(layers, cx, res_b.bottom, out_b.top, PURPLE)
    
#     add_dot(layers, cx, out_b.bottom, GREEN)
#     layers.add_conn('\n'.join([
#         line_v(cx, out_b.bottom + CONN_R, end_y - ARROW_H, GREEN),
#         arrow_down(cx, end_y, GREEN),
#     ]), True)
#     layers.add_label(f'<text x="{cx + 15}" y="{end_y + 5}" fill="{PURPLE}" font-size="9">-> FAD</text>')
    
#     return header + layers.render()


# def weld_col_z1(weld_type: str, sigma_y: float, sigma_u: float, lr_max: float) -> str:
#     """Weld column - zoom level 1 (expanded)."""
#     is_pp = weld_type == 'B'
#     layers = Layers()
#     cx = INPUT_COL_WIDTH // 2
    
#     header = f'''
# <text x="{cx}" y="0" fill="{PURPLE}" font-size="11" font-weight="700" text-anchor="middle">① WELD TYPE</text>
# <text x="{cx}" y="18" fill="#94a3b8" font-size="8" text-anchor="middle">Determines material properties</text>
# '''
    
#     box_y = 40
#     box_w, box_h = 200, 60
#     d_y = box_y + box_h + 50
#     d_r = FLOW_DIAMOND_R + 4
#     opts_y = d_y + d_r + 60
#     pill_w, pill_h = 96, 66
#     spread = 65
#     mat_y = opts_y + pill_h + 80
#     mat_w, mat_h = 210, 105
#     lr_y = mat_y + mat_h + 50
#     lr_w, lr_h = 190, 95
#     end_y = lr_y + lr_h + 50
    
#     q_svg, q_b = render_box(cx, box_y, box_w, box_h, PURPLE, "What weld connection?", "Joint between pipe segments")
#     layers.add_elem(q_svg)
    
#     d_svg, d_b = render_diamond(cx, d_y, d_r, AMBER, "Weld type?")
#     layers.add_elem(d_svg)
#     conn_line(layers, cx, q_b.bottom, d_b.top - GAP, PURPLE)
    
#     opt_l_svg, opt_l = render_pill_expanded(cx - spread, opts_y, pill_w, pill_h, is_pp, PURPLE, 
#                                             "Type B", "Girth Weld", "Both cylindrical", "Pipe-to-pipe")
#     opt_r_svg, opt_r = render_pill_expanded(cx + spread, opts_y, pill_w, pill_h, not is_pp, PURPLE,
#                                             "Type A/C", "Flange Weld", "Pipe meets flat", "Different stress")
#     layers.add_elem(opt_l_svg)
#     layers.add_elem(opt_r_svg)
    
#     split2_sym(layers, cx, d_b.bottom, spread, opts_y, PURPLE, is_pp, not is_pp)
    
#     mat_svg, mat_b = render_material_box(cx, mat_y, mat_w, mat_h, is_pp, sigma_y, sigma_u)
#     layers.add_elem(mat_svg)
    
#     merge2_sym(layers, cx, opts_y + pill_h, spread, mat_y, PURPLE, is_pp, not is_pp)
    
#     lr_svg, lr_b = render_lr_box(cx, lr_y, lr_w, lr_h, lr_max, sigma_y, sigma_u)
#     layers.add_elem(lr_svg)
#     conn_arrow(layers, cx, mat_b.bottom, lr_b.top, PURPLE)
    
#     add_dot(layers, cx, lr_b.bottom, GREEN)
#     layers.add_conn('\n'.join([
#         line_v(cx, lr_b.bottom + CONN_R, end_y - ARROW_H, GREEN),
#         arrow_down(cx, end_y, GREEN),
#     ]), True)
#     layers.add_label(f'<text x="{cx + 15}" y="{end_y + 5}" fill="{PURPLE}" font-size="9">-> FAD diagram</text>')
    
#     return header + layers.render()




"""
Column 1: WELD TYPE
Material selection decision -> σy, σu values -> Lr_max calculation

INPUTS: weld_type (user selection: 'B' or 'A/C')
PARAMETERS: sigma_y, sigma_u (material properties)
OUTPUT: Lr_max (maximum load ratio for FAD)

NO DEPENDENCIES on other columns.
This column's output (Lr_max) is used by the main loop FAD calculation.
"""

from typing import Dict, Any
from .layout import (
    INPUT_COL_WIDTH,
    FLOW_DIAMOND_R,
    GAP, CONN_R, ARROW_H,
    Bounds,
)
from .flow import Layers, line_v, arrow_down, PURPLE, AMBER, GREEN
from .input_helpers import (
    add_dot, conn_line, conn_arrow,
    render_box, render_diamond, render_pill, render_pill_expanded,
    render_result, render_output,
    render_material_box, render_lr_box,
    split2_sym, merge2_sym,
)


def weld_col_z0(weld_type: str, sigma_y: float, sigma_u: float, lr_max: float) -> str:
    """Weld column - zoom level 0 (compact)."""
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
    d_y = box_y + box_h + 60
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
    
    # Connection from box to diamond WITH arrow
    conn_arrow(layers, cx, q_b.bottom, d_b.top, PURPLE)
    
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


def weld_col_z1(weld_type: str, sigma_y: float, sigma_u: float, lr_max: float) -> str:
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
    d_y = box_y + box_h + 70
    d_r = FLOW_DIAMOND_R + 4
    opts_y = d_y + d_r + 60
    pill_w, pill_h = 96, 66
    spread = 65
    mat_y = opts_y + pill_h + 80
    mat_w, mat_h = 220, 150  # Increased height for content
    lr_y = mat_y + mat_h + 50
    lr_w, lr_h = 220, 150  # Increased height for content
    end_y = lr_y + lr_h + 50
    
    q_svg, q_b = render_box(cx, box_y, box_w, box_h, PURPLE, "What weld connection?", "Joint between pipe segments")
    layers.add_elem(q_svg)
    
    d_svg, d_b = render_diamond(cx, d_y, d_r, AMBER, "Weld type?")
    layers.add_elem(d_svg)
    
    # Connection from box to diamond WITH arrow
    conn_arrow(layers, cx, q_b.bottom, d_b.top, PURPLE)
    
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