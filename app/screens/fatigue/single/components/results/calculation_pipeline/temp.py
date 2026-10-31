


# """
# Main Loop Section - Rich Educational Cards

# Each step card includes:
# - Z0: Compact but informative (key formula + mini visual)
# - Z1: Full educational detail (formula breakdown, variable meanings, visuals)
# """

# from typing import Dict, Any, List, Tuple
# from dataclasses import dataclass
# from .layout import (
#     SECTION_MAIN_LOOP_Y, INPUT_COL_SPACING,
#     GAP, CORNER_R, CONN_R, ARROW_H, PAD,
# )
# from .flow import (
#     BLUE, PURPLE, CYAN, AMBER, GREEN, RED, GRAY, ORANGE, UNSELECTED, TEAL,
#     Layers, line_v, line_h, arrow_down, arrow_right, arrow_left,
#     corner_dr, corner_dl, corner_rd, corner_ld,
# )
# from .input_helpers import add_dot, split_n_to_positions, render_diamond, merge2_to_arrow, split2_sym, merge2_sym, merge_n_from_positions


# # ===============================================================================
# # LAYOUT CONSTANTS
# # ===============================================================================

# TOTAL_WIDTH = 6 * INPUT_COL_SPACING


# @dataclass
# class LadderDims:
#     """Dimensions for ladder flowchart."""
#     # Card sizes - Z1 much taller for detail
#     box_w: int
#     box_h: int
    
#     pill_w: int
#     pill_h: int
#     diamond_r: int
    
#     step_offset: int
#     v_gap: int
#     h_gap: int
#     exit_gap: int
#     branch_spread: int
    
#     loop_pad: int
#     loop_hdr_h: int
    
#     f_title: int
#     f_body: int
#     f_label: int
#     f_small: int
#     f_tiny: int


# Z0 = LadderDims(
#     box_w=200, box_h=90,      # Taller for more content
#     pill_w=80, pill_h=36,
#     diamond_r=24,
#     step_offset=70, 
#     v_gap=22,
#     h_gap=20,
#     exit_gap=60,
#     branch_spread=100,
#     loop_pad=12, loop_hdr_h=24,
#     f_title=10, f_body=8, f_label=7, f_small=6, f_tiny=5
# )

# Z1 = LadderDims(
#     box_w=280, box_h=160,     # Much taller for full detail
#     pill_w=100, pill_h=45,
#     diamond_r=30,
#     step_offset=90, 
#     v_gap=28,
#     h_gap=25,
#     exit_gap=75,
#     branch_spread=130,
#     loop_pad=16, loop_hdr_h=30,
#     f_title=11, f_body=9, f_label=8, f_small=7, f_tiny=6
# )


# # ===============================================================================
# # MINI VISUALIZATIONS FOR CARDS
# # ===============================================================================

# def _mini_histogram_visual(x: int, y: int, w: int, h: int, D: LadderDims) -> str:
#     """Mini histogram bars showing stress bins."""
#     bar_w = max(3, (w - 10) // 10)
#     heights = [0.2, 0.4, 0.7, 1.0, 0.9, 0.6, 0.4, 0.2, 0.1]
    
#     bars = ''.join([
#         f'<rect x="{x + 5 + i*(bar_w+2)}" y="{y + h - 5 - int((h-10)*ht)}" '
#         f'width="{bar_w}" height="{int((h-10)*ht)}" rx="1" fill="{AMBER}80"/>'
#         for i, ht in enumerate(heights)
#     ])
    
#     return f'''<g>
# <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{AMBER}08" stroke="{AMBER}40"/>
# {bars}
# <text x="{x+w//2}" y="{y+h-2}" fill="{AMBER}" font-size="{D.f_tiny}" text-anchor="middle">stress bins</text>
# </g>'''


# def _mini_fad_visual(x: int, y: int, w: int, h: int, kr: float, lr: float, 
#                      safe: bool, D: LadderDims) -> str:
#     """Mini FAD curve with point."""
#     # Curve points
#     pts = []
#     for i in range(10):
#         lr_pt = i * 0.12
#         kr_pt = (1 - 0.14 * lr_pt**2) * (0.3 + 0.7 / (1 + 0.5 * lr_pt**6))
#         px = x + 5 + int(lr_pt * (w - 10) / 1.2)
#         py = y + h - 8 - int(kr_pt * (h - 15))
#         pts.append(f"{px},{py}")
    
#     # Point position
#     pt_x = x + 5 + int((lr or 0.5) * (w - 10) / 1.2)
#     pt_y = y + h - 8 - int((kr or 0.5) * (h - 15))
#     pt_c = GREEN if safe else RED
    
#     return f'''<g>
# <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{GREEN}08" stroke="{GREEN}40"/>
# <polyline points="{' '.join(pts)}" fill="none" stroke="{GREEN}" stroke-width="1.5"/>
# <circle cx="{pt_x}" cy="{pt_y}" r="4" fill="{pt_c}"/>
# <text x="{x+4}" y="{y+10}" fill="#64748b" font-size="{D.f_tiny}">Kr</text>
# <text x="{x+w-8}" y="{y+h-2}" fill="#64748b" font-size="{D.f_tiny}">Lr</text>
# </g>'''


# def _mini_geometry_visual(x: int, y: int, w: int, h: int, a: float, B: float,
#                           a_c: float, D: LadderDims) -> str:
#     """Mini wall cross-section with crack."""
#     wall_w = w - 20
#     wall_h = h - 12
#     crack_h = min(int(wall_h * a / B), wall_h - 2) if B > 0 else 10
#     ratio = a / B if B > 0 else 0
#     c = GREEN if ratio < 0.8 else (AMBER if ratio < 1.0 else RED)
    
#     return f'''<g>
# <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{ORANGE}08" stroke="{ORANGE}40"/>
# <rect x="{x+10}" y="{y+6}" width="{wall_w}" height="{wall_h}" rx="2" fill="#e2e8f0" stroke="#94a3b8"/>
# <rect x="{x+10}" y="{y+6}" width="{wall_w//4}" height="{crack_h}" fill="{RED}50"/>
# <text x="{x+14}" y="{y+6+crack_h//2+3}" fill="{RED}" font-size="{D.f_tiny}" font-weight="600">a</text>
# <circle cx="{x+w-12}" cy="{y+12}" r="4" fill="{c}"/>
# </g>'''


# def _mini_k_factors_visual(x: int, y: int, w: int, h: int, D: LadderDims) -> str:
#     """Mini K factor multiplication chain."""
#     factors = ["M", "fw", "kt", "Mk", "Mm"]
#     fw = (w - 15) // len(factors)
    
#     chain = ''.join([
#         f'<rect x="{x+5+i*(fw+2)}" y="{y+8}" width="{fw}" height="14" rx="2" fill="{PURPLE}20" stroke="{PURPLE}60"/>'
#         f'<text x="{x+5+i*(fw+2)+fw//2}" y="{y+18}" fill="{PURPLE}" font-size="{D.f_tiny}" text-anchor="middle">{f}</text>'
#         for i, f in enumerate(factors)
#     ])
    
#     return f'''<g>
# <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{PURPLE}08" stroke="{PURPLE}40"/>
# {chain}
# <text x="{x+w//2}" y="{y+h-3}" fill="#64748b" font-size="{D.f_tiny}" text-anchor="middle">× σ × √πa</text>
# </g>'''


# def _mini_paris_curve_visual(x: int, y: int, w: int, h: int, regime: int, D: LadderDims) -> str:
#     """Mini Paris law curve showing 3 regimes."""
#     # S-curve approximation
#     pts = []
#     for i in range(15):
#         dk = i / 14
#         if dk < 0.2:
#             dadn = 0.05
#         elif dk < 0.6:
#             dadn = 0.1 + (dk - 0.2) * 1.5
#         else:
#             dadn = 0.7 + (dk - 0.6) * 0.5
#         px = x + 5 + int(dk * (w - 10))
#         py = y + h - 8 - int(dadn * (h - 15))
#         pts.append(f"{px},{py}")
    
#     # Regime highlight
#     r_colors = [GRAY, AMBER, ORANGE]
#     r_x = [x + 5, x + 5 + (w-10)//3, x + 5 + 2*(w-10)//3]
#     r_w = (w - 10) // 3
    
#     highlight = f'<rect x="{r_x[regime]}" y="{y+5}" width="{r_w}" height="{h-10}" rx="2" fill="{r_colors[regime]}20"/>'
    
#     return f'''<g>
# <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{AMBER}08" stroke="{AMBER}40"/>
# {highlight}
# <polyline points="{' '.join(pts)}" fill="none" stroke="{AMBER}" stroke-width="1.5"/>
# </g>'''


# def _mini_crack_growth_visual(x: int, y: int, w: int, h: int, embedded: bool, D: LadderDims) -> str:
#     """Mini crack growth direction visualization."""
#     mid_x = x + w // 2
#     mid_y = y + h // 2
    
#     if embedded:
#         # Two-way arrows
#         arrows = f'''
# <path d="M{mid_x-15} {mid_y} L{mid_x-25} {mid_y-5} L{mid_x-25} {mid_y+5} Z" fill="{CYAN}"/>
# <path d="M{mid_x+15} {mid_y} L{mid_x+25} {mid_y-5} L{mid_x+25} {mid_y+5} Z" fill="{CYAN}"/>
# <ellipse cx="{mid_x}" cy="{mid_y}" rx="12" ry="6" fill="{RED}60"/>
# '''
#         label = "2× growth"
#     else:
#         # One-way arrow
#         arrows = f'''
# <path d="M{mid_x+10} {mid_y} L{mid_x+25} {mid_y-5} L{mid_x+25} {mid_y+5} Z" fill="{CYAN}"/>
# <path d="M{mid_x-20} {mid_y-8} L{mid_x} {mid_y} L{mid_x-20} {mid_y+8} Z" fill="{RED}60"/>
# '''
#         label = "1× growth"
    
#     return f'''<g>
# <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{CYAN}08" stroke="{CYAN}40"/>
# <rect x="{x+8}" y="{y+8}" width="{w-16}" height="{h-20}" rx="2" fill="#e2e8f0"/>
# {arrows}
# <text x="{x+w//2}" y="{y+h-3}" fill="{CYAN}" font-size="{D.f_tiny}" text-anchor="middle">{label}</text>
# </g>'''


# # ===============================================================================
# # RICH STEP CARDS
# # ===============================================================================

# def _step1_histogram(x: int, y: int, D: LadderDims, data: Dict[str, Any]) -> Tuple[str, int]:
#     """
#     Step 1: Get Histogram
#     """
#     w = D.box_w
#     hdr = 26
#     n_bins = data.get('n_bins', 87)
#     increments = data.get('increments', 100)
#     blocks = data.get('blocks', 1)
    
#     if D == Z0:
#         # Compact but informative
#         h = 140
        
#         # Mini histogram visual - aligned with separator line
#         hist_w, hist_h = 60, 48
#         hist_x = w - hist_w - 12  # Align right edge with line end
#         hist_y = hdr + 12
        
#         bar_heights = [0.15, 0.3, 0.5, 0.75, 1.0, 0.85, 0.6, 0.35, 0.2]
#         bar_w = 5
#         gap = 1
#         total_bars_w = len(bar_heights) * (bar_w + gap)
#         bar_start_x = hist_x + (hist_w - total_bars_w) // 2
        
#         bars = ''.join([
#             f'<rect x="{bar_start_x + i*(bar_w+gap)}" y="{hist_y + 4 + hist_h - 16 - int((hist_h-20)*ht)}" '
#             f'width="{bar_w}" height="{int((hist_h-20)*ht)}" rx="1" fill="{AMBER}90"/>'
#             for i, ht in enumerate(bar_heights)
#         ])
        
#         content = f'''
# <!-- Mini histogram visual -->
# <rect x="{hist_x}" y="{hist_y}" width="{hist_w}" height="{hist_h}" rx="4" fill="{AMBER}08" stroke="{AMBER}40"/>
# {bars}
# <text x="{hist_x + hist_w//2}" y="{hist_y + hist_h - 4}" fill="{AMBER}" font-size="{D.f_small}" text-anchor="middle">{n_bins} bins</text>

# <!-- Variables list -->
# <text x="12" y="{hdr + 16}" fill="#334155" font-size="{D.f_body}" font-weight="600">Read from bin[j]:</text>

# <text x="12" y="{hdr + 32}" fill="{AMBER}" font-size="{D.f_body}" font-weight="600">σₘ</text>
# <text x="28" y="{hdr + 32}" fill="#64748b" font-size="{D.f_small}">membrane stress (MPa)</text>

# <text x="12" y="{hdr + 46}" fill="{AMBER}" font-size="{D.f_body}" font-weight="600">σᵦ</text>
# <text x="28" y="{hdr + 46}" fill="#64748b" font-size="{D.f_small}">bending stress (MPa)</text>

# <text x="12" y="{hdr + 60}" fill="{AMBER}" font-size="{D.f_body}" font-weight="600">N</text>
# <text x="28" y="{hdr + 60}" fill="#64748b" font-size="{D.f_small}">cycles at this level</text>

# <line x1="12" y1="{hdr + 72}" x2="{w - 12}" y2="{hdr + 72}" stroke="#e2e8f0"/>

# <text x="12" y="{hdr + 88}" fill="{AMBER}" font-size="{D.f_body}" font-weight="600">dN</text>
# <text x="32" y="{hdr + 88}" fill="#64748b" font-size="{D.f_small}">= N / (inc × blk)</text>

# <text x="12" y="{hdr + 104}" fill="#94a3b8" font-size="{D.f_tiny}">cycles per sub-step</text>
# '''
        
#     else:
#         # Expanded with full explanations
#         h = 275
        
#         # Gray box dimensions (defined first so histogram can align)
#         box_x = 12
#         box_y = hdr + 26
#         box_w = w - 24
#         box_h = 105
        
#         # Histogram visual - aligned with gray box left edge
#         hist_w, hist_h = 65, 50
#         hist_x = box_x + box_w - hist_w - 8  # Inside gray box, right side
#         hist_y = box_y + 8
        
#         bar_heights = [0.1, 0.2, 0.35, 0.55, 0.8, 1.0, 0.9, 0.7, 0.45, 0.25, 0.12]
#         bar_w = 4
#         gap = 1
#         total_bars_w = len(bar_heights) * (bar_w + gap)
#         bar_start_x = hist_x + (hist_w - total_bars_w) // 2
        
#         bars = ''.join([
#             f'<rect x="{bar_start_x + i*(bar_w+gap)}" y="{hist_y + 4 + hist_h - 22 - int((hist_h-26)*ht)}" '
#             f'width="{bar_w}" height="{int((hist_h-26)*ht)}" rx="1" fill="{AMBER}90"/>'
#             for i, ht in enumerate(bar_heights)
#         ])
        
#         content = f'''
# <!-- Section: Read from histogram -->
# <text x="12" y="{hdr + 18}" fill="#334155" font-size="{D.f_body}" font-weight="600">Read stress spectrum bin[j]:</text>

# <!-- Gray box containing variables + histogram -->
# <rect x="{box_x}" y="{box_y}" width="{box_w}" height="{box_h}" rx="5" fill="#f8fafc" stroke="#e2e8f0"/>

# <!-- Histogram inside gray box -->
# <rect x="{hist_x}" y="{hist_y}" width="{hist_w}" height="{hist_h + 22}" rx="4" fill="{AMBER}10" stroke="{AMBER}50"/>
# {bars}
# <text x="{hist_x + hist_w//2}" y="{hist_y + hist_h + 4}" fill="{AMBER}" font-size="{D.f_small}" text-anchor="middle" font-weight="500">Rainflow</text>
# <text x="{hist_x + hist_w//2}" y="{hist_y + hist_h + 16}" fill="#64748b" font-size="{D.f_tiny}" text-anchor="middle">{n_bins} stress bins</text>

# <!-- Variables -->
# <text x="20" y="{box_y + 18}" fill="{AMBER}" font-size="{D.f_body}" font-weight="700">σₘ</text>
# <text x="38" y="{box_y + 18}" fill="#334155" font-size="{D.f_body}">Membrane stress range</text>
# <text x="20" y="{box_y + 32}" fill="#94a3b8" font-size="{D.f_tiny}">Axial/hoop stress from pressure (MPa)</text>

# <text x="20" y="{box_y + 50}" fill="{AMBER}" font-size="{D.f_body}" font-weight="700">σᵦ</text>
# <text x="38" y="{box_y + 50}" fill="#334155" font-size="{D.f_body}">Bending stress range</text>
# <text x="20" y="{box_y + 64}" fill="#94a3b8" font-size="{D.f_tiny}">Through-wall gradient from bending (MPa)</text>

# <text x="20" y="{box_y + 82}" fill="{AMBER}" font-size="{D.f_body}" font-weight="700">N</text>
# <text x="38" y="{box_y + 82}" fill="#334155" font-size="{D.f_body}">Cycle count</text>
# <text x="20" y="{box_y + 96}" fill="#94a3b8" font-size="{D.f_tiny}">How many times this stress level occurs</text>

# <!-- Section: Incremental cycles -->
# <text x="12" y="{hdr + 148}" fill="#334155" font-size="{D.f_body}" font-weight="600">Incremental cycles (dN):</text>

# <rect x="12" y="{hdr + 156}" width="{w - 24}" height="48" rx="5" fill="{AMBER}08" stroke="{AMBER}40"/>

# <text x="20" y="{hdr + 178}" fill="{AMBER}" font-size="{D.f_body + 2}" font-weight="700">dN = N / (increments × blocks)</text>
# <text x="20" y="{hdr + 194}" fill="#64748b" font-size="{D.f_small}">= N / ({increments} × {blocks}) cycles per sub-step</text>

# <text x="12" y="{hdr + 222}" fill="#64748b" font-size="{D.f_small}">Breaks large cycle counts into small integration steps</text>
# <text x="12" y="{hdr + 238}" fill="#94a3b8" font-size="{D.f_tiny}">Ensures accurate crack growth even for high-cycle bins</text>
# '''
    
#     # Input source label
#     input_svg = f'''
# <rect x="{-58}" y="{h//2 - 14}" width="50" height="28" rx="4" fill="{AMBER}10" stroke="{AMBER}" stroke-dasharray="3,2"/>
# <text x="{-33}" y="{h//2 - 2}" fill="{AMBER}" font-size="{D.f_label}" text-anchor="middle" font-weight="600">Col ⑥</text>
# <text x="{-33}" y="{h//2 + 10}" fill="#64748b" font-size="{D.f_small}" text-anchor="middle">Histo</text>
# <line x1="-8" y1="{h//2}" x2="0" y2="{h//2}" stroke="{AMBER}" stroke-dasharray="2,2"/>
# '''
    
#     svg = f'''<g transform="translate({x - w//2},{y})">
# {input_svg}
# <rect width="{w}" height="{h}" rx="10" fill="white" stroke="{AMBER}" stroke-width="2" filter="url(#shadow)"/>
# <rect width="{w}" height="{hdr}" rx="10" fill="{AMBER}"/>
# <rect y="{hdr-10}" width="{w}" height="10" fill="{AMBER}"/>
# <circle cx="18" cy="{hdr//2}" r="10" fill="white"/>
# <text x="18" y="{hdr//2+4}" fill="{AMBER}" font-size="{D.f_title}" text-anchor="middle" font-weight="700">1</text>
# <text x="{w//2+10}" y="{hdr//2+4}" fill="white" font-size="{D.f_title}" text-anchor="middle" font-weight="600">Get Histogram</text>
# {content}
# </g>'''
    
#     return svg, h



# def _step2_fad(x: int, y: int, D: LadderDims, data: Dict[str, Any]) -> Tuple[str, int]:
#     """
#     Step 2: FAD Check - Dashed region with full flowchart
#     """
#     # ===========================================================================
#     # SPACING CONTROL PANEL - ADJUST THESE VALUES TO TWEAK LAYOUT
#     # ===========================================================================
    
#     if D == Z0:
#         # --- Z0 DIMENSIONS ---
#         WIDTH_EXTRA = 200                    # Added to base width
#         PAD = 16                             # Padding from edges
        
#         # --- Z0 SPACING (gaps between elements) ---
#         TITLE_TO_STATIC = 18                 # Title -> Static loads box
#         STATIC_TO_SREF = 50                  # Static loads -> σref/K cards
#         SREF_TO_DIAMOND = 70                 # σref/K cards -> Location diamond
#         DIAMOND_TO_PILLS = 40                # Diamond -> Location pills
#         PILLS_TO_LR_KR = 100                  # Location pills -> Lr/Kr cards
#         LR_KR_TO_FAD = 45                    # Lr/Kr cards -> FAD check
#         FAD_TO_BOTTOM = 20                   # FAD check -> bottom edge
        
#         # --- Z0 ELEMENT HEIGHTS ---
#         STATIC_H = 52                        # Static loads box height
#         SREF_H = 62                          # σref/K card height
#         DIAMOND_R = 22                       # Diamond radius
#         PILL_H = 58                          # Location pill height
#         PILL_GAP = 10                        # Gap between pills
#         SCF_H = 68                           # Lr/Kr card height
#         FAD_H = 70                           # FAD check height
        
#     else:
#         # --- Z1 DIMENSIONS ---
#         WIDTH_EXTRA = 320                    # Added to base width
#         PAD = 18                             # Padding from edges
        
#         # --- Z1 SPACING (gaps between elements) ---
#         TITLE_TO_STATIC = 22                 # Title -> Static loads box
#         STATIC_TO_SREF = 60                  # Static loads -> σref/K cards
#         SREF_TO_DIAMOND = 80                 # σref/K cards -> Location diamond
#         DIAMOND_TO_PILLS = 45                # Diamond -> Location pills
#         PILLS_TO_LR_KR = 100                  # Location pills -> Lr/Kr cards
#         LR_KR_TO_FAD = 55                    # Lr/Kr cards -> FAD check
#         FAD_TO_BOTTOM = 24                   # FAD check -> bottom edge
        
#         # --- Z1 ELEMENT HEIGHTS ---
#         STATIC_H = 70                        # Static loads box height
#         SREF_H = 85                          # σref/K card height
#         DIAMOND_R = 28                       # Diamond radius
#         PILL_H = 110                         # Location pill height
#         PILL_GAP = 12                        # Gap between pills
#         SCF_H = 75                           # SCF card height
#         LR_H = 75                            # Lr card height
#         KR_H = SCF_H + 20 + LR_H             # Kr card height (spans both)
#         FAD_H = 130                          # FAD check height
    
#     # ===========================================================================
#     # END CONTROL PANEL
#     # ===========================================================================
    
#     w = D.box_w + WIDTH_EXTRA
    
#     # Extract data
#     kr = data.get('final_kr', 0.65)
#     lr = data.get('final_lr', 0.72)
#     sigma_y = data.get('sigma_y', 448)
#     sigma_u = data.get('sigma_u', 531)
#     kmat = data.get('kmat', 3162)
#     kt = data.get('kt', 1.0)
    
#     crack_location = (
#         data.get('crack_location') or 
#         data.get('location') or 
#         data.get('crack_loc') or
#         'EXTERNAL'
#     )
#     if hasattr(crack_location, 'value'):
#         crack_location = crack_location.value
#     if isinstance(crack_location, str):
#         crack_location = crack_location.upper().strip()
    
#     is_safe = kr < 0.95 if kr else True
    
#     loc_map = {
#         'EXTERNAL': 0, 'EXT': 0,
#         'INTERNAL': 1, 'INT': 1,
#         'EMBEDDED': 2, 'EMB': 2,
#         'PLATE': 3, 'PLT': 3,
#         'EDGE_PLATE': 4, 'EDGE': 4, 'EPL': 4
#     }
#     loc_idx = loc_map.get(crack_location, 0)
    
