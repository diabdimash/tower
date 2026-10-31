# """
# CENTRALIZED LAYOUT SYSTEM v4

# All positioning constants for the calculation pipeline flowchart.
# Every module MUST import positions from here - no magic numbers!

# KEY PRINCIPLES:
# 1. Every element has a bounding box (x, y, w, h)
# 2. Connection points are computed from bounds
# 3. GAP is applied symmetrically (element -> line AND line -> element)
# 4. CORNER_R >= 1.5 * ARROW_H to ensure proper visual spacing
# 5. All text uses PAD from edges
# """

# from dataclasses import dataclass
# from typing import Tuple

# # =======================================================================
# # GLOBAL SVG DIMENSIONS
# # =======================================================================

# SVG_WIDTH = 1600  # Wide enough for 6 columns
# SVG_HEIGHT = 3000  # Increased for development


# # =======================================================================
# # ARROW SYSTEM CONSTANTS
# # =======================================================================

# ARROW_W = 5                  # Half-width of arrowhead (10px total width)
# ARROW_H = 8                  # Height of arrowhead triangle
# GAP = 12                     # Space between element edge and line start/end
# STROKE = 1.5                 # Line stroke width
# CONN_R = 3                   # Connection dot radius
# MERGE_R = 3                  # Merge point circle radius (alias for CONN_R)

# # CRITICAL: Corner radius must be at least 1.5x arrow height
# CORNER_R = max(18, int(1.5 * ARROW_H) + 6)

# # Minimum line length (2x arrow head for visibility)
# MIN_LINE = ARROW_H * 2


# # =======================================================================
# # TEXT & BOX PADDING
# # =======================================================================

# PAD = 14                     # Standard padding from box edges
# PAD_SM = 10                  # Small padding for compact elements
# HEADER_HEIGHT = 28           # Standard header bar height
# HEADER_HEIGHT_SM = 24        # Small header bar height


# # =======================================================================
# # SECTION Y POSITIONS
# # Complete flowchart layout - inputs take up most space
# # =======================================================================

# SECTION_INPUTS_Y = 30              # All inputs (6 columns as flowcharts)
# SECTION_CONTROL_Y = 900            # Analysis control (compact bar)
# SECTION_MAIN_LOOP_Y = 1020         # Main calculation loop
# SECTION_RESULTS_Y = 1500           # Results

# # Total SVG height needed
# SVG_HEIGHT_FULL = 1750


# # =======================================================================
# # MAIN LOOP SECTION LAYOUT
# # =======================================================================

# LOOP_HEADER_Y = 0
# LOOP_HEADER_HEIGHT = 50
# LOOP_CONTENT_Y = 60
# LOOP_CONTENT_HEIGHT = 350


# # =======================================================================
# # PHYSICAL PARAMETERS SECTION LAYOUT
# # 5 cards in a row: Geometry, Initial Crack, Material, SCF, Weld Geom
# # =======================================================================

# PHYS_CARD_W = 165           # Each card width
# PHYS_CARD_H_Z0 = 120        # Card height zoom-0
# PHYS_CARD_H_Z1 = 180        # Card height zoom-1
# PHYS_CARD_GAP = 15          # Gap between cards
# PHYS_START_X = 30           # First card X position

# # Card X positions (5 cards)
# def phys_card_x(idx: int) -> int:
#     return PHYS_START_X + idx * (PHYS_CARD_W + PHYS_CARD_GAP)


# # =======================================================================
# # HISTOGRAM SECTION LAYOUT
# # =======================================================================

# HIST_WIDTH = 870            # Full histogram section width
# HIST_HEIGHT_Z0 = 180        # Height zoom-0
# HIST_HEIGHT_Z1 = 260        # Height zoom-1


# # =======================================================================
# # CONTROL SECTION LAYOUT
# # =======================================================================

# CTRL_WIDTH = 870            # Full control section width
# CTRL_HEIGHT_Z0 = 100        # Height zoom-0
# CTRL_HEIGHT_Z1 = 140        # Height zoom-1


# # =======================================================================
# # RESULTS SECTION LAYOUT  
# # =======================================================================

