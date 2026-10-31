"""
Failure Assessment Diagram (FAD) chart.

Matches MATLAB kLimit function output:
- BS7910:2015 Option 1 FAD curve
- Crack trajectory (Lr, Kr) over time
- Final state marker

FAD Equation (BS7910:2015):
  Kr = [1 - 0.14*Lr^2] * [0.3 + 0.7*exp(-0.65*Lr^6)]  for Lr <= Lr_max
"""

from typing import Optional, Dict, Any, List
from nicegui import ui
import math
import logging
import numpy as np

logger = logging.getLogger(__name__)


class FADChart:
    """Chart showing FAD curve and crack trajectory."""
    
    @classmethod
    def _calculate_fad_curve(cls, sigma_y: float = 529.0, sigma_u: float = 691.0, E: float = 205000.0) -> List[List[float]]:
        """
        Calculate FAD curve matching MATLAB kLimit.m exactly.
        
        Uses BS7910:2015 Option 1 with sparse 20-point curve.
        """
        # Match MATLAB kLimit.m exactly
        Lr_max = (sigma_y + sigma_u) / 2 / sigma_y
        mu = min(0.6, 0.001 * E / sigma_y)
        N = 0.3 * (1 - sigma_y / sigma_u)
        
        # Y1 at Lr=1
        Y1 = (1 + 0.5 * 1.0**2)**(-0.5) * (0.3 + 0.7 * math.exp(-mu * 1.0**6))
        
        # Region 1: lr1 = linspace(0,1,10)
        lr1 = [i / 9 for i in range(10)]
        y1 = [(1 + 0.5 * lr**2)**(-0.5) * (0.3 + 0.7 * math.exp(-mu * lr**6)) for lr in lr1]
        
        # Region 2: lr2 = linspace(1,Lrmax,10); lr2 = lr2(2:end-1)
        lr2_full = [1.0 + i * (Lr_max - 1.0) / 9 for i in range(10)]
        lr2 = lr2_full[1:-1]  # Remove first and last
        y2 = [Y1 * lr**((N - 1) / (2 * N)) for lr in lr2]
        
        # Region 3: lr3 = linspace(Lrmax, 1.05*Lrmax, 2)
        lr3 = [Lr_max, 1.05 * Lr_max]
        y3 = [0.0, 0.0]
        
        # Combine
        all_lr = lr1 + lr2 + lr3
        all_kr = y1 + y2 + y3
        
        return [[round(lr, 6), round(kr, 6)] for lr, kr in zip(all_lr, all_kr)]

    @classmethod
    def get_fad_curve(cls, sigma_y: float = 529.0, sigma_u: float = 691.0) -> List[List[float]]:
        """Get FAD curve for given material properties."""
        return cls._calculate_fad_curve(sigma_y, sigma_u)
    
    def __init__(self):
        self._chart: Optional[ui.echart] = None
        self._build_ui()
    
    def _build_ui(self):
        """Build initial chart with FAD curve."""
        fad_curve = self.get_fad_curve()
        
        options = {
            'animation': True,
            'title': {
                'text': 'Failure Assessment Diagram (FAD)',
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
                'data': ['FAD Boundary', 'Crack Path', 'Final State'],
                'bottom': -5
            },
            'grid': {
                'left': 60,
                'right': 20,
                'top': 50,
                'bottom': 70
            },
            'xAxis': {
                'type': 'value',
                'name': 'Lr (Load Ratio)',
                'nameLocation': 'center',
                'nameGap': 30,
                'min': 0,
                'max': 1.4,
                'interval': 0.2,
                'axisPointer': {
                    'show': True,
                    'snap': True
                }
            },
            'yAxis': {
                'type': 'value',
                'name': 'Kr (Fracture Ratio)',
                'nameLocation': 'center',
                'nameGap': 40,
                'min': 0,
                'max': 1.2,
                'interval': 0.2,
                'axisPointer': {
                    'show': True,
                    'snap': True
                }
            },
            'series': [
                {
                    'name': 'FAD Boundary',
                    'type': 'line',
                    'data': fad_curve,
                    'smooth': False,
                    'lineStyle': {'color': '#2ca02c', 'width': 2},
                    'itemStyle': {'color': '#2ca02c'},
                    'symbol': 'circle',
                    'symbolSize': 6,
                    'areaStyle': {
                        'color': 'rgba(44, 160, 44, 0.1)',
                        'origin': 'start'
                    }
                }
            ]
        }
        self._chart = ui.echart(options).classes('w-full').style('height: 750px')
    
    def update(
        self,
        fad_curve: Optional[Any] = None,
        result: Optional[Any] = None,
        history: Optional[Dict[str, List]] = None,
    ):
        """
        Update chart with crack trajectory.
        
        Args:
            fad_curve: Optional custom FAD curve (ignored, uses BS7910)
            result: FatigueAnalysis object with final_Lr, final_Kr
            history: Dict with 'Lr' and 'Kr' lists, optionally 'fad_curve_Lr' and 'fad_curve_Kr'
        """
        if not self._chart:
            return
        
        # Use FAD curve from actual calculation if available
        if history and history.get('fad_curve_Lr') and history.get('fad_curve_Kr'):
            fad_data = list(zip(history['fad_curve_Lr'], history['fad_curve_Kr']))
        else:
            # Fallback to default calculation
            fad_data = self.get_fad_curve()
        
        series = [
            {
                'name': 'FAD Boundary',
                'type': 'line',
                'data': fad_data,
                'smooth': False,
                'lineStyle': {'color': '#2ca02c', 'width': 2},
                'itemStyle': {'color': '#2ca02c'},
                'symbol': 'circle',
                'symbolSize': 6,
                'areaStyle': {
                    'color': 'rgba(44, 160, 44, 0.1)',
                    'origin': 'start'
                },
                'z': 1
            }
        ]
        
        # Collect all crack path data (static + dynamic)
        path_data = []
        
        # Static points (from Pm0=444 MPa design load)
        if history and history.get('Lr') and history.get('Kr'):
            for lr, kr in zip(history['Lr'], history['Kr']):
                if lr is not None and kr is not None:
                    path_data.append([float(lr), float(kr)])
        
        # Dynamic points (from histogram stresses)
        if history and history.get('Lr_dyn') and history.get('Kr_dyn'):
            for lr, kr in zip(history['Lr_dyn'], history['Kr_dyn']):
                if lr is not None and kr is not None:
                    path_data.append([float(lr), float(kr)])
        
        if path_data:
            # Smart downsampling: preserve distribution across Lr range
            if len(path_data) > 500:
                arr = np.array(path_data)
                lr_values = arr[:, 0]
                n_bins = 50
                lr_min, lr_max = lr_values.min(), lr_values.max()
                
                if lr_max > lr_min:
                    sampled = []
                    bin_width = (lr_max - lr_min) / n_bins
                    for i in range(n_bins):
                        bin_start = lr_min + i * bin_width
                        bin_end = bin_start + bin_width
                        mask = (lr_values >= bin_start) & (lr_values < bin_end)
                        bin_points = arr[mask]
                        if len(bin_points) > 0:
                            step = max(1, len(bin_points) // 10)
                            sampled.extend(bin_points[::step].tolist())
                    path_data = sampled if sampled else path_data[:500]
                else:
                    path_data = path_data[:500]
            
            # Sort by Lr for proper line rendering with crosshair
            path_data.sort(key=lambda p: p[0])
            
            # Use LINE with symbols for crosshair tooltip to work
            series.append({
                'name': 'Crack Path',
                'type': 'line',
                'data': path_data,
                'symbol': 'rect',
                'symbolSize': 5,
                'lineStyle': {'width': 0},  # Hide connecting lines
                'itemStyle': {'color': '#1f77b4'},
                'z': 2
            })
        
        # Mark final state
        if result:
            final_lr = getattr(result, 'final_Lr', None) or getattr(result, 'final_lr', 0)
            final_kr = getattr(result, 'final_Kr', None) or getattr(result, 'final_kr', 0)
            
            if final_lr and final_kr:
                series.append({
                    'name': 'Final State',
                    'type': 'scatter',
                    'data': [[float(final_lr), float(final_kr)]],
                    'symbol': 'circle',
                    'symbolSize': 14,
                    'itemStyle': {'color': '#d62728'},
                    'z': 3
                })
        
        # Update chart options
        self._chart.options['series'] = series
        self._chart.options['graphic'] = []
        self._chart.update()
        
        logger.debug(f"FAD chart updated with {len(path_data) if path_data else 0} path points")
    
    def clear(self):
        """Clear the chart to show only FAD boundary."""
        if not self._chart:
            return
        
        fad_data = self.get_fad_curve()
        
        self._chart.options['series'] = [
            {
                'name': 'FAD Boundary',
                'type': 'line',
                'data': fad_data,
                'smooth': False,
                'lineStyle': {'color': '#2ca02c', 'width': 2},
                'itemStyle': {'color': '#2ca02c'},
                'symbol': 'circle',
                'symbolSize': 6,
                'areaStyle': {
                    'color': 'rgba(44, 160, 44, 0.1)',
                    'origin': 'start'
                }
            }
        ]
        self._chart.options['graphic'] = [{
            'type': 'text',
            'left': 'center',
            'top': 'middle',
            'style': {
                'text': 'Run analysis to see crack path',
                'fontSize': 14,
                'fill': '#999'
            }
        }]
        self._chart.update()
