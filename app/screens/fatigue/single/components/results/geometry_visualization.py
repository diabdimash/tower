# # app/screens/fatigue/single/components/results/geometry_visualization.py
# """
# Geometry visualization component for fatigue analysis.

# Shows cross-section view of:
# - Pipe wall with weld cap
# - Semi-elliptical surface crack (EXTERNAL/INTERNAL/PLATE)
# - Embedded elliptical crack (EMBEDDED/EMBEDDED_PLATE)
# - Year-by-year animation using analysis history

# Matches MATLAB visualization approach.
# """

# from typing import Optional, Dict, List, Any
# from nicegui import ui
# import logging

# from app.services.fatigue.types import CrackLocation

# logger = logging.getLogger(__name__)


# class GeometryVisualization:
#     """
#     SVG-based pipe cross-section visualization with crack.
    
#     Features:
#     - Surface semi-ellipse or embedded full ellipse
#     - Dimension lines for WT, a, 2c, p (embedment)
#     - Color-coded status based on a/WT ratio
#     - Year slider for animation through history
#     - Play/pause auto-advance
#     """
    
#     # Status colors
#     COLOR_SAFE = '#22c55e'      # Green - a/WT < 25%
#     COLOR_WARNING = '#eab308'   # Yellow - a/WT 25-50%
#     COLOR_CRITICAL = '#dc2626' # Red - a/WT > 50%
    
#     def __init__(self):
#         self._container: Optional[ui.element] = None
#         self._svg_container: Optional[ui.html] = None
#         self._info_container: Optional[ui.element] = None
#         self._slider: Optional[ui.slider] = None
#         self._play_btn: Optional[ui.button] = None
#         self._year_label: Optional[ui.label] = None
        
#         # Current state
#         self._wt_mm: float = 25.4  # Wall thickness
#         self._od_mm: float = 546.1  # Outer diameter
#         self._a_mm: float = 1.0  # Crack depth
#         self._c_mm: float = 2.0  # Crack half-length
#         self._p_mm: float = 0.0  # Embedment depth
#         self._crack_location: CrackLocation = CrackLocation.EXTERNAL
#         self._year: float = 0.0
        
#         # History for animation
#         self._history: Optional[Dict[str, List]] = None
#         self._current_index: int = 0
#         self._is_playing: bool = False
#         self._play_timer: Optional[ui.timer] = None
        
#         self._build_ui()
    
#     def _build_ui(self):
#         """Build the visualization UI."""
#         with ui.card().classes('w-full') as self._container:
#             ui.label('Geometry Visualization').classes('font-medium text-sm')
            
#             # Controls row
#             with ui.row().classes('w-full items-center gap-2'):
#                 self._play_btn = ui.button(
#                     icon='play_arrow',
#                     on_click=self._toggle_play
#                 ).props('flat dense').classes('w-8 h-8')
                
#                 self._slider = ui.slider(
#                     min=0, max=100, value=0,
#                     on_change=self._on_slider_change
#                 ).classes('flex-grow').props('label-always')
                
#                 self._year_label = ui.label('Year: 0.0').classes('text-sm w-24 text-right')
            
#             # SVG visualization
#             self._svg_container = ui.html('').classes('w-full')
            
#             # Info panel
#             with ui.row().classes('w-full gap-4 text-xs') as self._info_container:
#                 self._info_wt = ui.label('WT: --')
#                 self._info_a = ui.label('a: --')
#                 self._info_2c = ui.label('2c: --')
#                 self._info_p = ui.label('p: --').bind_visibility_from(self, '_show_embedment')
#                 self._info_ratio = ui.label('a/WT: --')
#                 self._info_status = ui.label('Status: --')
        
#         self._render_svg()
    
#     @property
#     def _show_embedment(self) -> bool:
#         """Whether to show embedment info."""
#         return self._crack_location.is_embedded if self._crack_location else False
    
#     def _get_status_color(self) -> str:
#         """Get color based on a/WT ratio."""
#         if self._wt_mm <= 0:
#             return self.COLOR_SAFE
#         ratio = self._a_mm / self._wt_mm
#         if ratio < 0.25:
#             return self.COLOR_SAFE
#         elif ratio < 0.50:
#             return self.COLOR_WARNING
#         return self.COLOR_CRITICAL
    
#     def _get_status_text(self) -> str:
#         """Get status text based on a/WT ratio."""
#         if self._wt_mm <= 0:
#             return 'OK Safe'
#         ratio = self._a_mm / self._wt_mm
#         if ratio < 0.25:
#             return 'OK Safe'
#         elif ratio < 0.50:
#             return '! Warning'
#         return 'X Critical'
    
#     def _render_svg(self):
#         """Render the SVG visualization."""
#         if not self._svg_container:
#             return
        
#         # SVG dimensions
#         svg_w, svg_h = 320, 200
#         margin = 20
        
#         # Scaling: fit wall thickness to ~60% of height
#         wall_display_h = svg_h * 0.55
#         scale = wall_display_h / self._wt_mm if self._wt_mm > 0 else 1
        
#         # Positions
#         wall_left = margin + 40
#         wall_right = svg_w - margin - 20
#         wall_width = wall_right - wall_left
#         wall_top = margin + 25
#         wall_bottom = wall_top + wall_display_h
        
#         # Weld cap dimensions
#         weld_h = 12
#         weld_w = wall_width * 0.3
#         weld_left = wall_left + (wall_width - weld_w) / 2
#         weld_right = weld_left + weld_w
        
#         # Crack dimensions (scaled)
#         crack_a_display = min(self._a_mm * scale, wall_display_h * 0.95)
#         crack_2c_display = min(2 * self._c_mm * scale, weld_w * 0.9)
#         crack_center_x = wall_left + wall_width / 2
        
#         # Color
#         crack_color = self._get_status_color()
        
#         # Determine crack position based on location
#         is_embedded = self._crack_location.is_embedded if self._crack_location else False
#         is_internal = self._crack_location == CrackLocation.INTERNAL if self._crack_location else False
        
#         if is_embedded:
#             # Embedded: full ellipse, positioned by embedment p from inside
#             p_display = self._p_mm * scale
#             # Crack center is at p + a/2 from inside surface
#             crack_center_y = wall_bottom - p_display - crack_a_display / 2
#             crack_svg = self._make_embedded_crack_svg(
#                 crack_center_x, crack_center_y,
#                 crack_2c_display / 2, crack_a_display / 2,
#                 crack_color
#             )
#         elif is_internal:
#             # Internal surface: semi-ellipse from bottom (inside)
#             crack_svg = self._make_surface_crack_svg(
#                 crack_center_x, wall_bottom,
#                 crack_2c_display / 2, crack_a_display,
#                 crack_color, from_bottom=True
#             )
#         else:
#             # External surface: semi-ellipse from top (outside) at weld toe
#             crack_svg = self._make_surface_crack_svg(
#                 crack_center_x, wall_top,
#                 crack_2c_display / 2, crack_a_display,
#                 crack_color, from_bottom=False
#             )
        
#         # Build SVG
#         svg = f'''
#         <svg width="{svg_w}" height="{svg_h}" xmlns="http://www.w3.org/2000/svg">
#             <!-- Background -->
#             <rect width="100%" height="100%" fill="#f8fafc"/>
            
#             <!-- Pipe wall -->
#             <rect x="{wall_left}" y="{wall_top}" 
#                   width="{wall_width}" height="{wall_display_h}"
#                   fill="#9ca3af" stroke="#6b7280" stroke-width="1"/>
            
#             <!-- Weld cap (trapezoid) -->
#             <polygon points="{weld_left},{wall_top} {weld_right},{wall_top} 
#                            {weld_right + 8},{wall_top - weld_h} {weld_left - 8},{wall_top - weld_h}"
#                      fill="#a16207" stroke="#854d0e" stroke-width="1"/>
            
#             <!-- Weld toe markers -->
#             <circle cx="{weld_left}" cy="{wall_top}" r="3" fill="#facc15"/>
#             <circle cx="{weld_right}" cy="{wall_top}" r="3" fill="#facc15"/>
            
#             <!-- Crack -->
#             {crack_svg}
            
#             <!-- Labels -->
#             <text x="{wall_left + wall_width/2}" y="{wall_top - weld_h - 8}" 
#                   text-anchor="middle" font-size="11" fill="#374151">OUTSIDE</text>
#             <text x="{wall_left + wall_width/2}" y="{wall_bottom + 15}" 
#                   text-anchor="middle" font-size="11" fill="#374151">INSIDE (bore)</text>
            
#             <!-- WT dimension line -->
#             <line x1="{wall_left - 8}" y1="{wall_top}" x2="{wall_left - 8}" y2="{wall_bottom}"
#                   stroke="#374151" stroke-width="1"/>
#             <line x1="{wall_left - 12}" y1="{wall_top}" x2="{wall_left - 4}" y2="{wall_top}" stroke="#374151"/>
#             <line x1="{wall_left - 12}" y1="{wall_bottom}" x2="{wall_left - 4}" y2="{wall_bottom}" stroke="#374151"/>
#             <text x="{wall_left - 15}" y="{wall_top + wall_display_h/2}" 
#                   text-anchor="end" font-size="10" fill="#374151" dominant-baseline="middle">WT</text>
            
#             <!-- Crack dimension annotations -->
#             {self._make_crack_dimensions_svg(crack_center_x, wall_top, wall_bottom, 
#                                               crack_a_display, crack_2c_display, 
#                                               is_embedded, is_internal)}
            
#             <!-- Progress bar -->
#             {self._make_progress_bar_svg(margin, svg_h - 12, svg_w - 2*margin)}
            
#             <!-- Location type indicator -->
#             <text x="{svg_w - margin}" y="{margin}" text-anchor="end" font-size="10" fill="#6b7280">
#                 {self._crack_location.display_name if self._crack_location else 'External'}
#             </text>
#         </svg>
#         '''
        
#         self._svg_container.content = svg
#         self._update_info_labels()
    
#     def _make_surface_crack_svg(self, cx: float, surface_y: float, 
#                                  rx: float, depth: float, color: str,
#                                  from_bottom: bool) -> str:
#         """Create SVG for surface semi-elliptical crack."""
#         if from_bottom:
#             # Growing upward from inside surface
#             return f'''
#             <ellipse cx="{cx}" cy="{surface_y}" rx="{rx}" ry="{depth}"
#                      fill="{color}" fill-opacity="0.7" stroke="{color}" stroke-width="2"
#                      clip-path="url(#clipBottom)"/>
#             <defs>
#                 <clipPath id="clipBottom">
#                     <rect x="{cx - rx - 10}" y="{surface_y - depth - 10}" 
#                           width="{2*rx + 20}" height="{depth + 10}"/>
#                 </clipPath>
#             </defs>
#             '''
#         else:
#             # Growing downward from outside surface
#             return f'''
#             <ellipse cx="{cx}" cy="{surface_y}" rx="{rx}" ry="{depth}"
#                      fill="{color}" fill-opacity="0.7" stroke="{color}" stroke-width="2"
#                      clip-path="url(#clipTop)"/>
#             <defs>
#                 <clipPath id="clipTop">
#                     <rect x="{cx - rx - 10}" y="{surface_y}" 
#                           width="{2*rx + 20}" height="{depth + 10}"/>
#                 </clipPath>
#             </defs>
#             '''
    
#     def _make_embedded_crack_svg(self, cx: float, cy: float,
#                                   rx: float, ry: float, color: str) -> str:
#         """Create SVG for embedded elliptical crack."""
#         return f'''
#         <ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"
#                  fill="{color}" fill-opacity="0.7" stroke="{color}" stroke-width="2"/>
#         '''
    
#     def _make_crack_dimensions_svg(self, cx: float, wall_top: float, wall_bottom: float,
#                                     a_display: float, c2_display: float,
#                                     is_embedded: bool, is_internal: bool) -> str:
#         """Create dimension lines for crack size."""
#         lines = []
        
#         if is_embedded:
#             # Show embedment p and crack depth a
#             p_display = self._p_mm * (wall_bottom - wall_top) / self._wt_mm if self._wt_mm > 0 else 0
#             crack_top = wall_bottom - p_display - a_display
#             crack_bottom = wall_bottom - p_display
            
#             # p dimension (from inside to crack)
#             if p_display > 5:
#                 lines.append(f'''
#                 <line x1="{cx + c2_display/2 + 15}" y1="{wall_bottom}" 
#                       x2="{cx + c2_display/2 + 15}" y2="{crack_bottom + a_display/2}"
#                       stroke="#374151" stroke-width="1" stroke-dasharray="2,2"/>
#                 <text x="{cx + c2_display/2 + 20}" y="{wall_bottom - p_display/2}" 
#                       font-size="9" fill="#374151">p</text>
#                 ''')
#         elif is_internal:
#             # Crack from inside
#             pass
#         else:
#             # Crack from outside (at weld toe)
#             pass
        
#         # 2c dimension (horizontal)
#         dim_y = wall_bottom + 25 if (is_embedded or is_internal) else wall_top - 25
#         lines.append(f'''
#         <line x1="{cx - c2_display/2}" y1="{dim_y}" x2="{cx + c2_display/2}" y2="{dim_y}"
#               stroke="#374151" stroke-width="1"/>
#         <line x1="{cx - c2_display/2}" y1="{dim_y - 3}" x2="{cx - c2_display/2}" y2="{dim_y + 3}" stroke="#374151"/>
#         <line x1="{cx + c2_display/2}" y1="{dim_y - 3}" x2="{cx + c2_display/2}" y2="{dim_y + 3}" stroke="#374151"/>
#         <text x="{cx}" y="{dim_y + 12}" text-anchor="middle" font-size="9" fill="#374151">2c</text>
#         ''')
        
#         return '\n'.join(lines)
    
#     def _make_progress_bar_svg(self, x: float, y: float, width: float) -> str:
#         """Create a/WT progress bar."""
#         ratio = self._a_mm / self._wt_mm if self._wt_mm > 0 else 0
#         fill_width = min(ratio, 1.0) * width
#         color = self._get_status_color()
        
#         return f'''
#         <rect x="{x}" y="{y}" width="{width}" height="6" fill="#e5e7eb" rx="2"/>
#         <rect x="{x}" y="{y}" width="{fill_width}" height="6" fill="{color}" rx="2"/>
#         <text x="{x + width + 5}" y="{y + 5}" font-size="8" fill="#374151">{ratio*100:.0f}%</text>
#         '''
    
#     def _update_info_labels(self):
#         """Update the info labels below SVG."""
#         if not self._info_container:
#             return
        
#         self._info_wt.text = f'WT: {self._wt_mm:.2f} mm'
#         self._info_a.text = f'a: {self._a_mm:.3f} mm'
#         self._info_2c.text = f'2c: {2*self._c_mm:.3f} mm'
        
#         if self._show_embedment:
#             self._info_p.text = f'p: {self._p_mm:.2f} mm'
#             self._info_p.set_visibility(True)
#         else:
#             self._info_p.set_visibility(False)
        
#         ratio = self._a_mm / self._wt_mm if self._wt_mm > 0 else 0
#         self._info_ratio.text = f'a/WT: {ratio:.1%}'
#         self._info_status.text = f'Status: {self._get_status_text()}'
        
#         # Update year label
#         if self._year_label:
#             self._year_label.text = f'Year: {self._year:.1f}'
    
#     def set_geometry(self, od_mm: float, wt_mm: float):
#         """Set pipe geometry."""
#         self._od_mm = od_mm
#         self._wt_mm = wt_mm
#         self._render_svg()
    
#     def set_crack(self, a_mm: float, c_mm: float, p_mm: float = 0.0,
#                   location: Optional[CrackLocation] = None):
#         """Set crack dimensions."""
#         self._a_mm = a_mm
#         self._c_mm = c_mm
#         self._p_mm = p_mm
#         if location:
#             self._crack_location = location
#         self._render_svg()
    
#     def set_location(self, location: CrackLocation):
#         """Set crack location type."""
#         self._crack_location = location
#         self._render_svg()
    
#     def set_history(self, history: Dict[str, List], 
#                     crack_location: Optional[CrackLocation] = None):
#         """
#         Set crack growth history for animation.
        
#         Args:
#             history: Dict with 'years', 'a_mm', 'two_c_mm' lists
#             crack_location: Crack location type
#         """
#         self._history = history
#         if crack_location:
#             self._crack_location = crack_location
        
#         if history and history.get('years'):
#             n_points = len(history['years'])
#             if self._slider:
#                 self._slider.max = max(n_points - 1, 1)
#                 self._slider.value = 0
#             self._current_index = 0
#             self._update_from_history(0)
#         else:
#             self._history = None
    
#     def _update_from_history(self, index: int):
#         """Update visualization from history at given index."""
#         if not self._history:
#             return
        
#         years = self._history.get('years', [])
#         a_mm = self._history.get('a_mm', [])
#         two_c_mm = self._history.get('two_c_mm', [])
        
#         if not years or index >= len(years):
#             return
        
#         self._current_index = index
#         self._year = years[index]
#         self._a_mm = a_mm[index] if index < len(a_mm) else self._a_mm
#         self._c_mm = two_c_mm[index] / 2 if index < len(two_c_mm) else self._c_mm
        
#         # TODO: Track p history for embedded flaws if needed
        
#         self._render_svg()
    
#     def _on_slider_change(self, e):
#         """Handle slider change."""
#         if self._history:
#             self._update_from_history(int(e.value))
    
#     def _toggle_play(self):
#         """Toggle play/pause animation."""
#         if self._is_playing:
#             self._stop_playback()
#         else:
#             self._start_playback()
    
#     def _start_playback(self):
#         """Start auto-advance animation."""
#         if not self._history:
#             return
        
#         self._is_playing = True
#         if self._play_btn:
#             self._play_btn.props('icon=pause')
        
#         def advance():
#             if not self._is_playing or not self._history:
#                 return
            
#             years = self._history.get('years', [])
#             if self._current_index < len(years) - 1:
#                 self._current_index += 1
#                 if self._slider:
#                     self._slider.value = self._current_index
#                 self._update_from_history(self._current_index)
#             else:
#                 self._stop_playback()
        
#         self._play_timer = ui.timer(0.2, advance)
    
#     def _stop_playback(self):
#         """Stop animation."""
#         self._is_playing = False
#         if self._play_btn:
#             self._play_btn.props('icon=play_arrow')
#         if self._play_timer:
#             self._play_timer.cancel()
#             self._play_timer = None
    
#     def update(self, state: Any = None, result: Any = None, 
#                history: Optional[Dict[str, List]] = None):
#         """
#         Update from state/result objects.
        
#         Called by ChartManager.
#         """
#         # Update geometry from state
#         if state and hasattr(state, 'session') and state.session:
#             session = state.session
#             self._od_mm = session.geometry.outer_diameter_mm
#             self._wt_mm = session.geometry.wall_thickness_mm
            
#             # Get crack location from joint
#             if hasattr(state, 'joint') and state.joint:
#                 self._crack_location = state.joint.crack_location
#                 self._p_mm = state.joint.initial_crack.embedment_mm
        
#         # Update with history for animation
#         if history:
#             self.set_history(history, self._crack_location)
#         elif result and hasattr(result, 'history') and result.history:
#             # Extract history from result
#             hist_data = {
#                 'years': result.history.years,
#                 'a_mm': result.history.a_mm,
#                 'two_c_mm': result.history.two_c_mm,
#             }
#             self.set_history(hist_data, self._crack_location)
#         else:
#             self._render_svg()
    
#     def clear(self):
#         """Reset to initial state."""
#         self._history = None
#         self._current_index = 0
#         self._year = 0.0
#         self._a_mm = 1.0
#         self._c_mm = 2.0
#         self._p_mm = 0.0
#         if self._slider:
#             self._slider.value = 0
#             self._slider.max = 100
#         self._stop_playback()
#         self._render_svg()








# # app/screens/fatigue/single/components/results/geometry_visualization.py
# """
# Geometry visualization component for fatigue analysis.
# Fixed version with proper SVG scaling.
# """

# from typing import Optional, Dict, List, Any
# from nicegui import ui
# import logging

# from app.services.fatigue.types import CrackLocation

# logger = logging.getLogger(__name__)


# class GeometryVisualization:
#     """
#     SVG-based pipe cross-section visualization with crack.
    
#     Uses fixed viewBox for consistent scaling regardless of container size.
#     """
    
#     # Status colors
#     COLOR_SAFE = '#22c55e'
#     COLOR_WARNING = '#f59e0b'
#     COLOR_CRITICAL = '#dc2626'
#     COLOR_WALL = '#6b7280'
#     COLOR_WELD = '#92400e'
#     COLOR_WELD_TOE = '#fbbf24'
    
#     # Fixed viewBox dimensions (internal coordinate system)
#     VB_W = 400
#     VB_H = 200
    
#     def __init__(self):
#         self._container: Optional[ui.element] = None
#         self._svg_container: Optional[ui.html] = None
#         self._slider: Optional[ui.slider] = None
#         self._play_btn: Optional[ui.button] = None
#         self._year_label: Optional[ui.label] = None
#         self._location_badge: Optional[ui.badge] = None
        
#         # Geometry state
#         self._wt_mm: float = 25.4
#         self._od_mm: float = 546.1
        
#         # Crack state
#         self._a_mm: float = 1.0
#         self._c_mm: float = 2.0
#         self._p_mm: float = 0.0
#         self._crack_location: CrackLocation = CrackLocation.EXTERNAL
#         self._year: float = 0.0
        
#         # Animation state
#         self._history: Optional[Dict[str, List]] = None
#         self._current_index: int = 0
#         self._max_index: int = 0
#         self._is_playing: bool = False
#         self._play_timer: Optional[ui.timer] = None
        
#         self._info_labels: Dict[str, ui.label] = {}
        
#         self._build_ui()
    
#     def _build_ui(self):
#         """Build the visualization UI."""
#         with ui.column().classes('w-full h-full gap-0') as self._container:
#             # Header row
#             with ui.row().classes('w-full items-center justify-between px-2 py-1'):
#                 ui.label('Pipe Cross-Section').classes('font-medium text-sm')
#                 self._location_badge = ui.badge('EXTERNAL').props('color=primary outline')
            
#             # SVG container - use flex-grow and set explicit style
#             with ui.element('div').classes('w-full flex-grow relative').style('min-height: 120px'):
#                 self._svg_container = ui.html('').classes('absolute inset-0')
            
#             # Controls row
#             with ui.row().classes('w-full items-center gap-2 px-2 py-1'):
#                 self._play_btn = ui.button(
#                     icon='play_arrow',
#                     on_click=self._toggle_play
#                 ).props('flat dense round size=sm')
                
#                 self._slider = ui.slider(
#                     min=0, max=100, value=0,
#                     on_change=self._on_slider_change
#                 ).classes('flex-grow')
                
#                 self._year_label = ui.label('Year: 0.0').classes('text-xs w-16 text-right font-mono')
            
#             # Info row - compact
#             with ui.row().classes('w-full gap-2 px-2 py-1 text-xs flex-wrap bg-gray-50 rounded'):
#                 self._info_labels['wt'] = ui.label('WT: --').classes('font-mono')
#                 self._info_labels['a'] = ui.label('a: --').classes('font-mono text-red-600')
#                 self._info_labels['2c'] = ui.label('2c: --').classes('font-mono text-blue-600')
#                 self._info_labels['p'] = ui.label('p: --').classes('font-mono text-purple-600')
#                 self._info_labels['ratio'] = ui.label('a/WT: --').classes('font-mono font-medium')
        
#         self._render_svg()
    
#     @property
#     def _is_embedded(self) -> bool:
#         return self._crack_location in (CrackLocation.EMBEDDED, CrackLocation.EMBEDDED_PLATE)
    
#     @property
#     def _is_internal(self) -> bool:
#         return self._crack_location == CrackLocation.INTERNAL
    
