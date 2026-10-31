# # app/screens/fatigue/single/components/results/histogram_chart.py
# """Histogram visualization component."""

# from nicegui import ui
# from typing import Optional
# import plotly.graph_objects as go

# from app.services.fatigue.types import FatigueHistogram


# class HistogramChart:
#     """Fatigue histogram visualization."""
    
#     def __init__(self):
#         self._fig = None
#         self._plot = None
#         self._build()
    
#     def _build(self):
#         """Build empty chart."""
#         self._fig = go.Figure()
#         self._fig.update_layout(
#             title='Fatigue Histogram',
#             xaxis_title='Stress Range (MPa)',
#             yaxis_title='Cycles per Year',
#             yaxis_type='log',
#             margin=dict(l=60, r=20, t=60, b=60),
#             height=300,
#         )
        
#         self._fig.add_trace(go.Bar(
#             x=[], y=[], name='Cycles',
#             marker_color='steelblue'
#         ))
        
#         self._plot = ui.plotly(self._fig).classes('w-full')
    
#     def update(self, histogram: Optional[FatigueHistogram]):
#         """Update chart with histogram data."""
#         if histogram is None:
#             return
        
#         self._fig.data[0].x = histogram.stress_ranges_mpa.tolist()
#         self._fig.data[0].y = histogram.cycle_counts.tolist()
        
#         self._fig.update_layout(
#             title=f'Fatigue Histogram (Zone {histogram.zone.value}, {histogram.water_depth_ft:.0f} ft)'
#         )
        
#         self._plot.update()




# # app/screens/fatigue/single/components/results/histogram_chart.py
# """Fatigue histogram visualization chart."""

# from typing import Optional, TYPE_CHECKING
# from nicegui import ui
# import plotly.graph_objects as go
# import numpy as np

# if TYPE_CHECKING:
#     from app.services.fatigue.types import FatigueHistogram


# class HistogramChart:
#     """Chart showing fatigue stress histogram."""
    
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
#             title='Fatigue Stress Histogram',
#             xaxis_title='Stress Range (MPa)',
#             yaxis_title='Cycles per Year',
#             yaxis_type='log',
#             template='plotly_white',
#             margin=dict(l=60, r=20, t=60, b=60),
#         )
#         fig.add_annotation(
#             text="Load histogram data to see distribution",
#             xref="paper", yref="paper",
#             x=0.5, y=0.5, showarrow=False,
#             font=dict(size=16, color="gray")
#         )
#         return fig
    
#     def update(self, histogram: Optional['FatigueHistogram'] = None):
#         """
#         Update chart with histogram data.
        
#         Args:
#             histogram: FatigueHistogram with stress_ranges_mpa and cycle_counts
#         """
#         if histogram is None:
#             return
        
#         stress_ranges = histogram.stress_ranges_mpa
#         cycle_counts = histogram.cycle_counts
        
#         if len(stress_ranges) == 0:
#             return
        
#         fig = go.Figure()
        
#         fig.add_trace(go.Bar(
#             x=stress_ranges,
#             y=cycle_counts,
#             name='Cycles/Year',
#             marker_color='steelblue'
#         ))
        
#         # Calculate total cycles
#         total_cycles = np.sum(cycle_counts)
        
#         fig.update_layout(
#             title=f'Fatigue Stress Histogram (Total: {total_cycles:.2e} cycles/year)',
#             xaxis_title='Stress Range (MPa)',
#             yaxis_title='Cycles per Year',
#             yaxis_type='log',
#             template='plotly_white',
#             margin=dict(l=60, r=20, t=60, b=60),
#             bargap=0.1,
#         )
        
#         self._figure.update_figure(fig)
    
#     def update_data(self, histogram: Optional['FatigueHistogram'] = None):
#         """Alias for update method."""
#         self.update(histogram)
    
#     def clear(self):
#         """Clear the chart."""
#         fig = self._create_empty_figure()
#         self._figure.update_figure(fig)



# # app/screens/fatigue/single/components/results/histogram_chart.py
# """Fatigue histogram visualization chart using ECharts."""

# from typing import Optional, TYPE_CHECKING
# from nicegui import ui

# if TYPE_CHECKING:
#     from app.services.fatigue.types import FatigueHistogram


# class HistogramChart:
#     """Chart showing fatigue stress histogram."""
    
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
#             'title': {'text': 'Fatigue Stress Histogram', 'left': 'center'},
#             'tooltip': {'trigger': 'axis'},
#             'grid': {'left': 70, 'right': 40, 'top': 60, 'bottom': 80},
#             'xAxis': {
#                 'type': 'category', 
#                 'name': 'Stress Range (MPa)', 
#                 'nameLocation': 'center', 
#                 'nameGap': 50, 
#                 'data': [],
#                 'axisLabel': {'rotate': 45}
#             },
#             'yAxis': {'type': 'log', 'name': 'Cycles per Year', 'nameLocation': 'center', 'nameGap': 50, 'min': 1},
#             'series': [],
#             'graphic': [{
#                 'type': 'text',
#                 'left': 'center',
#                 'top': 'middle',
#                 'style': {
#                     'text': 'Load histogram data to see distribution',
#                     'fontSize': 16,
#                     'fill': '#999'
#                 }
#             }]
#         }
    
#     def update(self, histogram: Optional['FatigueHistogram'] = None):
#         """Update chart with histogram data."""
#         if histogram is None:
#             return
        
#         # Get data - handle different attribute names
#         stress_ranges = getattr(histogram, 'stress_ranges_mpa', None) or getattr(histogram, 'stress_ranges', [])
#         cycle_counts = getattr(histogram, 'cycle_counts', None) or getattr(histogram, 'cycles', [])
        
#         # Convert numpy arrays
#         if hasattr(stress_ranges, 'tolist'):
#             stress_ranges = stress_ranges.tolist()
#         if hasattr(cycle_counts, 'tolist'):
#             cycle_counts = cycle_counts.tolist()
        
#         if len(stress_ranges) == 0:
#             return
        
#         # Format stress ranges as labels
#         labels = [f'{s:.1f}' for s in stress_ranges]
        
#         # Calculate total cycles
#         total_cycles = sum(cycle_counts) if cycle_counts else 0
        
#         # Update options in place
#         self._options['title'] = {'text': f'Fatigue Stress Histogram (Total: {total_cycles:.2e} cycles/year)', 'left': 'center'}
#         self._options['xAxis']['data'] = labels
#         self._options['series'] = [
#             {
#                 'name': 'Cycles',
#                 'type': 'bar',
#                 'data': cycle_counts,
#                 'itemStyle': {'color': '#4682b4'}
#             }
#         ]
#         self._options['graphic'] = []
#         self._chart.update()
    
#     def update_data(self, histogram: Optional['FatigueHistogram'] = None):
#         """Alias for update method."""
#         self.update(histogram)
    
#     def clear(self):
#         """Clear the chart."""
#         self._options['title'] = {'text': 'Fatigue Stress Histogram', 'left': 'center'}
#         self._options['xAxis']['data'] = []
#         self._options['series'] = []
#         self._options['graphic'] = [{
#             'type': 'text',
#             'left': 'center',
#             'top': 'middle',
#             'style': {
#                 'text': 'Load histogram data to see distribution',
#                 'fontSize': 16,
#                 'fill': '#999'
#             }
#         }]
#         self._chart.update()



# # app/screens/fatigue/single/components/results/histogram_chart.py
# """
# Fatigue histogram visualization chart.

# Displays stress range vs cycles distribution from VIV + Wave Motion data.
# Matches MATLAB loadHistograms output.
# """

# from typing import Optional, TYPE_CHECKING
# from nicegui import ui
# import logging

# if TYPE_CHECKING:
#     from app.services.fatigue.types import FatigueHistogram

# logger = logging.getLogger(__name__)


# class HistogramChart:
#     """Chart showing fatigue stress histogram."""
    
#     def __init__(self):
#         self._chart: Optional[ui.echart] = None
#         self._build_ui()
    
#     def _build_ui(self):
#         """Build initial empty chart."""
#         options = {
#             'animation': False,
#             'title': {
#                 'text': 'Fatigue Stress Histogram',
#                 'left': 'center',
#                 'textStyle': {'fontSize': 14}
#             },
#             'tooltip': {
#                 'trigger': 'axis',
#                 'axisPointer': {'type': 'shadow'},
#                 'formatter': self._tooltip_formatter()
#             },
#             'grid': {
#                 'left': 70,
#                 'right': 20,
#                 'top': 50,
#                 'bottom': 70
#             },
#             'xAxis': {
#                 'type': 'category',
#                 'name': 'Stress Range (MPa)',
#                 'nameLocation': 'center',
#                 'nameGap': 45,
#                 'data': [],
#                 'axisLabel': {
#                     'rotate': 45,
#                     'fontSize': 10
#                 }
#             },
#             'yAxis': {
#                 'type': 'log',
#                 'name': 'Cycles per Year',
#                 'nameLocation': 'center',
#                 'nameGap': 50,
#                 'min': 1,
#                 'axisLabel': {
#                     'formatter': '{value}'
#                 }
#             },
#             'series': []
#         }
#         self._chart = ui.echart(options).classes('w-full').style('height: 350px')
    
#     def _tooltip_formatter(self) -> str:
#         """JavaScript formatter for tooltip."""
#         return '''function(params) {
#             var value = params[0].value;
#             var formatted = value >= 1e6 ? value.toExponential(2) : value.toLocaleString();
#             return 'Stress Range: ' + params[0].name + ' MPa<br/>' +
#                    'Cycles/year: ' + formatted;
#         }'''
    
#     def update(self, histogram: Optional['FatigueHistogram'] = None):
#         """
#         Update chart with histogram data.
        
#         Args:
#             histogram: FatigueHistogram object with stress_ranges_mpa and cycle_counts
#         """
#         if not self._chart:
#             return
        
#         if histogram is None:
#             self.clear()
#             return
        
#         # Get data - handle different attribute names
#         stress_ranges = getattr(histogram, 'stress_ranges_mpa', None)
#         if stress_ranges is None:
#             stress_ranges = getattr(histogram, 'stress_ranges', [])
        
#         cycle_counts = getattr(histogram, 'cycle_counts', None)
#         if cycle_counts is None:
#             cycle_counts = getattr(histogram, 'cycles', [])
        
#         # Convert numpy arrays to lists
#         if hasattr(stress_ranges, 'tolist'):
#             stress_ranges = stress_ranges.tolist()
#         if hasattr(cycle_counts, 'tolist'):
#             cycle_counts = cycle_counts.tolist()
        
#         if not stress_ranges or not cycle_counts:
#             self.clear()
#             return
        
#         # Filter out zero cycles for log scale
#         filtered_labels = []
#         filtered_cycles = []
#         for s, c in zip(stress_ranges, cycle_counts):
#             if c > 0:
#                 filtered_labels.append(f'{float(s):.1f}')
#                 filtered_cycles.append(float(c))
        
#         if not filtered_cycles:
#             self.clear()
#             return
        
#         # Calculate statistics
#         total_cycles = sum(filtered_cycles)
        
#         # Update title with total
#         title = f'Fatigue Stress Histogram (Total: {total_cycles:.2e} cycles/year)'
        
#         # Update chart
#         self._chart.options['title']['text'] = title
#         self._chart.options['xAxis']['data'] = filtered_labels
#         self._chart.options['series'] = [
#             {
#                 'name': 'Cycles',
#                 'type': 'bar',
#                 'data': filtered_cycles,
#                 'itemStyle': {'color': '#4682b4'},
#                 'emphasis': {
#                     'itemStyle': {'color': '#1e90ff'}
#                 }
#             }
#         ]
#         self._chart.options['graphic'] = []
#         self._chart.update()
        
