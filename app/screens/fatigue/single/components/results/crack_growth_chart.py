# # app/screens/fatigue/single/components/results/crack_growth_chart.py
# """Crack growth chart component using Plotly."""

# from nicegui import ui
# from typing import Optional, Dict, Any
# import plotly.graph_objects as go

# from app.services.fatigue.types import CrackGrowthResult


# class CrackGrowthChart:
#     """Crack growth visualization (a and 2c vs time)."""
    
#     def __init__(self):
#         self._fig = None
#         self._plot = None
#         self._build()
    
#     def _build(self):
#         """Build empty chart."""
#         self._fig = go.Figure()
#         self._fig.update_layout(
#             title='Crack Growth History',
#             xaxis_title='Years',
#             yaxis_title='Crack Dimension (mm)',
#             legend=dict(orientation='h', yanchor='bottom', y=1.02),
#             margin=dict(l=60, r=20, t=60, b=60),
#             height=400,
#         )
        
#         # Empty traces
#         self._fig.add_trace(go.Scatter(x=[], y=[], name='Depth (a)', mode='lines', line=dict(color='blue')))
#         self._fig.add_trace(go.Scatter(x=[], y=[], name='Length (2c)', mode='lines', line=dict(color='red')))
        
#         self._plot = ui.plotly(self._fig).classes('w-full')
    
#     def update(self, result: Optional[CrackGrowthResult], history: Optional[Dict[str, Any]] = None):
#         """Update chart with results."""
#         if result is None or history is None:
#             return
        
#         years = history.get('years', [])
#         depths = history.get('depths', [])
#         lengths = history.get('lengths', [])
        
#         self._fig.data[0].x = years
#         self._fig.data[0].y = depths
#         self._fig.data[1].x = years
#         self._fig.data[1].y = lengths
        
#         # Add failure marker
#         if len(years) > 0:
#             self._fig.update_layout(
#                 shapes=[dict(
#                     type='line',
#                     x0=years[-1], x1=years[-1],
#                     y0=0, y1=max(max(depths, default=1), max(lengths, default=1)),
#                     line=dict(color='red', dash='dash'),
#                 )]
#             )
        
#         self._plot.update()


# # app/screens/fatigue/single/components/results/crack_growth_chart.py
# """Crack growth visualization chart."""

# from typing import Optional, Dict, Any, List
# from nicegui import ui
# import plotly.graph_objects as go


# class CrackGrowthChart:
#     """Chart showing crack depth and length vs time."""
    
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
#         fig.update_layout(
#             title='Crack Growth vs Time',
#             xaxis_title='Time (years)',
#             yaxis_title='Crack Size (mm)',
#             template='plotly_white',
#             legend=dict(orientation='h', yanchor='bottom', y=1.02),
#             margin=dict(l=60, r=20, t=60, b=60),
#         )
#         fig.add_annotation(
#             text="Run analysis to see results",
#             xref="paper", yref="paper",
#             x=0.5, y=0.5, showarrow=False,
#             font=dict(size=16, color="gray")
#         )
#         return fig
    
#     def update(self, result: Optional[Any] = None, history: Optional[Dict[str, List]] = None):
#         """
#         Update chart with analysis results.
        
#         Args:
#             result: CrackGrowthResult object
#             history: Dict with 'years', 'a_mm', 'two_c_mm' lists
#         """
#         if history is None or not history.get('years'):
#             return
        
#         years = history.get('years', [])
#         a_mm = history.get('a_mm', [])
#         two_c_mm = history.get('two_c_mm', [])
        
#         fig = go.Figure()
        
#         # Crack depth trace
#         fig.add_trace(go.Scatter(
#             x=years,
#             y=a_mm,
#             mode='lines',
#             name='Depth (a)',
#             line=dict(color='blue', width=2)
#         ))
        
#         # Crack length trace
#         fig.add_trace(go.Scatter(
#             x=years,
#             y=two_c_mm,
#             mode='lines',
#             name='Length (2c)',
#             line=dict(color='red', width=2)
#         ))
        
#         # Add failure marker if we have a result
#         if result and years:
#             final_year = years[-1]
#             fig.add_vline(
#                 x=final_year,
#                 line_dash="dash",
#                 line_color="gray",
#                 annotation_text=f"Failure: {final_year:.1f} yrs"
#             )
        
#         fig.update_layout(
#             title='Crack Growth vs Time',
#             xaxis_title='Time (years)',
#             yaxis_title='Crack Size (mm)',
#             template='plotly_white',
#             legend=dict(orientation='h', yanchor='bottom', y=1.02),
#             margin=dict(l=60, r=20, t=60, b=60),
#             hovermode='x unified'
#         )
        
#         self._figure.update_figure(fig)
    
#     def clear(self):
#         """Clear the chart."""
#         fig = self._create_empty_figure()
#         self._figure.update_figure(fig)


# # app/screens/fatigue/single/components/results/crack_growth_chart.py
# """Crack growth visualization chart using ECharts."""

# from typing import Optional, Dict, Any, List
# from nicegui import ui


# class CrackGrowthChart:
#     """Chart showing crack depth and length vs time."""
    
#     def __init__(self):
#         self._options: dict = {}
#         self._chart: Optional[ui.echart] = None
#         self._build_ui()
    
#     def _build_ui(self):
#         """Build initial empty chart."""
#         self._options = self._create_empty_options()
#         self._chart = ui.echart(self._options).classes('w-full').style('height: 400px')
    
