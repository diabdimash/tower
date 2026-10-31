# app/screens/fatigue/single/components/results/summary_card.py
"""Results summary card component."""

from nicegui import ui
from typing import TYPE_CHECKING
import logging

if TYPE_CHECKING:
    from ...state import FatigueSingleState

logger = logging.getLogger(__name__)


class SummaryCard:
    """Compact results summary display."""
    
    # Failure mode display names
    FAILURE_MODE_DISPLAY = {
        'STABLE': 'Stable',
        'MAX_YEARS': 'Max Years',
        'FAD': 'FAD Exceeded',
        'FAD_EXCEEDED': 'FAD Exceeded',
        'WALL': 'Wall Penetration',
        'CRACK_THROUGH': 'Through-Wall',
        'GEOMETRY_LIMIT': 'Geometry Limit',
        'MAX_CYCLES': 'Max Cycles',
    }
    
    # Failure mode colors (Tailwind)
    FAILURE_MODE_COLORS = {
        'STABLE': ('bg-green-50', 'text-green-700', 'border-green-200'),
        'MAX_YEARS': ('bg-green-50', 'text-green-700', 'border-green-200'),
        'FAD': ('bg-red-50', 'text-red-700', 'border-red-200'),
        'FAD_EXCEEDED': ('bg-red-50', 'text-red-700', 'border-red-200'),
        'WALL': ('bg-red-50', 'text-red-700', 'border-red-200'),
        'CRACK_THROUGH': ('bg-red-50', 'text-red-700', 'border-red-200'),
        'GEOMETRY_LIMIT': ('bg-orange-50', 'text-orange-700', 'border-orange-200'),
        'MAX_CYCLES': ('bg-orange-50', 'text-orange-700', 'border-orange-200'),
    }
    
    def __init__(self, state: 'FatigueSingleState'):
        self.state = state
        self._container = None
        self._build()
    
    def _build(self):
        """Build the card UI."""
        with ui.card().classes('w-full bg-white rounded-lg border border-gray-200').props('flat') as self._container:
            with ui.column().classes('w-full').style('padding: 12px 14px;'):
                self._build_content()
    
    @ui.refreshable
    def _build_content(self):
        """Build card content - refreshable."""
        # Header
        with ui.row().classes('w-full items-center gap-2 mb-2'):
            ui.icon('assessment', size='xs').classes('text-gray-500')
            ui.label('Results Summary').classes('text-sm font-semibold text-gray-700')
        
        if self.state.has_result and self.state.analysis:
            self._build_results()
        else:
            self._build_empty_state()
    
    def _build_empty_state(self):
        """Build empty state display."""
        with ui.column().classes('w-full items-center py-6 gap-2'):
            ui.icon('hourglass_empty', size='xl').classes('text-gray-300')
            ui.label('No results yet').classes('text-sm text-gray-400')
            ui.label('Run calculation to see results').classes('text-xs text-gray-300')
    
    def _build_results(self):
        """Build results display."""
        result = self.state.analysis
        
        # Helper to get values from either dict or object
        def get_val(name, default=0):
            if isinstance(result, dict):
                return result.get(name, default) or default
            return getattr(result, name, default) or default
        
        # ===============================================================
        # FATIGUE LIFE - Main metric
        # ===============================================================
        life_years = get_val('remaining_life_years', 0)
        life_color = self._get_life_color(life_years)
        
        # Years and label in same row
        with ui.row().classes('w-full items-baseline justify-center gap-2 py-3'):
            ui.label(f'{life_years:.1f}').classes(f'text-4xl font-bold {life_color}')
            ui.label('years').classes('text-lg text-gray-400')
        
        # Failure mode badge - larger
        failure_mode = get_val('failure_mode', 'unknown')
        mode_str = failure_mode if isinstance(failure_mode, str) else str(failure_mode)
        mode_name = self.FAILURE_MODE_DISPLAY.get(mode_str, mode_str)
        bg, text, border = self.FAILURE_MODE_COLORS.get(mode_str, ('bg-gray-50', 'text-gray-600', 'border-gray-200'))
        
        with ui.row().classes('w-full justify-center mb-1'):
            ui.label(mode_name).classes(f'text-sm font-medium px-4 py-1.5 rounded-full border {bg} {text} {border}')
        
        # Divider - smaller margin top
        ui.element('div').classes('w-full h-px bg-gray-100 mt-1 mb-2')
        
        # ===============================================================
        # CRACK DIMENSIONS
        # ===============================================================
        stable_a = get_val('stable_a_mm', 0)
        stable_2c = get_val('stable_2c_mm', 0)
        final_a = get_val('final_a_mm', 0)
        final_2c = get_val('final_2c_mm', 0)
        
        ui.label('CRACK DIMENSIONS').classes('text-xs font-medium text-gray-400 tracking-wide')
        

        with ui.column().classes('w-full gap-2 mt-1'):
            # Last Stable
            with ui.column().classes('w-full gap-0'):
                ui.label('Last Stable').classes('text-xs text-gray-400')
                ui.label(f'a={stable_a:.2f}, 2c={stable_2c:.2f} mm').classes('text-sm font-medium text-green-600')
            
            # At Failure
            with ui.column().classes('w-full gap-0'):
                ui.label('At Failure').classes('text-xs text-gray-400')
                ui.label(f'a={final_a:.2f}, 2c={final_2c:.2f} mm').classes('text-sm font-medium text-red-600')
        
        # Divider
        ui.element('div').classes('w-full h-px bg-gray-100 my-2')
        
        # ===============================================================
        # OTHER METRICS
        # ===============================================================
        cycles = get_val('cycles_to_failure', 0)
        a_over_B = get_val('a_over_B', 0)
        final_Kr = get_val('final_Kr', 0) or get_val('final_kr', 0)
        final_Lr = get_val('final_Lr', 0) or get_val('final_lr', 0)
        calc_time = get_val('calculation_time_seconds', None)
        
        with ui.column().classes('w-full gap-1.5'):
            self._metric_row('Cycles', f'{cycles:.2e}')
            self._metric_row('a/B', f'{a_over_B:.3f}')
            self._metric_row('Final Kr', f'{final_Kr:.3f}')
            self._metric_row('Final Lr', f'{final_Lr:.3f}')
        
        # Calculation time (footer)
        if calc_time:
            ui.element('div').classes('w-full h-px bg-gray-100 my-2')
            with ui.row().classes('w-full justify-between'):
                ui.label('Calc time').classes('text-xs text-gray-400')
                ui.label(f'{calc_time:.1f}s').classes('text-xs text-gray-400')

    def _metric_row(self, label: str, value: str):
        """Build a single metric row."""
        with ui.row().classes('w-full justify-between items-center'):
            ui.label(label).classes('text-sm text-gray-500')
            ui.label(value).classes('text-sm font-medium text-gray-700')
    

    def _get_life_color(self, years: float) -> str:
        """Get Tailwind color class based on remaining life."""
        if years < 10:
            return 'text-red-600'
        elif years < 25:
            return 'text-orange-500'
        return 'text-green-600'
    
    def refresh(self):
        """Refresh the card with current state."""
        try:
            self._build_content.refresh()
        except Exception as e:
            logger.warning(f"Error refreshing summary card: {e}")
    
    def update(self, result=None):
        """Update with new results (alias for refresh)."""
        self.refresh()
