# """
# CENTRALIZED LAYOUT SYSTEM

# All positioning constants for the calculation pipeline flowchart.
# Every module MUST import positions from here - no magic numbers!

# Layout Structure:
# +-------------------------------------------------------------+
# | HEADER                                                y=0   |
# +-------------------------------------------------------------+
# | INPUT DECISIONS SECTION                             y=30    |
# |   +-- Section Header (title, subtitle)                      |
# |   +-- Column Headers (①②③)                          y=70    |
# |   +-- Decision Flowcharts                           y=100   |
# |   |     Each column: ~550px tall                            |
# |   +-- Input Values Row                              y=680   |
# |   +-- Histogram                                     y=800   |
# +-------------------------------------------------------------+
# | MAIN LOOP SECTION                                   y=1000  |
# |   +-- Loop Header                                           |
# |   +-- Loop Content                                          |
# |         ~400px tall                                         |
# +-------------------------------------------------------------+
# | RESULTS SECTION                                     y=1450  |
# |   +-- Result Cards                                          |
# +-------------------------------------------------------------+

# SVG ViewBox: 1800 x 1600
# """

# # =======================================================================
# # GLOBAL SVG DIMENSIONS
# # =======================================================================

# SVG_WIDTH = 1800
# SVG_HEIGHT = 1600


# # =======================================================================
# # SECTION Y POSITIONS (top of each section)
# # =======================================================================

# SECTION_INPUTS_Y = 30
# SECTION_MAIN_LOOP_Y = 1020
# SECTION_RESULTS_Y = 1450


# # =======================================================================
# # INPUT SECTION LAYOUT
# # =======================================================================

# # Header
# INPUT_HEADER_Y = 0           # Relative to section
# INPUT_HEADER_TITLE_Y = 30    # "INPUT DECISIONS"
# INPUT_HEADER_SUB_Y = 50      # Subtitle

# # Column layout
# INPUT_COL1_X = 30            # Weld Type column
# INPUT_COL2_X = 330           # Crack Location column  
# INPUT_COL3_X = 630           # Environment column
# INPUT_COL_WIDTH = 280
# INPUT_BOX_WIDTH = 220

# # Column content starts below headers
# INPUT_CONTENT_Y = 80         # Where flowcharts start (relative to section)

# # Within each column (relative to column)
# COL_HEADER_Y = 0             # "① WELD TYPE"
# COL_SUBHEADER_Y = 18         # "Determines material..."
# COL_FLOWCHART_Y = 35         # Where boxes/diamonds start

# # Flowchart element spacing
# FLOW_BOX_HEIGHT = 54         # Main question boxes
# FLOW_DIAMOND_R = 26          # Large diamonds
# FLOW_DIAMOND_SM_R = 18       # Small diamonds
# FLOW_OPTION_HEIGHT = 46      # Option pills
# FLOW_RESULT_HEIGHT = 56      # Result boxes
# FLOW_OUTPUT_HEIGHT = 48      # Output boxes (Lr_max, etc)

# # Vertical spacing between elements
# FLOW_VERTICAL_GAP = 50       # Space between element bottom and next element top

# # Input values row
# INPUT_VALUES_Y = 680         # Relative to section
# INPUT_VALUES_HEIGHT = 100

# # Histogram
# INPUT_HISTOGRAM_Y = 800      # Relative to section
# INPUT_HISTOGRAM_HEIGHT = 180


# # =======================================================================
# # MAIN LOOP SECTION LAYOUT
# # =======================================================================

# LOOP_HEADER_Y = 0            # Relative to section
# LOOP_HEADER_HEIGHT = 50

# LOOP_CONTENT_Y = 60          # Where the loop content starts
# LOOP_CONTENT_HEIGHT = 350

# # Loop internal positions (relative to loop content area)
# LOOP_K_CALC_X = 50
# LOOP_K_CALC_Y = 80
# LOOP_FAD_X = 410
# LOOP_FAD_Y = 80
# LOOP_CRACK_GROWTH_X = 620
# LOOP_CRACK_GROWTH_Y = 260


# # =======================================================================
# # RESULTS SECTION LAYOUT  
# # =======================================================================

