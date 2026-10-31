# """
# Cleanliness Card UI Component for NiceGUI.

# Displays grid data quality metrics in a visually appealing card.
# Integrates with the calc_screen to show real-time cleanliness statistics.

# Usage:
#     from app.components.cleanliness_card import CleanlinessCard
    
#     # Create container and card
#     container = ui.element('div')
#     card = CleanlinessCard(container, on_view_change=handle_view_change)
    
#     # Update with stats
#     card.update(cleanliness_stats)
# """

# from nicegui import ui
# from typing import Optional, Callable
# from app.utils.cleanliness import CleanlinessStats, get_cleanliness_summary


# class CleanlinessCard:
#     """
#     UI component showing data cleanliness statistics.
    
#     Features:
#     - Visual circular gauge for overall cleanliness
#     - Progress bars for each filter category
#     - Warning indicators for low cleanliness
#     - View mode toggle (Original / Auto-Cleaned / Final)
    
#     Attributes:
#         container: Parent UI element to render into
#         on_view_change: Callback when view mode changes (receives 'original', 'auto', or 'final')
#         stats: Current CleanlinessStats
#         view_mode: Current view mode ('original', 'auto', 'final')
#     """
    
#     # Color scheme
#     COLORS = {
#         'good': '#22c55e',       # Green
#         'warning': '#f59e0b',    # Amber
#         'critical': '#ef4444',   # Red
#         'empty': '#9ca3af',      # Gray
#         'negative': '#ef4444',   # Red
#         'above': '#8b5cf6',      # Purple
#         'below': '#f97316',      # Orange
#         'valid': '#22c55e',      # Green
#         'primary': '#3b82f6',    # Blue
#     }

#     def _inject_styles(self):
#         """Inject CSS for smooth transitions."""
#         ui.add_head_html('''
#         <style>
#         .cleanliness-card {
#             transition: all 0.3s ease-in-out;
#         }
#         .cleanliness-card * {
#             transition: all 0.3s ease-in-out;
#         }
#         .cleanliness-value {
#             transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
#         }
#         .cleanliness-bar {
#             transition: width 0.5s ease-out, background-color 0.3s ease;
#         }
#         .cleanliness-gauge {
#             transition: background 0.5s ease-out;
#         }
#         .cleanliness-updating {
#             opacity: 0.7;
#         }
#         </style>
#         ''')

#     def __init__(
#         self,
#         container: ui.element,
#         on_view_change: Optional[Callable[[str], None]] = None,
#         compact: bool = False
#     ):
#         """
#         Initialize the cleanliness card.
        
#         Args:
#             container: Parent UI element to render into
#             on_view_change: Callback when view mode changes
#             compact: If True, render in compact mode (for batch view)
#         """
#         self.container = container
#         self.on_view_change = on_view_change
#         self.compact = compact
#         self.stats: Optional[CleanlinessStats] = None
#         self.view_mode = 'final'  # Default view mode
#         self._inject_styles()
        
#     def update(self, stats: CleanlinessStats):
#         """
#         Update the card with new statistics.
        
#         Args:
#             stats: New CleanlinessStats to display
#         """
#         self.stats = stats
#         self._render()
    
#     def set_view_mode(self, mode: str):
#         """
#         Set the view mode.
        
#         Args:
#             mode: One of 'original', 'auto', 'final'
#         """
#         if mode in ('original', 'auto', 'final'):
#             self.view_mode = mode
#             self._render()
#             if self.on_view_change:
#                 self.on_view_change(mode)
    
#     def _render(self):
#         """Render the cleanliness card UI."""
#         self.container.clear()
        
#         if not self.stats:
#             with self.container:
#                 with ui.card().classes('w-full p-4'):
#                     with ui.row().classes('items-center justify-center gap-2 text-gray-500'):
#                         ui.icon('hourglass_empty', size='24px')
#                         ui.label('Loading cleanliness data...')
#             return
        
#         if self.compact:
#             self._render_compact()
#         else:
#             self._render_full()
    
#     def _render_full(self):
#         """Render full-size card for calc_screen."""
#         with self.container:
#             with ui.card().classes('w-full'):
#                 # Header
#                 with ui.row().classes('items-center justify-between w-full px-4 pt-4'):
#                     with ui.row().classes('items-center gap-2'):
#                         ui.icon('analytics', size='28px').classes('text-blue-600')
#                         ui.label('Data Cleanliness').classes('text-lg font-semibold text-gray-800')
                    
#                     # Warning badge if low cleanliness
#                     if self.stats.low_cleanliness_warning:
#                         with ui.element('div').classes('flex items-center gap-1 bg-orange-100 text-orange-700 px-3 py-1 rounded-full'):
#                             ui.icon('warning', size='16px')
#                             ui.label('Low Quality').classes('text-sm font-medium')
                
#                 # Grid info
#                 with ui.row().classes('items-center gap-2 px-4 pt-2'):
#                     ui.icon('grid_on', size='16px').classes('text-gray-500')
#                     ui.label(
#                         f'{self.stats.total_rows} × {self.stats.total_cols} = {self.stats.total_cells:,} cells'
#                     ).classes('text-sm text-gray-600')
                
#                 ui.separator().classes('my-3')
                
#                 # Main gauge
#                 self._render_gauge()
                
#                 ui.separator().classes('my-3')
                
#                 # Breakdown
#                 self._render_breakdown()
                
#                 ui.separator().classes('my-3')
                
#                 # View toggle
#                 self._render_view_toggle()
                
#                 # Value statistics
#                 if self.stats.valid_cells > 0:
#                     ui.separator().classes('my-3')
#                     self._render_value_stats()
    
#     def _render_compact(self):
#         """Render compact card for batch view."""
#         summary = get_cleanliness_summary(self.stats)
#         color = self.COLORS.get(summary['status'], self.COLORS['good'])
        
#         with self.container:
#             with ui.card().classes('w-full p-3'):
#                 with ui.row().classes('items-center justify-between w-full'):
#                     # Left: Icon and percentage
#                     with ui.row().classes('items-center gap-2'):
#                         ui.icon('analytics', size='20px').style(f'color: {color}')
#                         ui.label(f'{self.stats.final_cleanliness_pct:.1f}%').classes('text-lg font-bold').style(f'color: {color}')
                    
#                     # Right: Valid cells
#                     ui.label(f'{self.stats.valid_cells:,} valid').classes('text-sm text-gray-500')
    
#     # def _render_gauge(self):
#     #     """Render the main cleanliness percentage gauge."""
#     #     # Determine which cleanliness to show based on view mode
#     #     if self.view_mode == 'original':
#     #         pct = 100.0  # Original = no filtering
#     #         label = 'Original'
#     #     elif self.view_mode == 'auto':
#     #         pct = self.stats.base_cleanliness_pct
#     #         label = 'Auto-Cleaned'
#     #     else:
#     #         pct = self.stats.final_cleanliness_pct
#     #         label = 'Final'
        
#     #     # Determine color based on percentage
#     #     if pct >= 90:
#     #         color = self.COLORS['good']
#     #         bg_color = '#dcfce7'  # Light green
#     #     elif pct >= 50:
#     #         color = self.COLORS['warning']
#     #         bg_color = '#fef3c7'  # Light amber
#     #     else:
#     #         color = self.COLORS['critical']
#     #         bg_color = '#fee2e2'  # Light red
        
#     #     with ui.row().classes('items-center justify-center w-full py-4'):
#     #         # Circular gauge using custom styling
#     #         with ui.element('div').classes('relative').style('width: 140px; height: 140px;'):
#     #             # Background circle
#     #             ui.element('div').classes('absolute inset-0 rounded-full').style(
#     #                 f'background: conic-gradient({color} {pct}%, #e5e7eb {pct}% 100%);'
#     #             )
#     #             # Inner circle (creates ring effect)
#     #             with ui.element('div').classes(
#     #                 'absolute inset-3 rounded-full flex flex-col items-center justify-center'
#     #             ).style(f'background: {bg_color};'):
#     #                 ui.label(f'{pct:.1f}%').classes('text-2xl font-bold').style(f'color: {color};')
#     #                 ui.label(label).classes('text-xs text-gray-600 font-medium uppercase tracking-wide')

#     def _render_gauge(self):
#         """Render the main cleanliness percentage gauge."""
#         # Determine which cleanliness to show based on view mode
#         if self.view_mode == 'original':
#             pct = 100.0
#             label = 'Original'
#         elif self.view_mode == 'auto':
#             pct = self.stats.base_cleanliness_pct
#             label = 'Auto-Cleaned'
#         else:
#             pct = self.stats.final_cleanliness_pct
#             label = 'Final'
        
#         # Determine color based on percentage
#         if pct >= 90:
#             color = self.COLORS['good']
#             bg_color = '#dcfce7'
#         elif pct >= 50:
#             color = self.COLORS['warning']
#             bg_color = '#fef3c7'
#         else:
#             color = self.COLORS['critical']
#             bg_color = '#fee2e2'
        
#         with ui.row().classes('items-center justify-center w-full py-4'):
#             # ✅ Added cleanliness-gauge class for smooth transition
#             with ui.element('div').classes('relative cleanliness-gauge').style('width: 140px; height: 140px;'):
#                 # Background circle with smooth transition
#                 ui.element('div').classes('absolute inset-0 rounded-full cleanliness-bar').style(
#                     f'background: conic-gradient({color} {pct}%, #e5e7eb {pct}% 100%);'
#                 )
#                 # Inner circle
#                 with ui.element('div').classes(
#                     'absolute inset-3 rounded-full flex flex-col items-center justify-center'
#                 ).style(f'background: {bg_color}; transition: background-color 0.3s ease;'):
#                     # ✅ Added cleanliness-value class for smooth number transition
#                     ui.label(f'{pct:.1f}%').classes('text-2xl font-bold cleanliness-value').style(f'color: {color};')
#                     ui.label(label).classes('text-xs text-gray-600 font-medium uppercase tracking-wide')
        
#     def _render_breakdown(self):
#         """Render the filter breakdown with progress bars."""
#         with ui.column().classes('w-full px-4 gap-2'):
#             ui.label('Filter Breakdown').classes('text-sm font-semibold text-gray-700 uppercase tracking-wide mb-1')
            
#             # Original Empty
#             self._render_breakdown_row(
#                 'Original Empty',
#                 self.stats.original_empty,
#                 self.stats.original_empty_pct,
#                 self.COLORS['empty'],
#                 'radio_button_unchecked'
#             )
            
#             # Negative Values
#             self._render_breakdown_row(
#                 'Negative Values',
#                 self.stats.negative_values,
#                 self.stats.negative_values_pct,
#                 self.COLORS['negative'],
#                 'remove_circle_outline'
#             )
            
#             # Above Threshold (only show if nominal is set)
#             if self.stats.has_nominal:
#                 threshold_label = f'Above {self.stats.upper_threshold_mm:.2f}mm' if self.stats.upper_threshold_mm else 'Above 1.2× Nominal'
#                 self._render_breakdown_row(
#                     threshold_label,
#                     self.stats.above_threshold,
#                     self.stats.above_threshold_pct,
#                     self.COLORS['above'],
#                     'arrow_upward'
#                 )
#             else:
#                 with ui.row().classes('items-center gap-2 text-gray-400 text-sm italic'):
#                     ui.icon('info', size='16px')
#                     ui.label('Set nominal wall thickness to detect over-readings')
            
