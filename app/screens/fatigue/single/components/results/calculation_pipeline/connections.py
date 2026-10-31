# """
# connections.py - Input Column -> Main Loop Block Connections
# """

# from .flow import (
#     Layers, CONN_R, CORNER_R, ARROW_H,
#     line_v, line_h, arrow_right,
#     corner_dr, corner_dl, corner_ld, AMBER, PURPLE,
# )
# from .layout import (
#     INPUT_COL2_X, INPUT_COL1_X, INPUT_COL_WIDTH,
#     SECTION_INPUTS_Y, SECTION_MAIN_LOOP_Y,
# )




# # def draw_input_to_fad_connections(
# #     static_load_left: int,
# #     static_load_cy: int,
# #     location_diamond_left: int,
# #     location_diamond_cy: int,
# #     main_loop_x: int,
# #     is_z1: bool = False
# # ) -> str:
# #     """
# #     Draw connection from Col② selected pill -> Location Diamond in FAD region.
# #     """
    
# #     layers = Layers()
    
# #     # Column positions
# #     col2_cx = INPUT_COL2_X + INPUT_COL_WIDTH // 2
# #     col1_right = INPUT_COL1_X + INPUT_COL_WIDTH
# #     col2_left = INPUT_COL2_X
    
# #     # Gap between col1 and col2
# #     GAP_X = (col1_right + col2_left) // 2
    
# #     # Routing lane (far left, outside main loop)
# #     LANE_X = 18
    
# #     if is_z1:
# #         PILL_BOTTOM_Y = SECTION_INPUTS_Y + 80 + 285
# #         TURN1_OFFSET = 14
# #         TURN2_Y = SECTION_MAIN_LOOP_Y - 40  # Turn left BEFORE main loop
# #         STROKE_W = 2
# #         LABEL_W = 50
# #         LABEL_H = 22
# #         FONT_SIZE = 9
# #     else:
# #         PILL_BOTTOM_Y = SECTION_INPUTS_Y + 80 + 240
# #         TURN1_OFFSET = 29 
# #         TURN2_Y = SECTION_MAIN_LOOP_Y - 40  # Turn left BEFORE main loop
# #         STROKE_W = 1.5
# #         LABEL_W = 42
# #         LABEL_H = 18
# #         FONT_SIZE = 8
    
# #     R = CORNER_R
    
# #     # ===========================================================================
# #     # Connection: Col② selected pill -> Location Diamond
# #     # Path: pill -> down -> left (to gap) -> down (through gap) -> 
# #     #       left (to lane, BEFORE main loop) -> down (beside main loop) -> 
# #     #       right -> arrow into diamond
# #     # ===========================================================================
    
# #     start_x = col2_cx
# #     start_y = PILL_BOTTOM_Y
    
# #     # Turn points
# #     turn1_y = start_y + TURN1_OFFSET                   # First turn (left into gap)
# #     turn2_y = TURN2_Y                    # Second turn (left to lane, before main loop)
    
# #     # Target
# #     end_x = location_diamond_left
# #     end_y = location_diamond_cy
    
# #     # Label Y - middle of the vertical section along the lane
# #     label_y = (turn2_y + end_y) // 2
    
# #     # Start dot
    
# #     # 1. Short vertical line down from pill
# #     layers.add_conn(line_v(start_x, start_y + CONN_R, turn1_y - R, PURPLE), True)
    
# #     # 2. Corner: turn left
# #     layers.add_conn(corner_dl(start_x, turn1_y, R, PURPLE), True)
    
# #     # 3. Horizontal line left (to gap between col1 & col2)
# #     layers.add_conn(line_h(start_x - R, turn1_y, GAP_X + R, PURPLE), True)
    
# #     # 4. Corner: turn down
# #     layers.add_conn(corner_ld(GAP_X, turn1_y, R, PURPLE), True)
    
# #     # 5. Vertical line down (through the gap, until before main loop)
# #     layers.add_conn(line_v(GAP_X, turn1_y + R, turn2_y - R, PURPLE), True)
    
# #     # 6. Corner: turn left (to lane)
# #     layers.add_conn(corner_dl(GAP_X, turn2_y, R, PURPLE), True)
    
# #     # 7. Horizontal line left to lane
# #     layers.add_conn(line_h(GAP_X - R, turn2_y, LANE_X + R, PURPLE), True)
    
# #     # 8. Corner: turn down into lane
# #     layers.add_conn(corner_ld(LANE_X, turn2_y, R, PURPLE), True)
    
# #     # 9. Vertical line down the lane (beside main loop)
# #     layers.add_conn(line_v(LANE_X, turn2_y + R, end_y - R, PURPLE), True)
    
# #     # 10. Corner: turn right toward diamond
# #     layers.add_conn(corner_dr(LANE_X, end_y, R, PURPLE), True)
    
# #     # 11. Horizontal line right to diamond
# #     layers.add_conn(line_h(LANE_X + R, end_y, end_x - ARROW_H, PURPLE), True)
    
# #     # 12. Arrow into diamond
# #     layers.add_conn(arrow_right(end_x, end_y, PURPLE), True)
    
# #     # Label in middle of vertical section along the lane
# #     # Label on the horizontal section entering the main loop
# #     label_x = (LANE_X + end_x) // 2  # Middle of horizontal line
# #     label_y = end_y - LABEL_H - 8    # Just above the line
    
# #     layers.add_elem(f'''
# # <rect x="{label_x - LABEL_W//2}" y="{label_y}" width="{LABEL_W}" height="{LABEL_H}" rx="4" 
# #       fill="{PURPLE}20" stroke="{PURPLE}" stroke-dasharray="3,2"/>
# # <text x="{label_x}" y="{label_y + LABEL_H//2 + 4}" fill="{PURPLE}" 
# #       font-size="{FONT_SIZE}" text-anchor="middle" font-weight="600">Location</text>
# # ''')
    