#     def _get_a_wt_ratio(self) -> float:
#         if self._wt_mm <= 0:
#             return 0.0
#         return self._a_mm / self._wt_mm
    
#     def _get_status_color(self) -> str:
#         ratio = self._get_a_wt_ratio()
#         if ratio < 0.25:
#             return self.COLOR_SAFE
#         elif ratio < 0.50:
#             return self.COLOR_WARNING
#         return self.COLOR_CRITICAL
    
#     def _render_svg(self):
#         """Render the SVG visualization with proper scaling."""
#         if not self._svg_container:
#             return
        
#         # Use fixed viewBox coordinates
#         W, H = self.VB_W, self.VB_H
#         margin = 20
        
#         # Wall section layout
#         wall_h = H * 0.45  # Wall takes 45% of height
#         wall_top = margin + 30  # Room for "OUTSIDE" label and weld
#         wall_bottom = wall_top + wall_h
#         wall_left = margin + 35
#         wall_right = W - margin - 20
#         wall_width = wall_right - wall_left
#         wall_cx = wall_left + wall_width / 2
        
#         # Scale factor: pixels per mm of wall thickness
#         scale = wall_h / self._wt_mm if self._wt_mm > 0 else 1.0
        
#         # Weld cap
#         weld_w = wall_width * 0.30
#         weld_h = 10
#         weld_left = wall_cx - weld_w / 2
#         weld_right = wall_cx + weld_w / 2
#         weld_top = wall_top - weld_h
        
#         # Crack dimensions (scaled, with limits)
#         crack_a_px = min(self._a_mm * scale, wall_h * 0.9)
#         crack_c_px = min(self._c_mm * scale, weld_w * 0.7)
#         crack_p_px = self._p_mm * scale
        
#         crack_color = self._get_status_color()
        
#         # Build SVG with proper viewBox for scaling
#         svg = f'''
#         <svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid meet" 
#              style="width: 100%; height: 100%;" xmlns="http://www.w3.org/2000/svg">
            
#             <!-- Background -->
#             <rect width="100%" height="100%" fill="#fafafa"/>
            
#             <!-- Clip paths -->
#             <defs>
#                 <clipPath id="clipExt">
#                     <rect x="{wall_cx - crack_c_px - 5}" y="{wall_top}" 
#                           width="{2 * crack_c_px + 10}" height="{crack_a_px + 5}"/>
#                 </clipPath>
#                 <clipPath id="clipInt">
#                     <rect x="{wall_cx - crack_c_px - 5}" y="{wall_bottom - crack_a_px - 5}" 
#                           width="{2 * crack_c_px + 10}" height="{crack_a_px + 5}"/>
#                 </clipPath>
#             </defs>
            
#             <!-- Labels -->
#             <text x="{wall_cx}" y="{weld_top - 6}" text-anchor="middle" 
#                   font-size="9" fill="#6b7280">OUTSIDE</text>
#             <text x="{wall_cx}" y="{wall_bottom + 12}" text-anchor="middle" 
#                   font-size="9" fill="#6b7280">INSIDE (bore)</text>
            
#             <!-- Pipe wall -->
#             <rect x="{wall_left}" y="{wall_top}" width="{wall_width}" height="{wall_h}"
#                   fill="{self.COLOR_WALL}" stroke="#4b5563" stroke-width="1"/>
            
#             <!-- Weld cap -->
#             <polygon points="{weld_left},{wall_top} {weld_right},{wall_top} 
#                            {weld_right + 6},{weld_top} {weld_left - 6},{weld_top}"
#                      fill="{self.COLOR_WELD}" stroke="#78350f" stroke-width="0.5"/>
            
#             <!-- Weld toes -->
#             <circle cx="{weld_left}" cy="{wall_top}" r="3" fill="{self.COLOR_WELD_TOE}"/>
#             <circle cx="{weld_right}" cy="{wall_top}" r="3" fill="{self.COLOR_WELD_TOE}"/>
            
#             <!-- Crack -->
#             {self._make_crack_svg(wall_cx, wall_top, wall_bottom, crack_a_px, crack_c_px, crack_p_px, crack_color)}
            
#             <!-- WT dimension -->
#             <line x1="{wall_left - 8}" y1="{wall_top}" x2="{wall_left - 8}" y2="{wall_bottom}"
#                   stroke="#374151" stroke-width="0.5"/>
#             <line x1="{wall_left - 12}" y1="{wall_top}" x2="{wall_left - 4}" y2="{wall_top}" stroke="#374151" stroke-width="0.5"/>
#             <line x1="{wall_left - 12}" y1="{wall_bottom}" x2="{wall_left - 4}" y2="{wall_bottom}" stroke="#374151" stroke-width="0.5"/>
#             <text x="{wall_left - 14}" y="{wall_top + wall_h/2}" text-anchor="end" 
#                   font-size="8" fill="#374151" dominant-baseline="middle">WT</text>
            
#             <!-- Crack dimensions -->
#             {self._make_dimensions_svg(wall_cx, wall_top, wall_bottom, crack_a_px, crack_c_px, crack_p_px)}
            
#             <!-- Progress bar -->
#             {self._make_progress_bar(margin, H - 12, W - 2*margin)}
#         </svg>
#         '''
        
#         self._svg_container.content = svg
#         self._update_info_labels()
    
#     def _make_crack_svg(self, cx: float, wall_top: float, wall_bottom: float,
#                         a_px: float, c_px: float, p_px: float, color: str) -> str:
#         """Generate crack SVG based on location type."""
        
#         if a_px < 1 or c_px < 1:
#             return '<!-- Crack too small to display -->'
        
#         if self._is_embedded:
#             # Full ellipse buried in wall
#             # Center at: (inside surface) + p + a/2
#             cy = wall_bottom - p_px - a_px / 2
#             ry = a_px / 2  # Half the depth for full ellipse
            
#             return f'''
#             <ellipse cx="{cx}" cy="{cy}" rx="{c_px}" ry="{ry}"
#                      fill="{color}" fill-opacity="0.8" stroke="{color}" stroke-width="1.5"/>
#             <line x1="{cx - c_px}" y1="{cy}" x2="{cx + c_px}" y2="{cy}" 
#                   stroke="white" stroke-width="0.5" stroke-dasharray="2,2"/>
#             '''
        
#         elif self._is_internal:
#             # Semi-ellipse from inside (bottom), growing up
#             return f'''
#             <ellipse cx="{cx}" cy="{wall_bottom}" rx="{c_px}" ry="{a_px}"
#                      fill="{color}" fill-opacity="0.8" stroke="{color}" stroke-width="1.5"
#                      clip-path="url(#clipInt)"/>
#             <circle cx="{cx}" cy="{wall_bottom - a_px}" r="2" fill="white" stroke="{color}"/>
#             '''
        
#         else:
#             # EXTERNAL: Semi-ellipse from outside (top), growing down
#             return f'''
#             <ellipse cx="{cx}" cy="{wall_top}" rx="{c_px}" ry="{a_px}"
#                      fill="{color}" fill-opacity="0.8" stroke="{color}" stroke-width="1.5"
#                      clip-path="url(#clipExt)"/>
#             <circle cx="{cx}" cy="{wall_top + a_px}" r="2" fill="white" stroke="{color}"/>
#             '''
    
#     def _make_dimensions_svg(self, cx: float, wall_top: float, wall_bottom: float,
#                               a_px: float, c_px: float, p_px: float) -> str:
#         """Generate dimension annotations."""
#         lines = []
        
#         # 'a' depth dimension
#         if self._is_embedded:
#             # Embedded: show from crack center
#             cy = wall_bottom - p_px - a_px / 2
#             dim_x = cx + c_px + 12
#             crack_top = cy - a_px / 2
#             crack_bot = cy + a_px / 2
            
#             lines.append(f'''
#             <line x1="{dim_x}" y1="{crack_top}" x2="{dim_x}" y2="{crack_bot}"
#                   stroke="#dc2626" stroke-width="0.5"/>
#             <text x="{dim_x + 4}" y="{cy}" font-size="8" fill="#dc2626" dominant-baseline="middle">a</text>
#             ''')
            
#             # Embedment 'p'
#             if p_px > 5:
#                 lines.append(f'''
#                 <line x1="{dim_x + 15}" y1="{wall_bottom}" x2="{dim_x + 15}" y2="{crack_bot}"
#                       stroke="#7c3aed" stroke-width="0.5" stroke-dasharray="2,1"/>
#                 <text x="{dim_x + 19}" y="{wall_bottom - p_px/2}" font-size="8" fill="#7c3aed" dominant-baseline="middle">p</text>
#                 ''')
        
#         elif self._is_internal:
#             dim_x = cx + c_px + 12
#             lines.append(f'''
#             <line x1="{dim_x}" y1="{wall_bottom}" x2="{dim_x}" y2="{wall_bottom - a_px}"
#                   stroke="#dc2626" stroke-width="0.5"/>
#             <text x="{dim_x + 4}" y="{wall_bottom - a_px/2}" font-size="8" fill="#dc2626" dominant-baseline="middle">a</text>
#             ''')
        
#         else:
#             # External
#             dim_x = cx + c_px + 12
#             lines.append(f'''
#             <line x1="{dim_x}" y1="{wall_top}" x2="{dim_x}" y2="{wall_top + a_px}"
#                   stroke="#dc2626" stroke-width="0.5"/>
#             <text x="{dim_x + 4}" y="{wall_top + a_px/2}" font-size="8" fill="#dc2626" dominant-baseline="middle">a</text>
#             ''')
        
#         # '2c' length dimension (always shown)
#         dim_y = wall_bottom + 22
#         lines.append(f'''
#         <line x1="{cx - c_px}" y1="{dim_y}" x2="{cx + c_px}" y2="{dim_y}"
#               stroke="#2563eb" stroke-width="0.5"/>
#         <line x1="{cx - c_px}" y1="{dim_y - 3}" x2="{cx - c_px}" y2="{dim_y + 3}" stroke="#2563eb" stroke-width="0.5"/>
#         <line x1="{cx + c_px}" y1="{dim_y - 3}" x2="{cx + c_px}" y2="{dim_y + 3}" stroke="#2563eb" stroke-width="0.5"/>
#         <text x="{cx}" y="{dim_y + 9}" text-anchor="middle" font-size="8" fill="#2563eb">2c</text>
#         ''')
        
#         return '\n'.join(lines)
    
#     def _make_progress_bar(self, x: float, y: float, width: float) -> str:
#         """Create a/WT progress bar."""
#         ratio = min(self._get_a_wt_ratio(), 1.0)
#         fill_w = ratio * width
#         color = self._get_status_color()
        
#         return f'''
#         <rect x="{x}" y="{y}" width="{width}" height="5" fill="#e5e7eb" rx="2"/>
#         <rect x="{x}" y="{y}" width="{fill_w}" height="5" fill="{color}" rx="2"/>
#         <line x1="{x + 0.25*width}" y1="{y}" x2="{x + 0.25*width}" y2="{y + 5}" stroke="#9ca3af" stroke-width="0.5"/>
#         <line x1="{x + 0.5*width}" y1="{y}" x2="{x + 0.5*width}" y2="{y + 5}" stroke="#9ca3af" stroke-width="0.5"/>
#         <text x="{x + width + 4}" y="{y + 4}" font-size="7" fill="#374151">{ratio*100:.0f}%</text>
#         '''
    
#     def _update_info_labels(self):
#         """Update info labels."""
#         self._info_labels['wt'].text = f'WT: {self._wt_mm:.1f}mm'
#         self._info_labels['a'].text = f'a: {self._a_mm:.2f}mm'
#         self._info_labels['2c'].text = f'2c: {2*self._c_mm:.2f}mm'
        
#         if self._is_embedded:
#             self._info_labels['p'].text = f'p: {self._p_mm:.1f}mm'
#             self._info_labels['p'].set_visibility(True)
#         else:
#             self._info_labels['p'].set_visibility(False)
        
#         ratio = self._get_a_wt_ratio()
#         self._info_labels['ratio'].text = f'a/WT: {ratio:.1%}'
        
#         if self._year_label:
#             self._year_label.text = f'Yr: {self._year:.1f}'
        
#         if self._location_badge:
#             name = self._crack_location.display_name if self._crack_location else 'External'
#             self._location_badge.text = name
#             if self._is_embedded:
#                 self._location_badge.props('color=purple outline')
#             elif self._is_internal:
#                 self._location_badge.props('color=orange outline')
#             else:
#                 self._location_badge.props('color=primary outline')
    
#     # =======================================================================
#     # PUBLIC API
#     # =======================================================================
    
#     def set_geometry(self, od_mm: float, wt_mm: float):
#         """Set pipe geometry."""
#         self._od_mm = od_mm
#         self._wt_mm = max(1.0, wt_mm)
#         self._render_svg()
    
#     def set_crack(self, a_mm: float, c_mm: float, p_mm: float = 0.0,
#                   location: Optional[CrackLocation] = None):
#         """Set crack dimensions."""
#         self._a_mm = max(0.1, a_mm)
#         self._c_mm = max(0.1, c_mm)
#         self._p_mm = max(0.0, p_mm)
#         if location is not None:
#             self._crack_location = location
#         self._render_svg()
    
#     def set_location(self, location: CrackLocation):
#         """Set crack location type."""
#         self._crack_location = location
#         self._render_svg()
    
#     def set_history(self, history: Dict[str, List], 
#                     crack_location: Optional[CrackLocation] = None):
#         """Set history for animation."""
#         if not history:
#             self._history = None
#             return
        
#         years = history.get('years', [])
#         a_mm = history.get('a_mm', [])
#         two_c_mm = history.get('two_c_mm', [])
        
#         if not years or not a_mm:
#             self._history = None
#             return
        
#         self._history = {
#             'years': list(years),
#             'a_mm': list(a_mm),
#             'two_c_mm': list(two_c_mm) if two_c_mm else [2 * self._c_mm] * len(years),
#         }
        
#         if crack_location is not None:
#             self._crack_location = crack_location
        
#         self._max_index = max(len(years) - 1, 0)
#         if self._slider:
#             self._slider.max = self._max_index
#             self._slider.value = 0
        
#         self._current_index = 0
#         self._update_from_history(0)
    
#     def _update_from_history(self, index: int):
#         """Update from history index."""
#         if not self._history:
#             return
        
#         years = self._history['years']
#         a_mm = self._history['a_mm']
#         two_c_mm = self._history['two_c_mm']
        
#         index = max(0, min(index, len(years) - 1))
#         self._current_index = index
        
#         self._year = years[index]
#         self._a_mm = a_mm[index] if index < len(a_mm) else self._a_mm
#         self._c_mm = (two_c_mm[index] / 2) if index < len(two_c_mm) else self._c_mm
        
#         self._render_svg()
    
#     def _on_slider_change(self, e):
#         """Handle slider change."""
#         if self._history:
#             self._update_from_history(int(e.value))
    
#     def _toggle_play(self):
#         """Toggle animation."""
#         if self._is_playing:
#             self._stop_playback()
#         else:
#             self._start_playback()
    
#     def _start_playback(self):
#         """Start animation."""
#         if not self._history or self._max_index <= 0:
#             return
        
#         self._is_playing = True
#         if self._play_btn:
#             self._play_btn.props('icon=pause')
        
#         def advance():
#             if not self._is_playing:
#                 return
#             if self._current_index < self._max_index:
#                 self._current_index += 1
#                 if self._slider:
#                     self._slider.value = self._current_index
#                 self._update_from_history(self._current_index)
#             else:
#                 self._stop_playback()
        
#         self._play_timer = ui.timer(0.1, advance)
    
#     def _stop_playback(self):
#         """Stop animation."""
#         self._is_playing = False
#         if self._play_btn:
#             self._play_btn.props('icon=play_arrow')
#         if self._play_timer:
#             self._play_timer.cancel()
#             self._play_timer = None
    
#     def update(self, result: Any = None, history: Optional[Dict[str, List]] = None):
#         """Update from ChartManager."""
#         if history:
#             self.set_history(history, self._crack_location)
#         elif result and hasattr(result, 'get_history'):
#             h = result.get_history()
#             if h:
#                 self.set_history(h, self._crack_location)
#         else:
#             self._render_svg()
    
#     def clear(self):
#         """Reset state."""
#         self._history = None
#         self._current_index = 0
#         self._year = 0.0
#         self._a_mm = 1.0
#         self._c_mm = 2.0
#         self._p_mm = 0.0
#         if self._slider:
#             self._slider.value = 0
#             self._slider.max = 100
#         self._stop_playback()
#         self._render_svg()











# # app/screens/fatigue/single/components/results/geometry_visualization.py
# """
# Geometry visualization component for fatigue analysis.
# """

# from typing import Optional, Dict, List, Any
# from nicegui import ui
# import logging

# from app.services.fatigue.types import CrackLocation

# logger = logging.getLogger(__name__)


# class GeometryVisualization:
#     """
#     SVG-based pipe cross-section visualization with crack animation.
#     """
    
#     # Colors
#     WALL_COLOR = '#64748b'
#     WALL_STROKE = '#475569'
#     WELD_COLOR = '#b45309'
#     WELD_STROKE = '#92400e'
#     WELD_TOE_COLOR = '#fbbf24'
    
#     CRACK_SAFE = '#22c55e'
#     CRACK_WARNING = '#f59e0b'
#     CRACK_CRITICAL = '#ef4444'
    
#     DIM_COLOR_A = '#dc2626'    # Red for depth
#     DIM_COLOR_2C = '#2563eb'   # Blue for length
#     DIM_COLOR_P = '#7c3aed'    # Purple for embedment
    
#     VB_W = 400
#     VB_H = 200
    
#     def __init__(self):
#         self._container: Optional[ui.element] = None
#         self._svg_container: Optional[ui.html] = None
#         self._slider: Optional[ui.slider] = None
#         self._play_btn: Optional[ui.button] = None
#         self._year_label: Optional[ui.label] = None
#         self._location_badge: Optional[ui.badge] = None
        
#         # Geometry
#         self._wt_mm: float = 25.4
#         self._od_mm: float = 546.1
        
#         # Crack state
#         self._a_mm: float = 1.0
#         self._c_mm: float = 2.0
#         self._p_mm: float = 0.0
#         self._crack_location: CrackLocation = CrackLocation.EXTERNAL
#         self._year: float = 0.0
        
#         # Animation - simplified
#         self._history: Optional[Dict[str, List]] = None
#         self._max_year: float = 1.0
#         self._is_playing: bool = False
#         self._play_timer: Optional[ui.timer] = None
        
#         self._info_labels: Dict[str, ui.label] = {}
#         self._build_ui()
    
#     def _build_ui(self):
#         """Build the UI."""
#         with ui.column().classes('w-full h-full gap-1 p-2') as self._container:
#             # Header
#             with ui.row().classes('w-full items-center justify-between'):
#                 ui.label('Cross-Section View').classes('text-sm font-medium text-gray-700')
#                 self._location_badge = ui.badge('External Surface').props('outline color=blue-grey')
            
#             # SVG area
#             with ui.element('div').classes('w-full flex-grow flex items-center justify-center').style('min-height: 120px'):
#                 self._svg_container = ui.html('').classes('w-full h-full')
            
#             # Year slider with play button
#             with ui.row().classes('w-full items-center gap-2'):
#                 self._play_btn = ui.button(icon='play_arrow', on_click=self._toggle_play) \
#                     .props('flat dense round size=sm color=primary')
                
#                 # Slider from 0 to 100 (percentage of max year)
#                 self._slider = ui.slider(min=0, max=100, step=0.5, value=0, on_change=self._on_slider_change) \
#                     .classes('flex-grow')
                
#                 self._year_label = ui.label('Year 0.0 / 0.0').classes('text-xs font-mono w-28 text-right')
            
#             # Info row - simplified
#             with ui.row().classes('w-full items-center justify-between text-xs bg-gray-50 rounded px-2 py-1'):
#                 with ui.row().classes('gap-3'):
#                     self._info_labels['wt'] = ui.label('WT: 25.4 mm').classes('font-mono')
#                     self._info_labels['a'] = ui.label('a: 1.00 mm').classes('font-mono text-red-600 font-medium')
#                     self._info_labels['2c'] = ui.label('2c: 4.00 mm').classes('font-mono text-blue-600 font-medium')
#                     self._info_labels['p'] = ui.label('p: 0.0 mm').classes('font-mono text-purple-600')
                
#                 self._info_labels['ratio'] = ui.label('a/WT: 3.9%').classes('font-mono font-bold')
        
#         self._render_svg()
    
#     @property
#     def _is_embedded(self) -> bool:
#         return self._crack_location in (CrackLocation.EMBEDDED, CrackLocation.EMBEDDED_PLATE)
    
#     @property
#     def _is_internal(self) -> bool:
#         return self._crack_location == CrackLocation.INTERNAL
    
#     def _get_ratio(self) -> float:
#         return self._a_mm / self._wt_mm if self._wt_mm > 0 else 0
    
#     def _get_crack_color(self) -> str:
#         ratio = self._get_ratio()
#         if ratio < 0.25:
#             return self.CRACK_SAFE
#         elif ratio < 0.5:
#             return self.CRACK_WARNING
#         return self.CRACK_CRITICAL
    
#     def _render_svg(self):
#         """Render the SVG."""
#         if not self._svg_container:
#             return
        
#         W, H = self.VB_W, self.VB_H
        
#         # Layout
#         wall_h = 80
#         wall_w = 220
#         wall_x = (W - wall_w) / 2
#         wall_y = 55  # OD surface (top)
#         wall_y2 = wall_y + wall_h  # ID surface (bottom)
#         wall_cx = W / 2
        
#         # Scale
#         scale = wall_h / self._wt_mm if self._wt_mm > 0 else 1
        
#         # Weld cap
#         weld_base_w = 70
#         weld_top_w = 50
#         weld_h = 14
#         weld_x1 = wall_cx - weld_base_w / 2
#         weld_x2 = wall_cx + weld_base_w / 2
#         weld_x3 = wall_cx + weld_top_w / 2
#         weld_x4 = wall_cx - weld_top_w / 2
#         weld_y_top = wall_y - weld_h
        
#         # Crack dimensions (scaled)
#         crack_a = min(self._a_mm * scale, wall_h * 0.95)
#         crack_c = min(self._c_mm * scale, weld_base_w * 0.9)
#         crack_p = self._p_mm * scale
#         crack_color = self._get_crack_color()
        
#         # Calculate crack position for dimension lines
#         if self._is_embedded:
#             crack_cy = wall_y2 - crack_p - crack_a / 2
#             crack_top = crack_cy - crack_a / 2
#             crack_bottom = crack_cy + crack_a / 2
#         elif self._is_internal:
#             crack_cy = wall_y2 - crack_a / 2
#             crack_top = wall_y2 - crack_a
#             crack_bottom = wall_y2
#         else:  # External
#             crack_cy = wall_y + crack_a / 2
#             crack_top = wall_y
#             crack_bottom = wall_y + crack_a
        
#         svg = f'''
#         <svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid meet" 
#              style="width:100%; height:100%;" xmlns="http://www.w3.org/2000/svg">
            
#             <defs>
#                 <clipPath id="clipExt">
#                     <rect x="0" y="{wall_y}" width="{W}" height="{wall_h + 10}"/>
#                 </clipPath>
#                 <clipPath id="clipInt">
#                     <rect x="0" y="{wall_y}" width="{W}" height="{wall_h}"/>
#                 </clipPath>
#                 <linearGradient id="wallGrad" x1="0%" y1="0%" x2="0%" y2="100%">
#                     <stop offset="0%" style="stop-color:#94a3b8"/>
#                     <stop offset="100%" style="stop-color:#64748b"/>
#                 </linearGradient>
#                 <linearGradient id="weldGrad" x1="0%" y1="100%" x2="0%" y2="0%">
#                     <stop offset="0%" style="stop-color:#92400e"/>
#                     <stop offset="100%" style="stop-color:#d97706"/>
#                 </linearGradient>
#             </defs>
            