# RESULTS_HEADER_Y = 0
# RESULTS_CARDS_Y = 40
# RESULTS_CARD_WIDTH = 180
# RESULTS_CARD_HEIGHT = 100
# RESULTS_CARD_GAP = 30


# # =======================================================================
# # ARROW SYSTEM CONSTANTS (also in arrows.py, but centralized here)
# # =======================================================================

# ARROW_W = 5                  # Half-width of arrowhead (10px total)
# ARROW_H = 8                  # Height of arrowhead
# GAP = 12                     # Space between element and arrow line (SAME on both ends)
# CORNER_R = 18                # Minimum corner offset (must be >= 1.5 * ARROW_H = 12)
# STROKE = 1.5                 # Line stroke width
# MERGE_R = 3                  # Merge point circle radius

# # Verify corner distance rule
# assert CORNER_R >= 1.5 * ARROW_H, f"CORNER_R ({CORNER_R}) must be >= 1.5 * ARROW_H ({1.5 * ARROW_H})"


# # =======================================================================
# # TEXT & BOX PADDING
# # =======================================================================

# PAD = 12                     # Minimum text padding from box edges (increased!)
# PAD_SM = 6                   # Small padding for compact elements
# HEADER_HEIGHT = 26           # Standard header bar height
# HEADER_HEIGHT_SM = 22        # Small header bar height


# # =======================================================================
# # COMPUTED VALUES
# # =======================================================================

# # Total input section height (for main loop positioning)
# INPUT_SECTION_HEIGHT = INPUT_HISTOGRAM_Y + INPUT_HISTOGRAM_HEIGHT

# # Verify main loop doesn't overlap
# assert SECTION_MAIN_LOOP_Y > SECTION_INPUTS_Y + INPUT_SECTION_HEIGHT, \
#     f"Main loop (y={SECTION_MAIN_LOOP_Y}) overlaps input section (ends at {SECTION_INPUTS_Y + INPUT_SECTION_HEIGHT})"


# # =======================================================================
# # HELPER FUNCTIONS
# # =======================================================================

# def input_col_x(col: int) -> int:
#     """Get X position for input column (0, 1, or 2)."""
#     return INPUT_COL1_X + col * (INPUT_COL_WIDTH + 20)


# def abs_y(section_y: int, rel_y: int) -> int:
#     """Convert relative Y within section to absolute Y."""
#     return section_y + rel_y







# """
# CENTRALIZED LAYOUT SYSTEM v3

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
# from typing import Tuple, Optional

# # =======================================================================
# # GLOBAL SVG DIMENSIONS
# # =======================================================================

# SVG_WIDTH = 1800
# SVG_HEIGHT = 1600


# # =======================================================================
# # ARROW SYSTEM CONSTANTS
# # These are the foundation - everything else derives from these
# # =======================================================================

# ARROW_W = 5                  # Half-width of arrowhead (10px total width)
# ARROW_H = 8                  # Height of arrowhead triangle
# GAP = 12                     # Space between element edge and line start/end
# STROKE = 1.5                 # Line stroke width
# MERGE_R = 3                  # Merge point circle radius

# # CRITICAL: Corner radius must be at least 1.5x arrow height
# # This ensures the arrowhead doesn't overlap with the corner turn
# CORNER_R = max(18, int(1.5 * ARROW_H) + 6)  # Add buffer for visual clarity

# # Verify the constraint
# assert CORNER_R >= 1.5 * ARROW_H, \
#     f"CORNER_R ({CORNER_R}) must be >= 1.5 * ARROW_H ({1.5 * ARROW_H})"


# # =======================================================================
# # TEXT & BOX PADDING
# # All text MUST be at least PAD pixels from any edge
# # =======================================================================

# PAD = 12                     # Standard padding from box edges
# PAD_SM = 8                   # Small padding for compact elements
# HEADER_HEIGHT = 28           # Standard header bar height
# HEADER_HEIGHT_SM = 24        # Small header bar height


# # =======================================================================
# # SECTION Y POSITIONS (top of each section)
# # =======================================================================

# SECTION_INPUTS_Y = 30
# SECTION_MAIN_LOOP_Y = 1020
# SECTION_RESULTS_Y = 1450


# # =======================================================================
# # INPUT SECTION LAYOUT
# # =======================================================================

