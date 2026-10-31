# # app/screens/fatigue/batch/components/results_summary.py
# """Results summary component."""

# from nicegui import ui
# from typing import TYPE_CHECKING
# import plotly.graph_objects as go

# if TYPE_CHECKING:
#     from ..state import FatigueBatchState
#     from ..handlers import FatigueBatchHandlers


# class ResultsSummary:
#     """Summary statistics and charts for batch results."""
    
#     def __init__(self, state: 'FatigueBatchState', handlers: 'FatigueBatchHandlers'):
#         self.state = state
#         self.handlers = handlers
#         self._container = None
#         self._build()
    
#     def _build(self):
#         self._container = ui.column().classes('w-full')
#         self._rebuild()
    
#     def _rebuild(self):
#         self._container.clear()
        
#         with self._container:
#             with ui.card().classes('w-full'):
#                 ui.label('Results Summary').classes('text-lg font-bold')
                
#                 stats = self.state.stats
#                 if not stats or stats.get('total', 0) == 0:
#                     ui.label('No results yet').classes('text-grey italic')
#                     return
                
#                 # Status counts
#                 with ui.row().classes('w-full gap-4 py-4'):
#                     self._stat_box('Total', stats.get('total', 0), 'grey')
#                     self._stat_box('Complete', stats.get('completed', 0), 'green')
#                     self._stat_box('Pending', stats.get('pending', 0), 'blue')
#                     self._stat_box('Errors', stats.get('error', 0), 'red')
                
#                 ui.separator()
                
#                 # Life statistics
#                 if stats.get('completed', 0) > 0:
#                     ui.label('Fatigue Life Statistics').classes('font-bold text-sm mt-2')
                    
#                     with ui.row().classes('w-full gap-4'):
#                         with ui.column():
#                             ui.label('Minimum').classes('text-xs text-grey')
#                             min_life = stats.get('min_life_years')
#                             color = 'text-red' if min_life and min_life < 10 else ''
#                             ui.label(f"{min_life:.1f} years" if min_life else '-').classes(f'font-bold {color}')
                        
#                         with ui.column():
#                             ui.label('Average').classes('text-xs text-grey')
#                             ui.label(f"{stats.get('mean_life_years', 0):.1f} years").classes('font-bold')
                        
#                         with ui.column():
#                             ui.label('Maximum').classes('text-xs text-grey')
#                             ui.label(f"{stats.get('max_life_years', 0):.1f} years").classes('font-bold')
                    
#                     # Failure modes chart
#                     modes = stats.get('failure_modes', {})
#                     if modes:
#                         ui.label('Failure Modes').classes('font-bold text-sm mt-4')
                        
#                         fig = go.Figure(data=[
#                             go.Pie(
#                                 labels=list(modes.keys()),
#                                 values=list(modes.values()),
#                                 hole=0.4
#                             )
#                         ])
#                         fig.update_layout(
#                             margin=dict(l=20, r=20, t=20, b=20),
#                             height=200,
#                             showlegend=True,
#                             legend=dict(orientation='h', y=-0.1)
#                         )
#                         ui.plotly(fig).classes('w-full')
                    
#                     # Life distribution histogram
#                     ui.label('Life Distribution').classes('font-bold text-sm mt-4')
                    
#                     lives = [j.remaining_life for j in self.state.joints 
#                             if j.remaining_life is not None]
                    
#                     if lives:
#                         fig = go.Figure(data=[
#                             go.Histogram(x=lives, nbinsx=20, marker_color='steelblue')
#                         ])
#                         fig.update_layout(
#                             xaxis_title='Remaining Life (years)',
#                             yaxis_title='Count',
#                             margin=dict(l=40, r=20, t=20, b=40),
#                             height=200,
#                         )
#                         # Add reference lines
#                         fig.add_vline(x=10, line_dash='dash', line_color='red',
#                                      annotation_text='10 yr')
#                         fig.add_vline(x=25, line_dash='dash', line_color='orange',
#                                      annotation_text='25 yr')
                        
#                         ui.plotly(fig).classes('w-full')
    
#     def _stat_box(self, label: str, value: int, color: str):
#         with ui.column().classes('items-center'):
#             ui.label(str(value)).classes(f'text-2xl font-bold text-{color}')
#             ui.label(label).classes('text-xs text-grey')
    
#     def refresh(self):
#         self._rebuild()









# app/screens/fatigue/batch/components/results_summary.py
"""Results summary component."""

from nicegui import ui
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..state import FatigueBatchState
    from ..handlers import FatigueBatchHandlers