#             <!-- OD label -->
#             <text x="{wall_cx}" y="22" text-anchor="middle" font-size="11" 
#                   fill="#475569" font-weight="600">OD (Outside)</text>
            
#             <!-- Pipe wall -->
#             <rect x="{wall_x}" y="{wall_y}" width="{wall_w}" height="{wall_h}"
#                   fill="url(#wallGrad)" stroke="{self.WALL_STROKE}" stroke-width="2" rx="2"/>
            
#             <!-- Weld cap -->
#             <path d="M {weld_x1} {wall_y} 
#                      L {weld_x4} {weld_y_top} 
#                      Q {wall_cx} {weld_y_top - 5} {weld_x3} {weld_y_top}
#                      L {weld_x2} {wall_y} Z"
#                   fill="url(#weldGrad)" stroke="{self.WELD_STROKE}" stroke-width="1"/>
            
#             <!-- Weld toes -->
#             <circle cx="{weld_x1}" cy="{wall_y}" r="4" fill="{self.WELD_TOE_COLOR}" stroke="#92400e" stroke-width="1"/>
#             <circle cx="{weld_x2}" cy="{wall_y}" r="4" fill="{self.WELD_TOE_COLOR}" stroke="#92400e" stroke-width="1"/>
            
#             <!-- ID label -->
#             <text x="{wall_cx}" y="{wall_y2 + 16}" text-anchor="middle" font-size="11" 
#                   fill="#475569" font-weight="600">ID (Bore)</text>
            
#             <!-- WT dimension on left -->
#             <line x1="{wall_x - 12}" y1="{wall_y}" x2="{wall_x - 12}" y2="{wall_y2}"
#                   stroke="#475569" stroke-width="1"/>
#             <line x1="{wall_x - 18}" y1="{wall_y}" x2="{wall_x - 6}" y2="{wall_y}" stroke="#475569"/>
#             <line x1="{wall_x - 18}" y1="{wall_y2}" x2="{wall_x - 6}" y2="{wall_y2}" stroke="#475569"/>
#             <text x="{wall_x - 22}" y="{wall_y + wall_h/2}" text-anchor="end" font-size="10" 
#                   fill="#475569" dominant-baseline="middle" font-weight="500">WT</text>
            
#             <!-- Crack -->
#             {self._render_crack(wall_cx, wall_y, wall_y2, crack_a, crack_c, crack_p, crack_color)}
            
#             <!-- Dimension lines attached to crack -->
#             {self._render_attached_dimensions(wall_cx, wall_y, wall_y2, crack_a, crack_c, crack_p, crack_top, crack_bottom, crack_cy)}
#         </svg>
#         '''
        
#         self._svg_container.content = svg
#         self._update_labels()
    
#     def _render_crack(self, cx: float, wall_y: float, wall_y2: float,
#                       a: float, c: float, p: float, color: str) -> str:
#         """Render crack based on type."""
        
#         if a < 0.5 or c < 0.5:
#             return '<!-- Crack too small -->'
        
#         if self._is_embedded:
#             cy = wall_y2 - p - a / 2
#             ry = a / 2
            
#             return f'''
#             <ellipse cx="{cx}" cy="{cy}" rx="{c}" ry="{ry}"
#                      fill="{color}" fill-opacity="0.9" stroke="{color}" stroke-width="2"/>
#             '''
        
#         elif self._is_internal:
#             return f'''
#             <ellipse cx="{cx}" cy="{wall_y2}" rx="{c}" ry="{a}"
#                      fill="{color}" fill-opacity="0.9" stroke="{color}" stroke-width="2"
#                      clip-path="url(#clipInt)"/>
#             <circle cx="{cx}" cy="{wall_y2 - a}" r="2.5" fill="white" stroke="{color}" stroke-width="1.5"/>
#             '''
        
#         else:
#             return f'''
#             <ellipse cx="{cx}" cy="{wall_y}" rx="{c}" ry="{a}"
#                      fill="{color}" fill-opacity="0.9" stroke="{color}" stroke-width="2"
#                      clip-path="url(#clipExt)"/>
#             <circle cx="{cx}" cy="{wall_y + a}" r="2.5" fill="white" stroke="{color}" stroke-width="1.5"/>
#             '''
    
#     def _render_attached_dimensions(self, cx: float, wall_y: float, wall_y2: float,
#                                      a: float, c: float, p: float,
#                                      crack_top: float, crack_bottom: float, crack_cy: float) -> str:
#         """Render dimension lines attached directly to the crack."""
#         lines = []
        
#         # ================================================================
#         # 'a' dimension - vertical line ON the crack
#         # ================================================================
        
#         if self._is_embedded:
#             # For embedded: show full crack height (2a effectively, but labeled as 'a')
#             a_x = cx + c + 8  # Just to the right of crack
#             a_top = crack_top
#             a_bottom = crack_bottom
#             a_mid = crack_cy
#         elif self._is_internal:
#             # From crack tip to ID surface
#             a_x = cx + c + 8
#             a_top = wall_y2 - a
#             a_bottom = wall_y2
#             a_mid = wall_y2 - a / 2
#         else:
#             # External: from OD surface to crack tip
#             a_x = cx + c + 8
#             a_top = wall_y
#             a_bottom = wall_y + a
#             a_mid = wall_y + a / 2
        
#         lines.append(f'''
#         <!-- 'a' dimension -->
#         <line x1="{cx + c}" y1="{a_top}" x2="{a_x + 5}" y2="{a_top}" 
#               stroke="{self.DIM_COLOR_A}" stroke-width="0.75" stroke-dasharray="2,2"/>
#         <line x1="{cx + c}" y1="{a_bottom}" x2="{a_x + 5}" y2="{a_bottom}" 
#               stroke="{self.DIM_COLOR_A}" stroke-width="0.75" stroke-dasharray="2,2"/>
#         <line x1="{a_x}" y1="{a_top}" x2="{a_x}" y2="{a_bottom}" 
#               stroke="{self.DIM_COLOR_A}" stroke-width="1.5"/>
#         <polygon points="{a_x},{a_top} {a_x-3},{a_top+6} {a_x+3},{a_top+6}" 
#                  fill="{self.DIM_COLOR_A}"/>
#         <polygon points="{a_x},{a_bottom} {a_x-3},{a_bottom-6} {a_x+3},{a_bottom-6}" 
#                  fill="{self.DIM_COLOR_A}"/>
#         <rect x="{a_x + 4}" y="{a_mid - 8}" width="16" height="14" fill="white" rx="2"/>
#         <text x="{a_x + 12}" y="{a_mid + 1}" text-anchor="middle" font-size="11" 
#               fill="{self.DIM_COLOR_A}" font-weight="bold">a</text>
#         ''')
        
#         # ================================================================
#         # '2c' dimension - horizontal line UNDER the crack
#         # ================================================================
        
#         c2_y = crack_bottom + 12
#         if self._is_embedded:
#             c2_y = crack_bottom + 8
        
#         lines.append(f'''
#         <!-- '2c' dimension -->
#         <line x1="{cx - c}" y1="{crack_bottom}" x2="{cx - c}" y2="{c2_y + 5}" 
#               stroke="{self.DIM_COLOR_2C}" stroke-width="0.75" stroke-dasharray="2,2"/>
#         <line x1="{cx + c}" y1="{crack_bottom}" x2="{cx + c}" y2="{c2_y + 5}" 
#               stroke="{self.DIM_COLOR_2C}" stroke-width="0.75" stroke-dasharray="2,2"/>
#         <line x1="{cx - c}" y1="{c2_y}" x2="{cx + c}" y2="{c2_y}" 
#               stroke="{self.DIM_COLOR_2C}" stroke-width="1.5"/>
#         <polygon points="{cx - c},{c2_y} {cx - c + 6},{c2_y - 3} {cx - c + 6},{c2_y + 3}" 
#                  fill="{self.DIM_COLOR_2C}"/>
#         <polygon points="{cx + c},{c2_y} {cx + c - 6},{c2_y - 3} {cx + c - 6},{c2_y + 3}" 
#                  fill="{self.DIM_COLOR_2C}"/>
#         <rect x="{cx - 12}" y="{c2_y - 7}" width="24" height="14" fill="white" rx="2"/>
#         <text x="{cx}" y="{c2_y + 4}" text-anchor="middle" font-size="11" 
#               fill="{self.DIM_COLOR_2C}" font-weight="bold">2c</text>
#         ''')
        
#         # ================================================================
#         # 'p' dimension - only for embedded cracks
#         # ================================================================
        
#         if self._is_embedded and p > 3:
#             p_x = cx - c - 8
            
#             lines.append(f'''
#             <!-- 'p' dimension (embedment from ID) -->
#             <line x1="{cx - c}" y1="{wall_y2}" x2="{p_x - 5}" y2="{wall_y2}" 
#                   stroke="{self.DIM_COLOR_P}" stroke-width="0.75" stroke-dasharray="2,2"/>
#             <line x1="{cx - c}" y1="{crack_bottom}" x2="{p_x - 5}" y2="{crack_bottom}" 
#                   stroke="{self.DIM_COLOR_P}" stroke-width="0.75" stroke-dasharray="2,2"/>
#             <line x1="{p_x}" y1="{wall_y2}" x2="{p_x}" y2="{crack_bottom}" 
#                   stroke="{self.DIM_COLOR_P}" stroke-width="1.5"/>
#             <polygon points="{p_x},{wall_y2} {p_x-3},{wall_y2-6} {p_x+3},{wall_y2-6}" 
#                      fill="{self.DIM_COLOR_P}"/>
#             <polygon points="{p_x},{crack_bottom} {p_x-3},{crack_bottom+6} {p_x+3},{crack_bottom+6}" 
#                      fill="{self.DIM_COLOR_P}"/>
#             <rect x="{p_x - 18}" y="{wall_y2 - p/2 - 7}" width="14" height="14" fill="white" rx="2"/>
#             <text x="{p_x - 11}" y="{wall_y2 - p/2 + 4}" text-anchor="middle" font-size="11" 
#                   fill="{self.DIM_COLOR_P}" font-weight="bold">p</text>
#             ''')
        
#         return '\n'.join(lines)
    
#     def _update_labels(self):
#         """Update info labels."""
#         self._info_labels['wt'].text = f'WT: {self._wt_mm:.1f} mm'
#         self._info_labels['a'].text = f'a: {self._a_mm:.2f} mm'
#         self._info_labels['2c'].text = f'2c: {2*self._c_mm:.2f} mm'
        
#         if self._is_embedded:
#             self._info_labels['p'].text = f'p: {self._p_mm:.1f} mm'
#             self._info_labels['p'].set_visibility(True)
#         else:
#             self._info_labels['p'].set_visibility(False)
        
#         ratio = self._get_ratio()
#         self._info_labels['ratio'].text = f'a/WT: {ratio:.1%}'
#         if ratio < 0.25:
#             self._info_labels['ratio'].classes('text-green-600', remove='text-amber-600 text-red-600')
#         elif ratio < 0.5:
#             self._info_labels['ratio'].classes('text-amber-600', remove='text-green-600 text-red-600')
#         else:
#             self._info_labels['ratio'].classes('text-red-600', remove='text-green-600 text-amber-600')
        
#         # Year label shows current / max
#         if self._year_label:
#             self._year_label.text = f'Year {self._year:.1f} / {self._max_year:.1f}'
        
#         # Location badge
#         if self._location_badge:
#             badge_config = {
#                 CrackLocation.EXTERNAL: ('External (OD)', 'blue'),
#                 CrackLocation.INTERNAL: ('Internal (ID)', 'orange'),
#                 CrackLocation.EMBEDDED: ('Embedded', 'purple'),
#                 CrackLocation.PLATE: ('Plate Surface', 'teal'),
#                 CrackLocation.EMBEDDED_PLATE: ('Plate Embedded', 'deep-purple'),
#             }
#             text, color = badge_config.get(self._crack_location, ('External', 'blue'))
#             self._location_badge.text = text
#             self._location_badge.props(f'outline color={color}')
    
#     # =======================================================================
#     # PUBLIC API
#     # =======================================================================
    
#     def set_geometry(self, od_mm: float, wt_mm: float):
#         """Set pipe geometry."""
#         self._od_mm = od_mm
#         self._wt_mm = max(1.0, wt_mm)
#         self._render_svg()
    
#     def set_crack(self, a_mm: float, c_mm: float, p_mm: float = 0.0,
#                   location: Optional[CrackLocation] = None):
#         """Set crack dimensions."""
#         self._a_mm = max(0.01, a_mm)
#         self._c_mm = max(0.01, c_mm)
#         self._p_mm = max(0.0, p_mm)
#         if location is not None:
#             self._crack_location = location
#         self._render_svg()
    
#     def set_location(self, location: CrackLocation):
#         """Set crack location type."""
#         self._crack_location = location
#         self._render_svg()
    
#     def set_history(self, history: Dict[str, List], 
#                     crack_location: Optional[CrackLocation] = None):
#         """Set history for animation."""
#         if not history:
#             self._history = None
#             return
        
#         years = history.get('years', [])
#         a_mm = history.get('a_mm', [])
#         two_c_mm = history.get('two_c_mm', [])
        
#         if not years or not a_mm:
#             self._history = None
#             return
        
#         # Store as lists
#         self._history = {
#             'years': list(years),
#             'a_mm': list(a_mm),
#             'two_c_mm': list(two_c_mm) if two_c_mm else [2 * self._c_mm] * len(years),
#         }
        
#         if crack_location is not None:
#             self._crack_location = crack_location
        
#         # Get max year
#         self._max_year = max(years) if years else 1.0
        
#         # Slider is always 0-100 (percentage)
#         if self._slider:
#             self._slider.value = 0
        
#         # Set to initial state
#         self._update_for_year(0.0)
        
#         logger.debug(f"History loaded: {len(years)} points, max year = {self._max_year:.1f}")
    
#     def _interpolate_at_year(self, target_year: float) -> tuple:
#         """Interpolate crack dimensions at a given year."""
#         if not self._history:
#             return self._a_mm, self._c_mm
        
#         years = self._history['years']
#         a_mm = self._history['a_mm']
#         two_c_mm = self._history['two_c_mm']
        
#         if not years:
#             return self._a_mm, self._c_mm
        
#         # Clamp to range
#         target_year = max(0, min(target_year, years[-1]))
        
#         # Find bracketing indices
#         if target_year <= years[0]:
#             return a_mm[0], two_c_mm[0] / 2
#         if target_year >= years[-1]:
#             return a_mm[-1], two_c_mm[-1] / 2
        
#         # Linear interpolation
#         for i in range(len(years) - 1):
#             if years[i] <= target_year <= years[i + 1]:
#                 t = (target_year - years[i]) / (years[i + 1] - years[i]) if years[i + 1] != years[i] else 0
#                 a_interp = a_mm[i] + t * (a_mm[i + 1] - a_mm[i])
#                 c2_interp = two_c_mm[i] + t * (two_c_mm[i + 1] - two_c_mm[i])
#                 return a_interp, c2_interp / 2
        
#         return a_mm[-1], two_c_mm[-1] / 2
    
#     def _update_for_year(self, year: float):
#         """Update visualization for a specific year."""
#         self._year = year
#         a, c = self._interpolate_at_year(year)
#         self._a_mm = a
#         self._c_mm = c
#         self._render_svg()
    
#     def _on_slider_change(self, e):
#         """Handle slider change - slider is 0-100 (percentage of max year)."""
#         if not self._history:
#             return
        
#         # Convert percentage to year
#         pct = e.value / 100.0
#         target_year = pct * self._max_year
#         self._update_for_year(target_year)
    
#     def _toggle_play(self):
#         """Toggle animation."""
#         if self._is_playing:
#             self._stop_playback()
#         else:
#             self._start_playback()
    
#     def _start_playback(self):
#         """Start animation - smooth playback over ~5 seconds."""
#         if not self._history or self._max_year <= 0:
#             return
        
#         self._is_playing = True
#         if self._play_btn:
#             self._play_btn.props('icon=pause')
        
#         # Animation duration in seconds
#         duration = 5.0
#         steps = 100  # Number of animation frames
#         interval = duration / steps  # Time between frames
#         year_per_step = self._max_year / steps
        
#         # Start from current position
#         start_year = self._year
#         current_step = [0]  # Use list for closure
        
#         def advance():
#             if not self._is_playing:
#                 return
            
#             current_step[0] += 1
#             new_year = start_year + current_step[0] * year_per_step
            
#             if new_year >= self._max_year:
#                 new_year = self._max_year
#                 self._stop_playback()
            
#             # Update slider (0-100 percentage)
#             if self._slider:
#                 self._slider.value = (new_year / self._max_year) * 100
            
#             self._update_for_year(new_year)
        
#         self._play_timer = ui.timer(interval, advance)
    
#     def _stop_playback(self):
#         """Stop animation."""
#         self._is_playing = False
#         if self._play_btn:
#             self._play_btn.props('icon=play_arrow')
#         if self._play_timer:
#             self._play_timer.cancel()
#             self._play_timer = None
    
#     def update(self, result: Any = None, history: Optional[Dict[str, List]] = None):
#         """Update from ChartManager."""
#         if history:
#             self.set_history(history, self._crack_location)
#         elif result and hasattr(result, 'get_history'):
#             h = result.get_history()
#             if h:
#                 self.set_history(h, self._crack_location)
#         else:
#             self._render_svg()
    
#     def clear(self):
#         """Reset state."""
#         self._history = None
#         self._max_year = 1.0
#         self._year = 0.0
#         self._a_mm = 1.0
#         self._c_mm = 2.0
#         self._p_mm = 0.0
        
#         if self._slider:
#             self._slider.value = 0
        
#         self._stop_playback()
#         self._render_svg()














# """
# Geometry visualization for fatigue crack analysis.
# Shows pipe/plate cross-section with crack and dimension annotations.
# """

# from typing import Optional, Dict, List, Any
# from nicegui import ui
# import logging

# from app.services.fatigue.types import CrackLocation

# logger = logging.getLogger(__name__)


# class GeometryVisualization:
#     """SVG visualization of pipe/plate cross-section with crack."""
    
#     # Simple color scheme matching app UI
#     C = {
#         'bg': '#ffffff',
#         'wall': '#cbd5e1',
#         'wall_stroke': '#94a3b8',
#         'weld': '#c2410c',
#         'weld_toe': '#fb923c',
#         'safe': '#22c55e',
#         'warn': '#eab308',
#         'crit': '#ef4444',
#         'dim_a': '#dc2626',
#         'dim_c': '#2563eb',
#         'dim_p': '#7c3aed',
#         'dim_wt': '#64748b',
#         'text': '#334155',
#         'text_muted': '#64748b',
#         'text_light': '#94a3b8',
#     }
    
#     def __init__(self):
#         self._container = None
#         self._svg_container = None
#         self._slider = None
#         self._play_btn = None
        
#         # State
#         self._wt_mm: float = 25.4
#         self._od_mm: float = 546.1
#         self._a_mm: float = 1.0
#         self._c_mm: float = 2.0
#         self._p_mm: float = 0.0
#         self._crack_location: CrackLocation = CrackLocation.EXTERNAL
#         self._year: float = 0.0
#         self._max_year: float = 1.0
        
#         # Animation
#         self._history: Optional[Dict[str, List]] = None
#         self._is_playing: bool = False
#         self._play_timer = None
        
#         self._build_ui()
    
#     def _build_ui(self):
#         """Build UI with proper container fitting."""
#         # Simple card matching other UI elements
#         with ui.card().classes('w-full h-full').props('flat bordered') as self._container:
#             with ui.column().classes('w-full h-full gap-0'):
#                 # SVG area - takes most of the space
#                 self._svg_container = ui.html('').classes('w-full flex-grow min-h-0')
                
#                 # Control bar - compact at bottom
#                 with ui.row().classes('w-full items-center gap-2 px-3 py-1.5 bg-gray-50').style(
#                     'border-top: 1px solid #e5e7eb;'
#                 ):
#                     self._play_btn = ui.button(icon='play_arrow', on_click=self._toggle_play) \
#                         .props('flat dense round size=sm').classes('text-gray-600')
                    
#                     self._slider = ui.slider(min=0, max=100, step=1, value=0, 
#                                             on_change=self._on_slider_change) \
#                         .classes('flex-grow').props('color=grey-7 dense')
                    
#                     self._year_label = ui.label('0.0 / 0 yr') \
#                         .classes('text-xs font-mono text-gray-500 w-20 text-right')
        
#         self._render_svg()
    
#     @property
#     def _is_embedded(self) -> bool:
#         return self._crack_location in (CrackLocation.EMBEDDED, CrackLocation.EMBEDDED_PLATE)
    
#     @property
#     def _is_internal(self) -> bool:
#         return self._crack_location == CrackLocation.INTERNAL
    
#     @property
#     def _is_plate(self) -> bool:
#         return self._crack_location in (CrackLocation.PLATE, CrackLocation.EMBEDDED_PLATE)
    
#     @property
#     def _is_cylinder(self) -> bool:
#         return self._crack_location in (CrackLocation.EXTERNAL, CrackLocation.INTERNAL, CrackLocation.EMBEDDED)
    
#     def _get_ratio(self) -> float:
#         return self._a_mm / self._wt_mm if self._wt_mm > 0 else 0
    
#     def _get_crack_color(self) -> str:
#         ratio = self._get_ratio()
#         if ratio < 0.25:
#             return self.C['safe']
#         elif ratio < 0.5:
#             return self.C['warn']
#         return self.C['crit']
    
#     def _get_type_label(self) -> str:
#         labels = {
#             CrackLocation.EXTERNAL: 'External Surface',
#             CrackLocation.INTERNAL: 'Internal Surface', 
#             CrackLocation.EMBEDDED: 'Embedded',
#             CrackLocation.PLATE: 'Plate Surface',
#             CrackLocation.EMBEDDED_PLATE: 'Embedded Plate',
#         }
#         return labels.get(self._crack_location, 'External')
    
#     def _get_type_abbrev(self) -> str:
#         labels = {
#             CrackLocation.EXTERNAL: 'EXT',
#             CrackLocation.INTERNAL: 'INT',
#             CrackLocation.EMBEDDED: 'EMB',
#             CrackLocation.PLATE: 'PLT',
#             CrackLocation.EMBEDDED_PLATE: 'EPL',
#         }
#         return labels.get(self._crack_location, 'EXT')
    
#     def _render_svg(self):
#         """Render the SVG visualization."""
#         if not self._svg_container:
#             return
        
#         C = self.C
        
#         # ViewBox dimensions
#         W, H = 320, 180
        
#         # Layout constants
#         wall_h = 70
#         wall_w = 140
#         wall_x = (W - wall_w) / 2 + 20
#         wall_y = 50
#         wall_y2 = wall_y + wall_h
#         cx = wall_x + wall_w / 2
        
#         # Scale factor
#         scale = wall_h / self._wt_mm if self._wt_mm > 0 else 1
        
#         # Crack dimensions (scaled)
#         crack_a = min(self._a_mm * scale, wall_h * 0.9)
#         crack_c = min(self._c_mm * scale, wall_w / 2 - 10)
#         crack_p = self._p_mm * scale
#         crack_color = self._get_crack_color()
        
#         # Labels
#         top_label = "Surface" if self._is_plate else "OD"
#         bottom_label = "Back" if self._is_plate else "ID"
        
#         # Ratio
#         ratio = self._get_ratio()
#         ratio_color = crack_color
        
#         svg = f'''
#         <svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid meet" 
#              style="width: 100%; height: 100%;" xmlns="http://www.w3.org/2000/svg">
            