# # Header
# INPUT_HEADER_Y = 0           # Relative to section
# INPUT_HEADER_TITLE_Y = 30    # "INPUT DECISIONS"
# INPUT_HEADER_SUB_Y = 50      # Subtitle

# # Column layout - 3 columns
# INPUT_COL1_X = 30            # Weld Type column
# INPUT_COL2_X = 330           # Crack Location column  
# INPUT_COL3_X = 630           # Environment column
# INPUT_COL_WIDTH = 280
# INPUT_BOX_WIDTH = 220

# # Column content starts below headers
# INPUT_CONTENT_Y = 80         # Where flowcharts start (relative to section)

# # Within each column (relative to column)
# COL_HEADER_Y = 0             # "① WELD TYPE"
# COL_SUBHEADER_Y = 18         # "Determines material..."
# COL_FLOWCHART_Y = 40         # Where boxes/diamonds start

# # Flowchart element dimensions
# FLOW_BOX_HEIGHT = 56         # Main question boxes (increased for padding)
# FLOW_DIAMOND_R = 28          # Large diamonds (slightly larger)
# FLOW_DIAMOND_SM_R = 20       # Small diamonds
# FLOW_OPTION_HEIGHT = 48      # Option pills (increased)
# FLOW_RESULT_HEIGHT = 60      # Result boxes
# FLOW_OUTPUT_HEIGHT = 50      # Output boxes

# # Vertical spacing between elements
# # This is the TOTAL space between bottom of one element and top of next
# # The actual GAP is applied to both ends of the connecting line
# FLOW_VERTICAL_GAP = 2 * GAP + ARROW_H + 8  # Ensures room for arrow + clearance

# # Input values row (if needed)
# INPUT_VALUES_Y = 680         # Relative to section
# INPUT_VALUES_HEIGHT = 100

# # Histogram
# INPUT_HISTOGRAM_Y = 800      # Relative to section
# INPUT_HISTOGRAM_HEIGHT = 180


# # =======================================================================
# # MAIN LOOP SECTION LAYOUT
# # =======================================================================

# LOOP_HEADER_Y = 0
# LOOP_HEADER_HEIGHT = 50
# LOOP_CONTENT_Y = 60
# LOOP_CONTENT_HEIGHT = 350


# # =======================================================================
# # RESULTS SECTION LAYOUT  
# # =======================================================================

# RESULTS_HEADER_Y = 0
# RESULTS_CARDS_Y = 40
# RESULTS_CARD_WIDTH = 180
# RESULTS_CARD_HEIGHT = 100
# RESULTS_CARD_GAP = 30


# # =======================================================================
# # ELEMENT BOUNDS - Standard way to track element positions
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
#         """Center X."""
#         return self.x + self.w // 2
    
#     @property
#     def cy(self) -> int:
#         """Center Y."""
#         return self.y + self.h // 2
    
#     @property
#     def top(self) -> int:
#         """Top edge Y."""
#         return self.y
    
#     @property
#     def bottom(self) -> int:
#         """Bottom edge Y."""
#         return self.y + self.h
    
#     @property
#     def left(self) -> int:
#         """Left edge X."""
#         return self.x
    
#     @property
#     def right(self) -> int:
#         """Right edge X."""
#         return self.x + self.w
    
#     # Connection points - where lines attach
#     def conn_top(self) -> Tuple[int, int]:
#         """Connection point at top center."""
#         return (self.cx, self.top)
    
#     def conn_bottom(self) -> Tuple[int, int]:
#         """Connection point at bottom center."""
#         return (self.cx, self.bottom)
    
#     def conn_left(self) -> Tuple[int, int]:
#         """Connection point at left center."""
#         return (self.left, self.cy)
    
#     def conn_right(self) -> Tuple[int, int]:
#         """Connection point at right center."""
#         return (self.right, self.cy)


# @dataclass 
# class DiamondBounds:
#     """Bounding box for diamond (rotated square) elements."""
#     cx: int  # Center X
#     cy: int  # Center Y
#     r: int   # "Radius" - half the diagonal
    
#     @property
#     def top(self) -> int:
#         """Top point Y."""
#         return self.cy - self.r
    