#     def _create_empty_options(self) -> dict:
#         """Create empty placeholder options."""
#         return {
#             'title': {'text': 'Crack Growth vs Time', 'left': 'center'},
#             'tooltip': {'trigger': 'axis'},
#             'legend': {'data': ['Depth (a)', 'Length (2c)'], 'bottom': 10},
#             'grid': {'left': 60, 'right': 40, 'top': 60, 'bottom': 60},
#             'xAxis': {'type': 'value', 'name': 'Time (years)', 'nameLocation': 'center', 'nameGap': 30},
#             'yAxis': {'type': 'value', 'name': 'Crack Size (mm)', 'nameLocation': 'center', 'nameGap': 40},
#             'series': [],
#             'graphic': [{
#                 'type': 'text',
#                 'left': 'center',
#                 'top': 'middle',
#                 'style': {
#                     'text': 'Run analysis to see results',
#                     'fontSize': 16,
#                     'fill': '#999'
#                 }
#             }]
#         }
    
#     def update(self, result: Optional[Any] = None, history: Optional[Dict[str, List]] = None):
#         """Update chart with analysis results."""
#         if history is None or not history.get('years'):
#             return
        
#         years = list(history.get('years', []))
#         a_mm = list(history.get('a_mm', []))
#         two_c_mm = list(history.get('two_c_mm', []))
        
#         # Convert numpy arrays to lists if needed
#         if hasattr(years, 'tolist'):
#             years = years.tolist()
#         if hasattr(a_mm, 'tolist'):
#             a_mm = a_mm.tolist()
#         if hasattr(two_c_mm, 'tolist'):
#             two_c_mm = two_c_mm.tolist()
        
#         series = [
#             {
#                 'name': 'Depth (a)',
#                 'type': 'line',
#                 'data': [[y, a] for y, a in zip(years, a_mm)],
#                 'smooth': True,
#                 'lineStyle': {'color': '#1f77b4', 'width': 2},
#                 'itemStyle': {'color': '#1f77b4'},
#                 'symbol': 'none'
#             },
#             {
#                 'name': 'Length (2c)',
#                 'type': 'line',
#                 'data': [[y, c] for y, c in zip(years, two_c_mm)],
#                 'smooth': True,
#                 'lineStyle': {'color': '#d62728', 'width': 2},
#                 'itemStyle': {'color': '#d62728'},
#                 'symbol': 'none'
#             }
#         ]
        
#         # Add failure marker
#         if result and years:
#             final_year = years[-1] if years else 0
#             series.append({
#                 'type': 'line',
#                 'markLine': {
#                     'silent': True,
#                     'data': [{'xAxis': final_year}],
#                     'label': {'formatter': f'Life: {final_year:.1f} yrs'},
#                     'lineStyle': {'type': 'dashed', 'color': '#666'}
#                 }
#             })
        
#         # Update options in place
#         self._options['series'] = series
#         self._options['graphic'] = []
#         self._chart.update()
    
#     def clear(self):
#         """Clear the chart."""
#         self._options['series'] = []
#         self._options['graphic'] = [{
#             'type': 'text',
#             'left': 'center',
#             'top': 'middle',
#             'style': {
#                 'text': 'Run analysis to see results',
#                 'fontSize': 16,
#                 'fill': '#999'
#             }
#         }]
#         self._chart.update()





# # app/screens/fatigue/single/components/results/crack_growth_chart.py
# """
# Crack growth visualization chart.

# Matches MATLAB fCrackGrow6 output:
# - X-axis: Time (years) 
# - Y-axis: Crack dimensions (mm)
# - Two series: Depth (a) and Length (2c)
# """

# from typing import Optional, Dict, Any, List
# from nicegui import ui
# import logging

# logger = logging.getLogger(__name__)


# class CrackGrowthChart:
#     """Chart showing crack depth and length vs time."""
    
#     def __init__(self):
#         self._chart: Optional[ui.echart] = None
#         self._build_ui()
    
#     def _build_ui(self):
#         """Build initial empty chart."""
#         options = {
#             'animation': False,  # Disable for performance
#             'title': {
#                 'text': 'Crack Growth vs Time',
#                 'left': 'center',
#                 'textStyle': {'fontSize': 14}
#             },
#             'tooltip': {
#                 'trigger': 'axis',
#                 'formatter': self._tooltip_formatter()
#             },
#             'legend': {
#                 'data': ['Depth a (mm)', 'Length 2c (mm)'],
#                 'bottom': 5
#             },
#             'grid': {
#                 'left': 65,
#                 'right': 20,
#                 'top': 50,
#                 'bottom': 55
#             },
#             'xAxis': {
#                 'type': 'value',
#                 'name': 'Time (years)',
#                 'nameLocation': 'center',
#                 'nameGap': 30,
#                 'min': 0,
#                 'axisLabel': {'formatter': '{value}'}
#             },
#             'yAxis': {
#                 'type': 'value',
#                 'name': 'Crack Size (mm)',
#                 'nameLocation': 'center',
#                 'nameGap': 45,
#                 'min': 0,
#                 'axisLabel': {'formatter': '{value}'}
#             },
#             'series': []
#         }
#         self._chart = ui.echart(options).classes('w-full').style('height: 350px')
    