#     locations = [
#         {'id': 'EXT', 'name': 'EXTERNAL', 'sref': 'P.102', 'k': 'M.4.2'},
#         {'id': 'INT', 'name': 'INTERNAL', 'sref': 'P.104', 'k': 'M.4.3'},
#         {'id': 'EMB', 'name': 'EMBEDDED', 'sref': 'P.106', 'k': 'M.5'},
#         {'id': 'PLT', 'name': 'PLATE', 'sref': 'P.9', 'k': 'M.3'},
#         {'id': 'EPL', 'name': 'EDGE_PLATE', 'sref': 'P.9', 'k': 'M.3'},
#     ]
    
#     lr_max = (sigma_y + sigma_u) / (2 * sigma_y) if sigma_y > 0 else 1.0
    
#     layers = Layers()
    
#     # Common positions
#     cx = w // 2
#     left_x = w // 4 + 15
#     right_x = 3 * w // 4 - 15
#     box_half_w = w // 2 - PAD - 12
    
#     if D == Z0:
#         # ===================================================================
#         # Z0: COMPACT FLOWCHART
#         # ===================================================================
        
#         # --- Region Title ---
#         title_y = 28
#         layers.add_elem(f'''
# <text x="{PAD}" y="{title_y}" fill="{GREEN}" font-size="{D.f_title + 4}" font-weight="700">② FAD CHECK REGION</text>
# <text x="{w - PAD}" y="{title_y}" fill="#64748b" font-size="{D.f_body}" text-anchor="end">Failure Assessment Diagram</text>
# ''')
        
#         # --- 2.1 Static Loads Warning ---
#         box1_y = title_y + TITLE_TO_STATIC
#         layers.add_elem(f'''
# <rect x="{PAD}" y="{box1_y}" width="{w-2*PAD}" height="{STATIC_H}" rx="8" fill="#fef3c7" stroke="#f59e0b" stroke-width="2"/>
# <text x="{cx}" y="{box1_y + 22}" fill="#92400e" font-size="{D.f_body + 2}" text-anchor="middle" font-weight="700">! 2.1 STATIC LOADS</text>
# <text x="{cx}" y="{box1_y + 42}" fill="#92400e" font-size="{D.f_body}" text-anchor="middle">Pm₀ = 444 MPa, Pb₀ = 0 (NOT histogram stresses!)</text>
# ''')
        
#         # --- 2.2 σref and 2.4 K Cards ---
#         y_after_static = box1_y + STATIC_H
#         sref_y = y_after_static + STATIC_TO_SREF
        
#         # Curved split from static to σref/K
#         split2_sym(layers, cx, y_after_static, (right_x - left_x) // 2, sref_y, 
#                    AMBER, True, True)
        
#         layers.add_elem(f'''
# <rect x="{PAD}" y="{sref_y}" width="{box_half_w}" height="{SREF_H}" rx="6" fill="white" stroke="{PURPLE}" stroke-width="2"/>
# <rect x="{PAD}" y="{sref_y}" width="{box_half_w}" height="22" rx="6" fill="{PURPLE}"/>
# <rect x="{PAD}" y="{sref_y + 16}" width="{box_half_w}" height="6" fill="{PURPLE}"/>
# <text x="{left_x}" y="{sref_y + 16}" fill="white" font-size="{D.f_body}" text-anchor="middle" font-weight="600">2.2 Calc σref</text>
# <text x="{PAD + 10}" y="{sref_y + 38}" fill="#334155" font-size="{D.f_body}">Reference Stress</text>
# <text x="{PAD + 10}" y="{sref_y + 54}" fill="#64748b" font-size="{D.f_small}">BS7910 Annex P (by location)</text>
# ''')
        
#         layers.add_elem(f'''
# <rect x="{w//2 + 6}" y="{sref_y}" width="{box_half_w}" height="{SREF_H}" rx="6" fill="white" stroke="{BLUE}" stroke-width="2"/>
# <rect x="{w//2 + 6}" y="{sref_y}" width="{box_half_w}" height="22" rx="6" fill="{BLUE}"/>
# <rect x="{w//2 + 6}" y="{sref_y + 16}" width="{box_half_w}" height="6" fill="{BLUE}"/>
# <text x="{right_x}" y="{sref_y + 16}" fill="white" font-size="{D.f_body}" text-anchor="middle" font-weight="600">2.4 Calc K</text>
# <text x="{w//2 + 14}" y="{sref_y + 38}" fill="#334155" font-size="{D.f_body}">Stress Intensity</text>
# <text x="{w//2 + 14}" y="{sref_y + 54}" fill="#64748b" font-size="{D.f_small}">BS7910 Annex M (by location)</text>
# ''')
        
#         # --- Location Diamond ---
#         merge1_y = sref_y + SREF_H
#         dia_y = merge1_y + SREF_TO_DIAMOND
        
#         merge2_sym(layers, cx, merge1_y, (right_x - left_x) // 2, dia_y - DIAMOND_R,
#                    AMBER, True, True)
        
#         dia_svg, _ = render_diamond(cx, dia_y, DIAMOND_R, AMBER, "Loc?")
#         layers.add_elem(dia_svg)
#         layers.add_elem(f'<text x="{cx + DIAMOND_R + 10}" y="{dia_y + 5}" fill="#64748b" font-size="{D.f_body}">Col②</text>')
        
#         # --- 5 Location Pills ---
#         pill_y = dia_y + DIAMOND_R + DIAMOND_TO_PILLS
#         pill_w = (w - 2*PAD - 4*PILL_GAP) // 5
        
#         # positions = [PAD + i * (pill_w + PILL_GAP) + pill_w // 2 for i in range(5)]
#         total_pills_w = 5 * pill_w + 4 * PILL_GAP
#         start_x = (w - total_pills_w) // 2
#         positions = [start_x + i * (pill_w + PILL_GAP) + pill_w // 2 for i in range(5)]
#         positions[2] = cx

#         split_n_to_positions(layers, cx, dia_y + DIAMOND_R, pill_y, AMBER, positions, loc_idx)
        
#         for i, loc in enumerate(locations):
#             sel = (i == loc_idx)
#             px = positions[i] - pill_w // 2
#             fill = f'{GREEN}20' if sel else '#f8fafc'
#             stroke = GREEN if sel else '#e2e8f0'
#             tc = GREEN if sel else '#94a3b8'
#             sw = '2' if sel else '1'
#             opacity = '1' if sel else '0.4'
#             check = f'<circle cx="{px+pill_w-9}" cy="{pill_y+9}" r="5" fill="{GREEN}"/><text x="{px+pill_w-9}" y="{pill_y+12}" fill="white" font-size="6" text-anchor="middle">OK</text>' if sel else ''
            
#             layers.add_elem(f'''<g opacity="{opacity}">
# <rect x="{px}" y="{pill_y}" width="{pill_w}" height="{PILL_H}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
# <text x="{positions[i]}" y="{pill_y + 16}" fill="{tc}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">{loc['id']}</text>
# <text x="{positions[i]}" y="{pill_y + 32}" fill="{tc}90" font-size="{D.f_small}" text-anchor="middle">{loc['sref']}</text>
# <text x="{positions[i]}" y="{pill_y + 46}" fill="{tc}90" font-size="{D.f_small}" text-anchor="middle">{loc['k']}</text>
# {check}
# </g>''')
        
#         # --- Merge from pills ---
#         merge2_y = pill_y + PILL_H
#         scf_y = merge2_y + PILLS_TO_LR_KR
        
#         # merge_n_from_positions(layers, cx, merge2_y, scf_y - 15, AMBER, positions, loc_idx)
        
#         # bar_split_y = scf_y - 15
#         # layers.add_conn(line_h(left_x, bar_split_y, right_x, AMBER), True)
        
#         # layers.add_conn('\n'.join([
#         #     corner_ld(left_x, bar_split_y, CORNER_R, GREEN),
#         #     line_v(left_x, bar_split_y + CORNER_R, scf_y - ARROW_H, GREEN),
#         #     arrow_down(left_x, scf_y, GREEN),
#         # ]), True)
#         # layers.add_conn('\n'.join([
#         #     corner_rd(right_x, bar_split_y, CORNER_R, CYAN),
#         #     line_v(right_x, bar_split_y + CORNER_R, scf_y - ARROW_H, CYAN),
#         #     arrow_down(right_x, scf_y, CYAN),
#         # ]), True)

#         merge_point_y = merge2_y + (PILLS_TO_LR_KR // 3)+25
#         merge_n_from_positions(layers, cx, merge2_y, merge_point_y, AMBER, positions, loc_idx)

#         # Split to left (2.3) and right (2.5b) - both paths active
#         split2_sym(layers, cx, merge_point_y, (right_x - left_x) // 2, scf_y, AMBER, True, True)
        
#         # --- 2.3 SCF + 2.5a Lr ---
#         layers.add_elem(f'''
# <rect x="{PAD}" y="{scf_y}" width="{box_half_w}" height="{SCF_H}" rx="6" fill="{GREEN}08" stroke="{GREEN}" stroke-width="2"/>
# <text x="{PAD + 10}" y="{scf_y + 18}" fill="{GREEN}" font-size="{D.f_body}" font-weight="600">2.3 + 2.5a</text>
# <text x="{PAD + 10}" y="{scf_y + 42}" fill="{GREEN}" font-size="{D.f_body + 2}" font-weight="700">Lr = σref·kt / σy</text>
# <text x="{PAD + 10}" y="{scf_y + 60}" fill="#64748b" font-size="{D.f_small}">kt={kt:.2f}, σy={sigma_y:.0f} <- Col①</text>
# ''')
        
#         # --- 2.5b Kr ---
#         layers.add_elem(f'''
# <rect x="{w//2 + 6}" y="{scf_y}" width="{box_half_w}" height="{SCF_H}" rx="6" fill="{CYAN}08" stroke="{CYAN}" stroke-width="2"/>
# <text x="{w//2 + 14}" y="{scf_y + 18}" fill="{CYAN}" font-size="{D.f_body}" font-weight="600">2.5b</text>
# <text x="{w//2 + 14}" y="{scf_y + 42}" fill="{CYAN}" font-size="{D.f_body + 2}" font-weight="700">Kr = K / Kmat</text>
# <text x="{w//2 + 14}" y="{scf_y + 60}" fill="#64748b" font-size="{D.f_small}">Kmat={kmat:.0f} <- Col⑤</text>
# ''')
        
#         # --- 2.6 FAD Check ---
#         fad_y = scf_y + SCF_H + LR_KR_TO_FAD
#         fad_color = GREEN if is_safe else RED
        
#         merge2_to_arrow(layers, cx, scf_y + SCF_H, (right_x - left_x) // 2, fad_y,
#                         AMBER, True, True)
        
#         layers.add_elem(f'''
# <rect x="{PAD}" y="{fad_y}" width="{w-2*PAD}" height="{FAD_H}" rx="8" fill="{fad_color}08" stroke="{fad_color}" stroke-width="2"/>
# <text x="{PAD + 12}" y="{fad_y + 22}" fill="{fad_color}" font-size="{D.f_body + 2}" font-weight="700">2.6 FAD Curve Check</text>
# <text x="{PAD + 12}" y="{fad_y + 44}" fill="#334155" font-size="{D.f_body}">Kr ≤ f(Lr) AND Lr ≤ Lr_max ({lr_max:.3f})</text>
# <text x="{PAD + 12}" y="{fad_y + 62}" fill="#64748b" font-size="{D.f_small}">Kr={kr:.3f}, Lr={lr:.3f} -> {'OK SAFE (inside curve)' if is_safe else 'X FAIL (outside curve)'}</text>
# ''')
        
#         h = fad_y + FAD_H + FAD_TO_BOTTOM
        
#     else:
#         # ===================================================================
#         # Z1: FULL DETAILED FLOWCHART
#         # ===================================================================
        
#         # Location details (ORIGINAL CONTENT)
#         loc_details = [
#             {  # EXTERNAL
#                 'desc': 'Outer surface crack on cylinder OD',
#                 'sref_note': 'Uses outer radius, hoop stress at OD',
#                 'k_note': 'Curved surface, bulging factor M',
#                 'mk': 'Yes (weld)',
#                 'special': 'ri for curvature correction'
#             },
#             {  # INTERNAL
#                 'desc': 'Inner surface crack on cylinder ID',
#                 'sref_note': 'Uses inner radius, higher stress at ID',
#                 'k_note': 'Different curvature than external',
#                 'mk': 'Yes (weld)',
#                 'special': 'ri for curvature correction'
#             },
#             {  # EMBEDDED
#                 'desc': 'Buried crack within wall thickness',
#                 'sref_note': 'Uses embedment depth p',
#                 'k_note': 'Elliptical buried crack',
#                 'mk': 'No (Mk=1.0)',
#                 'special': 'p decreases, 2× growth rate'
#             },
#             {  # PLATE
#                 'desc': 'Surface crack in flat plate',
#                 'sref_note': 'Flat geometry, simpler stress',
#                 'k_note': 'No bulging (M=1.0)',
#                 'mk': 'Yes (weld)',
#                 'special': 'No curvature effects'
#             },
#             {  # EDGE_PLATE
#                 'desc': 'Edge crack in flat plate',
#                 'sref_note': 'Flat geometry, edge boundary',
#                 'k_note': 'Higher K due to free edge',
#                 'mk': 'Yes (weld)',
#                 'special': 'Free edge stress concentration'
#             },
#         ]
        
#         # --- Region Title ---
#         title_y = 32
#         layers.add_elem(f'''
# <text x="{PAD}" y="{title_y}" fill="{GREEN}" font-size="{D.f_title + 6}" font-weight="700">② FAD CHECK REGION</text>
# <text x="{w - PAD}" y="{title_y}" fill="#64748b" font-size="{D.f_body + 1}" text-anchor="end">Failure Assessment Diagram</text>
# ''')
        
#         # --- 2.1 Static Loads Warning ---
#         box1_y = title_y + TITLE_TO_STATIC
#         layers.add_elem(f'''
# <rect x="{PAD}" y="{box1_y}" width="{w-2*PAD}" height="{STATIC_H}" rx="8" fill="#fef3c7" stroke="#f59e0b" stroke-width="2"/>
# <text x="{cx}" y="{box1_y + 26}" fill="#92400e" font-size="{D.f_body + 4}" text-anchor="middle" font-weight="700">! STATIC LOAD CHECK</text>
# <text x="{cx}" y="{box1_y + 48}" fill="#92400e" font-size="{D.f_body + 1}" text-anchor="middle">Pm₀ = 444 MPa, Pb₀ = 0 - NOT histogram stresses!</text>
# <text x="{cx}" y="{box1_y + 66}" fill="#64748b" font-size="{D.f_body}" text-anchor="middle">+ Current crack: a, c (Col③) | Geometry: B, W, ri (Col④)</text>
# ''')
        
#         # --- 2.2 σref and 2.4 K Cards ---
#         y_after_static = box1_y + STATIC_H
#         sref_y = y_after_static + STATIC_TO_SREF
        
#         split2_sym(layers, cx, y_after_static, (right_x - left_x) // 2, sref_y,
#                    AMBER, True, True)
        
#         layers.add_elem(f'''
# <rect x="{PAD}" y="{sref_y}" width="{box_half_w}" height="{SREF_H}" rx="8" fill="white" stroke="{PURPLE}" stroke-width="2"/>
# <rect x="{PAD}" y="{sref_y}" width="{box_half_w}" height="28" rx="8" fill="{PURPLE}"/>
# <rect x="{PAD}" y="{sref_y + 22}" width="{box_half_w}" height="6" fill="{PURPLE}"/>
# <text x="{left_x}" y="{sref_y + 20}" fill="white" font-size="{D.f_body + 2}" text-anchor="middle" font-weight="600">2.2 Calculate σref</text>
# <text x="{PAD + 12}" y="{sref_y + 48}" fill="#334155" font-size="{D.f_body + 1}" font-weight="500">Reference stress (BS7910 Annex P)</text>
# <text x="{PAD + 12}" y="{sref_y + 66}" fill="#64748b" font-size="{D.f_body}">Formula selected by Location (Col②)</text>
# <text x="{PAD + 12}" y="{sref_y + 82}" fill="#94a3b8" font-size="{D.f_small}">Uses: Pm₀, Pb₀, a, c, B, W, ri, p</text>
# ''')
        
#         layers.add_elem(f'''
# <rect x="{w//2 + 8}" y="{sref_y}" width="{box_half_w}" height="{SREF_H}" rx="8" fill="white" stroke="{BLUE}" stroke-width="2"/>
# <rect x="{w//2 + 8}" y="{sref_y}" width="{box_half_w}" height="28" rx="8" fill="{BLUE}"/>
# <rect x="{w//2 + 8}" y="{sref_y + 22}" width="{box_half_w}" height="6" fill="{BLUE}"/>
# <text x="{right_x}" y="{sref_y + 20}" fill="white" font-size="{D.f_body + 2}" text-anchor="middle" font-weight="600">2.4 Calculate K</text>
# <text x="{w//2 + 18}" y="{sref_y + 48}" fill="#334155" font-size="{D.f_body + 1}" font-weight="500">Stress intensity (BS7910 Annex M)</text>
# <text x="{w//2 + 18}" y="{sref_y + 66}" fill="#64748b" font-size="{D.f_body}">Formula selected by Location (Col②)</text>
# <text x="{w//2 + 18}" y="{sref_y + 82}" fill="#94a3b8" font-size="{D.f_small}">Y factors: M, fw, Mm, Mb, Mk</text>
# ''')
        
#         # --- Location Diamond ---
#         merge1_y = sref_y + SREF_H
#         dia_y = merge1_y + SREF_TO_DIAMOND
        
#         merge2_sym(layers, cx, merge1_y, (right_x - left_x) // 2, dia_y - DIAMOND_R,
#                    AMBER, True, True)
        
#         dia_svg, _ = render_diamond(cx, dia_y, DIAMOND_R, AMBER, "Loc?")
#         layers.add_elem(dia_svg)
#         layers.add_elem(f'<text x="{cx + DIAMOND_R + 12}" y="{dia_y + 6}" fill="#64748b" font-size="{D.f_body + 1}">Col②</text>')
        
#         # --- 5 Location Pills (Single Row with Full Details) ---
#         pill_y = dia_y + DIAMOND_R + DIAMOND_TO_PILLS
#         pill_w = (w - 2*PAD - 4*PILL_GAP) // 5
        
#         # positions = [PAD + i * (pill_w + PILL_GAP) + pill_w // 2 for i in range(5)]
#         total_pills_w = 5 * pill_w + 4 * PILL_GAP
#         start_x = (w - total_pills_w) // 2
#         positions = [start_x + i * (pill_w + PILL_GAP) + pill_w // 2 for i in range(5)]
#         positions[2] = cx
#         split_n_to_positions(layers, cx, dia_y + DIAMOND_R, pill_y, AMBER, positions, loc_idx)
        
#         for i, loc in enumerate(locations):
#             sel = (i == loc_idx)
#             d = loc_details[i]
#             px = positions[i] - pill_w // 2
#             fill = f'{GREEN}12' if sel else '#fafafa'
#             stroke = GREEN if sel else '#e2e8f0'
#             sw = '2.5' if sel else '1'
#             opacity = '1' if sel else '0.35'
#             tc = '#334155' if sel else '#94a3b8'
#             hc = GREEN if sel else '#94a3b8'
            
#             check = f'''<circle cx="{px+pill_w-14}" cy="{pill_y+14}" r="8" fill="{GREEN}"/>
# <text x="{px+pill_w-14}" y="{pill_y+18}" fill="white" font-size="10" text-anchor="middle" font-weight="700">OK</text>''' if sel else ''
            
#             layers.add_elem(f'''<g opacity="{opacity}">
# <rect x="{px}" y="{pill_y}" width="{pill_w}" height="{PILL_H}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
# {check}
# <text x="{positions[i]}" y="{pill_y + 18}" fill="{hc}" font-size="{D.f_body + 1}" text-anchor="middle" font-weight="700">{loc['name']}</text>
# <text x="{positions[i]}" y="{pill_y + 32}" fill="{tc}" font-size="{D.f_tiny}" text-anchor="middle">{d['desc']}</text>

# <text x="{positions[i]}" y="{pill_y + 50}" fill="{PURPLE}" font-size="{D.f_small}" text-anchor="middle" font-weight="600">σref: {loc['sref']}</text>
# <text x="{positions[i]}" y="{pill_y + 64}" fill="{tc}" font-size="{D.f_tiny}" text-anchor="middle">{d['sref_note']}</text>

# <text x="{positions[i]}" y="{pill_y + 82}" fill="{BLUE}" font-size="{D.f_small}" text-anchor="middle" font-weight="600">K: {loc['k']}</text>
# <text x="{positions[i]}" y="{pill_y + 96}" fill="{tc}" font-size="{D.f_tiny}" text-anchor="middle">{d['k_note']}</text>

# <text x="{positions[i]}" y="{pill_y + 108}" fill="{tc}" font-size="{D.f_tiny}" text-anchor="middle">Mk: {d['mk']}</text>
# </g>''')
        
#         # --- Merge from pills ---
#         merge2_y = pill_y + PILL_H
#         scf_y = merge2_y + PILLS_TO_LR_KR
        
#         # merge_n_from_positions(layers, cx, merge2_y, scf_y - 20, AMBER, positions, loc_idx)
        
#         # bar_split_y = scf_y - 20
#         # layers.add_conn(line_h(left_x, bar_split_y, right_x, AMBER), True)
        
#         # layers.add_conn('\n'.join([
#         #     corner_ld(left_x, bar_split_y, CORNER_R, AMBER),
#         #     line_v(left_x, bar_split_y + CORNER_R, scf_y - ARROW_H, AMBER),
#         #     arrow_down(left_x, scf_y, AMBER),
#         # ]), True)
#         # layers.add_conn('\n'.join([
#         #     corner_rd(right_x, bar_split_y, CORNER_R, CYAN),
#         #     line_v(right_x, bar_split_y + CORNER_R, scf_y - ARROW_H, CYAN),
#         #     arrow_down(right_x, scf_y, CYAN),
#         # ]), True)

#         merge_point_y = merge2_y + (PILLS_TO_LR_KR // 3) +25
#         merge_n_from_positions(layers, cx, merge2_y, merge_point_y, AMBER, positions, loc_idx)

#         # Split to left (2.3) and right (2.5b) - both paths active
#         split2_sym(layers, cx, merge_point_y, (right_x - left_x) // 2, scf_y, AMBER, True, True)
        
#         # --- 2.3 Apply SCF ---
#         layers.add_elem(f'''
# <rect x="{PAD}" y="{scf_y}" width="{box_half_w}" height="{SCF_H}" rx="6" fill="{AMBER}08" stroke="{AMBER}" stroke-width="2"/>
# <text x="{PAD + 12}" y="{scf_y + 22}" fill="{AMBER}" font-size="{D.f_body + 1}" font-weight="600">2.3 Apply SCF</text>
# <text x="{PAD + 12}" y="{scf_y + 48}" fill="{AMBER}" font-size="{D.f_body + 4}" font-weight="700">σref_scf = σref × kt</text>
# <text x="{PAD + 12}" y="{scf_y + 68}" fill="#64748b" font-size="{D.f_body}">kt = {kt:.2f} <- Col① (weld SCF)</text>
# ''')
        
#         # --- 2.5a Lr ---
#         lr_y = scf_y + SCF_H + 20
        