#         zone = getattr(histogram, 'zone', None)
#         depth = getattr(histogram, 'water_depth_ft', None)
#         logger.debug(f"Histogram chart updated: {len(filtered_labels)} bins, zone={zone}, depth={depth}")
    
#     def update_data(self, histogram: Optional['FatigueHistogram'] = None):
#         """Alias for update method."""
#         self.update(histogram)
    
#     def clear(self):
#         """Clear the chart."""
#         if not self._chart:
#             return
        
#         self._chart.options['title']['text'] = 'Fatigue Stress Histogram'
#         self._chart.options['xAxis']['data'] = []
#         self._chart.options['series'] = []
#         self._chart.options['graphic'] = [{
#             'type': 'text',
#             'left': 'center',
#             'top': 'middle',
#             'style': {
#                 'text': 'Load histogram data to see distribution',
#                 'fontSize': 14,
#                 'fill': '#999'
#             }
#         }]
#         self._chart.update()



# # app/screens/fatigue/single/components/results/histogram_chart.py
# """
# Fatigue histogram visualization chart.

# Displays stress range vs cycles distribution from VIV + Wave Motion data.
# Matches MATLAB loadHistograms output.
# """

# from typing import Optional, TYPE_CHECKING
# from nicegui import ui
# import logging

# if TYPE_CHECKING:
#     from app.services.fatigue.types import FatigueHistogram

# logger = logging.getLogger(__name__)


# class HistogramChart:
#     """Chart showing fatigue stress histogram."""
    
#     def __init__(self):
#         self._chart: Optional[ui.echart] = None
#         self._build_ui()
    
#     def _build_ui(self):
#         """Build initial empty chart."""
#         options = {
#             'animation': False,
#             'title': {
#                 'text': 'Fatigue Stress Histogram',
#                 'left': 'center',
#                 'textStyle': {'fontSize': 14}
#             },
#             'tooltip': {
#                 'show': True,
#                 'trigger': 'axis',
#                 'axisPointer': {
#                     'type': 'shadow'
#                 }
#             },
#             'grid': {
#                 'left': 70,
#                 'right': 20,
#                 'top': 50,
#                 'bottom': 70
#             },
#             'xAxis': {
#                 'type': 'category',
#                 'name': 'Stress Range (MPa)',
#                 'nameLocation': 'center',
#                 'nameGap': 45,
#                 'data': [],
#                 'axisLabel': {
#                     'rotate': 45,
#                     'fontSize': 10
#                 }
#             },
#             'yAxis': {
#                 'type': 'log',
#                 'name': 'Cycles per Year',
#                 'nameLocation': 'center',
#                 'nameGap': 50,
#                 'min': 1,
#                 'axisLabel': {
#                     'formatter': '{value}'
#                 }
#             },
#             'series': []
#         }
#         self._chart = ui.echart(options).classes('w-full').style('height: 350px')
    
#     def update(self, histogram: Optional['FatigueHistogram'] = None):
#         """
#         Update chart with histogram data.
        
#         Args:
#             histogram: FatigueHistogram object with stress_ranges_mpa and cycle_counts
#         """
#         if not self._chart:
#             logger.warning("HISTOGRAM DEBUG: No chart object")
#             return
        
#         if histogram is None:
#             logger.warning("HISTOGRAM DEBUG: histogram is None")
#             self.clear()
#             return
        
#         # Debug: show what attributes exist
#         logger.warning(f"HISTOGRAM DEBUG: histogram type = {type(histogram)}")
#         logger.warning(f"HISTOGRAM DEBUG: histogram attrs = {[a for a in dir(histogram) if not a.startswith('_')]}")
        
#         # Get data - handle different attribute names
#         stress_ranges = getattr(histogram, 'stress_ranges_mpa', None)
#         if stress_ranges is None:
#             stress_ranges = getattr(histogram, 'stress_ranges', [])
        
#         cycle_counts = getattr(histogram, 'cycle_counts', None)
#         if cycle_counts is None:
#             cycle_counts = getattr(histogram, 'cycles', [])
        
#         # Convert numpy arrays to lists
#         if hasattr(stress_ranges, 'tolist'):
#             stress_ranges = stress_ranges.tolist()
#         if hasattr(cycle_counts, 'tolist'):
#             cycle_counts = cycle_counts.tolist()
        
#         logger.warning(f"HISTOGRAM DEBUG: stress_ranges = {stress_ranges[:5] if stress_ranges else 'empty'}...")
#         logger.warning(f"HISTOGRAM DEBUG: cycle_counts = {cycle_counts[:5] if cycle_counts else 'empty'}...")
        
#         if not stress_ranges or not cycle_counts:
#             self.clear()
#             return
        
#         # Filter out zero cycles for log scale
#         filtered_labels = []
#         filtered_cycles = []
#         for s, c in zip(stress_ranges, cycle_counts):
#             if c > 0:
#                 filtered_labels.append(f'{float(s):.1f}')
#                 filtered_cycles.append(float(c))
        
#         if not filtered_cycles:
#             logger.warning("HISTOGRAM DEBUG: No cycles after filtering (all zeros?)")
#             self.clear()
#             return
        
#         logger.warning(f"HISTOGRAM DEBUG: {len(filtered_labels)} bins after filtering")
#         logger.warning(f"HISTOGRAM DEBUG: labels = {filtered_labels[:5]}...")
#         logger.warning(f"HISTOGRAM DEBUG: cycles = {filtered_cycles[:5]}...")
        
#         # Calculate statistics
#         total_cycles = sum(filtered_cycles)
        
#         # Update title with total
#         title = f'Fatigue Stress Histogram (Total: {total_cycles:.2e} cycles/year)'
        
#         # Update chart
#         self._chart.options['title']['text'] = title
#         self._chart.options['xAxis']['data'] = filtered_labels
#         self._chart.options['series'] = [
#             {
#                 'name': 'Cycles/year',
#                 'type': 'bar',
#                 'data': filtered_cycles,
#                 'itemStyle': {'color': '#4682b4'},
#                 'emphasis': {
#                     'itemStyle': {'color': '#1e90ff'}
#                 }
#             }
#         ]
#         self._chart.options['graphic'] = []
#         self._chart.update()
        
#         zone = getattr(histogram, 'zone', None)
#         depth = getattr(histogram, 'water_depth_ft', None)
#         logger.debug(f"Histogram chart updated: {len(filtered_labels)} bins, zone={zone}, depth={depth}")
    
#     def update_data(self, histogram: Optional['FatigueHistogram'] = None):
#         """Alias for update method."""
#         self.update(histogram)
    
#     def clear(self):
#         """Clear the chart."""
#         if not self._chart:
#             return
        
#         self._chart.options['title']['text'] = 'Fatigue Stress Histogram'
#         self._chart.options['xAxis']['data'] = []
#         self._chart.options['series'] = []
#         self._chart.options['graphic'] = [{
#             'type': 'text',
#             'left': 'center',
#             'top': 'middle',
#             'style': {
#                 'text': 'Load histogram data to see distribution',
#                 'fontSize': 14,
#                 'fill': '#999'
#             }
#         }]
#         self._chart.update()











# # app/screens/fatigue/single/components/results/histogram_chart.py
# """
# Fatigue histogram visualization chart.

# Displays:
# - Original VIV and WM stress histograms (input data)
# - Combined/rebinned histogram (used in calculation)

# Shows users how the combination process works:
# 1. Original VIV (blue) and WM (orange) data loaded from CSV
# 2. Combined into uniform bins (green) using reBinHist algorithm
# """

# from typing import Optional, TYPE_CHECKING
# from nicegui import ui
# import logging

# if TYPE_CHECKING:
#     from app.services.fatigue.types import FatigueHistogram

# logger = logging.getLogger(__name__)


# class HistogramChart:
#     """Chart showing fatigue stress histogram with original and combined data."""
    
#     def __init__(self):
#         self._chart: Optional[ui.echart] = None
#         self._show_original: bool = True  # Toggle for original vs combined view
#         self._histogram: Optional['FatigueHistogram'] = None
#         self._build_ui()
    
#     def _build_ui(self):
#         """Build initial empty chart."""
#         options = {
#             'animation': False,
#             'title': {
#                 'text': 'Fatigue Stress Histogram',
#                 'subtext': 'VIV + Wave Motion Combined',
#                 'left': 'center',
#                 'textStyle': {'fontSize': 14}
#             },
#             'tooltip': {
#                 'show': True,
#                 'trigger': 'axis',
#                 'axisPointer': {
#                     'type': 'shadow'
#                 }
#             },
#             'legend': {
#                 'data': ['VIV', 'Wave Motion', 'Combined'],
#                 'bottom': 5,
#                 'selected': {
#                     'VIV': True,
#                     'Wave Motion': True,
#                     'Combined': True
#                 }
#             },
#             'grid': {
#                 'left': 70,
#                 'right': 20,
#                 'top': 70,
#                 'bottom': 70
#             },
#             'xAxis': {
#                 'type': 'value',
#                 'name': 'Stress Range (MPa)',
#                 'nameLocation': 'center',
#                 'nameGap': 35,
#                 'min': 0,
#                 'axisLabel': {
#                     'formatter': '{value}'
#                 }
#             },
#             'yAxis': {
#                 'type': 'log',
#                 'name': 'Cycles per Year',
#                 'nameLocation': 'center',
#                 'nameGap': 50,
#                 'min': 1,
#                 'axisLabel': {
#                     'formatter': '{value}'
#                 }
#             },
#             'series': []
#         }
#         self._chart = ui.echart(options).classes('w-full').style('height: 350px')
    
#     def update(self, histogram: Optional['FatigueHistogram'] = None):
#         """
#         Update chart with histogram data.
        
#         Args:
#             histogram: FatigueHistogram object with stress_ranges_mpa, cycle_counts,
#                       and optionally viv_stress_mpa, viv_cycles, wm_stress_mpa, wm_cycles
#         """
#         if not self._chart:
#             return
        
#         if histogram is None:
#             self.clear()
#             return
        
#         self._histogram = histogram
        
#         # Get combined data
#         combined_stress = getattr(histogram, 'stress_ranges_mpa', None)
#         combined_cycles = getattr(histogram, 'cycle_counts', None)
        
#         # Convert numpy arrays to lists
#         if hasattr(combined_stress, 'tolist'):
#             combined_stress = combined_stress.tolist()
#         if hasattr(combined_cycles, 'tolist'):
#             combined_cycles = combined_cycles.tolist()
        
#         if not combined_stress or not combined_cycles:
#             self.clear()
#             return
        
#         # Get original data if available
#         viv_stress = getattr(histogram, 'viv_stress_mpa', None)
#         viv_cycles = getattr(histogram, 'viv_cycles', None)
#         wm_stress = getattr(histogram, 'wm_stress_mpa', None)
#         wm_cycles = getattr(histogram, 'wm_cycles', None)
        
#         # Convert to lists
#         if viv_stress is not None and hasattr(viv_stress, 'tolist'):
#             viv_stress = viv_stress.tolist()
#         if viv_cycles is not None and hasattr(viv_cycles, 'tolist'):
#             viv_cycles = viv_cycles.tolist()
#         if wm_stress is not None and hasattr(wm_stress, 'tolist'):
#             wm_stress = wm_stress.tolist()
#         if wm_cycles is not None and hasattr(wm_cycles, 'tolist'):
#             wm_cycles = wm_cycles.tolist()
        
