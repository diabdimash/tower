"""Main entry points for pipeline analysis."""

from typing import List, Optional, Dict, Any
from .mode_runners import run_lml, run_global
from .debug_utils import debug_print

Matrix = List[List[Optional[float]]]


def run_all(
    calc_inputs, 
    grid_mm: Matrix, 
    s_mm: float, 
    c_mm: float, 
    progress=None, 
    mode=None,
    run_analyses: Optional[Dict[str, bool]] = None,
    only_window: Optional[int] = None,
) -> Dict[str, Any]:
    """
    Main entry point for pipeline analysis.
    
    Args:
        calc_inputs: Configuration object with analysis parameters
        grid_mm: Grid with rows=axial, cols=circumferential
        s_mm: Axial step size in mm
        c_mm: Circumferential step size in mm
        progress: Optional progress callback function
        mode: Override mode ('local' or 'global')
        run_analyses: Dict specifying which analyses to run
        only_window: Global mode only - compute just this window (1-based)
        
    Returns:
        Dictionary with analysis results
    """
    debug_print("MAIN", "=== STARTING PIPELINE ANALYSIS ===")
    debug_print("MAIN", f"Input grid shape: {len(grid_mm)}x{len(grid_mm[0]) if grid_mm else 0}")
    debug_print("MAIN", f"Steps: s_mm={s_mm}, c_mm={c_mm}")
    
    # Determine mode
    am = (mode or getattr(calc_inputs, 'analysis_mode', 'local') or 'local').strip().lower()
    
    if am.startswith('g'):
        debug_print("MAIN", "Running GLOBAL mode")
        return run_global(
            calc_inputs, 
            grid_mm, 
            s_mm, 
            c_mm, 
            progress=progress,
            run_analyses=run_analyses,
            only_window=only_window,
        )
    else:
        if only_window is not None:
            raise ValueError('only_window needs global mode')
        debug_print("MAIN", "Running LOCAL (LML) mode")
        return run_lml(
            calc_inputs, 
            grid_mm, 
            s_mm, 
            c_mm, 
            progress=progress,
            run_analyses=run_analyses
        )

# Keep run as an alias for backward compatibility if needed
run = run_all
