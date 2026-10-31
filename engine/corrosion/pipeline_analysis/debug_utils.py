"""Debug utilities for tracing execution."""

import sys
from typing import Any, List, Optional

DEBUG_ENABLED = False  # Set to False to disable debug output

def debug_print(category: str, message: str, value: Any = None):
    """Print debug message with category."""
    if not DEBUG_ENABLED:
        return
    
    if value is not None:
        print(f"[{category}] {message}: {value}", file=sys.stderr)
    else:
        print(f"[{category}] {message}", file=sys.stderr)

def debug_grid_shape(grid: List[List[Optional[float]]], label: str):
    """Debug print grid dimensions."""
    if not DEBUG_ENABLED or not grid:
        return
    
    num_rows = len(grid)
    num_cols = len(grid[0]) if grid[0] else 0
    debug_print("GRID", f"{label} shape", f"rows={num_rows}, cols={num_cols}")

def debug_profile(profile: List[float], label: str, limit: int = 10):
    """Debug print profile values."""
    if not DEBUG_ENABLED or not profile:
        return
    
    if len(profile) <= limit:
        debug_print("PROFILE", label, profile)
    else:
        preview = profile[:limit//2] + ["..."] + profile[-(limit//2):]
        debug_print("PROFILE", f"{label} (first/last {limit//2})", preview)

def debug_window_extraction(start_col: int, num_cols: int, window_num: int):
    """Debug print window extraction info."""
    if not DEBUG_ENABLED:
        return
    
    debug_print("WINDOW", f"Extracting window #{window_num}", 
                f"start_col={start_col}, num_cols={num_cols}")