# RESULTS_HEADER_Y = 0
# RESULTS_CARDS_Y = 40
# RESULTS_CARD_WIDTH = 180
# RESULTS_CARD_HEIGHT = 100
# RESULTS_CARD_GAP = 30


# # =======================================================================
# # INPUT SECTION LAYOUT
# # Columns 1-3: Original decision flowcharts (weld, location, environment)
# # Columns 4-6: Additional inputs (geometry, crack, histogram)
# # =======================================================================

# # Header
# INPUT_HEADER_Y = 0
# INPUT_HEADER_TITLE_Y = 30
# INPUT_HEADER_SUB_Y = 50

# # Original 3 columns (wider spacing to prevent overlap)
# INPUT_COL1_X = 30            # Weld Type column
# INPUT_COL2_X = 320           # Crack Location column  
# INPUT_COL3_X = 610           # Environment column
# INPUT_COL_WIDTH = 260        # Each column width (contained)
# INPUT_BOX_WIDTH = 200        # Box width within column

# # New columns 4-6 (positioned to the right of columns 1-3)
# INPUT_COL4_X = 910           # Geometry column
# INPUT_COL5_X = 1150          # Initial Crack column  
# INPUT_COL6_X = 1360          # Histogram column
# INPUT_COL_WIDTH_NEW = 260    # Narrower for columns 4-6

# # Legacy function for column positions
# def input_col_x(col: int) -> int:
#     """Get center X position for input column (0-5)."""
#     cols = [INPUT_COL1_X + INPUT_COL_WIDTH // 2,
#             INPUT_COL2_X + INPUT_COL_WIDTH // 2,
#             INPUT_COL3_X + INPUT_COL_WIDTH // 2,
#             INPUT_COL4_X + INPUT_COL_WIDTH_NEW // 2,
#             INPUT_COL5_X + INPUT_COL_WIDTH_NEW // 2,
#             INPUT_COL6_X + INPUT_COL_WIDTH_NEW // 2]
#     return cols[col] if col < len(cols) else cols[0]

# # Column content starts below headers
# INPUT_CONTENT_Y = 80

# # Within each column (relative to column)
# COL_HEADER_Y = 0
# COL_SUBHEADER_Y = 18
# COL_FLOWCHART_Y = 40

# # Flowchart element dimensions - ZOOM LEVEL 0 (normal)
# FLOW_BOX_W = 220
# FLOW_BOX_H = 56
# FLOW_DIAMOND_R = 32          # Main diamonds - consistent size
# FLOW_DIAMOND_SM_R = 24       # Secondary diamonds
# FLOW_PILL_W = 80
# FLOW_PILL_H = 44
# FLOW_PILL_SM_W = 45
# FLOW_PILL_SM_H = 32
# FLOW_RESULT_H = 60
# FLOW_OUTPUT_H = 50

# # Flowchart element dimensions - ZOOM LEVEL 1 (detailed)
# Z1_BOX_W = 260
# Z1_BOX_H = 70
# Z1_DIAMOND_R = 38
# Z1_DIAMOND_SM_R = 28
# Z1_PILL_W = 100
# Z1_PILL_H = 65
# Z1_PILL_SM_W = 55
# Z1_PILL_SM_H = 44
# Z1_RESULT_H = 100
# Z1_OUTPUT_H = 70

# # Vertical spacing between elements
# ELEM_GAP = 55                # Gap between elements
# SPLIT_GAP = 70               # Space needed for split (corners + min line)
# MERGE_GAP = 70               # Space needed for merge

# # Vertical gap for flowchart (legacy compatibility)
# FLOW_VERTICAL_GAP = 2 * GAP + ARROW_H + 8

# # Total vertical space for input columns (before main loop)
# INPUT_SECTION_HEIGHT = SECTION_MAIN_LOOP_Y - SECTION_INPUTS_Y - 100


# # =======================================================================
# # ELEMENT BOUNDS
# # =======================================================================

# @dataclass
# class Bounds:
#     """Bounding box for any flowchart element."""
#     x: int
#     y: int
#     w: int
#     h: int
    
#     @property
#     def cx(self) -> int:
#         return self.x + self.w // 2
    
#     @property
#     def cy(self) -> int:
#         return self.y + self.h // 2
    
#     @property
#     def top(self) -> int:
#         return self.y
    