# #     return layers.render()








"""
connections.py - Input Column -> Main Loop Block Connections
"""

from .flow import (
    Layers, CONN_R, CORNER_R, ARROW_H, corner_ul,
    line_v, line_h, arrow_right, arrow_left,
    corner_dr, corner_dl, corner_ld, corner_rd,
    PURPLE,
)
from .layout import (
    INPUT_COL2_X, INPUT_COL1_X, INPUT_COL_WIDTH,
    SECTION_INPUTS_Y, SECTION_MAIN_LOOP_Y, SECTION_CONTROL_Y,
)


def draw_input_to_fad_connections(
    location_diamond_left: int,
    location_diamond_cy: int,
    geom_diamond_right: int,
    geom_diamond_cy: int,
    step4_diamond_left: int,
    step4_diamond_cy: int,
    loc_growth_diamond_left: int,
    loc_growth_diamond_cy: int,
    main_loop_x: int,
    is_z1: bool = False
) -> str:
    """
    Draw connection from Col② -> All Location Diamonds.
    """
    
    layers = Layers()
    
    # Column positions
    col2_cx = INPUT_COL2_X + INPUT_COL_WIDTH // 2
    col1_right = INPUT_COL1_X + INPUT_COL_WIDTH
    col2_left = INPUT_COL2_X
    GAP_X = (col1_right + col2_left) // 2
    
    
    
    if is_z1:
        PILL_BOTTOM_Y = SECTION_INPUTS_Y + 363
        TURN1_OFFSET = 15
        BELOW_COLS_Y = SECTION_CONTROL_Y + 350
        LANE_RIGHT_OFFSET = 200
        LABEL_W, LABEL_H, FONT_SIZE = 55, 22, 9
    else:
        PILL_BOTTOM_Y = SECTION_INPUTS_Y + 340
        TURN1_OFFSET = 10
        BELOW_COLS_Y = SECTION_CONTROL_Y + 55
        LANE_RIGHT_OFFSET = 150
        LABEL_W, LABEL_H, FONT_SIZE = 50, 18, 8
    
    # Routing lanes
    LANE_LEFT = 18
    LANE_RIGHT = geom_diamond_right + LANE_RIGHT_OFFSET

    R = CORNER_R
    
    start_x = col2_cx
    start_y = PILL_BOTTOM_Y
    turn1_y = start_y + TURN1_OFFSET
    
    # Start dot
    # layers.add_dot(start_x, start_y, PURPLE)
    
    # ===========================================================================
    # PATH: Col② -> gap -> down BELOW all columns -> split
    # ===========================================================================
    
    layers.add_conn(line_v(start_x, start_y + CONN_R, turn1_y - R, PURPLE), True)
    layers.add_conn(corner_dl(start_x, turn1_y, R, PURPLE), True)
    layers.add_conn(line_h(start_x - R, turn1_y, GAP_X + R, PURPLE), True)
    layers.add_conn(corner_ld(GAP_X, turn1_y, R, PURPLE), True)
    layers.add_conn(line_v(GAP_X, turn1_y + R, BELOW_COLS_Y - CONN_R, PURPLE), True)
    
    # Main split point
    layers.add_dot(GAP_X, BELOW_COLS_Y, PURPLE)
    
    # ===========================================================================
    # BRANCH 1 (RIGHT): -> Geometry Diamond (across top, down right side)
    # ===========================================================================
    
    layers.add_conn(corner_dr(GAP_X, BELOW_COLS_Y, R, PURPLE), True)
    layers.add_conn(line_h(GAP_X + R, BELOW_COLS_Y, LANE_RIGHT - R, PURPLE), True)
    layers.add_conn(corner_rd(LANE_RIGHT, BELOW_COLS_Y, R, PURPLE), True)
    layers.add_conn(line_v(LANE_RIGHT, BELOW_COLS_Y + R, geom_diamond_cy - R, PURPLE), True)
    layers.add_conn(corner_dl(LANE_RIGHT, geom_diamond_cy, R, PURPLE), True)
    layers.add_conn(line_h(LANE_RIGHT - R, geom_diamond_cy, geom_diamond_right + ARROW_H, PURPLE), True)
    layers.add_conn(arrow_left(geom_diamond_right, geom_diamond_cy, PURPLE), True)
    
    # ===========================================================================
    # BRANCH 2 (LEFT): Down left side with sub-branches
    # ===========================================================================
    
    # Down from main split to left lane
    layers.add_conn(corner_dl(GAP_X, BELOW_COLS_Y, R, PURPLE), True)
    layers.add_conn(line_h(GAP_X - R, BELOW_COLS_Y, LANE_LEFT + R, PURPLE), True)
    layers.add_conn(corner_ld(LANE_LEFT, BELOW_COLS_Y, R, PURPLE), True)
    
    # Down to FAD diamond level (with branch points)
    layers.add_conn(line_v(LANE_LEFT, BELOW_COLS_Y + R, location_diamond_cy - CONN_R, PURPLE), True)
    
    # Branch 2a: FAD Location Diamond
    layers.add_dot(LANE_LEFT, location_diamond_cy, PURPLE)
    layers.add_conn(line_h(LANE_LEFT + CONN_R, location_diamond_cy, location_diamond_left - ARROW_H, PURPLE), True)
    layers.add_conn(arrow_right(location_diamond_left, location_diamond_cy, PURPLE), True)
    
    # Continue down to Step 4 diamond level
    layers.add_conn(line_v(LANE_LEFT, location_diamond_cy + CONN_R, step4_diamond_cy - CONN_R, PURPLE), True)
    
    # Branch 2b: Step 4 Calculate ΔK Location Diamond
    layers.add_dot(LANE_LEFT, step4_diamond_cy, PURPLE)
    layers.add_conn(line_h(LANE_LEFT + CONN_R, step4_diamond_cy, step4_diamond_left - ARROW_H, PURPLE), True)
    layers.add_conn(arrow_right(step4_diamond_left, step4_diamond_cy, PURPLE), True)
    
    # Continue down to Location Growth diamond level
    layers.add_conn(line_v(LANE_LEFT, step4_diamond_cy + CONN_R, loc_growth_diamond_cy - CONN_R, PURPLE), True)
    
    # Branch 2c: Location Growth Diamond
    layers.add_dot(LANE_LEFT, loc_growth_diamond_cy, PURPLE)
    layers.add_conn(line_h(LANE_LEFT + CONN_R, loc_growth_diamond_cy, loc_growth_diamond_left - ARROW_H, PURPLE), True)
    layers.add_conn(arrow_right(loc_growth_diamond_left, loc_growth_diamond_cy, PURPLE), True)
    
    # ===========================================================================
    # Label on FAD horizontal section
    # ===========================================================================
    
    label_x = (LANE_LEFT + location_diamond_left) // 2
    layers.add_elem(f'''
<rect x="{label_x - LABEL_W//2}" y="{location_diamond_cy - LABEL_H//2}" width="{LABEL_W}" height="{LABEL_H}" rx="4" 
      fill="#f8fafc" stroke="{PURPLE}" stroke-dasharray="3,2"/>
<text x="{label_x}" y="{location_diamond_cy + 4}" fill="{PURPLE}" 
      font-size="{FONT_SIZE}" text-anchor="middle" font-weight="600">Location</text>
''')
    
    return layers.render()