#         series = []
#         viv_data = []
#         wm_data = []
        
#         # VIV original data (blue scatter)
#         if viv_stress and viv_cycles and len(viv_stress) > 0:
#             for s, c in zip(viv_stress, viv_cycles):
#                 if c > 0:  # Filter zeros for log scale
#                     viv_data.append([float(s), float(c)])
            
#             if viv_data:
#                 series.append({
#                     'name': 'VIV',
#                     'type': 'scatter',
#                     'data': viv_data,
#                     'symbol': 'circle',
#                     'symbolSize': 10,
#                     'itemStyle': {'color': 'rgba(31, 119, 180, 0.8)'},  # Blue
#                     'emphasis': {
#                         'scale': 1.5
#                     },
#                     'z': 3
#                 })
        
#         # Wave Motion original data (orange scatter)
#         if wm_stress and wm_cycles and len(wm_stress) > 0:
#             for s, c in zip(wm_stress, wm_cycles):
#                 if c > 0:  # Filter zeros for log scale
#                     wm_data.append([float(s), float(c)])
            
#             if wm_data:
#                 series.append({
#                     'name': 'Wave Motion',
#                     'type': 'scatter',
#                     'data': wm_data,
#                     'symbol': 'diamond',
#                     'symbolSize': 10,
#                     'itemStyle': {'color': 'rgba(255, 127, 14, 0.8)'},  # Orange
#                     'emphasis': {
#                         'scale': 1.5
#                     },
#                     'z': 3
#                 })
        
#         # Combined data (green bars) - the actual calculation input
#         combined_data = []
#         for s, c in zip(combined_stress, combined_cycles):
#             if c > 0:  # Filter zeros for log scale
#                 combined_data.append([float(s), float(c)])
        
#         if combined_data:
#             # Calculate bar width based on stress range
#             if len(combined_stress) > 1:
#                 bar_width = (max(combined_stress) - min(combined_stress)) / len(combined_stress) * 0.8
#             else:
#                 bar_width = 1
            
#             series.append({
#                 'name': 'Combined',
#                 'type': 'bar',
#                 'data': combined_data,
#                 'barWidth': bar_width,
#                 'itemStyle': {
#                     'color': 'rgba(44, 160, 44, 0.6)',  # Green with transparency
#                     'borderColor': 'rgba(44, 160, 44, 1)',
#                     'borderWidth': 1
#                 },
#                 'emphasis': {
#                     'itemStyle': {
#                         'color': 'rgba(44, 160, 44, 0.9)'
#                     }
#                 },
#                 'z': 1
#             })
        
#         # Calculate statistics for subtitle
#         total_cycles = sum(c for s, c in combined_data) if combined_data else 0
#         viv_total = sum(c for _, c in viv_data) if viv_data else 0
#         wm_total = sum(c for _, c in wm_data) if wm_data else 0
        
#         # Update subtitle
#         subtitle_parts = [f'Total: {total_cycles:.2e} cycles/year']
#         if viv_data:
#             subtitle_parts.append(f'VIV: {len(viv_data)} pts')
#         if wm_data:
#             subtitle_parts.append(f'WM: {len(wm_data)} pts')
#         subtitle_parts.append(f'-> {len(combined_data)} bins')
        
#         # Determine x-axis range
#         all_stress = list(combined_stress) if combined_stress else []
#         if viv_stress:
#             all_stress.extend(list(viv_stress))
#         if wm_stress:
#             all_stress.extend(list(wm_stress))
        
#         x_max = max(all_stress) * 1.1 if all_stress else 100
        
#         # Update chart
#         self._chart.options['title']['subtext'] = ' | '.join(subtitle_parts)
#         self._chart.options['xAxis']['max'] = x_max
#         self._chart.options['series'] = series
#         self._chart.options['graphic'] = []
        
#         # Update legend
#         legend_data = []
#         if viv_data:
#             legend_data.append('VIV')
#         if wm_data:
#             legend_data.append('Wave Motion')
#         legend_data.append('Combined')
#         self._chart.options['legend']['data'] = legend_data
        
#         self._chart.update()
        
#         logger.debug(f"Histogram chart updated: {len(combined_data)} combined bins")
    
#     def update_data(self, histogram: Optional['FatigueHistogram'] = None):
#         """Alias for update method."""
#         self.update(histogram)
    
#     def clear(self):
#         """Clear the chart."""
#         if not self._chart:
#             return
        
#         self._histogram = None
#         self._chart.options['title']['text'] = 'Fatigue Stress Histogram'
#         self._chart.options['title']['subtext'] = 'VIV + Wave Motion Combined'
#         self._chart.options['series'] = []
#         self._chart.options['graphic'] = [{
#             'type': 'text',
#             'left': 'center',
#             'top': 'middle',
#             'style': {
#                 'text': 'Load histogram data to see distribution',
#                 'fontSize': 14,
#                 'fill': '#999'
#             }
#         }]
#         self._chart.update()









# # app/screens/fatigue/single/components/results/histogram_chart.py
# """
# Fatigue histogram visualization chart.

# Two-panel display matching MATLAB:
# - Upper: Original VIV (red) and WM (blue) histograms with zoom
# - Lower: Combined/rebinned histogram (green) with bin boundaries

# Shows users how the combination process works visually.
# """

# from typing import Optional, TYPE_CHECKING, List
# from nicegui import ui
# import logging

# if TYPE_CHECKING:
#     from app.services.fatigue.types import FatigueHistogram

# logger = logging.getLogger(__name__)


# class HistogramChart:
#     """Chart showing fatigue stress histogram with original and combined data."""
    
#     def __init__(self):
#         self._chart: Optional[ui.echart] = None
#         self._histogram: Optional['FatigueHistogram'] = None
#         self._build_ui()
    
#     def _build_ui(self):
#         """Build initial empty chart with two panels."""
#         options = {
#             'animation': False,
#             'title': [
#                 {
#                     'text': 'Original: VIV & Wave Motion',
#                     'left': 'center',
#                     'top': 5,
#                     'textStyle': {'fontSize': 13}
#                 },
#                 {
#                     'text': 'Combined Stress Histogram',
#                     'left': 'center',
#                     'top': '55%',
#                     'textStyle': {'fontSize': 13}
#                 }
#             ],
#             'tooltip': {
#                 'show': True,
#                 'trigger': 'axis',
#                 'axisPointer': {'type': 'shadow'}
#             },
#             'legend': {
#                 'data': ['VIV', 'Wave Motion', 'Combined'],
#                 'top': 25
#             },
#             'toolbox': {
#                 'feature': {
#                     'dataZoom': {
#                         'yAxisIndex': 'none',
#                         'title': {
#                             'zoom': 'Zoom',
#                             'back': 'Reset'
#                         }
#                     },
#                     'restore': {'title': 'Reset'},
#                 },
#                 'right': 20,
#                 'top': 5
#             },
#             'dataZoom': [
#                 {
#                     'type': 'slider',
#                     'xAxisIndex': [0, 1],  # Control both x-axes together
#                     'top': '48%',
#                     'height': 20,
#                     'start': 0,
#                     'end': 100,
#                     'borderColor': '#ccc',
#                     'fillerColor': 'rgba(44, 160, 44, 0.2)',
#                     'handleStyle': {
#                         'color': '#2ca02c'
#                     }
#                 },
#                 {
#                     'type': 'inside',
#                     'xAxisIndex': [0, 1],
#                     'start': 0,
#                     'end': 100
#                 }
#             ],
#             'grid': [
#                 {  # Upper grid - Original data
#                     'left': 60,
#                     'right': 30,
#                     'top': 50,
#                     'height': '30%'
#                 },
#                 {  # Lower grid - Combined data
#                     'left': 60,
#                     'right': 30,
#                     'top': '62%',
#                     'height': '30%'
#                 }
#             ],
#             'xAxis': [
#                 {  # Upper x-axis
#                     'type': 'value',
#                     'gridIndex': 0,
#                     'name': '',
#                     'min': 0,
#                     'axisLabel': {'show': False},
#                     'axisTick': {'show': False}
#                 },
#                 {  # Lower x-axis
#                     'type': 'value',
#                     'gridIndex': 1,
#                     'name': 'Stress Range (MPa)',
#                     'nameLocation': 'center',
#                     'nameGap': 25,
#                     'min': 0
#                 }
#             ],
#             'yAxis': [
#                 {  # Upper y-axis
#                     'type': 'log',
#                     'gridIndex': 0,
#                     'name': 'Cycles/Year',
#                     'nameLocation': 'center',
#                     'nameGap': 40,
#                     'min': 1
#                 },
#                 {  # Lower y-axis
#                     'type': 'log',
#                     'gridIndex': 1,
#                     'name': 'Cycles/Year',
#                     'nameLocation': 'center',
#                     'nameGap': 40,
#                     'min': 1
#                 }
#             ],
#             'series': []
#         }
#         self._chart = ui.echart(options).classes('w-full').style('height: 500px')
    
#     def update(self, histogram: Optional['FatigueHistogram'] = None):
#         """
#         Update chart with histogram data.
#         """
#         if not self._chart:
#             return
        
#         if histogram is None:
#             self.clear()
#             return
        
#         self._histogram = histogram
        
#         # Get combined data
#         combined_stress = getattr(histogram, 'stress_ranges_mpa', None)
#         combined_cycles = getattr(histogram, 'cycle_counts', None)
        
#         # Convert numpy arrays to lists
#         if hasattr(combined_stress, 'tolist'):
#             combined_stress = combined_stress.tolist()
#         if hasattr(combined_cycles, 'tolist'):
#             combined_cycles = combined_cycles.tolist()
        
#         if not combined_stress or not combined_cycles:
#             self.clear()
#             return
        
#         # Get original data if available
#         viv_stress = getattr(histogram, 'viv_stress_mpa', None)
#         viv_cycles = getattr(histogram, 'viv_cycles', None)
#         wm_stress = getattr(histogram, 'wm_stress_mpa', None)
#         wm_cycles = getattr(histogram, 'wm_cycles', None)
        
#         # Convert to lists
#         if viv_stress is not None and hasattr(viv_stress, 'tolist'):
#             viv_stress = viv_stress.tolist()
#         if viv_cycles is not None and hasattr(viv_cycles, 'tolist'):
#             viv_cycles = viv_cycles.tolist()
#         if wm_stress is not None and hasattr(wm_stress, 'tolist'):
#             wm_stress = wm_stress.tolist()
#         if wm_cycles is not None and hasattr(wm_cycles, 'tolist'):
#             wm_cycles = wm_cycles.tolist()
        
#         series = []
        
#         # Calculate x-axis max
#         all_stress = list(combined_stress)
#         if viv_stress:
#             all_stress.extend(viv_stress)
#         if wm_stress:
#             all_stress.extend(wm_stress)
#         x_max = max(all_stress) * 1.05 if all_stress else 100
#         x_min = min(all_stress) if all_stress else 0
        
#         # ===================================================================
#         # UPPER PANEL: Original VIV and WM
#         # ===================================================================
        
#         # VIV original data (red bars) - upper panel
#         viv_data = []
#         if viv_stress and viv_cycles and len(viv_stress) > 0:
#             for s, c in zip(viv_stress, viv_cycles):
#                 if c > 0:
#                     viv_data.append([float(s), float(c)])
            
#             if viv_data:
#                 # Calculate bar width
#                 if len(viv_stress) > 1:
#                     viv_bar_width = (max(viv_stress) - min(viv_stress)) / len(viv_stress) * 0.8
#                 else:
#                     viv_bar_width = x_max / 50
                