#     @property
#     def bottom(self) -> int:
#         return self.y + self.h
    
#     @property
#     def left(self) -> int:
#         return self.x
    
#     @property
#     def right(self) -> int:
#         return self.x + self.w
    
#     def conn_top(self) -> Tuple[int, int]:
#         return (self.cx, self.top)
    
#     def conn_bottom(self) -> Tuple[int, int]:
#         return (self.cx, self.bottom)
    
#     def conn_left(self) -> Tuple[int, int]:
#         return (self.left, self.cy)
    
#     def conn_right(self) -> Tuple[int, int]:
#         return (self.right, self.cy)


# @dataclass 
# class DiamondBounds:
#     """Bounding box for diamond elements."""
#     cx: int
#     cy: int
#     r: int
    
#     @property
#     def top(self) -> int:
#         return self.cy - self.r
    
#     @property
#     def bottom(self) -> int:
#         return self.cy + self.r
    
#     @property
#     def left(self) -> int:
#         return self.cx - self.r
    
#     @property
#     def right(self) -> int:
#         return self.cx + self.r
    
#     @property
#     def w(self) -> int:
#         return self.r * 2
    
#     @property
#     def h(self) -> int:
#         return self.r * 2
    
#     def conn_top(self) -> Tuple[int, int]:
#         return (self.cx, self.top)
    
#     def conn_bottom(self) -> Tuple[int, int]:
#         return (self.cx, self.bottom)


# # =======================================================================
# # HELPER FUNCTIONS
# # =======================================================================

# def abs_y(section_y: int, rel_y: int) -> int:
#     """Convert relative Y within section to absolute Y."""
#     return section_y + rel_y


# def stack_elements(*heights: int, start_y: int = 0, gap: int = None) -> list:
#     """
#     Calculate Y positions for vertically stacked elements.
    
#     Args:
#         *heights: Heights of each element
#         start_y: Starting Y position
#         gap: Gap between elements (defaults to FLOW_VERTICAL_GAP)
    
#     Returns:
#         List of Y positions for each element
#     """
#     if gap is None:
#         gap = FLOW_VERTICAL_GAP
#     positions = []
#     y = start_y
#     for h in heights:
#         positions.append(y)
#         y += h + gap
#     return positions


# def get_zoom_dims(zoom: int) -> dict:
#     """Get element dimensions for zoom level."""
#     if zoom == 0:
#         return {
#             'box_w': FLOW_BOX_W,
#             'box_h': FLOW_BOX_H,
#             'diamond_r': FLOW_DIAMOND_R,
#             'diamond_sm_r': FLOW_DIAMOND_SM_R,
#             'pill_w': FLOW_PILL_W,
#             'pill_h': FLOW_PILL_H,
#             'pill_sm_w': FLOW_PILL_SM_W,
#             'pill_sm_h': FLOW_PILL_SM_H,
#             'result_h': FLOW_RESULT_H,
#             'output_h': FLOW_OUTPUT_H,
#         }
#     else:
#         return {
#             'box_w': Z1_BOX_W,
#             'box_h': Z1_BOX_H,
#             'diamond_r': Z1_DIAMOND_R,
#             'diamond_sm_r': Z1_DIAMOND_SM_R,
#             'pill_w': Z1_PILL_W,
#             'pill_h': Z1_PILL_H,
#             'pill_sm_w': Z1_PILL_SM_W,
#             'pill_sm_h': Z1_PILL_SM_H,
#             'result_h': Z1_RESULT_H,
#             'output_h': Z1_OUTPUT_H,
#         }



"""
CENTRALIZED LAYOUT SYSTEM v5

COLUMN ORDER (left to right):
1. Weld Type
2. Crack Location  ---->  3. Initial Crack
4. Geometry
5. Environment
6. Histogram Data

All columns equally spaced.
"""

from dataclasses import dataclass
from typing import Tuple

# =======================================================================
# GLOBAL SVG DIMENSIONS
# =======================================================================

SVG_WIDTH = 1750
SVG_HEIGHT = 3800


# =======================================================================
# ARROW SYSTEM CONSTANTS
# =======================================================================