def draw_col1_weld_connections(
    apply_scf_left: int,
    apply_scf_cy: int,
    load_ratio_left: int,
    load_ratio_cy: int,
    step4_y_factor_left: int,  # Changed from _right
    step4_y_factor_cy: int,
    main_loop_x: int,
    is_z1: bool = False
) -> str:
    """
    Draw connections from Col① Weld Type:
    - Lr_max (GREEN) -> FAD 2.5 Load Ratio
    - kt (AMBER) -> FAD 2.3 Apply SCF + Step 4 Y Factor (from merge into PF Material)
    """
    from .flow import GREEN, AMBER
    
    layers = Layers()
    
    col1_cx = INPUT_COL1_X + INPUT_COL_WIDTH // 2
    
    # Routing lanes (LEFT side, spaced apart)
    LANE_LR = 10      # Lane for Lr_max
    LANE_KT = 2       # Lane for kt (further left)
    
    R = CORNER_R
    
    if is_z1:
        # Z1: merge point into Material box (top of material box)
        # From col_weld Z1: mat_y = opts_y + pill_h + 80
        KT_START_Y = SECTION_INPUTS_Y + 80 + 377
        LR_OUTPUT_Y = SECTION_INPUTS_Y + 80 + 785
        
        APPLY_SCF_OFFSET = 0
        LOAD_RATIO_OFFSET = 0
        
        LABEL_W, LABEL_H, FONT_SIZE = 50, 20, 9
    else:
        # Z0: EXACT merge point into PF Material
        # From col_weld Z0: res_y = opts_y + pill_h + 60 = 233 + 48 + 60 = 341
        # But we want the merge POINT which is where the curves meet
        # merge2_sym goes from opts_y + pill_h (281) to res_y (341)
        # The visual merge is at res_y (top of box)
        KT_START_Y = SECTION_INPUTS_Y + 80 + 310  # TOP of PF Material
        LR_OUTPUT_Y = SECTION_INPUTS_Y + 80 + 505
        
        APPLY_SCF_OFFSET = -12
        LOAD_RATIO_OFFSET = 12
        
        LABEL_W, LABEL_H, FONT_SIZE = 45, 18, 8
    
    kt_target_cy = apply_scf_cy + APPLY_SCF_OFFSET
    lr_target_cy = load_ratio_cy + LOAD_RATIO_OFFSET
    
    # ===========================================================================
    # CONNECTION 1: Lr_max -> Load Ratio (2.5a) - GREEN
    # ===========================================================================
    
    lr_start_x = col1_cx
    lr_start_y = LR_OUTPUT_Y
    lr_turn1_y = lr_start_y + 20
    
    layers.add_dot(lr_start_x, lr_start_y, GREEN)
    
    layers.add_conn(line_v(lr_start_x, lr_start_y + CONN_R, lr_turn1_y - R, GREEN), True)
    layers.add_conn(corner_dl(lr_start_x, lr_turn1_y, R, GREEN), True)
    layers.add_conn(line_h(lr_start_x - R, lr_turn1_y, LANE_LR + R, GREEN), True)
    layers.add_conn(corner_ld(LANE_LR, lr_turn1_y, R, GREEN), True)
    layers.add_conn(line_v(LANE_LR, lr_turn1_y + R, lr_target_cy - R, GREEN), True)
    layers.add_conn(corner_dr(LANE_LR, lr_target_cy, R, GREEN), True)
    layers.add_conn(line_h(LANE_LR + R, lr_target_cy, load_ratio_left - ARROW_H, GREEN), True)
    layers.add_conn(arrow_right(load_ratio_left, lr_target_cy, GREEN), True)
    
    # Label for Lr_max
    lr_label_x = (LANE_LR + load_ratio_left) // 2
    layers.add_elem(f'''
<rect x="{lr_label_x - LABEL_W//2}" y="{lr_target_cy - LABEL_H//2}" width="{LABEL_W}" height="{LABEL_H}" rx="4" 
      fill="#f8fafc" stroke="{GREEN}" stroke-dasharray="3,2"/>
<text x="{lr_label_x}" y="{lr_target_cy + 4}" fill="{GREEN}" 
      font-size="{FONT_SIZE}" text-anchor="middle" font-weight="600">Lr_max</text>
''')
    
    # ===========================================================================
    # CONNECTION 2: kt -> Apply SCF (2.3) AND Step 4 Y Factor - AMBER
    # Start from TOP of PF Material (where merge arrow enters)
    # ===========================================================================
    
    kt_start_x = col1_cx
    kt_start_y = KT_START_Y
    kt_up_y = kt_start_y - 25  # Go UP
    
    layers.add_dot(kt_start_x, kt_start_y, AMBER)
    
    # # Go UP first, then LEFT
    # layers.add_conn(line_v(kt_start_x, kt_start_y - CONN_R, kt_up_y + R, AMBER), True)
    # layers.add_conn(corner_dl(kt_start_x, kt_up_y, R, AMBER), True)
    # layers.add_conn(line_h(kt_start_x - R, kt_up_y, LANE_KT + R, AMBER), True)
    # layers.add_conn(corner_ld(LANE_KT, kt_up_y, R, AMBER), True)

    layers.add_conn(line_v(kt_start_x, kt_up_y + R, kt_start_y - CONN_R, AMBER), True)
    layers.add_conn(corner_ul(kt_start_x, kt_up_y, R, AMBER), True)
    layers.add_conn(line_h(kt_start_x - R, kt_up_y, LANE_KT + R, AMBER), True)
    layers.add_conn(corner_ld(LANE_KT, kt_up_y, R, AMBER), True)
    
    # Down to target level
    layers.add_conn(line_v(LANE_KT, kt_up_y + R, kt_target_cy - CONN_R, AMBER), True)
    
    # Split point
    layers.add_dot(LANE_KT, kt_target_cy, AMBER)
    
    # Branch 1: kt -> Apply SCF (2.3)
    layers.add_conn(line_h(LANE_KT + CONN_R, kt_target_cy, apply_scf_left - ARROW_H, AMBER), True)
    layers.add_conn(arrow_right(apply_scf_left, kt_target_cy, AMBER), True)
    
    # Label for kt (SCF)
    kt_label_x = (LANE_KT + apply_scf_left) // 2
    layers.add_elem(f'''
<rect x="{kt_label_x - LABEL_W//2}" y="{kt_target_cy - LABEL_H//2}" width="{LABEL_W}" height="{LABEL_H}" rx="4" 
      fill="#f8fafc" stroke="{AMBER}" stroke-dasharray="3,2"/>
<text x="{kt_label_x}" y="{kt_target_cy + 4}" fill="{AMBER}" 
      font-size="{FONT_SIZE}" text-anchor="middle" font-weight="600">kt</text>
''')
    
    # Branch 2: kt -> Step 4 Y Factor LEFT side
    # Continue down to Y Factor level, then go RIGHT into LEFT side of box
    layers.add_conn(line_v(LANE_KT, kt_target_cy + CONN_R, step4_y_factor_cy - R, AMBER), True)
    layers.add_conn(corner_dr(LANE_KT, step4_y_factor_cy, R, AMBER), True)
    layers.add_conn(line_h(LANE_KT + R, step4_y_factor_cy, step4_y_factor_left - ARROW_H, AMBER), True)
    layers.add_conn(arrow_right(step4_y_factor_left, step4_y_factor_cy, AMBER), True)
    
    # Label for kt on the way to Y Factor
    kt_label2_y = (kt_target_cy + step4_y_factor_cy) // 2
    layers.add_elem(f'''
<rect x="{LANE_KT - LABEL_W//2}" y="{kt_label2_y - LABEL_H//2}" width="{LABEL_W}" height="{LABEL_H}" rx="4" 
      fill="#f8fafc" stroke="{AMBER}" stroke-dasharray="3,2"/>
<text x="{LANE_KT}" y="{kt_label2_y + 4}" fill="{AMBER}" 
      font-size="{FONT_SIZE}" text-anchor="middle" font-weight="600">kt</text>
''')
    
    return layers.render()