#         layers.add_elem(f'''
# <rect x="{PAD}" y="{lr_y}" width="{box_half_w}" height="{LR_H}" rx="6" fill="{GREEN}10" stroke="{GREEN}" stroke-width="2"/>
# <text x="{PAD + 12}" y="{lr_y + 22}" fill="{GREEN}" font-size="{D.f_body + 1}" font-weight="600">2.5a Load Ratio</text>
# <text x="{PAD + 12}" y="{lr_y + 50}" fill="{GREEN}" font-size="{D.f_body + 5}" font-weight="700">Lr = σref_scf / σy</text>
# <text x="{PAD + 12}" y="{lr_y + 70}" fill="#64748b" font-size="{D.f_body}">σy = {sigma_y:.0f} MPa <- Col① | Load ratio</text>
# ''')
        
#         add_dot(layers, left_x, scf_y + SCF_H, AMBER)
#         layers.add_conn('\n'.join([
#             line_v(left_x, scf_y + SCF_H + CONN_R, lr_y - ARROW_H, GREEN),
#             arrow_down(left_x, lr_y, GREEN),
#         ]), True)
        
#         # --- 2.5b Kr ---
#         layers.add_elem(f'''
# <rect x="{w//2 + 8}" y="{scf_y}" width="{box_half_w}" height="{KR_H}" rx="6" fill="{CYAN}08" stroke="{CYAN}" stroke-width="2"/>
# <text x="{w//2 + 18}" y="{scf_y + 22}" fill="{CYAN}" font-size="{D.f_body + 1}" font-weight="600">2.5b Fracture Ratio</text>
# <text x="{w//2 + 18}" y="{scf_y + 54}" fill="{CYAN}" font-size="{D.f_body + 6}" font-weight="700">Kr = K / Kmat</text>
# <text x="{w//2 + 18}" y="{scf_y + 78}" fill="#64748b" font-size="{D.f_body}">Kmat = {kmat:.0f} MPa√mm <- Col⑤</text>
# <line x1="{w//2 + 18}" y1="{scf_y + 94}" x2="{w - PAD - 12}" y2="{scf_y + 94}" stroke="{CYAN}40"/>
# <text x="{w//2 + 18}" y="{scf_y + 116}" fill="#64748b" font-size="{D.f_body}">Fracture ratio measures how</text>
# <text x="{w//2 + 18}" y="{scf_y + 136}" fill="#64748b" font-size="{D.f_body}">close to brittle fracture</text>
# <text x="{w//2 + 18}" y="{scf_y + 156}" fill="#94a3b8" font-size="{D.f_small}">Kr = 1.0 means at fracture point</text>
# ''')
        
#         # --- 2.6 FAD Curve Check ---
#         fad_y = lr_y + LR_H + LR_KR_TO_FAD
#         fad_color = GREEN if is_safe else RED
        
#         merge2_to_arrow(layers, cx, lr_y + LR_H, (right_x - left_x) // 2, fad_y,
#                         AMBER, True, True)
        
#         # FAD curve visualization
#         fad_curve_x = w - PAD - 125
#         fad_curve_y = fad_y + 22
#         fad_curve_w = 115
#         fad_curve_h = 88
        
#         fad_pts = []
#         for i in range(15):
#             lr_pt = i * 0.09
#             kr_pt = (1 - 0.14 * lr_pt**2) * (0.3 + 0.7 / (1 + 0.5 * lr_pt**6))
#             px = fad_curve_x + 14 + int(lr_pt * (fad_curve_w - 28) / 1.2)
#             py = fad_curve_y + fad_curve_h - 16 - int(kr_pt * (fad_curve_h - 32))
#             fad_pts.append(f"{px},{py}")
        
#         pt_x = fad_curve_x + 14 + int(min((lr or 0.5), 1.2) * (fad_curve_w - 28) / 1.2)
#         pt_y = fad_curve_y + fad_curve_h - 16 - int(min((kr or 0.5), 1.0) * (fad_curve_h - 32))
        
#         layers.add_elem(f'''
# <rect x="{PAD}" y="{fad_y}" width="{w-2*PAD}" height="{FAD_H}" rx="8" fill="{fad_color}05" stroke="{fad_color}" stroke-width="2"/>
# <text x="{PAD + 14}" y="{fad_y + 26}" fill="{fad_color}" font-size="{D.f_body + 4}" font-weight="700">2.6 FAD Curve Check</text>

# <text x="{PAD + 14}" y="{fad_y + 52}" fill="#334155" font-size="{D.f_body + 1}" font-weight="500">Check 1: Kr ≤ f(Lr)</text>
# <text x="{PAD + 14}" y="{fad_y + 72}" fill="#64748b" font-size="{D.f_body}">f(Lr) = (1 - 0.14·Lr²) × (0.3 + 0.7·e^(-0.65·Lr⁶))</text>

# <text x="{PAD + 14}" y="{fad_y + 98}" fill="#334155" font-size="{D.f_body + 1}" font-weight="500">Check 2: Lr ≤ Lr_max = {lr_max:.3f}</text>
# <text x="{PAD + 14}" y="{fad_y + 118}" fill="#64748b" font-size="{D.f_body}">Lr_max = (σy + σu) / (2·σy) <- Col①</text>

# <!-- FAD Curve -->
# <rect x="{fad_curve_x}" y="{fad_curve_y}" width="{fad_curve_w}" height="{fad_curve_h}" rx="6" fill="{GREEN}08" stroke="{GREEN}80"/>
# <polyline points="{' '.join(fad_pts)}" fill="none" stroke="{GREEN}" stroke-width="2.5"/>
# <circle cx="{pt_x}" cy="{pt_y}" r="8" fill="{fad_color}"/>
# <text x="{fad_curve_x + 14}" y="{fad_curve_y + 20}" fill="#64748b" font-size="{D.f_body + 1}">Kr</text>
# <text x="{fad_curve_x + fad_curve_w - 20}" y="{fad_curve_y + fad_curve_h - 8}" fill="#64748b" font-size="{D.f_body + 1}">Lr</text>
# <text x="{fad_curve_x + fad_curve_w//2 + 14}" y="{fad_curve_y + 24}" fill="{RED}90" font-size="{D.f_body}">FAIL</text>
# <text x="{fad_curve_x + fad_curve_w//3 - 5}" y="{fad_curve_y + fad_curve_h - 28}" fill="{GREEN}" font-size="{D.f_body}">SAFE</text>
# ''')
        
#         h = fad_y + FAD_H + FAD_TO_BOTTOM
    
#     # Input source label
#     input_h = 110 if D == Z1 else 85
#     input_svg = f'''
# <rect x="{-78}" y="{h//2 - input_h//2}" width="68" height="{input_h}" rx="8" fill="{GREEN}10" stroke="{GREEN}" stroke-dasharray="5,3"/>
# <text x="{-44}" y="{h//2 - input_h//2 + 24}" fill="{GREEN}" font-size="{D.f_label + 2}" text-anchor="middle" font-weight="600">Col①②</text>
# <text x="{-44}" y="{h//2 - input_h//2 + 46}" fill="{GREEN}" font-size="{D.f_label + 2}" text-anchor="middle" font-weight="600">③④⑤</text>
# <text x="{-44}" y="{h//2 - input_h//2 + 68}" fill="#64748b" font-size="{D.f_body}" text-anchor="middle">Multiple</text>
# <text x="{-44}" y="{h//2 - input_h//2 + 86}" fill="#64748b" font-size="{D.f_body}" text-anchor="middle">inputs</text>
# <line x1="-10" y1="{h//2}" x2="0" y2="{h//2}" stroke="{GREEN}" stroke-dasharray="4,2"/>
# '''
    
#     svg = f'''<g transform="translate({x - w//2},{y})">
# {input_svg}
# <rect width="{w}" height="{h}" rx="16" fill="none" stroke="{GREEN}" stroke-width="3" stroke-dasharray="12,6"/>
# {layers.render()}
# </g>'''
    
#     return svg, h



# def _step3_geometry(x: int, y: int, D: LadderDims, data: Dict[str, Any]) -> Tuple[str, int]:
#     """
#     Step 3: Geometry Check - Location-dependent BS7910 limits
    
#     Code reference:
#         geom_ok, geom_msg = check_geometry_limits(
#             self.crack_location, a, c, self.B, self.W, self.ri, p
#         )
    
#     Different checks per location:
#     - EXTERNAL: a/B, 2c/W, a/2c limits (M.4.2)
#     - INTERNAL: a/B, a/c, B/ri limits (M.4.3)
#     - EMBEDDED: a/2c, 2c/W, a+2p limits (M.5)
#     - PLATE: 2c/W, a/2c, a/B limits (M.3)
#     - EDGE_PLATE: Same as EMBEDDED
#     """
#     # ===========================================================================
#     # SPACING CONTROL PANEL
#     # ===========================================================================
    
#     if D == Z0:
#         WIDTH_EXTRA = 140
#         PAD = 14
        
#         TITLE_TO_DIAMOND = 30
#         DIAMOND_TO_PILLS = 35
#         PILLS_TO_CHECK = 60
#         CHECK_TO_BOTTOM = 16
        
#         DIAMOND_R = 20
#         PILL_H = 52
#         PILL_GAP = 8
#         CHECK_H = 50
        
#     else:
#         WIDTH_EXTRA = 220
#         PAD = 16
        
#         TITLE_TO_DIAMOND = 38
#         DIAMOND_TO_PILLS = 42
#         PILLS_TO_CHECK = 70
#         CHECK_TO_BOTTOM = 20
        
#         DIAMOND_R = 24
#         PILL_H = 95
#         PILL_GAP = 10
#         CHECK_H = 70
    
#     # ===========================================================================
#     # END CONTROL PANEL
#     # ===========================================================================
    
#     w = D.box_w + WIDTH_EXTRA
#     hdr = 28
    
#     # Extract data
#     wt = data.get('wt', 31.75)
#     init_a = data.get('init_a', 2.0)
#     init_2c = data.get('init_2c', 15.0)
#     W_dim = data.get('W', 500.0)
#     ri = data.get('ri', 150.0)
#     p = data.get('p', 0.0)
    
#     a_B = init_a / wt if wt > 0 else 0
#     a_c = init_a / (init_2c / 2) if init_2c > 0 else 0
    
#     crack_location = (
#         data.get('crack_loc') or  
#         'EXTERNAL'
#     )
#     if hasattr(crack_location, 'value'):
#         crack_location = crack_location.value
#     if isinstance(crack_location, str):
#         crack_location = crack_location.upper().strip()
    
#     loc_map = {
#         'EXTERNAL': 0, 'EXT': 0,
#         'INTERNAL': 1, 'INT': 1,
#         'EMBEDDED': 2, 'EMB': 2,
#         'PLATE': 3, 'PLT': 3,
#         'EDGE_PLATE': 4, 'EDGE': 4, 'EPL': 4
#     }
#     loc_idx = loc_map.get(crack_location, 0)
    
#     # Location-specific limit details
#     loc_limits = [
#         {  # EXTERNAL
#             'id': 'EXT', 'name': 'EXTERNAL', 'ref': 'M.4.2',
#             'checks': ['a/B ≤ 0.8', '2c ≤ 0.8W', 'a/2c ∈ (0,1]', 'a/B < f(a/c)'],
#             'detail': 'Surface crack on OD',
#         },
#         {  # INTERNAL
#             'id': 'INT', 'name': 'INTERNAL', 'ref': 'M.4.3',
#             'checks': ['a/B ≤ 0.8', '0.1 ≤ a/c ≤ 1', 'B/ri ∈ [0.1,0.2]'],
#             'detail': 'Surface crack on ID',
#         },
#         {  # EMBEDDED
#             'id': 'EMB', 'name': 'EMBEDDED', 'ref': 'M.5',
#             'checks': ['(a/2)/2c ≤ 1', '2c/W ≤ 0.5', 'a+2p < B'],
#             'detail': 'Buried crack in wall',
#         },
#         {  # PLATE
#             'id': 'PLT', 'name': 'PLATE', 'ref': 'M.3',
#             'checks': ['2c ≤ 0.8W', 'a/2c ∈ (0,1]', 'a/B < f(a/c)'],
#             'detail': 'Surface crack flat plate',
#         },
#         {  # EDGE_PLATE
#             'id': 'EPL', 'name': 'EDGE_PLT', 'ref': 'M.3',
#             'checks': ['(a/2)/2c ≤ 1', '2c/W ≤ 0.5', 'a+2p < B'],
#             'detail': 'Embedded in flat plate',
#         },
#     ]
    
#     layers = Layers()
    
#     cx = w // 2
    
#     if D == Z0:
#         # ===================================================================
#         # Z0: COMPACT FLOWCHART
#         # ===================================================================
        
#         # Title
#         title_y = hdr + 18
#         layers.add_elem(f'''
# <text x="{PAD}" y="{title_y}" fill="{ORANGE}" font-size="{D.f_body + 1}" font-weight="600">BS7910 Dimension Limits</text>
# <text x="{w - PAD}" y="{title_y}" fill="#64748b" font-size="{D.f_small}" text-anchor="end">by Location</text>
# ''')
        
#         # Location Diamond
#         dia_y = title_y + TITLE_TO_DIAMOND
#         dia_svg, _ = render_diamond(cx, dia_y, DIAMOND_R, ORANGE, "Loc?")
#         layers.add_elem(dia_svg)
#         layers.add_elem(f'<text x="{cx + DIAMOND_R + 8}" y="{dia_y + 4}" fill="#64748b" font-size="{D.f_small}">Col②</text>')
        
#         # 5 Location Pills
#         pill_y = dia_y + DIAMOND_R + DIAMOND_TO_PILLS
#         pill_w = (w - 2*PAD - 4*PILL_GAP) // 5
        
#         total_pills_w = 5 * pill_w + 4 * PILL_GAP
#         start_x = (w - total_pills_w) // 2
#         positions = [start_x + i * (pill_w + PILL_GAP) + pill_w // 2 for i in range(5)]
#         positions[2] = cx
        
#         split_n_to_positions(layers, cx, dia_y + DIAMOND_R, pill_y, ORANGE, positions, loc_idx)
        
#         for i, loc in enumerate(loc_limits):
#             sel = (i == loc_idx)
#             px = positions[i] - pill_w // 2
#             fill = f'{GREEN}20' if sel else '#f8fafc'
#             stroke = GREEN if sel else '#e2e8f0'
#             tc = GREEN if sel else '#94a3b8'
#             sw = '2' if sel else '1'
#             opacity = '1' if sel else '0.4'
#             check = f'<circle cx="{px+pill_w-8}" cy="{pill_y+8}" r="4" fill="{GREEN}"/><text x="{px+pill_w-8}" y="{pill_y+11}" fill="white" font-size="5" text-anchor="middle">OK</text>' if sel else ''
            
#             # Show first 2 checks only in Z0
#             checks_text = ''.join([
#                 f'<text x="{positions[i]}" y="{pill_y + 28 + j*11}" fill="{tc}90" font-size="{D.f_tiny}" text-anchor="middle">{chk}</text>'
#                 for j, chk in enumerate(loc['checks'][:2])
#             ])
            
#             layers.add_elem(f'''<g opacity="{opacity}">
# <rect x="{px}" y="{pill_y}" width="{pill_w}" height="{PILL_H}" rx="5" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
# <text x="{positions[i]}" y="{pill_y + 14}" fill="{tc}" font-size="{D.f_label}" text-anchor="middle" font-weight="700">{loc['id']}</text>
# {checks_text}
# {check}
# </g>''')
        
#         # Merge from pills to check box
#         merge_y = pill_y + PILL_H
#         check_y = merge_y + PILLS_TO_CHECK
        
#         merge_point_y = merge_y + (PILLS_TO_CHECK // 2)
#         merge_n_from_positions(layers, cx, merge_y, merge_point_y, ORANGE, positions, loc_idx)
        
#         add_dot(layers, cx, merge_point_y, ORANGE)
#         layers.add_conn('\n'.join([
#             line_v(cx, merge_point_y + CONN_R, check_y - ARROW_H, ORANGE),
#             arrow_down(cx, check_y, ORANGE),
#         ]), True)
        
#         # Check Result Box
#         is_ok = a_B < 0.8 and a_c <= 1.0
#         check_color = GREEN if is_ok else RED
        
#         layers.add_elem(f'''
# <rect x="{PAD}" y="{check_y}" width="{w-2*PAD}" height="{CHECK_H}" rx="6" fill="{check_color}08" stroke="{check_color}" stroke-width="2"/>
# <text x="{cx}" y="{check_y + 20}" fill="{check_color}" font-size="{D.f_body}" text-anchor="middle" font-weight="600">All limits satisfied?</text>
# <text x="{cx}" y="{check_y + 38}" fill="#64748b" font-size="{D.f_small}" text-anchor="middle">a/B={a_B:.3f}, a/c={a_c:.2f} -> {'OK OK' if is_ok else 'X FAIL'}</text>
# ''')
        
#         h = check_y + CHECK_H + CHECK_TO_BOTTOM
        
#     else:
#         # ===================================================================
#         # Z1: FULL DETAILED FLOWCHART
#         # ===================================================================
        
#         # Title
#         title_y = hdr + 22
#         layers.add_elem(f'''
# <text x="{PAD}" y="{title_y}" fill="{ORANGE}" font-size="{D.f_body + 2}" font-weight="700">BS7910 Geometry Limits</text>
# <text x="{w - PAD}" y="{title_y}" fill="#64748b" font-size="{D.f_body}" text-anchor="end">checkCrackDimLimits.m</text>
# ''')
        
#         # Location Diamond
#         dia_y = title_y + TITLE_TO_DIAMOND
#         dia_svg, _ = render_diamond(cx, dia_y, DIAMOND_R, ORANGE, "Loc?")
#         layers.add_elem(dia_svg)
#         layers.add_elem(f'<text x="{cx + DIAMOND_R + 10}" y="{dia_y + 5}" fill="#64748b" font-size="{D.f_body}">Col②</text>')
        
#         # 5 Location Pills with full details
#         pill_y = dia_y + DIAMOND_R + DIAMOND_TO_PILLS
#         pill_w = (w - 2*PAD - 4*PILL_GAP) // 5
        
#         total_pills_w = 5 * pill_w + 4 * PILL_GAP
#         start_x = (w - total_pills_w) // 2
#         positions = [start_x + i * (pill_w + PILL_GAP) + pill_w // 2 for i in range(5)]
#         positions[2] = cx
        
#         split_n_to_positions(layers, cx, dia_y + DIAMOND_R, pill_y, ORANGE, positions, loc_idx)
        
#         for i, loc in enumerate(loc_limits):
#             sel = (i == loc_idx)
#             px = positions[i] - pill_w // 2
#             fill = f'{GREEN}12' if sel else '#fafafa'
#             stroke = GREEN if sel else '#e2e8f0'
#             sw = '2.5' if sel else '1'
#             opacity = '1' if sel else '0.35'
#             tc = '#334155' if sel else '#94a3b8'
#             hc = GREEN if sel else '#94a3b8'
            
#             check = f'''<circle cx="{px+pill_w-12}" cy="{pill_y+12}" r="7" fill="{GREEN}"/>
# <text x="{px+pill_w-12}" y="{pill_y+16}" fill="white" font-size="9" text-anchor="middle" font-weight="700">OK</text>''' if sel else ''
            
#             # All checks for Z1
#             checks_text = ''.join([
#                 f'<text x="{positions[i]}" y="{pill_y + 44 + j*14}" fill="{tc}" font-size="{D.f_small}" text-anchor="middle">{chk}</text>'
#                 for j, chk in enumerate(loc['checks'])
#             ])
            
#             layers.add_elem(f'''<g opacity="{opacity}">
# <rect x="{px}" y="{pill_y}" width="{pill_w}" height="{PILL_H}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
# {check}
# <text x="{positions[i]}" y="{pill_y + 18}" fill="{hc}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">{loc['name']}</text>
# <text x="{positions[i]}" y="{pill_y + 32}" fill="{ORANGE}" font-size="{D.f_small}" text-anchor="middle">{loc['ref']}</text>
# {checks_text}
# </g>''')
        
#         # Merge from pills to check box
#         merge_y = pill_y + PILL_H
#         check_y = merge_y + PILLS_TO_CHECK
        
#         merge_point_y = merge_y + (PILLS_TO_CHECK // 2)
#         merge_n_from_positions(layers, cx, merge_y, merge_point_y, ORANGE, positions, loc_idx)
        
#         add_dot(layers, cx, merge_point_y, ORANGE)
#         layers.add_conn('\n'.join([
#             line_v(cx, merge_point_y + CONN_R, check_y - ARROW_H, ORANGE),
#             arrow_down(cx, check_y, ORANGE),
#         ]), True)
        
#         # Check Result Box with details
#         is_ok = a_B < 0.8 and a_c <= 1.0
#         check_color = GREEN if is_ok else RED
        
#         layers.add_elem(f'''
# <rect x="{PAD}" y="{check_y}" width="{w-2*PAD}" height="{CHECK_H}" rx="8" fill="{check_color}05" stroke="{check_color}" stroke-width="2"/>
# <text x="{PAD + 12}" y="{check_y + 22}" fill="{check_color}" font-size="{D.f_body + 1}" font-weight="700">Geometry Limits Check</text>
# <text x="{PAD + 12}" y="{check_y + 42}" fill="#334155" font-size="{D.f_body}">Current: a={init_a:.2f}mm, 2c={init_2c:.1f}mm, B={wt:.1f}mm</text>
# <text x="{PAD + 12}" y="{check_y + 60}" fill="#64748b" font-size="{D.f_small}">a/B = {a_B:.4f}, a/c = {a_c:.3f} -> {'OK Within limits' if is_ok else 'X Limit exceeded'}</text>
# ''')
        
#         h = check_y + CHECK_H + CHECK_TO_BOTTOM
    
#     # Input source label
#     input_h = 55 if D == Z1 else 42
#     input_svg = f'''
# <rect x="{-62}" y="{h//2 - input_h//2}" width="52" height="{input_h}" rx="6" fill="{ORANGE}10" stroke="{ORANGE}" stroke-dasharray="4,2"/>
# <text x="{-36}" y="{h//2 - input_h//2 + 18}" fill="{ORANGE}" font-size="{D.f_label + 1}" text-anchor="middle" font-weight="600">Col②④</text>
# <text x="{-36}" y="{h//2 - input_h//2 + 34}" fill="#64748b" font-size="{D.f_small}" text-anchor="middle">Loc+</text>
# <text x="{-36}" y="{h//2 - input_h//2 + 46}" fill="#64748b" font-size="{D.f_small}" text-anchor="middle">Geom</text>
# <line x1="-10" y1="{h//2}" x2="0" y2="{h//2}" stroke="{ORANGE}" stroke-dasharray="3,2"/>
# '''
    
#     svg = f'''<g transform="translate({x - w//2},{y})">
# {input_svg}
# <rect width="{w}" height="{h}" rx="12" fill="white" stroke="{ORANGE}" stroke-width="2" filter="url(#shadow)"/>
# <rect width="{w}" height="{hdr}" rx="12" fill="{ORANGE}"/>
# <rect y="{hdr-10}" width="{w}" height="10" fill="{ORANGE}"/>
# <circle cx="20" cy="{hdr//2}" r="11" fill="white"/>
# <text x="20" y="{hdr//2+4}" fill="{ORANGE}" font-size="{D.f_title}" text-anchor="middle" font-weight="700">3</text>
# <text x="{w//2 + 12}" y="{hdr//2+4}" fill="white" font-size="{D.f_title}" text-anchor="middle" font-weight="600">Geometry Check</text>
# {layers.render()}
# </g>'''
    
#     return svg, h


# def _step4_calculate_k(x: int, y: int, D: LadderDims, data: Dict[str, Any]) -> Tuple[str, int]:
#     """
#     Step 4: Calculate ΔK (DYNAMIC - per histogram bin)
    
