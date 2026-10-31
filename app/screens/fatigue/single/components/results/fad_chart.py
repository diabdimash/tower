# # app/screens/fatigue/single/components/results/fad_chart.py
# """FAD (Failure Assessment Diagram) chart component."""

# from nicegui import ui
# from typing import Optional, Dict, Any
# import plotly.graph_objects as go

# from app.services.fatigue.types import CrackGrowthResult, FADCurve


# class FADChart:
#     """Failure Assessment Diagram visualization."""
    
#     def __init__(self):
#         self._fig = None
#         self._plot = None
#         self._build()
    
#     def _build(self):
#         """Build empty chart."""
#         self._fig = go.Figure()
#         self._fig.update_layout(
#             title='Failure Assessment Diagram',
#             xaxis_title='Lr (Load Ratio)',
#             yaxis_title='Kr (Fracture Ratio)',
#             xaxis=dict(range=[0, 1.5]),
#             yaxis=dict(range=[0, 1.2]),
#             margin=dict(l=60, r=20, t=60, b=60),
#             height=400,
#         )
        
#         # FAD curve trace
#         self._fig.add_trace(go.Scatter(
#             x=[], y=[], name='FAD Curve',
#             mode='lines', line=dict(color='black', width=2),
#             fill='tozeroy', fillcolor='rgba(0,255,0,0.1)'
#         ))
        
#         # Trajectory trace
#         self._fig.add_trace(go.Scatter(
#             x=[], y=[], name='Crack Path',
#             mode='lines+markers', line=dict(color='blue'),
#             marker=dict(size=4)
#         ))
        
#         # Final point marker
#         self._fig.add_trace(go.Scatter(
#             x=[], y=[], name='Final State',
#             mode='markers', marker=dict(size=12, color='red', symbol='x')
#         ))
        
#         self._plot = ui.plotly(self._fig).classes('w-full')
    
#     def update(
#         self, 
#         fad_curve: Optional[FADCurve],
#         result: Optional[CrackGrowthResult],
#         history: Optional[Dict[str, Any]] = None
#     ):
#         """Update chart with FAD curve and results."""
#         if fad_curve:
#             self._fig.data[0].x = fad_curve.Lr_values.tolist()
#             self._fig.data[0].y = fad_curve.Kr_values.tolist()
#             self._fig.update_layout(xaxis=dict(range=[0, fad_curve.Lr_max + 0.1]))
        
#         if history:
#             Lr_vals = history.get('Lr_values', [])
#             Kr_vals = history.get('Kr_values', [])
#             self._fig.data[1].x = Lr_vals
#             self._fig.data[1].y = Kr_vals
        
#         if result:
#             self._fig.data[2].x = [result.final_Lr]
#             self._fig.data[2].y = [result.final_Kr]
        
#         self._plot.update()



# # app/screens/fatigue/single/components/results/fad_chart.py
# """Failure Assessment Diagram (FAD) chart."""

# from typing import Optional, Dict, Any, List
# from nicegui import ui
# import plotly.graph_objects as go
# import numpy as np


# class FADChart:
#     """Chart showing FAD curve and crack trajectory."""
    
#     def __init__(self):
#         self._figure: Optional[ui.plotly] = None
#         self._build_ui()
    
#     def _build_ui(self):
#         """Build initial empty chart."""
#         fig = self._create_empty_figure()
#         self._figure = ui.plotly(fig).classes('w-full h-full')
    
#     def _create_empty_figure(self) -> go.Figure:
#         """Create empty placeholder figure."""
#         fig = go.Figure()
        
#         # Draw default FAD curve (BS7910 Option 1)
#         lr_values = np.linspace(0, 1.2, 100)
#         kr_values = self._calculate_fad_curve(lr_values)
        
#         # FAD curve
#         fig.add_trace(go.Scatter(
#             x=lr_values,
#             y=kr_values,
#             mode='lines',
#             name='FAD Curve',
#             line=dict(color='green', width=2),
#             fill='tozeroy',
#             fillcolor='rgba(0, 255, 0, 0.1)'
#         ))
        
#         fig.update_layout(
#             title='Failure Assessment Diagram',
#             xaxis_title='Lr (Load Ratio)',
#             yaxis_title='Kr (Fracture Ratio)',
#             template='plotly_white',
#             xaxis=dict(range=[0, 1.4]),
#             yaxis=dict(range=[0, 1.2]),
#             margin=dict(l=60, r=20, t=60, b=60),
#         )
        