def draw_col34_geometry_connections(
    # FAD 2.1 Static Load
    static_load_right: int,
    static_load_cy: int,
    # Step 3 Geometry Check
    geom_check_right: int,
    geom_check_top: int,
    # Step 3 All Limits Satisfied
    all_limits_right: int,
    all_limits_cy: int,
    # Step 4 positions (for lane calculation)
    step4_calc_left: int,
    # Step 4 Y Factor
    step4_y_factor_right: int,
    step4_y_factor_cy: int,
    # Location Growth All Types
    all_types_right: int,
    all_types_cy: int,
    # Control panel
    control_panel_right: int,
    # General
    main_loop_x: int,
    is_z1: bool = False
) -> str:
    """
    Draw connections from Col③ (Initial Crack) + Col④ (Geometry):
    
    Path:
    1. Merge Col③ + Col④ ABOVE control panel
    2. Go RIGHT past control panel
    3. Go DOWN right side to static_load level -> branch LEFT to Static Load
    4. Continue DOWN to geom_check level -> split:
       - Branch A: LEFT to middle lane -> DOWN to All Limits -> enter RIGHT
       - Branch B: Continue DOWN to Y Factor -> enter RIGHT -> continue DOWN to All Types -> enter RIGHT
    
    Color: RED (as shown in image)
    """
    RED = "#dc2626"
    
    from .layout import INPUT_COL3_X, INPUT_COL4_X, INPUT_COL_WIDTH_NEW
    
    layers = Layers()
    
    # Column positions
    col3_cx = INPUT_COL3_X + INPUT_COL_WIDTH_NEW // 2
    col4_cx = INPUT_COL4_X + INPUT_COL_WIDTH_NEW // 2
    
    R = CORNER_R
    
    if is_z1:
        # Z1 positions
        COL3_OUTPUT_Y = SECTION_INPUTS_Y + 80 + 495
        COL4_OUTPUT_Y = SECTION_INPUTS_Y + 80 + 550
        MERGE_Y = SECTION_INPUTS_Y + 80 + 600  # Above control panel
        LANE_RIGHT_OFFSET = 650
        HORIZONTAL_Y_OFFSET  = 40
        MIDPOINT_X_OFFSET = 280   # How far right before first turn down
        SECOND_TURN_DROP = 240     # How far down before second horizontal
        LABEL_W, LABEL_H, FONT_SIZE = 55, 20, 9
    else:
        # Z0 positions
        COL3_OUTPUT_Y = SECTION_INPUTS_Y + 80 + 395
        COL4_OUTPUT_Y = SECTION_INPUTS_Y + 80 + 420
        MERGE_Y = SECTION_INPUTS_Y + 80 + 450  # Above control panel
        LANE_RIGHT_OFFSET = 140
        HORIZONTAL_Y_OFFSET = 30
        LABEL_W, LABEL_H, FONT_SIZE = 50, 18, 8
    
    # Main routing lane - RIGHT side of control panel
    LANE_RIGHT = control_panel_right + LANE_RIGHT_OFFSET
    
    # Middle lane - between Geometry Check (Step 3) and Calculate ΔK (Step 4)
    LANE_MIDDLE = (geom_check_right + step4_calc_left) // 2
    
    # ===========================================================================
    # STEP 1: Merge Col③ and Col④ outputs
    # ===========================================================================
    
    # Col③ output
    layers.add_dot(col3_cx, COL3_OUTPUT_Y, RED)
    
    # Col④ output
    layers.add_dot(col4_cx, COL4_OUTPUT_Y, RED)
    
    # Merge point X = midpoint between columns
    merge_x = (col3_cx + col4_cx) // 2
    
    # Col③ -> merge
    layers.add_conn(line_v(col3_cx, COL3_OUTPUT_Y + CONN_R, MERGE_Y - R, RED), True)
    layers.add_conn(corner_dr(col3_cx, MERGE_Y, R, RED), True)
    layers.add_conn(line_h(col3_cx + R, MERGE_Y, merge_x - CONN_R, RED), True)
    
    # Col④ -> merge
    layers.add_conn(line_v(col4_cx, COL4_OUTPUT_Y + CONN_R, MERGE_Y - R, RED), True)
    layers.add_conn(corner_dl(col4_cx, MERGE_Y, R, RED), True)
    layers.add_conn(line_h(col4_cx - R, MERGE_Y, merge_x + CONN_R, RED), True)
    
    # Merge point
    layers.add_dot(merge_x, MERGE_Y, RED)
    

    # # ===========================================================================
    # # STEP 2: From merge -> DOWN -> RIGHT past control panel -> DOWN
    # # ===========================================================================
    
    # # Y level for horizontal run (below merge, above control panel)
    # HORIZONTAL_Y = MERGE_Y + HORIZONTAL_Y_OFFSET  # Adjust this value to control how far down before turning right
    
    # # Down from merge to horizontal level
    # layers.add_conn(line_v(merge_x, MERGE_Y + CONN_R, HORIZONTAL_Y - R, RED), True)
    # layers.add_conn(corner_dr(merge_x, HORIZONTAL_Y, R, RED), True)
    
    # # Right to LANE_RIGHT
    # layers.add_conn(line_h(merge_x + R, HORIZONTAL_Y, LANE_RIGHT - R, RED), True)
    # layers.add_conn(corner_rd(LANE_RIGHT, HORIZONTAL_Y, R, RED), True)
    
    # # Down to static_load level
    # layers.add_conn(line_v(LANE_RIGHT, HORIZONTAL_Y + R, static_load_cy - CONN_R, RED), True)


    # ===========================================================================
    # STEP 2: From merge -> DOWN -> RIGHT past control panel -> DOWN
    # ===========================================================================
    
    # Y level for horizontal run (below merge, above control panel)
    HORIZONTAL_Y = MERGE_Y + HORIZONTAL_Y_OFFSET
    
    # Down from merge to horizontal level
    layers.add_conn(line_v(merge_x, MERGE_Y + CONN_R, HORIZONTAL_Y - R, RED), True)
    layers.add_conn(corner_dr(merge_x, HORIZONTAL_Y, R, RED), True)
    
    if is_z1:
        # Z1: Add extra turn - go right partway, then down, then right again
        MIDPOINT_X = merge_x + MIDPOINT_X_OFFSET  # Adjust this to control where the first horizontal ends
        SECOND_HORIZONTAL_Y = HORIZONTAL_Y + SECOND_TURN_DROP  # Adjust how far down before turning right again
        
        # Right to midpoint
        layers.add_conn(line_h(merge_x + R, HORIZONTAL_Y, MIDPOINT_X - R, RED), True)
        layers.add_conn(corner_rd(MIDPOINT_X, HORIZONTAL_Y, R, RED), True)
        
        # Down to second horizontal level
        layers.add_conn(line_v(MIDPOINT_X, HORIZONTAL_Y + R, SECOND_HORIZONTAL_Y - R, RED), True)
        layers.add_conn(corner_dr(MIDPOINT_X, SECOND_HORIZONTAL_Y, R, RED), True)
        
        # Right to LANE_RIGHT
        layers.add_conn(line_h(MIDPOINT_X + R, SECOND_HORIZONTAL_Y, LANE_RIGHT - R, RED), True)
        layers.add_conn(corner_rd(LANE_RIGHT, SECOND_HORIZONTAL_Y, R, RED), True)
        
        # Down to static_load level
        layers.add_conn(line_v(LANE_RIGHT, SECOND_HORIZONTAL_Y + R, static_load_cy - CONN_R, RED), True)
    else:
        # Z0: Simple path - right then down
        # Right to LANE_RIGHT
        layers.add_conn(line_h(merge_x + R, HORIZONTAL_Y, LANE_RIGHT - R, RED), True)
        layers.add_conn(corner_rd(LANE_RIGHT, HORIZONTAL_Y, R, RED), True)
        
        # Down to static_load level
        layers.add_conn(line_v(LANE_RIGHT, HORIZONTAL_Y + R, static_load_cy - CONN_R, RED), True)
    
    # ===========================================================================
    # STEP 3: At static_load level -> Branch LEFT to Static Load
    # ===========================================================================
    
    layers.add_dot(LANE_RIGHT, static_load_cy, RED)
    
    # Branch left to Static Load (enters from LEFT side)
    layers.add_conn(line_h(LANE_RIGHT - CONN_R, static_load_cy, static_load_right + ARROW_H, RED), True)
    layers.add_conn(arrow_left(static_load_right, static_load_cy, RED), True)
    
    # Label
    label1_x = (LANE_RIGHT + static_load_right) // 2
    layers.add_elem(f'''
<rect x="{label1_x - LABEL_W//2}" y="{static_load_cy - LABEL_H//2}" width="{LABEL_W}" height="{LABEL_H}" rx="4" 
      fill="#f8fafc" stroke="{RED}" stroke-dasharray="3,2"/>
<text x="{label1_x}" y="{static_load_cy + 4}" fill="{RED}" 
      font-size="{FONT_SIZE}" text-anchor="middle" font-weight="600">a,c,B</text>
''')
    
    # ===========================================================================
    # STEP 4: Continue DOWN to geom_check level -> Split
    # ===========================================================================
    
    layers.add_conn(line_v(LANE_RIGHT, static_load_cy + CONN_R, geom_check_top - CONN_R, RED), True)
    
    # Split point at geometry check top level
    layers.add_dot(LANE_RIGHT, geom_check_top, RED)
    
    # ===========================================================================
    # BRANCH A: LEFT to LANE_MIDDLE -> DOWN to All Limits -> enter RIGHT
    # ===========================================================================
    
    # Left to middle lane
    layers.add_conn(line_h(LANE_RIGHT - CONN_R, geom_check_top, LANE_MIDDLE + R, RED), True)
    layers.add_conn(corner_ld(LANE_MIDDLE, geom_check_top, R, RED), True)
    
    # Down to All Limits level
    layers.add_conn(line_v(LANE_MIDDLE, geom_check_top + R, all_limits_cy - R, RED), True)
    
    # Left into All Limits (enters from RIGHT side of card)
    layers.add_conn(corner_dl(LANE_MIDDLE, all_limits_cy, R, RED), True)
    layers.add_conn(line_h(LANE_MIDDLE - R, all_limits_cy, all_limits_right + ARROW_H, RED), True)
    layers.add_conn(arrow_left(all_limits_right, all_limits_cy, RED), True)
    
    # Label
    label2_x = LANE_MIDDLE
    label2_y = (geom_check_top + all_limits_cy) // 2
    layers.add_elem(f'''
<rect x="{label2_x - LABEL_W//2}" y="{label2_y - LABEL_H//2}" width="{LABEL_W}" height="{LABEL_H}" rx="4" 
      fill="#f8fafc" stroke="{RED}" stroke-dasharray="3,2"/>
<text x="{label2_x}" y="{label2_y + 4}" fill="{RED}" 
      font-size="{FONT_SIZE}" text-anchor="middle" font-weight="600">limits</text>
''')
    
    # ===========================================================================
    # BRANCH B: Continue DOWN on LANE_RIGHT to Y Factor -> enter RIGHT
    # ===========================================================================
    
    layers.add_conn(line_v(LANE_RIGHT, geom_check_top + CONN_R, step4_y_factor_cy - CONN_R, RED), True)
    
    # Branch point at Y Factor level
    layers.add_dot(LANE_RIGHT, step4_y_factor_cy, RED)
    
    # Left into Y Factor (enters from RIGHT)
    layers.add_conn(line_h(LANE_RIGHT - CONN_R, step4_y_factor_cy, step4_y_factor_right + ARROW_H, RED), True)
    layers.add_conn(arrow_left(step4_y_factor_right, step4_y_factor_cy, RED), True)
    
    # Label
    label3_x = (LANE_RIGHT + step4_y_factor_right) // 2
    layers.add_elem(f'''
<rect x="{label3_x - LABEL_W//2}" y="{step4_y_factor_cy - LABEL_H//2}" width="{LABEL_W}" height="{LABEL_H}" rx="4" 
      fill="#f8fafc" stroke="{RED}" stroke-dasharray="3,2"/>
<text x="{label3_x}" y="{step4_y_factor_cy + 4}" fill="{RED}" 
      font-size="{FONT_SIZE}" text-anchor="middle" font-weight="600">√πa</text>
''')
    
    # ===========================================================================
    # BRANCH C: Continue DOWN to All Types -> enter RIGHT
    # ===========================================================================
    
    layers.add_conn(line_v(LANE_RIGHT, step4_y_factor_cy + CONN_R, all_types_cy - CONN_R, RED), True)
    
    # End point at All Types
    layers.add_dot(LANE_RIGHT, all_types_cy, RED)
    
    # Left into All Types (enters from RIGHT)
    layers.add_conn(line_h(LANE_RIGHT - CONN_R, all_types_cy, all_types_right + ARROW_H, RED), True)
    layers.add_conn(arrow_left(all_types_right, all_types_cy, RED), True)
    
    # Label
    label4_x = (LANE_RIGHT + all_types_right) // 2
    layers.add_elem(f'''
<rect x="{label4_x - LABEL_W//2}" y="{all_types_cy - LABEL_H//2}" width="{LABEL_W}" height="{LABEL_H}" rx="4" 
      fill="#f8fafc" stroke="{RED}" stroke-dasharray="3,2"/>
<text x="{label4_x}" y="{all_types_cy + 4}" fill="{RED}" 
      font-size="{FONT_SIZE}" text-anchor="middle" font-weight="600">a,c</text>
''')
    
    return layers.render()





