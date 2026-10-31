# app/screens/batch/components/stats_panel.py
from nicegui import ui

class StatsPanel:
    """Stats panel matching dashboard style."""
    
    def __init__(self, ctx, state, container):
        self.ctx = ctx
        self.state = state
        self.container = container
        
    def refresh(self):
        self.container.clear()
        
        batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
        if not batch:
            return
            
        items = batch.get('items', [])
        total = len(items)
        
        stats = {
            'complete': sum(1 for i in items if i['status'] == 'complete'),
            'processing': sum(1 for i in items if i['status'] == 'processing'),
            'pending': sum(1 for i in items if i['status'] == 'pending'),
            'error': sum(1 for i in items if i['status'] == 'error'),
        }
        
        pct = (stats['complete'] / total * 100) if total > 0 else 0
        
        with self.container:
            with ui.element('div').classes('w-full bg-white border border-slate-200 rounded-md px-6 py-4'):
                with ui.row().classes('items-center gap-8 w-full'):
                    # File count (dashboard hero-stat style)
                    with ui.row().classes('items-baseline gap-1.5'):
                        ui.label(str(total)).classes('text-2xl font-bold text-gray-900')
                        ui.label('files').classes('text-sm text-gray-500')
                    
                    # Segmented bar with percentage
                    with ui.row().classes('flex-1 items-center gap-4'):
                        with ui.element('div').classes('flex-1'):
                            self._render_segmented_bar(stats, total)
                        ui.label(f'{pct:.0f}%').classes('text-sm font-semibold text-gray-600 min-w-[40px] text-right')
                    
                    # Status indicators (dashboard hero-stat-icon style)
                    with ui.row().classes('items-center gap-4'):
                        self._status_indicator(stats['complete'], 'check_circle', '#22c55e', '#dcfce7', 'Complete')
                        self._status_indicator(stats['processing'], 'sync', '#3b82f6', '#dbeafe', 'Processing', spin=stats['processing'] > 0)
                        self._status_indicator(stats['pending'], 'schedule', '#f97316', '#ffedd5', 'Pending')
                        self._status_indicator(stats['error'], 'error', '#ef4444', '#fee2e2', 'Errors')
    
    def _render_segmented_bar(self, stats: dict, total: int):
        """Segmented progress bar."""
        if total == 0:
            ui.element('div').classes('w-full h-2 bg-gray-100 rounded-full')
            return
        
        segments = [
            (stats['complete'], '#22c55e', 'Complete'),
            (stats['processing'], '#3b82f6', 'Processing'),
            (stats['pending'], '#f97316', 'Pending'),
            (stats['error'], '#ef4444', 'Errors'),
        ]
        
        with ui.element('div').classes('w-full h-2 bg-gray-100 rounded-full overflow-hidden flex'):
            for count, color, label in segments:
                if count > 0:
                    seg_pct = (count / total) * 100
                    segment = ui.element('div').style(
                        f'width: {seg_pct}%; background-color: {color}'
                    ).classes('h-full transition-all duration-500')
                    segment.tooltip(f'{count} {label}')
    
    def _status_indicator(self, count: int, icon: str, color: str, bg: str, label: str, spin: bool = False):
        """Dashboard-style status indicator with icon in colored circle."""
        is_active = count > 0
        
        # Container
        container = ui.element('div').classes('flex items-center gap-2')
        container.tooltip(label)
        
        with container:
            # Icon in colored circle (matches hero-stat-icon style)
            icon_bg = bg if is_active else '#f1f5f9'
            icon_color = color if is_active else '#94a3b8'
            
            with ui.element('div').classes('w-8 h-8 rounded-lg flex items-center justify-center').style(f'background: {icon_bg}'):
                icon_el = ui.icon(icon, size='18px').style(f'color: {icon_color}')
                if spin:
                    icon_el.classes('animate-spin')
            
            # Count
            text_color = '#0f172a' if is_active else '#94a3b8'
            ui.label(str(count)).classes('text-sm font-semibold').style(f'color: {text_color}')