#         fig.add_annotation(
#             text="Run analysis to see crack path",
#             xref="paper", yref="paper",
#             x=0.5, y=0.5, showarrow=False,
#             font=dict(size=14, color="gray")
#         )
        
#         return fig
    
#     def _calculate_fad_curve(self, lr: np.ndarray, lr_max: float = 1.0) -> np.ndarray:
#         """Calculate FAD curve (BS7910 Option 1)."""
#         kr = np.zeros_like(lr)
        
#         for i, l in enumerate(lr):
#             if l <= lr_max:
#                 kr[i] = (1 - 0.14 * l**2) * (0.3 + 0.7 * np.exp(-0.65 * l**6))
#             else:
#                 kr[i] = 0
        
#         return kr
    
#     def update(
#         self,
#         fad_curve: Optional[Any] = None,
#         result: Optional[Any] = None,
#         history: Optional[Dict[str, List]] = None
#     ):
#         """
#         Update chart with FAD curve and crack trajectory.
        
#         Args:
#             fad_curve: FADCurve object with lr_values and kr_values
#             result: CrackGrowthResult with final_Kr and final_Lr
#             history: Dict with 'Kr', 'Lr' lists
#         """
#         fig = go.Figure()
        
#         # Draw FAD curve
#         if fad_curve and hasattr(fad_curve, 'lr_values'):
#             lr_curve = fad_curve.lr_values
#             kr_curve = fad_curve.kr_values
#         else:
#             lr_curve = np.linspace(0, 1.2, 100)
#             kr_curve = self._calculate_fad_curve(lr_curve)
        
#         fig.add_trace(go.Scatter(
#             x=lr_curve,
#             y=kr_curve,
#             mode='lines',
#             name='FAD Curve',
#             line=dict(color='green', width=2),
#             fill='tozeroy',
#             fillcolor='rgba(0, 255, 0, 0.1)'
#         ))
        
#         # Draw crack path from history
#         if history and history.get('Lr') and history.get('Kr'):
#             fig.add_trace(go.Scatter(
#                 x=history['Lr'],
#                 y=history['Kr'],
#                 mode='lines+markers',
#                 name='Crack Path',
#                 line=dict(color='blue', width=1),
#                 marker=dict(size=3)
#             ))
        
#         # Mark final state
#         if result:
#             final_lr = result.final_Lr if hasattr(result, 'final_Lr') else 0
#             final_kr = result.final_Kr if hasattr(result, 'final_Kr') else 0
            
#             fig.add_trace(go.Scatter(
#                 x=[final_lr],
#                 y=[final_kr],
#                 mode='markers',
#                 name='Final State',
#                 marker=dict(size=12, color='red', symbol='x')
#             ))
        
#         fig.update_layout(
#             title='Failure Assessment Diagram',
#             xaxis_title='Lr (Load Ratio)',
#             yaxis_title='Kr (Fracture Ratio)',
#             template='plotly_white',
#             xaxis=dict(range=[0, 1.4]),
#             yaxis=dict(range=[0, 1.2]),
#             margin=dict(l=60, r=20, t=60, b=60),
#             legend=dict(orientation='h', yanchor='bottom', y=1.02),
#         )
        
#         self._figure.update_figure(fig)
    
#     def clear(self):
#         """Clear the chart."""
#         fig = self._create_empty_figure()
#         self._figure.update_figure(fig)



# # app/screens/fatigue/single/components/results/fad_chart.py
# """Failure Assessment Diagram (FAD) chart using ECharts."""

# from typing import Optional, Dict, Any, List
# from nicegui import ui
# import math


# class FADChart:
#     """Chart showing FAD curve and crack trajectory."""
    
#     # Pre-calculated FAD curve (cached at class level)
#     _FAD_CURVE_DATA: List[List[float]] = None
    
#     @classmethod
#     def _get_fad_curve(cls) -> List[List[float]]:
#         """Get cached FAD curve data."""
#         if cls._FAD_CURVE_DATA is None:
#             # Calculate once and cache
#             cls._FAD_CURVE_DATA = []
#             for i in range(61):  # 0 to 1.2 in steps of 0.02
#                 lr = i * 0.02
#                 if lr <= 1.0:
#                     kr = (1 - 0.14 * lr**2) * (0.3 + 0.7 * math.exp(-0.65 * lr**6))
#                 else:
#                     kr = 0
#                 cls._FAD_CURVE_DATA.append([lr, kr])
#         return cls._FAD_CURVE_DATA
    
#     def __init__(self):
#         self._options: dict = {}
#         self._chart: Optional[ui.echart] = None
#         self._has_data: bool = False
#         self._build_ui()
    
