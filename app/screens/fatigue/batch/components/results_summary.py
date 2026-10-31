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