#             <defs>
#                 <!-- Clip paths -->
#                 <clipPath id="clipTop">
#                     <rect x="0" y="{wall_y}" width="{W}" height="{wall_h + 10}"/>
#                 </clipPath>
#                 <clipPath id="clipBot">
#                     <rect x="0" y="{wall_y - 10}" width="{W}" height="{wall_h + 10}"/>
#                 </clipPath>
#             </defs>
            
#             <!-- Header -->
#             <text x="{W - 12}" y="16" text-anchor="end" font-size="10" font-family="system-ui, sans-serif"
#                   fill="{C['text_muted']}" font-weight="500">{self._get_type_abbrev()}</text>
            
#             <!-- Ratio badge -->
#             <rect x="{cx - 32}" y="6" width="64" height="18" rx="3" 
#                   fill="{ratio_color}" fill-opacity="0.1"/>
#             <text x="{cx}" y="18" text-anchor="middle" font-size="10" font-family="system-ui, sans-serif"
#                   fill="{ratio_color}" font-weight="600">a/WT {ratio:.0%}</text>
            
#             <!-- Surface labels -->
#             <text x="{cx}" y="{wall_y - 6}" text-anchor="middle" font-size="9" 
#                   font-family="system-ui, sans-serif" fill="{C['text_light']}">{top_label}</text>
#             <text x="{cx}" y="{wall_y2 + 12}" text-anchor="middle" font-size="9" 
#                   font-family="system-ui, sans-serif" fill="{C['text_light']}">{bottom_label}</text>
            
#             <!-- Wall rectangle -->
#             <rect x="{wall_x}" y="{wall_y}" width="{wall_w}" height="{wall_h}"
#                   fill="{C['wall']}" stroke="{C['wall_stroke']}" stroke-width="1"/>
            
#             <!-- Weld cap (all types) -->
#             {self._render_weld_svg(cx, wall_y)}
            
#             <!-- Crack -->
#             {self._render_crack_svg(cx, wall_y, wall_y2, crack_a, crack_c, crack_p, crack_color)}
            
#             <!-- Dimension lines -->
#             {self._render_dims_svg(cx, wall_x, wall_y, wall_y2, wall_h, crack_a, crack_c, crack_p)}
#         </svg>
#         '''
        
#         self._svg_container.content = svg
#         self._update_year_label()
    
#     def _render_weld_svg(self, cx: float, wall_y: float) -> str:
#         """Render weld cap at OD surface."""
#         C = self.C
#         w, h = 36, 8
        
#         return f'''
#         <!-- Weld cap -->
#         <path d="M {cx - w/2} {wall_y} 
#                  Q {cx - w/4} {wall_y - h*0.7} {cx} {wall_y - h} 
#                  Q {cx + w/4} {wall_y - h*0.7} {cx + w/2} {wall_y}" 
#               fill="{C['weld']}" stroke="{C['weld']}" stroke-width="0.5"/>
#         <!-- Weld toe markers -->
#         <circle cx="{cx - w/2}" cy="{wall_y}" r="2.5" fill="{C['weld_toe']}" stroke="{C['weld']}" stroke-width="0.5"/>
#         <circle cx="{cx + w/2}" cy="{wall_y}" r="2.5" fill="{C['weld_toe']}" stroke="{C['weld']}" stroke-width="0.5"/>
#         '''
    
#     def _render_crack_svg(self, cx: float, wall_y: float, wall_y2: float,
#                           a: float, c: float, p: float, color: str) -> str:
#         """Render the crack ellipse."""
#         if a < 0.5 or c < 0.5:
#             return ''
        
#         if self._is_embedded:
#             cy = wall_y + p + a / 2 if p > 0 else wall_y + (wall_y2 - wall_y) / 2
#             return f'''
#             <ellipse cx="{cx}" cy="{cy}" rx="{c}" ry="{a/2}"
#                      fill="{color}" fill-opacity="0.3" stroke="{color}" stroke-width="1.5"/>
#             '''
#         elif self._is_internal:
#             return f'''
#             <ellipse cx="{cx}" cy="{wall_y2}" rx="{c}" ry="{a}" clip-path="url(#clipBot)"
#                      fill="{color}" fill-opacity="0.3" stroke="{color}" stroke-width="1.5"/>
#             '''
#         else:
#             return f'''
#             <ellipse cx="{cx}" cy="{wall_y}" rx="{c}" ry="{a}" clip-path="url(#clipTop)"
#                      fill="{color}" fill-opacity="0.3" stroke="{color}" stroke-width="1.5"/>
#             '''
    
#     def _render_dims_svg(self, cx: float, wall_x: float, wall_y: float, wall_y2: float,
#                          wall_h: float, a: float, c: float, p: float) -> str:
#         """Render dimension lines with values."""
#         C = self.C
#         lines = []
        
#         # Calculate crack position for dimensions
#         if self._is_embedded:
#             cy = wall_y + p + a / 2 if p > 0 else wall_y + (wall_y2 - wall_y) / 2
#             crack_top = cy - a / 2
#             crack_bottom = cy + a / 2
#         elif self._is_internal:
#             crack_top = wall_y2 - a
#             crack_bottom = wall_y2
#             cy = wall_y2
#         else:
#             crack_top = wall_y
#             crack_bottom = wall_y + a
#             cy = wall_y
        
#         # ===============================================================
#         # WT dimension - left side
#         # ===============================================================
#         wt_x = wall_x - 18
#         lines.append(f'''
#         <!-- WT dimension -->
#         <line x1="{wt_x}" y1="{wall_y}" x2="{wt_x}" y2="{wall_y2}" 
#               stroke="{C['dim_wt']}" stroke-width="0.5" stroke-dasharray="2,1"/>
#         <line x1="{wt_x - 3}" y1="{wall_y}" x2="{wt_x + 3}" y2="{wall_y}" 
#               stroke="{C['dim_wt']}" stroke-width="0.5"/>
#         <line x1="{wt_x - 3}" y1="{wall_y2}" x2="{wt_x + 3}" y2="{wall_y2}" 
#               stroke="{C['dim_wt']}" stroke-width="0.5"/>
#         <text x="{wt_x - 4}" y="{(wall_y + wall_y2) / 2}" text-anchor="end" font-size="8" 
#               font-family="system-ui, sans-serif" fill="{C['dim_wt']}" dominant-baseline="middle">
#             <tspan font-weight="500">WT</tspan>
#             <tspan x="{wt_x - 4}" dy="9" font-size="7">{self._wt_mm:.1f}</tspan>
#         </text>
#         ''')
        
#         # ===============================================================
#         # 'a' dimension - right side of crack
#         # ===============================================================
#         a_x = cx + c + 12
#         lines.append(f'''
#         <!-- 'a' dimension -->
#         <line x1="{a_x}" y1="{crack_top}" x2="{a_x}" y2="{crack_bottom}" 
#               stroke="{C['dim_a']}" stroke-width="0.5" stroke-dasharray="2,1"/>
#         <line x1="{a_x - 2}" y1="{crack_top}" x2="{a_x + 2}" y2="{crack_top}" 
#               stroke="{C['dim_a']}" stroke-width="0.5"/>
#         <line x1="{a_x - 2}" y1="{crack_bottom}" x2="{a_x + 2}" y2="{crack_bottom}" 
#               stroke="{C['dim_a']}" stroke-width="0.5"/>
#         <text x="{a_x + 4}" y="{(crack_top + crack_bottom) / 2}" font-size="7" 
#               font-family="system-ui, sans-serif" fill="{C['dim_a']}" dominant-baseline="middle" font-weight="600">
#             a={self._a_mm:.2f}
#         </text>
#         ''')
        
#         # ===============================================================
#         # '2c' dimension - above crack
#         # ===============================================================
#         c_y = crack_top - 6
#         lines.append(f'''
#         <!-- '2c' dimension -->
#         <line x1="{cx - c}" y1="{c_y}" x2="{cx + c}" y2="{c_y}" 
#               stroke="{C['dim_c']}" stroke-width="0.5" stroke-dasharray="2,1"/>
#         <line x1="{cx - c}" y1="{c_y - 2}" x2="{cx - c}" y2="{c_y + 2}" 
#               stroke="{C['dim_c']}" stroke-width="0.5"/>
#         <line x1="{cx + c}" y1="{c_y - 2}" x2="{cx + c}" y2="{c_y + 2}" 
#               stroke="{C['dim_c']}" stroke-width="0.5"/>
#         <text x="{cx}" y="{c_y - 4}" text-anchor="middle" font-size="7" 
#               font-family="system-ui, sans-serif" fill="{C['dim_c']}" font-weight="600">
#             2c={self._c_mm * 2:.2f}
#         </text>
#         ''')
        
#         # ===============================================================
#         # 'p' dimension (embedded only) - from surface to top of crack
#         # ===============================================================
#         if self._is_embedded and self._p_mm > 0.5:
#             p_x = cx - c - 12
#             lines.append(f'''
#             <!-- 'p' dimension - embedment from surface to crack -->
#             <line x1="{p_x}" y1="{wall_y}" x2="{p_x}" y2="{crack_top}" 
#                   stroke="{C['dim_p']}" stroke-width="0.5" stroke-dasharray="2,1"/>
#             <line x1="{p_x - 2}" y1="{wall_y}" x2="{p_x + 2}" y2="{wall_y}" 
#                   stroke="{C['dim_p']}" stroke-width="0.5"/>
#             <line x1="{p_x - 2}" y1="{crack_top}" x2="{p_x + 2}" y2="{crack_top}" 
#                   stroke="{C['dim_p']}" stroke-width="0.5"/>
#             <text x="{p_x - 4}" y="{(wall_y + crack_top) / 2}" text-anchor="end" font-size="7" 
#                   font-family="system-ui, sans-serif" fill="{C['dim_p']}" dominant-baseline="middle" font-weight="600">
#                 p={self._p_mm:.2f}
#             </text>
#             ''')
        
#         return '\n'.join(lines)
    
#     def _update_year_label(self):
#         """Update the year display label."""
#         if self._year_label:
#             self._year_label.text = f'{self._year:.1f} / {self._max_year:.0f} yr'
    
#     # ===========================================================================
#     # PUBLIC API
#     # ===========================================================================
    
#     def set_geometry(self, od_mm: float, wt_mm: float):
#         """Set pipe/plate geometry."""
#         self._od_mm = od_mm
#         self._wt_mm = max(1.0, wt_mm)
#         self._render_svg()
    
#     def set_crack(self, a_mm: float, c_mm: float, p_mm: float = 0.0,
#                   location: Optional[CrackLocation] = None):
#         """Set crack dimensions. c_mm is half-length (not 2c)."""
#         self._a_mm = max(0.01, a_mm)
#         self._c_mm = max(0.01, c_mm)
#         self._p_mm = max(0.0, p_mm)
#         if location is not None:
#             self._crack_location = location
#         self._render_svg()
    
#     def set_location(self, location: CrackLocation):
#         """Set crack location type."""
#         self._crack_location = location
#         self._render_svg()
    
#     def set_history(self, history: Dict[str, List], 
#                     crack_location: Optional[CrackLocation] = None):
#         """Set crack growth history for animation."""
#         if not history:
#             self._history = None
#             return
        
#         years = history.get('years', [])
#         a_mm = history.get('a_mm', [])
#         two_c_mm = history.get('two_c_mm', [])
        
#         if not years or not a_mm:
#             self._history = None
#             return
        
#         self._history = {
#             'years': list(years),
#             'a_mm': list(a_mm),
#             'two_c_mm': list(two_c_mm) if two_c_mm else [2 * self._c_mm] * len(years),
#         }
        
#         if crack_location is not None:
#             self._crack_location = crack_location
        
#         self._max_year = max(years) if years else 1.0
#         if self._slider:
#             self._slider.value = 0
        
#         self._update_for_year(0.0)
    
#     def _interpolate_at_year(self, target_year: float) -> tuple:
#         """Interpolate crack dimensions at given year."""
#         if not self._history:
#             return self._a_mm, self._c_mm
        
#         years = self._history['years']
#         a_mm = self._history['a_mm']
#         two_c_mm = self._history['two_c_mm']
        
#         if not years:
#             return self._a_mm, self._c_mm
        
#         target_year = max(0, min(target_year, years[-1]))
        
#         if target_year <= years[0]:
#             return a_mm[0], two_c_mm[0] / 2
        
#         if target_year >= years[-1]:
#             return a_mm[-1], two_c_mm[-1] / 2
        
#         for i in range(len(years) - 1):
#             if years[i] <= target_year <= years[i + 1]:
#                 dt = years[i + 1] - years[i]
#                 t = (target_year - years[i]) / dt if dt > 0 else 0
#                 a_interp = a_mm[i] + t * (a_mm[i + 1] - a_mm[i])
#                 c_interp = (two_c_mm[i] + t * (two_c_mm[i + 1] - two_c_mm[i])) / 2
#                 return a_interp, c_interp
        
#         return a_mm[-1], two_c_mm[-1] / 2
    
#     def _update_for_year(self, year: float):
#         """Update visualization for given year."""
#         self._year = year
#         a, c = self._interpolate_at_year(year)
#         self._a_mm = a
#         self._c_mm = c
#         self._render_svg()
    
#     def _on_slider_change(self, e):
#         """Handle slider movement."""
#         if not self._history or self._max_year <= 0:
#             return
#         target_year = (e.value / 100.0) * self._max_year
#         self._update_for_year(target_year)
    
#     def _toggle_play(self):
#         """Toggle animation playback."""
#         if self._is_playing:
#             self._stop_playback()
#         else:
#             self._start_playback()
    
#     def _start_playback(self):
#         """Start animation (loops continuously until stopped)."""
#         if not self._history or self._max_year <= 0:
#             return
        
#         self._is_playing = True
#         if self._play_btn:
#             self._play_btn.props('icon=pause')
        
#         duration = 4.0
#         steps = 80
#         year_step = self._max_year / steps
#         step_count = [0]
        
#         def advance():
#             if not self._is_playing:
#                 return
#             step_count[0] += 1
#             new_year = (step_count[0] * year_step) % self._max_year
            
#             # Reset step count when we loop to avoid overflow
#             if step_count[0] >= steps:
#                 step_count[0] = 0
            
#             if self._slider:
#                 self._slider.value = (new_year / self._max_year) * 100
            
#             self._update_for_year(new_year)
        
#         self._play_timer = ui.timer(duration / steps, advance)
    
#     def _stop_playback(self):
#         """Stop animation."""
#         self._is_playing = False
#         if self._play_btn:
#             self._play_btn.props('icon=play_arrow')
#         if self._play_timer:
#             self._play_timer.cancel()
#             self._play_timer = None
    
#     def update(self, result: Any = None, history: Optional[Dict[str, List]] = None):
#         """Update visualization with new results."""
#         if history:
#             self.set_history(history, self._crack_location)
#         elif result and hasattr(result, 'get_history'):
#             h = result.get_history()
#             if h:
#                 self.set_history(h, self._crack_location)
#         else:
#             self._render_svg()
    
#     def clear(self):
#         """Clear history and reset to initial state."""
#         self._history = None
#         self._max_year = 1.0
#         self._year = 0.0
#         self._a_mm = 1.0
#         self._c_mm = 2.0
#         self._p_mm = 0.0
#         if self._slider:
#             self._slider.value = 0
#         self._stop_playback()
#         self._render_svg()







# """
# Geometry visualization for fatigue crack analysis.
# Shows pipe/plate cross-section with crack and dimension annotations.
# """

# from typing import Optional, Dict, List, Any
# from nicegui import ui
# import logging
# import random
# import math

# from app.services.fatigue.types import CrackLocation

# logger = logging.getLogger(__name__)


# class GeometryVisualization:
#     """SVG visualization of pipe/plate cross-section with crack."""
    
#     # Simple color scheme matching app UI
#     C = {
#         'bg': '#ffffff',
#         'wall': '#cbd5e1',
#         'wall_stroke': '#94a3b8',
#         'weld': '#c2410c',
#         'weld_toe': '#fb923c',
#         'safe': '#22c55e',
#         'warn': '#eab308',
#         'crit': '#ef4444',
#         'dim_a': '#dc2626',
#         'dim_c': '#2563eb',
#         'dim_p': '#7c3aed',
#         'dim_wt': '#64748b',
#         'text': '#334155',
#         'text_muted': '#64748b',
#         'text_light': '#94a3b8',
#     }
    
#     def __init__(self):
#         self._container = None
#         self._svg_container = None
#         self._slider = None
#         self._play_btn = None
        
#         # State
#         self._wt_mm: float = 25.4
#         self._od_mm: float = 546.1
#         self._a_mm: float = 1.0
#         self._c_mm: float = 2.0
#         self._p_mm: float = 0.0
#         self._crack_location: CrackLocation = CrackLocation.EXTERNAL
#         self._year: float = 0.0
#         self._max_year: float = 1.0
        
#         # FAD assessment values for scientific crack coloring
#         self._kr: float = 0.0  # Stress intensity ratio (K_applied / K_mat)
#         self._lr: float = 0.0  # Load ratio (applied load / collapse load)
        
#         # Random seed for crack pattern (consistent per analysis)
#         self._crack_seed: int = 42
        
#         # Animation
#         self._history: Optional[Dict[str, List]] = None
#         self._is_playing: bool = False
#         self._play_timer = None
        
#         self._build_ui()
    
#     def _build_ui(self):
#         """Build UI with proper container fitting."""
#         # Simple card matching other UI elements
#         with ui.card().classes('w-full h-full').props('flat bordered') as self._container:
#             with ui.column().classes('w-full h-full gap-0'):
#                 # SVG area - takes most of the space
#                 self._svg_container = ui.html('').classes('w-full flex-grow min-h-0')
                
#                 # Control bar - compact at bottom
#                 with ui.row().classes('w-full items-center gap-2 px-3 py-1.5 bg-gray-50').style(
#                     'border-top: 1px solid #e5e7eb;'
#                 ):
#                     self._play_btn = ui.button(icon='play_arrow', on_click=self._toggle_play) \
#                         .props('flat dense round size=sm').classes('text-gray-600')
                    
#                     self._slider = ui.slider(min=0, max=100, step=1, value=0, 
#                                             on_change=self._on_slider_change) \
#                         .classes('flex-grow').props('color=grey-7 dense')
                    
#                     self._year_label = ui.label('0.0 / 0 yr') \
#                         .classes('text-xs font-mono text-gray-500 w-20 text-right')
        
#         self._render_svg()
    
#     @property
#     def _is_embedded(self) -> bool:
#         return self._crack_location in (CrackLocation.EMBEDDED, CrackLocation.EMBEDDED_PLATE)
    
#     @property
#     def _is_internal(self) -> bool:
#         return self._crack_location == CrackLocation.INTERNAL
    
#     @property
#     def _is_plate(self) -> bool:
#         return self._crack_location in (CrackLocation.PLATE, CrackLocation.EMBEDDED_PLATE)
    
#     @property
#     def _is_cylinder(self) -> bool:
#         return self._crack_location in (CrackLocation.EXTERNAL, CrackLocation.INTERNAL, CrackLocation.EMBEDDED)
    
#     def _get_ratio(self) -> float:
#         return self._a_mm / self._wt_mm if self._wt_mm > 0 else 0
    
#     def _interpolate_fad(self, lr: float, fad_lr: list, fad_kr: list) -> float:
#         """Interpolate FAD curve to get allowable Kr at given Lr."""
#         if not fad_lr or not fad_kr or len(fad_lr) != len(fad_kr):
#             return 1.0
        
#         # Beyond Lr_max, allowable Kr is 0
#         if lr >= fad_lr[-1]:
#             return 0.0
        
#         # Before start, use first value
#         if lr <= fad_lr[0]:
#             return fad_kr[0]
        
#         # Linear interpolation
#         for i in range(len(fad_lr) - 1):
#             if fad_lr[i] <= lr <= fad_lr[i + 1]:
#                 t = (lr - fad_lr[i]) / (fad_lr[i + 1] - fad_lr[i])
#                 return fad_kr[i] + t * (fad_kr[i + 1] - fad_kr[i])
        
#         return fad_kr[-1]
    
#     def _get_crack_color(self) -> str:
#         """Get crack color based on FAD utilization ratio.
        
#         Utilization = Kr_actual / Kr_allowable(Lr)
#         - Shows how close the crack is to the FAD boundary (failure)
#         - 0% = safe, 100% = at failure boundary
#         """
#         # Use FAD utilization if available (stored in self._kr)
#         if self._kr > 0 or self._lr > 0:
#             utilization = max(self._kr, self._lr)
#             if utilization >= 0.82:
#                 return self.C['crit']  # Critical - 90%+ of FAD boundary
#             elif utilization >= 0.6:
#                 return self.C['warn']  # Warning - 60-90% of FAD boundary
#             else:
#                 return self.C['safe']  # Safe - below 60% of FAD boundary
        
#         # Fallback to a/WT ratio
#         ratio = self._get_ratio()
#         if ratio >= 0.5:
#             return self.C['crit']
#         elif ratio >= 0.25:
#             return self.C['warn']
#         return self.C['safe']
    
#     def _get_type_label(self) -> str:
#         labels = {
#             CrackLocation.EXTERNAL: 'External Surface',
#             CrackLocation.INTERNAL: 'Internal Surface', 
#             CrackLocation.EMBEDDED: 'Embedded',
#             CrackLocation.PLATE: 'Plate Surface',
#             CrackLocation.EMBEDDED_PLATE: 'Embedded Plate',
#         }
#         return labels.get(self._crack_location, 'External')
    
#     def _get_type_abbrev(self) -> str:
#         labels = {
#             CrackLocation.EXTERNAL: 'EXT',
#             CrackLocation.INTERNAL: 'INT',
#             CrackLocation.EMBEDDED: 'EMB',
#             CrackLocation.PLATE: 'PLT',
#             CrackLocation.EMBEDDED_PLATE: 'EPL',
#         }
#         return labels.get(self._crack_location, 'EXT')
    
#     def _render_svg(self):
#         """Render the SVG visualization."""
#         if not self._svg_container:
#             return
        
#         C = self.C
        
#         # ViewBox dimensions - extra height for legend
#         W, H = 320, 195
        
#         # Layout constants
#         wall_h = 70
#         wall_w = 140
#         wall_x = (W - wall_w) / 2 + 20
#         wall_y = 50
#         wall_y2 = wall_y + wall_h
#         cx = wall_x + wall_w / 2
        
#         # Scale factor
#         scale = wall_h / self._wt_mm if self._wt_mm > 0 else 1
        
#         # Crack dimensions (scaled)
#         crack_a = min(self._a_mm * scale, wall_h * 0.9)
#         crack_c = min(self._c_mm * scale, wall_w / 2 - 10)
#         crack_p = self._p_mm * scale
#         crack_color = self._get_crack_color()
        
#         # Labels
#         top_label = "Surface" if self._is_plate else "OD"
#         bottom_label = "Back" if self._is_plate else "ID"
        
#         # Ratio
#         ratio = self._get_ratio()
#         ratio_color = crack_color
        
#         # Legend Y position
#         legend_y = wall_y2 + 28
        
#         svg = f'''
#         <svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid meet" 
#              style="width: 100%; height: 100%;" xmlns="http://www.w3.org/2000/svg">
            
#             <defs>
#                 <!-- Clip paths -->
#                 <clipPath id="clipTop">
#                     <rect x="0" y="{wall_y}" width="{W}" height="{wall_h + 10}"/>
#                 </clipPath>
#                 <clipPath id="clipBot">
#                     <rect x="0" y="{wall_y - 10}" width="{W}" height="{wall_h + 10}"/>
#                 </clipPath>
#             </defs>
            
#             <!-- Header -->
#             <text x="{W - 12}" y="16" text-anchor="end" font-size="10" font-family="system-ui, sans-serif"
#                   fill="{C['text_muted']}" font-weight="500">{self._get_type_abbrev()}</text>
            