ARROW_W = 5
ARROW_H = 8
GAP = 12
STROKE = 1.5
CONN_R = 3
MERGE_R = 3
CORNER_R = max(18, int(1.5 * ARROW_H) + 6)
MIN_LINE = ARROW_H * 2


# =======================================================================
# TEXT & BOX PADDING
# =======================================================================

PAD = 14
PAD_SM = 10
HEADER_HEIGHT = 28
HEADER_HEIGHT_SM = 24


# =======================================================================
# SECTION Y POSITIONS - Moved down
# =======================================================================

SECTION_INPUTS_Y = 30
SECTION_CONTROL_Y = 670      # Moved down
SECTION_MAIN_LOOP_Y = 750    # Moved down
SECTION_RESULTS_Y = 3250

SVG_HEIGHT_FULL = 5000


# =======================================================================
# INPUT SECTION LAYOUT - EQUALLY SPACED COLUMNS
# 
# Col 1: Weld Type
# Col 2: Crack Location ----> Col 3: Initial Crack
# Col 4: Geometry
# Col 5: Environment  
# Col 6: Histogram Data
# =======================================================================

INPUT_COL_WIDTH = 240        # Each column content width
INPUT_COL_SPACING = 270      # Equal spacing between column centers

# Column X positions (equally spaced)
INPUT_COL1_X = 30                                    # Weld Type
INPUT_COL2_X = INPUT_COL1_X + INPUT_COL_SPACING      # Crack Location (300)
INPUT_COL3_X = INPUT_COL2_X + INPUT_COL_SPACING      # Initial Crack (570)
INPUT_COL4_X = INPUT_COL3_X + INPUT_COL_SPACING      # Geometry (840)
INPUT_COL5_X = INPUT_COL4_X + INPUT_COL_SPACING      # Environment (1110)
INPUT_COL6_X = INPUT_COL5_X + INPUT_COL_SPACING      # Histogram Data (1380)

INPUT_COL_WIDTH_NEW = INPUT_COL_WIDTH  # Same width for all

# Column content starts below headers
INPUT_CONTENT_Y = 80

def input_col_x(col: int) -> int:
    """Get X position for input column (0-5)."""
    cols = [INPUT_COL1_X, INPUT_COL2_X, INPUT_COL3_X,
            INPUT_COL4_X, INPUT_COL5_X, INPUT_COL6_X]
    return cols[col] if col < len(cols) else cols[0]

def input_col_cx(col: int) -> int:
    """Get center X position for input column (0-5)."""
    return input_col_x(col) + INPUT_COL_WIDTH // 2


# =======================================================================
# MAIN LOOP SECTION LAYOUT
# =======================================================================

LOOP_HEADER_Y = 0
LOOP_HEADER_HEIGHT = 50
LOOP_CONTENT_Y = 60
LOOP_CONTENT_HEIGHT = 350


# =======================================================================
# OTHER SECTION LAYOUTS
# =======================================================================

PHYS_CARD_W = 165
PHYS_CARD_H_Z0 = 120
PHYS_CARD_H_Z1 = 180
PHYS_CARD_GAP = 15
PHYS_START_X = 30

def phys_card_x(idx: int) -> int:
    return PHYS_START_X + idx * (PHYS_CARD_W + PHYS_CARD_GAP)

HIST_WIDTH = 870
HIST_HEIGHT_Z0 = 180
HIST_HEIGHT_Z1 = 260

CTRL_WIDTH = 870
CTRL_HEIGHT_Z0 = 100
CTRL_HEIGHT_Z1 = 140

RESULTS_HEADER_Y = 0
RESULTS_CARDS_Y = 40
RESULTS_CARD_WIDTH = 180
RESULTS_CARD_HEIGHT = 100
RESULTS_CARD_GAP = 30


# =======================================================================
# FLOWCHART ELEMENT DIMENSIONS
# =======================================================================

INPUT_HEADER_Y = 0
INPUT_HEADER_TITLE_Y = 30
INPUT_HEADER_SUB_Y = 50

COL_HEADER_Y = 0
COL_SUBHEADER_Y = 18
COL_FLOWCHART_Y = 40