#                 series.append({
#                     'name': 'VIV',
#                     'type': 'bar',
#                     'xAxisIndex': 0,
#                     'yAxisIndex': 0,
#                     'data': viv_data,
#                     'barWidth': viv_bar_width,
#                     'itemStyle': {
#                         'color': 'rgba(214, 39, 40, 0.8)',  # Red
#                         'borderColor': 'rgba(214, 39, 40, 1)',
#                         'borderWidth': 0.5
#                     },
#                     'z': 2
#                 })
        
#         # Wave Motion original data (blue bars) - upper panel
#         wm_data = []
#         if wm_stress and wm_cycles and len(wm_stress) > 0:
#             for s, c in zip(wm_stress, wm_cycles):
#                 if c > 0:
#                     wm_data.append([float(s), float(c)])
            
#             if wm_data:
#                 if len(wm_stress) > 1:
#                     wm_bar_width = (max(wm_stress) - min(wm_stress)) / len(wm_stress) * 0.8
#                 else:
#                     wm_bar_width = x_max / 50
                
#                 series.append({
#                     'name': 'Wave Motion',
#                     'type': 'bar',
#                     'xAxisIndex': 0,
#                     'yAxisIndex': 0,
#                     'data': wm_data,
#                     'barWidth': wm_bar_width,
#                     'itemStyle': {
#                         'color': 'rgba(31, 119, 180, 0.8)',  # Blue
#                         'borderColor': 'rgba(31, 119, 180, 1)',
#                         'borderWidth': 0.5
#                     },
#                     'z': 2
#                 })
        
#         # ===================================================================
#         # LOWER PANEL: Combined histogram with bin boundaries
#         # ===================================================================
        
#         # Combined data (green bars)
#         combined_data = []
#         for s, c in zip(combined_stress, combined_cycles):
#             if c > 0:
#                 combined_data.append([float(s), float(c)])
        
#         # Calculate bin width (BW) for visualization
#         bin_width = 0
#         if len(combined_stress) > 1:
#             # Sort to get proper spacing
#             sorted_stress = sorted(combined_stress)
#             # Bin width = average spacing between bin centers
#             diffs = [sorted_stress[i+1] - sorted_stress[i] for i in range(len(sorted_stress)-1)]
#             bin_width = sum(diffs) / len(diffs) if diffs else 0
        
#         if combined_data:
#             combined_data.sort(key=lambda x: x[0])
            
#             # Bar width should equal bin width for continuous appearance
#             bar_width = bin_width if bin_width > 0 else x_max / len(combined_data)
            
#             series.append({
#                 'name': 'Combined',
#                 'type': 'bar',
#                 'xAxisIndex': 1,
#                 'yAxisIndex': 1,
#                 'data': combined_data,
#                 'barWidth': bar_width,
#                 'barGap': '-100%',
#                 'itemStyle': {
#                     'color': 'rgba(44, 160, 44, 0.7)',
#                     'borderColor': 'rgba(44, 160, 44, 1)',
#                     'borderWidth': 0.5
#                 },
#                 'z': 3,
#                 # Add bin boundary markers
#                 'markLine': {
#                     'silent': True,
#                     'symbol': 'none',
#                     'lineStyle': {
#                         'color': 'rgba(100, 100, 100, 0.3)',
#                         'type': 'dashed',
#                         'width': 1
#                     },
#                     'data': self._create_bin_boundary_lines(combined_stress, bin_width)
#                 }
#             })
        
#         # Add mid-stress markers (black dots) showing bin centers
#         if combined_data:
#             # Sample every few bins to avoid clutter
#             sample_step = max(1, len(combined_data) // 20)
#             mid_points = combined_data[::sample_step]
            
#             series.append({
#                 'name': 'Bin Centers',
#                 'type': 'scatter',
#                 'xAxisIndex': 1,
#                 'yAxisIndex': 1,
#                 'data': mid_points,
#                 'symbol': 'circle',
#                 'symbolSize': 6,
#                 'itemStyle': {
#                     'color': '#000',
#                     'borderColor': '#fff',
#                     'borderWidth': 1
#                 },
#                 'z': 5
#             })
        
#         # ===================================================================
#         # UPDATE CHART OPTIONS
#         # ===================================================================
        
#         # Calculate statistics
#         total_cycles = sum(c for s, c in combined_data) if combined_data else 0
#         viv_bins = len(viv_data) if viv_data else 0
#         wm_bins = len(wm_data) if wm_data else 0
#         combined_bins = len(combined_data)
        
#         # Update titles with stats
#         self._chart.options['title'][0]['text'] = f'Original: VIV ({viv_bins} bins) & Wave Motion ({wm_bins} bins)'
#         bw_text = f'BW={bin_width:.2f} MPa' if bin_width > 0 else ''
#         self._chart.options['title'][1]['text'] = f'Combined: {combined_bins} bins | {total_cycles:.2e} cycles/year | {bw_text}'
        
#         # Update x-axis range for both
#         self._chart.options['xAxis'][0]['max'] = x_max
#         self._chart.options['xAxis'][1]['max'] = x_max
        
#         # Update legend
#         self._chart.options['legend'] = {
#             'data': ['VIV', 'Wave Motion', 'Combined', 'Bin Centers'],
#             'top': 25,
#             'selected': {
#                 'VIV': True,
#                 'Wave Motion': True,
#                 'Combined': True,
#                 'Bin Centers': True
#             }
#         }
        
#         self._chart.options['series'] = series
#         self._chart.options['graphic'] = []
#         self._chart.update()
        
#         logger.debug(f"Histogram chart updated: {combined_bins} combined bins from {viv_bins} VIV + {wm_bins} WM")
    
#     def _create_bin_boundary_lines(self, bin_centers: List[float], bin_width: float) -> List[dict]:
#         """Create markLine data for bin boundaries."""
#         if not bin_centers or bin_width <= 0:
#             return []
        
#         lines = []
#         sorted_centers = sorted(bin_centers)
        
#         # Sample boundaries to avoid too many lines
#         sample_step = max(1, len(sorted_centers) // 15)
        
#         for i in range(0, len(sorted_centers), sample_step):
#             center = sorted_centers[i]
#             # Left boundary of bin (center - BW/2)
#             lines.append({'xAxis': center - bin_width / 2})
        
#         # Add final right boundary
#         if sorted_centers:
#             lines.append({'xAxis': sorted_centers[-1] + bin_width / 2})
        
#         return lines
    
#     def update_data(self, histogram: Optional['FatigueHistogram'] = None):
#         """Alias for update method."""
#         self.update(histogram)
    
#     def clear(self):
#         """Clear the chart."""
#         if not self._chart:
#             return
        
#         self._histogram = None
#         self._chart.options['title'][0]['text'] = 'Original: VIV & Wave Motion'
#         self._chart.options['title'][1]['text'] = 'Combined Stress Histogram'
#         self._chart.options['series'] = []
#         self._chart.options['graphic'] = [{
#             'type': 'text',
#             'left': 'center',
#             'top': 'middle',
#             'style': {
#                 'text': 'Load histogram data to see distribution',
#                 'fontSize': 14,
#                 'fill': '#999'
#             }
#         }]
#         self._chart.update()


# # app/screens/fatigue/single/components/results/histogram_chart.py
# """
# Fatigue histogram visualization chart.

# Two-panel display matching MATLAB:
# - Upper: Original VIV (red) and WM (blue) histograms with zoom
# - Lower: Combined/rebinned histogram (green) with bin boundaries

# Shows users how the combination process works visually.
# """

# from typing import Optional, TYPE_CHECKING, List
# from nicegui import ui
# import logging

# if TYPE_CHECKING:
#     from app.services.fatigue.types import FatigueHistogram

# logger = logging.getLogger(__name__)


# class HistogramChart:
#     """Chart showing fatigue stress histogram with original and combined data."""
    
#     def __init__(self):
#         self._chart: Optional[ui.echart] = None
#         self._histogram: Optional['FatigueHistogram'] = None
#         self._build_ui()
    
#     def _build_ui(self):
#         """Build initial empty chart with two panels."""
#         options = {
#             'animation': False,
#             'title': [
#                 {
#                     'text': 'Original: VIV & Wave Motion',
#                     'left': 'center',
#                     'top': 5,
#                     'textStyle': {'fontSize': 13}
#                 },
#                 {
#                     'text': 'Combined Stress Histogram',
#                     'left': 'center',
#                     'top': '55%',
#                     'textStyle': {'fontSize': 13}
#                 }
#             ],
#             'tooltip': {
#                 'show': True,
#                 'trigger': 'axis',
#                 'axisPointer': {'type': 'shadow'}
#             },
#             'legend': {
#                 'data': ['VIV', 'Wave Motion', 'Combined'],
#                 'top': 25
#             },
#             'toolbox': {
#                 'feature': {
#                     'dataZoom': {
#                         'yAxisIndex': 'none',
#                         'title': {
#                             'zoom': 'Zoom',
#                             'back': 'Reset'
#                         }
#                     },
#                     'restore': {'title': 'Reset'},
#                 },
#                 'right': 20,
#                 'top': 5
#             },
#             'dataZoom': [
#                 {
#                     'type': 'slider',
#                     'xAxisIndex': [0, 1],  # Control both x-axes together
#                     'top': '48%',
#                     'height': 20,
#                     'start': 0,
#                     'end': 100,
#                     'borderColor': '#ccc',
#                     'fillerColor': 'rgba(44, 160, 44, 0.2)',
#                     'handleStyle': {
#                         'color': '#2ca02c'
#                     }
#                 },
#                 {
#                     'type': 'inside',
#                     'xAxisIndex': [0, 1],
#                     'start': 0,
#                     'end': 100
#                 }
#             ],
#             'grid': [
#                 {  # Upper grid - Original data
#                     'left': 60,
#                     'right': 30,
#                     'top': 50,
#                     'height': '30%'
#                 },
#                 {  # Lower grid - Combined data
#                     'left': 60,
#                     'right': 30,
#                     'top': '62%',
#                     'height': '30%'
#                 }
#             ],
#             'xAxis': [
#                 {  # Upper x-axis
#                     'type': 'value',
#                     'gridIndex': 0,
#                     'name': '',
#                     'min': 0,
#                     'axisLabel': {'show': False},
#                     'axisTick': {'show': False}
#                 },
#                 {  # Lower x-axis
#                     'type': 'value',
#                     'gridIndex': 1,
#                     'name': 'Stress Range (MPa)',
#                     'nameLocation': 'center',
#                     'nameGap': 25,
#                     'min': 0
#                 }
#             ],
#             'yAxis': [
#                 {  # Upper y-axis
#                     'type': 'log',
#                     'gridIndex': 0,
#                     'name': 'Cycles/Year',
#                     'nameLocation': 'center',
#                     'nameGap': 40,
#                     'min': 1
#                 },
#                 {  # Lower y-axis
#                     'type': 'log',
#                     'gridIndex': 1,
#                     'name': 'Cycles/Year',
#                     'nameLocation': 'center',
#                     'nameGap': 40,
#                     'min': 1
#                 }
#             ],
#             'series': []
#         }
#         self._chart = ui.echart(options).classes('w-full').style('height: 500px')
    
#     def update(self, histogram: Optional['FatigueHistogram'] = None):
#         """
#         Update chart with histogram data.
#         """
#         if not self._chart:
#             return
        
#         if histogram is None:
#             self.clear()
#             return
        
#         self._histogram = histogram
        