#     def _build_ui(self):
#         """Build initial chart with FAD curve."""
#         fad_curve = self._get_fad_curve()
        
#         self._options = {
#             'animation': False,  # Disable animation for performance
#             'title': {'text': 'Failure Assessment Diagram', 'left': 'center'},
#             'tooltip': {'trigger': 'item'},
#             'legend': {'data': ['FAD Curve', 'Crack Path', 'Final State'], 'bottom': 10},
#             'grid': {'left': 60, 'right': 40, 'top': 60, 'bottom': 60},
#             'xAxis': {
#                 'type': 'value', 
#                 'name': 'Lr', 
#                 'nameLocation': 'center', 
#                 'nameGap': 30,
#                 'min': 0,
#                 'max': 1.4
#             },
#             'yAxis': {
#                 'type': 'value', 
#                 'name': 'Kr', 
#                 'nameLocation': 'center', 
#                 'nameGap': 40,
#                 'min': 0,
#                 'max': 1.2
#             },
#             'series': [
#                 {
#                     'name': 'FAD Curve',
#                     'type': 'line',
#                     'data': fad_curve,
#                     'smooth': False,
#                     'lineStyle': {'color': '#2ca02c', 'width': 2},
#                     'itemStyle': {'color': '#2ca02c'},
#                     'symbol': 'none',
#                     'areaStyle': {'color': 'rgba(44, 160, 44, 0.1)'}
#                 }
#             ],
#             'graphic': [{
#                 'type': 'text',
#                 'left': 'center',
#                 'top': 'middle',
#                 'style': {
#                     'text': 'Run analysis to see crack path',
#                     'fontSize': 14,
#                     'fill': '#999'
#                 }
#             }]
#         }
#         self._chart = ui.echart(self._options).classes('w-full').style('height: 400px')
    
#     def update(
#         self,
#         fad_curve: Optional[Any] = None,
#         result: Optional[Any] = None,
#         history: Optional[Dict[str, List]] = None
#     ):
#         """Update chart with crack trajectory."""
#         fad_curve_data = self._get_fad_curve()
        
#         series = [
#             {
#                 'name': 'FAD Curve',
#                 'type': 'line',
#                 'data': fad_curve_data,
#                 'smooth': False,
#                 'lineStyle': {'color': '#2ca02c', 'width': 2},
#                 'itemStyle': {'color': '#2ca02c'},
#                 'symbol': 'none',
#                 'areaStyle': {'color': 'rgba(44, 160, 44, 0.1)'}
#             }
#         ]
        
#         # Add crack path from history
#         if history and history.get('Lr') and history.get('Kr'):
#             lr_data = history['Lr']
#             kr_data = history['Kr']
            
#             # Convert to list
#             if hasattr(lr_data, 'tolist'):
#                 lr_data = lr_data.tolist()
#             if hasattr(kr_data, 'tolist'):
#                 kr_data = kr_data.tolist()
            
#             # Downsample if too many points (for performance)
#             if len(lr_data) > 200:
#                 step = len(lr_data) // 200
#                 lr_data = lr_data[::step]
#                 kr_data = kr_data[::step]
            
#             series.append({
#                 'name': 'Crack Path',
#                 'type': 'line',
#                 'data': [[lr, kr] for lr, kr in zip(lr_data, kr_data)],
#                 'lineStyle': {'color': '#1f77b4', 'width': 2},
#                 'itemStyle': {'color': '#1f77b4'},
#                 'symbol': 'none'
#             })
        
#         # Mark final state
#         if result:
#             final_lr = getattr(result, 'final_Lr', 0) or 0
#             final_kr = getattr(result, 'final_Kr', 0) or 0
            
#             series.append({
#                 'name': 'Final State',
#                 'type': 'scatter',
#                 'data': [[final_lr, final_kr]],
#                 'symbol': 'circle',
#                 'symbolSize': 12,
#                 'itemStyle': {'color': '#d62728'}
#             })
        
#         # Update options in place
#         self._options['series'] = series
#         self._options['graphic'] = []
#         self._has_data = True
#         self._chart.update()
    
