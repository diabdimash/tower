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