#             <!-- Ratio badge -->
#             <rect x="{cx - 32}" y="6" width="64" height="18" rx="3" 
#                   fill="{ratio_color}" fill-opacity="0.1"/>
#             <text x="{cx}" y="18" text-anchor="middle" font-size="10" font-family="system-ui, sans-serif"
#                   fill="{ratio_color}" font-weight="600">a/WT {ratio:.0%}</text>
            
#             <!-- Surface labels - OD moved up to avoid weld overlap -->
#             <text x="{cx}" y="{wall_y - 16}" text-anchor="middle" font-size="9" 
#                   font-family="system-ui, sans-serif" fill="{C['text_light']}">{top_label}</text>
#             <text x="{cx}" y="{wall_y2 + 12}" text-anchor="middle" font-size="9" 
#                   font-family="system-ui, sans-serif" fill="{C['text_light']}">{bottom_label}</text>
            
#             <!-- Wall rectangle -->
#             <rect x="{wall_x}" y="{wall_y}" width="{wall_w}" height="{wall_h}"
#                   fill="{C['wall']}" stroke="{C['wall_stroke']}" stroke-width="1"/>
            
#             <!-- Weld cap (all types) -->
#             {self._render_weld_svg(cx, wall_y)}
            
#             <!-- Crack -->
#             {self._render_crack_svg(cx, wall_y, wall_y2, crack_a, crack_c, crack_p, crack_color)}
            
#             <!-- Dimension lines -->
#             {self._render_dims_svg(cx, wall_x, wall_y, wall_y2, wall_h, crack_a, crack_c, crack_p)}
            
#             <!-- Legend -->
#             {self._render_legend_svg(legend_y, crack_color)}
#         </svg>
#         '''
        
#         self._svg_container.content = svg
#         self._update_year_label()
    
#     def _render_weld_svg(self, cx: float, wall_y: float) -> str:
#         """Render weld cap at OD surface."""
#         C = self.C
#         w, h = 36, 8
        
#         return f'''
#         <!-- Weld cap -->
#         <path d="M {cx - w/2} {wall_y} 
#                  Q {cx - w/4} {wall_y - h*0.7} {cx} {wall_y - h} 
#                  Q {cx + w/4} {wall_y - h*0.7} {cx + w/2} {wall_y}" 
#               fill="{C['weld']}" stroke="{C['weld']}" stroke-width="0.5"/>
#         <!-- Weld toe markers -->
#         <circle cx="{cx - w/2}" cy="{wall_y}" r="2.5" fill="{C['weld_toe']}" stroke="{C['weld']}" stroke-width="0.5"/>
#         <circle cx="{cx + w/2}" cy="{wall_y}" r="2.5" fill="{C['weld_toe']}" stroke="{C['weld']}" stroke-width="0.5"/>
#         '''
    
#     def _render_legend_svg(self, y: float, crack_color: str) -> str:
#         """Render legend at bottom of visualization."""
#         C = self.C
        
#         # Legend items: [color, label]
#         items = [
#             (C['wall'], 'Wall'),
#             (C['weld'], 'Weld Cap'),
#             (C['weld_toe'], 'Weld Toe'),
#             (crack_color, 'Crack'),
#         ]
        
#         # Calculate spacing - center the legend
#         item_width = 55
#         total_width = len(items) * item_width
#         start_x = (320 - total_width) / 2
        
#         legend_parts = []
#         for i, (color, label) in enumerate(items):
#             x = start_x + i * item_width
#             legend_parts.append(f'''
#             <rect x="{x}" y="{y}" width="10" height="10" rx="2" fill="{color}"/>
#             <text x="{x + 14}" y="{y + 8}" font-size="7" font-family="system-ui, sans-serif" 
#                   fill="{C['text_muted']}">{label}</text>
#             ''')
        
#         # Add FAD utilization indicator (kr now stores utilization ratio)
#         if self._kr > 0:
#             util_pct = self._kr * 100
#             status_text = f"FAD: {util_pct:.0f}%"
#             legend_parts.append(f'''
#             <text x="310" y="{y + 8}" text-anchor="end" font-size="7" font-family="system-ui, sans-serif" 
#                   fill="{crack_color}" font-weight="600">{status_text}</text>
#             ''')
        
#         return '\n'.join(legend_parts)
    
#     def _render_crack_svg(self, cx: float, wall_y: float, wall_y2: float,
#                           a: float, c: float, p: float, color: str) -> str:
#         """Render the crack with jagged, realistic irregular boundary."""
#         if a < 0.5 or c < 0.5:
#             return ''
        
#         # Determine crack center and radii
#         if self._is_embedded:
#             cy = wall_y + p + a / 2 if p > 0 else wall_y + (wall_y2 - wall_y) / 2
#             ry = a / 2
#         elif self._is_internal:
#             cy = wall_y2
#             ry = a
#         else:
#             cy = wall_y
#             ry = a
        
#         # Generate jagged crack boundary
#         crack_path = self._generate_jagged_crack(cx, cy, c, ry, wall_y, wall_y2)
        
#         return crack_path
    
#     def _generate_jagged_crack(self, cx: float, cy: float, rx: float, ry: float,
#                                 wall_y: float, wall_y2: float) -> str:
#         """Generate a crack with irregular jagged edges."""
#         color = self._get_crack_color()
        
#         # Use seed for consistent pattern per analysis
#         rng = random.Random(self._crack_seed)
        
#         # Full ellipse for all types, will be clipped for surface cracks
#         num_points = 32
        
#         # Generate jagged boundary points
#         points = []
#         for i in range(num_points):
#             angle = (i / num_points) * 2 * math.pi
            
#             # Add randomness to the radius (jaggedness)
#             jag_factor = rng.uniform(0.75, 1.0)  # 75-100% of radius
            
#             # Add small high-frequency noise for rough edges
#             micro_jag = rng.uniform(-0.1, 0.1)
            
#             # Calculate point with jaggedness
#             r_x = rx * (jag_factor + micro_jag)
#             r_y = ry * (jag_factor + micro_jag * 0.5)
            
#             px = cx + math.cos(angle) * r_x
#             py = cy + math.sin(angle) * r_y
            
#             points.append((px, py))
        
#         # Close the path
#         points.append(points[0])
        
#         # Build SVG path
#         if len(points) < 3:
#             return ''
        
#         path_d = f"M {points[0][0]:.1f} {points[0][1]:.1f}"
        
#         # Use line segments for jagged look
#         for i in range(1, len(points)):
#             path_d += f" L {points[i][0]:.1f} {points[i][1]:.1f}"
        
#         path_d += " Z"
        
#         # Apply clip path for surface cracks
#         clip_attr = ""
#         if not self._is_embedded:
#             clip_attr = 'clip-path="url(#clipBot)"' if self._is_internal else 'clip-path="url(#clipTop)"'
        
#         return f'''
#         <!-- Crack with jagged boundary -->
#         <path d="{path_d}" fill="{color}" fill-opacity="0.3" 
#               stroke="{color}" stroke-width="1.5" stroke-linejoin="round" {clip_attr}/>
#         '''
    
#     def _render_dims_svg(self, cx: float, wall_x: float, wall_y: float, wall_y2: float,
#                          wall_h: float, a: float, c: float, p: float) -> str:
#         """Render dimension lines with values."""
#         C = self.C
#         lines = []
        
#         # Calculate crack position for dimensions
#         if self._is_embedded:
#             cy = wall_y + p + a / 2 if p > 0 else wall_y + (wall_y2 - wall_y) / 2
#             crack_top = cy - a / 2
#             crack_bottom = cy + a / 2
#         elif self._is_internal:
#             crack_top = wall_y2 - a
#             crack_bottom = wall_y2
#             cy = wall_y2
#         else:
#             crack_top = wall_y
#             crack_bottom = wall_y + a
#             cy = wall_y
        
#         # ===============================================================
#         # WT dimension - left side
#         # ===============================================================
#         wt_x = wall_x - 18
#         lines.append(f'''
#         <!-- WT dimension -->
#         <line x1="{wt_x}" y1="{wall_y}" x2="{wt_x}" y2="{wall_y2}" 
#               stroke="{C['dim_wt']}" stroke-width="0.5" stroke-dasharray="2,1"/>
#         <line x1="{wt_x - 3}" y1="{wall_y}" x2="{wt_x + 3}" y2="{wall_y}" 
#               stroke="{C['dim_wt']}" stroke-width="0.5"/>
#         <line x1="{wt_x - 3}" y1="{wall_y2}" x2="{wt_x + 3}" y2="{wall_y2}" 
#               stroke="{C['dim_wt']}" stroke-width="0.5"/>
#         <text x="{wt_x - 4}" y="{(wall_y + wall_y2) / 2}" text-anchor="end" font-size="8" 
#               font-family="system-ui, sans-serif" fill="{C['dim_wt']}" dominant-baseline="middle">
#             <tspan font-weight="500">WT</tspan>
#             <tspan x="{wt_x - 4}" dy="9" font-size="7">{self._wt_mm:.1f}</tspan>
#         </text>
#         ''')
        
#         # ===============================================================
#         # 'a' dimension - right side of crack
#         # ===============================================================
#         a_x = cx + c + 12
#         lines.append(f'''
#         <!-- 'a' dimension -->
#         <line x1="{a_x}" y1="{crack_top}" x2="{a_x}" y2="{crack_bottom}" 
#               stroke="{C['dim_a']}" stroke-width="0.5" stroke-dasharray="2,1"/>
#         <line x1="{a_x - 2}" y1="{crack_top}" x2="{a_x + 2}" y2="{crack_top}" 
#               stroke="{C['dim_a']}" stroke-width="0.5"/>
#         <line x1="{a_x - 2}" y1="{crack_bottom}" x2="{a_x + 2}" y2="{crack_bottom}" 
#               stroke="{C['dim_a']}" stroke-width="0.5"/>
#         <text x="{a_x + 4}" y="{(crack_top + crack_bottom) / 2}" font-size="7" 
#               font-family="system-ui, sans-serif" fill="{C['dim_a']}" dominant-baseline="middle" font-weight="600">
#             a={self._a_mm:.2f}
#         </text>
#         ''')
        
#         # ===============================================================
#         # '2c' dimension - above crack
#         # ===============================================================
#         c_y = crack_top - 6
#         lines.append(f'''
#         <!-- '2c' dimension -->
#         <line x1="{cx - c}" y1="{c_y}" x2="{cx + c}" y2="{c_y}" 
#               stroke="{C['dim_c']}" stroke-width="0.5" stroke-dasharray="2,1"/>
#         <line x1="{cx - c}" y1="{c_y - 2}" x2="{cx - c}" y2="{c_y + 2}" 
#               stroke="{C['dim_c']}" stroke-width="0.5"/>
#         <line x1="{cx + c}" y1="{c_y - 2}" x2="{cx + c}" y2="{c_y + 2}" 
#               stroke="{C['dim_c']}" stroke-width="0.5"/>
#         <text x="{cx}" y="{c_y - 4}" text-anchor="middle" font-size="7" 
#               font-family="system-ui, sans-serif" fill="{C['dim_c']}" font-weight="600">
#             2c={self._c_mm * 2:.2f}
#         </text>
#         ''')
        
#         # ===============================================================
#         # 'p' dimension (embedded only) - from surface to top of crack
#         # ===============================================================
#         if self._is_embedded and self._p_mm > 0.5:
#             p_x = cx - c - 12
#             lines.append(f'''
#             <!-- 'p' dimension - embedment from surface to crack -->
#             <line x1="{p_x}" y1="{wall_y}" x2="{p_x}" y2="{crack_top}" 
#                   stroke="{C['dim_p']}" stroke-width="0.5" stroke-dasharray="2,1"/>
#             <line x1="{p_x - 2}" y1="{wall_y}" x2="{p_x + 2}" y2="{wall_y}" 
#                   stroke="{C['dim_p']}" stroke-width="0.5"/>
#             <line x1="{p_x - 2}" y1="{crack_top}" x2="{p_x + 2}" y2="{crack_top}" 
#                   stroke="{C['dim_p']}" stroke-width="0.5"/>
#             <text x="{p_x - 4}" y="{(wall_y + crack_top) / 2}" text-anchor="end" font-size="7" 
#                   font-family="system-ui, sans-serif" fill="{C['dim_p']}" dominant-baseline="middle" font-weight="600">
#                 p={self._p_mm:.2f}
#             </text>
#             ''')
        
#         return '\n'.join(lines)
    
#     def _update_year_label(self):
#         """Update the year display label."""
#         if self._year_label:
#             self._year_label.text = f'{self._year:.1f} / {self._max_year:.0f} yr'
    
#     # ===========================================================================
#     # PUBLIC API
#     # ===========================================================================
    
#     def set_geometry(self, od_mm: float, wt_mm: float):
#         """Set pipe/plate geometry."""
#         self._od_mm = od_mm
#         self._wt_mm = max(1.0, wt_mm)
#         self._render_svg()
    
#     def set_crack(self, a_mm: float, c_mm: float, p_mm: float = 0.0,
#                   location: Optional[CrackLocation] = None):
#         """Set crack dimensions. c_mm is half-length (not 2c)."""
#         self._a_mm = max(0.01, a_mm)
#         self._c_mm = max(0.01, c_mm)
#         self._p_mm = max(0.0, p_mm)
#         if location is not None:
#             self._crack_location = location
#         self._render_svg()
    
#     def set_location(self, location: CrackLocation):
#         """Set crack location type."""
#         self._crack_location = location
#         self._render_svg()
    
#     def set_fad_values(self, kr: float = 0.0, lr: float = 0.0):
#         """Set FAD assessment values for crack coloring.
        
#         Args:
#             kr: Stress intensity ratio (K_applied / K_mat)
#             lr: Load ratio (P_applied / P_collapse)
#         """
#         self._kr = max(0.0, kr)
#         self._lr = max(0.0, lr)
#         self._render_svg()
    
#     def new_analysis(self):
#         """Call when starting a new analysis to regenerate crack pattern."""
#         import time
#         self._crack_seed = int(time.time() * 1000) % 100000
#         self._kr = 0.0
#         self._lr = 0.0
#         self._render_svg()
    
#     def set_history(self, history: Dict[str, List], 
#                     crack_location: Optional[CrackLocation] = None):
#         """Set crack growth history for animation.
        
#         History dict can include:
#             - years: list of years
#             - a_mm: crack depth history
#             - two_c_mm: crack length (2c) history
#             - kr or Kr: stress intensity ratio history (optional)
#             - lr or Lr: load ratio history (optional)
#         """
#         if not history:
#             self._history = None
#             return
        
#         years = history.get('years', [])
#         a_mm = history.get('a_mm', [])
#         two_c_mm = history.get('two_c_mm', [])
        
#         # Get static Kr/Lr values (used for FAD limit check)
#         kr_static = history.get('Kr', history.get('kr', []))
#         lr_static = history.get('Lr', history.get('lr', []))
        
#         # Get FAD curve for calculating utilization ratio
#         fad_lr = history.get('fad_curve_Lr', [])
#         fad_kr = history.get('fad_curve_Kr', [])
        
#         # Calculate utilization ratio: Kr / Kr_allowable(Lr)
#         # This shows how close to the FAD boundary (failure) we are
#         if kr_static and lr_static and fad_lr and fad_kr and len(kr_static) == len(years):
#             utilization = []
#             for kr_val, lr_val in zip(kr_static, lr_static):
#                 # Interpolate FAD curve to get allowable Kr at this Lr
#                 kr_allowable = self._interpolate_fad(lr_val, fad_lr, fad_kr)
#                 if kr_allowable > 0:
#                     util = kr_val / kr_allowable
#                 else:
#                     util = 1.0  # At or beyond Lr_max
#                 utilization.append(min(util, 1.5))  # Cap at 1.5
            
#             logger.warning(f"GeomViz FAD utilization: first={utilization[0]:.3f}, last={utilization[-1]:.3f}")
            
#             # Store utilization as 'kr' for color calculation (will be compared against thresholds)
#             kr = utilization
#             lr = utilization  # Use same for both since color uses max(kr, lr)
#         else:
#             # Fallback to static values
#             kr = list(kr_static) if kr_static else [0.0] * len(years)
#             lr = list(lr_static) if lr_static else [0.0] * len(years)
#             logger.warning(f"GeomViz using raw static (no FAD curve): first Kr={kr[0]:.4f}, Lr={lr[0]:.4f}")
        
#         if not years or not a_mm:
#             self._history = None
#             return
        
#         # Generate new crack pattern for new analysis
#         import time
#         self._crack_seed = int(time.time() * 1000) % 100000
        
#         self._history = {
#             'years': list(years),
#             'a_mm': list(a_mm),
#             'two_c_mm': list(two_c_mm) if two_c_mm else [2 * self._c_mm] * len(years),
#             'kr': list(kr) if kr else [0.0] * len(years),
#             'lr': list(lr) if lr else [0.0] * len(years),
#         }
        
#         if crack_location is not None:
#             self._crack_location = crack_location
        
#         self._max_year = max(years) if years else 1.0
#         if self._slider:
#             self._slider.value = 0
        
#         self._update_for_year(0.0)
    
#     def _interpolate_at_year(self, target_year: float) -> tuple:
#         """Interpolate crack dimensions and FAD values at given year.
        
#         Returns: (a_mm, c_mm, kr, lr)
#         """
#         if not self._history:
#             return self._a_mm, self._c_mm, self._kr, self._lr
        
#         years = self._history['years']
#         a_mm = self._history['a_mm']
#         two_c_mm = self._history['two_c_mm']
#         kr_hist = self._history.get('kr', [0.0] * len(years))
#         lr_hist = self._history.get('lr', [0.0] * len(years))
        
#         if not years:
#             return self._a_mm, self._c_mm, self._kr, self._lr
        
#         target_year = max(0, min(target_year, years[-1]))
        
#         if target_year <= years[0]:
#             return a_mm[0], two_c_mm[0] / 2, kr_hist[0], lr_hist[0]
        
#         if target_year >= years[-1]:
#             return a_mm[-1], two_c_mm[-1] / 2, kr_hist[-1], lr_hist[-1]
        
#         for i in range(len(years) - 1):
#             if years[i] <= target_year <= years[i + 1]:
#                 dt = years[i + 1] - years[i]
#                 t = (target_year - years[i]) / dt if dt > 0 else 0
#                 a_interp = a_mm[i] + t * (a_mm[i + 1] - a_mm[i])
#                 c_interp = (two_c_mm[i] + t * (two_c_mm[i + 1] - two_c_mm[i])) / 2
#                 kr_interp = kr_hist[i] + t * (kr_hist[i + 1] - kr_hist[i])
#                 lr_interp = lr_hist[i] + t * (lr_hist[i + 1] - lr_hist[i])
#                 return a_interp, c_interp, kr_interp, lr_interp
        
#         return a_mm[-1], two_c_mm[-1] / 2, kr_hist[-1], lr_hist[-1]
    
#     def _update_for_year(self, year: float):
#         """Update visualization for given year."""
#         self._year = year
#         a, c, kr, lr = self._interpolate_at_year(year)
#         self._a_mm = a
#         self._c_mm = c
#         self._kr = kr
#         self._lr = lr
#         self._render_svg()
    
#     def _on_slider_change(self, e):
#         """Handle slider movement."""
#         if not self._history or self._max_year <= 0:
#             return
#         target_year = (e.value / 100.0) * self._max_year
#         self._update_for_year(target_year)
    
#     def _toggle_play(self):
#         """Toggle animation playback."""
#         if self._is_playing:
#             self._stop_playback()
#         else:
#             self._start_playback()
    
#     def _start_playback(self):
#         """Start animation (loops continuously until stopped)."""
#         if not self._history or self._max_year <= 0:
#             return
        
#         self._is_playing = True
#         if self._play_btn:
#             self._play_btn.props('icon=pause')
        
#         duration = 4.0
#         steps = 80
#         year_step = self._max_year / steps
#         step_count = [0]
        
#         def advance():
#             if not self._is_playing:
#                 return
#             step_count[0] += 1
#             new_year = (step_count[0] * year_step) % self._max_year
            
#             # Reset step count when we loop to avoid overflow
#             if step_count[0] >= steps:
#                 step_count[0] = 0
            
#             if self._slider:
#                 self._slider.value = (new_year / self._max_year) * 100
            
#             self._update_for_year(new_year)
        
#         self._play_timer = ui.timer(duration / steps, advance)
    
#     def _stop_playback(self):
#         """Stop animation."""
#         self._is_playing = False
#         if self._play_btn:
#             self._play_btn.props('icon=play_arrow')
#         if self._play_timer:
#             self._play_timer.cancel()
#             self._play_timer = None
    
#     def update(self, result: Any = None, history: Optional[Dict[str, List]] = None):
#         """Update visualization with new results.
        
#         Expects history dict to include 'kr' and 'lr' arrays from get_history().
#         """
#         # Get history dict
#         h = history
#         if h is None and result and hasattr(result, 'get_history'):
#             h = result.get_history()
        
#         if h:
#             # Convert to dict format if needed
#             if hasattr(h, 'to_dict'):
#                 h = h.to_dict()
            
#             self.set_history(h, self._crack_location)
#         else:
#             self._render_svg()
    
#     def clear(self):
#         """Clear history and reset to initial state."""
#         self._history = None
#         self._max_year = 1.0
#         self._year = 0.0
#         self._a_mm = 1.0
#         self._c_mm = 2.0
#         self._p_mm = 0.0
#         self._kr = 0.0
#         self._lr = 0.0
#         if self._slider:
#             self._slider.value = 0
#         self._stop_playback()
#         self._render_svg()





# """
# Geometry visualization for fatigue crack analysis.
# Shows pipe/plate cross-section with crack and dimension annotations.
# """

# from typing import Optional, Dict, List, Any
# from nicegui import ui
# import logging
# import random
# import math

# from app.services.fatigue.types import CrackLocation

# logger = logging.getLogger(__name__)


# class GeometryVisualization:
#     """SVG visualization of pipe/plate cross-section with crack."""
    
#     # Simple color scheme matching app UI
#     # C = {
#     #     'bg': '#ffffff',
#     #     'wall': '#cbd5e1',
#     #     'wall_stroke': '#94a3b8',
#     #     'weld': '#c2410c',
#     #     'weld_toe': '#fb923c',
#     #     'safe': '#22c55e',
#     #     'warn': '#eab308',
#     #     'crit': '#ef4444',
#     #     'dim_a': '#dc2626',
#     #     'dim_c': '#2563eb',
#     #     'dim_p': '#7c3aed',
#     #     'dim_wt': '#64748b',
#     #     'text': '#334155',
#     #     'text_muted': '#64748b',
#     #     'text_light': '#94a3b8',
#     # }

#     C = {
#         'bg': '#ffffff',
#         'wall': '#e2e8f0',           # Lighter wall
#         'wall_stroke': '#cbd5e1',
#         'weld': '#ea580c',           # Orange-600
#         'weld_toe': '#fdba74',       # Orange-300
#         'safe': '#10b981',           # Emerald-500
#         'warn': '#f59e0b',           # Amber-500
#         'crit': '#ef4444',           # Red-500
#         'dim_a': '#dc2626',          # Red-600
#         'dim_c': '#2563eb',          # Blue-600
#         'dim_p': '#7c3aed',          # Violet-600
#         'dim_wt': '#64748b',         # Slate-500
#         'text': '#334155',           # Slate-700
#         'text_muted': '#64748b',     # Slate-500
#         'text_light': '#94a3b8',     # Slate-400
#         'grid': '#f1f5f9',           # Slate-100 for optional grid
#     }
    
    
#     def __init__(self):
#         self._container = None
#         self._svg_container = None
#         self._slider = None
#         self._play_btn = None
#         self._speed_btn = None
#         self._year_label = None
        
