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