#     def _tooltip_formatter(self) -> str:
#         """JavaScript formatter for tooltip."""
#         return '''function(params) {
#             let result = 'Year: ' + params[0].value[0].toFixed(1) + '<br/>';
#             params.forEach(function(item) {
#                 result += item.marker + ' ' + item.seriesName + ': ' + item.value[1].toFixed(3) + ' mm<br/>';
#             });
#             return result;
#         }'''
    
#     def update(self, result: Optional[Any] = None, history: Optional[Dict[str, List]] = None):
#         """
#         Update chart with analysis results.
        
#         Args:
#             result: FatigueAnalysis object
#             history: Dict with 'years', 'a_mm', 'two_c_mm' lists
#         """
#         if not self._chart:
#             return
        
#         if history is None or not history.get('years'):
#             self.clear()
#             return
        
#         years = history.get('years', [])
#         a_mm = history.get('a_mm', [])
#         two_c_mm = history.get('two_c_mm', [])
        
#         if not years or not a_mm:
#             self.clear()
#             return
        
#         # Build series data
#         depth_data = [[float(y), float(a)] for y, a in zip(years, a_mm)]
#         length_data = [[float(y), float(c)] for y, c in zip(years, two_c_mm)] if two_c_mm else []
        
#         series = [
#             {
#                 'name': 'Depth a (mm)',
#                 'type': 'line',
#                 'data': depth_data,
#                 'smooth': False,
#                 'lineStyle': {'color': '#1f77b4', 'width': 2},
#                 'itemStyle': {'color': '#1f77b4'},
#                 'symbol': 'none',
#                 'emphasis': {'disabled': True}
#             }
#         ]
        
#         if length_data:
#             series.append({
#                 'name': 'Length 2c (mm)',
#                 'type': 'line',
#                 'data': length_data,
#                 'smooth': False,
#                 'lineStyle': {'color': '#d62728', 'width': 2},
#                 'itemStyle': {'color': '#d62728'},
#                 'symbol': 'none',
#                 'emphasis': {'disabled': True}
#             })
        
#         # Add failure marker line
#         if result and years:
#             final_year = float(years[-1])
#             life_text = f'Life: {final_year:.1f} yrs'
#             series.append({
#                 'name': 'Failure',
#                 'type': 'line',
#                 'data': [],
#                 'markLine': {
#                     'silent': True,
#                     'symbol': 'none',
#                     'data': [{'xAxis': final_year}],
#                     'label': {
#                         'formatter': life_text,
#                         'position': 'end'
#                     },
#                     'lineStyle': {'type': 'dashed', 'color': '#666', 'width': 1}
#                 }
#             })
        
#         # Update chart
#         self._chart.options['series'] = series
#         self._chart.options['graphic'] = []  # Remove placeholder
#         self._chart.update()
        
#         logger.debug(f"Crack growth chart updated: {len(years)} points")
    
#     def clear(self):
#         """Clear the chart to empty state."""
#         if not self._chart:
#             return
        
#         self._chart.options['series'] = []
#         self._chart.options['graphic'] = [{
#             'type': 'text',
#             'left': 'center',
#             'top': 'middle',
#             'style': {
#                 'text': 'Run analysis to see results',
#                 'fontSize': 14,
#                 'fill': '#999'
#             }
#         }]
#         self._chart.update()




# # app/screens/fatigue/single/components/results/crack_growth_chart.py
# """
# Crack growth visualization chart.

# Matches MATLAB fCrackGrow6 output:
# - X-axis: Time (years) 
# - Y-axis: Crack dimensions (mm)
# - Two series: Depth (a) and Length (2c)
# """

# from typing import Optional, Dict, Any, List
# from nicegui import ui
# import logging

# logger = logging.getLogger(__name__)


# class CrackGrowthChart:
#     """Chart showing crack depth and length vs time."""
    
#     def __init__(self):
#         self._chart: Optional[ui.echart] = None
#         self._build_ui()
    
#     def _build_ui(self):
#         """Build initial empty chart."""
#         options = {
#             'animation': True,  # Disable for performance
#             'title': {
#                 'text': 'Crack Growth vs Time',
#                 'left': 'center',
#                 'textStyle': {'fontSize': 14}
#             },
#             'tooltip': {
#                 'show': True,
#                 'trigger': 'axis',
#                 'axisPointer': {
#                     'type': 'cross',
#                     'snap': True,
#                     'label': {
#                         'show': True,
#                         'backgroundColor': '#555'
#                     }
#                 }
#             },
#             'legend': {
#                 'data': ['Depth a (mm)', 'Length 2c (mm)'],
#                 'bottom': 5
#             },
#             'grid': {
#                 'left': 65,
#                 'right': 20,
#                 'top': 50,
#                 'bottom': 55
#             },
#             'xAxis': {
#                 'type': 'value',
#                 'name': 'Time (years)',
#                 'nameLocation': 'center',
#                 'nameGap': 30,
#                 'min': 0,
#                 'axisLabel': {'formatter': '{value}'},
#                 'axisPointer': {
#                     'show': True,
#                     'snap': True
#                 }
#             },
#             'yAxis': {
#                 'type': 'value',
#                 'name': 'Crack Size (mm)',
#                 'nameLocation': 'center',
#                 'nameGap': 45,
#                 'min': 0,
#                 'axisLabel': {'formatter': '{value}'},
#                 'axisPointer': {
#                     'show': True,
#                     'snap': True
#                 }
#             },
#             'series': []
#         }
#         self._chart = ui.echart(options).classes('w-full').style('height: 350px')
    