#     Unlike Step 2 (static safety check with Pm0=444, Pb0=0),
#     this step uses ACTUAL histogram bin stresses to calculate:
#     - ΔK90 -> feeds da/dN in Paris law
#     - ΔK0  -> feeds dc/dN in Paris law
    
#     Code reference:
#         K90, K0 = self._calculate_K(a, c, p, Pm, Pb)  # Pm,Pb from histogram
#     """
#     # ===========================================================================
#     # SPACING CONTROL PANEL
#     # ===========================================================================
    
#     if D == Z0:
#         WIDTH_EXTRA = 200
#         PAD = 14
        
#         TITLE_TO_CONTEXT = 20
#         CONTEXT_TO_DIAMOND = 24
#         DIAMOND_TO_PILLS = 26
#         PILLS_TO_Y = 38
#         Y_TO_K = 32
#         K_TO_OUTPUT = 30
#         OUTPUT_TO_BOTTOM = 14
        
#         DIAMOND_R = 18
#         CONTEXT_H = 48
#         PILL_H = 50
#         PILL_GAP = 8
#         Y_BOX_H = 58
#         K_BOX_H = 52
#         OUTPUT_H = 62
        
#     else:
#         WIDTH_EXTRA = 380
#         PAD = 16
        
#         TITLE_TO_CONTEXT = 24
#         CONTEXT_TO_DIAMOND = 28
#         DIAMOND_TO_PILLS = 32
#         PILLS_TO_Y = 48
#         Y_TO_K = 42
#         K_TO_OUTPUT = 42
#         OUTPUT_TO_BOTTOM = 18
        
#         DIAMOND_R = 22
#         CONTEXT_H = 95
#         PILL_H = 115
#         PILL_GAP = 10
#         Y_BOX_H = 125
#         K_BOX_H = 105
#         OUTPUT_H = 125
    
#     w = D.box_w + WIDTH_EXTRA
#     hdr = 28
    
#     # Extract data
#     crack_location = (
#         data.get('crack_location') or 
#         data.get('location') or 
#         data.get('crack_loc') or
#         'EXTERNAL'
#     )
#     if hasattr(crack_location, 'value'):
#         crack_location = crack_location.value
#     if isinstance(crack_location, str):
#         crack_location = crack_location.upper().strip()
    
#     loc_map = {
#         'EXTERNAL': 0, 'EXT': 0,
#         'INTERNAL': 1, 'INT': 1,
#         'EMBEDDED': 2, 'EMB': 2,
#         'PLATE': 3, 'PLT': 3,
#         'EDGE_PLATE': 4, 'EDGE': 4, 'EPL': 4
#     }
#     loc_idx = loc_map.get(crack_location, 0)
    
#     # Location-specific details
#     loc_k_details = [
#         {'id': 'EXT', 'name': 'EXTERNAL', 'where': 'Pipe OD', 'sif': 'm734', 'mk': 'Calc', 'a_k': 'a'},
#         {'id': 'INT', 'name': 'INTERNAL', 'where': 'Pipe ID', 'sif': 'm732', 'mk': 'Calc', 'a_k': 'a'},
#         {'id': 'EMB', 'name': 'EMBEDDED', 'where': 'Buried', 'sif': 'm736', 'mk': '=1', 'a_k': 'a/2'},
#         {'id': 'PLT', 'name': 'PLATE', 'where': 'Flat srf', 'sif': 'm734', 'mk': '=1', 'a_k': 'a'},
#         {'id': 'EPL', 'name': 'EDGE_PLT', 'where': 'Flat emb', 'sif': 'm43', 'mk': '=1', 'a_k': 'a'},
#     ]
    
#     layers = Layers()
    
#     cx = w // 2
#     left_x = w // 4 + 15
#     right_x = 3 * w // 4 - 15
    
#     if D == Z0:
#         # ===================================================================
#         # Z0: COMPACT LAYOUT
#         # ===================================================================
        
#         # Title
#         title_y = hdr + 16
#         layers.add_elem(f'''
# <text x="{PAD}" y="{title_y}" fill="{PURPLE}" font-size="{D.f_body + 1}" font-weight="600">Calculate ΔK</text>
# <text x="{w - PAD}" y="{title_y}" fill="{AMBER}" font-size="{D.f_small}" text-anchor="end" font-weight="600">DYNAMIC</text>
# ''')
        
#         # Context box - DYNAMIC vs STATIC
#         ctx_y = title_y + TITLE_TO_CONTEXT
#         layers.add_elem(f'''
# <rect x="{PAD}" y="{ctx_y}" width="{w-2*PAD}" height="{CONTEXT_H}" rx="5" fill="{AMBER}10" stroke="{AMBER}"/>
# <text x="{PAD + 10}" y="{ctx_y + 14}" fill="{AMBER}" font-size="{D.f_body}" font-weight="600">⚡ Uses histogram bin stress (Pm, Pb)</text>
# <text x="{PAD + 10}" y="{ctx_y + 28}" fill="#64748b" font-size="{D.f_small}">Unlike Step 2 (static Pm0=444, Pb0=0)</text>
# <text x="{PAD + 10}" y="{ctx_y + 42}" fill="#64748b" font-size="{D.f_small}">Output: ΔK for Paris law growth rates</text>
# ''')
        
#         # Location Diamond
#         dia_y = ctx_y + CONTEXT_H + CONTEXT_TO_DIAMOND
#         dia_svg, _ = render_diamond(cx, dia_y, DIAMOND_R, PURPLE, "Loc?")
#         layers.add_elem(dia_svg)
        
#         # 5 Location Pills
#         pill_y = dia_y + DIAMOND_R + DIAMOND_TO_PILLS
#         pill_w = (w - 2*PAD - 4*PILL_GAP) // 5
        
#         total_pills_w = 5 * pill_w + 4 * PILL_GAP
#         start_x = (w - total_pills_w) // 2
#         positions = [start_x + i * (pill_w + PILL_GAP) + pill_w // 2 for i in range(5)]
#         positions[2] = cx
        
#         split_n_to_positions(layers, cx, dia_y + DIAMOND_R, pill_y, PURPLE, positions, loc_idx)
        
#         for i, loc in enumerate(loc_k_details):
#             sel = (i == loc_idx)
#             px = positions[i] - pill_w // 2
#             fill = f'{GREEN}20' if sel else '#f8fafc'
#             stroke = GREEN if sel else '#e2e8f0'
#             tc = GREEN if sel else '#94a3b8'
#             sw = '2' if sel else '1'
#             opacity = '1' if sel else '0.4'
#             check = f'<circle cx="{px+pill_w-7}" cy="{pill_y+7}" r="4" fill="{GREEN}"/><text x="{px+pill_w-7}" y="{pill_y+10}" fill="white" font-size="5" text-anchor="middle">OK</text>' if sel else ''
            
#             a_color = RED if loc['a_k'] == 'a/2' else tc
            
#             layers.add_elem(f'''<g opacity="{opacity}">
# <rect x="{px}" y="{pill_y}" width="{pill_w}" height="{PILL_H}" rx="5" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
# <text x="{positions[i]}" y="{pill_y + 12}" fill="{tc}" font-size="{D.f_label}" text-anchor="middle" font-weight="700">{loc['id']}</text>
# <text x="{positions[i]}" y="{pill_y + 25}" fill="{tc}90" font-size="{D.f_tiny}" text-anchor="middle">{loc['sif']}</text>
# <text x="{positions[i]}" y="{pill_y + 37}" fill="{tc}90" font-size="{D.f_tiny}" text-anchor="middle">Mk:{loc['mk']}</text>
# <text x="{positions[i]}" y="{pill_y + 48}" fill="{a_color}" font-size="{D.f_tiny}" text-anchor="middle">√π·{loc['a_k']}</text>
# {check}
# </g>''')
        
#         # Merge from pills
#         merge_y = pill_y + PILL_H
#         y_box_y = merge_y + PILLS_TO_Y
        
#         merge_point_y = merge_y + (PILLS_TO_Y // 2)
#         merge_n_from_positions(layers, cx, merge_y, merge_point_y, PURPLE, positions, loc_idx)
        
#         add_dot(layers, cx, merge_point_y, PURPLE)
#         layers.add_conn('\n'.join([
#             line_v(cx, merge_point_y + CONN_R, y_box_y - ARROW_H, PURPLE),
#             arrow_down(cx, y_box_y, PURPLE),
#         ]), True)
        
#         # Y Factor Box
#         layers.add_elem(f'''
# <rect x="{PAD}" y="{y_box_y}" width="{w-2*PAD}" height="{Y_BOX_H}" rx="6" fill="{PURPLE}08" stroke="{PURPLE}" stroke-width="1.5"/>
# <text x="{PAD + 10}" y="{y_box_y + 16}" fill="{PURPLE}" font-size="{D.f_body}" font-weight="600">Y Factor Assembly</text>
# <text x="{PAD + 10}" y="{y_box_y + 30}" fill="#64748b" font-size="{D.f_small}">Y = M · fw · kt · Mk · Mm</text>
# <text x="{PAD + 10}" y="{y_box_y + 44}" fill="{PURPLE}" font-size="{D.f_body}" font-weight="600">ΔK = Y × Δσ × √(πa)</text>
# <text x="{w - PAD - 10}" y="{y_box_y + 44}" fill="#94a3b8" font-size="{D.f_tiny}" text-anchor="end">Δσ from histogram</text>
# ''')
        
#         # Split to ΔK90 and ΔK0
#         k_y = y_box_y + Y_BOX_H + Y_TO_K
#         k_box_w = (w - 2*PAD - 20) // 2
        
#         split2_sym(layers, cx, y_box_y + Y_BOX_H, (right_x - left_x) // 2, k_y, PURPLE, True, True)
        
#         # ΔK90 box
#         layers.add_elem(f'''
# <rect x="{PAD}" y="{k_y}" width="{k_box_w}" height="{K_BOX_H}" rx="5" fill="{CYAN}15" stroke="{CYAN}" stroke-width="1.5"/>
# <text x="{PAD + k_box_w//2}" y="{k_y + 14}" fill="{CYAN}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">ΔK₉₀</text>
# <text x="{PAD + k_box_w//2}" y="{k_y + 28}" fill="#64748b" font-size="{D.f_tiny}" text-anchor="middle">Deepest point (θ=90°)</text>
# <text x="{PAD + k_box_w//2}" y="{k_y + 44}" fill="{CYAN}" font-size="{D.f_small}" text-anchor="middle" font-weight="600">-> da/dN</text>
# ''')
        
#         # ΔK0 box
#         layers.add_elem(f'''
# <rect x="{w - PAD - k_box_w}" y="{k_y}" width="{k_box_w}" height="{K_BOX_H}" rx="5" fill="{BLUE}15" stroke="{BLUE}" stroke-width="1.5"/>
# <text x="{w - PAD - k_box_w//2}" y="{k_y + 14}" fill="{BLUE}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">ΔK₀</text>
# <text x="{w - PAD - k_box_w//2}" y="{k_y + 28}" fill="#64748b" font-size="{D.f_tiny}" text-anchor="middle">Surface point (θ=0°)</text>
# <text x="{w - PAD - k_box_w//2}" y="{k_y + 44}" fill="{BLUE}" font-size="{D.f_small}" text-anchor="middle" font-weight="600">-> dc/dN</text>
# ''')
        
#         # Output
#         out_y = k_y + K_BOX_H + K_TO_OUTPUT
        
#         merge2_to_arrow(layers, cx, k_y + K_BOX_H, (right_x - left_x) // 2, out_y, PURPLE, True, True)
        
#         layers.add_elem(f'''
# <rect x="{PAD}" y="{out_y}" width="{w-2*PAD}" height="{OUTPUT_H}" rx="5" fill="{GREEN}08" stroke="{GREEN}" stroke-width="1.5"/>
# <text x="{PAD + 10}" y="{out_y + 14}" fill="{GREEN}" font-size="{D.f_body}" font-weight="600">📤 Output to Step 5</text>
# <text x="{PAD + 10}" y="{out_y + 30}" fill="#334155" font-size="{D.f_small}">ΔK₉₀ -> Paris law -> da/dN (depth)</text>
# <text x="{PAD + 10}" y="{out_y + 44}" fill="#334155" font-size="{D.f_small}">ΔK₀ -> Paris law -> dc/dN (length)</text>
# <text x="{PAD + 10}" y="{out_y + 58}" fill="#94a3b8" font-size="{D.f_tiny}">Also: Kr_dyn, Lr_dyn stored for plotting</text>
# ''')
        
#         h = out_y + OUTPUT_H + OUTPUT_TO_BOTTOM
        
#     else:
#         # ===================================================================
#         # Z1: FULL EDUCATIONAL DETAIL
#         # ===================================================================
        
#         # Title with DYNAMIC badge
#         title_y = hdr + 20
#         layers.add_elem(f'''
# <text x="{PAD}" y="{title_y}" fill="{PURPLE}" font-size="{D.f_body + 2}" font-weight="700">Calculate ΔK - Stress Intensity Range</text>
# <rect x="{w - PAD - 75}" y="{title_y - 14}" width="70" height="20" rx="4" fill="{AMBER}" />
# <text x="{w - PAD - 40}" y="{title_y}" fill="white" font-size="{D.f_small}" text-anchor="middle" font-weight="700">DYNAMIC</text>
# ''')
        
#         # Context box - KEY DIFFERENCE from Step 2
#         ctx_y = title_y + TITLE_TO_CONTEXT
#         layers.add_elem(f'''
# <rect x="{PAD}" y="{ctx_y}" width="{w-2*PAD}" height="{CONTEXT_H}" rx="6" fill="{AMBER}08" stroke="{AMBER}" stroke-width="2"/>
# <text x="{PAD + 12}" y="{ctx_y + 20}" fill="{AMBER}" font-size="{D.f_body + 1}" font-weight="700">⚡ DYNAMIC Calculation (differs from Step 2!)</text>

# <rect x="{PAD + 12}" y="{ctx_y + 30}" width="{(w-2*PAD-36)//2}" height="55" rx="4" fill="#fee2e2" stroke="{RED}40"/>
# <text x="{PAD + 20}" y="{ctx_y + 46}" fill="{RED}" font-size="{D.f_body}" font-weight="600">Step 2 (Static)</text>
# <text x="{PAD + 20}" y="{ctx_y + 62}" fill="#64748b" font-size="{D.f_small}">Pm0 = 444 MPa (fixed)</text>
# <text x="{PAD + 20}" y="{ctx_y + 78}" fill="#64748b" font-size="{D.f_small}">Pb0 = 0 MPa (fixed)</text>

# <rect x="{cx + 6}" y="{ctx_y + 30}" width="{(w-2*PAD-36)//2}" height="55" rx="4" fill="{GREEN}15" stroke="{GREEN}"/>
# <text x="{cx + 14}" y="{ctx_y + 46}" fill="{GREEN}" font-size="{D.f_body}" font-weight="600">Step 4 (Dynamic) <- HERE</text>
# <text x="{cx + 14}" y="{ctx_y + 62}" fill="#334155" font-size="{D.f_small}">Pm = histogram bin stress</text>
# <text x="{cx + 14}" y="{ctx_y + 78}" fill="#334155" font-size="{D.f_small}">Pb = histogram bin stress</text>

# <text x="{PAD + 12}" y="{ctx_y + 95}" fill="#64748b" font-size="{D.f_small}">Step 2 asks: "Is crack safe under worst-case load?" | Step 4 asks: "How fast does crack grow under THIS load?"</text>
# ''')
        
#         # Location Diamond
#         dia_y = ctx_y + CONTEXT_H + CONTEXT_TO_DIAMOND
#         dia_svg, _ = render_diamond(cx, dia_y, DIAMOND_R, PURPLE, "Loc?")
#         layers.add_elem(dia_svg)
#         layers.add_elem(f'<text x="{cx + DIAMOND_R + 10}" y="{dia_y + 5}" fill="#64748b" font-size="{D.f_body}">Col②</text>')
        
#         layers.add_elem(f'''
# <text x="{PAD}" y="{dia_y - 8}" fill="#64748b" font-size="{D.f_small}">Location determines SIF function and Mk factors (same logic as Step 2, different stress input)</text>
# ''')
        
#         # 5 Location Pills
#         pill_y = dia_y + DIAMOND_R + DIAMOND_TO_PILLS
#         pill_w = (w - 2*PAD - 4*PILL_GAP) // 5
        
#         total_pills_w = 5 * pill_w + 4 * PILL_GAP
#         start_x = (w - total_pills_w) // 2
#         positions = [start_x + i * (pill_w + PILL_GAP) + pill_w // 2 for i in range(5)]
#         positions[2] = cx
        
#         split_n_to_positions(layers, cx, dia_y + DIAMOND_R, pill_y, PURPLE, positions, loc_idx)
        
#         for i, loc in enumerate(loc_k_details):
#             sel = (i == loc_idx)
#             px = positions[i] - pill_w // 2
#             fill = f'{GREEN}12' if sel else '#fafafa'
#             stroke = GREEN if sel else '#e2e8f0'
#             sw = '2.5' if sel else '1'
#             opacity = '1' if sel else '0.35'
#             tc = '#334155' if sel else '#94a3b8'
#             hc = GREEN if sel else '#94a3b8'
            
#             check = f'''<circle cx="{px+pill_w-12}" cy="{pill_y+12}" r="7" fill="{GREEN}"/>
# <text x="{px+pill_w-12}" y="{pill_y+16}" fill="white" font-size="9" text-anchor="middle" font-weight="700">OK</text>''' if sel else ''
            
#             a_color = RED if loc['a_k'] == 'a/2' else tc
#             a_weight = '700' if loc['a_k'] == 'a/2' else '400'
            
#             special = ''
#             if loc['a_k'] == 'a/2' and sel:
#                 special = f'''<rect x="{px + 4}" y="{pill_y + 95}" width="{pill_w - 8}" height="16" rx="3" fill="{RED}20"/>
# <text x="{positions[i]}" y="{pill_y + 106}" fill="{RED}" font-size="{D.f_tiny}" text-anchor="middle">! Uses a/2!</text>'''
            
#             layers.add_elem(f'''<g opacity="{opacity}">
# <rect x="{px}" y="{pill_y}" width="{pill_w}" height="{PILL_H}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
# {check}
# <text x="{positions[i]}" y="{pill_y + 18}" fill="{hc}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">{loc['name']}</text>
# <text x="{positions[i]}" y="{pill_y + 34}" fill="{tc}" font-size="{D.f_tiny}" text-anchor="middle">{loc['where']}</text>

# <line x1="{px + 8}" y1="{pill_y + 42}" x2="{px + pill_w - 8}" y2="{pill_y + 42}" stroke="{stroke}"/>

# <text x="{positions[i]}" y="{pill_y + 58}" fill="{BLUE}" font-size="{D.f_small}" text-anchor="middle" font-weight="500">SIF: {loc['sif']}</text>
# <text x="{positions[i]}" y="{pill_y + 74}" fill="{CYAN}" font-size="{D.f_small}" text-anchor="middle">Mk: {loc['mk']}</text>
# <text x="{positions[i]}" y="{pill_y + 90}" fill="{a_color}" font-size="{D.f_small}" text-anchor="middle" font-weight="{a_weight}">√(π·{loc['a_k']})</text>
# {special}
# </g>''')
        
#         # Merge from pills
#         merge_y = pill_y + PILL_H
#         y_box_y = merge_y + PILLS_TO_Y
        
#         merge_point_y = merge_y + (PILLS_TO_Y // 2)
#         merge_n_from_positions(layers, cx, merge_y, merge_point_y, PURPLE, positions, loc_idx)
        
#         add_dot(layers, cx, merge_point_y, PURPLE)
#         layers.add_conn('\n'.join([
#             line_v(cx, merge_point_y + CONN_R, y_box_y - ARROW_H, PURPLE),
#             arrow_down(cx, y_box_y, PURPLE),
#         ]), True)
        
#         # Y Factor Box - DETAILED
#         layers.add_elem(f'''
# <rect x="{PAD}" y="{y_box_y}" width="{w-2*PAD}" height="{Y_BOX_H}" rx="8" fill="{PURPLE}08" stroke="{PURPLE}" stroke-width="2"/>
# <text x="{PAD + 12}" y="{y_box_y + 20}" fill="{PURPLE}" font-size="{D.f_body + 1}" font-weight="700">Geometry Correction Factors (Y)</text>

# <text x="{PAD + 12}" y="{y_box_y + 40}" fill="#334155" font-size="{D.f_body}">Basic: K = σ√(πa) - but real cracks need geometry corrections</text>

# <rect x="{PAD + 12}" y="{y_box_y + 48}" width="{w - 2*PAD - 24}" height="44" rx="4" fill="#f8fafc" stroke="#e2e8f0"/>
# <text x="{PAD + 20}" y="{y_box_y + 64}" fill="#64748b" font-size="{D.f_small}">M = bulging · fw = finite width · kt = weld SCF (Col①)</text>
# <text x="{PAD + 20}" y="{y_box_y + 80}" fill="#64748b" font-size="{D.f_small}">Mk = weld toe magnification · Mm,Mb = geometry factors from SIF function</text>

# <line x1="{PAD + 12}" y1="{y_box_y + 96}" x2="{w - PAD - 12}" y2="{y_box_y + 96}" stroke="{PURPLE}40"/>

# <text x="{PAD + 12}" y="{y_box_y + 114}" fill="{PURPLE}" font-size="{D.f_body + 1}" font-weight="700">ΔK = Y × Δσ × √(πa)</text>
# <text x="{w - PAD - 12}" y="{y_box_y + 114}" fill="{AMBER}" font-size="{D.f_body}" text-anchor="end" font-weight="600">Δσ from histogram bin ⚡</text>
# ''')
        
#         # Split explanation + boxes
#         k_y = y_box_y + Y_BOX_H + Y_TO_K
#         k_box_w = (w - 2*PAD - 30) // 2
        
#         layers.add_elem(f'''
# <text x="{cx}" y="{y_box_y + Y_BOX_H + 14}" fill="#64748b" font-size="{D.f_small}" text-anchor="middle">Crack grows in TWO directions -> need ΔK for each point:</text>
# ''')
        
#         split2_sym(layers, cx, y_box_y + Y_BOX_H + 20, (right_x - left_x) // 2, k_y, PURPLE, True, True)
        
#         # ΔK90 box with diagram
#         layers.add_elem(f'''
# <rect x="{PAD}" y="{k_y}" width="{k_box_w}" height="{K_BOX_H}" rx="6" fill="{CYAN}10" stroke="{CYAN}" stroke-width="2"/>
# <text x="{PAD + k_box_w//2}" y="{k_y + 18}" fill="{CYAN}" font-size="{D.f_body + 1}" text-anchor="middle" font-weight="700">ΔK₉₀ - Deepest Point</text>

# <text x="{PAD + 12}" y="{k_y + 40}" fill="#334155" font-size="{D.f_body}">At θ=90° (bottom of crack)</text>
# <text x="{PAD + 12}" y="{k_y + 58}" fill="#64748b" font-size="{D.f_small}">Higher ΔK₉₀ -> faster depth growth</text>

# <text x="{PAD + 12}" y="{k_y + 80}" fill="{CYAN}" font-size="{D.f_body}" font-weight="700">-> Feeds: da/dN = C × ΔK₉₀^m</text>
# <text x="{PAD + 12}" y="{k_y + 96}" fill="#64748b" font-size="{D.f_small}">How fast 'a' increases per cycle</text>

# <rect x="{PAD + k_box_w - 45}" y="{k_y + 40}" width="35" height="45" rx="3" fill="{CYAN}20" stroke="{CYAN}"/>
# <text x="{PAD + k_box_w - 27}" y="{k_y + 65}" fill="{CYAN}" font-size="20" text-anchor="middle">↓</text>
# <text x="{PAD + k_box_w - 27}" y="{k_y + 80}" fill="{CYAN}" font-size="{D.f_tiny}" text-anchor="middle">depth</text>
# ''')
        