#     def clear(self):
#         """Clear the chart."""
#         fad_curve_data = self._get_fad_curve()
#         self._options['series'] = [
#             {
#                 'name': 'FAD Curve',
#                 'type': 'line',
#                 'data': fad_curve_data,
#                 'smooth': False,
#                 'lineStyle': {'color': '#2ca02c', 'width': 2},
#                 'itemStyle': {'color': '#2ca02c'},
#                 'symbol': 'none',
#                 'areaStyle': {'color': 'rgba(44, 160, 44, 0.1)'}
#             }
#         ]
#         self._options['graphic'] = [{
#             'type': 'text',
#             'left': 'center',
#             'top': 'middle',
#             'style': {
#                 'text': 'Run analysis to see crack path',
#                 'fontSize': 14,
#                 'fill': '#999'
#             }
#         }]
#         self._has_data = False
#         self._chart.update()






# # app/screens/fatigue/single/components/results/fad_chart.py
# """
# Failure Assessment Diagram (FAD) chart.

# Matches MATLAB kLimit function output:
# - BS7910:2015 Option 1 FAD curve
# - Crack trajectory (Lr, Kr) over time
# - Final state marker

# FAD Equation (BS7910:2015):
#   Kr = [1 - 0.14*Lr^2] * [0.3 + 0.7*exp(-0.65*Lr^6)]  for Lr <= Lr_max
# """

# from typing import Optional, Dict, Any, List
# from nicegui import ui
# import math
# import logging

# logger = logging.getLogger(__name__)


# class FADChart:
#     """Chart showing FAD curve and crack trajectory."""
    
#     # Pre-calculated FAD curve (BS7910:2015 Option 1)
#     _FAD_CURVE_CACHE: Optional[List[List[float]]] = None
    
#     @classmethod
#     def _calculate_fad_curve(cls, sigma_y: float = 529.0, sigma_u: float = 691.0, E: float = 205000.0) -> List[List[float]]:
#         """
#         Calculate FAD curve matching MATLAB kLimit.m exactly.
        
#         Uses BS7910:2015 Option 1 with sparse 20-point curve.
#         """
#         # Match MATLAB kLimit.m exactly
#         Lr_max = (sigma_y + sigma_u) / 2 / sigma_y
#         mu = min(0.6, 0.001 * E / sigma_y)
#         N = 0.3 * (1 - sigma_y / sigma_u)
        
#         # Y1 at Lr=1
#         Y1 = (1 + 0.5 * 1.0**2)**(-0.5) * (0.3 + 0.7 * math.exp(-mu * 1.0**6))
        
#         # Region 1: lr1 = linspace(0,1,10)
#         lr1 = [i / 9 for i in range(10)]
#         y1 = [(1 + 0.5 * lr**2)**(-0.5) * (0.3 + 0.7 * math.exp(-mu * lr**6)) for lr in lr1]
        
#         # Region 2: lr2 = linspace(1,Lrmax,10); lr2 = lr2(2:end-1)
#         lr2_full = [1.0 + i * (Lr_max - 1.0) / 9 for i in range(10)]
#         lr2 = lr2_full[1:-1]  # Remove first and last
#         y2 = [Y1 * lr**((N - 1) / (2 * N)) for lr in lr2]
        
#         # Region 3: lr3 = linspace(Lrmax, 1.05*Lrmax, 2)
#         lr3 = [Lr_max, 1.05 * Lr_max]
#         y3 = [0.0, 0.0]
        
#         # Combine
#         all_lr = lr1 + lr2 + lr3
#         all_kr = y1 + y2 + y3
        
#         return [[round(lr, 6), round(kr, 6)] for lr, kr in zip(all_lr, all_kr)]

#     @classmethod
#     def get_fad_curve(cls, sigma_y: float = 529.0, sigma_u: float = 691.0) -> List[List[float]]:
#         """Get FAD curve for given material properties."""
#         # Don't cache - allow different materials
#         return cls._calculate_fad_curve(sigma_y, sigma_u)
    
#     # @classmethod
#     # def get_fad_curve(cls, lr_max: float = 1.2) -> List[List[float]]:
#     #     """Get FAD curve, using cache if available."""
#     #     if cls._FAD_CURVE_CACHE is None:
#     #         cls._FAD_CURVE_CACHE = cls._calculate_fad_curve(lr_max)
#     #     return cls._FAD_CURVE_CACHE
    
#     def __init__(self):
#         self._chart: Optional[ui.echart] = None
#         self._build_ui()
    
#     def _build_ui(self):
#         """Build initial chart with FAD curve."""
#         fad_curve = self.get_fad_curve()
        