#             # Below Min Real (only show if min_real is set)
#             if self.stats.has_min_real:
#                 min_real_label = f'Below {self.stats.min_real_mm:.2f}mm'
#                 self._render_breakdown_row(
#                     min_real_label,
#                     self.stats.below_min_real,
#                     self.stats.below_min_real_pct,
#                     self.COLORS['below'],
#                     'arrow_downward'
#                 )
            
#             # Divider
#             ui.element('div').classes('border-t border-gray-200 my-2')
            
#             # Total Filtered
#             self._render_breakdown_row(
#                 'Total Filtered',
#                 self.stats.total_filtered,
#                 (self.stats.total_filtered / self.stats.total_cells * 100) if self.stats.total_cells > 0 else 0,
#                 '#6b7280',  # Gray
#                 'filter_alt',
#                 is_total=True
#             )
            
#             # Valid Cells
#             self._render_breakdown_row(
#                 'Valid for Analysis',
#                 self.stats.valid_cells,
#                 self.stats.final_cleanliness_pct,
#                 self.COLORS['valid'],
#                 'check_circle',
#                 is_total=True,
#                 highlight=True
#             )
    
#     # def _render_breakdown_row(
#     #     self,
#     #     label: str,
#     #     count: int,
#     #     pct: float,
#     #     color: str,
#     #     icon: str,
#     #     is_total: bool = False,
#     #     highlight: bool = False
#     # ):
#     #     """Render a single row in the breakdown."""
#     #     row_classes = 'items-center gap-3 w-full'
#     #     if highlight:
#     #         row_classes += ' bg-green-50 -mx-2 px-2 py-1 rounded'
        
#     #     with ui.row().classes(row_classes):
#     #         # Icon
#     #         ui.icon(icon, size='18px').style(f'color: {color};')
            
#     #         # Label and count
#     #         with ui.column().classes('flex-1 gap-0'):
#     #             with ui.row().classes('items-center justify-between w-full'):
#     #                 label_classes = 'text-sm'
#     #                 if is_total:
#     #                     label_classes += ' font-medium'
#     #                 ui.label(label).classes(label_classes)
#     #                 ui.label(f'{count:,}').classes('text-sm font-mono text-gray-700')
                
#     #             # Progress bar
#     #             with ui.element('div').classes('w-full h-1.5 bg-gray-200 rounded-full overflow-hidden'):
#     #                 # Cap the visual bar at 100%
#     #                 bar_width = min(pct, 100)
#     #                 ui.element('div').classes('h-full rounded-full transition-all').style(
#     #                     f'width: {bar_width}%; background-color: {color};'
#     #                 )
            
#     #         # Percentage
#     #         ui.label(f'{pct:.2f}%').classes('text-sm font-mono text-gray-500 w-16 text-right')
#     def _render_breakdown_row(
#         self,
#         label: str,
#         count: int,
#         pct: float,
#         color: str,
#         icon: str,
#         is_total: bool = False,
#         highlight: bool = False
#     ):
#         """Render a single row in the breakdown."""
#         row_classes = 'items-center gap-3 w-full'
#         if highlight:
#             row_classes += ' bg-green-50 -mx-2 px-2 py-1 rounded'
        
#         with ui.row().classes(row_classes):
#             ui.icon(icon, size='18px').style(f'color: {color};')
            
#             with ui.column().classes('flex-1 gap-0'):
#                 with ui.row().classes('items-center justify-between w-full'):
#                     label_classes = 'text-sm'
#                     if is_total:
#                         label_classes += ' font-medium'
#                     ui.label(label).classes(label_classes)
#                     # ✅ Added cleanliness-value class
#                     ui.label(f'{count:,}').classes('text-sm font-mono text-gray-700 cleanliness-value')
                
#                 # Progress bar with smooth transition
#                 with ui.element('div').classes('w-full h-1.5 bg-gray-200 rounded-full overflow-hidden'):
#                     bar_width = min(pct, 100)
#                     # ✅ Added cleanliness-bar class for smooth width transition
#                     ui.element('div').classes('h-full rounded-full cleanliness-bar').style(
#                         f'width: {bar_width}%; background-color: {color};'
#                     )
            
#             # ✅ Added cleanliness-value class
#             ui.label(f'{pct:.2f}%').classes('text-sm font-mono text-gray-500 w-16 text-right cleanliness-value')
    
#     def _render_view_toggle(self):
#         """Render the view mode toggle."""
#         with ui.column().classes('w-full px-4 gap-2'):
#             ui.label('View Mode').classes('text-sm font-semibold text-gray-700 uppercase tracking-wide')
            
#             with ui.row().classes('items-center gap-2 w-full'):
#                 # Toggle buttons
#                 with ui.button_group().props('dense'):
#                     btn_original = ui.button(
#                         'Original',
#                         on_click=lambda: self._handle_view_change('original')
#                     ).props('dense flat' if self.view_mode != 'original' else 'dense unelevated')
                    
#                     btn_auto = ui.button(
#                         'Auto-Clean',
#                         on_click=lambda: self._handle_view_change('auto')
#                     ).props('dense flat' if self.view_mode != 'auto' else 'dense unelevated')
                    
#                     btn_final = ui.button(
#                         'Final',
#                         on_click=lambda: self._handle_view_change('final')
#                     ).props('dense flat' if self.view_mode != 'final' else 'dense unelevated')
                    
#                     # Style selected button
#                     if self.view_mode == 'original':
#                         btn_original.classes('bg-blue-600 text-white')
#                     elif self.view_mode == 'auto':
#                         btn_auto.classes('bg-blue-600 text-white')
#                     else:
#                         btn_final.classes('bg-blue-600 text-white')
            
#             # Description of current view
#             with ui.row().classes('items-start gap-2 mt-2'):
#                 ui.icon('info', size='16px').classes('text-blue-600 mt-0.5')
#                 if self.view_mode == 'original':
#                     ui.label(
#                         f'Showing all {self.stats.total_cells:,} cells without filtering.'
#                     ).classes('text-xs text-gray-600')
#                 elif self.view_mode == 'auto':
#                     cells_after_auto = self.stats.total_cells - self.stats.auto_filtered
#                     ui.label(
#                         f'Showing {cells_after_auto:,} cells after automatic cleaning (negatives and over-readings removed).'
#                     ).classes('text-xs text-gray-600')
#                 else:
#                     ui.label(
#                         f'Showing {self.stats.valid_cells:,} cells after all filters. This view is used for calculations.'
#                     ).classes('text-xs text-gray-600')
    
#     def _render_value_stats(self):
#         """Render value statistics from valid cells."""
#         with ui.column().classes('w-full px-4 gap-2'):
#             ui.label('Value Statistics').classes('text-sm font-semibold text-gray-700 uppercase tracking-wide')
            
#             with ui.row().classes('items-center gap-4 w-full'):
#                 # Min
#                 with ui.column().classes('items-center gap-0'):
#                     ui.label('Min').classes('text-xs text-gray-500 uppercase')
#                     ui.label(
#                         f'{self.stats.min_value:.3f}' if self.stats.min_value is not None else '-'
#                     ).classes('text-sm font-mono font-medium text-blue-600')
#                     ui.label('mm').classes('text-xs text-gray-400')
                
#                 # Divider
#                 ui.element('div').classes('w-px h-8 bg-gray-200')
                
#                 # Mean
#                 with ui.column().classes('items-center gap-0'):
#                     ui.label('Mean').classes('text-xs text-gray-500 uppercase')
#                     ui.label(
#                         f'{self.stats.mean_value:.3f}' if self.stats.mean_value is not None else '-'
#                     ).classes('text-sm font-mono font-medium text-gray-700')
#                     ui.label('mm').classes('text-xs text-gray-400')
                
#                 # Divider
#                 ui.element('div').classes('w-px h-8 bg-gray-200')
                
#                 # Max
#                 with ui.column().classes('items-center gap-0'):
#                     ui.label('Max').classes('text-xs text-gray-500 uppercase')
#                     ui.label(
#                         f'{self.stats.max_value:.3f}' if self.stats.max_value is not None else '-'
#                     ).classes('text-sm font-mono font-medium text-purple-600')
#                     ui.label('mm').classes('text-xs text-gray-400')
                
#                 # Divider
#                 ui.element('div').classes('w-px h-8 bg-gray-200')
                
#                 # Nominal (for reference)
#                 with ui.column().classes('items-center gap-0'):
#                     ui.label('Nominal').classes('text-xs text-gray-500 uppercase')
#                     ui.label(
#                         f'{self.stats.nominal_mm:.3f}' if self.stats.nominal_mm else 'Not Set'
#                     ).classes('text-sm font-mono font-medium text-gray-500')
#                     if self.stats.nominal_mm:
#                         ui.label('mm').classes('text-xs text-gray-400')
    
#     def _handle_view_change(self, mode: str):
#         """Handle view mode change."""
#         if mode != self.view_mode:
#             self.view_mode = mode
#             self._render()
#             if self.on_view_change:
#                 self.on_view_change(mode)


# # Standalone function for quick rendering without class instance
# def render_cleanliness_mini(stats: CleanlinessStats) -> ui.element:
#     """
#     Render a minimal cleanliness indicator.
    
#     Useful for inline display in tables or lists.
    
#     Args:
#         stats: CleanlinessStats to display
    
#     Returns:
#         UI element containing the indicator
#     """
#     summary = get_cleanliness_summary(stats)
    
#     colors = {
#         'good': ('text-green-600', 'bg-green-100'),
#         'warning': ('text-orange-600', 'bg-orange-100'),
#         'critical': ('text-red-600', 'bg-red-100'),
#     }
    
#     text_color, bg_color = colors.get(summary['status'], colors['good'])
    
#     with ui.element('div').classes(f'inline-flex items-center gap-1 px-2 py-1 rounded-full {bg_color}') as container:
#         ui.icon('analytics', size='14px').classes(text_color)
#         ui.label(f'{stats.final_cleanliness_pct:.1f}%').classes(f'text-xs font-medium {text_color}')
    
#     return container


































# """
# Cleanliness Card UI Component for NiceGUI with Smooth Animations.

# Features:
# - Animated ECharts gauge (arc smoothly grows/shrinks)
# - Animated progress bars (width transitions)
# - Animated number counting (values count up/down)
# - Persistent DOM elements (no rebuild on update)
# """

# from nicegui import ui
# from typing import Optional, Callable
# from app.utils.cleanliness import CleanlinessStats, get_cleanliness_summary


# class CleanlinessCard:
#     """
#     UI component showing data cleanliness statistics with smooth animations.
#     """
    