#         # Get combined data
#         combined_stress = getattr(histogram, 'stress_ranges_mpa', None)
#         combined_cycles = getattr(histogram, 'cycle_counts', None)
        
#         # Convert numpy arrays to lists
#         if hasattr(combined_stress, 'tolist'):
#             combined_stress = combined_stress.tolist()
#         if hasattr(combined_cycles, 'tolist'):
#             combined_cycles = combined_cycles.tolist()
        
#         if not combined_stress or not combined_cycles:
#             self.clear()
#             return
        
#         # Get original data if available
#         viv_stress = getattr(histogram, 'viv_stress_mpa', None)
#         viv_cycles = getattr(histogram, 'viv_cycles', None)
#         wm_stress = getattr(histogram, 'wm_stress_mpa', None)
#         wm_cycles = getattr(histogram, 'wm_cycles', None)
        
#         # Convert to lists
#         if viv_stress is not None and hasattr(viv_stress, 'tolist'):
#             viv_stress = viv_stress.tolist()
#         if viv_cycles is not None and hasattr(viv_cycles, 'tolist'):
#             viv_cycles = viv_cycles.tolist()
#         if wm_stress is not None and hasattr(wm_stress, 'tolist'):
#             wm_stress = wm_stress.tolist()
#         if wm_cycles is not None and hasattr(wm_cycles, 'tolist'):
#             wm_cycles = wm_cycles.tolist()
        
#         series = []
        
#         # Calculate x-axis max
#         all_stress = list(combined_stress)
#         if viv_stress:
#             all_stress.extend(viv_stress)
#         if wm_stress:
#             all_stress.extend(wm_stress)
#         x_max = max(all_stress) * 1.05 if all_stress else 100
#         x_min = min(all_stress) if all_stress else 0
        
#         # ===================================================================
#         # UPPER PANEL: Original VIV and WM
#         # ===================================================================
        
#         # VIV original data (red bars) - upper panel
#         viv_data = []
#         if viv_stress and viv_cycles and len(viv_stress) > 0:
#             for s, c in zip(viv_stress, viv_cycles):
#                 if c > 0:
#                     viv_data.append([float(s), float(c)])
            
#             if viv_data:
#                 # Calculate bar width
#                 if len(viv_stress) > 1:
#                     viv_bar_width = (max(viv_stress) - min(viv_stress)) / len(viv_stress) * 0.8
#                 else:
#                     viv_bar_width = x_max / 50
                
#                 series.append({
#                     'name': 'VIV',
#                     'type': 'bar',
#                     'xAxisIndex': 0,
#                     'yAxisIndex': 0,
#                     'data': viv_data,
#                     'barWidth': viv_bar_width,
#                     'itemStyle': {
#                         'color': 'rgba(214, 39, 40, 0.8)',  # Red
#                         'borderColor': 'rgba(214, 39, 40, 1)',
#                         'borderWidth': 0.5
#                     },
#                     'z': 2
#                 })
        
#         # Wave Motion original data (blue bars) - upper panel
#         wm_data = []
#         if wm_stress and wm_cycles and len(wm_stress) > 0:
#             for s, c in zip(wm_stress, wm_cycles):
#                 if c > 0:
#                     wm_data.append([float(s), float(c)])
            
#             if wm_data:
#                 if len(wm_stress) > 1:
#                     wm_bar_width = (max(wm_stress) - min(wm_stress)) / len(wm_stress) * 0.8
#                 else:
#                     wm_bar_width = x_max / 50
                
#                 series.append({
#                     'name': 'Wave Motion',
#                     'type': 'bar',
#                     'xAxisIndex': 0,
#                     'yAxisIndex': 0,
#                     'data': wm_data,
#                     'barWidth': wm_bar_width,
#                     'itemStyle': {
#                         'color': 'rgba(31, 119, 180, 0.8)',  # Blue
#                         'borderColor': 'rgba(31, 119, 180, 1)',
#                         'borderWidth': 0.5
#                     },
#                     'z': 2
#                 })
        
#         # ===================================================================
#         # LOWER PANEL: Combined histogram with bin boundaries
#         # ===================================================================
        
#         # Combined data (green bars)
#         combined_data = []
#         for s, c in zip(combined_stress, combined_cycles):
#             if c > 0:
#                 combined_data.append([float(s), float(c)])
        
#         # Calculate bin width (BW) for visualization
#         bin_width = 0
#         if len(combined_stress) > 1:
#             # Sort to get proper spacing
#             sorted_stress = sorted(combined_stress)
#             # Bin width = average spacing between bin centers
#             diffs = [sorted_stress[i+1] - sorted_stress[i] for i in range(len(sorted_stress)-1)]
#             bin_width = sum(diffs) / len(diffs) if diffs else 0
        
#         if combined_data:
#             combined_data.sort(key=lambda x: x[0])
            
#             # Bar width should equal bin width for continuous appearance
#             bar_width = bin_width if bin_width > 0 else x_max / len(combined_data)
            
#             series.append({
#                 'name': 'Combined',
#                 'type': 'bar',
#                 'xAxisIndex': 1,
#                 'yAxisIndex': 1,
#                 'data': combined_data,
#                 'barWidth': bar_width,
#                 'barGap': '-100%',
#                 'itemStyle': {
#                     'color': 'rgba(44, 160, 44, 0.7)',
#                     'borderColor': 'rgba(44, 160, 44, 1)',
#                     'borderWidth': 0.5
#                 },
#                 'z': 3,
#                 # Add bin boundary markers
#                 'markLine': {
#                     'silent': True,
#                     'symbol': 'none',
#                     'lineStyle': {
#                         'color': 'rgba(100, 100, 100, 0.3)',
#                         'type': 'dashed',
#                         'width': 1
#                     },
#                     'data': self._create_bin_boundary_lines(combined_stress, bin_width)
#                 }
#             })
        
#         # Add mid-stress markers (black dots) showing bin centers - one per bin
#         if combined_data:
#             series.append({
#                 'name': 'Bin Centers',
#                 'type': 'scatter',
#                 'xAxisIndex': 1,
#                 'yAxisIndex': 1,
#                 'data': combined_data,  # All bins, not sampled
#                 'symbol': 'circle',
#                 'symbolSize': 4,  # Smaller to not clutter
#                 'itemStyle': {
#                     'color': '#000'
#                 },
#                 'z': 5
#             })
        
#         # ===================================================================
#         # UPDATE CHART OPTIONS
#         # ===================================================================
        
#         # Calculate statistics
#         total_cycles = sum(c for s, c in combined_data) if combined_data else 0
#         viv_bins = len(viv_data) if viv_data else 0
#         wm_bins = len(wm_data) if wm_data else 0
#         combined_bins = len(combined_data)
        
#         # Update titles with stats
#         self._chart.options['title'][0]['text'] = f'Original: VIV ({viv_bins} bins) & Wave Motion ({wm_bins} bins)'
#         bw_text = f'BW={bin_width:.2f} MPa' if bin_width > 0 else ''
#         self._chart.options['title'][1]['text'] = f'Combined: {combined_bins} bins | {total_cycles:.2e} cycles/year | {bw_text}'
        
#         # Update x-axis range for both
#         self._chart.options['xAxis'][0]['max'] = x_max
#         self._chart.options['xAxis'][1]['max'] = x_max
        
#         # Update legend
#         self._chart.options['legend'] = {
#             'data': ['VIV', 'Wave Motion', 'Combined', 'Bin Centers'],
#             'top': 25,
#             'selected': {
#                 'VIV': True,
#                 'Wave Motion': True,
#                 'Combined': True,
#                 'Bin Centers': True
#             }
#         }
        
#         self._chart.options['series'] = series
#         self._chart.options['graphic'] = []
#         self._chart.update()
        
#         logger.debug(f"Histogram chart updated: {combined_bins} combined bins from {viv_bins} VIV + {wm_bins} WM")
    
#     def _create_bin_boundary_lines(self, bin_centers: List[float], bin_width: float) -> List[dict]:
#         """Create markLine data for bin boundaries."""
#         if not bin_centers or bin_width <= 0:
#             return []
        
#         lines = []
#         sorted_centers = sorted(bin_centers)
        
#         # Sample boundaries to avoid too many lines
#         sample_step = max(1, len(sorted_centers) // 15)
        
#         for i in range(0, len(sorted_centers), sample_step):
#             center = sorted_centers[i]
#             # Left boundary of bin (center - BW/2)
#             lines.append({'xAxis': center - bin_width / 2})
        
#         # Add final right boundary
#         if sorted_centers:
#             lines.append({'xAxis': sorted_centers[-1] + bin_width / 2})
        
#         return lines
    
#     def update_data(self, histogram: Optional['FatigueHistogram'] = None):
#         """Alias for update method."""
#         self.update(histogram)
    
#     def clear(self):
#         """Clear the chart."""
#         if not self._chart:
#             return
        
#         self._histogram = None
#         self._chart.options['title'][0]['text'] = 'Original: VIV & Wave Motion'
#         self._chart.options['title'][1]['text'] = 'Combined Stress Histogram'
#         self._chart.options['series'] = []
#         self._chart.options['graphic'] = [{
#             'type': 'text',
#             'left': 'center',
#             'top': 'middle',
#             'style': {
#                 'text': 'Load histogram data to see distribution',
#                 'fontSize': 14,
#                 'fill': '#999'
#             }
#         }]
#         self._chart.update()







# # app/screens/fatigue/single/components/results/histogram_chart.py
# """
# Fatigue histogram visualization chart.

# Two-panel display matching MATLAB:
# - Upper: Original VIV (red) and WM (blue) histograms
# - Lower: Combined/rebinned histogram (green)

# Both panels share same x-axis categories and zoom slider.
# """

# from typing import Optional, TYPE_CHECKING
# from nicegui import ui
# import logging

# if TYPE_CHECKING:
#     from app.services.fatigue.types import FatigueHistogram

# logger = logging.getLogger(__name__)


# class HistogramChart:
#     """Chart showing fatigue stress histogram with original and combined data."""
    
#     def __init__(self):
#         self._chart: Optional[ui.echart] = None
#         self._histogram: Optional['FatigueHistogram'] = None
#         self._build_ui()
    