#         # State
#         self._wt_mm: float = 25.4
#         self._od_mm: float = 546.1
#         self._a_mm: float = 1.0
#         self._c_mm: float = 2.0
#         self._p_mm: float = 0.0
#         self._crack_location: CrackLocation = CrackLocation.EXTERNAL
#         self._year: float = 0.0
#         self._max_year: float = 1.0
        
#         # FAD assessment values for scientific crack coloring
#         self._kr: float = 0.0  # Stress intensity ratio (K_applied / K_mat)
#         self._lr: float = 0.0  # Load ratio (applied load / collapse load)
        
#         # Random seed for crack pattern (consistent per analysis)
#         self._crack_seed: int = 42
        
#         # Animation
#         self._history: Optional[Dict[str, List]] = None
#         self._is_playing: bool = False
#         self._play_timer = None
#         self._speed: float = 1.0  # Animation speed multiplier (0.5x, 1x, 2x, 4x)
        
#         self._build_ui()
    
#     # def _build_ui(self):
#     #     """Build UI with proper container fitting."""
#     #     # Simple card matching other UI elements
#     #     with ui.card().classes('w-full h-full').props('flat') as self._container:
#     #         with ui.column().classes('w-full h-full gap-0'):
#     #             # SVG area - takes most of the space
#     #             self._svg_container = ui.html('').classes('w-full flex-grow min-h-0')
                
#     #             # # Control bar - compact at bottom
#     #             # with ui.row().classes('w-full items-center gap-2 px-3 py-1.5 bg-gray-50').style(
#     #             #     'border-top: 1px solid #e5e7eb;'
#     #             # ):
#     #             #     self._play_btn = ui.button(icon='play_arrow', on_click=self._toggle_play) \
#     #             #         .props('flat dense round size=sm').classes('text-gray-600')
                    
#     #             #     self._speed_btn = ui.button('1x', on_click=self._cycle_speed) \
#     #             #         .props('flat dense size=sm').classes('text-gray-600 text-xs min-w-[32px]')
                    
#     #             #     self._slider = ui.slider(min=0, max=100, step=1, value=0, 
#     #             #                             on_change=self._on_slider_change) \
#     #             #         .classes('flex-grow').props('color=grey-7 dense')
                    
#     #             #     self._year_label = ui.label('0.0 / 0 yr') \
#     #             #         .classes('text-xs font-mono text-gray-500 w-20 text-right')
#     #             # Floating control bar overlay
#     #             with ui.element('div').classes(
#     #                 'absolute left-1/2 transform -translate-x-1/2 '
#     #                 'bg-white/95 backdrop-blur-sm rounded-full border border-gray-200 '
#     #                 'px-4 py-2 flex items-center gap-3'
#     #             ).style('bottom: 8vh; z-index: 10;'):
                    
#     #                 self._play_btn = ui.button(icon='play_arrow', on_click=self._toggle_play) \
#     #                     .props('flat dense round size=sm').classes('text-gray-600 hover:text-gray-800')
                    
#     #                 self._speed_btn = ui.button('1x', on_click=self._cycle_speed) \
#     #                     .props('flat dense size=sm').classes('text-xs text-gray-500 hover:text-gray-700 min-w-[32px]')
                    
#     #                 self._slider = ui.slider(min=0, max=100, step=1, value=0, 
#     #                                         on_change=self._on_slider_change) \
#     #                     .classes('w-36').props('color=grey-7 dense')
                    
#     #                 self._year_label = ui.label('0.0 / 0 yr') \
#     #                     .classes('text-xs font-mono text-gray-500 w-20 text-center')
        
#     #     self._render_svg()

#     # def _build_ui(self):
#     #     """Build UI with controls below SVG, styled as floating pill."""
#     #     with ui.column().classes('w-full h-full gap-0') as self._container:
#     #         # SVG area - takes available space
#     #         self._svg_container = ui.html('').classes('w-full flex-grow min-h-0')
            
#     #         # Controls below - centered, styled as pill
#     #         # Controls below - centered, styled as pill, adjusted position
#     #         # with ui.row().classes('w-full justify-center'):
#     #         #     with ui.element('div').classes(
#     #         #         'bg-white/95 backdrop-blur-sm rounded-full border border-gray-200 '
#     #         #         'px-4 py-2 flex items-center gap-3 flex-nowrap whitespace-nowrap'
#     #         #     ).style('margin-top: -12vh; margin-left: 3.5vw;'):
                    
#     #         #         self._play_btn = ui.button(icon='play_arrow', on_click=self._toggle_play) \
#     #         #             .props('flat dense round size=sm').classes('text-gray-600 hover:text-gray-800 flex-shrink-0')
                    
#     #         #         self._speed_btn = ui.button('1x', on_click=self._cycle_speed) \
#     #         #             .props('flat dense size=sm').classes('text-xs text-gray-500 hover:text-gray-700 min-w-[32px] flex-shrink-0')
                    
#     #         #         self._slider = ui.slider(min=0, max=100, step=1, value=0, 
#     #         #                                 on_change=self._on_slider_change) \
#     #         #             .classes('w-28').props('color=grey-7 dense')  # Reduced from w-36 to w-28
                    
#     #         #         self._year_label = ui.label('0.0 / 0 yr') \
#     #         #             .classes('text-xs font-mono text-gray-500 w-20 text-center flex-shrink-0')
#     #         with ui.row().classes('w-full justify-center'):
#     #             with ui.element('div').classes(
#     #                 'bg-white/95 backdrop-blur-sm rounded-full border border-gray-200 '
#     #                 'flex items-center flex-nowrap whitespace-nowrap geom-controls'
#     #             ).style('margin-top: -10vh; margin-left: 3vw; padding: 6px 12px; gap: 8px;'):
                    
#     #                 self._play_btn = ui.button(icon='play_arrow', on_click=self._toggle_play) \
#     #                     .props('flat dense round size=xs').classes('text-gray-600 hover:text-gray-800 flex-shrink-0')
                    
#     #                 self._speed_btn = ui.button('1x', on_click=self._cycle_speed) \
#     #                     .props('flat dense size=xs').classes('text-[10px] text-gray-500 hover:text-gray-700 min-w-[24px] flex-shrink-0')
                    
#     #                 self._slider = ui.slider(min=0, max=100, step=1, value=0, 
#     #                                         on_change=self._on_slider_change) \
#     #                     .classes('flex-shrink-0').style('width: 80px;').props('color=grey-7 dense')
                    
#     #                 self._year_label = ui.label('0.0 / 0 yr') \
#     #                     .classes('text-[10px] font-mono text-gray-500 text-center flex-shrink-0').style('width: 60px;')
        
#     #     self._render_svg()

#     def _build_ui(self):
#         """Build UI with responsive header controls."""
#         with ui.column().classes('w-full h-full gap-0') as self._container:
            
#             # Header row - responsive via CSS
#             with ui.row().classes('w-full items-center justify-center geom-header py-1'):
#                 # Left - a/WT badge
#                 self._ratio_badge = ui.html(
#                     '<span class="geom-badge font-semibold rounded-full bg-green-50 text-green-600">a/WT 0%</span>'
#                 )
                
#                 # Center - playback controls
#                 with ui.row().classes(
#                     'items-center rounded-full border border-gray-200 bg-white/95 flex-nowrap geom-controls-pill'
#                 ):
#                     self._play_btn = ui.button(icon='play_arrow', on_click=self._toggle_play) \
#                         .props('flat dense round size=xs').classes('text-gray-500 flex-shrink-0')
                    
#                     self._speed_btn = ui.button('1x', on_click=self._cycle_speed) \
#                         .props('flat dense size=xs').classes('text-gray-400 flex-shrink-0 geom-speed')
                    
#                     self._slider = ui.slider(min=0, max=100, step=1, value=0, 
#                                             on_change=self._on_slider_change) \
#                         .classes('flex-shrink-0 geom-slider').props('color=grey-6 dense')
                    
#                     self._year_label = ui.label('0 / 0') \
#                         .classes('font-mono text-gray-400 flex-shrink-0 whitespace-nowrap geom-year')
                
#                 # Right - type badge
#                 self._type_badge = ui.html(
#                     '<span class="geom-badge font-medium rounded-full bg-gray-100 text-gray-500">EXT</span>'
#                 )
            
#             # SVG area
#             self._svg_container = ui.html('').classes('w-full flex-grow min-h-0')
        
#         self._render_svg()
    
#     def _update_badges(self, ratio: float, color: str):
#         """Update HTML badges with current values."""
#         color_map = {
#             self.C['safe']: ('bg-green-50', 'text-green-600'),
#             self.C['warn']: ('bg-amber-50', 'text-amber-600'),
#             self.C['crit']: ('bg-red-50', 'text-red-600'),
#         }
#         bg, text = color_map.get(color, ('bg-green-50', 'text-green-600'))
        
#         if self._ratio_badge:
#             self._ratio_badge.content = f'<span class="geom-badge font-semibold rounded-full {bg} {text}">a/WT {ratio:.0%}</span>'
        
#         if self._type_badge:
#             self._type_badge.content = f'<span class="geom-badge font-medium rounded-full bg-gray-100 text-gray-500">{self._get_type_abbrev()}</span>'
            
#     @property
#     def _is_embedded(self) -> bool:
#         return self._crack_location in (CrackLocation.EMBEDDED, CrackLocation.EMBEDDED_PLATE)
    
#     @property
#     def _is_internal(self) -> bool:
#         return self._crack_location == CrackLocation.INTERNAL
    
#     @property
#     def _is_plate(self) -> bool:
#         return self._crack_location in (CrackLocation.PLATE, CrackLocation.EMBEDDED_PLATE)
    
#     @property
#     def _is_cylinder(self) -> bool:
#         return self._crack_location in (CrackLocation.EXTERNAL, CrackLocation.INTERNAL, CrackLocation.EMBEDDED)
    
#     def _get_ratio(self) -> float:
#         return self._a_mm / self._wt_mm if self._wt_mm > 0 else 0
    
#     def _interpolate_fad(self, lr: float, fad_lr: list, fad_kr: list) -> float:
#         """Interpolate FAD curve to get allowable Kr at given Lr."""
#         if not fad_lr or not fad_kr or len(fad_lr) != len(fad_kr):
#             return 1.0
        
#         # Beyond Lr_max, allowable Kr is 0
#         if lr >= fad_lr[-1]:
#             return 0.0
        
#         # Before start, use first value
#         if lr <= fad_lr[0]:
#             return fad_kr[0]
        
#         # Linear interpolation
#         for i in range(len(fad_lr) - 1):
#             if fad_lr[i] <= lr <= fad_lr[i + 1]:
#                 t = (lr - fad_lr[i]) / (fad_lr[i + 1] - fad_lr[i])
#                 return fad_kr[i] + t * (fad_kr[i + 1] - fad_kr[i])
        
#         return fad_kr[-1]
    
#     def _get_crack_color(self) -> str:
#         """Get crack color based on FAD utilization ratio.
        
#         Utilization = Kr_actual / Kr_allowable(Lr)
#         - Shows how close the crack is to the FAD boundary (failure)
#         - 0% = safe, 100% = at failure boundary
#         """
#         # Use FAD utilization if available (stored in self._kr)
#         if self._kr > 0 or self._lr > 0:
#             utilization = max(self._kr, self._lr)
#             if utilization >= 0.82:
#                 return self.C['crit']  # Critical - 90%+ of FAD boundary
#             elif utilization >= 0.6:
#                 return self.C['warn']  # Warning - 60-90% of FAD boundary
#             else:
#                 return self.C['safe']  # Safe - below 60% of FAD boundary
        
#         # Fallback to a/WT ratio
#         ratio = self._get_ratio()
#         if ratio >= 0.5:
#             return self.C['crit']
#         elif ratio >= 0.25:
#             return self.C['warn']
#         return self.C['safe']
    
#     def _get_type_label(self) -> str:
#         labels = {
#             CrackLocation.EXTERNAL: 'External Surface',
#             CrackLocation.INTERNAL: 'Internal Surface', 
#             CrackLocation.EMBEDDED: 'Embedded',
#             CrackLocation.PLATE: 'Plate Surface',
#             CrackLocation.EMBEDDED_PLATE: 'Embedded Plate',
#         }
#         return labels.get(self._crack_location, 'External')
    
#     def _get_type_abbrev(self) -> str:
#         labels = {
#             CrackLocation.EXTERNAL: 'EXT',
#             CrackLocation.INTERNAL: 'INT',
#             CrackLocation.EMBEDDED: 'EMB',
#             CrackLocation.PLATE: 'PLT',
#             CrackLocation.EMBEDDED_PLATE: 'EPL',
#         }
#         return labels.get(self._crack_location, 'EXT')
    
#     # def _render_svg(self):
#     #     """Render the SVG visualization."""
#     #     if not self._svg_container:
#     #         return
        
#     #     C = self.C
        
#     #     # ViewBox dimensions - extra height for legend
#     #     W, H = 320, 195
        
#     #     # Layout constants
#     #     wall_h = 70
#     #     wall_w = 140
#     #     wall_x = (W - wall_w) / 2 + 20
#     #     wall_y = 50
#     #     wall_y2 = wall_y + wall_h
#     #     cx = wall_x + wall_w / 2
        
#     #     # Scale factor
#     #     scale = wall_h / self._wt_mm if self._wt_mm > 0 else 1
        
#     #     # Crack dimensions (scaled)
#     #     crack_a = min(self._a_mm * scale, wall_h * 0.9)
#     #     crack_c = min(self._c_mm * scale, wall_w / 2 - 10)
#     #     crack_p = self._p_mm * scale
#     #     crack_color = self._get_crack_color()
        
#     #     # Labels
#     #     top_label = "Surface" if self._is_plate else "OD"
#     #     bottom_label = "Back" if self._is_plate else "ID"
        
#     #     # Ratio
#     #     ratio = self._get_ratio()
#     #     ratio_color = crack_color
        
#     #     # Legend Y position
#     #     legend_y = wall_y2 + 28
        
#     #     svg = f'''
#     #     <svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid meet" 
#     #          style="width: 100%; height: 100%;" xmlns="http://www.w3.org/2000/svg">
            
#     #         <defs>
#     #             <!-- Clip paths -->
#     #             <clipPath id="clipTop">
#     #                 <rect x="0" y="{wall_y}" width="{W}" height="{wall_h + 10}"/>
#     #             </clipPath>
#     #             <clipPath id="clipBot">
#     #                 <rect x="0" y="{wall_y - 10}" width="{W}" height="{wall_h + 10}"/>
#     #             </clipPath>
#     #         </defs>
            
            
#     #         <!-- Clean header row -->
#     #         <g transform="translate(0, 0)">
#     #             <!-- Ratio badge - left -->
#     #             <rect x="12" y="6" width="56" height="18" rx="9" 
#     #                 fill="{ratio_color}" fill-opacity="0.12"/>
#     #             <text x="40" y="18" text-anchor="middle" font-size="9" font-family="system-ui, sans-serif"
#     #                 fill="{ratio_color}" font-weight="600">a/WT {ratio:.0%}</text>
                
#     #             <!-- Type badge - right -->
#     #             <rect x="{W - 44}" y="6" width="32" height="18" rx="9" 
#     #                 fill="#f1f5f9"/>
#     #             <text x="{W - 28}" y="18" text-anchor="middle" font-size="9" font-family="system-ui, sans-serif"
#     #                 fill="{C['text_muted']}" font-weight="500">{self._get_type_abbrev()}</text>
#     #         </g>
            
#     #         <!-- Surface labels - OD moved up to avoid weld overlap -->
#     #         <text x="{cx}" y="{wall_y - 16}" text-anchor="middle" font-size="9" 
#     #               font-family="system-ui, sans-serif" fill="{C['text_light']}">{top_label}</text>
#     #         <text x="{cx}" y="{wall_y2 + 12}" text-anchor="middle" font-size="9" 
#     #               font-family="system-ui, sans-serif" fill="{C['text_light']}">{bottom_label}</text>
            
#     #         <!-- Wall rectangle -->
#     #         <rect x="{wall_x}" y="{wall_y}" width="{wall_w}" height="{wall_h}"
#     #               fill="{C['wall']}" stroke="{C['wall_stroke']}" stroke-width="1"/>
            
#     #         <!-- Weld cap (all types) -->
#     #         {self._render_weld_svg(cx, wall_y)}
            
#     #         <!-- Crack -->
#     #         {self._render_crack_svg(cx, wall_y, wall_y2, crack_a, crack_c, crack_p, crack_color)}
            
#     #         <!-- Dimension lines -->
#     #         {self._render_dims_svg(cx, wall_x, wall_y, wall_y2, wall_h, crack_a, crack_c, crack_p)}
            
#     #         <!-- Legend -->
#     #         {self._render_legend_svg(legend_y, crack_color)}
#     #     </svg>
#     #     '''
        
#     #     self._svg_container.content = svg
#     #     self._update_year_label()

#     def _render_svg(self):
#         """Render the SVG visualization."""
#         if not self._svg_container:
#             return
        
#         C = self.C
        
#         # ViewBox dimensions - reduced height since badges moved to HTML
#         W, H = 320, 170  # Reduced from 195
        
#         # Layout constants
#         wall_h = 70
#         wall_w = 140
#         wall_x = (W - wall_w) / 2 + 20
#         wall_y = 28  # Reduced from 50 - no header badges in SVG
#         wall_y2 = wall_y + wall_h
#         cx = wall_x + wall_w / 2
        
#         # Scale factor
#         scale = wall_h / self._wt_mm if self._wt_mm > 0 else 1
        
#         # Crack dimensions (scaled)
#         crack_a = min(self._a_mm * scale, wall_h * 0.9)
#         crack_c = min(self._c_mm * scale, wall_w / 2 - 10)
#         crack_p = self._p_mm * scale
#         crack_color = self._get_crack_color()
        
#         # Labels
#         top_label = "Surface" if self._is_plate else "OD"
#         bottom_label = "Back" if self._is_plate else "ID"
        
#         # Ratio for badge update
#         ratio = self._get_ratio()
        
#         # Update HTML badges
#         self._update_badges(ratio, crack_color)
        
#         # Legend Y position
#         legend_y = wall_y2 + 28
        
#         svg = f'''
#         <svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid meet" 
#             style="width: 100%; height: 100%;" xmlns="http://www.w3.org/2000/svg">
            
#             <defs>
#                 <!-- Clip paths -->
#                 <clipPath id="clipTop">
#                     <rect x="0" y="{wall_y}" width="{W}" height="{wall_h + 10}"/>
#                 </clipPath>
#                 <clipPath id="clipBot">
#                     <rect x="0" y="{wall_y - 10}" width="{W}" height="{wall_h + 10}"/>
#                 </clipPath>
#             </defs>
            
#             <!-- NO HEADER BADGES - moved to HTML -->
            
#             <!-- Surface labels -->
#             <text x="{cx}" y="{wall_y - 10}" text-anchor="middle" font-size="9" 
#                 font-family="system-ui, sans-serif" fill="{C['text_light']}">{top_label}</text>
#             <text x="{cx}" y="{wall_y2 + 12}" text-anchor="middle" font-size="9" 
#                 font-family="system-ui, sans-serif" fill="{C['text_light']}">{bottom_label}</text>
            
#             <!-- Wall rectangle -->
#             <rect x="{wall_x}" y="{wall_y}" width="{wall_w}" height="{wall_h}"
#                 fill="{C['wall']}" stroke="{C['wall_stroke']}" stroke-width="1"/>
            
#             <!-- Weld cap (all types) -->
#             {self._render_weld_svg(cx, wall_y)}
            
#             <!-- Crack -->
#             {self._render_crack_svg(cx, wall_y, wall_y2, crack_a, crack_c, crack_p, crack_color)}
            
#             <!-- Dimension lines -->
#             {self._render_dims_svg(cx, wall_x, wall_y, wall_y2, wall_h, crack_a, crack_c, crack_p)}
            
#             <!-- Legend -->
#             {self._render_legend_svg(legend_y, crack_color)}
#         </svg>
#         '''
        
#         self._svg_container.content = svg
#         self._update_year_label()
    
#     def _render_weld_svg(self, cx: float, wall_y: float) -> str:
#         """Render weld cap at OD surface."""
#         C = self.C
#         w, h = 36, 8
        
#         return f'''
#         <!-- Weld cap -->
#         <path d="M {cx - w/2} {wall_y} 
#                  Q {cx - w/4} {wall_y - h*0.7} {cx} {wall_y - h} 
#                  Q {cx + w/4} {wall_y - h*0.7} {cx + w/2} {wall_y}" 
#               fill="{C['weld']}" stroke="{C['weld']}" stroke-width="0.5"/>
#         <!-- Weld toe markers -->
#         <circle cx="{cx - w/2}" cy="{wall_y}" r="2.5" fill="{C['weld_toe']}" stroke="{C['weld']}" stroke-width="0.5"/>
#         <circle cx="{cx + w/2}" cy="{wall_y}" r="2.5" fill="{C['weld_toe']}" stroke="{C['weld']}" stroke-width="0.5"/>
#         '''
    
#     def _render_legend_svg(self, y: float, crack_color: str) -> str:
#         """Render legend at bottom of visualization."""
#         C = self.C
        
#         # Legend items: [color, label]
#         items = [
#             (C['wall'], 'Wall'),
#             (C['weld'], 'Weld Cap'),
#             (C['weld_toe'], 'Weld Toe'),
#             (crack_color, 'Crack'),
#         ]
        
#         # Calculate spacing - center the legend
#         item_width = 55
#         total_width = len(items) * item_width
#         start_x = (320 - total_width) / 2
        
#         legend_parts = []
#         for i, (color, label) in enumerate(items):
#             x = start_x + i * item_width
#             legend_parts.append(f'''
#             <rect x="{x}" y="{y}" width="10" height="10" rx="2" fill="{color}"/>
#             <text x="{x + 14}" y="{y + 8}" font-size="7" font-family="system-ui, sans-serif" 
#                   fill="{C['text_muted']}">{label}</text>
#             ''')
        
#         # Add FAD utilization indicator (kr now stores utilization ratio)
#         if self._kr > 0:
#             util_pct = self._kr * 100
#             status_text = f"FAD: {util_pct:.0f}%"
#             legend_parts.append(f'''
#             <text x="310" y="{y + 8}" text-anchor="end" font-size="7" font-family="system-ui, sans-serif" 
#                   fill="{crack_color}" font-weight="600">{status_text}</text>
#             ''')
        
#         return '\n'.join(legend_parts)
    
#     def _render_crack_svg(self, cx: float, wall_y: float, wall_y2: float,
#                           a: float, c: float, p: float, color: str) -> str:
#         """Render the crack with jagged, realistic irregular boundary."""
#         if a < 0.5 or c < 0.5:
#             return ''
        
#         # Determine crack center and radii
#         if self._is_embedded:
#             cy = wall_y + p + a / 2 if p > 0 else wall_y + (wall_y2 - wall_y) / 2
#             ry = a / 2
#         elif self._is_internal:
#             cy = wall_y2
#             ry = a
#         else:
#             cy = wall_y
#             ry = a
        
#         # Generate jagged crack boundary
#         crack_path = self._generate_jagged_crack(cx, cy, c, ry, wall_y, wall_y2)
        
#         return crack_path
    
#     def _generate_jagged_crack(self, cx: float, cy: float, rx: float, ry: float,
#                                 wall_y: float, wall_y2: float) -> str:
#         """Generate a crack with irregular jagged edges."""
#         color = self._get_crack_color()
        
#         # Use seed for consistent pattern per analysis
#         rng = random.Random(self._crack_seed)
        
#         # Full ellipse for all types, will be clipped for surface cracks
#         num_points = 32
        
#         # Generate jagged boundary points
#         points = []
#         for i in range(num_points):
#             angle = (i / num_points) * 2 * math.pi
            
#             # Add randomness to the radius (jaggedness)
#             jag_factor = rng.uniform(0.75, 1.0)  # 75-100% of radius
            
