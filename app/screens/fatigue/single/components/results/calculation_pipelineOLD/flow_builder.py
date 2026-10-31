"""
FLOW BUILDER - Automatic flowchart construction

This module provides a declarative way to build flowcharts:
1. Add elements in sequence
2. Connections are computed automatically
3. Positions are calculated based on element sizes and gaps

Usage:
    flow = FlowBuilder(x=100, y=50, width=220)
    
    # Add question box
    flow.add_box("question", "What weld?", "Joint type", color=PURPLE)
    
    # Add decision diamond (connects automatically)
    flow.add_diamond("Weld type?", AMBER)
    
    # Split to options
    flow.split_to(2, spread=60)
    flow.add_option("Type B", "Pipe-Pipe", selected=True, color=PURPLE)
    flow.next_branch()
    flow.add_option("Type A/C", "Pipe-Flange", selected=False, color=PURPLE)
    
    # Merge and continue
    flow.merge()
    flow.add_result("PP Material", "σy = 555 MPa", color=PURPLE)
    
    # Get SVG
    svg = flow.render()
"""

from typing import List, Tuple, Optional, Union
from dataclasses import dataclass, field
from enum import Enum, auto

from .layout import (
    GAP, CORNER_R, ARROW_H,
    FLOW_BOX_HEIGHT, FLOW_DIAMOND_R, FLOW_DIAMOND_SM_R,
    FLOW_OPTION_HEIGHT, FLOW_RESULT_HEIGHT, FLOW_OUTPUT_HEIGHT,
    FLOW_VERTICAL_GAP, PAD,
    Bounds, DiamondBounds
)
from .arrows import (
    connect_down, arrow_down, split_2, split_3, merge_2, merge_3,
    merge_point, line_v, line_h
)
from .elements import (
    question_box, diamond, diamond_small,
    option_pill, option_pill_expanded, small_pill,
    result_box, output_box, location_pills_row,
    cp_pill, yn_pill, paris_box_compact
)
from .styles import GRAY


class ElementType(Enum):
    BOX = auto()
    DIAMOND = auto()
    DIAMOND_SM = auto()
    OPTION = auto()
    RESULT = auto()
    OUTPUT = auto()
    CUSTOM = auto()


@dataclass
class FlowElement:
    """Single element in the flow."""
    type: ElementType
    svg: str
    bounds: Union[Bounds, DiamondBounds]
    connects_from_top: bool = True  # Whether to connect to this element from above
    
    @property
    def cx(self) -> int:
        if isinstance(self.bounds, DiamondBounds):
            return self.bounds.cx
        return self.bounds.cx
    
    @property
    def top(self) -> int:
        return self.bounds.top
    
    @property
    def bottom(self) -> int:
        return self.bounds.bottom


@dataclass
class Branch:
    """A branch in a split."""
    x: int
    elements: List[FlowElement] = field(default_factory=list)
    
    @property
    def bottom(self) -> int:
        if not self.elements:
            return 0
        return max(e.bottom for e in self.elements)