#         options = {
#             'animation': False,
#             'title': {
#                 'text': 'Failure Assessment Diagram (FAD)',
#                 'left': 'center',
#                 'textStyle': {'fontSize': 14}
#             },
#             'tooltip': {
#                 'trigger': 'item',
#                 'formatter': self._tooltip_formatter()
#             },
#             'legend': {
#                 'data': ['FAD Boundary', 'Crack Path', 'Final State'],
#                 'bottom': 5
#             },
#             'grid': {
#                 'left': 60,
#                 'right': 20,
#                 'top': 50,
#                 'bottom': 55
#             },
#             'xAxis': {
#                 'type': 'value',
#                 'name': 'Lr (Load Ratio)',
#                 'nameLocation': 'center',
#                 'nameGap': 30,
#                 'min': 0,
#                 'max': 1.4,
#                 'interval': 0.2
#             },
#             'yAxis': {
#                 'type': 'value',
#                 'name': 'Kr (Fracture Ratio)',
#                 'nameLocation': 'center',
#                 'nameGap': 40,
#                 'min': 0,
#                 'max': 1.2,
#                 'interval': 0.2
#             },
#             'series': [
#                 {
#                     'name': 'FAD Boundary',
#                     'type': 'line',
#                     'data': fad_curve,
#                     'smooth': False,
#                     'lineStyle': {'color': '#2ca02c', 'width': 2},
#                     'itemStyle': {'color': '#2ca02c'},
#                     'symbol': 'none',
#                     'areaStyle': {
#                         'color': 'rgba(44, 160, 44, 0.1)',
#                         'origin': 'start'
#                     },
#                     'emphasis': {'disabled': True}
#                 }
#             ]
#         }
#         self._chart = ui.echart(options).classes('w-full').style('height: 350px')
    
#     def _tooltip_formatter(self) -> str:
#         """JavaScript formatter for tooltip."""
#         return '''function(params) {
#             if (params.seriesName === 'FAD Boundary') {
#                 return 'FAD Boundary<br/>Lr: ' + params.value[0].toFixed(3) + '<br/>Kr: ' + params.value[1].toFixed(3);
#             } else if (params.seriesName === 'Final State') {
#                 return 'Final State<br/>Lr: ' + params.value[0].toFixed(3) + '<br/>Kr: ' + params.value[1].toFixed(3);
#             } else {
#                 return 'Crack Path<br/>Lr: ' + params.value[0].toFixed(3) + '<br/>Kr: ' + params.value[1].toFixed(3);
#             }
#         }'''
    
#     def update(
#         self,
#         fad_curve: Optional[Any] = None,
#         result: Optional[Any] = None,
#         history: Optional[Dict[str, List]] = None,
#     ):
#         """
#         Update chart with crack trajectory.
        
#         Args:
#             fad_curve: Optional custom FAD curve (ignored, uses BS7910)
#             result: FatigueAnalysis object with final_Lr, final_Kr
#             history: Dict with 'Lr' and 'Kr' lists
#         """
#         if not self._chart:
#             return
        
#         # Use FAD curve from actual calculation if available
#         if history and history.get('fad_curve_Lr') and history.get('fad_curve_Kr'):
#             fad_data = list(zip(history['fad_curve_Lr'], history['fad_curve_Kr']))
#         else:
#             # Fallback to default calculation
#             fad_data = self.get_fad_curve()
        
#         series = [
#             {
#                 'name': 'FAD Boundary',
#                 'type': 'line',
#                 'data': fad_data,
#                 'smooth': False,
#                 'lineStyle': {'color': '#2ca02c', 'width': 2},
#                 'itemStyle': {'color': '#2ca02c'},
#                 'symbol': 'none',
#                 'areaStyle': {
#                     'color': 'rgba(44, 160, 44, 0.1)',
#                     'origin': 'start'
#                 },
#                 'emphasis': {'disabled': True},
#                 'z': 1
#             }
#         ]
        
#         # Add crack path from history
#         if history and history.get('Lr') and history.get('Kr'):
#             lr_data = history['Lr']
#             kr_data = history['Kr']
            
#             # Build path data
#             path_data = []
#             for lr, kr in zip(lr_data, kr_data):
#                 # Filter out invalid points
#                 if lr is not None and kr is not None:
#                     path_data.append([float(lr), float(kr)])
            
#             # Downsample if too many points
#             if len(path_data) > 500:
#                 step = len(path_data) // 500
#                 path_data = path_data[::step]
#                 # Always include last point
#                 last_lr = float(lr_data[-1]) if lr_data else 0
#                 last_kr = float(kr_data[-1]) if kr_data else 0
#                 if path_data[-1] != [last_lr, last_kr]:
#                     path_data.append([last_lr, last_kr])
            