#         # ΔK0 box with diagram
#         layers.add_elem(f'''
# <rect x="{w - PAD - k_box_w}" y="{k_y}" width="{k_box_w}" height="{K_BOX_H}" rx="6" fill="{BLUE}10" stroke="{BLUE}" stroke-width="2"/>
# <text x="{w - PAD - k_box_w//2}" y="{k_y + 18}" fill="{BLUE}" font-size="{D.f_body + 1}" text-anchor="middle" font-weight="700">ΔK₀ - Surface Point</text>

# <text x="{w - PAD - k_box_w + 12}" y="{k_y + 40}" fill="#334155" font-size="{D.f_body}">At θ=0° (ends of crack)</text>
# <text x="{w - PAD - k_box_w + 12}" y="{k_y + 58}" fill="#64748b" font-size="{D.f_small}">Higher ΔK₀ -> faster length growth</text>

# <text x="{w - PAD - k_box_w + 12}" y="{k_y + 80}" fill="{BLUE}" font-size="{D.f_body}" font-weight="700">-> Feeds: dc/dN = C × ΔK₀^m</text>
# <text x="{w - PAD - k_box_w + 12}" y="{k_y + 96}" fill="#64748b" font-size="{D.f_small}">How fast 'c' increases per cycle</text>

# <rect x="{w - PAD - 45}" y="{k_y + 40}" width="35" height="45" rx="3" fill="{BLUE}20" stroke="{BLUE}"/>
# <text x="{w - PAD - 27}" y="{k_y + 65}" fill="{BLUE}" font-size="20" text-anchor="middle">↔</text>
# <text x="{w - PAD - 27}" y="{k_y + 80}" fill="{BLUE}" font-size="{D.f_tiny}" text-anchor="middle">length</text>
# ''')
        
#         # Output section
#         out_y = k_y + K_BOX_H + K_TO_OUTPUT
        
#         merge2_to_arrow(layers, cx, k_y + K_BOX_H, (right_x - left_x) // 2, out_y, PURPLE, True, True)
        
#         layers.add_elem(f'''
# <rect x="{PAD}" y="{out_y}" width="{w-2*PAD}" height="{OUTPUT_H}" rx="6" fill="{GREEN}08" stroke="{GREEN}" stroke-width="2"/>
# <text x="{PAD + 12}" y="{out_y + 20}" fill="{GREEN}" font-size="{D.f_body + 1}" font-weight="700">📤 Output -> Step 5 (Paris Law)</text>

# <rect x="{PAD + 12}" y="{out_y + 30}" width="{w - 2*PAD - 24}" height="50" rx="4" fill="white" stroke="{GREEN}40"/>
# <text x="{PAD + 24}" y="{out_y + 48}" fill="{CYAN}" font-size="{D.f_body}" font-weight="600">ΔK₉₀</text>
# <text x="{PAD + 80}" y="{out_y + 48}" fill="#334155" font-size="{D.f_body}">-> da/dN (depth growth rate)</text>
# <text x="{PAD + 24}" y="{out_y + 68}" fill="{BLUE}" font-size="{D.f_body}" font-weight="600">ΔK₀</text>
# <text x="{PAD + 80}" y="{out_y + 68}" fill="#334155" font-size="{D.f_body}">-> dc/dN (length growth rate)</text>

# <text x="{w - PAD - 12}" y="{out_y + 58}" fill="#64748b" font-size="{D.f_small}" text-anchor="end">Main outputs!</text>

# <line x1="{PAD + 12}" y1="{out_y + 88}" x2="{w - PAD - 12}" y2="{out_y + 88}" stroke="{GREEN}30"/>

# <text x="{PAD + 12}" y="{out_y + 104}" fill="#94a3b8" font-size="{D.f_small}">Also calculated: Kr_dyn = K/Kmat, Lr_dyn = σref/σy (stored for FAD trajectory plotting only)</text>
# <text x="{PAD + 12}" y="{out_y + 118}" fill="#94a3b8" font-size="{D.f_small}">These are NOT used for decisions - Step 2's static Kr,Lr handle the safety check</text>
# ''')
        
#         h = out_y + OUTPUT_H + OUTPUT_TO_BOTTOM
    
#     # Input source label
#     input_h = 95 if D == Z1 else 70
#     input_svg = f'''
# <rect x="{-78}" y="{h//2 - input_h//2}" width="68" height="{input_h}" rx="6" fill="{PURPLE}10" stroke="{PURPLE}" stroke-dasharray="4,2"/>
# <text x="{-44}" y="{h//2 - input_h//2 + 14}" fill="{PURPLE}" font-size="{D.f_label + 1}" text-anchor="middle" font-weight="600">INPUTS</text>
# <text x="{-44}" y="{h//2 - input_h//2 + 28}" fill="#64748b" font-size="{D.f_small}" text-anchor="middle">① kt (SCF)</text>
# <text x="{-44}" y="{h//2 - input_h//2 + 42}" fill="#64748b" font-size="{D.f_small}" text-anchor="middle">② Location</text>
# <text x="{-44}" y="{h//2 - input_h//2 + 56}" fill="#64748b" font-size="{D.f_small}" text-anchor="middle">③④ a,c,B</text>
# <text x="{-44}" y="{h//2 - input_h//2 + 70}" fill="{AMBER}" font-size="{D.f_small}" text-anchor="middle" font-weight="600">⑥ Pm,Pb</text>
# <text x="{-44}" y="{h//2 - input_h//2 + 84}" fill="#94a3b8" font-size="{D.f_tiny}" text-anchor="middle">(histogram)</text>
# <line x1="-10" y1="{h//2}" x2="0" y2="{h//2}" stroke="{PURPLE}" stroke-dasharray="3,2"/>
# '''
    
#     svg = f'''<g transform="translate({x - w//2},{y})">
# {input_svg}
# <rect width="{w}" height="{h}" rx="12" fill="white" stroke="{PURPLE}" stroke-width="2" filter="url(#shadow)"/>
# <rect width="{w}" height="{hdr}" rx="12" fill="{PURPLE}"/>
# <rect y="{hdr-10}" width="{w}" height="10" fill="{PURPLE}"/>
# <circle cx="20" cy="{hdr//2}" r="11" fill="white"/>
# <text x="20" y="{hdr//2+4}" fill="{PURPLE}" font-size="{D.f_title}" text-anchor="middle" font-weight="700">4</text>
# <text x="{w//2 + 12}" y="{hdr//2+4}" fill="white" font-size="{D.f_title}" text-anchor="middle" font-weight="600">Calculate ΔK</text>
# {layers.render()}
# </g>'''
    
#     return svg, h

# def _delta_k_diamond(x: int, y: int, D: LadderDims, data: Dict[str, Any]) -> Tuple[str, int]:
#     """
#     ΔK Decision Diamond - Determines Paris Law regime
    
#     Code reference (crack_growth_calculator.py lines 520-545):
#         if K90 < self.paris.delta_K_th:
#             da_dN = 0.0                                    # No growth
#         elif self.paris.is_two_stage and K90 > self.paris.delta_K_transition:
#             da_dN = self.paris.C2 * (K90 ** self.paris.m2) # Stage 2
#         else:
#             da_dN = self.paris.C1 * (K90 ** self.paris.m1) # Stage 1
    
#     Same logic applied independently to ΔK90->da/dN and ΔK0->dc/dN
#     """
#     # ===========================================================================
#     # SPACING CONTROL PANEL
#     # ===========================================================================
    
#     if D == Z0:
#         DIAMOND_R = 22
#         PILL_W = 75
#         PILL_H = 45
#         PILL_GAP = 12
#         V_GAP_DIA_TO_PILLS = 35
#         V_GAP_PILLS_TO_MERGE = 25
#         NOTE_H = 28
#     else:
#         DIAMOND_R = 28
#         PILL_W = 110
#         PILL_H = 75
#         PILL_GAP = 16
#         V_GAP_DIA_TO_PILLS = 45
#         V_GAP_PILLS_TO_MERGE = 35
#         NOTE_H = 48
    
#     # Extract Paris law parameters
#     paris = data.get('paris_law', {})
#     C1 = paris.get('C1', 1.29e-12)
#     m1 = paris.get('m1', 2.88)
#     C2 = paris.get('C2', 1.29e-12)
#     m2 = paris.get('m2', 2.88)
#     dK_th = paris.get('delta_K_th', 63)
#     dK_trans = paris.get('delta_K_transition', 196)
    
#     # Which stage is currently active (for highlighting)
#     current_dk = data.get('current_delta_k', 150)  # Example value
#     if current_dk < dK_th:
#         selected_idx = 0  # No growth
#     elif current_dk <= dK_trans:
#         selected_idx = 1  # Stage 1
#     else:
#         selected_idx = 2  # Stage 2
    
#     layers = Layers()
    
#     # Calculate positions
#     total_w = 3 * PILL_W + 2 * PILL_GAP
#     left_cx = x - PILL_W - PILL_GAP
#     center_cx = x
#     right_cx = x + PILL_W + PILL_GAP
#     positions = [left_cx, center_cx, right_cx]
    
#     curr_y = y
    
#     # ===========================================================================
#     # DIAMOND
#     # ===========================================================================
    
#     dia_y = curr_y + DIAMOND_R
#     dia_svg, _ = render_diamond(x, dia_y, DIAMOND_R, ORANGE, "ΔK?")
#     layers.add_elem(dia_svg)
    
#     if D == Z1:
#         # Add explanation text
#         layers.add_elem(f'''
# <text x="{x + DIAMOND_R + 12}" y="{dia_y - 8}" fill="#64748b" font-size="{D.f_small}">Check stress intensity</text>
# <text x="{x + DIAMOND_R + 12}" y="{dia_y + 8}" fill="#64748b" font-size="{D.f_small}">range value</text>
# ''')
    
#     # ===========================================================================
#     # THREE PILLS
#     # ===========================================================================
    
#     pill_y = dia_y + DIAMOND_R + V_GAP_DIA_TO_PILLS
    
#     # Split from diamond to 3 positions
#     split_n_to_positions(layers, x, dia_y + DIAMOND_R, pill_y, ORANGE, positions, selected_idx)
    
#     if D == Z0:
#         # --- Z0: COMPACT PILLS ---
        
#         # Left: No growth (< ΔKth)
#         sel = (selected_idx == 0)
#         fill = f'{GRAY}20' if sel else '#f8fafc'
#         stroke = GRAY if sel else '#e2e8f0'
#         tc = GRAY if sel else '#94a3b8'
#         sw = '2' if sel else '1'
#         opacity = '1' if sel else '0.5'
#         check = f'<circle cx="{left_cx + PILL_W//2 - 8}" cy="{pill_y + 8}" r="5" fill="{GRAY}"/><text x="{left_cx + PILL_W//2 - 8}" y="{pill_y + 11}" fill="white" font-size="6" text-anchor="middle">OK</text>' if sel else ''
        
#         layers.add_elem(f'''<g opacity="{opacity}">
# <rect x="{left_cx - PILL_W//2}" y="{pill_y}" width="{PILL_W}" height="{PILL_H}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
# <text x="{left_cx}" y="{pill_y + 14}" fill="{RED}" font-size="{D.f_small}" text-anchor="middle" font-weight="600">&lt; {dK_th:.0f}</text>
# <text x="{left_cx}" y="{pill_y + 28}" fill="{tc}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">No growth</text>
# <text x="{left_cx}" y="{pill_y + 40}" fill="{tc}90" font-size="{D.f_tiny}" text-anchor="middle">da/dN = 0</text>
# {check}
# </g>''')
        
#         # Center: Stage 1
#         sel = (selected_idx == 1)
#         fill = f'{CYAN}20' if sel else '#f8fafc'
#         stroke = CYAN if sel else '#e2e8f0'
#         tc = CYAN if sel else '#94a3b8'
#         sw = '2' if sel else '1'
#         opacity = '1' if sel else '0.5'
#         check = f'<circle cx="{center_cx + PILL_W//2 - 8}" cy="{pill_y + 8}" r="5" fill="{CYAN}"/><text x="{center_cx + PILL_W//2 - 8}" y="{pill_y + 11}" fill="white" font-size="6" text-anchor="middle">OK</text>' if sel else ''
        
#         layers.add_elem(f'''<g opacity="{opacity}">
# <rect x="{center_cx - PILL_W//2}" y="{pill_y}" width="{PILL_W}" height="{PILL_H}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
# <text x="{center_cx}" y="{pill_y + 14}" fill="{CYAN}" font-size="{D.f_small}" text-anchor="middle" font-weight="600">≤ {dK_trans:.0f}</text>
# <text x="{center_cx}" y="{pill_y + 28}" fill="{tc}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">Stage 1</text>
# <text x="{center_cx}" y="{pill_y + 40}" fill="{tc}90" font-size="{D.f_tiny}" text-anchor="middle">C₁×ΔK^m₁</text>
# {check}
# </g>''')
        
#         # Right: Stage 2
#         sel = (selected_idx == 2)
#         fill = f'{BLUE}20' if sel else '#f8fafc'
#         stroke = BLUE if sel else '#e2e8f0'
#         tc = BLUE if sel else '#94a3b8'
#         sw = '2' if sel else '1'
#         opacity = '1' if sel else '0.5'
#         check = f'<circle cx="{right_cx + PILL_W//2 - 8}" cy="{pill_y + 8}" r="5" fill="{BLUE}"/><text x="{right_cx + PILL_W//2 - 8}" y="{pill_y + 11}" fill="white" font-size="6" text-anchor="middle">OK</text>' if sel else ''
        
#         layers.add_elem(f'''<g opacity="{opacity}">
# <rect x="{right_cx - PILL_W//2}" y="{pill_y}" width="{PILL_W}" height="{PILL_H}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
# <text x="{right_cx}" y="{pill_y + 14}" fill="{BLUE}" font-size="{D.f_small}" text-anchor="middle" font-weight="600">&gt; {dK_trans:.0f}</text>
# <text x="{right_cx}" y="{pill_y + 28}" fill="{tc}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">Stage 2</text>
# <text x="{right_cx}" y="{pill_y + 40}" fill="{tc}90" font-size="{D.f_tiny}" text-anchor="middle">C₂×ΔK^m₂</text>
# {check}
# </g>''')
        
#     else:
#         # --- Z1: DETAILED PILLS ---
        
#         # Left: No growth (< ΔKth)
#         sel = (selected_idx == 0)
#         fill = f'{GRAY}12' if sel else '#fafafa'
#         stroke = GRAY if sel else '#e2e8f0'
#         tc = '#334155' if sel else '#94a3b8'
#         hc = GRAY if sel else '#94a3b8'
#         sw = '2.5' if sel else '1'
#         opacity = '1' if sel else '0.4'
#         check = f'''<circle cx="{left_cx + PILL_W//2 - 10}" cy="{pill_y + 10}" r="7" fill="{GRAY}"/>
# <text x="{left_cx + PILL_W//2 - 10}" y="{pill_y + 14}" fill="white" font-size="9" text-anchor="middle" font-weight="700">OK</text>''' if sel else ''
        
#         layers.add_elem(f'''<g opacity="{opacity}">
# <rect x="{left_cx - PILL_W//2}" y="{pill_y}" width="{PILL_W}" height="{PILL_H}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
# {check}
# <text x="{left_cx}" y="{pill_y + 18}" fill="{RED}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">ΔK &lt; ΔK_th</text>
# <text x="{left_cx}" y="{pill_y + 34}" fill="{tc}" font-size="{D.f_small}" text-anchor="middle">&lt; {dK_th:.0f} MPa√mm</text>
# <line x1="{left_cx - PILL_W//2 + 8}" y1="{pill_y + 42}" x2="{left_cx + PILL_W//2 - 8}" y2="{pill_y + 42}" stroke="{stroke}"/>
# <text x="{left_cx}" y="{pill_y + 56}" fill="{hc}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">No Growth</text>
# <text x="{left_cx}" y="{pill_y + 70}" fill="{tc}" font-size="{D.f_small}" text-anchor="middle">da/dN = 0</text>
# </g>''')
        
#         # Center: Stage 1
#         sel = (selected_idx == 1)
#         fill = f'{CYAN}12' if sel else '#fafafa'
#         stroke = CYAN if sel else '#e2e8f0'
#         tc = '#334155' if sel else '#94a3b8'
#         hc = CYAN if sel else '#94a3b8'
#         sw = '2.5' if sel else '1'
#         opacity = '1' if sel else '0.4'
#         check = f'''<circle cx="{center_cx + PILL_W//2 - 10}" cy="{pill_y + 10}" r="7" fill="{CYAN}"/>
# <text x="{center_cx + PILL_W//2 - 10}" y="{pill_y + 14}" fill="white" font-size="9" text-anchor="middle" font-weight="700">OK</text>''' if sel else ''
        
#         layers.add_elem(f'''<g opacity="{opacity}">
# <rect x="{center_cx - PILL_W//2}" y="{pill_y}" width="{PILL_W}" height="{PILL_H}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
# {check}
# <text x="{center_cx}" y="{pill_y + 18}" fill="{CYAN}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">ΔK ≤ ΔK_trans</text>
# <text x="{center_cx}" y="{pill_y + 34}" fill="{tc}" font-size="{D.f_small}" text-anchor="middle">≤ {dK_trans:.0f} MPa√mm</text>
# <line x1="{center_cx - PILL_W//2 + 8}" y1="{pill_y + 42}" x2="{center_cx + PILL_W//2 - 8}" y2="{pill_y + 42}" stroke="{stroke}"/>
# <text x="{center_cx}" y="{pill_y + 56}" fill="{hc}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">Stage 1</text>
# <text x="{center_cx}" y="{pill_y + 70}" fill="{tc}" font-size="{D.f_small}" text-anchor="middle">C₁×ΔK^m₁</text>
# </g>''')
        
#         # Right: Stage 2
#         sel = (selected_idx == 2)
#         fill = f'{BLUE}12' if sel else '#fafafa'
#         stroke = BLUE if sel else '#e2e8f0'
#         tc = '#334155' if sel else '#94a3b8'
#         hc = BLUE if sel else '#94a3b8'
#         sw = '2.5' if sel else '1'
#         opacity = '1' if sel else '0.4'
#         check = f'''<circle cx="{right_cx + PILL_W//2 - 10}" cy="{pill_y + 10}" r="7" fill="{BLUE}"/>
# <text x="{right_cx + PILL_W//2 - 10}" y="{pill_y + 14}" fill="white" font-size="9" text-anchor="middle" font-weight="700">OK</text>''' if sel else ''
        
#         layers.add_elem(f'''<g opacity="{opacity}">
# <rect x="{right_cx - PILL_W//2}" y="{pill_y}" width="{PILL_W}" height="{PILL_H}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
# {check}
# <text x="{right_cx}" y="{pill_y + 18}" fill="{BLUE}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">ΔK &gt; ΔK_trans</text>
# <text x="{right_cx}" y="{pill_y + 34}" fill="{tc}" font-size="{D.f_small}" text-anchor="middle">&gt; {dK_trans:.0f} MPa√mm</text>
# <line x1="{right_cx - PILL_W//2 + 8}" y1="{pill_y + 42}" x2="{right_cx + PILL_W//2 - 8}" y2="{pill_y + 42}" stroke="{stroke}"/>
# <text x="{right_cx}" y="{pill_y + 56}" fill="{hc}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">Stage 2</text>
# <text x="{right_cx}" y="{pill_y + 70}" fill="{tc}" font-size="{D.f_small}" text-anchor="middle">C₂×ΔK^m₂</text>
# </g>''')
    
#     # ===========================================================================
#     # MERGE FROM PILLS
#     # ===========================================================================
    
#     merge_y = pill_y + PILL_H
#     merge_point_y = merge_y + V_GAP_PILLS_TO_MERGE
    
#     merge_n_from_positions(layers, x, merge_y, merge_point_y, ORANGE, positions, selected_idx)
    
#     # ===========================================================================
#     # NOTE BOX (Z1 only)
#     # ===========================================================================
    
#     if D == Z1:
#         note_y = merge_point_y + 10
#         note_w = total_w + 40
#         layers.add_elem(f'''
# <rect x="{x - note_w//2}" y="{note_y}" width="{note_w}" height="{NOTE_H}" rx="5" fill="#f8fafc" stroke="#e2e8f0"/>
# <text x="{x}" y="{note_y + 16}" fill="#64748b" font-size="{D.f_small}" text-anchor="middle">! Same logic applied independently to:</text>
# <text x="{x}" y="{note_y + 32}" fill="#334155" font-size="{D.f_small}" text-anchor="middle">ΔK₉₀ -> da/dN (depth) | ΔK₀ -> dc/dN (length)</text>
# <text x="{x}" y="{note_y + 44}" fill="#94a3b8" font-size="{D.f_tiny}" text-anchor="middle">They can be in different stages!</text>
# ''')
#         h = note_y + NOTE_H + 15 - y
#     else:
#         # Small note for Z0
#         note_y = merge_point_y + 8
#         layers.add_elem(f'''
# <text x="{x}" y="{note_y}" fill="#94a3b8" font-size="{D.f_tiny}" text-anchor="middle">Same logic for ΔK₉₀->da/dN, ΔK₀->dc/dN</text>
# ''')
#         h = note_y + 15 - y
    
#     svg = f'''<g>
# {layers.render()}
# </g>'''
    
#     return svg, h


# def _step5_paris(x: int, y: int, D: LadderDims, data: Dict[str, Any]) -> Tuple[str, int]:
#     """
#     Step 5: Paris Law - Simplified card showing formula application
    
#     The decision logic is handled by the ΔK diamond above.
#     This card just shows the formula and outputs.
#     """
#     if D == Z0:
#         WIDTH_EXTRA = 140
#         PAD = 14
#         CONTENT_H = 85
#         OUTPUT_H = 48
#     else:
#         WIDTH_EXTRA = 240
#         PAD = 16
#         CONTENT_H = 130
#         OUTPUT_H = 75
    
#     w = D.box_w + WIDTH_EXTRA
#     hdr = 28
    
#     paris = data.get('paris_law', {})
#     C1 = paris.get('C1', 1.29e-12)
#     m1 = paris.get('m1', 2.88)
    
#     layers = Layers()
#     cx = w // 2
    
#     if D == Z0:
#         title_y = hdr + 14
#         layers.add_elem(f'''
# <text x="{PAD}" y="{title_y}" fill="{ORANGE}" font-size="{D.f_body + 1}" font-weight="600">Paris Law</text>
# <text x="{w - PAD}" y="{title_y}" fill="#64748b" font-size="{D.f_small}" text-anchor="end">Apply formula</text>
# ''')
        
#         content_y = title_y + 16
#         layers.add_elem(f'''
# <rect x="{PAD}" y="{content_y}" width="{w-2*PAD}" height="{CONTENT_H}" rx="5" fill="#fff7ed" stroke="{ORANGE}40"/>
# <text x="{cx}" y="{content_y + 18}" fill="{ORANGE}" font-size="{D.f_body + 2}" text-anchor="middle" font-weight="700">da/dN = C × ΔK^m</text>
# <text x="{PAD + 10}" y="{content_y + 38}" fill="#64748b" font-size="{D.f_small}">C = {C1:.2e}</text>
# <text x="{PAD + 10}" y="{content_y + 52}" fill="#64748b" font-size="{D.f_small}">m = {m1:.2f}</text>
# <line x1="{PAD + 10}" y1="{content_y + 60}" x2="{w - PAD - 10}" y2="{content_y + 60}" stroke="{ORANGE}30"/>
# <text x="{PAD + 10}" y="{content_y + 76}" fill="#334155" font-size="{D.f_small}">Higher ΔK -> faster growth</text>
# ''')
        