#     # Color scheme
#     COLORS = {
#         'good': '#22c55e',       # Green
#         'warning': '#f59e0b',    # Amber
#         'critical': '#ef4444',   # Red
#         'empty': '#9ca3af',      # Gray
#         'negative': '#ef4444',   # Red
#         'above': '#8b5cf6',      # Purple
#         'below': '#f97316',      # Orange
#         'valid': '#22c55e',      # Green
#         'primary': '#3b82f6',    # Blue
#     }
    
#     def __init__(
#         self,
#         container: ui.element,
#         on_view_change: Optional[Callable[[str], None]] = None,
#         compact: bool = False
#     ):
#         self.container = container
#         self.on_view_change = on_view_change
#         self.compact = compact
#         self.stats: Optional[CleanlinessStats] = None
#         self.view_mode = 'final'
        
#         # Element references for updates without rebuild
#         self._refs = {}
#         self._built = False
        
#         # Inject animation styles
#         self._inject_styles()
        
#     def _inject_styles(self):
#         """Inject CSS for smooth transitions."""
#         ui.add_head_html('''
#         <style>
#         .cleanliness-card {
#             transition: all 0.3s ease-in-out;
#         }
        
#         /* Progress bar animations */
#         .cleanliness-bar-track {
#             height: 6px;
#             background: #e5e7eb;
#             border-radius: 3px;
#             overflow: hidden;
#         }
#         .cleanliness-bar-fill {
#             height: 100%;
#             border-radius: 3px;
#             transition: width 0.6s cubic-bezier(0.4, 0, 0.2, 1), 
#                         background-color 0.4s ease;
#         }
        
#         /* Value label animations */
#         .cleanliness-value {
#             transition: color 0.3s ease;
#             font-variant-numeric: tabular-nums;
#         }
        
#         /* Gauge container */
#         .cleanliness-gauge-container {
#             transition: all 0.3s ease;
#         }
        
#         /* Warning badge pulse */
#         .cleanliness-warning {
#             animation: pulse-warning 2s infinite;
#         }
#         @keyframes pulse-warning {
#             0%, 100% { opacity: 1; }
#             50% { opacity: 0.7; }
#         }
        
#         /* View toggle button */
#         .cleanliness-view-btn {
#             transition: all 0.2s ease;
#         }
#         .cleanliness-view-btn.active {
#             background: #3b82f6 !important;
#             color: white !important;
#         }
#         </style>
#         ''')
        
#     def update(self, stats: CleanlinessStats):
#         """Update the card with new statistics - animates smoothly."""
#         old_stats = self.stats
#         self.stats = stats
        
#         if not self._built:
#             self._build()
#         else:
#             self._animate_update(old_stats, stats)
    
#     def set_view_mode(self, mode: str):
#         """Set the view mode."""
#         if mode in ('original', 'auto', 'final'):
#             self.view_mode = mode
#             if self._built and self.stats:
#                 self._animate_update(self.stats, self.stats)  # Refresh display
#             if self.on_view_change:
#                 self.on_view_change(mode)
    
#     def _build(self):
#         """Build the initial card structure (only once)."""
#         self.container.clear()
        
#         if not self.stats:
#             with self.container:
#                 with ui.card().classes('w-full p-4'):
#                     ui.label('Loading...').classes('text-gray-500')
#             return
        
#         if self.compact:
#             self._build_compact()
#         else:
#             self._build_full()
        
#         self._built = True
    
#     def _build_compact(self):
#         """Build compact version."""
#         with self.container:
#             with ui.card().classes('w-full p-3 cleanliness-card'):
#                 with ui.row().classes('items-center justify-between w-full'):
#                     with ui.row().classes('items-center gap-2'):
#                         ui.icon('analytics', size='20px').classes('text-green-600')
#                         self._refs['compact_pct'] = ui.label('0%').classes('text-lg font-bold')
#                     self._refs['compact_valid'] = ui.label('0 valid').classes('text-sm text-gray-500')
        
#         # Initial values
#         self._update_compact_values()
    
#     def _build_full(self):
#         """Build full version with all components."""
#         with self.container:
#             with ui.card().classes('w-full cleanliness-card'):
#                 # Header
#                 with ui.row().classes('items-center justify-between w-full px-4 pt-4'):
#                     with ui.row().classes('items-center gap-2'):
#                         ui.icon('analytics', size='28px').classes('text-blue-600')
#                         ui.label('Data Cleanliness').classes('text-lg font-semibold text-gray-800')
                    
#                     # Warning badge container
#                     self._refs['warning_container'] = ui.element('div')
                
#                 # Grid info
#                 with ui.row().classes('items-center gap-2 px-4 pt-2'):
#                     ui.icon('grid_on', size='16px').classes('text-gray-500')
#                     self._refs['grid_info'] = ui.label('').classes('text-sm text-gray-600')
                
#                 ui.separator().classes('my-3')
                
#                 # Gauge (using ECharts for smooth animation)
#                 with ui.row().classes('items-center justify-center w-full py-2 cleanliness-gauge-container'):
#                     self._build_gauge()
                
#                 ui.separator().classes('my-3')
                
#                 # Breakdown section
#                 with ui.column().classes('w-full px-4 gap-2'):
#                     ui.label('Filter Breakdown').classes('text-sm font-semibold text-gray-700 uppercase tracking-wide mb-1')
                    
#                     # Create all breakdown rows (persistent)
#                     self._build_breakdown_row('empty', 'Original Empty', 'radio_button_unchecked', self.COLORS['empty'])
#                     self._build_breakdown_row('negative', 'Negative Values', 'remove_circle_outline', self.COLORS['negative'])
#                     self._build_breakdown_row('above', 'Above 1.2× Nominal', 'arrow_upward', self.COLORS['above'])
#                     self._build_breakdown_row('below', 'Below Min Real', 'arrow_downward', self.COLORS['below'])
                    
#                     ui.element('div').classes('border-t border-gray-200 my-2')
                    
#                     self._build_breakdown_row('filtered', 'Total Filtered', 'filter_alt', '#6b7280', is_total=True)
#                     self._build_breakdown_row('valid', 'Valid for Analysis', 'check_circle', self.COLORS['valid'], is_total=True, highlight=True)
                
#                 ui.separator().classes('my-3')
                
#                 # View toggle
#                 with ui.column().classes('w-full px-4 gap-2 pb-4'):
#                     ui.label('View Mode').classes('text-sm font-semibold text-gray-700 uppercase tracking-wide')
                    
#                     with ui.row().classes('items-center gap-2 w-full'):
#                         with ui.button_group().props('dense'):
#                             self._refs['btn_original'] = ui.button(
#                                 'Original',
#                                 on_click=lambda: self._handle_view_change('original')
#                             ).props('dense flat').classes('cleanliness-view-btn')
                            
#                             self._refs['btn_auto'] = ui.button(
#                                 'Auto-Clean',
#                                 on_click=lambda: self._handle_view_change('auto')
#                             ).props('dense flat').classes('cleanliness-view-btn')
                            
#                             self._refs['btn_final'] = ui.button(
#                                 'Final',
#                                 on_click=lambda: self._handle_view_change('final')
#                             ).props('dense flat').classes('cleanliness-view-btn')
                    
#                     with ui.row().classes('items-start gap-2 mt-2'):
#                         ui.icon('info', size='16px').classes('text-blue-600 mt-0.5')
#                         self._refs['view_description'] = ui.label('').classes('text-xs text-gray-600')
                
#                 # Value statistics
#                 ui.separator().classes('my-3')
#                 with ui.column().classes('w-full px-4 pb-4 gap-2'):
#                     ui.label('Value Statistics').classes('text-sm font-semibold text-gray-700 uppercase tracking-wide')
                    
#                     with ui.row().classes('items-center gap-4 w-full'):
#                         self._build_stat_item('min', 'Min')
#                         ui.element('div').classes('w-px h-8 bg-gray-200')
#                         self._build_stat_item('mean', 'Mean')
#                         ui.element('div').classes('w-px h-8 bg-gray-200')
#                         self._build_stat_item('max', 'Max')
#                         ui.element('div').classes('w-px h-8 bg-gray-200')
#                         self._build_stat_item('nominal', 'Nominal')
        
#         # Set initial values
#         self._update_all_values()
    
#     def _build_gauge(self):
#         """Build ECharts gauge for animated percentage display."""
#         pct = self._get_display_percentage()
#         color = self._get_color_for_percentage(pct)
        
#         self._refs['gauge'] = ui.echart({
#             'series': [{
#                 'type': 'gauge',
#                 'startAngle': 90,      # <- NEW: Start at top (12 o'clock)
#                 'endAngle': -270,      # <- NEW: Full 360° circle
#                 'min': 0,
#                 'max': 100,
#                 'splitNumber': 10,
#                 'radius': '100%',
#                 'center': ['50%', '50%'],  # <- Changed to true center
#                 'axisLine': {
#                     'lineStyle': {
#                         'width': 14,  # <- Slightly thicker for full circle
#                         'color': [[pct / 100, color], [1, '#e5e7eb']]
#                     }
#                 },
#                 'pointer': {'show': False},
#                 'axisTick': {'show': False},
#                 'splitLine': {'show': False},
#                 'axisLabel': {'show': False},
#                 'title': {
#                     'show': True,
#                     'offsetCenter': [0, '30%'],  # <- Adjusted for full circle
#                     'fontSize': 12,
#                     'color': '#6b7280',
#                     'fontWeight': 500
#                 },
#                 'detail': {
#                     'fontSize': 32,  # <- Larger for full circle
#                     'fontWeight': 'bold',
#                     'offsetCenter': [0, '0%'],  # <- Centered
#                     'valueAnimation': True,
#                     'formatter': '{value}%',
#                     'color': color
#                 },
#                 'data': [{'value': round(pct, 1), 'name': self._get_view_label()}],
#                 'animationDuration': 600,
#                 'animationEasingUpdate': 'cubicOut'
#             }]
#         }).classes('w-full').style('height: 180px;')
    
#     def _build_breakdown_row(self, key: str, label: str, icon: str, color: str, is_total: bool = False, highlight: bool = False):
#         """Build a single breakdown row with persistent elements."""
#         row_classes = 'items-center gap-3 w-full'
#         if highlight:
#             row_classes += ' bg-green-50 -mx-2 px-2 py-1 rounded'
        
#         with ui.row().classes(row_classes):
#             ui.icon(icon, size='18px').style(f'color: {color};')
            
#             with ui.column().classes('flex-1 gap-0'):
#                 with ui.row().classes('items-center justify-between w-full'):
#                     label_classes = 'text-sm'
#                     if is_total:
#                         label_classes += ' font-medium'
                    
#                     # Store label ref for "Above" row (to update threshold value)
#                     if key == 'above':
#                         self._refs[f'{key}_label'] = ui.label(label).classes(label_classes)
#                     else:
#                         ui.label(label).classes(label_classes)
                    
#                     self._refs[f'{key}_count'] = ui.label('0').classes('text-sm font-mono text-gray-700 cleanliness-value')
                
#                 # Progress bar
#                 with ui.element('div').classes('cleanliness-bar-track w-full'):
#                     self._refs[f'{key}_bar'] = ui.element('div').classes('cleanliness-bar-fill').style(
#                         f'width: 0%; background-color: {color};'
#                     )
            