#             if path_data:
#                 series.append({
#                     'name': 'Crack Path',
#                     'type': 'line',
#                     'data': path_data,
#                     'smooth': False,
#                     'lineStyle': {'color': '#1f77b4', 'width': 2},
#                     'itemStyle': {'color': '#1f77b4'},
#                     'symbol': 'none',
#                     'emphasis': {'disabled': True},
#                     'z': 2
#                 })
        
#         # Mark final state
#         if result:
#             final_lr = getattr(result, 'final_Lr', None) or getattr(result, 'final_lr', 0)
#             final_kr = getattr(result, 'final_Kr', None) or getattr(result, 'final_kr', 0)
            
#             if final_lr and final_kr:
#                 series.append({
#                     'name': 'Final State',
#                     'type': 'scatter',
#                     'data': [[float(final_lr), float(final_kr)]],
#                     'symbol': 'circle',
#                     'symbolSize': 12,
#                     'itemStyle': {'color': '#d62728'},
#                     'z': 3
#                 })
        
#         # Update chart
#         self._chart.options['series'] = series
#         self._chart.options['graphic'] = []  # Remove placeholder
#         self._chart.update()
        
#         logger.debug(f"FAD chart updated")
    
#     def clear(self):
#         """Clear the chart to show only FAD boundary."""
#         if not self._chart:
#             return
        
#         fad_data = self.get_fad_curve()
        
#         self._chart.options['series'] = [
#             {
#                 'name': 'FAD Boundary',
#                 'type': 'line',
#                 'data': fad_data,
#                 'smooth': False,
#                 'lineStyle': {'color': '#2ca02c', 'width': 2},
#                 'itemStyle': {'color': '#2ca02c'},
#                 'symbol': 'none',
#                 'areaStyle': {
#                     'color': 'rgba(44, 160, 44, 0.1)',
#                     'origin': 'start'
#                 }
#             }
#         ]
#         self._chart.options['graphic'] = [{
#             'type': 'text',
#             'left': 'center',
#             'top': 'middle',
#             'style': {
#                 'text': 'Run analysis to see crack path',
#                 'fontSize': 14,
#                 'fill': '#999'
#             }
#         }]
#         self._chart.update()












# """
# Failure Assessment Diagram (FAD) chart.

# Matches MATLAB kLimit function output:
# - BS7910:2015 Option 1 FAD curve
# - Crack trajectory (Lr, Kr) over time
# - Final state marker

# FAD Equation (BS7910:2015):
#   Kr = [1 - 0.14*Lr^2] * [0.3 + 0.7*exp(-0.65*Lr^6)]  for Lr <= Lr_max
# """

# from typing import Optional, Dict, Any, List
# from nicegui import ui
# import math
# import logging
# import numpy as np

# logger = logging.getLogger(__name__)


# class FADChart:
#     """Chart showing FAD curve and crack trajectory."""
    
#     @classmethod
#     def _calculate_fad_curve(cls, sigma_y: float = 529.0, sigma_u: float = 691.0, E: float = 205000.0) -> List[List[float]]:
#         """
#         Calculate FAD curve matching MATLAB kLimit.m exactly.
        
#         Uses BS7910:2015 Option 1 with sparse 20-point curve.
#         """
#         # Match MATLAB kLimit.m exactly
#         Lr_max = (sigma_y + sigma_u) / 2 / sigma_y
#         mu = min(0.6, 0.001 * E / sigma_y)
#         N = 0.3 * (1 - sigma_y / sigma_u)
        
#         # Y1 at Lr=1
#         Y1 = (1 + 0.5 * 1.0**2)**(-0.5) * (0.3 + 0.7 * math.exp(-mu * 1.0**6))
        
#         # Region 1: lr1 = linspace(0,1,10)
#         lr1 = [i / 9 for i in range(10)]
#         y1 = [(1 + 0.5 * lr**2)**(-0.5) * (0.3 + 0.7 * math.exp(-mu * lr**6)) for lr in lr1]
        
#         # Region 2: lr2 = linspace(1,Lrmax,10); lr2 = lr2(2:end-1)
#         lr2_full = [1.0 + i * (Lr_max - 1.0) / 9 for i in range(10)]
#         lr2 = lr2_full[1:-1]  # Remove first and last
#         y2 = [Y1 * lr**((N - 1) / (2 * N)) for lr in lr2]
        
#         # Region 3: lr3 = linspace(Lrmax, 1.05*Lrmax, 2)
#         lr3 = [Lr_max, 1.05 * Lr_max]
#         y3 = [0.0, 0.0]
        
#         # Combine
#         all_lr = lr1 + lr2 + lr3
#         all_kr = y1 + y2 + y3
        