#         out_y = content_y + CONTENT_H + 14
#         out_w = (w - 2*PAD - 12) // 2
#         layers.add_elem(f'''
# <rect x="{PAD}" y="{out_y}" width="{out_w}" height="36" rx="4" fill="{CYAN}15" stroke="{CYAN}"/>
# <text x="{PAD + out_w//2}" y="{out_y + 16}" fill="{CYAN}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">da/dN</text>
# <text x="{PAD + out_w//2}" y="{out_y + 30}" fill="#64748b" font-size="{D.f_tiny}" text-anchor="middle">depth rate</text>

# <rect x="{w - PAD - out_w}" y="{out_y}" width="{out_w}" height="36" rx="4" fill="{BLUE}15" stroke="{BLUE}"/>
# <text x="{w - PAD - out_w//2}" y="{out_y + 16}" fill="{BLUE}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">dc/dN</text>
# <text x="{w - PAD - out_w//2}" y="{out_y + 30}" fill="#64748b" font-size="{D.f_tiny}" text-anchor="middle">length rate</text>
# ''')
        
#         h = out_y + OUTPUT_H + 14
        
#     else:
#         title_y = hdr + 18
#         layers.add_elem(f'''
# <text x="{PAD}" y="{title_y}" fill="{ORANGE}" font-size="{D.f_body + 2}" font-weight="700">Paris Law - Apply Growth Formula</text>
# <text x="{w - PAD}" y="{title_y}" fill="#64748b" font-size="{D.f_body}" text-anchor="end">BS7910 §8</text>
# ''')
        
#         content_y = title_y + 20
#         layers.add_elem(f'''
# <rect x="{PAD}" y="{content_y}" width="{w-2*PAD}" height="{CONTENT_H}" rx="6" fill="#fff7ed" stroke="{ORANGE}40"/>

# <text x="{PAD + 12}" y="{content_y + 22}" fill="{ORANGE}" font-size="{D.f_body}" font-weight="600">Formula (from selected stage):</text>

# <rect x="{PAD + 20}" y="{content_y + 30}" width="{w - 2*PAD - 40}" height="32" rx="4" fill="{ORANGE}15" stroke="{ORANGE}"/>
# <text x="{cx}" y="{content_y + 52}" fill="{ORANGE}" font-size="{D.f_body + 3}" text-anchor="middle" font-weight="700">da/dN = C × ΔK^m</text>

# <text x="{PAD + 12}" y="{content_y + 80}" fill="#64748b" font-size="{D.f_body}">C = material constant = {C1:.2e}</text>
# <text x="{PAD + 12}" y="{content_y + 98}" fill="#64748b" font-size="{D.f_body}">m = Paris exponent = {m1:.2f}</text>

# <text x="{PAD + 12}" y="{content_y + 122}" fill="#334155" font-size="{D.f_small}">Power law: small increase in ΔK -> large increase in growth rate</text>
# ''')
        
#         out_y = content_y + CONTENT_H + 18
#         out_w = (w - 2*PAD - 20) // 2
        
#         layers.add_elem(f'''
# <text x="{PAD}" y="{out_y - 6}" fill="#64748b" font-size="{D.f_small}">Output -> Location Diamond:</text>

# <rect x="{PAD}" y="{out_y}" width="{out_w}" height="55" rx="5" fill="{CYAN}15" stroke="{CYAN}" stroke-width="1.5"/>
# <text x="{PAD + out_w//2}" y="{out_y + 20}" fill="{CYAN}" font-size="{D.f_body + 1}" text-anchor="middle" font-weight="700">da/dN</text>
# <text x="{PAD + out_w//2}" y="{out_y + 38}" fill="#64748b" font-size="{D.f_small}" text-anchor="middle">Depth growth rate</text>
# <text x="{PAD + out_w//2}" y="{out_y + 52}" fill="#94a3b8" font-size="{D.f_tiny}" text-anchor="middle">from ΔK₉₀ (mm/cycle)</text>

# <rect x="{w - PAD - out_w}" y="{out_y}" width="{out_w}" height="55" rx="5" fill="{BLUE}15" stroke="{BLUE}" stroke-width="1.5"/>
# <text x="{w - PAD - out_w//2}" y="{out_y + 20}" fill="{BLUE}" font-size="{D.f_body + 1}" text-anchor="middle" font-weight="700">dc/dN</text>
# <text x="{w - PAD - out_w//2}" y="{out_y + 38}" fill="#64748b" font-size="{D.f_small}" text-anchor="middle">Length growth rate</text>
# <text x="{w - PAD - out_w//2}" y="{out_y + 52}" fill="#94a3b8" font-size="{D.f_tiny}" text-anchor="middle">from ΔK₀ (mm/cycle)</text>
# ''')
        
#         h = out_y + OUTPUT_H + 18
    
#     # Input label
#     input_h = 45
#     input_svg = f'''
# <rect x="{-62}" y="{h//2 - input_h//2}" width="52" height="{input_h}" rx="5" fill="{ORANGE}10" stroke="{ORANGE}" stroke-dasharray="4,2"/>
# <text x="{-36}" y="{h//2 - 6}" fill="{ORANGE}" font-size="{D.f_label}" text-anchor="middle" font-weight="600">Stage</text>
# <text x="{-36}" y="{h//2 + 8}" fill="#64748b" font-size="{D.f_small}" text-anchor="middle">from ΔK</text>
# <line x1="-10" y1="{h//2}" x2="0" y2="{h//2}" stroke="{ORANGE}" stroke-dasharray="3,2"/>
# '''
    
#     svg = f'''<g transform="translate({x - w//2},{y})">
# {input_svg}
# <rect width="{w}" height="{h}" rx="12" fill="white" stroke="{ORANGE}" stroke-width="2" filter="url(#shadow)"/>
# <rect width="{w}" height="{hdr}" rx="12" fill="{ORANGE}"/>
# <rect y="{hdr-10}" width="{w}" height="10" fill="{ORANGE}"/>
# <circle cx="20" cy="{hdr//2}" r="11" fill="white"/>
# <text x="20" y="{hdr//2+4}" fill="{ORANGE}" font-size="{D.f_title}" text-anchor="middle" font-weight="700">5</text>
# <text x="{w//2 + 12}" y="{hdr//2+4}" fill="white" font-size="{D.f_title}" text-anchor="middle" font-weight="600">Paris Law</text>
# {layers.render()}
# </g>'''
    
#     return svg, h


# def _location_growth_diamond(x: int, y: int, D: LadderDims, data: Dict[str, Any]) -> Tuple[str, int]:
#     """
#     Location Diamond - Determines growth multiplier and outputs
    
#     Code reference (crack_growth_calculator.py lines 562-590):
#         if self.crack_location == CrackLocation.EMBEDDED:
#             a += 2 * da_dN * dN      # Grows BOTH directions
#             p = max(0, p - da_dN * dN)  # Embedment decreases
#         else:
#             a += da_dN * dN          # Single direction
        
#         c += dc_dN * dN              # Both tips (ALL types)
#         Nc += dN                     # Cycle count
#     """
#     if D == Z0:
#         DIAMOND_R = 20
#         PILL_W = 95
#         PILL_H = 72
#         PILL_GAP = 16
#         V_GAP = 35
#         COMMON_H = 38
#     else:
#         DIAMOND_R = 26
#         PILL_W = 145
#         PILL_H = 115
#         PILL_GAP = 20
#         V_GAP = 45
#         COMMON_H = 65
    
#     crack_location = (
#         data.get('crack_location') or 
#         data.get('location') or 
#         data.get('crack_loc') or
#         'EXTERNAL'
#     )
#     if hasattr(crack_location, 'value'):
#         crack_location = crack_location.value
#     if isinstance(crack_location, str):
#         crack_location = crack_location.upper().strip()
    
#     is_embedded = crack_location == 'EMBEDDED'
#     selected_idx = 0 if is_embedded else 1
    
#     layers = Layers()
    
#     left_cx = x - PILL_W // 2 - PILL_GAP // 2
#     right_cx = x + PILL_W // 2 + PILL_GAP // 2
#     positions = [left_cx, right_cx]
    
#     curr_y = y
    
#     # Diamond
#     dia_y = curr_y + DIAMOND_R
#     dia_svg, _ = render_diamond(x, dia_y, DIAMOND_R, TEAL, "Loc?")
#     layers.add_elem(dia_svg)
    
#     if D == Z1:
#         layers.add_elem(f'<text x="{x + DIAMOND_R + 10}" y="{dia_y + 5}" fill="#64748b" font-size="{D.f_small}">Col②</text>')
    
#     # Two pills
#     pill_y = dia_y + DIAMOND_R + V_GAP
    
#     split_n_to_positions(layers, x, dia_y + DIAMOND_R, pill_y, TEAL, positions, selected_idx)
    
#     if D == Z0:
#         # --- Z0: COMPACT PILLS WITH OUTPUTS ---
        
#         # Left: EMBEDDED
#         sel = is_embedded
#         fill = f'{GREEN}20' if sel else '#f8fafc'
#         stroke = GREEN if sel else '#e2e8f0'
#         tc = GREEN if sel else '#94a3b8'
#         sw = '2' if sel else '1'
#         opacity = '1' if sel else '0.5'
#         check = f'<circle cx="{left_cx + PILL_W//2 - 8}" cy="{pill_y + 8}" r="5" fill="{GREEN}"/><text x="{left_cx + PILL_W//2 - 8}" y="{pill_y + 11}" fill="white" font-size="6" text-anchor="middle">OK</text>' if sel else ''
        
#         layers.add_elem(f'''<g opacity="{opacity}">
# <rect x="{left_cx - PILL_W//2}" y="{pill_y}" width="{PILL_W}" height="{PILL_H}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
# {check}
# <text x="{left_cx}" y="{pill_y + 14}" fill="{tc}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">EMBEDDED</text>
# <line x1="{left_cx - PILL_W//2 + 8}" y1="{pill_y + 22}" x2="{left_cx + PILL_W//2 - 8}" y2="{pill_y + 22}" stroke="{stroke}"/>
# <text x="{left_cx}" y="{pill_y + 36}" fill="{RED}" font-size="{D.f_small}" text-anchor="middle" font-weight="600">a += 2×da×dN</text>
# <text x="{left_cx}" y="{pill_y + 50}" fill="{AMBER}" font-size="{D.f_small}" text-anchor="middle">p -= da×dN</text>
# <text x="{left_cx}" y="{pill_y + 64}" fill="{tc}80" font-size="{D.f_tiny}" text-anchor="middle">(both directions)</text>
# </g>''')
        
#         # Right: Standard (EXT/INT/PLT/EPL)
#         sel = not is_embedded
#         fill = f'{GREEN}20' if sel else '#f8fafc'
#         stroke = GREEN if sel else '#e2e8f0'
#         tc = GREEN if sel else '#94a3b8'
#         sw = '2' if sel else '1'
#         opacity = '1' if sel else '0.5'
#         check = f'<circle cx="{right_cx + PILL_W//2 - 8}" cy="{pill_y + 8}" r="5" fill="{GREEN}"/><text x="{right_cx + PILL_W//2 - 8}" y="{pill_y + 11}" fill="white" font-size="6" text-anchor="middle">OK</text>' if sel else ''
        
#         layers.add_elem(f'''<g opacity="{opacity}">
# <rect x="{right_cx - PILL_W//2}" y="{pill_y}" width="{PILL_W}" height="{PILL_H}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
# {check}
# <text x="{right_cx}" y="{pill_y + 14}" fill="{tc}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">STANDARD</text>
# <line x1="{right_cx - PILL_W//2 + 8}" y1="{pill_y + 22}" x2="{right_cx + PILL_W//2 - 8}" y2="{pill_y + 22}" stroke="{stroke}"/>
# <text x="{right_cx}" y="{pill_y + 36}" fill="{CYAN}" font-size="{D.f_small}" text-anchor="middle" font-weight="600">a += da×dN</text>
# <text x="{right_cx}" y="{pill_y + 50}" fill="{tc}80" font-size="{D.f_tiny}" text-anchor="middle">EXT/INT/PLT/EPL</text>
# <text x="{right_cx}" y="{pill_y + 64}" fill="{tc}80" font-size="{D.f_tiny}" text-anchor="middle">(single direction)</text>
# </g>''')
        
#     else:
#         # --- Z1: DETAILED PILLS WITH OUTPUTS ---
        
#         # Left: EMBEDDED
#         sel = is_embedded
#         fill = f'{GREEN}12' if sel else '#fafafa'
#         stroke = GREEN if sel else '#e2e8f0'
#         tc = '#334155' if sel else '#94a3b8'
#         hc = GREEN if sel else '#94a3b8'
#         sw = '2.5' if sel else '1'
#         opacity = '1' if sel else '0.4'
#         check = f'''<circle cx="{left_cx + PILL_W//2 - 12}" cy="{pill_y + 12}" r="7" fill="{GREEN}"/>
# <text x="{left_cx + PILL_W//2 - 12}" y="{pill_y + 16}" fill="white" font-size="9" text-anchor="middle" font-weight="700">OK</text>''' if sel else ''
        
#         layers.add_elem(f'''<g opacity="{opacity}">
# <rect x="{left_cx - PILL_W//2}" y="{pill_y}" width="{PILL_W}" height="{PILL_H}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
# {check}
# <text x="{left_cx}" y="{pill_y + 20}" fill="{hc}" font-size="{D.f_body + 1}" text-anchor="middle" font-weight="700">EMBEDDED</text>
# <text x="{left_cx}" y="{pill_y + 36}" fill="{tc}" font-size="{D.f_small}" text-anchor="middle">Buried crack only</text>

# <line x1="{left_cx - PILL_W//2 + 10}" y1="{pill_y + 44}" x2="{left_cx + PILL_W//2 - 10}" y2="{pill_y + 44}" stroke="{stroke}"/>

# <text x="{left_cx}" y="{pill_y + 60}" fill="{RED}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">a += 2 × da/dN × dN</text>
# <text x="{left_cx}" y="{pill_y + 76}" fill="{tc}" font-size="{D.f_small}" text-anchor="middle">Both directions (2×)</text>

# <text x="{left_cx}" y="{pill_y + 96}" fill="{AMBER}" font-size="{D.f_body}" text-anchor="middle" font-weight="600">p -= da/dN × dN</text>
# <text x="{left_cx}" y="{pill_y + 110}" fill="{tc}" font-size="{D.f_tiny}" text-anchor="middle">Embedment decreases!</text>
# </g>''')
        
#         # Right: Standard
#         sel = not is_embedded
#         fill = f'{GREEN}12' if sel else '#fafafa'
#         stroke = GREEN if sel else '#e2e8f0'
#         tc = '#334155' if sel else '#94a3b8'
#         hc = GREEN if sel else '#94a3b8'
#         sw = '2.5' if sel else '1'
#         opacity = '1' if sel else '0.4'
#         check = f'''<circle cx="{right_cx + PILL_W//2 - 12}" cy="{pill_y + 12}" r="7" fill="{GREEN}"/>
# <text x="{right_cx + PILL_W//2 - 12}" y="{pill_y + 16}" fill="white" font-size="9" text-anchor="middle" font-weight="700">OK</text>''' if sel else ''
        
#         layers.add_elem(f'''<g opacity="{opacity}">
# <rect x="{right_cx - PILL_W//2}" y="{pill_y}" width="{PILL_W}" height="{PILL_H}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
# {check}
# <text x="{right_cx}" y="{pill_y + 20}" fill="{hc}" font-size="{D.f_body + 1}" text-anchor="middle" font-weight="700">STANDARD</text>
# <text x="{right_cx}" y="{pill_y + 36}" fill="{tc}" font-size="{D.f_small}" text-anchor="middle">EXT / INT / PLT / EPL</text>

# <line x1="{right_cx - PILL_W//2 + 10}" y1="{pill_y + 44}" x2="{right_cx + PILL_W//2 - 10}" y2="{pill_y + 44}" stroke="{stroke}"/>

# <text x="{right_cx}" y="{pill_y + 60}" fill="{CYAN}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">a += da/dN × dN</text>
# <text x="{right_cx}" y="{pill_y + 76}" fill="{tc}" font-size="{D.f_small}" text-anchor="middle">Single direction (1×)</text>

# <text x="{right_cx}" y="{pill_y + 96}" fill="{tc}" font-size="{D.f_small}" text-anchor="middle">(crack tip into wall)</text>
# </g>''')
    
#     # Merge from pills
#     merge_y = pill_y + PILL_H
#     merge_point_y = merge_y + V_GAP // 2
    
#     merge_n_from_positions(layers, x, merge_y, merge_point_y, TEAL, positions, selected_idx)
    
#     # Common operations box
#     common_y = merge_point_y + 15
#     common_w = PILL_W * 2 + PILL_GAP + 20
    
#     add_dot(layers, x, merge_point_y, TEAL)
#     layers.add_conn('\n'.join([
#         line_v(x, merge_point_y + CONN_R, common_y - ARROW_H, TEAL),
#         arrow_down(x, common_y, TEAL),
#     ]), True)
    
#     if D == Z0:
#         layers.add_elem(f'''
# <rect x="{x - common_w//2}" y="{common_y}" width="{common_w}" height="{COMMON_H}" rx="5" fill="{TEAL}08" stroke="{TEAL}" stroke-width="1.5"/>
# <text x="{x - common_w//2 + 10}" y="{common_y + 14}" fill="{TEAL}" font-size="{D.f_body}" font-weight="600">All types:</text>
# <text x="{x - common_w//2 + 10}" y="{common_y + 28}" fill="{BLUE}" font-size="{D.f_small}">c += dc×dN, Nc += dN</text>
# ''')
#     else:
#         layers.add_elem(f'''
# <rect x="{x - common_w//2}" y="{common_y}" width="{common_w}" height="{COMMON_H}" rx="6" fill="{TEAL}08" stroke="{TEAL}" stroke-width="2"/>
# <text x="{x - common_w//2 + 12}" y="{common_y + 18}" fill="{TEAL}" font-size="{D.f_body + 1}" font-weight="700">All locations:</text>
# <text x="{x - common_w//2 + 12}" y="{common_y + 38}" fill="{BLUE}" font-size="{D.f_body}" font-weight="600">c += dc/dN × dN</text>
# <text x="{x - common_w//2 + 150}" y="{common_y + 38}" fill="#64748b" font-size="{D.f_small}">- Both tips grow</text>
# <text x="{x - common_w//2 + 12}" y="{common_y + 56}" fill="#334155" font-size="{D.f_body}" font-weight="600">Nc += dN</text>
# <text x="{x - common_w//2 + 150}" y="{common_y + 56}" fill="#64748b" font-size="{D.f_small}">- Cycle count</text>
# ''')
    
#     h = common_y + COMMON_H + 15 - y
    
#     svg = f'''<g>
# {layers.render()}
# </g>'''
    
#     return svg, h

# def _step6_grow(x: int, y: int, D: LadderDims, data: Dict[str, Any]) -> Tuple[str, int]:
#     """
#     Step 6: Grow Crack - Apply growth rates to update crack dimensions
    
#     Location-dependent growth:
#         EMBEDDED: a += 2×da/dN×dN (both directions), p decreases
#         Others:   a += da/dN×dN (single direction)
#         All:      c += dc/dN×dN (both tips)
    
#     Code reference:
#         a += da_dN * dN  (or 2× for EMBEDDED)
#         c += dc_dN * dN
#         Nc += dN
#     """
#     # ===========================================================================
#     # SPACING CONTROL PANEL
#     # ===========================================================================
    
#     if D == Z0:
#         WIDTH_EXTRA = 160
#         PAD = 14
        
#         TITLE_TO_INTRO = 18
#         INTRO_TO_DIAMOND = 22
#         DIAMOND_TO_PILLS = 28
#         PILLS_TO_COMMON = 28
#         COMMON_TO_LOOP = 24
#         LOOP_TO_BOTTOM = 14
        
#         DIAMOND_R = 18
#         INTRO_H = 42
#         PILL_H = 48
#         PILL_GAP = 8
#         COMMON_H = 45
#         LOOP_H = 38
        
#     else:
#         WIDTH_EXTRA = 320
#         PAD = 16
        
#         TITLE_TO_INTRO = 22
#         INTRO_TO_DIAMOND = 26
#         DIAMOND_TO_PILLS = 35
#         PILLS_TO_COMMON = 35
#         COMMON_TO_LOOP = 30
#         LOOP_TO_BOTTOM = 18
        
#         DIAMOND_R = 22
#         INTRO_H = 80
#         PILL_H = 95
#         PILL_GAP = 10
#         COMMON_H = 75
#         LOOP_H = 65
    
#     w = D.box_w + WIDTH_EXTRA
#     hdr = 28
    
#     # Extract data
#     crack_location = (
#         data.get('crack_location') or 
#         data.get('location') or 
#         data.get('crack_loc') or
#         'EXTERNAL'
#     )
#     if hasattr(crack_location, 'value'):
#         crack_location = crack_location.value
#     if isinstance(crack_location, str):
#         crack_location = crack_location.upper().strip()
    
#     loc_map = {
#         'EXTERNAL': 0, 'EXT': 0,
#         'INTERNAL': 1, 'INT': 1,
#         'EMBEDDED': 2, 'EMB': 2,
#         'PLATE': 3, 'PLT': 3,
#         'EDGE_PLATE': 4, 'EDGE': 4, 'EPL': 4
#     }
#     loc_idx = loc_map.get(crack_location, 0)
    
#     # Location growth details
#     loc_growth = [
#         {'id': 'EXT', 'name': 'EXTERNAL', 'a_mult': '1×', 'a_formula': 'a += da×dN', 'p_update': False},
#         {'id': 'INT', 'name': 'INTERNAL', 'a_mult': '1×', 'a_formula': 'a += da×dN', 'p_update': False},
#         {'id': 'EMB', 'name': 'EMBEDDED', 'a_mult': '2×', 'a_formula': 'a += 2×da×dN', 'p_update': True},
#         {'id': 'PLT', 'name': 'PLATE', 'a_mult': '1×', 'a_formula': 'a += da×dN', 'p_update': False},
#         {'id': 'EPL', 'name': 'EDGE_PLT', 'a_mult': '1×', 'a_formula': 'a += da×dN', 'p_update': False},
#     ]
    
#     layers = Layers()
    
#     cx = w // 2
    
#     if D == Z0:
#         # ===================================================================
#         # Z0: COMPACT LAYOUT
#         # ===================================================================
        
#         # Title
#         title_y = hdr + 14
#         layers.add_elem(f'''
# <text x="{PAD}" y="{title_y}" fill="{TEAL}" font-size="{D.f_body + 1}" font-weight="600">Grow Crack</text>
# <text x="{w - PAD}" y="{title_y}" fill="#64748b" font-size="{D.f_small}" text-anchor="end">Update a, c</text>
# ''')
        
#         # Intro
#         intro_y = title_y + TITLE_TO_INTRO
#         layers.add_elem(f'''
# <rect x="{PAD}" y="{intro_y}" width="{w-2*PAD}" height="{INTRO_H}" rx="5" fill="{TEAL}08" stroke="{TEAL}40"/>
# <text x="{PAD + 10}" y="{intro_y + 14}" fill="{TEAL}" font-size="{D.f_body}" font-weight="600">Apply growth rates from Step 5</text>
# <text x="{PAD + 10}" y="{intro_y + 28}" fill="#64748b" font-size="{D.f_small}">dN = cycles × blocks / increments</text>
# <text x="{PAD + 10}" y="{intro_y + 40}" fill="#64748b" font-size="{D.f_small}">EMBEDDED grows 2× (both directions)</text>
# ''')
        