#             # Add small high-frequency noise for rough edges
#             micro_jag = rng.uniform(-0.1, 0.1)
            
#             # Calculate point with jaggedness
#             r_x = rx * (jag_factor + micro_jag)
#             r_y = ry * (jag_factor + micro_jag * 0.5)
            
#             px = cx + math.cos(angle) * r_x
#             py = cy + math.sin(angle) * r_y
            
#             points.append((px, py))
        
#         # Close the path
#         points.append(points[0])
        
#         # Build SVG path
#         if len(points) < 3:
#             return ''
        
#         path_d = f"M {points[0][0]:.1f} {points[0][1]:.1f}"
        
#         # Use line segments for jagged look
#         for i in range(1, len(points)):
#             path_d += f" L {points[i][0]:.1f} {points[i][1]:.1f}"
        
#         path_d += " Z"
        
#         # Apply clip path for surface cracks
#         clip_attr = ""
#         if not self._is_embedded:
#             clip_attr = 'clip-path="url(#clipBot)"' if self._is_internal else 'clip-path="url(#clipTop)"'
        
#         return f'''
#         <!-- Crack with jagged boundary -->
#         <path d="{path_d}" fill="{color}" fill-opacity="0.3" 
#               stroke="{color}" stroke-width="1.5" stroke-linejoin="round" {clip_attr}/>
#         '''
    
#     def _render_dims_svg(self, cx: float, wall_x: float, wall_y: float, wall_y2: float,
#                          wall_h: float, a: float, c: float, p: float) -> str:
#         """Render dimension lines with values."""
#         C = self.C
#         lines = []
        
#         # Calculate crack position for dimensions
#         if self._is_embedded:
#             cy = wall_y + p + a / 2 if p > 0 else wall_y + (wall_y2 - wall_y) / 2
#             crack_top = cy - a / 2
#             crack_bottom = cy + a / 2
#         elif self._is_internal:
#             crack_top = wall_y2 - a
#             crack_bottom = wall_y2
#             cy = wall_y2
#         else:
#             crack_top = wall_y
#             crack_bottom = wall_y + a
#             cy = wall_y
        
#         # ===============================================================
#         # WT dimension - left side
#         # ===============================================================
#         wt_x = wall_x - 18
#         lines.append(f'''
#         <!-- WT dimension -->
#         <line x1="{wt_x}" y1="{wall_y}" x2="{wt_x}" y2="{wall_y2}" 
#               stroke="{C['dim_wt']}" stroke-width="0.5" stroke-dasharray="2,1"/>
#         <line x1="{wt_x - 3}" y1="{wall_y}" x2="{wt_x + 3}" y2="{wall_y}" 
#               stroke="{C['dim_wt']}" stroke-width="0.5"/>
#         <line x1="{wt_x - 3}" y1="{wall_y2}" x2="{wt_x + 3}" y2="{wall_y2}" 
#               stroke="{C['dim_wt']}" stroke-width="0.5"/>
#         <text x="{wt_x - 4}" y="{(wall_y + wall_y2) / 2}" text-anchor="end" font-size="8" 
#               font-family="system-ui, sans-serif" fill="{C['dim_wt']}" dominant-baseline="middle">
#             <tspan font-weight="500">WT</tspan>
#             <tspan x="{wt_x - 4}" dy="9" font-size="7">{self._wt_mm:.1f}</tspan>
#         </text>
#         ''')
        
#         # ===============================================================
#         # 'a' dimension - right side of crack
#         # ===============================================================
#         a_x = cx + c + 12
#         lines.append(f'''
#         <!-- 'a' dimension -->
#         <line x1="{a_x}" y1="{crack_top}" x2="{a_x}" y2="{crack_bottom}" 
#               stroke="{C['dim_a']}" stroke-width="0.5" stroke-dasharray="2,1"/>
#         <line x1="{a_x - 2}" y1="{crack_top}" x2="{a_x + 2}" y2="{crack_top}" 
#               stroke="{C['dim_a']}" stroke-width="0.5"/>
#         <line x1="{a_x - 2}" y1="{crack_bottom}" x2="{a_x + 2}" y2="{crack_bottom}" 
#               stroke="{C['dim_a']}" stroke-width="0.5"/>
#         <text x="{a_x + 4}" y="{(crack_top + crack_bottom) / 2}" font-size="7" 
#               font-family="system-ui, sans-serif" fill="{C['dim_a']}" dominant-baseline="middle" font-weight="600">
#             a={self._a_mm:.2f}
#         </text>
#         ''')
        
#         # ===============================================================
#         # '2c' dimension - above crack
#         # ===============================================================
#         c_y = crack_top - 6
#         lines.append(f'''
#         <!-- '2c' dimension -->
#         <line x1="{cx - c}" y1="{c_y}" x2="{cx + c}" y2="{c_y}" 
#               stroke="{C['dim_c']}" stroke-width="0.5" stroke-dasharray="2,1"/>
#         <line x1="{cx - c}" y1="{c_y - 2}" x2="{cx - c}" y2="{c_y + 2}" 
#               stroke="{C['dim_c']}" stroke-width="0.5"/>
#         <line x1="{cx + c}" y1="{c_y - 2}" x2="{cx + c}" y2="{c_y + 2}" 
#               stroke="{C['dim_c']}" stroke-width="0.5"/>
#         <text x="{cx}" y="{c_y - 4}" text-anchor="middle" font-size="7" 
#               font-family="system-ui, sans-serif" fill="{C['dim_c']}" font-weight="600">
#             2c={self._c_mm * 2:.2f}
#         </text>
#         ''')
        
#         # ===============================================================
#         # 'p' dimension (embedded only) - from surface to top of crack
#         # ===============================================================
#         if self._is_embedded and self._p_mm > 0.5:
#             p_x = cx - c - 12
#             lines.append(f'''
#             <!-- 'p' dimension - embedment from surface to crack -->
#             <line x1="{p_x}" y1="{wall_y}" x2="{p_x}" y2="{crack_top}" 
#                   stroke="{C['dim_p']}" stroke-width="0.5" stroke-dasharray="2,1"/>
#             <line x1="{p_x - 2}" y1="{wall_y}" x2="{p_x + 2}" y2="{wall_y}" 
#                   stroke="{C['dim_p']}" stroke-width="0.5"/>
#             <line x1="{p_x - 2}" y1="{crack_top}" x2="{p_x + 2}" y2="{crack_top}" 
#                   stroke="{C['dim_p']}" stroke-width="0.5"/>
#             <text x="{p_x - 4}" y="{(wall_y + crack_top) / 2}" text-anchor="end" font-size="7" 
#                   font-family="system-ui, sans-serif" fill="{C['dim_p']}" dominant-baseline="middle" font-weight="600">
#                 p={self._p_mm:.2f}
#             </text>
#             ''')
        
#         return '\n'.join(lines)
    
#     def _update_year_label(self):
#         """Update the year display label."""
#         if self._year_label:
#             self._year_label.text = f'{self._year:.1f} / {self._max_year:.0f} yr'
    
#     # ===========================================================================
#     # PUBLIC API
#     # ===========================================================================
    
#     def set_geometry(self, od_mm: float, wt_mm: float):
#         """Set pipe/plate geometry."""
#         self._od_mm = od_mm
#         self._wt_mm = max(1.0, wt_mm)
#         self._render_svg()
    
#     def set_crack(self, a_mm: float, c_mm: float, p_mm: float = 0.0,
#                   location: Optional[CrackLocation] = None):
#         """Set crack dimensions. c_mm is half-length (not 2c)."""
#         self._a_mm = max(0.01, a_mm)
#         self._c_mm = max(0.01, c_mm)
#         self._p_mm = max(0.0, p_mm)
#         if location is not None:
#             self._crack_location = location
#         self._render_svg()
    
#     def set_location(self, location: CrackLocation):
#         """Set crack location type."""
#         self._crack_location = location
#         self._render_svg()
    
#     def set_fad_values(self, kr: float = 0.0, lr: float = 0.0):
#         """Set FAD assessment values for crack coloring.
        
#         Args:
#             kr: Stress intensity ratio (K_applied / K_mat)
#             lr: Load ratio (P_applied / P_collapse)
#         """
#         self._kr = max(0.0, kr)
#         self._lr = max(0.0, lr)
#         self._render_svg()
    
#     def new_analysis(self):
#         """Call when starting a new analysis to regenerate crack pattern."""
#         import time
#         self._crack_seed = int(time.time() * 1000) % 100000
#         self._kr = 0.0
#         self._lr = 0.0
#         self._render_svg()
    
#     def set_history(self, history: Dict[str, List], 
#                     crack_location: Optional[CrackLocation] = None):
#         """Set crack growth history for animation.
        
#         History dict can include:
#             - years: list of years
#             - a_mm: crack depth history
#             - two_c_mm: crack length (2c) history
#             - kr or Kr: stress intensity ratio history (optional)
#             - lr or Lr: load ratio history (optional)
#         """
#         if not history:
#             self._history = None
#             return
        
#         years = history.get('years', [])
#         a_mm = history.get('a_mm', [])
#         two_c_mm = history.get('two_c_mm', [])
        
#         # Get static Kr/Lr values (used for FAD limit check)
#         kr_static = history.get('Kr', history.get('kr', []))
#         lr_static = history.get('Lr', history.get('lr', []))
        
#         # Get FAD curve for calculating utilization ratio
#         fad_lr = history.get('fad_curve_Lr', [])
#         fad_kr = history.get('fad_curve_Kr', [])
        
#         # Calculate utilization ratio: Kr / Kr_allowable(Lr)
#         # This shows how close to the FAD boundary (failure) we are
#         if kr_static and lr_static and fad_lr and fad_kr and len(kr_static) == len(years):
#             utilization = []
#             for kr_val, lr_val in zip(kr_static, lr_static):
#                 # Interpolate FAD curve to get allowable Kr at this Lr
#                 kr_allowable = self._interpolate_fad(lr_val, fad_lr, fad_kr)
#                 if kr_allowable > 0:
#                     util = kr_val / kr_allowable
#                 else:
#                     util = 1.0  # At or beyond Lr_max
#                 utilization.append(min(util, 1.5))  # Cap at 1.5
            
#             logger.warning(f"GeomViz FAD utilization: first={utilization[0]:.3f}, last={utilization[-1]:.3f}")
            
#             # Store utilization as 'kr' for color calculation (will be compared against thresholds)
#             kr = utilization
#             lr = utilization  # Use same for both since color uses max(kr, lr)
#         else:
#             # Fallback to static values
#             kr = list(kr_static) if kr_static else [0.0] * len(years)
#             lr = list(lr_static) if lr_static else [0.0] * len(years)
#             logger.warning(f"GeomViz using raw static (no FAD curve): first Kr={kr[0]:.4f}, Lr={lr[0]:.4f}")
        
#         if not years or not a_mm:
#             self._history = None
#             return
        
#         # Generate new crack pattern for new analysis
#         import time
#         self._crack_seed = int(time.time() * 1000) % 100000
        
#         self._history = {
#             'years': list(years),
#             'a_mm': list(a_mm),
#             'two_c_mm': list(two_c_mm) if two_c_mm else [2 * self._c_mm] * len(years),
#             'kr': list(kr) if kr else [0.0] * len(years),
#             'lr': list(lr) if lr else [0.0] * len(years),
#         }
        
#         if crack_location is not None:
#             self._crack_location = crack_location
        
#         self._max_year = max(years) if years else 1.0
#         if self._slider:
#             self._slider.value = 0
        
#         self._update_for_year(0.0)
    
#     def _interpolate_at_year(self, target_year: float) -> tuple:
#         """Interpolate crack dimensions and FAD values at given year.
        
#         Returns: (a_mm, c_mm, kr, lr)
#         """
#         if not self._history:
#             return self._a_mm, self._c_mm, self._kr, self._lr
        
#         years = self._history['years']
#         a_mm = self._history['a_mm']
#         two_c_mm = self._history['two_c_mm']
#         kr_hist = self._history.get('kr', [0.0] * len(years))
#         lr_hist = self._history.get('lr', [0.0] * len(years))
        
#         if not years:
#             return self._a_mm, self._c_mm, self._kr, self._lr
        
#         target_year = max(0, min(target_year, years[-1]))
        
#         if target_year <= years[0]:
#             return a_mm[0], two_c_mm[0] / 2, kr_hist[0], lr_hist[0]
        
#         if target_year >= years[-1]:
#             return a_mm[-1], two_c_mm[-1] / 2, kr_hist[-1], lr_hist[-1]
        
#         for i in range(len(years) - 1):
#             if years[i] <= target_year <= years[i + 1]:
#                 dt = years[i + 1] - years[i]
#                 t = (target_year - years[i]) / dt if dt > 0 else 0
#                 a_interp = a_mm[i] + t * (a_mm[i + 1] - a_mm[i])
#                 c_interp = (two_c_mm[i] + t * (two_c_mm[i + 1] - two_c_mm[i])) / 2
#                 kr_interp = kr_hist[i] + t * (kr_hist[i + 1] - kr_hist[i])
#                 lr_interp = lr_hist[i] + t * (lr_hist[i + 1] - lr_hist[i])
#                 return a_interp, c_interp, kr_interp, lr_interp
        
#         return a_mm[-1], two_c_mm[-1] / 2, kr_hist[-1], lr_hist[-1]
    
#     def _update_for_year(self, year: float):
#         """Update visualization for given year."""
#         self._year = year
#         a, c, kr, lr = self._interpolate_at_year(year)
#         self._a_mm = a
#         self._c_mm = c
#         self._kr = kr
#         self._lr = lr
#         self._render_svg()
    
#     def _on_slider_change(self, e):
#         """Handle slider movement."""
#         if not self._history or self._max_year <= 0:
#             return
#         target_year = (e.value / 100.0) * self._max_year
#         self._update_for_year(target_year)
    
#     def _toggle_play(self):
#         """Toggle animation playback."""
#         if self._is_playing:
#             self._stop_playback()
#         else:
#             self._start_playback()
    
#     def _start_playback(self):
#         """Start animation (loops continuously until stopped)."""
#         if not self._history or self._max_year <= 0:
#             return
        
#         self._is_playing = True
#         if self._play_btn:
#             self._play_btn.props('icon=pause')
        
#         base_duration = 8.0  # Base duration at 1x speed
#         duration = base_duration / self._speed  # Faster speed = shorter duration
#         steps = 80
#         year_step = self._max_year / steps
#         step_count = [0]
        
#         def advance():
#             if not self._is_playing:
#                 return
#             step_count[0] += 1
#             new_year = (step_count[0] * year_step) % self._max_year
            
#             # Reset step count when we loop to avoid overflow
#             if step_count[0] >= steps:
#                 step_count[0] = 0
            
#             if self._slider:
#                 self._slider.value = (new_year / self._max_year) * 100
            
#             self._update_for_year(new_year)
        
#         self._play_timer = ui.timer(duration / steps, advance)
    
#     def _cycle_speed(self):
#         """Cycle through speed options: 0.5x -> 1x -> 2x -> 4x -> 0.5x"""
#         speeds = [0.5, 1.0, 2.0, 4.0]
#         current_idx = speeds.index(self._speed) if self._speed in speeds else 0
#         next_idx = (current_idx + 1) % len(speeds)
#         self._speed = speeds[next_idx]
        
#         # Update button label
#         if self._speed == 0.5:
#             self._speed_btn.text = '½x'
#         elif self._speed == 1.0:
#             self._speed_btn.text = '1x'
#         elif self._speed == 2.0:
#             self._speed_btn.text = '2x'
#         else:
#             self._speed_btn.text = '4x'
        
#         # Restart playback if playing to apply new speed
#         if self._is_playing:
#             self._stop_playback()
#             self._start_playback()
    
#     def _stop_playback(self):
#         """Stop animation."""
#         self._is_playing = False
#         if self._play_btn:
#             self._play_btn.props('icon=play_arrow')
#         if self._play_timer:
#             self._play_timer.cancel()
#             self._play_timer = None
    
#     def update(self, result: Any = None, history: Optional[Dict[str, List]] = None):
#         """Update visualization with new results.
        
#         Expects history dict to include 'kr' and 'lr' arrays from get_history().
#         """
#         # Get history dict
#         h = history
#         if h is None and result and hasattr(result, 'get_history'):
#             h = result.get_history()
        
#         if h:
#             # Convert to dict format if needed
#             if hasattr(h, 'to_dict'):
#                 h = h.to_dict()
            
#             self.set_history(h, self._crack_location)
#         else:
#             self._render_svg()
    
#     def clear(self):
#         """Clear history and reset to initial state."""
#         self._history = None
#         self._max_year = 1.0
#         self._year = 0.0
#         self._a_mm = 1.0
#         self._c_mm = 2.0
#         self._p_mm = 0.0
#         self._kr = 0.0
#         self._lr = 0.0
#         if self._slider:
#             self._slider.value = 0
#         self._stop_playback()
#         self._render_svg()















































"""
Geometry visualization for fatigue crack analysis.
Shows pipe/plate cross-section with crack and dimension annotations.
"""

from typing import Optional, Dict, List, Any
from nicegui import ui
import logging
import random
import math

from app.services.fatigue.types import CrackLocation

logger = logging.getLogger(__name__)