#         return [[round(lr, 6), round(kr, 6)] for lr, kr in zip(all_lr, all_kr)]

#     @classmethod
#     def get_fad_curve(cls, sigma_y: float = 529.0, sigma_u: float = 691.0) -> List[List[float]]:
#         """Get FAD curve for given material properties."""
#         return cls._calculate_fad_curve(sigma_y, sigma_u)
    
#     def __init__(self):
#         self._chart: Optional[ui.echart] = None
#         self._build_ui()
    
#     def _build_ui(self):
#         """Build initial chart with FAD curve."""
#         fad_curve = self.get_fad_curve()
        
#         options = {
#             'animation': True,
#             'title': {
#                 'text': 'Failure Assessment Diagram (FAD)',
#                 'left': 'center',
#                 'textStyle': {'fontSize': 14}
#             },
#             'tooltip': {
#                 'trigger': 'axis',
#                 'axisPointer': {
#                     'type': 'cross'
#                 }
#             },
#             'legend': {
#                 'data': ['FAD Boundary', 'Crack Path', 'Final State'],
#                 'bottom': -5
#             },
#             'grid': {
#                 'left': 60,
#                 'right': 20,
#                 'top': 50,
#                 'bottom': 55
#             },
#             'xAxis': {
#                 'type': 'value',
#                 'name': 'Lr (Load Ratio)',
#                 'nameLocation': 'center',
#                 'nameGap': 30,
#                 'min': 0,
#                 'max': 1.4,
#                 'interval': 0.2
#             },
#             'yAxis': {
#                 'type': 'value',
#                 'name': 'Kr (Fracture Ratio)',
#                 'nameLocation': 'center',
#                 'nameGap': 40,
#                 'min': 0,
#                 'max': 1.2,
#                 'interval': 0.2
#             },
#             'series': [
#                 {
#                     'name': 'FAD Boundary',
#                     'type': 'line',
#                     'data': fad_curve,
#                     'smooth': False,
#                     'lineStyle': {'color': '#2ca02c', 'width': 2},
#                     'itemStyle': {'color': '#2ca02c'},
#                     'symbol': 'none',
#                     'areaStyle': {
#                         'color': 'rgba(44, 160, 44, 0.1)',
#                         'origin': 'start'
#                     },
#                     'emphasis': {'disabled': True}
#                 }
#             ]
#         }
#         self._chart = ui.echart(options).classes('w-full').style('height: 350px')
    
#     def update(
#         self,
#         fad_curve: Optional[Any] = None,
#         result: Optional[Any] = None,
#         history: Optional[Dict[str, List]] = None,
#     ):
#         """
#         Update chart with crack trajectory.
        
#         Args:
#             fad_curve: Optional custom FAD curve (ignored, uses BS7910)
#             result: FatigueAnalysis object with final_Lr, final_Kr
#             history: Dict with 'Lr' and 'Kr' lists, optionally 'fad_curve_Lr' and 'fad_curve_Kr'
#         """
#         # if history:
#         #     logger.warning(f"FAD CHART DEBUG:")
#         #     logger.warning(f"  Lr count: {len(history.get('Lr', []))}")
#         #     logger.warning(f"  Kr count: {len(history.get('Kr', []))}")
#         #     logger.warning(f"  Lr_dyn count: {len(history.get('Lr_dyn', []))}")
#         #     logger.warning(f"  Kr_dyn count: {len(history.get('Kr_dyn', []))}")
#         #     if history.get('Lr_dyn'):
#         #         logger.warning(f"  Lr_dyn first 3: {history['Lr_dyn'][:3]}")
#         #         logger.warning(f"  Kr_dyn first 3: {history['Kr_dyn'][:3]}")
#         # else:
#         #     logger.warning(f"FAD CHART DEBUG: history is None or empty")

#         if not self._chart:
#             return
        
#         # Use FAD curve from actual calculation if available
#         if history and history.get('fad_curve_Lr') and history.get('fad_curve_Kr'):
#             fad_data = list(zip(history['fad_curve_Lr'], history['fad_curve_Kr']))
#         else:
#             # Fallback to default calculation
#             # fad_data = self.get_fad_curve()
#             logger.warning("FAD CHART DEBUG: Using default FAD curve")
        
#         series = [
#             {
#                 'name': 'FAD Boundary',
#                 'type': 'line',
#                 'data': fad_data,
#                 'smooth': False,
#                 'lineStyle': {'color': '#2ca02c', 'width': 2},
#                 'itemStyle': {'color': '#2ca02c'},
#                 'symbol': 'none',
#                 'areaStyle': {
#                     'color': 'rgba(44, 160, 44, 0.1)',
#                     'origin': 'start'
#                 },
#                 'emphasis': {'disabled': True},
#                 'z': 1
#             }
#         ]
        
