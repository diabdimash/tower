# # app/screens/batch/components/stats_panel.py
# from nicegui import ui

# class StatsPanel:
#     """Statistics panel showing batch summary."""
    
#     def __init__(self, ctx, state, container):
#         self.ctx = ctx
#         self.state = state
#         self.container = container
        
#     def refresh(self):
#         """Refresh statistics display."""
#         self.container.clear()
        
#         batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
#         items = batch.get('items', []) if batch else []
        
#         stats = [
#             ('Total Files', len(items), 'insert_drive_file', 'text-blue-600'),
#             ('Completed', sum(1 for i in items if i['status'] == 'complete'), 'check_circle', 'text-green-600'),
#             ('Processing', sum(1 for i in items if i['status'] == 'processing'), 'sync', 'text-blue-600'),
#             ('Pending', sum(1 for i in items if i['status'] == 'pending'), 'schedule', 'text-orange-600'),
#             ('Errors', sum(1 for i in items if i['status'] == 'error'), 'error', 'text-red-600')
#         ]
        
#         with self.container:
#             for label, count, icon, color in stats:
#                 with ui.element('div').classes('bg-white rounded-lg p-4 border border-gray-200 flex-1'):
#                     with ui.row().classes('items-center justify-between'):
#                         with ui.column():
#                             ui.label(str(count)).classes('text-2xl font-bold text-gray-900')
#                             ui.label(label).classes('text-sm text-gray-600')
#                         ui.icon(icon).classes(f'text-2xl {color}')


# # app/screens/batch/components/stats_panel.py
# from nicegui import ui

# class StatsPanel:
#     """Ultra-minimal Stripe-style stats."""
    
#     def __init__(self, ctx, state, container):
#         self.ctx = ctx
#         self.state = state
#         self.container = container
        
#     def refresh(self):
#         self.container.clear()
        
#         batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
#         if not batch:
#             return
            
#         items = batch.get('items', [])
#         total = len(items)
        
#         stats = {
#             'complete': sum(1 for i in items if i['status'] == 'complete'),
#             'processing': sum(1 for i in items if i['status'] == 'processing'),
#             'pending': sum(1 for i in items if i['status'] == 'pending'),
#             'error': sum(1 for i in items if i['status'] == 'error'),
#         }
        
#         with self.container:
#             with ui.card().classes('w-full px-5 py-4'):
#                 with ui.row().classes('items-center gap-6 w-full'):
#                     # File count
#                     with ui.row().classes('items-baseline gap-1.5'):
#                         ui.label(str(total)).classes('text-2xl font-semibold text-gray-800')
#                         ui.label('files').classes('text-sm text-gray-500')
                    
#                     # Segmented bar (flex-1 to take remaining space)
#                     with ui.element('div').classes('flex-1'):
#                         self._render_segmented_bar(stats, total)
                    
#                     # Compact legend
#                     with ui.row().classes('items-center gap-4'):
#                         self._compact_stat('check_circle', stats['complete'], 'green', 'Complete')
#                         self._compact_stat('sync', stats['processing'], 'blue', 'Processing')
#                         self._compact_stat('schedule', stats['pending'], 'orange', 'Pending')
#                         self._compact_stat('error_outline', stats['error'], 'red', 'Errors')
    
#     def _render_segmented_bar(self, stats: dict, total: int):
#         """GitHub-style segmented bar."""
#         if total == 0:
#             ui.element('div').classes('w-full h-2 bg-gray-100 rounded-full')
#             return
        
#         segments = [
#             (stats['complete'], '#22c55e', 'Complete'),
#             (stats['processing'], '#3b82f6', 'Processing'),
#             (stats['pending'], '#f97316', 'Pending'),
#             (stats['error'], '#ef4444', 'Errors'),
#         ]
        
#         with ui.element('div').classes('w-full h-2 bg-gray-100 rounded-full overflow-hidden flex'):
#             for count, color, label in segments:
#                 if count > 0:
#                     pct = (count / total) * 100
#                     segment = ui.element('div').style(
#                         f'width: {pct}%; background-color: {color}'
#                     ).classes('h-full transition-all duration-500')
#                     segment.tooltip(f'{count} {label}')
    
