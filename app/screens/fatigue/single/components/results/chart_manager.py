# app/screens/fatigue/single/components/results/chart_manager.py
"""
Chart manager for fatigue results.

Handles safe, debounced chart updates to prevent UI freezing.
"""

from typing import Optional, Dict, Any, List, TYPE_CHECKING
from nicegui import ui
import logging

if TYPE_CHECKING:
    from .crack_growth_chart import CrackGrowthChart
    from .fad_chart import FADChart
    from .delta_k_chart import DeltaKChart
    from .histogram_chart import HistogramChart
    from ...state import FatigueSingleState

logger = logging.getLogger(__name__)


class ChartManager:
    """
    Manages all result charts with safe update patterns.
    
    Prevents UI freezing by:
    - Debouncing rapid updates
    - Checking chart readiness before update
    - Converting data formats safely
    """
    
    def __init__(self, state: 'FatigueSingleState'):
        self.state = state
        self._charts: Dict[str, Any] = {}
        self._update_pending = False
        self._update_timer: Optional[ui.timer] = None
    
    def register_chart(self, name: str, chart: Any):
        """Register a chart for managed updates."""
        self._charts[name] = chart
        logger.debug(f"Registered chart: {name}")
    
    def update_all(self, immediate: bool = False):
        """
        Schedule update of all charts.
        
        Args:
            immediate: If True, update now. Otherwise debounce.
        """
        if immediate:
            self._do_update()
        else:
            self._schedule_update()
    
    def _schedule_update(self):
        """Schedule a debounced update."""
        if self._update_pending:
            return
        
        self._update_pending = True
        # Small delay to batch multiple rapid calls
        ui.timer(0.1, self._do_update, once=True)
    
    def _do_update(self):
        """Actually perform the chart updates."""
        self._update_pending = False
        
        if not self.state.has_result:
            logger.debug("No results to display")
            return
        
        analysis = self.state.analysis
        if not analysis:
            return
        
        # Get history data
        history = analysis.get_history()
        if not history:
            logger.debug("No history data in analysis")
            return
        
        # Convert all arrays to plain Python lists
        history = self._convert_history(history)
        
        logger.debug(f"Updating charts with {len(history.get('years', []))} data points")
        
        # Update each chart safely
        self._safe_update('crack_growth', lambda c: c.update(analysis, history))
        self._safe_update('fad', lambda c: c.update(result=analysis, history=history))
        self._safe_update('delta_k', lambda c: c.update(analysis, history))
        self._safe_update('geometry', lambda c: c.update(result=analysis, history=history))
    
    def update_histogram(self, histogram: Any):
        """Update histogram chart specifically."""
        self._safe_update('histogram', lambda c: c.update(histogram))
    
    def clear_all(self):
        """Clear all charts."""
        for name, chart in self._charts.items():
            try:
                if hasattr(chart, 'clear'):
                    chart.clear()
            except Exception as e:
                logger.warning(f"Error clearing chart {name}: {e}")
    
    def _safe_update(self, chart_name: str, update_fn):
        """Safely update a single chart."""
        chart = self._charts.get(chart_name)
        if chart is None:
            logger.debug(f"Chart {chart_name} not registered")
            return
        
        try:
            update_fn(chart)
        except Exception as e:
            logger.error(f"Error updating chart {chart_name}: {e}", exc_info=True)
    
    def _convert_history(self, history: Dict[str, Any]) -> Dict[str, List]:
        """Convert history arrays to plain Python lists."""
        result = {}
        for key, value in history.items():
            if value is None:
                result[key] = []
            elif hasattr(value, 'tolist'):
                # numpy array
                result[key] = value.tolist()
            elif isinstance(value, (list, tuple)):
                result[key] = list(value)
            else:
                result[key] = value
        return result
    
    def clear_histogram(self):
        """Clear histogram chart."""
        self._safe_update('histogram', lambda c: c.clear())