#         # Add crack path from history - USE SCATTER (matches MATLAB)
#         # Add crack path from history - USE SCATTER (matches MATLAB)
#         # MATLAB plots BOTH static (Lr > 1.0) and dynamic (Lr < 0.2) points
#         path_data = []
        
#         # Static points (from Pm0=444 MPa design load) - shows approach to FAD boundary
#         if history and history.get('Lr') and history.get('Kr'):
#             for lr, kr in zip(history['Lr'], history['Kr']):
#                 if lr is not None and kr is not None:
#                     path_data.append([float(lr), float(kr)])
        
#         # Dynamic points (from histogram stresses) - shows operational load range
#         if history and history.get('Lr_dyn') and history.get('Kr_dyn'):
#             for lr, kr in zip(history['Lr_dyn'], history['Kr_dyn']):
#                 if lr is not None and kr is not None:
#                     path_data.append([float(lr), float(kr)])
        
#         if path_data:
#                 # Smart downsampling: preserve distribution across Lr range
#                 if len(path_data) > 500:
#                     arr = np.array(path_data)
                    
#                     # Bin by Lr value to preserve distribution
#                     lr_values = arr[:, 0]
#                     n_bins = 50  # 50 Lr bins × ~10 points each = 500
#                     lr_min, lr_max = lr_values.min(), lr_values.max()
                    
#                     if lr_max > lr_min:
#                         sampled = []
#                         bin_width = (lr_max - lr_min) / n_bins
#                         for i in range(n_bins):
#                             bin_start = lr_min + i * bin_width
#                             bin_end = bin_start + bin_width
#                             mask = (lr_values >= bin_start) & (lr_values < bin_end)
#                             bin_points = arr[mask]
#                             if len(bin_points) > 0:
#                                 # Take up to 10 evenly spaced points from each bin
#                                 step = max(1, len(bin_points) // 10)
#                                 sampled.extend(bin_points[::step].tolist())
#                         path_data = sampled if sampled else path_data[:500]
#                     else:
#                         path_data = path_data[:500]
                
#                 # Use SCATTER instead of line (matches MATLAB red squares)
#                 series.append({
#                     'name': 'Crack Path',
#                     'type': 'scatter',
#                     'data': path_data,
#                     'symbol': 'rect',  # Square markers like MATLAB
#                     'symbolSize': 6,
#                     'itemStyle': {'color': '#1f77b4'},
#                     'emphasis': {'scale': 1.5},
#                     'z': 2
#                 })
        
#         # Mark final state
#         if result:
#             final_lr = getattr(result, 'final_Lr', None) or getattr(result, 'final_lr', 0)
#             final_kr = getattr(result, 'final_Kr', None) or getattr(result, 'final_kr', 0)
            
#             if final_lr and final_kr:
#                 series.append({
#                     'name': 'Final State',
#                     'type': 'scatter',
#                     'data': [[float(final_lr), float(final_kr)]],
#                     'symbol': 'circle',
#                     'symbolSize': 14,
#                     'itemStyle': {'color': '#d62728'},
#                     'z': 3
#                 })
        
#         # Update chart
#         self._chart.options['series'] = series
#         self._chart.options['graphic'] = []  # Remove placeholder
#         self._chart.update()
        
#         logger.debug(f"FAD chart updated with {len(path_data) if history else 0} path points")
    
#     def clear(self):
#         """Clear the chart to show only FAD boundary."""
#         if not self._chart:
#             return
        
#         fad_data = self.get_fad_curve()
        
#         self._chart.options['series'] = [
#             {
#                 'name': 'FAD Boundary',
#                 'type': 'line',
#                 'data': fad_data,
#                 'smooth': False,
#                 'lineStyle': {'color': '#2ca02c', 'width': 2},
#                 'itemStyle': {'color': '#2ca02c'},
#                 'symbol': 'none',
#                 'areaStyle': {
#                     'color': 'rgba(44, 160, 44, 0.1)',
#                     'origin': 'start'
#                 }
#             }
#         ]
#         self._chart.options['graphic'] = [{
#             'type': 'text',
#             'left': 'center',
#             'top': 'middle',
#             'style': {
#                 'text': 'Run analysis to see crack path',
#                 'fontSize': 14,
#                 'fill': '#999'
#             }
#         }]
#         self._chart.update()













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