#     def _compact_stat(self, icon: str, count: int, color: str, tooltip: str):
#         """Compact stat with icon."""
#         with ui.element('div').classes('flex items-center gap-1.5'):
#             ui.icon(icon, size='16px').classes(f'text-{color}-500')
#             ui.label(str(count)).classes('text-sm font-medium text-gray-700')
#         ui.tooltip(tooltip)





# # app/screens/batch/components/stats_panel.py
# from nicegui import ui

# class StatsPanel:
#     """Ultra-minimal stats panel."""
    
#     def __init__(self, ctx, state, container):
#         self.ctx = ctx
#         self.state = state
#         self.container = container
        
#     def refresh(self):
#         self.container.clear()
        
#         batch = self.ctx.batch_service.get_batch_session(self.state.batch_id)
#         if not batch:
#             return
            
#         items = batch.get('items', [])
#         total = len(items)
        
#         stats = {
#             'complete': sum(1 for i in items if i['status'] == 'complete'),
#             'processing': sum(1 for i in items if i['status'] == 'processing'),
#             'pending': sum(1 for i in items if i['status'] == 'pending'),
#             'error': sum(1 for i in items if i['status'] == 'error'),
#         }
        
#         pct = (stats['complete'] / total * 100) if total > 0 else 0
        
#         with self.container:
#             with ui.card().classes('w-full px-6 py-4'):
#                 with ui.row().classes('items-center gap-8 w-full'):
#                     # File count
#                     with ui.row().classes('items-baseline gap-1.5'):
#                         ui.label(str(total)).classes('text-2xl font-semibold text-gray-800')
#                         ui.label('files').classes('text-sm text-gray-500')
                    
#                     # Segmented bar with percentage
#                     with ui.row().classes('flex-1 items-center gap-4'):
#                         with ui.element('div').classes('flex-1'):
#                             self._render_segmented_bar(stats, total)
#                         ui.label(f'{pct:.0f}%').classes('text-sm font-semibold text-gray-600 min-w-[40px] text-right')
                    
#                     # Status indicators (dashboard style)
#                     with ui.row().classes('items-center gap-5'):
#                         self._status_indicator(stats['complete'], 'check_circle', 'green', 'Complete')
#                         self._status_indicator(stats['processing'], 'autorenew', 'blue', 'Processing', spin=stats['processing'] > 0)
#                         self._status_indicator(stats['pending'], 'pending', 'orange', 'Pending')
#                         self._status_indicator(stats['error'], 'cancel', 'red', 'Errors')
    
#     def _render_segmented_bar(self, stats: dict, total: int):
#         """Segmented progress bar."""
#         if total == 0:
#             ui.element('div').classes('w-full h-2 bg-gray-100 rounded-full')
#             return
        
#         segments = [
#             (stats['complete'], '#22c55e', 'Complete'),
#             (stats['processing'], '#3b82f6', 'Processing'),
#             (stats['pending'], '#f97316', 'Pending'),
#             (stats['error'], '#ef4444', 'Errors'),
#         ]
        
#         with ui.element('div').classes('w-full h-2 bg-gray-100 rounded-full overflow-hidden flex'):
#             for count, color, label in segments:
#                 if count > 0:
#                     seg_pct = (count / total) * 100
#                     segment = ui.element('div').style(
#                         f'width: {seg_pct}%; background-color: {color}'
#                     ).classes('h-full transition-all duration-500')
#                     segment.tooltip(f'{count} {label}')
    
#     def _status_indicator(self, count: int, icon: str, color: str, label: str, spin: bool = False):
#         """Dashboard-style status indicator with proper tooltip."""
#         is_active = count > 0
        
#         # Container with tooltip attached directly
#         container = ui.element('div').classes('flex items-center gap-2')
#         container.tooltip(label)
        
#         with container:
#             # Icon in subtle colored background
#             bg_class = f'bg-{color}-100' if is_active else 'bg-gray-100'
#             icon_class = f'text-{color}-600' if is_active else 'text-gray-400'
#             if spin:
#                 icon_class += ' animate-spin'
            
#             with ui.element('div').classes(f'w-7 h-7 rounded-full {bg_class} flex items-center justify-center'):
#                 ui.icon(icon, size='18px').classes(icon_class)
            
#             # Count
#             text_class = 'text-sm font-semibold text-gray-800' if is_active else 'text-sm font-medium text-gray-400'
#             ui.label(str(count)).classes(text_class)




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
            #with ui.card().classes('w-full px-6 py-4'):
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