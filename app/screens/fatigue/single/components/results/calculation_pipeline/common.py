"""
Common types and utilities shared across modules.
"""

from dataclasses import dataclass
from typing import List



@dataclass
class LadderDims:
    """Dimensions for ladder flowchart."""
    # Card sizes - Z1 much taller for detail
    box_w: int
    box_h: int
    
    pill_w: int
    pill_h: int
    diamond_r: int
    
    step_offset: int
    v_gap: int
    h_gap: int
    exit_gap: int
    branch_spread: int
    
    loop_pad: int
    loop_hdr_h: int
    
    f_title: int
    f_body: int
    f_label: int
    f_small: int
    f_tiny: int


Z0 = LadderDims(
    box_w=200, box_h=90,      # Taller for more content
    pill_w=80, pill_h=36,
    diamond_r=24,
    step_offset=70, 
    v_gap=22,
    h_gap=20,
    exit_gap=60,
    branch_spread=100,
    loop_pad=12, loop_hdr_h=24,
    f_title=10, f_body=8, f_label=7, f_small=6, f_tiny=5
)

Z1 = LadderDims(
    box_w=280, box_h=160,     # Much taller for full detail
    pill_w=100, pill_h=45,
    diamond_r=30,
    step_offset=90, 
    v_gap=28,
    h_gap=25,
    exit_gap=75,
    branch_spread=130,
    loop_pad=16, loop_hdr_h=30,
    f_title=11, f_body=9, f_label=8, f_small=7, f_tiny=6
)