#         # Location diamond
#         dia_y = intro_y + INTRO_H + INTRO_TO_DIAMOND
#         dia_svg, _ = render_diamond(cx, dia_y, DIAMOND_R, TEAL, "Loc?")
#         layers.add_elem(dia_svg)
        
#         # Location pills (simplified - just show selected + EMBEDDED difference)
#         pill_y = dia_y + DIAMOND_R + DIAMOND_TO_PILLS
#         pill_w = (w - 2*PAD - 16) // 2
        
#         # Left pill: Most types (1×)
#         left_cx = PAD + pill_w // 2
#         is_embedded = loc_idx == 2
#         left_sel = not is_embedded
#         left_fill = f'{GREEN}20' if left_sel else '#f8fafc'
#         left_stroke = GREEN if left_sel else '#e2e8f0'
#         left_tc = GREEN if left_sel else '#94a3b8'
        
#         layers.add_elem(f'''
# <path d="M{cx - DIAMOND_R},{dia_y} L{left_cx},{dia_y} L{left_cx},{pill_y}" fill="none" stroke="{left_stroke}" stroke-width="1.5"/>

# <rect x="{PAD}" y="{pill_y}" width="{pill_w}" height="{PILL_H}" rx="5" fill="{left_fill}" stroke="{left_stroke}" stroke-width="{'2' if left_sel else '1'}"/>
# <text x="{left_cx}" y="{pill_y + 14}" fill="{left_tc}" font-size="{D.f_small}" text-anchor="middle" font-weight="600">EXT/INT/PLT</text>
# <text x="{left_cx}" y="{pill_y + 28}" fill="{left_tc}" font-size="{D.f_small}" text-anchor="middle">a += da×dN</text>
# <text x="{left_cx}" y="{pill_y + 42}" fill="{left_tc}90" font-size="{D.f_tiny}" text-anchor="middle">(single direction)</text>
# ''')
        
#         # Right pill: EMBEDDED (2×)
#         right_cx = w - PAD - pill_w // 2
#         right_fill = f'{GREEN}20' if is_embedded else '#f8fafc'
#         right_stroke = GREEN if is_embedded else '#e2e8f0'
#         right_tc = GREEN if is_embedded else '#94a3b8'
        
#         layers.add_elem(f'''
# <path d="M{cx + DIAMOND_R},{dia_y} L{right_cx},{dia_y} L{right_cx},{pill_y}" fill="none" stroke="{right_stroke}" stroke-width="1.5"/>

# <rect x="{w - PAD - pill_w}" y="{pill_y}" width="{pill_w}" height="{PILL_H}" rx="5" fill="{right_fill}" stroke="{right_stroke}" stroke-width="{'2' if is_embedded else '1'}"/>
# <text x="{right_cx}" y="{pill_y + 14}" fill="{right_tc}" font-size="{D.f_small}" text-anchor="middle" font-weight="600">EMBEDDED</text>
# <text x="{right_cx}" y="{pill_y + 28}" fill="{RED if is_embedded else right_tc}" font-size="{D.f_small}" text-anchor="middle" font-weight="{'700' if is_embedded else '400'}">a += 2×da×dN</text>
# <text x="{right_cx}" y="{pill_y + 42}" fill="{right_tc}90" font-size="{D.f_tiny}" text-anchor="middle">p -= da×dN</text>
# ''')
        
#         # Merge + common operations
#         merge_y = pill_y + PILL_H + 10
#         common_y = merge_y + PILLS_TO_COMMON
        
#         layers.add_elem(f'''
# <line x1="{left_cx}" y1="{pill_y + PILL_H}" x2="{left_cx}" y2="{merge_y}" stroke="{left_stroke}" stroke-width="1.5"/>
# <line x1="{right_cx}" y1="{pill_y + PILL_H}" x2="{right_cx}" y2="{merge_y}" stroke="{right_stroke}" stroke-width="1.5"/>
# <line x1="{left_cx}" y1="{merge_y}" x2="{right_cx}" y2="{merge_y}" stroke="{TEAL}" stroke-width="1.5"/>
# <circle cx="{cx}" cy="{merge_y}" r="3" fill="{TEAL}"/>
# <line x1="{cx}" y1="{merge_y}" x2="{cx}" y2="{common_y - 6}" stroke="{TEAL}" stroke-width="1.5"/>
# <polygon points="{cx},{common_y} {cx-5},{common_y-6} {cx+5},{common_y-6}" fill="{TEAL}"/>

# <rect x="{PAD}" y="{common_y}" width="{w-2*PAD}" height="{COMMON_H}" rx="5" fill="{TEAL}08" stroke="{TEAL}" stroke-width="1.5"/>
# <text x="{PAD + 10}" y="{common_y + 14}" fill="{TEAL}" font-size="{D.f_body}" font-weight="600">All types:</text>
# <text x="{PAD + 10}" y="{common_y + 28}" fill="{BLUE}" font-size="{D.f_small}">c += dc×dN (both tips)</text>
# <text x="{PAD + 10}" y="{common_y + 42}" fill="#64748b" font-size="{D.f_small}">Nc += dN (cycle count)</text>
# ''')
        
#         # Loop back indicator
#         loop_y = common_y + COMMON_H + COMMON_TO_LOOP
#         layers.add_elem(f'''
# <rect x="{PAD}" y="{loop_y}" width="{w-2*PAD}" height="{LOOP_H}" rx="5" fill="{PURPLE}08" stroke="{PURPLE}" stroke-width="1.5"/>
# <text x="{PAD + 10}" y="{loop_y + 14}" fill="{PURPLE}" font-size="{D.f_body}" font-weight="600">🔄 Loop to Step 2</text>
# <text x="{PAD + 10}" y="{loop_y + 28}" fill="#64748b" font-size="{D.f_small}">Next histogram bin / increment</text>
# ''')
        
#         h = loop_y + LOOP_H + LOOP_TO_BOTTOM
        
#     else:
#         # ===================================================================
#         # Z1: FULL EDUCATIONAL DETAIL
#         # ===================================================================
        
#         # Title
#         title_y = hdr + 20
#         layers.add_elem(f'''
# <text x="{PAD}" y="{title_y}" fill="{TEAL}" font-size="{D.f_body + 2}" font-weight="700">Grow Crack - Update Dimensions</text>
# <text x="{w - PAD}" y="{title_y}" fill="#64748b" font-size="{D.f_body}" text-anchor="end">MATLAB fCrackGrow6.m</text>
# ''')
        
#         # Educational intro
#         intro_y = title_y + TITLE_TO_INTRO
#         layers.add_elem(f'''
# <rect x="{PAD}" y="{intro_y}" width="{w-2*PAD}" height="{INTRO_H}" rx="6" fill="{TEAL}08" stroke="{TEAL}40"/>
# <text x="{PAD + 12}" y="{intro_y + 20}" fill="{TEAL}" font-size="{D.f_body + 1}" font-weight="700">💡 Apply growth rates to update crack size</text>

# <text x="{PAD + 12}" y="{intro_y + 42}" fill="#334155" font-size="{D.f_body}">Using da/dN and dc/dN from Step 5, calculate new crack dimensions:</text>

# <text x="{PAD + 12}" y="{intro_y + 62}" fill="#64748b" font-size="{D.f_small}">dN = N / n_increments × n_blocks  (cycles for this calculation step)</text>
# <text x="{PAD + 12}" y="{intro_y + 78}" fill="#64748b" font-size="{D.f_small}">Growth is LOCATION-DEPENDENT - EMBEDDED cracks grow differently!</text>
# ''')
        
#         # Location diamond
#         dia_y = intro_y + INTRO_H + INTRO_TO_DIAMOND
#         dia_svg, _ = render_diamond(cx, dia_y, DIAMOND_R, TEAL, "Loc?")
#         layers.add_elem(dia_svg)
#         layers.add_elem(f'<text x="{cx + DIAMOND_R + 10}" y="{dia_y + 5}" fill="#64748b" font-size="{D.f_body}">Col②</text>')
        
#         # Explanation above diamond
#         layers.add_elem(f'''
# <text x="{PAD}" y="{dia_y - 10}" fill="#64748b" font-size="{D.f_small}">Location determines depth growth multiplier (EMBEDDED grows both ways)</text>
# ''')
        
#         # Two pills: Standard vs EMBEDDED
#         pill_y = dia_y + DIAMOND_R + DIAMOND_TO_PILLS
#         pill_w = (w - 2*PAD - 20) // 2
        
#         is_embedded = loc_idx == 2
        
#         # Left: Standard (EXT/INT/PLT/EPL)
#         left_cx = PAD + pill_w // 2
#         left_sel = not is_embedded
#         left_fill = f'{GREEN}12' if left_sel else '#fafafa'
#         left_stroke = GREEN if left_sel else '#e2e8f0'
#         left_sw = '2.5' if left_sel else '1'
#         left_tc = '#334155' if left_sel else '#94a3b8'
#         left_hc = GREEN if left_sel else '#94a3b8'
        
#         left_check = f'''<circle cx="{PAD + pill_w - 12}" cy="{pill_y + 12}" r="7" fill="{GREEN}"/>
# <text x="{PAD + pill_w - 12}" y="{pill_y + 16}" fill="white" font-size="9" text-anchor="middle" font-weight="700">OK</text>''' if left_sel else ''
        
#         layers.add_elem(f'''
# <path d="M{cx - DIAMOND_R},{dia_y} L{left_cx},{dia_y} L{left_cx},{pill_y - 8}" fill="none" stroke="{left_stroke}" stroke-width="2"/>
# <polygon points="{left_cx},{pill_y} {left_cx-5},{pill_y-8} {left_cx+5},{pill_y-8}" fill="{left_stroke}"/>

# <rect x="{PAD}" y="{pill_y}" width="{pill_w}" height="{PILL_H}" rx="6" fill="{left_fill}" stroke="{left_stroke}" stroke-width="{left_sw}"/>
# {left_check}
# <text x="{left_cx}" y="{pill_y + 20}" fill="{left_hc}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">Standard</text>
# <text x="{left_cx}" y="{pill_y + 36}" fill="{left_tc}" font-size="{D.f_small}" text-anchor="middle">EXT / INT / PLT / EPL</text>

# <text x="{left_cx}" y="{pill_y + 56}" fill="{CYAN}" font-size="{D.f_body}" text-anchor="middle" font-weight="600">a += da/dN × dN</text>
# <text x="{left_cx}" y="{pill_y + 72}" fill="{left_tc}" font-size="{D.f_small}" text-anchor="middle">Single direction growth</text>
# <text x="{left_cx}" y="{pill_y + 88}" fill="#94a3b8" font-size="{D.f_tiny}" text-anchor="middle">(crack tip moves into wall)</text>
# ''')
        
#         # Right: EMBEDDED (2×)
#         right_cx = w - PAD - pill_w // 2
#         right_fill = f'{GREEN}12' if is_embedded else '#fafafa'
#         right_stroke = GREEN if is_embedded else '#e2e8f0'
#         right_sw = '2.5' if is_embedded else '1'
#         right_tc = '#334155' if is_embedded else '#94a3b8'
#         right_hc = GREEN if is_embedded else '#94a3b8'
        
#         right_check = f'''<circle cx="{w - PAD - 12}" cy="{pill_y + 12}" r="7" fill="{GREEN}"/>
# <text x="{w - PAD - 12}" y="{pill_y + 16}" fill="white" font-size="9" text-anchor="middle" font-weight="700">OK</text>''' if is_embedded else ''
        
#         layers.add_elem(f'''
# <path d="M{cx + DIAMOND_R},{dia_y} L{right_cx},{dia_y} L{right_cx},{pill_y - 8}" fill="none" stroke="{right_stroke}" stroke-width="2"/>
# <polygon points="{right_cx},{pill_y} {right_cx-5},{pill_y-8} {right_cx+5},{pill_y-8}" fill="{right_stroke}"/>

# <rect x="{w - PAD - pill_w}" y="{pill_y}" width="{pill_w}" height="{PILL_H}" rx="6" fill="{right_fill}" stroke="{right_stroke}" stroke-width="{right_sw}"/>
# {right_check}
# <text x="{right_cx}" y="{pill_y + 20}" fill="{right_hc}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">EMBEDDED</text>
# <text x="{right_cx}" y="{pill_y + 36}" fill="{right_tc}" font-size="{D.f_small}" text-anchor="middle">Buried crack only</text>

# <text x="{right_cx}" y="{pill_y + 56}" fill="{RED}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">a += 2 × da/dN × dN</text>
# <text x="{right_cx}" y="{pill_y + 72}" fill="{right_tc}" font-size="{D.f_small}" text-anchor="middle">Both directions (2×)</text>
# <text x="{right_cx}" y="{pill_y + 88}" fill="{AMBER}" font-size="{D.f_tiny}" text-anchor="middle">p -= da/dN × dN (toward surface!)</text>
# ''')
        
#         # Merge to common operations
#         merge_y = pill_y + PILL_H + 15
#         common_y = merge_y + PILLS_TO_COMMON
        
#         layers.add_elem(f'''
# <line x1="{left_cx}" y1="{pill_y + PILL_H}" x2="{left_cx}" y2="{merge_y}" stroke="{left_stroke}" stroke-width="1.5"/>
# <line x1="{right_cx}" y1="{pill_y + PILL_H}" x2="{right_cx}" y2="{merge_y}" stroke="{right_stroke}" stroke-width="1.5"/>
# <line x1="{left_cx}" y1="{merge_y}" x2="{right_cx}" y2="{merge_y}" stroke="{TEAL}" stroke-width="2"/>
# <circle cx="{cx}" cy="{merge_y}" r="4" fill="{TEAL}"/>
# <line x1="{cx}" y1="{merge_y + 4}" x2="{cx}" y2="{common_y - 8}" stroke="{TEAL}" stroke-width="2"/>
# <polygon points="{cx},{common_y} {cx-6},{common_y-8} {cx+6},{common_y-8}" fill="{TEAL}"/>
# ''')
        
#         # Common operations box
#         layers.add_elem(f'''
# <rect x="{PAD}" y="{common_y}" width="{w-2*PAD}" height="{COMMON_H}" rx="6" fill="{TEAL}08" stroke="{TEAL}" stroke-width="2"/>
# <text x="{PAD + 12}" y="{common_y + 20}" fill="{TEAL}" font-size="{D.f_body + 1}" font-weight="700">Common to ALL locations:</text>

# <text x="{PAD + 12}" y="{common_y + 42}" fill="{BLUE}" font-size="{D.f_body}" font-weight="600">c += dc/dN × dN</text>
# <text x="{PAD + 180}" y="{common_y + 42}" fill="#64748b" font-size="{D.f_small}">- Length grows at both tips (always)</text>

# <text x="{PAD + 12}" y="{common_y + 62}" fill="#334155" font-size="{D.f_body}" font-weight="600">Nc += dN</text>
# <text x="{PAD + 180}" y="{common_y + 62}" fill="#64748b" font-size="{D.f_small}">- Accumulate cycle count</text>
# ''')
        
#         # Loop back indicator
#         loop_y = common_y + COMMON_H + COMMON_TO_LOOP
#         layers.add_elem(f'''
# <rect x="{PAD}" y="{loop_y}" width="{w-2*PAD}" height="{LOOP_H}" rx="6" fill="{PURPLE}08" stroke="{PURPLE}" stroke-width="2"/>
# <text x="{PAD + 12}" y="{loop_y + 20}" fill="{PURPLE}" font-size="{D.f_body + 1}" font-weight="700">🔄 Loop back to Step 2</text>

# <text x="{PAD + 12}" y="{loop_y + 42}" fill="#334155" font-size="{D.f_body}">Continue to next histogram bin, then next increment</text>
# <text x="{PAD + 12}" y="{loop_y + 58}" fill="#64748b" font-size="{D.f_small}">Until: FAD fails, geometry limit, or max years reached</text>
# ''')
        
#         h = loop_y + LOOP_H + LOOP_TO_BOTTOM
    
#     # Input source label
#     input_h = 55 if D == Z1 else 45
#     input_svg = f'''
# <rect x="{-68}" y="{h//2 - input_h//2}" width="58" height="{input_h}" rx="6" fill="{TEAL}10" stroke="{TEAL}" stroke-dasharray="4,2"/>
# <text x="{-39}" y="{h//2 - input_h//2 + 14}" fill="{TEAL}" font-size="{D.f_label + 1}" text-anchor="middle" font-weight="600">INPUT</text>
# <text x="{-39}" y="{h//2 - input_h//2 + 28}" fill="{CYAN}" font-size="{D.f_small}" text-anchor="middle" font-weight="600">da/dN</text>
# <text x="{-39}" y="{h//2 - input_h//2 + 42}" fill="{BLUE}" font-size="{D.f_small}" text-anchor="middle" font-weight="600">dc/dN</text>
# <line x1="-10" y1="{h//2}" x2="0" y2="{h//2}" stroke="{TEAL}" stroke-dasharray="3,2"/>
# '''
    
#     svg = f'''<g transform="translate({x - w//2},{y})">
# {input_svg}
# <rect width="{w}" height="{h}" rx="12" fill="white" stroke="{TEAL}" stroke-width="2" filter="url(#shadow)"/>
# <rect width="{w}" height="{hdr}" rx="12" fill="{TEAL}"/>
# <rect y="{hdr-10}" width="{w}" height="10" fill="{TEAL}"/>
# <circle cx="20" cy="{hdr//2}" r="11" fill="white"/>
# <text x="20" y="{hdr//2+4}" fill="{TEAL}" font-size="{D.f_title}" text-anchor="middle" font-weight="700">6</text>
# <text x="{w//2 + 12}" y="{hdr//2+4}" fill="white" font-size="{D.f_title}" text-anchor="middle" font-weight="600">Grow Crack</text>
# {layers.render()}
# </g>'''
    
#     return svg, h



# # ===============================================================================
# # REMAINING HELPERS (diamonds, pills, arrows, etc.)
# # ===============================================================================

# def _diamond(cx: int, cy: int, r: int, text: str, D: LadderDims) -> str:
#     """Decision diamond."""
#     inner = int(r * 0.71)
#     return f'''<g transform="translate({cx},{cy})">
# <g transform="rotate(45)">
# <rect x="{-inner-3}" y="{-inner-3}" width="{(inner+3)*2}" height="{(inner+3)*2}" rx="4" fill="{AMBER}15"/>
# <rect x="{-inner}" y="{-inner}" width="{inner*2}" height="{inner*2}" rx="4" fill="#fef3c7" stroke="{AMBER}" stroke-width="2"/>
# </g>
# <text y="4" fill="#92400e" font-size="{D.f_body}" text-anchor="middle" font-weight="700">{text}</text>
# </g>'''


# def _outcome_pill(x: int, y: int, w: int, h: int, color: str,
#                   text: str, subtext: str, selected: bool, D: LadderDims) -> str:
#     """Branch outcome pill."""
#     bx = x - w // 2
#     fill = f'{color}15' if selected else '#f8fafc'
#     stroke = color if selected else '#e2e8f0'
#     tc = color if selected else '#94a3b8'
#     sw = '2' if selected else '1'
#     opacity = '1' if selected else '0.5'
    
#     check = f'<circle cx="{w-10}" cy="10" r="5" fill="{color}"/><text x="{w-10}" y="13" fill="white" font-size="6" text-anchor="middle">OK</text>' if selected else ''
    
#     sub = f'<text x="{w//2}" y="{h//2+11}" fill="{tc}" font-size="{D.f_small}" text-anchor="middle" opacity="0.8">{subtext}</text>' if subtext else ''
#     ty = h//2 + 4 if not subtext else h//2 - 2
    
#     return f'''<g transform="translate({bx},{y})" opacity="{opacity}">
# <rect width="{w}" height="{h}" rx="{h//2}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
# <text x="{w//2}" y="{ty}" fill="{tc}" font-size="{D.f_label}" text-anchor="middle" font-weight="600">{text}</text>
# {sub}{check}
# </g>'''


# def _exit_pill(x: int, y: int, w: int, h: int, label: str, D: LadderDims) -> str:
#     """Exit pill."""
#     bx = x - w // 2
#     return f'''<g transform="translate({bx},{y})" opacity="0.6">
# <rect width="{w}" height="{h}" rx="{h//2}" fill="{RED}15" stroke="{RED}" stroke-width="1.5"/>
# <text x="{w//2}" y="{h//2-3}" fill="{RED}" font-size="{D.f_label}" text-anchor="middle" font-weight="700">EXIT</text>
# <text x="{w//2}" y="{h//2+9}" fill="{RED}" font-size="{D.f_small}" text-anchor="middle">{label}</text>
# </g>'''


# def _loop_header(x: int, y: int, w: int, color: str, title: str, 
#                  condition: str, D: LadderDims) -> str:
#     """Loop header."""
#     return f'''<g transform="translate({x},{y})">
# <rect width="{w}" height="{D.loop_hdr_h}" rx="5" fill="{color}"/>
# <text x="10" y="{D.loop_hdr_h//2+4}" fill="white" font-size="{D.f_body}" font-weight="700">{title}</text>
# <rect x="{len(title)*7+18}" y="4" width="{len(condition)*5+12}" height="{D.loop_hdr_h-8}" rx="3" fill="white" opacity="0.2"/>
# <text x="{len(title)*7+24}" y="{D.loop_hdr_h//2+3}" fill="white" font-size="{D.f_label}">{condition}</text>
# </g>'''


# def _loop_footer(x: int, y: int, w: int, color: str, text: str, D: LadderDims) -> str:
#     """Loop footer."""
#     h = 20
#     return f'''<g transform="translate({x},{y})">
# <rect width="{w}" height="{h}" rx="{h//2}" fill="{color}12" stroke="{color}" stroke-dasharray="4,2"/>
# <text x="{w//2}" y="{h//2+4}" fill="{color}" font-size="{D.f_label}" text-anchor="middle">↺ {text}</text>
# </g>'''


# def _arrow_v(layers: Layers, x: int, y1: int, y2: int, color: str, selected: bool = True):
#     """Vertical arrow."""
#     c = color if selected else UNSELECTED
#     add_dot(layers, x, y1, c)
#     layers.add_conn('\n'.join([
#         line_v(x, y1 + CONN_R, y2 - ARROW_H, c),
#         arrow_down(x, y2, c),
#     ]), selected)


# def _side_diamond_split(layers: Layers, box_x: int, box_y: int, box_w: int, box_h: int,
#                         dia_x: int, dia_r: int, yes_y: int, exit_x: int,
#                         color: str, yes_sel: bool, D: LadderDims):
#     """Side diamond with YES/NO split."""
#     box_right = box_x + box_w // 2
#     dia_y = box_y + box_h // 2
    
#     add_dot(layers, box_right, dia_y, color)
#     layers.add_conn('\n'.join([
#         line_h(box_right + CONN_R, dia_y, dia_x - dia_r - ARROW_H, color),
#         arrow_right(dia_x - dia_r, dia_y, color),
#     ]), True)
    
#     yes_c = GREEN if yes_sel else UNSELECTED
#     add_dot(layers, dia_x, dia_y + dia_r, yes_c)
#     layers.add_conn('\n'.join([
#         line_v(dia_x, dia_y + dia_r + CONN_R, yes_y - ARROW_H, yes_c),
#         arrow_down(dia_x, yes_y, yes_c),
#     ]), yes_sel)
#     layers.add_label(f'<text x="{dia_x + 8}" y="{dia_y + dia_r + 14}" fill="{GREEN}" font-size="{D.f_label}" font-weight="600">YES</text>')
    