#     @property
#     def bottom(self) -> int:
#         """Bottom point Y."""
#         return self.cy + self.r
    
#     @property
#     def left(self) -> int:
#         """Left point X."""
#         return self.cx - self.r
    
#     @property
#     def right(self) -> int:
#         """Right point X."""
#         return self.cx + self.r
    
#     def conn_top(self) -> Tuple[int, int]:
#         """Connection at top point."""
#         return (self.cx, self.top)
    
#     def conn_bottom(self) -> Tuple[int, int]:
#         """Connection at bottom point."""
#         return (self.cx, self.bottom)
    
#     def conn_left(self) -> Tuple[int, int]:
#         """Connection at left point."""
#         return (self.left, self.cy)
    
#     def conn_right(self) -> Tuple[int, int]:
#         """Connection at right point."""
#         return (self.right, self.cy)


# # =======================================================================
# # HELPER FUNCTIONS
# # =======================================================================

# def input_col_x(col: int) -> int:
#     """Get X position for input column (0, 1, or 2)."""
#     cols = [INPUT_COL1_X, INPUT_COL2_X, INPUT_COL3_X]
#     return cols[col] if col < len(cols) else INPUT_COL1_X


# def abs_y(section_y: int, rel_y: int) -> int:
#     """Convert relative Y within section to absolute Y."""
#     return section_y + rel_y


# def stack_elements(*heights: int, start_y: int = 0, gap: int = FLOW_VERTICAL_GAP) -> list:
#     """
#     Calculate Y positions for vertically stacked elements.
    
#     Args:
#         *heights: Heights of each element
#         start_y: Starting Y position
#         gap: Gap between elements
    
#     Returns:
#         List of Y positions for each element
#     """
#     positions = []
#     y = start_y
#     for h in heights:
#         positions.append(y)
#         y += h + gap
#     return positions



"""
CENTRALIZED LAYOUT SYSTEM v4

All positioning constants for the calculation pipeline flowchart.
Every module MUST import positions from here - no magic numbers!

KEY PRINCIPLES:
1. Every element has a bounding box (x, y, w, h)
2. Connection points are computed from bounds
3. GAP is applied symmetrically (element -> line AND line -> element)
4. CORNER_R >= 1.5 * ARROW_H to ensure proper visual spacing
5. All text uses PAD from edges
"""

from dataclasses import dataclass
from typing import Tuple

# =======================================================================
# GLOBAL SVG DIMENSIONS
# =======================================================================

SVG_WIDTH = 1800
SVG_HEIGHT = 3000  # Increased for development


# =======================================================================
# ARROW SYSTEM CONSTANTS
# =======================================================================

ARROW_W = 5                  # Half-width of arrowhead (10px total width)
ARROW_H = 8                  # Height of arrowhead triangle
GAP = 12                     # Space between element edge and line start/end
STROKE = 1.5                 # Line stroke width
CONN_R = 3                   # Connection dot radius
MERGE_R = 3                  # Merge point circle radius (alias for CONN_R)

# CRITICAL: Corner radius must be at least 1.5x arrow height
CORNER_R = max(18, int(1.5 * ARROW_H) + 6)

# Minimum line length (2x arrow head for visibility)
MIN_LINE = ARROW_H * 2


# =======================================================================
# TEXT & BOX PADDING
# =======================================================================

PAD = 14                     # Standard padding from box edges
PAD_SM = 10                  # Small padding for compact elements
HEADER_HEIGHT = 28           # Standard header bar height
HEADER_HEIGHT_SM = 24        # Small header bar height


# =======================================================================
# SECTION Y POSITIONS
# INPUTS has lots of space - other sections pushed way down
# =======================================================================

SECTION_INPUTS_Y = 30
SECTION_MAIN_LOOP_Y = 1800   # Pushed way down for input development
SECTION_RESULTS_Y = 2400     # Pushed way down


# =======================================================================
# MAIN LOOP SECTION LAYOUT
# =======================================================================

LOOP_HEADER_Y = 0
LOOP_HEADER_HEIGHT = 50
LOOP_CONTENT_Y = 60
LOOP_CONTENT_HEIGHT = 350


# =======================================================================
# RESULTS SECTION LAYOUT  
# =======================================================================