class FlowBuilder:
    """
    Declarative flowchart builder.
    
    Handles automatic positioning and connection of elements.
    """
    
    def __init__(self, x: int, y: int, width: int, color: str = GRAY):
        """
        Initialize flow builder.
        
        Args:
            x: Left edge X position
            y: Starting Y position
            width: Available width for elements
            color: Default connection color
        """
        self.x = x
        self.y = y
        self.width = width
        self.color = color
        
        # Current position
        self.cx = x + width // 2  # Center X
        self.current_y = y
        
        # Elements and connections
        self.elements: List[FlowElement] = []
        self.connections: List[str] = []
        
        # Branch tracking
        self.branches: Optional[List[Branch]] = None
        self.current_branch_idx: int = 0
        self.split_y: int = 0
        self.split_spread: int = 0
        
        # Track last element for connections
        self.last_element: Optional[FlowElement] = None
        self.last_was_first = True  # First element gets no arrow TO it
    
    def add_box(
        self, title: str, subtitle: str = "",
        color: str = None, height: int = None,
        first: bool = False
    ) -> 'FlowBuilder':
        """
        Add a question/prompt box.
        
        Args:
            title: Main text
            subtitle: Secondary text
            color: Theme color (uses default if None)
            height: Custom height (uses FLOW_BOX_HEIGHT if None)
            first: If True, no connection TO this element
        """
        color = color or self.color
        h = height or FLOW_BOX_HEIGHT
        w = self.width - 20  # Margin
        x = self.x + 10
        
        svg, bounds = question_box(x, self.current_y, w, h, color, title, subtitle)
        
        element = FlowElement(ElementType.BOX, svg, bounds, connects_from_top=not first)
        self._add_element(element)
        
        return self
    
    def add_diamond(
        self, text: str, color: str = None,
        small: bool = False, first: bool = False
    ) -> 'FlowBuilder':
        """
        Add a decision diamond.
        
        Args:
            text: Decision text
            color: Border color
            small: Use smaller diamond
            first: If True, use simple line instead of arrow to connect
        """
        color = color or self.color
        r = FLOW_DIAMOND_SM_R if small else FLOW_DIAMOND_R
        
        # Position diamond center
        cy = self.current_y + r
        
        if small:
            svg, bounds = diamond_small(self.cx, cy, r, color, text)
        else:
            svg, bounds = diamond(self.cx, cy, r, color, text)
        
        element = FlowElement(ElementType.DIAMOND if not small else ElementType.DIAMOND_SM, 
                             svg, bounds, connects_from_top=not first)
        self._add_element(element, use_arrow=not first and not self.last_was_first)
        
        return self
    
    def split_to(self, count: int, spread: int) -> 'FlowBuilder':
        """
        Split to multiple branches.
        
        Args:
            count: Number of branches (2 or 3)
            spread: Distance from center to each branch
        """
        if count not in (2, 3):
            raise ValueError("Can only split to 2 or 3 branches")
        
        self.branches = []
        self.split_spread = spread
        
        if count == 2:
            self.branches = [
                Branch(self.cx - spread),
                Branch(self.cx + spread)
            ]
        else:  # 3
            self.branches = [
                Branch(self.cx - spread),
                Branch(self.cx),
                Branch(self.cx + spread)
            ]
        
        self.current_branch_idx = 0
        self.split_y = self.current_y
        
        return self
    
    def next_branch(self) -> 'FlowBuilder':
        """Move to next branch."""
        if self.branches is None:
            raise ValueError("Not in a split - call split_to first")
        
        self.current_branch_idx += 1
        if self.current_branch_idx >= len(self.branches):
            raise ValueError("No more branches")
        
        return self
    
    def add_option(
        self, title: str, subtitle: str = "",
        selected: bool = False, color: str = None,
        height: int = None
    ) -> 'FlowBuilder':
        """
        Add an option pill (must be in a split).
        """
        if self.branches is None:
            raise ValueError("Not in a split - call split_to first")
        
        color = color or self.color
        h = height or FLOW_OPTION_HEIGHT
        w = 84  # Standard option width
        
        branch = self.branches[self.current_branch_idx]
        x = branch.x - w // 2
        
        # Calculate Y position (all options at same Y)
        y = self.split_y + FLOW_VERTICAL_GAP
        
        svg, bounds = option_pill(x, y, w, h, selected, color, title, subtitle)
        
        branch.elements.append(FlowElement(ElementType.OPTION, svg, bounds))
        
        return self
    
    def merge(self, to_y: int = None) -> 'FlowBuilder':
        """
        Merge branches back to center and continue.
        
        Args:
            to_y: Target Y for arrow (auto-calculated if None)
        """
        if self.branches is None:
            raise ValueError("Not in a split")
        
        # Find the bottom of all branches
        branch_bottom = max(b.bottom for b in self.branches if b.elements)
        
        # Calculate target Y
        if to_y is None:
            to_y = branch_bottom + FLOW_VERTICAL_GAP
        
        # Add split arrows
        count = len(self.branches)
        split_svg = ""
        
        if self.last_element:
            from_y = self.last_element.bottom
            
            # Get Y where options start
            options_y = self.split_y + FLOW_VERTICAL_GAP
            
            if count == 2:
                split_svg = split_2(self.cx, from_y, self.split_spread, options_y, self.color)
            else:
                split_svg = split_3(self.cx, from_y, self.split_spread, options_y, self.color)
        
        self.connections.append(split_svg)
        
        # Add all branch elements
        for branch in self.branches:
            for elem in branch.elements:
                self.elements.append(elem)
        
        # Add merge arrows
        merge_svg = ""
        if count == 2:
            merge_svg = merge_2(self.cx, branch_bottom, self.split_spread, to_y, self.color)
        else:
            merge_svg = merge_3(self.cx, branch_bottom, self.split_spread, to_y, self.color)
        
        self.connections.append(merge_svg)
        
        # Update position
        self.current_y = to_y
        self.branches = None
        self.last_element = None  # Reset - next element doesn't connect from last
        self.last_was_first = False
        
        return self
    
    def add_result(
        self, title: str, content: str,
        color: str = None, height: int = None
    ) -> 'FlowBuilder':
        """Add a result box."""
        color = color or self.color
        h = height or FLOW_RESULT_HEIGHT
        w = self.width - 30
        x = self.x + 15
        
        svg, bounds = result_box(x, self.current_y, w, h, color, title, content)
        
        element = FlowElement(ElementType.RESULT, svg, bounds)
        self._add_element(element)
        
        return self
    
    def add_output(
        self, value: str,
        color: str = None, height: int = None
    ) -> 'FlowBuilder':
        """Add an output value box."""
        color = color or self.color
        h = height or FLOW_OUTPUT_HEIGHT
        w = self.width - 40
        x = self.x + 20
        
        svg, bounds = output_box(x, self.current_y, w, h, color, value)
        
        element = FlowElement(ElementType.OUTPUT, svg, bounds)
        self._add_element(element)
        
        return self
    
    def add_custom(
        self, svg: str, bounds: Bounds,
        connect: bool = True
    ) -> 'FlowBuilder':
        """Add a custom element."""
        element = FlowElement(ElementType.CUSTOM, svg, bounds, connects_from_top=connect)
        self._add_element(element)
        return self
    
    def add_label(
        self, text: str, color: str = None,
        offset_x: int = 15, offset_y: int = 5
    ) -> 'FlowBuilder':
        """Add a label at current position."""
        color = color or self.color
        x = self.cx + offset_x
        y = self.current_y + offset_y
        
        svg = f'<text x="{x}" y="{y}" fill="{color}" font-size="9">{text}</text>'
        self.connections.append(svg)
        
        return self
    
    def arrow_to(self, y: int) -> 'FlowBuilder':
        """Add arrow from current position to target Y."""
        if self.last_element:
            svg = arrow_down(self.cx, self.last_element.bottom, y, self.color)
            self.connections.append(svg)
            self.current_y = y
        return self
    
    def connect_to(self, y: int) -> 'FlowBuilder':
        """Add simple line (no arrow) from current position to target Y."""
        if self.last_element:
            svg = connect_down(self.cx, self.last_element.bottom, y, self.color)
            self.connections.append(svg)
            self.current_y = y
        return self
    
    def _add_element(self, element: FlowElement, use_arrow: bool = True):
        """Internal: add element and create connection."""
        # Add connection from previous element
        if self.last_element and element.connects_from_top:
            from_y = self.last_element.bottom
            to_y = element.top
            
            if use_arrow and not self.last_was_first:
                svg = arrow_down(self.cx, from_y, to_y, self.color)
            else:
                # First diamond gets simple line, not arrow
                svg = connect_down(self.cx, from_y, to_y, self.color)
            
            self.connections.append(svg)
        
        self.elements.append(element)
        self.last_element = element
        self.last_was_first = not element.connects_from_top
        
        # Update Y position
        self.current_y = element.bottom + FLOW_VERTICAL_GAP
    
    def render(self) -> str:
        """Render all elements and connections to SVG."""
        parts = []
        
        # Add connections first (they go behind elements)
        parts.extend(self.connections)
        
        # Add elements
        for elem in self.elements:
            parts.append(elem.svg)
        
        return '\n'.join(parts)
    
    @property
    def total_height(self) -> int:
        """Get total height used."""
        if not self.elements:
            return 0
        return max(e.bottom for e in self.elements) - self.y


# =======================================================================
# CONVENIENCE FUNCTIONS
# =======================================================================

def simple_decision_flow(
    x: int, y: int, width: int,
    question: str, question_sub: str,
    decision: str,
    options: List[Tuple[str, str, bool]],  # (title, subtitle, selected)
    result_title: str, result_content: str,
    output_value: str,
    color: str,
    end_label: str = ""
) -> Tuple[str, int]:
    """
    Create a simple decision flow (question -> diamond -> options -> merge -> result -> output).
    
    Returns:
        (svg_string, total_height)
    """
    from .styles import AMBER
    
    flow = FlowBuilder(x, y, width, color)
    
    # Question box
    flow.add_box(question, question_sub, color, first=True)
    
    # Decision diamond
    flow.add_diamond(decision, AMBER)
    
    # Options
    spread = 58
    flow.split_to(len(options), spread)
    
    for i, (title, subtitle, selected) in enumerate(options):
        if i > 0:
            flow.next_branch()
        flow.add_option(title, subtitle, selected, color)
    
    # Merge and result
    flow.merge()
    flow.add_result(result_title, result_content, color)
    flow.add_output(output_value, color)
    
    if end_label:
        flow.add_label(end_label, color)
    
    return flow.render(), flow.total_height