class ResultsSummary:
    """Summary statistics and mini charts for batch results."""
    
    def __init__(self, state: 'FatigueBatchState', handlers: 'FatigueBatchHandlers'):
        self.state = state
        self.handlers = handlers
        self._container = None
        self._build()
    
    def _build(self):
        self._container = ui.column().classes('w-full')
        self._rebuild()
    
    def _rebuild(self):
        self._container.clear()
        
        if self.state.complete_count == 0:
            self._container.classes(add='hidden')
            return
        
        self._container.classes(remove='hidden')

        with self._container:
            # Don't show if no results
            # if self.state.complete_count == 0:
            #     return
            
            # with ui.card().classes('w-full').props('flat bordered'):
            with ui.card().classes('w-full mb-2').props('flat bordered'):
                ui.label('Results Summary').classes('font-bold text-sm')
                
                # ===========================================================
                # STATUS COUNTS
                # ===========================================================
                with ui.row().classes('w-full justify-around py-2'):
                    self._stat_box('Total', self.state.total_count, 'grey')
                    self._stat_box('Complete', self.state.complete_count, 'green')
                    self._stat_box('Pending', self.state.pending_count, 'blue')
                    if self.state.stale_count > 0:
                        self._stat_box('Stale', self.state.stale_count, 'orange')
                
                ui.separator()
                
                # ===========================================================
                # LIFE STATISTICS
                # ===========================================================
                stats = self.state.life_statistics
                
                if stats:
                    ui.label('Fatigue Life').classes('text-xs font-bold text-gray-500 uppercase mt-2')
                    
                    with ui.row().classes('w-full gap-4 mt-1'):
                        # Minimum (often critical)
                        with ui.column().classes('gap-0'):
                            ui.label('Minimum').classes('text-xs text-gray-400')
                            min_life = stats.get('min', 0)
                            min_color = 'text-red-600 font-bold' if min_life < 10 else 'text-orange-600' if min_life < 25 else ''
                            ui.label(f'{min_life:.1f} yr').classes(f'font-mono {min_color}')
                        
                        # Average
                        with ui.column().classes('gap-0'):
                            ui.label('Average').classes('text-xs text-gray-400')
                            ui.label(f'{stats.get("mean", 0):.1f} yr').classes('font-mono')
                        
                        # Maximum
                        with ui.column().classes('gap-0'):
                            ui.label('Maximum').classes('text-xs text-gray-400')
                            ui.label(f'{stats.get("max", 0):.1f} yr').classes('font-mono')
                    
                    # Warning counts
                    below_10 = stats.get('below_10', 0)
                    below_25 = stats.get('below_25', 0)
                    
                    if below_10 > 0 or below_25 > 0:
                        with ui.row().classes('w-full gap-2 mt-2'):
                            if below_10 > 0:
                                ui.badge(f'{below_10} < 10 yr', color='red').props('outline')
                            if below_25 > below_10:
                                ui.badge(f'{below_25 - below_10} < 25 yr', color='orange').props('outline')
                
                ui.separator()
                
                # ===========================================================
                # FAILURE MODES
                # ===========================================================
                modes = self.state.failure_mode_counts
                
                if modes:
                    ui.label('Failure Modes').classes('text-xs font-bold text-gray-500 uppercase mt-2')
                    
                    # Simple bar representation
                    total = sum(modes.values())
                    
                    for mode, count in sorted(modes.items(), key=lambda x: -x[1]):
                        pct = count / total * 100
                        
                        with ui.row().classes('w-full items-center gap-2 mt-1'):
                            ui.label(mode).classes('text-xs w-24 truncate')
                            
                            # Mini progress bar
                            with ui.element('div').classes('flex-grow h-3 bg-gray-200 rounded overflow-hidden'):
                                color = self._get_mode_color(mode)
                                ui.element('div').classes(f'h-full bg-{color}').style(f'width: {pct}%')
                            
                            ui.label(f'{count}').classes('text-xs text-gray-500 w-6 text-right')
                
                # ===========================================================
                # ERRORS (if any from last run)
                # ===========================================================
                if self.state.run_errors:
                    ui.separator()
                    
                    with ui.expansion('Errors', icon='error', value=False).classes('w-full'):
                        for err in self.state.run_errors[:10]:
                            with ui.row().classes('w-full items-start gap-1'):
                                ui.icon('error', size='xs', color='negative')
                                with ui.column().classes('gap-0'):
                                    ui.label(err.get('name', '?')).classes('text-xs font-bold')
                                    ui.label(err.get('error', 'Unknown')).classes('text-xs text-gray-500')
                        
                        if len(self.state.run_errors) > 10:
                            ui.label(f'... and {len(self.state.run_errors) - 10} more').classes(
                                'text-xs text-gray-400'
                            )
    
    def _stat_box(self, label: str, value: int, color: str):
        """Create a stat box."""
        with ui.column().classes('items-center'):
            ui.label(str(value)).classes(f'text-xl font-bold text-{color}-600')
            ui.label(label).classes('text-xs text-gray-400')
    
    def _get_mode_color(self, mode: str) -> str:
        """Get color for failure mode."""
        mode_lower = mode.lower()
        if 'fad' in mode_lower or 'fracture' in mode_lower:
            return 'red-500'
        elif 'through' in mode_lower:
            return 'orange-500'
        elif 'max_years' in mode_lower or 'years' in mode_lower:
            return 'green-500'
        else:
            return 'blue-500'
    
    def refresh(self):
        """Refresh summary."""
        self._rebuild()