RESULTS_HEADER_Y = 0
RESULTS_CARDS_Y = 40
RESULTS_CARD_WIDTH = 180
RESULTS_CARD_HEIGHT = 100
RESULTS_CARD_GAP = 30


# =======================================================================
# INPUT SECTION LAYOUT
# =======================================================================

# Header
INPUT_HEADER_Y = 0
INPUT_HEADER_TITLE_Y = 30
INPUT_HEADER_SUB_Y = 50

# Column layout - 3 columns (wider spacing to prevent overlap)
INPUT_COL1_X = 30            # Weld Type column
INPUT_COL2_X = 320           # Crack Location column  
INPUT_COL3_X = 610           # Environment column
INPUT_COL_WIDTH = 260        # Each column width (contained)
INPUT_BOX_WIDTH = 200        # Box width within column

# Column content starts below headers
INPUT_CONTENT_Y = 80

# Within each column (relative to column)
COL_HEADER_Y = 0
COL_SUBHEADER_Y = 18
COL_FLOWCHART_Y = 40

# Flowchart element dimensions - ZOOM LEVEL 0 (normal)
FLOW_BOX_W = 220
FLOW_BOX_H = 56
FLOW_DIAMOND_R = 32          # Main diamonds - consistent size
FLOW_DIAMOND_SM_R = 24       # Secondary diamonds
FLOW_PILL_W = 80
FLOW_PILL_H = 44
FLOW_PILL_SM_W = 45
FLOW_PILL_SM_H = 32
FLOW_RESULT_H = 60
FLOW_OUTPUT_H = 50

# Flowchart element dimensions - ZOOM LEVEL 1 (detailed)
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

# Vertical spacing between elements
ELEM_GAP = 55                # Gap between elements
SPLIT_GAP = 70               # Space needed for split (corners + min line)
MERGE_GAP = 70               # Space needed for merge

# Vertical gap for flowchart (legacy compatibility)
FLOW_VERTICAL_GAP = 2 * GAP + ARROW_H + 8

# Total vertical space for input columns (before main loop)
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

def input_col_x(col: int) -> int:
    """Get X position for input column (0, 1, or 2)."""
    cols = [INPUT_COL1_X, INPUT_COL2_X, INPUT_COL3_X]
    return cols[col] if col < len(cols) else INPUT_COL1_X


def abs_y(section_y: int, rel_y: int) -> int:
    """Convert relative Y within section to absolute Y."""
    return section_y + rel_y


def stack_elements(*heights: int, start_y: int = 0, gap: int = None) -> list:
    """
    Calculate Y positions for vertically stacked elements.
    
    Args:
        *heights: Heights of each element
        start_y: Starting Y position
        gap: Gap between elements (defaults to FLOW_VERTICAL_GAP)
    
    Returns:
        List of Y positions for each element
    """
    if gap is None:
        gap = FLOW_VERTICAL_GAP
    positions = []
    y = start_y
    for h in heights:
        positions.append(y)
        y += h + gap
    return positions


def get_zoom_dims(zoom: int) -> dict:
    """Get element dimensions for zoom level."""
    if zoom == 0:
        return {
            'box_w': FLOW_BOX_W,
            'box_h': FLOW_BOX_H,
            'diamond_r': FLOW_DIAMOND_R,
            'diamond_sm_r': FLOW_DIAMOND_SM_R,
            'pill_w': FLOW_PILL_W,
            'pill_h': FLOW_PILL_H,
            'pill_sm_w': FLOW_PILL_SM_W,
            'pill_sm_h': FLOW_PILL_SM_H,
            'result_h': FLOW_RESULT_H,
            'output_h': FLOW_OUTPUT_H,
        }
    else:
        return {
            'box_w': Z1_BOX_W,
            'box_h': Z1_BOX_H,
            'diamond_r': Z1_DIAMOND_R,
            'diamond_sm_r': Z1_DIAMOND_SM_R,
            'pill_w': Z1_PILL_W,
            'pill_h': Z1_PILL_H,
            'pill_sm_w': Z1_PILL_SM_W,
            'pill_sm_h': Z1_PILL_SM_H,
            'result_h': Z1_RESULT_H,
            'output_h': Z1_OUTPUT_H,
        }