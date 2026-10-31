# app/screens/fatigue/single/components/results/delta_k_chart.py
"""
Delta K (stress intensity factor range) chart with threshold annotation.

Matches MATLAB fCrackGrow6 output:
- X-axis: Time (years)
- Y-axis: ΔK (MPa√mm)
- Shows stress intensity driving crack growth

Annotations:
- ΔK_th threshold line (no growth below this)
- Final state marker with failure mode

MATLAB stores: dK90 (at depth) and dK0 (at surface) in Mstore columns 1-2
Units: MPa√mm (same as Paris law parameters)
"""

from typing import Optional, Dict, Any, List
from nicegui import ui
import logging

logger = logging.getLogger(__name__)


class DeltaKChart:
    """Chart showing stress intensity factor range vs time with threshold."""
    
    def __init__(self):
        self._chart: Optional[ui.echart] = None
        self._build_ui()
    
    def _build_ui(self):
        """Build initial empty chart."""
        options = {
            'animation': True,
            'title': {
                'text': 'Stress Intensity Factor Range (ΔK)',
                'left': 'center',
                'textStyle': {'fontSize': 14}
            },
            'tooltip': {
                'show': True,
                'trigger': 'axis',
                'axisPointer': {
                    'type': 'cross',
                    'snap': True,
                    'label': {
                        'show': True,
                        'backgroundColor': '#555'
                    }
                }
            },
            'legend': {
                'data': ['ΔK'],
                'bottom': 5
            },
            'grid': {
                'left': 65,
                'right': 50,
                'top': 50,
                'bottom': 70
            },
            'xAxis': {
                'type': 'value',
                'name': 'Time (years)',
                'nameLocation': 'center',
                'nameGap': 30,
                'min': 0,
                'axisPointer': {
                    'show': True,
                    'snap': True
                }
            },
            'yAxis': {
                'type': 'value',
                'name': 'ΔK (MPa√mm)',
                'nameLocation': 'center',
                'nameGap': 45,
                'min': 0,
                'axisPointer': {
                    'show': True,
                    'snap': True
                }
            },
            'series': []
        }
        self._chart = ui.echart(options).classes('w-full').style('height: 650px')
    
    def update(self, result: Optional[Any] = None, history: Optional[Dict[str, List]] = None):
        """
        Update chart with ΔK history and threshold annotation.
        
        Args:
            result: FatigueAnalysis object with paris_law, remaining_life_years, failure_mode
            history: Dict with 'years' and 'delta_K' lists
        """
        if not self._chart:
            return
        
        if history is None:
            self.clear()
            return
        
        years = history.get('years', [])
        # Handle both 'delta_K' and 'delta_k' keys
        delta_k = history.get('delta_K', history.get('delta_k', []))
        
        if not years or not delta_k:
            self.clear()
            return
        
        # Build data points
        data = [[float(y), float(k)] for y, k in zip(years, delta_k) if k is not None]
        
        if not data:
            self.clear()
            return
        
        # Downsample if needed
        if len(data) > 500:
            step = len(data) // 500
            data = data[::step]
        
        max_year = max(years) if years else 30
        max_k = max(delta_k) if delta_k else 100
        
        series = []
        annotations = []
        
        # ========== ΔK_th THRESHOLD ==========
        delta_k_th = None
        if result:
            paris_law = getattr(result, 'paris_law', None)
            if paris_law:
                delta_k_th = getattr(paris_law, 'delta_K_th', None)
        
        if delta_k_th and delta_k_th > 0:
            # No growth zone shading (below threshold)
            series.append({
                'name': 'No Growth Zone',
                'type': 'line',
                'data': [],
                'markArea': {
                    'silent': True,
                    'data': [[
                        {'yAxis': 0},
                        {'yAxis': delta_k_th}
                    ]],
                    'itemStyle': {
                        'color': 'rgba(34, 197, 94, 0.1)'
                    }
                }
            })
            
            # Threshold line
            series.append({
                'name': 'ΔK_th',
                'type': 'line',
                'data': [[0, delta_k_th], [max_year * 1.05, delta_k_th]],
                'lineStyle': {
                    'color': '#22c55e',
                    'width': 1.5,
                    'type': 'dashed'
                },
                'symbol': 'none',
                'z': 1
            })
            
            # Threshold label
            annotations.append({
                'type': 'text',
                'right': 45,
                'top': self._get_y_position(delta_k_th, max_k),
                'style': {
                    'text': f'ΔK_th = {delta_k_th:.0f}',
                    'fontSize': 9,
                    'fill': '#22c55e'
                }
            })
        
        # ========== ΔK DATA ==========
        series.append({
            'name': 'ΔK',
            'type': 'line',
            'data': data,
            'smooth': False,
            'lineStyle': {'color': '#9467bd', 'width': 2},
            'itemStyle': {'color': '#9467bd'},
            'symbol': 'circle',
            'symbolSize': 4,
            'showSymbol': False,
            'areaStyle': {
                'color': 'rgba(148, 103, 189, 0.1)',
                'origin': 'start'
            },
            'emphasis': {
                'focus': 'series',
                'scale': 1.5
            },
            'z': 2
        })
        
        # ========== FINAL STATE MARKER ==========
        if result and years and delta_k:
            failure_year = getattr(result, 'remaining_life_years', None)
            failure_mode = getattr(result, 'failure_mode', None)
            
            # Use end of data if not available
            if failure_year is None:
                failure_year = years[-1]
            
            # Get final ΔK value
            final_k = delta_k[-1] if delta_k else None
            
            if failure_year is not None and final_k is not None:
                # Get failure mode string
                if failure_mode:
                    if hasattr(failure_mode, 'value'):
                        failure_mode_str = failure_mode.value
                    else:
                        failure_mode_str = str(failure_mode)
                else:
                    failure_mode_str = ''
                
                # Determine marker style
                failure_display = {
                    'STABLE': ('Stable', '#22c55e', 'circle'),
                    'FAD_EXCEEDED': ('FAD Exceeded', '#dc2626', 'triangle'),
                    'CRACK_THROUGH': ('Through-Wall', '#dc2626', 'triangle'),
                    'GEOMETRY_LIMIT': ('Geometry Limit', '#dc2626', 'triangle'),
                    'MAX_YEARS': ('Max Years', '#f97316', 'diamond'),
                }.get(failure_mode_str, (failure_mode_str, '#666', 'circle'))
                
                label_text, marker_color, marker_symbol = failure_display
                
                series.append({
                    'name': 'Final State',
                    'type': 'scatter',
                    'data': [[float(failure_year), float(final_k)]],
                    'symbol': marker_symbol,
                    'symbolSize': 12,
                    'itemStyle': {
                        'color': marker_color,
                        'borderColor': '#fff',
                        'borderWidth': 2
                    },
                    'z': 5,
                    'label': {
                        'show': True,
                        'formatter': label_text,
                        'position': 'top',
                        'fontSize': 10,
                        'fontWeight': 'bold',
                        'color': marker_color,
                        'backgroundColor': 'rgba(255,255,255,0.9)',
                        'padding': [3, 6],
                        'borderRadius': 3
                    }
                })
        
        # Update chart
        self._chart.options['series'] = series
        self._chart.options['graphic'] = annotations
        self._chart.update()
        
        logger.debug(f"Delta K chart updated: {len(data)} points")
    
    def _get_y_position(self, y_value: float, max_y: float) -> int:
        """Calculate approximate pixel position for y value annotation."""
        # Chart area is roughly from top=50 to bottom=55, height ~245px
        # This is an approximation for label positioning
        if max_y <= 0:
            return 150
        ratio = 1 - (y_value / (max_y * 1.1))
        return int(50 + ratio * 245)
    
    def clear(self):
        """Clear the chart."""
        if not self._chart:
            return
        
        self._chart.options['series'] = []
        self._chart.options['graphic'] = [{
            'type': 'text',
            'left': 'center',
            'top': 'middle',
            'style': {
                'text': 'Run analysis to see results',
                'fontSize': 14,
                'fill': '#999'
            }
        }]
        self._chart.update()