def draw_col5_environment_connections(
    paris_right: int,
    paris_cy: int,
    main_loop_x: int,
    is_z1: bool = False
) -> str:
    """
    Draw connection from Col⑤ (Environment) to Step 5 Paris Law.
    
    Supplies: m₁, m₂, C₁, C₂, ΔK_th (Paris law parameters)
    Entry: RIGHT side of Paris Law card
    Color: CYAN (matches environment column)
    """
    CYAN = "#06b6d4"
    
    from .layout import (
        INPUT_COL5_X, INPUT_COL_WIDTH_NEW, SECTION_INPUTS_Y,
        CORNER_R, CONN_R, ARROW_H
    )
    from .flow import Layers, line_h, line_v, arrow_left, corner_dr, corner_rd, corner_dl, corner_ld
    
    layers = Layers()
    
    # Column 5 center (where the dot is)
    col5_cx = INPUT_COL5_X + INPUT_COL_WIDTH_NEW // 2
    
    R = CORNER_R
    
    if is_z1:
        # Z1: dot is at paris_y in environment column
        COL5_OUTPUT_Y = SECTION_INPUTS_Y + 80 + 780   # Adjust to match paris_y in environment_col_z1
        
        # Z1 extra turns
        FIRST_DOWN = 80          # How far down before turning left
        HORIZONTAL_X = paris_right + 60   # X position for vertical lane (right of Paris Law)
        
        LABEL_W, LABEL_H, FONT_SIZE = 75, 20, 9
    else:
        # Z0: dot is at paris_y in environment column
        COL5_OUTPUT_Y = SECTION_INPUTS_Y + 80 + 615   # Adjust to match paris_y in environment_col_z0
        
        LABEL_W, LABEL_H, FONT_SIZE = 65, 18, 8
    
    # Output dot from Col⑤ (already rendered in environment column)
    # Just start the connection from there
    
    if is_z1:
        # ===========================================================================
        # Z1: DOWN -> LEFT -> DOWN -> LEFT into Paris Law (right side)
        # ===========================================================================
        
        TURN1_Y = COL5_OUTPUT_Y + FIRST_DOWN  # First turn (down then left)
        
        # Down from output
        layers.add_conn(line_v(col5_cx, COL5_OUTPUT_Y + CONN_R, TURN1_Y - R, CYAN), True)
        
        # Turn right
        layers.add_conn(corner_dr(col5_cx, TURN1_Y, R, CYAN), True)
        
        # Right to vertical lane (was left)
        layers.add_conn(line_h(col5_cx + R, TURN1_Y, HORIZONTAL_X - R, CYAN), True)
        
        # Turn down
        layers.add_conn(corner_rd(HORIZONTAL_X, TURN1_Y, R, CYAN), True)
        
        # Down to paris_cy level
        layers.add_conn(line_v(HORIZONTAL_X, TURN1_Y + R, paris_cy - R, CYAN), True)
        
        # Turn left toward Paris Law
        layers.add_conn(corner_dl(HORIZONTAL_X, paris_cy, R, CYAN), True)
        
        # Left to Paris Law right edge
        layers.add_conn(line_h(HORIZONTAL_X - R, paris_cy, paris_right + ARROW_H, CYAN), True)
        
        # Arrow into Paris Law (from right)
        layers.add_conn(arrow_left(paris_right, paris_cy, CYAN), True)
        
        # Label on vertical segment
        label_y = (TURN1_Y + paris_cy) // 2
        layers.add_elem(f'''
<rect x="{HORIZONTAL_X - LABEL_W//2}" y="{label_y - LABEL_H//2}" width="{LABEL_W}" height="{LABEL_H}" rx="4" 
      fill="white" stroke="{CYAN}" stroke-dasharray="3,2"/>
<text x="{HORIZONTAL_X}" y="{label_y + 4}" fill="{CYAN}" 
      font-size="{FONT_SIZE}" text-anchor="middle" font-weight="600">m,C,ΔKth</text>
''')
        
    else:
        # ===========================================================================
        # Z0: Straight DOWN then LEFT into Paris Law (right side)
        # ===========================================================================
        
        # Vertical lane X (right of Paris Law)
        LANE_X = paris_right + 40
        
        # Down from output to paris_cy level
        layers.add_conn(line_v(col5_cx, COL5_OUTPUT_Y + CONN_R, paris_cy - R, CYAN), True)
        
        # Turn left
        layers.add_conn(corner_dl(col5_cx, paris_cy, R, CYAN), True)
        
        # Left to Paris Law right edge
        layers.add_conn(line_h(col5_cx - R, paris_cy, paris_right + ARROW_H, CYAN), True)
        
        # Arrow into Paris Law (from right)
        layers.add_conn(arrow_left(paris_right, paris_cy, CYAN), True)
        
        # Label on horizontal segment
        label_x = (col5_cx + paris_right) // 2
        layers.add_elem(f'''
<rect x="{label_x - LABEL_W//2}" y="{paris_cy - LABEL_H//2}" width="{LABEL_W}" height="{LABEL_H}" rx="4" 
      fill="white" stroke="{CYAN}" stroke-dasharray="3,2"/>
<text x="{label_x}" y="{paris_cy + 4}" fill="{CYAN}" 
      font-size="{FONT_SIZE}" text-anchor="middle" font-weight="600">m,C,ΔKth</text>
''')
    
    return layers.render()