#             self._refs[f'{key}_pct'] = ui.label('0.00%').classes('text-sm font-mono text-gray-500 w-16 text-right cleanliness-value')
    
#     def _build_stat_item(self, key: str, label: str):
#         """Build a statistics item."""
#         with ui.column().classes('items-center gap-0'):
#             ui.label(label).classes('text-xs text-gray-500 uppercase')
#             self._refs[f'stat_{key}'] = ui.label('-').classes('text-sm font-mono font-medium cleanliness-value')
#             ui.label('mm').classes('text-xs text-gray-400')
    
#     def _animate_update(self, old_stats: Optional[CleanlinessStats], new_stats: CleanlinessStats):
#         """Animate from old values to new values."""
#         self._update_all_values()
    
#     def _update_all_values(self):
#         """Update all displayed values with animation."""
#         if not self.stats:
#             return
        
#         # Update warning badge
#         self._update_warning_badge()
        
#         # Update grid info
#         if 'grid_info' in self._refs:
#             self._refs['grid_info'].set_text(
#                 f'{self.stats.total_rows} × {self.stats.total_cols} = {self.stats.total_cells:,} cells'
#             )
        
#         # Update gauge
#         self._update_gauge()
        
#         # Update breakdown rows
#         self._update_breakdown_row('empty', self.stats.original_empty, self.stats.original_empty_pct)
#         self._update_breakdown_row('negative', self.stats.negative_values, self.stats.negative_values_pct)
        
#         if self.stats.has_nominal:
#             self._update_breakdown_row('above', self.stats.above_threshold, self.stats.above_threshold_pct)
#             if 'above_label' in self._refs:
#                 threshold_label = f'Above {self.stats.upper_threshold_mm:.2f}mm' if self.stats.upper_threshold_mm else 'Above 1.2× Nominal'
#                 self._refs['above_label'].set_text(threshold_label)
#         else:
#             self._update_breakdown_row('above', 0, 0)
#             if 'above_label' in self._refs:
#                 self._refs['above_label'].set_text('Above 1.2× Nominal (set nominal)')
        
#         if self.stats.has_min_real:
#             self._update_breakdown_row('below', self.stats.below_min_real, self.stats.below_min_real_pct)
#         else:
#             self._update_breakdown_row('below', 0, 0)
        
#         filtered_pct = (self.stats.total_filtered / self.stats.total_cells * 100) if self.stats.total_cells > 0 else 0
#         self._update_breakdown_row('filtered', self.stats.total_filtered, filtered_pct)
#         self._update_breakdown_row('valid', self.stats.valid_cells, self.stats.final_cleanliness_pct)
        
#         # Update view buttons
#         self._update_view_buttons()
        
#         # Update view description
#         self._update_view_description()
        
#         # Update statistics
#         self._update_stat('min', self.stats.min_value)
#         self._update_stat('mean', self.stats.mean_value)
#         self._update_stat('max', self.stats.max_value)
#         self._update_stat('nominal', self.stats.nominal_mm)
    
#     def _update_compact_values(self):
#         """Update compact card values."""
#         if not self.stats:
#             return
        
#         pct = self.stats.final_cleanliness_pct
#         color = self._get_color_for_percentage(pct)
        
#         if 'compact_pct' in self._refs:
#             self._refs['compact_pct'].set_text(f'{pct:.1f}%')
#             self._refs['compact_pct'].style(f'color: {color}')
        
#         if 'compact_valid' in self._refs:
#             self._refs['compact_valid'].set_text(f'{self.stats.valid_cells:,} valid')
    
#     def _update_gauge(self):
#         """Update the ECharts gauge with animation."""
#         if 'gauge' not in self._refs:
#             return
        
#         pct = self._get_display_percentage()
#         color = self._get_color_for_percentage(pct)
#         label = self._get_view_label()
        
#         # Update gauge options - ECharts will animate automatically
#         self._refs['gauge'].options['series'][0]['data'] = [{'value': round(pct, 1), 'name': label}]
#         self._refs['gauge'].options['series'][0]['axisLine']['lineStyle']['color'] = [[pct / 100, color], [1, '#e5e7eb']]
#         self._refs['gauge'].options['series'][0]['detail']['color'] = color
#         self._refs['gauge'].update()
    
#     def _update_breakdown_row(self, key: str, count: int, pct: float):
#         """Update a breakdown row with animation."""
#         # Update count
#         if f'{key}_count' in self._refs:
#             self._refs[f'{key}_count'].set_text(f'{count:,}')
        
#         # Update percentage
#         if f'{key}_pct' in self._refs:
#             self._refs[f'{key}_pct'].set_text(f'{pct:.2f}%')
        
#         # Update bar width (CSS transition handles animation)
#         if f'{key}_bar' in self._refs:
#             bar_width = min(pct, 100)
#             self._refs[f'{key}_bar'].style(f'width: {bar_width}%;')
    
#     def _update_stat(self, key: str, value: Optional[float]):
#         """Update a statistics value."""
#         ref_key = f'stat_{key}'
#         if ref_key in self._refs:
#             if value is not None:
#                 self._refs[ref_key].set_text(f'{value:.3f}')
#             else:
#                 self._refs[ref_key].set_text('-')
    
#     def _update_warning_badge(self):
#         """Update the warning badge visibility."""
#         if 'warning_container' not in self._refs:
#             return
        
#         self._refs['warning_container'].clear()
        
#         if self.stats and self.stats.low_cleanliness_warning:
#             with self._refs['warning_container']:
#                 with ui.element('div').classes(
#                     'flex items-center gap-1 bg-orange-100 text-orange-700 px-3 py-1 rounded-full cleanliness-warning'
#                 ):
#                     ui.icon('warning', size='16px')
#                     ui.label('Low Quality').classes('text-sm font-medium')
    
#     def _update_view_buttons(self):
#         """Update view button active states."""
#         buttons = {
#             'original': self._refs.get('btn_original'),
#             'auto': self._refs.get('btn_auto'),
#             'final': self._refs.get('btn_final'),
#         }
        
#         for mode, btn in buttons.items():
#             if btn:
#                 if mode == self.view_mode:
#                     btn.classes(add='active')
#                 else:
#                     btn.classes(remove='active')
    
#     def _update_view_description(self):
#         """Update the view mode description."""
#         if 'view_description' not in self._refs or not self.stats:
#             return
        
#         if self.view_mode == 'original':
#             text = f'Showing all {self.stats.total_cells:,} cells without filtering.'
#         elif self.view_mode == 'auto':
#             cells_after_auto = self.stats.total_cells - self.stats.auto_filtered
#             text = f'Showing {cells_after_auto:,} cells after automatic cleaning (negatives and over-readings removed).'
#         else:
#             text = f'Showing {self.stats.valid_cells:,} cells after all filters. This view is used for calculations.'
        
#         self._refs['view_description'].set_text(text)
    
#     def _handle_view_change(self, mode: str):
#         """Handle view mode button click."""
#         if mode != self.view_mode:
#             self.view_mode = mode
#             self._update_gauge()
#             self._update_view_buttons()
#             self._update_view_description()
            
#             if self.on_view_change:
#                 self.on_view_change(mode)
    
#     def _get_display_percentage(self) -> float:
#         """Get the percentage to display based on view mode."""
#         if not self.stats:
#             return 0.0
        
#         if self.view_mode == 'original':
#             return 100.0
#         elif self.view_mode == 'auto':
#             return self.stats.base_cleanliness_pct
#         else:
#             return self.stats.final_cleanliness_pct
    
#     def _get_view_label(self) -> str:
#         """Get the label for current view mode."""
#         labels = {
#             'original': 'Original',
#             'auto': 'Auto-Cleaned',
#             'final': 'Final'
#         }
#         return labels.get(self.view_mode, 'Final')
    
#     def _get_color_for_percentage(self, pct: float) -> str:
#         """Get color based on percentage value."""
#         if pct >= 90:
#             return self.COLORS['good']
#         elif pct >= 50:
#             return self.COLORS['warning']
#         else:
#             return self.COLORS['critical']


# def render_cleanliness_mini(stats: CleanlinessStats) -> ui.element:
#     """
#     Render a minimal cleanliness indicator.
    
#     Useful for inline display in tables or lists.
#     """
#     summary = get_cleanliness_summary(stats)
    
#     colors = {
#         'good': ('text-green-600', 'bg-green-100'),
#         'warning': ('text-orange-600', 'bg-orange-100'),
#         'critical': ('text-red-600', 'bg-red-100'),
#     }
    
#     text_color, bg_color = colors.get(summary['status'], colors['good'])
    
#     with ui.element('div').classes(f'inline-flex items-center gap-1 px-2 py-1 rounded-full {bg_color}') as container:
#         ui.icon('analytics', size='14px').classes(text_color)
#         ui.label(f'{stats.final_cleanliness_pct:.1f}%').classes(f'text-xs font-medium {text_color}')
    
#     return container







# """
# Cleanliness Card UI Component for NiceGUI with Smooth Animations.

# Features:
# - Animated ECharts gauge (arc smoothly grows/shrinks)
# - Animated progress bars (width transitions)
# - Animated number counting (values count up/down)
# - Persistent DOM elements (no rebuild on update)
# """

# from nicegui import ui
# from typing import Optional, Callable
# from app.utils.cleanliness import CleanlinessStats, get_cleanliness_summary


# class CleanlinessCard:
#     """
#     UI component showing data cleanliness statistics with smooth animations.
#     """
    
#     # Color scheme
#     COLORS = {
#         'good': '#22c55e',       # Green
#         'warning': '#f59e0b',    # Amber
#         'critical': '#ef4444',   # Red
#         'empty': '#9ca3af',      # Gray
#         'negative': '#ef4444',   # Red
#         'above': '#8b5cf6',      # Purple
#         'below': '#f97316',      # Orange
#         'valid': '#22c55e',      # Green
#         'primary': '#3b82f6',    # Blue
#     }
    
#     def __init__(
#         self,
#         container: ui.element,
#         on_view_change: Optional[Callable[[str], None]] = None,
#         compact: bool = False
#     ):
#         self.container = container
#         self.on_view_change = on_view_change
#         self.compact = compact
#         self.stats: Optional[CleanlinessStats] = None
#         self.view_mode = 'final'
        
#         # Element references for updates without rebuild
#         self._refs = {}
#         self._built = False
        
#         # Inject animation styles
#         self._inject_styles()
        
#     def _inject_styles(self):
#         """Inject CSS for smooth transitions and compact layout."""
#         ui.add_head_html('''
#         <style>
#         .cleanliness-card {
#             transition: all 0.3s ease-in-out;
#         }
        
#         /* Progress bar animations */
#         .cleanliness-bar-track {
#             height: 4px;
#             background: #e5e7eb;
#             border-radius: 2px;
#             overflow: hidden;
#         }
#         .cleanliness-bar-fill {
#             height: 100%;
#             border-radius: 2px;
#             transition: width 0.6s cubic-bezier(0.4, 0, 0.2, 1), 
#                         background-color 0.4s ease;
#         }
        