#     def update(self, result: Optional[Any] = None, history: Optional[Dict[str, List]] = None):
#         """
#         Update chart with analysis results.
        
#         Args:
#             result: FatigueAnalysis object
#             history: Dict with 'years', 'a_mm', 'two_c_mm' lists
#         """
#         if not self._chart:
#             return
        
#         if history is None or not history.get('years'):
#             self.clear()
#             return
        
#         years = history.get('years', [])
#         a_mm = history.get('a_mm', [])
#         two_c_mm = history.get('two_c_mm', [])
        
#         if not years or not a_mm:
#             self.clear()
#             return
        
#         # Build series data
#         depth_data = [[float(y), float(a)] for y, a in zip(years, a_mm)]
#         length_data = [[float(y), float(c)] for y, c in zip(years, two_c_mm)] if two_c_mm else []
        
#         series = [
#             {
#                 'name': 'Depth a (mm)',
#                 'type': 'line',
#                 'data': depth_data,
#                 'smooth': False,
#                 'lineStyle': {'color': '#1f77b4', 'width': 2},
#                 'itemStyle': {'color': '#1f77b4'},
#                 'symbol': 'circle',
#                 'symbolSize': 4,
#                 'showSymbol': False,  # Hide symbols normally, show on hover
#                 'emphasis': {
#                     'focus': 'series',
#                     'scale': 1.5
#                 }
#             }
#         ]
        
#         if length_data:
#             series.append({
#                 'name': 'Length 2c (mm)',
#                 'type': 'line',
#                 'data': length_data,
#                 'smooth': False,
#                 'lineStyle': {'color': '#d62728', 'width': 2},
#                 'itemStyle': {'color': '#d62728'},
#                 'symbol': 'circle',
#                 'symbolSize': 4,
#                 'showSymbol': False,
#                 'emphasis': {
#                     'focus': 'series',
#                     'scale': 1.5
#                 }
#             })
        
#         # Add failure marker line
#         if result and years:
#             final_year = float(years[-1])
#             life_text = f'Life: {final_year:.1f} yrs'
#             series.append({
#                 'name': 'Failure',
#                 'type': 'line',
#                 'data': [],
#                 'markLine': {
#                     'silent': True,
#                     'symbol': 'none',
#                     'data': [{'xAxis': final_year}],
#                     'label': {
#                         'formatter': life_text,
#                         'position': 'end'
#                     },
#                     'lineStyle': {'type': 'dashed', 'color': '#666', 'width': 1}
#                 }
#             })
        
#         # Update chart
#         self._chart.options['series'] = series
#         self._chart.options['graphic'] = []  # Remove placeholder
#         self._chart.update()
        
#         logger.debug(f"Crack growth chart updated: {len(years)} points")
    
#     def clear(self):
#         """Clear the chart to empty state."""
#         if not self._chart:
#             return
        
#         self._chart.options['series'] = []
#         self._chart.options['graphic'] = [{
#             'type': 'text',
#             'left': 'center',
#             'top': 'middle',
#             'style': {
#                 'text': 'Run analysis to see results',
#                 'fontSize': 14,
#                 'fill': '#999'
#             }
#         }]
#         self._chart.update()




# # app/screens/fatigue/single/components/results/crack_growth_chart.py
# """
# Crack growth visualization chart with failure annotations.

# Matches MATLAB fCrackGrow6 output:
# - X-axis: Time (years) 
# - Y-axis: Crack dimensions (mm)
# - Two series: Depth (a) and Length (2c)

# Annotations (based on actual results):
# - Wall thickness limit line
# - Critical threshold (80% WT)
# - Failure point marker with mode
# - Warning/Critical zone shading
# """

# from typing import Optional, Dict, Any, List
# from nicegui import ui
# import logging

# logger = logging.getLogger(__name__)


# class CrackGrowthChart:
#     """Chart showing crack depth and length vs time with failure annotations."""
    
#     def __init__(self):
#         self._chart: Optional[ui.echart] = None
#         self._wall_thickness_mm: Optional[float] = None
#         self._build_ui()
    
#     def _build_ui(self):
#         """Build initial empty chart."""
#         options = {
#             'animation': True,
#             'title': {
#                 'text': 'Crack Growth vs Time',
#                 'left': 'center',
#                 'textStyle': {'fontSize': 14}
#             },
#             'tooltip': {
#                 'show': True,
#                 'trigger': 'axis',
#                 'axisPointer': {
#                     'type': 'cross',
#                     'snap': True,
#                     'label': {
#                         'show': True,
#                         'backgroundColor': '#555'
#                     }
#                 }
#             },
#             'legend': {
#                 'data': ['Depth a (mm)', 'Length 2c (mm)'],
#                 'bottom': 5
#             },
#             'grid': {
#                 'left': 65,
#                 'right': 40,
#                 'top': 50,
#                 'bottom': 55
#             },
#             'xAxis': {
#                 'type': 'value',
#                 'name': 'Time (years)',
#                 'nameLocation': 'center',
#                 'nameGap': 30,
#                 'min': 0,
#                 'axisLabel': {'formatter': '{value}'},
#                 'axisPointer': {
#                     'show': True,
#                     'snap': True
#                 }
#             },
#             'yAxis': {
#                 'type': 'value',
#                 'name': 'Crack Size (mm)',
#                 'nameLocation': 'center',
#                 'nameGap': 45,
#                 'min': 0,
#                 'axisLabel': {'formatter': '{value}'},
#                 'axisPointer': {
#                     'show': True,
#                     'snap': True
#                 }
#             },
#             'series': []
#         }
#         # self._chart = ui.echart(options).classes('w-full').style('height: 350px')
#         self._chart = ui.echart(options).classes('w-full h-full')
    