#     def _build_ui(self):
#         """Build initial empty chart with two panels."""
#         options = {
#             'animation': False,
#             'title': [
#                 {
#                     'text': 'Original: VIV & Wave Motion',
#                     'left': 'center',
#                     'top': 5,
#                     'textStyle': {'fontSize': 13}
#                 },
#                 {
#                     'text': 'Combined Stress Histogram',
#                     'left': 'center',
#                     'top': '50%',
#                     'textStyle': {'fontSize': 13}
#                 }
#             ],
#             'tooltip': {
#                 'show': True,
#                 'trigger': 'axis',
#                 'axisPointer': {'type': 'shadow'}
#             },
#             'legend': {
#                 'data': ['VIV', 'Wave Motion', 'Combined'],
#                 'top': 25
#             },
#             'toolbox': {
#                 'feature': {
#                     'dataZoom': {
#                         'yAxisIndex': 'none',
#                         'title': {'zoom': 'Zoom', 'back': 'Reset'}
#                     },
#                     'restore': {'title': 'Reset'},
#                 },
#                 'right': 20,
#                 'top': 5
#             },
#             'dataZoom': [
#                 {
#                     'type': 'slider',
#                     'xAxisIndex': [0, 1],  # Control BOTH x-axes together
#                     'top': '47%',  # Middle between panels
#                     'height': 20,
#                     'start': 0,
#                     'end': 100,
#                     'borderColor': '#ccc',
#                     'fillerColor': 'rgba(44, 160, 44, 0.2)',
#                     'handleStyle': {'color': '#2ca02c'}
#                 },
#                 {
#                     'type': 'inside',
#                     'xAxisIndex': [0, 1],
#                     'start': 0,
#                     'end': 100
#                 }
#             ],
#             'grid': [
#                 {  # Upper grid - Original data
#                     'left': 60,
#                     'right': 20,
#                     'top': 50,
#                     'height': '30%'
#                 },
#                 {  # Lower grid - Combined data
#                     'left': 60,
#                     'right': 20,
#                     'top': '55%',
#                     'height': '35%'
#                 }
#             ],
#             'xAxis': [
#                 {  # Upper x-axis - category, labels hidden
#                     'type': 'category',
#                     'gridIndex': 0,
#                     'data': [],
#                     'axisLabel': {'show': False},
#                     'axisTick': {'show': False}
#                 },
#                 {  # Lower x-axis - category with labels
#                     'type': 'category',
#                     'gridIndex': 1,
#                     'name': 'Stress Range (MPa)',
#                     'nameLocation': 'center',
#                     'nameGap': 35,
#                     'data': [],
#                     'axisLabel': {
#                         'rotate': 45,
#                         'fontSize': 9,
#                         'interval': 'auto'
#                     }
#                 }
#             ],
#             'yAxis': [
#                 {  # Upper y-axis
#                     'type': 'log',
#                     'gridIndex': 0,
#                     'name': 'Cycles/Year',
#                     'nameLocation': 'center',
#                     'nameGap': 40,
#                     'min': 1
#                 },
#                 {  # Lower y-axis
#                     'type': 'log',
#                     'gridIndex': 1,
#                     'name': 'Cycles/Year',
#                     'nameLocation': 'center',
#                     'nameGap': 40,
#                     'min': 1
#                 }
#             ],
#             'series': []
#         }
#         self._chart = ui.echart(options).classes('w-full').style('height: 500px')
    
#     def update(self, histogram: Optional['FatigueHistogram'] = None):
#         """Update chart with histogram data."""
#         if not self._chart:
#             return
        
#         if histogram is None:
#             self.clear()
#             return
        
#         self._histogram = histogram
        
#         # Get combined data
#         combined_stress = getattr(histogram, 'stress_ranges_mpa', None)
#         combined_cycles = getattr(histogram, 'cycle_counts', None)
        
#         # Convert numpy arrays to lists
#         if hasattr(combined_stress, 'tolist'):
#             combined_stress = combined_stress.tolist()
#         if hasattr(combined_cycles, 'tolist'):
#             combined_cycles = combined_cycles.tolist()
        
#         if not combined_stress or not combined_cycles:
#             self.clear()
#             return
        
#         # Get original data if available
#         viv_stress = getattr(histogram, 'viv_stress_mpa', None)
#         viv_cycles = getattr(histogram, 'viv_cycles', None)
#         wm_stress = getattr(histogram, 'wm_stress_mpa', None)
#         wm_cycles = getattr(histogram, 'wm_cycles', None)
        
#         # Convert to lists
#         if viv_stress is not None and hasattr(viv_stress, 'tolist'):
#             viv_stress = viv_stress.tolist()
#         if viv_cycles is not None and hasattr(viv_cycles, 'tolist'):
#             viv_cycles = viv_cycles.tolist()
#         if wm_stress is not None and hasattr(wm_stress, 'tolist'):
#             wm_stress = wm_stress.tolist()
#         if wm_cycles is not None and hasattr(wm_cycles, 'tolist'):
#             wm_cycles = wm_cycles.tolist()
        
#         # Create category labels from combined stress bins (these are the rebinned values)
#         category_labels = [f'{s:.2f}' for s in combined_stress]
        
#         # Set same categories for both x-axes
#         self._chart.options['xAxis'][0]['data'] = category_labels
#         self._chart.options['xAxis'][1]['data'] = category_labels
        
#         series = []
        
#         # ===================================================================
#         # Map original VIV/WM data to combined bin categories
#         # ===================================================================
        
#         # Calculate bin width for mapping
#         bin_width = 0
#         if len(combined_stress) > 1:
#             sorted_stress = sorted(combined_stress)
#             diffs = [sorted_stress[i+1] - sorted_stress[i] for i in range(len(sorted_stress)-1)]
#             bin_width = sum(diffs) / len(diffs) if diffs else 0
        
#         # Map VIV data to category bins
#         viv_binned = [0.0] * len(combined_stress)
#         viv_count = 0
#         if viv_stress and viv_cycles:
#             for s, c in zip(viv_stress, viv_cycles):
#                 if c > 0:
#                     # Find which bin this stress belongs to
#                     best_idx = 0
#                     min_dist = float('inf')
#                     for i, bin_center in enumerate(combined_stress):
#                         dist = abs(s - bin_center)
#                         if dist < min_dist:
#                             min_dist = dist
#                             best_idx = i
#                     viv_binned[best_idx] += c
#                     viv_count += 1
        
#         # Map WM data to category bins
#         wm_binned = [0.0] * len(combined_stress)
#         wm_count = 0
#         if wm_stress and wm_cycles:
#             for s, c in zip(wm_stress, wm_cycles):
#                 if c > 0:
#                     best_idx = 0
#                     min_dist = float('inf')
#                     for i, bin_center in enumerate(combined_stress):
#                         dist = abs(s - bin_center)
#                         if dist < min_dist:
#                             min_dist = dist
#                             best_idx = i
#                     wm_binned[best_idx] += c
#                     wm_count += 1
        
#         # ===================================================================
#         # UPPER PANEL: Original VIV and WM (mapped to bins)
#         # ===================================================================
        
#         # VIV bars (red) - convert zeros to None for log scale
#         viv_values = [v if v > 0 else None for v in viv_binned]
#         series.append({
#             'name': 'VIV',
#             'type': 'bar',
#             'xAxisIndex': 0,
#             'yAxisIndex': 0,
#             'data': viv_values,
#             'barWidth': '40%',  # Half width for side-by-side
#             'barGap': '5%',     # Small gap between VIV and WM
#             'itemStyle': {
#                 'color': 'rgba(214, 39, 40, 0.85)',
#                 'borderColor': 'rgba(214, 39, 40, 1)',
#                 'borderWidth': 0.5
#             },
#             'z': 2
#         })
        
#         # WM bars (blue) - side by side with VIV
#         wm_values = [w if w > 0 else None for w in wm_binned]
#         series.append({
#             'name': 'Wave Motion',
#             'type': 'bar',
#             'xAxisIndex': 0,
#             'yAxisIndex': 0,
#             'data': wm_values,
#             'barWidth': '40%',  # Half width for side-by-side
#             'barGap': '5%',
#             'itemStyle': {
#                 'color': 'rgba(31, 119, 180, 0.85)',
#                 'borderColor': 'rgba(31, 119, 180, 1)',
#                 'borderWidth': 0.5
#             },
#             'z': 3
#         })
        
#         # ===================================================================
#         # LOWER PANEL: Combined histogram
#         # ===================================================================
        
#         # Combined values - convert zeros to None for log scale
#         combined_values = [c if c > 0 else None for c in combined_cycles]
        
#         series.append({
#             'name': 'Combined',
#             'type': 'bar',
#             'xAxisIndex': 1,
#             'yAxisIndex': 1,
#             'data': combined_values,
#             'barWidth': '100%',
#             'itemStyle': {
#                 'color': 'rgba(44, 160, 44, 0.85)',
#                 'borderColor': 'rgba(44, 160, 44, 1)',
#                 'borderWidth': 0.5
#             },
#             'z': 3
#         })
        
#         # Bin center dots (black) on top of combined bars
#         series.append({
#             'name': 'Bin Centers',
#             'type': 'scatter',
#             'xAxisIndex': 1,
#             'yAxisIndex': 1,
#             'data': combined_values,  # Same data, dots at bar tops
#             'symbol': 'circle',
#             'symbolSize': 5,
#             'itemStyle': {
#                 'color': '#000'
#             },
#             'z': 5
#         })
        
#         # ===================================================================
#         # UPDATE CHART OPTIONS
#         # ===================================================================
        
#         # Calculate statistics
#         total_cycles = sum(c for c in combined_cycles if c > 0)
#         combined_bins = sum(1 for c in combined_cycles if c > 0)
#         viv_bins = sum(1 for v in viv_binned if v > 0)
#         wm_bins = sum(1 for w in wm_binned if w > 0)
        
#         # Update titles
#         self._chart.options['title'][0]['text'] = f'Original: VIV ({viv_count} pts -> {viv_bins} bins) & Wave Motion ({wm_count} pts -> {wm_bins} bins)'
#         bw_text = f'BW={bin_width:.2f} MPa' if bin_width > 0 else ''
#         self._chart.options['title'][1]['text'] = f'Combined: {combined_bins} bins | {total_cycles:.2e} cycles/year | {bw_text}'
        
#         # Update legend
#         self._chart.options['legend'] = {
#             'data': ['VIV', 'Wave Motion', 'Combined', 'Bin Centers'],
#             'top': 25,
#             'selected': {
#                 'VIV': True,
#                 'Wave Motion': True,
#                 'Combined': True,
#                 'Bin Centers': True
#             }
#         }
        
#         self._chart.options['series'] = series
#         self._chart.options['graphic'] = []
#         self._chart.update()
        
#         logger.debug(f"Histogram chart updated: {combined_bins} combined bins")
    
#     def update_data(self, histogram: Optional['FatigueHistogram'] = None):
#         """Alias for update method."""
#         self.update(histogram)
    
#     def clear(self):
#         """Clear the chart."""
#         if not self._chart:
#             return
        
#         self._histogram = None
#         self._chart.options['title'][0]['text'] = 'Original: VIV & Wave Motion'
#         self._chart.options['title'][1]['text'] = 'Combined Stress Histogram'
#         self._chart.options['xAxis'][0]['data'] = []
#         self._chart.options['xAxis'][1]['data'] = []
#         self._chart.options['series'] = []
#         self._chart.options['graphic'] = [{
#             'type': 'text',
#             'left': 'center',
#             'top': 'middle',
#             'style': {
#                 'text': 'Load histogram data to see distribution',
#                 'fontSize': 14,
#                 'fill': '#999'
#             }
#         }]
#         self._chart.update()






# # app/screens/fatigue/single/components/results/histogram_chart.py
# """
# Fatigue histogram visualization chart.

# Two-panel display matching MATLAB:
# - Upper: Original VIV (red) and WM (blue) histograms
# - Lower: Combined/rebinned histogram (green)

# Both panels share same x-axis categories and zoom slider.
# """

# from typing import Optional, TYPE_CHECKING
# from nicegui import ui
# import logging

# if TYPE_CHECKING:
#     from app.services.fatigue.types import FatigueHistogram

# logger = logging.getLogger(__name__)


# class HistogramChart:
#     """Chart showing fatigue stress histogram with original and combined data."""
    
#     def __init__(self):
#         self._chart: Optional[ui.echart] = None
#         self._histogram: Optional['FatigueHistogram'] = None
#         self._build_ui()
    