#         /* Value label animations */
#         .cleanliness-value {
#             transition: color 0.3s ease;
#             font-variant-numeric: tabular-nums;
#         }
        
#         /* Gauge container */
#         .cleanliness-gauge-container {
#             transition: all 0.3s ease;
#         }
        
#         /* Warning badge pulse */
#         .cleanliness-warning {
#             animation: pulse-warning 2s infinite;
#         }
#         @keyframes pulse-warning {
#             0%, 100% { opacity: 1; }
#             50% { opacity: 0.7; }
#         }
        
#         /* Segmented control for view mode - LARGER */
#         .segmented-control {
#             display: inline-flex;
#             background: #e5e7eb;
#             border-radius: 8px;
#             padding: 4px;
#             gap: 4px;
#         }
#         .segmented-btn {
#             padding: 8px 16px;
#             border-radius: 6px;
#             font-size: 12px;
#             font-weight: 600;
#             color: #6b7280;
#             background: transparent;
#             border: none;
#             cursor: pointer;
#             transition: all 0.2s ease;
#             white-space: nowrap;
#         }
#         .segmented-btn:hover {
#             color: #374151;
#             background: rgba(255,255,255,0.5);
#         }
#         .segmented-btn.active {
#             background: #3b82f6 !important;
#             color: white !important;
#             box-shadow: 0 2px 4px rgba(59, 130, 246, 0.3);
#         }
#         </style>
#         ''')
        
#     def update(self, stats: CleanlinessStats):
#         """Update the card with new statistics - animates smoothly."""
#         old_stats = self.stats
#         self.stats = stats
        
#         if not self._built:
#             self._build()
#         else:
#             self._animate_update(old_stats, stats)
    
#     def set_view_mode(self, mode: str):
#         """Set the view mode."""
#         if mode in ('original', 'auto', 'final'):
#             self.view_mode = mode
#             if self._built and self.stats:
#                 self._animate_update(self.stats, self.stats)  # Refresh display
#             if self.on_view_change:
#                 self.on_view_change(mode)
    
#     def _build(self):
#         """Build the initial card structure (only once)."""
#         self.container.clear()
        
#         if not self.stats:
#             with self.container:
#                 with ui.card().classes('w-full p-4'):
#                     ui.label('Loading...').classes('text-gray-500')
#             return
        
#         if self.compact:
#             self._build_compact()
#         else:
#             self._build_full()
        
#         self._built = True
    
#     def _build_compact(self):
#         """Build compact version."""
#         with self.container:
#             with ui.card().classes('w-full p-3 cleanliness-card'):
#                 with ui.row().classes('items-center justify-between w-full'):
#                     with ui.row().classes('items-center gap-2'):
#                         ui.icon('analytics', size='20px').classes('text-green-600')
#                         self._refs['compact_pct'] = ui.label('0%').classes('text-lg font-bold')
#                     self._refs['compact_valid'] = ui.label('0 valid').classes('text-sm text-gray-500')
        
#         # Initial values
#         self._update_compact_values()
    
#     def _build_full(self):
#         """Build full version with single column layout."""
#         with self.container:
#             with ui.card().classes('cleanliness-card').style('max-width: 380px;'):
#                 # Header - simple like other cards
#                 with ui.row().classes('items-center justify-between w-full px-4 pt-3 pb-0'):
#                     ui.label('Data Cleanliness').classes('text-base text-gray-600').style('font-weight: 600;')
#                     self._refs['warning_container'] = ui.element('div')
                
#                 # Grid info row with icon
#                 with ui.row().classes('items-center gap-2 px-4 pb-0'):
#                     ui.icon('grid_on', size='16px').classes('text-gray-500')
#                     self._refs['grid_info'] = ui.label('').classes('text-sm text-gray-600')
                
#                 ui.separator().classes('my-0')
                
#                 # Gauge section (centered)
#                 with ui.column().classes('items-center w-full px-4 py-1 gap-3'):
#                     # Full circle gauge
#                     self._build_gauge()
                    
#                     # View mode toggle - larger and colored
#                     with ui.element('div').classes('segmented-control'):
#                         self._refs['btn_original'] = ui.element('button').classes('segmented-btn')
#                         self._refs['btn_original'].text = 'ORIGINAL'
#                         self._refs['btn_original'].on('click', lambda: self._handle_view_change('original'))
                        
#                         self._refs['btn_auto'] = ui.element('button').classes('segmented-btn')
#                         self._refs['btn_auto'].text = 'AUTO'
#                         self._refs['btn_auto'].on('click', lambda: self._handle_view_change('auto'))
                        
#                         self._refs['btn_final'] = ui.element('button').classes('segmented-btn active')
#                         self._refs['btn_final'].text = 'FINAL'
#                         self._refs['btn_final'].on('click', lambda: self._handle_view_change('final'))
                    
#                     # View description - icon and text inline, text wraps but stays with icon
#                     with ui.element('div').classes('w-full').style('display: flex; align-items: flex-start; gap: 8px;'):
#                         ui.icon('info', size='14px').classes('text-blue-500').style('flex-shrink: 0; margin-top: 2px;')
#                         self._refs['view_description'] = ui.label('').classes('text-xs text-gray-600').style('flex: 1; line-height: 1.4;')
                
#                 ui.separator().classes('my-0')
                
#                 # Filter Breakdown section
#                 with ui.column().classes('w-full px-4 py-2 gap-2'):
#                     ui.label('FILTER BREAKDOWN').classes('text-xs font-semibold text-gray-500 tracking-wide mb-1')
                    
#                     self._build_breakdown_row('empty', 'Original Empty', 'radio_button_unchecked', self.COLORS['empty'])
#                     # self._build_breakdown_row('negative', 'Negative Values', 'remove_circle_outline', self.COLORS['negative'])
#                     self._build_breakdown_row('above', 'Above 1.2× Nominal', 'arrow_upward', self.COLORS['above'])
#                     self._build_breakdown_row('below', 'Below Min Real', 'arrow_downward', self.COLORS['below'])
                    
#                     ui.element('div').classes('border-t border-gray-200 my-2')
                    
#                     self._build_breakdown_row('filtered', 'Total Filtered', 'filter_alt', '#6b7280', is_total=True)
#                     self._build_breakdown_row('valid', 'Valid for Analysis', 'check_circle', self.COLORS['valid'], is_total=True, highlight=True)
                
#                 ui.separator().classes('my-0')
                
#                 # Value statistics - view-specific with more spacing
#                 with ui.column().classes('w-full px-4 pt-1 pb-1 gap-3'):
#                     with ui.row().classes('items-center gap-2'):
#                         ui.label('VALUE STATISTICS').classes('text-xs font-semibold text-gray-500 tracking-wide')
#                         self._refs['stats_view_label'] = ui.label('(Final)').classes('text-xs text-gray-400')
                    
#                     with ui.row().classes('items-center justify-between w-full'):
#                         self._build_stat_item('min', 'MIN')
#                         ui.element('div').classes('w-px h-8 bg-gray-200')
#                         self._build_stat_item('mean', 'MEAN')
#                         ui.element('div').classes('w-px h-8 bg-gray-200')
#                         self._build_stat_item('max', 'MAX')
#                         ui.element('div').classes('w-px h-8 bg-gray-200')
#                         self._build_stat_item('nominal', 'NOMINAL')
        
#         # Set initial values
#         self._update_all_values()
    
#     def _build_gauge(self):
#         """Build ECharts gauge - full circle."""
#         pct = self._get_display_percentage()
#         color = self._get_color_for_percentage(pct)
        
#         self._refs['gauge'] = ui.echart({
#             'series': [{
#                 'type': 'gauge',
#                 'startAngle': 90,
#                 'endAngle': -270,
#                 'min': 0,
#                 'max': 100,
#                 'radius': '90%',
#                 'center': ['50%', '50%'],
#                 'axisLine': {
#                     'lineStyle': {
#                         'width': 10,
#                         'color': [[pct / 100, color], [1, '#e5e7eb']]
#                     }
#                 },
#                 'pointer': {'show': False},
#                 'axisTick': {'show': False},
#                 'splitLine': {'show': False},
#                 'axisLabel': {'show': False},
#                 'title': {
#                     'show': True,
#                     'offsetCenter': [0, '25%'],
#                     'fontSize': 11,
#                     'color': '#6b7280',
#                     'fontWeight': 500
#                 },
#                 'detail': {
#                     'fontSize': 22,
#                     'fontWeight': 'bold',
#                     'offsetCenter': [0, 0],
#                     'valueAnimation': True,
#                     'formatter': '{value}%',
#                     'color': color
#                 },
#                 'data': [{'value': round(pct, 1), 'name': self._get_view_label()}],
#                 'animationDuration': 600,
#                 'animationEasingUpdate': 'cubicOut'
#             }]
#         }).style('width: 160px; height: 160px;')
    
#     def _build_breakdown_row(self, key: str, label: str, icon: str, color: str, is_total: bool = False, highlight: bool = False):
#         """Build a single breakdown row with persistent elements."""
#         with ui.element('div').classes('w-full py-1 px-1 rounded' + (' bg-green-50' if highlight else '')):
#             # Main row: icon, label, count, percentage
#             with ui.row().classes('items-center gap-3 w-full'):
#                 ui.icon(icon, size='18px').style(f'color: {color}; flex-shrink: 0;')
                
#                 # Label - flexible
#                 label_classes = 'text-sm flex-1'
#                 if is_total:
#                     label_classes += ' font-medium'
                
#                 if key == 'above':
#                     self._refs[f'{key}_label'] = ui.label(label).classes(label_classes)
#                 else:
#                     ui.label(label).classes(label_classes)
                
#                 # Count value
#                 self._refs[f'{key}_count'] = ui.label('0').classes('text-sm font-mono text-gray-700 text-right').style('width: 65px; flex-shrink: 0;')
                
#                 # Percentage
#                 self._refs[f'{key}_pct'] = ui.label('0.00%').classes('text-sm font-mono text-gray-500 text-right').style('width: 55px; flex-shrink: 0;')
            
#             # Bar row: spans under icon + label + count, stops before percentage
#             with ui.row().classes('w-full mt-1'):
#                 # Bar container - full width minus percentage column (55px + gap)
#                 with ui.element('div').style('flex: 1; height: 6px; background: #e5e7eb; border-radius: 3px; overflow: hidden; margin-right: 67px;'):
#                     self._refs[f'{key}_bar'] = ui.element('div').style(
#                         f'width: 0%; height: 100%; background-color: {color}; border-radius: 3px;'
#                     )
    
#     def _build_stat_item(self, key: str, label: str):
#         """Build a statistics item."""
#         with ui.column().classes('items-center gap-0'):
#             ui.label(label).classes('text-xs text-gray-500 uppercase')
#             self._refs[f'stat_{key}'] = ui.label('-').classes('text-sm font-mono font-medium cleanliness-value')
#             ui.label('mm').classes('text-xs text-gray-400')
    
#     def _animate_update(self, old_stats: Optional[CleanlinessStats], new_stats: CleanlinessStats):
#         """Animate from old values to new values."""
#         self._update_all_values()
    