def draw_col6_histogram_connections(
    histogram_right: int,
    histogram_cy: int,
    step4_context_right: int,
    step4_context_cy: int,
    main_loop_x: int,
    is_z1: bool = False
) -> str:
    """
    Draw connection from Col⑥ (Histogram) to:
    1. Step 1: Get Histogram (σ, N bins)
    2. Step 4: Calculate ΔK context box (Pm, Pb per bin)
    
    Z0: Down -> branch (left to Step 1, continue down to Step 4)
    Z1: Down -> branch (left to Step 1, right then down to Step 4)
    
    Entry: RIGHT side of both cards
    Color: AMBER (matches histogram column)
    """
    AMBER = "#f59e0b"
    
    from .layout import (
        INPUT_COL6_X, INPUT_COL_WIDTH_NEW, SECTION_INPUTS_Y,
        CORNER_R, CONN_R, ARROW_H
    )
    from .flow import Layers, line_h, line_v, arrow_left, corner_dr, corner_rd, corner_dl, corner_ld
    
    layers = Layers()
    
    # Column 6 center (where the output dot is)
    col6_cx = INPUT_COL6_X + INPUT_COL_WIDTH_NEW // 2
    
    R = CORNER_R
    
    if is_z1:
        COL6_OUTPUT_Y = SECTION_INPUTS_Y + 80 + 825
        LABEL_W, LABEL_H, FONT_SIZE = 55, 20, 9
        STEP4_BRANCH_OFFSET = 140
    else:
        COL6_OUTPUT_Y = SECTION_INPUTS_Y + 80 + 300
        LABEL_W, LABEL_H, FONT_SIZE = 50, 18, 8
    
    # ===========================================================================
    # COMMON: Down from Col⑥ output to histogram_cy level (branch point)
    # ===========================================================================
    
    # Down from output to branch point (at histogram_cy level)
    layers.add_conn(line_v(col6_cx, COL6_OUTPUT_Y + CONN_R, histogram_cy - CONN_R, AMBER), True)
    
    # Branch point
    layers.add_dot(col6_cx, histogram_cy, AMBER)
    
    # ===========================================================================
    # BRANCH 1: LEFT to Step 1 Get Histogram (same for Z0 and Z1)
    # ===========================================================================
    
    layers.add_conn(line_h(col6_cx - CONN_R, histogram_cy, histogram_right + ARROW_H, AMBER), True)
    layers.add_conn(arrow_left(histogram_right, histogram_cy, AMBER), True)
    
    # Label for Step 1
    label1_x = (col6_cx + histogram_right) // 2
    layers.add_elem(f'''
<rect x="{label1_x - LABEL_W//2}" y="{histogram_cy - LABEL_H//2}" width="{LABEL_W}" height="{LABEL_H}" rx="4" 
      fill="white" stroke="{AMBER}" stroke-dasharray="3,2"/>
<text x="{label1_x}" y="{histogram_cy + 4}" fill="{AMBER}" 
      font-size="{FONT_SIZE}" text-anchor="middle" font-weight="600">σ,N</text>
''')
    
    # ===========================================================================
    # BRANCH 2: To Step 4 context box
    # ===========================================================================
    
    if is_z1:
        # Z1: RIGHT first, then DOWN, then LEFT into Step 4
        
        LANE_X = col6_cx + STEP4_BRANCH_OFFSET  # How far right
        
        # Right from branch point
        layers.add_conn(line_h(col6_cx + CONN_R, histogram_cy, LANE_X - R, AMBER), True)
        
        # Turn down
        layers.add_conn(corner_rd(LANE_X, histogram_cy, R, AMBER), True)
        
        # Down to Step 4 level
        layers.add_conn(line_v(LANE_X, histogram_cy + R, step4_context_cy - R, AMBER), True)
        
        # Turn left
        layers.add_conn(corner_dl(LANE_X, step4_context_cy, R, AMBER), True)
        
        # Left to Step 4 context
        layers.add_conn(line_h(LANE_X - R, step4_context_cy, step4_context_right + ARROW_H, AMBER), True)
        layers.add_conn(arrow_left(step4_context_right, step4_context_cy, AMBER), True)
        
        # Label for Step 4
        label2_x = (LANE_X + step4_context_right) // 2
        layers.add_elem(f'''
<rect x="{label2_x - LABEL_W//2}" y="{step4_context_cy - LABEL_H//2}" width="{LABEL_W}" height="{LABEL_H}" rx="4" 
      fill="white" stroke="{AMBER}" stroke-dasharray="3,2"/>
<text x="{label2_x}" y="{step4_context_cy + 4}" fill="{AMBER}" 
      font-size="{FONT_SIZE}" text-anchor="middle" font-weight="600">Pm,Pb</text>
''')
        
    else:
        # Z0: Continue DOWN, then LEFT into Step 4
        
        # Down from branch point to Step 4 level
        layers.add_conn(line_v(col6_cx, histogram_cy + CONN_R, step4_context_cy - R, AMBER), True)
        
        # Turn left
        layers.add_conn(corner_dl(col6_cx, step4_context_cy, R, AMBER), True)
        
        # Left to Step 4 context
        layers.add_conn(line_h(col6_cx - R, step4_context_cy, step4_context_right + ARROW_H, AMBER), True)
        layers.add_conn(arrow_left(step4_context_right, step4_context_cy, AMBER), True)
        
        # Label for Step 4 (on vertical segment)
        label2_y = (histogram_cy + step4_context_cy) // 2
        layers.add_elem(f'''
<rect x="{col6_cx - LABEL_W//2}" y="{label2_y - LABEL_H//2}" width="{LABEL_W}" height="{LABEL_H}" rx="4" 
      fill="white" stroke="{AMBER}" stroke-dasharray="3,2"/>
<text x="{col6_cx}" y="{label2_y + 4}" fill="{AMBER}" 
      font-size="{FONT_SIZE}" text-anchor="middle" font-weight="600">Pm,Pb</text>
''')
    
    return layers.render()