#     def _build_ui(self):
#         """Build initial empty chart with two panels."""
#         options = {
#             'animation': True,
#             'title': [
#                 {
#                     'text': 'Original: VIV & Wave Motion',
#                     'left': 'center',
#                     'top': 5,
#                     'textStyle': {'fontSize': 13}
#                 },
#                 {
#                     'text': 'Combined Stress Histogram',
#                     'left': 'center',
#                     'top': '50%',
#                     'textStyle': {'fontSize': 13}
#                 }
#             ],
#             'tooltip': {
#                 'show': True,
#                 'trigger': 'axis',
#                 'axisPointer': {'type': 'shadow'}
#             },
#             'legend': {
#                 'data': ['VIV', 'Wave Motion', 'Combined'],
#                 'top': 25
#             },
#             'toolbox': {
#                 'feature': {
#                     'dataZoom': {
#                         'yAxisIndex': 'none',
#                         'title': {'zoom': 'Zoom', 'back': 'Reset'}
#                     },
#                     'restore': {'title': 'Reset'},
#                 },
#                 'right': 20,
#                 'top': 5
#             },
#             'dataZoom': [
#                 {
#                     'type': 'slider',
#                     'xAxisIndex': [0, 1],  # Control BOTH x-axes together
#                     'top': '43%',  # Middle between panels
#                     'height': 20,
#                     'start': 0,
#                     'end': 100,
#                     'borderColor': '#ccc',
#                     'fillerColor': 'rgba(44, 160, 44, 0.2)',
#                     'handleStyle': {'color': '#2ca02c'}
#                 },
#                 {
#                     'type': 'inside',
#                     'xAxisIndex': [0, 1],
#                     'start': 0,
#                     'end': 100
#                 }
#             ],
#             'grid': [
#                 {  # Upper grid - Original data
#                     'left': 60,
#                     'right': 20,
#                     'top': 50,
#                     'height': '30%'
#                 },
#                 {  # Lower grid - Combined data
#                     'left': 60,
#                     'right': 20,
#                     'top': '55%',
#                     'height': '35%'
#                 }
#             ],
#             'xAxis': [
#                 {  # Upper x-axis - category, labels hidden
#                     'type': 'category',
#                     'gridIndex': 0,
#                     'data': [],
#                     'axisLabel': {'show': False},
#                     'axisTick': {'show': False}
#                 },
#                 {  # Lower x-axis - category with labels
#                     'type': 'category',
#                     'gridIndex': 1,
#                     'name': 'Stress Range (MPa)',
#                     'nameLocation': 'center',
#                     'nameGap': 35,
#                     'data': [],
#                     'axisLabel': {
#                         'rotate': 45,
#                         'fontSize': 9,
#                         'interval': 'auto'
#                     }
#                 }
#             ],
#             'yAxis': [
#                 {  # Upper y-axis
#                     'type': 'log',
#                     'gridIndex': 0,
#                     'name': 'Cycles/Year',
#                     'nameLocation': 'center',
#                     'nameGap': 40,
#                     'min': 1
#                 },
#                 {  # Lower y-axis
#                     'type': 'log',
#                     'gridIndex': 1,
#                     'name': 'Cycles/Year',
#                     'nameLocation': 'center',
#                     'nameGap': 40,
#                     'min': 1
#                 }
#             ],
#             'series': []
#         }
#         self._chart = ui.echart(options).classes('w-full').style('height: 500px')
    
#     def update(self, histogram: Optional['FatigueHistogram'] = None):
#         """Update chart with histogram data."""
#         if not self._chart:
#             return
        
#         if histogram is None:
#             self.clear()
#             return
        
#         self._histogram = histogram
        
#         # Get combined data
#         combined_stress = getattr(histogram, 'stress_ranges_mpa', None)
#         combined_cycles = getattr(histogram, 'cycle_counts', None)
        
#         # Convert numpy arrays to lists
#         if hasattr(combined_stress, 'tolist'):
#             combined_stress = combined_stress.tolist()
#         if hasattr(combined_cycles, 'tolist'):
#             combined_cycles = combined_cycles.tolist()
        
#         if not combined_stress or not combined_cycles:
#             self.clear()
#             return
        
#         # Get original data if available
#         viv_stress = getattr(histogram, 'viv_stress_mpa', None)
#         viv_cycles = getattr(histogram, 'viv_cycles', None)
#         wm_stress = getattr(histogram, 'wm_stress_mpa', None)
#         wm_cycles = getattr(histogram, 'wm_cycles', None)
        
#         # Convert to lists
#         if viv_stress is not None and hasattr(viv_stress, 'tolist'):
#             viv_stress = viv_stress.tolist()
#         if viv_cycles is not None and hasattr(viv_cycles, 'tolist'):
#             viv_cycles = viv_cycles.tolist()
#         if wm_stress is not None and hasattr(wm_stress, 'tolist'):
#             wm_stress = wm_stress.tolist()
#         if wm_cycles is not None and hasattr(wm_cycles, 'tolist'):
#             wm_cycles = wm_cycles.tolist()
        
#         # Create category labels from combined stress bins (these are the rebinned values)
#         category_labels = [f'{s:.2f}' for s in combined_stress]
        
#         # Set same categories for both x-axes
#         self._chart.options['xAxis'][0]['data'] = category_labels
#         self._chart.options['xAxis'][1]['data'] = category_labels
        
#         series = []
        
#         # ===================================================================
#         # Map original VIV/WM data to combined bin categories
#         # ===================================================================
        
#         # Calculate bin width for mapping
#         bin_width = 0
#         if len(combined_stress) > 1:
#             sorted_stress = sorted(combined_stress)
#             diffs = [sorted_stress[i+1] - sorted_stress[i] for i in range(len(sorted_stress)-1)]
#             bin_width = sum(diffs) / len(diffs) if diffs else 0
        
#         # Map VIV data to category bins
#         viv_binned = [0.0] * len(combined_stress)
#         viv_count = 0
#         if viv_stress and viv_cycles:
#             for s, c in zip(viv_stress, viv_cycles):
#                 if c > 0:
#                     # Find which bin this stress belongs to
#                     best_idx = 0
#                     min_dist = float('inf')
#                     for i, bin_center in enumerate(combined_stress):
#                         dist = abs(s - bin_center)
#                         if dist < min_dist:
#                             min_dist = dist
#                             best_idx = i
#                     viv_binned[best_idx] += c
#                     viv_count += 1
        
#         # Map WM data to category bins
#         wm_binned = [0.0] * len(combined_stress)
#         wm_count = 0
#         if wm_stress and wm_cycles:
#             for s, c in zip(wm_stress, wm_cycles):
#                 if c > 0:
#                     best_idx = 0
#                     min_dist = float('inf')
#                     for i, bin_center in enumerate(combined_stress):
#                         dist = abs(s - bin_center)
#                         if dist < min_dist:
#                             min_dist = dist
#                             best_idx = i
#                     wm_binned[best_idx] += c
#                     wm_count += 1
        
#         # ===================================================================
#         # UPPER PANEL: Original VIV and WM (mapped to bins)
#         # ===================================================================
        
#         # VIV bars (red) - convert zeros to None for log scale
#         viv_values = [v if v > 0 else None for v in viv_binned]
#         series.append({
#             'name': 'VIV',
#             'type': 'bar',
#             'xAxisIndex': 0,
#             'yAxisIndex': 0,
#             'data': viv_values,
#             'barWidth': '40%',  # Half width for side-by-side
#             'barGap': '5%',     # Small gap between VIV and WM
#             'itemStyle': {
#                 'color': 'rgba(214, 39, 40, 0.85)',
#                 'borderColor': 'rgba(214, 39, 40, 1)',
#                 'borderWidth': 0.5
#             },
#             'z': 2
#         })
        
#         # WM bars (blue) - side by side with VIV
#         wm_values = [w if w > 0 else None for w in wm_binned]
#         series.append({
#             'name': 'Wave Motion',
#             'type': 'bar',
#             'xAxisIndex': 0,
#             'yAxisIndex': 0,
#             'data': wm_values,
#             'barWidth': '40%',  # Half width for side-by-side
#             'barGap': '5%',
#             'itemStyle': {
#                 'color': 'rgba(31, 119, 180, 0.85)',
#                 'borderColor': 'rgba(31, 119, 180, 1)',
#                 'borderWidth': 0.5
#             },
#             'z': 3
#         })
        
#         # ===================================================================
#         # LOWER PANEL: Combined histogram
#         # ===================================================================
        
#         # Combined values - convert zeros to None for log scale
#         combined_values = [c if c > 0 else None for c in combined_cycles]
        
#         series.append({
#             'name': 'Combined',
#             'type': 'bar',
#             'xAxisIndex': 1,
#             'yAxisIndex': 1,
#             'data': combined_values,
#             'barWidth': '100%',
#             'itemStyle': {
#                 'color': 'rgba(44, 160, 44, 0.85)',
#                 'borderColor': 'rgba(44, 160, 44, 1)',
#                 'borderWidth': 0.5
#             },
#             'z': 3
#         })
        
#         # Bin center dots (black) on top of combined bars
#         series.append({
#             'name': 'Bin Centers',
#             'type': 'scatter',
#             'xAxisIndex': 1,
#             'yAxisIndex': 1,
#             'data': combined_values,  # Same data, dots at bar tops
#             'symbol': 'circle',
#             'symbolSize': 5,
#             'itemStyle': {
#                 'color': '#000'
#             },
#             'z': 5
#         })
        
#         # ===================================================================
#         # UPDATE CHART OPTIONS
#         # ===================================================================
        
#         # Calculate statistics
#         total_cycles = sum(c for c in combined_cycles if c > 0)
#         combined_bins = sum(1 for c in combined_cycles if c > 0)
#         viv_bins = sum(1 for v in viv_binned if v > 0)
#         wm_bins = sum(1 for w in wm_binned if w > 0)
        
#         # Update titles
#         self._chart.options['title'][0]['text'] = f'Original: VIV ({viv_count} pts -> {viv_bins} bins) & Wave Motion ({wm_count} pts -> {wm_bins} bins)'
#         bw_text = f'BW={bin_width:.2f} MPa' if bin_width > 0 else ''
#         self._chart.options['title'][1]['text'] = f'Combined: {combined_bins} bins | {total_cycles:.2e} cycles/year | {bw_text}'
        
#         # Update legend
#         self._chart.options['legend'] = {
#             'data': ['VIV', 'Wave Motion', 'Combined', 'Bin Centers'],
#             'top': 25,
#             'selected': {
#                 'VIV': True,
#                 'Wave Motion': True,
#                 'Combined': True,
#                 'Bin Centers': True
#             }
#         }
        
#         self._chart.options['series'] = series
#         self._chart.options['graphic'] = []
#         self._chart.update()
        
#         logger.debug(f"Histogram chart updated: {combined_bins} combined bins")
    
#     def update_data(self, histogram: Optional['FatigueHistogram'] = None):
#         """Alias for update method."""
#         self.update(histogram)
    
#     def clear(self):
#         """Clear the chart."""
#         if not self._chart:
#             return
        
#         self._histogram = None
#         self._chart.options['title'][0]['text'] = 'Original: VIV & Wave Motion'
#         self._chart.options['title'][1]['text'] = 'Combined Stress Histogram'
#         self._chart.options['xAxis'][0]['data'] = []
#         self._chart.options['xAxis'][1]['data'] = []
#         self._chart.options['series'] = []
#         self._chart.options['graphic'] = [{
#             'type': 'text',
#             'left': 'center',
#             'top': 'middle',
#             'style': {
#                 'text': 'Load histogram data to see distribution',
#                 'fontSize': 14,
#                 'fill': '#999'
#             }
#         }]
#         self._chart.update()





# app/screens/fatigue/single/components/results/histogram_chart.py
"""
Fatigue histogram visualization chart.

Two-panel display matching MATLAB:
- Upper: Original VIV (red) and WM (blue) histograms
- Lower: Combined/rebinned histogram (green)

Both panels share same x-axis categories and zoom slider.
"""