#     def _update_all_values(self):
#         """Update all displayed values with animation."""
#         if not self.stats:
#             return
        
#         # Update warning badge
#         self._update_warning_badge()
        
#         # Update grid info
#         if 'grid_info' in self._refs:
#             self._refs['grid_info'].set_text(
#                 f'{self.stats.total_rows} × {self.stats.total_cols} = {self.stats.total_cells:,} cells'
#             )
        
#         # Update gauge
#         self._update_gauge()
        
#         # Update breakdown rows
#         self._update_breakdown_row('empty', self.stats.original_empty, self.stats.original_empty_pct)
#         self._update_breakdown_row('negative', self.stats.negative_values, self.stats.negative_values_pct)
        
#         if self.stats.has_nominal:
#             self._update_breakdown_row('above', self.stats.above_threshold, self.stats.above_threshold_pct)
#             if 'above_label' in self._refs:
#                 threshold_label = f'Above {self.stats.upper_threshold_mm:.2f}mm' if self.stats.upper_threshold_mm else 'Above 1.2× Nominal'
#                 self._refs['above_label'].set_text(threshold_label)
#         else:
#             self._update_breakdown_row('above', 0, 0)
#             if 'above_label' in self._refs:
#                 self._refs['above_label'].set_text('Above 1.2× Nominal (set nominal)')
        
#         if self.stats.has_min_real:
#             self._update_breakdown_row('below', self.stats.below_min_real, self.stats.below_min_real_pct)
#         else:
#             self._update_breakdown_row('below', 0, 0)
        
#         filtered_pct = (self.stats.total_filtered / self.stats.total_cells * 100) if self.stats.total_cells > 0 else 0
#         self._update_breakdown_row('filtered', self.stats.total_filtered, filtered_pct)
#         self._update_breakdown_row('valid', self.stats.valid_cells, self.stats.final_cleanliness_pct)
        
#         # Update view buttons
#         self._update_view_buttons()
        
#         # Update view description
#         self._update_view_description()
        
#         # Update statistics based on view mode
#         self._update_view_statistics()
    
#     def _update_compact_values(self):
#         """Update compact card values."""
#         if not self.stats:
#             return
        
#         pct = self.stats.final_cleanliness_pct
#         color = self._get_color_for_percentage(pct)
        
#         if 'compact_pct' in self._refs:
#             self._refs['compact_pct'].set_text(f'{pct:.1f}%')
#             self._refs['compact_pct'].style(f'color: {color}')
        
#         if 'compact_valid' in self._refs:
#             self._refs['compact_valid'].set_text(f'{self.stats.valid_cells:,} valid')
    
#     def _update_gauge(self):
#         """Update the ECharts gauge with animation."""
#         if 'gauge' not in self._refs:
#             return
        
#         pct = self._get_display_percentage()
#         color = self._get_color_for_percentage(pct)
#         label = self._get_view_label()
        
#         # Update gauge options - ECharts will animate automatically
#         self._refs['gauge'].options['series'][0]['data'] = [{'value': round(pct, 1), 'name': label}]
#         self._refs['gauge'].options['series'][0]['axisLine']['lineStyle']['color'] = [[pct / 100, color], [1, '#e5e7eb']]
#         self._refs['gauge'].options['series'][0]['detail']['color'] = color
#         self._refs['gauge'].update()
    
#     def _update_breakdown_row(self, key: str, count: int, pct: float):
#         """Update a breakdown row with animation."""
#         # Update count
#         if f'{key}_count' in self._refs:
#             self._refs[f'{key}_count'].set_text(f'{count:,}')
        
#         # Update percentage
#         if f'{key}_pct' in self._refs:
#             self._refs[f'{key}_pct'].set_text(f'{pct:.2f}%')
        
#         # Update bar width (CSS transition handles animation)
#         if f'{key}_bar' in self._refs:
#             bar_width = min(pct, 100)
#             self._refs[f'{key}_bar'].style(f'width: {bar_width}%;')
    
#     def _update_stat(self, key: str, value: Optional[float]):
#         """Update a statistics value."""
#         ref_key = f'stat_{key}'
#         if ref_key in self._refs:
#             if value is not None:
#                 self._refs[ref_key].set_text(f'{value:.3f}')
#             else:
#                 self._refs[ref_key].set_text('-')
    
#     def _update_view_statistics(self):
#         """Update statistics based on current view mode."""
#         if not self.stats:
#             return
        
#         # Select stats based on view mode
#         if self.view_mode == 'original':
#             min_val = self.stats.original_min_value
#             max_val = self.stats.original_max_value
#             mean_val = self.stats.original_mean_value
#         elif self.view_mode == 'auto':
#             min_val = self.stats.auto_min_value
#             max_val = self.stats.auto_max_value
#             mean_val = self.stats.auto_mean_value
#         else:  # final
#             min_val = self.stats.min_value
#             max_val = self.stats.max_value
#             mean_val = self.stats.mean_value
        
#         # Update the stat displays
#         self._update_stat('min', min_val)
#         self._update_stat('mean', mean_val)
#         self._update_stat('max', max_val)
#         self._update_stat('nominal', self.stats.nominal_mm)
    
#     def _update_warning_badge(self):
#         """Update the warning badge visibility."""
#         if 'warning_container' not in self._refs:
#             return
        
#         self._refs['warning_container'].clear()
        
#         if self.stats and self.stats.low_cleanliness_warning:
#             with self._refs['warning_container']:
#                 with ui.element('div').classes(
#                     'flex items-center gap-1 bg-orange-100 text-orange-700 px-2 py-1 rounded-full cleanliness-warning'
#                 ):
#                     ui.icon('warning', size='14px')
#                     ui.label('Low Quality').classes('text-xs font-medium')
    
#     def _update_view_buttons(self):
#         """Update view button active states."""
#         buttons = {
#             'original': self._refs.get('btn_original'),
#             'auto': self._refs.get('btn_auto'),
#             'final': self._refs.get('btn_final'),
#         }
        
#         for mode, btn in buttons.items():
#             if btn:
#                 if mode == self.view_mode:
#                     btn.classes(add='active')
#                 else:
#                     btn.classes(remove='active')
    
#     def _update_view_description(self):
#         """Update the view mode description and stats label."""
#         if not self.stats:
#             return
        
#         # Update stats view label
#         view_labels = {
#             'original': '(Original)',
#             'auto': '(Auto-Cleaned)',
#             'final': '(Final)'
#         }
#         if 'stats_view_label' in self._refs:
#             self._refs['stats_view_label'].set_text(view_labels.get(self.view_mode, '(Final)'))
        
#         # Update description
#         if 'view_description' not in self._refs:
#             return
        
#         if self.view_mode == 'original':
#             text = f'Showing all {self.stats.total_cells:,} cells without any filtering applied.'
#         elif self.view_mode == 'auto':
#             cells_after_auto = self.stats.total_cells - self.stats.auto_filtered
#             text = f'Showing {cells_after_auto:,} cells after removing negatives and readings above threshold.'
#         else:
#             text = f'Showing {self.stats.valid_cells:,} valid cells. Statistics below reflect this filtered view.'
        
#         self._refs['view_description'].set_text(text)
    
#     def _handle_view_change(self, mode: str):
#         """Handle view mode button click."""
#         if mode != self.view_mode:
#             self.view_mode = mode
#             self._update_gauge()
#             self._update_view_buttons()
#             self._update_view_description()
#             self._update_view_statistics() 

#             if self.on_view_change:
#                 self.on_view_change(mode)
    
#     def _get_display_percentage(self) -> float:
#         """Get the percentage to display based on view mode."""
#         if not self.stats:
#             return 0.0
        
#         if self.view_mode == 'original':
#             return 100.0
#         elif self.view_mode == 'auto':
#             return self.stats.base_cleanliness_pct
#         else:
#             return self.stats.final_cleanliness_pct
    
#     def _get_view_label(self) -> str:
#         """Get the label for current view mode."""
#         labels = {
#             'original': 'Original',
#             'auto': 'Auto-Cleaned',
#             'final': 'Final'
#         }
#         return labels.get(self.view_mode, 'Final')
    
#     def _get_color_for_percentage(self, pct: float) -> str:
#         """Get color based on percentage value."""
#         if pct >= 90:
#             return self.COLORS['good']
#         elif pct >= 50:
#             return self.COLORS['warning']
#         else:
#             return self.COLORS['critical']


# def render_cleanliness_mini(stats: CleanlinessStats) -> ui.element:
#     """
#     Render a minimal cleanliness indicator.
    
#     Useful for inline display in tables or lists.
#     """
#     summary = get_cleanliness_summary(stats)
    
#     colors = {
#         'good': ('text-green-600', 'bg-green-100'),
#         'warning': ('text-orange-600', 'bg-orange-100'),
#         'critical': ('text-red-600', 'bg-red-100'),
#     }
    
#     text_color, bg_color = colors.get(summary['status'], colors['good'])
    
#     with ui.element('div').classes(f'inline-flex items-center gap-1 px-2 py-1 rounded-full {bg_color}') as container:
#         ui.icon('analytics', size='14px').classes(text_color)
#         ui.label(f'{stats.final_cleanliness_pct:.1f}%').classes(f'text-xs font-medium {text_color}')
    
#     return container




"""
Cleanliness Card UI Component for NiceGUI with Smooth Animations.

Features:
- Animated ECharts gauge (arc smoothly grows/shrinks)
- Animated progress bars (width transitions)
- Animated number counting (values count up/down)
- Persistent DOM elements (no rebuild on update)
"""

from nicegui import ui
from typing import Optional, Callable
from app.utils.cleanliness import CleanlinessStats, get_cleanliness_summary