#     def set_wall_thickness(self, wt_mm: float):
#         """Set wall thickness for limit annotations."""
#         self._wall_thickness_mm = wt_mm
    
#     def update(
#         self, 
#         result: Optional[Any] = None, 
#         history: Optional[Dict[str, List]] = None
#     ):
#         """
#         Update chart with analysis results and annotations.
        
#         Args:
#             result: CrackGrowthResult or ResultWithHistory object
#             history: Dict with 'years', 'a_mm', 'two_c_mm' lists
#         """
#         if not self._chart:
#             return
        
#         if history is None or not history.get('years'):
#             self.clear()
#             return
        
#         # Calculate wall thickness from result: WT = final_a_mm / a_over_B
#         if result:
#             try:
#                 a_over_B = getattr(result, 'a_over_B', None)
#                 final_a_mm = getattr(result, 'final_a_mm', None)
#                 if a_over_B and a_over_B > 0 and final_a_mm:
#                     self._wall_thickness_mm = final_a_mm / a_over_B
#             except Exception as e:
#                 logger.warning(f"Could not calculate wall_thickness_mm: {e}")
        
#         years = history.get('years', [])
#         a_mm = history.get('a_mm', [])
#         two_c_mm = history.get('two_c_mm', [])
        
#         if not years or not a_mm:
#             self.clear()
#             return
        
#         # Build series data
#         depth_data = [[float(y), float(a)] for y, a in zip(years, a_mm)]
#         length_data = [[float(y), float(c)] for y, c in zip(years, two_c_mm)] if two_c_mm else []
        
#         max_year = max(years) if years else 30
#         max_a = max(a_mm) if a_mm else 10
#         max_c = max(two_c_mm) if two_c_mm else 10
        
#         series = []
#         annotations = []
        
#         # ========== WALL THICKNESS ANNOTATIONS ==========
#         # Only show WT zones when relevant (crack approaching wall)
#         if self._wall_thickness_mm and self._wall_thickness_mm > 0:
#             wt = self._wall_thickness_mm
#             final_a_ratio = max_a / wt if wt > 0 else 0
            
#             # Check if failure was wall-related
#             failure_mode_str = ''
#             if result:
#                 fm = getattr(result, 'failure_mode', None)
#                 if fm:
#                     failure_mode_str = fm.value if hasattr(fm, 'value') else str(fm)
            
#             is_wall_relevant = (
#                 final_a_ratio > 0.4 or  # Crack > 40% of WT
#                 failure_mode_str in ('CRACK_THROUGH', 'GEOMETRY_LIMIT')
#             )
            
#             if is_wall_relevant:
#                 critical_depth = wt * 0.8
                
#                 # Critical zone shading (above 80% WT)
#                 series.append({
#                     'name': 'Critical Zone',
#                     'type': 'line',
#                     'data': [],
#                     'markArea': {
#                         'silent': True,
#                         'data': [[
#                             {'yAxis': critical_depth},
#                             {'yAxis': wt * 1.1}
#                         ]],
#                         'itemStyle': {
#                             'color': 'rgba(220, 38, 38, 0.10)'
#                         }
#                     }
#                 })
                
#                 # Wall thickness line
#                 series.append({
#                     'name': 'Wall Thickness',
#                     'type': 'line',
#                     'data': [[0, wt], [max_year * 1.05, wt]],
#                     'lineStyle': {
#                         'color': '#374151',
#                         'width': 2,
#                         'type': 'solid'
#                     },
#                     'symbol': 'none',
#                     'z': 1
#                 })
                
#                 # WT annotation
#                 annotations.append({
#                     'type': 'text',
#                     'right': 45,
#                     'top': 55,
#                     'style': {
#                         'text': f'WT = {wt:.1f} mm',
#                         'fontSize': 10,
#                         'fill': '#374151',
#                         'fontWeight': 'bold'
#                     }
#                 })
        
#         # ========== CRACK DATA SERIES ==========
        
#         series.append({
#             'name': 'Depth a (mm)',
#             'type': 'line',
#             'data': depth_data,
#             'smooth': False,
#             'lineStyle': {'color': '#1f77b4', 'width': 2},
#             'itemStyle': {'color': '#1f77b4'},
#             'symbol': 'circle',
#             'symbolSize': 4,
#             'showSymbol': False,
#             'emphasis': {
#                 'focus': 'series',
#                 'scale': 1.5
#             },
#             'z': 3
#         })
        
#         if length_data:
#             series.append({
#                 'name': 'Length 2c (mm)',
#                 'type': 'line',
#                 'data': length_data,
#                 'smooth': False,
#                 'lineStyle': {'color': '#d62728', 'width': 2},
#                 'itemStyle': {'color': '#d62728'},
#                 'symbol': 'circle',
#                 'symbolSize': 4,
#                 'showSymbol': False,
#                 'emphasis': {
#                     'focus': 'series',
#                     'scale': 1.5
#                 },
#                 'z': 3
#             })
        