class GeometryVisualization:
    """SVG visualization of pipe/plate cross-section with crack."""
    


    C = {
        'bg': '#ffffff',
        'wall': '#e2e8f0',           # Lighter wall
        'wall_stroke': '#cbd5e1',
        'weld': '#ea580c',           # Orange-600
        'weld_toe': '#fdba74',       # Orange-300
        'safe': '#10b981',           # Emerald-500
        'warn': '#f59e0b',           # Amber-500
        'crit': '#ef4444',           # Red-500
        'dim_a': '#dc2626',          # Red-600
        'dim_c': '#2563eb',          # Blue-600
        'dim_p': '#7c3aed',          # Violet-600
        'dim_wt': '#64748b',         # Slate-500
        'text': '#334155',           # Slate-700
        'text_muted': '#64748b',     # Slate-500
        'text_light': '#94a3b8',     # Slate-400
        'grid': '#f1f5f9',           # Slate-100 for optional grid
    }
    
    
    def __init__(self):
        self._container = None
        self._svg_container = None
        self._slider = None
        self._play_btn = None
        self._speed_btn = None
        self._year_label = None
        
        # State
        self._wt_mm: float = 25.4
        self._od_mm: float = 546.1
        self._a_mm: float = 1.0
        self._c_mm: float = 2.0
        self._p_mm: float = 0.0
        self._crack_location: CrackLocation = CrackLocation.EXTERNAL
        self._year: float = 0.0
        self._max_year: float = 1.0
        
        # FAD assessment values for scientific crack coloring
        self._kr: float = 0.0  # Stress intensity ratio (K_applied / K_mat)
        self._lr: float = 0.0  # Load ratio (applied load / collapse load)
        
        # Random seed for crack pattern (consistent per analysis)
        self._crack_seed: int = 42
        
        # Animation
        self._history: Optional[Dict[str, List]] = None
        self._is_playing: bool = False
        self._play_timer = None
        self._speed: float = 1.0  # Animation speed multiplier (0.5x, 1x, 2x, 4x)
        
        self._build_ui()
    

    def _build_ui(self):
        """Build UI with responsive header controls."""
        with ui.column().classes('w-full h-full gap-0') as self._container:
            
            # Header row - all items grouped together and centered
            with ui.row().classes('w-full items-center justify-center geom-header py-1 gap-3'):
                # Left badge
                self._ratio_badge = ui.html(
                    '<span class="geom-badge font-semibold rounded-full bg-green-50 text-green-600">a/WT 0%</span>'
                )
                
                # Center - playback controls
                with ui.row().classes(
                    'items-center rounded-full border border-gray-200 bg-white/95 flex-nowrap geom-controls-pill'
                ):
                    self._play_btn = ui.button(icon='play_arrow', on_click=self._toggle_play) \
                        .props('flat dense round size=xs').classes('text-gray-700 flex-shrink-0')
                    
                    self._speed_btn = ui.button('1x', on_click=self._cycle_speed) \
                        .props('flat dense size=xs').classes('text-gray-600 flex-shrink-0 geom-speed')
                    
                    self._slider = ui.slider(min=0, max=100, step=1, value=0, 
                                            on_change=self._on_slider_change) \
                        .classes('flex-shrink-0 geom-slider').props('color=grey-6 dense')
                    
                    self._year_label = ui.label('0 / 0') \
                        .classes('font-mono text-gray-600 flex-shrink-0 whitespace-nowrap geom-year')
                
                # Right badge
                self._type_badge = ui.html(
                    '<span class="geom-badge font-medium rounded-full bg-gray-100 text-gray-500">EXT</span>'
                )
            
            # SVG area
            self._svg_container = ui.html('').classes('w-full flex-grow min-h-0')
        
        self._render_svg()
    
    def _update_badges(self, ratio: float, color: str):
        """Update HTML badges with current values."""
        color_map = {
            self.C['safe']: ('bg-green-50', 'text-green-600'),
            self.C['warn']: ('bg-amber-50', 'text-amber-600'),
            self.C['crit']: ('bg-red-50', 'text-red-600'),
        }
        bg, text = color_map.get(color, ('bg-green-50', 'text-green-600'))
        
        if self._ratio_badge:
            self._ratio_badge.content = f'<span class="geom-badge font-semibold rounded-full {bg} {text}">a/WT {ratio:.0%}</span>'
        
        if self._type_badge:
            self._type_badge.content = f'<span class="geom-badge font-medium rounded-full bg-gray-100 text-gray-500">{self._get_type_abbrev()}</span>'
            
    @property
    def _is_embedded(self) -> bool:
        return self._crack_location in (CrackLocation.EMBEDDED, CrackLocation.EMBEDDED_PLATE)
    
    @property
    def _is_internal(self) -> bool:
        return self._crack_location == CrackLocation.INTERNAL
    
    @property
    def _is_plate(self) -> bool:
        return self._crack_location in (CrackLocation.PLATE, CrackLocation.EMBEDDED_PLATE)
    
    @property
    def _is_cylinder(self) -> bool:
        return self._crack_location in (CrackLocation.EXTERNAL, CrackLocation.INTERNAL, CrackLocation.EMBEDDED)
    
    def _get_ratio(self) -> float:
        return self._a_mm / self._wt_mm if self._wt_mm > 0 else 0
    
    def _interpolate_fad(self, lr: float, fad_lr: list, fad_kr: list) -> float:
        """Interpolate FAD curve to get allowable Kr at given Lr."""
        if not fad_lr or not fad_kr or len(fad_lr) != len(fad_kr):
            return 1.0
        
        # Beyond Lr_max, allowable Kr is 0
        if lr >= fad_lr[-1]:
            return 0.0
        
        # Before start, use first value
        if lr <= fad_lr[0]:
            return fad_kr[0]
        
        # Linear interpolation
        for i in range(len(fad_lr) - 1):
            if fad_lr[i] <= lr <= fad_lr[i + 1]:
                t = (lr - fad_lr[i]) / (fad_lr[i + 1] - fad_lr[i])
                return fad_kr[i] + t * (fad_kr[i + 1] - fad_kr[i])
        
        return fad_kr[-1]
    
    def _get_crack_color(self) -> str:
        """Get crack color based on FAD utilization ratio.
        
        Utilization = Kr_actual / Kr_allowable(Lr)
        - Shows how close the crack is to the FAD boundary (failure)
        - 0% = safe, 100% = at failure boundary
        """
        # Use FAD utilization if available (stored in self._kr)
        if self._kr > 0 or self._lr > 0:
            utilization = max(self._kr, self._lr)
            if utilization >= 0.82:
                return self.C['crit']  # Critical - 90%+ of FAD boundary
            elif utilization >= 0.6:
                return self.C['warn']  # Warning - 60-90% of FAD boundary
            else:
                return self.C['safe']  # Safe - below 60% of FAD boundary
        
        # Fallback to a/WT ratio
        ratio = self._get_ratio()
        if ratio >= 0.5:
            return self.C['crit']
        elif ratio >= 0.25:
            return self.C['warn']
        return self.C['safe']
    
    def _get_type_label(self) -> str:
        labels = {
            CrackLocation.EXTERNAL: 'External Surface',
            CrackLocation.INTERNAL: 'Internal Surface', 
            CrackLocation.EMBEDDED: 'Embedded',
            CrackLocation.PLATE: 'Plate Surface',
            CrackLocation.EMBEDDED_PLATE: 'Embedded Plate',
        }
        return labels.get(self._crack_location, 'External')
    
    def _get_type_abbrev(self) -> str:
        labels = {
            CrackLocation.EXTERNAL: 'EXT',
            CrackLocation.INTERNAL: 'INT',
            CrackLocation.EMBEDDED: 'EMB',
            CrackLocation.PLATE: 'PLT',
            CrackLocation.EMBEDDED_PLATE: 'EPL',
        }
        return labels.get(self._crack_location, 'EXT')
    

    def _render_svg(self):
        """Render the SVG visualization."""
        if not self._svg_container:
            return
        
        C = self.C
        
        # ViewBox dimensions - reduced height since badges moved to HTML
        W, H = 320, 170  # Reduced from 195
        
        # Layout constants
        wall_h = 70
        wall_w = 140
        wall_x = (W - wall_w) / 2
        wall_y = 28  # Reduced from 50 - no header badges in SVG
        wall_y2 = wall_y + wall_h
        cx = wall_x + wall_w / 2
        
        # Scale factor
        scale = wall_h / self._wt_mm if self._wt_mm > 0 else 1
        
        # Crack dimensions (scaled)
        crack_a = min(self._a_mm * scale, wall_h * 0.9)
        crack_c = min(self._c_mm * scale, wall_w / 2 - 10)
        crack_p = self._p_mm * scale
        crack_color = self._get_crack_color()
        
        # Labels
        top_label = "Surface" if self._is_plate else "OD"
        bottom_label = "Back" if self._is_plate else "ID"
        
        # Ratio for badge update
        ratio = self._get_ratio()
        
        # Update HTML badges
        self._update_badges(ratio, crack_color)
        
        # Legend Y position
        legend_y = wall_y2 + 28
        
        svg = f'''
        <svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid meet" 
            style="width: 100%; height: 100%;" xmlns="http://www.w3.org/2000/svg">
            
            <defs>
                <!-- Clip paths -->
                <clipPath id="clipTop">
                    <rect x="0" y="{wall_y}" width="{W}" height="{wall_h + 10}"/>
                </clipPath>
                <clipPath id="clipBot">
                    <rect x="0" y="{wall_y - 10}" width="{W}" height="{wall_h + 10}"/>
                </clipPath>
            </defs>
            
            <!-- NO HEADER BADGES - moved to HTML -->
            
            <!-- Surface labels -->
            <text x="{cx}" y="{wall_y - 18}" text-anchor="middle" font-size="9" 
                font-family="system-ui, sans-serif" fill="{C['text_light']}">{top_label}</text>
            <text x="{cx}" y="{wall_y2 + 12}" text-anchor="middle" font-size="9" 
                font-family="system-ui, sans-serif" fill="{C['text_light']}">{bottom_label}</text>
            
            <!-- Wall rectangle -->
            <rect x="{wall_x}" y="{wall_y}" width="{wall_w}" height="{wall_h}"
                fill="{C['wall']}" stroke="{C['wall_stroke']}" stroke-width="1"/>
            
            <!-- Weld cap (all types) -->
            {self._render_weld_svg(cx, wall_y)}
            
            <!-- Crack -->
            {self._render_crack_svg(cx, wall_y, wall_y2, crack_a, crack_c, crack_p, crack_color)}
            
            <!-- Dimension lines -->
            {self._render_dims_svg(cx, wall_x, wall_y, wall_y2, wall_h, crack_a, crack_c, crack_p)}
            
            <!-- Legend -->
            {self._render_legend_svg(legend_y, crack_color)}
        </svg>
        '''
        
        self._svg_container.content = svg
        self._update_year_label()
    
    def _render_weld_svg(self, cx: float, wall_y: float) -> str:
        """Render weld cap at OD surface."""
        C = self.C
        w, h = 36, 8
        
        return f'''
        <!-- Weld cap -->
        <path d="M {cx - w/2} {wall_y} 
                 Q {cx - w/4} {wall_y - h*0.7} {cx} {wall_y - h} 
                 Q {cx + w/4} {wall_y - h*0.7} {cx + w/2} {wall_y}" 
              fill="{C['weld']}" stroke="{C['weld']}" stroke-width="0.5"/>
        <!-- Weld toe markers -->
        <circle cx="{cx - w/2}" cy="{wall_y}" r="2.5" fill="{C['weld_toe']}" stroke="{C['weld']}" stroke-width="0.5"/>
        <circle cx="{cx + w/2}" cy="{wall_y}" r="2.5" fill="{C['weld_toe']}" stroke="{C['weld']}" stroke-width="0.5"/>
        '''
    
    def _render_legend_svg(self, y: float, crack_color: str) -> str:
        """Render legend at bottom of visualization."""
        C = self.C
        
        # Legend items: [color, label]
        items = [
            (C['wall'], 'Wall'),
            (C['weld'], 'Weld Cap'),
            (C['weld_toe'], 'Weld Toe'),
            (crack_color, 'Crack'),
        ]
        
        # Calculate spacing - center the legend
        item_width = 55
        total_width = len(items) * item_width
        start_x = (320 - total_width) / 2
        
        legend_parts = []
        for i, (color, label) in enumerate(items):
            x = start_x + i * item_width
            legend_parts.append(f'''
            <rect x="{x}" y="{y}" width="10" height="10" rx="2" fill="{color}"/>
            <text x="{x + 14}" y="{y + 8}" font-size="7" font-family="system-ui, sans-serif" 
                  fill="{C['text_muted']}">{label}</text>
            ''')
        
        # Add FAD utilization indicator (kr now stores utilization ratio)
        if self._kr > 0:
            util_pct = self._kr * 100
            status_text = f"FAD: {util_pct:.0f}%"
            legend_parts.append(f'''
            <text x="310" y="{y + 8}" text-anchor="end" font-size="7" font-family="system-ui, sans-serif" 
                  fill="{crack_color}" font-weight="600">{status_text}</text>
            ''')
        
        return '\n'.join(legend_parts)
    
    def _render_crack_svg(self, cx: float, wall_y: float, wall_y2: float,
                          a: float, c: float, p: float, color: str) -> str:
        """Render the crack with jagged, realistic irregular boundary."""
        if a < 0.5 or c < 0.5:
            return ''
        
        # Determine crack center and radii
        if self._is_embedded:
            cy = wall_y + p + a / 2 if p > 0 else wall_y + (wall_y2 - wall_y) / 2
            ry = a / 2
        elif self._is_internal:
            cy = wall_y2
            ry = a
        else:
            cy = wall_y
            ry = a
        
        # Generate jagged crack boundary
        crack_path = self._generate_jagged_crack(cx, cy, c, ry, wall_y, wall_y2)
        
        return crack_path
    
    def _generate_jagged_crack(self, cx: float, cy: float, rx: float, ry: float,
                                wall_y: float, wall_y2: float) -> str:
        """Generate a crack with irregular jagged edges."""
        color = self._get_crack_color()
        
        # Use seed for consistent pattern per analysis
        rng = random.Random(self._crack_seed)
        
        # Full ellipse for all types, will be clipped for surface cracks
        num_points = 32
        
        # Generate jagged boundary points
        points = []
        for i in range(num_points):
            angle = (i / num_points) * 2 * math.pi
            
            # Add randomness to the radius (jaggedness)
            jag_factor = rng.uniform(0.75, 1.0)  # 75-100% of radius
            
            # Add small high-frequency noise for rough edges
            micro_jag = rng.uniform(-0.1, 0.1)
            
            # Calculate point with jaggedness
            r_x = rx * (jag_factor + micro_jag)
            r_y = ry * (jag_factor + micro_jag * 0.5)
            
            px = cx + math.cos(angle) * r_x
            py = cy + math.sin(angle) * r_y
            
            points.append((px, py))
        
        # Close the path
        points.append(points[0])
        
        # Build SVG path
        if len(points) < 3:
            return ''
        
        path_d = f"M {points[0][0]:.1f} {points[0][1]:.1f}"
        
        # Use line segments for jagged look
        for i in range(1, len(points)):
            path_d += f" L {points[i][0]:.1f} {points[i][1]:.1f}"
        
        path_d += " Z"
        
        # Apply clip path for surface cracks
        clip_attr = ""
        if not self._is_embedded:
            clip_attr = 'clip-path="url(#clipBot)"' if self._is_internal else 'clip-path="url(#clipTop)"'
        
        return f'''
        <!-- Crack with jagged boundary -->
        <path d="{path_d}" fill="{color}" fill-opacity="0.3" 
              stroke="{color}" stroke-width="1.5" stroke-linejoin="round" {clip_attr}/>
        '''
    
    def _render_dims_svg(self, cx: float, wall_x: float, wall_y: float, wall_y2: float,
                         wall_h: float, a: float, c: float, p: float) -> str:
        """Render dimension lines with values."""
        C = self.C
        lines = []
        
        # Calculate crack position for dimensions
        if self._is_embedded:
            cy = wall_y + p + a / 2 if p > 0 else wall_y + (wall_y2 - wall_y) / 2
            crack_top = cy - a / 2
            crack_bottom = cy + a / 2
        elif self._is_internal:
            crack_top = wall_y2 - a
            crack_bottom = wall_y2
            cy = wall_y2
        else:
            crack_top = wall_y
            crack_bottom = wall_y + a
            cy = wall_y
        
        # ===============================================================
        # WT dimension - left side
        # ===============================================================
        wt_x = wall_x - 18
        lines.append(f'''
        <!-- WT dimension -->
        <line x1="{wt_x}" y1="{wall_y}" x2="{wt_x}" y2="{wall_y2}" 
              stroke="{C['dim_wt']}" stroke-width="0.5" stroke-dasharray="2,1"/>
        <line x1="{wt_x - 3}" y1="{wall_y}" x2="{wt_x + 3}" y2="{wall_y}" 
              stroke="{C['dim_wt']}" stroke-width="0.5"/>
        <line x1="{wt_x - 3}" y1="{wall_y2}" x2="{wt_x + 3}" y2="{wall_y2}" 
              stroke="{C['dim_wt']}" stroke-width="0.5"/>
        <text x="{wt_x - 4}" y="{(wall_y + wall_y2) / 2}" text-anchor="end" font-size="8" 
              font-family="system-ui, sans-serif" fill="{C['dim_wt']}" dominant-baseline="middle">
            <tspan font-weight="500">WT</tspan>
            <tspan x="{wt_x - 4}" dy="9" font-size="7">{self._wt_mm:.1f}</tspan>
        </text>
        ''')
        
        # ===============================================================
        # 'a' dimension - right side of crack
        # ===============================================================
        a_x = cx + c + 12
        lines.append(f'''
        <!-- 'a' dimension -->
        <line x1="{a_x}" y1="{crack_top}" x2="{a_x}" y2="{crack_bottom}" 
              stroke="{C['dim_a']}" stroke-width="0.5" stroke-dasharray="2,1"/>
        <line x1="{a_x - 2}" y1="{crack_top}" x2="{a_x + 2}" y2="{crack_top}" 
              stroke="{C['dim_a']}" stroke-width="0.5"/>
        <line x1="{a_x - 2}" y1="{crack_bottom}" x2="{a_x + 2}" y2="{crack_bottom}" 
              stroke="{C['dim_a']}" stroke-width="0.5"/>
        <text x="{a_x + 4}" y="{(crack_top + crack_bottom) / 2}" font-size="7" 
              font-family="system-ui, sans-serif" fill="{C['dim_a']}" dominant-baseline="middle" font-weight="600">
            a={self._a_mm:.2f}
        </text>
        ''')
        
        # ===============================================================
        # '2c' dimension - above crack
        # ===============================================================
        c_y = crack_top - 6
        lines.append(f'''
        <!-- '2c' dimension -->
        <line x1="{cx - c}" y1="{c_y}" x2="{cx + c}" y2="{c_y}" 
              stroke="{C['dim_c']}" stroke-width="0.5" stroke-dasharray="2,1"/>
        <line x1="{cx - c}" y1="{c_y - 2}" x2="{cx - c}" y2="{c_y + 2}" 
              stroke="{C['dim_c']}" stroke-width="0.5"/>
        <line x1="{cx + c}" y1="{c_y - 2}" x2="{cx + c}" y2="{c_y + 2}" 
              stroke="{C['dim_c']}" stroke-width="0.5"/>
        <text x="{cx}" y="{c_y - 4}" text-anchor="middle" font-size="7" 
              font-family="system-ui, sans-serif" fill="{C['dim_c']}" font-weight="600">
            2c={self._c_mm * 2:.2f}
        </text>
        ''')
        
        # ===============================================================
        # 'p' dimension (embedded only) - from surface to top of crack
        # ===============================================================
        if self._is_embedded and self._p_mm > 0.5:
            p_x = cx - c - 12
            lines.append(f'''
            <!-- 'p' dimension - embedment from surface to crack -->
            <line x1="{p_x}" y1="{wall_y}" x2="{p_x}" y2="{crack_top}" 
                  stroke="{C['dim_p']}" stroke-width="0.5" stroke-dasharray="2,1"/>
            <line x1="{p_x - 2}" y1="{wall_y}" x2="{p_x + 2}" y2="{wall_y}" 
                  stroke="{C['dim_p']}" stroke-width="0.5"/>
            <line x1="{p_x - 2}" y1="{crack_top}" x2="{p_x + 2}" y2="{crack_top}" 
                  stroke="{C['dim_p']}" stroke-width="0.5"/>
            <text x="{p_x - 4}" y="{(wall_y + crack_top) / 2}" text-anchor="end" font-size="7" 
                  font-family="system-ui, sans-serif" fill="{C['dim_p']}" dominant-baseline="middle" font-weight="600">
                p={self._p_mm:.2f}
            </text>
            ''')
        
        return '\n'.join(lines)
    
    def _update_year_label(self):
        """Update the year display label."""
        if self._year_label:
            self._year_label.text = f'{self._year:.1f} / {self._max_year:.0f} yr'
    
    # ===========================================================================
    # PUBLIC API
    # ===========================================================================
    
    def set_geometry(self, od_mm: float, wt_mm: float):
        """Set pipe/plate geometry."""
        self._od_mm = od_mm
        self._wt_mm = max(1.0, wt_mm)
        self._render_svg()
    
    def set_crack(self, a_mm: float, c_mm: float, p_mm: float = 0.0,
                  location: Optional[CrackLocation] = None):
        """Set crack dimensions. c_mm is half-length (not 2c)."""
        self._a_mm = max(0.01, a_mm)
        self._c_mm = max(0.01, c_mm)
        self._p_mm = max(0.0, p_mm)
        if location is not None:
            self._crack_location = location
        self._render_svg()
    
    def set_location(self, location: CrackLocation):
        """Set crack location type."""
        self._crack_location = location
        self._render_svg()
    
    def set_fad_values(self, kr: float = 0.0, lr: float = 0.0):
        """Set FAD assessment values for crack coloring.
        
        Args:
            kr: Stress intensity ratio (K_applied / K_mat)
            lr: Load ratio (P_applied / P_collapse)
        """
        self._kr = max(0.0, kr)
        self._lr = max(0.0, lr)
        self._render_svg()
    
    def new_analysis(self):
        """Call when starting a new analysis to regenerate crack pattern."""
        import time
        self._crack_seed = int(time.time() * 1000) % 100000
        self._kr = 0.0
        self._lr = 0.0
        self._render_svg()
    
    def set_history(self, history: Dict[str, List], 
                    crack_location: Optional[CrackLocation] = None):
        """Set crack growth history for animation.
        
        History dict can include:
            - years: list of years
            - a_mm: crack depth history
            - two_c_mm: crack length (2c) history
            - kr or Kr: stress intensity ratio history (optional)
            - lr or Lr: load ratio history (optional)
        """
        if not history:
            self._history = None
            return
        
        years = history.get('years', [])
        a_mm = history.get('a_mm', [])
        two_c_mm = history.get('two_c_mm', [])
        
        # Get static Kr/Lr values (used for FAD limit check)
        kr_static = history.get('Kr', history.get('kr', []))
        lr_static = history.get('Lr', history.get('lr', []))
        
        # Get FAD curve for calculating utilization ratio
        fad_lr = history.get('fad_curve_Lr', [])
        fad_kr = history.get('fad_curve_Kr', [])
        
        # Calculate utilization ratio: Kr / Kr_allowable(Lr)
        # This shows how close to the FAD boundary (failure) we are
        if kr_static and lr_static and fad_lr and fad_kr and len(kr_static) == len(years):
            utilization = []
            for kr_val, lr_val in zip(kr_static, lr_static):
                # Interpolate FAD curve to get allowable Kr at this Lr
                kr_allowable = self._interpolate_fad(lr_val, fad_lr, fad_kr)
                if kr_allowable > 0:
                    util = kr_val / kr_allowable
                else:
                    util = 1.0  # At or beyond Lr_max
                utilization.append(min(util, 1.5))  # Cap at 1.5
            
            logger.warning(f"GeomViz FAD utilization: first={utilization[0]:.3f}, last={utilization[-1]:.3f}")
            
            # Store utilization as 'kr' for color calculation (will be compared against thresholds)
            kr = utilization
            lr = utilization  # Use same for both since color uses max(kr, lr)
        else:
            # Fallback to static values
            kr = list(kr_static) if kr_static else [0.0] * len(years)
            lr = list(lr_static) if lr_static else [0.0] * len(years)
            logger.warning(f"GeomViz using raw static (no FAD curve): first Kr={kr[0]:.4f}, Lr={lr[0]:.4f}")
        
        if not years or not a_mm:
            self._history = None
            return
        
        # Generate new crack pattern for new analysis
        import time
        self._crack_seed = int(time.time() * 1000) % 100000
        
        self._history = {
            'years': list(years),
            'a_mm': list(a_mm),
            'two_c_mm': list(two_c_mm) if two_c_mm else [2 * self._c_mm] * len(years),
            'kr': list(kr) if kr else [0.0] * len(years),
            'lr': list(lr) if lr else [0.0] * len(years),
        }
        
        if crack_location is not None:
            self._crack_location = crack_location
        
        self._max_year = max(years) if years else 1.0
        if self._slider:
            self._slider.value = 0
        
        self._update_for_year(0.0)
    
    def _interpolate_at_year(self, target_year: float) -> tuple:
        """Interpolate crack dimensions and FAD values at given year.
        
        Returns: (a_mm, c_mm, kr, lr)
        """
        if not self._history:
            return self._a_mm, self._c_mm, self._kr, self._lr
        
        years = self._history['years']
        a_mm = self._history['a_mm']
        two_c_mm = self._history['two_c_mm']
        kr_hist = self._history.get('kr', [0.0] * len(years))
        lr_hist = self._history.get('lr', [0.0] * len(years))
        
        if not years:
            return self._a_mm, self._c_mm, self._kr, self._lr
        
        target_year = max(0, min(target_year, years[-1]))
        
        if target_year <= years[0]:
            return a_mm[0], two_c_mm[0] / 2, kr_hist[0], lr_hist[0]
        
        if target_year >= years[-1]:
            return a_mm[-1], two_c_mm[-1] / 2, kr_hist[-1], lr_hist[-1]
        
        for i in range(len(years) - 1):
            if years[i] <= target_year <= years[i + 1]:
                dt = years[i + 1] - years[i]
                t = (target_year - years[i]) / dt if dt > 0 else 0
                a_interp = a_mm[i] + t * (a_mm[i + 1] - a_mm[i])
                c_interp = (two_c_mm[i] + t * (two_c_mm[i + 1] - two_c_mm[i])) / 2
                kr_interp = kr_hist[i] + t * (kr_hist[i + 1] - kr_hist[i])
                lr_interp = lr_hist[i] + t * (lr_hist[i + 1] - lr_hist[i])
                return a_interp, c_interp, kr_interp, lr_interp
        
        return a_mm[-1], two_c_mm[-1] / 2, kr_hist[-1], lr_hist[-1]
    
    def _update_for_year(self, year: float):
        """Update visualization for given year."""
        self._year = year
        a, c, kr, lr = self._interpolate_at_year(year)
        self._a_mm = a
        self._c_mm = c
        self._kr = kr
        self._lr = lr
        self._render_svg()
    
    def _on_slider_change(self, e):
        """Handle slider movement."""
        if not self._history or self._max_year <= 0:
            return
        target_year = (e.value / 100.0) * self._max_year
        self._update_for_year(target_year)
    
    def _toggle_play(self):
        """Toggle animation playback."""
        if self._is_playing:
            self._stop_playback()
        else:
            self._start_playback()
    
    def _start_playback(self):
        """Start animation (loops continuously until stopped)."""
        if not self._history or self._max_year <= 0:
            return
        
        self._is_playing = True
        if self._play_btn:
            self._play_btn.props('icon=pause')
        
        base_duration = 8.0  # Base duration at 1x speed
        duration = base_duration / self._speed  # Faster speed = shorter duration
        steps = 80
        year_step = self._max_year / steps
        step_count = [0]
        
        def advance():
            if not self._is_playing:
                return
            step_count[0] += 1
            new_year = (step_count[0] * year_step) % self._max_year
            
            # Reset step count when we loop to avoid overflow
            if step_count[0] >= steps:
                step_count[0] = 0
            
            if self._slider:
                self._slider.value = (new_year / self._max_year) * 100
            
            self._update_for_year(new_year)
        
        self._play_timer = ui.timer(duration / steps, advance)
    
    def _cycle_speed(self):
        """Cycle through speed options: 0.5x -> 1x -> 2x -> 4x -> 0.5x"""
        speeds = [0.5, 1.0, 2.0, 4.0]
        current_idx = speeds.index(self._speed) if self._speed in speeds else 0
        next_idx = (current_idx + 1) % len(speeds)
        self._speed = speeds[next_idx]
        
        # Update button label
        if self._speed == 0.5:
            self._speed_btn.text = '½x'
        elif self._speed == 1.0:
            self._speed_btn.text = '1x'
        elif self._speed == 2.0:
            self._speed_btn.text = '2x'
        else:
            self._speed_btn.text = '4x'
        
        # Restart playback if playing to apply new speed
        if self._is_playing:
            self._stop_playback()
            self._start_playback()
    
    def _stop_playback(self):
        """Stop animation."""
        self._is_playing = False
        if self._play_btn:
            self._play_btn.props('icon=play_arrow')
        if self._play_timer:
            self._play_timer.cancel()
            self._play_timer = None
    
    def update(self, result: Any = None, history: Optional[Dict[str, List]] = None):
        """Update visualization with new results.
        
        Expects history dict to include 'kr' and 'lr' arrays from get_history().
        """
        # Get history dict
        h = history
        if h is None and result and hasattr(result, 'get_history'):
            h = result.get_history()
        
        if h:
            # Convert to dict format if needed
            if hasattr(h, 'to_dict'):
                h = h.to_dict()
            
            self.set_history(h, self._crack_location)
        else:
            self._render_svg()
    
    def clear(self):
        """Clear history and reset to initial state."""
        self._history = None
        self._max_year = 1.0
        self._year = 0.0
        self._a_mm = 1.0
        self._c_mm = 2.0
        self._p_mm = 0.0
        self._kr = 0.0
        self._lr = 0.0
        if self._slider:
            self._slider.value = 0
        self._stop_playback()
        self._render_svg()