class CleanlinessCard:
    """
    UI component showing data cleanliness statistics with smooth animations.
    """
    
    # Color scheme
    COLORS = {
        'good': '#22c55e',       # Green
        'warning': '#f59e0b',    # Amber
        'critical': '#ef4444',   # Red
        'empty': '#9ca3af',      # Gray
        'negative': '#ef4444',   # Red
        'above': '#8b5cf6',      # Purple
        'below': '#f97316',      # Orange
        'valid': '#22c55e',      # Green
        'primary': '#3b82f6',    # Blue
    }
    
    def __init__(
        self,
        container: ui.element,
        on_view_change: Optional[Callable[[str], None]] = None,
        compact: bool = False
    ):
        self.container = container
        self.on_view_change = on_view_change
        self.compact = compact
        self.stats: Optional[CleanlinessStats] = None
        self.view_mode = 'final'
        
        # Element references for updates without rebuild
        self._refs = {}
        self._built = False
        
        # Inject animation styles
        self._inject_styles()
        
    def _inject_styles(self):
        """Inject CSS for smooth transitions and compact layout."""
        ui.add_head_html('''
        <style>
        .cleanliness-card {
            transition: all 0.3s ease-in-out;
        }
        
        /* Progress bar animations */
        .cleanliness-bar-track {
            height: 4px;
            background: #e5e7eb;
            border-radius: 2px;
            overflow: hidden;
        }
        .cleanliness-bar-fill {
            height: 100%;
            border-radius: 2px;
            transition: width 0.6s cubic-bezier(0.4, 0, 0.2, 1), 
                        background-color 0.4s ease;
        }
        
        /* Value label animations */
        .cleanliness-value {
            transition: color 0.3s ease;
            font-variant-numeric: tabular-nums;
        }
        
        /* Gauge container */
        .cleanliness-gauge-container {
            transition: all 0.3s ease;
        }
        
        /* Warning badge pulse */
        .cleanliness-warning {
            animation: pulse-warning 2s infinite;
        }
        @keyframes pulse-warning {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.7; }
        }
        
        /* Segmented control for view mode - LARGER */
        .segmented-control {
            display: inline-flex;
            background: #e5e7eb;
            border-radius: 8px;
            padding: 4px;
            gap: 4px;
        }
        .segmented-btn {
            padding: 8px 16px;
            border-radius: 6px;
            font-size: 12px;
            font-weight: 600;
            color: #6b7280;
            background: transparent;
            border: none;
            cursor: pointer;
            transition: all 0.2s ease;
            white-space: nowrap;
        }
        .segmented-btn:hover {
            color: #374151;
            background: rgba(255,255,255,0.5);
        }
        .segmented-btn.active {
            background: #3b82f6 !important;
            color: white !important;
            box-shadow: 0 2px 4px rgba(59, 130, 246, 0.3);
        }
        
        /* Smooth transition for breakdown rows */
        .breakdown-row {
            transition: opacity 0.3s ease, max-height 0.3s ease;
            overflow: hidden;
        }
        .breakdown-row.hidden {
            display: none;
        }
        </style>
        ''')
        
    def update(self, stats: CleanlinessStats):
        """Update the card with new statistics - animates smoothly."""
        old_stats = self.stats
        self.stats = stats
        
        if not self._built:
            self._build()
        else:
            self._animate_update(old_stats, stats)
    
    def set_view_mode(self, mode: str):
        """Set the view mode."""
        if mode in ('original', 'auto', 'final'):
            self.view_mode = mode
            if self._built and self.stats:
                self._animate_update(self.stats, self.stats)  # Refresh display
            if self.on_view_change:
                self.on_view_change(mode)
    
    def _build(self):
        """Build the initial card structure (only once)."""
        self.container.clear()
        
        if not self.stats:
            with self.container:
                with ui.card().classes('w-full p-4'):
                    ui.label('Loading...').classes('text-gray-500')
            return
        
        if self.compact:
            self._build_compact()
        else:
            self._build_full()
        
        self._built = True
    
    def _build_compact(self):
        """Build compact version."""
        with self.container:
            with ui.card().classes('w-full p-3 cleanliness-card'):
                with ui.row().classes('items-center justify-between w-full'):
                    with ui.row().classes('items-center gap-2'):
                        ui.icon('analytics', size='20px').classes('text-green-600')
                        self._refs['compact_pct'] = ui.label('0%').classes('text-lg font-bold')
                    self._refs['compact_valid'] = ui.label('0 valid').classes('text-sm text-gray-500')
        
        # Initial values
        self._update_compact_values()
    
    def _build_full(self):
        """Build full version with single column layout."""
        with self.container:
            with ui.card().classes('cleanliness-card').style('max-width: 380px;'):
                # Header - simple like other cards
                with ui.row().classes('items-center justify-between w-full px-4 pt-3 pb-0'):
                    ui.label('Data Cleanliness').classes('text-base text-gray-600').style('font-weight: 600;')
                    self._refs['warning_container'] = ui.element('div')
                
                # Grid info row with icon
                with ui.row().classes('items-center gap-2 px-4 pb-0'):
                    ui.icon('grid_on', size='16px').classes('text-gray-500')
                    self._refs['grid_info'] = ui.label('').classes('text-sm text-gray-600')
                
                ui.separator().classes('my-0')
                
                # Gauge section (centered)
                with ui.column().classes('items-center w-full px-4 py-1 gap-3'):
                    # Full circle gauge
                    self._build_gauge()
                    
                    # View mode toggle - larger and colored
                    with ui.element('div').classes('segmented-control'):
                        self._refs['btn_original'] = ui.element('button').classes('segmented-btn')
                        self._refs['btn_original'].text = 'ORIGINAL'
                        self._refs['btn_original'].on('click', lambda: self._handle_view_change('original'))
                        
                        self._refs['btn_auto'] = ui.element('button').classes('segmented-btn')
                        self._refs['btn_auto'].text = 'AUTO'
                        self._refs['btn_auto'].on('click', lambda: self._handle_view_change('auto'))
                        
                        self._refs['btn_final'] = ui.element('button').classes('segmented-btn active')
                        self._refs['btn_final'].text = 'FINAL'
                        self._refs['btn_final'].on('click', lambda: self._handle_view_change('final'))
                    
                    # View description - icon and text inline, text wraps but stays with icon
                    with ui.element('div').classes('w-full').style('display: flex; align-items: flex-start; gap: 8px;'):
                        ui.icon('info', size='14px').classes('text-blue-500').style('flex-shrink: 0; margin-top: 2px;')
                        self._refs['view_description'] = ui.label('').classes('text-xs text-gray-600').style('flex: 1; line-height: 1.4;')
                
                ui.separator().classes('my-0')
                
                # Filter Breakdown section
                with ui.column().classes('w-full px-4 py-2 gap-2'):
                    ui.label('FILTER BREAKDOWN').classes('text-xs font-semibold text-gray-500 tracking-wide mb-1')
                    
                    self._build_breakdown_row('empty', 'Original Empty', 'radio_button_unchecked', self.COLORS['empty'])
                    self._build_breakdown_row('negative', 'Negative Values', 'remove_circle_outline', self.COLORS['negative'])
                    self._build_breakdown_row('above', 'Above 1.2× Nominal', 'arrow_upward', self.COLORS['above'])
                    self._build_breakdown_row('below', 'Below Min Real', 'arrow_downward', self.COLORS['below'])
                    
                    ui.element('div').classes('border-t border-gray-200 my-2')
                    
                    self._build_breakdown_row('filtered', 'Total Filtered', 'filter_alt', '#6b7280', is_total=True)
                    self._build_breakdown_row('valid', 'Valid for Analysis', 'check_circle', self.COLORS['valid'], is_total=True, highlight=True)
                
                ui.separator().classes('my-0')
                
                # Value statistics - view-specific with more spacing
                with ui.column().classes('w-full px-4 pt-1 pb-1 gap-3'):
                    with ui.row().classes('items-center gap-2'):
                        ui.label('VALUE STATISTICS').classes('text-xs font-semibold text-gray-500 tracking-wide')
                        self._refs['stats_view_label'] = ui.label('(Final)').classes('text-xs text-gray-400')
                    
                    with ui.row().classes('items-center justify-between w-full'):
                        self._build_stat_item('min', 'MIN')
                        ui.element('div').classes('w-px h-8 bg-gray-200')
                        self._build_stat_item('mean', 'MEAN')
                        ui.element('div').classes('w-px h-8 bg-gray-200')
                        self._build_stat_item('max', 'MAX')
                        ui.element('div').classes('w-px h-8 bg-gray-200')
                        self._build_stat_item('nominal', 'NOMINAL')
        
        # Set initial values
        self._update_all_values()
    
    def _build_gauge(self):
        """Build ECharts gauge - full circle with animated arc."""
        pct = self._get_display_percentage()
        color = self._get_color_for_percentage(pct)
        
        self._refs['gauge'] = ui.echart({
            'series': [{
                'type': 'gauge',
                'startAngle': 90,
                'endAngle': -270,
                'min': 0,
                'max': 100,
                'radius': '90%',
                'center': ['50%', '50%'],
                'progress': {
                    'show': True,
                    'width': 10,
                    'roundCap': True,
                    'itemStyle': {
                        'color': color
                    }
                },
                'axisLine': {
                    'lineStyle': {
                        'width': 10,
                        'color': [[1, '#e5e7eb']]
                    }
                },
                'pointer': {'show': False},
                'axisTick': {'show': False},
                'splitLine': {'show': False},
                'axisLabel': {'show': False},
                'title': {
                    'show': True,
                    'offsetCenter': [0, '25%'],
                    'fontSize': 11,
                    'color': '#6b7280',
                    'fontWeight': 500
                },
                'detail': {
                    'fontSize': 22,
                    'fontWeight': 'bold',
                    'offsetCenter': [0, 0],
                    'valueAnimation': True,
                    'formatter': '{value}%',
                    'color': color
                },
                'data': [{'value': round(pct, 1), 'name': self._get_view_label()}],
                'animationDuration': 400,
                'animationDurationUpdate': 400,
                'animationEasing': 'cubicInOut',
                'animationEasingUpdate': 'cubicInOut',
            }]
        }).style('width: 160px; height: 160px;')
    
    def _build_breakdown_row(self, key: str, label: str, icon: str, color: str, is_total: bool = False, highlight: bool = False):
        """Build a single breakdown row with persistent elements."""
        # Store container ref for visibility toggling
        container = ui.element('div').classes('w-full py-1 px-1 rounded breakdown-row' + (' bg-green-50' if highlight else ''))
        self._refs[f'{key}_container'] = container
        
        with container:
            # Main row: icon, label, count, percentage
            with ui.row().classes('items-center gap-3 w-full'):
                ui.icon(icon, size='18px').style(f'color: {color}; flex-shrink: 0;')
                
                # Label - flexible
                label_classes = 'text-sm flex-1'
                if is_total:
                    label_classes += ' font-medium'
                
                if key == 'above':
                    self._refs[f'{key}_label'] = ui.label(label).classes(label_classes)
                else:
                    ui.label(label).classes(label_classes)
                
                # Count value
                self._refs[f'{key}_count'] = ui.label('0').classes('text-sm font-mono text-gray-700 text-right').style('width: 65px; flex-shrink: 0;')
                
                # Percentage
                self._refs[f'{key}_pct'] = ui.label('0.00%').classes('text-sm font-mono text-gray-500 text-right').style('width: 55px; flex-shrink: 0;')
            
            # Bar row: spans under icon + label + count, stops before percentage
            with ui.row().classes('w-full mt-1'):
                # Bar container - full width minus percentage column (55px + gap)
                with ui.element('div').style('flex: 1; height: 6px; background: #e5e7eb; border-radius: 3px; overflow: hidden; margin-right: 67px;'):
                    self._refs[f'{key}_bar'] = ui.element('div').style(
                        f'width: 0%; height: 100%; background-color: {color}; border-radius: 3px; transition: width 0.4s ease;'
                    )
    
    def _build_stat_item(self, key: str, label: str):
        """Build a statistics item."""
        with ui.column().classes('items-center gap-0'):
            ui.label(label).classes('text-xs text-gray-500 uppercase')
            self._refs[f'stat_{key}'] = ui.label('-').classes('text-sm font-mono font-medium cleanliness-value')
            ui.label('mm').classes('text-xs text-gray-400')
    
    def _animate_update(self, old_stats: Optional[CleanlinessStats], new_stats: CleanlinessStats):
        """Animate from old values to new values."""
        self._update_all_values()
    
    def _update_all_values(self):
        """Update all displayed values with animation."""
        if not self.stats:
            return
        
        # Update warning badge
        self._update_warning_badge()
        
        # Update grid info
        if 'grid_info' in self._refs:
            self._refs['grid_info'].set_text(
                f'{self.stats.total_rows} × {self.stats.total_cols} = {self.stats.total_cells:,} cells'
            )
        
        # Update gauge
        self._update_gauge()
        
        # Update breakdown based on view mode
        self._update_view_breakdown()
        
        # Update view buttons
        self._update_view_buttons()
        
        # Update view description
        self._update_view_description()
        
        # Update statistics based on view mode
        self._update_view_statistics()
    
    def _update_compact_values(self):
        """Update compact card values."""
        if not self.stats:
            return
        
        pct = self.stats.final_cleanliness_pct
        color = self._get_color_for_percentage(pct)
        
        if 'compact_pct' in self._refs:
            self._refs['compact_pct'].set_text(f'{pct:.1f}%')
            self._refs['compact_pct'].style(f'color: {color}')
        
        if 'compact_valid' in self._refs:
            self._refs['compact_valid'].set_text(f'{self.stats.valid_cells:,} valid')
    
    def _update_gauge(self):
        """Update the ECharts gauge with smooth arc animation."""
        if 'gauge' not in self._refs:
            return
        
        pct = self._get_display_percentage()
        color = self._get_color_for_percentage(pct)
        label = self._get_view_label()
        
        # Update using setOption - progress.show enables arc animation
        self._refs['gauge'].run_chart_method(
            'setOption',
            {
                'series': [{
                    'progress': {
                        'itemStyle': {
                            'color': color
                        }
                    },
                    'detail': {'color': color},
                    'data': [{'value': round(pct, 1), 'name': label}]
                }]
            }
        )
    
    def _update_breakdown_row(self, key: str, count: int, pct: float):
        """Update a breakdown row with animation."""
        # Update count
        if f'{key}_count' in self._refs:
            self._refs[f'{key}_count'].set_text(f'{count:,}')
        
        # Update percentage
        if f'{key}_pct' in self._refs:
            self._refs[f'{key}_pct'].set_text(f'{pct:.2f}%')
        
        # Update bar width (CSS transition handles animation)
        if f'{key}_bar' in self._refs:
            bar_width = min(pct, 100)
            self._refs[f'{key}_bar'].style(f'width: {bar_width}%;')
    
    def _update_stat(self, key: str, value: Optional[float]):
        """Update a statistics value."""
        ref_key = f'stat_{key}'
        if ref_key in self._refs:
            if value is not None:
                self._refs[ref_key].set_text(f'{value:.3f}')
            else:
                self._refs[ref_key].set_text('-')
    
    def _update_view_statistics(self):
        """Update statistics based on current view mode."""
        if not self.stats:
            return
        
        # Select stats based on view mode
        if self.view_mode == 'original':
            min_val = self.stats.original_min_value
            max_val = self.stats.original_max_value
            mean_val = self.stats.original_mean_value
        elif self.view_mode == 'auto':
            min_val = self.stats.auto_min_value
            max_val = self.stats.auto_max_value
            mean_val = self.stats.auto_mean_value
        else:  # final
            min_val = self.stats.min_value
            max_val = self.stats.max_value
            mean_val = self.stats.mean_value
        
        # Update the stat displays
        self._update_stat('min', min_val)
        self._update_stat('mean', mean_val)
        self._update_stat('max', max_val)
        self._update_stat('nominal', self.stats.nominal_mm)
    
    def _update_view_breakdown(self):
        """Update filter breakdown based on current view mode."""
        if not self.stats:
            return
        
        total_cells = self.stats.total_cells
        if total_cells == 0:
            return
        
        def pct(count: int) -> float:
            return (count / total_cells) * 100
        
        # Update "Above" label with threshold value
        if 'above_label' in self._refs:
            if self.stats.has_nominal and self.stats.upper_threshold_mm:
                self._refs['above_label'].set_text(f'Above {self.stats.upper_threshold_mm:.2f}mm')
            else:
                self._refs['above_label'].set_text('Above 1.2× Nominal')
        
        # Toggle row visibility based on view mode
        # ORIGINAL: empty, filtered, valid
        # AUTO: empty, negative, above, filtered, valid
        # FINAL: all rows
        if self.view_mode == 'original':
            visible_rows = ['empty', 'filtered', 'valid']
        elif self.view_mode == 'auto':
            visible_rows = ['empty', 'negative', 'above', 'filtered', 'valid']
        else:  # final
            visible_rows = ['empty', 'negative', 'above', 'below', 'filtered', 'valid']
        
        all_rows = ['empty', 'negative', 'above', 'below', 'filtered', 'valid']
        for row_key in all_rows:
            container_key = f'{row_key}_container'
            if container_key in self._refs:
                if row_key in visible_rows:
                    self._refs[container_key].classes(remove='hidden')
                else:
                    self._refs[container_key].classes(add='hidden')
        
        if self.view_mode == 'original':
            # ORIGINAL: No filtering applied
            self._update_breakdown_row('empty', self.stats.original_empty, self.stats.original_empty_pct)
            
            # In original view: nothing is filtered yet
            self._update_breakdown_row('filtered', 0, 0)
            # Valid = all non-empty cells
            non_empty = total_cells - self.stats.original_empty
            self._update_breakdown_row('valid', non_empty, pct(non_empty))
            
        elif self.view_mode == 'auto':
            # AUTO: Only Layer 0+1+2 filters applied
            self._update_breakdown_row('empty', self.stats.original_empty, self.stats.original_empty_pct)
            self._update_breakdown_row('negative', self.stats.negative_values, self.stats.negative_values_pct)
            self._update_breakdown_row('above', self.stats.above_threshold if self.stats.has_nominal else 0,
                                       self.stats.above_threshold_pct if self.stats.has_nominal else 0)
            
            # Filtered = auto_filtered (Layer 0+1+2)
            self._update_breakdown_row('filtered', self.stats.auto_filtered, pct(self.stats.auto_filtered))
            # Valid = cells after auto filters
            auto_valid = total_cells - self.stats.auto_filtered
            self._update_breakdown_row('valid', auto_valid, pct(auto_valid))
            
        else:  # final
            # FINAL: All filters applied (default behavior)
            self._update_breakdown_row('empty', self.stats.original_empty, self.stats.original_empty_pct)
            self._update_breakdown_row('negative', self.stats.negative_values, self.stats.negative_values_pct)
            
            if self.stats.has_nominal:
                self._update_breakdown_row('above', self.stats.above_threshold, self.stats.above_threshold_pct)
            else:
                self._update_breakdown_row('above', 0, 0)
            
            if self.stats.has_min_real:
                self._update_breakdown_row('below', self.stats.below_min_real, self.stats.below_min_real_pct)
            else:
                self._update_breakdown_row('below', 0, 0)
            
            self._update_breakdown_row('filtered', self.stats.total_filtered, pct(self.stats.total_filtered))
            self._update_breakdown_row('valid', self.stats.valid_cells, self.stats.final_cleanliness_pct)
    
    def _update_warning_badge(self):
        """Update the warning badge visibility."""
        if 'warning_container' not in self._refs:
            return
        
        self._refs['warning_container'].clear()
        
        if self.stats and self.stats.low_cleanliness_warning:
            with self._refs['warning_container']:
                with ui.element('div').classes(
                    'flex items-center gap-1 bg-orange-100 text-orange-700 px-2 py-1 rounded-full cleanliness-warning'
                ):
                    ui.icon('warning', size='14px')
                    ui.label('Low Quality').classes('text-xs font-medium')
    
    def _update_view_buttons(self):
        """Update view button active states."""
        buttons = {
            'original': self._refs.get('btn_original'),
            'auto': self._refs.get('btn_auto'),
            'final': self._refs.get('btn_final'),
        }
        
        for mode, btn in buttons.items():
            if btn:
                if mode == self.view_mode:
                    btn.classes(add='active')
                else:
                    btn.classes(remove='active')
    
    def _update_view_description(self):
        """Update the view mode description and stats label."""
        if not self.stats:
            return
        
        # Update stats view label
        view_labels = {
            'original': '(Original)',
            'auto': '(Auto-Cleaned)',
            'final': '(Final)'
        }
        if 'stats_view_label' in self._refs:
            self._refs['stats_view_label'].set_text(view_labels.get(self.view_mode, '(Final)'))
        
        # Update description
        if 'view_description' not in self._refs:
            return
        
        if self.view_mode == 'original':
            text = f'Showing all {self.stats.total_cells:,} cells without any filtering applied.'
        elif self.view_mode == 'auto':
            cells_after_auto = self.stats.total_cells - self.stats.auto_filtered
            text = f'Showing {cells_after_auto:,} cells after removing negatives and readings above threshold.'
        else:
            text = f'Showing {self.stats.valid_cells:,} valid cells. Statistics below reflect this filtered view.'
        
        self._refs['view_description'].set_text(text)
    
    def _handle_view_change(self, mode: str):
        """Handle view mode button click."""
        if mode != self.view_mode:
            self.view_mode = mode
            self._update_gauge()
            self._update_view_buttons()
            self._update_view_description()
            self._update_view_breakdown()
            self._update_view_statistics()
            
            if self.on_view_change:
                self.on_view_change(mode)
    
    def _get_display_percentage(self) -> float:
        """Get the percentage to display based on view mode."""
        if not self.stats:
            return 0.0
        
        if self.view_mode == 'original':
            return 100.0
        elif self.view_mode == 'auto':
            return self.stats.base_cleanliness_pct
        else:
            return self.stats.final_cleanliness_pct
    
    def _get_view_label(self) -> str:
        """Get the label for current view mode."""
        labels = {
            'original': 'Original',
            'auto': 'Auto-Cleaned',
            'final': 'Final'
        }
        return labels.get(self.view_mode, 'Final')
    
    def _get_color_for_percentage(self, pct: float) -> str:
        """Get color based on percentage value."""
        if pct >= 90:
            return self.COLORS['good']
        elif pct >= 50:
            return self.COLORS['warning']
        else:
            return self.COLORS['critical']


def render_cleanliness_mini(stats: CleanlinessStats) -> ui.element:
    """
    Render a minimal cleanliness indicator.
    
    Useful for inline display in tables or lists.
    """
    summary = get_cleanliness_summary(stats)
    
    colors = {
        'good': ('text-green-600', 'bg-green-100'),
        'warning': ('text-orange-600', 'bg-orange-100'),
        'critical': ('text-red-600', 'bg-red-100'),
    }
    
    text_color, bg_color = colors.get(summary['status'], colors['good'])
    
    with ui.element('div').classes(f'inline-flex items-center gap-1 px-2 py-1 rounded-full {bg_color}') as container:
        ui.icon('analytics', size='14px').classes(text_color)
        ui.label(f'{stats.final_cleanliness_pct:.1f}%').classes(f'text-xs font-medium {text_color}')
    
    return container