#         # ========== FAILURE POINT ANNOTATION ==========
        
#         if result:
#             # Extract failure info from result object
#             failure_year = getattr(result, 'remaining_life_years', None)
#             failure_mode = getattr(result, 'failure_mode', None)
#             final_a = getattr(result, 'final_a_mm', None)
#             a_over_B = getattr(result, 'a_over_B', None)
            
#             # Handle failure_mode as string or enum
#             if failure_mode:
#                 if hasattr(failure_mode, 'value'):
#                     failure_mode_str = failure_mode.value
#                 else:
#                     failure_mode_str = str(failure_mode)
#             else:
#                 failure_mode_str = 'UNKNOWN'
            
#             # Get friendly failure mode name
#             failure_display = {
#                 'STABLE': 'Stable',
#                 'FAD_EXCEEDED': 'FAD Exceeded',
#                 'CRACK_THROUGH': 'Through-Wall',
#                 'GEOMETRY_LIMIT': 'Geometry Limit',
#                 'MAX_YEARS': 'Max Years',
#             }.get(failure_mode_str, failure_mode_str)
            
#             # Determine marker color based on failure mode
#             if failure_mode_str in ('FAD_EXCEEDED', 'CRACK_THROUGH', 'GEOMETRY_LIMIT'):
#                 marker_color = '#dc2626'  # Red - actual failure
#                 marker_symbol = 'triangle'
#             elif failure_mode_str == 'STABLE':
#                 marker_color = '#22c55e'  # Green - stable
#                 marker_symbol = 'circle'
#             else:
#                 marker_color = '#f97316'  # Orange - max years/other
#                 marker_symbol = 'diamond'
            
#             # Use end of data if failure_year not available
#             if failure_year is None and years:
#                 failure_year = years[-1]
#             if final_a is None and a_mm:
#                 final_a = a_mm[-1]
            
#             if failure_year is not None and final_a is not None:
#                 # Failure point marker
#                 series.append({
#                     'name': 'End State',
#                     'type': 'scatter',
#                     'data': [[float(failure_year), float(final_a)]],
#                     'symbol': marker_symbol,
#                     'symbolSize': 14,
#                     'itemStyle': {
#                         'color': marker_color,
#                         'borderColor': '#fff',
#                         'borderWidth': 2
#                     },
#                     'z': 5,
#                     'label': {
#                         'show': True,
#                         'formatter': failure_display,
#                         'position': 'top',
#                         'fontSize': 10,
#                         'fontWeight': 'bold',
#                         'color': marker_color,
#                         'backgroundColor': 'rgba(255,255,255,0.9)',
#                         'padding': [3, 6],
#                         'borderRadius': 3
#                     }
#                 })
                
#                 # Vertical line at failure time
#                 series.append({
#                     'name': 'Life',
#                     'type': 'line',
#                     'data': [],
#                     'markLine': {
#                         'silent': True,
#                         'symbol': ['none', 'arrow'],
#                         'data': [{'xAxis': float(failure_year)}],
#                         'label': {
#                             'show': True,
#                             'formatter': f'Life: {failure_year:.1f} yrs',
#                             'position': 'end',  # Top of line
#                             'fontSize': 10,
#                             'color': '#666'
#                         },
#                         'lineStyle': {
#                             'type': 'dashed',
#                             'color': '#666',
#                             'width': 1
#                         }
#                     }
#                 })
                
#                 # a/WT ratio annotation - only show if significant (>30%)
#                 if a_over_B is not None and a_over_B > 0.3:
#                     ratio_pct = a_over_B * 100
#                     ratio_color = '#dc2626' if ratio_pct >= 80 else '#eab308' if ratio_pct >= 50 else '#666'
#                     annotations.append({
#                         'type': 'text',
#                         'right': 45,
#                         'top': 70,
#                         'style': {
#                             'text': f'a/WT = {ratio_pct:.1f}%',
#                             'fontSize': 10,
#                             'fill': ratio_color,
#                             'fontWeight': 'bold'
#                         }
#                     })
        
#         # ========== UPDATE CHART ==========
        
#         # Calculate y-axis max - fit to data, only include WT if showing WT annotations
#         y_max = max(max_a, max_c) * 1.2
        
#         # Only extend to WT if crack is significant portion of wall
#         if self._wall_thickness_mm:
#             final_a_ratio = max_a / self._wall_thickness_mm
#             if final_a_ratio > 0.4:
#                 y_max = max(y_max, self._wall_thickness_mm * 1.1)
        
#         self._chart.options['yAxis']['max'] = round(y_max, 1)
#         self._chart.options['series'] = series
#         self._chart.options['graphic'] = annotations
#         self._chart.update()
        
#         logger.debug(f"Crack growth chart updated: {len(years)} points")
    
#     def clear(self):
#         """Clear the chart to empty state."""
#         if not self._chart:
#             return
        
#         self._chart.options['series'] = []
#         self._chart.options['graphic'] = [{
#             'type': 'text',
#             'left': 'center',
#             'top': 'middle',
#             'style': {
#                 'text': 'Run analysis to see results',
#                 'fontSize': 14,
#                 'fill': '#999'
#             }
#         }]
#         self._chart.update()