#     no_c = RED if not yes_sel else UNSELECTED
#     add_dot(layers, dia_x + dia_r, dia_y, no_c)
#     layers.add_conn('\n'.join([
#         line_h(dia_x + dia_r + CONN_R, dia_y, exit_x - D.pill_w//2 - ARROW_H, no_c),
#         arrow_right(exit_x - D.pill_w//2, dia_y, no_c),
#     ]), not yes_sel)
#     layers.add_label(f'<text x="{dia_x + dia_r + 8}" y="{dia_y - 6}" fill="{RED}" font-size="{D.f_label}" font-weight="600">NO</text>')
    
#     return dia_y


# def _split_three_way(layers: Layers, dia_cx: int, dia_cy: int, dia_r: int,
#                      left_x: int, center_x: int, right_x: int, target_y: int,
#                      color: str, selected_idx: int, D: LadderDims):
#     """Three-way split."""
#     bar_y = dia_cy + dia_r + (target_y - dia_cy - dia_r) // 3
    
#     add_dot(layers, dia_cx, dia_cy + dia_r, color)
#     layers.add_conn(line_v(dia_cx, dia_cy + dia_r + CONN_R, bar_y, color), True)
    
#     for i, pos in enumerate([left_x, center_x, right_x]):
#         sel = (i == selected_idx)
#         c = color if sel else UNSELECTED
        
#         if pos < dia_cx:
#             layers.add_conn('\n'.join([
#                 corner_dl(dia_cx, bar_y, CORNER_R, c),
#                 line_h(pos + CORNER_R, bar_y, dia_cx - CORNER_R, c),
#                 corner_ld(pos, bar_y, CORNER_R, c),
#                 line_v(pos, bar_y + CORNER_R, target_y - ARROW_H, c),
#                 arrow_down(pos, target_y, c),
#             ]), sel)
#         elif pos > dia_cx:
#             layers.add_conn('\n'.join([
#                 corner_dr(dia_cx, bar_y, CORNER_R, c),
#                 line_h(dia_cx + CORNER_R, bar_y, pos - CORNER_R, c),
#                 corner_rd(pos, bar_y, CORNER_R, c),
#                 line_v(pos, bar_y + CORNER_R, target_y - ARROW_H, c),
#                 arrow_down(pos, target_y, c),
#             ]), sel)
#         else:
#             layers.add_conn('\n'.join([
#                 line_v(dia_cx, bar_y, target_y - ARROW_H, c),
#                 arrow_down(dia_cx, target_y, c),
#             ]), sel)


# def _merge_three_way(layers: Layers, left_x: int, center_x: int, right_x: int,
#                      y1: int, target_x: int, target_y: int,
#                      color: str, selected_idx: int, D: LadderDims):
#     """Three-way merge."""
#     bar_y = y1 + (target_y - y1) // 2
    
#     for i, pos in enumerate([left_x, center_x, right_x]):
#         sel = (i == selected_idx)
#         c = color if sel else UNSELECTED
#         add_dot(layers, pos, y1, c)
        
#         if pos < target_x:
#             layers.add_conn('\n'.join([
#                 line_v(pos, y1 + CONN_R, bar_y - CORNER_R, c),
#                 corner_dr(pos, bar_y, CORNER_R, c),
#                 line_h(pos + CORNER_R, bar_y, target_x - CORNER_R, c),
#                 corner_rd(target_x, bar_y, CORNER_R, c),
#             ]), sel)
#         elif pos > target_x:
#             layers.add_conn('\n'.join([
#                 line_v(pos, y1 + CONN_R, bar_y - CORNER_R, c),
#                 corner_dl(pos, bar_y, CORNER_R, c),
#                 line_h(target_x + CORNER_R, bar_y, pos - CORNER_R, c),
#                 corner_ld(target_x, bar_y, CORNER_R, c),
#             ]), sel)
#         else:
#             layers.add_conn(line_v(pos, y1 + CONN_R, bar_y, c), sel)
    
#     layers.add_conn('\n'.join([
#         line_v(target_x, bar_y + CORNER_R, target_y - ARROW_H, color),
#         arrow_down(target_x, target_y, color),
#     ]), True)


# # ===============================================================================
# # MAIN RENDERER
# # ===============================================================================

# def _render_ladder(D: LadderDims, data: Dict[str, Any]) -> str:
#     """Render ladder flowchart with rich educational cards."""
#     layers = Layers()
    
#     # Data
#     init_a = data.get('init_a', data.get('a', 2.0))
#     init_2c = data.get('init_2c', data.get('2c', 15.0))
#     wt = data.get('wt', 31.75)
#     paris = data.get('paris', {'m1': 4.30, 'm2': 3.00, 'dk_th': 57})
#     m1, m2 = paris.get('m1', 4.30), paris.get('m2', 3.00)
#     kr = data.get('final_kr', 0.65)
#     lr = data.get('final_lr', 0.72)
#     life_color = data.get('life_color', GREEN)
#     n_bins = data.get('n_bins', 87)
#     crack_loc = data.get('crack_location', 'EXTERNAL')
    
#     is_fad_safe = kr < 0.95 if kr else True
#     is_geom_ok = (init_a / wt) < 1.0 and (init_a / (init_2c/2)) <= 1.0
#     is_embedded = crack_loc == 'EMBEDDED'
#     paris_sel = 1
#     grow_sel = 0 if is_embedded else 1
    
#     CENTER_X = TOTAL_WIDTH // 2
#     MAIN_X = 300
    
#     y = 0
    
#     # Header
#     header = f'''
# <text x="{CENTER_X}" y="22" fill="{PURPLE}" font-size="{D.f_title + 4}" font-weight="700" text-anchor="middle">🔄 MAIN CALCULATION LOOP</text>
# <text x="{CENTER_X}" y="42" fill="#94a3b8" font-size="{D.f_body}" text-anchor="middle">Cycle-by-cycle crack growth simulation</text>
# '''
#     y = 60
    
#     # Initialize pill
#     init_w, init_h = 150, 42
#     init_x = MAIN_X
#     layers.add_elem(f'''<g transform="translate({init_x - init_w//2},{y})">
# <rect width="{init_w}" height="{init_h}" rx="{init_h//2}" fill="{GREEN}12" stroke="{GREEN}" stroke-width="2"/>
# <text x="{init_w//2}" y="17" fill="{GREEN}" font-size="{D.f_title}" text-anchor="middle" font-weight="700">INITIALIZE</text>
# <text x="{init_w//2}" y="32" fill="#64748b" font-size="{D.f_body}" text-anchor="middle">a₀={init_a:.2f}, 2c₀={init_2c:.1f}</text>
# </g>''')
    
#     # Input label for init
#     layers.add_elem(f'''
# <rect x="{init_x - init_w//2 - 58}" y="{y + 7}" width="50" height="28" rx="4" fill="{GREEN}10" stroke="{GREEN}" stroke-dasharray="3,2"/>
# <text x="{init_x - init_w//2 - 33}" y="{y + 18}" fill="{GREEN}" font-size="{D.f_label}" text-anchor="middle" font-weight="600">Col ③</text>
# <text x="{init_x - init_w//2 - 33}" y="{y + 30}" fill="#64748b" font-size="{D.f_small}" text-anchor="middle">Crack</text>
# ''')
    
#     y += init_h + D.v_gap
    
#     # Loop headers
#     year_y = y
#     year_w = TOTAL_WIDTH - 80
#     layers.add_elem(_loop_header(40, y, year_w, PURPLE, "YEAR", "< 60", D))
#     _arrow_v(layers, init_x, y - D.v_gap + init_h, y, GREEN)
#     y += D.loop_hdr_h + D.v_gap
    
#     inc_y = y
#     inc_w = year_w - 30
#     layers.add_elem(_loop_header(55, y, inc_w, BLUE, "INCREMENT", "< 100", D))
#     y += D.loop_hdr_h + D.v_gap
    
#     bin_y = y
#     bin_w = inc_w - 30
#     layers.add_elem(_loop_header(70, y, bin_w, CYAN, "BIN", f"< {n_bins}", D))
#     y += D.loop_hdr_h + D.v_gap
    
#     # Step 1: Get Histogram
#     s1_x = MAIN_X
#     s1_y = y
#     s1_svg, s1_h = _step1_histogram(s1_x, s1_y, D, data)
#     layers.add_elem(s1_svg)
#     y += s1_h + D.v_gap
    
#     # Step 2: FAD Check
#     s2_x = s1_x + D.step_offset
#     s2_y = y
#     s2_svg, s2_h = _step2_fad(s2_x, s2_y, D, data)
#     layers.add_elem(s2_svg)
    
#     # Diagonal arrow s1 -> s2
#     add_dot(layers, s1_x, s1_y + s1_h, AMBER)
#     corner_y = s1_y + s1_h + (s2_y - s1_y - s1_h) // 2
#     layers.add_conn('\n'.join([
#         line_v(s1_x, s1_y + s1_h + CONN_R, corner_y - CORNER_R, AMBER),
#         corner_dr(s1_x, corner_y, CORNER_R, AMBER),
#         line_h(s1_x + CORNER_R, corner_y, s2_x - CORNER_R, AMBER),
#         corner_rd(s2_x, corner_y, CORNER_R, AMBER),
#         line_v(s2_x, corner_y + CORNER_R, s2_y - ARROW_H, AMBER),
#         arrow_down(s2_x, s2_y, AMBER),
#     ]), True)
    
#     # FAD diamond and branches
#     # fad_dia_x = s2_x + D.box_w//2 + D.h_gap + D.diamond_r + 10
#     fad_w = D.box_w + (500 if D == Z0 else 750)  # Match WIDTH_EXTRA from _step2_fad
#     fad_dia_x = s2_x + fad_w//2 + D.h_gap + D.diamond_r + 10
#     fad_dia_y = s2_y + s2_h // 2
#     layers.add_elem(_diamond(fad_dia_x, fad_dia_y, D.diamond_r, "Safe?", D))
    
#     fad_exit_x = fad_dia_x + D.diamond_r + D.exit_gap
#     layers.add_elem(_exit_pill(fad_exit_x, fad_dia_y - D.pill_h//2, D.pill_w, D.pill_h, "FAD", D))
    
#     fad_yes_y = fad_dia_y + D.diamond_r + D.v_gap
#     layers.add_elem(_outcome_pill(fad_dia_x, fad_yes_y, D.pill_w, D.pill_h, GREEN, "YES", "Continue", is_fad_safe, D))
    
#     _side_diamond_split(layers, s2_x, s2_y, D.box_w, s2_h, fad_dia_x, D.diamond_r, fad_yes_y, fad_exit_x, GREEN, is_fad_safe, D)
    
#     y = fad_yes_y + D.pill_h + D.v_gap
    
#     # Step 3: Geometry
#     s3_x = fad_dia_x
#     s3_y = y
#     s3_svg, s3_h = _step3_geometry(s3_x, s3_y, D, data)
#     layers.add_elem(s3_svg)
#     _arrow_v(layers, fad_dia_x, fad_yes_y + D.pill_h, s3_y, GREEN, is_fad_safe)
    
#     geom_w = D.box_w + (280 if D == Z0 else 400)  # Match WIDTH_EXTRA
#     geom_dia_x = s3_x + geom_w//2 + D.h_gap + D.diamond_r + 10

#     # geom_dia_x = s3_x + D.box_w//2 + D.h_gap + D.diamond_r + 10
#     geom_dia_y = s3_y + s3_h // 2
#     layers.add_elem(_diamond(geom_dia_x, geom_dia_y, D.diamond_r, "OK?", D))
    
#     geom_exit_x = geom_dia_x + D.diamond_r + D.exit_gap
#     layers.add_elem(_exit_pill(geom_exit_x, geom_dia_y - D.pill_h//2, D.pill_w, D.pill_h, "GEOM", D))
    
#     geom_yes_y = geom_dia_y + D.diamond_r + D.v_gap
#     layers.add_elem(_outcome_pill(geom_dia_x, geom_yes_y, D.pill_w, D.pill_h, GREEN, "YES", "Continue", is_geom_ok, D))
    
#     _side_diamond_split(layers, s3_x, s3_y, D.box_w, s3_h, geom_dia_x, D.diamond_r, geom_yes_y, geom_exit_x, ORANGE, is_geom_ok, D)
    
#     y = geom_yes_y + D.pill_h + D.v_gap
    
#     # Step 4: Calculate K
#     s4_x = geom_dia_x
#     s4_y = y
#     s4_svg, s4_h = _step4_calculate_k(s4_x, s4_y, D, data)
#     layers.add_elem(s4_svg)
#     _arrow_v(layers, geom_dia_x, geom_yes_y + D.pill_h, s4_y, GREEN, is_geom_ok)
    
#     y += s4_h + D.v_gap
    
# #     # Step 5: Paris Law
# #     s5_x = s4_x
# #     s5_y = y
# #     s5_svg, s5_h = _step5_paris(s5_x, s5_y, D, data)
# #     layers.add_elem(s5_svg)
# #     _arrow_v(layers, s5_x, s4_y + s4_h, s5_y, PURPLE)
    
# #     # ΔK label
# #     layers.add_elem(f'''
# # <rect x="{s5_x + 8}" y="{s4_y + s4_h + 3}" width="28" height="16" rx="3" fill="{PURPLE}15" stroke="{PURPLE}"/>
# # <text x="{s5_x + 22}" y="{s4_y + s4_h + 14}" fill="{PURPLE}" font-size="{D.f_small}" text-anchor="middle">ΔK</text>
# # ''')
    
# #     y += s5_h + D.v_gap
    
# #     # Paris diamond
# #     paris_dia_y = y + D.diamond_r
# #     layers.add_elem(_diamond(s5_x, paris_dia_y, D.diamond_r, "ΔK?", D))
# #     _arrow_v(layers, s5_x, s5_y + s5_h, paris_dia_y - D.diamond_r, AMBER)
    
# #     paris_pill_y = paris_dia_y + D.diamond_r + D.v_gap + 10
# #     left_x = s5_x - D.branch_spread
# #     right_x = s5_x + D.branch_spread
    
# #     layers.add_elem(_outcome_pill(left_x, paris_pill_y, D.pill_w, D.pill_h, GRAY, "< ΔKth", "da/dN=0", paris_sel == 0, D))
# #     layers.add_elem(_outcome_pill(s5_x, paris_pill_y, D.pill_w, D.pill_h, AMBER, "Stage 1", f"C₁·ΔK^{m1:.1f}", paris_sel == 1, D))
# #     layers.add_elem(_outcome_pill(right_x, paris_pill_y, D.pill_w, D.pill_h, ORANGE, "Stage 2", f"C₂·ΔK^{m2:.1f}", paris_sel == 2, D))
    
# #     _split_three_way(layers, s5_x, paris_dia_y, D.diamond_r, left_x, s5_x, right_x, paris_pill_y, AMBER, paris_sel, D)
    
# #     y = paris_pill_y + D.pill_h + D.v_gap
    
# #     # Step 6: Grow Crack
# #     s6_x = s5_x
# #     s6_y = y + 15
# #     s6_svg, s6_h = _step6_grow(s6_x, s6_y, D, data)
# #     layers.add_elem(s6_svg)
    
# #     _merge_three_way(layers, left_x, s5_x, right_x, paris_pill_y + D.pill_h, s6_x, s6_y, AMBER, paris_sel, D)
    
# #     y = s6_y + s6_h + D.v_gap
    
# #     # Grow diamond
# #     grow_dia_y = y + D.diamond_r
# #     layers.add_elem(_diamond(s6_x, grow_dia_y, D.diamond_r, "Type?", D))
# #     _arrow_v(layers, s6_x, s6_y + s6_h, grow_dia_y - D.diamond_r, CYAN)
    
# #     grow_pill_y = grow_dia_y + D.diamond_r + D.v_gap
# #     emb_x = s6_x - D.branch_spread // 2
# #     surf_x = s6_x + D.branch_spread // 2
    
# #     layers.add_elem(_outcome_pill(emb_x, grow_pill_y, D.pill_w, D.pill_h, CYAN, "EMBEDDED", "2×, p↓", grow_sel == 0, D))
# #     layers.add_elem(_outcome_pill(surf_x, grow_pill_y, D.pill_w, D.pill_h, BLUE, "SURFACE", "1×", grow_sel == 1, D))
    
# #     # 2-way split
# #     bar_y = grow_dia_y + D.diamond_r + (grow_pill_y - grow_dia_y - D.diamond_r) // 3
# #     add_dot(layers, s6_x, grow_dia_y + D.diamond_r, CYAN)
# #     layers.add_conn(line_v(s6_x, grow_dia_y + D.diamond_r + CONN_R, bar_y, CYAN), True)
    
# #     lc = CYAN if grow_sel == 0 else UNSELECTED
# #     layers.add_conn('\n'.join([
# #         corner_dl(s6_x, bar_y, CORNER_R, lc),
# #         line_h(emb_x + CORNER_R, bar_y, s6_x - CORNER_R, lc),
# #         corner_ld(emb_x, bar_y, CORNER_R, lc),
# #         line_v(emb_x, bar_y + CORNER_R, grow_pill_y - ARROW_H, lc),
# #         arrow_down(emb_x, grow_pill_y, lc),
# #     ]), grow_sel == 0)
    
# #     rc = BLUE if grow_sel == 1 else UNSELECTED
# #     layers.add_conn('\n'.join([
# #         corner_dr(s6_x, bar_y, CORNER_R, rc),
# #         line_h(s6_x + CORNER_R, bar_y, surf_x - CORNER_R, rc),
# #         corner_rd(surf_x, bar_y, CORNER_R, rc),
# #         line_v(surf_x, bar_y + CORNER_R, grow_pill_y - ARROW_H, rc),
# #         arrow_down(surf_x, grow_pill_y, rc),
# #     ]), grow_sel == 1)
    
# #     y = grow_pill_y + D.pill_h + D.v_gap
# #     bin_end_y = y

#     # ===========================================================================
#     # ΔK DIAMOND (standalone, after Step 4)
#     # ===========================================================================
    
#     dk_x = s4_x
#     dk_y = y
#     dk_svg, dk_h = _delta_k_diamond(dk_x, dk_y, D, data)
#     layers.add_elem(dk_svg)
    
#     # Arrow from Step 4 to ΔK diamond
#     _arrow_v(layers, s4_x, s4_y + s4_h, dk_y, PURPLE)
    
#     # ΔK label on arrow
#     layers.add_elem(f'''
# <rect x="{s4_x + 8}" y="{s4_y + s4_h + 3}" width="28" height="16" rx="3" fill="{PURPLE}15" stroke="{PURPLE}"/>
# <text x="{s4_x + 22}" y="{s4_y + s4_h + 14}" fill="{PURPLE}" font-size="{D.f_small}" text-anchor="middle">ΔK</text>
# ''')
    
#     y += dk_h + D.v_gap
    
#     # ===========================================================================
#     # STEP 5: PARIS LAW (simplified card)
#     # ===========================================================================
    
#     s5_x = dk_x
#     s5_y = y
#     s5_svg, s5_h = _step5_paris_law_simple(s5_x, s5_y, D, data)
#     layers.add_elem(s5_svg)
    
#     # Arrow from ΔK diamond merge point to Step 5
#     _arrow_v(layers, dk_x, dk_y + dk_h, s5_y, ORANGE)
    
#     y += s5_h + D.v_gap
    
#     # ===========================================================================
#     # LOCATION DIAMOND (EMBEDDED vs Standard - replaces Step 6 + Type diamond)
#     # ===========================================================================
    
#     loc_x = s5_x
#     loc_y = y
#     loc_svg, loc_h = _location_growth_diamond(loc_x, loc_y, D, data)
#     layers.add_elem(loc_svg)
    
#     # Arrow from Step 5 to Location diamond
#     _arrow_v(layers, s5_x, s5_y + s5_h, loc_y, TEAL)
    
#     # da/dN, dc/dN label on arrow
#     layers.add_elem(f'''
# <rect x="{s5_x + 8}" y="{s5_y + s5_h + 3}" width="55" height="16" rx="3" fill="{TEAL}15" stroke="{TEAL}"/>
# <text x="{s5_x + 35}" y="{s5_y + s5_h + 14}" fill="{TEAL}" font-size="{D.f_small}" text-anchor="middle">da/dN, dc/dN</text>
# ''')
    
#     y += loc_h + D.v_gap
#     bin_end_y = y
    
#     # Loop footers
#     merge_y = y + 15
#     layers.add_elem(_loop_footer(70, merge_y, bin_w, CYAN, "j++ next bin", D))
    
#     for i, pos in enumerate([emb_x, surf_x]):
#         sel = (i == grow_sel)
#         c = CYAN if sel else UNSELECTED
#         add_dot(layers, pos, y, c)
#         layers.add_conn(line_v(pos, y + CONN_R, merge_y, c), sel)
    
#     y = merge_y + 28
#     inc_end_y = y
    
#     layers.add_elem(_loop_footer(55, y, inc_w, BLUE, "i++ next increment", D))
#     y += 28
    
#     layers.add_elem(f'''
# <rect x="40" y="{y}" width="{year_w}" height="24" rx="5" fill="{PURPLE}08" stroke="{PURPLE}" stroke-dasharray="4,2"/>
# <text x="55" y="{y+16}" fill="{PURPLE}" font-size="{D.f_body}">Safety: loops × blocks &lt; 5000</text>
# ''')
#     y += 32
    
#     layers.add_elem(_loop_footer(40, y, year_w, PURPLE, "year++ next year", D))
#     y += 28
#     year_end_y = y
    
#     # Loop containers
#     layers.elements.insert(0, f'''
# <rect x="65" y="{bin_y-3}" width="{bin_w+10}" height="{bin_end_y - bin_y + 20}"
#       rx="8" fill="{CYAN}02" stroke="{CYAN}" stroke-width="1.5" stroke-dasharray="6,3"/>
# ''')
#     layers.elements.insert(0, f'''
# <rect x="50" y="{inc_y-3}" width="{inc_w+10}" height="{inc_end_y - inc_y + 20}"
#       rx="10" fill="{BLUE}02" stroke="{BLUE}" stroke-width="1.5" stroke-dasharray="6,3"/>
# ''')
#     layers.elements.insert(0, f'''
# <rect x="35" y="{year_y-3}" width="{year_w+10}" height="{year_end_y - year_y + 10}"
#       rx="12" fill="{PURPLE}02" stroke="{PURPLE}" stroke-width="1.5" stroke-dasharray="6,3"/>
# ''')
    
#     # Results
#     results_y = y + 20
#     results_w, results_h = 160, 50
#     kr_str = f'{kr:.3f}' if kr else '-'
#     lr_str = f'{lr:.3f}' if lr else '-'
    
#     layers.add_elem(f'''<g transform="translate({CENTER_X - results_w//2},{results_y})">
# <rect width="{results_w}" height="{results_h}" rx="{results_h//2}" fill="{life_color}12" stroke="{life_color}" stroke-width="2"/>
# <text x="{results_w//2}" y="20" fill="{life_color}" font-size="{D.f_title}" text-anchor="middle" font-weight="700">RESULTS</text>
# <text x="{results_w//2}" y="38" fill="#64748b" font-size="{D.f_body}" text-anchor="middle">Kr={kr_str}, Lr={lr_str}</text>
# </g>''')
    
#     _arrow_v(layers, CENTER_X, year_end_y, results_y, life_color)
    
#     return header + layers.render()


# def main_loop_section(data: Dict[str, Any]) -> str:
#     """Generate main loop section with both zoom levels."""
#     z0 = _render_ladder(Z0, data)
#     z1 = _render_ladder(Z1, data)
    
#     return f'''
# <g class="main-loop-section" transform="translate(30, {SECTION_MAIN_LOOP_Y})">
#     <g class="zoom-1-only">{z0}</g>
#     <g class="zoom-2">{z1}</g>
# </g>
# '''