FLOW_BOX_W = 220
FLOW_BOX_H = 56
FLOW_DIAMOND_R = 32
FLOW_DIAMOND_SM_R = 24
FLOW_PILL_W = 80
FLOW_PILL_H = 44
FLOW_PILL_SM_W = 45
FLOW_PILL_SM_H = 32
FLOW_RESULT_H = 60
FLOW_OUTPUT_H = 50

Z1_BOX_W = 260
Z1_BOX_H = 70
Z1_DIAMOND_R = 38
Z1_DIAMOND_SM_R = 28
Z1_PILL_W = 100
Z1_PILL_H = 65
Z1_PILL_SM_W = 55
Z1_PILL_SM_H = 44
Z1_RESULT_H = 100
Z1_OUTPUT_H = 70

ELEM_GAP = 55
SPLIT_GAP = 70
MERGE_GAP = 70
FLOW_VERTICAL_GAP = 2 * GAP + ARROW_H + 8

INPUT_SECTION_HEIGHT = SECTION_MAIN_LOOP_Y - SECTION_INPUTS_Y - 100


# =======================================================================
# ELEMENT BOUNDS
# =======================================================================

@dataclass
class Bounds:
    """Bounding box for any flowchart element."""
    x: int
    y: int
    w: int
    h: int
    
    @property
    def cx(self) -> int:
        return self.x + self.w // 2
    
    @property
    def cy(self) -> int:
        return self.y + self.h // 2
    
    @property
    def top(self) -> int:
        return self.y
    
    @property
    def bottom(self) -> int:
        return self.y + self.h
    
    @property
    def left(self) -> int:
        return self.x
    
    @property
    def right(self) -> int:
        return self.x + self.w
    
    def conn_top(self) -> Tuple[int, int]:
        return (self.cx, self.top)
    
    def conn_bottom(self) -> Tuple[int, int]:
        return (self.cx, self.bottom)
    
    def conn_left(self) -> Tuple[int, int]:
        return (self.left, self.cy)
    
    def conn_right(self) -> Tuple[int, int]:
        return (self.right, self.cy)


@dataclass 
class DiamondBounds:
    """Bounding box for diamond elements."""
    cx: int
    cy: int
    r: int
    
    @property
    def top(self) -> int:
        return self.cy - self.r
    
    @property
    def bottom(self) -> int:
        return self.cy + self.r
    
    @property
    def left(self) -> int:
        return self.cx - self.r
    
    @property
    def right(self) -> int:
        return self.cx + self.r
    
    @property
    def w(self) -> int:
        return self.r * 2
    
    @property
    def h(self) -> int:
        return self.r * 2
    
    def conn_top(self) -> Tuple[int, int]:
        return (self.cx, self.top)
    
    def conn_bottom(self) -> Tuple[int, int]:
        return (self.cx, self.bottom)


# =======================================================================
# HELPER FUNCTIONS
# =======================================================================

def abs_y(section_y: int, rel_y: int) -> int:
    return section_y + rel_y

def stack_elements(*heights: int, start_y: int = 0, gap: int = None) -> list:
    if gap is None:
        gap = FLOW_VERTICAL_GAP
    positions = []
    y = start_y
    for h in heights:
        positions.append(y)
        y += h + gap
    return positions

def get_zoom_dims(zoom: int) -> dict:
    if zoom == 0:
        return {
            'box_w': FLOW_BOX_W, 'box_h': FLOW_BOX_H,
            'diamond_r': FLOW_DIAMOND_R, 'diamond_sm_r': FLOW_DIAMOND_SM_R,
            'pill_w': FLOW_PILL_W, 'pill_h': FLOW_PILL_H,
            'pill_sm_w': FLOW_PILL_SM_W, 'pill_sm_h': FLOW_PILL_SM_H,
            'result_h': FLOW_RESULT_H, 'output_h': FLOW_OUTPUT_H,
        }
    else:
        return {
            'box_w': Z1_BOX_W, 'box_h': Z1_BOX_H,
            'diamond_r': Z1_DIAMOND_R, 'diamond_sm_r': Z1_DIAMOND_SM_R,
            'pill_w': Z1_PILL_W, 'pill_h': Z1_PILL_H,
            'pill_sm_w': Z1_PILL_SM_W, 'pill_sm_h': Z1_PILL_SM_H,
            'result_h': Z1_RESULT_H, 'output_h': Z1_OUTPUT_H,
        }