# app/screens/fatigue/single/components/results/crack_growth_chart.py
"""
Crack growth visualization chart with failure annotations.

Matches MATLAB fCrackGrow6 output:
- X-axis: Time (years) 
- Y-axis: Crack dimensions (mm)
- Two series: Depth (a) and Length (2c)

Annotations (based on actual results):
- Wall thickness limit line
- Critical threshold (80% WT)
- Failure point marker with mode
- Warning/Critical zone shading
"""

from typing import Optional, Dict, Any, List
from nicegui import ui
import logging

logger = logging.getLogger(__name__)


class CrackGrowthChart:
    """Chart showing crack depth and length vs time with failure annotations."""
    
    def __init__(self):
        self._chart: Optional[ui.echart] = None
        self._wall_thickness_mm: Optional[float] = None
        self._build_ui()
    
    def _build_ui(self):
        """Build initial empty chart."""
        options = {
            'animation': True,
            'title': {
                'text': 'Crack Growth vs Time',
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
                'data': ['Depth a (mm)', 'Length 2c (mm)'],
                'bottom': 5,
                'left': 'center'
            },
            'grid': {
                'left': 65,
                'right': 50,
                'top': 50,
                'bottom': 70  # More space for legend and x-axis label
            },
            'xAxis': {
                'type': 'value',
                'name': 'Time (years)',
                'nameLocation': 'center',
                'nameGap': 28,  # Gap between axis and label
                'min': 0,
                'axisLabel': {'formatter': '{value}'},
                'axisPointer': {
                    'show': True,
                    'snap': True
                }
            },
            'yAxis': {
                'type': 'value',
                'name': 'Crack Size (mm)',
                'nameLocation': 'center',
                'nameGap': 45,
                'min': 0,
                'axisLabel': {'formatter': '{value}'},
                'axisPointer': {
                    'show': True,
                    'snap': True
                }
            },
            'series': []
        }
        # Use h-full to fill container height
        self._chart = ui.echart(options).classes('w-full h-full')
    
    def set_wall_thickness(self, wt_mm: float):
        """Set wall thickness for limit annotations."""
        self._wall_thickness_mm = wt_mm
    
    def update(
        self, 
        result: Optional[Any] = None, 
        history: Optional[Dict[str, List]] = None
    ):
        """
        Update chart with analysis results and annotations.
        
        Args:
            result: CrackGrowthResult or ResultWithHistory object
            history: Dict with 'years', 'a_mm', 'two_c_mm' lists
        """
        if not self._chart:
            return
        
        if history is None or not history.get('years'):
            self.clear()
            return
        
        # Calculate wall thickness from result: WT = final_a_mm / a_over_B
        if result:
            try:
                a_over_B = getattr(result, 'a_over_B', None)
                final_a_mm = getattr(result, 'final_a_mm', None)
                if a_over_B and a_over_B > 0 and final_a_mm:
                    self._wall_thickness_mm = final_a_mm / a_over_B
            except Exception as e:
                logger.warning(f"Could not calculate wall_thickness_mm: {e}")
        
        years = history.get('years', [])
        a_mm = history.get('a_mm', [])
        two_c_mm = history.get('two_c_mm', [])
        
        if not years or not a_mm:
            self.clear()
            return
        
        # Build series data
        depth_data = [[float(y), float(a)] for y, a in zip(years, a_mm)]
        length_data = [[float(y), float(c)] for y, c in zip(years, two_c_mm)] if two_c_mm else []
        
        max_year = max(years) if years else 30
        max_a = max(a_mm) if a_mm else 10
        max_c = max(two_c_mm) if two_c_mm else 10
        
        series = []
        annotations = []
        
        # ========== WALL THICKNESS ANNOTATIONS ==========
        # Only show WT zones when relevant (crack approaching wall)
        if self._wall_thickness_mm and self._wall_thickness_mm > 0:
            wt = self._wall_thickness_mm
            final_a_ratio = max_a / wt if wt > 0 else 0
            
            # Check if failure was wall-related
            failure_mode_str = ''
            if result:
                fm = getattr(result, 'failure_mode', None)
                if fm:
                    failure_mode_str = fm.value if hasattr(fm, 'value') else str(fm)
            
            is_wall_relevant = (
                final_a_ratio > 0.4 or  # Crack > 40% of WT
                failure_mode_str in ('CRACK_THROUGH', 'GEOMETRY_LIMIT')
            )
            
            if is_wall_relevant:
                critical_depth = wt * 0.8
                
                # Critical zone shading (above 80% WT)
                series.append({
                    'name': 'Critical Zone',
                    'type': 'line',
                    'data': [],
                    'markArea': {
                        'silent': True,
                        'data': [[
                            {'yAxis': critical_depth},
                            {'yAxis': wt * 1.1}
                        ]],
                        'itemStyle': {
                            'color': 'rgba(220, 38, 38, 0.10)'
                        }
                    }
                })
                
                # Wall thickness line
                series.append({
                    'name': 'Wall Thickness',
                    'type': 'line',
                    'data': [[0, wt], [max_year * 1.05, wt]],
                    'lineStyle': {
                        'color': '#374151',
                        'width': 2,
                        'type': 'solid'
                    },
                    'symbol': 'none',
                    'z': 1
                })
                
                # WT annotation
                annotations.append({
                    'type': 'text',
                    'right': 55,
                    'top': 55,
                    'style': {
                        'text': f'WT = {wt:.1f} mm',
                        'fontSize': 10,
                        'fill': '#374151',
                        'fontWeight': 'bold'
                    }
                })
        
        # ========== CRACK DATA SERIES ==========
        
        series.append({
            'name': 'Depth a (mm)',
            'type': 'line',
            'data': depth_data,
            'smooth': False,
            'lineStyle': {'color': '#1f77b4', 'width': 2},
            'itemStyle': {'color': '#1f77b4'},
            'symbol': 'circle',
            'symbolSize': 4,
            'showSymbol': False,
            'emphasis': {
                'focus': 'series',
                'scale': 1.5
            },
            'z': 3
        })
        
        if length_data:
            series.append({
                'name': 'Length 2c (mm)',
                'type': 'line',
                'data': length_data,
                'smooth': False,
                'lineStyle': {'color': '#d62728', 'width': 2},
                'itemStyle': {'color': '#d62728'},
                'symbol': 'circle',
                'symbolSize': 4,
                'showSymbol': False,
                'emphasis': {
                    'focus': 'series',
                    'scale': 1.5
                },
                'z': 3
            })
        
        # ========== FAILURE POINT ANNOTATION ==========
        
        if result:
            # Extract failure info from result object
            failure_year = getattr(result, 'remaining_life_years', None)
            failure_mode = getattr(result, 'failure_mode', None)
            final_a = getattr(result, 'final_a_mm', None)
            a_over_B = getattr(result, 'a_over_B', None)
            
            # Handle failure_mode as string or enum
            if failure_mode:
                if hasattr(failure_mode, 'value'):
                    failure_mode_str = failure_mode.value
                else:
                    failure_mode_str = str(failure_mode)
            else:
                failure_mode_str = 'UNKNOWN'
            
            # Get friendly failure mode name
            failure_display = {
                'STABLE': 'Stable',
                'FAD_EXCEEDED': 'FAD Exceeded',
                'CRACK_THROUGH': 'Through-Wall',
                'GEOMETRY_LIMIT': 'Geometry Limit',
                'MAX_YEARS': 'Max Years',
            }.get(failure_mode_str, failure_mode_str)
            
            # Determine marker color based on failure mode
            if failure_mode_str in ('FAD_EXCEEDED', 'CRACK_THROUGH', 'GEOMETRY_LIMIT'):
                marker_color = '#dc2626'  # Red - actual failure
                marker_symbol = 'triangle'
            elif failure_mode_str == 'STABLE':
                marker_color = '#22c55e'  # Green - stable
                marker_symbol = 'circle'
            else:
                marker_color = '#f97316'  # Orange - max years/other
                marker_symbol = 'diamond'
            
            # Use end of data if failure_year not available
            if failure_year is None and years:
                failure_year = years[-1]
            if final_a is None and a_mm:
                final_a = a_mm[-1]
            
            if failure_year is not None and final_a is not None:
                # Failure point marker
                series.append({
                    'name': 'End State',
                    'type': 'scatter',
                    'data': [[float(failure_year), float(final_a)]],
                    'symbol': marker_symbol,
                    'symbolSize': 14,
                    'itemStyle': {
                        'color': marker_color,
                        'borderColor': '#fff',
                        'borderWidth': 2
                    },
                    'z': 5,
                    'label': {
                        'show': True,
                        'formatter': failure_display,
                        'position': 'top',
                        'fontSize': 10,
                        'fontWeight': 'bold',
                        'color': marker_color,
                        'backgroundColor': 'rgba(255,255,255,0.9)',
                        'padding': [3, 6],
                        'borderRadius': 3
                    }
                })
                
                # Vertical line at failure time
                series.append({
                    'name': 'Life',
                    'type': 'line',
                    'data': [],
                    'markLine': {
                        'silent': True,
                        'symbol': ['none', 'arrow'],
                        'data': [{'xAxis': float(failure_year)}],
                        'label': {
                            'show': True,
                            'formatter': f'Life: {failure_year:.1f} yrs',
                            'position': 'end',  # Top of line
                            'fontSize': 10,
                            'color': '#666'
                        },
                        'lineStyle': {
                            'type': 'dashed',
                            'color': '#666',
                            'width': 1
                        }
                    }
                })
                
                # a/WT ratio annotation - only show if significant (>30%)
                if a_over_B is not None and a_over_B > 0.3:
                    ratio_pct = a_over_B * 100
                    ratio_color = '#dc2626' if ratio_pct >= 80 else '#eab308' if ratio_pct >= 50 else '#666'
                    annotations.append({
                        'type': 'text',
                        'right': 55,
                        'top': 70,
                        'style': {
                            'text': f'a/WT = {ratio_pct:.1f}%',
                            'fontSize': 10,
                            'fill': ratio_color,
                            'fontWeight': 'bold'
                        }
                    })
        
        # ========== UPDATE CHART ==========
        
        # Calculate y-axis max - fit to data, only include WT if showing WT annotations
        y_max = max(max_a, max_c) * 1.2
        
        # Only extend to WT if crack is significant portion of wall
        if self._wall_thickness_mm:
            final_a_ratio = max_a / self._wall_thickness_mm
            if final_a_ratio > 0.4:
                y_max = max(y_max, self._wall_thickness_mm * 1.1)
        
        self._chart.options['yAxis']['max'] = round(y_max, 1)
        self._chart.options['series'] = series
        self._chart.options['graphic'] = annotations
        self._chart.update()
        
        logger.debug(f"Crack growth chart updated: {len(years)} points")
    
    def clear(self):
        """Clear the chart to empty state."""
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