from typing import Optional, TYPE_CHECKING
from nicegui import ui
import logging

if TYPE_CHECKING:
    from app.services.fatigue.types import FatigueHistogram

logger = logging.getLogger(__name__)


class HistogramChart:
    """Chart showing fatigue stress histogram with original and combined data."""
    
    def __init__(self):
        self._chart: Optional[ui.echart] = None
        self._histogram: Optional['FatigueHistogram'] = None
        self._build_ui()
    
    def _build_ui(self):
        """Build initial empty chart with two panels."""
        options = {
            'animation': True,
            'title': [
                {
                    'text': 'Original: VIV & Wave Motion',
                    'left': 'center',
                    'top': 5,
                    'textStyle': {'fontSize': 13}
                },
                {
                    'text': 'Combined Stress Histogram',
                    'left': 'center',
                    'top': '50%',
                    'textStyle': {'fontSize': 13}
                }
            ],
            'tooltip': {
                'show': True,
                'trigger': 'axis',
                'axisPointer': {'type': 'shadow'}
            },
            'legend': {
                'data': ['VIV', 'Wave Motion', 'Combined'],
                'top': 25
            },
            'toolbox': {
                'feature': {
                    'dataZoom': {
                        'yAxisIndex': 'none',
                        'title': {'zoom': 'Zoom', 'back': 'Reset'}
                    },
                    'restore': {'title': 'Reset'},
                },
                'right': 20,
                'top': 5
            },
            'dataZoom': [
                {
                    'type': 'slider',
                    'xAxisIndex': [0, 1],  # Control BOTH x-axes together
                    'top': '43%',  # Middle between panels
                    'height': 20,
                    'start': 0,
                    'end': 100,
                    'borderColor': '#ccc',
                    'fillerColor': 'rgba(44, 160, 44, 0.2)',
                    'handleStyle': {'color': '#2ca02c'}
                },
                {
                    'type': 'inside',
                    'xAxisIndex': [0, 1],
                    'start': 0,
                    'end': 100
                }
            ],
            'grid': [
                {  # Upper grid - Original data
                    'left': 100,
                    'right': 40,
                    'top': 50,
                    'height': '28%'
                },
                {  # Lower grid - Combined data
                    'left': 100,
                    'right': 40,
                    'top': '57%',
                    'height': '33%'
                }
            ],
            'xAxis': [
                {  # Upper x-axis - category, labels shown
                    'type': 'category',
                    'gridIndex': 0,
                    'data': [],
                    'axisLabel': {
                        'show': True,
                        'rotate': 45,
                        'fontSize': 8,
                        'interval': 'auto'
                    },
                    'axisTick': {'show': True}
                },
                {  # Lower x-axis - category with labels
                    'type': 'category',
                    'gridIndex': 1,
                    'name': 'Stress Range (MPa)',
                    'nameLocation': 'center',
                    'nameGap': 35,
                    'data': [],
                    'axisLabel': {
                        'rotate': 45,
                        'fontSize': 9,
                        'interval': 'auto'
                    }
                }
            ],
            'yAxis': [
                {  # Upper y-axis
                    'type': 'log',
                    'gridIndex': 0,
                    'name': 'Cycles/Year',
                    'nameLocation': 'center',
                    'nameGap': 55,
                    'min': 1
                },
                {  # Lower y-axis
                    'type': 'log',
                    'gridIndex': 1,
                    'name': 'Cycles/Year',
                    'nameLocation': 'center',
                    'nameGap': 55,
                    'min': 1
                }
            ],
            'series': []
        }
        self._chart = ui.echart(options).classes('w-full').style('height: 820px')
    
    def update(self, histogram: Optional['FatigueHistogram'] = None):
        """Update chart with histogram data."""
        if not self._chart:
            return
        
        if histogram is None:
            self.clear()
            return
        
        self._histogram = histogram
        
        # Get combined data
        combined_stress = getattr(histogram, 'stress_ranges_mpa', None)
        combined_cycles = getattr(histogram, 'cycle_counts', None)
        
        # Convert numpy arrays to lists
        if hasattr(combined_stress, 'tolist'):
            combined_stress = combined_stress.tolist()
        if hasattr(combined_cycles, 'tolist'):
            combined_cycles = combined_cycles.tolist()
        
        if not combined_stress or not combined_cycles:
            self.clear()
            return
        
        # Get original data if available
        viv_stress = getattr(histogram, 'viv_stress_mpa', None)
        viv_cycles = getattr(histogram, 'viv_cycles', None)
        wm_stress = getattr(histogram, 'wm_stress_mpa', None)
        wm_cycles = getattr(histogram, 'wm_cycles', None)
        
        # Convert to lists
        if viv_stress is not None and hasattr(viv_stress, 'tolist'):
            viv_stress = viv_stress.tolist()
        if viv_cycles is not None and hasattr(viv_cycles, 'tolist'):
            viv_cycles = viv_cycles.tolist()
        if wm_stress is not None and hasattr(wm_stress, 'tolist'):
            wm_stress = wm_stress.tolist()
        if wm_cycles is not None and hasattr(wm_cycles, 'tolist'):
            wm_cycles = wm_cycles.tolist()
        
        # Create category labels from combined stress bins (these are the rebinned values)
        category_labels = [f'{s:.2f}' for s in combined_stress]
        
        # Set same categories for both x-axes
        self._chart.options['xAxis'][0]['data'] = category_labels
        self._chart.options['xAxis'][1]['data'] = category_labels
        
        series = []
        
        # ===================================================================
        # Map original VIV/WM data to combined bin categories
        # ===================================================================
        
        # Calculate bin width for mapping
        bin_width = 0
        if len(combined_stress) > 1:
            sorted_stress = sorted(combined_stress)
            diffs = [sorted_stress[i+1] - sorted_stress[i] for i in range(len(sorted_stress)-1)]
            bin_width = sum(diffs) / len(diffs) if diffs else 0
        
        # Map VIV data to category bins
        viv_binned = [0.0] * len(combined_stress)
        viv_count = 0
        if viv_stress and viv_cycles:
            for s, c in zip(viv_stress, viv_cycles):
                if c > 0:
                    # Find which bin this stress belongs to
                    best_idx = 0
                    min_dist = float('inf')
                    for i, bin_center in enumerate(combined_stress):
                        dist = abs(s - bin_center)
                        if dist < min_dist:
                            min_dist = dist
                            best_idx = i
                    viv_binned[best_idx] += c
                    viv_count += 1
        
        # Map WM data to category bins
        wm_binned = [0.0] * len(combined_stress)
        wm_count = 0
        if wm_stress and wm_cycles:
            for s, c in zip(wm_stress, wm_cycles):
                if c > 0:
                    best_idx = 0
                    min_dist = float('inf')
                    for i, bin_center in enumerate(combined_stress):
                        dist = abs(s - bin_center)
                        if dist < min_dist:
                            min_dist = dist
                            best_idx = i
                    wm_binned[best_idx] += c
                    wm_count += 1
        
        # ===================================================================
        # UPPER PANEL: Original VIV and WM (mapped to bins)
        # ===================================================================
        
        # VIV bars (red) - convert zeros to None for log scale
        viv_values = [v if v > 0 else None for v in viv_binned]
        series.append({
            'name': 'VIV',
            'type': 'bar',
            'xAxisIndex': 0,
            'yAxisIndex': 0,
            'data': viv_values,
            'barWidth': '38%',  # Slightly less than half for gap
            'barGap': '10%',    # Gap between VIV and WM bars
            'barCategoryGap': '15%',  # Gap between bin categories
            'itemStyle': {
                'color': 'rgba(214, 39, 40, 0.85)',
                'borderColor': 'rgba(214, 39, 40, 1)',
                'borderWidth': 0.5
            },
            'z': 2
        })
        
        # WM bars (blue) - side by side with VIV
        wm_values = [w if w > 0 else None for w in wm_binned]
        series.append({
            'name': 'Wave Motion',
            'type': 'bar',
            'xAxisIndex': 0,
            'yAxisIndex': 0,
            'data': wm_values,
            'barWidth': '38%',
            'barGap': '10%',
            'barCategoryGap': '15%',
            'itemStyle': {
                'color': 'rgba(31, 119, 180, 0.85)',
                'borderColor': 'rgba(31, 119, 180, 1)',
                'borderWidth': 0.5
            },
            'z': 3
        })
        
        # ===================================================================
        # LOWER PANEL: Combined histogram
        # ===================================================================
        
        # Combined values - convert zeros to None for log scale
        combined_values = [c if c > 0 else None for c in combined_cycles]
        
        series.append({
            'name': 'Combined',
            'type': 'bar',
            'xAxisIndex': 1,
            'yAxisIndex': 1,
            'data': combined_values,
            'barWidth': '72%',  # Slight gap between bars
            'barCategoryGap': '8%',  # Small gap between bins
            'itemStyle': {
                'color': 'rgba(44, 160, 44, 0.85)',
                'borderColor': 'rgba(44, 160, 44, 1)',
                'borderWidth': 0.5
            },
            'z': 3
        })
        
        # Bin center dots (black) on top of combined bars
        series.append({
            'name': 'Bin Centers',
            'type': 'scatter',
            'xAxisIndex': 1,
            'yAxisIndex': 1,
            'data': combined_values,  # Same data, dots at bar tops
            'symbol': 'circle',
            'symbolSize': 5,
            'itemStyle': {
                'color': '#000'
            },
            'z': 5
        })
        
        # ===================================================================
        # UPDATE CHART OPTIONS
        # ===================================================================
        
        # Calculate statistics
        total_cycles = sum(c for c in combined_cycles if c > 0)
        combined_bins = sum(1 for c in combined_cycles if c > 0)
        viv_bins = sum(1 for v in viv_binned if v > 0)
        wm_bins = sum(1 for w in wm_binned if w > 0)
        
        # Update titles
        self._chart.options['title'][0]['text'] = f'Original: VIV ({viv_count} pts -> {viv_bins} bins) & Wave Motion ({wm_count} pts -> {wm_bins} bins)'
        bw_text = f'BW={bin_width:.2f} MPa' if bin_width > 0 else ''
        self._chart.options['title'][1]['text'] = f'Combined: {combined_bins} bins | {total_cycles:.2e} cycles/year | {bw_text}'
        
        # Update legend
        self._chart.options['legend'] = {
            'data': ['VIV', 'Wave Motion', 'Combined', 'Bin Centers'],
            'top': 25,
            'selected': {
                'VIV': True,
                'Wave Motion': True,
                'Combined': True,
                'Bin Centers': True
            }
        }
        
        self._chart.options['series'] = series
        self._chart.options['graphic'] = []
        self._chart.update()
        
        logger.debug(f"Histogram chart updated: {combined_bins} combined bins")
    
    def update_data(self, histogram: Optional['FatigueHistogram'] = None):
        """Alias for update method."""
        self.update(histogram)
    
    def clear(self):
        """Clear the chart."""
        if not self._chart:
            return
        
        self._histogram = None
        self._chart.options['title'][0]['text'] = 'Original: VIV & Wave Motion'
        self._chart.options['title'][1]['text'] = 'Combined Stress Histogram'
        self._chart.options['xAxis'][0]['data'] = []
        self._chart.options['xAxis'][1]['data'] = []
        self._chart.options['series'] = []
        self._chart.options['graphic'] = [{
            'type': 'text',
            'left': 'center',
            'top': 'middle',
            'style': {
                'text': 'Load histogram data to see distribution',
                'fontSize': 14,
                'fill': '#999'
            }
        }]
        self._chart.update()